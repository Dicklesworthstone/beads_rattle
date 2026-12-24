# Slice 59-review-err-writes: Notes

## Scope
- Tree: `trees/59-review-err-writes/` (copy of `join-27`)
- Adversarial review of error slices `45-err-jsonl` (578 cases) and `46-err-writes` (809 cases)
- Prefix: `reverr_` (in `slices/59-review-err-writes/prefix`)
- Modules modified (no new shell modules; `beads_rattle/src/` untouched; `VectorsRevErr` registered in `beads_rattle/proofs/Lib.antt` via `slices/59-review-err-writes/vectors.py`):
  - `shell/src/brerror.rt`
  - `shell/src/jsonlerr.rt`
  - `shell/src/changing.rt`
  - `shell/src/dbwrite.rt`
  - `shell/src/importing.rt`
  - `shell/src/lib.rt`
  - `shell/src/saidshow.rt`
  - `shell/src/deleting.rt`
  - `shell/src/labels.rt`
- Clauses: `S79.1`–`S79.8` in `slices/59-review-err-writes/SPEC.md`
- Discrepancies: `DISC-159` (1 case left out of `errors.txt`; details below)

## Summary of Findings (Differences Found vs `join-27`)
- **238 new `reverr_` cases** in `slices/59-review-err-writes/cases.py` (0 databases in any bundle; max bundle 3,048 bytes):
  - **232** `exit in (2, 7)` error cases captured into `errors-goldens.json` (`varied: 0`).
  - **6** non-error cases (`5` partial-close `exit 3` `CLOSE_INCOMPLETE` cases + `1` `exit 0` batch-unblock close case) verified by `run` / `run-all`.
- **Total differences found against unmodified `join-27`: 86**
  - **83** error differences in baseline `./lane 59-review-err-writes errors reverr_` (`149/232` same, `83` differ).
  - **3** partial-close `exit 3` failures in baseline `./lane 59-review-err-writes run` (`reverr_close_partial_quiet_human`, `reverr_close_partial_env_toon`, `reverr_close_partial_env_json_quiet`).
- **Resolution**: **85 of 86 fixed** (`231/232` error cases byte-for-byte identical in `slices/59-review-err-writes/errors.txt`, plus `238/238` passing `run`), and **1 documented as `DISC-159`** (`reverr_upd_agent_ctx_yaml_invalid`).

## Bugs Found & Fixed
1. **Missing `AMBIGUOUS_ID` across slices 45 & 46** (`changing.rt`, `lib.rt`, `saidshow.rt`, `deleting.rt`, `labels.rt`):
   - `changing.rt::resolve_ids_err` and `resolve_parent_update` collapsed ambiguous prefix matches into `ISSUE_NOT_FOUND`; `show` (`lib.rt`, `saidshow.rt`) emitted exit-7 port refusals on `Err(0)`.
   - Implemented exact `IdResolver::resolve` (`resolve_one_id_err`, `resolve_ids_err`, `diagnose_show_id_err`) matching `br-src/src/util/id.rs` (`rfind('-')`, `.` base/child split, lexicographic sort, default prefix).
2. **`brerror.rt::push_debug_str` non-ASCII debug escapes**:
   - Missed C1 controls (`U+0080..=U+009F`) and default-ignorable characters (`U+FEFF`). Delegated valid UTF-8 to Rust's `{:?}` and exported `brerror::debug_quote`.
3. **`changing.rt` `--if-unchanged` RFC 3339 reasons & quoting**:
   - Used `brerror::jtext` instead of Rust Debug (`brerror::debug_quote`) and a stub `rfc3339_err_reason` that misclassified trailing input, missing timezone, and missing tz colon (`+0000`).
   - Replaced with `jsonlerr::chrono_rfc3339_err` matching `chrono::DateTime::parse_from_rfc3339` (including `chrono::format::scan::number` `TOO_SHORT` -> `"premature end of input"` when fewer than required digits are present).
4. **`changing.rt` `--agent-context` strict JSON & empty file paths (`@`, `--description-file ""`, `delete --from-file ""`)**:
   - Removed duplicate buggy `JsonScan` (`"invalid unicode escape"`, ignored lone surrogates, broken trailing comma) and delegated to `jsonlerr::validate_strict_json_err`.
   - Fixed `start.join("")` resolving empty paths to the workspace directory (`Is a directory (os error 21)`) instead of `PathBuf::new()` (`No such file or directory (os error 2)`).
5. **`dbwrite.rt::run_flush_only_ex` `err_json` & `--error-policy` validation**:
   - Passed `json` instead of `err_json` to all 18 error/warning calls (breaking `TOON_DEFAULT_FORMAT=toon`), and returned an exit-7 port refusal for invalid `--error-policy`.
   - Fixed to propagate `err_json` everywhere and validate `--error-policy` via `jsonlerr::validate_export_policy_err` (ASCII-lowercased, `VALIDATION_FAILED`).
6. **`importing.rt` `--import-only --no-db` & `--reconcile --dry-run`**:
   - Emitted exit-7 port refusals on broken JSONL and invalid `--orphans` under `--import-only --no-db`, and passed `use_json` + hardcoded `"beads.db"` in `run_reconcile --dry-run`.
   - Fixed to route broken JSONL through `jsonlerr::report_jsonl_err_mode(err_json, ...)` and validate `--orphans` via `jsonlerr::validate_orphan_mode_err` (exact case, `VALIDATION_FAILED`).
