# Slice 21-damaged — NOTES

## Summary
Round 2 slice addressing **DISC-026** (209 damaged-database / mismatched-sidecar cases in `differences-base.tsv`).

- **DISC-026**: Answered in part — **170 of 209** cases now answered identically to `br` (and individually verified via `./lane 21-damaged diff`). **39** cases remain refused under `DISC-026` (all 39 individually verified to exit 7), plus 1 new case (`damaged_page_both_metadata_nodb_add_json`) in `slices/21-damaged/differences.tsv`.
- **DISC-027**: Answered **3** overlapping cases automatically covered by extra-index `--no-db` and torn WAL certificate support (`sync_flush_db_extended_no_db`, `sync_flush_db_indexed_no_db`, `sync_flush_state_clean_cert_torn`), all 3 verified via `./lane 21-damaged diff`.
- **Total in `slices/21-damaged/answered.txt`**: **173 cases** (170 `DISC-026` + 3 `DISC-027`), 173/173 verified `the same output`.
- **New `damaged_*` cases**: **166 cases** (122 answered by `br`, 44 negative exit-7 checks), covering both sides of `S40.1`–`S40.7` in JSON and text.
- **Wrong versions (`plant`)**: not planted (owner order).
- **`run-all`**: passed (`16232` matched, `1679` refused as agreed, `0` failed, `17911` total).

## Changed existing files and functions

1. `beads_rattle/src/sync.rt`
   - Added `pub fn status_uncovered` (proved `ensures { result ≡ twin.status_page json file.now None it.now }`) for `sync --status` when `issues` is damaged (omits `coverage`, `coverage_drift: false`).
2. `beads_rattle/proofs/Lib.antt`
   - Added `pub mod VectorsDamaged`.
3. `shell/src/store.rt`
   - Extended `pub enum Use` with `List`, `ListFiltered`, `ListText`, `ListTextLabel`, `Comments`, `Search`, `SearchText`, `Cycles`, `Status`, `Flush`, `FlushMeta`, `Add`, `Import`; added `pub(super) fn is_write_use`.
   - Added `struct ReadFrames`, `fn record_at`, `fn is_torn_cert`, `fn is_stale_index`, `fn private_wal_frames`, `fn frames_for`, `fn needs_table`, `fn needs_index`, `pub fn has_links`, `pub fn facts_fixed`.
   - Updated `struct State`, `fn little`, `pub fn opened`, `fn is_legible`, `fn frames` (3-arg signature preserved for `store/inspect.rt`), `fn whole`, `fn free_list`, `fn aged`, `fn state_of`, `pub fn facts`, `pub fn is_ahead`.
4. `shell/src/store/standing.rt`
   - Added `pub fn standing_any` returning `Option<(Standing, bool)>` (uses `state.dirty_count`, allows missing `issues` when `file.is_some()`); preserved `pub fn standing`.
5. `shell/src/store/merge.rt`
   - Updated `fn entries_of` (uses `!super::is_write_use(how)` and skips damaged optional `labels`/`dependencies`/`comments` when `!state.has_*`) and `pub fn source` (skips `own_of(state)` when `!state.has_comments` and guards consistency comparisons with `state.has_labels`/`has_links`/`has_comments`).
6. `shell/src/write.rt`
   - Added `fn file_has_links`, `pub fn is_shut_to_import`, `pub fn locked_for`.
   - Updated `pub fn locked` (delegates to `locked_for` with `Use::Flush` when `is_flush` is true, preserving signature).
7. `shell/src/lib.rt`
   - Updated `fn source`, `fn writing`, `fn standing`, `pub fn run`.
8. `shell/src/saidshow.rt`
   - Updated `pub fn run` (passes `Use::Show`, `Use::Comments`, or `Use::Cycles`).
9. `shell/src/saidlist.rt`
   - Updated `pub fn run` (passes `Use::Ready`, `Use::List`, `Use::ListFiltered`, `Use::ListText`, `Use::ListTextLabel`, `Use::Search`, or `Use::SearchText`).
