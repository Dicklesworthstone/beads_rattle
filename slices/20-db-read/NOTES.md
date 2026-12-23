# Notes on slice 20-db-read (round 2)

- **Tree**: `trees/20-db-read/`
- **Prefix**: `dbread_` (`slices/20-db-read/prefix`)
- **Modules**: `shell/src/dbread.rt` (new); `VectorsDbRead` (`slices/20-db-read/vectors.py`, exported in `beads_rattle/proofs/Lib.antt`). No edits to `beads_rattle/src/` or core proofs, keeping `#![total]` core untouched and cached in Bazel.
- **Clauses**: `S39.1`–`S39.9` in `slices/20-db-read/SPEC.md` (updating `S13.*` and `S17.7`).
- **Numbers**: `DISC-022` (840 cases in the joined tree: 833 in `differences-base.tsv`, 4 in `slices/09-labels/differences.tsv`, 2 in `slices/12-import/differences.tsv`, 1 in `slices/05-gate/differences.tsv`).
- **Planting**: not planted (owner order: PLANT IS OFF).

## Status

**READY (rebased onto join-13).** Rebased cleanly onto join-13 (round 1 + slices 18, 19, 21, 24, 25, 26, 27, 28, 29, 30, 31 + updated `vectors.py`), resolving all 4 conflict points in `REBASE.md` against newly published Slice 28 (`2e32f3f`, `28-edge-misc`) on top of our join-12 rebase (Slice 21 damaged-database handling and Slice 30 `--db` routing):
- Kept Slice 28's `ahead_text` on `Opened` alongside Slice 20's `disk`, `plan`, and `dummy_id` in both `shell/src/lib.rt:opened()` and `shell/src/links.rt:run_import()`.
- Unified `closing()` in `shell/src/lib.rt` across both 2+ ID partial close (`beads_rattle::edge_misc::issues_close_partial`) and single-ID close:
  - `dbread::has_unportable_open_child` (using `edge_misc::resolve_in_text` so partial/case-folded IDs resolve too) runs before both branches whenever `!it.closing.force`.
  - In the `1 < it.ids.len()` branch, `(waits, use_cache)` comes from `plan.active_waits` when `opened.plan` is `Some` (or `store::cached_waits` otherwise), validating wait rows via `dbread::parse_wait_refs` with live-graph fallback on malformed JSON; `core_no_db = it.no_db && opened.plan.is_none()`; `done.status == 3` locks/backs up against `opened.disk` (when `done.file` is `Some` under `--no-db`) and leaves `issues.jsonl` untouched when `done.file` is `None` (matching `br` on DB partial close); `done.status == 0` flows through `finished()` (`shift_comments` + `plan_flush`).
  - In the single-ID branch, preserved `dbread::close_allowed_by_waits` and `dbread::close_suggest_next_out` alongside Slice 28's `edge_misc::resolve_in_text` for `last-touched` and resolved IDs.
