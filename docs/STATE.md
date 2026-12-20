# State of the port of beads_rattle

Phase: 6 of the fifth slice (`comments add`, the first write). The four slices before it are at phase 6 too.
Date: 2026-12-20. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands (13 more are groups of others), and 492 of
521 options, with 10 more in part.

Last gates, on the tree of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          1225 cases, 1225 named by a clause
check-spec:          ADMITTED, 34 modules, 2065 declarations, 0 refused; 1080 equations (vectors.py, goldens 1f8730d7…)
plant-bugs (spec):   212 CAUGHT in two runs, the second after the build host restarted: 27, then {"verdict": "PASS",
                     "planted": 185, "CAUGHT": 185, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true}
build:               bazel build //...  exit 0
plant-bugs (code):   98 CAUGHT in two runs: 15, then {"verdict": "PASS", "planted": 83, "CAUGHT": 83, "SURVIVED": 0}
plant-bugs (shell):  132 of 132 CAUGHT on the shell of 2176dea, which this commit doesn't change
conform (beads):     {"verdict": "PASS", "passed": 1108, "refused_as_agreed": 117, "failed": 0, "unclear": 0, "pending": 0, "cases": 1225}
conform (beads.o3):  the same
random:              {"verdict": "PASS", "cases": 6000, "seed": 41, "differing": [], "refused": 20}
field table:         {"verdict": "PASS", "cases": 14391, "seed": 1, "differing": [], "refused": 192}
real trackers:       {"files": 246, "questions": 9097, "wrong": 0, "refused_without_a_number": 0}
store_check:         147 copies of real databases: 30 answered, all as br with its database; 104 refused; 13 refused by the
                     setup; 0 wrong
yamldiff:            4,000,000 made-up files and 4,000,000 actors: 0 dangerous; 230 real files alike
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

store_check and yamldiff ran on the code before this commit, which changes neither `store.rt` nor the YAML reader.

Fixed in this commit: an id longer than 105 bytes, which `br`'s import refuses (`MAX_ID_LENGTH`, 64 + 1 + 40), and the reader
of S2 read when numbers behind dots took it there (PARITY, round 13).

Open, and fixed next (PARITY, round 15): the command line. The shell reads one spelling of each option and calls every other
word wrong use (2). `br` reads its line with clap 4.6.7, and answers `--status=open`, `-sopen`, `-as open`, `-q`,
`--no-color`, `-v`, a global option before the command, `--` before an id, `comment`, `--robot` and `--format json`. A draft
of 73 cases, outside the port's folder, differs on 45 of the 60 on ported commands. The next commit has
`shell/src/line.rt`, a reader with all of `br`'s options for each ported command, also those it refuses (7, DISC-024).

Next: the command line, above. Then `update` (62,117 calls in 30 days; by use `--status`, `--append-notes`, `--assignee`, `--description-file`, `--claim`,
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

Waiting for an answer: the owner's agreement to DISC-001 to DISC-022 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
