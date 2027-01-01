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
    flags_odd     both flags with a value that is neither `true` nor `false`
    receipt_2     jsonl_row_receipt_version 2, as a later `br` might write it
    said_text_*   said_text with jsonl_unimported_source `true`, with that receipt, without one (_older), and so with needs_flush (_dirty)
And settled with another schema and the count of its changes as it was, so that `br` still believes that it has checked it:
    extended      an index more, named as `br` names its own
    row_twice     the row of one index twice
    name_twice    one index with another's name and text, beside that one, and with its own first page
    short         the row of a-1 without the last three columns, as before they were added, and the text of the table as it was
And a tracker with every field that the database has, and every kind of link (RICH), as `br` leaves it after a write and
after `ready`, which fills its table of who waits:
    rich          nothing else
    rich_title    another title of a-2
    rich_label    one label more
    rich_link     another type of a link
    rich_turned   the links in the other order: `br` takes two parents, or two links to one target, by the order of the rows
    rich_turned_pair  only the two links of a-7 to a-1 in the other order
    rich_turned_parents  only its two parents
    rich_elsewhere  rows in the tables that these commands don't read, about gates and capacities, and an event without an actor
    rich_config   a row more in `config`, which `br` doesn't look for
    rich_held     a gate's result and its history for a-2, which a-1 blocks, so that `close` passes over it
    rich_policy   another reason in the row of `close_metadata`, which `br` writes to the file and prints nowhere
    rich_waits    another reason in the table of who waits, `blocked_issues_cache`, which `ready` and `blocked` read
    rich_waits_more   a row more in it, for an issue that waits for nothing
    rich_waits_first, rich_waits_less  the same for one that nothing else holds open, and no row for one that waits
    rich_waits_done   rich_waits_more for a closed issue, which `br` looks at for none but an `update` that starts it
    rich_waits_done_stale   that one with the table marked as stale
    rich_waits_stale  rich_waits, and the row of `metadata` by which `br` knows that the table is out of date
    rich_hashes   another hash of the line of a-2 in `jsonl_row_hashes`: `br` doesn't export a line that it takes for changed
    rich_hashes_gone  no such row
    rich_unsealed  rich_hashes without `jsonl_row_receipt_version`: `br` imports the file again, and writes both anew
    rich_older    neither of these two rows nor `jsonl_unimported_source`, as a `br` before them leaves a database
    rich_prefix   a prefix of new ids in `config` that `br` can't use
                  beside the one that it has: `br` makes a new database from the file where a setting is there twice
    prefixed      one that it makes usable first, `row`
    prefixed_none, prefixed_empty, prefixed_unusable   none, an empty one, and one that it can't use, all alone
    prefixed_again   two that it can use
    prefixed_twice   another one by the other name of the setting
    prefixed_short   another one by the name `prefix`
    defaulted     the priority of new issues
    numbered      the numbers of children that the file doesn't have: a second of a-3, and none yet of a-4
And one large enough that its tables and some of its indexes have pages above their leaves, and a value goes on in other pages:
    wide          `br list` on 130 issues
    wide_older    the same without the three rows that rich_older lacks
And one whose file says more than an import keeps, and says it in another order:
    loose         `br list` on white space around a line, a later issue first, a link twice and one to nobody, a label twice, an
                  ephemeral issue, two more kinds of links that block, and a comment 256 before a comment 3
    loose_older   the same without the three rows
    paired        `br list` on a link three times, by another author each time, the last two of one date: it keeps the first of those
And one that has imported issues of every kind and got comments of its own, beside which a file may say more or less (LIVED):
    lived         `br list`, then `br comments add` on two issues
    lived_dirty   lived, then `br --no-auto-flush update a-2 --title DB`: a row of dirty_issues, so that no file is imported
    lived_whole   the same as lived, with no link to an issue that isn't there: the rows say one thing more than the file, the
                  path of a-1, which no export writes
    lived_agreed  lived_whole without that path: the file says all that the rows say
    lived_passing  lived, with an ephemeral a-6 as SQLite leaves it
    lived_sequence_low  lived, with a counter of comments at 1
    lived_agreed_high, lived_agreed_low  lived_agreed, with that counter: 50, or 1
    lone          `br list` on a child by its dot, one by a link, one that waits, and one without any. The cases take a line out of the file
    lone_upper    lone, but the child by its dot has the id A-1.1, which `br` imports from no file
    upper         `br list` on two issues, the second of which then has the id A-9
    passing       `br list` on two issues, the second of which is then ephemeral, and nothing else says a word of it
    passing_by_id  the same, but the second one gets the id of a wisp
    twins         `br list` on an issue with the same comment twice
    elsewhere     `br list` on an issue with a link into another project
    hashed        `br list` on an issue with each field that `content_hash` covers, by which an import finds an issue under another id
    hashed_otherwise  the same with another text in that column
And some whose row of a-1 has a word that `br`'s import makes `closed`, which `br` keeps where it writes it itself:
    worded_WORD   `br list` on a-1 and an a-2 that it blocks, then `br update a-1 --status WORD`, for done, complete,
                  completed, finished and resolved. The file is the one that `br` wrote with it (bdr-ps9.2.8)
    worded_alone  `br list` on a-1 alone, then `br update a-1 --status done`: no row of who waits names it
    worded_waiting  `br list` on a-1 and an a-2 that blocks it, then `br update a-1 --status done`: a-1 is the one that waits
    worded_stale  worded_done, with the table of who waits marked as stale: `br` works it out anew from the rows
And some for the table of closings, `close_metadata`:
    closed        `br close a-1` without a policy, which leaves no row there, beside a template that isn't pinned
    policed       the same under a policy that it meets: a row that passed by none, without gates
    policed_past  the same under a policy that it passes by, with a reason
    bypassed      `br list` on an issue whose closing passed by a policy, without a reason and without gates
    bypassed_odd  the same, whose row then says 2 for yes
    bypassed_empty  bypassed, with a list of gates that has none
    bypassed_nothing  one with an empty reason and no list, and one with neither
And one for numbers:
    below         `br list` on counts below 0, of one byte to four in SQLite's record
And with another version of the schema, by its number alone (`user_version`):
    version_0     clean and dirty (_dirty), as `br` before it numbered its schemas
    version_12    the last from which `br` 0.7.6 has no migration
    version_18    the one before its own
    version_20    a later one
    version_0_viewed   a view more, as old databases have it
    version_0_indexed  an index more that no `br` made
    version_0_tabled   a table more that no `br` made, which its engine reads, and the port's reader of older schemas doesn't know
    version_0_index_X  the same with another text or type: on two columns, or one that `br`'s engine can't read
    version_0_schema_X  rows that don't fit each other, or do so in another form: see FITTING
    version_12_in_wal, version_18_in_wal, version_20_in_wal  the number in the WAL alone, and 19 in the header, where `br` looks first
    freed_wal_big  freed as it is stored, then 600 rows of `metadata` written and deleted by SQLite, each in a commit of its own, left
                  in the WAL: 2,400 frames, of two pages, where its engine's one-time pass checkpoints what it repairs (S40.9)
    old_X         version 12 on two issues with a label, a link and a comment, and one value more that `br` can read, or can't, or one
                  row that has lost its issue, or no table of the changes that wait: see CHANGES_OF_OLD
And two issues in a database without the three rows of rich_older, where the import before a write finds the second as it is stored, or doesn't:
    older_plain   a link twice, of which it keeps one
    older_nobody  a link to nobody: the write exports each issue anew
    older_nobody_first  the same with a link to a-1 after it
    nobody        older_nobody with the three rows: `br` imports the file again only if its bytes are others
    nobody_unimported  nobody with jsonl_unimported_source `true`, so that `br` imports the same bytes, too
    older_ephemeral  an ephemeral issue, which it leaves out: that alone doesn't matter
    older_passing  the same, and a third that links to it: the write exports nothing, and ends with 0
    older_tomb    a tombstone, which doesn't matter either
