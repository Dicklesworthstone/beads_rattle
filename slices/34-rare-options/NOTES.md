# Notes on slice 34 (`34-rare-options`: round 2)

## Status
- **READY**: all gates (`cases`, `clauses`, `spec`, `build`, `run`, `run-all`, `random 1000 7`, `random 1000 42`) passed with 0 failures (`17982/19342` passed and `1360` refused as agreed in `run-all`, `0 failed`).
- **Not planted** (owner order: `plant` is off).
- Left `doctor migrate-schema`, `audit`, and `capacity` completely untouched (owned by slice 23).

## Option Groups Covered & Behavior Found (`br` 0.7.6)

### 1. `doctor --selftest`, `--selftest-dir DIR`, `--keep`, `--bundle PATH`, `--include-db`, `--include-jsonl`, `--bundle-events N`
- **Source**: `br-src/src/cli/mod.rs` (`DoctorArgs`), `br-src/src/main.rs` (`doctor_subcommand_needs_write_lock`), `br-src/src/cli/commands/doctor.rs` (`execute`), `doctor_subsystems/selftest.rs`, `doctor_subsystems/bundle.rs`.
- **Check order & statuses**:
  1. Clap CLI validation (exit 2): `--selftest` and `--bundle` conflict with each other and with `--repair`, `--repair-indexes`, `--robot-triage`, `--quick`, `--git-runtime-files`. `--selftest-dir` and `--keep` require `--selftest`, and `--include-db`, `--include-jsonl`, `--bundle-events` require `--bundle`, **unless** a flag conflicting with `--selftest` / `--bundle` is present (in clap 4, a conflict cancels the requirement, so e.g. `doctor --no-db --quick --selftest-dir d --json` runs flat `doctor --quick`). These parent `DoctorArgs` conflict/requirement checks also apply when flat doctor flags precede a subcommand (`health`, `ls`, `capabilities`, `robot-docs`, `undo`, `explain`), while flat flags after a subcommand exit 2. `--selftest-dir` and `--bundle` require non-empty path values (rejecting leading `-` except lone `-`). `--bundle-events` accepts unsigned `usize` (`+N` allowed; negatives including `-0` and overflow exit 2). `--help` short-circuits before conflicts (exit 0).
  2. Write locks: `doctor_subcommand_needs_write_lock` returns `false` when `args.selftest || args.bundle.is_some()`, so neither mode creates `.write.lock`.
  3. Dispatch before subcommands: `doctor::execute` runs `--git-runtime-files` check, then `args.selftest`, then `args.bundle.is_some()`, BEFORE dispatching `args.subcommand`.
  4. Pre-spawn failures (exit 7, empty stdout, untouched files): `--selftest --selftest-dir` on a missing path, file, or read-only directory; `--bundle` when no `.beads/` exists or when the target file already exists, is a directory, or has a missing parent directory.
  5. **Refused under `DISC-062` (valid invocations that spawn `br` subprocesses)**:
     - `doctor --selftest` (alone or with `--selftest-dir <writable-dir>`, `--keep`, `--json`, `-q`, or before a doctor subcommand) runs 45 subprocess steps (`Command::new(exe)`) in a random temp directory `/tmp/br-selftest-XXXXXX` and prints wall-clock `ms` / `elapsed_ms` (even under `-q`).
     - `doctor --bundle <new-path>` (alone or with `--include-db`, `--include-jsonl`, `--bundle-events N`, `--json`, `-q`, or before a doctor subcommand) re-invokes `br` 7 times (creating a random `.doctor/runs/<ts>__<rand6>/` directory) and writes a `.tar.gz` archive containing the un-scrubbed temp workspace path, `elapsed_ms`, and varying compressed byte counts (even under `-q`).
     - Because Rattle's standard library cannot start subprocesses, the port refuses `--selftest` and `--bundle` with status 7 under **`DISC-062`** and leaves all files untouched. Because succeeding `br` runs vary across runs in `elapsed_ms`, random temp/run IDs, and archive bytes, succeeding invocations cannot be frozen as 3-run goldens (matching `slices/14-docs/SPEC.md` S34.6); all deterministic CLI checks (exit 2), conflict-cancels-requires flat runs (exit 0/1), `--help` (exit 0), and deterministic pre-spawn failure cases (exit 7) are captured in `cases.py` and answered identically to `br`. In 30 days of real invocations, `--selftest` had 0 calls and `--bundle` had 0 calls.

