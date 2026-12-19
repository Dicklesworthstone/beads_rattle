# Parity of beads_rattle

Programs: `tool/beads` (SHA-256 `87003c06…ad01`) and `tool/beads.o3` (`4e1faa6f…cda3`), built by `bazel build //...` from an export
of commit `41cf941`. Both pass the same goldens. Everything below about random and real files ran on `beads.o3`.

| Clause | Function | Evidence | Status |
|---|---|---|---|
| S1 the command line | `shell::run` | 9 goldens of odd or wrong command lines, the options of all others, 4 planted bugs | tested |
| S2, S3 input | `fast::read`, `issues::kept` | `ensures result ≡ read 1 [] [] text`. Equations for the goldens | proved |
| S4.1, S4.2 who blocks | `fast::all_links`, `graph::blockers` | `ensures result ≡ blockers issues` | proved |
| S4.3, S4.4 what is listed | `answer::is_ready`, `is_blocked` | `ensures` of each | proved |
| S5 output, S6 order | `answer::ready_page`, `blocked_page` | `ensures` of each | proved |
| S7 numbers | all | No overflow, since the core is `#![total]` | proved |
| S8 one file, no writing | `shell` | Read line by line | tested |
| S9 which error wins | `fast::ready`, `fast::blocked` | The number of the line is in the contract. `br` gives no number, so nothing compares it | proved, and not compared |
| DISC-002 … DISC-011 | | 37 goldens that the port refuses, by name in `differences.tsv` | excluded |

What `br` does is behind "proved" only as far as the goldens and the comparisons below say it. The proofs speak of the spec.

## Gates

```
build:               bazel build //...   exit 0, no axiom
conform:             PASS, 516 equal, 37 refused as agreed, 553 cases
field table:         PASS, 4797 cases (each field with each kind of value), 64 refused, 0 differing
random input:        PASS, 6000 cases, seed 11, 12 refused, 0 differing
real trackers:       PASS, 984 cases (246 files, 4 questions each), 0 refused, 0 differing
plant-bugs (spec):   86 of 86 caught
plant-bugs (code):   23 of 23 caught
plant-bugs (shell):  4 of 4 caught
```

The real trackers are private, and are read where they are. They have 999,544 lines and 4.3 GB, and 163 of them are large enough
(2 MiB) for the threads. They were compared with `br --no-db`.

The random files of seeds 2 and 3, 4000 each, passed with the plain version, before the fast one.

## Review rounds

| Round | Point of view | Found | Then |
|---|---|---|---|
| 1 | Goldens against the first spec | 7 of 423, all forms that the port refuses | DISC-002 to DISC-008 |
| 2 | Random files, and each field with each value, against the draft | `br` at the tag treats tombstones and the fields `closed_by*` otherwise than its source at HEAD. `source_repo` and `agent_context` may not be empty | The source is read at the tag. New goldens, S2.5 |
| 3 | Real trackers | Nothing | |
| 4 | Random files against the fast version | Nothing | |
