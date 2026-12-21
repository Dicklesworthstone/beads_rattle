# State of the port of beads_rattle

Phase: 6 of the sixth slice (the command line as `br` reads it). The five slices before it are at phase 6 too.
Date: 2026-12-20. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`, with `br`'s command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands
(13 more are groups of others), and 461 of 521 options, with 12 more in part.

Last gates, on the tree of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          1499 cases, 1499 named by a clause
check-spec:          ADMITTED, 34 modules, 2066 declarations, 0 refused; 1081 equations (vectors.py, goldens 2f2a46cc…);
                     418 cases left to the program, about the line and the folder
plant-bugs (spec):   212 of 212 CAUGHT on the spec of 1fef1a2, which this commit doesn't change
build:               bazel build //...  exit 0
plant-bugs (code):   98 of 98 CAUGHT on the core of 1fef1a2, which this commit doesn't change
plant-bugs (shell):  165 of 165 CAUGHT, in three jobs side by side: 55, 55 and 54 with "SURVIVED": 0, "TIMEOUT": 0 and
                     "passes_after": true, and one that didn't build (`shell_line_attached_dropped`), corrected and caught
conform (beads):     {"verdict": "PASS", "passed": 1325, "refused_as_agreed": 174, "failed": 0, "unclear": 0, "pending": 0, "cases": 1499}
conform (beads.o3):  the same
random:              {"verdict": "PASS", "cases": 6000, "seed": 41, "statuses": {"7": 2326, "0": 3477, "5": 197}, "differing": [], "refused": 20}
field table:         {"verdict": "PASS", "cases": 14391, "seed": 1, "statuses": {"7": 8807, "0": 5584}, "differing": [], "refused": 192}
real trackers:       {"files": 246, "questions": 9096, "wrong": 0, "refused_without_a_number": 0}; 14 of the files are
                     in use, and changed since the last run
store_check:         147 copies of real databases: 30 answered, all as br with its database; 104 refused; 13 refused by the
                     setup; 0 wrong
yamldiff:            4,000,000 made-up files and 4,000,000 actors: 0 dangerous; 230 real files alike
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

store_check and yamldiff ran on the code before this commit, which changes neither `store.rt` nor the YAML reader. The real
trackers ran before the last change of the oracle, which they don't use: they run `br` itself. The shell plants ran before
the three cases of round 17 were added, on the same shell.

Fixed in this commit (PARITY, rounds 15 to 17): the command line. `shell/src/line.rt` reads it as clap 4.6.7 does with
`br`'s arguments, and has all of `br`'s options for each ported command, also those that the port refuses (7, DISC-024).
The shell had read one spelling of each option and called every other wrong use (2). 274 new cases, and three repins of the
oracle: it finds the command as clap does, and takes status 5 of `dep cycles` as an answer in each format, unless `br`
reports an error (PARITY, round 17). All 1,225 earlier goldens stayed equal byte for byte. An automatic sweep committed parts
of this work before its gates had run, as cf8f470 (228 of its cases have no golden there), e527dee and 2b4d0d7. The gates
above are those of this commit, and no other.

Next: `update` (62,117 calls in 30 days; by use `--status`, `--append-notes`, `--assignee`, `--description-file`, `--claim`,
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

Waiting for an answer: the owner's agreement to DISC-001 to DISC-024 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
