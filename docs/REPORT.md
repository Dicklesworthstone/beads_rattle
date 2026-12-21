# Report: a part of `br` in Rattle

**Hold**: nobody has agreed yet to the differences in `docs/DISCREPANCIES.md`, where the port refuses what `br` answers. The
command line, open in the last report, is read as `br` reads it now (`docs/PARITY.md`, rounds 15 and 16).

## Is it correct

```
Port of:    br 0.7.6, SHA-256 73cbef7f…4b9
Scope:      9 of br's 101 commands and 60 of its 521 options (12 in part), which answered 63.5% of 510,875 calls by agents
            in 30 days (docs/SURFACE.tsv): ready, blocked, show, list, comments, comments list, dep cycles and search with
            --json, and comments add, the first that writes, on br's command line as clap reads it. In a folder whose
            .beads holds issues.jsonl, or on a file that --jsonl names. Not ported: the other commands and options, every
            format but JSON (with -q, text and CSV print nothing, as in br), and br's database, which the port reads only
            to see whether the file says all of it
Proved:     for each of the nine, the core function that the program calls ≡ its definition in beads_rattle/specs, for
            all inputs. comments_add ends without a panic. The eight others do if the caller's lock limit is above 34, as a
            program's main has it. bazel build //... exit 0, Rattle 3237c149, axioms: none
Tested:     spec == original: 1,103 goldens as equations, checked by antt; the other 2,507 are about the shell
            program == original: conform PASS on both builds, 3,195 equal and 415 refused as agreed, of 3,610 cases.
            6,000 random files, 14,391 of each field with each kind of value, and 9,096 questions on 246 real trackers:
            no different answer
            the shell's reader of br's database, on copies of 147 real ones: where the port answers (21 for list, 25 for
            comments add, 87 for that with --no-db), br with its database answers the same and leaves the same files. Its
            YAML reader, against br's library on 4 million made-up files and 230 real ones: no key taken that br doesn't
            give, none missed
Planted:    212 wrong specs, 98 wrong programs and 378 wrong shells, all caught
Different:  DISC-001: errors have other text, and the port ends with 7 for each error and each refusal. DISC-002 to
            DISC-016: forms of files and arguments that br reads and the port refuses. DISC-017: br search loses issues on
            large trackers, and the port doesn't. DISC-018: comments add doesn't write br's database. DISC-019 to DISC-022:
            options, setups and databases where br would answer otherwise than from the file, and the port refuses.
            DISC-023, DISC-024: br's help and version, and its commands, options and formats that aren't ported.
            DISC-025: a policy, routes and a town, which the port refuses. DISC-026: a damaged database, or one with somebody
            else's index, where br goes on and the port refuses; and a value changed in a row of the database by anything
            but br, such as a title, which br prints and the port doesn't notice
Not shown:  that the shell's reader of br's database decides right on databases unlike the 147 real ones and the 38 that
            br made for the cases. That br follows the spec on files that nobody ran. The shell: 4,583 lines whose safety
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
2026-12-21 under load. So with its database `br` may well be faster there now. `comments add` takes 2.5 s with the database, as
`br` does (2.2 to 2.65 s), and 14 to 15 s with `--no-db`, where `br` takes 19 to 20 s: `docs/STATE.md` says why.

Peak memory for `ready` on the three: the port 122, 162 and 31 MiB, `br` with its database 132, 131 and 85, `br --no-db` 904, 1273 and
315.

## What it cost

| | |
|---|---|
| Lines | Original: 291,704 of Rust in 130 files at the tag, most of it about other things. Port: 6,220 of core in 20 files, 4,583 of shell in 5, 18 of program. Spec 3,023, proofs 4,687 without the 3,330 of generated equations |
| Functions, and goals by hand | 451 functions in the core. 102 answers by hand, the names that `beads_rattle/proofs/Lib.antt` exports |
| Time of a gate | The spec with all equations 7.5 s. A build with its proofs and a conform of all 1499 cases 84 to 104 s, three at a time on the build host |
| Days | Two, 2026-12-19 and 2026-12-20, by an agent |

## Evidence

| What | Command | Where |
|---|---|---|
| Build, goldens | `bazel build //...`, `built-conform.sh` | `docs/STATE.md` |
| Field table, random files | `compare_random.py --may-refuse 7` with `field_cases.py` and `random_cases.py` | `docs/PARITY.md` |
| Real trackers | `corpus_check.py` | `docs/PARITY.md`. The files are private |
| `br`'s database | `store_check.py` on copies of the real ones | `docs/DISCREPANCIES.md`, DISC-022 |
| The YAML reader | `legacy/yamldiff` | `docs/DISCREPANCIES.md`, DISC-020 |
| Planted bugs | `plant-bugs.sh` with `bugs.toml`, `code-bugs.toml` and `shell-bugs.toml` | `docs/STATE.md` |
| Times | `bench.sh` of rattle-mega-skill | `docs/perf/2026-12-19.json` |
