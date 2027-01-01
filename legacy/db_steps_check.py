#!/usr/bin/env python3
"""Every table of the database after each step of random runs of the commands that write, against br's.

    python3 -I legacy/db_steps_check.py BR CLOCK PORT WORK [COUNT [SEED [NUMBER..]]]

BR and CLOCK as for legacy/oracle.py. br makes a small tracker for each of COUNT runs (100), and then the same STEPS commands (8, a
variable) are given in three copies of it: to br in the first, to the port in the second, and in the third to one of both by chance, as
where the two are used side by side. Some read, many don't export (--no-auto-flush) or don't import, and between them the file may change
as by somebody else's work, or the database may be gone, as in a new clone, or the file. After each step the exit status and the answer have
to be the same as br's, and so do issues.jsonl, the base that `sync --merge` keeps, and the rows of every table: what is wrong in a table
shows in no answer, until a later command loses something by it.

What isn't compared: what merge_check.held leaves out; and of a `delete` of more than one issue the order of its events, since br takes the
issues in an order that differs from run to run (a HashSet; DISC-052 for its answer). Even the number of these events depends on it: where
that differs, br does the `delete` again, up to 40 times, on a copy of what it had, and one of these has to be equal in all; then the run
ends, and counts apart. And where br failed to make a missing database from the file, and a difference shows, both are asked again with the
machine's clock: what it says of names that it has given twice at one time is the still clock's doing. That counts apart, too.

A run ends early where the port refuses what br does (counted apart, and named). A difference ends it too, and its folder stays in WORK, a
new one, best in a file system in memory. NUMBERs do those runs alone, say each step, and keep the port's tracker from before the last one in `before`.

With WIDE=1 the steps have rarer options and commands too, some with --no-db, and the file changes in more ways. A seed gives other runs then.

JOBS runs at a time (16). The last line is JSON. Exit status 1 if something differs, or the port refuses.
"""
import collections
import concurrent.futures
import importlib.util
import json
import os
import pathlib
import random
import re
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("merge_check", HERE / "merge_check.py")
merge_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(merge_check)
store_check = merge_check.store_check

NOW = 1790000000
STEPS = int(os.environ.get("STEPS", "8"))
WIDE = os.environ.get("WIDE") == "1"
RARE_KINDS = ["conditional-blocks", "waits-for", "relates-to", "duplicates", "supersedes", "caused-by", "replies-to"]
KINDS = ["blocks", "blocks", "related", "parent-child", "discovered-from"]
POLICY = """workflow:
  statuses: [open, in_progress, blocked, deferred, closed]
  capacity:
    statuses:
      blocked:
        hard: 9
    groups:
      busy:
        statuses: [in_progress, blocked]
        hard: 9
    exemptions:
      providers: [operator]
"""


READS = [["list"], ["list", "--status", "open"], ["ready"], ["blocked"], ["show", None], ["count"], ["stats"], ["stale"], ["search", "issue"],
         ["label", "list-all"], ["label", "list", None], ["dep", "list", None], ["dep", "tree", None], ["comments", "list", None], ["graph", None],
         ["epic", "status"], ["lint"], ["query", "list"], ["gate", "list", None], ["capacity", "exemptions"], ["changelog"], ["sync", "--status"]]


