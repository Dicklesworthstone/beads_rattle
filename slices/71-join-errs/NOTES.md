# Notes on slice 71-join-errs

- **Tree**: `trees/71-join-errs/` (copy of `join-33`)
- **Prefix**: `joinerr_` (`slices/71-join-errs/prefix`; no new cases added)
- **Not planted** (round 2 repair slice)
- **Scope**:
  - Code fix: ONLY Kind 2 (`add_db_schema_root_in_schema`) + removing slice 54's duplicate `index ... refers to missing ordinary table` check in `store.rt` (keeping slice 55's version in `damaged_rest.rt`).
  - Source audit (NO code changes): checked the joiner's 3 trial orders (Kinds 1, 3, 4) in `br`'s source (0.7.6) and FrankenSQLite 0.4.10 (the `fsqlite-*` crates of 0.4.10 that cargo fetched).

---

## Audit of `br` / FrankenSQLite 0.4.10 order for all 4 kinds

### Kind 1: `db_list_page_schema_cell`, `db_list_page_schema_cell_later` (slice 54)
- **Trial (1) verdict: AGREES** (with two notes below).
- **Order in `br` / FrankenSQLite 0.4.10**:
  1. `fsqlite-core-0.4.10/src/connection.rs:101644-101678` (`reload_memdb_from_txn_with_mode`, and identically `fsqlite-core-0.4.10/src/compat_persist.rs:1866-1906` `load_from_sqlite`) scans `sqlite_master` (root page 1) via `BtCursor::first` (`connection.rs:101655`) and `BtCursor::next` (`connection.rs:101674`).
  2. Each page load in `BtCursor::load_page` (`fsqlite-btree-0.4.10/src/cursor.rs:3525-3545`) runs:
     - `pager.read_btree_page_data(cx, page_no)` (`cursor.rs:3532`, pager short-read checks at `fsqlite-pager-0.4.10/src/pager.rs:9651, 9711`)
     - `cell::parse_page_header(page_data.as_bytes(), page_no)?` (`cursor.rs:3534`)
     - `cell::read_cell_pointers_into(usable_prefix(...), &header, header_offset, &mut cell_pointers)?` (`cursor.rs:3537-3542` -> `fsqlite-btree-0.4.10/src/cell.rs:365-380`, `cell pointer outside the cell content area`).
  3. Only after a page passes header and cell-pointer validation does the loop read cell payloads (`cursor.rowid_and_payload_cow`, `connection.rs:101657`) and decode SQLite records (`parse_record_into_with_encoding`, `connection.rs:101664`).
  4. Only AFTER the entire `sqlite_master` B-tree traversal completes does `connection.rs:101692` call `compat_persist::bind_implicit_autoindex_catalog(&master_entries, ...)` (`fsqlite-core-0.4.10/src/compat_persist.rs:495`: `sqlite_master row {} has {} columns instead of 5`, column types, duplicate indexes, rootpages, missing ordinary tables at `compat_persist.rs:898`, autoindex slots, `CREATE INDEX` SQL).
- **Notes for the joiner**:
  - `doctordb.rt:4520` (`classify_write_failure`) and `doctordb.rt:4428` (`classify_private_recovery_failure`) also currently call `store::diagnose_sqlite_master` without running `diagnose_schema_pages` first (writes are currently shielded by `conflict::try_write_conflict`, which validates cell pointers first; private recovery has no page-walk pre-check).
  - Strictly per-page in `connection.rs:101655-101675`, `parse_record_into_with_encoding` (`payload is not a valid SQLite record`) runs for each leaf right after that leaf's `load_page` and before the next leaf's `load_page`, whereas all `bind_implicit_autoindex_catalog` checks (`columns instead of 5`, etc.) run strictly after all `sqlite_master` pages are loaded. Running `diagnose_schema_pages` before `diagnose_sqlite_master` agrees on every single-corrupt-page DB (including `db_list_page_schema_cell*`), and could only diverge on a multi-fault DB that simultaneously had a corrupt record payload on an earlier `sqlite_master` leaf and a corrupt page header/cell-pointer on a later `sqlite_master` leaf.
- **Changes made in this tree**: none (left to `try-m-j34`).