And one with what only the database has of gates, as `br gate report` recorded it under GATES:
    gated         issues in each standing before a move that a gate guards: a-1 passed; a-2 failed by two providers, whose names and
                  gate stand in other letters; a-3 passed for a status that it has left and come back to; a-4 without a result; a-5
                  reviewed by one person under two spellings; a-6 by two; a-7 passed and then failed by the same provider; a-8 failed
                  by one and passed by another; a-9 closed and passed for the way back; a-10 closed without a result; a-11 passed for
                  a deferral; the epic a-12 passed and a-13 failed, each with its child closed
And one whose rows leave out their own number, as tables hold them that an older `br` wrote or changed. SQLite never writes them so:
    unslotted     two comments and the events of a-1, each row without the column `id`, so that each value stands one place before its
                  column. The number is the row's key alone
And three for links to another project, x, all made by `br list`:
    provider      the tracker of that project: closed issues that provide y and, by one of two labels, "a:b" and Big; an open one that
                  would provide z; and a closed one with the label y alone
    waiting       issues that wait for it: a-1 for y; a-2 for y and for a-3, which is in progress; a-4 for z, which nobody provides; a-5 and
                  a-6 for y by the two other types that block; a-7 is only related to y; a-8 waits for y in the project X; a-9 is a child of
                  the epic a-10, which waits for y itself
    related       a-1 with nothing but a link of type `related` to y, and a-2
And two issues, a-1 with a label and two comments, in a database that has the number of the newest schema and lacks a part of it, as
another program may leave it. `br` makes the part again where it opens the database to write, and some reads do without it:
    lacking_comments, lacking_labels, lacking_metadata, lacking_occupancy   without that table (the last is `capacity_occupancy`)
    lacking_index   without idx_issues_status
    lacking_column  without the column `pinned` of `issues` and the two indexes that use it
And DATED, three issues with every date, a link, two comments and an event, whose dates have another form than `br` writes, as other
programs and older trackers left them. SQL puts them there, all of them for the first eight kinds:
    odd_dates_seconds, odd_dates_millis, odd_dates_micros, odd_dates_nanos   so many since 1970, as a whole number
    odd_dates_real      the seconds as a REAL with a quarter
    odd_dates_offset, odd_dates_zulu, odd_dates_sqlite   texts with `+02:00`, with `.120Z`, and as SQLite's own functions write them
    odd_dates_empty     nothing where one may be missing, and in the dates of the comments, the link, the event and of a-1's creation
    odd_dates_early     a-1, a-2 and the comments long before 1970, and the link in the second of its beginning
    odd_dates_word, odd_dates_blob, odd_dates_no_day, odd_dates_link_word   one date that `br` can't read: `soon` for the creation of a-1,
                        a BLOB for its last change, 30 February for the end of a-3, `soon` in the link
    odd_dates_comment_word, odd_dates_event_word, odd_dates_defer_word   the same: `soon` in both comments, in the event, and for the day
                        until which a-1 is put off
    odd_dates_defer_day, odd_dates_defer_days   that day as a text which only SQLite reads: a day alone, and a Julian day
The same three issues, where what a database made anew takes over from the old one has such a date: a deleted issue, or one that waits for its
export (a row in dirty_issues):
    odd_gone_word, odd_gone_end   a-3 deleted, with `soon` for its creation, or for the day on which it was deleted
    odd_gone_related    a-1 and a-2 deleted, with `soon` in the link and in both comments
    odd_waiting_word, odd_waiting_related   a-1 waits, with `soon` for its creation; a-2 and a-1 wait, with `soon` in the link and in both comments
    odd_waiting_all     a-3 deleted, a-2 and then a-1 wait, and each of the three has such a date
And the same three, where the creation of one is `soon` that some queries of `br` leave out:
    odd_shown_template, odd_shown_flagged, odd_shown_passing   a-1, a template, pinned, or ephemeral
    odd_shown_waiting   a-2, open, which waits for a-1 by `br`'s own table
    odd_shown_many      one of 62 more, with which there are 65: beyond 64 SQLite makes the groups of `count --by label`
The same three and an a-9 that the file doesn't have, with such a date:
    odd_alone_word, odd_alone_related   `soon` for the day on which a-9 is due, or in its link and its comment
    odd_passing_word, odd_passing_related   the same, and a-9 is ephemeral, so that no export writes it
    odd_passing_waiting, odd_passing_due   an ephemeral a-9 that waits for its export, or beside which all are to be exported (needs_flush)
The same three, where a column has nothing in which `br` always writes something, as other programs leave it:
    blank_size, blank_texts   no `original_size` in a-1, or none of nine texts in a-1 and a-2
And two issues whose rows don't have the hash of their content, as `sync --merge` leaves those that it takes from the file:
    unhashed, unhashed_one   both of them, or a-1 alone
And two issues, and a row of a-404, which isn't there, in a table of what belongs to issues:
    lost_links, lost_labels, lost_comments, lost_events, lost_marks, lost_hashes, lost_blocked, lost_children, lost_close, lost_history, lost_gate
                        in the one table: `dirty_issues` are the marks
    lost_many           in labels, events, close_metadata and gate_results
And what shows only where several things come together:
    asked         five saved queries, a closed a-3, a deleted a-2 and a-3, and two open issues
    passers       two issues, and three that the file doesn't have, to which a line may link: an open and a closed ephemeral one, and a wisp by its id
    outside       a-1 and a-2 with a label, and the second waits for two issues of other projects, with a change of its own that isn't exported;
                  a-3 is deleted
And a tracker whose issues are all gone, in a database of another schema, which `br` can't make anew without the file:
    emptied_0, emptied_12, emptied_13, emptied_18, emptied_20   no row in the tables of issues and of what belongs to them
    emptied_links, emptied_labels, emptied_marks, emptied_events   the same with schema 12, but for one row in the table of that name
    emptied_tables  with schema 12, and without the table `issues`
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
    "flags_odd": ("update metadata set value = 'TRUE' where key = 'needs_flush'",
                  "update metadata set value = '1' where key = 'jsonl_unimported_source'"),
    "receipt_2": ("update metadata set value = '2' where key = 'jsonl_row_receipt_version'",),
    "said_text_unimported": ("update comments set text = 'ho'", "update metadata set value = 'true' where key = 'jsonl_unimported_source'"),
    "said_text_receipt_2": ("update comments set text = 'ho'", "update metadata set value = '2' where key = 'jsonl_row_receipt_version'"),
    "said_text_older": ("update comments set text = 'ho'", "delete from metadata where key = 'jsonl_row_receipt_version'"),
    "said_text_dirty": ("update comments set text = 'ho'", "delete from metadata where key = 'jsonl_row_receipt_version'",
                        "update metadata set value = 'true' where key = 'needs_flush'"),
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
WAITS = "update blocked_issues_cache set blocked_by = '[\"a-3:open\"]' where issue_id = 'a-2'"
OLDER = "delete from metadata where key in ('jsonl_row_hashes', 'jsonl_row_receipt_version', 'jsonl_unimported_source')"
LOST = {"links": "insert into dependencies (issue_id, depends_on_id, type, created_at, created_by) values ('a-404', 'a-1', 'blocks', '2026-01-02T03:04:05+00:00', 'x')",
        "labels": "insert into labels (issue_id, label) values ('a-404', 'x')",
        "comments": "insert into comments (issue_id, author, text, created_at) values ('a-404', 'x', 'y', '2026-01-02T03:04:05+00:00')",
        "events": "insert into events (issue_id, event_type, actor, created_at) values ('a-404', 'created', 'x', '2026-01-02T03:04:05+00:00')",
        "marks": "insert into dirty_issues (issue_id, marked_at) values ('a-404', '2026-01-02T03:04:05+00:00')",
        "hashes": "insert into export_hashes (issue_id, content_hash, exported_at) values ('a-404', 'abc', '2026-01-02T03:04:05+00:00')",
        "blocked": "insert into blocked_issues_cache (issue_id, blocked_by, blocked_at) values ('a-404', '[]', '2026-01-02 03:04:05')",
        "children": "insert into child_counters (parent_id, last_child) values ('a-404', 3)",
        "close": "insert into close_metadata (issue_id, recorded_at) values ('a-404', '2026-01-02 03:04:05')",
        "history": "insert into gate_result_history (issue_id, from_status, to_status, status_revision, gate, provider) values ('a-404', 'open', 'closed', 1, 'g', 'p')",
        "gate": "insert into gate_results (issue_id, gate, provider) values ('a-404', 'g', 'p')"}
