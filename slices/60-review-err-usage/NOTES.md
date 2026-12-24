# Slice 60-review-err-usage NOTES

## Summary

Reviewed clap 4.6.7 wrong-use errors (exit status 2) across all **101 commands** of `docs/SURFACE.tsv` plus root and global options (`br-src/src/cli/mod.rs`, `clap_builder-4.6.7`, `clap_derive-4.6.7`, `clap_lex-1.1.2`, `strsim-0.11.1`).

Wrote **496** small empty-input (`""`) `revuse_*` cases in `slices/60-review-err-usage/cases.py` covering all 101 commands + root. Found **4 distinct clap 4.6.7 semantic differences** (affecting **23** of the 496 new cases; 0 field-level metadata mismatches across all 102 command definitions), fixed all 4 in `shell/src/usage.rt` and `shell/src/line.rt` (zero new modules), and recorded all **496 of 496** verified `same` cases in `slices/60-review-err-usage/errors.txt`.

Not planted (round 2 / error slices rules in `slices/errors-common.md`).

## Differences Found and Fixed (4 root causes, 23 differing cases, 0 left unfixed)

1. **Per-frame `Pending` resolution (`shell/src/line.rt`, S80.1 — 6 cases)**:
   - Clap (`clap_builder-4.6.7/src/parser/parser.rs:61-67, 109-116, 373-395`) scopes `pending` per command frame (`ArgMatcher`), does not resolve parent `pending` on the `help` subcommand, and parses + validates a child subcommand completely before resolving parent `pending`.
   - Previously `line.rt` kept a single `pending` and resolved it eagerly on `help` and subcommand entry, causing parent pending errors (`--lock-timeout abc`, `--db ""`, `doctor --bundle ""`, `doctor --bundle-events abc`) to preempt child subcommand errors and `help`.
   - Fixed by moving `pending: Pending` and `given: Vec<Given>` into `Frame`, skipping parent `resolve_pending` on `help` and subcommand transitions, resolving and validating frames innermost-to-outermost at the end of `read()`, and concatenating per-frame `given` outermost-to-innermost on success.
   - Differing cases fixed: `revuse_pend_root_sub_err`, `revuse_pend_root_dep_missing`, `revuse_pend_root_help_bad`, `revuse_pend_doc_sub_err`, `revuse_pend_doc_undo_missing`, `revuse_pend_doc_help_bad` (plus contrast cases `revuse_pend_root_attached_wins`, `revuse_pend_root_same_frame_help`).

2. **Exact IEEE-754 `f64` Jaro similarity (`shell/src/usage.rt`, S80.2 — 2 cases)**:
   - Previously `usage.rt::jaro_frac` used exact rational arithmetic with `10 * num >= 7 * den`.
   - On `br sync --exp`, both `export-parallelism` and `help` have exact rational Jaro `13/18`, so rational comparison tied and picked the later candidate (`--help`), whereas IEEE-754 `f64` `strsim::jaro` evaluates `0.7222222222222223 > 0.7222222222222222` and suggests `--export-parallelism`.
   - On `(la=25, lb=10, m=10, t=3)` (`br sync --lfsu-honlyzzzzzzzzzzzzzzz` vs `flush-only`), exact rational is `7/10`, whereas IEEE-754 `f64` rounds to `0.6999999999999998`, failing `> 0.7_f64`.
   - Fixed by replacing `gcd_u128`/`jaro_frac` with integer-only `u128` IEEE-754 `f64` arithmetic (`f64_from_u128_pow2`, `f64_add`, `f64_div_u64`, `f64_gt`, `jaro_f64`, threshold `0.7_f64 = 6305039478318694 * 2^-53`), verified bit-for-bit across all 72,590 `(la, lb, m, t)` tuples up to length 35.
   - Differing cases fixed: `revuse_jaro_sync_exp`, `revuse_jaro_thresh_10_25`.

3. **Missing-required display list with conflicting dynamic `requires` (`shell/src/line.rt`, S80.3 — 2 cases)**:
   - Clap (`clap_builder-4.6.7/src/parser/validator.rs:331` + `output/usage.rs:400-455`) uses `is_missing_required_ok` to decide *whether* any required argument is missing, then prints every non-present entry in `self.required` via `Usage::get_required_usage_from`, including conflicting dynamic `requires` entries.
   - On `br sync --dry-run --expect-plan-sha256 abc --witness-chunk-lines 10` (and `... --resolve-source-id a-1`), `--apply` conflicts with `--dry-run` while `--witness`/`--reconcile-additive` is unfulfilled, so clap lists both `--apply` and `--witness`/`--reconcile-additive`.
   - Fixed in `validate_frame` to build `missing_displays` from all non-present entries of `all_req_opts` once `!missing_opts.is_empty() || !missing_pos.is_empty()`.
   - Differing cases fixed: `revuse_sync_req_conf_plus_wit`, `revuse_sync_req_conf_plus_res`.

