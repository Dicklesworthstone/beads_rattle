# Report: a part of `br` in Rattle

**Version**: this report is of e52763c (2026-12-22), when the port had 16 of `br`'s commands. Since then two rounds of slices have
answered all 101 commands in their cases (`docs/SURFACE.tsv` has each one's state, worked out from the cases), and each round's gates
are in `CHANGELOG.md` and `docs/STATE.md`. The checks below that only this report has (random runs, real trackers, planted wrong
versions) were run on that version; it will be written again when they have run on the last. That of the YAML reader has: its
counts on the reader that is in use now, `shell/src/yaml.rt`, are in `docs/PARITY.md`. What it says of the database and of the systems is
out of date: the port writes `br`'s database, with its history (DISC-018, S12.13), and there is a program for macOS on Apple silicon,
compiled from the same sources, tested and not proved (`README.md`, Building).

**Hold**: nobody has agreed yet to the differences in `docs/DISCREPANCIES.md`, where the port refuses what `br` answers. The
command line, open in the last report, is read as `br` reads it now (`docs/PARITY.md`, rounds 15 and 16).

## Is it correct

```
Port of:    br 0.7.6, SHA-256 73cbef7f…4b9
Scope:      16 of br's 101 commands and 142 of its 521 options (28 in part). Those commands are 92.7% of 510,875 calls by
            agents in 30 days (docs/SURFACE.tsv), which counts every call of them, also one that the port refuses. 80,080 of
            the calls, 15.7% of all, ask a read for text, and 26,444, 5.2%, ask for help or the version. Both are refused. The commands: ready,
            blocked, show, list, comments, comments list, dep cycles and search with --json; comments add, create, update,
            close, reopen, dep add and dep remove, which write; and of sync --status, and --flush-only where nothing is to be written. On br's command line as clap
            reads it, in a folder whose .beads holds issues.jsonl, or for a read on a file that --jsonl names. Not ported:
            the other commands and options, every format of a read but JSON (with -q, text and CSV print nothing, as in br),
            and writing br's database. The port reads it: a read answers from its rows, with a changed file's lines merged
            in, and a write asks whether it holds the file then
Proved:     for each of the sixteen, the core function that the program calls ≡ its definition in beads_rattle/specs, for
            all inputs. Each ends without a panic if the caller's lock limit is above 34, as a program's main has it.
            bazel build //... exit 0, Rattle 3237c149, axioms: none. For create the ten hashes that
            it takes the id from are given to that function: SHA-256 is the shell's, and only tested
Tested:     spec == original: 4,476 goldens as equations, checked by antt; the other 9,253 are about the shell
            program == original: conform PASS on both builds, 12,057 equal and 1,672 refused as agreed, of 13,729 cases.
            Random questions: 2,500 reads, 0 differ, and 13,500 writes, 1 differs, where both refuse (DISC-009). Each field with
            each kind of value, on the programs before: 21,000 reads and 41,664 writes, 0 differ. 462 real trackers, 20,952 questions: no wrong answer, and no refusal without a number
            the shell's reader of br's database, on copies of 151 real ones: no wrong answer. Its merge of a changed file, on
            500 random pairs of a database and a file, and 2,000 before: no answer differs. Its YAML reader, against br's library on 8 million
            made-up files, actors and prefixes, and on 443 real files: nothing taken that br doesn't give
Planted:    690 wrong specs, 367 wrong programs and 987 wrong shells, all caught, 12 of the shells only after new cases
Different:  DISC-001: errors have other text, and the port ends with 7 for each error and each refusal. DISC-002 to
            DISC-016: forms of files and arguments that br reads and the port refuses. DISC-017: br search loses issues on
            large trackers, and the port doesn't. DISC-018: a write doesn't write br's database. DISC-019 to DISC-022:
            options, setups and databases where br would answer otherwise than from the file, and the port refuses.
            DISC-023, DISC-024: br's help and version, and its commands, options and formats that aren't ported.
            DISC-025: a policy, routes and a town, which the port refuses. DISC-026: a damaged database, or one with somebody
            else's index, where br goes on and the port refuses. DISC-027: the other modes of sync. DISC-028: a close where
            only some of the issues can be closed, which br does in part and the port refuses. DISC-029: a new tombstone, an empty
            reference, and an id that br would keep out of the file. DISC-030: ready in the last thousandth of a second, by a
            clock before 2014 or after 2106. DISC-031: a new parent for an issue with two of them. DISC-032: a ring of more than 501
            issues, which br writes. DISC-033: a task named by a text beyond ASCII
Not shown:  that the shell's reader of br's database decides right on databases unlike the real ones above and those made
            for the cases. That br follows the spec on files that nobody ran. The shell: 8,405 lines whose safety
            alone is proved, tested by the goldens and the planted bugs. Anything about time and memory but the commands
            below. That the number in "line N is refused" is the line that br means. That a refusal isn't an error: both
            end with 7, and only their text tells them apart
```

## Is it faster

Measured on 2026-12-19 for `ready` and `blocked`, before the other commands were ported. Medians of 4 or 5 alternating rounds of
all programs, whole processes, equal output. AMD EPYC 7282, 64 threads, in use by others (load 17). The port is `beads.o3`. All
numbers, with spreads, are in `docs/perf/2026-12-19.json`.

| Tracker | Question | `br --no-db` | `br` with its database | Port | Against the database |
|---|---|---|---|---|---|
| 13,577 issues, 49 MB | ready | 17,494 ms | 299 ms | 186 ms | 1.6× |
| | blocked | 17,924 ms | 640 ms | 183 ms | 3.5× |
| 7,900 issues, 83 MB | ready | 16,069 ms | 269 ms | 143 ms | 1.9× |
| | blocked | 15,697 ms | 504 ms | 133 ms | 3.8× |
| 3,226 issues, 11 MB | ready | 3,678 ms | 98 ms | 35 ms | 2.8× |
| | blocked | 3,789 ms | 203 ms | 36 ms | 5.6× |

**Where it is slower.** The port uses up to 32 threads, and `br` has 4. On one processor `ready` loses on the two large trackers:
422 ms against 296 ms, and 379 ms against 266 ms. There `blocked` still wins, by 1.5× and 1.3×.

**What the comparison leaves out.** The database was filled before the clock ran. That took `br` 17.7 s on the first tracker, and it
is only needed when the file has changed. `br --no-db` is slow because it fills a database in memory for each question, which says
nothing about Rust or Rattle. The port reads the file anew each time, and has nothing that can be out of date. Since then the
shell also reads `br`'s database, its setup and its configuration before it answers. On a tracker of 8,378 issues and 29 MB, with a
database that holds the file, `list` and `ready` take 0.67 to 0.72 s, of which 0.115 s are the answer (`--no-db`), measured on
2026-12-21 under load. **On the largest trackers the port loses to `br` with its database**: on three copies with 7,900 issues, 83 MB
and a database of 152 to 175 MB, `list` and `ready` take the port 4.5 to 7.6 s, since it reads every table and prints every row to
compare it. On two of them, where `br` has imported the file, it takes 0.5 to 4.8 s, and 0.3 to 0.6 s when the machine is less
busy. On the third the import was still to be made, and `br` hadn't answered `list` after 40 s, when it was stopped (2026-12-22,
three runs of each, one under load 85 and two at 95 to 115). On a copy with 13,544 issues, 48 MB and a database of 74 MB, which `br`
had imported by then, the port takes 1.44 to 1.52 s for `list`, `ready` and `show`, and `br` 0.17, 0.26 and 0.09 s: **8, 6 and 16 times
as long**. The first command of `br` there took more than 90 s, for its import. The program of this commit, five runs of each, one
program after the other, under load 30, with equal output: `list` 1.04 to 1.18 s, `ready` 1.01 to 1.05 s and `show` 0.91 to 1.00 s, against 0.11 to 0.15,
0.16 to 0.18 and 0.11 to 0.12 s. `comments add` takes 2.5 s with the database, as `br` does (2.2 to
2.65 s). With `--no-db`, on 7,900 issues and 83 MB, the port takes 2.4 to 2.8 s (`beads` 3.1 to 3.6 s) and `br` 24.5 to 24.9 s: two
runs of each, one after the other, under load 60 to 75, with the same answer and the same files.

