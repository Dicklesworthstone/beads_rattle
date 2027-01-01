# Notes on slice 57, `after-merge` (`aftermerge_`, round 2)

- Not planted (round 2 rules).
- `run-all` is ON.
- Prefix: `aftermerge_`
- Clauses: `S78.1`..`S78.5`. The fifth came on 2027-01-01 with the cases `aftermerge_asked_*`: `query run`, `list --format csv` and
  `search --status tombstone` had been left out of what is said below, and `query run` was refused in every tracker with a tombstone.
- Discrepancy numbers: none opened (0 differing in `dbafter syncr_merge_` and `dbafter syncr_`, 0 refusals in `aftermerge_`).

## Root Causes Found in `br` 0.7.6

1. **DB-backed reads refused tombstones with `closed_at = NULL` (the 4 `dbafter syncr_merge_` failures)**:
   - In `br-src/src/storage/sqlite.rs::apply_sync_merge_atomically` (lines 21758–21778), accepting an external deletion during `br sync --merge --force-jsonl` updates the local DB row to `status = 'tombstone'` and sets `deleted_at`, `deleted_by`, `delete_reason`, `original_type`, and `updated_at`, while leaving `closed_at = NULL`. `br` exports that row to `issues.jsonl` and `beads.base.jsonl` without `"closed_at"`.
   - When `list --json` runs next, `br` sees matching `jsonl_content_hash` and reads directly from `beads.db` (`closed_at: None`), omitting `"closed_at"` on `--status tombstone` and returning `[]` (or remaining open issues) on default `list --json`. (In contrast, `list --no-db` runs `normalize_issue`, which synthesizes `closed_at = Some(updated_at)` on tombstones per S2.6.5.)
   - In the port, `store::issue_shown` omitted `"closed_at"` for SQL `NULL`, while `store::told` / `beads_rattle::record::push_closed` synthesized `"closed_at"` for every terminal status including `"tombstone"`. As a result, `store::is_ahead` reported the DB ahead, `store::merge::source_with_waits` rebuilt synthetic JSONL without `"closed_at"`, and its round-trip check (`told(&text, how)` vs `held.issues`) failed with `None` (`UNSURE`, exit 7) on all 4 external-deletion merge cases (`syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`).
   - Fix: updated `dbread::push_db_fields` to emit `closed_at` on `"tombstone"` only when present (`push_date`) rather than fabricating it; tracked `has_unclosed_tomb` alongside `has_passing` in `store::merge::source_with_waits` -> `dbpath::source_named_for` -> `lib::SourceInfo`, validating with `store::told_all` when `has_passing || has_unclosed_tomb`; routed `Command::List` and `Command::Show` through `dbread::list_all_rows` / `dbread::show_all_rows` when `has_unclosed_tomb` is true so `list --json --status tombstone` and `show --json` also omit `closed_at` identically to `br`; gated `allow_unclosed_tomb` safely for `sifting`, `saidlist`, `saidshow`, and `asking` so commands that would fabricate `closed_at` on tombstones never misreport it.

2. **`sync --merge` left stale `jsonl_row_hashes` in `beads.db`**:
   - `syncrest.rt::run_merge_full` called `sqlwrite::populate_from_jsonl` on `merged_jsonl` (formatted by `serialize_rich_issue_line`), then exported `final_exp.file` via `sqlwrite::export_db_jsonl` (which differs in field ordering for `agent_context` and omits expired tombstones), and updated `jsonl_content_hash` without recomputing `jsonl_row_hashes` from `final_exp.file`.
   - Fix: added `sqlwrite::set_row_hashes_from_jsonl` and called it on `&final_exp.file` in `syncrest.rt::run_merge_full` so `metadata.jsonl_row_hashes` and `jsonl_row_receipt_version` match the published `issues.jsonl`.

## Shared Files and Functions Touched
- `shell/src/sqlwrite.rt`: added `set_row_hashes_from_jsonl`.
- `shell/src/syncrest.rt`: updated `run_merge_full` to call `sqlwrite::set_row_hashes_from_jsonl(&mut db, &final_exp.file)`.
- `shell/src/dbread.rt`: updated `push_db_fields` to use `push_date(out, b"closed_at", parts)` when `status == "tombstone"`.
- `shell/src/store/merge.rt`: updated `source` and `source_with_waits` to detect and gate `has_unclosed_tomb` and validate via `store::told_all`.
- `shell/src/dbpath.rt`: updated `source_named`, `source_named_for`, `read_target_info`, and added `read_target_info_tomb`.
- `shell/src/lib.rt`: added `has_unclosed_tomb` to `SourceInfo`; updated `source_for`, `query_source`, and `run` (`Command::List`, `Command::Show`, `Command::Ready`, `Command::Blocked`, `Command::Comments`, `Command::Cycles`, `Command::Search`).
- `shell/src/sifting.rt`: called `dbpath::read_target_info_tomb` with `allow_unclosed_tomb = !asks_tomb`.
- `shell/src/saidlist.rt`: called `dbpath::read_target_info_tomb` with `allow_unclosed_tomb = !(effective == Format::Csv && asks_tomb)`.
- `shell/src/asking.rt`: passed `allow_unclosed_tomb = true` for `QueryList` and `false` for `QueryRun` to `query_source`.
- `beads_rattle/proofs/Lib.antt`: registered `pub mod VectorsAfterMerge`.

## Gate Results
- `cases`: `3 captured, each 3 times with equal results; 20798 in all` / `49 cases of the slice; 49 are answered by br` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 40, "declarations": 2347, "not_admitted": 0, "left_to_the_build": [], "only_equations": 14, "stand_in_types": true, "seconds": 1.2, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `49 of 49 cases match the original (stderr not compared). 20749 others weren't asked` / `{"verdict": "PART", "passed": 49, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 49, "left_out": 20749, ...}` (exit 0)
- `dbafter syncr_merge_`: `{"cases": 57, "equal": 57, "differ": 0, "by_place": []}` (exit 0) (also `dbafter syncr_`: `158/158`, `0` differ; `dbafter aftermerge_`: `7/7`, `0` differ)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 1000}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 1000}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}` (exit 0)
- `run-all`: `20690 of 20798 cases match the original (stderr not compared), and 108 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` / `{"verdict": "PASS", "passed": 20690, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20798, "left_out": 0, ...}` (exit 0)

## Notes on Fixtures
- `metadata` in `br`'s schema-19 SQLite DDL has no `PRIMARY KEY`/`UNIQUE` constraint on `key`, so test fixtures in `cases.py` and `random.py` update metadata keys via `DELETE FROM metadata WHERE key = ?` + `INSERT INTO metadata (key, value) VALUES (?, ?)` rather than `INSERT OR REPLACE`.
- In `legacy/oracle.py`, passing `"ready"` or `"blocked"` as `args[0]` injects `--no-db` for `br` only; DB-backed `ready`/`blocked` cases therefore place `"--json"` before the subcommand (`["@bundle", "--json", "ready"]`, `["@bundle", "--json", "blocked"]`).

## OPEN
- None.
