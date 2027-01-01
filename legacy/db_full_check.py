"""db_full_check.py BR PORT SHIM WORK: does a write say so when the disk is full, and does it lose nothing?

    cc -shared -fPIC -O1 -o legacy/full_disk.so legacy/full_disk.c -ldl
    python3 -I legacy/db_full_check.py "$BR" bazel-bin/tool/beads.o3 legacy/full_disk.so WORK

On Linux. WORK is a new folder, in no tracker. `br` makes a tracker of 60 issues. Then `br` and the port each run each of COMMANDS in a copy of
it, for each of ROOMS, on a disk that has room for so many more blocks: SHIM makes the others fail as a full disk does. Afterwards

- `br` opens the tracker, its 60 issues are in the database and in `issues.jsonl`, and SQLite finds the database whole;
- after status 0 the change is in the database, with as many rows of `events` as `br` leaves where there is room;
- after another status the change isn't there.

Whether a command gets through with little room isn't compared: the port needs other files than `br`, and `br` itself ends otherwise from run to
run. Both are asked, so that it shows when a wrong answer is `br`'s, too. Until 12-31 the port ended with 0 in 32 of 152 runs in which the
database hadn't taken the change: it was in `issues.jsonl` alone, and its event was nowhere.
Prints what is wrong, and a JSON line last. The status is 1 if something is wrong with the port, or if no disk was full.
"""
import collections
import concurrent.futures
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

CHANGED = "SELECT count(*) FROM issues WHERE id = '{}' AND {}"
COMMANDS = {  # the words, and what finds the change in the database
    "title": (("update", "a-1", "--title", "said anew"), CHANGED.format("a-1", "title = 'said anew'")),
    "create": (("create", "one more"), "SELECT count(*) FROM issues WHERE title = 'one more'"),
    "close": (("close", "a-2", "--reason", "done"), CHANGED.format("a-2", "status = 'closed'")),
    "comment": (("comments", "add", "a-1", "word " * 300), "SELECT count(*) FROM comments WHERE text LIKE 'word word%'"),
    "label": (("label", "add", "a-3", "fresh"), "SELECT count(*) FROM labels WHERE label = 'fresh'"),
    "dep": (("dep", "add", "a-3", "a-1"), "SELECT count(*) FROM dependencies WHERE issue_id = 'a-3'"),
    "delete": (("delete", "a-4", "--force"), CHANGED.format("a-4", "status = 'tombstone'")),
    "deferred": (("update", "a-1", "--title", "said anew", "--no-auto-flush"), CHANGED.format("a-1", "title = 'said anew'")),
}
ROOMS = (0, 1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 28, 32, 40, 48, 64, 96, 160)  # blocks of 4,096 bytes
ISSUES = [f"a-{number}" for number in range(1, 61)]


def run(program, folder, words, more):
    done = subprocess.run([program, *words], cwd=folder, env=more, stdin=subprocess.DEVNULL, capture_output=True, timeout=60, check=False)
    return done.returncode, done.stdout, done.stderr