CHANGES_OF_RICH = {
    "rich_title": ("update issues set title = 'DB' where id = 'a-2'",),
    "rich_label": ("insert into labels values ('a-2', 'n')",),
    "rich_link": ("update dependencies set type = 'related' where issue_id = 'a-2' and type = 'blocks'",),
    "rich_turned": ("create temp table turned as select * from dependencies order by rowid desc", "delete from dependencies",
                    "insert into dependencies select * from turned"),
    "rich_turned_pair": ("create temp table turned as select * from dependencies where issue_id = 'a-7' and depends_on_id = 'a-1' order by rowid desc",
                         "delete from dependencies where issue_id = 'a-7' and depends_on_id = 'a-1'", "insert into dependencies select * from turned"),
    "rich_turned_parents": ("create temp table turned as select * from dependencies where issue_id = 'a-7' and type = 'parent-child' order by rowid desc",
                            "delete from dependencies where issue_id = 'a-7' and type = 'parent-child'", "insert into dependencies select * from turned"),
    "rich_elsewhere": (
        "insert into gate_results (issue_id, gate, provider) values ('a-1', 'x', 'p'), ('a-1', 'x' || char(1), 'o'), ('a-1', 'w', 'q')",
        "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider) values "
        "(256, 'a-1', 'open', 'closed', 1, 'x', 'p'), (3, 'a-1', 'open', 'closed', 1, 'x', 'p'), (4, 'a-1', 'closed', 'open', 2, 'x', 'p')",
        "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by) values "
        "('a-1', 'k', 'n', 'p', 'r', 'x'), ('a-1', 'j', 'o', 'p', 'r', 'x')",
        "insert into capacity_exemption_history (id, issue_id, capacity_kind, capacity_name, action, provider, actor) values "
        "(256, 'a-1', 'k', 'n', 'c', 'p', 'x'), (3, 'a-1', 'k', 'n', 'c', 'p', 'x')",
        "insert or replace into capacity_occupancy (issue_id, actor, harness, session) values ('a-1', 'z', 'h', null), ('a-2', 'x', null, 's')",
        "insert or replace into child_counters values ('a-4', 1), ('a-3', 2)",
        "insert into events (issue_id, event_type, actor) values ('a-1', 'x', '')"),
    "rich_config": ("insert into config values ('x', '--')",),
    # gate results for a-2, which a-1 blocks: `close` passes over a-2 before it weighs any gate (close.rs 1054), S101.7
    "rich_held": ("insert into gate_results (issue_id, gate, provider) values ('a-2', 'x', 'p')",
                  "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider) values "
                  "(3, 'a-2', 'open', 'closed', 1, 'x', 'p')"),
    "rich_policy": ("update close_metadata set bypass_reason = 'DB'",),
    "rich_waits": (WAITS,),
    "rich_waits_more": ("insert into blocked_issues_cache select 'a-4', blocked_by, blocked_at from blocked_issues_cache where issue_id = 'a-2'",),
    "rich_waits_first": ("""insert into blocked_issues_cache select 'a-1', '["a-4:open"]', blocked_at from blocked_issues_cache where issue_id = 'a-2'""",),
    "rich_waits_less": ("delete from blocked_issues_cache where issue_id = 'a-2'",),
    "rich_waits_done": ("insert into blocked_issues_cache select 'a-5', blocked_by, blocked_at from blocked_issues_cache where issue_id = 'a-2'",),
    "rich_waits_stale": (WAITS, "update metadata set value = 'stale' where key = 'blocked_cache_state'"),
    "rich_waits_done_stale": ("insert into blocked_issues_cache select 'a-5', blocked_by, blocked_at from blocked_issues_cache where issue_id = 'a-2'",
                              "update metadata set value = 'stale' where key = 'blocked_cache_state'"),
    "rich_hashes": ("update metadata set value = json_set(value, '$.\"a-2\"', 'x') where key = 'jsonl_row_hashes'",),
    "rich_hashes_gone": ("delete from metadata where key = 'jsonl_row_hashes'",),
    "rich_unsealed": ("update metadata set value = json_set(value, '$.\"a-2\"', 'x') where key = 'jsonl_row_hashes'",
                      "delete from metadata where key = 'jsonl_row_receipt_version'"),
    "rich_older": (OLDER,),
    "rich_prefix": ("insert or replace into config values ('issue_prefix', '--')",),
    "prefixed": ("update config set value = ' Ro w_' where key = 'issue_prefix'",),
    "prefixed_none": ("delete from config where key = 'issue_prefix'",),
    "prefixed_empty": ("update config set value = '' where key = 'issue_prefix'",),
    "prefixed_unusable": ("update config set value = '--' where key = 'issue_prefix'",),
    "prefixed_again": ("insert into config values ('issue_prefix', 'row')",),
    "prefixed_twice": ("insert into config values ('issue-prefix', 'row')",),
    "prefixed_short": ("insert into config values ('prefix', 'row')",),
    "defaulted": ("insert into config values ('default_priority', '0')",),
    "numbered": ("insert or replace into child_counters values ('a-3', 2), ('a-4', 0)",),
}
VIEW = """CREATE VIEW blocked_issues AS
\t\tSELECT
\t\t    i.*,
\t\t    COUNT(d.depends_on_id) as blocked_by_count
\t\tFROM issues i
\t\tJOIN dependencies d ON i.id = d.issue_id
\t\tJOIN issues blocker ON d.depends_on_id = blocker.id
\t\tWHERE i.status IN ('open', 'in_progress', 'blocked', 'deferred')
\t\t  AND d.type = 'blocks'
\t\t  AND blocker.status IN ('open', 'in_progress', 'blocked', 'deferred')
\t\tGROUP BY i.id"""


def told(name, text):
    """The order that gives a table or an index another text: one that an older `br` or `bd` wrote, in FITTING."""
    return "update sqlite_master set sql = '{}' where name = '{}'".format(text.replace("'", "''"), name)


CACHE = """CREATE TABLE blocked_issues_cache (
        issue_id TEXT PRIMARY KEY,
        blocked_by TEXT NOT NULL,  -- JSON array of blocking issue IDs
        blocked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE
    )"""
CACHE_OF_JSON = """CREATE TABLE blocked_issues_cache (
        issue_id TEXT PRIMARY KEY,
        blocked_by_json TEXT NOT NULL
    )"""
LINKS = """CREATE TABLE "dependencies" (
\t\t\tissue_id TEXT NOT NULL,
\t\t\tdepends_on_id TEXT NOT NULL,
\t\t\ttype TEXT NOT NULL DEFAULT 'blocks',
\t\t\tcreated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
\t\t\tcreated_by TEXT NOT NULL,
\t\t\tmetadata TEXT,
\t\t\tthread_id TEXT,
\t\t\tPRIMARY KEY (issue_id, depends_on_id, type),
\t\t\tFOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE
\t\t)"""
REBUILT = (
    "CREATE TABLE issues(id TEXT UNIQUE, content_hash TEXT, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', "
    "design TEXT NOT NULL DEFAULT '', acceptance_criteria TEXT NOT NULL DEFAULT '', notes TEXT NOT NULL DEFAULT '', "
    "status TEXT NOT NULL DEFAULT 'open', priority INTEGER NOT NULL DEFAULT 2, issue_type TEXT NOT NULL DEFAULT 'task', "
    "assignee TEXT, owner TEXT DEFAULT '', estimated_minutes INTEGER, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, "
    "created_by TEXT DEFAULT '', updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, closed_at DATETIME, "
    "close_reason TEXT DEFAULT '', closed_by_session TEXT DEFAULT '', due_at DATETIME, defer_until DATETIME, external_ref TEXT, "
    "source_system TEXT DEFAULT '', source_repo TEXT NOT NULL DEFAULT '.', deleted_at DATETIME, deleted_by TEXT DEFAULT '', "
    "delete_reason TEXT DEFAULT '', original_type TEXT DEFAULT '', compaction_level INTEGER DEFAULT 0, compacted_at DATETIME, "
    "compacted_at_commit TEXT, original_size INTEGER, sender TEXT DEFAULT '', ephemeral INTEGER NOT NULL DEFAULT 0, "
    "pinned INTEGER NOT NULL DEFAULT 0, is_template INTEGER NOT NULL DEFAULT 0, CHECK(length(title) <= 500), "
    "CHECK((priority >= 0) AND (priority <= 4)), CHECK((((status = 'closed') AND closed_at IS NOT NULL) OR "
    "(status = 'tombstone')) OR (status NOT IN ('closed', 'tombstone') AND closed_at IS NULL)))")
