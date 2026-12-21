#!/usr/bin/env python3
"""Databases that `br` made, for the cases of DISC-022 in cases.py. Writes databases.json beside this file: for each kind,
the files `.beads/beads.db*` that `br` left, each as `gz:` and the base64 of its gzip. A case names one of them by its kind
and a checksum, `stored:KIND/NAME@SUM`, and legacy/oracle.py puts it into the folder. The cases give each kind its own
issues.jsonl, but for tomb*, skipped, path_*, settled and what is made from settled: there it is here, with the
metadata.json of tomb*.

    python3 -I legacy/databases/make.py BR CLOCK FOLDER

BR and CLOCK as for legacy/oracle.py. FOLDER is new: the folders where `br` works stay there, and nothing is deleted.
Only the kinds that databases.json lacks are made: `br` doesn't write the same bytes twice, and a new copy of a kind
would change the cases that use it.

    clean   `br list` on the one-issue tracker of cases.py: the database imported the file, and holds its hash
    dirty   clean, then `br --no-auto-flush update a-1 --title DB`: a row of dirty_issues, and the file as it was
    dirty_same_second  the same at T, the second of the file's dates, as a script that changes an issue twice in one
            second has it: the dirty row alone says that the database holds what the file doesn't
    newer   `br list` on a tracker whose a-1 is DB, a month later than in the file that the cases give it, FILE
    kept    newer, then `br list` with FILE: `br` imported it, kept its own newer a-1, and set needs_flush
    path    `br list` on a-1 with a source_repo_path, then on the one-issue file without it: `br` keeps its own path,
            which it prints and never writes to the file, and holds the hash of the one-issue file
    tomb    `br list` on a-1 and a tombstone a-2 a day after its deletion, with `deletions_retention_days` 30, then
            `br update a-1 --title DB` at NOW: `br` writes the file without a-2, which has expired, and keeps its row.
            `br` imports no ephemeral issue and no wisp, and gives one that it creates the path of the folder: this is
            how it keeps a row that the file lacks, and no path
    skipped `br list` on a-1 and an ephemeral a-2, which `br` doesn't import: fewer rows than lines, and the file's hash
    path_in_file  `br list` on a-1 with a source_repo_path: `br` prints the path that the file has
    path_other    path_in_file, then `br list` on a-1 with another path: `br` keeps its own, and holds the file's hash
    path_empty    `br list` on a-1 with an empty source_repo_path
    path_added    clean, then `br list` on a-1 with a source_repo_path: the import may fill the empty path, or skip a row
                  that is otherwise equal
    tomb_hidden   tomb, then `br list` on its file with an ephemeral a-3: as many rows as lines, and the file's hash
    settled       clean, then `br comments add a-1 hi`: what each write of `br` leaves. The file is `br`'s own, the WAL has
                  its header alone, and the certificate has three records and a head
    imported      `br list` on a-1 with a comment 1: `br`'s engine writes the number into the comment's record, where SQLite
                  leaves it out, as it does for a comment that `br` makes
    imported_two  the same with an a-2, whose comment has the number 2
    renumbered    imported, then `br list` on the same a-1 with the number 7: `br` keeps its own a-1, as the
                  file's isn't later, and sets no flag, as the two differ only in what `sync_equals` doesn't compare
    dated         `br list` on a-1 a month later, then on the same a-1 as it was before: the same, by its `updated_at`
    counted       clean, then `br comments add a-1 hi` and `ho`, then `br list` on that file with a-1 later and the first
                  comment alone: `br` keeps the second, which only it has, and sets needs_flush
    collided      counted, then `br list` on its file with an a-2: `br` doesn't import a file that changed while needs_flush
                  is set
    advanced      `br list` on a-1 with a comment 5, then on a-1 later with the same comment as 1: `br` takes the number,
                  and its counter of comments stays at 5
    reallocated   the same, with an a-2 whose comment has the number 1, too: `br` gives that one the next number of its
                  counter, 6, where a new database gives it 2
Then settled as SQLite leaves it after one change, which `br` makes only at its own moments, without a WAL:
    merging       a row `sync_merge_pending_v2` in `metadata`, as `br sync --merge` has it while it works
    merging_old   the same row by the name `sync_merge_pending_v1`, of an older `br`
    unchecked     without the row of `metadata` by which `br` knows a schema that it has checked
    indexed       one index more than `br` makes, and that row, which is then out of date
    triggered     a trigger, and that row
    freed         some pages on the list of free ones, as most real databases have them, and nothing else
    created       another `created_at` of a-1, which `br`'s import can't leave: it refuses a line of that id
    sequence      a counter of comments at 5
    said_date     the comment a second later
    said_text     the comment with another text
    flush_needed  needs_flush `true`, which `br` sets where its import keeps a row of its own, and nothing else
    unimported    jsonl_unimported_source `true`, by which `br` refuses to export, and nothing else. `br` 0.7.6 writes
                  only `false` there
And settled with another schema and the count of its changes as it was, so that `br` still believes that it has checked it:
    extended      an index more, named as `br` names its own
    row_twice     the row of one index twice
    name_twice    one index with another's name and text, beside that one, and with its own first page
    short         the row of a-1 without the last three columns, as before they were added, and the text of the table as it was
"""
import base64
import gzip
import json
import os
import sqlite3
import subprocess
import sys

