# Slice 31-toon-start Notes (Round 2)

## Scope & Goal
- Round 2 slice `31-toon-start` in `trees/31-toon-start/`.
- Answer all of **DISC-063** as `br` 0.7.6 answers it:
  - `init`, `history` (`list`, `diff`, `restore`, `prune`), and `agents` when:
    - `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` asks for TOON (`init`/`history` without `--json` or `-q`; `agents` falls through to plain text under TOON), or
    - stdout is a terminal (`OutputMode::Rich`: `rich_rust 0.2.3` panels, tables, and styled lines) without `--json`, `-q`, `--no-color`, non-empty `NO_COLOR`, or `TERM=dumb` (ASCII case-insensitive).
  - Note: verified in `br-src/src/cli/mod.rs` that none of `InitArgs`, `HistoryArgs`, `AgentsArgs` defines a `--format` option (clap rejects `--format` with exit 2 on all three commands; port already matches).
- Prefix: `toons_` (`slices/31-toon-start/prefix`).
- New modules: `ToonStart` (`beads_rattle/specs/ToonStart.antt`), `ProofsToonStart` (`beads_rattle/proofs/ProofsToonStart.antt`), `VectorsToonStart` (`beads_rattle/proofs/VectorsToonStart.antt`), `toon_start` (`beads_rattle/src/toon_start.rt`).
- Clauses: `S50.1`..`S50.4` + updated `S33.3`, `S33.5`..`S33.8`, `S33.10` in `slices/31-toon-start/SPEC.md`.
- Planting: **not planted** (Steps 6 and 9 off in Round 2 by owner order).

## Status of DISC-063
- **Code & Proofs**: All 12 `DISC-063` cases are answered in full (0 refusals in `slices/31-toon-start/differences.tsv`, 0 new discrepancies in `slices/31-toon-start/DISCREPANCIES.md`, all 12 listed in `slices/31-toon-start/answered.txt`):
  1. `started_init_fmt_toon` — **PASS** (`diff`: the same output)
  2. `started_init_toon_default` — **PASS** (`diff`: the same output)
  3. `started_init_tty` — **PASS** (`diff`: the same output)
  4. `started_hist_list_toon` — **PASS** (`diff`: the same output)
  5. `started_hist_list_tty` — **PASS**
  6. `started_hist_diff_toon` — **PASS**
  7. `started_hist_diff_tty` — **PASS**
  8. `started_hist_restore_toon` — **PASS**
  9. `started_hist_restore_tty` — **PASS**
  10. `started_hist_prune_toon` — **PASS**
  11. `started_hist_prune_tty` — **PASS**
  12. `started_agents_tty` — **PASS**
  All 12 of 12 `DISC-063` cases pass `run-all` byte-for-byte. `DISC-063` is answered in full (0 cases left).
- **Differential fuzzing (`br` 0.7.6 vs port)**: `2,000 / 2,000` passed (`random 1000 7`: 1000/1000, 0 differing, 0 refused; `random 1000 42`: 1000/1000, 0 differing, 0 refused), covering `init`, `history` (`list`, `diff`, `restore`, `prune`), and `agents` (all Rich panels, tables, inline outputs, `TERM=unknown`, `TERM= dumb `, `NO_COLOR=`, `BR_OUTPUT_FORMAT=toon|plain|text`, `TOON_DEFAULT_FORMAT=toon`).

## Key Findings from `br-src` 0.7.6, `rich_rust 0.2.3`, and `unicode-width 0.2.2`
- Only 9 ANSI SGR styles (`0..=8`) are emitted across `init`, `history`, and `agents`: plain, bold (`1`), dim (`2`), italic (`3`), bold+italic (`1;3`), cyan (`36`), bright_black (`90`), bold+green (`1;32`), bold+yellow (`1;33`), reset (`0`).
- `TERM=unknown` / `TERM=UNKNOWN` / `TERM=" dumb "` (trimmed ASCII lowercase `"unknown"` or `"dumb"`): `OutputContext` selects `OutputMode::Rich`, while `rich_rust::terminal::detect_color_system` returns `None`, so `br` renders the full Rich box/table layout with zero ANSI SGR codes (`is_rich_colored()`).
- `BR_OUTPUT_FORMAT=plain` or `text` on a TTY still renders `OutputMode::Rich`. Empty `NO_COLOR=` does not disable Rich.
- `Panel` padding `(1, 1)` collapses when `max_content_width <= 78` (at 77 -> `(1, 0)`, at 78 -> `(0, 0)`, at `> 78` -> `(1, 1)` with hard truncation at 76 cells using `UnicodeWidthChar::width`). `init` panel has unstyled title + `bright_black` border; `history` panels have bold title + `bright_black` border; `agents` panels have bold title + uncolored border (`Style::new()`).
- `Table` (`history list`): columns `Filename` (20..40, bold span), `Target` (24..56, plain), `Size` (8..12, plain), `Timestamp` (20..26, bright_black span); proportional `collapse_widths` without clamping each column's reduction to its shrinkable amount, followed by reverse-order rounding trim on columns `> min_width`; `Text::wrap` (`OverflowMethod::Fold`) keeps break whitespace on line 1 and skips leading whitespace on line 2.
- `agents` inline Rich outputs (`already_current`, `add_done`, `nothing_to_remove`, `remove_done`, `already_up_to_date`, `update_done`) emit no trailing newline; `"Backup created: ..."` is suppressed in Rich mode while `.bak` is still written; `update_done` prints `"from <from_ver> to v1 in: <path>"`; `--dry-run` on missing file prints both `"Dry Run"` and `"Blurb Preview"` panels.
- Exact `UnicodeWidthChar::width(c).unwrap_or(0)` (`unicode-width 0.2.2`) over all 1,112,064 Unicode scalars using proved `width_table::class_of(cp)` (0 refusals).

