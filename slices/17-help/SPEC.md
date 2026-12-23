
## S37. `--help`, `-h`, `help`, `--version` and `-V`

Handled by clap 4.6.7 before workspace discovery, so no file in `.beads/` is opened or written. The 130 fixed clap texts
(102 long, 28 distinct short) are data generated from `goldens.json` by `slices/17-help/texts.py` into
`shell/src/help/texts.rt` (kept in the shell, not the core: a table of static help prose has no rule that a proof could
show). Command-path and alias resolution, `help`-subcommand usage formatting, version text, and single-pass
`[env: NAME=VALUE]` substitution are specified in `beads_rattle/specs/Help.antt` and proved total in
`beads_rattle/src/help.rt`.

- **S37.1** Every command and group of `br` (102 in all: root, 46 top-level commands, 50 depth-2 subcommands, and 5
  depth-3 subcommands under `doctor migrate-schema`) answers `--help` with clap's long help text and exit status 0,
  using `Usage: br …`.
  Cases: helped_long_*
- **S37.2** `-h` prints clap's short summary on the 28 commands whose short help differs from `--help` (`blocked`,
  `capabilities`, `completions`, `create`, `doctor`, `list`, `ready`, `scheduler`, `schema`, `search`, `show`, `stats`,
  `status`, `sync`, `update`, `vcs-status`, `config schema`, `coordination status`, `dep list`, `dep tree`,
  `doctor capabilities`, `doctor robot-docs`, `gate report`, `history prune`, `query save`, `query run`,
  `robot-docs guide`, `doctor migrate-schema heal`) and prints the same text as `--help` on the other 74.
  Cases: helped_short_*
- **S37.3** The `help` subcommand exists on root and on all 14 subcommand groups (15 groups in all). With no following
  words it prints the group's long help; with valid subcommand words it walks down the command tree and prints that
  command's long help. When the final word is `help` on any of the 15 groups (`help <group...> help` or
  `<group...> help help`), it prints clap's 5-line `help` subcommand usage (`Usage: br [<canonical-group> ]help [COMMAND]...`).
  Cases: helped_word_*, helped_group_*, helped_meta_*
- **S37.4** Every command alias (`comment`, `completion`, `coord`, `robot_docs`, `schedule`, `dep rm`, `config unset`,
  `doctor robot_docs`) resolves to its canonical command before printing help, including under `help` and
  `<alias> help help`. Option aliases (`doctor --fix`, `capabilities --for`, `q --body`) are accepted before `--help`.
  Cases: helped_alias_*
- **S37.5** On the 6 commands whose clap options declare `env = ...` (`create`, `update`, `defer`, `undefer`, `close`,
  `reopen`), `--help`, `-h`, and `help <cmd>` substitute `BR_AGENT_NAME`, `BR_HARNESS`, and `BR_MODEL` verbatim in a
  single left-to-right pass into `[env: BR_AGENT_NAME=VALUE]`, `[env: BR_HARNESS=VALUE]`, and `[env: BR_MODEL=VALUE]`.
  Each newline (`\n`) inside a variable's value is indented by the command's help-column width (10 spaces on `create` and
  `update`, 38 on `close`, `defer`, and `undefer`, 37 on `reopen`). Unset or empty variables leave `[env: NAME=]`.
  Non-UTF-8 bytes use lossy UTF-8 replacement (U+FFFD). Other variables (`BEADS_DB`, `BR_OUTPUT_FORMAT`,
  `TOON_DEFAULT_FORMAT`) and non-env commands are unchanged.
  Cases: helped_env_*
- **S37.6** Terminal output (`@tty`), `NO_COLOR`, `TERM=dumb`, `-q`, `--json`, the absence of `.beads/`, and corrupt
  `.beads/config.yaml` or `.beads/issues.jsonl` do not change help or version output: clap emits neither ANSI escapes
  nor line wrapping and exits 0 before reading any workspace file.
  Cases: helped_ctx_*
- **S37.7** `--version` and `-V` are accepted at root only and print `br 0.7.6` followed by a newline with exit status 0.
  On any subcommand or after `help`, `--version` and `-V` are wrong use (status 2). Like `--help`/`-h`, `--version`/`-V`
  take effect immediately on the left (including `-V=1`, `-qV`, `-vV`, `-Vh`, and trailing unknown or non-UTF-8 arguments),
  while `--version=1` or an error before `--version` is wrong use (status 2).
  Cases: helped_ver_*
- **S37.8** Precedence and wrong use (status 2): `--help` and `-h` win over trailing tokens (unknown options, bad values,
  non-UTF-8 bytes, `-hz`, `-h=1`), option conflicts, and missing required arguments or options; errors before
  `--help`/`-h` (unknown options, missing option values such as `--db --help`, invalid option or `ValueEnum` values,
  duplicate flags at the same level, `--help=1`, or `--` before `--help`) fail with status 2. Options with
  `allow_hyphen_values` (`-d --help`) consume `--help` as their value; `ready --assignee --help` (`num_args = 0..=1`)
  does not. `comments [ID]` accepts `--help`, `-h`, `help`, `add`, and `list` after `[ID]`. After `help`, every remaining
  word must be a valid subcommand name: flags (`help --help`, `help -h`, `help list --json`), `--`, extra words behind a
  leaf or `help`, unknown subcommands, spaces inside a single word, and non-UTF-8 bytes fail with status 2; global options
  before `help` are allowed.
  Cases: helped_edge_*
