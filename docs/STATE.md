# State of the port of beads_rattle

Phase: 6 of the seventh slice (what stands beside the file: PARITY, rounds 18 to 26). The six slices before it are at phase 6 too.
Date: 2026-12-21. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`, with `br`'s command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands
(13 more are groups of others), and 461 of 521 options, with 12 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          3610 cases, 3610 named by a clause
check-spec:          ADMITTED, 34 modules, 2088 declarations, 0 refused; 1103 equations (vectors.py); 2507 cases left to the
                     program, about the line and the folder
plant-bugs (spec):   212 of 212 CAUGHT, in four jobs of 53, each with "passes_after": true
build:               bazel build //...  exit 0
plant-bugs (code):   98 of 98 CAUGHT, in four jobs of 25, 25, 24 and 24, each with "passes_after": true
plant-bugs (shell):  378 of 378 CAUGHT, in twelve jobs; three of them again with another `expect` (PARITY, round 26)
conform (beads):     {"verdict": "PASS", "passed": 3195, "refused_as_agreed": 415, "failed": 0, "unclear": 0, "pending": 0, "cases": 3610}
conform (beads.o3):  the same
random:              {"verdict": "PASS", "cases": 6000, "seed": 41, "statuses": {"7": 2326, "0": 3477, "5": 197}, "differing": [], "refused": 20}
field table:         {"verdict": "PASS", "cases": 14391, "seed": 1, "statuses": {"7": 8807, "0": 5584}, "differing": [], "refused": 192}
real trackers:       corpus_check.py on 246 files, 11,233 questions: 0 wrong, 0 refused without a number
store_check:         147 copies of real databases, 13 of them refused by the setup. `list`: 21 answered, all as br with its
                     database, 113 refused. `comments add`: 25 answered, 109 refused; with --no-db 87 and 47. 0 wrong
yamldiff:            4,000,000 made-up files and 4,000,000 actors: 0 dangerous; 230 real files alike
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

yamldiff ran on 2026-12-20, on the same YAML reader.

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323), so not each commit holds together.
The gates above are those of this one.

**Known to be wrong, and next** (round 27). Three holes that the gates above don't see:
- A value changed in `br`'s database by hand (a title, a label, a link or their order, the table of who waits, the reason of a
  policy, the hash of a line) is printed by `br`, and the port answers from the file.
- A prefix of new ids that `br` can't use (`issue_prefix: ""`), in any layer of the configuration, fails every command of `br`.
- A whole number from 2^64 to 2^128-1 anywhere in the configuration fails `br`'s YAML reader. The 4,000,000 made-up files had no
  number at the limits of a type.

Then the speed of `comments add` in the core: 14 s with `--no-db` on 8,378 issues, since `links_of` and `link_marks` look each
link's target up in a list of all ids (`is_there`), which is quadratic. `br` takes 19 s there, for its own reasons.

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
