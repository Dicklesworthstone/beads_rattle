# Notes on slice 53, `after-doctor` (`afterdoc_`, round 2)

- Not planted (round 2 rules).
- `run-all` is ON.
- Prefix: `afterdoc_`
- Clauses: `S74.1`..`S74.4`
- Discrepancy numbers: none opened (0 differing in `dbafter docw_`, 0 refusals in `afterdoc_`).

## Root Causes Found in `br` 0.7.6

All 47 differing post-doctor read cases in `dbafter docw_` came from startup gates in `br-src/src/main.rs` (`config list`/`config get` and `query list`), not from slice 38's doctor write handlers:

### Group 1 (18 cases): `config list` false answers on unhealable stale schemas
- In `br-src/src/main.rs` (`needs_write_lock` + `supports_read_only_fast_open`), `Commands::Config { List | Get | Set | Delete }` has `needs_write_lock == true` and `supports_read_only_fast_open == false` (`config path` skips this gate).
- When `!no_db` and `.beads/beads.db` exists with a readable SQLite schema below version 19, `br` runs `schema_heal::heal_stale_schema(HealMode::Automatic)` before executing `config list` (including `--project` and `--user`) or `config get`.
- Clean stale schemas (versions 0, 12, and 18 with a clean JSONL audit and present `issues.jsonl`) are rebuilt from JSONL, wiping legacy DB `config` rows (such as `default_priority`), and then served normally.
- Unhealable stale schemas (dirty/unflushed edit, superseded dirty edit, DB row newer than JSONL, orphan relation row, unreadable row payload, missing/duplicate/empty-id `issues.jsonl`, blank legacy `issues.id`, or audit error) cause `br` to refuse with exit 7.
- Confirmed via live `br` probe: malformed SQLite schemas (e.g. `version_0_schema_table_gone`, where an index references a missing table) make `stale_schema_version` return `Err`, bypassing automatic stale-schema heal and falling through to Group 3's pending-merge probe (exit 0 with `sync.auto_flush=false`, `sync.auto_import=false`).

### Group 2 (20 cases): `query list` false refusals on clean schema versions 0, 12, and 18
- `br query list` runs the same `schema_heal::heal_stale_schema(HealMode::Automatic)` preflight before opening the database.
- On clean stale schemas (versions 0, 12, and 18 with a clean JSONL audit and present `issues.jsonl`), `br` rebuilds the DB from JSONL (wiping legacy saved queries) and answers `{"queries":[],"count":0}` / `No saved queries` (exit 0).
- On unhealable stale schemas, `br` falls back to `--no-db`, which `query list` refuses with exit 7.
- On an empty 0-byte `beads.db`, `query list` exits 0 with an empty query list; on a v19 `merging` DB, it serves saved queries from the `config` table; on v20, malformed schema, foreign, or corrupt DBs, it refuses with exit 7.
- Previously, `shell/src/store.rt::aged` returned `None` for v18 (`version >= 13 && !is_v19_deps`) and returned `little(...)` with `olds: None` for v0/v12, causing `store::saved_queries` to return `None` (`UNSURE` exit 7).

### Group 3 (9 cases): `config list` missing `sync.auto_flush=false` and `sync.auto_import=false` on v20 and `merging` DBs
- None of `br`'s doctor commands write `sync.auto_flush` or `sync.auto_import` into the database or config files.
- Instead, in `br-src/src/main.rs` (`PendingMergeStartupDisposition::ReadOnlyNoAutoSync`), `config list` and `config get` call `inspect_pending_sync_merge_for_startup(&db_path)` whenever `!no_db` and `.beads/beads.db` exists.
- Whenever a sync merge is pending (`merging`), the effective schema version is not 19 (including schema v20 or malformed v0), or opening/inspecting the DB errors (foreign file, corrupt header, empty 0-byte file, or unreadable `mode 000`), `br` calls `force_pending_merge_read_only_mode`, which sets `overrides.no_auto_import = Some(true)`, `overrides.no_auto_flush = Some(true)`, and `overrides.read_only_fast_open = true` (skipping startup write locks).
- `overrides.as_layer()` emits `"sync.auto_flush": "false"` and `"sync.auto_import": "false"` in the CLI config layer (overriding project YAML values), while `load_db_layer_without_recovery` still reads valid `config` table rows from readable v20 or `merging` DBs and silently uses an empty DB config layer when the DB is unreadable or has a malformed schema.