### Kind 2: `add_db_schema_root_in_schema` (slice 55) vs `add_db_schema_root_in_schema_later_write` (slice 44)
- **Order in `br` / FrankenSQLite 0.4.10**:
  1. Both cases patch `settled/beads.db` byte `75*4096 + 1540 = 308740` to `0x4b`, making `labels.rootpage = 75` alias a non-root leaf page of `sqlite_master` (valid table B-tree, unique among `sqlite_master` rootpages).
  2. `br-src/src/main.rs:509-522` (Phase 2) opens storage via `open_storage_from_ctx` -> `SqliteStorage::open_with_timeout_under_write_authority` -> `Connection::open` (schema-only reload, succeeds because `sqlite_master` is intact).
  3. `br-src/src/main.rs:528-678` (Phase 3) runs `auto_import_probe_refreshing_witnesses` (`br-src/src/sync/mod.rs:12361`) -> `compute_jsonl_newer_impl` (`br-src/src/sync/mod.rs:12440-12485`) and `auto_import_if_stale` (`br-src/src/sync/mod.rs:12651-12715`):
     - Auto-import runs ONLY when `!allow_stale && !no_auto_import`, `should_auto_import(&cli.command)` is true (`main.rs:1826-1865`), `jsonl_path` exists, `!db_newer` (`needs_flush != "true"` and `dirty_issues` is empty, `sync/mod.rs:12695`), AND (`jsonl_unimported_source == "true"` OR `jsonl_row_receipt_version != "1"` OR `compute_jsonl_hash(jsonl_path) != stored jsonl_content_hash`, `sync/mod.rs:12472-12483, 12679-12687`).
     - In `add_db_schema_root_in_schema_later_write` (`issues.jsonl` is `newer(own)`): hash differs and `!db_newer`, so `auto_import_if_stale` runs `import_from_jsonl` -> `sync_labels_for_import_in_tx` (`br-src/src/storage/sqlite.rs:21238-21248`, `DELETE FROM labels WHERE issue_id = ?`), overwriting/corrupting page 75 (wiping `table issues` from `sqlite_master`). Then Phase 4 `comments::execute_add` (`br-src/src/cli/commands/comments.rs:95, 175`) opens a fresh connection via `config::open_storage_with_cli` -> `open_sqlite_storage_with_recovery_strategy` (`br-src/src/config/mod.rs:992-1045`), which fails at `fsqlite-core-0.4.10/src/compat_persist.rs:898` (`index \`idx_issues_due_at\` refers to missing ordinary table \`issues\``) and returns `rebuild_or_defer_after_open_error` (`br-src/src/config/mod.rs:1351-1388`: `SYNC_CONFLICT`, `Automatic database recovery refused ...`).
     - In `add_db_schema_root_in_schema` (and `dmgr_alias_add_same_json`, where `issues.jsonl` matches `jsonl_content_hash`, `jsonl_row_receipt_version == "1"`, and `jsonl_unimported_source` is unset): `br` skips auto-import, page 75 remains intact, `open_routed_storage_for_input` succeeds, and table hydration / `labels` scan hits `fsqlite-core-0.4.10/src/connection.rs:76912` (`inflate_physical_row_values_from_payload_values`, called from `connection.rs:100499`/`102270`), returning bare `DATABASE_ERROR`: `Database error: database disk image is malformed: table \`labels\` rowid 1 stores 5 payload columns but schema allows at most 2`.
- **Changes made in this tree**:
  - `shell/src/conflict.rt`: added `is_cli_no_auto_import()` and `will_auto_import_for_alias(loaded, jpath, meta_rows)` matching `br-src/src/sync/mod.rs:12440-12485, 12651-12715` (and `store::file_hash` / `store::merge::is_importing`), threaded `jpath` and already-read `meta_rows` into `diagnose_write_stage2_pages`, and gated stage 2e (`check_schema_page_alias`) on `will_auto_import_for_alias(...)`. When `issues.jsonl` is not stale (no auto-import), `conflict::try_write_conflict` now returns `None`, allowing `doctordb::classify_write_failure` (`doctordb.rt:4549`) -> `store::diagnose_table_payload_width` -> `damaged_rest::diagnose_table_payload_width_pages` to produce the exact `DATABASE_ERROR` for `add_db_schema_root_in_schema` (while keeping `add_db_schema_root_in_schema_later_write` returning `SYNC_CONFLICT`).
  - `shell/src/store.rt`: removed slice 54's duplicate `index ... refers to missing ordinary table` check (and its now-unused helper `is_virtual_table_sql`) from `diagnose_btree_schema_open`, keeping slice 55's full `compat_persist.rs` catalog check in `damaged_rest.rt:2999` (`bind_pass2_indexes` -> `diagnose_sqlite_master_pages`).

