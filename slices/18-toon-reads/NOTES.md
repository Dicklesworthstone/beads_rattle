# Notes on slice 18, TOON for remaining reads (`18-toon-reads`, round 2)

## Scope and DISC status (65 remaining cases across 6 DISC numbers + 1 bonus `DISC-024`)

All 31 answered existing cases are listed in `slices/18-toon-reads/answered.txt` (30 from the 6 slice-18 DISC numbers + 1 bonus `DISC-024` case).
None of the 6 DISC numbers are answered in full because every one of them also covers non-TOON cases (32 rich-terminal `@tty`/`display.color` ANSI cases + 3 non-ASCII Unicode case-folding cases in `DISC-114`):

1. **DISC-045** (18 remaining in base -> **answered in part: 10 answered, 8 left**):
   - **Answered (10)**: `treed_list_format_toon`, `treed_list_format_toon_quiet`, `treed_list_env_toon`, `treed_list_env_json`, `treed_list_env_json_text`, `treed_tree_env_json`, `treed_tree_env_toon`, `treed_graph_env_toon`, `treed_graph_env_json`, `treed_import_env_toon`.
   - **Left (8, `@tty` rich-terminal plain text)**: `treed_list_tty`, `treed_list_tty_empty`, `treed_tree_tty_text`, `treed_graph_none_compact_tty`, `treed_graph_all_empty_compact_tty`, `treed_graph_tty_single`, `treed_graph_tty_all`, `treed_import_tty` (require `rich_rust` ANSI panels/trees/styled output).
2. **DISC-048** (10 remaining in base -> **answered in part: 6 answered, 4 left**):
   - **Answered (6)**: `figure_stats_format_toon`, `figure_stats_quiet_format_toon`, `figure_stats_env_toon`, `figure_count_env_toon`, `figure_count_env_tdf_toon`, `figure_stale_env_toon`.
   - **Left (4, `@tty` rich-terminal plain text)**: `figure_stats_tty`, `figure_count_tty`, `figure_count_tty_grouped`, `figure_stale_tty`.
3. **DISC-054** (14 remaining in base -> **answered in part: 11 answered, 3 left**):
   - **Answered (11)**: `swarmed_coord_format_toon`, `swarmed_coord_env_toon`, `swarmed_coord_env_toon_default`, `swarmed_coord_toon_stats`, `swarmed_sched_format_toon`, `swarmed_sched_env_toon`, `swarmed_cap_list_toon`, `swarmed_alog_toon`, `swarmed_asum_toon`, `swarmed_arec_toon`, `swarmed_acoord_toon`.
   - **Left (3, `@tty` rich-terminal plain text)**: `swarmed_cap_list_tty`, `swarmed_alog_tty`, `swarmed_asum_tty`.
4. **DISC-114** (9 remaining in base -> **answered in part: 3 answered, 6 left**):
   - **Answered (3)**: `told_q_list_env_toon`, `told_q_list_db_toon`, `told_q_run_toon_fields`.
   - **Left (6)**: 3 `@tty` rich-terminal cases (`told_q_list_tty`, `told_q_list_db_tty`, `told_q_run_tty`) + 3 non-ASCII Unicode case-folding cases (`told_q_run_non_ascii_desc`, `told_q_run_non_ascii_notes`, `told_q_run_non_ascii_type`, which require Unicode `to_lowercase()` folding in core `asking.rt`).
5. **DISC-035** (9 remaining in base -> **0 existing cases answered here; all 9 remaining are `@tty`/`display.color`**):
   - All 9 TOON cases of `DISC-035` were already answered by slice 16 at the join. The 9 remaining cases (`astext_show_tty*`, `astext_show_disp_color_*`, `astext_comments_tty*`, `astext_cycles_tty*`) are colored/rich terminal output.
   - **Additional TOON gap fixed**: `show --format toon` / `BR_OUTPUT_FORMAT=toon show` with **no issue IDs** (reading `.beads/last-touched`) now emits TOON (and `--stats`) in `shell/src/saidshow.rt` instead of failing in `shell::run` (covered by `toonr_show_noid_*`).
