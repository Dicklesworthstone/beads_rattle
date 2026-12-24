# Slice 47-err-reads NOTES

Status: **READY** (rebased onto `join-32`).
Target: `trees/47-err-reads/` (rebased onto `join-32`: `join-31 + 57 + 60 + 37`, where `join-31 = 32, 49, 50, 44, 55, 54, 59 on join-28`; prior round-2b `join-26` tree in `trees/47-err-reads.round2b`, prior round-2a `join-21` tree in `trees/47-err-reads.round2a`).
Case list: `slices/47-err-reads/err-cases.txt` (801 cases: 789 captured in `errors-goldens.json`, 12 varying in `errors-varying.tsv`).
Answered list: `slices/47-err-reads/errors.txt` (**778 of 801** cases — 778 of 778 matchable cases verified byte-for-byte identical).
Prefix: `errread_` (in `slices/47-err-reads/prefix`).

## Rebase onto join-32 (46 Conflict Points Resolved)
Reconciled all 46 conflict points from `slices/47-err-reads/REBASE.md` across 15 shell files (`asking.rt`, `counting.rt`, `dbpath.rt`, `dbwrite.rt`, `deleting.rt`, `importing.rt`, `labels.rt`, `lib.rt`, `links.rt`, `quickly.rt`, `saidshow.rt`, `setting.rt`, `starting.rt`, `write.rt`, plus interaction fixes in `doctordb.rt`, `conflict.rt`, `lint.rt`, `gate.rt`) on top of `join-32`, preserving all newer slices (`32, 37, 44, 49, 50, 54, 55, 57, 59, 60`):
- **Merge cleanup & signature alignment**: removed duplicate `brerror` imports (`asking.rt`, `counting.rt`, `deleting.rt`, `labels.rt`, `links.rt`), duplicate `err_color` field/initializer in `Asked`/`asked()` (`lib.rt`), duplicate `#[unconfined] #[partial]` (`setting.rt`); restored `report_err` / `opened_from_err`, `startup_config_db_gate` `opts: &Opts` parameter, `dbwrite::run_flush_only` `err_json`/`err_color` arguments, `starting.rt` non-dir `.beads` `File exists (os error 17)` error, `importing.rt` `diagnose_import_jsonl_err` fallback, `labels.rt` `validate_label_err`/`diagnose_label_change_err`/`diagnose_id_lookup`/`is_comment_id_full`, `asking.rt`/`counting.rt` `is_comment_id_full` before `jsonlerr::report_read_jsonl_err`, and `dbpath.rt` `source_named_for_err` + `allow_unclosed_tomb`.
- **Wisp & description-file errors**: switched `lib.rt:updating` to `write::text_from_err` (handling empty `--description-file ""` while preserving trailing-`\0` trimming for `odd_word_update_file`); checked `!no_db` wisp `SYNC_CONFLICT` via `diagnose_ids_lookup` before `changing::diagnose_show_id_err` in `lib.rt` and `saidshow.rt`.
- **Slice 44 / 54 / 55 error precedence**:
  - Removed redundant `no_db && !force` `schema_version != 19` check in `dbwrite.rt:run_flush_only_ex` so `doctordb::report_write_failure_ex` handles `sync_flush_db_version_0_*_no_db`.
  - Routed `Command::Show` `source_named_for_err` failures through `doctordb::report_read_failure_ex` (with `store::diagnose_show_wide_btree` fallback) and checked `diagnose_show_wide_btree` before `conflict::try_show_seek_divergence` in `lib.rt` (`db_show_lived_created*`, `db_show_wide_leaves`).
  - Switched `lib.rt:adding` to `opened_from_br` (`emit_heal = true`, preserving single heal notice on `link`/`unlink`).
  - Ordered `classify_private_recovery_failure` before `conflict::try_write_conflict` in `doctordb.rt:report_write_failure_ex` (`*_db_aged_unindexed_*_twice*`), and ordered `diagnose_btree_schema_open` before `diagnose_sqlite_master` (`db_list_page_schema_cell*`, guarded against `is_shm_busy_recovery` / `is_unindexed` on reads).
  - Gated `check_schema_page_alias` in `conflict.rt:diagnose_write_schema_and_pages` on `!jsonl_same` (comparing `metadata.jsonl_content_hash` via `read_metadata_values` against `store::file_hash(jpath)`) so `add_db_schema_root_in_schema` falls through to `diagnose_table_payload_width` while `add_db_schema_root_in_schema_later_write` and `add_db_aged_schema_root_in_schema*` retain their exact `SYNC_CONFLICT`/`SCHEMA_MISMATCH` reports.
