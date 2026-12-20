# State of the port of beads_rattle

Phase: 6 of the fifth slice (`comments add`, the first write). The four slices before it are at phase 6 too.
Date: 2026-12-20. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`,
and `comments add`. `docs/SURFACE.tsv` has what is left of `br`: 79 of 101 commands (13 more are groups of others), and 492 of
521 options, with 10 more in part.

Last gates, on the tree of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
check-spec:          ADMITTED, 34 modules, 2061 declarations, 0 refused; 1076 equations (vectors.py, goldens c6c1b467…)
plant-bugs (spec):   209 planted, 209 CAUGHT
build:               bazel build //...  exit 0
plant-bugs (code):   96 planted, 96 CAUGHT
plant-bugs (shell):  132 of 132 CAUGHT in three runs on this code: 98 (1 SURVIVED, shell_setup_actor_empty_value), 33,
                     and that one again after add_setup_actor_list_spaced: {"verdict": "PASS", "planted": 1, "CAUGHT": 1}
conform (beads):     {"verdict": "PASS", "passed": 1104, "refused_as_agreed": 117, "failed": 0, "unclear": 0, "pending": 0, "cases": 1221}
conform (beads.o3):  the same
random:              {"verdict": "PASS", "cases": 6000, "seed": 41, "differing": [], "refused": 20}
field table:         {"verdict": "PASS", "cases": 14391, "seed": 1, "differing": [], "refused": 192}
real trackers:       {"files": 246, "questions": 9097, "wrong": 0, "refused_without_a_number": 0}: 8,782 equal, 239 refused
                     by both, 13 by the port alone (DISC-016), 63 lost by br's engine (DISC-017)
store_check:         147 copies of real databases: 30 answered, all as br with its database; 104 refused; 13 refused by the
                     setup; 0 wrong
yamldiff:            4,000,000 made-up files and 4,000,000 actors: 0 dangerous; 230 real files alike
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`).

A bug, found after these gates by a draft of `update`'s cases, and fixed next: `br`'s import refuses an id longer than 105
bytes (`MAX_ID_LENGTH`, 64 + 1 + 40). The reader of S2 bounds the prefix and the hash, and lets a child path take an id past
that. On such an id, a 64-byte prefix, a 40-byte hash and `.1`, `show` answers where `br` refuses. No case, random file or
real tracker has one.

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

Waiting for an answer: the owner's agreement to DISC-001 to DISC-022 (DISC-018 and DISC-019 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
