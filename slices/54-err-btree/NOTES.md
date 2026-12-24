# Notes on slice 54-err-btree

- **Tree**: `trees/54-err-btree/` (from join-27)
- **List**: `slices/54-err-btree/err-cases.txt` — 140 cases (all 140 captured in `errors-goldens.json`, 0 in `errors-varying.tsv`).
- **Answered**: **140 of 140** in `slices/54-err-btree/errors.txt` (0 left out).
- **Prefix**: `errbtree_`

## Full taxonomy of the 140 cases (all 140 matched)

1. **Invalid B-tree page type flag** (`failed to parse B-tree page N at header offset M: database disk image is malformed: invalid B-tree page type flag: 0xXX`): **82** (69 JSON no-warn, 7 JSON with pending-merge warning, 6 text no-warn)
2. **Cell pointer outside cell content area** (`cell pointer outside the cell content area: pointers span [min, max], valid range is [ptr_end, usable_len)`): **13** (11 JSON no-warn, 2 JSON with pending-merge warning)
3. **Short read fetching page / committed page** (`short read fetching [committed ]page N: got M of P`): **10** (8 `page N`, 2 `committed page 1`, all JSON with pending-merge warning)
4. **Index refers to missing ordinary table** (`index \`IDX\` refers to missing ordinary table \`TBL\``): **10** (8 JSON + 2 text, all with pending-merge warning)
5. **Non-empty page cell content offset outside page** (`non-empty page cell content offset X starts outside page of Y bytes`): **6** (5 JSON, 1 text)
6. **Cell pointer array overlaps with cell content area** (`cell pointer array overlaps with cell content area: ptr_end=X > content=Y`): **6** (5 JSON, 1 text)
7. **SQLite AUTOINCREMENT sequence overflow** (`Database error: database is full`): **5** (`db_*_lived_far_over`)
8. **Damaged B-tree interior separator causing fallback partial-ID ambiguity** (`AMBIGUOUS_ID`): **3** (`damaged_btree_wide_low_show_json`, `db_show_wide_leaves`, `db_show_wide_low`)
9. **`OpenRead failed: could not open storage cursor on root page N`**: **2** (`add_db_aged_damaged`, `add_db_aged_damaged_later_write`)
10. **Cell extends past usable page size** (`cell extends past usable page size (payload bytes)`): **2** (`db_list_head_reserved`, `db_list_head_reserved_later`, JSON with pending-merge warning)
11. **Table rowid seek missed scan-visible rowid** (`table rowid seek on root N missed scan-visible rowid R on successor page P`): **1** (`db_show_wide_high`)

## Files changed (no new modules; `brerror.rt` unmodified)

- `shell/src/store/merge.rt`: added `is_import_sequence_full` / `imported_into(..., seq_full)` detecting exact `AUTOINCREMENT` `i64::MAX` overflow during comment import (`db_*_lived_far_over`), including when `beads_rattle::fast::read` rejects the JSONL with `Err(0)` (`!comments_fit`).
- `shell/src/store.rt`: ported FrankenSQLite 0.4.10's exact pager short-read (`fsqlite-pager-0.4.10/src/pager.rs:9651,9711`), B-tree page header / cell pointer / cell payload bounds (`fsqlite-btree-0.4.10/src/cell.rs:163,246,296-385,575-625`; matching `cursor.rs:move_to_leftmost_leaf` on `0x05` interior pages), schema index-to-ordinary-table validation (`fsqlite-core-0.4.10/src/compat_persist.rs:898`), zero-byte root `OpenRead` refusal (`fsqlite-vdbe-0.4.10/src/engine.rs:17947,18248`), and interior table `table_seek` successor + `IdResolver` partial-ID fallback (`fsqlite-btree-0.4.10/src/cursor.rs:4025-4065`) in `diagnose_btree_schema_open`, `diagnose_btree_tables`, and `diagnose_show_wide_btree`.
- `shell/src/doctordb.rt`: wired `diagnose_btree_schema_open` (with pending-merge warning on read commands, matching connection-open stage), `diagnose_btree_tables` (without warning, post-open stage and aged-DB `OpenRead` stage, placed before `check_opener_lease_err(name, true)`), and `report_show_read_failure`.
- `shell/src/lib.rt`, `shell/src/saidshow.rt`, `shell/src/saidlist.rt`, `shell/src/sifting.rt`, `shell/src/dbwrite.rt`: wired `damaged_rest` (`issues_seek`, `show_labels_broken_ids`, `labels_table_broken_nonempty`) and `sync --flush-only` `state.is_none()` refusal exits to `doctordb::report_show_read_failure` / `report_read_failure` / `report_write_failure`, and aligned `err_json = is_struct || env_json` in `sifting.rt` / `saidlist.rt`.

## Final gate results

- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/54-err-btree/err-cases.txt`: `{"verdict": "PASS", "cases": 140, "same": 140, "differ": 0, "answered": 140, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/48-err-db/errors.txt`: `{"verdict": "PASS", "cases": 1214, "same": 1214, "differ": 0, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `run-all`: `20641 of 20749 cases match the original (stderr not compared), and 108 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 20641, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20749, "left_out": 0, ...}`)
- `errors all`: `{"verdict": "FAIL", "cases": 6192, "same": 3767, "differ": 2425, "answered": 3421, "answered_differ": 0, "answered_not_captured": 19, "not_captured": 147}` (0 `answered_differ` across all slices; the 19 `answered_not_captured` are pre-existing `errusage_*` entries from slice `43-err-usage`).

## OPEN

None.
