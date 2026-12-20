#!/usr/bin/env python3
"""The shell's reader of `br`'s database (shell/src/store.rt, DISC-022), on copies of the real trackers.

    CORPUS=LIST python3 -I store_check.py BR PORT WORK

CORPUS names a file that lists the trackers' issues.jsonl, one on a line, as for corpus_check.py. For each tracker with a
database, what `br` reads of it (the database with the files of its engine, issues.jsonl, config.yaml and metadata.json)
is copied twice into WORK, a new empty folder, where the copies stay. The trackers are only read, and one whose files
changed while they were copied is counted apart. Then, on the copies, with an empty home folder:

- the port's decision against the rule, with what real SQLite reads of the same copy as its input: where they differ, the
  reader is wrong;
- where the port answers, `br list --json` with its database against the port: where they differ, or where `br` fails,
  the rule is wrong. A copy can catch the database in the middle of a write, so where `br` fails it runs again on a
  third copy of the same bytes;
- where the port refuses, `br` with its database against `br --no-db`: what the safe default costs.

It prints counts only, since the trackers are private. Exit status 1 if the reader or the rule is wrong anywhere.
"""
import collections
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

AHEAD = b"database here may hold"  # the port's refusal of DISC-022
SETUP = b"would read something here that the port doesn't"  # of DISC-020
QUIET = {"needs_flush": "false", "jsonl_unimported_source": "false", "jsonl_row_receipt_version": "1"}


def database(folder):
    """The database's file as `br` names it: metadata.json's `database`, unless it is missing or blank."""
    try:
        with open(os.path.join(folder, "metadata.json"), encoding="utf-8") as f:
            name = json.load(f).get("database")
    except (OSError, ValueError, AttributeError):
        name = None
    return name if isinstance(name, str) and name.strip() and "/" not in name else "beads.db"


def names(folder):
    """What `br` reads: the database with the files that its engine keeps beside it, and the tracker's own files."""
    db = database(folder)
    engine = ["-wal", "-shm", "-wal-cert", "-wal-cert-head", "-fsqlite-ns-gate", "-fsqlite-ns-use",
              ".fsqlite-migration-state"]
    return [db, *(db + end for end in engine), "issues.jsonl", "config.yaml", "metadata.json"]


