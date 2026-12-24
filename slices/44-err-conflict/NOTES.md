# Notes on slice 44-err-conflict (`SYNC_CONFLICT`, status 6)

Status: **READY** — Rebase onto `join-26` + `run_doctor_undo` hand-fix complete; **898 of 898** cases in `slices/44-err-conflict/err-cases.txt` verified byte-for-byte identical to `br` and listed in `slices/44-err-conflict/errors.txt`, all error gates (`44`, `45`, `46`, `48`, `all` = 4,198 answered, 0 differ) pass, and `run-all` passes all 20,658 cases with 0 failures. Zero cases left out; zero `brerror.rt` changes required.

## Taxonomy & coverage (898 / 898 matched)

1. **Pending sync-merge inspection failures under database-family authority (504 cases: 302 storage open, 202 no-DB mutation)**:
   - `BusyRecovery` WAL-index remediation (100: 66 storage open, 34 no-DB)
   - `unable to open database file` (45: main DB or unreadable `-fsqlite-ns-{gate,use}` sidecar path)
   - `Refusing unsafe fsqlite namespace sidecar` wrapped (24)
   - `Refusing schema preflight because the SHM path is not a regular file` / `SHM changed before its no-follow schema-preflight handle could be opened` wrapped
   - `Pending sync-merge state is unknown because the database schema is missing or unreadable` (6 wrapped + 4 direct = 10)
   - `I/O error: Permission denied` / `Is a directory` / `attempt to write a readonly database` (including 0-byte `mode:0` WAL under `--no-db` and stale SHM `aReadMark` slots)
   - `WAL file is corrupt` (unsupported WAL version, WAL/DB page-size mismatch) & `WAL index recovery refuses ...` (partial frame tail, mismatched salts, invalid checksum under `--no-db`)
   - SQLite 100-byte header checks (page size encoding, read version > 2, payload fractions, schema format, text encoding, newer fsqlite version, reserved-byte cell overflow, auto-vacuum pointer-map rootpage 2)
   - Rollback journal nonzero truncated magic, short reads fetching page 1 / page N, B-tree page header & cell-pointer checks (`sqlite_master` & `sqlite_sequence` & indexed `metadata` lookup)
   - Full `sqlite_master` / `CREATE INDEX` schema-reload validation (unsupported type including UTF-16LE/BE text decoding, mismatched `tbl_name`, duplicate index entries, invalid/shared/out-of-range rootpages, missing ordinary tables, implicit autoindex slot bounds & missing slots, explicit/implicit name collisions, recursive-descent `CREATE INDEX` parser with SQLite keyword rejection, index/table name verification, and table column verification)
2. **Automatic database recovery refused (141 cases)**:
   - Missing main DB + orphaned `-wal`/`-journal` sidecar (31)
   - Original DB could not be opened: `-wal-cert` validation across all 7 fsqlite durable-certificate corruption classes + `-wal-cert` directory (41), header/size/incompatible file-format versions (35), freelist trunk `leaf_count` & free-rootpage conflicts (17), `metadata` & `idx_metadata_key` B-tree header/cell checks (8), `Configuration error: runtime schema remains incompatible after repair` on v19 DBs with extra schema rows and stale/missing `runtime_schema_witness_v1` (8), and table root aliasing a `sqlite_master` leaf page (1)
3. **Engine recovery refused before opening (73 cases)**:
   - Uncheckpointed WAL frames with absent or stale `-shm` index (including blank `-shm` beside non-SQLite main DB)
4. **Writable open refused: committed WAL frames without stable readable main header (56 cases)**
5. **Schema preflight WAL header checks (40 cases)**:
   - Invalid WAL header checksum (14), invalid WAL magic (14), invalid WAL page size (6), unsupported WAL format version (6)
6. **Unsafe fsqlite namespace sidecar (32 direct + 24 wrapped = 56)**:
   - Direct refusal on read-only commands (with JSON/human `sync_merge_pending_unknown` stderr warning when applicable) and non-SQLite writes
7. **Active pending sync-merge refusal (16 cases: 11 non-merge mutation, 5 no-DB JSONL mutation)**:
   - Malformed v2 receipt (`{}`) and legacy v1 receipt read directly from `metadata` B-tree (independent of damage in unrelated index pages)