FITTING = {
    # Which `br`'s engine can't read: SQLite's own index of a table gone, or one too many, a table gone, a column gone, and
    # an own index that a rebuilt table has under another name and with a text, as three real databases have it.
    "own_gone": ("delete from sqlite_master where name = 'sqlite_autoindex_labels_1'",),
    "own_more": ("create index more on metadata(value)",
                 "update sqlite_master set name = 'sqlite_autoindex_metadata_1', sql = null where name = 'more'"),
    "table_gone": ("delete from sqlite_master where type = 'table' and name = 'comments'",),
    "column_gone": (told("blocked_issues_cache", CACHE_OF_JSON),),
    "rebuilt": (told("issues", REBUILT), "update sqlite_master set name = 'sqlite_autoindex_issues_rebuild_tmp_1', sql = "
                "'CREATE UNIQUE INDEX \"sqlite_autoindex_issues_rebuild_tmp_1\" ON \"issues\"(\"id\")' "
                "where name = 'sqlite_autoindex_issues_1'"),
    # And other forms: a comment before a column, a name in quotes, tabs, UNIQUE for PRIMARY KEY, a word behind an index's
    # column, a table behind its indexes, and a view on a table that isn't there.
    "descending": (told("idx_issues_list_active_order",
                        "CREATE INDEX idx_issues_list_active_order ON issues (priority, created_at DESC) WHERE status NOT IN "
                        "('closed', 'tombstone') AND ((is_template = 0) OR is_template IS NULL)"),),
    "comment": (told("blocked_issues_cache", CACHE),),
    "quoted": (told("config", 'CREATE TABLE IF NOT EXISTS config ("key" TEXT NOT NULL, value TEXT NOT NULL)'),),
    "tabs": (told("dependencies", LINKS),),
    "unique": (told("issues", REBUILT),),
    "table_last": ("create temp table kept as select * from sqlite_master where type = 'table' and name = 'labels'",
                   "delete from sqlite_master where type = 'table' and name = 'labels'", "insert into sqlite_master select * from kept"),
    "view_alone": (VIEW, "delete from sqlite_master where tbl_name = 'dependencies'"),
}
AFTER = "2026-10-01T00:00:00Z"  # after NOW


def line(title, updated, **more):
    row = {"id": "a-1", "title": title, "created_at": T, "updated_at": updated, **more}
    return json.dumps(row, separators=(",", ":")) + "\n"


def said(number, issue="a-1", text="hi"):
    return {"id": number, "issue_id": issue, "author": "x", "text": text, "created_at": T}


def link(issue, target, kind, **more):
    return {"issue_id": issue, "depends_on_id": target, "type": kind, "created_at": T, "created_by": "x", **more}


RICH = "".join((
    line("A-1", T, status="open", priority=1, issue_type="bug", description="d", design="e", acceptance_criteria="c", prerequisites="p",
         notes="n", assignee="x", owner="o", estimated_minutes=5, created_by="y", due_at=LATER, defer_until="2026-01-03T04:05:06.7+01:00",
         external_ref="r-1", source_system="s", source_repo="r", source_repo_path="/w", agent_context="g", sender="z",
         compaction_level=1, compacted_at=LATER, compacted_at_commit="k", original_size=7, labels=["m", "l"]),
    line("A-2", T, id="a-2", dependencies=[link("a-2", "a-1", "blocks", metadata='{"q":1}', thread_id="t"), link("a-2", "a-3", "related")]),
    line("A-3", T, id="a-3", issue_type="epic"),
    line("A-4", T, id="a-4", dependencies=[link("a-4", "a-3", "parent-child")], labels=["l"]),
    line("A-5", LATER, id="a-5", status="closed", closed_at=LATER, close_reason="done", closed_by_session="u", bypassed_policy=True,
         bypass_reason="why", policy_gates_fired=["g", "h"]),
    line("A-6", LATER, id="a-6", status="tombstone", deleted_at="2026-09-20T03:04:05Z", deleted_by="x", delete_reason="w", original_type="task"),
    line("A-7", T, id="a-7", dependencies=[link("a-7", "a-1", "blocks"), link("a-7", "a-1", "related"), link("a-7", "a-3", "parent-child"),
                                           link("a-7", "a-4", "parent-child")]),
    line("A-8", T, id="a-8", pinned=True, is_template=True)))
WIDE = "".join(line("A", T, id=f"a-{i}") for i in range(1, 131))
LOOSE = "".join((
    "  " + line("A-2", T, id="a-2", pinned=True, assignee="x\1", dependencies=[
        link("a-2", "a-1", "blocks"), link("a-2", "a-1", "blocks", created_at=LATER), link("a-2", "a-404", "blocks")]).rstrip("\n") + " \n",
    line("A-1", T, assignee="x", labels=["l", "k", "l"], comments=[said(256), said(3, text="ho")]),
    line("E", T, id="a-3", ephemeral=True),
    line("A-10", T, id="a-10", dependencies=[link("a-10", "a-1", "conditional-blocks"), link("a-10", "a-2", "waits-for")])))


# Comments of the day of NOW before and after it, and of the days around it: `br` keeps its own comments' dates in another form.
LIVED = "".join((
    line("A-1", LATER, description="d", source_repo_path="/w", labels=["m", "k"], dependencies=[
        link("a-1", "a-2", "blocks"), link("a-1", "a-3", "parent-child")], comments=[
            {**said(number, text=text), "created_at": f"2026-09-{at}:00:00Z"} for number, text, at in (
                (1, "early", "21T10"), (2, "late", "21T20"), (3, "before", "20T20"), (4, "after", "22T01"))]),
    line("A-2", LATER, id="a-2", external_ref="E-2", comments=[said(7, "a-2", "of two")]),
    line("A-3", LATER, id="a-3", issue_type="epic"),
    line("T", LATER, id="a-4", status="tombstone", deleted_at="2026-09-20T00:00:00Z"),
    line("A-5", LATER, id="a-5", dependencies=[link("a-5", "a-404", "blocks"), link("a-5", "a-1", "related")]),  # nobody has the id a-404
    line("A-6", LATER, id="a-6", assignee="z", priority=1)))
LIVED_WHOLE = LIVED.replace("a-404", "a-3")
LIVED_AGREED = LIVED_WHOLE.replace('"source_repo_path":"/w",', "")
LONE = "".join((
    line("One", T), line("Dotted", T, id="a-1.1"), line("Epic", T, id="a-2", issue_type="epic"),
    line("Child", T, id="a-3", dependencies=[link("a-3", "a-2", "parent-child")]), line("Blocker", T, id="a-4"),
    line("Waits", T, id="a-5", dependencies=[link("a-5", "a-4", "blocks")]), line("Free", T, id="a-6")))