### 2. `status` and `stats` `--activity` and `--activity-hours N`
- **Source**: `br-src/src/cli/mod.rs` (`StatsArgs`, `Commands::Status(StatsArgs)`), `br-src/src/cli/commands/stats.rs` (`execute`, `should_include_activity`, `compute_recent_activity`, `git_recent_activity`).
- **Behavior**:
  - `status` and `stats` share `StatsArgs`. `--activity` is accepted once and overridden by `--no-activity`.
  - `--activity-hours N` uses clap's `value_parser!(u32)` (`0..=4294967295`, default `24`): accepts leading `+`, leading zeroes (`00024`), and `-0` (as `0`); rejects other negatives (`-1`), non-digits, empty value, duplicates, and `>= 4294967296` with exit 2.
  - Inside a `.git` repository, `br` calls `git log --since="<N> hours ago" -- <pathspec>` on the resolved workspace JSONL path (including `--db` and `@in=sub`). Probing `br` across `0..=4294967295` exposed two exact `git` behaviors:
    1. `approxidate`: for `N >= 100000000`, `git` treats `N` directly as a Unix epoch timestamp cutoff (`cutoff = N`); for `N < 100000000`, `git` subtracts signed 32-bit `(N * 3600) as i32` from `now`, returning an empty activity window (`commit_count: 0`, `hours_tracked: N`) whenever `now - delta < 0` (e.g. `497223` at `NOW = 1790000000`, wrapping back to positive deltas at `1193047`).
    2. `git log --since` (`revision.c::get_revision_1`) stops traversing immediately on the first popped commit with `committer_ts < cutoff` (important on non-monotonic commit timestamps).

### 3. `scheduler --robot` (and alias `schedule --robot`)
- **Source**: `br-src/src/cli/mod.rs` (`SchedulerArgs`, `resolve_output_format_basic_with_outer_mode`), `br-src/src/cli/commands/scheduler.rs`.
- **Behavior**:
  - `--robot` selects compact single-line `br.scheduler.v1` JSON output and overrides `-q`, `--format text`, `--format json`, `--format toon` (with or without `--stats`), `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`, and `@tty`.
  - Duplicate `--robot`, invalid `--format`, extra positional words, or invalid `--limit` exit 2; `--stale-claim-hours=-0` is accepted as `0`; negative `--stale-claim-hours` exits 7; `--help` exits 0.

## Bugs Found & Fixed in Existing Port Code
1. **`shell/src/line/more.rt`** (`doctor_conflicts`, `conflicts`): `More::Doctor` conflict/requirement checks were skipped whenever a doctor subcommand followed (`doctor --selftest-dir d health`, `doctor --include-jsonl ls`, `doctor --selftest --bundle x capabilities`, etc. wrongly ran the subcommand instead of exiting 2). Extracted `doctor_conflicts(given)` and applied it to `More::Doctor`, `More::DoctorCapabilities`, `More::DoctorRobotDocs`, `More::DoctorHealth`, `More::DoctorLs`, `More::DoctorUndo`, and `More::DoctorExplain` (leaving `More::DoctorMigrateSchema*` untouched).
2. **`shell/src/examining.rt`** (`DoctorFlags`, `parse_doctor_flags`, `run_flat`, `run`): separated `selftest_or_bundle` from `mutating`, added `DISC_062` refusal text, and checked `f.selftest_or_bundle` before `run_health` and `run_ls` so `doctor --selftest health` / `doctor --bundle x ls` do not wrongly execute `health` or `ls`.
3. **`shell/src/told.rt`** (`check_doctor_prefix`): updated the `--selftest`/`--bundle` refusal message to cite `DISC-062`.
4. **`shell/src/figures.rt`** (`run`): fixed `--activity-hours=-0` parsing (previously `amount("-0")` called `natural(b"-0")` which returned `u64::MAX`, emitting `"hours_tracked": 18446744073709551615` inside `.git` instead of `0`), and switched from hardcoded `Path::new(".beads/issues.jsonl")` to `&target.jsonl_path` via `issues_with_target`.
5. **`shell/src/gitread.rt`** (`collect_stats_activity`): matched `git`'s `approxidate("<hours> hours ago")` across all `u32` bounds (`0..=4294967295`) and stopped traversal immediately on `commit.committer_ts < cutoff` (removing the incorrect `slop = 5` walk past older `HEAD` commits that diverged on non-monotonic timestamps during random testing).
6. **`beads_rattle/proofs/Lib.antt`**: exported `pub mod VectorsRareOptions`.