### Kind 3: 8 `*_db_aged_unindexed_{name,row}_twice*` cases (slice 55)
- **Trial (3) verdict: AGREES for `!no_db` writes — MUST be guarded by `!no_db`!**
- **Order in `br`**:
  1. `br-src/src/main.rs:87`: `let mut storage_enabled = ctx.is_initialized() && !ctx.no_db();`
  2. `br-src/src/main.rs:123-164`: when `storage_enabled && !observational_startup && (command_needs_write_lock || should_preopen_storage || pending_merge_disposition == PendingMergeStartupDisposition::Refuse)` and `wal_index_needs_recovery(&paths.db_path)?` (`br-src/src/cli/commands/doctor_subsystems/schema_migration.rs:662-686`), `br` acquires `.write.lock` (`main.rs:138`), quarantines any torn WAL (`main.rs:148`), and calls **`recover_wal_index_for_startup`** (`main.rs:156` -> `schema_migration.rs:694-740` -> `recover_engine_admission_with_lease` at `schema_migration.rs:836` -> `recover_engine_admission_with_complete_backup` at `schema_migration.rs:2202-2285`), which fails with `engine recovery failed at private-recovery; complete pre-state retained at ...`.
  3. Only MUCH LATER, at `br-src/src/main.rs:401-482`, does `br` run the authoritative pending sync-merge gate (`inspect_pending_sync_merge_for_startup_under_authority` at `main.rs:409` for `no_db`, and `main.rs:449` for `!no_db`), producing `Refusing no-DB mutation / storage open because pending sync-merge state could not be inspected under database-family authority: ...` (`main.rs:424, 476`).
- **Critical caveat for the joiner**:
  - Because `storage_enabled` is `false` when `ctx.no_db()` is true (`main.rs:87, 128`), `br` **never** runs `recover_wal_index_for_startup` on `--no-db` mutations; they go directly to `main.rs:401-430` (`Refusing no-DB mutation because pending sync-merge state could not be inspected ...`).
  - `doctordb::classify_private_recovery_failure(name)` (`doctordb.rt:4417`) does NOT take `no_db`, so calling it before `conflict::try_write_conflict` in `report_write_failure_ex` **must** be written `if !no_db { if let Some(err) = classify_private_recovery_failure(name) { ... } }`; without `!no_db`, slice 44's 7 `--no-db` aged-unindexed cases (`{add,close,create,update}_db_aged_unindexed_row_twice_no_db`, `add_db_aged_unindexed_name_twice_no_db`, `add_db_aged_unindexed_page_{events_actor,issues_status}_no_db`) would regress!
- **Changes made in this tree**: none (left to `try-m-j34`).

### Kind 4: `db_show_lived_created*` (3 cases, slice 44) and `db_show_wide_leaves` (slice 54)
- **Trial (4) verdict: AGREES** for both branches (with one ordering note in `conflict.rt:1333-1339`).
- **Order in `br` / FrankenSQLite 0.4.10**:
  1. **Open + auto-import before `show` lookup (read-failure branch)**:
     - `br-src/src/main.rs:509-678` (Phase 2 open + Phase 3 auto-import; `should_auto_import(Commands::Show(_)) == true` at `main.rs:1829`) and `br-src/src/cli/commands/show.rs:475-484` (`open_storage_with_cli` + `auto_import_storage_ctx_if_stale`) run BEFORE Phase 4 `show` (`main.rs:740` -> `show.rs:510` `load_issue_details_from_storage`).
     - Auto-import ID collisions (`ID collision: JSONL issue ...`, `br-src/src/sync/mod.rs:14577`) therefore fire before any `show` row lookup. Routing `lib.rt`'s `Command::Show` read-failure branch to `report_read_failure_ex` (44's conflicts + `classify_read_failure`), with `diagnose_show_wide_btree` in its `None` arm, matches `br`.
  2. **`table_seek` / `resolve_fallible` before `Database/JSONL divergence` (`issues_seek` branch)**:
     - In `br-src/src/cli/commands/show.rs:527-565` (`load_issue_details_from_storage`):
       - First calls `resolver.resolve_fallible(id_input, |id| storage.id_exists(id), |hash| storage.find_ids_by_hash(hash))` (`br-src/src/util/id.rs:936-1007`).
       - `storage.id_exists(id)` (`br-src/src/storage/sqlite.rs:12741`) runs `BtCursor::table_seek` (`fsqlite-btree-0.4.10/src/cursor.rs:4025-4065`). On a missed successor rowid (`cursor.rs:4055`, e.g. `db_show_wide_high`), it returns `Err(DatabaseCorrupt("table rowid seek on root ... missed scan-visible rowid ..."))`, which hits `show.rs:547` (`Err(error) => return Err(error)`) directly — never calling `fail_if_jsonl_contains_missing_database_id`.
       - When `table_seek` misses cleanly, `id_exists` returns `Ok(false)` and `resolve_fallible` (`id.rs:973-1001`) falls back to `storage.find_ids_by_hash(hash)` (`sqlite.rs:12901`, full B-tree scan of `issues`). If `matches.len() > 1` (`id.rs:994-999`, e.g. `db_show_wide_leaves`, `db_show_wide_low`, `damaged_btree_wide_low_show_json`), it returns `Err(BeadsError::AmbiguousId { ... })`, which ALSO hits `show.rs:547` (`Err(error) => return Err(error)`) — never calling `fail_if_jsonl_contains_missing_database_id`.
       - ONLY when `resolve_fallible` returns `Err(BeadsError::IssueNotFound { .. })` (`show.rs:537-545`) OR `Ok(resolution)` (`matches.len() == 1`, e.g. `db_show_odd_rows_turned`) followed by `storage.get_issue_details(&resolution.id, ...)` returning `Ok(None)` (`show.rs:550-557`) does `br` call `fail_if_jsonl_contains_missing_database_id` (`show.rs:594-627`, returning `SYNC_CONFLICT: Database/JSONL divergence: ...`).
     - Since `store::diagnose_show_wide_btree` (`store.rt:5405-5640`) returns `Some(...)` only for the `cursor.rs:4055` successor error or `matches.len() > 1` (`AmbiguousId`) and `None` when `matches.len() <= 1`, running `diagnose_show_wide_btree` before `conflict::try_show_seek_divergence` in `lib.rt`'s `issues_seek` branch matches `br`'s exact order.