## Changed Shared Files & Functions
- `alone/types.antt`: added stand-in types `toon_start-Seg`, `toon_start-SplitState`, `toon_start-CharItem`, `toon_start-Widths`, `toon_start-TableRow`.
- `beads_rattle/specs/Lib.antt`: added `pub mod ToonStart`.
- `beads_rattle/src/lib.rt`: added `pub mod toon_start;`.
- `beads_rattle/src/history.rt`: changed `fn sort_by_name` -> `pub fn sort_by_name`.
- `beads_rattle/proofs/Invariants.antt`: imported `Rattle.beads_rattle.specs.ToonStart as toon_start` and added 20 loop invariants for `toon_start.rt` (`push_repeat_byte`, `push_repeat_bytes`, `cell_len`, `take_cells`, `split_bytes_into`, `split_seg_lines`, `segs_width`, `max_lines_width`, `push_segs_plain`, `push_segs_trunc`, `push_panel_lines`, `to_char_items`, `concat_items`, `sum_width_items`, `skip_ws_items`, `wrap_cell_text`, `table_rows_of`, `max_col_widths`, `push_table_row`, `push_body_rows`).
- `beads_rattle/proofs/Lib.antt`: added `pub mod ProofsToonStart`, `pub mod VectorsToonStart`, and `pub from Rattle.beads_rattle.crate.proofs.ProofsToonStart {𝓁} use ...` (7 proof exports).
- `shell/src/starting.rt`: replaced `Mode::Refused` with `Mode::Toon` and `Mode::Rich`; added `is_rich_colored()`; updated `output_mode()`, `agents_output_mode()`, and `run_init()` to emit TOON (`crate::toon::print_plain`) and Rich (`beads_rattle::toon_start::init_rich`).
- `shell/src/history.rt`: updated `emit()` (`Mode::Toon` -> `crate::toon::print_plain`) and `run()` (`list`, `diff`, `restore`, `prune`) to emit TOON and Rich (`beads_rattle::toon_start::history_{list,diff_fallback,diff_text,restore,prune}_rich`).
- `shell/src/agents.rt`: updated `run()` to emit Rich (`beads_rattle::toon_start::agents_*_rich`) and suppress `"Backup created: ..."` in Rich mode while still writing `.bak`.
- (Note: an accidental scratch file `try.py` at tree root was replaced with a 1-line comment rather than deleted per BRIEF rules.)

## OPEN
None. (The earlier `ORACLE_WS` harness mismatch was fixed by the coordinator so every lane step runs under `ORACLE_WS=/var/tmp/beads-rattle`; all 18,089 cases now pass.)

## Gate Results
- `cases`: `78 cases of the slice; 78 are answered by br` — **exit 0**
- `clauses`: `18089 cases, 18089 named by a clause` — **exit 0**
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 28, "declarations": 1487, "not_admitted": 0, "left_to_the_build": [], "only_equations": 78, "stand_in_types": true, "seconds": 2.97, "project": null}` — **exit 0**
- `build`: `BUILT AND PROVED: bazel build //... exit 0` — **exit 0**
- `run`: `{"verdict": "PART", "passed": 78, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 78, "left_out": 18011, "stderr": false, ...}` — **exit 0**
- `run-all`: `{"verdict": "PASS", "passed": 16237, "refused_as_agreed": 1852, "failed": 0, "unclear": 0, "pending": 0, "cases": 18089, "left_out": 0, "stderr": false, ...}` — **exit 0**
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 964, "7": 36}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` — **exit 0**
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 952, "7": 48}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` — **exit 0**