# What `br` looks at in a database below version 13 before it makes a new one from the file (S13.3.9): `old_X` is OLD with such a change.
OLD = (line("A-1", T, labels=["k"], dependencies=[link("a-1", "a-2", "blocks")], comments=[said(1)])
       + line("A-2", LATER, id="a-2", status="closed", closed_at=LATER))
CHANGES_OF_OLD = {
    "plain": (), "changed": ("update issues set title = 'DB' where id = 'a-1'",), "untracked": ("drop table dirty_issues",),
    "date_other": ("update issues set updated_at = '2026-02-02 03:04:05' where id = 'a-2'",),
    "date_later": ("update issues set updated_at = '2026-02-02 03:04:06' where id = 'a-2'",),
    "date_broken": ("update issues set updated_at = 'x' where id = 'a-2'",),
    "closed_blank": ("update issues set closed_at = ' ' where id = 'a-2'",), "closed_broken": ("update issues set closed_at = 'x' where id = 'a-2'",),
    "title_bytes": ("update issues set title = x'41' where id = 'a-2'",), "notes_bytes": ("update issues set notes = x'41' where id = 'a-2'",),
    "context_bytes": ("update issues set agent_context = x'41' where id = 'a-2'",),  # `br` has comments before this column
    "flag_two": ("update issues set pinned = 2 where id = 'a-2'",),
    "priority_text": ("update issues set priority = 'x' where id = 'a-2'",), "minutes_text": ("update issues set estimated_minutes = 'x' where id = 'a-2'",),
    "label_nobody": ("insert into labels (issue_id, label) values ('a-404', 'k')",), "label_blank": ("update labels set label = ' '",),
    "link_nobody": ("update dependencies set issue_id = 'a-404'",), "link_bytes": ("update dependencies set metadata = x'41'",),
    "link_date_blank": ("update dependencies set created_at = ''",),
    "link_type_blank": ("update dependencies set type = ''",), "link_type_bytes": ("update dependencies set type = x'41'",),
    "link_id_blank": ("update dependencies set depends_on_id = ' '",), "type_blank": ("update issues set issue_type = ' ' where id = 'a-2'",),
    "said_blank": ("update comments set text = ''",), "said_author_blank": ("update comments set author = ' '",),
    **{f"{column}_{name}": (f"update issues set {column} = '{text}' where id = 'a-2'",)
       for column in ("title", "status") for name, text in (("blank", " "), ("empty", ""))},
    "id_blank": ("pragma foreign_keys = off", "update issues set id = ' ' where id = 'a-2'"),
    "said_nobody": ("update comments set issue_id = 'a-404'",), "said_date_blank": ("update comments set created_at = ' '",),
    "said_date_broken": ("update comments set created_at = 'x'",), "said_date_other": ("update comments set created_at = '2026-01-02 03:04:05'",)}
GATES = ("workflow:\n  strict: true\n  statuses: [open, in_progress, deferred, closed]\n  gates:\n"
         "    \"open -> closed\":\n      require_all: [ci]\n    \"in_progress -> closed\":\n      require_all: [{min_reviewers: 2}]\n"
         "    \"closed -> open\":\n      require_all: [ci]\n    \"open -> deferred\":\n      require_all: [ci]\n")
GATED = "".join((
    line("A-1", T), line("A-2", T, id="a-2"), line("A-3", T, id="a-3"), line("A-4", T, id="a-4"),
    line("A-5", T, id="a-5", status="in_progress"), line("A-6", T, id="a-6", status="in_progress"), line("A-7", T, id="a-7"),
    line("A-8", T, id="a-8"), line("A-9", T, id="a-9", status="closed", closed_at=T), line("A-10", T, id="a-10", status="closed", closed_at=T),
    line("A-11", T, id="a-11"), line("A-12", T, id="a-12", issue_type="epic"), line("A-13", T, id="a-13", issue_type="epic"),
    line("Child", T, id="a-14", status="closed", closed_at=T, dependencies=[link("a-14", "a-12", "parent-child")]),
    line("Child", T, id="a-15", status="closed", closed_at=T, dependencies=[link("a-15", "a-13", "parent-child")])))
PROVIDER = "".join((
    line("Y", T, id="b-1", status="closed", closed_at=T, labels=["provides:y"]), line("Z", T, id="b-2", labels=["provides:z"]),
    line("Label", T, id="b-3", status="closed", closed_at=T, labels=["y"]),
    line("Two", T, id="b-4", status="closed", closed_at=T, labels=["provides:Big", "provides:a:b"])))
WAITING = "".join((
    line("A-1", T, dependencies=[link("a-1", "external:x:y", "blocks")]),
    line("A-2", T, id="a-2", priority=1, dependencies=[link("a-2", "external:x:y", "blocks"), link("a-2", "a-3", "blocks")]),
    line("A-3", T, id="a-3", status="in_progress"), line("A-4", T, id="a-4", labels=["l"], dependencies=[link("a-4", "external:x:z", "blocks")]),
    line("A-5", T, id="a-5", priority=0, labels=["l"], dependencies=[link("a-5", "external:x:y", "conditional-blocks")]),
    line("A-6", T, id="a-6", priority=3, dependencies=[link("a-6", "external:x:y", "waits-for")]),
    line("A-7", T, id="a-7", priority=4, dependencies=[link("a-7", "external:x:y", "related")]),
    line("A-8", T, id="a-8", dependencies=[link("a-8", "external:X:y", "blocks")]),
    line("A-9", T, id="a-9", dependencies=[link("a-9", "a-10", "parent-child")]),
    line("A-10", T, id="a-10", issue_type="epic", dependencies=[link("a-10", "external:x:y", "blocks")])))


def without_slot(table, columns):
    """The orders that write the rows of TABLE again without their number: under the table's text without its first column."""
    names = ", ".join(columns)
    return (f"create temp table text_of_{table} as select sql from sqlite_master where type = 'table' and name = '{table}'",
            f"create temp table rows_of_{table} as select id as number, {names} from {table}", f"delete from {table}",
            "pragma writable_schema = on",
            f"update sqlite_master set sql = 'CREATE TABLE {table} ({names})' where type = 'table' and name = '{table}'",
            "pragma writable_schema = reset", f"insert into {table} (rowid, {names}) select number, {names} from rows_of_{table} order by number",
            "pragma writable_schema = on",
            f"update sqlite_master set sql = (select sql from text_of_{table}) where type = 'table' and name = '{table}'")


UNSLOTTED = (*without_slot("comments", ("issue_id", "author", "text", "created_at")),
             *without_slot("events", ("issue_id", "event_type", "actor", "old_value", "new_value", "comment", "created_at", "agent_name",
                                      "harness", "model")), "pragma schema_version = COOKIE")
EMPTY = ("delete from export_hashes", "delete from issues")  # an import of one plain issue leaves no other table with rows of issues
EMPTIED = {**{str(number): (*EMPTY, f"pragma user_version = {number}") for number in (0, 12, 13, 18, 20)},
           **{name: (*EMPTY, order, "pragma user_version = 12") for name, order in {
               "links": "insert into dependencies(issue_id, depends_on_id, type, created_at) values ('a-2', 'a-1', 'blocks', '2026-01-02T03:04:05Z')",
               "labels": "insert into labels values ('a-1', 'l')", "marks": "insert into dirty_issues values ('a-1', '2026-01-02T03:04:05Z')",
               "events": "insert into events(issue_id, event_type, actor, created_at) values ('a-1', 'created', 'x', '2026-01-02T03:04:05Z')",
               "tables": "drop table issues"}.items()}}
LACKING = {"comments":("drop table comments",), "labels": ("drop table labels",), "metadata": ("drop table metadata",),
           "occupancy": ("drop table capacity_occupancy",), "index": ("drop index idx_issues_status",),
           "column": ("drop index if exists idx_issues_pinned", "drop index if exists idx_issues_ready", "alter table issues drop column pinned")}
DATE_COLUMNS = {"issues": ("created_at", "updated_at", "closed_at", "due_at", "defer_until"), "dependencies": ("created_at",),
                "comments": ("created_at",), "events": ("created_at",)}