6. **DISC-037** (5 remaining in base -> **0 existing cases answered here; all 5 remaining are `@tty`**):
   - All 4 TOON cases of `DISC-037` were already answered by slice 16 at the join. The 5 remaining cases (`aslist_tty_*`) are rich terminal output.
   - **Additional TOON / env-JSON gap fixed**: `list`, `search`, `ready`, and `blocked` with slice-03 options (`--fields`, `--priority`, `--assignee`, `--sort`, `--offset`, `--reverse`, `--deferred`, `--overdue`, `--parent`, `--epic`, `--brief`, `--title-contains`, etc.) now support `--format toon`, `--stats`, `BR_OUTPUT_FORMAT` (`toon`/`json`), and `TOON_DEFAULT_FORMAT` in `shell/src/sifting.rt` and `shell/src/saidlist.rt` (also answering bonus `DISC-024` case `aslist_env_list_json_fields`, plus `toonr_list_*`, `toonr_search_*`, `toonr_ready_*`, `toonr_blocked_*`).

## Source & probe findings (`br 0.7.6`)

Verified across `br-src/src/cli/commands/{dep,graph,stats,count,stale,coordination,scheduler,capacity,audit,query,show,list,search,ready,blocked}.rs` and 49 live `br` probes (`slices/18-toon-reads/try.py` via `./lane 18-toon-reads ask`):

- **Single TOON encoder reused**: Zero new core functions or TOON encoders written. All commands delegate to slice 16's `shell/src/toon.rt` (`toon::env_format`, `toon::env_stats`, `toon::print`, `toon::print_plain`, `toon::print_list`), backed by proved `beads_rattle::toon::{toon, toon_list, stats}`.
- **Commands using `toon::print(&out, has_stats)`** (support `--format toon`, `--stats`, `TOON_STATS`, and `resolve_output_format[_basic]_with_outer_mode` where `BR_OUTPUT_FORMAT=json` without `-q` overrides `--format toon` and `--format text`, explicit `--format toon` overrides `-q`, explicit `--format text` overrides `BR_OUTPUT_FORMAT=toon`, and TOON/JSON suppress terminal colors on `@tty`):
  - `dep list`, `stats`/`status`, `coordination status`, `scheduler`, no-ID `show`, `list`/`search`/`ready`/`blocked` with slice-03 options, `query run`.
  - Streamed list rule: `list` (including slice-03 options) and `query run` use `toon::print_list(&out)` iff `fields.is_none() && !has_stats && !toon::env_stats()`, and `toon::print(&out, has_stats)` otherwise (including `--fields` and `--stats`).
- **Commands using `toon::print_plain(&out)`** (no `--stats`, `TOON_STATS` ignored, `-q` suppresses env JSON/TOON):
  - `dep tree` (env JSON/TOON beat `--format mermaid`; `--format toon` is not a TOON flag and prints plain text).
  - `graph` (precedence: `-q` without `--json` > `--dot` > env JSON/TOON > `--compact` > text).
  - `dep import` (writes `.beads/issues.jsonl` and encodes JSON import result via `finished()`).
  - `count`, `stale`, `capacity exemptions`, `audit log`, `audit summary`, `audit record --stdin` (still writes `.beads/interactions.jsonl`), `audit coordination --stdin`, `query list`.

## Changed files and functions

