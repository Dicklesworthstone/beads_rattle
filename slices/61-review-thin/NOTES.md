# Slice 61-review-thin — NOTES

## Status
- **READY**: all 69 thin options in `slices/61-review-thin/thin-options.tsv` reviewed and covered with **382 new `revthin_` cases** (5–8 per option, 334 answered by `br`, 0 varying across 3 capture runs, ~455 KB total in `cases.tsv`, max case 5.5 KB).
- **Base**: `join-31` (`trees/61-review-thin/`).
- **Prefix**: `revthin_` (`slices/61-review-thin/prefix`).
- **Discrepancies opened**: none (`0` new `DISC-*` numbers; `0` refused `revthin_` cases).

## Differences Found vs Unmodified `join-31` (12 Real Port Differences — All 12 Fixed)

Baseline measurement on untouched `join-31` found **12 real port differences** across **4 root-cause bugs** (7 failures in `run` + 5 additional DB-after differences in `dbafter revthin_`, with `revthin_doc_allowrep_preserv_nodb_json` failing both):

1. **`comments list --wrap` ignored `--wrap` in rich TTY mode (1 case in `run`: `revthin_cmts_list_wrap_tty`)** — amends **S52** (`S81.1`):
   - `shell/src/saidshow.rt`: `Flags` / `read_flags` never parsed `--wrap`, and line 479 hardcoded `wrap = false` in `beads_rattle::panels::comments_rich(tty.color_on, tty.width, false, &now, id, &cj)` even though `beads_rattle::panels::comments_rich` already implements wrapping.
   - **Fix**: added `wrap: bool` to `Flags`, parsed `Key::Shown if one.opt.name == "--wrap"`, and passed `flags.wrap` to `comments_rich`.

2. **Rich terminal width vs plain-TTY `COLUMNS` width + `query run` plain-TTY branch (5 cases in `run`: `revthin_cmts_list_wrap_cols50`, `revthin_list_wrap_cols50`, `revthin_ready_wrap_cols50`, `revthin_search_wrap_cols50`, `revthin_qrun_wrap_cols50`)** — amends **S52 / S34.9** (`S81.2`):
   - In `br 0.7.6`, `OutputContext::width()` (`rich_rust::Console::default().width()`) reads the PTY size (`TIOCGWINSZ`, 80 cols) rather than `COLUMNS`, whereas `format::text::terminal_width()` (used by plain-TTY `list`/`ready`/`search`/`query run` and `--tree`/`--pretty` renderers) reads `COLUMNS` first.
   - `shell/src/panels.rt::tty_info` previously used `term_width()` (`COLUMNS`) for rich panels/tables, causing all 5 `@tty @COLUMNS=50` rich cases to render at 50 cols instead of 80. Also `shell/src/asking.rt` (`query run`) lacked the plain-TTY (`is_tty && !quiet`) branch present in `saidlist.rt` and `sifting.rt`.
   - **Fix**: set `tty_info`'s rich `width` to `80` (matching `rich_rust::Console::width()` on PTY), passed `panels::term_width()` (`COLUMNS`-first) explicitly to plain-TTY/`--tree`/`--pretty` formatters in `saidlist.rt`, `sifting.rt`, and `asking.rt`, and added the plain-TTY branch to `asking.rt`.

3. **`init --backend` did not create `.beads/beads.db` with `issue_prefix` (5 cases in `dbafter revthin_`: `revthin_init_backend_text`, `revthin_init_backend_prefix_json`, `revthin_init_backend_toon`, `revthin_init_backend_q`, `revthin_init_backend_tty`)** — amends **S33.1** (`S81.9`):
   - `br init` opens/creates `.beads/beads.db` (schema 19) and stores `config.issue_prefix = <normalized_prefix>`. `shell/src/starting.rt` created only the text files (`metadata.json`, `config.yaml`, `.gitignore`, `issues.jsonl`), leaving no `beads.db`, so follow-up `br config list --json` fell back to `"br"` instead of `"sub"`/`"myp"`.
   - **Fix**: in `shell/src/starting.rt::run`, when `!db_existed`, construct schema-19 `beads.db` via `sqlwrite::db_empty`, set `issue_prefix` via `sqlwrite::db_set_config`, serialize with `sqlwrite::db_to_bytes`, and write atomically to `.beads/beads.db`.

