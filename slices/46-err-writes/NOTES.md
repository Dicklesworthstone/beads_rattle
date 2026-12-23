# Slice 46-err-writes: Notes

## Scope
- Tree: `trees/46-err-writes/` (copy of `join-21`)
- Target list: `slices/46-err-writes/err-cases.txt` (809 cases, 0 in `errors-varying.tsv`)
- Answered list: `slices/46-err-writes/errors.txt` (**809 of 809** cases)
- Prefix: `errwrite_` (in `slices/46-err-writes/prefix`)
- Not planted (Round 2 / error slices rules).
- Stayed out of `dep`, `comments`, `create`, and `query` modules (slice 49).
- No new modules added; `shell/src/brerror.rt` needed no changes.

## Baseline
- `./lane 46-err-writes build`: `BUILT AND PROVED: bazel build //... exit 0` (54s)
- `./lane 46-err-writes errors @slices/46-err-writes/err-cases.txt`:
  `{"verdict": "PASS", "cases": 809, "same": 0, "differ": 809, "answered": 0, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`

## Changed files and functions
- `shell/src/write.rt`:
  - Added `read_last_touched` returning `(id, Option<actor>)` and routed `last_id` through it.
- `shell/src/dbread.rt`:
  - Added `start_blockers_from_waits` for `blocked_issues_cache` claim-blocker diagnosis.
  - Extended `WritePlan.unportable_active` to retain original-case IDs alongside lowered IDs, active status, and lowered parent targets so dot-notation child skip messages preserve original casing (e.g. `A-1.1`).
- `shell/src/changing.rt`:
  - Added `br` write-error diagnosis matching `br`'s exact check order, messages, hints, JSON context, and exit statuses:
    - Shared helpers: `wisp_export_error`, `resolve_ids_err`, `ascii_upper`, `parse_i32_exact`, `parse_i64_kind`, `parse_usize_digits`, `parse_priority_err`, `format_chrono_out_of_4digit_year`, `check_flexible_date`, `rfc3339_err_reason`, `check_label_error`, `check_comment_error`, `validate_json_serde_err` (`js_bump`, `js_parse_string`, `js_parse_value`), `agent_context_arg_checked`, `ends_in_open_fence`, `parse_acc_list`, `resolve_acc_sel`, `check_acceptance_edits_err`, `start_blockers_live`, `cached_close_blockers_local`, `live_close_blockers_local`, `summarize_skips_local`.
    - Command entry points: `diagnose_update_error`, `emit_close_error`, `diagnose_reopen_error`, `diagnose_defer_error`, `diagnose_undefer_error`, `diagnose_epic_close_error`.
- `shell/src/lib.rt`:
  - Added `err_json_mode`, `enum Wrong { Raw, Br }`, `opened_from_inner`, `opened_from_br`, `opened_br`.
  - Emitted `br`'s stale-schema JSONL-rebuild stderr notice (`br: tracker database was on schema N (this br uses 19); rebuilt it from the JSONL — backup at ...`) in `opened_from_inner` only for slice-46 write commands (`emit_heal = true`; slice-49 `opened_from` callers pass `false`).
  - Updated `named`, `updating`, `closing`, and `reopening` to report errors via `brerror::report` and `changing::diagnose_*` / `changing::emit_close_error`.
- `shell/src/later.rt`:
  - Wired `Wrong::Br` for missing IDs and `changing::diagnose_defer_error` / `changing::diagnose_undefer_error` + `brerror::report`.
- `shell/src/epic.rt`:
  - Wired `changing::diagnose_epic_close_error` + `brerror::report` for `epic close-eligible`.
- `slices/46-err-writes/errors.txt`:
  - Recorded all 809 confirmed-matching cases from `slices/46-err-writes/err-cases.txt`.

## Unmatchable / open cases
- None: all 809 of 809 cases in `slices/46-err-writes/err-cases.txt` match `br` byte for byte.

## Final gate results
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run-all`: `{"verdict": "PASS", "passed": 19889, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20033, "left_out": 0, "stderr": false, ...}` (0 failed)
- `errors @slices/46-err-writes/err-cases.txt`: `{"verdict": "PASS", "cases": 809, "same": 809, "differ": 0, "answered": 809, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`: `{"verdict": "PASS", "cases": 6051, "same": 836, "differ": 5215, "answered": 809, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 49}`