8. **Engine recovery failed at private-recovery (14 cases, `wrapper_context`)**:
   - Bare 32-byte WAL whose page size disagrees with DB page size when `-shm` is absent or stale (and not a read-only open), formatted via `brerror::with_context` with `write::now(asked_now)` and `std::process::id()`
9. **Other `SYNC_CONFLICT` (22 cases)**:
   - Auto-import ID collision (`ID collision: JSONL issue ...`, 15)
   - Schema missing/unreadable on read-only open (4)
   - Post-write recovery failure (`automatic database recovery failed after comment add write ...`, 2, `wrapper_context` on damaged `idx_dirty_issues_marked_at`)
   - `show` DB/JSONL divergence (`db_show_odd_rows_turned`, 1, detecting out-of-order rowids in `issues` B-tree)
10. **Read-only stderr warnings (66 JSON cases)**:
    - Emits `{"level":"warning","code":"sync_merge_pending_unknown",...}` to stderr before the JSON error envelope when read-only inspection cannot establish schema or hits an unsafe namespace sidecar (including `sync --status` in `standing()`).

## Files created and modified in `trees/44-err-conflict/`

- **New modules** (shell-only `#[unconfined] #[partial]`; core `#![total]` untouched):
  - `shell/src/conflict.rt` — top-level `SYNC_CONFLICT` classifier & refusal-site entry points (`report_write_refusal`, `report_write_refusal_raw`, `report_read_refusal`, `report_read_refusal_raw`, `report_show_divergence`), using `brerror::sync_conflict`, `brerror::with_context`, `brerror::report`, and `brerror::jtext`.
  - `shell/src/conflict/sqlite.rt` — FIFO-safe low-level SQLite page, B-tree, freelist, WAL-certificate, WAL-frame recovery, and `sqlite_master` / `CREATE INDEX` schema-reload validators.
- **Minimal refusal-site wiring in existing shell modules**:
  - `shell/src/lib.rt` — `pub mod conflict;`, wired write refusal (`opened_from`, `is_db_hidden`), `standing` read refusals (`emit_warning = true`), read refusals in `run`, and `Command::Show` divergence check.
  - `shell/src/dbwrite.rt` — wired `run_flush_only` lock refusal to `conflict::report_write_refusal_raw`.
  - `shell/src/importing.rt` — wired `run_import_only` (`locked`, `locked_import`) and `is_db_hidden` refusals to `conflict::report_write_refusal_raw`.
  - `shell/src/dbpath.rt`, `shell/src/saidlist.rt`, `shell/src/sifting.rt` — added `read_target_issues_fmt(..., json_mode)` so human-mode and sifting reads route DB refusals through `conflict::report_read_refusal_raw`.
  - `shell/src/store.rt` — changed `const OWN_ROWS` to `pub(crate) const OWN_ROWS` for canonical schema checks.
- **Slice metadata**:
  - `slices/44-err-conflict/errors.txt` — all 898 verified case names from `err-cases.txt`.
  - `slices/44-err-conflict/prefix` — `errconf_` (no new cases added; all `br` paths already covered by existing 898 cases).
  - `slices/44-err-conflict/NOTES.md` — this file.

## Issues caught & fixed during verification

- **SHM `szPage` endianness**: WAL-index header offset 14 is little-endian (`u16_le`), not big-endian; fixing this resolved `StaleIndex` misclassification across `settled`/`clean` cases and moved matches from 713 to 892.
- **Clock source for `private-recovery` run IDs**: Switched from `write::now(None)` to `write::now(asked_now)` (`--now` from CLI), matching `br`'s frozen test clock (`20260921T141320.000000Z-<pid>-0`) across all 14 `private-recovery` cases.
- **Healthy-SHM WAL/DB page-size mismatch & 0-byte `mode:0` WAL under `--no-db`**: Guarded `private-recovery` on `Absent | StaleIndex` SHM and distinguished empty unreadable WAL under `--no-db` (`PermDeniedEmpty`) from non-`--no-db` `IO_ERROR`, reaching **898 / 898**.
- **FIFO safety (`run-all`)**: Initial `run-all` caught 12 FIFO timeouts (`*_{wal,shm,index}_fifo*`) caused by calling `fs::read` / `File::open` on named pipes. Guarded all reads in `conflict/sqlite.rt` (`read_regular_file`) and `conflict.rt` (`read_prefix`, `diagnose_journal_inner`) with `fs::metadata(path).is_file()`, after which `run-all` passed all **20,033** cases with **0 failures**.

