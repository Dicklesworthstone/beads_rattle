# Plan: port a part of `br` to Rattle

<!-- Phase -1 fills sections 1 to 4, phase 2 fills 5 and 6. Change it as you learn, and say why. -->

## 1. Purpose

`br` (beads_rust) is a local issue tracker for agents. Its data is `.beads/issues.jsonl`, with an SQLite database as
a cache. What agents run most are two questions: *what can I work on?* (`br ready --json`) and *what waits for what?*
(`br blocked --json`). This port answers these two from the JSONL file alone, as `br --no-db` does, with a proof that the
code computes what the spec says, for every input.

It is also a test of the two skills that it was made with, so `docs/SKILL-FRICTION.md` is one of its results.

## 2. The original, pinned

| | |
|---|---|
| Where | The owner's repository `beads_rust`. Only the oracle and a copy of the license are in `legacy/` |
| Version or commit, and checksum | 0.7.6. Source read at the tag `v0.7.6`. At first it was read at HEAD, 229 commits later, and the spec had two mistakes from there. The binary that the goldens came from: SHA-256 `73cbef7f…4b9` (whole in `goldens.json`) |
| How it is built | It is the installed release. Not built here |
| How it is run | exactly as in `goldens.json`: `legacy/oracle.py` puts standard input in `.beads/issues.jsonl` of a fresh workspace, and runs `br --no-db` in it |
| Runtime and its version | None. An ELF file for x86-64 Linux |
| Pinned for repeatable output | `LC_ALL=C.UTF-8`, `TZ=UTC`, and the clock at 1790000000 by `legacy/fixed_clock.c` (`LD_PRELOAD`) |
| License | MIT with a rider on who may use it. Its owner asked for this port. It stays private, and is published by nobody but them |

### Rattle, pinned

| | |
|---|---|
| Commit of the checkout | `3237c1496bb7566637d2bacf51c67d8c984d4e56` |
| SHA-256 of `build/rattle` | `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` |
| Machine | AMD EPYC 7282, 64 threads, 251 GiB, Linux |

## 3. The nine questions

| # | Question | Answer, and what I ran to find out |
|---|---|---|
| 1 | Runs, and answers the same each time? | Yes, with the clock pinned. 553 cases, three equal runs of each |
| 2 | Target is x86-64-v3 Linux? | For this port, yes. `br` itself also runs on macOS and Windows |
| 3 | A machine to build on? | Yes, with a built checkout |
| 4 | Which part decides the output? | All of `br` is far too much: an SQL database, sync, dozens of commands. With `--no-db` these two commands are functions of one file, the clock and the options |
| 5 | Numbers | `i32`, `i64`, dates of the years 0 to 9999. Nothing without bound |
| 6 | Order | Total: each ends with the id, and ids are unique. No hash order shows |
| 7 | Libraries that decide output | serde_json (grammar, escapes), chrono (dates), an SQL engine (the import). The goldens and 100 probes say what they do here |
| 8 | Who wants what | Agents want the same JSON, faster. The owner wants to see what the skills are worth |
| 9 | Bugs in the original | The owner hasn't been asked. Until they say otherwise: copy what `br` does, and list what is odd (S10) |

**What real files have.** Counted over 220 trackers with 263,551 issues: no template, wisp or pinned issue, no `external:`
dependency, no duplicate id, no comment revision. But 2,102 dates with an offset, fractions of every length from 3 to 9, some 20
statuses that `br` doesn't know, and control characters in descriptions. So the rare forms may be refused, and these may not.

## 4. Scope

**One rule decides every doubt: the port may refuse a file that `br` reads, and may never answer differently.** Each kind of
refusal is in `docs/DISCREPANCIES.md`.

| In scope | Where in the original |
|---|---|
| `br --no-db ready --json [--limit N] [--sort hybrid\|priority\|oldest] [--include-deferred]` | `src/cli/commands/ready.rs` |
| `br --no-db blocked --json [--limit N]` | `src/cli/commands/blocked.rs` |
| Reading and checking `issues.jsonl`, as far as it decides these | `src/sync/mod.rs`, `src/model/mod.rs`, `src/validation/mod.rs`, `src/util/id.rs` |

| Not ported | Class | Why |
|---|---|---|
| All other commands | scope | Most of them write |
| The database, and so `br` without `--no-db` | library | An SQL engine. There the answer also depends on what is in the cache |
| Text and TOON output, colors | scope | Agents read the JSON |
| The filters of `ready` and `blocked` (type, label, assignee, priority, parent) | scope | Each is one more test on an issue. Later, if someone wants them |
| `config.yaml`, `policy.yaml`, other projects (`external:`) | platform | More files than one |
| The text of error messages | scope | DISC-001 |

Tier: T3. The core is proved, the program around it is tested.

## 5. Design

Three crates. `beads_rattle` is the core: it opens nothing, prints nothing, and is `#![total]`. `shell` has the options, the one
file, the streams and the exit status, and gets the two answers as arguments. `tool` is the program.

| Module | Does | Clauses |
|---|---|---|
| `text` | UTF-8, white space, small numbers | S2.1, S7 |
| `json` | A scanner that takes one byte at a time, the grammar, and the parts of the outermost object | S2.3 |
| `dates` | To seconds since 1 March of the year -400, so that no date is negative | S2.6 |
| `fields` | Which field may have which kind of value | S2.4, S2.5 |
| `issues` | One line to an issue, or the number of the line that is refused | S2.2, S2.7 to S2.14, S3 |
| `graph` | Who is blocked, and why | S4.1, S4.2 |
| `answer` | Which issues, in which order, and as JSON | S4.3 to S6 |
| `fast` | The same two answers: runs of bytes 32 at a time, lines on several threads, sets and an index | Those of `json`, `issues` and `graph` |

| Decision | Why |
|---|---|
| The spec has the shape of the plain loop, from left to right | Then most loops need one invariant: the spec of what is left, with what there is, is the spec of the whole |
| The scanner is a machine with one step for each byte | A step is a function without a loop. All that is hard is in the table of steps, and a fast version needs one law: what a run of plain bytes does |
| Sorting by a key that compares as text | One proof about order for three orders |
| The fast version's contract is the plain one's, word for word | The laws between them are about the spec alone (`proofs/Laws.antt`), and are checked in half a second |
| The plain `read` and `all_links` stay, as the reference | `ready` and `blocked` in `lib.rt` use them. The check of comments was replaced, as a copy of all that calls it would have been worse |

## 6. Success

| Claim | Target | Gate |
|---|---|---|
| The spec is the original | all goldens but those of the command line as equations | `check-spec.sh`, `plant-bugs.sh` |
| The code is the spec, and it ends | no open goal, no axiom, `#![total]` | `bazel build //…` |
| The program is the original | all goldens, random files, and every real tracker on the build machine | `conform.sh`, `compare_random.py` with `random_cases.py`, `field_cases.py` and `corpus_cases.py` |
| Faster than the original | to be measured against `br --no-db` and `br` with its database | one run with all in it |

## 7. Risks

| Risk | Sign | Answer |
|---|---|---|
| The port answers where `br` refuses | a random case or a real file | Refuse it too. This is the one kind of difference that isn't allowed |
| The port refuses real files | `corpus_cases.py` counts them | Port that form |
| A long proof | goals that stay open after three ideas | Report them. Don't weaken the contract |