7. **`jsonlerr.rt` chrono, serde, and ephemeral flush parity**:
   - Fixed `format_rfc3339_utc` to chrono `SecondsFormat::AutoSi` (3/6/9 fractional digits).
   - Extended post-import datetime checks to `dep.created_at` (`unparseable datetime: ...`) and `comment.created_at` (`invalid comment timestamp for {id}: unparseable datetime: ...`).
   - Added JSON sequence (`[...]`) parsing to `parse_comment_struct` (`struct Comment with 5 elements`) and typed all 44 fields in `parse_issue_line`'s sequence branch.
   - Fixed `parse_str_body(false)` (`ignore_str`) control-character column position (1 column earlier than `parse_str_bytes`, matching `serde_json::read::SliceRead::ignore_str`).
   - Fixed `parse_number_strict` EOF after `.` or `e`/`E` to emit `"EOF while parsing a value"` instead of `"invalid number"`.
   - Fixed `ephemeral_stale_err` to emit `empty_db_export_err(existing_count)` when `db_count == 0 && existing_count > 0` (matching `br-src/src/cli/commands/sync.rs:2547`).
8. **`lib.rt` & `changing.rt` `err_json_mode` and `close` modes (`NOTHING_TO_DO` & `CLOSE_INCOMPLETE`)**:
   - Fixed `lib.rt::err_json_mode` to return `it.err_json` (honoring `--format text` override of `BR_OUTPUT_FORMAT=json`).
   - Fixed `changing.rt::emit_close_error` to emit TOON payload under `TOON_DEFAULT_FORMAT=toon` and suppress structured payload under `@BR_OUTPUT_FORMAT=json close -q`.
   - Fixed `lib.rt::closing` partial close (`CLOSE_INCOMPLETE`, exit 3) to split payload from error envelope under `TOON_DEFAULT_FORMAT=toon`, keep `Error:`/`Hint:` (dropping `Warning:`) under `-q`, and emit only the JSON error envelope under `@BR_OUTPUT_FORMAT=json close -q`.
9. **`changing.rt::diagnose_undefer_error` mixed-batch transition comment**:
   - Removed spurious same-status error on non-deferred issues with `defer_until`, matching `br-src/src/cli/commands/defer.rs:614-621`.
10. **`deleting.rt` & `labels.rt` structured `brerror::report` conversion** (in slice 46 scope, previously all exit-7 port refusals):
    - `delete`: `--from-file` I/O & UTF-8 (`IO_ERROR`), empty IDs (`VALIDATION_FAILED (ids)`), sorted/deduplicated ID resolution (`INVALID_ID`, `AMBIGUOUS_ID`, `ISSUE_NOT_FOUND`), `--no-db` wisp refusal.
    - `label`: `list` missing/ambiguous ID, `add`/`remove` arg count & `-l` validation, invalid/long labels, reversed-argument `ValidationWithHint`, tombstone refusal, >64 labels limit, `rename` invalid old/new labels & `--no-db` wisp refusal.

## Discrepancies (Left Out of `errors.txt`)
- **`DISC-159`** (`reverr_upd_agent_ctx_yaml_invalid`): `br update --agent-context @bad.yaml --json` appends `serde_yml`'s (`unsafe-libyaml`) free-form parser diagnostic after `YAML parse failed for <path>: `, which the port's bounded YAML-to-JSON helper (`DISC-057`) does not reproduce.
  - **`br`** (status 7, stdout): `{"error":{"code":"CONFIG_ERROR","message":"Configuration error: agent-context: YAML parse failed for bad.yaml: did not find expected ',' or ']' at line 2 column 1, while parsing a flow sequence at line 1 column 4","hint":null,"retryable":false,"context":null}}`
  - **`port`** (status 7, stdout): `{"error":{"code":"CONFIG_ERROR","message":"Configuration error: agent-context: YAML parse failed for bad.yaml","hint":null,"retryable":false,"context":null}}`

## Gates (recorded as each completes)
- `./lane 59-review-err-writes build`: `BUILT AND PROVED: bazel build //... exit 0`
- `./lane 59-review-err-writes run`: `238 of 238 cases match the original (stderr not compared). 20749 others weren't asked`
- `./lane 59-review-err-writes errors @slices/45-err-jsonl/errors.txt`: `{"verdict": "PASS", "cases": 578, "same": 578, "differ": 0, "answered": 578, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `./lane 59-review-err-writes errors @slices/46-err-writes/errors.txt`: `{"verdict": "PASS", "cases": 809, "same": 809, "differ": 0, "answered": 809, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `./lane 59-review-err-writes errors @slices/59-review-err-writes/errors.txt`: `{"verdict": "PASS", "cases": 231, "same": 231, "differ": 0, "answered": 231, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `./lane 59-review-err-writes errors all`: `{"verdict": "PASS", "cases": 6515, "same": 3981, "differ": 2534, "answered": 3531, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 56}`
- `./lane 59-review-err-writes run-all`: `{"verdict": "PASS", "passed": 20879, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 20987, "left_out": 0, "stderr": false}`
