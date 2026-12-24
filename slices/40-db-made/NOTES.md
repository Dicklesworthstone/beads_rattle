# Notes on slice 40-db-made (round 2, rebased onto join-40)

- **Tree**: `trees/40-db-made/` (rebased onto `join-40`: `join-37` + slices `52`, `62`, `65`, `61`, `68`, `69`)
- **Prefix**: `dbmade_` (`slices/40-db-made/prefix`)
- **Modules**: `shell/src/dbmade.rt` (isolated fresh-DB creation and direct DB-backed JSON read helpers); `VectorsDbMade` (`slices/40-db-made/vectors.py`, exported in `beads_rattle/proofs/Lib.antt`)
- **Clauses**: `S60.1`–`S60.5` in `slices/40-db-made/SPEC.md`
- **Answered cases**: `slices/40-db-made/answered.txt` is empty (the 6 `DISC-025` cases previously answered here are now answered by slice `22-setup` in `slices/22-setup/answered.txt`; 0 overlaps across slices).
- **Planting**: not planted (owner order: PLANT IS OFF).
- **Slice 41 isolation**: All fresh-DB creation hooks check `opened.locks.state.is_none() && opened.plan.is_none()` and live in `shell/src/dbmade.rt`, leaving writes beside an already-existing database untouched.

## Rebase onto `join-40` (all 8 points in `REBASE.md` + 3 merge/base fixes resolved)

- `shell/src/epic.rt` (point 1): in `if deferred_db`, branched on `locks.state.is_none()` to call `dbmade::persist_epic_close_db(..., target_jsonl, false)` for fresh DBs while keeping `join-40`'s `sqlwrite::apply_deferred_mutation_ex(..., &disk, was_imported, ...)` for existing DBs; moved the flushed `persist_epic_close_db(..., true)` call out of `if deferred_db` (where `new_file` was out of scope) into `else if !it.no_db && locks.state.is_none() && plan.is_none()`.
- `shell/src/lib.rt` (points 2–6 + partial-close branch fix):
  - `finished_db` (points 2–3): preserved `join-40`'s `opened.plan.is_some()` path intact (including slice 52's `plan_null_orig`, slice 68's `live_reopen_sync`, and slice 69's `created_dep_order` / `apply_flushed_source_paths_ordered` and `commit_deferred_db`). In `else if let Some(file) = file`, kept `dbmade::hard_delete_blocked_by_ephemeral` for fresh DBs, kept `join-40`'s auto-flush failure fallback (`!write_ok` commits via `dbmade::persist_new_db(..., false)` on fresh DBs or `commit_deferred_db` on existing DBs, then emits the auto-flush warning), and on clean flush called `dbmade::persist_new_db(..., true)` on fresh DBs while keeping `join-40`'s `live_reopen_sync` / `created_dep_order` / `apply_flushed_source_paths_ordered` on existing DBs.
  - `closing`: moved `else if !it.no_db && opened.locks.state.is_none() && opened.plan.is_none()` ahead of `join-40`'s `else if !it.no_db && !done.last_id.is_empty()` / `else if !it.no_db` so partial close (`CLOSE_INCOMPLETE`, exit 3) on a fresh DB reaches `dbmade::persist_new_db` rather than being shadowed.
  - `creating` (points 4–6): kept `join-40`'s `is_wisp_id && !it.is_ephemeral && !it.no_flush` lock check and non-mutating `json_line` construction; routed fresh DBs (`opened.locks.state.is_none() && opened.plan.is_none()`) through `finished_db(..., Some(&dbmade::Extra::EphemeralCreate(...)))` and kept `join-40`'s `apply_deferred_mutation_with_paths_ordered` / `apply_flushed_source_paths_ordered` path for existing DBs.
- `shell/src/setup.rt` (points 7–8): kept `join-40`'s inline block-mapping branch in `parse_yaml_seq` (which already uses `parse_yaml_map_value` / `parse_yaml_map_rest`) and removed the now-unused `parse_yaml_seq_inline_map` helper.
- `shell/src/setting.rt`: moved auto-merged `bootstrap_db_target = Some(...)` inside `InspectOutcome::Missing => { if !no_db { ... } }`.
- `shell/src/dbwrite.rt`: removed auto-merged `dbmade::import_nodb_rename_db` snippet misplaced into `detect_prefix_from_issues` (`importing.rt` now routes `--no-db --rebuild --rename-prefix` directly through `run_import_db_write`).
- `shell/src/importing.rt`: updated the 3 `setup::apply_config_flags(...).is_err()` returns (`run_import`, `run_reconcile`, `run_flush`) to call `doctordb::report_sync_setup_err(SET_UP_OTHERWISE, flags.no_db, ".beads/issues.jsonl", err_json)` instead of raw `fail(SET_UP_OTHERWISE, 7)`, fixing `fetched_imp_cfg_bad` (`errors all` `answered_differ: 0`).

## Final Verified Gate Results on `join-40`

- `cases`: `53 cases of the slice; 45 are answered by br`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 144, "declarations": 16125, "not_admitted": 0, ...}` (`0 equations in VectorsDbMade`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `53 of 53 cases match the original (stderr not compared). 23491 others weren't asked` (`"passed": 53, "failed": 0, "refused_as_agreed": 0`)
- `errors all`: `{"verdict": "PASS", "cases": 7033, "same": 7003, "differ": 30, "answered": 6974, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 285}`
- `dbafter dbmade_`: `{"cases": 48, "equal": 42, "differ": 6, "by_place": [["status 7 and 4", 3], ["the answer", 2], ["status 7 and 3", 1]]}`
  - All 42 succeeding writes are 100% equal. The 6 diffs (`dbmade_update_future_created`, `dbmade_update_bulk_label_limit`, `dbmade_update_tomb_parent_title`, `dbmade_update_out_of_range_due`, `dbmade_update_missing_id`, `dbmade_defer_out_of_range`) are `dbafter`'s known flaw comparing oracle-normalized `br` errors (exit 7, empty stdout) against raw port errors.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 190, "0": 799, "3": 11}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 794, "7": 194, "3": 12}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `run-all`: `23527 of 23544 cases match the original (stderr not compared), and 11 are refused as agreed in DISC-022, DISC-025, DISC-041` (`"passed": 23527, "refused_as_agreed": 11, "failed": 6`)
  - All 6 failures are exclusively the 6 known stray-user-config failures in the shared oracle home (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`); 0 failures from slice 40.

## OPEN

- None (all slice 40 gates passed on `join-40`).
