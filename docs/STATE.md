# State of the port of beads_rattle

Phase: 6 of the seventh slice (what stands beside the file: PARITY, rounds 18 to 28). The six slices before it are at phase 6 too.
Date: 2026-12-22. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`, with `br`'s command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands
(13 more are groups of others), and 461 of 521 options, with 12 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          5578 cases, 5578 named by a clause
check-spec:          ADMITTED, 34 modules, 2110 declarations, 0 refused; 1125 equations (vectors.py); 4453 cases left to the
                     program, about the line and the folder
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "PASS", "passed": 4912, "refused_as_agreed": 666, "failed": 0, "unclear": 0, "pending": 0, "cases": 5578}
conform (beads.o3):  the same
plant-bugs (spec):   221 of 221 caught
plant-bugs (code):   101 of 101 caught
plant-bugs (shell):  624 of 624 caught, in eleven parts. One, shell_union_date_unseen, survived first, got its case, and was caught
                     when planted again. In parts 7, 8 and 11 the last check of the unchanged copy failed once: see below
merge_check:         seeds 2 to 7: 3,000 pairs of a database and a changed file, 0 differing
random files:        6,000 reads, seed 86: 0 differing, 25 refused. 6,000 writes, seed 85: 0 differing, 12 refused
field table:         20,664 reads: 0 differing, 225 refused. 13,776 writes: 0 differing, 150 refused
corpus_check:        {"files": 246, "questions": 11233, "wrong": 0, "refused_without_a_number": 0}
yamldiff:            1,000,000 random files, 1,000,000 made ones, 2,000,000 with an actor and as many with a prefix: 0 dangerous.
                     In round 27, and the reader is the same since
store_check:         147 copies of real databases, 13 of them refused by the setup. `list`: 118 answered, all as br with its
                     database, 16 refused, and br fails in 10 of those. `show`: 83. `comments add`: 25 answered, 109 refused; with
                     --no-db 87 and 47. 0 wrong
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

**Not explained**: in three of the eleven parts of the shell's bugs the unchanged copy passed before the first bug and failed after the
last. The three ended within three minutes of each other, on a busy host. By Bazel's log the build was fine, so a case failed, and the
tool didn't say which. The same check on the same copies then passed fifteen times out of fifteen. The likely cause is a case that met
its limit of 10 seconds. The tool prints the end of that check now.

**Known to be wrong**, and mended in the next round's draft:
- Where a write beside a changed file has to be refused, `br` fails while it imports, holding two locks. The port takes the file's
  lock as well, and leaves its empty file behind. No answer and no tracker is different.
- With `--no-db` and no `issues.jsonl` a write fails in both, and `br` leaves the empty file of that lock, which the port doesn't.
- With a named pipe as the certificate of the WAL, `br` fails in some runs and answers in others, where it writes to its database: in
  1 of 6 for `add_db_settled_cert_fifo`, and in 1 of 6 for `db_list_settled_cert_fifo_later`. Both goldens hold an answer that came three
  times in a row. The port answers there, and should refuse.

The rule for guard files of another group (`is_loose`) was compared with `br` in 252 combinations of modes, by a trial outside of the
goldens: `legacy/oracle.py` can't make a file of another group yet.

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323, 85bf7fa to 2a85efd, and 4e0e5d4 to
8b9e408), so not each commit holds together. The gates above are those of this one.

**Next**, each with a draft that is compared with `br` already:
1. Writes beside a changed file, and beside a database whose schema is below version 13 (DISC-022: 91 of the 134 real databases).
2. `sync --flush-only` where nothing is to be written, and `sync --status` (32,201 calls in 30 days together).
3. `update` (62,117 calls in 30 days; by use `--status`, `--append-notes`, `--assignee`, `--description-file`, `--claim`,
   `--transition-comment`).

Then `close`, the export of what only the database has, `create` and `dep add`. And reads from the largest databases, which take the
port 4.5 to 7.6 s and `br` 0.3 to 4.8 s (REPORT).

Waiting for an answer: the owner's agreement to DISC-001 to DISC-026 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
