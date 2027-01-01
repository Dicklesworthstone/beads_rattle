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

- **The spec equals `br`**: a script captures what `br` printed for each of 33,419 cases. Each answer that the core decides
  becomes an equation about the spec, 11,458 of them, which AnTT checks. The others, about the command line, the folder and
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
| Commands | All 101 | All 101 have cases: 95 answer as `br` in all of them, and 6 refuse some, each with a number ([Commands](#commands)) |
| Storage | SQLite, exported to JSONL | The JSONL file, and `br`'s database beside it. A read answers from both, as `br` does after its import. A write changes the file as `br` does, and the database where `br` writes there: the same rows, the history in `events` included, written by the port's own SQLite writer into the file itself, through the WAL and under `br`'s locks and SQLite's. Whenever it is stopped, the old database or the new one is there, whole; a write that is killed between the file and the database can lose its entry in the history (bdr-ps9.2.27) |
| Correctness | Tests | The core is proved equal to its spec; the spec is tested against `br` |
| Ends without a panic | Tested | Proved for the core (`#![total]`) |
| Platforms | Linux, macOS, Windows | x86-64-v3 Linux: proved, as Rattle has no other target. macOS on Apple silicon, arm64 Linux and x86-64 Linux without AVX2: the same sources, compiled by `rustc`, tested and not proved ([Building](#building)) |
| Speed | Its database answers fast once it is filled | Reads the file, and `br`'s database if there is one, anew each time: faster than `br --no-db`, slower than `br` with its database on large trackers ([docs/REPORT.md](docs/REPORT.md)) |

---

## Building

There are no released binaries. The program is built from the sources, in one of three ways.

### Linux: the proved program

It needs:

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

### macOS on Apple silicon: the tested program

Rattle compiles for x86-64 Linux alone, so on a Mac `rustc` compiles the same sources. It needs a nightly toolchain, and neither
Rattle nor Bazel:

```bash
rustup toolchain install nightly
bash macos/build.sh            # some minutes; the program is build/macos/beads
```

`macos/as_rust.py` writes the `.rt` files as Rust without their contracts, and `macos/host.rs` stands where `shell/src/host.rt` has
what only Linux has. Nobody edits the copies: the `.rt` files are the only source. The result is one file that needs nothing beside it.

**No proof covers this program.** The proofs are about the sources as Rattle reads them, and about the Linux program. This one trusts
`rustc`, Rust's library and `as_rust.py` as well, so it is tested instead: `macos/cases.py` plays all the cases on the Mac, against what
`br`'s own macOS program prints there ([How It Is Checked](#how-it-is-checked)).

### Linux on arm64, or on x86-64 without AVX2: the tested program

Rattle's program needs x86-64-v3, and nothing checks for it: on an older processor it ends with status 132 (an illegal instruction)
at its first allocation, even for `--version`. And Rattle doesn't compile for arm64. There `rustc` compiles the same sources, as on
a Mac, into one static file:

```bash
rustup toolchain install nightly
rustup +nightly target add x86_64-unknown-linux-musl aarch64-unknown-linux-musl
bash linux/build.sh                                       # any x86-64; the program is build/linux-x86_64-unknown-linux-musl/beads
bash linux/build.sh --target aarch64-unknown-linux-musl   # arm64, also from an x86-64 machine
```

`linux/build.sh` changes a copy of `shell/src/host.rt` in five places, for `rustc` and for the target, two more on arm64, and stops if
one of them has changed. What was said of the macOS program holds here too: no proof covers it, and it is tested on the cases.
`br version` names the target, as `br`'s own musl programs do, so the 40 cases that print it differ in that word.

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
`doctor --selftest` and `doctor --bundle`, which start a program (DISC-062).

| Command | Calls in 30 days | Cases answered as `br` answers | Cases refused, by number |
|---|---:|---:|---|
| `show` | 143,015 | 1,067 | none |
| `comments add` | 71,033 | 3,062 | none |
| `update` | 62,117 | 2,323 | none |
| `list` | 45,832 | 2,914 | none |
| `sync` | 36,450 | 2,931 | none |
| `ready` | 31,147 | 1,158 | DISC-022 1 |
| `create` | 23,864 | 1,186 | none |
| `close` | 18,979 | 799 | none |
| `dep cycles` | 11,395 | 197 | none |
| `search` | 8,052 | 429 | none |
| `comments` | 7,089 | 3,377 | none |
| `dep add` | 6,839 | 617 | none |
| `comments list` | 5,893 | 37 | none |
| `where` | 3,032 | 100 | none |
| `gate report` | 2,478 | 81 | none |
| `dep list` | 1,723 | 98 | none |
| `stats` | 1,638 | 206 | none |
| `gate list` | 814 | 118 | none |
| `blocked` | 745 | 374 | none |
| `lint` | 717 | 113 | none |
| `doctor` | 679 | 953 | DISC-069 2 |
| `dep remove` | 673 | 460 | none |
| `dep tree` | 637 | 90 | none |
| `coordination status` | 636 | 133 | none |
| `reopen` | 556 | 487 | none |
| `dep` | 551 | 1,582 | none |
| `count` | 471 | 214 | none |
| `label add` | 404 | 127 | none |
| `init` | 376 | 153 | none |
| `gate` | 219 | 212 | none |
| `status` | 212 | 104 | none |
| `config list` | 109 | 102 | none |
| `history` | 85 | 192 | none |
| `label` | 85 | 419 | none |
| `info` | 75 | 89 | none |
| `label remove` | 74 | 62 | none |
| `doctor migrate-schema plan` | 68 | 21 | none |
| `dep import` | 62 | 83 | none |
| `doctor migrate-schema recover` | 61 | 16 | none |
| `config get` | 60 | 50 | none |
| `epic status` | 47 | 60 | none |
| `config` | 44 | 358 | none |
| `delete` | 39 | 215 | none |
| `label list` | 38 | 98 | none |
| `doctor migrate-schema apply` | 33 | 22 | none |
| `q` | 29 | 120 | none |
| `epic` | 28 | 167 | none |
| `vcs-status` | 25 | 186 | none |
| `capabilities` | 24 | 209 | none |
| `config set` | 24 | 77 | none |
| `robot-docs` | 23 | 45 | none |
| `graph` | 21 | 111 | none |
| `upgrade` | 21 | 36 | none |
| `history prune` | 19 | 44 | none |
| `doctor migrate-schema` | 18 | 175 | none |
| `config schema` | 17 | 29 | none |
| `defer` | 17 | 176 | none |
| `schema` | 17 | 83 | none |
| `history list` | 16 | 44 | none |
| `capacity` | 15 | 287 | none |
| `doctor health` | 15 | 46 | none |
| `label list-all` | 15 | 58 | none |
| `robot-docs guide` | 15 | 34 | none |
| `audit` | 9 | 336 | none |
| `coordination` | 9 | 146 | none |
| `doctor migrate-schema heal` | 8 | 77 | none |
| `audit log` | 7 | 45 | none |
| `agents` | 6 | 179 | none |
| `epic close-eligible` | 6 | 94 | none |
| `version` | 6 | 95 | none |
| `changelog` | 4 | 141 | none |
| `audit record` | 3 | 118 | none |
| `capacity exempt` | 3 | 108 | none |
| `audit summary` | 2 | 47 | none |
| `config edit` | 2 | 7 | none |
| `config path` | 2 | 26 | none |
| `doctor capabilities` | 2 | 33 | none |
| `history restore` | 2 | 32 | none |
| `orphans` | 2 | 87 | none |
| `scheduler` | 2 | 122 | none |
| `doctor migrate-schema undo` | 1 | 17 | none |
| `audit coordination` | 0 | 66 | none |
| `audit label` | 0 | 41 | none |
| `capacity exemptions` | 0 | 48 | none |
| `capacity renew` | 0 | 58 | none |
| `capacity revoke` | 0 | 58 | none |
| `completions` | 0 | 34 | none |
| `config delete` | 0 | 45 | none |
| `doctor explain` | 0 | 57 | none |
| `doctor ls` | 0 | 27 | none |
| `doctor robot-docs` | 0 | 20 | none |
| `doctor undo` | 0 | 53 | none |
| `history diff` | 0 | 56 | none |
| `label rename` | 0 | 58 | none |
| `query` | 0 | 622 | none |
| `query delete` | 0 | 23 | none |
| `query list` | 0 | 81 | none |
| `query run` | 0 | 310 | none |
| `query save` | 0 | 194 | none |
| `stale` | 0 | 104 | none |
| `undefer` | 0 | 82 | none |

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
Each of the 101 commands has cases: 92 are answered in all of them, and 9 have some cases that the port refuses, with their numbers. Of
the 472 options (each command's own, and the global ones once), 470 are answered in all their cases, 2 in some, none in none, and 0
are named by no case. What that is worth in real calls is counted apart: over
473,966 calls of 30 days, sorted by their form, the program of join-56 (one of the joins before join-62)
answers 94.1 %, and the rest fail in `br` too, on the tracker that they were tried on: 3.8 % are usage errors, 1.1 % end in an error of
input or output, and 0.9 % name an issue that isn't there. None is refused for its form (on 6604cd3, 17.9 % were refused for the state of
the tracker).

---

## How It Is Checked

The gates, and what each said last, are in [docs/STATE.md](docs/STATE.md). The commands come from the skills porting-to-rattle and
rattle-mega-skill:

| Gate | Shows | Last |
|---|---|---|
| `check-spec.sh` | The spec type-checks with `antt` alone, and each golden that the core decides holds as an equation | ADMITTED, 11,458 equations from goldens (the lines `= refl` of the Vectors files) |
| `bazel build //...` | Every function meets its contract, ends, and doesn't panic | exit 0 |
| `plant-bugs.sh` | Each wrong spec, wrong program and wrong shell is caught | 691 wrong specs, planted at once on join-93's spec (12-26): 679 caught. The other 12 no longer changed what decides their case (a definition that nothing calls any more, a reader that their case no longer goes through); aimed again, all are caught. 367 of 367 programs and 987 of 987 shells, each on the code that last changed its part, up to rounds 34 and 35 (12-22). The code has moved since: on 261bc30's (12-31), 47 of 368 wrong programs and 496 of 1,134 wrong shells have no single place for their text (the text of 452 of those shells is nowhere now, since the YAML reader, the store and the writes were rewritten), and wait to be aimed again; they were caught on the code that they were written for. `plant-bugs.sh` takes no list with such an entry, so neither list has run on main since. On the joins' slices since: some of their wrong programs and shells, all caught but one, a wrong shell of S101 (a key that begins with `[` or `{`) that no case reaches yet; the rest not run, or run where a check could read another copy's program, which counts for nothing ([docs/STATE.md](docs/STATE.md)) |
| `built-conform.sh` | The built program prints what `br` printed, case by case, and writes the same files | 33,381 equal, 5 refused as agreed, 33 different ([Limitations](#limitations)), with the same sources built by `rustc` (2027-01-01). What a refusal leaves is compared, too. An error is compared as an error: what it says is the next gate's |
| `legacy/errors_gate.py` | What an error says: the status, standard output and standard error of each case that ends in an error of `br`'s, byte for byte, against `br`'s own, captured three times (DISC-001) | 10,757 of `br`'s errors captured, and 84 more that vary between its own runs: the port prints 10,724 of them the same (2027-01-01). The gate fails only on the cases that a slice lists as answered: 7,887, all the same. Of the 84 that vary, the port's answer fits the template of `br`'s three runs in 23. Of the other 33, 23 start a program (`upgrade`, `version --check`: DISC-042, DISC-062), 4 take the port's own `--jsonl` (DISC-024), and in 6 `br` panics (3 on an environment that isn't UTF-8, DISC-301; 2 on `audit summary --days` past its range and 1 on `list` on a terminal, DISC-302) |
| `legacy/errors_gate.py --warnings` | What `br` says on standard error where a command succeeds, with its status: warnings and notes that the other gates never compared | 22,534 cases, captured three times: 22,511 the same (2027-01-01). The port refuses the other 23, as the first gate says: 16 of bdr-ps9.1.25 and 7 of bdr-ps9.1.24 ([Limitations](#limitations)). 9 more vary between `br`'s own runs: its `--verbose` log (DISC-305, proposed) |
| `compare_random.py` | Both programs on random files, and on each field with each kind of value | On join-87's `beads.o3`, as on join-72's: 2,500 random reads, 4,000 writes of all kinds, 4,000 `update`s of labels and checklists, 3,000 `dep add`, 1,500 `dep remove` and 1,000 `reopen`: 0 differ, 0 refused. The table of each field with each kind of value, on join-69's: 20,664 reads, 13,776 writes and 20,664 `dep add`, 0 differ, 0 refused |
| Real trackers | Both programs on the files of private trackers, `br` with a database that has just read the file | 462 real trackers, 38,393 questions in JSON and text: no wrong answer, and no refusal without a number (on the program of 0da6c50) |
| `aged_check.py` | Both programs on copies of private trackers with the database that `br` had left beside each, of every age, each program on its own copy | On the proved program of 3e7f0db (12-27, join-122): 129 trackers, 9,254 questions in JSON and text, 79 answered otherwise: 77 on one tracker whose state `br`'s first read changes, where the port refuses each ([docs/PARITY.md](docs/PARITY.md)), and 2 searches with `--format`, which the check can't classify. Standard error the same in all. 961 searches where `br`'s engine misses what its own query finds by SQLite, counted apart (DISC-017; the check now also runs `br`'s query on the file's records where `br` warns that it reads the file instead) |
| `store_check.py` | The reader of `br`'s database, on copies of real ones, against SQLite and `br` | copies of 151 databases: no wrong answer; how many get one is below (on e52763c). Five of them again on 12-27: 3e7f0db's program answers 7 otherwise on one, writes with `--no-db` and `sync --status` beside a WAL that `br` inspects in a private snapshot; the next tree, proved (join-123) and not yet in main, answers all of them as `br` |
| `merge_check.py` | Reads and writes beside a database and a file that has changed since, on random pairs of the two, against `br` | Since join-69 nine reads and every kind of write on each pair. On join-87's `beads.o3`, as on join-72's, 1,000 pairs (seeds 61 and 62): no answer differs, none that the port could answer is refused, and in 9 pairs only the port refuses, as DISC-022 agrees. The same 500 pairs of seed 61 found 57 wrong answers on join-69's program ([docs/STATE.md](docs/STATE.md)) |
| `legacy/db_after_check.py` | What each program reads after its own write, `br` against the port, with the database: the cases' state after a write leaves it out (DISC-018). Since the port writes `events`, that table is compared, too | On the program that writes `events` (12-26, after join-96), all 15,713 writes among the cases: 15,601 leave the same, 112 don't: 31 `list --json`, 40 `show`, 22 `config list`'s `_computed.prefix` (DISC-304), 16 `events` (DISC-309, and one database that only the port leaves readable), 2 `query list`, 1 the next read. Before that, without `events`: on join-93's program (join-91's bytes), all 15,702 writes among the cases: 15,602 read the same after, 100 don't. Each of the 100 passes its case, so both programs leave the same files; what differs is the next read beside the database, which only `br` writes (DISC-022): in 42 `br`'s next read refuses and the port's answers, in 5 the other way, 17 `show` other ids, 11 `config list`'s `_computed.prefix` (DISC-304), and 25 other content (labels, counts, a title, `updated_at`, the order of two edges between one pair). On join-87's, of 15,661 writes, 97 didn't: the same but for 4 more and 1 fewer, all of `_computed.prefix`. On join-62's, 15,273 writes, 192 didn't. On join-41's program, 14,450 writes among the cases: 13,719 read the same after, 731 don't; on join-68's, 619 of those 731 read the same, and 112 didn't. Before: on d7725b9's program, 11,764 writes that pass every case: 10,491 read the same after, 1,273 (10.8 %) don't. That is the next work (slices 40 and 41). On d7725b9's successors: the 106 writes of saved queries, all the same; the 229 of slices 22 and 35, 218 the same, and in 11 `br`'s next `list --json` has `source_repo_path` and the port's not, the same gap. Of the 163 of `doctor`'s writes (slice 38), 116 the same, and in 47 the next `config list` or `query list` differs; of the 158 of `sync` (slice 39), 154 the same, and after 4 `sync --merge` the port refuses the next `list --json`. Of the 82 writes among the cases of environment variables and keys (slice 42, on its own tree), 71 the same, and in 11 the next `list --json` lacks `source_repo_path` |
| `legacy/db_crash_check.py` | The port is killed before each step of a write (on Linux each `write`, `fsync`, `rename` and `unlink`, on macOS each `rename` and `unlink`). Then `br`, or the port, looks at the tracker, writes to it, and runs `doctor` | On Linux, tested and not yet on the proved program (12-31): `update`, `create`, `close`, `delete`, `sync --merge`, `sync --reconcile` and a forced import beside a database with changes in its WAL alone: 658 kills, none left a database that was neither the old one nor the new one, that SQLite's check found broken, or that either program couldn't go on with. 9 times `br`'s next merge or reconcile refused once, for a commit that the WAL's index didn't tell it of, and the second try had both changes. `br` itself, killed 1,940 times, left 88 such findings, as of a WAL that its next command refuses. On macOS 64 kills of the version before 12-31, which wrote a new file each time; not run since. The six wrong orders of `crash-bugs.toml` that this check is for are caught |
| `legacy/db_beside_check.py` | The port beside programs that open `beads.db` with plain SQLite, which knows nothing of `br`'s locks: one that has it open, holds its write lock, was killed or lost its power, and two that write all the time while `br` and the port do | On Linux, tested and not yet on the proved program (12-31): 4,711 commits of plain SQLite in three rounds of 15 seconds, none lost; 114 single situations, none wrong. Until 12-31 the port put a new file in the database's place with each write, and lost what such a program wrote after that: 606 of 606 in the same check. On macOS 4,385 commits, none lost. Three bugs of `crash-bugs.toml` are for this check, the old way itself among them, and each is caught |
| `legacy/db_index_check.py` | Whether a write keeps an index that somebody else put into the database, and values that `br` never writes (BLOBs, REALs): twelve forms of index, six commands, `br` against the port | 72 pairs, `br` answers in all: in 42 (seven indexes on plain columns, in five tables) both answer, and leave the same schema and values; in 30 the port refuses and changes nothing (DISC-308) |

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
                         db_after_check.py, what each program reads after its own write; db_crash_check.py,
                         db_beside_check.py and db_index_check.py, what a stopped write leaves, what becomes of the
                         writes of a program with plain SQLite, and whether others' indexes stay
macos/                   the program for macOS: build.sh, as_rust.py and host.rs build it, cases.py and fixed_clock.c test it
                         against br's own, and stop_at.c kills it for db_crash_check.py
legacy/databases/        databases that br made for the cases, and make.py, which has br make them
legacy/yamlwords/        the shell's YAML reader against br's library, on made-up and real files
store_check.py           the shell's reader of br's database against SQLite and br, on copies of real databases
merge_check.py           reads and writes beside a database and a changed file against br, on random pairs of the two
cases.py, cases.tsv      the cases
goldens.json             what br printed for each case. Never edited by hand
vectors.py               turns goldens into equations
bugs.toml                wrong specs; code-bugs.toml wrong programs; shell-bugs.toml wrong shells; crash-bugs.toml wrong
                         orders of the steps of a write
random_cases.py          random trackers, for compare_random.py; field_cases.py, corpus_cases.py, corpus_check.py too
help_walk.py, surface.py br's help, walked, and the table of what is ported
docs/                    SPEC, DISCREPANCIES, PARITY, REPORT, STATE, PLAN, SURFACE.tsv
```

`br` is run by `legacy/oracle.py`. It puts standard input in `.beads/issues.jsonl` of a fresh workspace, and runs
`br --no-db` there with `TZ=UTC`, `LC_ALL=C.UTF-8`, and a clock fixed at 1790000000 by `legacy/fixed_clock.c`. The workspaces
are made in `ORACLE_WS`. Set it to `/var/tmp/beads-rattle`: the goldens were captured there, and `br` shows the folder in some
panels. Without it the oracle takes `.oracle/` beside `legacy/`, below this repository's own `.beads/`, and refuses, since `br`
would find that tracker.

---

## Troubleshooting

### "line N is refused"

The port refuses some files that `br` reads, and names the line. Each kind is in
[docs/DISCREPANCIES.md](docs/DISCREPANCIES.md) (DISC-002 to DISC-016), for example a comment with `revision`, a dependency on
`external:…`, or a date like `2026-1-2`.

### "br follows rules here that the port doesn't"

The port reads `config.yaml`, and the `workflow` of `policy.yaml` (its statuses, moves, required fields and gates), as `br` does.
Where a file in `.beads/`, or a `mayor/town.json` above, could change the answer in a way it can't tell, it refuses with status 7
instead of guessing (DISC-020, DISC-025).

### "br's database here and .beads/issues.jsonl differ", or "may hold what .beads/issues.jsonl doesn't"

`br` answers from its database, into which it first imports the file if that has changed. The port reads the database too, and
puts rows and lines together as that import does, and it writes the database where `br` does. Where it can't tell what comes out,
it refuses with status 7 (DISC-022: 2 of its 840 cases are left). With `--no-db` both programs use the file alone, and answer the same but for `show` (DISC-015).

### `bazel build` fails with goals

A contract no longer follows from the code. The error names the function and the goal. Change the spec first, then the code,
then the proofs. Never weaken a contract to close a goal.

### It doesn't build at all

`bazel build` works only on x86-64-v3 Linux, and needs Rattle's compiler built at `3237c149`. Check the path in `.bazelrc`. On a Mac
use `bash macos/build.sh`, and on arm64 Linux or an older x86-64 `bash linux/build.sh` ([Building](#building)). Where the program
ends with status 132 at once, even for `--version`, the processor lacks AVX2 or BMI2: build it with `linux/build.sh`.

---

## Limitations

- Of the 33,419 cases, 5 are refused, each with its number: 4 `ready` and `blocked` beside an issue whose status is another word for
  closed, whose goldens are of `br --no-db`, and 1 a database that `br` reads in a way the port can't tell (DISC-022)
- 33 cases fail. In 16 an index of the database is damaged: `br` leaves something out of its answer and ends with 0, and the port says
  that the database is damaged and ends with 7 (bdr-ps9.1.25). In 7 a link points at an issue that only the database has, or whose name
  has a capital letter, and the port refuses the write (bdr-ps9.1.24). The other 10 are no faults of the port: 6 goldens hold a file that
  another case had left in the home folder (bdr-ps9.4.3), and 4 are answers of `br --no-db` to a question asked with the database
  (bdr-ps9.3.1)
- On large trackers most commands take longer than `br`'s, since the port reads and checks the whole database and file for each. At
  10,000 issues a write takes four to five times as long, `list` three times, and `graph --all` needs ten times the memory (bdr-ps9.4.1).
  At 1,000 it is up to three times, and some are faster ([docs/PARITY.md](docs/PARITY.md))
- No program is started: `upgrade`, `doctor --selftest` and `doctor --bundle` start one, so the port refuses them (DISC-062), but
  where `--selftest` can't make its throwaway folder it says `br`'s error (S54.1). Rattle's standard library has no way to start a
  process, and none to speak TLS
- What a write leaves in `br`'s database is not always what `br` leaves. Of 15,713 writes among the cases, 112 leave a tracker whose
  next reads, or whose history, differ from `br`'s (`legacy/db_after_check.py`): nearly all beside a damaged or odd database, and 22 of
  them `config list`, where `br` itself answers by chance (DISC-304). The cases compare the files, and leave the database out (DISC-018)
- A write that makes the database anew (one of an older schema, one that can't be used, or `sync --import-only --force` and
  `--rebuild`) needs it for itself. Where another process keeps it open for longer than `--lock-timeout`, `br` writes and the port
  refuses (DISC-306). Any other write goes into the file under SQLite's locks, as `br`'s does
- `sync --migrate-source-repo-path` beside a database of an older schema, which `br` upgrades in place: the port refuses, and points to
  `br doctor migrate-schema heal`. That is work to do, not an agreed difference
- A read that has to import the file into a damaged database: after `comments add --no-db` beside an `issues` table whose tree is
  out of order, or an odd value in a link, `br`'s next `list` fails, and the port answers ([DISCREPANCIES](docs/DISCREPANCIES.md), the sixth)
- Where a write finds its database damaged only as it writes (a WAL certificate, or an index of a table that it writes in), beside a
  file, `br` moves the database aside and makes it again from the file: `create`, `update` and `close` then go on, and `comments add`,
  `label add`, `defer` and `undefer` fail with an error of their own (S13.7.9). The port does the same, but for what FrankenSQLite writes to the
  SHM and the certificate (DISC-115)
- No configuration of its own: it reads `config.yaml` and `policy.yaml` as `br` does, or refuses where it can't (DISC-020, DISC-025)
- The text and status of some errors differ from `br`'s (DISC-001): of 10,757 of `br`'s errors that the errors gate compares, the port
  prints 10,724 the same (status, output and standard error). Of the other 33, 23 are `upgrade` and `version --check`, which start a
  program (DISC-042, DISC-062); 4 take the port's own `--jsonl` (DISC-024); and in 6 `br` panics (3 on an environment that isn't
  UTF-8, DISC-301; 2 on `audit summary --days` past its range and 1 on `list` on a terminal, DISC-302), where the port refuses
- Only the core's meaning is proved. The shell's safety is proved and its meaning tested. Nothing about time or memory is proved
- Proved on x86-64-v3 Linux alone. The programs for macOS and the other Linux systems, which `rustc` builds, are tested. None for
  Windows or for a Mac with an Intel processor. Rattle is a research preview, pinned at `3237c149`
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

Not yet everywhere. It has all 101 of `br`'s commands, and reads the command line as `br` does. Both can work in the same tracker by
turns, and beside a program that has the database open with plain SQLite: a write keeps the history, waits for `br`'s locks and for
SQLite's, and leaves a database that `br doctor` finds nothing wrong with. What is missing: it refuses 11 of the 32,610 cases and
fails 15 ([Limitations](#limitations)); on Linux it can't start another program, as `upgrade` does; and of 15,713 writes among the
cases 112 left a tracker that reads otherwise than after `br`'s own write, when that was last counted (12-26). A refusal is safe, since
it says so with status 7 and changes nothing; a difference after a write is not.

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