4. **`doctor --repair --allow-repeated-repair --no-db --json` preservation-marker refusal envelope (1 case in `run` & `dbafter`: `revthin_doc_allowrep_preserv_nodb_json`)** — amends **S58.1** (`S81.10`):
   - `shell/src/doctor_writes.rt` returned `DISC_069` (exit 7) for preservation failure markers under `--json`, and `shell/src/examining.rt` stubbed out `.verification-failed.json` inspection with `return Err(())`.
   - In `br 0.7.6` (`br-src/src/cli/commands/doctor.rs:14696-14740`, `3176-3240`, `3627-3665`), `--no-db` cannot be waived by `--allow-repeated-repair` and emits a deterministic `refused_unsafe` (exit 4) JSON envelope embedding the `DoctorReport` (without `engine`), `db.recovery_preservation` check (`preservation_unverified` unsafe anomaly), warnings, and `recovery_audit`.
   - **Fix**: implemented `read_preservation_marker`, `check_recovery_preservation`, and `build_repair_preservation_report` in `shell/src/examining.rt` (also parsing `--allow-repeated-repair` in `DoctorFlags`), and updated `shell/src/doctor_writes.rt::run_doctor_repair` to emit the exact exit-4 `refused_unsafe` JSON envelope for `--no-db` or non-`--allow-repeated-repair` preservation refusals.

### Note on `dbafter revthin_` Remaining 2 Status-Only Entries
- `dbafter revthin_` reports `{"cases": 218, "equal": 216, "differ": 2, "by_place": [["status 7 and 3", 1], ["status 7 and 4", 1]]}` (`exit 0`):
  - `revthin_gate_robot_missing_id`: `status 7 and 3` (`br`'s real exit is `3` `ISSUE_NOT_FOUND`, collapsed to `7` by `legacy/oracle.py`, while the port returns `br`'s real S63 `brerror` exit `3`).
  - `revthin_lrm_label_empty_err`: `status 7 and 4` (`br`'s real exit is `4` `VALIDATION_FAILED`, collapsed to `7` by `legacy/oracle.py`, while the port returns `br`'s real S63 `brerror` exit `4`).
- Both cases pass `run` (`oracle_port.py` normalizes S63 errors to `7` just like `oracle.py`), and both leave the workspace/DB untouched; `0` post-write DB differences remain.

## Varying Cases Left Out
- Zero captured cases varied across 3 capture runs (`382 captured, each 3 times with equal results`).
- Excluded by design (known non-deterministic `br` behavior):
  - `audit record --kind <nonblank>` without `--stdin` (PID-hashed `int-*` ID, `DISC-056`)
  - Post-session `doctor --repair` (PID-hashed `.doctor/runs/<ts>__<6hex>/`, `DISC-138`)
  - Succeeding `doctor --bundle --include-db` (`elapsed_ms`/subprocess capture, `DISC-062`)

## Changed Files & Functions
- `shell/src/saidshow.rt`: `Flags`, `read_flags`, `run` (`is_comments` `--wrap` wiring)
- `shell/src/panels.rt`: `tty_info` (rich width 80 matching `rich_rust::Console::width()`)
- `shell/src/saidlist.rt`: `run` (`panels::term_width()` for plain-TTY / `--tree` / `--pretty`)
- `shell/src/sifting.rt`: `run` (`panels::term_width()` for plain-TTY / `--tree` / `--pretty`)
- `shell/src/asking.rt`: `run` (`Level::More(More::QueryRun)` plain-TTY branch + `term_width()`)
- `shell/src/starting.rt`: `run` (`More::Init` creates `.beads/beads.db` with `issue_prefix`)
- `shell/src/examining.rt`: `json_closing_brace_pos`, `extract_json_str_array`, `read_preservation_marker`, `check_recovery_preservation`, `check_recovery_and_debris`, `DoctorFlags`, `parse_doctor_flags`, `check_late_group`, `RepairPreservationReport`, `build_repair_preservation_report`, `run_flat`
- `shell/src/doctor_writes.rt`: `json_str_list`, `run_doctor_repair`
- `beads_rattle/proofs/Lib.antt`: registered `pub mod VectorsRevThin`
- `slices/61-review-thin/{NOTES.md, SPEC.md, cases.py, vectors.py, random.py}` (new)

## Gates (Final Passing Runs)
- `cases`: `382 cases of the slice; 334 are answered by br`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 33, "declarations": 2337, "not_admitted": 0, "left_to_the_build": [], "only_equations": 6, "stand_in_types": true, "seconds": 2.72, "project": null}` (`5 equations in VectorsRevThin`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `382 of 382 cases match the original (stderr not compared). 21149 others weren't asked`
- `run-all`: `21492 of 21531 cases match the original (stderr not compared), and 35 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` — only the 4 pre-existing `join-31` `syncr_merge_*` failures noted by the joiner (`syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`); 0 failures from slice 61.
- `dbafter revthin_`: `{"cases": 218, "equal": 216, "differ": 2, "by_place": [["status 7 and 3", 1], ["status 7 and 4", 1]]}` (exit 0; 0 DB diffs)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 837, "1": 59, "7": 56, "2": 24, "4": 24}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 823, "2": 25, "7": 60, "1": 68, "4": 24}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], ...}`

## OPEN
- None.
