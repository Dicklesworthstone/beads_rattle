#!/usr/bin/env python3
"""The shell's reader of `br`'s database (shell/src/store.rt, DISC-022), on copies of the real trackers.

    CORPUS=LIST python3 -I store_check.py BR CLOCK PORT WORK

BR and CLOCK as for legacy/oracle.py. CORPUS names a file that lists the trackers' issues.jsonl, one on a line, as for
corpus_check.py. For each tracker with a database, what `br` reads of it (the database with the files of its engine,
issues.jsonl, config.yaml and metadata.json) is copied into WORK, a new empty folder. The copies stay where something is
wrong, with what each write asked and what came back beside its copy, and the others go once their tracker is done, as all of
them together take 20 GB. The trackers are only read, and one whose files changed while they were copied is counted apart.
Then, on the copies, with an empty home folder:

- the port's decision against the rule of S13.3, for each command, with what real SQLite reads of the same copy as its input:
  where they differ, the reader is wrong. The rule asks SQLite whether the database is whole, and compares its tables, columns
  and indexes with those of a new one that BR makes. For a read it has BR import the file into a copy, where BR would, and looks
  whether each line met the row of its own id; for a write it compares the rows with those that BR stores when it imports the
  same file into a new database;
- where the port answers, `br` with its database against the port: where they differ, or where `br` fails, the rule is
  wrong. A copy can catch the database in the middle of a write, so where `br` fails on `list` it runs again on another
  copy of the same bytes. A `search` counts as DISC-017 if br's own query, run by real SQLite, gives the port's answer;
- where the port refuses `list`, `br` with its database against `br --no-db`: what the safe default costs;
- `comments add` to the first issue of the file, with the database and with `--no-db`, by each on a copy of its own: where the
  port answers, it has to say what `br` says and to leave the same issues.jsonl; and where both refuse, the same locks;
- in the same way an `update` that starts the first open issue of the file, a `close` of the first and of the last one, a `create`, a
  `dep add` between the two, a `dep remove` of the last link, a `reopen` of the last closed issue, an `update` of labels, one that checks
  a task and adds another where an open issue has a checklist, and `sync --status` and
  `sync --flush-only`, which have to leave the same beads.base.jsonl.

JOBS trackers at a time (4), each with up to six processes. A program that runs longer than LIMIT seconds (1800) is stopped. Of
`br` that says nothing about the port, and its copy may hold half an import then, so that question and the later ones on the
copy are UNCLEAR. So is one for which the port was stopped. It prints counts only, since the trackers are private. Exit status 1 if the reader or the rule is wrong
anywhere, or if something stayed unclear.
"""
import collections
import concurrent.futures
import datetime
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

AHEAD = b"database here may hold"  # the port's refusal of DISC-022
SETUP = b"would read something here that the port doesn't"  # of DISC-020
SHUT = b"br can't open or make its database here"  # S13.7
# With a fraction, as a real clock has one (most of legacy/oracle.py's cases have none), and after every date of a real tracker, since
# nothing can change before it was made: with an earlier clock both refused two of three questions that write.
NOW = "1800000000.123456789"
SCHEMA, WITNESS = 19, "schema-19.contract-v19-typed-dependencies-exact-ddl-version-domain-cookie-fenced.cookie-"  # store.rt
MIGRATED = 13  # below this `br` makes a new database from the file, or reads the file (S13.3.9)
LIMIT = int(os.environ.get("LIMIT", "1800"))
# The ids that `sync --flush-only` refuses for, which br collects in a HashSet: their order is new in each run (DISC-303), as in
# merge_check.py. An id may have dots (a child's), so the list goes to ". Run" (12-27: 786 of 802 such ids on a real tracker)
ABSENT = re.compile(rb"(absent from the database: )(.+?)(\. Run)")


def absent_sorted(out):
    """OUT with each list of ids absent from the database sorted, as no order of br's is the one."""
    return ABSENT.sub(lambda m: m.group(1) + b", ".join(sorted(m.group(2).split(b", "))) + m.group(3), out)


class Stopped(Exception):
    """`br` ran longer than LIMIT, so nobody knows what it makes of the file."""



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
    return [db, *(db + end for end in engine), "issues.jsonl", "beads.base.jsonl", "config.yaml",
            "metadata.json"]


def guards(folder):
    """The modes of the two files that guard the database, of those that are there."""
    main = os.path.join(folder, database(folder))
    return {main + end: os.stat(main + end).st_mode & 0o777 for end in ("-fsqlite-ns-gate", "-fsqlite-ns-use") if os.path.isfile(main + end)}


