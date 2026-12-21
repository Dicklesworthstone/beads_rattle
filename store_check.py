#!/usr/bin/env python3
"""The shell's reader of `br`'s database (shell/src/store.rt, DISC-022), on copies of the real trackers.

    CORPUS=LIST python3 -I store_check.py BR CLOCK PORT WORK

BR and CLOCK as for legacy/oracle.py. CORPUS names a file that lists the trackers' issues.jsonl, one on a line, as for
corpus_check.py. For each tracker with a database, what `br` reads of it (the database with the files of its engine,
issues.jsonl, config.yaml and metadata.json) is copied into WORK, a new empty folder, where the copies stay. The trackers
are only read, and one whose files changed while they were copied is counted apart. Then, on the copies, with an empty
home folder:

- the port's decision against the rule, with what real SQLite reads of the same copy as its input: where they differ, the
  reader is wrong;
- where the port answers, `br list --json` with its database against the port: where they differ, or where `br` fails,
  the rule is wrong. A copy can catch the database in the middle of a write, so where `br` fails it runs again on a
  third copy of the same bytes;
- where the port refuses, `br` with its database against `br --no-db`: what the safe default costs;
- `comments add` to the first issue of the file, with the database and with `--no-db`, by each on a copy of its own: where the
  port answers, it has to say what `br` says and to leave the same issues.jsonl; and where both refuse, the same locks.

It prints counts only, since the trackers are private. Exit status 1 if the reader or the rule is wrong anywhere.
"""
import collections
import datetime
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

AHEAD = b"database here may hold"  # the port's refusal of DISC-022
SETUP = b"would read something here that the port doesn't"  # of DISC-020
SHUT = b"br can't open or make its database here"  # S13.7
NOW = "1790000000"  # as in legacy/oracle.py
SCHEMA, WITNESS = 19, "schema-19.contract-v19-typed-dependencies-exact-ddl-version-domain-cookie-fenced.cookie-"  # store.rt
QUIET = {"needs_flush": "false", "jsonl_unimported_source": "false", "jsonl_row_receipt_version": "1"}
DATE = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.(\d{1,9}))?(Z|z|[+-]\d\d:\d\d)\Z")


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
            version, cookie = (db.execute(f"pragma {name}").fetchone()[0] for name in ("user_version", "schema_version"))
            meta = dict(db.execute("select key, value from metadata"))
            dirty = db.execute("select count(*) from dirty_issues").fetchone()[0]
            columns = [row[1] for row in db.execute("pragma table_info(issues)")]
            path = "source_repo_path" if "source_repo_path" in columns else "null"
            rows = db.execute(f"select id, {path}, created_at, updated_at from issues").fetchall()
            said = db.execute("select id, issue_id, author, text, created_at from comments").fetchall()
        finally:
            db.close()
    except sqlite3.Error:
        return "refuse_unreadable"
    # br reads a path that is NULL or empty as none, and the port refuses one that isn't text.
    if any(not isinstance(row[0], str) or not (row[1] is None or isinstance(row[1], str)) for row in rows):
        return "refuse_unreadable"
    if version != SCHEMA or meta.get("runtime_schema_witness_v1") != f"{WITNESS}{cookie}":
        return "refuse_schema"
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
    keys, items = set(), []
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
        items.append(item)
    if not all((row[0], row[1] or None) in keys for row in rows):
        return "refuse_rows"
    # Its dates have to be the file's, as `br` writes them, and the comments those of the file, with the numbers of S5.6.
    dates = {}
    for item in items:
        created = stored(item.get("created_at"))
        updated = stored(item.get("updated_at"))
        if created and updated and updated[1] < created[1]:
            updated = created
        dates[item.get("id")] = (created and created[0], updated and updated[0])
    if any(dates.get(row[0]) != (row[2], row[3]) for row in rows):
        return "refuse_dates"
    said = [(number, issue, author, words, of_database(date)) for number, issue, author, words, date in said]
    return "answer" if sorted(said, key=repr) == sorted(numbered(items), key=repr) else "refuse_comments"


def of_database(date):
    """A comment's date of the database as `to_rfc3339` writes it: one of SQLite's own form, as `br` writes for a comment
    that it makes (CURRENT_TIMESTAMP) and reads as UTC, and any other as it is. Those of issues it writes in that form."""
    if isinstance(date, str) and re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", date):
        return f"{date[:10]}T{date[11:]}+00:00"
    return date