Peak memory for `ready` on the three: the port 122, 162 and 31 MiB, `br` with its database 132, 131 and 85, `br --no-db` 904, 1273 and
315.

## What it cost

| | |
|---|---|
| Lines | Original: 291,704 of Rust in 130 files at the tag, most of it about other things. Port: 10,655 of core in 27 files, 8,405 of shell in 8, 27 of program. Spec 5,059, proofs 6,517 without the 13,900 of generated equations |
| Functions, and goals by hand | 793 functions in the core. `beads_rattle/proofs/Lib.antt` exports 134 answers by hand |
| Time of a gate | On a build host in use by others: the spec with all equations 69 s, a build with its proofs 80 s, a conform of all 11,342 cases 119 s with two of them at once |
| Days | Four, 2026-12-19 to 2026-12-22, by an agent |

## Evidence

| What | Command | Where |
|---|---|---|
| Build, goldens | `bazel build //...`, `built-conform.sh` | `docs/STATE.md` |
| Field table, random files | `compare_random.py --may-refuse 7` with `field_cases.py` and `random_cases.py` | `docs/PARITY.md` |
| Real trackers | `corpus_check.py` | `docs/PARITY.md`. The files are private |
| `br`'s database | `store_check.py` on copies of the real ones | `docs/DISCREPANCIES.md`, DISC-022 |
| The YAML reader | `legacy/yamldiff`; since `shell/src/yaml.rt` (12-27), `legacy/yamlwords` | `docs/DISCREPANCIES.md`, DISC-020; `docs/PARITY.md` for the last run |
| Planted bugs | `plant-bugs.sh` with `bugs.toml`, `code-bugs.toml` and `shell-bugs.toml` | `docs/STATE.md` |
| Times | `bench.sh` of rattle-mega-skill | `docs/perf/2026-12-19.json` |
