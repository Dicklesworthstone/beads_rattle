# Notes on slice 24, `doctor-db` (round 2)

## Scope (round 2)
Extend slice 15 (`examining`) and slice 14 (`told` — `doctor explain` in workspace) to answer the `DISC-065` (workspace explain, 2 cases) and `DISC-069` (7 of 8 cases) refusals in the joined tree using read-only SQLite + WAL inspection under `store/doctor.rt` and pure `.git/index` inspection:
- `S43.1`: `br doctor --robot-triage` (`br.doctor.triage.v1` envelope; missing `.beads/` prints JSON exit 66; ignores `--quick`; exits 0 even with `-q`).
- `S43.2`: `br doctor --git-runtime-files` (pure read-only `.git/index` DIRC v2/v3 parser + proved `doctordb::is_runtime_git_path` classifier; strips `.beads/` prefix to report `beads_dir`-relative paths in `tracked_files`; refuses ancestor-crossing tracked non-directories as `inspected: false`; appends `git.tracked_runtime_files`).
- `S43.3`: `br doctor explain <FINDING>` inside a live `.beads/` workspace (collects flat doctor report without acquiring `.write.lock` and without `--git-runtime-files`, matches first check by `name` or `finding_id`, renders text or pretty JSON via proved `doctordb::doctor_explain_observed`).
- `S43.4`: DB-backed `br doctor` / `br doctor --quick` on existing `beads.db` (`db.namespace_identity`, `permissions.db_sidecars`, `sync.merge_pending`, `db_bloat`, `db.sidecars`, `db.read_only_open_observational`, `schema.tables`, `schema.columns`, `db.recoverable_anomalies`, `db.null_defaults`, `sqlite.integrity_check`, `db.export_hash_cache`, `base_jsonl.missing_post_flush`, `dirty_bitmap`, `comments.orphans`, `labels.orphans`, `dependencies.orphans`, `audit.suspect_close_reasons`, `policy.workflow_statuses`, `counts.db_vs_jsonl`, `sync.metadata`, `db.write_probe`, `sqlite3.integrity_check`, plus DB check anomalies in `workspace_health` / `reliability_audit`).
- `S43.5`: `br doctor migrate-schema plan [--json]` (`br.doctor.schema_migration.plan.v1` with raw family witness, logical witness via proved `doctordb::ddl_token_fingerprint`, and proved `doctordb::plan_report`).

## Changed files and functions
- New files:
  - `beads_rattle/specs/DoctorDb.antt`: AnTT spec for `triage_report`, `is_runtime_git_path`, `doctor_explain_observed`, `is_historical_cycle_label`, `suspect_close_pattern`, `ddl_token_fingerprint`, `plan_report` and helpers.
  - `beads_rattle/src/doctordb.rt`: `#![total]` proved implementation of `DoctorDb.antt` (`RawComp`, `TableWitness`, `PlanInput`, `ExplainObs`, `triage_report`, `is_runtime_git_path`, `doctor_explain_observed`, `is_historical_cycle_label`, `suspect_close_pattern`, `ddl_token_fingerprint`, `plan_report`).
  - `shell/src/store/doctor.rt`: read-only SQLite + WAL full-value (`RawVal::Int(u64)` bit-pattern) page/B-tree/overflow/freelist/index reader (`read_doctor_db`, `table_has_column`, `find_table`, `latest_metadata`, `all_metadata_rows_for_key`, `canonical_table_info`, `compute_logical_witness`, `compute_direct_blocked_map`, `load_cached_blocked_map`, `check_projection_parity`).
  - `shell/src/doctordb.rt`: shell orchestration for `check_namespace_identity`, `check_db_sidecar_modes`, `check_sync_merge_pending_db`, `check_db_bloat`, `check_database_sidecars_full`, `inspect_existing_db`, `append_all_check_anomalies`, `check_git_tracked_runtime_files`, `run_migrate_plan`, `run_explain_in_workspace`.
  - `slices/24-doctor-db/{prefix, cases.py, answered.txt, differences.tsv, SPEC.md, DISCREPANCIES.md, vectors.py, random.py, NOTES.md}`.
