# Slice 87-review-help: Notes (Round 2 review of slice 17)

## Scope
- Tree: `trees/87-review-help/` (copy of `join-37`: build exit 0, conform PASS 21,936 + 11 agreed, 0 failed)
- Prefix: `revhelp_` (in `slices/87-review-help/prefix`)
- Review target: slice 17 (`--help`, `-h`, `help`, `--version`, `-V`, `S37.1`–`S37.8`), `br version` (`S24.4`, `shell/src/setting.rt`), and clap 4.6.7 texts/colors/wrapping/option-parsing across all 102 commands/groups (`root` + 46 top-level + 50 depth-2 + 5 depth-3 under `doctor migrate-schema`).
- New cases: **635** `revhelp_*` cases in `slices/87-review-help/cases.py` (597 answered by `br`, 38 exit-2 wrong-use cases; 0 database binaries; all 102 commands covered on `--help`, `-h`, `help CMD`; all 55 subcommands on `CMD help SUB` + 5 `doctor help migrate-schema LEAF`; all 15 groups on `GROUP help help`; `@COLUMNS` of 40, 100, and 200; `@tty` and color/env matrix including `TERM=xterm-256color`/`DUMB`/`unknown`/`dumb`/empty and `NO_COLOR`; full `br version`/`--version`/`-V` matrix; nonexistent `help` commands at root and every group; all 6 env commands with multiline/CRLF/trailing/leading/UTF-8/non-UTF-8 env values; post-slice-17 options before `--help`/`-h`; no-write bundles).
- Planted bugs: **not planted** (round 2 rules).

## Differences Found vs Unmodified `join-37` (3 root causes, 29 differing cases — all 3 fixed, 0 refused)

Initial baseline `./lane 87-review-help run` on the first 609 cases failed **9** cases across **3** distinct root causes. After uncovering root cause #1 (clap 4.6.7 ANSI styling when `TERM` is set on a TTY), 26 additional `@TERM=xterm-256color`/`@TERM=` cases were added (20 of which also exercise root cause #1, bringing the total to **29** differing cases across the 635-case suite). All 3 root causes were fixed; **635 of 635** now pass byte-for-byte with **0** refusals.

