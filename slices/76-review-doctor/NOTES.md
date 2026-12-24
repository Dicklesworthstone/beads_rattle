# Notes on slice 76-review-doctor (`revdoc_`, round 2 review)

- Round 2 review slice: `doctor` on healthy trackers (and with git, stale files, leftover locks, `--fix` / `--dry-run` / `--repair-indexes`), `init`, `vcs-status`, `upgrade`.
- Not planted (round 2 rules).
- `run-all` is ON.
- Prefix: `revdoc_` (`slices/76-review-doctor/prefix`).
- Clauses: `S96.1`..`S96.9` in `slices/76-review-doctor/SPEC.md` (documenting updates to `S33.1`–`S33.3`, `S35`, `S43.2`, `S58.1`, `S28.8`, `S44.4`).
- Discrepancies: no new `DISC-176` needed; 2 cases (`revdoc_fix_bad_cfg_json`, `revdoc_fix_bad_meta_json`) stay refused under existing `DISC-069`; post-session `doctor --fix` / `--fix --dry-run` PID run-ids documented under `DISC-138`; offline `upgrade` documented under `DISC-062`.

## Differences Found (Baseline vs `br` 0.7.6)

Across the 270 `revdoc_*` cases (265 initial baseline + 5 follow-up edge cases), the port originally differed from `br` 0.7.6 on **75 cases** (**42 `run` failures** + **33 additional `init` `dbafter` failures**), arising from **14 root causes** across older clauses:

1. **`S33.1`–`S33.3` missing DB creation/update in `br init` (33 `dbafter` diffs + 4 `run` diffs)**:
   - `shell/src/starting.rt` wrote `metadata.json`, `config.yaml`, `.gitignore`, and `issues.jsonl`, but never created or updated `.beads/beads.db`, causing `dbafter` `config list` to read `"br"` instead of the initialized prefix on every fresh/reinitialized workspace.
   - Missing `normalize_prefix` for `config.issue_prefix` stored in `beads.db` (trim, ASCII lowercase, `[a-z0-9_\-.:#]`, max 64 chars, strip trailing separators, fallback `"br"`), distinct from raw lowercased stdout/`config.yaml` prefix.
   - Missing `quarantine_orphaned_sidecars` before fresh DB creation when stale WAL/SHM/fsqlite sidecars exist without `beads.db`.
   - Missing startup DB gate on `init --force`: failed to refuse corrupt, non-v19 (v12, v20), or pending-sync-merge (`merging`) databases with exit 7 before overwriting `metadata.json`.
2. **`S35` relative `BEADS_DIR` not canonicalized in `doctor` (1 `run` + `dbafter` diff)**:
   - `examining::discover_beads_dir` returned relative `BEADS_DIR` verbatim (`alt/.beads/beads.db`) instead of canonicalizing it (`<folder>/alt/.beads/beads.db`).
3. **`S35` / `S58.1` startup `.write.lock` & `.write-waiters.lock` handling in `doctor`, `--fix`, `--repair-indexes` (10 `run` diffs)**:
   - Port silently swallowed `.write.lock` open errors and still created `.br-db-write-<hash>.lock`.
   - Fixed to acquire `.write.lock` first, validate `.write-waiters.lock/` entries (`<20-digits>-<16-alnum>.waiter`), emit exact pretty-printed `doctor.startup` / `br.doctor.triage.v1` JSON or stderr text with exit 1 on owner-unwritable regular `.write.lock` (read-only flat `doctor`), exit 7 on symlink/dir `.write.lock` or bad waiter entry (read-only flat `doctor`), and exit 5 (`concurrency_lost`) with 6-field pretty JSON or stderr text on `--fix`/`--repair` and `--repair-indexes`, without creating `.br-db-write-*.lock`.
4. **`S58` `doctor --repair-indexes` gates, exit codes, and output suppression (7 `run` diffs)**:
   - `dbwrite::run_doctor_repair_indexes` exited 7 instead of 66 (`DoctorReport` `beads_dir` error) when no workspace existed, lacked WP1 `refuse_gates` (`schema_version_downgrade` / `recovery_fingerprint_integrity` on live + `--dry-run`, `sync.merge_pending` on live only — allowing `--dry-run` on `merging`), lacked startup `.write.lock` exit 5, and printed informational text even under `--json`, `-q`, or `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT`.
