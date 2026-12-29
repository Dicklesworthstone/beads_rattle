#!/usr/bin/env python3
"""Many processes at once on one tracker, `br` and the port mixed (bdr-ps9.2.6).

    python3 -I mixed_check.py BR CLOCK PORT WORK [PROCS [COUNT [SEED]]]

BR and CLOCK as for legacy/oracle.py (on macOS as for macos/cases.py), PORT the program. In WORK, a new empty folder, `br` makes a
tracker of 20 issues. Then PROCS processes (32) run at once, each COUNT commands (500) one after another, chosen at random from SEED
(1): those of the even processes by `br`, of the odd ones by the port. Each write names a word of its own (a title, a comment, a
label), so that it can be found afterwards.
When all have ended:

- each write that ended with 0 is in the database and in `issues.jsonl` once, and each that ended otherwise is in neither;
- `PRAGMA integrity_check` says ok, and `br doctor --json` has no check that isn't ok and was ok before;
- each program's statuses, failures (the code of the JSON error, and the first line of standard error) and times, by command;
  and in WORK/failures.jsonl each failure, with its error's message.

With ALONE=1 all processes are `br`: its times alone, to compare. ALONE_JSON names the last line of such a run, whose own doctor's
checks that end not ok (br's own) then don't count against a mixed one. The last line is JSON. Exit status 1 if a write is lost, doubled or
left by a command that failed, if a command doesn't end in LIMIT seconds (600), or if the database or doctor's checks are worse.
"""
import collections
import concurrent.futures
import json
import os
import random
import re
import sqlite3
import statistics
import subprocess
import sys
import time

NOW = "1800000000.123456789"  # as store_check.py's
LIMIT = int(os.environ.get("LIMIT", "600"))


def run(command, place, env):
    """The status (None if it didn't end), what it printed, and its seconds."""
    start = time.monotonic()
    try:
        done = subprocess.run(command, cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=LIMIT, check=False)
    except subprocess.TimeoutExpired:
        return None, b"", b"", time.monotonic() - start
    return done.returncode, done.stdout, done.stderr, time.monotonic() - start


def commands(rng, proc, count, ids):
    """(kind, words, the word that the write leaves, or None)."""
    chosen = []
    for i in range(count):
        token, target, roll = f"w{proc}x{i}", rng.choice(ids), rng.random()
        if roll < 0.15:
            chosen.append(("create", ["create", "--title", token, "--priority", str(rng.randint(0, 4)), "--json"], ("title", token)))
        elif roll < 0.35:
            chosen.append(("comments add", ["comments", "add", target, token, "--json"], ("comment", token)))
        elif roll < 0.45:
            chosen.append(("label add", ["label", "add", target, token, "--json"], ("label", token)))
        elif roll < 0.57:
            words = rng.choice([["--status", rng.choice(["open", "in_progress"])], ["--priority", str(rng.randint(0, 4))]])
            chosen.append(("update", ["update", target, *words, "--json"], None))
        elif roll < 0.62:
            which = rng.choice(["close", "reopen"])
            chosen.append((which, [which, target, "--json"], None))
        elif roll < 0.63:
            chosen.append(("sync", ["sync", "--flush-only", "--json"], None))
        else:
            words = rng.choice([["list", "--json"], ["ready", "--json"], ["blocked", "--json"], ["show", target, "--json"],
                                ["search", "w1", "--json"], ["count", "--json"], ["comments", target, "--json"]])
            chosen.append((words[0], words, None))
    return chosen


