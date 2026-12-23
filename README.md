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

- **The spec equals `br`**: a script captures what `br` printed for each of 19,037 cases. Each answer that the core decides
  becomes an equation about the spec, 8,363 of them, which AnTT checks. The others, about the command line, the folder and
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
| Commands | All 101 | 8 that read, from `.beads/issues.jsonl`; `comments add`, `create`, `update`, `close`, `reopen`, `dep add` and `dep remove`, which write it; and `sync`, where it writes nothing |
| Storage | SQLite, exported to JSONL | The JSONL file. Beside `br`'s database a read answers from both, as `br` does after its import; a write needs the two to say the same ([DISC-022](docs/DISCREPANCIES.md)) |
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
beads_rattle [--jsonl FILE] [--now SECONDS] ready --json [--limit N]
                 [--sort hybrid|priority|oldest] [--include-deferred]
beads_rattle [--jsonl FILE] blocked --json [--limit N]
beads_rattle [--jsonl FILE] show --json ID...
beads_rattle [--jsonl FILE] list --json [--limit N] [-a|--all] [-s|--status STATUS]...
                 [-t|--type TYPE]... [-l|--label LABEL]...
beads_rattle [--jsonl FILE] comments [list] --json ID
beads_rattle [--jsonl FILE] dep cycles --json [--include-closed] [--blocking-only]
beads_rattle [--jsonl FILE] search --json [--limit N] [-a|--all] TEXT
beads_rattle [--now SECONDS] comments add [--json] [--author NAME] [-m TEXT | -f FILE] ID [TEXT]...
beads_rattle [--now SECONDS] create [--json|--silent] [TITLE | --title TEXT] [-t|--type TYPE] [-p|--priority PRIORITY]
                 [-d|--description TEXT | --description-file FILE] [--slug TEXT] [--parent ID] [--deps [KIND:]ID,...]...
                 [-l|--labels LABEL,...]... [-s|--status STATUS] [-a|--assignee NAME] [--owner NAME] [-e|--estimate MINUTES]
                 [--external-ref TEXT] [--design TEXT] [--acceptance-criteria TEXT] [--prerequisites TEXT] [--notes TEXT]
beads_rattle [--now SECONDS] update [--json] [-s|--status STATUS] [--claim] [-p|--priority PRIORITY] [--title TEXT]
                 [--assignee NAME] [--owner NAME] [-d|--description TEXT | --description-file FILE] [--design TEXT]
                 [--acceptance-criteria TEXT] [--prerequisites TEXT] [--notes TEXT | --append-notes TEXT...]
                 [--check-acceptance TASK]... [--uncheck-acceptance TASK]... [--add-acceptance TEXT]...
                 [--add-label LABEL]... [--remove-label LABEL]... [--set-labels LABEL,...]
                 [--transition-comment TEXT] [--if-unchanged DATE] [--force] [ID]...
beads_rattle [--now SECONDS] close [--json] [-r|--reason TEXT] [--transition-comment TEXT] [--session ID] [-f|--force]
                 [--suggest-next] [ID]...
