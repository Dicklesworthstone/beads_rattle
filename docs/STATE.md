# State of the port of beads_rattle

Phase: 3 of the fifth slice (`comments add`, the first write); the four slices before it are at phase 6.
Date: 2026-12-20. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`.
`docs/SURFACE.tsv` has what is left of `br`: 80 of 101 commands and 500 of 521 options.

Last gates, on the tree of this commit (the build host ran them; the commands are those of the skill porting-to-rattle):

```
check-spec:          ADMITTED, 1848 declarations, 0 refused; 916 equations, 70 write cases pending
plant-bugs (spec):   SPEC_PLANTS
build:               bazel build //...  exit 0
plant-bugs (code):   69 planted, 69 CAUGHT (68 in one run; more_if_all_are_shown alone, after its `expect` moved to
                     listing-push_window, where its code went)
plant-bugs (shell):  SHELL_PLANTS
conform (beads):     {"verdict": "PASS", "passed": 897, "refused_as_agreed": 52, "failed": 0, "unclear": 0, "pending": 70, "cases": 1019}
conform (beads.o3):  the same
random (4000, 51):   0 differing, 19 refused as agreed
real trackers:       246 files, 9097 questions, 0 wrong; 13 refused by DISC-016, 62 answers of br short by DISC-017
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --pending add_`: the 70 cases `add_*` are captured from `br`
and the port doesn't do `comments add` yet. They are named, not run, and not passed.

Open goals: none.

Next: the spec of `comments add` (docs/SPEC.md S12, docs/PLAN.md section 8): the export line, the line put in its place, the
number of the comment, the author and the actor, `last-touched`, the history with SHA-256, and the locks. Then the code, then
`update`, `close`, `create` and `sync`.

Waiting for an answer: the owner's agreement to DISC-001 to DISC-017, the proposals DISC-018 and DISC-019, the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