def left(folder):
    """What the database and the file hold of the writes' words: Counters of titles, comments and labels, and the integrity check."""
    found = {}
    db = sqlite3.connect(f"file:{os.path.join(folder, '.beads', 'beads.db')}?mode=ro", uri=True)
    try:
        found["integrity"] = [row[0] for row in db.execute("PRAGMA integrity_check").fetchall()]
        found["db"] = {"title": collections.Counter(r[0] for r in db.execute("SELECT title FROM issues")),
                       "comment": collections.Counter(r[0] for r in db.execute("SELECT text FROM comments")),
                       "label": collections.Counter(r[0] for r in db.execute("SELECT label FROM labels"))}
    finally:
        db.close()
    file = {"title": collections.Counter(), "comment": collections.Counter(), "label": collections.Counter()}
    found["torn"] = []
    with open(os.path.join(folder, ".beads", "issues.jsonl"), encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            try:
                row = json.loads(line)
            except ValueError:  # a line that two writes tore apart is what this check is for
                found["torn"].append(number)
                continue
            file["title"][row.get("title")] += 1
            file["comment"].update(c.get("text") for c in row.get("comments") or [])
            file["label"].update(row.get("labels") or [])
    found["file"] = file
    return found


def why(status, out, err):
    """What a command that failed said: the code of its JSON error on the standard output (as both write it with --json), and the
    first line of its standard error."""
    if status in (0, None):
        return ""
    code = ""
    try:
        code = json.loads(out)["error"]["code"]
    except (ValueError, KeyError, TypeError):
        pass
    lines = err.decode(errors="replace").strip().split("\n")
    diag = [line[9:] for line in lines if line.startswith("BR_DIAG ")]  # a lab build's own, where BR_DIAG is set
    rest = [line for line in lines if not line.startswith("BR_DIAG ")]
    first = (rest[0] if rest else "")[:160]
    said = f"{code} | {first}" if code else first
    return f"{said} | {'; '.join(diag)}" if diag else said


def message(status, out):
    """The message of the JSON error of a command that failed, for failures.jsonl only: it names ids and folders, so it isn't counted."""
    if status in (0, None):
        return ""
    try:
        return str(json.loads(out)["error"]["message"])[:400]
    except (ValueError, KeyError, TypeError):
        return ""


def not_ok(br, folder, env):
    status, out, err, _ = run([br, "doctor", "--json"], folder, env)
    try:
        return status, sorted(c["name"] for c in json.loads(out)["checks"] if c.get("status") != "ok")
    except (ValueError, KeyError, TypeError):
        return status, ["doctor's output unreadable: " + (err or out)[:200].decode(errors="replace")]


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    br, clock, port, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4])
    procs, count, seed = (int(word) for word in (*sys.argv[5:8], *("32", "500", "1")[len(sys.argv[5:8]):]))
    alone = os.environ.get("ALONE") == "1"
    if not os.path.isdir(work) or os.listdir(work):
        sys.exit("WORK has to be an empty folder")
    home, tmp, folder = (os.path.join(work, name) for name in ("home", "tmp", "tracker"))
    for name in (home, tmp, folder):
        os.mkdir(name)
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "TMPDIR": tmp}
    preload = "DYLD_INSERT_LIBRARIES" if sys.platform == "darwin" else "LD_PRELOAD"  # macos/fixed_clock.c on macOS
    fixed = env | {preload: clock, "FIXED_CLOCK": NOW}
    if os.environ.get("BR_DIAG"):  # a lab build of the port that names where it refused, and keeps what it couldn't read in dumps/
        os.mkdir(os.path.join(work, "dumps"))
        env = env | {"BR_DIAG": "1", "BR_DIAG_DIR": os.path.join(work, "dumps")}
    if run([br, "init", "--prefix", "mx"], folder, fixed)[0] != 0:
        sys.exit("br init failed")
    ids = []
    for n in range(20):
        status, out, _, _ = run([br, "create", "--title", f"seed {n}", "--json"], folder, fixed)
        if status != 0:
            sys.exit(f"br create failed: {status}")
        ids.append(json.loads(out)["id"])
    before = not_ok(br, folder, fixed)

    def one(proc):
        rng = random.Random(f"{seed}/{proc}")
        is_br = alone or proc % 2 == 0
        command, own = ([br], fixed) if is_br else ([port, "--now", NOW], env)
        done = []
        for kind, words, leaves in commands(rng, proc, count, ids):
            status, out, err, seconds = run([*command, *words], folder, own)
            done.append(("br" if is_br else "port", kind, words, leaves, status, why(status, out, err), message(status, out), seconds))
        return done

    start = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(procs) as pool:
        runs = [item for done in pool.map(one, range(procs)) for item in done]
    wall = time.monotonic() - start
    after = not_ok(br, folder, fixed)
    found = left(folder)

    statuses, refusals, times, wrong = collections.Counter(), collections.Counter(), collections.defaultdict(list), []
    with open(os.path.join(work, "failures.jsonl"), "x", encoding="utf-8") as failures:
        for who, kind, words, _, status, err, said, _ in runs:
            if status not in (0, None):
                failures.write(json.dumps({"who": who, "words": words, "status": status, "why": err, "message": said}) + "\n")
    for who, kind, words, leaves, status, err, _, seconds in runs:
        statuses[f"{who} {kind}: {status}"] += 1
        times[f"{who} {kind}"].append(seconds)
        if status not in (0, None) and err:
            refusals[f"{who} {kind} ({status}): {re.sub(r' \(dump [0-9]+\)', '', err)}"] += 1
        if status is None:
            wrong.append(f"{who}: {' '.join(words)}: didn't end in {LIMIT} s")
        if leaves:
            what, token = leaves
            for place in ("db", "file"):
                n = found[place][what][token]
                if status == 0 and n != 1:
                    wrong.append(f"{who}: {' '.join(words)}: ended with 0, and the {what} is {n} times in the {place}")
                elif status not in (0, None) and n:
                    wrong.append(f"{who}: {' '.join(words)}: ended with {status}, and the {what} is {n} times in the {place}")
    if found["integrity"] != ["ok"]:
        wrong.append(f"integrity_check: {found['integrity'][:5]}")
    if found["torn"]:
        wrong.append(f"issues.jsonl: lines that aren't JSON: {found['torn'][:10]}")
    worse = sorted(set(after[1]) - set(before[1]))
    # A check that a run of `br` alone also leaves not ok isn't the port's doing (12-28: `base_jsonl`, the merge anchor older than
    # the file, after writes that no sync followed)
    as_alone = []
    if os.environ.get("ALONE_JSON"):
        with open(os.environ["ALONE_JSON"], encoding="utf-8") as alone_run:
            done_alone = json.load(alone_run)
        as_alone = sorted(set(done_alone["doctor_after"][1]) - set(done_alone["doctor_before"][1]))
    worse = [name for name in worse if name not in as_alone]
    if worse:
        wrong.append(f"doctor: not ok now: {', '.join(worse)}")

    def summed(values):
        values = sorted(values)
        rank = max(0, -(-95 * len(values) // 100) - 1)  # nearest rank
        return {"n": len(values), "median": round(statistics.median(values), 3), "p95": round(values[rank], 3),
                "max": round(values[-1], 3)}

    print(json.dumps({"verdict": "FAIL" if wrong else "PASS", "procs": procs, "count": count, "seed": seed, "alone": alone,
                      "seconds": round(wall, 1), "wrong": wrong[:200], "wrong_count": len(wrong), "doctor_before": before,
                      "doctor_after": after, "statuses": dict(sorted(statuses.items())), "refusals": dict(refusals.most_common(40)),
                      "times": {key: summed(values) for key, values in sorted(times.items())}}))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
