# Notes on slice 48-err-db

- **Tree**: `trees/48-err-db/` (from join-21)
- **List**: `slices/48-err-db/err-cases.txt` — 1,549 cases (`1,512` captured in `errors-goldens.json`, `37` in `errors-varying.tsv`).
- **Answered**: `slices/48-err-db/errors.txt` — **1,214** of 1,549 (`1,214` of `1,512` captured, `0` differing).
- **Prefix**: `errdb_` (no new cases needed; all target behaviors are covered by existing cases).
- **Modules**: no new modules added; `shell/src/brerror.rt` used unmodified (`report`, `with_context`, `with_context_of`, `schema_mismatch`, `not_initialized`, `database`, `database_busy_recovery`, `config`, `io_error`, `internal`, `sync_conflict`).

## Modified files

- `shell/src/doctordb.rt`: read-only error classification and formatting helpers (`emit_pending_merge_warning`, `canonical_beads_dir`, `canonical_db_path`, `canonical_jsonl_path`, `path_descriptor`, `lock_authority_abs`, `reviewed_schema_migration_required`, `persistent_trigger_err`, `check_lock_file_err`, `check_workspace_lock_err`, `check_db_family_lock_err`, `check_db_write_authority_err`, `check_jsonl_family_lock_err`, `check_opener_lease_err`, `check_sync_lock_err`, `check_ns_sidecar_err`, `check_hidden_err`, `check_db_sidecar_io_err`, `check_unmakeable_err`, `diagnose_jsonl_line`, `diagnose_jsonl_heal_parse_err`, `diagnose_jsonl_err`, `report_not_initialized_or_fail`, `report_prefix_unusable`, `report_jsonl_failure`, `classify_write_failure`, `classify_read_failure`, `report_write_failure`, `report_read_failure`). All diagnostics are strictly read-only and create no files on disk.
- `shell/src/store.rt`: read-only inspection helpers (`is_db_sqlite_header`, `effective_schema_version`, `first_trigger_name`, `is_shm_busy_recovery`, `is_shm_corrupt_header`, `is_shm_reader_beyond`, `main_header_version`, `wal_len_bytes`, `diagnose_db_header_or_engine`, `diagnose_wal_cert_err`, `diagnose_stale_schema_heal`, `is_sequence_full`, `unusable_db_prefix`).
- `shell/src/store/old.rt`: `diagnose_stale_schema` implementing `br`'s `schema_heal.rs` audit, lossy-heal checks, orphan relation counts, and `refusal_error` formatting.
- `shell/src/setup.rt`: `unusable_prefix()` returning the unusable `issue_prefix` value from merged config layers.
- `shell/src/lib.rt`: `Asked.err_json` / `Opened.err_json` derived from `found.given` and `toon::env_format()` matching `br`'s `should_render_errors_as_json`; wired `report_not_initialized_or_fail`, `report_write_failure`, `report_read_failure`, `report_prefix_unusable`, `report_jsonl_failure`, and `check_sync_lock_err` across read, write, `sync --status`, and `query_source` paths.
- `shell/src/dbwrite.rt`: wired `report_write_failure`, `report_prefix_unusable`, `report_jsonl_failure`, and `brerror::internal(b"doctor: no runs found in .doctor/runs/")` in `run_flush_only`, `run_merge`, and `run_doctor_undo`.
- `shell/src/importing.rt`: wired `report_not_initialized_or_fail`, `report_write_failure`, and `report_read_failure` in `run_import_only`, `run_reconcile_dry_run`, and `run_flush_force`.
- `shell/src/lint.rt`: wired `report_not_initialized_or_fail` in `More::Changelog` and `More::VcsStatus`.
- `shell/src/dbpath.rt`: added `read_target_issues_err` forwarding `err_json` into `report_read_failure`.
- `shell/src/links.rt`: populated `Opened.err_json`.

## Answered groups in `errors.txt` (1,214 total)

