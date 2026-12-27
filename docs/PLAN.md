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
| License | MIT with a rider on who may use it. Its owner asked for this port, and published it on 2026-12-20 under the same license |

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
| 2 | On which systems does it have to run? | Linux and macOS on Apple silicon, by the owner's word of 2026-12-26. The first answer here was "x86-64-v3 Linux, for this port, yes", which nobody had asked the owner about. Rattle has that target alone, so the program for macOS is compiled from the same sources by `rustc`, and is tested and not proved (`macos/`). `br` also runs on Windows; the port doesn't |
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

Later slices, in the order of their use, are in `docs/SURFACE.tsv` (`surface.py` writes it from `br`'s own `--help` and 30 days of
sessions, and works out each state from the cases and `differences.tsv`): `show`, `list`, `comments`, `dep cycles` and `search` came in
rounds two to four.

| Not ported | Class | Why |
|---|---|---|
| All other commands | scope | Next, by use: the reads as text, and then all others (STATE, "Next") |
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

## 8. Writes, the next rounds

Probed on 20 December 2026 with `br` 0.7.6, and read in `src/sync/mod.rs` at the tag. With its database, as agents run it:

| What | `br` does | Where |
|---|---|---|
| A change to issues that have a line | Their lines are replaced in place by the canonical form, every other line and the order stay as they are. If no line changes, the file isn't written | `try_existing_line_auto_flush`, `scan_existing_jsonl_replacements` |
| A new issue, or one that is removed | All lines are written in the order of their ids, the old ones as they were | `read_jsonl_lines_by_id`, `write_jsonl_lines_atomically` (GitHub #404) |
| The canonical form | serde's order of the fields of `Issue`, without `source_repo_path`; labels sorted and once each; dependencies and comments sorted; dates in UTC | `normalize_issue_for_export`, `model/mod.rs` |
| Beside the file | `.beads/.br_history/issues.<time>.jsonl`, the old file byte for byte, with `.meta.json` that has its SHA-256; `.beads/last-touched`, the id and the actor | `sync/history.rs` |
| With `--no-db` | The whole file is rewritten in the canonical form. So the two modes leave different files | |

`Record.antt` already has most of the canonical form: `fields_shown` is the record that `show` prints. The goldens of a write will
hold standard output, the status, and the files after the command: `issues.jsonl`, `last-touched`, and the backup with its meta.
Not compared: `beads.db` and the engine's files beside it, and lock files with random names (a row in DISCREPANCIES when the first
write comes).

Found after that, by `probe_canon.py`, `probe_writes2.py` and `list_left.py` on the build machine:

| What | Found |
|---|---|
| The canonical line, in the two modes | `br --no-db update ALL --title Z` and `br update ALL --title Z` with its database wrote the same line for every issue of 45 random files. So the full rewrite of `--no-db` shows the canonical line of each issue |
| A change that changes nothing | With its database, `br` doesn't rewrite that line. `--no-db` rewrites the whole file anyway |
| Writes refuse more than reads | An issue that `update` can't find, a tombstone, and a preflight check `json_valid` of the whole file, on files that `ready` and `list` read. Statuses 3, 4 and 7, with a JSON error |
| `comments add` | The comment's id is the largest in the file plus one. Author: `--author`, the actor, `BD_ACTOR`, `BEADS_ACTOR`, `USER`, `LOGNAME`, `USERNAME`, `unknown`. Actor: `actor` of the config, `USER`, `unknown`. `updated_at` becomes now. Without a text: status 4 |
| `last-touched` | The id and the actor (not the author), each with a newline |
| The other lines | Kept, but each ends with `\n` alone (`\r` and missing ends are fixed), and blank lines are dropped. A new id makes the whole file sorted by id |
| Modes | `issues.jsonl` and `last-touched` become 600. The history follows the umask |
| `.br_history` | A backup of the file before each write, `issues.YYYYMMDD_HHMMSS_<ns>.jsonl` with `.meta.json` (SHA-256 of it). Skipped when it equals the latest backup or the latest is younger than a floor of 5 seconds; at most 100, none older than 30 days, and 1 GiB of those with a `.meta.json` that aren't protected. Only the floor (`BR_HISTORY_MIN_INTERVAL_SECS`) and the bytes (`BR_HISTORY_MAX_BYTES`) can be changed, by variables, and `sync.history_enabled: false` or `no-history` in the settings turns it off. The goldens need folders that already have a history |
| Locks | `.write.lock`, `.br-jsonl-write-<h>.lock` and `.br-db-write-<h>.lock`, where `<h>` is the start of a SHA-256 of a tag and the canonical path, and `.sync.lock` with a database. They stay behind. The port has to take the same locks as `br`, or the two can't be run on one folder at the same time |

The shell of the goldens will be one script for both: a fresh folder, an environment given by words `@NAME=VALUE`, and after a
write a line `\x1e` with every file, its mode and its bytes, but `beads.db*` and `.br_recovery/`. A lock's name is shown as
`<path-hash>` when it is the hash of that folder's path.

To decide, by the owner, as it stood then. Items 1 and 2 are settled: the port writes `br`'s database, and with `--no-auto-flush` that
alone. By the owner's word of 2026-12-26 it writes the history (`events`) too, replaces the file such that a stop leaves the old
database or the new one, takes `br`'s lock for an open database, and keeps indexes that somebody else made (DISC-018, S12.12 to S12.14).

1. **`--no-auto-flush`** (with 12,423 of 71,033 `comments add` in 30 days). `br` then changes only its database, and the file later.
   The port has no database. Until it has a store of its own, it has to refuse that option.
2. **The database.** The port won't write `beads.db`. `br` reads the newer file at its next run. Run on 20 December 2026 in a
   new folder, the port's `comments add` and then `br`: it holds when the database has no unflushed change. When it has one
   (`br --no-auto-flush update X` before), `br` skips the import and refuses its automatic exports until `br sync --merge`.
   So the port's writes refuse there too, by the check of item 4.
3. **SHA-256** for the backup's meta: a port with a spec, as any other function.
4. **Reads where the database holds more than the file** (DISC-022). Found 20 December 2026: 13 of the 142 real databases that
   could be read had unflushed changes, newer versions, or issues the file lacked, and `br` answers from them. Done the same
   day, as the safe default: the shell reads `dirty_issues` and five keys of `metadata` from the SQLite file and its WAL
   (`shell/src/store.rt`), and refuses unless they say that the database holds the file and nothing else, as
   `auto_import_if_stale` decides. It agrees with a draft in Python on all 133 real databases that reach it, and 15 cases
   bring databases that `br` made. It refuses 96 of those 133 real folders. The owner may still agree that the port answers
   there as `br --no-db` does. Since then it also compares each row of `issues` with the file: the row has to be an issue
   of the file, and for a read have the `source_repo_path` of its line, which `br` prints and its import doesn't compare.
   Done on 21 December: a read is answered from the rows, after the import that `br` would do (S13.3.10). Nobody has to agree to
   anything there, since the answer is `br`'s own. A write still needs a database that holds the file.

Order: the canonical form and the two ways of writing the file, then `comments add`, `update`, `close`, `create` (its ids), and
`sync --flush-only`, `--status`, `--import-only`.