- **Note for the joiner**:
  - Inside `conflict.rt:1333-1339` (`diagnose_read_sqlite`, called by `report_read_failure_ex` when `show_ids` is `Some(...)`), `diagnose_show_ooo_divergence` (`conflict.rt:1334`) currently runs BEFORE `diagnose_id_collision` (`conflict.rt:1339`) and before `report_read_failure_ex`'s `None` arm (`diagnose_show_wide_btree`). That does not affect these 4 cases (`db_show_lived_created*` have ordered `issues` rowids, and `db_show_wide_leaves` enters `issues_seek` at `lib.rt:5222`), but in `br` `ID collision` (`main.rs:668` / `show.rs:483`) and `table_seek` / `AMBIGUOUS_ID` (`show.rs:531-547`) both precede `Database/JSONL divergence` (`show.rs:538, 551`).
- **Changes made in this tree**: none (left to `try-m-j34`).

---

## Final gate results

- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 133, "declarations": 15328, "not_admitted": 0, ...}` (`antt-project.json: 1 library checked together: 145 module(s), 15328 declaration(s) admitted, 0 not, in 71.67 s`, exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/71-join-errs/err-cases.txt`: `{"verdict": "FAIL", "cases": 15, "same": 1, "differ": 14, "answered": 15, "answered_differ": 14, "answered_not_captured": 0, "not_captured": 0}` (`add_db_schema_root_in_schema` matches `br` byte-for-byte; only the 14 expected cases of Kinds 1, 3, and 4 differ)
- `errors-show add_db_schema_root_in_schema`: exact match (`status: 2`, `DATABASE_ERROR`, `Database error: database disk image is malformed: table \`labels\` rowid 1 stores 5 payload columns but schema allows at most 2`)
- `errors-show add_db_schema_root_in_schema_later_write`: exact match (`status: 6`, `SYNC_CONFLICT`, `Automatic database recovery refused ... index \`idx_issues_due_at\` refers to missing ordinary table \`issues\``)
- `errors-show dmgr_alias_add_same_json`: exact match (`status: 2`, `DATABASE_ERROR`, `Database error: database disk image is malformed: table \`labels\` rowid 1 stores 5 payload columns but schema allows at most 2`)
- `errors all`: `{"verdict": "FAIL", "cases": 7020, "same": 6141, "differ": 879, "answered": 5889, "answered_differ": 14, "answered_not_captured": 0, "not_captured": 56}` (the 14 differing answered cases are exclusively the 14 expected cases of Kinds 1, 3, and 4; 0 regressions across all other answered cases of slices 44, 48, 54, 55, 66, etc.)
- `run-all`: `21736 of 21760 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` (`{"verdict": "PASS", "passed": 21736, "refused_as_agreed": 24, "failed": 0, "unclear": 0, "pending": 0, "cases": 21760, "left_out": 0, "stderr": false, ...}`, exit 0)

## OPEN
None.

## The join (join-40)

Only this folder was joined, not the slice's code (the gate of stage 2e on `will_auto_import_for_alias`, and the index check taken out of
`store.rt`): its base was join-33, and from join-34 on the port answers kind 2 another way. In join-37 `add_db_schema_root_in_schema`,
`add_db_schema_root_in_schema_later_write` and `dmgr_alias_add_same_json` all say what `br` says, and kinds 1, 3 and 4 were joined by hand in
join-34. The source citations above stay as the record of `br`'s order of stages.