## Changed & Added Files
- Existing files changed:
  - `shell/src/line/more.rt` (`doctor_conflicts`, `conflicts`)
  - `shell/src/examining.rt` (`DISC_062`, `DoctorFlags`, `parse_doctor_flags`, `run_flat`, `run`)
  - `shell/src/told.rt` (`check_doctor_prefix`)
  - `shell/src/figures.rt` (`run`)
  - `shell/src/gitread.rt` (`collect_stats_activity`)
  - `beads_rattle/proofs/Lib.antt` (`pub mod VectorsRareOptions`)
- Slice files in `slices/34-rare-options/`:
  - `prefix`, `cases.py` (163 cases), `SPEC.md` (`S54.1`–`S54.3`), `DISCREPANCIES.md` (`DISC-062`), `differences.tsv` (empty), `answered.txt` (empty; prior `DISC-047` and `DISC-054` cases were already answered by slices 25 and 18), `vectors.py` (65 equations in `VectorsRareOptions`), `random.py`, `try.py`, `NOTES.md`.

## Gate Results (Exact Last Lines)
- `cases`: `163 cases of the slice; 79 are answered by br` (`1 captured, each 3 times with equal results; 19342 in all`, `exit 0`)
- `clauses`: `19342 cases, 19342 named by a clause` (`exit 1` solely from pre-existing broad-wildcard warnings in older slices; 0 warnings on `rare_*`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 34, "declarations": 1983, "not_admitted": 0, "left_to_the_build": [], "only_equations": 65, "stand_in_types": true, "seconds": 2.63, "project": null}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `163 of 163 cases match the original (stderr not compared). 19179 others weren't asked` (`passed: 163, refused_as_agreed: 0, failed: 0`, `exit 0`)
- `run-all`: `17982 of 19342 cases match the original (stderr not compared), and 1360 are refused as agreed in DISC-015, DISC-019, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-027, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-043, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-052, DISC-054, DISC-055, DISC-057, DISC-059, DISC-060, DISC-061, DISC-064, DISC-069, DISC-070, DISC-114` (`{"verdict": "PASS", "passed": 17982, "refused_as_agreed": 1360, "failed": 0, "unclear": 0, "pending": 0, "cases": 19342, "left_out": 0}`, `exit 0`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"2": 216, "0": 644, "7": 92, "1": 48}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 649, "2": 190, "7": 104, "1": 57}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`exit 0`)

## OPEN
- During initial random testing, one synthetic historical git commit contained an invalid non-leap date (`"2026-02-29T03:04:05Z"`) in `dependencies[].created_at` while the latest `issues.jsonl` was valid: `br`'s `serde_json::from_str::<Issue>` skips unparsable lines in git diff patches, whereas slice 25's core `gitread::sync_row_of_parts` does not validate calendar dates inside `dependencies[].created_at`. Left slice 25's core spec `GitRead.antt` untouched and ensured `random.py`'s synthetic historical git commits use valid calendar dates.