10. `shell/src/sifting.rt`
    - Updated `pub fn run` (passes `Use::Ready`, `Use::List`, `Use::ListFiltered`, or `Use::Search`).

## Slice files in `slices/21-damaged/`
- `prefix`: `damaged_`
- `answered.txt`: 173 newly answered cases (170 `DISC-026` + 3 `DISC-027`)
- `cases.py`: 166 `damaged_*` cases covering `S40.1`–`S40.7` (positive & negative, JSON & text)
- `differences.tsv`: 1 agreed refusal (`damaged_page_both_metadata_nodb_add_json	DISC-026`)
- `SPEC.md`: clauses `S40.1`–`S40.7` (updating `S13.7.4`, `S13.7.5`, `S13.7.5.1`, `S13.7.6`, `S15.6`)
- `DISCREPANCIES.md`: updated `DISC-026` row
- `vectors.py`: `VectorsDamaged` (4 AnTT equations verifying `Sync.status_page` on uncovered & dirty-covering-index `sync --status` in JSON and text)
- `random.py`: random damaged-database & mismatched-sidecar generator across all 7 families
- `try.py`: `br` oracle probe scratchpad

## Breakdown of the 209 `DISC-026` cases

### Answered (170 of 209 `DISC-026` + 3 `DISC-027` = 173)
- **S40.1 Freelist tolerance**: 21/21 (`add_db_freed_*`, `db_list_freed_*_later`)
- **S40.2 Torn trailing WAL certificate**: 6/6 (`*_cert_torn*`) + 1 `DISC-027` (`sync_flush_state_clean_cert_torn`)
- **S40.3 Extra plain user indexes**: 12/12 (`*_extended*`, `add_db_indexed_no_db`) + 2 `DISC-027` (`sync_flush_db_extended_no_db`, `sync_flush_db_indexed_no_db`)
- **S40.4 Read-only broken WAL header**: 20/20 (`*_wal_{magic,salt,version,right_magic,right_size_100}*`)
- **S40.5 Private WAL snapshot on stale SHM**: 11/11 (`add_db_clean_index_*_no_db`, `add_db_clean_wal_header_index_done_no_db`, `sync_status_db_clean_index_{mark_0,mark_0_none,salt,none_salt,stock}`)
- **S40.6 B-tree cell-content start & `sqlite_master` separators**: 18/18 (`*_odd_begin_{late,empty}`, `*_odd_side_{low,high}`)
- **S40.7 Per-command unused tables/indexes, covering-index fallbacks, `--no-db` metadata, uncovered `sync --status`**: 82 cases (13 unused odd/wide index cases + 69 `page_*` / `schema_root_in_schema` / `rows_and_transition` cases)

### Remaining refused under `DISC-026` (39 from `differences-base.tsv` + 1 new case)
Every remaining case was empirically verified on populated databases (`rich`, `wide`, `merging`) to depend on SQLite/fsqlite's reaction to corrupt indexes/pages or query-plan luck. Frequency in real trackers is **not counted** (count databases failing `PRAGMA integrity_check` in the tables/indexes listed below). What it would take: reproducing fsqlite's exact query-planner choices, silent corruption reads, and silent gate bypasses rather than returning sound tracker data.