def is_loose(folder):
    """Whether one of them lets others do what the database itself doesn't: then a read of `br` imports nothing (S13.3.8). In a
    copy all have one group."""
    main = os.path.join(folder, database(folder))
    return any(mode & 0o77 & ~os.stat(main).st_mode for mode in guards(folder).values())


def is_index_remade(folder):
    """Whether br makes the index of the WAL anew before anything else (S13.7.5.1): there is none, it was never made, or it is another
    WAL's. One that names no WAL stays."""
    def read(end, count):
        path = os.path.join(folder, database(folder) + end)
        if not os.path.isfile(path):
            return b""
        with open(path, "rb") as f:
            return f.read(count)

    log, index = read("-wal", 32), read("-shm", 48)
    if len(log) < 32:
        return False
    if len(index) < 48 or index[12] != 1:
        return True
    size = int.from_bytes(index[14:16], sys.byteorder)
    is_its = (int.from_bytes(log[8:12], "big") == (65536 if size == 1 else size) and index[13] == log[3] & 1 and index[32:40] == log[16:24])
    return any(index[14:24] + index[32:40]) and not is_its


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


def schema(db):
    """What a database has: each table, index, view and trigger with its table, and the columns of each table with their types.
    Not the texts, which an older `br` wrote otherwise."""
    objects = db.execute("select type, name, tbl_name from sqlite_master order by 1, 2, 3").fetchall()
    return objects, [db.execute(f'pragma table_xinfo("{name}")').fetchall() for kind, name, _ in objects if kind == "table"]


def new_schema(br, clock, env, place):
    """That of a new database of this `br`, made at `place`."""
    os.makedirs(os.path.join(place, ".beads"))
    with open(os.path.join(place, ".beads", "issues.jsonl"), "w", encoding="utf-8") as f:
        f.write('{"id":"a-1","title":"A","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n')
    done = run([br, "list", "--json"], place, env | {"LD_PRELOAD": clock, "FIXED_CLOCK": NOW})
    if done[0] != 0:
        sys.exit(f"br can't make a database here: status {done[0]}")
    db = sqlite3.connect(os.path.join(place, ".beads", "beads.db"))
    try:
        return schema(db)
    finally:
        db.close()


def as_kept(value):
    """No text is NULL or empty: `br` prints neither."""
    return "" if value is None else value


def of_database(date):
    """A comment's date of the database as `to_rfc3339` writes it: one of SQLite's own form, as `br` writes for a comment
    that it makes (CURRENT_TIMESTAMP) and reads as UTC, and any other as it is. Those of issues it writes in that form."""
    if isinstance(date, str) and re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", date):
        return f"{date[:10]}T{date[11:]}+00:00"
    return date


def linked(rows):
    """The links as a set, and in the order of the rows those of one issue to one target, and each issue's parents."""
    order = collections.defaultdict(list)
    for row in rows:
        order[row[0], row[1]].append(row)
        if row[2] == "parent-child":
            order[row[0]].append(row)
    return order


def held(db):
    """What the commands read of a database, by the kind of command that reads it."""
    done = {row[0] for row in db.execute("select id from issues where status in ('closed', 'tombstone')")}
    db.row_factory = sqlite3.Row
    issues = {row["id"]: {name: as_kept(row[name]) for name in row.keys() if name != "content_hash"}
              for row in db.execute("select * from issues")}
    db.row_factory = None
    both = {
        "issues": {key: {name: value for name, value in row.items() if name != "source_repo_path"} for key, row in issues.items()},
        "labels": sorted(db.execute("select issue_id, label from labels")),
        "links": linked(db.execute("select issue_id, depends_on_id, type, created_at, created_by, metadata, thread_id "
                                   "from dependencies order by rowid")),
        "comments": sorted((*row[:4], of_database(row[4])) for row in db.execute(
            "select id, issue_id, author, text, created_at from comments"))}
    return both, {
        "read": {"paths": {key: row.get("source_repo_path") for key, row in issues.items()}},
        "waits": {"cache": sorted(row for row in db.execute("select issue_id, blocked_by from blocked_issues_cache") if row[0] not in done)},
        "write": {"policy": sorted((row[0], row[1], row[2] or "[]") for row in db.execute(
            "select issue_id, bypass_reason, policy_gates_fired from close_metadata where bypassed_policy <> 0"))}}


def is_prefix_unusable(db):
    """Whether `config` has a prefix of new ids of which `br` leaves nothing (S13.1.1)."""
    for key, value in db.execute("select key, value from config"):
        if key.lower().replace("-", "_") in ("issue_prefix", "prefix"):
            if not re.sub(r"[^A-Za-z0-9_\-.:#]", "", value)[:64].rstrip("_-.:#"):
                return True
    return False


