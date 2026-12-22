# State of the port of beads_rattle

Phase: 6 of the seventh slice (what stands beside the file: PARITY, rounds 18 to 29). The six slices before it are at phase 6 too.
Date: 2026-12-22. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`, with `br`'s command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands
(13 more are groups of others), and 461 of 521 options, with 12 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          6467 cases, 6467 named by a clause
check-spec:          ADMITTED, 34 modules, 2110 declarations, 0 refused; 1125 equations (vectors.py); 5342 cases left to the
                     program, about the line and the folder
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "PASS", "passed": 5675, "refused_as_agreed": 792, "failed": 0, "unclear": 0, "pending": 0, "cases": 6467}
conform (beads.o3):  the same
plant-bugs (spec):   221 of 221 caught, in round 28. The spec is the same since, and has more equations
plant-bugs (code):   101 of 101 caught, in round 28. The core is the same since
plant-bugs (shell):  701 of 701 caught, in six parts: the 45 about older schemas on these programs, the other 656 two builds earlier. One
                     survived first, and showed a condition that decided nothing. The last check of each unchanged copy passed
merge_check:         seeds 14 to 23: 5,000 pairs of a database and a changed file, with a write for each, 0 differing, and none
                     refused without a reason. On the two builds before these; what changed since is in PARITY
random files:        6,000 reads, seed 88: 0 differing, 19 refused. 6,000 writes, seed 87: 0 differing, 12 refused
field table:         20,664 reads: 0 differing, 225 refused. 13,776 writes: 0 differing, 150 refused
corpus_check:        {"files": 246, "questions": 11233, "wrong": 0, "refused_without_a_number": 0}, on the build before these, and
                     its 481 questions to `blocked` again on these
yamldiff:            1,000,000 random files, 1,000,000 made ones, 2,000,000 with an actor and as many with a prefix: 0 dangerous.
                     In round 27, and the reader is the same since
store_check:         147 copies of real databases, 13 of them refused by the setup. `list`: 118 answered, all as br with its
                     database, 16 refused, and br fails in 10 of those. `show`: 101. `comments add`: 85 answered, 49 refused, and
                     br fails in 18 of those; with --no-db 87 and 47. 0 wrong
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`). `compare_random.py` needs
`--answers 5` as well, beside `--may-refuse 7`: `dep cycles` answers with status 5, and without the option an agreed refusal of
such a case counts as a difference. One of seed 88 did, in a first run.

**Known to be wrong**, and mended in the next round's draft: where `issues.jsonl` is a named pipe, each command of the port waits
without end, a write with its locks held. `br` refuses at once.

**Goldens that are gone**: `add_db_settled_cert_fifo` and `db_list_settled_cert_fifo_later`. With a named pipe as the certificate of the
WAL `br` fails in some runs and answers in others, 1 of 6 for each, and both goldens held an answer that came three times in a row. The
port refuses there now. Other cases hold what `br` does each time.

The rule for guard files of another group (`is_loose`) was compared with `br` in 252 combinations of modes, by a trial outside of the
goldens: `legacy/oracle.py` can't make a file of another group yet.

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323, 85bf7fa to 2a85efd, 4e0e5d4 to
8b9e408, and cdd2543), so not each commit holds together. The gates above are those of this one. The message of cdd2543 calls
`shell/src/store/old.rt` a previous store that was kept. It isn't: it reads databases whose schema is older.

**Next**, each with a draft that is compared with `br` already:
1. `sync --flush-only` where nothing is to be written, and `sync --status` (32,201 calls in 30 days together). Its spec is admitted, its
   core is proved, and its draft builds; its gates on the build host are next.
2. `update` (62,117 calls in 30 days; by use `--status`, `--append-notes`, `--assignee`, `--description-file`, `--claim`,
   `--transition-comment`).
3. `close` (18,979 calls). Its spec is admitted, and a trial build of its core passes.

Then the export of what only the database has, `create` and `dep add`. And reads from the largest databases, which take the
port longer than `br` once its import is done (REPORT).

Waiting for an answer: the owner's agreement to DISC-001 to DISC-026 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