- Minimal in-place edits to existing files:
  - `alone/types.antt`: added stand-in records `doctordb-RawComp`, `doctordb-TableWitness`, `doctordb-PlanInput`, `doctordb-ExplainObs`.
  - `beads_rattle/specs/Lib.antt`: added `pub mod DoctorDb`.
  - `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsDoctorDb`.
  - `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.DoctorDb as doctordb` and 12 loop invariants for `beads_rattle/src/doctordb.rt`.
  - `beads_rattle/src/lib.rt`: added `pub mod doctordb;`.
  - `beads_rattle/src/told.rt`: widened visibility (`fn` -> `pub(crate) fn`) on 13 existing helpers reused by `doctordb.rt` (`push_pretty_str_array`, `find_detector`, `matching_fixers`, `push_explain_fixers_json`, `explain_next_cmds`, `push_opt_quoted`, `push_opt_bool`, `det_subsys`, `det_sev`, `det_fast`, `push_explain_det_text`, `push_explain_fixers_text`, `push_explain_next_text`).
  - `shell/src/lib.rt`: added `pub mod doctordb;`.
  - `shell/src/store.rt`: added `pub mod doctor;`.
  - `shell/src/told.rt`: in `run` (`More::DoctorExplain`), dispatched workspace invocations to `crate::doctordb::run_explain_in_workspace` instead of refusing with `DISC-065`.
  - `shell/src/examining.rt`: updated `DoctorFlags` / `parse_doctor_flags` (`--git-runtime-files`, `--robot-triage`), `check_jsonl_parse` (return `(u8, usize)` count state), `PreparedFlat` / `prepare_flat` (remove DB refusal, optional `acquire_locks`, load `db_snap`), `check_early_group` (use `doctordb::check_namespace_identity` and `doctordb::check_db_sidecar_modes`), `check_late_group` (use `doctordb::check_sync_merge_pending_db`, `check_db_bloat`, `check_database_sidecars_full`, `inspect_existing_db`), `run_flat` (wire `--git-runtime-files`, `--robot-triage`, and `doctordb::append_all_check_anomalies`), `run` (wire `More::DoctorMigrateSchemaPlan` and `--git-runtime-files` subcommand rejection), and added `has_workspace`, `prepare_for_migrate_plan`, `collect_for_explain`.

## Key behavioral details verified against `br 0.7.6`
- `db.write_probe`: when an issue exists, `br` constructs `CheckResult` directly (`checks.push(build_issue_write_probe_check(...))`) bypassing `push_check`, so `details` is omitted (no `finding_id`); when no issues exist, `br` uses `push_check` so `details` has `{"finding_id":"fm-state_files-sqlite-page-malformed"}`.
- `git.tracked_runtime_files`: `br` strips `<beads_dir_rel>/` (`metadata_prefix`) from each `.git/index` path before classifying and reporting in `tracked_files`, and reports `inspected: false` if any tracked path equals or is an ancestor of `.beads` or the configured DB path.
- `sync.metadata` on non-19 schemas: `br` calls `SqliteStorage::open(snapshot_db_path)`, which rejects `effective_user_version > 19` (falling back to `dirty_count > 0`) and succeeds for `effective_user_version <= 19`. When `effective_user_version < 14` (`version_0`, `version_12`) and `issues` is non-empty, `run_migrations` runs the v7/v14 `rebuild_content_hashes_for_current_format` on the snapshot, marking every issue dirty in `dirty_issues` on the snapshot (setting `db_newer: true` while `details.dirty_issues` retains the pre-migration count).
- `migrate-schema plan`: canonical v19 table column counts verified across all 18 tables (`capacity_occupancy` = 6 columns, `gate_results` = 7 columns, etc.); non-19 schemas (`version_18`, `version_12`, `version_0`, `version_20`), missing DB, and missing workspace exit 7 with empty stdout (matching `br` on all 6 cases).

