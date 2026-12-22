# State of the port of beads_rattle

Phase: 6 of the seventh slice (what stands beside the file: PARITY, rounds 18 to 27). The six slices before it are at phase 6 too.
Date: 2026-12-21. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`, with `br`'s command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands
(13 more are groups of others), and 461 of 521 options, with 12 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          4508 cases, 4508 named by a clause
check-spec:          ADMITTED, 34 modules, 2106 declarations, 0 refused; 1121 equations (vectors.py); 3387 cases left to the
                     program, about the line and the folder
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "PASS", "passed": 3882, "refused_as_agreed": 626, "failed": 0, "unclear": 0, "pending": 0, "cases": 4508}
conform (beads.o3):  the same
plant-bugs (spec):   216 of 216 caught
plant-bugs (code):   99 of 99 caught
random files:        6,000 reads, seed 84: 0 differing, 25 refused. 6,000 writes, seed 83: 10 refused, and 1 differing where both
                     refuse: a year of three digits, which br reads (DISC-004) and then fails to write
field table:         20,664 reads: 0 differing, 225 refused. 13,776 writes: 0 differing, 150 refused
yamldiff:            1,000,000 random files, 1,000,000 made ones, 2,000,000 with an actor and as many with a prefix: 0 dangerous
store_check:         147 copies of real databases, 13 of them refused by the setup. `list`: 48 answered, all as br with its
                     database, 86 refused. `comments add`: 25 answered, 109 refused; with --no-db 87 and 47. 0 wrong. On the
                     commit before, whose shell and spec are these
```

Not yet run on this code: the planted bugs of the shell in one run (538; 378 were caught on 8e41396, and the others on the code of
round 27 as they came), and the real trackers' files (`corpus_check.py`), which last passed on 8e41396.

**Known to be wrong**: where `br`'s database holds a comment that `br` made there, and an earlier one of the same day that it imported,
`br` prints its own first: it sorts by the date's text, which has a space in the one and a `T` in the other. The port sorts by the
time. It showed on the two largest real trackers. The next round mends it.

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323, and 85bf7fa to 2a85efd), so not each
commit holds together. The gates above are those of this one.

**Next**: reads from `br`'s database. The shell writes the rows as their export, merges the lines of a changed file into them as
`br`'s import does (`stream_import_actions_in_tx`, src/sync/mod.rs), and gives the core that text. A draft in Python did so on the
copies of store_check.py: of the 86 trackers where the port refuses `list`, 67 gave `br`'s answers to all nine questions, and 2
more all but the order of comments above. The others: a database that is damaged or older, or `br` fails, or the port refuses a line.

Then `update` (62,117 calls in 30 days; by use `--status`, `--append-notes`, `--assignee`, `--description-file`, `--claim`,
`--transition-comment`), read at the tag (`git show v0.7.6:src/cli/commands/update.rs`). What decides there, read so far:
- Every named field is written again, even with its old value; an unchanged priority is the exception. updated_at and the hash
  then change.
- The whole issue is validated after the change, so a record that `br` reads but that fails validation can't be updated.
  Such a record has, for instance, a `created_at` after now, a `closed_at` on an open issue, or an id of another form.
- The overwrite guard decides the exit only for a new text under half the old length in characters. Its other tier is a
  warning on stderr.
- `--claim` and `--status in_progress` refuse an issue with start blockers, which are the blocked map without its child and
  parent refs.
- Any `policy.yaml` can change the answer (transitions, gates, capacity).

Then `sync`, `create`, `close` and `dep add`.

Waiting for an answer: the owner's agreement to DISC-001 to DISC-026 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