- **301** — Workspace / DB-family / JSONL-family / opener lease / sync locks & `WAL checkpoint skipped` (`CONFIG_ERROR`)
- **209** — Reviewed schema migration required / `this command does not upgrade the tracker database` (`SCHEMA_MISMATCH`)
- **144** — JSONL UTF-8 (`IO_ERROR`), merge conflict markers, preflight checks, invalid JSON, and duplicate issue IDs (`CONFIG_ERROR`)
- **98** — WAL index `database is busy (recovery in progress)` with remediation hint & pending-merge warning (`DATABASE_ERROR`)
- **62** — Automatic schema upgrade refused (`schema_heal.rs`, `SCHEMA_MISMATCH`)
- **60** — Schema migration file-family symlink / non-regular member (`INTERNAL_ERROR`)
- **53** — WAL format version / page size mismatch & parallel WAL certificate / checkpoint handoff corruption (`DATABASE_ERROR`)
- **50** — Filesystem I/O errors (`Permission denied` / `File exists` on `.beads`, `.br_recovery`, sidecars; `IO_ERROR`)
- **38** — `unable to open database file: '...'` (shared unix env, hard-linked DB, oversized `-fsqlite-ns-use`, unindexed WAL; `DATABASE_ERROR`)
- **36** — SQLite 100-byte header validation (page size, read version, payload fractions, schema format, text encoding), newer fsqlite engine version, truncated rollback journal magic, missing `metadata` table, and readonly SHM reader mark (`DATABASE_ERROR`)
- **34** — Database sidecar I/O errors (`Permission denied`, `Is a directory`, `Invalid argument`; `DATABASE_ERROR`)
- **24** — `Beads not initialized` and explicit `--db` override errors (`NOT_INITIALIZED`, `CONFIG_ERROR`, `INTERNAL_ERROR`)
- **23** — `WAL-index recovery refuses non-regular / hard-linked files` (`IO_ERROR`)
- **23** — `schema application refused: persistent trigger "..."` (`CONFIG_ERROR`)
- **20** — `fsqlite refused its namespace sidecar ...` (ownership, hard links, mode vs DB mode; `CONFIG_ERROR`)
- **18** — Database recovery stopped (unreadable sidecar for hashing, 14; unwritable `.br_recovery` restore failure, 4; `IO_ERROR`)
- **12** — Legacy lossy schema heal refusal (`legacy <table>.<col> must be nonempty text / cannot be represented in JSON`; `CONFIG_ERROR`)
- **4** — Unusable `issue_prefix` in config / DB `config` table (`CONFIG_ERROR`)
- **4** — Unsafe configured database leaf on `sync --status` (`CONFIG_ERROR`)
- **1** — `doctor undo latest --dry-run` with no runs found in `.doctor/runs/` (`INTERNAL_ERROR`)

## Left-out groups (335 total: 298 captured + 37 varying)

Per `slices/48-err-db.md`, SQLite/FrankenSQLite's internal reactions to damaged B-tree pages and malformed `sqlite_master` / DDL structures stay refusals (`DISC-026`):

- **140** — Damaged SQLite B-tree page / cell / freelist / rowid corruption (`failed to parse B-tree page N`, `cell pointer outside the cell content area`, `non-empty page cell content offset`, `short read fetching page N`, `rowid seek missed scan-visible rowid`, etc.; `DISC-026`).
  - Examples: `add_db_odd_begin_beyond`, `add_db_odd_begin_early`, `add_db_page_blocked_cache`, `damaged_page_comments_show_text`.
- **117** — Damaged `sqlite_master` / `CREATE INDEX` / schema reload corruption inside `fsqlite` (`could not parse CREATE INDEX SQL`, `sqlite_master contains duplicate index entries`, `sqlite_master entry ... has invalid rootpage`, `sqlite_master rootpage N is shared by ...`, `sqlite_master is missing implicit autoindex slot`, etc.; `DISC-026`).
  - Examples: `damaged_ext_bad_sql_list_json`, `damaged_ext_root0_list_json`, `db_list_version_0_index_column`, `db_fixed_aged_unindexed_row_twice`.
- **31** — Private SQLite engine recovery failures (`engine recovery failed at private-recovery; complete pre-state retained at <folder>beads/.br_recovery/schema-migrations/<timestamp>-<pid>-0/recovery-before: ...`; combines engine-internal recovery diagnostics with timestamped recovery bundle paths created by `br`; `DISC-026`).
  - Examples: `add_db_aged_unindexed_name_twice`, `add_db_aged_unindexed_page_events_actor`, `add_db_clean_wal_header_index_done`, `sync_flush_db_aged_bare_wal_right_size`.
- **5** — SQLite `AUTOINCREMENT` sequence overflow during read-path auto-import (`Database error: database is full` when `sqlite_sequence.comments` overflows `i64::MAX`): `db_blocked_lived_far_over`, `db_comments_lived_far_over`, `db_list_lived_far_over`, `db_ready_lived_far_over`, `db_show_lived_far_over`. Left as refusal because `store::is_sequence_full` checks `Use::Read` without calling `allow_unchecked(&mut state)`.
- **3** — Damaged B-tree interior separator causing SQLite rowid seek miss and fallback partial-ID ambiguity (`Ambiguous ID 'a-20': matches ["a-120", "a-20"]`; `DISC-026`): `damaged_btree_wide_low_show_json`, `db_show_wide_leaves`, `db_show_wide_low`.
- **2** — Damaged B-tree storage cursor open failure (`OpenRead failed: could not open storage cursor ...`; `DISC-026`): `add_db_aged_damaged`, `add_db_aged_damaged_later_write`.
- **37** — Listed in `errors-varying.tsv` (not captured in `errors-goldens.json` because `br`'s own three capture runs varied; not compared by the errors gate).
  - Examples: `add_db_clean_wal_gone_cert_x`, `add_db_odd_key`, `add_db_page_comments_created`, `add_db_page_issues_active`.

## Final gate results

- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run-all`: `19889 of 20033 cases match the original (stderr not compared), and 144 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 19889, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20033, "left_out": 0, ...}`)
- `errors @slices/48-err-db/err-cases.txt`: `{"verdict": "PASS", "cases": 1512, "same": 1214, "differ": 298, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 37}`
- `errors all`: `{"verdict": "PASS", "cases": 6051, "same": 1284, "differ": 4767, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 49}`

## OPEN

None.
