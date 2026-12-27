"""Whether the trees of the database that the port writes are whole at every size, by SQLite and by br.

    python3 -I legacy/db_tree_check.py BR PORT WORK

WORK is a new folder, best in a file system in memory, since most of the time is waiting for a disk. br makes one tracker there, and each size gets a copy of it, whose history SQLite fills with that many rows. Then the
port changes the issue's title, which writes every tree of the database anew. After that SQLite has to find the database whole, and to
read the same rows by the table and by the index over them. For some sizes br has to read and write there too.

A tree has another shape where a page is just full, and only a few of all sizes come to that: a real tracker did, and no case. Entries of
about 900 bytes put four on a page, so that all sizes up to a tree of five levels take seconds. A table's inner pages hold no texts, so the
sizes for them are those around one and two full pages of the greatest row numbers.

Prints each size at which something is wrong, and a JSON line last. Exit status 1 if there is one.
"""
import concurrent.futures
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys

br, port, work = (os.path.abspath(word) for word in sys.argv[1:4])
work = pathlib.Path(work)
work.mkdir()
home = work / "home"
home.mkdir()
GREAT = 2**62  # its varint has nine bytes: 272 children fill an inner page of a table
JOBS = max(4, min(24, (os.cpu_count() or 8) // 3))
# How many rows, how long each text is, and the number of the first row
SIZES = [(count, 900, 10) for count in range(1, 420)] + [(count, 180, 10) for count in range(1, 2600, 13)]
SIZES += [(count, 3500, GREAT) for start in (272, 544) for count in range(start - 4, start + 6)]


def run(program, folder, *words):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "BD_ACTOR": "me", "NO_COLOR": "1", "TZ": "UTC"}
    done = subprocess.run([program, *words], cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False, timeout=300)
    return done.returncode, done.stdout, done.stderr


def rows(folder):
    """The history as the table has it and as the index has it, and what SQLite finds wrong with the database"""
    with sqlite3.connect(folder / ".beads/beads.db") as db:
        try:
            found = [db.execute(f"SELECT id, comment FROM events {way} WHERE comment > '' ORDER BY {order}").fetchall()
                     for way, order in (("NOT INDEXED", "id"), ("INDEXED BY own", "comment"))]
            return found[0], sorted(found[1]), [row[0] for row in db.execute("PRAGMA integrity_check(3)")]
        except sqlite3.DatabaseError as error:
            return [], [], [str(error)]


def filled(name, count, length, first):
    folder = work / name
    shutil.copytree(work / "first", folder)
    db = sqlite3.connect(folder / ".beads/beads.db")
    db.execute("CREATE INDEX own ON events(comment)")
    db.executemany("INSERT INTO events(id, issue_id, event_type, actor, comment, created_at) VALUES (?, ?, 'commented', 'me', ?, '2026-01-01T00:00:00Z')",
                   ((first + number, issue, f"{number * 7919 % 100003:06}".ljust(length, "x")) for number in range(count)))
    # br opens such a database only if its witness of the schema names the schema's present generation
    (cookie,) = db.execute("PRAGMA schema_version").fetchone()
    (witness,) = db.execute("SELECT value FROM metadata WHERE key = 'runtime_schema_witness_v1'").fetchone()
    db.execute("UPDATE metadata SET value = ? WHERE key = 'runtime_schema_witness_v1'", (f"{witness.rpartition('-')[0]}-{cookie}",))
    db.commit()
    db.close()
    return folder


def look(size):
    count, length, first = size
    name = f"{count}-{length}-{'great' if first == GREAT else 'small'}"
    folder = filled(name, count, length, first)
    before, _, _ = rows(folder)
    status, _, err = run(port, folder, "update", issue, "--title", "Changed")
    if status != 0:
        return f"{name}: the port ends with {status}: {err.strip()[:200]}"
    by_table, by_index, whole = rows(folder)
    if whole != ["ok"]:
        return f"{name}: SQLite says {whole}"
    # The write has a row of its own in the history
    if by_index != by_table or not set(before) <= set(by_table) or len(by_table) - len(before) not in (0, 1):
        return f"{name}: {len(before)} rows before, and after it {len(by_table)} by the table and {len(by_index)} by the index"
    if count % 29 == 0 or first == GREAT:
        for words in (("comments", "add", issue, "One more"), ("list", "--json")):
            status, _, err = run(br, folder, *words)
            if status != 0:
                return f"{name}: br {words[0]} ends with {status}: {err.strip()[:200]}"
        if rows(folder)[2] != ["ok"]:
            return f"{name}: SQLite says {rows(folder)[2]} after br's own write"
    shutil.rmtree(folder)
    return None


(work / "first").mkdir()
for command in (("init", "--prefix", "a"), ("create", "One", "--json")):
    ended, said, told = run(br, work / "first", *command)
    if ended != 0:
        sys.exit(f"br {command[0]} ends with {ended}: {told.strip()[:300]}")
made = json.loads(said)
issue = (made[0] if isinstance(made, list) else made)["id"]
with sqlite3.connect(work / "first/.beads/beads.db") as start:
    start.execute("PRAGMA wal_checkpoint(TRUNCATE)")
with concurrent.futures.ThreadPoolExecutor(JOBS) as pool:
    wrong = [one for one in pool.map(look, SIZES) if one]
for one in wrong:
    print(one)
print(json.dumps({"verdict": "FAIL" if wrong else "PASS", "sizes": len(SIZES), "wrong": len(wrong)}))
sys.exit(1 if wrong else 0)