- Also aligned `updating()` (`resolve_in_text` before `has_start_blocker`/`mark_others_closed`/`splice_lines`), `creating()` (wisp create locks `&opened.disk` / `takes_file`), and `shell/src/dbread.rt` (`kept_links` and `prepare_write` orphan cleanup preserve exact lowercase `external:` dependencies via `is_external_exact`, matching Slice 28's `DISC-007` support).
- Removed the 8 `*_db_lived_agreed_new_elsewhere*` `DISC-022` cases already published in `slices/28-edge-misc/answered.txt` from `slices/20-db-read/answered.txt` (zero duplicate ownership across `slices/*/answered.txt`).

All requested gates (`cases`, `spec`, `build`, `run`, `run-all`, `random 1000 7`, `random 1000 42`) pass with exit 0: **838 of 840** `DISC-022` cases answered across the joined port (`830` in `slices/20-db-read/answered.txt` + `8` `*_db_lived_agreed_new_elsewhere*` in `slices/28-edge-misc/answered.txt`), **0 failures across all 19,231 cases** in `run-all`.

## Coverage of `DISC-022` (838 of 840 answered across joined port; 2 remaining refused)

- **Answered (`830` cases in `slices/20-db-read/answered.txt` + `8` `*_db_lived_agreed_new_elsewhere*` already published in `slices/28-edge-misc/answered.txt`, all 838 verified passing in `run-all`)**:
  - **S39.1**: Verified unchecked schema witnesses (`unchecked`), WAL/SHM/certificate states (`clean` without/with header-only/truncated WAL or altered SHM), 0-byte `beads.db` (`empty`, `nothing_wal_gone`), symlinked `-wal` on `sync --status` (`sync_status_state_link_wal`).
  - **S39.2**: Pending merge (`merging`, `merging_old`) on reads, `sync --status`, and `sync --reconcile --dry-run` (writes remain refused).
  - **S39.3**: Duplicate `config` keys (`rich_prefix`, `prefixed_again`) rebuild from `issues.jsonl` when tombstones are preserved; unusable/empty `issue_prefix` in `config` only refuses `show`, `comments`, and non-flush writes when not overridden by `config.yaml`/env; deterministic single `prefix` key (`create_db_prefixed_short_alone_same`).
  - **S39.4**: 4-phase import collision resolution (`ExternalRef`, `Id`, `DisplacedId`, `ContentHash`), `ties_renamed`, alias comment union, monotonic SQLite `AUTOINCREMENT` sequence tracking, and `COALESCE(existing, incoming)` preservation of `source_repo_path`.
  - **S39.5**: Ephemeral (`ephemeral = 1`) and `-wisp-` rows stored in SQLite (`passing`, `passing_by_id`, `lived_passing`) on JSON `list`, `show`, `ready`, `comments`, and `sync --status`/`--flush-only`.
  - **S39.6**: Older schemas v13–v18 with v19 3-column `dependencies` PK (`version_18*`, `head_schema_18`, `*_aged_13`) and header-only WAL without `-shm` (`aged_unindexed*`) verified via full B-tree and 55-index integrity (`is_whole_for_aged`), plus read-only opener-lock fallback on aged databases.
  - **S39.7**: `show` JSONL fallback (`build_issue_details_from_jsonl`) when an older-schema DB cannot be rebuilt (`old_*`, `aged_lived_*`, `aged_waiting_*`, `version_0_dirty`, `version_12_dirty`, `aged_recovery_*`).
  - **S39.8**: `blocked_issues_cache` reads (`ready`, `blocked`), `update` start-blocker checks, `close` blocker checks (plus live open formal/dotted children including omitted non-lowercase DB-only rows), and exact incremental `parent-child` component BFS invalidation for `close --suggest-next`.
  - **S39.9**: DB-backed writes across `comments add`, `update`, `close`, `create`, `dep add`, `dep remove`, `reopen`, `label`, `defer`, `undefer`, `delete`, `q`, and `epic close-eligible`, honoring `child_counters`, `sqlite_sequence.comments`, `close_metadata` (`bypassed_policy == 1` only), and exact two-branch `auto_flush_with_authority` (Branch A incremental in-place/sorted with `jsonl_row_hashes` & retention checks; Branch B full canonical export with pre-lock omission/unimported/receipt guards and post-lock hash & `BackupOnly` data-loss guards).
- **Remaining refused under `DISC-022` (2 cases, not in `answered.txt`)**:
  1. `db_ready_link`: `legacy/oracle.py` injects `--no-db` when running `br ready`, bypassing the symlinked `beads.db`, while running the port without `--no-db` (on the same bundle `br list` exits 7). Cannot be matched without `--no-db` or changing `oracle.py`.
  2. `add_db_version_18_lock_sync_read_write`: schema 18 database with a read-only `.beads/.sync.lock`. `br` commits into SQLite and skips JSONL flush with a warning; the port has no SQLite writer (`DISC-018` / `DISC-020`), matching its schema-0 and schema-12 counterparts (`add_db_version_0_lock_sync_read_write`, `add_db_rich_aged_12_lock_sync_read_write`, both already refused under `DISC-020`).
- **Other slices' `DISC-*` boundaries preserved (0 regressions in `run-all`)**:
  - `DISC-026` (Slice 21): `is_wal_lost(index, wal)` kept refused on non-`--no-db` operations (`sync_status_db_clean_index_{mark_0_none,none_salt,stock}` and `clean_index_{none_salt,stock}` read/write).
  - `DISC-027` (Slice 23): `< 13` carryable unexported aged DBs (`is_below_13_unexported`) and `sync_flush_db_bypassed_odd` (`has_odd_bypass`) kept refused on `sync --status`/`sync --flush-only`.
  - `DISC-059` (Slice 23): `fetched_imp_unchecked` kept refused via `state.is_unchecked` in `importing.rt`.
- **Not counted**: how many real-tracker calls without `--no-db` hit symlinked/corrupt databases, run text/`blocked`/`search`/`dep cycles` on databases containing ephemeral rows, or run writes with an unwritable `.sync.lock` beside schema 18 databases.

## Changed shared files and functions

- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsDbRead`.
- `shell/src/setup.rt`: added `has_configured_prefix()`, `retention_days()`; updated `has_retention()` to delegate to `retention_days().is_some()`.
- `shell/src/store.rt`:
  - `Use`: added `Status`, `Comments`.
  - `State`, `little()`: added `has_dup_config`, `has_bad_prefix`, `is_empty_db`, `is_unchecked`, `is_remade_shm`, `is_below_13_unexported`, `has_odd_bypass`.
  - `FIELDS`: changed `ephemeral` from `Shape::Unset` to `Shape::Flag`; exported `ISSUE_TITLE`, `ISSUE_CREATED_BY`, `ISSUE_EPHEMERAL`, `ISSUE_ID`, `ISSUE_STATUS`, `ISSUE_PATH`, `LINK_TYPE`, `COMMENT_*`, `date_shown`, `issue_shown`, `link_shown`, `line_shown`, `without_space`, `close_fragment`.
  - Added `is_empty_db_file()`, `is_aged_header()`, `is_whole_for_aged()`, `are_tombstones_in()`, `child_counter_of()`, `told_all()`, `told_with()`.
  - Updated `close_fragment()` / `close_shown()` (`bypassed_policy == 1` only; parses `policy_gates_fired`), `aged()` (v13–18 with v19 `dependencies` PK, `check_whole` integrity verification, `metadata` `last_export_time` check, `is_remade_shm`, `is_below_13_unexported`), `state_of()` (0-byte DB, `is_wal_lost` check for non-`Without`/`Schema`, `is_unchecked`, `has_dup_config`, `has_bad_prefix`, `has_odd_bypass`), `prefix()` (allows single `prefix` key and returns `Ok(None)` when `is_replaced || has_dup_config || is_empty_db`), `is_ahead()` (`is_empty_db`, `merging`).
- `shell/src/store/standing.rt`:
  - `standing()`: handled `state.is_empty_db`; allowed `merging` and verified unchecked schemas.
  - `is_settled()`: rejected `is_empty_db` and `has_odd_bypass`; handled `state.is_replaced` and `carried_old` when `!state.is_below_13_unexported`.
  - `reconcile_state()`: allowed `merging` and verified unchecked schemas.
- `shell/src/store/merge.rt`:
  - Exported `Remark`, `Entry`, `Known`, `Numbers`, `Hit`, `places_of`, `entries_of`, `known_of`, `content_hash`, `with_path`, `united`, `stored`, `with_id`, `ties_renamed`, `detect_collision`.
  - Updated `stored()` (`numbers.counter = numbers.counter.max(said.number)` for SQLite `AUTOINCREMENT`), `imported()` (4-phase collision detection with `DisplacedId`, `ties_renamed`, alias comment union, duplicate `external_ref` rejection, `COALESCE(existing, incoming)` on `source_repo_path`), `is_as_alone()` (`!state.merging`), and added `source_with_waits()` (handles `is_empty_db`, `merging`, `allow_waits`, and `allow_passing` via `told_all`).
- `shell/src/write.rt`:
  - `is_shut_to_a_read()`: allowed aged headers to fall back on read-only opener lock (`!store::is_aged_header(name)`).
  - `locked()`: rebuilt `has_dup_config` databases when tombstones are preserved (`is_replaced = true` / `is_renewed`); rejected `has_bad_prefix` only on non-flush writes without a configured prefix override.
- `shell/src/importing.rt`:
  - `run_import_only()`: refused `state.is_unchecked` under `DISC-059` (preserving `fetched_imp_unchecked`).
- `shell/src/dbpath.rt`:
  - `source_named()` / added `source_named_for()`: unified read source resolution returning `crate::SourceInfo` (carrying aged `show` fallback, `has_dup_config` rebuild, `has_bad_prefix` check on `Show | Comments | importing`, `merging` forced `no_import`, `allow_waits`, and `allow_passing` alongside Slice 21's `facts_fixed` / `write::is_shut_to_import` and Slice 30's explicit `--db` / `jsonl_path` paths).
- `shell/src/lib.rt`:
  - Added `pub mod dbread;` and `pub(crate) struct SourceInfo`; delegated `source_for()` to `dbpath::source_named_for()`.
  - `Opened`, `opened()`, `finished()`: integrated `dbread::WritePlan` (preserving Slice 21's `write_use` and Slice 28's `ahead_text`), `disk`, `dummy_id`, `shift_comments`, and `plan_flush` (two-branch `auto_flush`).
  - `updating()`: integrated `dbread::has_start_blocker`, `mark_others_closed`, `splice_lines` (resolving partial/case-folded IDs via `edge_misc::resolve_in_text`).
  - `closing()`: integrated `dbread::has_unportable_open_child`, `plan.active_waits` / `parse_wait_refs` validation, `close_allowed_by_waits`, and `close_suggest_next_out` across both Slice 28's 2+ ID `edge_misc::issues_close_partial` path and single-ID `close`.
  - `creating()`: integrated `dbread::create_input` (`child_counters` sentinel) and locked against `&opened.disk` (or `takes_file` when `!plan.has_disk`) on wisp creates.
  - `standing_of()` / `standing()`: returned `Result<(Standing, bool), bool>` preserving Slice 21's `standing_any` / `status_uncovered` and Slice 30's `name: &str` / `store::db_file`, while handling `is_empty_db`, `is_link_wal`, and `is_aged` (`is_remade_shm` -> `try_to_mend` + `SHUT`; `is_below_13_unexported` carryable -> `DISC-027` refusal; otherwise rebuilt `--no-db` counts).
  - `run()`: called `dbpath::source_named_for()` and wired `dbread::{ready_with_waits, blocked_with_waits, show_jsonl_fallback, list_all_rows, show_all_rows, ready_all_rows, comments_all_rows}`.
- `shell/src/epic.rt`: `run()` — wired `dbread::prepare_write` and `dbread::plan_flush` for `epic close-eligible`.
- `shell/src/quickly.rt`: `run()` — wired `dbread::create_input` and `opened.dummy_id` for `q --parent`.
- `shell/src/links.rt`: `run_import()` — initialized `disk, plan: None, dummy_id: None, ahead_text: None` on `Opened`.

## New files

- `shell/src/dbread.rt` (preserving `external:` links via `is_external_exact` in `kept_links` and `prepare_write`)
- `slices/20-db-read/prefix`
- `slices/20-db-read/cases.py` (52 `dbread_*` cases: 50 answered by `br`, 2 intentional refusals)
- `slices/20-db-read/vectors.py` (`PREFIXES = ("dbread_",)`, `MODULE = "VectorsDbRead"`)
- `slices/20-db-read/answered.txt` (830 `DISC-022` cases; the other 8 `*_db_lived_agreed_new_elsewhere*` `DISC-022` cases are already published in `slices/28-edge-misc/answered.txt`)
- `slices/20-db-read/SPEC.md` (`S39.1`–`S39.9`)
- `slices/20-db-read/DISCREPANCIES.md` (updated `DISC-022` row)
- `slices/20-db-read/random.py` (1,000-case random generator over 42 real SQLite bundles in `legacy/databases/databases.json` with mutated `issues.jsonl` across reads, writes, and `sync`)
- `slices/20-db-read/NOTES.md`

## Open

- None blocking. The 2 remaining `DISC-022` cases (`db_ready_link` and `add_db_version_18_lock_sync_read_write`) stay refused under `DISC-022` for the structural reasons documented above (`oracle.py` `--no-db` injection on `br ready`; no SQLite writer when `.sync.lock` is unwritable).

## Gates (all run on the final rebased join-13 code/binary)

- `cases`: `52 cases of the slice; 50 are answered by br` (`52 captured, each 3 times with equal results; 19231 in all`, `[lane 20-db-read cases: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 111, "declarations": 13044, "not_admitted": 0, ...}` (`123 module(s), 13044 declaration(s) admitted, 0 not, in 115.98 s`, `[lane 20-db-read wait: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 20-db-read wait: exit 0]`)
- `run`: `52 of 52 cases match the original (stderr not compared). 19179 others weren't asked` (`[lane 20-db-read run: exit 0]`)
- `run-all`: `18701 of 19231 cases match the original (stderr not compared), and 530 are refused as agreed ...` (`{"verdict": "PASS", "passed": 18701, "refused_as_agreed": 530, "failed": 0, "unclear": 0, "pending": 0, "cases": 19231, "left_out": 0, ...}`, `[lane 20-db-read wait: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 960, "7": 40}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}` (`[lane 20-db-read wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 956, "7": 44}, "asked": {}, "differing": [], "refused": 2, "refused_cases": [324, 400], ...}` (`[lane 20-db-read wait: exit 0]`)
- `plant spec`, `plant code`, `plant shell`: not planted (owner order: PLANT IS OFF)