SECONDS = "cast(strftime('%s', {0}) as integer)"
DATE_FORMS = {"seconds": SECONDS, "millis": f"{SECONDS} * 1000 + 123", "micros": f"{SECONDS} * 1000000 + 123456",
              "nanos": f"{SECONDS} * 1000000000 + 123456789", "real": f"{SECONDS} + 0.25",
              "offset": "strftime('%Y-%m-%dT%H:%M:%S', {0}, '+2 hours') || '+02:00'", "zulu": "strftime('%Y-%m-%dT%H:%M:%S', {0}) || '.120Z'",
              "sqlite": "datetime({0})"}
DATES = {**{name: tuple(f"update {table} set " + ", ".join(f"{column} = {form.format(column)}" for column in columns)
                        for table, columns in DATE_COLUMNS.items()) for name, form in DATE_FORMS.items()},
         "empty": ("update issues set due_at = '', defer_until = '', deleted_at = '', compacted_at = ''",
                   "update issues set created_at = '' where id = 'a-1'", "update dependencies set created_at = ''",
                   "update comments set created_at = ''", "update events set created_at = ''"),
         "early": ("update issues set created_at = -5 where id = 'a-1'", "update issues set created_at = -1500.5 where id = 'a-2'",
                   "update dependencies set created_at = 0", "update comments set created_at = -10000000001"),
         "word": ("update issues set created_at = 'soon' where id = 'a-1'",), "blob": ("update issues set updated_at = x'3031' where id = 'a-1'",),
         "no_day": ("update issues set closed_at = '2026-02-30T03:04:05+00:00' where id = 'a-3'",),
         "link_word": ("update dependencies set created_at = 'soon'",), "comment_word": ("update comments set created_at = 'soon'",),
         "event_word": ("update events set created_at = 'soon'",), "defer_word": ("update issues set defer_until = 'soon' where id = 'a-1'",),
         "defer_day": ("update issues set defer_until = '2026-01-02' where id = 'a-1'",),
         "defer_days": ("update issues set defer_until = '2461000.25' where id = 'a-1'",)}
ENDED = "update issues set status = 'tombstone', closed_at = null, deleted_at = '2026-01-07T08:09:10+00:00' where id = '{}'"
WAITS = "insert into dirty_issues (issue_id, marked_at) values ('{}', '2026-01-07T08:09:{}+00:00')"
TOLD = ("update dependencies set created_at = 'soon'", "update comments set created_at = 'soon'")
LEFT = {"gone_word": (ENDED.format("a-3"), "update issues set created_at = 'soon' where id = 'a-3'"),
        "gone_end": (ENDED.format("a-3"), "update issues set deleted_at = 'soon' where id = 'a-3'"),
        "gone_related": (ENDED.format("a-1"), ENDED.format("a-2"), *TOLD),
        "waiting_word": (*DATES["word"], WAITS.format("a-1", 10)), "waiting_related": (*TOLD, WAITS.format("a-2", 10), WAITS.format("a-1", 11)),
        "waiting_all": (ENDED.format("a-3"), "update issues set deleted_at = 'soon' where id = 'a-3'", "update issues set updated_at = x'3031' where id = 'a-1'",
                        *TOLD, WAITS.format("a-2", 10), WAITS.format("a-1", 11))}
SHOWN = {"template": "update issues set is_template = 1, created_at = 'soon' where id = 'a-1'", "flagged": "update issues set pinned = 1, created_at = 'soon' where id = 'a-1'",
         "passing": "update issues set ephemeral = 1, created_at = 'soon' where id = 'a-1'",
         "waiting": "update issues set status = 'open', created_at = 'soon' where id = 'a-2'",
         "many": "insert into issues (id, title, created_at, updated_at) with recursive n(i) as (select 10 union all select i + 1 from n where i < 71) "
                 "select 'a-' || i, 'T', case i when 10 then 'soon' else '2026-01-02T03:04:05+00:00' end, '2026-01-02T03:04:05+00:00' from n"}
ADDED = ("insert into issues (id, title, created_at, updated_at, original_size, ephemeral) values "
         "('a-9', 'A-9', '2026-01-08T09:10:11+00:00', '2026-01-08T09:10:11+00:00', 0, {})")
DUE = "update issues set due_at = 'soon' where id = 'a-9'"
TOGETHER = ("insert into dependencies (issue_id, depends_on_id, type, created_at, created_by, metadata, thread_id) values "
            "('a-9', 'a-1', 'related', 'soon', 'x', '{}', '')", "insert into comments (issue_id, author, text, created_at) values ('a-9', 'x', 'Word', 'soon')")
MORE = {"alone_word": (ADDED.format(0), DUE), "alone_related": (ADDED.format(0), *TOGETHER), "passing_word": (ADDED.format(1), DUE),
        "passing_related": (ADDED.format(1), *TOGETHER), "passing_waiting": (ADDED.format(1), DUE, WAITS.format("a-9", 10)),
        "passing_due": (ADDED.format(1), DUE, *TOGETHER, *CHANGES["flush_needed"])}
PASSERS = ("insert into issues (id, title, status, created_at, updated_at, closed_at, original_size, ephemeral) values "
           "('a-9', 'A-9', 'open', '2026-01-08T09:10:11+00:00', '2026-01-08T09:10:11+00:00', null, 0, 1), "
           "('a-8', 'A-8', 'closed', '2026-01-08T09:10:11+00:00', '2026-01-08T09:10:11+00:00', '2026-01-08T09:10:11+00:00', 0, 1), "
           "('a-wisp-1', 'W', 'open', '2026-01-08T09:10:11+00:00', '2026-01-08T09:10:11+00:00', null, 0, 0)",)
BLANK = {"size": "update issues set original_size = null where id = 'a-1'",
         "texts": "update issues set owner = null, created_by = null, close_reason = null, closed_by_session = null, source_system = null, deleted_by = null, "
                  "delete_reason = null, original_type = null, sender = null where id in ('a-1', 'a-2')"}
DATED =(line("A-1", T, priority=1, labels=["l"], due_at=LATER, defer_until="2026-01-03T00:00:00Z")
         + line("A-2", "2026-01-05T06:07:08Z", id="a-2", status="in_progress", assignee="x", dependencies=[link("a-2", "a-1", "blocks")])
         + line("A-3", "2026-01-06T07:08:09Z", id="a-3", status="closed", closed_at="2026-01-06T07:08:09Z", close_reason="done"))
