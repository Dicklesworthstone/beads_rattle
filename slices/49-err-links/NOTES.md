# Notes on slice 49-err-links: errors of `dep`, `comments`, `create`, `query`, `capacity`, `count`

Status: READY — **666 of 666** of `slices/49-err-links/err-cases.txt` match `br` 0.7.6 byte-for-byte and are recorded in `slices/49-err-links/errors.txt`. Not planted (plant is off).

## Scope (`slices/49-err-links.md`, `slices/errors-common.md`)

- Prefix: `errlink_` (`slices/49-err-links/prefix`).
- 666 cases in `slices/49-err-links/err-cases.txt` (all 666 deterministic, all 666 in `slices/49-err-links/errors.txt`, 0 left out):
  - `dep add` / `dep remove`: 249 cases (`shell/src/lib.rt`)
  - `comments add`: 199 cases (`shell/src/lib.rt`)
  - `create`: 117 cases (`shell/src/lib.rt`)
  - `dep import`: 26 cases (`shell/src/links.rt`)
  - `query` (`run`, `save`, `delete`): 51 cases (`shell/src/asking.rt`, `shell/src/dbwrite.rt`)
  - `capacity` (`exempt`, `renew`, `revoke`): 14 cases (`shell/src/dbwrite.rt`)
  - `count`: 10 cases (`shell/src/counting.rt`)
- Stayed out of `update`, `close`, `reopen`, `defer` (owned by slice 46).
- No new modules; `shell/src/brerror.rt` used unmodified (all constructors matched `br` 0.7.6 byte-for-byte).

## Key Findings from `br-src` & `errors-goldens.json`

- `should_render_errors_as_json` (`br-src/src/main.rs:2025`):
  - `cli.json || command_requests_robot_json || matches!(command_requested_output_format.or(OutputFormat::from_env()), Some(Json | Toon))`.
  - `-q` does not suppress `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` for errors; `query save` has `command_requested_output_format = None` (unlike `query run` and `dep list`).
- `should_color_human_errors_for_cli` (`br-src/src/main.rs:2065`):
  - `!cli.no_color && !(NO_COLOR non-empty || TERM == "dumb") && io::stderr().is_terminal()`.
- Stale-database export guard (`--no-db` beside wisps, 12 cases across `add`, `create`, `link`, `dep import`):
  - Backs up JSONL via `write::back_up_at` before emitting `BeadsError::Config("Refusing to export stale database that would lose issues.\nDatabase has {db} issues, JSONL has {jsonl} unique issues.\nExport would lose {n} issue(s): {preview}{more}\nHint: Run import first, or use --force to override.")`.
- Aged-schema auto-heal stderr notice (`br-src/src/main.rs:210`, `schema_heal.rs:254`, 43 cases across `add_db_old_*_missing`, `add_db_version_*_missing`, `link_db_version_*`, `unlink_db_version_*`):
  - Emits `br: tracker database was on schema {ver} (this br uses 19); rebuilt it from the JSONL — backup at {beads_dir}/.br_recovery\n` to stderr before reporting the error when `!no_db && state.is_aged && state.olds.is_some()`.
- `edgenm_big_add_fail`: `AUTOINCREMENT` overflow when an existing comment has `id == i64::MAX` -> `brerror::database(b"database is full")`.
- `create_context_bad` / `create_context_bad_no_db`: `changing::agent_context_arg` accepts inline `--agent-context` strings without validating JSON; `diagnose_create_fields` validates inline JSON with `serde_json_err` right after `due_at`/`defer_until` (matching `br-src/src/cli/commands/create.rs:499`) and emits `brerror::config`.
- `dep import` cycle witness (`br-src/src/storage/sqlite.rs:20632`): exact Kosaraju SCC + `find_cycle_graph_path` DFS ordering for `dependency_cycle`.

## Changed Files and Functions

- `shell/src/lib.rt`:
  - `Asked` fields `err_json`, `err_color`, populated via `error_json(line)` and `error_color(line)`.
  - Shared `pub(crate)` error helpers: `error_json`, `error_color`, `report_for`, `report_it`, `aged_schema_version`, `emit_aged_notice`, `report_opened`, `stale_export_error`, `resolve_id_or_err`, `dep_type_or_err` (with Levenshtein `nearest_dep_type` hints), `push_hex_nib`, `push_rust_hex_escape`, `rust_debug_str`, `JScan` / `is_finite_json_number` / `serde_json_err`, `parse_i32_bytes`, `parse_priority_str_or_err`, `parse_priority_filter_or_err`.
  - Command diagnostics and wiring: `diagnose_comment_add` (`adding`), `diagnose_dep_add` / `diagnose_dep_remove` (`linking`), `has_nul` / `is_valid_label_chars` / `clone_named` / `diagnose_create_fields` / `diagnose_create` (`creating`).