def command(rng, ids, labels):
    """A command that writes, mostly to issues that are there, or one that reads."""
    def one():
        return rng.choice(ids) if ids and rng.random() < 0.97 else "a-gone"

    def some():
        return list(dict.fromkeys(one() for _ in range(rng.choice([1, 1, 1, 2, 3]))))

    def text():
        return rng.choice(["x", "two words", "ä\"\\", "line\nbreak"])

    fields = [["--title", text()], ["--priority", str(rng.randint(0, 4))], ["--status", rng.choice(["open", "in_progress", "blocked", "deferred", "done", "Resolved"])],
              ["--claim"], ["--assignee", rng.choice(["", "ann", "bob"])], ["--owner", rng.choice(["", "ann"])], ["--notes", rng.choice(["", text()])],
              ["--description", rng.choice(["", text()])], ["--design", text()], ["--type", rng.choice(["bug", "epic", "task"])],
              ["--due", "2026-12-01"], ["--due", ""], ["--defer", "2027-01-01"], ["--estimate", str(rng.randint(1, 90))], ["--add-label", rng.choice(labels)],
              ["--remove-label", rng.choice(labels)], ["--set-labels", ",".join(rng.sample(labels, 2))], ["--parent", rng.choice(["", one()])],
              ["--external-ref", rng.choice(["", f"r-{rng.randint(1, 3)}"])], ["--source-repo-path", "/elsewhere"], ["--append-notes", text()]]
    made = [[], [], ["--priority", "0"], ["--type", "epic"], ["--labels", rng.choice(labels)], ["--assignee", rng.choice(["", "ann"])], ["--parent", one()],
            ["--deps", f"{rng.choice(KINDS)}:{one()}"], ["--description", text()], ["--ephemeral"], ["--defer", "+3d"], ["--external-ref", f"r-{rng.randint(1, 3)}"],
            ["--status", rng.choice(["in_progress", "deferred", "done"])], ["--estimate", "5"]]
    ways = [
        (6, lambda: ["create", "--title", text(), "--slug", rng.choice("pqrst"), *sum(rng.sample(made, 2), [])]),
        (8, lambda: ["update", *some(), *sum(rng.sample(fields, rng.choice([1, 1, 2, 3])), [])]),
        (4, lambda: ["close", *some(), *rng.choice([[], ["--reason", text()], ["--force"], ["--session", "s"]])]),
        (2, lambda: ["reopen", *some(), *rng.choice([[], ["--reason", text()]])]),
        (3, lambda: ["delete", *some(), *rng.choice([[], ["--force"], ["--force"], ["--cascade"], ["--reason", text(), "--force"]])]),
        (2, lambda: ["delete", *some()[:1], "--hard", "--force"]),
        (1, lambda: ["delete", "--hard", "--force"]),
        (2, lambda: ["defer", *some(), *rng.choice([[], ["--until", "+3d"]])]),
        (1, lambda: ["undefer", *some()]),
        (3, lambda: ["label", rng.choice(["add", "add", "remove"]), one(), rng.choice(labels)]),
        (1, lambda: ["label", "rename", *rng.sample(labels, 2)]),
        (4, lambda: ["dep", "add", one(), one(), "--type", rng.choice(KINDS)]),
        (2, lambda: ["dep", "remove", one(), one()]),
        (3, lambda: ["comments", "add", one(), text()]),
        (1, lambda: ["epic", "close-eligible"]),
        (2, lambda: ["sync", "--flush-only", *rng.choice([[], [], ["--force"]])]),
        (3, lambda: ["sync", "--import-only", *rng.choice([[], [], ["--force"], ["--rebuild"], ["--rename-prefix"]])]),
        (2, lambda: ["sync", "--merge", *rng.choice([[], [], ["--force"], ["--force-db"], ["--force-jsonl"]])]),
        (2, lambda: ["sync", "--reconcile", *rng.choice([[], [], ["--dry-run"]])]),
        (1, lambda: ["gate", "report", one(), "--gate", rng.choice(["tests", "review"]), "--provider", "ci", "--status", rng.choice(["pass", "fail"])]),
        (1, lambda: ["q", *text().split(), *rng.choice([[], ["--labels", rng.choice(labels)], ["--priority", "1"]])]),
        (1, lambda: ["capacity", "exempt", one(), *rng.choice([["--status", "blocked"], ["--group", "busy"]]), "--provider", "operator", "--reason", "why"]),
        (1, lambda: ["query", "save", rng.choice("mn"), "--status", "open"]),
        (6, lambda: [one() if word is None else word for word in rng.choice(READS)]),
    ]
    if WIDE:
        task, who = "- [ ] one\n- [x] two", ["--agent-name", "n", "--harness", "h", "--model", "m"]
        fields += [["--acceptance-criteria", rng.choice([task, "", text()])], ["--add-acceptance", text()], ["--check-acceptance", "1"],
                   ["--uncheck-acceptance", "1"], ["--prerequisites", rng.choice(["", text()])], ["--transition-comment", text()], ["--session", "s"],
                   ["--agent-context", '{"goal":"g"}'], ["--source-repo", "elsewhere"], ["--force"], ["--estimate", "0"], who]
        made += [["--acceptance-criteria", task], ["--prerequisites", text()], ["--agent-context", '{"goal":"g"}'], ["--owner", "bob"],
                 ["--due", "2026-12-01"], ["--labels", "l1,new"], ["--deps", f"{rng.choice(RARE_KINDS)}:{one()},{one()}"], ["--dry-run"], who]
        ways += [
            (4, lambda: ["update", *some(), *sum(rng.sample(fields[-12:], rng.choice([1, 1, 2])), [])]),
            (2, lambda: ["label", rng.choice(["add", "remove"]), *some(), *sum((["--label", it] for it in rng.sample(labels, 2)), [])]),
            (2, lambda: ["dep", "add", one(), rng.choice([one(), "external:other:cap"]), "--type", rng.choice(RARE_KINDS)]),
            (1, lambda: ["capacity", rng.choice(["revoke", "renew"]), one(), *rng.choice([["--status", "blocked"], ["--group", "busy"]]), "--provider", "operator"]),
            (1, lambda: ["query", rng.choice(["delete", "run"]), rng.choice("mn")]),
            (2, lambda: ["close", one(), *rng.choice([["--suggest-next"], ["--transition-comment", text()], who,
                                                      ["--bypass-policy", "--bypass-reason", "why"]])]),
            (1, lambda: [rng.choice(["defer", "reopen"]), *some(), "--transition-comment", text()]),
            (1, lambda: ["epic", "close-eligible", *rng.choice([["--dry-run"], ["--transition-comment", text()]])]),
            (1, lambda: ["gate", "report", one(), "--gate", "tests", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", text()]),
            (1, lambda: ["config", *rng.choice([["set", "default_priority", "1"], ["set", "default_type", "bug"], ["delete", "default_priority"]])]),
            (2, lambda: ["sync", "--import-only", *rng.choice([["--orphans", "allow"], ["--orphans", "skip"], ["--orphans", "strict"], ["--skip-invalid-records"]])]),
            (1, lambda: ["sync", "--flush-only", *rng.choice([["--manifest"], ["--error-policy", "best-effort"], ["--error-policy", "partial"]])]),
            (1, lambda: ["comments", "add", one(), "--author", "eve", "--message", text()]),
        ]
    words = rng.choices([way for _, way in ways], [weight for weight, _ in ways])[0]()
    if WIDE and words[0] not in ("sync", "config") and rng.random() < 0.06:
        words += ["--no-db"]
    elif words[0] != "sync":
        words += rng.choice([[], [], [], [], ["--no-auto-flush"], ["--no-auto-flush"], ["--no-auto-flush"], ["--no-auto-import"], ["--allow-stale"]])
    return words + ["--actor", rng.choice(["ann", "bob"])] * (rng.random() < 0.3) + ["--json"]


def by_others(rng, text, now):
    """The file after somebody else's work: an issue changed later, a comment more, a new issue, a line gone, or a line that `br` doesn't
    write so: of an ephemeral issue, which an import skips, with a change before the creation, with a status that an import reads as
    `closed`, with a link twice, or with a path of another machine."""
    rows = [json.loads(line) for line in text.splitlines()]
    late = f"2026-09-{rng.choice([21, 22])}T15:00:00Z"
    for _ in range(rng.choice([1, 1, 2])):
        if WIDE and rows and rng.random() < 0.5:
            row, other = rng.choice(rows), rng.choice(rows)
            link = {"issue_id": row["id"], "depends_on_id": other["id"], "type": rng.choice([*KINDS, *RARE_KINDS]), "created_at": late, "created_by": "c",
                    "metadata": "{}", "thread_id": ""}
            row.update(rng.choice([
                {"labels": rng.sample(["l1", "l2", "l3", "theirs"], 2), "updated_at": late}, {"labels": []},
                {"dependencies": [*(row.get("dependencies") or []), link], "updated_at": late}, {"dependencies": [], "updated_at": late},
                {"status": "tombstone", "deleted_at": late, "deleted_by": "c", "delete_reason": "gone", "original_type": "task", "updated_at": late},
                {"status": "closed", "closed_at": late, "close_reason": "theirs", "updated_at": late}, {"status": "in_progress", "assignee": "c", "updated_at": late},
                {"external_ref": f"r-{rng.randint(1, 3)}", "updated_at": late}, {"comments": [], "updated_at": late}, {"title": "same moment"},
                {"priority": rng.randint(0, 4), "updated_at": late}, {"acceptance_criteria": "- [ ] one", "updated_at": late},
                {"comments": [dict(said, text="other words") for said in row.get("comments") or []], "updated_at": late},
                {"created_at": late, "updated_at": late}]))
            continue
        what = rng.random()
        if not rows or what < 0.3:
            rows.append({"id": f"a-new{rng.randint(1, 9)}", "title": "theirs", "status": "open", "priority": 2, "issue_type": "task",
                         "created_at": late, "updated_at": late, "source_repo": "."})
        elif what < 0.6:
            rng.choice(rows).update({"title": rng.choice("uvw"), "updated_at": late})
        elif what < 0.85:
            row = rng.choice(rows)
            number = max((said["id"] for other in rows for said in other.get("comments") or []), default=0) + 1
            row["comments"] = [*(row.get("comments") or []), {"id": number, "issue_id": row["id"], "author": "c", "text": "theirs", "created_at": late}]
            row["updated_at"] = late
        elif what < 0.93:
            rows.remove(rng.choice(rows))
        else:
            row = rng.choice(rows)
            links = row.get("dependencies") or []
            row.update(rng.choice([{"ephemeral": True}, {"updated_at": "2026-01-01T00:00:00Z"}, {"status": "done", "updated_at": late},
                                   {"dependencies": [*links, *links[:1]], "updated_at": late}, {"source_repo_path": "/elsewhere", "updated_at": late}]))
    known = {}
    for row in rows:
        known.setdefault(row["id"], row)
    return merge_check.written(sorted(known.values(), key=lambda row: row["id"]))


def broken(rng, own):
    """A line that is no issue, or not one that `br` takes; in one of ten it is one, of the issue OWN, which has a line already."""
    row = {"id": "a-bad", "title": "theirs", "created_at": "2026-09-21T15:00:00Z", "updated_at": "2026-09-21T15:00:00Z"}
    return rng.choice([
        b"{bad json", b'{"id":', b"[]", b"7", b"null", b'{"id":"a-bad"}', *(json.dumps({**row, **more}).encode() for more in (
            {"title": ""}, {"id": ""}, {"id": "A 4"}, {"priority": 9}, {"priority": "high"}, {"title": "", "priority": 9, "estimated_minutes": -1},
            {"status": "closed", "closed_at": "2020-01-01T00:00:00Z"}, {"updated_at": "2020-01-01T00:00:00Z"}, {"updated_at": "yesterday"}, {"id": own},
            {"labels": ["not ok"]}, {"dependencies": [{"issue_id": "a-bad", "depends_on_id": "a-bad", "type": "blocks", "created_at": "2026-09-21T15:00:00Z"}]}))]) + b"\n"


def written_at(path):
    """When the file was written, as br says it: with no, 3, 6 or 9 digits of the second."""
    seconds, nanos = divmod(path.stat().st_mtime_ns, 10**9)
    digits = "" if nanos == 0 else f".{nanos // 10**6:03}" if nanos % 10**6 == 0 else f".{nanos // 10**3:06}" if nanos % 10**3 == 0 else f".{nanos:09}"
    return (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(seconds)) + digits + "+00:00").encode()


def last_event(folder):
    """The highest number of an event, or 0."""
    path = folder / ".beads/beads.db"
    if not path.exists():
        return 0
    db = sqlite3.connect(path)
    (number,) = db.execute("SELECT max(id) FROM events").fetchone()
    db.close()
    return number or 0


def held(folder, in_any_order=()):
    """The rows of every table. The mark of the schema names the cookie of the file that it is in, which may be any. Events whose number
    lies in one of the ranges, each (before the first, the last), all get the number of its start."""
    found = merge_check.held(str(folder))
    path = folder / ".beads/beads.db"
    for start, end in in_any_order:
        loose = collections.Counter()
        for row, count in found.get("events", {}).items():
            loose[(start, *row[1:]) if start < row[0] <= end else row] += count
        found["events"] = loose
    if path.exists() and "metadata" in found:
        db = sqlite3.connect(path)
        cookie = db.execute("PRAGMA schema_version").fetchone()[0]
        db.close()
        found["metadata"] = collections.Counter({
            (row[0], re.sub(rb"cookie-%d$" % cookie, b"cookie-<own>", row[1])) if row[0] == b"runtime_schema_witness_v1" else row: count
            for row, count in found["metadata"].items()})
    return found


def show(name, tables, left, text, own_text, theirs, ours):
    """The rows, lines and answers that differ, for a run that is done alone."""
    for table in sorted(tables.keys() | left.keys()):
        here, there = tables.get(table, collections.Counter()), left.get(table, collections.Counter())
        for who, rows in (("br", here - there), (name, there - here)):
            for row in list(rows)[:6]:
                print(f"    {table}, only {who}: {str(row)[:700]}")
    here, there = ((lines or b"").splitlines() for lines in (text, own_text))
    for who, lines in (("br", [line for line in here if line not in there]), (name, [line for line in there if line not in here])):
        for line in lines[:4]:
            print(f"    issues.jsonl, only {who}: {line.decode()[:700]}")
    if theirs[:2] != ours[:2]:
        # From a little before the place where they part
        at = max(len(os.path.commonprefix([theirs[1], ours[1]])) - 60, 0)
        for who, one in (("br", theirs), (name, ours)):
            print(f"    answer of {who}: {one[0]} {'...' * (at > 0)}{one[1][at:at + 500].decode('utf-8', 'replace')} {one[2].decode('utf-8', 'replace')[:300]}")


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    br, clock, port, work = (os.path.abspath(word) for word in sys.argv[1:5])
    count, seed = (int(word) for word in (*sys.argv[5:7], *("100", "1")[len(sys.argv[5:7]):]))
    alone = [int(word) for word in sys.argv[7:]]
    work = pathlib.Path(work)
    # `init` takes the lock of the nearest tracker above its folder, and leaves its waiters' folder there
    if above := [str(up) for up in work.resolve().parents if (up / ".beads").exists() or (up / "_beads").exists()]:
        sys.exit(f"error: WORK must not be below a folder with a tracker, and this one is below {above[0]}")
    work.mkdir()
    (work / "home").mkdir()
    env = {"HOME": str(work / "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    loader = "DYLD_INSERT_LIBRARIES" if sys.platform == "darwin" else "LD_PRELOAD"

    def run(who, folder, words, now):
        """The status and the answer, as in any other folder. `sync --reconcile` says when the file was written, which is another time in each
        folder: it stands as `<own>` where it is that of the folder's file."""
        before, own = ([br], env | {loader: clock, "FIXED_CLOCK": now}) if who == "br" else ([port, "--now", now], env)
        if now is None:  # with the machine's clock
            before, own = [br if who == "br" else port], env
        done = subprocess.run([*before, *words], cwd=folder, env=own, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        said = done.stdout
        if "--reconcile" in words and (folder / ".beads/issues.jsonl").exists():
            said = said.replace(b'"mtime":"%s"' % written_at(folder / ".beads/issues.jsonl"), b'"mtime":"<own>"')
        # br names the issues that its database lacks in the order of a HashSet, another one in each run
        said = re.sub(rb"(absent from the database: )([^\n\"]*?)(\. Run `br)", lambda it: it[1] + b", ".join(sorted(it[2].split(b", "))) + it[3], said)
        return done.returncode, store_check.anywhere(str(folder), said), done.stderr

    def text_of(folder, name="issues.jsonl"):
        path = folder / ".beads" / name
        return store_check.anywhere(str(folder), path.read_bytes()) if path.exists() else None

    def texts_of(folder):
        return text_of(folder), text_of(folder, "beads.base.jsonl")

    def is_brs_too(place, words, now, in_any_order, found):
        """Whether br, given a `delete` again on what it had before, ever leaves this answer, file and tables: how many events it writes
        depends on the order in which it takes the issues, too. It tries up to 40 times, in its own folder, whose path its issues hold."""
        own = place / "br" / "t"
        for _ in range(40):
            shutil.rmtree(own)
            shutil.copytree(place / "again" / "t", own)
            answer = run("br", own, words, now)
            if (answer[:2], texts_of(own), held(own, in_any_order)) == found:
                return True
        return False

    def is_the_clocks(place, words):
        """Whether both agree when they are asked again with a clock that goes on. Where br can't make a missing database from the file, it tries
        twice in one process, and names what it keeps of each try by the time: under a clock that stands still it refuses the second name."""
        ends = []
        for who in ("br", "port"):
            own = place / f"running-{who}" / "t"
            shutil.rmtree(own.parent, ignore_errors=True)
            shutil.copytree(place / "unmade" / "t", own)
            ends.append((run(who, own, words, None)[:2], texts_of(own), held(own)))
        return ends[0] == ends[1] and ends[0][0][0] != 0  # an answer that isn't an error has the time in it

    def one_run(number):
        rng, counts, said = random.Random(f"{seed}/{number}"), collections.Counter(), []
        place = work / str(number)
        start = place / "start" / "t"  # An issue holds the name of its folder and the path, so none of the three is where they were made
        start.mkdir(parents=True)
        labels = ["l1", "l2", "l3"]
        run("br", start, ["init", "--prefix", "a"], str(NOW))
        ids = []
        for at in range(rng.randint(2, 5)):
            done = run("br", start, ["create", "--title", f"issue {at}", "--slug", f"s{at}", "--labels", rng.choice(labels), "--json"], str(NOW))
            ids.append(json.loads(done[1])["id"])
        for _ in range(rng.randint(0, 2)):
            run("br", start, ["dep", "add", rng.choice(ids), rng.choice(ids), "--type", rng.choice(KINDS)], str(NOW))
        if rng.random() < 0.3:
            (start / ".beads/policy.yaml").write_text(POLICY)
        folders = {name: place / name / "t" for name in ("br", "port", "mixed")}
        for folder in folders.values():
            shutil.copytree(start, folder)
        first = folders["br"]
        tick = rng.choice([0, 1.5])
        in_any_order, later = [], 0
        for step in range(STEPS):
            now = f"{NOW + 100 + step * tick + later / 1000:.3f}"
            what = rng.random()
            if what < 0.04:
                for folder in folders.values():
                    for path in (folder / ".beads").glob("beads.db*"):
                        path.unlink()
                in_any_order = []
            elif what < 0.06:
                for folder in folders.values():
                    (folder / ".beads/issues.jsonl").unlink(missing_ok=True)
            if rng.random() < 0.15 and (first / ".beads/issues.jsonl").exists():
                text = by_others(rng, (first / ".beads/issues.jsonl").read_text(encoding="utf-8"), now)
                for folder in folders.values():
                    (folder / ".beads/issues.jsonl").write_text(text, encoding="utf-8")
            words = command(rng, ids, labels)
            if "--skip-invalid-records" in words and (first / ".beads/issues.jsonl").exists():
                # Its answer names a folder, so no case holds what br says of a line that it leaves out
                own = random.Random(f"{seed}/{number}/{step}")
                text = (first / ".beads/issues.jsonl").read_bytes() + b"".join(broken(own, ids[0]) for _ in range(own.randint(0, 3)))
                for folder in folders.values():
                    (folder / ".beads/issues.jsonl").write_bytes(text)
            if words[0] == "sync" and ("--force" in words or "--rebuild" in words):
                # br names the copy that it keeps of the old database by the time, and refuses a second one of that name
                later += 1
                now = f"{NOW + 100 + step * tick + later / 1000:.3f}"
            shown = f"{number}: step {step}: {' '.join(words)}"
            before, last = [held(folders[name], in_any_order) for name in ("port", "mixed")], last_event(first)
            if words[0] == "delete":
                shutil.rmtree(place / "again", ignore_errors=True)
                shutil.copytree(first, place / "again" / "t")
            is_unmade = not (first / ".beads/beads.db").exists()
            if is_unmade:
                shutil.rmtree(place / "unmade", ignore_errors=True)
                shutil.copytree(first, place / "unmade" / "t")
            theirs = run("br", first, words, now)
            if words[0] == "delete" and last_event(first) > last:
                in_any_order.append((last, last_event(first)))
            tables, texts = held(first, in_any_order), texts_of(first)
            if alone:
                print(shown, "->", theirs[0], theirs[2][:200].decode("utf-8", "replace").strip(), flush=True)
            is_over = False
            if alone:
                shutil.rmtree(place / "before", ignore_errors=True)
                shutil.copytree(folders["port"], place / "before" / "t")
            for (name, was) in zip(("port", "mixed"), before):
                who = "port" if name == "port" else rng.choice(["br", "port"])
                ours = run(who, folders[name], words, now)
                left, wrong = held(folders[name], in_any_order), []
                if alone and ours[2] != theirs[2]:
                    print(f"    {name} (by {who}) says on stderr: {ours[2][:400].decode('utf-8', 'replace').strip()}", flush=True)
                is_over_twice = is_unmade and any((first / ".beads/.br_recovery").glob("*.rebuild-failed*"))
                if who == "port" and ours[0] == 7 and theirs[0] != 7 and left == was:
                    if is_over_twice and is_the_clocks(place, words):
                        counts[f"{name}: equal with a clock that goes on"] += 1
                    else:
                        counts[f"{name}: the port refuses"] += 1
                        said.append(f"{shown}: {name}: REFUSED, br says {theirs[0]}: {ours[2][:150].decode('utf-8', 'replace').strip()}")
                    is_over = True
                    continue
                if ours[:2] != theirs[:2]:
                    wrong.append(f"the answer ({theirs[0]}, {ours[0]})")
                own_texts = texts_of(folders[name])
                wrong += [file for file, one, other in zip(("issues.jsonl", "beads.base.jsonl"), texts, own_texts) if one != other]
                apart = merge_check.tables_apart(tables, left)
                if apart:
                    wrong.append("tables " + ", ".join(apart))
                if wrong and words[0] == "delete" and is_brs_too(place, words, now, in_any_order, (ours[:2], own_texts, left)):
                    counts[f"{name}: equal to another run of br"] += 1
                    is_over = True
                elif wrong and is_over_twice and is_the_clocks(place, words):
                    counts[f"{name}: equal with a clock that goes on"] += 1
                    is_over = True
                elif wrong:
                    if alone:
                        show(name, tables, left, texts[0], own_texts[0], theirs, ours)
                    counts[f"{name}: DIFFERENT"] += 1
                    said.append(f"{shown}: {name}{' (by ' + who + ')' if name == 'mixed' else ''}: {'; '.join(wrong)}")
                    is_over = True
                else:
                    counts[f"{name}: equal"] += 1
            counts["steps that br refuses"] += theirs[0] != 0
            if is_over:
                break
            if (first / ".beads/beads.db").exists():
                db = sqlite3.connect(first / ".beads/beads.db")
                ids = [row[0] for row in db.execute("SELECT id FROM issues ORDER BY id")]
                db.close()
        if not any("DIFFERENT" in key for key in counts) and not alone:
            shutil.rmtree(place)
        return counts, said

    counts, said = collections.Counter(), []
    with concurrent.futures.ThreadPoolExecutor(1 if alone else int(os.environ.get("JOBS", "16"))) as pool:
        for more, words in pool.map(one_run, alone or range(count)):
            counts += more
            said += words
    for line in said:
        print(line)
    is_wrong = any("DIFFERENT" in key or "refuses" in key and "port" in key for key in counts)
    print(json.dumps({"verdict": "FAIL" if is_wrong else "PASS", "seed": seed, "runs": len(alone) or count, **dict(sorted(counts.items()))}))
    return 1 if is_wrong else 0


if __name__ == "__main__":
    sys.exit(main())
