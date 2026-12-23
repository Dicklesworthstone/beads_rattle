
## S37. TOON output for remaining reads (`dep`, `graph`, `stats`, `count`, `stale`, swarm, `query`, slice-03 options, no-ID `show`)

Every remaining ported read command uses slice 16's single TOON encoder (`beads_rattle::toon` / `shell/src/toon.rt`) when TOON is selected
by `--format toon`, `BR_OUTPUT_FORMAT=toon`, or `TOON_DEFAULT_FORMAT=toon`, and honors `BR_OUTPUT_FORMAT=json` / `TOON_DEFAULT_FORMAT=json`.

- **S37.1** `dep list` supports `--format toon`, `--stats`, `BR_OUTPUT_FORMAT`, and `TOON_DEFAULT_FORMAT` with `br`'s outer-mode precedence
  (`--json` and `BR_OUTPUT_FORMAT=json` without `-q` override `--format toon` and `--format text`; explicit `--format toon` overrides `-q`;
  explicit `--format text` overrides `BR_OUTPUT_FORMAT=toon`; TOON and JSON suppress terminal colors under `@tty`). `dep tree`, `graph`, and
  `dep import` emit TOON without `--stats` (or JSON) under `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` when `-q` is absent: on `dep tree`,
  env JSON/TOON beat `--format mermaid` while `--format toon` is not a TOON flag; on `graph`, `--dot` beats JSON/TOON while JSON/TOON beat
  `--compact`; on `dep import`, TOON writes `.beads/issues.jsonl` and encodes the JSON import result.
  Cases: toonr_deplist_*, toonr_deptree_*, toonr_graph_*, toonr_depimport_*
- **S37.2** `stats` and `status` support `--format toon`, `--stats`, `BR_OUTPUT_FORMAT=toon`, and `TOON_DEFAULT_FORMAT=toon` (including
  breakdowns, `-q --format toon`, `BR_OUTPUT_FORMAT=json` beating `--format toon`, and `@tty`). `count` (plain and grouped) and `stale`
  (empty, non-empty, custom `--days`, fractional clock) emit TOON without `--stats` under `BR_OUTPUT_FORMAT=toon` or
  `TOON_DEFAULT_FORMAT=toon` (suppressed by `-q`, suppressing terminal colors under `@tty`).
  Cases: toonr_stats_*, toonr_count_*, toonr_stale_*
- **S37.3** `coordination status` and `scheduler` support `--format toon`, `--stats`, `BR_OUTPUT_FORMAT=toon`, and `TOON_DEFAULT_FORMAT=toon`,
  with `BR_OUTPUT_FORMAT=json` (without `-q`) overriding `--format toon`, explicit `--format toon` overriding `-q`, and explicit `--format text`
  overriding `BR_OUTPUT_FORMAT=toon`. `capacity exemptions`, `audit log`, `audit summary`, `audit record --stdin`, and
  `audit coordination --stdin` emit TOON without `--stats` under `BR_OUTPUT_FORMAT=toon` or `TOON_DEFAULT_FORMAT=toon` (`audit record --stdin`
  still appends to `.beads/interactions.jsonl`; TOON suppresses rich terminal output under `@tty`).
  Cases: toonr_coord_*, toonr_sched_*, toonr_cap_*, toonr_audit_*
- **S37.4** `query list` emits TOON without `--stats` under `BR_OUTPUT_FORMAT=toon` or `TOON_DEFAULT_FORMAT=toon` (empty or with saved
  queries, suppressed by `-q`, suppressing terminal colors under `@tty`). `query run` routes TOON through slice 16's encoder: streamed
  `toon_list` when `--fields` is absent and `--stats`/`TOON_STATS` are off, and `toon` (with `[stats]` stderr when `--stats`/`TOON_STATS`
  is set) when `--fields` or `--stats` is given, respecting `--format toon`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`, `-q`, and `@tty`.
  Cases: toonr_qlist_*, toonr_qrun_*
- **S37.5** `show --format toon` and `BR_OUTPUT_FORMAT=toon show` with no issue IDs resolve the ID from `.beads/last-touched` and emit TOON
  (with `--stats` when requested, suppressing terminal colors under `@tty`). `list`, `search`, `ready`, and `blocked` with slice-03 options
  (`--fields`, `--priority`, `--assignee`, `--sort`, `--offset`, `--reverse`, `--deferred`, `--overdue`, `--parent`, `--epic`, `--brief`,
  `--title-contains`) support `--format toon`, `--stats`, `BR_OUTPUT_FORMAT` (`toon`/`json`, including `BR_OUTPUT_FORMAT=json list --fields ...`),
  and `TOON_DEFAULT_FORMAT`; `list` uses streamed `toon_list` iff `--fields` is absent and `--stats`/`TOON_STATS` are off, and `toon` otherwise.
  Cases: toonr_show_*, toonr_list_*, toonr_search_*, toonr_ready_*, toonr_blocked_*
