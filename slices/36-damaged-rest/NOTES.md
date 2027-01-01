# Notes on slice 36 (`36-damaged-rest`: round 2 — remaining 40 `DISC-026` cases)

## Status
- **Not planted** (owner order: `lane plant` is OFF).
- **All gates passed on join-23 rebase (SLICE 36 READY)**:
  - Rebased onto join-23 (all 7 points in `REBASE.md` applied cleanly across `dbpath.rt`, `labels.rt`, `lib.rt`, `saidlist.rt`, `saidshow.rt`, and `sifting.rt`, preserving join-23's `no_flush`/`apply_config_flags`, `switch_to_route`, `is_db_hidden`, `RULED`, `splice_inherited_json`, and close policy gates).
  - All 40/40 remaining `DISC-026` cases (39 in `differences-base.tsv` + `damaged_page_both_metadata_nodb_add_json` in `slices/21-damaged/differences.tsv`) are answered identically to `br` 0.7.6; `DISC-026` is completely absent from `run-all`'s remaining agreed-refusal list.
  - All 92/92 new `dmgr_*` cases match `br` 0.7.6 (0 failed, 0 refused).
  - `run-all` passes 20,342 / 20,447 (0 failed, 105 pre-existing agreed refusals, 0 regressions).
  - `random 1000 7` and `random 1000 42` both return `PASS` with 0 differing and 0 refused across 2,000 random cases.
- **Slice deliverables**: `prefix`, `answered.txt` (all 40 cases), `cases.py` (92 `dmgr_*` cases), `differences.tsv` (empty — 0 refusals remaining), `SPEC.md` (`S56.1`–`S56.7`), `DISCREPANCIES.md` (`DISC-026` closed), `vectors.py` (`VectorsDamagedRest` — 7 equations, `ADMITTED`), `random.py` (all 11 families), and `pub mod VectorsDamagedRest` in `beads_rattle/proofs/Lib.antt`.

## Root-Cause Analysis & Exact `br` 0.7.6 / `fsqlite 0.4.10` Semantics (All 40 Cases)

All 40 remaining `DISC-026` cases (39 in `differences-base.tsv` + `damaged_page_both_metadata_nodb_add_json` in `slices/21-damaged/differences.tsv`) are faithfully reproduced from the SQLite database pages without fixture shortcuts:

1. **Corrupted `sqlite_autoindex_labels_1` (`S56.1`, 16 cases)**:
   `db_list_odd_{label,row,fewer,turned}`, `db_ready_odd_{label,row,fewer,turned}`, `db_show_odd_{label,row,fewer,turned}`, `add_db_odd_{label,row,fewer,turned}`.
   - Unfiltered `list` (`get_all_list_relation_metadata`, `src/storage/sqlite.rs`): covering scan of `sqlite_autoindex_labels_1` in leaf order (`(idx_issue_id, idx_label)`), never touching `labels`.
   - `ready`, `search`, filtered `list` (`get_labels_for_issues`): scans all cells of `sqlite_autoindex_labels_1` in leaf order, seeks `labels` by `rowid`, and collects `(tbl_issue_id, tbl_label)` in scan order (preserving out-of-order labels on `odd_turned` and duplicate labels on `odd_row`).
   - `show` (`issue_detail_relation_presence` + `get_labels`): probes `sqlite_autoindex_labels_1` via `SeekGE(id)` (`index_seek_prefix`) and seeks `labels` by `rowid` keeping rows with `tbl_issue_id == id`.
   - Incremental write export (`get_issues_for_export` -> `get_labels_for_issues` + `.sort(); .dedup()`): exports sorted/deduplicated table labels reachable via `sqlite_autoindex_labels_1` for dirty issues only.
   - Because `beads_rattle::issues::labels_from` sorts and deduplicates labels, `damaged_rest::patch_json_labels` (for JSON and TOON) and `damaged_rest::patch_show_text_labels` (for plain-text `show`) restore exact scan/seek order and duplicates on rendered output.

2. **Corrupted `idx_metadata_key` on reads (`S56.2`, 3 cases)**:
   `db_list_odd_key`, `db_ready_odd_key`, `db_show_odd_key`.
   - On reads (`list`, `ready`, `show`, `search`, `sync --status`), metadata keys queried via `SELECT value FROM metadata WHERE key = ?` are looked up via `index_seek_prefix` (`LowerBound`) on `idx_metadata_key` + `table_seek(metadata, rowid)` verifying `tbl_key == key`. Non-`--no-db` writes still reject a mismatched `idx_metadata_key` (`add_db_odd_key` exits 7).

3. **Out-of-order `dependencies` rowids (`S56.3`, 4 cases)**:
   `db_list_odd_number`, `db_ready_odd_number`, `db_show_odd_number`, `add_db_odd_number`.
   - Full-scan reads (`list`, `ready`, `show`, `sync --status`) read all leaf rows in order.
   - Write export (`get_dependencies_full_for_issues`) scans `idx_dependencies_issue` and calls `fsqlite-btree-0.4.10` `table_seek(dependencies, rowid)`, dropping rows whose seek returns `NotFound` (`a-2 -> a-3 (related)` at rowid 2 when cell 1 has rowid 9) and failing on `Corrupt`.

4. **Corrupted partial `issues` indexes on writes (`S56.3`, 2 cases)**:
   `add_db_odd_active`, `add_db_odd_ready`.
   - `idx_issues_ready` and `idx_issues_list_active_order` are non-unique partial indexes; when their B-tree pages are whole (`whole()` succeeds), `IdxDelete` on a missing entry is a no-op and `IdxInsert` succeeds on `comments add`, `update`, and `close`. Broken pages (`whole() == None`) still fail.

5. **Out-of-order `issues` rowids, bad interior separators, and swapped leaves (`S56.4`, 7 cases)**:
   `db_list_odd_rows_turned`, `db_ready_odd_rows_turned`, `add_db_odd_rows_turned`, `db_list_wide_low`, `add_db_wide_low`, `db_list_wide_high`, `db_list_wide_leaves`.
   - Full-scan reads (`list`, `ready`, `search`, `sync --status`) walk all leaves in left-to-right order.
   - Point lookups (`show`, `update`, `close`) execute exact `fsqlite-btree-0.4.10/src/cursor.rs` `table_seek` (`binary_search_table_interior`, `search_integer_key_table_leaf` with dense fast path + 3 interpolation probes + binary search, and right-edge successor `DatabaseCorrupt` check), failing on `NotFound` or `Corrupt`.
   - On `comments add` (and `label add`), `Found` updates `updated_at` normally (`add_db_odd_rows_turned` on `a-2`), `NotFound` updates 0 rows so `updated_at` stays unchanged in the exported line (`add_db_wide_low` on `a-20`, `comments add a-1` on `odd_rows_turned`, `comments add a-20` on `wide_leaves`), and `Corrupt` acquires `.br-jsonl-write-<path-hash>.lock` via `write::takes_file` before failing with status 7 (`dmgr_tree_wide_high_add_a21_json`, `update`/`close` on `wide_high`).

6. **Phantom-empty invalid index root pages (`S56.5`, 3 cases)**:
   `db_show_page_comments_issue`, `db_show_page_labels_index`, `damaged_page_both_metadata_nodb_add_json`.
   - In `fsqlite-vdbe-0.4.10/src/engine.rs:17945-17990`, `open_storage_cursor` treats a root page whose page-type byte is non-zero and not in `{0x02, 0x05, 0x0a, 0x0d}` (e.g. `0xff`) as a table cursor, so `Opcode::SeekGE` with an index key returns `TableSeekTarget::NoRows` (0 rows) without parsing the page, whereas `0x00` fails `OpenRead` (exit 7).
   - `show` drops labels on phantom-empty `sqlite_autoindex_labels_1` and drops comments on phantom-empty `idx_comments_issue`; `--no-db` writes see no pending merge on phantom-empty `idx_metadata_key` even when `metadata` is also damaged.

7. **Unreadable `labels` table on `show`/`search`/`ready` (`S56.6`, 2 cases)**:
   `db_show_page_labels`, `db_search_page_labels`.
   - `show` only reads `labels` for requested IDs that have at least one cell in `sqlite_autoindex_labels_1` (succeeds on empty `settled` and on `rich` `show a-2`, fails on `rich` `show a-1`).
   - `search`/`ready`/filtered `list` only call `get_labels_for_issues` when filtering by label (all formats) or when emitting structured non-quiet output (`--json`, `--format toon`) matching at least one issue while `sqlite_autoindex_labels_1` is non-empty; plain-text, quiet, and default CSV `search`/`ready` skip `get_labels_for_issues` and succeed even when `labels` is unreadable (`dmgr_page_labels_rich_search_text`, `dmgr_page_labels_rich_ready_text`), as do empty `settled` and 0-match `search ZZZZ` on `rich`.

8. **`AUTO_FLUSH_FAILED` on `comments add` (`S56.6`, 2 cases)**:
   `add_db_page_labels_index`, `add_db_page_dependencies_on`.
   - Without auto-import, `comments add` commits in SQLite without touching `sqlite_autoindex_labels_1` or `idx_dependencies_depends_on`; `auto_flush_if_enabled` then acquires `.br-jsonl-write-<hash>.lock`, fails with an `AUTO_FLUSH_FAILED` warning without changing `issues.jsonl` or creating `.br_history/`, updates `last-touched`, prints the comment, and exits 0 (both `0xff` and `0x00`). Auto-import still fails with status 7.

9. **`labels.rootpage` aliasing a non-root `sqlite_master` leaf (`S56.7`, 1 case)**:
   `db_list_schema_root_in_schema_later`.
   - When `labels.rootpage` equals a non-root leaf page of `sqlite_master` (valid table B-tree, unique among `sqlite_master` rootpages) and `sqlite_autoindex_labels_1` is empty, `list`/`ready`/`search`/`sync --status` (with or without auto-import), `show` without auto-import, and `--no-db` writes succeed; `show` with auto-import and non-`--no-db` writes fail with status 7.

## Changed Files
- **New**:
  - `shell/src/damaged_rest.rt`: `TableTree`, `TableNode`, `TableSeek`, `IndexTree`, `IndexNode`, `IssuesSeek`, `DamagedRead`, `is_phantom_empty_index`, `table_seek`, `index_seek_prefix`, `lookup_metadata_key`, `metadata_rows_via_index`, `labels_covering`, `labels_via_index_scan`, `labels_for_show`, `show_broken_label_ids`, `labels_for_export`, `dedup_label_rows`, `deps_via_index_seek`, `patch_json_labels`, `patch_show_text_labels`, `json_array_has_items`, `json_list_has_items`, `text_has_items`, `preserve_updated_at`.
  - `slices/36-damaged-rest/{prefix,answered.txt,cases.py,differences.tsv,SPEC.md,DISCREPANCIES.md,vectors.py,random.py,NOTES.md}`.
- **Shared files touched (minimal insertions)**:
  - `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsDamagedRest`.
  - `shell/src/store.rt`: `pub(crate)` on `byte`/`page`/`Pages`; 6 new `State` fields; `whole_schema`, `whole_table_tree`, `whole_index_tree`, `replace_table`, `expected_index_count`; updated `needs_table`, `needs_index`, and `state_of` for `S56.1`–`S56.7`.
  - `shell/src/write.rt`: reject `auto_flush_fail` during auto-import in `locked_for`.
  - `shell/src/dbpath.rt`: propagate `DamagedRead` in `source_named_for` and `read_target_info`; reject `labels_aliases_schema` on `Use::Show` auto-import.
  - `shell/src/lib.rt`: register `pub(crate) mod damaged_rest`, carry `damaged` in `SourceInfo`, add `issues_with_damaged`, wire `auto_flush_fail` in `finished`, wire `issues_seek` in `adding`/`updating`/`closing`/`Show`, wire `show_labels_broken_ids`/`labels_table_broken_nonempty`/`labels_override` on reads.
  - `shell/src/saidshow.rt`: wire `issues_seek`, `show_labels_broken_ids`, and `patch_json_labels`/`patch_show_text_labels`.
  - `shell/src/saidlist.rt`: wire `labels_table_broken_nonempty` and `patch_json_labels`.
  - `shell/src/sifting.rt`: wire `labels_table_broken_nonempty` and `patch_json_labels`.
  - `shell/src/labels.rt`: wire `issues_seek` (`Corrupt` -> fail, `NotFound` -> `preserve_updated_at`).

## Damaged indexes that a command doesn't need (2027-01-01, `S56.8` and `S56.9`, bdr-ps9.1.7)

Each of 55 indexes of a small tracker was damaged, with its first page unreadable (`root`), without its last entry (`gone`) or without its first (`lost`), and `br` and the port ran the same command on a copy
of each. What `br` does follows from how its engine looks things up: it finds the first matching entry by the index's first column, takes only the row number from it, and reads the rest from the table. So an
index counts for a command only if the command searches by it, and for a write only if one of its entries changes.

- **Writes** (23 forms, build `n187`): of 1,265 pairs with an unreadable page 1,124 end as `br`'s, but for times and sizes, and 16 are refused where `br` answers. Of 690 with a missing last entry 624 and 45, with a
  missing first entry 610 and 48. Nearly all of those refused are beside `sqlite_autoindex_issues_1` and `idx_metadata_key`.
- **Reads** (97 forms, build `n181`): of 5,335 pairs with an unreadable page 5,271 answer as `br`, and 53 are refused. Of 3,007 with a missing first entry 2,868 and 128. No answer of these was another than `br`'s.
- **What `br` loses without a word**: where the page of the index that it searches by is unreadable with a type other than 0, it finds nothing and goes on, and `label remove`, `dep remove` and 14 reads say
  that something isn't there which is. The port says that the database is damaged. 16 cases fail for it.
- **A fault of the port itself, until build `n176`**: a write took the rows that an index of `labels` shows for all rows of the table, and deleted the others.

## OPEN
The 16 cases, and the writes beside an index of ids or of `metadata` that lacks an entry: bdr-ps9.1.25.

## Gate Results (join-23 rebase)
- `cases`: `92 cases of the slice; 77 are answered by br` (`92 captured, each 3 times with equal results; 20447 in all`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 33, "declarations": 1778, "not_admitted": 0, "left_to_the_build": [], "only_equations": 7, "stand_in_types": true, "seconds": 1.2, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `92 of 92 cases match the original (stderr not compared). 20355 others weren't asked` (`{"verdict": "PART", "passed": 92, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 92, "left_out": 20355, ...}`)
- `run-all`: `20342 of 20447 cases match the original (stderr not compared), and 105 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 20342, "refused_as_agreed": 105, "failed": 0, "unclear": 0, "pending": 0, "cases": 20447, "left_out": 0, ...}`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 907, "7": 93}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 893, "7": 107}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