def stored(text):
    """The text that `br` writes for a date of the file (`to_rfc3339`), and the instant, or None: as store.rt's push_stored,
    from a reading of RFC 3339 of its own."""
    if not isinstance(text, str):
        return None
    m = DATE.match(text)
    if not m:
        return None
    year, month, day, hour, minute, second = (int(x) for x in m.groups()[:6])
    nanos = int((m.group(7) or "").ljust(9, "0"))
    zone = m.group(8)
    offset = 0 if zone in ("Z", "z") else (1 if zone[0] == "+" else -1) * (int(zone[1:3]) * 60 + int(zone[4:6]))
    try:
        when = datetime.datetime(year, month, day, hour, minute, second) - datetime.timedelta(minutes=offset)
    except (ValueError, OverflowError):
        return None
    digits = 0 if nanos == 0 else 3 if nanos % 1_000_000 == 0 else 6 if nanos % 1000 == 0 else 9
    fraction = f".{nanos // 10 ** (9 - digits):0{digits}d}" if digits else ""
    return when.strftime("%Y-%m-%dT%H:%M:%S") + fraction + "+00:00", (when, nanos)


def numbered(items):
    """The comments of the file as `br` imports them into a new database (S5.6): the file's numbers, in its order, but one
    that an earlier comment took, or that isn't positive, is the greatest so far and 1. A comment whose number its issue
    had before is left out."""
    out, used, most = [], set(), 0
    for item in items:
        seen = set()
        for comment in item.get("comments") or []:
            if not isinstance(comment, dict):
                continue
            number = comment.get("id")
            if repr(number) in seen:
                continue
            seen.add(repr(number))
            given = number if type(number) is int and number > 0 and number not in used else most + 1
            used.add(given)
            most = max(most, given)
            date = stored(comment.get("created_at"))
            out.append((given, item.get("id"), comment.get("author"), comment.get("text"), date and date[0]))
    return out


def run(command, place, env):
    try:
        done = subprocess.run(command, cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=300,
                              check=False)
    except subprocess.TimeoutExpired:
        return None, b"", b""
    return done.returncode, done.stdout, done.stderr


def first_id(jsonl):
    with open(jsonl, "rb") as f:
        for line in f:
            try:
                return json.loads(line)["id"]
            except (ValueError, KeyError, TypeError):
                pass
    return "none"


def left(place):
    """issues.jsonl after a write, and which locks are there: the database's and the file's by the folder's path."""
    with open(os.path.join(place, ".beads", "issues.jsonl"), "rb") as f:
        text = f.read()
    return text, sorted(name.rpartition("-")[0] or name for name in os.listdir(os.path.join(place, ".beads"))
                        if name == ".write.lock" or name.startswith((".br-db-write-", ".br-jsonl-write-")))


def written(folder, place, br, port, env, clock):
    """`comments add` by both, each on a copy of its own: what to count, and whether the port is wrong."""
    found = []
    for option in ([], ["--no-db"]):
        ends = []
        for who, command in (("br", [br]), ("port", [port, "--now", NOW])):
            copy = copied(folder, os.path.join(place, who + "".join(option)))
            more = {"LD_PRELOAD": clock, "FIXED_CLOCK": NOW} if who == "br" else {}
            done = run([*command, "comments", "add", first_id(os.path.join(copy, ".beads", "issues.jsonl")), "one more", "--json", *option],
                       copy, env | more)
            ends.append((done, left(copy)))
        (theirs, their_files), (mine, my_files) = ends
        what = "a write" + " with --no-db" * bool(option)
        if mine[0] == 0:
            wrong = theirs[0] != 0 or mine[1] != theirs[1] or my_files[0] != their_files[0]
            found.append((f"{what}: port answers, " + (f"WRONG: br ends with {theirs[0]}" if theirs[0] else "WRONG: br differs" if wrong else "as br does"),
                          wrong))
        elif theirs[0] == 0:
            found.append((f"{what}: port refuses, br answers", False))
        else:
            same = my_files == their_files
            found.append((f"{what}: both refuse, " + ("with the same files" if same else "with other locks"), False))
    return found


def main():
    if len(sys.argv) != 5 or "CORPUS" not in os.environ:
        sys.exit(__doc__)
    br, clock, port, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), sys.argv[4]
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
        if os.path.isfile(os.path.join(folder, "issues.jsonl")):
            for what, is_wrong in written(folder, os.path.join(work, str(number)), br, port, env, clock):
                counts[what] += 1
                wrong += is_wrong
        if mine[0] == 7 and SHUT in mine[2]:
            counts["port says that br can't open the database, and br " + ("fails" if theirs[0] else "ANSWERS")] += 1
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