## Answered discrepancies
- `DISC-065` (workspace `br doctor explain` part): **answered in full in implementation and verified byte-for-byte** (`told_dexp_ws_text`, `told_dexp_ws_json`, plus all 16 `doctordb_explain_*` goldens match `br` byte-for-byte). See `OPEN` below regarding why `told_dexp_ws_text` and `told_dexp_ws_json` cannot be listed in `slices/24-doctor-db/answered.txt` until a 1-line fix is applied to `slices/14-docs/vectors.py`. Other non-workspace-explain parts of `DISC-065` in slice 14 (`doctor --selftest` and `doctor --bundle` before a subcommand) remain refused as documented in slice 14 (0 calls in 30 days).
- `DISC-069`: **answered in part** — 7 of 8 previously refused cases are registered in `slices/24-doctor-db/answered.txt` and verified byte-for-byte against `br`:
  - `examined_refuse_db_full_text`
  - `examined_refuse_db_full_json`
  - `examined_refuse_db_quick_json`
  - `examined_refuse_migrate_plan_text`
  - `examined_refuse_migrate_plan_json`
  - `examined_refuse_git_runtime_files`
  - `examined_refuse_robot_triage`
  - What remains under `DISC-069`:
    1. `examined_refuse_tty` (`@tty` rich box panel without `--no-color`, excluded port-wide).
    2. Malformed YAML/JSON parser Display error strings (`config.yaml`, `metadata.json`, `routes.jsonl`, arbitrary JSONL syntax errors), structurally corrupt SQLite pages / failing `PRAGMA integrity_check` or index diagnostics, arbitrary non-`{}` `sync_merge_pending_v2` JSON receipts, `.git/index` DIRC v4 or corrupt index files, unindexed/poisoned/stale WAL indexes, and `migrate-schema plan` on migratable v13–v18 databases requiring a `plan_token` forecast (not counted: count doctor calls with parse errors, corrupt DB pages, or git worktree/v4 indexes).

## OPEN
- **Other-slice vector generator bug (`slices/14-docs/vectors.py` lines 494–508) blocks listing `told_dexp_ws_text` and `told_dexp_ws_json` in `slices/24-doctor-db/answered.txt`**:
  - Both `told_dexp_ws_text` and `told_dexp_ws_json` are fully answered by the port and verified byte-for-byte identical to `br` via `./lane 24-doctor-db diff told_dexp_ws_text` (`golden: exit 0   port: exit 0, says '' / the same output`) and `./lane 24-doctor-db diff told_dexp_ws_json` (`golden: exit 0   port: exit 0, says '' / the same output`).
  - However, when `told_dexp_ws_text` and `told_dexp_ws_json` are added to `slices/24-doctor-db/answered.txt`, `bazel build //...` fails at `beads_rattle/proofs/VectorsTold.antt:965` (`told_dexp_ws_text = refl`) and `beads_rattle/proofs/VectorsTold.antt:968` (`told_dexp_ws_json = refl`) because `slices/14-docs/vectors.py` lines 494–508 maps every non-refused `told_dexp_*` case to `doctor_explain_no_ws` (`observed_status: "no_workspace"`), which is mathematically unequal to the workspace goldens (`observed_status: "ok"`).
  - Per `BRIEF.md` ("Never change another slice's folder `slices/NN-.../`. If you think the oracle or a shared file is wrong, write it in NOTES.md with the run that shows it, and go on with something else"), `slices/14-docs/vectors.py` was left untouched and those two names were omitted from `slices/24-doctor-db/answered.txt`.
  - **1-line coordinator fix during join**: in `slices/14-docs/vectors.py` (around line 495), skip the two workspace cases (`if name in ("told_dexp_git_rf", "told_dexp_bad_env", "told_dexp_ws_text", "told_dexp_ws_json"): return None`) and append `told_dexp_ws_text` and `told_dexp_ws_json` to `slices/24-doctor-db/answered.txt`.

## Gate results
- `cases`: `75 cases of the slice; 66 are answered by br`
- `clauses`: `17820 cases, 17820 named by a clause`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 15, "declarations": 767, "not_admitted": 0, "left_to_the_build": [], "only_equations": 22, "stand_in_types": true, "seconds": 2.01, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `75 of 75 cases match the original (stderr not compared). 17745 others weren't asked` / `{"verdict": "PART", "passed": 75, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 75, "left_out": 17745, "stderr": false, "port": ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "legacy/oracle.py": "4504d307465387c7f3fbe7879ed3a65fd53bc05c5653f32cba709eb0c27770bc", "bazel`
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 504, "1": 444, "7": 36, "66": 16}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"1": 456, "0": 494, "7": 33, "66": 17}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}`