def moment(date):
    """A date that compares as its moment does."""
    at, _, rest = of_database(date).partition(".")
    nanos = re.match(r"\d*", rest).group()
    at = datetime.datetime.fromisoformat((at if not rest else at + rest[len(nanos):]).replace("Z", "+00:00"))
    return at.astimezone(datetime.timezone.utc), nanos.ljust(9, "0")


def made(path):
    """When each issue of a database was made, by its id, and which has which `external_ref`."""
    db = sqlite3.connect(path, timeout=5)
    try:
        rows = db.execute("select id, created_at, external_ref from issues").fetchall()
        return {row[0]: moment(row[1]) for row in rows}, {row[2]: row[0] for row in rows if row[2]}
    finally:
        db.close()


def met(path, text, new):
    """"answer" if an import of the file `text` into the database at `path` finds each issue by its id, or none, and else why
    not. `new` is such a database after `br` has imported the file, or None where `br` failed (S13.3.10)."""
    if new is None:
        return "refuse_import"
    (before, references), (after, _) = made(path), made(new)
    lines = [json.loads(line) for line in text.splitlines() if line.strip()]
    lines = [line for line in lines if not line.get("ephemeral") and "-wisp-" not in line["id"]]
    if any(references.get(line.get("external_ref"), line["id"]) != line["id"] for line in lines):
        return "refuse_reference"
    if set(after) != set(before) | {line["id"] for line in lines}:
        return "refuse_other_row"
    # With the same `external_ref` it is the same issue, whenever it was made.
    known = {line["id"] for line in lines if line.get("external_ref") in references}
    return "refuse_displaced" if any(after[one] != at for one, at in before.items() if one not in known) else "answer"


def renewed(db, text):
    """"answer" if `br` makes a new database from the file `text` in the place of this one, whose schema is below MIGRATED, and else
    why the port has to refuse (S13.3.9): the file has each issue as a tombstone, or not older while no change of it waits."""
    if text is None:
        return "refuse_schema"
    tables = {row[0] for row in db.execute("select name from sqlite_master where type = 'table'")}
    if "issues" not in tables:
        return "refuse_schema"
    try:
        lines = [json.loads(line) for line in text.splitlines() if line.strip()]
        file = {line["id"]: (line.get("status") == "tombstone", moment(line["updated_at"])) for line in lines}
        if len(file) != len(lines):
            return "refuse_import"
        waiting = {row[0] for row in db.execute("select issue_id from dirty_issues")} if "dirty_issues" in tables else None
        rows = {row[0]: moment(row[1]) for row in db.execute("select id, updated_at from issues")}
    except (ValueError, KeyError, TypeError, AttributeError):
        return "refuse_unreadable"
    for table in ("labels", "dependencies", "comments"):
        if table in tables and any(row[0] not in rows for row in db.execute(f"select issue_id from {table}")):
            return "refuse_orphan"
    for one, at in rows.items():
        if one not in file:
            return "refuse_only_here"
        is_tombstone, there = file[one]
        if not is_tombstone and (waiting is None or one in waiting or there < at):
            return "refuse_newer_here"
    return "answer"


def beside(after, new, text):
    """"answer" if a comment goes as with the file alone, once `br` has imported the file `text` into the database at `after`, and
    else why the port has to refuse (S13.3.11). `new` is a database that `br` has made of the file alone."""
    found = []
    for path in (after, new):
        db = sqlite3.connect(path, timeout=5)
        try:
            both, each = held(db)
            most = max(db.execute("select max(seq) from sqlite_sequence where name = 'comments'").fetchone()[0] or 0,
                       db.execute("select max(id) from comments").fetchone()[0] or 0)
        finally:
            db.close()
        found.append((both, each["write"]["policy"], most))
    (both, policy, most), (new_both, new_policy, new_most) = found
    ids = set(new_both["issues"])
    if any(row["status"] == "tombstone" for one, row in both["issues"].items() if one not in ids):
        return "refuse_tombstone_here"
    ours = {
        "issues": {one: row for one, row in both["issues"].items() if one in ids},
        "labels": [row for row in both["labels"] if row[0] in ids],
        "links": {key: rows for key, rows in both["links"].items() if (key[0] if isinstance(key, tuple) else key) in ids},
        "comments": [row for row in both["comments"] if row[1] in ids]}
    for name, value in ours.items():
        if value != new_both[name]:
            return f"refuse_kept_{name}"
    if [row for row in policy if row[0] in ids] != new_policy:
        return "refuse_kept_policy"
    if most > new_most:
        return "refuse_counter"
    return "answer" if is_settled(text) else "refuse_unsettled"