## Rebase onto `join-26` (20 points in `REBASE.md` + `run_doctor_undo` hand-fix)

Resolved all 20 conflict points against slices 45 (`jsonlerr`), 46 (`changing`), 48 (`doctordb`), and 36 (`damaged_rest`) by composing one unified reporter per site in `br`'s exact check order:

- **`shell/src/doctordb.rt`**:
  - Added `report_write_failure_ex` (with `report_write_failure` delegating `(None, None)`): runs slice 48 pre-checks (`check_hidden_err` when `!no_db`, `check_workspace_lock_err`, `check_db_family_lock_err`, `check_db_write_authority_err` when `db_exists`, `check_opener_lease_err` when `is_db_sqlite_header`), then slice 44 `conflict::try_write_conflict`, then slice 48 `classify_write_failure`, then `fail(fallback, 7)`.
  - Added `report_read_failure_ex` (with `report_read_failure` delegating `(None, None, None)`): FIFO-safely guards `allow_conflict` (short-circuiting `check_hidden_err` and `!symlink_metadata.is_file()` before opening `beads.db`), runs slice 44 `conflict::try_read_conflict_report`, then falls back to slice 48 `classify_read_failure`.
- **`shell/src/conflict.rt` & `shell/src/conflict/sqlite.rt`**:
  - Exported `try_write_conflict`, `try_read_conflict_report`, and `try_show_seek_divergence`.
  - Preserved slice 48 boundaries: removed sidecar hard-link (`nlink != 1`) from `namespace_cannot_open_path` (`CONFIG_ERROR`), skipped `WalPreflight::InvalidVersion` when WAL checksum is valid on read paths, gated `ENGINE_RECOVERY_REFUSED_MSG` on `!read_only_open`, checked `wal_len <= 32` before `is_dir()` in `diagnose_wal_cert_err`, returned `false` from `is_runtime_schema_incompatible` when any persistent trigger exists, and required `effective_user_version == 19` in `check_schema_page_alias`.
- **`shell/src/dbpath.rt`, `saidlist.rt`, `sifting.rt`, `dbwrite.rt`, `importing.rt`, `lib.rt`**:
  - Wired all 20 rebase sites through `doctordb::report_write_failure_ex` and `doctordb::report_read_failure_ex`, restored `disk_file` / `read_db_name` in `lib.rt::run`, and wired `conflict::try_show_seek_divergence` into slice 36's `damaged.issues_seek` refusal for `db_show_odd_rows_turned`.
- **`shell/src/doctor_writes.rt`**:
  - Applied coordinator hand-fix in `fn run_doctor_undo`: when `req_id == "latest" && !Path::new(".doctor/runs").is_dir()`, report `brerror::internal(b"doctor: no runs found in .doctor/runs/")` before returning the no-workspace refusal (fixes `examined_refuse_undo_missing`).

## Gate results (rebased onto `join-26`)

- `cases`:
  `0 cases of the slice; 0 are answered by br` (`0 captured, each 3 times with equal results; 20658 in all`)
- `spec`:
  `{"verdict": "ADMITTED", "status": 0, "modules": 125, "declarations": 14539, "not_admitted": 0}`
- `build`:
  `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/44-err-conflict/err-cases.txt`:
  `{"verdict": "PASS", "cases": 898, "same": 898, "differ": 0, "answered": 898, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/45-err-jsonl/errors.txt`:
  `{"verdict": "PASS", "cases": 578, "same": 578, "differ": 0, "answered": 578, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/46-err-writes/errors.txt`:
  `{"verdict": "PASS", "cases": 809, "same": 809, "differ": 0, "answered": 809, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/48-err-db/errors.txt`:
  `{"verdict": "PASS", "cases": 1214, "same": 1214, "differ": 0, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`:
  `{"verdict": "PASS", "cases": 6250, "same": 4567, "differ": 1683, "answered": 4198, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 56}`
- `run-all`:
  `20550 of 20658 cases match the original (stderr not compared), and 108 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114`
  `{"verdict": "PASS", "passed": 20550, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20658, "left_out": 0, "stderr": false}`
- `random 1000 7`: N/A — error slices (`43`–`48`) do not have a `slices/SLICE/random.py` (`./lane 44-err-conflict random 1000 7` exited 2 with `error: name a generator, then -- ORIGINAL, then -- PORT`).

## Open

None.