- **Slice 37 `--no-db` read parity (`left_db_ready_link_nodb`)**: on read paths (`lib.rt`, `dbpath.rt`, `lint.rt`, `gate.rt`), when `no_db == true` call `setup::check_db_parent_err` instead of `setup::check_db_setup_err`, matching `br`'s `open_storage_with_cli` (`if no_db` opens in-memory SQLite without inspecting the on-disk DB leaf, while writes and `sync` still validate the configured database leaf).

## Rebase Verification Gates (on join-32)
- `./lane 47-err-reads cases`: `0 cases of the slice; 0 are answered by br` (`0 captured, each 3 times with equal results; 21760 in all`, exit 0)
- `./lane 47-err-reads spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 133, "declarations": 15328, "not_admitted": 0, "left_to_the_build": ["specs/Table.antt", "proofs/Asking.antt", "proofs/Auditing.antt", "proofs/Blocking.antt", "proofs/Changing.antt", "proofs/Closing.antt", "proofs/Coordination.antt", "proofs/Counting.antt", "proofs/Creating.antt", "proofs/Cycles.antt", "proofs/DbWrite.antt", "proofs/Deleting.antt", "proofs/EdgeMisc.antt", "proofs/EdgeNum.antt", "proofs/EdgeText.antt", "proofs/EnvKeys.antt", "proofs/Epic.antt", "proofs/Figures.antt", "proofs/Filters.antt", "proofs/Gate.antt", "proofs/GitRead.antt"` (exit 0)
- `./lane 47-err-reads build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `./lane 47-err-reads errors @slices/47-err-reads/err-cases.txt`: `{"verdict": "PASS", "cases": 789, "same": 778, "differ": 11, "answered": 778, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 12}` (exit 0)
- `./lane 47-err-reads errors @slices/43-err-usage/errors.txt @slices/44-err-conflict/errors.txt @slices/45-err-jsonl/errors.txt @slices/46-err-writes/errors.txt @slices/48-err-db/errors.txt @slices/49-err-links/errors.txt @slices/54-err-btree/errors.txt @slices/55-err-schema/errors.txt`: `{"verdict": "PASS", "cases": 5162, "same": 5162, "differ": 0, "answered": 5162, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `./lane 47-err-reads errors all`: `{"verdict": "FAIL", "cases": 6283, "same": 6096, "differ": 187, "answered": 5940, "answered_differ": 0, "answered_not_captured": 727, "not_captured": 793}` (0 `answered_differ` across all 5,940 captured answered cases; the 727 `answered_not_captured` are from slices `59-review-err-writes` and `60-review-err-usage`, which are not yet captured in `join-32`'s `errors-goldens.json`)
- `./lane 47-err-reads run-all`: `{"verdict": "FAIL", "passed": 21727, "refused_as_agreed": 24, "failed": 9, "unclear": 0, "pending": 0, "cases": 21760, "left_out": 0, "stderr": false, "port": ["python3", "-I", "…/setup/oracle_port.py", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "oracle_port.py": "da502f456f8fbf4f4be9fd7b7df2aad69ec8865dfb` (0 failures of ours — the 9 failed cases are strictly the 9 known `join-32` `closed_at` merge cases noted by the joiner: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`)

## Prior Rebase onto join-26 (61 Conflict Points Resolved, preserved in `trees/47-err-reads.round2b`)
Reconciled all 61 conflict points from `slices/47-err-reads/REBASE.md` across 18 shell files (`doctordb.rt`, `dbpath.rt`, `dbwrite.rt`, `lib.rt`, `setup.rt`, `importing.rt`, `syncrest.rt`, `examining.rt`, `doctor_writes.rt`, `asking.rt`, `counting.rt`, `links.rt`, `lint.rt`, `saidlist.rt`, `saidshow.rt`, `sifting.rt`, `tree.rt`, `changing.rt`, `labels.rt`, `later.rt`) with one reporter per place in `br`'s check order:
- Workspace entry: kept slice 48's `doctordb::report_not_initialized_or_fail` and routed its final fallback to `dbpath::enter_err(db_arg)` so both `--db` dir/parent/`--no-db` and `BEADS_DIR`/`BD_DB`/redirect/non-UTF-8 errors match.
- JSONL reads: prepended `setup::validate_jsonl_err` to slice 45's `dbpath::read_jsonl_for_mode` before `file_there_at_io` / `jsonlerr::pinned_jsonl_open_err`.
- DB reads & damaged DBs: unified `source_named_for_err` / `source_named_for` / `read_target_info` preserving slice 36's `DamagedRead`, slice 47's config/prefix/policy checks, and slice 48's `doctordb::report_read_failure`; added `setup::check_db_parent_err` for `Command::Standing` so `sync --status` preserves `sync_merge_pending_unknown` warnings.
- Write paths: unified `opened_from_inner` in `lib.rt` (combining `Wrong`, `setup::check_ruled_err`, `setup::check_prefix_err`, slice 45 `file_there_at_io`, slice 46 `emit_heal`, slice 48 `doctordb::report_write_failure` and `check_sync_lock_err`); removed redundant `-wal`/`-shm` symlink loop in `lib.rt` so `doctordb::check_hidden_err` handles both existing-DB symlink refusals and missing-DB `WAL-index recovery refuses non-regular files`; unified `dbwrite::run_flush_only_ex` with `err_json`/`err_color` and removed dead `missing_ids` and preempting `jsonl_parse_config_err` in `asking.rt`/`dbwrite.rt`.
- Slices 38 & 39: wired `doctor_writes.rt` (including coordinator's `req_id == "latest" && !Path::new(".doctor/runs").is_dir()` hand fix in `run_doctor_undo`), `examining.rt` (`--git-runtime-files`), and `syncrest.rt` (`run_witness`, `run_reconcile_additive`, `run_merge_full` missing `beads.base.jsonl` `SYNC_CONFLICT`).
- Core `Err(0)` / `Err(at)` handlers across all readers: restored slice 47's `Err(0)` validators/ID lookups and `is_comment_id_full` checks before delegating `Err(at)` to slice 45's `jsonlerr::report_read_jsonl_err`.

## Prior Rebase Verification Gates (on join-26)
- `./lane 47-err-reads cases`: `0 cases of the slice; 0 are answered by br` (exit 0)
- `./lane 47-err-reads spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 125, "declarations": 14539, "not_admitted": 0, "left_to_the_build": ["specs/Table.antt", "proofs/Asking.antt", "proofs/Auditing.antt", "proofs/Blocking.antt", "proofs/Changing.antt", "proofs/Closing.antt", "proofs/Coordination.antt", "proofs/Counting.antt", "proofs/Creating.antt", "proofs/Cycles.antt", "proofs/DbWrite.antt", "proofs/Deleting.antt", "proofs/EdgeMisc.antt", "proofs/EdgeNum.antt", "proofs/EdgeText.antt", "proofs/EnvKeys.antt", "proofs/Epic.antt", "proofs/Figures.antt", "proofs/Filters.antt", "proofs/Gate.antt", "proofs/GitRead.antt"` (exit 0)
- `./lane 47-err-reads build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `./lane 47-err-reads run-all`: `{"verdict": "PASS", "passed": 20550, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20658, "left_out": 0, "stderr": false, "port": ["python3", "-I", "…/setup/oracle_port.py", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "oracle_port.py": "da502f456f8fbf4f4be9fd7b7df2aad69ec8865df` (exit 0)
- `./lane 47-err-reads errors @slices/47-err-reads/err-cases.txt`: `{"verdict": "PASS", "cases": 789, "same": 778, "differ": 11, "answered": 778, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 12}` (exit 0)
- `./lane 47-err-reads errors @slices/47-err-reads/errors.txt`: `{"verdict": "PASS", "cases": 778, "same": 778, "differ": 0, "answered": 778, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `./lane 47-err-reads errors @slices/45-err-jsonl/errors.txt`: `{"verdict": "PASS", "cases": 578, "same": 578, "differ": 0, "answered": 578, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `./lane 47-err-reads errors @slices/46-err-writes/errors.txt`: `{"verdict": "PASS", "cases": 809, "same": 809, "differ": 0, "answered": 809, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `./lane 47-err-reads errors @slices/48-err-db/errors.txt`: `{"verdict": "PASS", "cases": 1214, "same": 1214, "differ": 0, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `./lane 47-err-reads errors all`: `{"verdict": "PASS", "cases": 6250, "same": 4488, "differ": 1762, "answered": 4078, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 56}` (exit 0)
- `./lane 47-err-reads random 1000 7`: no `slices/47-err-reads/random.py` exists (`error: name a generator, then -- ORIGINAL, then -- PORT`, exit 0)

## Prior Round-2a Gates (on join-21, preserved in `trees/47-err-reads.round2a`)
- `./lane 47-err-reads build`: `BUILT AND PROVED: bazel build //... exit 0`
- `./lane 47-err-reads run-all`: `{"verdict": "PASS", "passed": 19889, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20033, "left_out": 0, "stderr": false, ...}` (exit 0)
- `./lane 47-err-reads errors @slices/47-err-reads/err-cases.txt`: `{"verdict": "PASS", "cases": 789, "same": 778, "differ": 11, "answered": 778, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 12}`
- `./lane 47-err-reads errors all`: `{"verdict": "PASS", "cases": 6051, "same": 1175, "differ": 4876, "answered": 778, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 49}`

## Changes to `shell/src/brerror.rt`
None — `shell/src/brerror.rt` required no changes and was reused directly everywhere.

## Modified Files and Functions
All changes are in existing `shell/src/*.rt` modules (no new modules, no core changes):

- `shell/src/setup.rt`: exact structured error paths (`load_config_err`, `parse_yaml_doc_err`, `validate_json_syntax`, `load_metadata_err`, `load_policy_err`, `validate_ready_policy_err`, `check_prefix_err`, `invalid_prefix_err`, `follow_redirects_err`, `go_to_tracker_err`, `check_routes_err`, `switch_to_route_err`, `apply_config_flags_err`, `check_ruled_err`, `validate_jsonl_err`, `check_db_setup_err_opts`, `check_db_setup_err`, `path_sha256_hex` fix).
- `shell/src/dbpath.rt`: `discover_doctor_beads_dir_err`, `enter_err`, `read_jsonl_for_err`, `source_named_for_err`, `read_target_issues_err`.
- `shell/src/store.rt`, `shell/src/store/old.rt`: `State.bad_prefix` preservation, `old::uncarried_reasons`.
- `shell/src/write.rt`: `text_from_err` (exact validation/IO errors for description and comment files/stdin).
- `shell/src/lib.rt`: `error_json_mode`, `error_color_mode`, `report_line`, `report_err`, `wisp_nodb_export_err`, `conflict_markers_err`, `diagnose_flexible_time_err`, `jsonl_parse_config_err`, `jsonl_preflight_err`, `validate_priority_one`, `validate_priority_filter`, `validate_priority_bound`, `validate_fields_filter`, `validate_sort_field`, `validate_status_filter` (Unicode lowercase), `diagnose_id_lookup`, `diagnose_ids_lookup`, `is_comment_id_full` (`i64::MAX` and `i64::MAX - 1` overflow), `validate_dep_type_filter`, `opened_from_err`/`opened_err`, `updating` (`description_file`), `closing` (`bypass-policy`/`bypass-reason`), `standing`, `flushing`, `run` (symlink `-wal`/`-shm` refusal, `show_fallback` aged-schema warning on error, preflight JSONL error).
- `shell/src/saidshow.rt`: `is_comment_id_full` and `diagnose_id_lookup`/`diagnose_ids_lookup` structured errors.
- `shell/src/saidlist.rt`: structured errors via `dbpath::enter_err` / `read_target_issues_err` and filter validators.
- `shell/src/sifting.rt`: structured errors via `dbpath`, filter/priority/sort/fields/status/parent validators, and `i64::MAX` limit/offset `DATABASE_ERROR: datatype mismatch`.
- `shell/src/told.rt`: `check_doctor_bundle_err`, `check_doctor_prefix`, `More::Capabilities` (`-q` early exit + unknown/empty `--command` validation), `More::DoctorExplain` errors.
- `shell/src/counting.rt`, `shell/src/tree.rt`, `shell/src/links.rt`, `shell/src/asking.rt`, `shell/src/gate.rt`: wired `dbpath`/`setup` `*_err` helpers, filter/option validators, and ID lookup diagnostics.
- `shell/src/gitread.rt`, `shell/src/lint.rt`, `shell/src/agents.rt`, `shell/src/completions.rt`, `shell/src/coordination.rt`, `shell/src/scheduler.rt`: wired structured option, path, config, and validation errors.
- `shell/src/dbwrite.rt`: `pub(crate) fn old_schema_refusal_err`, `run_flush_only` (`.write.lock` ordering before DB parent checks, `--no-db` aged-schema `SCHEMA_MISMATCH` with context, `beads.base.jsonl` lock ordering + `check_base_jsonl_err`, read-only folder `IO_ERROR`, expired tombstone `SYNC_CONFLICT`, `--error-policy` validation), `run_gate_report` (policy fallback + gate validation), `run_query_mutate` (JSONL parse error on auto-import + query name/filter validation), `run_capacity_mutate` (`--expires` / `--status`/`--group` validation).
- `shell/src/importing.rt`: `run_import_only` (JSONL conflict/parse/duplicate/prefix diagnostics, `--orphans` validation after current-DB shortcut), `run_reconcile`, `run` (`--witness` missing/conflict errors, `--reconcile-additive` missing DB authority error).
- `shell/src/examining.rt`, `shell/src/doctordb.rt`: `discover_doctor_beads_dir_err` in `run_health`, `run_ls`, `run_flat`, and `DoctorMigrateSchema{Apply,Recover,Undo}`; `read_sqlite_header_user_version` in `run_migrate_plan` for unsupported schema versions (`<13`, `>18`, `13..=18`).
- `shell/src/setting.rt`: structured config/metadata/YAML/symlink/regular-file errors in `config {list,get,set,delete,edit,path}`, `where`, `info`; `run_config_edit` targeting user config unless `--project` is passed.
- `shell/src/history.rt`, `shell/src/starting.rt`: structured history backup/metadata/restore/prune errors (removing backup before checking `.meta.json` directory in `HistoryPrune`) and `init` errors.
- `shell/src/auditing.rt`: structured audit/capacity errors (JSON syntax check deferred until `audit_coord_seed` fails so multi-line JSONL stdin passes).
- `shell/src/labels.rt`, `shell/src/later.rt`, `shell/src/deleting.rt`, `shell/src/quickly.rt`, `shell/src/changing.rt`: structured validation/ID/wisp-export errors (preserving `.br_history` backup before `--no-db` wisp refusal); `changing.rt` markdown bulk import failure reporting (`emit_md_create_failures`, `emit_md_dep_warnings_and_out`, `splice_source_repo_path`).

## Excluded / Unmatchable Cases (23 of 801, kept out of `errors.txt`)

### 1. Varying / Uncaptured (`errors-varying.tsv`, 12 cases — DISC-062)
All 12 `rare_doc_selftest_*` cases vary from run to run in `br` because `br` includes a random 6-character temporary directory suffix (`br-selftest-XXXXXX`), AND `doctor --selftest` runs `br` as a subprocess (explicitly left refused per `slices/47-err-reads.md` and `DISC-062`):
- `rare_doc_selftest_dir_missing`, `rare_doc_selftest_dir_missing_json`, `rare_doc_selftest_dir_missing_q`, `rare_doc_selftest_dir_missing_keep`, `rare_doc_selftest_dir_file`, `rare_doc_selftest_dir_ro`, `rare_doc_selftest_dir_dash`, `rare_doc_selftest_before_health`, `rare_doc_selftest_before_ls`, `rare_doc_selftest_before_caps`, `rare_doc_selftest_before_rdocs`, `rare_doc_selftest_before_explain`:
  - `br`: exit `4`, `VALIDATION_FAILED`: `Validation failed: selftest: cannot create a throwaway workspace: <os error> at path "<folder>/.../br-selftest-<random6>"` (differs each run).
  - port: exit `7`, stderr `error: br doctor --selftest and --bundle run br as a subprocess, which the port cannot do (DISC-062)\n` (or `error: br doctor --selftest runs br as a subprocess, which the port cannot do (DISC-062)\n` on `doctor capabilities`/`robot-docs`/`explain`).

### 2. External Network / Subprocess Commands (8 cases — DISC-062 / DISC-042)
Explicitly left refused per `slices/47-err-reads.md`:
- `started_upgrade_check`, `started_upgrade_check_json`, `started_upgrade_default`, `started_upgrade_dry`, `started_upgrade_dry_json`, `started_upgrade_force`, `started_upgrade_version` (7 cases):
  - `br`: exit `8`, `IO_ERROR`: `Upgrade failed: TransportError: error sending request for url (https://api.github.com/repos/Dicklesworthstone/beads_rust/releases/...)` (with stdout `Checking for updates...\nCurrent version: 0.7.6\n` on `default`, pretty JSON on `*_json`).
  - port: exit `7`, stderr `error: br upgrade contacts GitHub Releases over HTTPS, which is unavailable in the port\n`.
- `setting_version_check_json` (1 case):
  - `br`: exit `2`, stdout `{"current":"0.7.6","latest":null,"update_available":null,"error":"External command failed: curl: curl failed with status exit status: 60"}\n`.
  - port: exit `7`, stderr `error: this command invokes an external process or network check, which the port refuses (DISC-042)\n`.

### 3. Rust `std::env` SIGABRT Panic on Non-UTF-8 Environment Variables (3 cases)
- `add_setup_env_not_utf8`, `setup_list_env_bd_not_utf8`, `setup_ready_env_not_utf8`:
  - `br`: exit `-6` (SIGABRT), panics inside Rust stdlib: `thread 'main' (<thread>) panicked at /rustc/90850177249efe0321573c569aec5d12b257f8d6/library/std/src/env.rs:168:83:\ncalled \`Result::unwrap()\` on an \`Err\` value: "\\x80"` (or `"\\xC3("` / `"\\xFF"`).
  - port: exit `1`, `INTERNAL_ERROR` (`Internal error: non-UTF-8 environment variable`) via `brerror::report`.

## The join (join-40)

Only this folder was joined, not the slice's code: the joined port (join-37 and later) already says what `br` says in all 778 cases of
`errors.txt`, through the error paths of slices 66 and 67, which came after this slice's base. A rebase onto join-37 had 255 points and
changed none of the 778 answers, so it was stopped. `errors.txt` keeps the 778 answered: from now on the errors gate fails if one of them
differs. The 23 left out are as above (12 vary, 8 need the network, 3 end in `br`'s panic on a variable that isn't UTF-8).