def expected(folder, own, imported, merged):
    """The rule of S13.3, on what SQLite reads: for a "read", for "waits" (`ready` and `blocked`), for "show" and for a "write",
    "answer" or why the port has to refuse, or "unsure" for `waits` where only `br`'s answer can tell whether its table of who
    waits is up to date. `own` is the schema of a new database, `imported` makes a new one of the tracker's file by `br`, and
    `merged` has `br` import that file into a copy of this one; both give its path, or None where `br` doesn't take the file."""
    def all_of(why):
        return dict.fromkeys(("read", "waits", "show", "write"), why)

    def reads(why, waits=None):
        return {"read": why, "waits": waits or why, "show": why}

    path = os.path.join(folder, database(folder))
    if not os.path.isfile(path):
        return all_of("answer")
    try:
        with open(os.path.join(folder, "issues.jsonl"), "rb") as f:
            text = f.read()
    except OSError:
        text = None
    is_remade = is_index_remade(folder)  # before SQLite makes one
    try:
        db = sqlite3.connect(path, timeout=5)
        try:
            version, cookie = (db.execute(f"pragma {name}").fetchone()[0] for name in ("user_version", "schema_version"))
            if version == SCHEMA:
                if schema(db) != own:
                    return all_of("refuse_other_schema")
                if db.execute("pragma integrity_check(1)").fetchall() != [("ok",)]:
                    return all_of("refuse_damaged")
            if version != SCHEMA and is_remade:  # br checks the whole old database then, whose indexes the port doesn't know
                return all_of("refuse_index")
            if version < MIGRATED:
                read = "refuse_loose" if is_loose(folder) else "answer"  # br can't make the new database there
                return all_of("refuse_loose" if is_loose(folder) else renewed(db, text)) | {"read": read, "waits": read}
            meta = dict(db.execute("select key, value from metadata"))
            if version != SCHEMA or meta.get("runtime_schema_witness_v1") != f"{WITNESS}{cookie}":
                return all_of("refuse_schema")
            is_dirty = db.execute("select count(*) from dirty_issues").fetchone()[0] > 0
            both, each = held(db)
            counter = (db.execute("select max(seq) from sqlite_sequence where name = 'comments'").fetchone()[0] or 0,
                       db.execute("select max(id) from comments").fetchone()[0] or 0)
            unusable = is_prefix_unusable(db)
        finally:
            db.close()
    except sqlite3.Error:
        return all_of("refuse_unreadable")
    if any(key.startswith("sync_merge_pending") for key in meta):
        return all_of("refuse_merging")
    if unusable:
        return all_of("refuse_prefix")
    # A read of `br` imports the file first, unless it is as the database last saw it, or the database has something newer, or
    # its guards are open to others.
    is_newer = is_dirty or meta.get("needs_flush") == "true"
    is_same = text is not None and meta.get("jsonl_content_hash") == file_hash(text) and meta.get("jsonl_unimported_source") != "true"
    if text is None or is_newer or is_loose(folder) or is_same and meta.get("jsonl_row_receipt_version") == "1":
        read = reads("answer", "answer" if meta.get("blocked_cache_state") == "stale" else "unsure")
    else:
        after = merged()
        read = reads(met(path, text, after))
    if is_newer or text is None:
        return read | {"write": "refuse_dirty" if is_dirty else "refuse_pending" if is_newer else "refuse_hash"}
    if not is_same or meta.get("jsonl_row_receipt_version", "1") != "1":
        if is_loose(folder):  # a write closes the guards first, and imports then
            after = merged()
        why = met(path, text, after)
        if why != "answer":
            return read | {"write": why}
        new = imported()
        return read | {"write": beside(after, new, text) if new else "refuse_import"}
    # For a write, what is left has to be what `br` makes of the file. That takes it minutes on the largest.
    new = imported()
    if new is None:
        return read | {"write": "refuse_import"}
    db = sqlite3.connect(new)
    try:
        new_both, new_each = held(db)
    finally:
        db.close()
    for name, value in both.items():
        if value != new_both[name]:
            return read | {"write": f"refuse_{name}"}
    if read["waits"] == "unsure":
        read["waits"] = "answer" if each["waits"] == new_each["waits"] else "refuse_cache"
    other = [name for name, value in each["write"].items() if value != new_each["write"][name]]
    rule = read | {"write": f"refuse_{other[0]}" if other else "answer"}
    if rule["write"] == "answer" and counter[0] > counter[1]:
        rule["write"] = "refuse_counter"
    # Without the receipt `br` imports the file again before the write, and stores the hashes of its lines anew. If that import
    # finds a line otherwise than it is stored, the next write exports all issues, or none.
    if rule["write"] == "answer" and meta.get("jsonl_row_receipt_version") == "1" and meta.get("jsonl_row_hashes") != hashes(text, both["issues"]):
        rule["write"] = "refuse_hashes"
    if rule["write"] == "answer" and "jsonl_row_receipt_version" not in meta and not is_settled(text):
        rule["write"] = "refuse_unsettled"
    return rule