- `shell/src/links.rt`:
  - `ImpParser`, `parse_imp_line`, `find_cycle_witness_br`, `diagnose_dep_import`, wired into `run_import` (`Err(0)` and `--no-db` wisp path).
- `shell/src/asking.rt`:
  - `parse_saved_query_filters`, `diagnose_query_run` (matching `saved_query:` prefix in `config` rows, JSON parsing, priority filter, `validate_status_filter`, JSON/TOON `--fields`, sort key, priority bounds), wired into `run` for `More::QueryRun`.
- `shell/src/dbwrite.rt`:
  - `diagnose_query_mutate`, wired into `run_query_mutate` (`query save` and `query delete`).
  - `diagnose_capacity_mutate`, wired into `run_capacity_mutate` (`capacity exempt`, `renew`, `revoke`, including missing/revoked/expired checks).
- `shell/src/counting.rt`:
  - Tracks `by_flags: [bool; 6]` in `br`'s CLI order (`--by`, `--by-status`, `--by-priority`, `--by-type`, `--by-assignee`, `--by-label`), wired into `run_count` `Err(0)`.
- `slices/49-err-links/errors.txt`:
  - All 666 verified `same` case names from `slices/49-err-links/err-cases.txt`.

## Cases Left Out of `errors.txt`

None (666 of 666 of `slices/49-err-links/err-cases.txt` are in `slices/49-err-links/errors.txt`).

## Gates (rebased onto join-25)

### Rebase changes (join-25: slices 46, 45, 43)
- `shell/src/lib.rt` (`linking`, `Err(line)` arm): merged slice 45's `jsonlerr::is_genuinely_missing` / `jsonlerr::report_issue_not_found` with slice 49's `wisp` stale-export guard and `diagnose_dep_add` / `diagnose_dep_remove` in `br-src/src/cli/commands/dep.rs` check order (`dep_add:545`, `dep_remove:711`):
  1. `line == 0 && wisp` (only true when `ask(false).is_ok()`, i.e. all ID/type/metadata/tombstone/cycle checks passed and `--no-db` auto-flush hit a wisp) -> backup + `report_opened` (`stale_export_error`).
  2. `line == 0 && !wisp` -> `diagnose_dep_add` / `diagnose_dep_remove` (checks `id` first, then `target` unless `external:`, then dep type, self-dep, metadata, parent-child, tombstones, cycle / ambiguous remove) via `report_opened` (preserving aged-schema rebuild stderr notices), falling back to slice 45's `jsonlerr::is_genuinely_missing` checks for `id` and `target`.
  3. `line != 0` (or fallback) -> `refused` (which delegates to slice 45's `jsonlerr::report_jsonl_err_mode`).
- `shell/src/dbwrite.rt` (`run_flush_only` / `run_flush_only_ex`): moved `let torn_wal = jsonlerr::detect_torn_wal(no_db);` from `run_flush_only` to the first line of `run_flush_only_ex` (before `let Some(workspace)`) to fix the join-25 build error.

### Gate last lines (post-rebase)
- `cases`:
  `0 cases of the slice; 0 are answered by br` (`0 captured, each 3 times with equal results; 20566 in all`)
- `spec`:
  `{"verdict": "ADMITTED", "status": 0, "modules": 124, "declarations": 14532, "not_admitted": 0, ...}`
- `build`:
  `BUILT AND PROVED: bazel build //... exit 0`
- `run-all`:
  `20418 of 20566 cases match the original (stderr not compared), and 148 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114`
  `{"verdict": "PASS", "passed": 20418, "refused_as_agreed": 148, "failed": 0, "unclear": 0, "pending": 0, "cases": 20566, "left_out": 0, "stderr": false, ...}`
- `errors @slices/49-err-links/err-cases.txt`:
  `{"verdict": "PASS", "cases": 666, "same": 666, "differ": 0, "answered": 666, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`:
  `{"verdict": "FAIL", "cases": 6051, "same": 2832, "differ": 3219, "answered": 2733, "answered_differ": 0, "answered_not_captured": 19, "not_captured": 240}`
  *(Note: `answered_differ: 0` across all 2,733 answered cases of slices 43/45/46/49; the 19 `answered_not_captured` are all slice 43's `errusage_*` cases in `slices/43-err-usage/errors.txt` not yet captured in join-25's `errors-goldens.json`, none in slice 49.)*
- `random 1000 7` / `random 1000 42`:
  No `slices/49-err-links/random.py` (error-formatting slice); both exited 0 (`error: name a generator, then -- ORIGINAL, then -- PORT`).