beads_rattle [--now SECONDS] reopen [--json] [-r|--reason TEXT] [ID]...
beads_rattle [--now SECONDS] dep add [--json] [-t|--type KIND] [--metadata JSON] ID TARGET
beads_rattle [--now SECONDS] dep remove [--json] [-t|--type KIND] ID TARGET
beads_rattle sync --status|--flush-only [--json]
All take br's global options before the command or after it: --no-auto-flush, --no-auto-import, --allow-stale,
--no-daemon, --actor, --lock-timeout, -q, -v and --no-color, and all but show take --no-db. Options are read as clap
reads them: --limit=5, -sopen, -as open, -- before the words. `comment` is `comments`, and --robot or --format json is
--json. --wrap, --no-wrap, --stats, --long, --pretty, --tree and --detailed change nothing beside JSON. br's other
options, its other commands, its help and its other formats are refused with status 7 (docs/DISCREPANCIES.md, DISC-023
and DISC-024).
```

[docs/SPEC.md](docs/SPEC.md) has the decisions, by topic: S1 the command line, S2 the input, S4 what is computed, S5 the output,
S6 the order. Each clause names its cases.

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

[docs/SURFACE.tsv](docs/SURFACE.tsv) lists every command and option of `br` 0.7.6, with how often agents used it in 30 days.
The 16 commands here are 92.7% of 510,875 calls. **That isn't the share that gets an answer.** It counts every call of them, also those
that the port refuses. Two groups of these are known: 80,080 calls, 15.7% of all, ask a read for its text, without `--json`, and 26,444,
5.2%, ask for `--help` or `--version`. Both are answered since the join of the fleet's first eleven slices (CHANGELOG), which also brought `where`, `config`, `info`, `gate`,
`epic status`, `dep list`, `dep tree`, `graph`, `stats`, `count`, `status`, `stale`, `lint`, `label`, `delete`, `q`, `defer`, the modes of
`sync`, since slices 10 and 11 `coordination`, `scheduler`, `capacity`, `audit` and the other options of `update` and `create`, and since slices 14 to
16 `capabilities`, `schema`, `robot-docs`, `query`, `doctor` without writing, and TOON, and since slice 13 `init`, `history`,
`agents` and `completions`. `docs/SURFACE.tsv` is not yet written again for them. 142 of the 521 options are here, 28 of them in part.

---

## How It Is Checked

The gates, and what each said last, are in [docs/STATE.md](docs/STATE.md). The commands come from the skills porting-to-rattle and
rattle-mega-skill. All sixteen commands:

| Gate | Shows | Last |
|---|---|---|
| `check-spec.sh` | The spec type-checks with `antt` alone, and each golden that the core decides holds as an equation | ADMITTED, 8,363 equations |
| `bazel build //...` | Every function meets its contract, ends, and doesn't panic | exit 0 |
| `plant-bugs.sh` | Each wrong spec, wrong program and wrong shell is caught | 690 of 690 specs, 367 of 367 programs, 987 of 987 shells, on the code before the join. On the join's slices: their wrong specs, and some of their wrong programs and shells, all caught; the rest not run (CHANGELOG) |
| `built-conform.sh` | The built program prints what `br` printed, case by case, and writes the same files | 17,541 equal, 1,496 refused as agreed, 0 different, with both programs. What a refusal leaves is compared, too |
| `compare_random.py` | Both programs on random files, and on each field with each kind of value | 2,500 random reads: 0 differ. 13,500 writes: 1 differs, where both refuse and `br` has made a copy of the file by then (DISC-009). 69 are refused. 21,000 of the table for reads and as many for writes: 0 differ |
| Real trackers | Both programs on the files of private trackers, `br` with a database that has just read the file | 462 real trackers, 38,393 questions in JSON and text: no wrong answer, and no refusal without a number (on the program of 5e93ac9, the join before this one) |
| `store_check.py` | The reader of `br`'s database, on copies of real ones, against SQLite and `br` | copies of 151 databases: no wrong answer; how many get one is below |
| `merge_check.py` | Reads and writes beside a database and a file that has changed since, on random pairs of the two, against `br` | 500 pairs, and 2,000 on the programs before: no answer differs |

What the real trackers hold stays out of this repository. Only counts are recorded. In place, `br` answers from its database,
which can hold what the file doesn't: changes not yet written out, rows that its export drops, and the folder that each issue
was made in, which it prints and keeps over the file's. If the file has changed, `br` imports it first. So for a read the port takes
the rows from the database's file and its WAL, merges the file's lines into them as that import would, writes nothing, and answers
from the result. It refuses where it can't tell what `br` would do. A write beside a changed file goes the same way, if after that
import the database would hold the file and nothing else ([DISC-022](docs/DISCREPANCIES.md)). Of 151 real databases, 10 are refused by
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
legacy/                  how br is run for goldens: oracle.py, fixed_clock.c, and br's license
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
puts rows and lines together as that import does. It can't always tell what comes out, for example where `br` takes a line for
an issue that has another id, and it writes no database, so a write needs one that says what the file says. There it
refuses with status 7 (DISC-022). With `--no-db` both programs use the file alone, and answer the same but for `show` (DISC-015).

### `bazel build` fails with goals

A contract no longer follows from the code. The error names the function and the goal. Change the spec first, then the code,
then the proofs. Never weaken a contract to close a goal.

### It doesn't build at all

Rattle builds only on x86-64-v3 Linux, and needs its compiler built at `3237c149`. Check the path in `.bazelrc`.

---

## Limitations

- Only 16 of `br`'s 101 commands: 8 that read, with `--json`; `comments add`, `create`, `update`, `close`, `reopen`, `dep add` and `dep remove`,
  which write the file as `br` does; and two modes of `sync`, which don't write it
- `close` closes all the issues that it's asked for, or none. `br` closes those that it can (DISC-028)
- `create` makes one issue at a time, in a tracker that has an `issues.jsonl` already
- No database of its own. It reads `br`'s, and never writes it: a write is refused where the file and the database differ, and a
  read where the port can't tell what `br`'s import would make of them (DISC-022)
- No `policy.yaml` or routes, and no setting of `config.yaml`, the environment or the home folder that changes the answer (DISC-020,
  DISC-025). There it refuses, too
- The text and status of errors differ from `br`'s (DISC-001)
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

Not yet. It answers eight of `br`'s questions, creates, updates, closes, reopens and links issues, and adds comments. It answers those questions only in JSON,
and the other commands are missing. On those it has, it
reads the command line as `br` does (`--status=open`, `-sopen`, `-q`, global options anywhere), and refuses with 7 what it
doesn't take (`docs/PARITY.md`, rounds 15 and 16).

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