HASHED = line("A-1", T, description="d", design="e", acceptance_criteria="c", notes="n", status="in_progress", priority=1, issue_type="bug",
              assignee="x", owner="o", created_by="y", source_system="s", pinned=True, is_template=True, prerequisites="p")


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

    def worded(word):
        def steps(place):
            clean(place)
            br_in(place, "update", "a-1", "--status", word)
        return steps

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

    def lived(place):
        clean(place)
        for id_, text, second in (("a-1", "mine, a minute later", 60), ("a-1", "mine", 0), ("a-1", "mine, too", 0), ("a-6", "of six", 0)):
            br_in(place, "comments", "add", id_, text, now=str(int(NOW) + second))

    def lived_dirty(place):
        lived(place)
        br_in(place, "--no-auto-flush", "update", "a-2", "--title", "DB")

    def closed(place):
        clean(place)
        br_in(place, "close", "a-1")

    def asked(place):
        clean(place)
        for name, *filters in (("open", "--status", "open"), ("gone", "--status", "tombstone"), ("both", "--status", "open", "--status", "tombstone"),
                               ("all", "--all"), ("any",)):
            br_in(place, "query", "save", name, *filters)
        br_in(place, "close", "a-3")
        br_in(place, "delete", "a-2", "a-3", "--force")

    def outside(place):
        clean(place)
        br_in(place, "delete", "a-3", "--force")
        br_in(place, "--no-auto-flush", "label", "add", "a-2", "x")

    def policed(*args):
        def steps(place):
            clean(place)
            with open(os.path.join(place, ".beads", "policy.yaml"), "w", encoding="utf-8") as f:
                f.write("close_policy:\n  require_close_reason: {enabled: true, min_length: 5}\n")
            br_in(place, "close", "a-1", "--reason", *args)
        return steps

    def gated(place):
        clean(place)
        with open(os.path.join(place, ".beads", "policy.yaml"), "w", encoding="utf-8") as f:
            f.write(GATES)

        def report(id_, to, provider, status, gate="ci"):
            br_in(place, "gate", "report", id_, "--gate", gate, "--provider", provider, "--status", status, "--to", to)
        report("a-1", "closed", "gh", "pass")
        report("a-2", "closed", "b", "fail")
        report("a-2", "closed", "A", "fail", gate="CI")
        report("a-3", "closed", "gh", "pass")
        br_in(place, "update", "a-3", "--status", "in_progress")
        br_in(place, "update", "a-3", "--status", "open")
        report("a-5", "closed", "reviewer:ann", "pass", gate="min_reviewers")
        report("a-5", "closed", "Reviewer:Ann", "pass", gate="min_reviewers")
        report("a-6", "closed", "reviewer:ann", "pass", gate="min_reviewers")
        report("a-6", "closed", "reviewer-bob", "pass", gate="min_reviewers")
        report("a-7", "closed", "gh", "pass")
        report("a-7", "closed", "gh", "fail")
        report("a-8", "closed", "x", "fail")
        report("a-8", "closed", "y", "pass")
        report("a-9", "open", "gh", "pass")
        report("a-11", "deferred", "gh", "pass")
        report("a-12", "closed", "gh", "pass")
        report("a-13", "closed", "gh", "fail")

    def talked(place):
        clean(place)
        br_in(place, "comments", "add", "a-1", "hi")
        br_in(place, "comments", "add", "a-1", "ho")
        br_in(place, "update", "a-1", "--priority", "1")

    def rich(place):
        clean(place)
        br_in(place, "comments", "add", "a-3", "hi")
        br_in(place, "ready", "--json")

    def changed(start, orders):
        def steps(place):
            start(place)
            db = sqlite3.connect(os.path.join(place, ".beads", "beads.db"))
            cookie = db.execute("pragma schema_version").fetchone()[0]
            for order in orders:
                if db.execute(order.replace("COOKIE", str(cookie))).rowcount == 0:
                    sys.exit(f"make.py: {order} changed nothing")
            db.commit()
            db.execute("pragma wal_checkpoint(truncate)")
            db.close()
        return steps

    def in_wal(start, order):
        """The order done by SQLite and left in the WAL, which the last connection would empty as it closes."""
        def steps(place):
            start(place)
            paths = [os.path.join(place, ".beads", "beads.db" + end) for end in ("", "-wal", "-shm")]
            db = sqlite3.connect(paths[0])
            db.execute("pragma wal_checkpoint(truncate)")
            db.execute(order)
            db.commit()
            files = []
            for path in paths:
                with open(path, "rb") as f:
                    files.append(f.read())
            db.close()
            for path, data in zip(paths, files):
                with open(path, "wb") as f:
                    f.write(data)
        return steps

    def stored_then(kind, pairs):
        """The files of a KIND that databases.json holds, as they are, then PAIRS rows of `metadata` written and deleted by SQLite,
        each in a commit of its own, and left in the WAL as in_wal leaves them. No `br`: it doesn't write the same bytes twice."""
        def steps(place):
            beads = os.path.join(place, ".beads")
            for name, data in out[kind].items():
                with open(os.path.join(beads, name), "wb") as f:
                    f.write(gzip.decompress(base64.b64decode(data[3:])))
            paths = [os.path.join(beads, "beads.db" + end) for end in ("", "-wal", "-shm")]
            db = sqlite3.connect(paths[0])
            db.execute("pragma wal_autocheckpoint = 0")
            for _ in range(pairs):
                db.execute("insert into metadata values ('more', 'x')")
                db.commit()
                db.execute("delete from metadata where key = 'more'")
                db.commit()
            files = []
            for path in paths:
                with open(path, "rb") as f:
                    files.append(f.read())
            db.close()
            for path, data in zip(paths, files):
                with open(path, "wb") as f:
                    f.write(data)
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
             **{kind: (line("A-1", T), changed(settled, orders), "") for kind, orders in CHANGES.items()},
             "rich": (RICH, rich, ""),
             **{kind: (RICH, changed(rich, orders), "") for kind, orders in CHANGES_OF_RICH.items()},
             "wide": (WIDE, clean, ""), "loose": (LOOSE, clean, ""), "lived": (LIVED, lived, ""), "lived_dirty": (LIVED, lived_dirty, ""),
             "lone": (LONE, clean, ""),
             "lone_upper": (LONE, changed(clean, ("pragma foreign_keys = off", "update issues set id = 'A-1.1' where id = 'a-1.1'")), ""),
             "lived_whole": (LIVED_WHOLE, lived, ""), "lived_agreed": (LIVED_AGREED, lived, ""),
             "lived_passing": (LIVED, changed(lived, ("update issues set ephemeral = 1 where id = 'a-6'",)), ""),
             "lived_sequence_low": (LIVED, changed(lived, ("update sqlite_sequence set seq = 1 where name = 'comments'",)), ""),
             "lived_agreed_high": (LIVED_AGREED, changed(lived, ("update sqlite_sequence set seq = 50 where name = 'comments'",)), ""),
             "lived_agreed_low": (LIVED_AGREED, changed(lived, ("update sqlite_sequence set seq = 1 where name = 'comments'",)), ""),
             "upper": (line("A-1", T) + line("A-2", T, id="a-2"), changed(clean, ("update issues set id = 'A-9' where id = 'a-2'",)), ""),
             "passing": (line("A-1", T) + line("A-2", T, id="a-2"), changed(clean, ("update issues set ephemeral = 1 where id = 'a-2'",)), ""),
             "passing_by_id": (line("A-1", T) + line("A-2", T, id="a-2"), changed(clean, ("update issues set id = 'a-wisp-2' where id = 'a-2'",)), ""),
             "asked": (line("A-1", T, labels=["l"]) + line("A-2", T, id="a-2", labels=["l"]) + line("A-3", T, id="a-3") + line("A-4", T, id="a-4", issue_type="bug"),
                       asked, ""),
             "passers": (line("A-1", T) + line("A-2", T, id="a-2"), changed(clean, PASSERS), ""),
             "outside": (line("A-1", T, labels=["l"])
                         + line("A-2", T, id="a-2", labels=["l"], dependencies=[link("a-2", "external:p:x", "blocks"), link("a-2", "external:p:y:z", "waits-for")])
                         + line("A-3", T, id="a-3"), outside, ""),
             "twins": (line("A-1", T, comments=[said(1), said(2)]), clean, ""),
             **{f"lost_{name}": (line("A-1", T) + line("A-2", T, id="a-2", dependencies=[link("a-2", "a-1", "blocks")]), changed(clean, orders), "")
                for name, orders in {**{name: (order,) for name, order in LOST.items()},
                                     "many": tuple(LOST[name] for name in ("labels", "events", "close", "gate"))}.items()},
             "elsewhere": (line("A-1", T, dependencies=[link("a-1", "external:x:y", "blocks")]), clean, ""),
             "hashed": (HASHED, clean, ""), "hashed_otherwise": (HASHED, changed(clean, ("update issues set content_hash = 'x'",)), ""),
             "paired": (line("A-1", T) + line("A-2", T, id="a-2", dependencies=[
                 link("a-2", "a-1", "blocks"), link("a-2", "a-1", "blocks", created_at=LATER, created_by="y"),
                 link("a-2", "a-1", "blocks", created_at=LATER, created_by="z")]), clean, ""),
             **{f"worded_{word}": (line("A-1", T) + line("A-2", T, id="a-2", dependencies=[link("a-2", "a-1", "blocks")]),
                                   worded(word), "")
                for word in ("done", "complete", "completed", "finished", "resolved")},
             "worded_alone": (line("A-1", T), worded("done"), ""),
             "worded_waiting": (line("A-1", T, dependencies=[link("a-1", "a-2", "blocks")]) + line("A-2", T, id="a-2"), worded("done"), ""),
             "worded_stale": (line("A-1", T) + line("A-2", T, id="a-2", dependencies=[link("a-2", "a-1", "blocks")]),
                              changed(worded("done"), ("update metadata set value = 'stale' where key = 'blocked_cache_state'",)), ""),
             "closed": (line("A-1", T) + line("A-2", T, id="a-2", is_template=True), closed, ""),
             "below": (line("A-1", T, original_size=-1, compaction_level=-129) + line("A-2", T, id="a-2", original_size=-32768, compaction_level=-32769)
                       + line("A-3", T, id="a-3", original_size=-(1 << 31), compaction_level=-(1 << 31) + 1), clean, ""),
             "policed": (line("A-1", T), policed("done now"), ""),
             "policed_past": (line("A-1", T), policed("x", "--bypass-policy", "--bypass-reason", "why"), ""),
             "bypassed": (line("A-1", T) + line("A-2", LATER, id="a-2", status="closed", closed_at=LATER, bypassed_policy=True), clean, ""),
             "bypassed_odd": (line("A-1", T) + line("A-2", LATER, id="a-2", status="closed", closed_at=LATER, bypassed_policy=True),
                              changed(clean, ("update close_metadata set bypassed_policy = 2",)), ""),
             "bypassed_empty": (line("A-1", T) + line("A-2", LATER, id="a-2", status="closed", closed_at=LATER, bypassed_policy=True,
                                                      policy_gates_fired=[]), clean, ""),
             "bypassed_nothing": (line("A-1", T) + line("A-2", LATER, id="a-2", status="closed", closed_at=LATER, bypassed_policy=True,
                                                        bypass_reason="")
                                  + line("A-3", LATER, id="a-3", status="closed", closed_at=LATER, bypassed_policy=True), clean, ""),
             **{f"version_{number}{end}": (line("A-1", T), changed(start, (f"pragma user_version = {number}",)), "")
                for number in (0, 12, 18, 20) for end, start in (("", clean), ("_dirty", dirty))},
             **{f"old_{name}": (OLD, changed(clean, ("pragma ignore_check_constraints = on", *orders, "pragma user_version = 12")), "")
                for name, orders in CHANGES_OF_OLD.items()},
             "version_0_viewed": (line("A-1", T), changed(clean, (VIEW, "pragma user_version = 0")), ""),
             "version_0_indexed": (line("A-1", T), changed(clean, ("create index more on issues(title)", "pragma user_version = 0")), ""),
             "version_0_tabled": (line("A-1", T), changed(clean, ("create table more(x)", "pragma user_version = 0")), ""),
             **{f"version_0_index_{name}": (line("A-1", T), changed(clean, (
                 "create index more on issues(title)", "pragma writable_schema = on", f"update sqlite_master set {change} where name = 'more'",
                 "pragma user_version = 0")), "") for name, change in {
                     "two": "sql = 'CREATE INDEX more ON issues(title, status)'", "column": "sql = 'CREATE INDEX more ON issues(title, nothing)'",
                     "tail": "sql = 'CREATE INDEX more ON issues(itle)'", "front": "sql = 'CREATE INDEX more ON issues(titl)'",
                     "none": "sql = 'CREATE INDEX more ON issues()'", "open": "sql = 'CREATE INDEX more ON issues(title'",
                     "end": "sql = 'CREATE INDEX more ON issues(title) x'", "name": "sql = 'CREATE INDEX less ON issues(title)'",
                     "table": "tbl_name = 'labels'", "type": "type = 'table'",
                     "word": "tbl_name = 'labels', sql = 'CREATE INDEX more ON labels(PRIMARY)'",
                     "onto": "tbl_name = 'idx_dependencies_blocking', sql = 'CREATE INDEX more ON idx_dependencies_blocking(type)'",
                     "typed": "type = 'table', tbl_name = 'events', sql = 'CREATE INDEX more ON events(actor)'",
                     "elsewhere": "tbl_name = 'config', sql = 'CREATE INDEX more ON metadata(value)'",
                     "comma": "sql = 'CREATE INDEX more ON issues(title,)'", "digit": "sql = 'CREATE INDEX more ON issues(1)'",
                     "words": "sql = 'CREATE INDEX more ON issues(title NOPE)'", "unit": "sql = 'CREATE INDEX more ON issues(1x)'",
                     "dollar": "name = 'more$', sql = 'CREATE INDEX more$ ON issues(title)'",
                     "number": "name = '1more', sql = 'CREATE INDEX 1more ON issues(title)'",
                     "select": "name = 'select', sql = 'CREATE INDEX select ON issues(title)'"}.items()},
             **{f"version_0_schema_{name}": (line("A-1", T), changed(clean, (
                 "pragma writable_schema = on", *orders, "pragma user_version = 0")), "") for name, orders in FITTING.items()},
             **{f"version_{number}_in_wal": (line("A-1", T), in_wal(clean, f"pragma user_version = {number}"), "") for number in (12, 18, 20)},
             "freed_wal_big": (line("A-1", T), stored_then("freed", 600), ""),
             "gated": (GATED, gated, ""), "unslotted": (line("A-1", T), changed(talked, UNSLOTTED), ""),
             "provider": (PROVIDER, clean, ""), "waiting": (WAITING, clean, ""),
             "related": (line("A-1", T, dependencies=[link("a-1", "external:x:y", "related")]) + line("A-2", T, id="a-2"), clean, ""),
             **{f"lacking_{name}": (line("A-1", T, labels=["l"]) + line("A-2", T, id="a-2"), changed(talked, orders), "")
                for name, orders in LACKING.items()},
             **{f"odd_dates_{name}": (DATED, changed(talked, orders), "") for name, orders in DATES.items()},
             **{f"odd_{name}": (DATED, changed(talked, orders), "") for name, orders in LEFT.items()},
             **{f"odd_shown_{name}": (DATED, changed(talked, (order,)), "") for name, order in SHOWN.items()},
             **{f"odd_{name}": (DATED, changed(talked, orders), "") for name, orders in MORE.items()},
             **{f"blank_{name}": (DATED, changed(talked, (order,)), "") for name, order in BLANK.items()},
             **{f"unhashed{name}": (line("A-1", T) + line("A-2", T, id="a-2"), changed(clean, (f"update issues set content_hash = null{which}",)), "")
                for name, which in (("", ""), ("_one", " where id = 'a-1'"))},
             **{f"emptied_{name}": (line("A-1", T), changed(clean, orders), "") for name, orders in EMPTIED.items()},
             "wide_older": (WIDE, changed(clean, (OLDER,)), ""), "loose_older": (LOOSE, changed(clean, (OLDER,)), ""),
             **{f"nobody{name}": (line("A-1", T) + line("A-2", T, id="a-2", dependencies=[link("a-2", "a-404", "blocks")]), steps, "")
                for name, steps in (("", clean), ("_unimported", changed(clean, CHANGES["unimported"])))},
             **{f"older_{name}": (line("A-1", T) + row, changed(clean, (OLDER,)), "") for name, row in {
                 "plain": line("A-2", T, id="a-2", dependencies=[link("a-2", "a-1", "blocks"), link("a-2", "a-1", "blocks", created_at=LATER)]),
                 "nobody": line("A-2", T, id="a-2", dependencies=[link("a-2", "a-404", "blocks")]),
                 "nobody_first": line("A-2", T, id="a-2", dependencies=[link("a-2", "a-404", "blocks"), link("a-2", "a-1", "blocks")]),
                 "ephemeral": line("E", T, id="a-2", ephemeral=True),
                 "passing": line("E", T, id="a-2", ephemeral=True) + line("A-3", T, id="a-3", dependencies=[link("a-3", "a-2", "blocks")]),
                 "tomb": line("T", T, id="a-2", status="tombstone", deleted_at=T)}.items()}}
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