1. **Clap 4.6.7 ANSI styling on TTY help output (`shell/src/help.rt`; slice 17 clause `S37.6` was wrong)**:
   - Slice 17's `S37.6` stated that clap never emits ANSI escapes on `@tty` because `legacy/oracle.py` leaves `TERM` unset by default and `anstyle-query 1.1.5`'s `term_supports_color()` returns `false` when `TERM` is unset or exact lowercase `"dumb"`.
   - On any real terminal where `TERM` is set to anything other than exact lowercase `"dumb"` (including `xterm-256color`, `DUMB`, `unknown`, or empty `""`), `anstream 1.0.0` enables color unless `NO_COLOR` is non-empty or `CLICOLOR=0` (and independent of br's `--no-color` flag, which is not interpreted before clap renders help). Clap 4.6.7's default `Styles::styled()` wraps `Usage:` and `Commands:`/`Arguments:`/`Options:` headers in `\x1b[1m\x1b[4m...\x1b[0m` and wraps `Usage:` bin names and `--option` flags, subcommand names, option switches (`-x`, `--long`), and `Possible values:` names in `\x1b[1m...\x1b[0m`. `--version` and `-V` never emit ANSI escapes.
   - Differing cases fixed (2 initial + 20 added = 22): `revhelp_tty_term_dumb_upper`, `revhelp_tty_term_unknown`, `revhelp_tty_term_empty`, `revhelp_tty_xterm_root_long`, `revhelp_tty_xterm_root_short`, `revhelp_tty_xterm_sync_long`, `revhelp_tty_xterm_sync_short`, `revhelp_tty_xterm_create_long`, `revhelp_tty_xterm_create_short`, `revhelp_tty_xterm_create_env_nl`, `revhelp_tty_xterm_comp_long`, `revhelp_tty_xterm_list_long`, `revhelp_tty_xterm_list_short`, `revhelp_tty_xterm_gate_report`, `revhelp_tty_xterm_cap_exempt`, `revhelp_tty_xterm_doc_ms_apply`, `revhelp_tty_xterm_help_help`, `revhelp_tty_xterm_doc_ms_help_help`, `revhelp_tty_xterm_word_sync`, `revhelp_tty_xterm_nocolor_empty`, `revhelp_tty_xterm_nocolor_flag` (and verified plain on `revhelp_tty_xterm_nocolor_one`, `revhelp_pipe_xterm_sync_long`, `revhelp_tty_xterm_ver_long`, `revhelp_tty_xterm_ver_short`, `revhelp_tty_term_dumb`).
   - Fix: implemented `clap_color_enabled()` matching `anstream 1.0.0` + `anstyle-query 1.1.5` and `style_clap_help()` matching `clap_builder 4.6.7` in `shell/src/help.rt`, applied to the help template before `with_env` substitution so env values containing newlines or heading-like lines cannot be falsely styled. Updated `S37.6` in `slices/87-review-help/SPEC.md`.

2. **`br version --short --json -q` quiet precedence (`shell/src/setting.rt::run_version`; slice 04 clause `S24.4` was wrong)**:
   - `br-src/src/cli/commands/version.rs:34-40` suppresses `--short` only when `ctx.is_quiet()`. Because `--json` overrides `-q` in `OutputContext::detect_mode_with_env`, `ctx.mode` is `OutputMode::Json` (`ctx.is_quiet() == false`), so `br version --short --json -q` prints `0.7.6`.
   - Previously `shell/src/setting.rt::run_version` checked raw `opts.quiet` instead of `mode == OutMode::Quiet`.
   - Differing cases fixed (3): `revhelp_ver_cmd_short_json_quiet`, `revhelp_ver_cmd_short_check_json_quiet`, `revhelp_ver_cmd_tty_short_json_quiet`.
   - Fix: compute `let mode = detect_mode(opts);` before the `if opts.short` check and pass `mode == OutMode::Quiet` to `setting::version_page`. Updated `S24.4` in `slices/87-review-help/SPEC.md`.

3. **`br version` on `@tty` with `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` = `text`/`plain`/`csv` (`shell/src/setting.rt::detect_mode`; slice 04 clause `S24.4` was missing/outdated)**:
   - `br-src/src/output/context.rs:868-878` treats `OutputFormat::Text | OutputFormat::Csv` from env as falling through to Rich vs Plain detection, so on `@tty` (without `--no-color`, non-empty `NO_COLOR`, or case-insensitive `TERM=dumb`) `br version` renders the 80-column Rich panel.
   - Previously `shell/src/setting.rt::detect_mode` returned `OutMode::Plain` for `EnvFmt::Text`.
   - Differing cases fixed (4): `revhelp_ver_cmd_tty_env_text`, `revhelp_ver_cmd_tty_env_plain`, `revhelp_ver_cmd_tty_env_csv`, `revhelp_ver_cmd_tty_tdf_text`.
   - Fix: collapsed `EnvFmt::Text | EnvFmt::None` in `shell/src/setting.rt::detect_mode` to fall through to `is_tty_color(opts.no_color)`. Updated `S24.4` in `slices/87-review-help/SPEC.md`.

### Verified Clean (0 differences)
- All 102 commands/groups on `--help`, `-h` (all 28 distinct short + 74 identical to long), `help <cmd>`, `<group> help <sub>` (55 + 5), and `<group> help help` (15).
- `@COLUMNS` = 40, 100, 200 on pipe and `@tty` for help (no wrapping; `wrap_help` disabled in `br`) and `br version` (PTY width 80 in Rich mode).
- All 6 env commands (`create`, `update`, `defer`, `undefer`, `close`, `reopen`) with multiline, leading/trailing newline, CRLF, UTF-8, and non-UTF-8 values across `--help`, `-h`, and `help <cmd>`.
- Post-slice-17 options before `--help`/`-h` (`doctor --only`/`--skip` variadic `num_args = 1..`, `comments add --content`, `completions pwsh`, `update --source-repo-path`/`--agent-context`/`--labels`/`--acceptance`, `create --ephemeral`/`--slug`/`--body`, `sync --merge --force-db`/`--witness`/`--reconcile-additive`/`--apply`, `allow_hyphen_values` options, parent-frame pending errors vs subcommand `--help`/`help`, short-flag clusters).
- All 224 write-command help cases verified with `dbafter revhelp_` (0 disk/DB differences).

## Shared Files Touched
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsRevHelp`.
- `shell/src/help.rt`: added `clap_color_enabled()` and `style_clap_help()` (clap 4.6.7 + `anstream 1.0.0` TTY ANSI styling before `with_env`).
- `shell/src/setting.rt`: fixed `detect_mode` (`EnvFmt::Text | EnvFmt::None` falls through to `is_tty_color`) and `run_version` (`--short` checks `mode == OutMode::Quiet`).

## Gates
- `cases`: `635 cases of the slice; 597 are answered by br` (`26 captured, each 3 times with equal results; 22582 in all`, exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 32, "declarations": 2948, "not_admitted": 0, "left_to_the_build": [], "only_equations": 521, "stand_in_types": true, "seconds": 2.88, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `635 of 635 cases match the original (stderr not compared). 21947 others weren't asked` (`{"verdict": "PART", "passed": 635, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 635, "left_out": 21947, "stderr": false}`, exit 0)
- `dbafter revhelp_`: `{"cases": 224, "equal": 224, "differ": 0, "by_place": []}` (exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 861, "2": 139}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 852, "2": 148}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `run-all`: `22565 of 22582 cases match the original (stderr not compared), and 11 are refused as agreed in DISC-022, DISC-025, DISC-041` (`{"verdict": "FAIL", "passed": 22565, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 22582, "left_out": 0, "stderr": false}`, exit 1 — **build-host environment contamination**, see OPEN below)

## OPEN
- **Build-host `$ORACLE_WS/home/.config/beads/config.yaml` contamination blocks `run-all` on 6 pre-existing `config path` cases**:
  - `run-all` failed on exactly 6 cases: `setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon` — all printing `User config: <home>/.config/beads/config.yaml (exists)` instead of `(not found)`.
  - Verified directly against real `br 0.7.6` via `./lane 87-review-help ask` (`config path` and `config list --user --json`): real `br 0.7.6` itself prints `User config: <home>/.config/beads/config.yaml (exists)` and `{}` on the build host, proving a stray `{}` file exists in the build host's `$ORACLE_WS/home/.config/beads/config.yaml` (not caused by slice 87; all other 22,576 cases pass with 0 regressions).
  - Needs the stray `$ORACLE_WS/home/.config/beads/config.yaml` removed on the build host, then re-run `./lane 87-review-help run-all`.
