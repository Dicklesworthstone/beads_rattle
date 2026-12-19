# State of the port of beads_rattle

Phase: 6, done but for what the owner has to decide.
Date and commit: 2026-12-19, `41cf941`, and the documents after it.

Last gates:

```
check-spec:          ADMITTED, 1149 declarations, 0 not admitted
plant-bugs (spec):   {"verdict": "PASS", "planted": 86, "CAUGHT": 86, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0}
build:               bazel build //...  exit 0
plant-bugs (code):   23 planted, 23 CAUGHT (22 in one run, and reference_is_the_id alone after its `expect` was corrected)
plant-bugs (shell):  {"verdict": "PASS", "planted": 4, "CAUGHT": 4, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0}
conform (program):   {"verdict": "PASS", "passed": 516, "refused_as_agreed": 37, "failed": 0, "unclear": 0, "cases": 553}
```

Open goals: none.

Next, if somebody wants more speed: `graph::by_children` looks at all issues for each epic. In the largest tracker that is about a
third of the time of `fast::ready`. An index from a parent to its children, with the contract as it is, would take it away.

Tried and dropped: nothing in Rattle. Of the plan, `corpus.py` became `corpus_cases.py`, a generator for `compare_random.py`.

Waiting for an answer: the owner's agreement to DISC-001 to DISC-011, and what to do about the two oddities in
`docs/DISCREPANCIES.md`.