def digest(folder):
    h = hashlib.sha256()
    for name in names(folder):
        path = os.path.join(folder, name)
        h.update(name.encode() + b"\0")
        if os.path.isfile(path):
            with open(path, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
        h.update(b"\1")
    return h.digest()


def copied(folder, place):
    """A copy of what `br` reads of the tracker in `folder`, at `place`, a new folder."""
    os.makedirs(os.path.join(place, ".beads"))
    for name in names(folder):
        if os.path.isfile(os.path.join(folder, name)):
            shutil.copy2(os.path.join(folder, name), os.path.join(place, ".beads", name))
    return place


def file_hash(text):
    """As store.rt's file_hash, and as `br` stores jsonl_content_hash: each line without white space at its ends, if
    anything is left, with a line feed."""
    kept = b"".join(line.strip(b" \t\n\x0c\r") + b"\n" for line in text.split(b"\n") if line.strip(b" \t\n\x0c\r"))
    return hashlib.sha256(kept).hexdigest()


def expected(folder):
    """The rule of store.rt, on what SQLite reads: "answer", or why it refuses."""
    path = os.path.join(folder, database(folder))
    if not os.path.isfile(path):
        return "answer"
    try:
        db = sqlite3.connect(path, timeout=5)
        try:
            meta = dict(db.execute("select key, value from metadata"))
            dirty = db.execute("select count(*) from dirty_issues").fetchone()[0]
            columns = [row[1] for row in db.execute("pragma table_info(issues)")]
            path = "source_repo_path" if "source_repo_path" in columns else "null"
            rows = db.execute(f"select id, {path} from issues").fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        return "refuse_unreadable"
    # br reads a path that is NULL or empty as none, and the port refuses one that isn't text.
    if any(not isinstance(row[0], str) or not (row[1] is None or isinstance(row[1], str)) for row in rows):
        return "refuse_unreadable"
    if dirty:
        return "refuse_dirty"
    if any(key.startswith("sync_merge_pending") for key in meta):
        return "refuse_merging"
    if any(key in meta and meta[key] != quiet for key, quiet in QUIET.items()):
        return "refuse_pending"
    try:
        with open(os.path.join(folder, "issues.jsonl"), "rb") as f:
            text = f.read()
    except OSError:
        return "refuse_no_file"
    if meta.get("jsonl_content_hash") != file_hash(text):
        return "refuse_hash"
    # Each row has to be an issue of the file, and, as `list` reads, with its line's path.
    keys = set()
    for line in text.split(b"\n"):
        if not line.strip(b" \t\n\x0c\r"):
            continue
        try:
            item = json.loads(line)
        except ValueError:
            return "refuse_rows"
        if not isinstance(item, dict):
            return "refuse_rows"
        path = item.get("source_repo_path")
        keys.add((item.get("id"), path if isinstance(path, str) and path else None))
    return "answer" if all((row[0], row[1] or None) in keys for row in rows) else "refuse_rows"


def run(command, place, env):
    try:
        done = subprocess.run(command, cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=300,
                              check=False)
    except subprocess.TimeoutExpired:
        return None, b"", b""
    return done.returncode, done.stdout, done.stderr


def main():
    if len(sys.argv) != 4 or "CORPUS" not in os.environ:
        sys.exit(__doc__)
    br, port, work = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]
    if not os.path.isdir(work) or os.listdir(work):
        sys.exit("WORK has to be an empty folder")
    home = tempfile.mkdtemp(prefix="home-", dir=work)
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    with open(os.environ["CORPUS"], encoding="utf-8") as f:
        corpus = f.read().split()
    counts, wrong = collections.Counter(), 0
    for number, jsonl in enumerate(corpus):
        folder = os.path.dirname(jsonl)
        if not os.path.isfile(os.path.join(folder, database(folder))):
            continue
        counts["databases"] += 1
        before = digest(folder)
        places = {copy: copied(folder, os.path.join(work, str(number), copy)) for copy in "ab"}
        if digest(folder) != before:
            counts["changed meanwhile"] += 1
            continue
        # Copy b has only readers, and SQLite last: on closing it may move the WAL into the database.
        mine = run([port, "list", "--json"], places["b"], env)
        alone = run([br, "--no-db", "list", "--json"], places["b"], env)
        rule = expected(os.path.join(places["b"], ".beads"))
        theirs = run([br, "list", "--json"], places["a"], env)
        if mine[0] == 7 and SETUP in mine[2]:
            counts["port refuses the setup (DISC-020)"] += 1
            continue
        decision = "answer" if mine[0] == 0 else "refuse" if mine[0] == 7 and AHEAD in mine[2] else f"status {mine[0]}"
        if decision == "answer" and rule != "answer":
            counts[f"READER WRONG: port answers, rule says {rule}"] += 1
            wrong += 1
        elif decision == "refuse" and rule == "answer":
            counts["reader refuses where the rule answers"] += 1
        elif decision not in ("answer", "refuse"):
            counts[f"port ends with {decision}"] += 1
            continue
        if decision == "answer" and theirs[0] != 0:
            # A copy can catch the database in the middle of a write: br once more, on a new copy of the same bytes.
            again = copied(folder, os.path.join(work, str(number), "c"))
            if digest(folder) == before:
                theirs = run([br, "list", "--json"], again, env)
                counts["br failed on a copy, and on a new one " + ("too" if theirs[0] else "answered")] += 1
        if decision == "answer":
            # Where br fails, the port has to refuse, too.
            if theirs[0] != 0:
                counts[f"RULE WRONG: port answers, br fails with {theirs[0]}"] += 1
                wrong += 1
            else:
                same = mine[1] == theirs[1]
                counts["port answers, as br does" if same else "RULE WRONG: port answers, br differs"] += 1
                wrong += not same
        elif theirs[0] != 0 or alone[0] != 0:
            counts[f"port refuses ({rule}), br fails: with its database {theirs[0]}, with --no-db {alone[0]}"] += 1
        else:
            same = theirs[1] == alone[1]
            counts[f"port refuses ({rule}), br answers " + ("as from the file" if same else "otherwise")] += 1
    print(json.dumps(dict(sorted(counts.items())), indent=1))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
