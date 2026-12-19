# Report: a part of `br` in Rattle

**Hold**, for one reason: nobody has agreed yet to the ten kinds of files that the port refuses and `br` reads. All gates pass.

## Is it correct

```
Port of:    br 0.7.6, SHA-256 73cbef7f…4b9
Scope:      `ready --json` with --limit, --sort and --include-deferred, and `blocked --json` with --limit, as `br --no-db` answers
            them from issues.jsonl. Not ported: every other command, filter and format, the database, config.yaml, policy.yaml
Proved:     ready now limit order deferred_too text ≡ Answer.ready …, and blocked limit text ≡ Answer.blocked …, for all inputs,
            and they end without a panic if the caller's lock limit is above 34, as a program's `main` has it.
            bazel build //... exit 0, Rattle 3237c149, axioms: none
Tested:     spec == original: 547 equations. 510 are what `br` printed, or that it refuses. 37 are the agreed refusals
            program == original: conform PASS, 516 equal and 37 refused as agreed. 4797 files with each field and kind of value,
            6000 random files, and 246 real trackers with 4 questions each: no different answer
Planted:    86 wrong specs, 23 wrong programs and 4 wrong shells, all caught
Different:  DISC-001 the text and status of errors. DISC-002 to DISC-011 are files that the port refuses and `br` reads, such as
            a comment with `revision`, a dependency on `external:…`, or a date like 2026-1-2. None is in the 246 trackers
Not shown:  that `br` follows the spec on files that nobody ran. The shell: it is short, only its safety is proved, and goldens
            test it. Anything about time and memory. That the number in "line N is refused" is the line that `br` means
```

## Is it faster

Medians of 4 or 5 alternating rounds of all programs, whole processes, equal output. AMD EPYC 7282, 64 threads, in use by others
(load 17). The port is `beads.o3`. All numbers, with spreads, are in `docs/perf/2026-12-19.json`.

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
nothing about Rust or Rattle. The port reads the file anew each time, and has nothing that can be out of date.

Peak memory for `ready` on the three: the port 122, 162 and 31 MiB, `br` with its database 132, 131 and 85, `br --no-db` 904, 1273 and
315.

Before the fast version, in an earlier run on the same machine, the port took 1247 ms where it now takes 186.

## What it cost

| | |
|---|---|
| Lines | Original: the six files that were read have 40,700, most of it about other things. Port: 3,243 of core and 141 of shell and program. Spec 1,585, proofs 1,591 without the 1,655 of generated equations |
| Functions, and goals by hand | 232 functions. 37 answers by hand, 17 of them for the fast versions |
| Time of a gate | The laws alone 0.4 s, the spec with all equations 5 s, the build with its proofs 11 to 14 s after a change |
| Days | One, on 2026-12-19, by an agent |

## Evidence

| What | Command | Where |
|---|---|---|
| Build, goldens | `bazel build //...`, `built-conform.sh` | `docs/STATE.md` |
| Field table, random files | `compare_random.py --may-refuse 7` with `field_cases.py` and `random_cases.py` | `docs/PARITY.md` |
| Real trackers | `compare_random.py --hide` with `corpus_cases.py` | `docs/PARITY.md`. The files are private |
| Planted bugs | `plant-bugs.sh` with `bugs.toml`, `code-bugs.toml` and `shell-bugs.toml` | `docs/STATE.md` |
| Times | `bench.sh` of rattle-mega-skill | `docs/perf/2026-12-19.json` |
