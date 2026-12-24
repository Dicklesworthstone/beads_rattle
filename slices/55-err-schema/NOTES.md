# Notes on slice 55-err-schema

- **Tree**: `trees/55-err-schema/` (copy of join-27)
- **List**: `slices/55-err-schema/err-cases.txt` — 158 cases (all 158 captured in `errors-goldens.json`, 0 in `errors-varying.tsv`).
- **Answered**: `slices/55-err-schema/errors.txt` — **158 of 158** (`same: 158, differ: 0, answered: 158, answered_differ: 0`). Zero cases left out.
- **Prefix**: `errschema_` (in `slices/55-err-schema/prefix`; no new cases needed since all schema-reload and private-recovery error shapes are covered by the 158 cases).
- **Modules**: no new modules; all changes live in `shell/src/damaged_rest.rt`, `shell/src/store.rt`, and `shell/src/doctordb.rt`. `shell/src/brerror.rt` used unmodified (`database`, `database_busy_recovery`, `internal`, `with_context`).
- **Not planted** (round 2 error slice rules: `slices/errors-common.md` + `slices/55-err-schema.md`).

## Modified files

- `shell/src/damaged_rest.rt`: faithful read-only port of `fsqlite-core-0.4.10` / `fsqlite-types-0.4.10` / `fsqlite-parser-0.4.10` / `fsqlite-vdbe-0.4.10` schema reload, integrity root-page header check, and table payload width check:
  - Encoding-aware SQLite record decoder (`decode_text_with_encoding`, `parse_record_encoding`) supporting UTF-8, UTF-16LE, and UTF-16BE (`from_record_text_bytes`) with strict `body_offset == data.len()`.
  - `scan_table_raw_rows`, `collect_freelist_pages` (honoring `freelist_count == 0`), `lock_byte_page`, and `is_ptrmap_page`.
  - Exact SQL lexer (`tokenize_sql`, `is_sql_keyword`, `is_post_dot_ident_kw`, `is_nonreserved_expr_kw`) and DDL parsers (`parse_create_table_sql` + `implicit_autoindex_layout`, `parse_create_index_sql`, `parse_sql_expr`).
  - Four-pass catalog binder (`decode_master_rows`, `bind_pass1_tables`, `bind_pass2_indexes`, `bind_pass3_and_4`, `reload_schema_diag`), exposing `diagnose_sqlite_master_pages`, `diagnose_integrity_root_pages`, and `diagnose_table_payload_width_pages`.
- `shell/src/store.rt`: exposed `Pages` fields (`size`, `usable`, `count`) and `two`, `four`, `varint`, `payload` as `pub(crate)`; added `diag_page_size`, `load_diag_pages` (admitting UTF-16 `1..=3` and auto-vacuum `largest_root_page != 0` for error diagnostics without altering normal reads), `is_shm_done_beyond`, `diagnose_sqlite_master`, `diagnose_integrity_root_pages`, and `diagnose_table_payload_width`.
- `shell/src/doctordb.rt`: added `cli_now_moment`, `pad6`, `recovery_before_dir`, `wal_index_needs_recovery_diag`, and `classify_private_recovery_failure` (strictly read-only; creates no `.br_recovery` files on disk); wired startup private recovery, direct `sqlite_master` reload diagnostics, and v19 table payload width checks into `classify_write_failure` and `classify_read_failure`.

## Answered groups in `errors.txt` (158 of 158 total)

