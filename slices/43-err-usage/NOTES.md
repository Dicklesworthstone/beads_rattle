# Notes on slice 43, `43-err-usage` (clap 4.6.7 usage errors)

## Summary

All **680 of 680** cases in `slices/43-err-usage/err-cases.txt` plus **19** newly added `errusage_*` cases covering additional clap 4.6.7 error forms (**699** total in `slices/43-err-usage/errors.txt`) now match `br 0.7.6` byte-for-byte on exit status (2), stdout (empty), and stderr. Across the entire repository (`errors all`), all **747** status-2 clap error cases (including 48 `rarew_*` status-2 cases outside `err-cases.txt`) match byte-for-byte with 0 diffs on answered cases, and `run-all` passes all 20,052 cases with 0 failures.

Not planted (round 2 / error slices rules in `slices/errors-common.md`).

## Changes

- **`shell/src/usage.rt`** (new module, declared `mod usage;` in `shell/src/lib.rt`):
  - Maps `Level` to command ID `0..=101` (`cmd_id`) and parses command metadata directly from slice 17's `shell/src/help/texts.rt` (`long_text` / `short_text`) and `beads_rattle::help` (`resolve`, `help_sub_text`) with no second list of command arguments or placeholders.
  - Parses default `Usage:`, bin name, `<COMMAND>` requirement, static required options, subcommands + visible/hidden aliases, positionals, options, stylized placeholders (`--opt <VAL>`, `--assignee [<ASSIGNEE>]`, `--verbose...`, `--only <ONLY>...`, etc.), visible aliases, and `[possible values: ...]` / `Possible values:` blocks.
  - Implements exact whole-number rational Jaro similarity (`jaro_frac`, `did_you_mean`, `did_you_mean_flag`) using `u128` fractions (no floats), with threshold `10 * num >= 7 * den` matching IEEE-754 `strsim::jaro(a, b) > 0.7_f64` (since `0.7_f64 < 7/10`, exact `7/10` such as `--format`→`--force`, `--sender`→`--defer`, `-`→`vcs-status` passes `> 0.7_f64`) and stable ascending ordering (best / last tied candidate last).
  - Implements clap's `Usage::write_smart_usage` (`smart_usage`), Rust `ParseIntError` / `RangedI64ValueParser` validation (`validate_opt_value`), and all `RichFormatter` templates (`fmt_unknown_arg`, `fmt_unnecessary_double_dash`, `fmt_invalid_subcommand`, `fmt_unrecognized_subcommand`, `fmt_help_sub_unrecognized`, `fmt_missing_subcommand`, `fmt_display_help_error`, `fmt_dup_arg`, `fmt_conflict`, `fmt_missing_required`, `fmt_empty_value`, `fmt_invalid_value`, `fmt_value_validation`, `fmt_too_many_values`, `fmt_invalid_utf8`).
- **`shell/src/line.rt`** & **`shell/src/line/more.rt`**:
  - Changed `Read::Wrong` to `Read::Wrong(String)` carrying clap's exact rendered stderr message.
  - Replaced flat parsing with a per-command-level frame stack (matching clap's recursive `Parser::get_matches_with` so parent-level conflicts/requires such as `doctor --selftest --bundle ... capabilities` validate against the parent frame after subcommands succeed).
  - Modeled clap's 1-slot `Pending` argument resolution (`resolve_pending`), including discarding pending errors before unknown-arg / extra-positional errors, `matcher.remove` on duplicate single-occurrence args (`remove_arg`, verified on `rarew_alabel_reason_cli_two_errs`), collecting `used` before `resolve_pending` on `UnneededAttachedValue` (`--claim=true`), bounded multi-value positional overflow (`config set [KV]...`), `num_args = 1..` (`doctor --only`/`--skip`), and char-by-char short-flag parsing without raw `&str` slicing.
  - Replaced boolean `conflicts` checks with declarative `conflict_pairs` and `require_pairs` fed into clap's `Validator::validate` algorithm (`arg_required_else_help`, `subcommand_required`, CLI-order symmetric conflict detection + `build_conflict_err_usage`, and required-arg validation with `is_missing_required_ok` and `required_unless_present`).
- **`shell/src/help.rt`**:
  - Exposed `pub(crate) mod texts;` for `shell/src/usage.rt`.
  - Replaced the `USAGE` fallback when `beads_rattle::help::resolve` returns `None` with clap's `parse_help_subcommand` step-by-step walk (`fmt_unrecognized_subcommand` / `fmt_help_sub_unrecognized` without `For more information, try '--help'.` under synthetic `help` subcommands).
- **`shell/src/lib.rt`**:
  - Declared `mod usage;` and printed `msg` from `line::Read::Wrong(msg)` on exit 2.
- **`slices/43-err-usage/cases.py`**, **`slices/43-err-usage/SPEC.md`** (`S64.1`–`S64.10`), and **`slices/43-err-usage/errors.txt`**:
  - Added 19 `errusage_*` cases covering multi-arg conflicts, conflict smart-usage with `requires`, positional-second conflict order, multi-candidate `some similar subcommands exist`, enum missing/empty value with `[possible values: ...]`, empty `PathBuf` positional, `i64` underflow (`number too small`), `i32` negative range error, bare `+` integer error, short flag `=1`, `--only` missing value, visible-alias suggestion canonicalization (`--bod` → `--body` / `--description <DESCRIPTION>`), multi-option missing required, non-root `dep help help extra`, `comments` subcommand suggestion, `config` `arg_required_else_help`, and `epic --json` `MissingSubcommand`.
  - Recorded all 680 cases from `err-cases.txt` + all 19 verified `errusage_*` cases (699 lines) in `slices/43-err-usage/errors.txt`.

## Final Gate Outputs

- `build`:
  `BUILT AND PROVED: bazel build //... exit 0`
- `errors @slices/43-err-usage/err-cases.txt`:
  `{"verdict": "PASS", "cases": 680, "same": 680, "differ": 0, "answered": 680, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}`
- `errors` on all 19 `errusage_*` cases:
  `{"verdict": "PASS", "cases": 19, "same": 19, "differ": 0, "answered": 0, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (before appending to `errors.txt`, verified in `errors all` after appending)
- `errors all`:
  `{"verdict": "PASS", "cases": 6070, "same": 747, "differ": 5323, "answered": 699, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 49}`
- `run-all`:
  `{"verdict": "PASS", "passed": 19908, "refused_as_agreed": 144, "failed": 0, "unclear": 0, "pending": 0, "cases": 20052, "left_out": 0, "stderr": false, "port": ["python3", "-I", "legacy/oracle_port.py", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "oracle_port.py": "da502f456f8fbf4f4be9fd7b7df2aad69ec8865df`

## OPEN

None.