def is_settled(text):
    """Whether each link of an issue that an import stores has its issue there: it leaves out the ephemeral ones."""
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    rows = [row for row in rows if not row.get("ephemeral") and "-wisp-" not in row["id"]]
    ids = {row["id"] for row in rows}
    return all(one["depends_on_id"] in ids for row in rows for one in row.get("dependencies") or [])


def hashes(text, issues):
    """`jsonl_row_hashes` as `br` writes it: each issue's id with the digest of its line, in the order of the ids."""
    lines = {}
    for line in text.split(b"\n"):
        line = line.strip(b" \t\n\x0c\r")
        if line:
            lines[json.loads(line)["id"]] = hashlib.sha256(line).hexdigest()
    return json.dumps({key: lines[key] for key in sorted(lines) if key in issues}, separators=(",", ":"), ensure_ascii=False)


def run(command, place, env):
    """The status, None if it was stopped, and what it printed."""
    try:
        done = subprocess.run(command, cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=LIMIT,
                              check=False)
    except subprocess.TimeoutExpired:
        return None, b"", b""
    return done.returncode, done.stdout, done.stderr


def some_ids(jsonl):
    """The first issue of the file, the first and the last that is open, the last that is closed, the two ends of the last link, and the
    last open one that has a task to check."""
    first, living, closed, link, tasked = None, [], None, None, None
    with open(jsonl, "rb") as f:
        for line in f:
            try:
                row = json.loads(line)
                first = first or row["id"]
                living += [row["id"]] * (row.get("status") == "open")
                closed = row["id"] if row.get("status") == "closed" else closed
                tasked = row["id"] if row.get("status") == "open" and "- [ ] " in (row.get("acceptance_criteria") or "") else tasked
                for one in row.get("dependencies") or []:
                    link = (row["id"], one["depends_on_id"])
            except (ValueError, KeyError, TypeError, AttributeError):
                pass
    first = first or "none"
    return first, *([living[0], living[-1]] if living else [first, first]), closed or first, link or (first, first), tasked


def anywhere(place, text):
    """This text as it would be in any other folder: `create` writes the folder's name and its path. And the random name of br's
    private snapshot, which a refusal names, and which differs from run to run of br too (S40.9; 12-27, 7 answers on one tracker)."""
    return re.sub(rb"(/\.tmp)[A-Za-z0-9]{6}(/snapshot\.db)", rb"\1<random>\2", text.replace(
        b'"source_repo":' + json.dumps(os.path.basename(place)).encode(), b'"source_repo":"<name>"').replace(place.encode(), b"<folder>"))


def left(place):
    """issues.jsonl and beads.base.jsonl after a command, and which locks are there: the database's and the file's by the folder's path."""
    texts = []
    for name in ("issues.jsonl", "beads.base.jsonl"):
        path = os.path.join(place, ".beads", name)
        texts.append(anywhere(place, pathlib.Path(path).read_bytes()) if os.path.isfile(path) else None)
    return texts, sorted(name.rpartition("-")[0] or name for name in os.listdir(os.path.join(place, ".beads"))
                         if name == ".write.lock" or name.startswith((".br-db-write-", ".br-jsonl-write-")))


