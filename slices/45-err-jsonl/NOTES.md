# Slice 45-err-jsonl NOTES

## Scope
578 error cases in `slices/45-err-jsonl/err-cases.txt` covering:
- Group A (74): `sync` mode flag validation (`VALIDATION_FAILED`, exit 4)
- Group B (29): `ISSUE_NOT_FOUND` (exit 3) on missing `issues.jsonl` or missing ID
- Group C (~86): `sync --flush-only` errors (conflict markers, `PartialId` parse/UTF-8/dup-ID, stale export, collided export, unimported JSONL, torn WAL warning)
- Group D (120): Preflight (`Preflight checks failed:`, exit 7)
- Group E (~190): `serde_json` parse errors (`Invalid JSON at line N:`), UTF-8 (`IO_ERROR`, exit 8), `unparseable datetime` (exit 7), aged-schema fallback stderr warnings
- Group F (~98): Semantic JSONL import validation (`Validation failed for issue`, dep metadata JSON, comment validation, `dependency.issue_id`, `SelfDependency`, `Duplicate issue id`, `Duplicate external_ref`, `Import semantic verification failed`)
- Group G (3): Pinned JSONL leaf open (`Could not open pinned JSONL leaf <external-path sha256=...>: Permission denied (os error 13)`)

## Changed Files
- `beads_rattle/`: **untouched** (core remains `#![total]`, zero proof weakening).
- `shell/src/brerror.rt`: **untouched** (reused as-is across all 578 cases).
- Added `shell/src/jsonlerr.rt` (`pub mod jsonlerr;` in `shell/src/lib.rt`, zero `Invariants.antt` entries):
  - `is_json_error_mode`, `is_plain_read_level`, `validate_sync_mode_args_err`
  - `abs_jsonl_path`, `pinned_jsonl_open_err`
  - `scan_conflict_markers`, `conflict_markers_err`, `analyze_partial_ids`, `ephemeral_stale_err`
  - `empty_db_export_err`, `stale_export_err`, `collided_export_err`, `unimported_jsonl_err`, `changed_jsonl_export_err`, `noop_hash_mismatch_err`, `noop_hash_missing_err`
  - Exact overflow-free `serde_json` parser (`Issue`, `Dependency`, `Comment`, `PartialId`, strict `Value` with depth limit 127 & `f64` finiteness check via `beads_rattle::edge_num::{is_f64_finite, canon_number}`, iterative `ignore_value`) + `chrono` RFC 3339 parser + `normalize_issue` + `IssueValidator::validate`
  - `diagnose_jsonl` (preflight + direct import), `aged_schema_version`, `emit_aged_schema_warning`, `detect_torn_wal`, `emit_torn_wal_warning`, `is_genuinely_missing`, `text_has_id_loose`, `report_issue_not_found`, `report_read_jsonl_err`, `report_jsonl_err`, `report_jsonl_err_mode`
- Wired shell call sites in:
  - `shell/src/lib.rt` (`pub mod jsonlerr;`, `Asked.json_err`, `Opened.json_err/no_db`, `file_there_at_io`, `opened_from`, `refused`, `adding`, `updating`, `closing`, `linking`, `reopening`, `standing`, `run`)
  - `shell/src/dbpath.rt` (`read_jsonl_for_mode`)
  - `shell/src/importing.rt` (`validate_sync_mode_args_err`, `run_reconcile`)
  - `shell/src/dbwrite.rt` (`run_flush_only`, `run_query_save_delete`)
  - `shell/src/{saidlist,saidshow,sifting,tally,figures,counting,lint,labels,epic,gate,links,tree,coordination,scheduler,auditing,asking}.rt`
- Slice metadata:
  - `slices/45-err-jsonl/prefix`: `errjsonl_`
  - `slices/45-err-jsonl/errors.txt`: all 578 verified cases (578 of 578 of `err-cases.txt`).

## Implementation Notes
- Wave 1 reached 567 of 578 (`differ: 11`).
- Wave 2 resolved all remaining 11 differences:
  1. `dep_metadata_bad_depth_128`, `edgenm_deep_meta_128`: capped strict JSON value nesting at depth 127 (`parse_strict_value(127)`).
  2. `dep_twice_field`, `field_twice`, `field_twice_null`: reported duplicate-field column at closing quote of key (`key_end`) before `:`.
  3. `field_type_agent_context`, `field_type_comments`, `field_type_dependencies`, `field_type_design`: stopped consuming `[`/`{` before reporting `unexpected_type` column.
  4. `add_db_lone_upper_missing`, `add_db_upper_missing`: when DB plan serialized an existing uppercase-ID row causing `beads_rattle::issues::read` `Err(2)` while `opened.disk` is valid, checked `jsonlerr::text_has_id_loose` in `lib.rt::adding` and reported `ISSUE_NOT_FOUND`.
- All `ready`/`blocked` read commands match `legacy/oracle.py` (`WITHOUT_DATABASE`, `--no-db` injected on `br`), using direct import (`use_preflight = false`) via `is_plain_read_level`.

## Gates
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/45-err-jsonl/err-cases.txt`: `{"verdict": "PASS", "cases": 578, "same": 578, "differ": 0, "answered": 578, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`: `{"verdict": "PASS", "cases": 6051, "same": 797, "differ": 5254, "answered": 578, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 49}`
- `run-all`: `{"verdict": "PASS", "passed": 19889, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20033, "left_out": 0, "stderr": false, "port": ["python3", "-I", "legacy/oracle_port.py", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "oracle_port.py": "da502f456f8fbf4f4be9fd7b7df2aad69ec8865df`
- `errors.txt`: 578 of 578 of the list in `errors.txt`.

## OPEN
- None.