5. **`S35` root `.gitignore` unreadable / non-UTF-8 / symlink / non-file silently skipped (2 `run` diffs)**:
   - `examining::check_root_gitignore` returned silently on `mode 000`, non-UTF-8, symlink, or directory instead of emitting `gitignore.beads_inner` `Warn` with `Could not inspect root .gitignore: ...`.
6. **`S43.2` `doctor --git-runtime-files` partial Git index parser (3 `run` diffs)**:
   - `doctordb::check_git_tracked_runtime_files` used an incomplete v2/v3-only `parse_git_index` and ignored `bare = true`, SHA-256 repos, and index v4. Replaced with `crate::gitread::collect_vcs_runtime`.
7. **`S35` `.br_history` non-dir/symlink refusal & snapshot filename filtering (3 `run` diffs)**:
   - `examining::check_br_history_size` returned `Err(())` (`DISC-069`) on regular-file or symlink `.br_history` instead of `br_history.size` `Warn`, and counted every `*.jsonl` file instead of valid `br` history backup filenames (`beads_rattle::history::parse_backup_name`).
8. **`S35` drifted `metadata.json` `jsonl_export` pointing to missing file (1 `run` diff)**:
   - `examining::check_sync_jsonl_path` and `check_jsonl_parse` returned `Err(())` (`DISC-069`) when the configured JSONL file did not exist instead of validating the parent dir + `.jsonl` extension (`sync_jsonl_path` `Ok`), emitting `jsonl.parse` `Error` (`Failed to read JSONL: I/O error: No such file or directory (os error 2)`), and returning `Unreadable` (`3`) so `counts.db_vs_jsonl` warns cleanly.
9. **`S28.8` / `S44.4` `vcs-status` workspace discovery and `--runtime-files` configured DB resolution (6 `run` diffs)**:
   - `lint.rt` refused `BEADS_DIR`, `BEADS_JSONL`, `_beads`, symlinked `.beads`, and `.beads/redirect` with `SET_UP_OTHERWISE`, and `--runtime-files` ignored `--db` and `config.yaml` `db:` overrides. Fixed discovery (including `.beads/redirect` resolved relative to `.beads/`) and `--runtime-files` DB resolution (`--db` > `config.yaml` startup key `db` relative to `.beads/` > `metadata.json` `database` > `beads.db`, returning `configured_database_scope_unavailable` when parent directory does not exist).
10. **`DISC-069` malformed YAML/JSON under `doctor --fix` (2 `run` diffs, agreed refusal)**:
    - `revdoc_fix_bad_cfg_json` and `revdoc_fix_bad_meta_json` remain refused under existing `DISC-069` in `slices/76-review-doctor/differences.tsv` because `br` embeds exact `serde_yml`/`serde_json` parser `Display` strings.
11. **Non-deterministic cases audited (verified live against `br` 0.7.6)**:
    - `doctor --fix` / `doctor --fix --dry-run` on healthy writable workspaces: creates `.doctor/runs/<ts>__<6hex>/` hashing `std::process::id()` (`DISC-138`); all deterministic pre-session gates are tested and passing.
    - `vcs-status --timeout-ms 25` on a real git repo: `br` spawns `git` subprocesses exceeding 25ms (`probe_timed_out`), while pure-Rattle `gitread` finishes in <1ms; tested `--timeout-ms 25` on non-git and `--timeout-ms 1000` on git.
    - `upgrade`: every valid flag combination (`--check`, `--dry-run`, `--force`, `--version`) calls GitHub Releases over HTTPS with no offline path (`DISC-062`); offline `br` exits 7 (matched), invalid flags/args exit 2 (matched).

## Changed Files and Functions

