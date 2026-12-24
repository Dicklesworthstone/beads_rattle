
## S107. Review of help, version, and clap 4.6.7 texts (slice 87-review-help)

Review of slice 17 (`S37.1`–`S37.8`) and `br version` (`S24.4`). Updated older clauses keep their original number below; new review clauses are `S107.1`–`S107.6`.

- **S24.4** `version` needs no tracker and ignores `.beads/config.yaml` (including `display.color`, `json`, and malformed YAML). Effective output mode follows `OutputContext::detect_mode_with_env`: explicit `--json` beats `-q`, `-q` beats environment `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT`, `BR_OUTPUT_FORMAT` beats `TOON_DEFAULT_FORMAT` (falling back when invalid), `json` and `toon` select JSON/TOON, and `text`/`plain`/`csv` fall through to Rich vs Plain based on `--no-color`, `NO_COLOR` (non-empty), `TERM=dumb` (ASCII case-insensitive), and whether stdout is a terminal. `--short`/`-s` wins over `--check`, `--json`, TOON, and a terminal, printing `0.7.6` unless the effective mode is Quiet (`-q` without `--json`, so `--short --json -q` still prints `0.7.6`). Without `--short`: JSON prints `{version, build, commit, branch, rust_version, target, features}`, TOON encodes that object, Quiet prints nothing, Rich renders the 80-column panel (without ANSI escapes when `TERM=unknown`), and Plain prints `br version 0.7.6 (release) (HEAD@ad4212f)`. Extra words or unknown options are wrong use (status 2). DISC-042: `--check` without `--short`.
  Cases: revhelp_ver_*

- **S107.1** Exhaustive 102-command clap help coverage: every command and group (`root` + 46 top-level + 50 depth-2 + 5 depth-3 under `doctor migrate-schema`) matches `br 0.7.6` byte-for-byte on `--help`, `-h` (all 28 distinct short summaries and all 74 identical to `--help`), `help <cmd...>`, `<group> help <sub>` (all 55 subcommands plus `doctor help migrate-schema <leaf>`), and `<group> help help` (all 15 groups).
  Cases: revhelp_long_*, revhelp_short_*, revhelp_word_*, revhelp_sub_*, revhelp_sub2_*, revhelp_gmeta_*

- **S37.6** Clap 4.6.7 renders `--help`, `-h`, `help`, `--version`, and `-V` before workspace discovery, so `-q`, `--json`, `--no-color`, missing `.beads/`, and corrupt `.beads/config.yaml` or `.beads/issues.jsonl` do not prevent exit 0 or change the output text, and because `wrap_help` is disabled, `$COLUMNS` never wraps help lines. However, `--help`, `-h`, `help <cmd>`, and `<group> help help` emit clap's default `Styles::styled()` ANSI escapes (`\x1b[1m\x1b[4m` for `Usage:` and section headers `Commands:`/`Arguments:`/`Options:`, `\x1b[1m` for `Usage:` bin names and `--option` flags, subcommand names, option switches, and `Possible values:` names, each closed with `\x1b[0m`) whenever `anstream` auto-color is active: `NO_COLOR` is unset or empty, and either `CLICOLOR_FORCE` is non-empty or (`CLICOLOR != "0"`, stdout is a terminal, and either `TERM` is set and not exact lowercase `"dumb"`, `CLICOLOR` is set and non-zero, or `CI` is set). Styling is applied to the help template before `[env: NAME=VALUE]` substitution. `--version` and `-V` never emit ANSI escapes.
  Cases: revhelp_tty_*, revhelp_pipe_*

- **S107.2** Terminal width (`@COLUMNS` of 40, 100, 200): clap 4.6.7 is built without `wrap_help`, so `--help`, `-h`, `help`, `--version`, and `-V` never wrap by `$COLUMNS`; `br version` on `@tty` uses the PTY width (80 in the oracle), ignoring `$COLUMNS`.
  Cases: revhelp_col_*

- **S107.3** Nonexistent commands under `help`, `<group> help`, and `<nonexistent> --help`/`-h` (including typos, extra words behind leaf commands or `help`, and non-UTF-8 arguments) exit with status 2.
  Cases: revhelp_missing_*

- **S107.4** Single-pass `[env: NAME=VALUE]` substitution on all 6 env commands (`create`, `update`, `defer`, `undefer`, `close`, `reopen`) applies identically across `--help`, `-h`, and `help <cmd>`, indenting every `\n` (including leading/trailing `\n` and `\r\n`) by the command's help column width, preserving UTF-8 and replacing non-UTF-8 bytes with U+FFFD.
  Cases: revhelp_env_*

- **S107.5** Post-slice-17 options and clap parser interactions before `--help`, `-h`, `help`, and `--version`: variadic `doctor --only`/`--skip` (`num_args = 1..`), `allow_hyphen_values` options consuming `--help`/`-h`, `completions pwsh`, `comments [ID]` with `--wrap` and non-UTF-8, parent-frame pending errors vs child-frame `--help` and `help`, and short-flag clusters.
  Cases: revhelp_opt_*

- **S107.6** Write commands invoked with `--help` inside an initialized `.beads/` bundle never write or create files or databases.
  Cases: revhelp_nowrite_*