1. **Direct `fsqlite-core-0.4.10` `sqlite_master` schema reload (`DATABASE_ERROR`, status 2, with `sync_merge_pending_unknown` warning on reads, 126 cases)**:
   - **35** — `could not parse CREATE INDEX SQL for \`...\`` (`db_list_version_0_index_{column,comma,end,none,open,unit,word,words,number,dollar,select}`, `sync_status_db_version_0_index_*` JSON & text, `db_list_aged_schema_letter{,_later}`).
   - **15** — `sqlite_master contains duplicate index entries for \`...\` and \`...\`` (`damaged_ext_{row,name}_twice_list_*`, `db_fixed_aged_unindexed_row_twice`, `sync_status_db_aged_unindexed_row_twice`, `db_list_{,aged_}{row,name}_twice{,_later}`, `sync_status_db_{row,name}_twice{,_json}`).
   - **14** — `invalid explicit index \`...\` on table \`...\` during schema reload: column ... not found in table ...` (`damaged_ext_bad_sql_list_json`, `db_list_{,aged_}schema_text{,_later}`, `db_list_version_0_schema_column_gone`, `db_list_version_0_index_{front,tail}`, and `sync_status` JSON & text variants).
   - **13** — `CREATE INDEX SQL for \`...\` declares index \`...\` on table \`...\` instead of \`...\`` (`db_list_{,aged_}schema_name{,_later}`, `db_list_version_0_index_{name,table,elsewhere}`, and `sync_status` JSON & text variants).
   - **8** — `sqlite_master rootpage N is shared by ...` (`db_list_{,aged_}schema_root_{1,shared}{,_later}`).
   - **6** — `sqlite_master table \`more\` has mismatched tbl_name \`...\`` (`db_list_version_0_index_type{,d}`, and `sync_status` JSON & text variants).
   - **6** — `sqlite_master is missing implicit autoindex slot 1 for table \`...\`` (`db_list_version_0_schema_{rebuilt,own_gone}`, and `sync_status` JSON & text variants).
   - **6** — `sqlite_master entry \`...\` has unsupported type \`...\`` (`db_list_{,aged_}schema_type{,_later}` + UTF-16LE decoded `db_list_head_encoding_2{,_later}`).
   - **5** — `sqlite_master entry \`idx_labels_label\` has invalid rootpage 0` (`damaged_ext_root0_list_json`, `db_list_{,aged_}schema_root_0{,_later}`).
   - **4** — `sqlite_master index \`idx_labels_label\` has rootpage 127, which exceeds the visible database page count 79` (`db_list_{,aged_}schema_root_far{,_later}`).
   - **4** — `explicit index \`sqlite_autoindex_labels_1\` collides with logical implicit index \`sqlite_autoindex_labels_1\`` (`db_list_{,aged_}schema_text_empty{,_later}`).
   - **4** — `sqlite_master row 28 payload is not a valid SQLite record` (`db_list_{,aged_}schema_longer{,_later}`).
   - **3** — `implicit index \`sqlite_autoindex_metadata_1\` selects nonexistent declaration slot 1 on table \`metadata\`` (`db_list_version_0_schema_own_more`, `sync_status_db_version_0_schema_own_more{,_json}`).
   - **2** — `sqlite_master table \`issues\` uses auto-vacuum pointer-map rootpage 2` (`db_list_head_largest_root{,_later}`).
2. **Private startup WAL-index recovery failures (`recover_wal_index_for_startup` -> `recover_engine_admission_with_complete_backup`, no pending-merge warning, 31 cases)**:
   - **19** — Wrapped schema reload duplicate-index errors (`DATABASE_ERROR`, status 2): 14 `*_aged_unindexed_row_twice*` + `create_db_aged_unindexed_row_twice` + 4 `*_aged_unindexed_name_twice*`.
   - **8** — Wrapped integrity root-page `0xff` errors (`INTERNAL_ERROR`, status 1): 4 `*_aged_unindexed_page_events_actor*` + 4 `*_aged_unindexed_page_issues_status*`.
   - **4** — Wrapped `BusyRecovery` errors (`DATABASE_ERROR`, status 2, with recovery hint preserved): 4 `*_clean_wal_header_index_done*`.
3. **Table payload column width check on v19 write open (`DATABASE_ERROR`, status 2, 1 case)**:
   - **1** — `add_db_schema_root_in_schema`: `table \`labels\` rowid 1 stores 5 payload columns but schema allows at most 2`.

## Final gate results

- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run-all`: `20641 of 20749 cases match the original (stderr not compared), and 108 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 20641, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20749, "left_out": 0, ...}`)
- `errors @slices/55-err-schema/err-cases.txt`: `{"verdict": "PASS", "cases": 158, "same": 158, "differ": 0, "answered": 158, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/48-err-db/errors.txt`: `{"verdict": "PASS", "cases": 1214, "same": 1214, "differ": 0, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`: `{"verdict": "FAIL", "cases": 6192, "same": 3795, "differ": 2397, "answered": 3439, "answered_differ": 0, "answered_not_captured": 19, "not_captured": 147}` (note: `answered_differ: 0` across all 3,439 captured answered cases; the 19 `answered_not_captured` entries are pre-existing uncaptured `errusage_*` cases from `slices/43-err-usage/errors.txt` in join-27).

## OPEN

None.