4. **`UnneededAttachedValue` (`--bare-flag=val`) active `ArgGroup` smart usage (`shell/src/usage.rt`, `shell/src/line.rt`, S80.4 — 13 cases)**:
   - Unlike `did_you_mean_error` and conflict/missing errors (which filter `matcher.arg_ids()` with `.unwrap_or(false)`), clap 4.6.7's `parse_long_arg` (`parser.rs:828`) filters with `.unwrap_or(true)`, keeping active `ArgGroup` IDs from already-committed arguments (both `clap_derive`'s implicit per-struct/variant `ArgGroup` and `sync`'s explicit `group = "sync_action"`).
   - `Usage::write_args` then formats active groups via `Command::format_group` (`<member1|member2|...>`, with positionals formatted by `name_no_brackets` and options by `Arg::Display`) and suppresses group members from individual `required_opts` and `required_positionals`.
   - Added `unneeded_attached_usage` (plus `pos_name_no_brackets`, `is_global_opt`, `has_local_json`, `opt_in_struct_group`, `pos_in_struct_group`) in `shell/src/usage.rt`, handling root `Cli`'s 12 globals, the 3 `#[command(flatten)]` commands (`search`, `query save`, `query run`), the 9 doctor subcommands with local `pub json: bool` (`74, 75, 76, 78, 97, 98, 99, 100, 101`), and `sync`'s `sync_action`, and wired it into `line.rt`'s `UnneededAttachedValue` branch.
   - Differing cases fixed: `revuse_list_att_then_att_flag`, `revuse_uav_list_limit_json`, `revuse_uav_list_limit_help`, `revuse_uav_sync_flush_force`, `revuse_uav_sync_status_force`, `revuse_uav_init_force_eq`, `revuse_uav_search_lim_all`, `revuse_uav_qsave_lim_desc_all`, `revuse_uav_root_json_nodb`, `revuse_uav_root_json_ver`, `revuse_uav_show_id_json_wrap`, `revuse_uav_doc_health_json_nodb`, `revuse_uav_capy_ex_prov_rob` (plus 5 no-active-group contrast cases).

## Exhaustive 101-Command Audit

- Cross-checked all 102 command definitions (`0..=101`) across `br-src/src/cli/mod.rs`, `shell/src/help/texts.rt`, `shell/src/usage.rt::parse_cmd`, `shell/src/line.rt`, and `shell/src/line/more.rt`:
  - 0 missing options, 0 `Takes` mismatches, 0 `many` (`Vec<T>`) mismatches, 0 `PathBuf` / `allow_hyphen_values` / numeric-type / `ValueEnum` mismatches, 0 short-flag mismatches, 0 positional-count mismatches, 0 missed aliases or possible values, 0 missed `conflicts_with` / `requires` / `required_unless_present` pairs.
- Note on `revuse_comments_add_missing`: uses `["--no-db", "comments", "add"]` (producing the exact same `Usage: br comments add <ID> [TEXT]...` stderr as `["comments", "add"]`) to avoid a pre-existing `IndexError` in top-level `vectors.py:712` (`added()` assumes `words[0]` before checking `case["exit"] == 2`) without editing top-level `vectors.py` or adding a new proof module.

## Changed Files

- `shell/src/usage.rt`: exact `u128` IEEE-754 `f64` `jaro_f64` (`did_you_mean`) and `unneeded_attached_usage` (with `ArgGroup` helpers).
- `shell/src/line.rt`: per-frame `pending` & `given` in `Frame`, deferred parent pending resolution past subcommand/`help`, `get_required_usage_from`-matching `missing_displays` in `validate_frame`, and `usage::unneeded_attached_usage` in `UnneededAttachedValue`.
- `slices/60-review-err-usage/prefix`: `revuse_`.
- `slices/60-review-err-usage/cases.py`: 496 empty-input `revuse_*` cases across all 101 commands + root.
- `slices/60-review-err-usage/err-cases.txt`: all 496 `revuse_*` case names.
- `slices/60-review-err-usage/errors.txt`: all 496 verified `same` `revuse_*` case names.
- `slices/60-review-err-usage/SPEC.md`: clauses `S80.1`–`S80.5`.
- `slices/60-review-err-usage/try.py`: empty comment.
- `slices/60-review-err-usage/NOTES.md`.

## Final Gate Outputs

- `build`:
  `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/60-review-err-usage/err-cases.txt`:
  `{"verdict": "PASS", "cases": 496, "same": 496, "differ": 0, "answered": 496, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors @slices/43-err-usage/errors.txt`:
  `{"verdict": "PASS", "cases": 699, "same": 699, "differ": 0, "answered": 699, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors all`:
  `{"verdict": "PASS", "cases": 6779, "same": 4164, "differ": 2615, "answered": 3796, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 56}`
- `run-all`:
  `{"verdict": "PASS", "passed": 21137, "refused_as_agreed": 108, "failed": 0, "unclear": 0, "pending": 0, "cases": 21245, "left_out": 0, "stderr": false, "port": ["python3", "-I", "setup/oracle_port.py", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "oracle_port.py": "da502f456f8fbf4f4be9fd7b7df2aad69ec8865df`

## OPEN

None.
