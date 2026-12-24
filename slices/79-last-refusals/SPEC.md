## S99. Last refusals answered (`where`/`info`/`config set` rich panels, `workflow.capacity` & `BR_SESSION`, and `db_ready_link` parity)

- **S99.1** Rich `@tty` terminal panels for `where`, `info` (including `--schema` and `--projections`), and `config set` (project and user scope, new key and update with `Previous`, booleans/numbers/strings, nested keys, redirect, absent prefix, `@TERM=unknown`, `@TERM=dumb`, `--no-color`, `--json`, `-q`, `TOON`, `--no-db`, and `@COLUMNS=100` honoring PTY width 80):
  - `where` renders `beads_rattle::panels::where_rich` (`<prefix> Location` or `Beads Location`) when stdout is a rich terminal.
  - `info` renders `beads_rattle::panels::info_rich` (`Project Information`, including `Schema` when `--schema` is passed and `Graph projections` when `--projections` is passed) when stdout is a rich terminal.
  - `config set` performs the atomic YAML update first, then renders `beads_rattle::panels::config_set_rich` (`Config Set`, including `Previous` when overwriting an existing key) when stdout is a rich terminal.
  Cases: lastref_where_*, lastref_info_*, lastref_cfgset_*
- **S99.2** `update` (and peer commands `close`, `create`) under `.beads/policy.yaml` `workflow.capacity` and `BR_SESSION`:
  - `workflow.capacity` is parsed and validated independently from `workflow.required_fields` and `workflow.transitions`, reporting `VALIDATION_FAILED` (`workflow.capacity`) on invalid scopes, empty scopes, undeclared statuses, zero thresholds, or `soft > hard`.
  - `BR_SESSION` is trimmed; unset or whitespace-only `BR_SESSION` yields no session key so `workflow.capacity.scopes.session` limits do not apply (`envk_sess_pol_two_def`, `envk_sess_pol_two_blank`).
  - Batch transitions (including `--claim`, `--status`, repository `statuses`/`groups`, `scopes.{repository,actor,assignee,harness,session,subtree}`, DB `capacity_occupancy` rows, and active `capacity_exemptions` rows) are evaluated prospectively before touching disk:
    - Exceeding a hard limit (`prospective > current && prospective > hard_limit`) aborts without modifying `issues.jsonl` or `last-touched` and reports `WORKFLOW_CAPACITY_EXCEEDED` (exit 4 raw / exit 7 oracle) with structured JSON context and hint.
    - Reaching a soft limit (`prospective > current && prospective >= soft_limit`) succeeds and wraps JSON/TOON output as `{"updated":[...],"warnings":[...]}` (or prints `Warning: ...` on stderr in plain text, nothing in `-q`).
  Cases: lastref_cap_*
- **S99.3** `db_ready_link` symlinked database parity (`DISC-022`):
  - Real `br 0.7.6` rejects a symlinked `.beads/beads.db` on `ready` and `blocked` whenever `--no-db` is absent (`--json ready` / `--json blocked` exit 7), and succeeds when `--no-db` is passed (`ready --no-db --json`, `ready --no-db`, `blocked --no-db --json`). `db_ready_link` (`ready --json`) remains refused under `DISC-022` solely because `legacy/oracle.py` injects `--no-db` for `br` alone when `args[0]` is `ready` or `blocked`.
  Cases: lastref_ready_link_*, lastref_blocked_link_*

### Updated older clauses

- **S24.2** `where` answers rich terminal (`@tty`) output via `beads_rattle::panels::where_rich` (see S99.1).
  Cases: lastref_where_*
- **S24.4** `info` answers rich terminal (`@tty`) output (including `--schema` and `--projections`) via `beads_rattle::panels::info_rich` (see S99.1).
  Cases: lastref_info_*
- **S24.11** `config set` answers rich terminal (`@tty`) output via `beads_rattle::panels::config_set_rich` (see S99.1).
  Cases: lastref_cfgset_*
- **S52.7** Completes `DISC-041` rich terminal panels by enabling `where_rich`, `info_rich` (extended with `Graph projections`), and `config_set_rich` in `shell/src/setting.rt` (see S99.1).
  Cases: lastref_where_*, lastref_info_*, lastref_cfgset_*
- **S62.6** `BR_SESSION` with `.beads/policy.yaml` `workflow.capacity.scopes.session` is answered in full on `update` (removing the remaining 3 `DISC-025` refusals `envk_sess_pol_one_s1`, `envk_sess_pol_two_def`, `envk_sess_pol_two_blank`, see S99.2).
  Cases: lastref_cap_*