- `shell/src/sqlwrite.rt`: added `db_save_path` (atomic schema-19 DB save to an arbitrary `Path`), refactored `db_save` to call `db_save_path`.
- `shell/src/starting.rt`: added `is_prefix_sep_byte`, `normalize_db_prefix`, `quarantine_orphaned_sidecars`, `check_existing_init_db`, `write_init_db`; updated `run` (`More::Init`) to gate existing DBs on `--force` and create/update `.beads/beads.db`.
- `shell/src/examining.rt`: canonicalized `BEADS_DIR` in `discover_beads_dir`; updated `check_br_history_size`, `check_root_gitignore`, `check_sync_jsonl_path`, `check_jsonl_parse`; added `StartupLockErr`, `startup_lock_err_detail`, `is_valid_waiter_name`, `check_workspace_waiters`, `acquire_doctor_startup_locks`, `emit_concurrency_lost_startup`, `emit_read_only_write_lock_startup`, `prepare_for_doctor_mutation`; updated `prepare_flat`, `collect_for_explain`, and `run_flat`.
- `shell/src/doctordb.rt`: replaced `find_git_root_and_dir` + partial `parse_git_index` with `crate::gitread::collect_vcs_runtime` inside `check_git_tracked_runtime_files`.
- `shell/src/doctor_writes.rt`: extracted `check_refuse_gates` for reuse by `--repair` and `--repair-indexes`; updated `run_doctor_repair` to use `examining::prepare_for_doctor_mutation` and `check_refuse_gates`.
- `shell/src/dbwrite.rt`: updated `run_doctor_repair_indexes` to use `examining::prepare_for_doctor_mutation`, `doctor_writes::check_refuse_gates`, `sqlwrite::db_save_path`, and quiet/JSON/TOON output suppression.
- `shell/src/lint.rt`: added `follow_vcs_redirect`, `discover_vcs_beads_dir`, `vcs_metadata_field`, `vcs_config_db_override`, `vcs_runtime_db_rel`; updated `More::VcsStatus` in `run` (including `--db` sibling-JSONL resolution via `dbpath::resolve_doctor_db` so external `--db` targets like `dbpath_cmd_vcs_status_ext` are rejected without `--allow-external-jsonl`).
- `slices/76-review-doctor/random.py`: uses plain text `doctor health` (omitting `doctor health --json` which includes wall-clock `elapsed_ms`).
- `beads_rattle/proofs/Lib.antt`: exported `pub mod VectorsRevDoc`.
- `slices/76-review-doctor/{prefix,cases.py,vectors.py,SPEC.md,DISCREPANCIES.md,differences.tsv,answered.txt,random.py,try.py,NOTES.md}`.

## Final Gate Results
- `cases`: `270 cases of the slice; 223 are answered by br` (`6 captured, each 3 times with equal results; 22030 in all`, exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 1, "declarations": 1, "not_admitted": 0, "left_to_the_build": [], "only_equations": 1, "stand_in_types": true, "seconds": 0.73, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `268 of 270 cases match the original (stderr not compared), and 2 are refused as agreed in DISC-069. 21760 others weren't asked` (`"passed": 268, "refused_as_agreed": 2, "failed": 0`, exit 0)
- `dbafter revdoc_`: `{"cases": 218, "equal": 218, "differ": 0, "by_place": []}` (exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"1": 101, "0": 562, "4": 54, "7": 186, "66": 24, "5": 36, "2": 37}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 556, "1": 80, "7": 204, "5": 44, "2": 35, "4": 60, "66": 21}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}` (exit 0)
- `run-all`: `21998 of 22030 cases match the original (stderr not compared), and 26 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041, DISC-069` (`"passed": 21998, "refused_as_agreed": 26, "failed": 6`). All 6 failures (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`) are identical build-host environment diffs (`wanted '/beads/config.yaml (not found)'`, `got '/beads/config.yaml (exists)'`) caused by an existing `<ORACLE_WS>/home/.config/beads/config.yaml` on the shared build host — verified via `./lane 76-review-doctor ask` that live `br 0.7.6` itself currently outputs `User config: <home>/.config/beads/config.yaml (exists)` on `["config", "path"]`. Zero failures in any file touched by this slice.

## OPEN
- None.
