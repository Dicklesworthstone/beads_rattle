# Notes on slice 67-err-issues: remaining `br` errors on issue commands

- **Tree**: `trees/67-err-issues/` (copy of `join-31`)
- **List**: `slices/67-err-issues/err-cases.txt` — **572 cases**
- **Answered**: `slices/67-err-issues/errors.txt` — **531 of 572** (`same: 531, differ: 3, answered: 531, answered_differ: 0, answered_not_captured: 0, not_captured: 38`; 100% of all non-varying, non-`SIGABRT` cases)
- **Prefix**: `erriss_` (in `slices/67-err-issues/prefix`; no new cases added)
- **Modules**: no new modules; changes are in existing command/helper modules under `shell/src/`. `shell/src/brerror.rt` used unmodified.
- **Not planted** (round 2 error slice rules: `slices/errors-common.md` + `slices/67-err-issues.md`).

## Changed Files

- `shell/src/asking.rt`: exported `pub(crate)` validators (`validate_status_filter_err`, `validate_fields_err`, `validate_sort_err`, `validate_priority_bounds_err`, `validate_ready_status_group_err`, `validate_policy_status_err`).
- `shell/src/changing.rt`: empty-ID validation in `diagnose_show_id_err`; `diagnose_id_err_with_prefix`; full `create --file` structured error diagnosis (`read_markdown_err`, `handle_import_failed_edges` split into `import_created_order`/`import_collect_resolved_deps`/`import_warn_cycles`/`import_build_output`, `wisp_export_error_with_db`, `diagnose_import_zero_created`/`diagnose_import_one_item`, passing `wrong` into `opened_from_br` to preserve `br`'s workspace/DB lock-file order); full `br close` policy gate diagnostics (`diagnose_close_policy_violation` split into per-gate helpers); `wisp_delete_export_error` for `--hard --no-db` empty-DB-over-non-empty-JSONL export guard (`labelled_del_hard_wisp_nodb`).
- `shell/src/conflict.rt`, `shell/src/conflict/sqlite.rt`: fixed `report_show_divergence` so `in_jsonl` includes wisps/ephemerals while `in_db` excludes them; added `root_page_first_byte` and `metadata` / `idx_metadata_key` `0x00` `OpenRead` check in `diagnose_write_schema_and_pages` (`dmgr_phantom_both_meta_zero_nodb_add_json`); added `jsonl_matches_metadata_hash` guard in `diagnose_write_stage2_pages` so same-hash `dmgr_alias_add_same_json` falls through to `store::diagnose_table_payload_width` while newer-JSONL `add_db_schema_root_in_schema_later_write` stays `SYNC_CONFLICT`; exported `check_schema_alias_db_err` (`dmgr_alias_show_later_json`) and `report_comment_add_tombstone_recovery_err` (`dmgr_tree_wide_high_add_a21_json`).
- `shell/src/dbpath.rt`: added `discover_doctor_beads_dir_err`; wired `diagnose_jsonl_path_err`, `report_setup_failure`, and `report_ruled_failure` in `read_jsonl_for_mode` and `read_target_info`.
- `shell/src/dbwrite.rt`: wired `run_query_mutate` `--no-db` validation and JSONL parse failure reporting.
- `shell/src/deleting.rt`, `shell/src/labels.rt`, `shell/src/later.rt`: wired `report_setup_failure`; passed simulated `delete` file into `changing::diagnose_delete_error`; wired `TableSeek::Corrupt` in `labels.rt`.
- `shell/src/doctordb.rt`: added `diagnose_redirect_init_err` to `report_not_initialized_or_fail`; added `store::unusable_db_prefix` to `classify_read_failure`; fixed `diagnose_jsonl_line` `[Token::Text]` matching for empty `"id": ""` (`afterdoc_cfg_v12_empty_id_jsonl_json`); wired `conflict::check_schema_alias_db_err` in `report_show_read_failure`; added centralized `diagnose_yaml_bytes` (split into small helpers), `diagnose_metadata_err`/`scan_metadata_entry`/`check_metadata_field_val`, `diagnose_policy_err`/`check_policy_top_line`, `diagnose_routes_err`, `diagnose_jsonl_path_err`, `diagnose_setup_failure`, `report_setup_failure`, `report_ruled_failure`.
- `shell/src/examining.rt`, `shell/src/told.rt`: wired `discover_doctor_beads_dir_err` across doctor subcommands (`--db` bad path errors).
- `shell/src/lib.rt`: made `Asked`/`Opened` `pub(crate)` and exported `report_opened`; added `resolve_cli_file_path` (non-UTF-8 `env::args_os()` recovery for `--file`/`-f`/`--description-file` fixing `odd_word_{add,create,update}_file`); extracted `read_comment_file`, `read_create_desc_file`, `read_update_desc_file`, `check_write_issues_seek`, `report_run_err0`; wired `query_source` (`--no-db`, stale-heal read-only fallback warning + JSONL parse check for `afterdoc_q_v12_dup_jsonl_json` + `no_db`, setup/ruled/read failures); wired `creating` (`creation_config` priority error, `--estimate < 0`, `--description-file`/stdin, unusable prefix, strict policy); wired `adding` (`--file`/stdin I/O + `Utf8Error`, `TableSeek::Corrupt` tombstone recovery wrapping for `dmgr_tree_wide_high_add_a21_json`); wired `updating`/`closing` (`check_write_issues_seek`, strict workflow policy, `diagnose_close_policy_violation`); wired `opened_from_inner` and `run`.
- `shell/src/links.rt`: wired `dep list` `Err(0)`, `dep import` missing file, and exported `find_cycle_witness_pairs`.
- `shell/src/lint.rt`: wired `vcs-status` external JSONL validation and `orphans --db` not-found reporting.
- `shell/src/quickly.rt`: added `diagnose_quick` (split into `quick_check_fields`, `quick_check_labels`, `quick_check_tombstone_parent`), passed empty-title `wrong` into `opened_from_br` (matching `br`'s lock files on `labelled_q_no_title_nodb`), and wired `report_setup_failure`.
- `shell/src/saidlist.rt`, `shell/src/saidshow.rt`, `shell/src/sifting.rt`: extracted flat `Err(0)` reporters (`report_saidlist_err0`, `report_saidshow_err0`, `report_saidcomments_err0`, `report_sift_{list,search,ready,blocked}_err`) wired for structured read/filter/ID/`database is full`/`datatype mismatch`/divergence/policy error reporting.
- `shell/src/scheduler.rt`: wired negative `--stale-claim-hours` validation.
- `shell/src/setting.rt`: wired `startup_config_db_gate` stale-schema refusal via `store::diagnose_stale_schema_heal` (`afterdoc_cfg_*`) and `report_config_yaml_err` (`setting_cfg_list_bad_yaml`).
- `shell/src/tree.rt`: wired `dep tree` and `dep graph` missing-issue / ID errors.

## Left Out of `errors.txt` (41 of 572)

1. **Varying / not captured in `errors-goldens.json` (38 cases)**: not compared by the errors gate (`"not_captured": 38`).
   - 37 in `errors-varying.tsv`: `add_db_clean_wal_gone_cert_x`, `add_db_clean_wal_gone_cert_x_later_no_import`, `add_db_clean_wal_header_cert_x`, `add_db_clean_wal_header_cert_x_later_no_import`, `add_db_odd_key`, `add_db_page_comments_created`, `add_db_page_comments_issue`, `add_db_page_dirty_index_no_import`, `add_db_page_events_actor`, `add_db_page_events_created`, `add_db_page_events_issue`, `add_db_page_events_type`, `add_db_page_issues_active`, `add_db_page_issues_ready`, `add_db_page_issues_updated`, `add_db_settled_cert_end`, `add_db_settled_cert_flipped`, `add_db_settled_cert_folder`, `add_db_settled_cert_magic`, `add_db_settled_cert_more`, `add_db_settled_cert_right_magic`, `add_db_settled_cert_right_size`, `add_db_settled_cert_right_version`, `add_db_settled_cert_x`, `add_db_settled_head_empty`, `add_db_settled_head_fifo`, `add_db_settled_head_flipped`, `add_db_settled_head_folder`, `add_db_settled_head_right_version`, `add_db_settled_head_twice`, `add_db_settled_head_x`, `add_db_settled_wal_gone_cert_x`, `add_db_settled_wal_gone_cert_x_later_no_import`, `add_db_settled_wal_header_cert_x`, `add_db_settled_wal_header_cert_x_later_no_import`, `damaged_cert_head_torn_add_json`, `setup_list_wal_cert_fifo_no_file`.
   - 1 varying on the build host (`"varies": true`): `dmgr_meta_odd_key_add_json`.
2. **Rust `std::env::var` `SIGABRT` panic in `br` (3 cases)**: unmatchable without aborting with `SIGABRT` (`status: -6`) and a Rust panic backtrace referencing rustc's internal path.
   - `add_setup_env_not_utf8`:
     - `br`: `status: -6`, `out: ""`, `err: "\nthread 'main' (<thread>) panicked at /rustc/90850177249efe0321573c569aec5d12b257f8d6/library/std/src/env.rs:168:83:\ncalled \`Result::unwrap()\` on an \`Err\` value: \"\\x80\"\nnote: run with \`RUST_BACKTRACE=1\` environment variable to display a backtrace\n"`
     - `port`: `status: 7`, `out: ""`, `err: "error: no .beads/ here or in a folder above\n"`
   - `setup_list_env_bd_not_utf8`:
     - `br`: `status: -6`, `out: ""`, `err: "\nthread 'main' (<thread>) panicked at /rustc/90850177249efe0321573c569aec5d12b257f8d6/library/std/src/env.rs:168:83:\ncalled \`Result::unwrap()\` on an \`Err\` value: \"\\xC3(\"\nnote: run with \`RUST_BACKTRACE=1\` environment variable to display a backtrace\n"`
     - `port`: `status: 7`, `out: ""`, `err: "error: no .beads/ here or in a folder above\n"`
   - `setup_ready_env_not_utf8`:
     - `br`: `status: -6`, `out: ""`, `err: "\nthread 'main' (<thread>) panicked at /rustc/90850177249efe0321573c569aec5d12b257f8d6/library/std/src/env.rs:168:83:\ncalled \`Result::unwrap()\` on an \`Err\` value: \"\\xFF\"\nnote: run with \`RUST_BACKTRACE=1\` environment variable to display a backtrace\n"`
     - `port`: `status: 7`, `out: ""`, `err: "error: no .beads/ here or in a folder above\n"`

## Gates (Final Run)

- `cases`: `0 cases of the slice; 0 are answered by br` (`0 captured, each 3 times with equal results; 21149 in all`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/67-err-issues/err-cases.txt`: `{"verdict": "PASS", "cases": 534, "same": 531, "differ": 3, "answered": 531, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 38}`
- `run-all`: `21110 of 21149 cases match the original (stderr not compared), and 35 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` (`{"verdict": "FAIL", "passed": 21110, "refused_as_agreed": 35, "failed": 4, "unclear": 0, "pending": 0, "cases": 21149, "left_out": 0, ...}`)
  - The 4 failures are exclusively the 4 pre-existing `join-31` `syncr_merge_*` failures noted by the joiner (`syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`); 0 failures from slice 67.
- `errors all`: `{"verdict": "FAIL", "cases": 6283, "same": 5845, "differ": 438, "answered": 5693, "answered_differ": 14, "answered_not_captured": 231, "not_captured": 288}`
  - 0 regressions from slice 67 (`43-err-usage`: 699/699, `45-err-jsonl`: 578/578, `46-err-writes`: 809/809, `48-err-db`: 1214/1214, `49-err-links`: 666/666, `67-err-issues`: 531/531).
  - The 14 `answered_differ` and 231 `answered_not_captured` are pre-existing in the `join-31` base (3 in `44-err-conflict`: `db_show_lived_created*`; 3 in `54-err-btree`: `db_list_page_schema_cell*`, `db_show_wide_leaves`; 8 in `55-err-schema`: `*_db_aged_unindexed_{row,name}_twice*`; 231 uncaptured `reverr_*` in `59-review-err-writes`).

## OPEN

None.
