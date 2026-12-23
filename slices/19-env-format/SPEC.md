
## S38. Environment format variables and TOON on remaining commands

`BR_OUTPUT_FORMAT` (Unicode-trimmed, ASCII-lowercased) and fallback `TOON_DEFAULT_FORMAT` select JSON or TOON output (using S36's
`beads_rattle::toon` encoder) on the remaining commands whose refusals were tracked under DISC-021, DISC-041, DISC-044, DISC-049,
and DISC-051. Precedence matches S36.7: `--json` / `--robot` wins over everything, `-q` suppresses env `json`/`toon`, an explicit
`--format` overrides `-q` while env `json` (without `-q`) overrides `--format toon`, and env `json`/`toon` suppresses terminal colors
under `@tty`. Uncolored rich terminal output on `@tty` without env `json`/`toon` stays refused under each command's existing DISC number.

- **S38.1** `create --file` (`-f`) prints TOON (or JSON) of its created-issues array (including `--dry-run` and `@tty`) when
  `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects `toon` (or `json`). `--silent` overrides both env `toon` and env `json` and prints
  raw IDs; `-q` suppresses env `toon`/`json` output; failed imports emit no TOON stdout before failing.
  Cases: envfmt_cfile_*
- **S38.2** `where`, `version` (without `--short`), and `info` (including `--whats-new` and `--thanks`) print TOON when
  `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects `toon` (including on `@tty`), stay silent under `-q`, and keep `version --short`
  as raw version text. `config schema --format toon` prints TOON (including with `-q`, `@tty`, or `@BR_OUTPUT_FORMAT=json -q`), while
  `BR_OUTPUT_FORMAT=json` without `-q` overrides `--format toon` to JSON and bare `config schema` without `--format` stays text even
  under `BR_OUTPUT_FORMAT=toon`. `config path`, `config list`, `config get`, `config set`, and `config delete` print plain text (not
  TOON and not rich colors) under `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` (including on `@tty`).
  Cases: envfmt_where_*, envfmt_ver_*, envfmt_info_*, envfmt_cfg_*
- **S38.3** `gate list`, `epic status`, and `epic close-eligible` (including `--dry-run`, `--no-db`, and zero eligible epics) print TOON
  when `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects `toon` (including on `@tty`), stay silent under `-q`, and print JSON when
  `--json` or `--robot` overrides env `toon`.
  Cases: envfmt_gate_*, envfmt_epic_*
- **S38.4** `lint`, `orphans`, `changelog`, and `vcs-status` print TOON when `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects
  `toon` (including on `@tty`), stay silent under `-q` (with `lint` keeping exit 1 on warnings under `-q` and exit 0 in TOON/JSON),
  refuse `orphans --fix` under env `toon`, and print JSON when `--json` or `--robot` overrides env `toon`.
  Cases: envfmt_lint_*, envfmt_orphans_*, envfmt_changelog_*, envfmt_vcs_*
- **S38.5** `label list`, `label add`, `label remove`, `label rename`, `q`, `defer`, `undefer`, and `delete` (including `--dry-run`)
  print TOON (or JSON) when `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects `toon` (or `json`), suppress terminal colors on `@tty`,
  stay silent under `-q`, and let `--json` / `--robot` override env `toon`.
  Cases: envfmt_ll_*, envfmt_la_*, envfmt_lr_*, envfmt_lren_*, envfmt_q_*, envfmt_def_*, envfmt_undef_*, envfmt_del_*