def made(br, work, env):
    """A tracker of 60 issues, as `br` leaves it after an import."""
    start = work / "start" / "t"
    start.mkdir(parents=True)
    run(br, start, ["init", "--prefix", "a"], env)
    day = "2026-09-01T00:00:00Z"
    rows = [{"id": one, "title": f"issue {one}", "description": "what it is about " * 20, "status": "open", "priority": 2,
             "issue_type": "task", "created_at": day, "updated_at": day} for one in ISSUES]
    (start / ".beads/issues.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    status, _, err = run(br, start, ["sync", "--import-only"], env)
    if status != 0:
        sys.exit(f"error: br can't import what the check begins with: {err.decode(errors='replace')}")
    return start


def looked_at(br, folder, asked, env):
    """What is wrong with the tracker in `folder`, whether the change is there, and how many events are."""
    wrong = []
    status, out, err = run(br, folder, ["list", "--all", "--limit", "0", "--json"], env)
    if status != 0:
        wrong.append(f"br's next list ends with {status}: {(err + out).decode(errors='replace')[:160]}")
    is_there = events = None
    try:
        db = sqlite3.connect(folder / ".beads/beads.db")
        is_there = db.execute(asked).fetchone()[0] > 0
        events = db.execute("SELECT count(*) FROM events").fetchone()[0]
        gone = set(ISSUES) - {row[0] for row in db.execute("SELECT id FROM issues")}
        if gone:
            wrong.append(f"{len(gone)} issues are gone from the database")
        if (said := db.execute("PRAGMA integrity_check").fetchone()[0]) != "ok":
            wrong.append(f"integrity_check: {said[:100]}")
        db.close()
    except sqlite3.Error as error:
        wrong.append(f"SQLite: {error}")
    try:
        gone = set(ISSUES) - {json.loads(line)["id"] for line in (folder / ".beads/issues.jsonl").read_text().splitlines()}
        if gone:
            wrong.append(f"{len(gone)} issues are gone from issues.jsonl")
    except (OSError, ValueError) as error:
        wrong.append(f"issues.jsonl: {error}")
    return wrong, is_there, events


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    br, port, shim = (str(Path(word).resolve()) for word in sys.argv[1:4])
    work = Path(sys.argv[4]).resolve()
    if above := [str(up) for up in [work, *work.parents] if (up / ".beads").exists()]:
        sys.exit(f"error: WORK must not be below a folder with a tracker, and this one is below {above[0]}")
    if not Path(shim).is_file():
        sys.exit(f"error: {shim} isn't there. The programs would run without it, and nothing would be tested")
    work.mkdir()
    (work / "home").mkdir()
    env = {"HOME": str(work / "home"), "PATH": "/usr/bin:/bin", "TZ": "UTC", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    start = made(br, work, env)
    counts = collections.Counter()

    def one(name, who, room):
        words, asked = COMMANDS[name]
        place = work / f"{name}-{who}-{room}"
        folder, log = place / "t", place / "full.log"
        shutil.copytree(start, folder)
        full = {} if room is None else {"LD_PRELOAD": shim, "FULL_UNDER": str(folder), "FULL_AFTER": str(room * 4096), "FULL_LOG": str(log)}
        try:
            status, _, err = run({"br": br, "port": port}[who], folder, words, env | full)
        except subprocess.TimeoutExpired:
            return name, who, room, None, log.exists(), ["it doesn't end"], None, ""
        wrong, is_there, events = looked_at(br, folder, asked, env)
        if is_there is not None and is_there != (status == 0):
            wrong.append(f"it ended with {status}, and the change is{'' if is_there else 'n' + chr(39) + 't'} there")
        return name, who, room, status, log.exists(), wrong, events, err.decode(errors="replace").strip()[:200]

    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "12"))) as pool:
        events_of = {name: one(name, "br", None)[6] for name in COMMANDS}
        for name, who, room, status, was_full, wrong, events, said in pool.map(
                lambda each: one(*each), [(name, who, room) for name in COMMANDS for who in ("br", "port") for room in ROOMS]):
            if status == 0 and events != events_of[name]:
                wrong.append(f"it ended with 0 and left {events} events, where br leaves {events_of[name]}")
            counts[f"{who}_runs"] += 1
            counts[f"{who}_full"] += was_full
            counts[f"{who}_wrong"] += bool(wrong)
            if wrong:
                print(f"{who} {name}, room for {room}: {'; '.join(wrong)} ({said})")
    is_good = counts["port_wrong"] == 0 and counts["port_full"] > 0 and counts["br_full"] > 0
    print(json.dumps({"verdict": "PASS" if is_good else "FAIL", **counts}))
    return 0 if is_good else 1


if __name__ == "__main__":
    sys.exit(main())
