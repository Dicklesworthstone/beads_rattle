# br in Rattle - Beads Rattle

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT%2BOpenAI%2FAnthropic%20Rider-blue.svg)](./LICENSE)
[![Rattle](https://img.shields.io/badge/Rattle-3237c149-orange.svg)](https://github.com/anthropics/rattle)
[![Proofs](https://img.shields.io/badge/proofs-bazel%20build%20%2F%2F...-green.svg)](docs/STATE.md)

</div>

A port of [`br`](https://github.com/Dicklesworthstone/beads_rust) 0.7.6 to [Rattle](https://github.com/anthropics/rattle). `br` is a
Rust port of Steve Yegge's [beads](https://github.com/steveyegge/beads). For every input, each ported command here is proved to
compute what its spec says, and to end without a panic. Each spec is tested against what `br` itself printed.

[Quick Start](#quick-start) | [Commands](#commands) | [How It Is Checked](#how-it-is-checked) | [Limitations](#limitations) | [FAQ](#faq)

---

## Why This Project Exists

Rattle is a research preview: a language close to Rust whose compiler also checks proofs, written in AnTT, that each function
computes what its contract says. A language like that is worth something only if real programs can move into it, with all their
quirks. Each has to come out provably equal to a written spec and measurably equal to the original.

`br` is a good test of that. Agents run it hundreds of thousands of times a month, its file format has years of edge cases in it,
and a release pins its behavior. This repository is that test. An AI coding agent ports `br` one slice at a time, and gates that a
wrong spec or a wrong program fails keep the port honest.

---

## TL;DR

### The Problem

A port that passes its tests is equal to the original on those tests. Nothing says what it does on the next file. Nothing says
whether the tests would notice a wrong program, either.

### The Solution

Two equalities, never mixed up:

```
br 0.7.6  ==  the spec in AnTT  ==  the code in Rattle
       tested on goldens          proved by the compiler
```

- **The spec equals `br`**: a script captures what `br` printed for each of 20,566 cases. Each answer that the core decides
  becomes an equation about the spec, 9,084 of them, which AnTT checks. The others, about the command line, the folder and
  `br`'s database, test the program itself.
- **The code equals the spec**: every function carries `ensures { result ≡ spec … }`, but for one helper whose result is only a
  hint, and `bazel build //...` exits with 0 only if every proof goes through. The core is `#![total]`, so it is also proved to
  end, without a panic.
- **The checks are checked**: wrong versions of the spec, the code and the shell are planted one at a time. Each has to be
  caught, and for the reason named.

### Why beads_rattle?

| | |
|---|---|
| **Proved, not sampled** | For every input file, and not only for those tested |
| **The same files** | It reads the `.beads/issues.jsonl` that `br` writes, and answers with the same bytes |
| **Measured against `br`** | With `--no-db` it takes a tenth of `br`'s time or less on a large tracker (`ready`, `comments add`). Beside `br`'s database it loses: 1.5 s against 0.1 to 0.3 s on 13,544 issues, since it reads the whole database for each answer ([docs/REPORT.md](docs/REPORT.md)) |
| **Open about differences** | Every known difference is in [docs/DISCREPANCIES.md](docs/DISCREPANCIES.md) |

---

## Quick Example

```bash
# In a repository whose issues br keeps in .beads/issues.jsonl
bazel-bin/tool/beads.o3 ready --json --limit 5
bazel-bin/tool/beads.o3 show --json br-7f3a2c
bazel-bin/tool/beads.o3 search --json auth
bazel-bin/tool/beads.o3 dep cycles --json

# Or name the file, and fix the clock that `ready` compares deferrals with
bazel-bin/tool/beads.o3 --jsonl path/to/issues.jsonl --now 1790000000 ready --json

# The same question to br, from the same file
br --no-db ready --json --limit 5
```

---

## Design Philosophy

### 1. Two Equalities, Never Mixed Up

`br` has no meaning in AnTT, so nothing here is "proved equal to `br`". The code is proved equal to the spec. The spec is tested
against `br`. A claim about the port names which of the two it rests on.

### 2. The Original Is Run, Not Remembered

`goldens.json` is what `br` printed, captured three times per case by a script. Nobody edits it. If a check and a golden disagree,
the golden is right, and the spec changes.

### 3. A Check Is Worth the Bugs It Catches

`bugs.toml`, `code-bugs.toml` and `shell-bugs.toml` hold wrong versions: a comparison turned around, a field left out, a sort
that isn't stable. Every decision in the spec has one. A planted bug that survives means that the spec, the proofs or the cases
say too little.

### 4. The Same Bytes, or a Named Difference

The port prints what `br` prints, byte for byte, or the difference is in `docs/DISCREPANCIES.md` with its number. A difference
with no number is a bug.

### 5. A Thin Shell

Reading files, the clock and the arguments live in `shell/` and `tool/`, outside the proof of meaning. Only their safety is
proved. They are short so that a person can read every line, and the goldens test them through the built program.

---

## Comparison vs beads_rust

| | `br` (beads_rust) | beads_rattle |
|---|---|---|
| Commands | All 101 | All 101 have cases: 39 answer as `br` in all of them, and 62 refuse some, each with a number ([Commands](#commands)) |
| Storage | SQLite, exported to JSONL | The JSONL file, and `br`'s database beside it. A read answers from both, as `br` does after its import. A write changes the file as `br` does, and the database where `br` writes there, through the port's own SQLite writer (slice 23) |
| Correctness | Tests | The core is proved equal to its spec; the spec is tested against `br` |
| Ends without a panic | Tested | Proved for the core (`#![total]`) |
| Platforms | Linux, macOS, Windows | x86-64-v3 Linux, as Rattle is |
| Speed | Its database answers fast once it is filled | Reads the file, and `br`'s database if there is one, anew each time: faster than `br --no-db`, slower than `br` with its database on large trackers ([docs/REPORT.md](docs/REPORT.md)) |

---

## Building

There are no released binaries. Building needs:

- x86-64-v3 Linux
- Bazel
- A checkout of [Rattle](https://github.com/anthropics/rattle) at commit `3237c149`, with its compiler `rattle/build/rattle` built
  as Rattle's README says. That build takes hours, once

```bash
git clone https://github.com/Dicklesworthstone/beads_rattle
cd beads_rattle
# Where Rattle is. .bazelrc is ignored by git, so each checkout has its own
echo 'common --override_module=rattle=/path/to/checkout/rattle' > .bazelrc
bazel build //...
```

Exit status 0 is the verdict: everything is built, and every proof went through. The program is `bazel-bin/tool/beads.o3`
(optimized) or `bazel-bin/tool/beads`.

---

## Quick Start

### 1. Build

`bazel build //...`, as above. The first build also proves Rattle's library, and takes about ten minutes. After that a build
takes seconds.

### 2. Ask

Run it in a repository that `br` manages, or give `--jsonl FILE`. It reads the command line as `br` does, and prints JSON:
`--json`, `--robot` or `--format json`. With `-q` and no JSON it prints nothing, as `br` does. What it doesn't take it refuses
with status 7, and wrong use is 2, as in `br`.

### 3. Compare

```bash
diff <(br --no-db ready --json) <(bazel-bin/tool/beads.o3 ready --json) && echo same
```

---

## Commands

```
beads_rattle [--jsonl FILE] [--now SECONDS] COMMAND [OPTION]... [WORD]...
```

The port takes `br` 0.7.6's command line: its 101 commands with their options, and its global options before the command or
after it, read as clap reads them. Two options are its own: `--jsonl FILE` names the file to read, and `--now SECONDS` sets the
clock. Where it can't answer as `br` does, it refuses with status 7, and the difference has a number in
[docs/DISCREPANCIES.md](docs/DISCREPANCIES.md). Each command, with the calls that agents made of it in 30 days, and what its cases
say, from [docs/SURFACE.tsv](docs/SURFACE.tsv). A refusal that no case can hold is in DISCREPANCIES alone: the runs of `upgrade`,
`doctor --selftest` and `doctor --bundle`, which start a program (DISC-062), and the modes of `sync` and `doctor` that slices 38 and
39 work on.

| Command | Calls in 30 days | Cases answered as `br` answers | Cases refused, by number |
|---|---:|---:|---|
| `show` | 143,015 | 756 | DISC-026 9, DISC-035 5 |
| `comments add` | 71,033 | 2,920 | DISC-020 10, DISC-021 2, DISC-022 1, DISC-026 12 |
| `update` | 62,117 | 2,019 | DISC-025 3, DISC-057 1 |
| `list` | 45,832 | 2,582 | DISC-020 2, DISC-026 11, DISC-037 3 |
| `sync` | 36,450 | 2,576 | DISC-021 5 |
| `ready` | 31,147 | 994 | DISC-020 5, DISC-022 1, DISC-026 7, DISC-037 2 |
| `create` | 23,864 | 994 | DISC-021 3 |
| `close` | 18,979 | 641 | DISC-021 2 |
| `dep cycles` | 11,395 | 182 | DISC-035 2 |
| `search` | 8,052 | 298 | DISC-026 1, DISC-037 2 |
| `comments` | 7,089 | 3,197 | DISC-020 10, DISC-021 2, DISC-022 1, DISC-026 12, DISC-035 2 |
| `dep add` | 6,839 | 601 | DISC-021 1 |
| `comments list` | 5,893 | 24 | none |
| `where` | 3,032 | 74 | DISC-041 1 |
| `gate report` | 2,478 | 34 | none |
| `dep list` | 1,723 | 79 | DISC-045 2 |
| `stats` | 1,638 | 138 | DISC-048 1 |
| `gate list` | 814 | 67 | DISC-025 1, DISC-044 1 |
| `blocked` | 745 | 315 | DISC-037 2 |
| `lint` | 717 | 74 | DISC-049 1 |
| `doctor` | 679 | 598 | DISC-069 1 |
| `dep remove` | 673 | 450 | DISC-021 1 |
| `dep tree` | 637 | 76 | DISC-045 1 |
| `coordination status` | 636 | 80 | none |
| `reopen` | 556 | 405 | DISC-021 1 |
| `dep` | 551 | 1,480 | DISC-021 2, DISC-035 2, DISC-045 4 |
| `count` | 471 | 127 | DISC-048 2 |
| `label add` | 404 | 55 | DISC-051 1 |
| `init` | 376 | 61 | DISC-061 2 |
| `gate` | 219 | 104 | DISC-025 1, DISC-044 1 |
| `status` | 212 | 56 | none |
| `config list` | 109 | 41 | DISC-041 1 |
| `history` | 85 | 131 | none |
| `label` | 85 | 195 | DISC-034 1, DISC-051 5 |
| `info` | 75 | 59 | DISC-041 2 |
| `label remove` | 74 | 27 | DISC-051 1 |
| `doctor migrate-schema plan` | 68 | 15 | none |
| `dep import` | 62 | 74 | DISC-045 1 |
| `doctor migrate-schema recover` | 61 | 12 | none |
| `config get` | 60 | 35 | DISC-041 1 |
| `epic status` | 47 | 50 | DISC-044 1 |
| `config` | 44 | 209 | DISC-041 4 |
| `delete` | 39 | 89 | DISC-051 1 |
| `label list` | 38 | 44 | DISC-051 2 |
| `doctor migrate-schema apply` | 33 | 15 | none |
| `q` | 29 | 70 | DISC-029 1, DISC-051 1 |
| `epic` | 28 | 128 | DISC-044 4 |
| `vcs-status` | 25 | 101 | none |
| `capabilities` | 24 | 189 | none |
| `config set` | 24 | 52 | DISC-041 1 |
| `robot-docs` | 23 | 21 | none |
| `graph` | 21 | 90 | DISC-045 4 |
| `upgrade` | 21 | 9 | none |
| `history prune` | 19 | 27 | none |
| `doctor migrate-schema` | 18 | 128 | none |
| `config schema` | 17 | 20 | none |
| `defer` | 17 | 88 | DISC-051 1 |
| `schema` | 17 | 64 | none |
| `history list` | 16 | 30 | none |
| `capacity` | 15 | 169 | DISC-054 4 |
| `doctor health` | 15 | 34 | none |
| `label list-all` | 15 | 35 | DISC-034 1 |
| `robot-docs guide` | 15 | 18 | none |
| `audit` | 9 | 206 | DISC-054 2 |
| `coordination` | 9 | 84 | none |
| `doctor migrate-schema heal` | 8 | 68 | none |
| `audit log` | 7 | 23 | DISC-054 1 |
| `agents` | 6 | 134 | none |
| `epic close-eligible` | 6 | 74 | DISC-044 3 |
| `version` | 6 | 23 | DISC-041 1 |
| `changelog` | 4 | 96 | DISC-049 1 |
| `audit record` | 3 | 81 | none |
| `capacity exempt` | 3 | 55 | DISC-054 1 |
| `audit summary` | 2 | 22 | DISC-054 1 |
| `config edit` | 2 | 3 | none |
| `config path` | 2 | 17 | none |
| `doctor capabilities` | 2 | 27 | none |
| `history restore` | 2 | 22 | none |
| `orphans` | 2 | 56 | DISC-049 1 |
| `scheduler` | 2 | 74 | none |
| `doctor migrate-schema undo` | 1 | 12 | none |
| `audit coordination` | 0 | 47 | none |
| `audit label` | 0 | 29 | none |
| `capacity exemptions` | 0 | 26 | DISC-054 1 |
| `capacity renew` | 0 | 41 | DISC-054 1 |
| `capacity revoke` | 0 | 44 | DISC-054 1 |
| `completions` | 0 | 20 | none |
| `config delete` | 0 | 35 | DISC-041 1 |
| `doctor explain` | 0 | 47 | none |
| `doctor ls` | 0 | 18 | none |
| `doctor robot-docs` | 0 | 14 | none |
| `doctor undo` | 0 | 47 | none |
| `history diff` | 0 | 47 | none |
| `label rename` | 0 | 31 | DISC-051 1 |
| `query` | 0 | 380 | DISC-114 3 |
| `query delete` | 0 | 11 | none |
| `query list` | 0 | 26 | DISC-114 2 |
| `query run` | 0 | 243 | DISC-114 1 |
| `query save` | 0 | 98 | none |
| `stale` | 0 | 61 | DISC-048 1 |
| `undefer` | 0 | 39 | DISC-051 1 |

[docs/SPEC.md](docs/SPEC.md) has the decisions, by topic: S1 the command line, S2 the input, S4 what is computed, S5 the output,
S6 the order, and each slice's `slices/*/SPEC.md` those of its commands. Each clause names its cases. The first sixteen commands, and
where their specs are:

| Command | Spec in `beads_rattle/specs/` | Main clauses |
|---|---|---|
| `ready`, `blocked` | `Answer.antt`, `Graph.antt` | S4.1 to S4.4 |
| `show` | `Show.antt`, `Record.antt`, `Relations.antt`, `Tasks.antt` | S4.5 to S4.7, S5 |
| `list` | `Listing.antt` | S4.8, S4.9 |
| `comments`, `comments list` | `Relations.antt` | S5.6, S5.10 |
| `dep cycles` | `Cycles.antt` | S4.10 |
| `search` | `Search.antt` | S4.11 |
| `comments add` | `Write.antt` | S12 |
| `create` | `Create.antt` | S17 |
| `update` | `Update.antt`, `Checklist.antt` | S14 |
| `close` | `Close.antt` | S16 |
| `dep add`, `dep remove` | `Dep.antt` | S18 |
| `reopen` | `Reopen.antt` | S19 |
| `sync --status`, and `sync --flush-only` where nothing is to be written | `Sync.antt` | S15 |

All of them read the file with `Json.antt`, `Fields.antt`, `Issues.antt`, `Dates.antt` and `Text.antt`.

[docs/SURFACE.tsv](docs/SURFACE.tsv) lists every command and option of `br` 0.7.6, with how often agents used it in 30 days, and
what the cases say of it: `surface.py` works each state out from `cases.tsv` and `differences.tsv`, and nothing in it is written by hand.
Each of the 101 commands has cases: 39 are answered in all of them, and 62 have some cases that the port refuses, with their numbers. Of
the 472 options (each command's own, and the global ones once), 438 are answered in all their cases, 34 in some, none in none, and 0
are named by no case. Those 0 had no use in 30 days, and slices are at work on them. What that is worth in real calls is counted apart: over
473,966 calls of 30 days, sorted by their form, the program of 6604cd3 answers 78.3 %, refuses 17.9 % only because of the state of the tracker it was
tried on, and 3.8 % are usage errors in `br` too. None is refused for its form.

---

## How It Is Checked

The gates, and what each said last, are in [docs/STATE.md](docs/STATE.md). The commands come from the skills porting-to-rattle and
rattle-mega-skill:

| Gate | Shows | Last |
|---|---|---|
| `check-spec.sh` | The spec type-checks with `antt` alone, and each golden that the core decides holds as an equation | ADMITTED, 9,084 equations from goldens, and 52 facts |
| `bazel build //...` | Every function meets its contract, ends, and doesn't panic | exit 0 |
| `plant-bugs.sh` | Each wrong spec, wrong program and wrong shell is caught | 690 of 690 specs, 367 of 367 programs, 987 of 987 shells, on the code before the join. On the join's slices: their wrong specs, and some of their wrong programs and shells, all caught; the rest not run (CHANGELOG) |
| `built-conform.sh` | The built program prints what `br` printed, case by case, and writes the same files | 20,418 equal, 148 refused as agreed, 0 different, with both programs. What a refusal leaves is compared, too. An error is compared as an error: what it says is the next gate's |
| `legacy/errors_gate.py` | What an error says: the status, standard output and standard error of each case that ends in an error of `br`'s, byte for byte, against `br`'s own, captured three times (DISC-001) | 6,236 of `br`'s errors captured, and 55 more that vary between its own runs: the port prints 2,381 of them the same, among them each of the 2,086 that slices 43, 45 and 46 answered. Slices 43 to 49 work on them |
| `compare_random.py` | Both programs on random files, and on each field with each kind of value | 2,500 random reads: 0 differ. 13,500 writes: 1 differs, where both refuse and `br` has made a copy of the file by then (DISC-009). 69 are refused. 21,000 of the table for reads and as many for writes: 0 differ (on e52763c) |
| Real trackers | Both programs on the files of private trackers, `br` with a database that has just read the file | 462 real trackers, 38,393 questions in JSON and text: no wrong answer, and no refusal without a number (on the program of 0da6c50) |
| `store_check.py` | The reader of `br`'s database, on copies of real ones, against SQLite and `br` | copies of 151 databases: no wrong answer; how many get one is below (on e52763c) |
| `merge_check.py` | Reads and writes beside a database and a file that has changed since, on random pairs of the two, against `br` | 500 pairs, and 2,000 on the programs before: no answer differs (on e52763c) |
| `legacy/db_after_check.py` | What each program reads after its own write, `br` against the port, with the database: the cases' state after a write leaves it out (DISC-018) | On d7725b9's program, 11,764 writes that pass every case: 10,491 read the same after, 1,273 (10.8 %) don't. That is the next work (slices 40 and 41). On d7725b9's successors: the 106 writes of saved queries, all the same; the 229 of slices 22 and 35, 218 the same, and in 11 `br`'s next `list --json` has `source_repo_path` and the port's not, the same gap. Of the 163 of `doctor`'s writes (slice 38), 116 the same, and in 47 the next `config list` or `query list` differs; of the 158 of `sync` (slice 39), 154 the same, and after 4 `sync --merge` the port refuses the next `list --json`. Of the 82 writes among the cases of environment variables and keys (slice 42, on its own tree), 71 the same, and in 11 the next `list --json` lacks `source_repo_path` |

What the real trackers hold stays out of this repository. Only counts are recorded. In place, `br` answers from its database,
which can hold what the file doesn't: changes not yet written out, rows that its export drops, and the folder that each issue
was made in, which it prints and keeps over the file's. If the file has changed, `br` imports it first. So for a read the port takes
the rows from the database's file and its WAL, merges the file's lines into them as that import would, writes nothing, and answers
from the result. It refuses where it can't tell what `br` would do ([DISC-022](docs/DISCREPANCIES.md): 2 of its 840 cases). A write
beside a database goes the same way, and where `br` writes the database the port does too (slice 23). Of 151 real databases, 10 are refused by
their setup (DISC-020). Of the other 141, `list` answers on 95, as `br` does with its database, and refuses on 46, and on 37 of those `br`
fails as well. `comments add`, `create`, `reopen`, `dep remove` and `update` for labels answer on 54, other forms of `update` on 45, `dep add` on 35, and
`close` on 27.

---

## Architecture

```
beads_rattle/            the core: one crate, #![total]
  specs/                 the spec in AnTT, one definition for each decision in docs/SPEC.md
  src/                   the Rattle code. Each function has its contract
  proofs/                answers to the goals that the compiler doesn't close alone
  proofs/Vectors.antt    the goldens as equations, written by vectors.py
shell/                   files, clock and arguments: safety proved, meaning tested
tool/                    the program
alone/types.antt         stand-ins for the core's types, so that the spec checks with antt alone
legacy/                  how br is run for goldens: oracle.py, fixed_clock.c, and br's license; oracle_db.py and
                         db_after_check.py, what each program reads after its own write
legacy/databases/        databases that br made for the cases, and make.py, which has br make them
legacy/yamldiff/         the shell's YAML reader against br's library, on made-up and real files
store_check.py           the shell's reader of br's database against SQLite and br, on copies of real databases
merge_check.py           reads and writes beside a database and a changed file against br, on random pairs of the two
cases.py, cases.tsv      the cases
goldens.json             what br printed for each case. Never edited by hand
vectors.py               turns goldens into equations
bugs.toml                wrong specs; code-bugs.toml wrong programs; shell-bugs.toml wrong shells
random_cases.py          random trackers, for compare_random.py; field_cases.py, corpus_cases.py, corpus_check.py too
help_walk.py, surface.py br's help, walked, and the table of what is ported
docs/                    SPEC, DISCREPANCIES, PARITY, REPORT, STATE, PLAN, SURFACE.tsv
```

`br` is run by `legacy/oracle.py`. It puts standard input in `.beads/issues.jsonl` of a fresh workspace, and runs
`br --no-db` there with `TZ=UTC`, `LC_ALL=C.UTF-8`, and a clock fixed at 1790000000 by `legacy/fixed_clock.c`.

---

## Troubleshooting

### "line N is refused"

The port refuses some files that `br` reads, and names the line. Each kind is in
[docs/DISCREPANCIES.md](docs/DISCREPANCIES.md) (DISC-002 to DISC-016), for example a comment with `revision`, a dependency on
`external:…`, or a date like `2026-1-2`.

### "this folder's config.yaml, policy.yaml or routes.jsonl changes the answer"

The port has no configuration. When one in `.beads/` could change the answer, it refuses with status 7 instead of guessing.

### "br's database here and .beads/issues.jsonl differ", or "may hold what .beads/issues.jsonl doesn't"

`br` answers from its database, into which it first imports the file if that has changed. The port reads the database too, and
puts rows and lines together as that import does, and it writes the database where `br` does. Where it can't tell what comes out,
it refuses with status 7 (DISC-022: 2 of its 840 cases are left). With `--no-db` both programs use the file alone, and answer the same but for `show` (DISC-015).

### `bazel build` fails with goals

A contract no longer follows from the code. The error names the function and the goal. Change the spec first, then the code,
then the proofs. Never weaken a contract to close a goal.

### It doesn't build at all

Rattle builds only on x86-64-v3 Linux, and needs its compiler built at `3237c149`. Check the path in `.bazelrc`.

---

## Limitations

- Of the 20,566 cases, 148 are refused, each with its number ([Commands](#commands)): 79 rich output on a terminal or in TOON for some
  commands (DISC-021, 035, 037, 041, 044, 045, 048, 049, 051, 054, 114), 40 damaged databases where `br` goes on (DISC-026), 17 a
  folder's setup that the port doesn't follow (DISC-020), and 12 others. Slices are at work on all of them
- No program is started: `upgrade`, `doctor --selftest` and `doctor --bundle` start one, so the port refuses them (DISC-062). Rattle's
  standard library has no way to start a process, and none to speak TLS
- What a write leaves in `br`'s database is not yet always what `br` leaves: on d7725b9's program, of 11,764 writes that pass every case, 1,273 leave
  a tracker whose next reads differ from `br`'s (`legacy/db_after_check.py`). The cases compare the files, and leave the database out
  (DISC-018)
- No configuration of its own: it reads `config.yaml` and `policy.yaml` as `br` does, or refuses where it can't (DISC-020, DISC-025)
- The text and status of errors differ from `br`'s (DISC-001): of 6,236 of `br`'s errors that the errors gate compares, the port prints
  2,381 the same (status, output and standard error): wrong use, the errors of writes and those of `issues.jsonl`. Slices 44 and
  47 to 49 work on the rest, with `br`'s printer of errors already in the shell (`shell/src/brerror.rt`)
- Only the core's meaning is proved. The shell's safety is proved and its meaning tested. Nothing about time or memory is proved
- x86-64-v3 Linux only. Rattle is a research preview, pinned at `3237c149`
- On large trackers `br search` loses some issues, through a bug in its SQL engine (DISC-017). The port doesn't, so there they
  differ

---

## FAQ

### Is it proved equal to `br`?

No, and nothing could say that: `br` has no meaning in AnTT. The code is proved equal to the spec, for every input. The spec is
tested against `br`: on the goldens, on random files, and on real trackers.

### Why not just test the port against `br`?

The gates do that too. A test shows the files that were tried. A proof covers the files that nobody tried, and planted bugs show
whether either would notice a wrong program.

### Can it replace `br`?

Not yet. It has all 101 of `br`'s commands, and reads the command line as `br` does, but it refuses 148 of the 20,566 cases
([Limitations](#limitations)), and after a write its database is not yet always `br`'s: 1,273 of 11,764 writes leave a tracker
whose next reads differ. A refusal is safe, since it says so with status 7 and changes nothing; a difference after a write is not.

### What if `br` changes?

The port is pinned to `br` 0.7.6 by its SHA-256. A new release means new goldens, and the equations that fail show what changed.

### Who wrote it?

An AI coding agent, Claude, using the skills porting-to-rattle and rattle-mega-skill, which this port also tested.
`docs/SKILL-FRICTION.md` lists what the port taught them.

---

## About Contributions

Please don't take this the wrong way, but I do not accept outside contributions for any of my projects. I simply don't have the mental bandwidth to review anything, and it's my name on the thing, so I'm responsible for any problems it causes; thus, the risk-reward is highly asymmetric from my perspective. I'd also have to worry about other "stakeholders," which seems unwise for tools I mostly make for myself for free. Feel free to submit issues, and even PRs if you want to illustrate a proposed fix, but know I won't merge them directly. Instead, I'll have Claude or Codex review submissions via `gh` and independently decide whether and how to address them. Bug reports in particular are welcome. Sorry if this offends, but I want to avoid wasted time and hurt feelings. I understand this isn't in sync with the prevailing open-source ethos that seeks community contributions, but it's the only way I can move at this velocity and keep my sanity.

---

## License

MIT License (with OpenAI/Anthropic Rider) — see [LICENSE](LICENSE) for details. `br` is under the same license, in
`legacy/LICENSE.beads_rust`. Rattle is under Apache-2.0, and none of it is in this repository.

---

<div align="center">
  <sub>Written in Rattle. Proved with AnTT. Tested against br.</sub>
</div>
