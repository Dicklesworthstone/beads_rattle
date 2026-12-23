# Notes on slice 00, `label list-all`

**What the source says** (`src/cli/commands/label.rs`, `list_all`): it reads all issues, counts the labels of each into a sorted map, leaves out tombstones,
and prints JSON with `--json`, nothing with `-q`, and text else. No id, so no routes.

**What a run said beyond that** (`try.py`): a label that an issue has twice counts once, since the reader drops the second. Wisps don't count: they aren't in
the text that `issues(…)` gives. `BR_OUTPUT_FORMAT=toon` changes the text, and `--json` wins over it.

**Shared files touched**: `fast::issues_in` and `rollup::one_more` became `pub`. Nothing else but the marked lines.

**What went wrong**: the `use` of the spec stood beside the invariants; it has to stand at the top of `Invariants.antt`. `vectors.py` of the slice first forgot
that `-q` without `--json` never prints the core's answer.

**Open**: nothing.

Gates:

```
clauses:      13755 cases, 13755 named by a clause
spec:         ADMITTED, 19 equations of the slice
build:        BUILT AND PROVED: bazel build //... exit 0
run:          24 equal, 2 refused as agreed in DISC-034, 0 failed
random:       200, seed 7: 0 differ, 3 refused
plant spec:   5 of 5 caught
plant code:   3 of 3 caught
plant shell:  3 of 3 caught
```
