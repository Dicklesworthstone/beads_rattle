# Notes on slice 33, `33-query-text` (round 2, rebased onto join-17)

Status: READY — all specs, proofs, core, shell, 230 slice cases (230/230 matched, 0 refused, 0 failed), all 19,748 port cases (`run-all` PASS: 19,418 matched, 330 refused as agreed, 0 failed, 0 unclear; **DISC-064 cleared**; 3 older DISC-114 cases answered in `answered.txt`), and 2,000 random differential trials (`seed 7`, `seed 42`: 0 differing, 0 refused) pass. **not planted** (Round 2: planting is off).

## Scope

Round 2 slice in `trees/33-query-text/` (rebased onto join-17, which includes slice 23's SQLite writer `sqlwrite.rt` / `dbwrite::run_query_mutate`):
1. **Part 1 (`slices/33-query-text.md`)**: Non-ASCII text-folding part of **DISC-114** for `br query run` (`--status`, `--type`, `--desc-contains`, `--notes-contains`, plus other `query run` options, saved vs CLI overrides, and two-error inputs). Answers 3 older cases in `answered.txt`: `told_q_run_non_ascii_desc`, `told_q_run_non_ascii_notes`, `told_q_run_non_ascii_type`. Rich terminal `@tty` panels/tables remain under DISC-114 for slice 32.
2. **Part 2 (Coordinator addition + join-17 writer unification)**:
   - Covers all 29 options of `br query save` (`--description`/`-d`, `--status`/`-s`, `--type`/`-t`, `--assignee`, `--unassigned`, `--id`, `--label`/`-l`, `--label-any`, `--exclude-label`, `--priority`/`-p`, `--priority-min`, `--priority-max`, `--title-contains`, `--desc-contains`, `--notes-contains`, `--all`/`-a`, `--limit`, `--offset`, `--sort`, `--reverse`/`-r`, `--deferred`, `--overdue`, `--long`, `--pretty`, `--tree`, `--wrap`, `--format`, `--stats`, `--fields`), all 21 stored `SavedFilters` fields in `query run` / `query list`, and CLI `br query run --overdue`.
   - Unified slice 33's `query save` validation and proved `Asking.saved_query_record` directly into slice 23's SQLite writer path (**one `query_save`, not two**: `DbWrite.query_save` delegates to `Asking.is_valid_save_name`, `Asking.is_valid_saved_filters`, `Asking.saved_query_record`, and `Update.clean`; removed the duplicate `Asking.query_save` and slice 23's duplicate `DbWrite.saved_query_value` / `is_valid_saved_filters` / `has_byte`).
   - All 62 previously `DISC-064`-listed `qtext_qsave_*` rows were removed from `differences.tsv` (`differences.tsv` is now empty: 230/230 slice cases answered and matching `br`, 0 refused).
   - Fixed both `REBASE.md` points (`Entry.empty_assignee` made `pub(crate)` and populated in `store/merge.rt` and `dbread.rt`), plus preserved explicit `"assignee": ""` in `sqlwrite::populate_from_jsonl` (`given_text_val`) so `query run --assignee ""` matches `br` after a write.

## What `br` 0.7.6 does (source + `lane ask` findings)

### Part 1: `query run` Unicode case folding & filter edges (`br-src/src/cli/commands/query.rs`, `list.rs`)
- `query run <NAME>` delegates to `list::execute_with_storage` after loading `saved_query:<NAME.trim()>` (Unicode whitespace trim) and merging `SavedFilters` with CLI `ListArgs` (`merge_with_cli`).
- `--status`, `--type`, `--desc-contains`, and `--notes-contains` all fold with Rust `str::to_lowercase()` (Unicode 17.0 `EdgeText.uni_lower`), **NOT** `regex-syntax` `simple_fold`:
  - Byte-length-expanding: `İ` -> `i\u0307` (`--desc-contains i` matches `İ`), `Ⱥ` -> `ⱥ`, `Ⱦ` -> `ⱦ`.
  - Byte-length-shrinking: `K` -> `k` (`-s BLOCKED` matches `blocked`, `-t TASK` matches `task`), `Ɫ` -> `ɫ`.
  - Contextual Greek final sigma: `ΟΣ` -> `ος` (does not match `οσ`), isolated `Σ` -> `σ` (matches `οσ`/`ΣΑ`, not `ος`).
  - No `simple_fold`: `ſ` stays `ſ` (never matches `s`), `µ` stays `µ` (never matches `μ`), `ẞ` -> `ß` (never `ss`).
  - Unicode 17.0 BMP & supplementary: `꟎` -> `꟏`, `𖺠` -> `𖺻`.
- `--title-contains` and `--sort title` (even with client filters, forward and `--reverse`) use SQLite ASCII-only `LIKE` / `COLLATE NOCASE` (`lowered`).
- `--assignee ""` matches only issues whose JSONL line explicitly has `"assignee": ""` (SQLite `WHERE assignee = ''`), not null/absent; non-empty `--assignee` and `--label` match exact UTF-8 bytes case-sensitively.
- `<NAME>`, `--status all`, `--priority`, and JSON/CSV `--fields` trim Unicode whitespace (`\u00a0`, `\u3000`).

### Part 2: `query save` (all 29 options) & `query run --overdue`
- `query save <NAME> [OPTIONS]` opens/auto-imports `beads.db` (failing with exit 7 if `issues.jsonl` is corrupt whether `beads.db` exists or not, and creating an empty DB if `issues.jsonl` is absent), validates `<NAME>` (Unicode-trimmed, non-empty, no `:` or `/`, no existing `saved_query:<name>` key in `config` even if malformed), validates `--priority`, `--sort`, and `--priority-min`/`--priority-max` (`0..=4`; `min > max` allowed), accepts custom/non-ASCII/empty `--status`/`--type` and any `--fields`, persists `SavedQuery` (`name`, optional `description`, `created_at`, and all 21 `SavedFilters` fields via `Asking.saved_query_record`) into `beads.db`'s `config` table under `saved_query:<trimmed_name>`, ignores the 7 output-only options (`--long`, `--pretty`, `--tree`, `--wrap`, `--format` [clap-validated], `--stats`, `--fields`) for storage and own output, renders JSON (`--json` or `BR_OUTPUT_FORMAT=json`), TOON (`BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon`), quiet (`-q`), or sanitized plain text (`clean`, including non-colored `@tty`), and refuses colored `@tty` rich panels under DISC-114.
- `query run --overdue` filters non-terminal issues with `due_at < now`, excludes deferred issues unless `--deferred` or `--all` is set, and always excludes closed/tombstone issues even with `--all`.

## Modified files and functions

- `beads_rattle/specs/Asking.antt` & `beads_rattle/src/asking.rt`:
  - Imported `uni_lower` (`EdgeText`), `only` (`Fields`), `is_text_token` (`Issues`); removed `are_plain` / `all_within` / `is_plain_opt`.
  - Updated `has_terminal_asked` to `uni_lower`; replaced `matches_opt_eq` with `matches_assignee`; added `matches_opt_uni_ci` for `desc_contains` and `notes_contains`; removed non-ASCII refusal checks from `run_with_filters`.
  - Part 6 exports proved `is_valid_save_name`, `is_valid_saved_filters` (validating `sort`, `priority_min`/`priority_max`, and `parse_priorities`), and `saved_query_record` for the single `DbWrite.query_save`.
- `beads_rattle/specs/DbWrite.antt` & `beads_rattle/src/dbwrite.rt`:
  - Unified `query_save` (the ONE `query_save` in core, keeping slice 23's exact signature for `VectorsDbWrite`) to delegate name/filter validation and `(key, value)` serialization to `Asking.is_valid_save_name`, `Asking.is_valid_saved_filters`, and `Asking.saved_query_record`, removing the duplicated `has_byte`, `is_valid_sort`, `opt_u8_le4`, `opt_sort_ok`, `is_valid_saved_filters`, `opt_desc_json`, and `saved_query_value`.
  - Updated `query_text_line` (used by both `query_save` and `query_delete`) to sanitize control characters via `Update.clean` (`push_clean`).
- `beads_rattle/proofs/Invariants.antt`:
  - Removed obsolete `asking-are_plain` and `dbwrite-has_byte`; added `asking-has_bad_name_byte`.
- `beads_rattle/proofs/Lib.antt`:
  - Added `pub mod VectorsQueryText` under `-- modules of slice 33: query-text`.
- `shell/src/store/merge.rt`:
  - Added `ISSUE_ASSIGNEE = 10` and `pub(crate) empty_assignee: bool` on `Entry`, populated in `entries_of` and both branches of `imported`, and emitted `,"assignee":""` in `push_line` when `one.empty_assignee` is true.
- `shell/src/dbread.rt`:
  - Populated `empty_assignee` on both `Entry` constructions (`prepare_write` update and insert branches).
- `shell/src/sqlwrite.rt`:
  - Changed `populate_from_jsonl` `assignee` column from `opt_text_val` to `given_text_val` so explicit `"assignee": ""` is stored as SQL `''` (not `NULL`), matching `br` on subsequent `query run --assignee ""` reads.
- `shell/src/asking.rt`:
  - Passed `has_no_color` into `crate::dbwrite::run_query_mutate`.
- `shell/src/dbwrite.rt`:
  - Updated `run_query_mutate` to refuse colored `@tty` panels (DISC-114), validate and auto-import `issues.jsonl` on both existing stale DBs (`store::compare` + `store::merge::is_importing` + `store::merge::source` + `sqlwrite::populate_from_jsonl`) and missing/replaced/empty/old DBs (failing with exit 7 on corrupt JSONL and creating an empty DB when `issues.jsonl` is absent), and render TOON via `crate::toon::print_plain` when `it.toon` is set.
- `slices/33-query-text/`:
  - `prefix`, `answered.txt` (3 older DISC-114 cases), `differences.tsv` (empty — 0 refused cases), `DISCREPANCIES.md` (empty), `SPEC.md`, `cases.py`, `try.py`, `vectors.py` (215 equations against `Asking.query_run`, `Asking.query_list`, `Asking.saved_query_record`, `DbWrite.query_save`, `Issues.read`, and `Toon.toon`), `random.py` (covers `query run`, `query list`, and valid/invalid `query save` across all 29 options), `NOTES.md`.

## Case counts

- **Total slice 33 cases**: **230** `qtext_*` cases — **230 answered** (190 exit 0, 34 exit 7, 6 exit 2; **0 refused**, **0 failed**) + **3 older cases answered** in `answered.txt`:
  - **Part 1 (`query run` non-ASCII folding, S53.1–S53.5)**: **116** answered `qtext_*` cases + **3** older cases (`told_q_run_non_ascii_desc`, `told_q_run_non_ascii_notes`, `told_q_run_non_ascii_type`).
  - **Part 2 (`query save` all 29 options, `query run` on all 21 stored filter fields, and `query run --overdue`, S53.6–S53.8)**: **114** answered `qtext_*` cases:
    - `qtext_qrun_sv_*`: **26** answered (`query list --json` + `query run` on all 21 stored `SavedFilters` fields individually, combined, and CLI overrides)
    - `qtext_qrun_overdue_*`: **10** answered (CLI `query run --overdue` across JSON, `--deferred`, `--all`, text, CSV, TOON, early clock, merged saved filter, `-q`, `--limit`)
    - `qtext_qsave_flt_*`: **31** answered (30 exit 0 + 1 duplicate `s_desc` exit 7)
    - `qtext_qsave_out_*`: **32** answered (all 7 output-only options, all-29 combined, env JSON/TOON/CSV, quiet, non-colored `@tty`, Unicode-trimmed/sanitized/non-ASCII names, missing DB, missing JSONL)
    - `qtext_qsave_err_*`: **15** answered (12 exit 7 + 3 exit 2: invalid priorities/ranges/bounds/sort, trimmed & malformed duplicates, whitespace-only name, `--no-db`, corrupt `issues.jsonl` with and without `beads.db`, clap usage errors)

## Status of DISC-114 and DISC-064

- **DISC-114 (in part)**:
  - Answered in full: non-ASCII case folding in `query run` (`--status`, `--type`, `--desc-contains`, `--notes-contains`), including `told_q_run_non_ascii_desc`, `told_q_run_non_ascii_notes`, `told_q_run_non_ascii_type`.
  - Left for slice 32: rich terminal (`@tty` without `--no-color`/`NO_COLOR`/`TERM=dumb`) panels/tables for `query list`, `query run`, `query save`, and `query delete` (3 older cases in `slices/14-docs/differences.tsv`: `told_q_list_tty`, `told_q_list_db_tty`, `told_q_run_tty`; interactive TTY count for `query` is not counted — count interactive `@tty` calls to `query list`/`run`/`save`/`delete`).
- **DISC-064**:
  - Cleared across the entire port (0 remaining DISC-064 refusals in `run-all`: slice 14 `told_q_save_*`/`told_q_del_*`, slice 23 `dbwrite_query_*`, and all 78 slice 33 `qtext_qsave_*` cases now answer through the unified SQLite writer path).

## Gates

- `cases`: `230 cases of the slice; 190 are answered by br` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 34, "declarations": 2131, "not_admitted": 0, "left_to_the_build": [], "only_equations": 215, "stand_in_types": true, "seconds": 8.22, "project": null}` (exit 0)
- `plant`: not planted (Round 2)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `230 of 230 cases match the original (stderr not compared). 19518 others weren't asked` (`verdict: PART`, `passed: 230`, `refused_as_agreed: 0`, `failed: 0`, exit 0)
- `run-all`: `19418 of 19748 cases match the original (stderr not compared), and 330 are refused as agreed in DISC-015, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`verdict: PASS`, `passed: 19418`, `refused_as_agreed: 330`, `failed: 0`, `unclear: 0`, exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 579, "7": 421}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 557, "7": 439, "2": 4}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)

## OPEN

- Rich terminal (`@tty` without `--no-color`/`NO_COLOR`/`TERM=dumb`) panels/tables for `query list`, `query run`, `query save`, and `query delete` remain under DISC-114 for slice 32 (not counted: count interactive TTY invocations of `query list`/`run`/`save`/`delete`).
