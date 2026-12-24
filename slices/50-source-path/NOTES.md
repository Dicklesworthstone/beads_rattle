# Notes on slice 50-source-path (`srcpath_`, round 2)

- Not planted (round-2 rule).
- `run-all` is ON.

## Root Cause Analysis

In `br` 0.7.6 (`br-src/src/cli/commands/create.rs:123-140, 908-909`; `src/sync/path.rs:69-90`; `src/cli/commands/update.rs:1921`):
- Every `create` and `create --file` sets `source_repo_path = canonical_source_repo_path(beads_dir)` in `.beads/beads.db`, while omitting `source_repo_path` from `.beads/issues.jsonl` (machine-local, GitHub #528).
- `br q` (`src/cli/commands/q.rs:164`) leaves `source_repo_path: None`.
- `br update --source-repo-path VALUE` updates `source_repo_path` in `.beads/beads.db` (`""` clears to `NULL`, non-empty sets `VALUE`) while omitting it from `.beads/issues.jsonl`.

In the port before slice 50:
1. On normal auto-flushed `create` / `create --file` (`!it.no_flush && !it.no_db && !it.is_dry`), `finished()` in `shell/src/lib.rt` wrote only `.beads/issues.jsonl` (without `source_repo_path`) and did **not** write `.beads/beads.db`. A subsequent `list --json` / `show --json` therefore read `issues.jsonl` (or re-imported it) and omitted `source_repo_path`. This caused all 11 `dbafter setupx_` failures (`setupx_yaml_hex`, `setupx_yaml_oct`, `setupx_yaml_bin`, `setupx_yaml_plus`, `setupx_yaml_double_esc`, `setupx_yaml_single_esc`, `setupx_cfg_priority_text`, `setupx_cfg_type_custom`, `setupx_cfg_hash_bump`, `setupx_cfg_hash_minmax`, `setupx_ws_no_file_create`).
2. On deferred `--no-auto-flush` `create` (`dbwrite_noflush_create_json`), `sqlwrite::apply_deferred_mutation` populated `beads.db` from `created.file` (exported JSONL without `source_repo_path`), losing both newly assigned `source_repo_path` and pre-existing DB `source_repo_path` values.
3. On `update --source-repo-path VALUE` (`altered_upd_repopath_human`), `finished()` likewise wrote only `.beads/issues.jsonl` (where `update.rt` strips `source_repo_path`) without persisting the new `source_repo_path` into `.beads/beads.db`.

## Fix

1. `shell/src/sqlwrite.rt`:
   - Added `collect_existing_source_paths`, `collect_own_comment_dates`, `restore_own_comment_dates`, `apply_source_repo_paths`, `sync_jsonl_receipt`, `apply_deferred_mutation_with_paths`, and `apply_flushed_source_paths`.
   - Fixed `populate_from_jsonl` to populate `closed_at` for terminal (`closed`/`tombstone`) rows via `date_or(date_in("updated_at"), closed_at)` (matching S2.6.5 `push_closed`, eliminating `list --json` refusals on tombstone-bearing DBs such as `lived` and `altered_create_file_tomb`), normalize `external_ref` via `reference_in`, and compute `blocked_issues_cache` via `edge_misc::local_blockers`.
   - `apply_deferred_mutation` delegates to `apply_deferred_mutation_with_paths` so pre-existing DB `source_repo_path` values and SQLite own-comment timestamps are preserved across all deferred mutations.
   - `apply_flushed_source_paths` persists `.beads/beads.db` after auto-flushed `create`, `create --file`, or `update --source-repo-path` (preserving `events`, `gate_results*`, `capacity_*`, `config`, SQLite own-comment timestamps, and untouched rows' `source_repo_path`; updating `source_repo_path` on targeted IDs; and matching `jsonl_content_hash` / `jsonl_row_hashes` to disk `issues.jsonl`).
2. `shell/src/lib.rt`:
   - Updated `folder_here()` to prefer `fs::canonicalize(".")` matching `dunce::canonicalize(parent)`.
   - Added `abbreviate_prefix` (matching `br-src/src/util/id.rs:abbreviate_prefix`), `created_ids_between`, `bootstrap_prefix_for`, `update_source_repo_path`, and `source_path_mutation`.
   - Updated `creating()` bootstrap prefix fallback so an empty `.beads/` without `issues.jsonl` does not synthesize `<name>` from the directory name (matching `br`'s default `"br"` / S17.2 refusal), while empty `issues.jsonl` / `--no-db` uses `abbreviate_prefix(&name)`.
   - Wired `finished()` across all three branches (`no_flush`, `opened.plan`, and plain auto-flush) to pass `target_ids` and `path_update` to `sqlwrite::apply_deferred_mutation_with_paths` / `sqlwrite::apply_flushed_source_paths` for non-`--no-db`, non-`--dry-run` `create`, `create --file`, and `update --source-repo-path`.
   - In `finished()` `opened.plan` branch, run `dbread::plan_flush` on `create --dry-run` / `create --file --dry-run` too (with `shifted_file = None`), matching `br`'s `auto_flush_after_create` when `auto_import_if_stale` left `needs_flush = true`.
   - In `finished()` plain auto-flush branch, skip `.br_history` backup and `issues.jsonl` rewrite when `!it.no_db && opened.had_file && is_same(file, &opened.disk)` (matching `br`'s `ExistingJsonlReplacementWrite::Unchanged` in `try_incremental_auto_flush`, e.g. `update a-1 --source-repo-path ""` when `updated_at` already matches `--now`), while still acquiring the JSONL write lock and updating `beads.db`.
   - In `finished()` deferred branch, ensure every `target_id` of a `path_update` is included in `dirty_ids` even when JSONL bytes are unchanged.

## `dbafter` Survey Across Write Prefixes

- `setupx_` (46 cases): baseline `35 equal, 11 differ` (all 11 missing `source_repo_path` on `create`); after fix **`46 equal, 0 differ`**.
- `rarew_` (183 cases): baseline `183 equal, 0 differ`; after fix **`183 equal, 0 differ`**.
- `srcpath_` (25 cases): **`25 equal, 0 differ`**.
- `envk_` (0 cases in join-21): `0 equal, 0 differ`.
- `setup_` (12 cases): `12 equal, 0 differ`.
- `add_` (2,790 cases, `comments add`): `2366 equal, 424 differ` (`list --json` 170, `show a-1` 128, `config list` 107, `show` 8, `query list` 7, `reads after` 4 — pre-existing `comments add` DB-state differences; only 3 mentioned `source_repo_path`, all `comments add` on aged schema-12 DBs `add_db_aged_lived_path` and `add_db_rich_aged_12_*`).
- `dbwrite_` (124 cases): baseline `114 equal, 10 differ` (including `dbwrite_noflush_create_json` missing `source_repo_path`); after fix `115 equal, 9 differ` (`dbwrite_noflush_create_json` fixed; 0 `source_repo_path` diffs remaining).
- `altered_` (231 cases): after create-only fix `218 equal, 13 differ`; after adding `update --source-repo-path` persistence `219 equal, 12 differ` (`altered_upd_repopath_human` fixed; 0 `source_repo_path` diffs remaining; remaining `altered_create_file_tomb` refusal also fixed by the `populate_from_jsonl` tombstone `closed_at` fix).

## Changed Shared Files and Functions
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsSourcePath` under `-- modules of slice 50: source-path`.
- `shell/src/sqlwrite.rt`: updated `populate_from_jsonl` (`closed_at`, `external_ref`, `local_blockers`) and `apply_deferred_mutation`; added `collect_existing_source_paths`, `collect_own_comment_dates`, `restore_own_comment_dates`, `apply_source_repo_paths`, `sync_jsonl_receipt`, `apply_deferred_mutation_with_paths`, `apply_flushed_source_paths`.
- `shell/src/lib.rt`: updated `folder_here`, `creating`, and `finished`; added `abbreviate_prefix`, `created_ids_between`, `bootstrap_prefix_for`, `update_source_repo_path`, `source_path_mutation`.

## Gate Results
- `cases`: `25 cases of the slice; 25 are answered by br`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 119, "declarations": 13923, "not_admitted": 0, ...}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `{"verdict": "PART", "passed": 25, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 25, "left_out": 20033, "stderr": false}`
- `run-all`: `{"verdict": "PASS", "passed": 19914, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20058, "left_out": 0, "stderr": false}`
- `dbafter srcpath_`: `{"cases": 25, "equal": 25, "differ": 0, "by_place": []}`
- `dbafter setupx_`: `{"cases": 46, "equal": 46, "differ": 0, "by_place": []}`
- `dbafter rarew_`: `{"cases": 183, "equal": 183, "differ": 0, "by_place": []}`
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 1000}, "asked": {}, "differing": [], "refused": 68, "stderr": false}` (all 68 refusals are bare empty `.beads/` without `config.yaml` or `issues.jsonl`, hitting existing S17.2 no-prefix refusal)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 1000}, "asked": {}, "differing": [], "refused": 55, "stderr": false}` (same 55 bare empty `.beads/` S17.2 refusals)

## OPEN
- None.