def written(folder, place, br, port, env, clock):
    """Commands that write a file or a lock, by both, each on a copy of its own: what to count, and whether the port is wrong."""
    first, living, last, closed, link, tasked = some_ids(os.path.join(folder, "issues.jsonl"))
    add = ["comments", "add", first, "one more"]
    ask = {"a write": add, "a write with --no-db": [*add, "--no-db"], "sync --status": ["sync", "--status"],
           "sync --flush-only": ["sync", "--flush-only"], "update": ["update", living, "--status", "in_progress", "--append-notes", "one more"],
           "close": ["close", living, "--reason", "one more"], "close --suggest-next": ["close", last, "--suggest-next"],
           "close with --no-db": ["close", last, "--no-db"],
           "create": ["create", "One more", "--type", "bug", "--labels", "b,a", "--description", "text"],
           "create --parent": ["create", "One more", "--parent", living, "--deps", f"related:{last}"] if living != last else ["create", "One more"],
           "create with --no-db": ["create", "One more", "--slug", "one more", "--no-db"],
           "dep add": ["dep", "add", last, living], "dep add with --no-db": ["dep", "add", living, last, "--type", "related", "--no-db"],
           "dep remove": ["dep", "remove", *link], "dep remove with --no-db": ["dep", "remove", *link, "--no-db"],
           "reopen": ["reopen", closed, "--reason", "one more"], "reopen with --no-db": ["reopen", closed, "--no-db"],
           "update of labels": ["update", living, "--add-label", "one-more", "--remove-label", "bug"]}
    if tasked:
        ask["update of tasks"] = ["update", tasked, "--check-acceptance", "1", "--add-acceptance", "one more"]

    def one(task):
        what, who = task
        base = os.path.join(place, f"{who}-{what.replace(' ', '-')}")
        # The same name for both: without a prefix in the configuration `create --no-db` makes one of the folder's name (12-31: five trackers)
        copy = copied(folder, os.path.join(base, "tracker"))
        command, more = ([br], {"LD_PRELOAD": clock, "FIXED_CLOCK": NOW}) if who == "br" else ([port, "--now", NOW], {})
        status, out, errors = run([*command, *ask[what], "--json"], copy, env | more)
        # Beside the copy, which stays only where something is wrong: what was asked, and what came back. It holds the tracker's words, so
        # it isn't printed. 12-27: on one tracker 7 such answers of br differed in each run of the whole check, and in none of three alone
        with open(base + ".asked", "wb") as f:
            f.write(b" ".join(word.encode() for word in [*ask[what], "--json"]) + f"\nexit {status}\n".encode())
        for end, text in ((".out", out), (".err", errors)):
            with open(base + end, "wb") as f:
                f.write(text)
        return (status, anywhere(copy, out), errors), left(copy)

    # Side by side, since `br` takes minutes for each on the largest trackers.
    tasks = [(what, who) for what in ask for who in ("br", "port")]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        ends = dict(zip(tasks, pool.map(one, tasks)))
    found = []
    for what in ask:
        (theirs, their_files), (mine, my_files) = ends[what, "br"], ends[what, "port"]
        if theirs[0] is None:
            found.append((f"{what}: UNCLEAR: br was stopped", True))
        elif mine[0] is None:
            found.append((f"{what}: UNCLEAR: the port was stopped", True))
        elif mine[0] != 7:
            wrong = theirs[0] != mine[0] or mine[1] != theirs[1] or my_files[0] != their_files[0]
            if wrong and theirs[0] == mine[0] and my_files[0] == their_files[0] and absent_sorted(mine[1]) == absent_sorted(theirs[1]):
                # 12-27: three real trackers, where `sync --flush-only` named the same ids in another order
                found.append((f"{what}: port answers, as br does but for the order of br's HashSet (DISC-303)", False))
                continue
            found.append((f"{what}: port answers, " + (f"WRONG: br ends with {theirs[0]}" if theirs[0] != mine[0]
                          else "WRONG: br differs" if wrong else "as br does"), wrong))
        elif theirs[0] == 0:
            found.append((f"{what}: port refuses, br answers", False))
        else:
            only = [sorted(set(some[1]) - set(other[1])) for some, other in ((their_files, my_files), (my_files, their_files))]
            found.append((f"{what}: both refuse, " + (
                "with the same files" if my_files == their_files else "WRONG: with another file" if my_files[0] != their_files[0]
                else f"with other locks: br alone has {only[0]}, the port {only[1]}"), my_files[0] != their_files[0]))
    return found


