# Notes on slice 66-err-workspace

- **Tree**: `trees/66-err-workspace/` (from join-31)
- **List**: `slices/66-err-workspace/err-cases.txt` — 580 cases (562 captured in build-host `errors-goldens.json`, 18 in `errors-varying.tsv`).
- **Answered**: `slices/66-err-workspace/errors.txt` — **554 of 580** (100% of all 554 deterministic non-network captured cases).
- **Prefix**: `errws_` (in `slices/66-err-workspace/prefix`; no new cases needed).
- **New modules**: none — all changes are in existing `shell/src/*.rt` modules using `shell/src/brerror.rt`.

## Changes Made (Existing Shell Modules Only)

- **CLI/read/vcs/changelog/gate/doctor prefix**:
  - `shell/src/told/caps.rt`: exported `top_command_names_csv()`.
  - `shell/src/told.rt`: `capabilities --command` validation errors, `doctor explain` unknown finding/check with nearest-ID suggestions, shared `check_doctor_prefix_flags` delegation.
  - `shell/src/examining.rt`: `check_doctor_prefix_flags` (`BEADS_DIR`, `--git-runtime-files`, `--selftest`, `--bundle` missing-workspace / `EEXIST` / missing-parent without creating files).
  - `shell/src/counting.rt`: `stale` days range validation (`0..=36500`) before workspace load.
  - `shell/src/tree.rt`: `dep tree` / `graph` missing-ID and issue lookup errors via `changing::diagnose_show_id_err`.
  - `shell/src/gitread.rt`: `ChangelogGitErr` + `resolve_changelog_{tag,commit}_ex`.
  - `shell/src/lint.rt`: `lint`, `orphans --fix`, `changelog` (`--since`, `--since-tag`, `--since-commit`), `vcs-status` (`--timeout-ms`, `--runtime-files`, `--jsonl` boundary/symlink/non-regular/open I/O).
  - `shell/src/gate.rt` & `shell/src/dbwrite.rt`: `gate list` and `gate report` validation & policy errors (blank `--gate`/`--provider` checked after `write::locked(...)` to preserve lock-file parity).
- **History / agents / completions / init / where / info / config**:
  - `shell/src/jsonlerr.rt`: `parse_opt_u64`, `parse_metadata_json`, `diagnose_metadata_json_err`, `diagnose_yaml_syntax_err`.
  - `shell/src/history.rt`: all 20 backup/restore/diff/prune error paths.
  - `shell/src/agents.rt`: JSON `--force`, missing `AGENTS.md`, unreadable instruction file errors.
  - `shell/src/completions.rt`: output write `IO_ERROR`.
  - `shell/src/starting.rt`: `init` existing regular `.beads` (`IO_ERROR`) and existing DB (`ALREADY_INITIALIZED`).
  - `shell/src/setting.rt`: `where`, `info`, `config get/set/delete/edit` (redirects, `metadata.json`, YAML syntax, unwritable lock, DB authority parent, stale-schema heal refusal, unusable prefix, symlink refusal).
- **Audit / coordination / capacity**:
  - `shell/src/dbwrite.rt`: `capacity exempt/renew/revoke` flag/date/reason validation.
  - `shell/src/auditing.rt`: `capacity exemptions`, `audit log/record/coordination/label` validation, symlink, JSON, and claim-field diagnostics.
  - `shell/src/coordination.rt`: `--reservations`/`--agents` I/O and snapshot JSON/JSONL/field diagnostics.
- **Doctor (`repair`, `undo`, `migrate-schema plan/apply/heal/recover/undo`)**:
  - `shell/src/doctordb.rt`: `recovery_before_dir` made `pub(crate)`; `run_migrate_plan` (`NOT_INITIALIZED`, `DATABASE_NOT_FOUND`, unsupported version `INTERNAL_ERROR`, v18 core-table `CONFIG_ERROR`).
  - `shell/src/examining.rt`: `--allow-repeated-repair` flag parsing; `db.recovery_preservation` emitted in `check_recovery_and_debris`; `--repair` preservation-marker text flow (prints flat doctor report to stdout + `Error:` exit 4 or `Warning:` exit 2 on stderr).
  - `shell/src/doctor_writes.rt`: `run_doctor_repair` (Gates 1/2/3 text exit 4, Gate 4 handoff to `examining::run_flat`, Gate 5 unwritable `.doctor` `CONFIG_ERROR`), `run_doctor_undo` (no-workspace `cwd` fallback, Gate 3 text exit 4, `VALIDATION_FAILED` `run_id`, `INTERNAL_ERROR` missing runs/dir), `run_doctor_migrate_heal` (malformed index->table `DATABASE_ERROR`, audit/no-jsonl/orphan/unreadable `CONFIG_ERROR`), `run_doctor_migrate_apply`, `run_doctor_migrate_recover` (`DATABASE_NOT_FOUND`, `SYNC_CONFLICT` framed WAL, `with_context` private-recovery `-wal` error), `run_doctor_migrate_undo` (invalid run id, missing `applied.json`, JSON syntax / missing `AppliedMigrationReceipt` field).