1. **Corrupted `sqlite_autoindex_labels_1` values (16 cases)**: `db_list_odd_{label,row,fewer,turned}`, `db_show_odd_{label,row,fewer,turned}`, `db_ready_odd_{label,row,fewer,turned}`, `add_db_odd_{label,row,fewer,turned}` — `br` prints corrupted, missing, or reordered labels from the covering index and writes corrupted labels into `issues.jsonl` on `comments add`.
2. **Corrupted `idx_metadata_key` entries on reads (3 cases)**: `db_list_odd_key`, `db_show_odd_key`, `db_ready_odd_key` — `SELECT value FROM metadata WHERE key = ?` depends on corrupted index lookup.
3. **Corrupted `dependencies` out-of-order rowids (4 cases)**: `db_list_odd_number`, `db_show_odd_number`, `db_ready_odd_number`, `add_db_odd_number` — `dependencies` table rowids are out of order (`[9, 2]`); `add_db_odd_number` writes corrupted dependencies into `issues.jsonl`.
4. **Corrupted partial `issues` indexes on writes (2 cases)**: `add_db_odd_active`, `add_db_odd_ready` — `br` fails with exit 7 on broken page 17/19 during write index updates while exiting 0 when cell count is lowered on `rich`.
5. **Out-of-order `issues` rowids, bad interior separators, swapped leaves (7 cases)**: `db_list_odd_rows_turned`, `db_ready_odd_rows_turned`, `add_db_odd_rows_turned`, `db_list_wide_low`, `add_db_wide_low`, `db_list_wide_high`, `db_list_wide_leaves` — the exact same DBs fail `show` (rowid seek) while succeeding on `list` (full scan).
6. **Broken `idx_comments_issue` on `show` (1 case)**: `db_show_page_comments_issue` — `br` exits 0 and prints the issue without its comments.
7. **Broken `sqlite_autoindex_labels_1` on `show` (1 case)**: `db_show_page_labels_index` — `br` exits 0 and silently drops labels on populated `rich`.
8. **Broken `labels` table on `show`/`search` (2 cases)**: `db_show_page_labels`, `db_search_page_labels` — `br` exits 7 on populated `rich`; only exited 0 on empty `settled`.
9. **Broken `idx_dependencies_depends_on` / `sqlite_autoindex_labels_1` on `comments add` (2 cases)**: `add_db_page_dependencies_on`, `add_db_page_labels_index` — `br` prints `AUTO_FLUSH_FAILED` and skips flushing `issues.jsonl` with exit 0.
10. **`labels` rootpage pointing into `sqlite_master` on import (1 case)**: `db_list_schema_root_in_schema_later` — `br` accidentally scans a `sqlite_master` leaf during `DELETE FROM labels` (fails on `db_list_page_labels_later`).
11. **Both `metadata` and `idx_metadata_key` unreadable under `--no-db` (1 new case in `slices/21-damaged/differences.tsv`)**: `damaged_page_both_metadata_nodb_add_json` — `br`'s fsqlite returns zero rows on corrupt `idx_metadata_key`, silently bypassing even an active `sync_merge_pending_v1` receipt (`p6_merging_pg44_nodb` exited 0 in `br`).

## Gates (last line of each)

- `cases`: `166 cases of the slice; 122 are answered by br` (`[lane 21-damaged cases: exit 0]`)
- `clauses`: `17911 cases, 17911 named by a clause` (`[lane 21-damaged clauses: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 11, "declarations": 442, "not_admitted": 0, "left_to_the_build": [], "only_equations": 4, "stand_in_types": true, "seconds": 1.36, "project": null}` (`[lane 21-damaged spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 21-damaged wait: exit 0]`)
- `run`: `171 of 172 cases match the original (stderr not compared), and 1 are refused as agreed in DISC-026. 17739 others weren't asked` (`[lane 21-damaged run: exit 0]`)
- `run-all`: `16232 of 17911 cases match the original (stderr not compared), and 1679 are refused as agreed ...` / `{"verdict": "PASS", "passed": 16232, "refused_as_agreed": 1679, "failed": 0, "unclear": 0, "pending": 0, "cases": 17911, "left_out": 0, "stderr": false, ...}` (`[lane 21-damaged wait: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 653, "7": 347}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`[lane 21-damaged random: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 320, "0": 680}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`[lane 21-damaged random: exit 0]`)
- Exhaustive `answered.txt` audit: 173/173 matched (`the same output`); 39/39 remaining `DISC-026` cases confirmed refused (`exit 7`); all 12 join-regression cases fixed and individually verified via `./lane 21-damaged diff` (`11/11` `the same output`, `sync_flush_db_bypassed_odd` refused `exit 7` under `DISC-027`).

## OPEN
None.
