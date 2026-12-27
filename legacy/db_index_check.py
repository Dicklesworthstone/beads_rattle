"""Whether a write keeps the indexes that somebody else put into br's database, br against the port.

    python3 -I legacy/db_index_check.py BR PORT WORK

WORK is a new folder. For each index and each command both programs work on a tracker of their own, which br made in its place: a
copy would name another file in the engine's record of the database, and br doctor would call it foreign. Both have to end with the
same status, and leave the same schema and titles; the index has to answer for each row of its table, by SQLite's
integrity_check. The port may refuse with 7 where br answers, if it changes nothing: such pairs are counted, and named.
"""

import concurrent.futures
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import tempfile

INDEXES = {
    "title": "CREATE INDEX own ON issues(title)",
    "two columns": "CREATE INDEX own ON issues(status, title)",
    "descending": "CREATE INDEX own ON issues(priority DESC, title)",
    "nocase": "CREATE INDEX own ON issues(title COLLATE NOCASE)",
    "unique": "CREATE UNIQUE INDEX own ON issues(title)",
    "partial": "CREATE INDEX own ON issues(title) WHERE status = 'open'",
    "expression": "CREATE INDEX own ON issues(lower(title))",
    "comments": "CREATE INDEX own ON comments(author)",
    "labels": "CREATE INDEX own ON labels(label, issue_id)",
    "events": "CREATE INDEX own ON events(actor)",
}
COMMANDS = (  # a number stands for the id of the issue with that number
    ("list", "--json"),
    ("update", 1, "--title", "Changed"),
    ("create", "One more", "--labels", "new"),
    ("comments", "add", 2, "A word"),
    ("close", 2),
    ("delete", 3, "--force"),
)

br, port, work = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), pathlib.Path(sys.argv[3]).resolve()
work.mkdir()


def run(program, folder, *words):
    env = {"PATH": os.environ["PATH"], "HOME": str(work), "NO_COLOR": "1", "BD_ACTOR": "me"}
    done = subprocess.run([program, *words], cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def look(folder):
    """The schema, the titles and what SQLite says of the whole, from a copy: a reader must not take a checkpoint"""
    copy = pathlib.Path(tempfile.mkdtemp(prefix="look-", dir=folder))
    read = {name: (folder / ".beads" / name).read_bytes() for name in ("beads.db", "beads.db-wal") if (folder / ".beads" / name).exists()}
    for name, data in read.items():
        (copy / name).write_bytes(data)
    db = sqlite3.connect(copy / "beads.db")
    try:
        schema = sorted(row for row in db.execute("SELECT type, name, tbl_name, sql FROM sqlite_master"))
        titles = sorted(row for row in db.execute("SELECT title, status FROM issues"))
        sound = [row[0] for row in db.execute("PRAGMA integrity_check")]
    except sqlite3.DatabaseError as error:
        return [], [], [f"{error}: {({name: (len(data), data[:20]) for name, data in read.items()})}"]
    finally:
        db.close()
    return schema, titles, sound


def make(folder, index):
    folder.mkdir()
    status, _, err = run(br, folder, "init", "--prefix", "a")
    if status != 0:
        sys.exit(f"br init ends with {status}: {err.strip()[:300]}")
    ids = {}
    for number in range(1, 5):
        status, out, err = run(br, folder, "create", f"Issue {number}", "--labels", f"l{number}", "--json")
        if status != 0:
            sys.exit(f"br create ends with {status}: {err.strip()[:300]}")
        made = json.loads(out)
        ids[number] = (made[0] if isinstance(made, list) else made)["id"]
    run(br, folder, "comments", "add", ids[1], "First")
    db = sqlite3.connect(folder / ".beads/beads.db")
    db.execute(INDEXES[index])
    # br opens such a database only if its witness of the schema names the schema's present generation. Else each command ends with 6
    (cookie,) = db.execute("PRAGMA schema_version").fetchone()
    (witness,) = db.execute("SELECT value FROM metadata WHERE key = 'runtime_schema_witness_v1'").fetchone()
    db.execute("UPDATE metadata SET value = ? WHERE key = 'runtime_schema_witness_v1'",
               (f"{witness.rpartition('-')[0]}-{cookie}",))
    db.commit()
    db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    db.close()
    return ids


def tried(program, folder, index, command):
    ids = make(folder, index)
    before = look(folder)
    status, _, err = run(program, folder, *[ids.get(word, word) for word in command])
    after = look(folder)
    return status, before, after, err


def compare(job):
    number, index, command = job
    said = f"{index}: {' '.join(str(word) for word in command)}"
    theirs, _, wanted, _ = tried(br, work / f"{number}-br", index, command)
    ours, before, got, err = tried(port, work / f"{number}-port", index, command)
    if got[2] != ["ok"]:
        return "wrong", f"{said}: integrity_check says {got[2][:3]}"
    if not any(name == "own" for _, name, _, _ in got[0]):
        return "wrong", f"{said}: the index is gone"
    if ours == 7 and theirs != 7:
        if got[:2] != before[:2]:
            return "wrong", f"{said}: refused, and has changed the database"
        return "refused", f"{said}: br ends with {theirs}, the port refuses: {err.strip()[:160]}"
    if ours != theirs:
        return "wrong", f"{said}: br ends with {theirs}, the port with {ours}: {err.strip()[:160]}"
    if got[:2] != wanted[:2]:
        return "wrong", f"{said}: another schema or other titles than br's"
    return ("same" if ours == 0 else "failed alike"), f"{said}: both end with {ours}: {err.strip()[:160]}"


jobs = [(number, index, command) for number, (index, command) in enumerate((i, c) for i in INDEXES for c in COMMANDS)]
counts = {"same": 0, "failed alike": 0, "refused": 0, "wrong": 0}
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    for verdict, said in pool.map(compare, jobs):
        counts[verdict] += 1
        if verdict != "same":
            print(f"{verdict}: {said}")
print(json.dumps({"verdict": "PASS" if counts["wrong"] == 0 and counts["same"] else "FAIL", "pairs": len(jobs), **counts}))
sys.exit(0 if counts["wrong"] == 0 and counts["same"] else 1)