## New Files
- `slices/53-after-doctor/prefix` (`afterdoc_`)
- `slices/53-after-doctor/try.py` (68 live `br` 0.7.6 probes across 2 batches)
- `slices/53-after-doctor/cases.py` (91 cases covering Groups 1–3 standalone plus post-doctor states after all 6 doctor write commands)
- `slices/53-after-doctor/differences.tsv` (empty)
- `slices/53-after-doctor/answered.txt` (empty)
- `slices/53-after-doctor/DISCREPANCIES.md` (0 discrepancies)
- `slices/53-after-doctor/SPEC.md` (`S74.1`..`S74.4`)
- `slices/53-after-doctor/vectors.py` (54 equations -> `VectorsAfterDoctor`)
- `slices/53-after-doctor/random.py` (randomized generator across `config list`, `config get`, `config path`, and `query list` over stale, dirty, v20, `merging`, malformed, foreign, corrupt, empty, and unreadable DBs)
- `slices/53-after-doctor/NOTES.md`

## Shared Files and Functions Touched
- `shell/src/doctor_writes.rt`: added `StaleHealCheck`, `db_has_malformed_schema`, and `check_automatic_stale_heal`, reusing slice 38's `read_hdr_user_version`, `read_doctor_db`, `db_schema_is_malformed`, `check_v13_18_migration_refusal`, and `run_stale_audit`.
- `shell/src/setting.rt`: added `cli_pairs_with_sync` and `startup_config_db_gate`; wired both `run_config_list` and `run_config_get` to run `startup_config_db_gate` (automatic stale-schema preflight + pending-merge/non-v19/unreadable read-only sync override), wipe the DB config layer on stale rebuild or malformed schema, and inject `sync.auto_flush=false` / `sync.auto_import=false` via `cli_pairs_with_sync` when forced.
- `shell/src/store.rt`: updated `saved_queries` to return `Some(Vec::new())` when `state.olds.is_some() || state.is_empty_db`.
- `shell/src/lib.rt`: updated `query_source` to run `doctor_writes::check_automatic_stale_heal(db_path, &target.jsonl_path)` before `store::facts` (`Refused` -> exit 7; `RebuiltFromJsonl` -> validates JSONL / lock state and returns `Ok((file, Vec::new()))`; `MigratedInPlace` -> returns `Ok((file, db.config))`).
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsAfterDoctor`.

## Gate Results (All Passed After Final Edit)
- `cases`: `91 cases of the slice; 58 are answered by br` (`91 captured, each 3 times with equal results; 20287 in all`, `exit 0`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 33, "declarations": 2225, "not_admitted": 0, "left_to_the_build": [], "only_equations": 54, "stand_in_types": true, "seconds": 1.66, "project": null}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `91 of 91 cases match the original (stderr not compared). 20196 others weren't asked` (`{"verdict": "PART", "passed": 91, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 91, "left_out": 20196, "stderr": false}`, `exit 0`)
- `dbafter docw_`: `{"cases": 163, "equal": 163, "differ": 0, "by_place": []}` (`exit 0`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 498, "0": 502}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 531, "7": 469}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)
- `run-all`: `20143 of 20287 cases match the original (stderr not compared), and 144 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 20143, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20287, "left_out": 0, "stderr": false}`, `exit 0`)

## OPEN
- None. All gates passed with 0 differing and 0 failures.
