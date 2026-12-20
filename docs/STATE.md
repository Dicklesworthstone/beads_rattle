# State of the port of beads_rattle

Phase: 3 of the fifth slice (`comments add`, the first write): the spec is checked, and the code has open goals. The four
slices before it are at phase 6.
Date: 2026-12-20. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`.
`docs/SURFACE.tsv` has what is left of `br`: 80 of 101 commands and 500 of 521 options.

Last gates. All but the first two ran on the tree of 0a80beb, before the write code (the build host ran them; the commands are
those of the skill porting-to-rattle):

```
check-spec:          ADMITTED, 2037 declarations, 0 refused; 1057 equations, the write cases among them (with Write.antt)
plant-bugs (spec):   181 planted, 181 CAUGHT (S1 to S11). The 28 of S12 are planted now
build:               bazel build //...  exit 0
plant-bugs (code):   69 planted, 69 CAUGHT (68 in one run; more_if_all_are_shown alone, after its `expect` moved to
                     listing-push_window, where its code went)
plant-bugs (shell):  not run on the tree with the write spec: conform refuses `--pending add_` while differences.tsv agrees to
                     add_no_auto_flush and add_partial_id. It runs again with the write code, without --pending
conform (beads):     {"verdict": "PASS", "passed": 897, "refused_as_agreed": 52, "failed": 0, "unclear": 0, "pending": 70, "cases": 1019}
conform (beads.o3):  the same
random (4000, 51):   0 differing, 19 refused as agreed
real trackers:       246 files, 9097 questions, 0 wrong; 13 refused by DISC-016, 62 answers of br short by DISC-017
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --pending add_`: the 70 cases `add_*` are captured from `br`
and the port doesn't do `comments add` yet. They are named, not run, and not passed.

Open goals: those of `beads_rattle/src/write.rt`, whose loops have no invariants yet. `bazel build //...` ends with 1 from
65a0794 on, until they are answered.

Next: the invariants and proofs of `src/write.rt`. Then the shell of `comments add` (docs/PLAN.md section 8): the text and the
author, `last-touched`, the history with SHA-256, and the locks. Then `update`, `close`, `create` and `sync`.

Waiting for an answer: the owner's agreement to DISC-001 to DISC-017, the proposals DISC-018 and DISC-019, the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
