# Slice 68-review-show — NOTES

- **Status**: READY (not planted — round-2 review slice on `join-32`)
- **Prefix**: `revshow_` (`slices/68-review-show/prefix`)
- **Clauses**: `S88.1`..`S88.10` in `slices/68-review-show/SPEC.md`
- **Cases**: 206 new `revshow_` cases (198 answered by `br`, 8 error cases; 10 post-write `dbafter` cases; all DB bundles stored via `stored:` or `zhex:`)
- **Differences found and fixed**: **11 distinct root causes** (48 failing `revshow_` cases on baseline `run` + 1 post-write DB discrepancy on baseline `dbafter revshow_`)

## Root Causes Found & Fixed (and Clauses Wrong/Missing)

1. **Rich `@tty` terminal width honored `$COLUMNS` instead of PTY size** (amends S52 -> S88.1; 12 baseline failures): `rich_rust-0.2.3/src/terminal.rs::get_terminal_width()` reads the PTY size (80 cols on the oracle PTY) and ignores `$COLUMNS`, whereas non-Rich `show --format text` still honors `$COLUMNS >= 20` (default 100). Fixed `shell/src/panels.rt::term_width()` to return `80`.
2. **Rich `IssuePanel` skipped Markdown rendering** (amends S52 -> S88.2; 15 baseline failures): `br-src/src/output/components/issue_panel.rs` checks `contains_markdown` on the sanitized description and renders matching descriptions through `rich_rust 0.2.3` Markdown (headings H1–H6, bold/italic/strikethrough, unpadded green inline code per GitHub #529, fenced and indented code blocks, blockquotes, unordered/ordered/nested/task lists, OSC8 links, horizontal rules) with `#530` hanging-indent wrapping (`MIN_HANGING_BODY_WIDTH = 8`), omitting SGR/OSC8 when `color_on == false` (`TERM=unknown`). Implemented `shell/src/panels.rt::show_rich_full` (delegating non-Markdown issues to `beads_rattle::panels::show_rich`).
3. **`show --no-db` text treated empty strings as absent/NULL** (amends S21, S47 -> S88.3; 4 baseline failures): in `--no-db` JSONL mode, `"owner":""`, `"assignee":""`, `"description":""`, and `"close_reason":""` deserialize as `Some("")` rather than `None`, and `Closed:` prints iff `closed_at` is present. Fixed via unified `shell/src/dbread.rt::format_show_one_parts_as_text` / `format_show_json_pieces`.
4. **`show --no-db` rejected relaxed label characters and missed label sanitization** (amends S21, S47 -> S88.3; 1 baseline failure): `--no-db` uses `read_issues_from_jsonl` without DB-import label character checks and sanitizes labels with `sanitize_terminal_inline`. Fixed via `shell/src/dbread.rt::parse_relaxed_jsonl_rows` + `show_no_db_json` + `format_show_one_parts_as_text`.
5. **`show_plain_colored` corrupted titles/bodies containing `[● `** (amends S52 -> S88.4; 2 baseline failures): `beads_rattle::panels::show_plain_colored` scanned every line and split at the first `[● `. Fixed via `shell/src/panels.rt::show_plain_colored_one`, coloring only line 0 of each issue block and splitting at the last `"   [● "`.
6. **`external:` dependencies in `--no-db`/fallback and `external_projects` satisfaction** (amends S21, S39, S47 -> S88.5; 9 baseline failures): `external:<proj>:<cap>` deps rendered as `[missing issue: ...]`/`tombstone` in `--no-db` and without `⏳ ` in fallback, and `external_projects` in `config.yaml` were not checked for closed `provides:<cap>` issues (`✓ <proj>:<cap>`, `status: "closed"`). Fixed via `shell/src/setup.rt::external_projects` and `shell/src/dbread.rt::{format_ext_dep_title, show_no_db_json, show_jsonl_fallback_with_prefix, apply_external_projects_to_show_json}`.
7. **`show --no-db` custom status uppercasing was ASCII-only** (amends S21, S47 -> S88.3; 1 baseline failure): `ü` stayed lowercase in `--no-db` text (`üBER` vs `ÜBER`). Fixed via `uni_upper` in `shell/src/dbread.rt::format_show_one_parts_as_text`.
8. **Custom `workflow.statuses` rollup order ignored by `show`** (amends S39, S47 -> S88.6; 2 baseline failures): `sqlite.rs:16615` ranks non-terminal descendant statuses along `policy.yaml` `workflow.statuses` order when non-empty. Fixed via `shell/src/dbread.rt::apply_policy_rollup_to_show_json`.
9. **Prefix-aware exact match (`<default_prefix>-<id>`) and partial/child ID resolution** (amends S47 -> S88.7; 8 baseline failures): `br` infers `issue_prefix` from `defaults < jsonl_inferred < db < startup < cli` and checks exact `<prefix>-<norm>` before substring matching across DB, `--no-db`, JSONL fallback, ephemeral/wisp rows, and error diagnostics. Fixed via `shell/src/setup.rt::resolved_prefix`, `shell/src/dbread.rt::{resolve_one_id, resolve_show_ids, show_all_rows_with_prefix}`, and `shell/src/changing.rt::diagnose_show_id_err_with_prefix`.
10. **`saidshow.rt` omitted `show_fallback`, `has_passing`, and `has_unclosed_tomb`** (amends S21, S39 -> S88.8; 5 baseline failures): plain-text, Rich `@tty`, TOON, and last-touched `show` now read full `SourceInfo` via `shell/src/dbpath.rt::read_target_show_source` and route through the unified JSON pipeline in `shell/src/saidshow.rt`.
11. **Auto-flushed `reopen` left stale `closed` row in `beads.db` when `updated_at == NOW`** (amends S42 -> S88.9; 1 `dbafter revshow_` failure on `revshow_write_reopen`): synced live healthy `beads.db` via `sqlwrite::apply_flushed_source_paths` in `shell/src/lib.rt::finished()` on `Command::Reopen`.

## Changed Files

- `shell/src/setup.rt` (`normalize_configured_prefix_bytes`, `first_prefix_from_jsonl_bytes`, `resolved_prefix`, `external_projects`)
- `shell/src/dbpath.rt` (`read_target_show_source`)
- `shell/src/dbread.rt` (`format_ext_dep_title`, `resolve_one_id`, `resolve_show_ids`, `parse_relaxed_jsonl_rows`, `show_no_db_json`, `show_jsonl_fallback_with_prefix`, `show_all_rows_with_prefix`, `apply_external_projects_to_show_json`, `apply_policy_rollup_to_show_json`, `format_show_one_parts_as_text`, `format_show_json_pieces`)
- `shell/src/changing.rt` (`diagnose_show_id_err_with_prefix`)
- `shell/src/panels.rt` (`term_width`, `show_plain_colored_one`, `split_show_json_elements`, `show_rich_full` + `rich_rust 0.2.3` Markdown renderer)
- `shell/src/saidshow.rt` (unified `is_show` pipeline)
- `shell/src/lib.rt` (`Command::Show` wiring + `finished()` live `reopen` DB sync)
- `beads_rattle/proofs/Lib.antt` (registered `pub mod VectorsRevShow;`)
- `slices/68-review-show/{cases.py,SPEC.md,vectors.py,random.py,NOTES.md}`

## Gate Results (Final)

- `cases`: `206 cases of the slice; 198 are answered by br` (`[lane 68-review-show cases: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 28, "declarations": 1407, "not_admitted": 0, "left_to_the_build": [], "only_equations": 21, "stand_in_types": true, "seconds": 2.46, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `206 of 206 cases match the original (stderr not compared). 21760 others weren't asked` (`"verdict": "PART", "passed": 206, "failed": 0`)
- `dbafter revshow_`: `{"cases": 10, "equal": 10, "differ": 0, "by_place": []}`
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 912, "7": 88}, "asked": {}, "differing": [], "refused": 10, ...}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 98, "0": 902}, "asked": {}, "differing": [], "refused": 5, ...}`
- `run-all`: `21933 of 21966 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` — `failed: 9`, consisting **exclusively** of the 9 pre-existing `join-32` `sync --merge` tombstone failures noted by the joiner (`syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`); **0 failures** caused by slice 68.

## OPEN

None.