### Existing files edited in place
- `shell/src/links.rt`: removed local `format_in_env`/`env_format`; updated `run_list` (uses `toon::env_format` / `toon::print`, captures `--stats`, fixes `BR_OUTPUT_FORMAT=json` precedence, suppresses `@tty` colors in JSON/TOON) and `run_import` (passes `it.json || it.toon` to `dep_import`, removes `setup::is_in_another_format()` refusal, delegates TOON printing to `finished()`).
- `shell/src/tree.rt`: updated `run_tree` and `run_graph` to use `it.json` / `it.toon` from `asked(line)` and `toon::print_plain(&out)` (preserving `--dot` > JSON/TOON > `--compact` on `graph` and JSON/TOON > `--format mermaid` on `dep tree`).
- `shell/src/figures.rt`: removed local `EnvFormat`/`parse_env_format`/`env_format`; updated `run` to use `toon::env_format`, capture `--stats`, replace `OutputMode::RefuseToon` with `OutputMode::Toon`, pass `is_json || is_toon` to `stats`, and call `toon::print(&out, has_stats)`.
- `shell/src/counting.rt`: updated `choose_mode`, `run_count`, and `run_stale` to use `toon::env_format`, replace `OutputMode::RefuseToon` with `OutputMode::Toon`, pass `is_json || is_toon` to `count`/`stale`, and call `toon::print_plain(&out)`.
- `shell/src/coordination.rt`: removed local `env_format_kind`/`format_var`; fixed `format_mode` to use `toon::env_format()`, honor `outer_json` (`BR_OUTPUT_FORMAT=json` without `-q`) over `--format`, and return `has_stats` as a 4th tuple element; updated `run` to call `toon::print(&out, has_stats)`.
- `shell/src/scheduler.rt`: updated `run` to unpack `has_stats` from `coordination::format_mode` and call `toon::print(&out, has_stats)`.
- `shell/src/auditing.rt`: updated `mode_no_format` to use `toon::env_format()`; updated `run_cap_exemptions`, `run_audit_log`, `run_audit_summary` to call `toon::print_plain(&out)` when `is_toon` (keeping `is_rich` refusal); updated `run_audit_record` and `run_audit_coord` to remove `is_toon` refusals, pass `is_json || is_toon` to core, and call `toon::print_plain(...)`.
- `shell/src/asking.rt`: replaced `env_format_one`/`env_format` with `toon::env_format()`; updated `parse_run_args` (`#[unconfined] #[partial]`) to return `has_stats` separately and use `toon::env_stats()`; updated `run` (`More::QueryList` uses `toon::print_plain`; `More::QueryRun` passes `args.mode = 2` for TOON and prints via `toon::print_list` when `fields.is_none() && !has_stats && !toon::env_stats()` else `toon::print(&out, has_stats)`, removing the `--format toon --fields` refusal).
- `shell/src/saidshow.rt`: delegated `env_format` to `toon::env_format()`; added `stats` to `Flags`/`read_flags`; kept no-ID `show` (`is_show && line.words.len() == 0`) inside `run` when `mode == Mode::Toon` so `.beads/last-touched` is resolved and printed via `toon::print(&out, flags.stats)`.
- `shell/src/saidlist.rt`: in `run`, forwarded `effective == Format::Json && fields.is_some()` (`return None`) to `sifting::run` instead of refusing.
- `shell/src/sifting.rt`: in `run`, captured `--stats`, resolved `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT`/`--format toon` via `toon::env_format()`, passed `is_json || is_toon` to `list`/`search`/`blocked`, and printed TOON via `toon::print_list` (for `Level::List` without `--fields`/`--stats`/`TOON_STATS`) or `toon::print(&out, has_stats)`.
- `beads_rattle/proofs/Lib.antt`: registered `pub mod VectorsToonReads` under `-- modules of slice 18: toon-reads`.

### New files added in `slices/18-toon-reads/`
- `slices/18-toon-reads/answered.txt` (31 answered existing cases)
- `slices/18-toon-reads/cases.py` (86 `toonr_*` cases across `S37.1`–`S37.5`)
- `slices/18-toon-reads/SPEC.md` (`S37.1`–`S37.5`)
- `slices/18-toon-reads/vectors.py` (`VectorsToonReads`, 70 AnTT equations, all 70 `ADMITTED`)
- `slices/18-toon-reads/random.py` (random TOON generator across all 13 slice-18 command groups)
- `slices/18-toon-reads/differences.tsv` (empty)
- `slices/18-toon-reads/DISCREPANCIES.md` (empty)
- `slices/18-toon-reads/try.py` (49-case probe scratchpad)

## OPEN

- None. (The coordinator resolved the round-1 `vectors.py` blocker so `spec`, `build`, `run`, `diff`, and `random` all pass.)

## Gates

- `cases` (exit 0): `86 cases of the slice; 85 are answered by br`
- `clauses` (exit 0): `17831 cases, 17831 named by a clause`
- `spec` (exit 0): `{"verdict": "ADMITTED", "status": 0, "modules": 38, "declarations": 2192, "not_admitted": 0, "left_to_the_build": [], "only_equations": 70, "stand_in_types": true, "seconds": 1.09, "project": null}`
- `build` (exit 0): `BUILT AND PROVED: bazel build //... exit 0`
- `run` (exit 0): `86 of 86 cases match the original (stderr not compared). 17745 others weren't asked`
- `diff` on all 31 `answered.txt` cases + 11 `--stats` cases (exit 0): all 31 answered cases match `br` (`ANSWERED_FAILS=0`) and all 11 `--stats` cases emit `[stats] JSON: X chars, TOON: Y chars (Z% savings)` on stderr matching `br`.
- `random 1000 7` (exit 0): `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 629, "7": 371}, "asked": {}, "differing": [], "refused": 5, "refused_cases": [0, 125, 516, 628, 986], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}`
- `random 1000 42` (exit 0): `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 386, "0": 614}, "asked": {}, "differing": [], "refused": 2, "refused_cases": [127, 202], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}`