def questions(jsonl):
    """What to ask, by the kind of command: the issues of `show` have the most links, comments and labels."""
    rows = []
    with open(jsonl, "rb") as f:
        for line in f:
            try:
                row = json.loads(line)
                rows += [row] * isinstance(row["id"], str)
            except (ValueError, KeyError, TypeError):
                pass
    rows.sort(key=lambda row: -3 * len(row.get("dependencies") or []) - len(row.get("comments") or []) - len(row.get("labels") or []))
    ids = [row["id"] for row in rows[:6] + rows[6::max(1, len(rows) // 6)]]
    said = [row["id"] for row in rows if row.get("comments")][:2]
    reads = [["list"], ["list", "--all", "--limit", "0"], ["dep", "cycles"], ["search", "test"]]
    reads += [["comments", one] for one in said]
    return {"read": reads, "waits": [["ready"], ["blocked"], ["ready", "--limit", "0"]], "show": [["show", *ids]] * bool(ids)}


def main():
    if len(sys.argv) != 5 or "CORPUS" not in os.environ:
        sys.exit(__doc__)
    br, clock, port, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), sys.argv[4]
    if not os.path.isdir(work) or os.listdir(work):
        sys.exit("WORK has to be an empty folder")
    spec = importlib.util.spec_from_file_location("corpus_check", pathlib.Path(__file__).with_name("corpus_check.py"))
    corpus_check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(corpus_check)
    home = tempfile.mkdtemp(prefix="home-", dir=work)
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    with open(os.environ["CORPUS"], encoding="utf-8") as f:
        corpus = f.read().split()
    # The largest first, so that no long one is left for the end.
    corpus.sort(key=lambda path: os.path.getsize(path) if os.path.isfile(path) else 0, reverse=True)
    own = new_schema(br, clock, env, os.path.join(work, "new"))

    def compared(place, words, mine, before, folder):
        """What `br` says of the port's answer to one question, and whether the port is wrong."""
        name = " ".join(word for word in words if word in ("dep", "cycles", "search", "show", "comments", "list", "ready", "blocked"))
        if mine[0] is None:
            return f"{name}: UNCLEAR: the port was stopped", True

        theirs = run([br, *words, "--json"], place, env)
        if theirs[0] is None:
            return f"{name}: UNCLEAR: br was stopped", True
        if theirs[0] not in (0, mine[0]) and words == ["list"]:
            # A copy can catch the database in the middle of a write: br once more, on a new copy of the same bytes.
            again = copied(folder, place + "-again")
            if digest(folder) == before:
                theirs = run([br, *words, "--json"], again, env)
        if theirs[:2] == mine[:2]:
            return f"{name}: port answers, as br does", False
        if theirs[0] != mine[0]:
            return f"{name}: RULE WRONG: port answers, br ends with {theirs[0]}", True
        if words[0] == "search" and database(os.path.join(place, ".beads")) == "beads.db":
            db = sqlite3.connect(f"file:{place}/.beads/beads.db?mode=ro", uri=True)
            version = db.execute("pragma user_version").fetchone()[0]
            db.close()
            # Below that version `br` answered from the file, and so its query has to be asked of what it makes of the file. So too
            # where `br` said that it reads the file instead, beside an older schema whose upgrade its audit refused (12-27: a real
            # tracker on schema 16 with issues only in its database, where this asked the database, and DISC-017 went unseen)
            reads_file = version < MIGRATED or b"reads issues.jsonl directly instead" in theirs[2]
            if reads_file and imported(place, place + "-imported"):
                place += "-imported"
            if corpus_check.by_br_query(pathlib.Path(place), [*words, "--json"], br, env, mine[1]):
                return f"{name}: port answers, as br's own query does by SQLite (DISC-017)", False
        return f"{name}: RULE WRONG: port answers, br differs", True

    def imported(source, place):
        """The path of a new database in `place`, which `br` makes of the file and the configuration of `source` alone.
        `ready` has it work out who waits, too."""
        os.makedirs(os.path.join(place, ".beads"))
        for name in ("issues.jsonl", "config.yaml", "metadata.json"):
            if os.path.isfile(os.path.join(source, ".beads", name)):
                shutil.copy2(os.path.join(source, ".beads", name), os.path.join(place, ".beads", name))
        done = run([br, "ready", "--json"], place, env)
        if done[0] is None:
            raise Stopped
        return os.path.join(place, ".beads", database(os.path.join(place, ".beads"))) if done[0] == 0 else None

    def merged(source, place):
        """That of a copy of the tracker in `source` at `place`, after `br` has imported its file, which it does with closed guards."""
        folder = os.path.join(copied(os.path.join(source, ".beads"), place), ".beads")
        for path in guards(folder):
            os.chmod(path, 0o600)
        done = run([br, "list", "--json"], place, env)
        if done[0] is None:
            raise Stopped
        return os.path.join(folder, database(folder)) if done[0] == 0 else None

    def looked_at(task):
        """The same as `looked`, whose copies stay under the tracker's number if something is wrong."""
        number, jsonl = task
        with tempfile.TemporaryDirectory(prefix=f"{number}-", dir=work, ignore_cleanup_errors=True) as at:
            counts, wrong = looked(number, jsonl, at)
            if wrong:
                os.rename(at, os.path.join(work, str(number)))
        return counts, wrong

    def looked(number, jsonl, at):
        """What to count for one tracker, and how often something is wrong there, on copies in `at`."""
        counts, wrong = collections.Counter(), 0
        folder = os.path.dirname(jsonl)
        if not os.path.isfile(os.path.join(folder, database(folder))):
            return counts, wrong
        counts["databases"] += 1
        before = digest(folder)
        places = {copy: copied(folder, os.path.join(at, copy)) for copy in ("ours", "ours-read", "ours-waits", "ours-show", "read", "waits", "show", "cost")}
        if digest(folder) != before:
            counts["changed meanwhile"] += 1
            return counts, wrong

        # Each program has a copy for each kind of question, and answers there one after the other: the first command closes guards that were
        # open to others and imports nothing, and the next one imports. `ours` has only the rule's reader, SQLite, which may move the WAL into
        # the database on closing it. (Until 12-31 the port had one copy for all kinds, and `br` got the guards as the port had left them: two
        # trackers of 130 then looked as if the port's first `list` were wrong, and asked alone both said the same)
        ask = questions(os.path.join(places["ours"], ".beads", "issues.jsonl"))
        mine = {how: [run([port, *words, "--json"], places["ours-" + how], env) for words in ask[how]] for how in ask}
        first = mine["read"][0]
        if first[0] == 7 and SETUP in first[2]:
            counts["port refuses the setup (DISC-020)"] += 1
            return counts, wrong
        def asked(how):
            """What `br` says where the port answers, on the copy for this kind, one question after the other."""
            out, is_stopped = [], False
            for words, one in zip(ask[how], mine[how]):
                if one[0] == 7:
                    out.append(None)
                elif is_stopped:
                    out.append((f"{words[0]}: UNCLEAR: br was stopped on this copy before", True))
                else:
                    out.append(compared(places[how], words, one, before, folder))
                    is_stopped = "UNCLEAR: br" in out[-1][0]
            return out

        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            ruled = pool.submit(expected, os.path.join(places["ours"], ".beads"), own,
                                lambda: imported(places["ours"], os.path.join(at, "imported")),
                                lambda: merged(places["ours"], os.path.join(at, "merged")))
            writes = pool.submit(written, os.path.join(places["cost"], ".beads"), at, br, port, env, clock)
            theirs = {how: pool.submit(asked, how) for how in ask}
            writes, theirs = writes.result(), {how: one.result() for how, one in theirs.items()}
            try:
                rule = ruled.result()
            except Stopped:
                rule = dict.fromkeys((*ask, "write"), "unclear")
        found = []
        if "unclear" in rule.values():
            found.append(("the rule: UNCLEAR: br was stopped", True))
        for how in ask:
            for words, one, other in zip(ask[how], mine[how], theirs[how]):
                if other:
                    found.append(other)
                    if rule[how] not in ("answer", "unsure", "unclear"):
                        # The rule is S13.3.9's as it was written, before S39.6 and S42.9 had the port answer beside schemas 13 to 18
                        # and where br reads the file instead: where the port's answer is br's, the rule is out of date there, and
                        # not the port (12-27: 54 of 55 such lines on join-99's real trackers; the 55th differed from br, DISC-017)
                        found.append((f"{words[0]}: READER WRONG: port answers, rule says {rule[how]}", True) if other[1] else
                                     (f"{words[0]}: port answers as br does, where the rule of S13.3.9 says {rule[how]}", False))
                elif AHEAD in one[2]:
                    found.append((f"{words[0]}: port refuses, " + {
                        "answer": "where the rule answers", "unsure": "where the rule is unsure", "unclear": "where the rule is unclear"}.get(
                        rule[how], "as the rule"), False))
                else:
                    found.append((f"{words[0]}: port refuses for another reason", False))
        for what, is_wrong in writes:
            found.append((what, is_wrong))
            if what.startswith("a write: port answers") and rule["write"] not in ("answer", "unclear"):
                found.append((f"a write: READER WRONG: port answers, rule says {rule['write']}", True) if is_wrong else
                             (f"a write: port answers as br does, where the rule of S13.3.9 says {rule['write']}", False))
            elif what.startswith("a write: port refuses, br answers") and rule["write"] == "answer":
                found.append(("a write: port refuses where the rule answers", False))
        for how, why in rule.items():
            found.append((f"rule for {how}: {why}", False))
        if first[0] == 7:
            alone, with_it = (run([br, *option, "list", "--json"], places["cost"], env) for option in (["--no-db"], []))
            if SHUT in first[2]:
                found.append(("port says that br can't open the database, and br " + ("fails" if with_it[0] else "ANSWERS"), False))
            elif with_it[0] != 0 or alone[0] != 0:
                found.append((f"where the port refuses list, br fails: with its database {with_it[0]}, with --no-db {alone[0]}", False))
            else:
                found.append(("where the port refuses list, br answers " + ("as from the file" if with_it[1] == alone[1] else "otherwise"), False))
        for what, is_wrong in found:
            counts[what] += 1
            wrong += is_wrong
            if is_wrong:
                print(f"tracker {number}: {what}", flush=True)
        return counts, wrong

    counts, wrong = collections.Counter(), 0
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
        for some, bad in pool.map(looked_at, enumerate(corpus)):
            counts += some
            wrong += bad
    print(json.dumps(dict(sorted(counts.items())), indent=1))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