NOW = "1790000000"  # as in legacy/oracle.py
EARLY = "1767500000"  # 2026-01-04, a day and a half after T
AT_T = "1767323045"  # T
T, LATER = "2026-01-02T03:04:05Z", "2026-02-02T03:04:05Z"
RETAINED = '{"deletions_retention_days":30}\n'
CHANGES = {
    "merging": ("insert into metadata values ('sync_merge_pending_v2', '{}')",),
    "merging_old": ("insert into metadata values ('sync_merge_pending_v1', '{}')",),
    "unchecked": ("delete from metadata where key = 'runtime_schema_witness_v1'",),
    "indexed": ("create index more on issues(title)",),
    "triggered": ("create trigger more after insert on issues begin select 1; end",),
    "freed": ("insert into metadata values ('more', zeroblob(30000))", "delete from metadata where key = 'more'"),
    "created": ("update issues set created_at = '2026-01-01T00:00:00+00:00'",),
    "sequence": ("update sqlite_sequence set seq = 5 where name = 'comments'",),
    "said_date": ("update comments set created_at = '2026-09-21 14:13:21'",),
    "said_text": ("update comments set text = 'ho'",),
    "flush_needed": ("update metadata set value = 'true' where key = 'needs_flush'",),
    "unimported": ("update metadata set value = 'true' where key = 'jsonl_unimported_source'",),
    "extended": ("create index idx_more on issues(title)", "pragma schema_version = COOKIE"),
    "row_twice": ("pragma writable_schema = on",
                  "insert into sqlite_master select * from sqlite_master where name = 'idx_labels_label'",
                  "pragma schema_version = COOKIE"),
    "name_twice": ("pragma writable_schema = on",
                   "update sqlite_master set name = 'idx_labels_issue', sql = (select sql from sqlite_master "
                   "where name = 'idx_labels_issue') where name = 'idx_labels_label'", "pragma schema_version = COOKIE"),
    "short": ("create temp table kept as select sql from sqlite_master where name = 'issues'",
              "alter table issues drop column source_repo_path", "alter table issues drop column agent_context",
              "alter table issues drop column prerequisites", "alter table issues add column source_repo_path TEXT",
              "alter table issues add column agent_context TEXT",
              "alter table issues add column prerequisites TEXT NOT NULL DEFAULT ''", "pragma writable_schema = on",
              "update sqlite_master set sql = (select sql from kept) where name = 'issues'",
              "pragma schema_version = COOKIE"),
}
AFTER = "2026-10-01T00:00:00Z"  # after NOW