- **Sync (`--flush-only`, `--status`, `--import-only`, `--reconcile`, `--witness`, `--reconcile-additive`, `--migrate-source-repo-path`, `--merge`)**:
  - `shell/src/store.rt`: ordered `idx_metadata_key` ahead of `metadata` in `diagnose_btree_tables` for `is_sync_status` (`dmgr_phantom_both_meta_status_json`, matching SQLite's `WHERE key = ?` index lookup on page 44 before page 43).
  - `shell/src/doctordb.rt`: shared `diagnose_config_and_metadata_err`, `diagnose_policy_yaml_err`, `diagnose_db_leaf_err`, `diagnose_jsonl_leaf_err`, `diagnose_base_leaf_err`, `report_sync_setup_err`.
  - `shell/src/lib.rt`, `shell/src/dbwrite.rt`, `shell/src/importing.rt`, `shell/src/syncrest.rt`: wired exact config/metadata/policy/leaf/prefix errors, `--no-db` flush conflict-marker precedence, clean-flush retention `SYNC_CONFLICT`, read-only `.beads/` `IO_ERROR`, `--import-only --no-db --rebuild` prefix mismatch, `--skip-invalid-records`, `--manifest` non-regular file, `--reconcile` missing JSONL & parse/marker/dup errors, `--witness` missing JSONL & symlink base, `--reconcile-additive` reviewed DB/source descriptors + additive JSON/dup diagnostics + plan SHA `SYNC_CONFLICT`, `--migrate-source-repo-path` invalid record previews & equal-timestamp divergence `SYNC_CONFLICT`, and `--merge` pre-merge `SYNC_CONFLICT` guards + manual conflict summary (`BothModified`/`AmbiguousBase`/`DeleteVsModify`/`ConvergentCreation`) + `@tty` rich `Merge Conflicts` panel.

## Excluded Cases (26 of 580 left out of `errors.txt`)

1. **Network / external-process cases — 8 cases** (not faked; `DISC-042`):
   - `setting_version_check_json` (1 case):
     - `br`: exit 2, stdout `{"current":"0.7.6","latest":null,"update_available":null,"error":"External command failed: curl: curl failed with status exit status: 60"}\n`
     - `port`: exit 7, stderr `error: this command invokes an external process or network check, which the port refuses (DISC-042)\n`
   - `started_upgrade_check`, `started_upgrade_check_json`, `started_upgrade_default`, `started_upgrade_dry`, `started_upgrade_dry_json`, `started_upgrade_force`, `started_upgrade_version` (7 cases):
     - `br`: exit 8, stdout `Checking for updates...\nCurrent version: 0.7.6\n`, stderr `Error: Upgrade failed: TransportError: error sending request for url (https://api.github.com/repos/Dicklesworthstone/beads_rust/releases?per_page=100)\n` (or JSON equivalent)
     - `port`: exit 7, stderr `error: br upgrade contacts GitHub Releases over HTTPS, which is unavailable in the port\n`
2. **Varying / uncaptured cases — 18 cases** (`errors-varying.tsv`, `not_captured: 18`, not comparable):
   - `rare_doc_selftest_*` (12 cases: `before_caps`, `before_explain`, `before_health`, `before_ls`, `before_rdocs`, `dir_dash`, `dir_file`, `dir_missing`, `dir_missing_json`, `dir_missing_keep`, `dir_missing_q`, `dir_ro`)
   - `syncr_add_res_*` (4 cases: `equal`, `miss`, `miss_json`, `new`)
   - `syncr_mig_apply_wrong`, `syncr_mig_apply_wrong_json` (2 cases)

## Gate Results

- `cases`: `0 cases of the slice; 0 are answered by br` (`21149 in all`, `exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `errors @slices/66-err-workspace/err-cases.txt`: `{"verdict": "PASS", "cases": 562, "same": 554, "differ": 8, "answered": 554, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 18}` (`exit 0`)
- `run-all`: `21110 of 21149 cases match the original (stderr not compared), and 35 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` — `{"verdict": "FAIL", "passed": 21110, "refused_as_agreed": 35, "failed": 4, ...}` (all 4 failures are the exact pre-existing join-31 `syncr_merge_*` `closed_at` cases noted by the joiner: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`; 0 failures caused by slice 66).
- `errors all`: `{"verdict": "FAIL", "cases": 6283, "same": 5863, "differ": 420, "answered": 5716, "answered_differ": 15, "answered_not_captured": 231, "not_captured": 288}` — verified slice-by-slice that 0 `answered_differ` are caused by slice 66 (`43-err-usage` 699/699, `45-err-jsonl` 578/578, `46-err-writes` 809/809, `48-err-db` 1214/1214, `49-err-links` 666/666, `66-err-workspace` 554/554 all PASS; the 15 `answered_differ` are pre-existing join-31 differences in `44-err-conflict` [3: `db_show_lived_created*`], `54-err-btree` [3: `db_list_page_schema_cell*`, `db_show_wide_leaves`], `55-err-schema` [9: `*_db_aged_unindexed_*`, `add_db_schema_root_in_schema`]; the 231 `answered_not_captured` are all from `59-review-err-writes/errors.txt`).

## OPEN

- None.