def line(title, updated, **more):
    row = {"id": "a-1", "title": title, "created_at": T, "updated_at": updated, **more}
    return json.dumps(row, separators=(",", ":")) + "\n"


def said(number, issue="a-1", text="hi"):
    return {"id": number, "issue_id": issue, "author": "x", "text": text, "created_at": T}


def main():
    br, clock, folder = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
    if not os.path.isfile(clock):  # the loader skips a library it can't find, and `br` would run on the real clock
        sys.exit(f"make.py: no {clock}; build it from legacy/fixed_clock.c")
    os.makedirs(os.path.join(folder, "home"))
    env = {"HOME": os.path.join(folder, "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC",
           "TMPDIR": folder, "LD_PRELOAD": clock, "FIXED_CLOCK": NOW}

    def tracker(kind, text, metadata):
        place = os.path.join(folder, kind)
        os.makedirs(os.path.join(place, ".beads"))
        with open(os.path.join(place, ".beads", "config.yaml"), "w", encoding="utf-8") as f:
            f.write("issue_prefix: zz\n")
        with open(os.path.join(place, ".beads", "issues.jsonl"), "w", encoding="utf-8") as f:
            f.write(text)
        if metadata:
            with open(os.path.join(place, ".beads", "metadata.json"), "w", encoding="utf-8") as f:
                f.write(metadata)
        return place

    def br_in(place, *args, now=NOW):
        try:
            done = subprocess.run([br, *args], cwd=place, env={**env, "FIXED_CLOCK": now}, stdin=subprocess.DEVNULL,
                                  capture_output=True, check=False, timeout=300)
        except subprocess.TimeoutExpired:
            sys.exit(f"make.py: br {' '.join(args)} ran over 300 s")
        if done.returncode != 0:
            sys.exit(f"make.py: br {' '.join(args)} ended with {done.returncode}")

    def rewrite(place, text):
        with open(os.path.join(place, ".beads", "issues.jsonl"), "w", encoding="utf-8") as f:
            f.write(text)

    def clean(place):
        br_in(place, "list", "--json")

    def dirty(place):
        clean(place)
        br_in(place, "--no-auto-flush", "update", "a-1", "--title", "DB")

    def dirty_same_second(place):
        clean(place)
        br_in(place, "--no-auto-flush", "update", "a-1", "--title", "DB", now=AT_T)

    def kept(place):
        clean(place)
        rewrite(place, line("FILE", T))
        clean(place)

    def path(place):
        clean(place)
        rewrite(place, line("A-1", T))
        clean(place)

    def path_other(place):
        clean(place)
        rewrite(place, line("A-1", T, source_repo_path="/v"))
        clean(place)

    def path_added(place):
        clean(place)
        rewrite(place, line("A-1", T, source_repo_path="/w"))
        clean(place)

    def tomb(place):
        br_in(place, "list", "--json", now=EARLY)
        br_in(place, "update", "a-1", "--title", "DB")

    def tomb_hidden(place):
        tomb(place)
        with open(os.path.join(place, ".beads", "issues.jsonl"), "a", encoding="utf-8") as f:
            f.write(line("E", T, id="a-3", ephemeral=True))
        clean(place)

    def settled(place):
        clean(place)
        br_in(place, "comments", "add", "a-1", "hi")

    def renumbered(place):
        clean(place)
        rewrite(place, line("A-1", T, comments=[said(7)]))
        clean(place)

    def dated(place):
        clean(place)
        rewrite(place, line("A-1", T))
        clean(place)

    def counted(place):
        clean(place)
        br_in(place, "comments", "add", "a-1", "hi")
        br_in(place, "comments", "add", "a-1", "ho")
        with open(os.path.join(place, ".beads", "issues.jsonl"), encoding="utf-8") as f:
            item = json.loads(f.read())
        item["comments"], item["updated_at"] = item["comments"][:1], AFTER
        rewrite(place, json.dumps(item, separators=(",", ":")) + "\n")
        clean(place)

    def collided(place):
        counted(place)
        with open(os.path.join(place, ".beads", "issues.jsonl"), encoding="utf-8") as f:
            text = f.read()
        rewrite(place, text + line("A-2", T, id="a-2", comments=[said(1, issue="a-2", text="yo")]))
        clean(place)

    def advanced(place):
        clean(place)
        rewrite(place, line("A-1", LATER, comments=[said(1)]))
        clean(place)

    def reallocated(place):
        clean(place)
        rewrite(place, line("A-1", LATER, comments=[said(1)]) + line("A-2", T, id="a-2", comments=[said(1, "a-2", "yo")]))
        clean(place)

    def changed(kind):
        def steps(place):
            settled(place)
            db = sqlite3.connect(os.path.join(place, ".beads", "beads.db"))
            cookie = db.execute("pragma schema_version").fetchone()[0]
            for order in CHANGES[kind]:
                db.execute(order.replace("COOKIE", str(cookie)))
            db.commit()
            db.execute("pragma wal_checkpoint(truncate)")
            db.close()
        return steps

    # Each kind: the file to start from, the steps, and, if the cases take the file from here, the metadata.json, or "".
    kinds = {"clean": (line("A-1", T), clean, None), "dirty": (line("A-1", T), dirty, None),
             "newer": (line("DB", LATER), clean, None), "kept": (line("DB", LATER), kept, None),
             "path": (line("A-1", T, source_repo_path="/w"), path, None),
             "tomb": (line("A-1", T) + line("T", T, id="a-2", status="tombstone", deleted_at=T), tomb, RETAINED),
             "skipped": (line("A-1", T) + line("W", T, id="a-2", ephemeral=True), clean, ""),
             "path_in_file": (line("A-1", T, source_repo_path="/w"), clean, ""),
             "path_other": (line("A-1", T, source_repo_path="/w"), path_other, ""),
             "path_empty": (line("A-1", T, source_repo_path=""), clean, ""),
             "path_added": (line("A-1", T), path_added, ""),
             "tomb_hidden": (line("A-1", T) + line("T", T, id="a-2", status="tombstone", deleted_at=T), tomb_hidden,
                             RETAINED),
             "settled": (line("A-1", T), settled, ""),
             "imported": (line("A-1", T, comments=[said(1)]), clean, ""),
             "imported_two": (line("A-1", T, comments=[said(1)]) + line("A-2", T, id="a-2", comments=[said(2, "a-2", "yo")]),
                              clean, ""),
             "renumbered": (line("A-1", T, comments=[said(1)]), renumbered, ""),
             "dated": (line("A-1", LATER), dated, ""), "counted": (line("A-1", T), counted, ""),
             "collided": (line("A-1", T), collided, ""),
             "advanced": (line("A-1", T, comments=[said(5)]), advanced, ""),
             "reallocated": (line("A-1", T, comments=[said(5)]), reallocated, ""),
             "dirty_same_second": (line("A-1", T), dirty_same_second, ""),
             **{kind: (line("A-1", T), changed(kind), "") for kind in CHANGES}}
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "databases.json")
    try:
        with open(here, encoding="utf-8") as f:
            out = json.load(f)
    except FileNotFoundError:
        out = {}
    for kind, (text, steps, metadata) in kinds.items():
        # br doesn't make the same bytes twice: a kind that is there stays, and so do the goldens of its cases.
        if kind in out:
            continue
        place = tracker(kind, text, metadata)
        steps(place)
        beads = os.path.join(place, ".beads")
        out[kind] = {}
        for name in sorted(os.listdir(beads)):
            mine = metadata is not None and name in ("issues.jsonl", "metadata.json")
            if (name.startswith("beads.db") or mine) and os.path.isfile(os.path.join(beads, name)):
                with open(os.path.join(beads, name), "rb") as f:
                    data = gzip.compress(f.read(), mtime=0)
                out[kind][name] = "gz:" + base64.b64encode(data).decode()
    with open(here, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
