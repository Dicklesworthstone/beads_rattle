
## S41. Folder setup, configuration, policy, routing, `show --no-db`, and `inherited_context`

Updates to earlier clauses (round 2):

- **S13.1** Workspace discovery honors `BEADS_DIR`, `BD_DB`/`BD_DATABASE`/`BEADS_DB` (deriving `.beads` / `_beads` when present),
  `.beads` and `_beads` directories, `.beads/redirect` chains (up to 10 hops, cycle-checked, ending in `.beads` or `_beads`),
  symbolic links to `.beads`/`_beads`, and linked git worktrees (`.git` file with `gitdir:` and `commondir`, or trailing
  `worktrees/<name>`, falling back to the local directory for submodules).
  Cases: setupx_ws_*
- **S13.5** Configuration merges four YAML/env layers (`~/.beads/config.yaml`, `~/.config/beads/config.yaml` else `~/.config/bd/config.yaml`,
  `<beads_dir>/config.yaml`, `BD_*` / `BEADS_*` env vars) over SQLite `config` table rows, splitting startup and runtime keys,
  honoring `no-db`, `no-auto-import`, `sync.auto_import`, `no-auto-flush`, `sync.auto_flush`, `no-history`, `sync.history_enabled`,
  `lock-timeout`, `actor`, `db`, `display.color`, `issue_prefix`/`prefix`, `default_priority`, `default_type`, `min_hash_length`,
  `max_hash_length`, `max_collision_prob`, and `inherited_context.enabled`.
  Cases: setupx_cfg_*
- **S15.2** `sync --status` and `sync --flush-only` resolve `metadata.json` (`database`, `jsonl_export`), `BEADS_JSONL`,
  `db:` sibling JSONL, `config.yaml` `no-db: true`, and tolerate `external:` dependencies when counting unique/outgoing JSONL IDs.
  Cases: setupx_sync_ext_*
- **S17.2** `create`, `create --file` and `q` load `issue_prefix`/`prefix`, `default_priority`, `default_type`, `min_hash_length`, `max_hash_length`,
  and `max_collision_prob` across all config layers and SQLite `config` rows, and allow creating the first issue when `issues.jsonl`
  does not exist yet.
  Cases: setupx_cfg_*, setupx_ws_no_file_create
- **S21.1** `show` supports `--no-db` in both JSON and plain-text modes, and emits `inherited_context` when enabled via
  `BR_INHERITED_CONTEXT` or `config.yaml` `inherited_context.enabled: true` (omitted under `--no-db`).
  Cases: setupx_show_nodb_*, setupx_inh_*

New clauses:

- **S41.1** YAML 1.2 scalar formatting and 65..128-bit integer rejection: unquoted integers strictly between `2^64 - 1` and `2^128 - 1`
  (or signed negative integers below `-2^63` down to `-2^128`) in decimal, `0x`, `0o`, or `0b` are rejected; integers above `2^128 - 1`
  are kept as floats/strings; base-prefixed `u64` literals format as base-10, positive scientific notation `MeE` (`E <= 15`) formats
  with trailing `.0`, booleans normalize to `true`/`false`, double-quoted escapes (`\xHH`, `\uHHHH`, single escapes) and single-quoted
  `''` unescape per YAML 1.2.
  Cases: setupx_yaml_*
- **S41.2** Hash-length sizing (`optimal_hash_len`): given existing issue count `n`, `min_hash_length` (default 3), `max_hash_length`
  (default 8), and `max_collision_prob` (default `0.25`, fixed-point parts per `10^12`), pick the smallest length `L` in
  `min_len..=max_len` with birthday collision probability `1 - exp(-n^2 / (2 * 36^L)) < max_collision_prob`, computed in fixed-point
  arithmetic scaled by `10^18`, falling back to `max_len`. What counts as a length and as a chance S116.2 says.
  Cases: setupx_cfg_hash_*
- **S41.3** `default_priority` accepts `0..4` or `P0..P4`/`p0..p4` (trimmed) and errors otherwise; `default_type` takes any text of up to 50 characters.
  S116.3 says both in full, and S116.4 in which order they are checked.
  Cases: setupx_cfg_priority_*, setupx_cfg_type_*, setupx_cfg_q_defaults
- **S41.4** `.beads/policy.yaml` workflow rules: `workflow.status_groups.ready` (lowercased, trimmed, deduplicated; defaulting to
  `["open"]`) selects ready statuses; when `workflow.strict: true` and `workflow.statuses` is non-empty, `ready` rejects configured
  ready statuses outside `workflow.statuses`, and `create`/`update` reject statuses outside `workflow.statuses`. `list --status`
  accepts any status named in `workflow.statuses`.
  Cases: setupx_policy_*
- **S41.5** `.beads/routes.jsonl` and `mayor/town.json` routing: parses JSONL `{prefix, path}` entries (ignoring blank and `#` lines),
  matches an issue ID's prefix through its last `-` (inclusive) against local routes then town routes (`mayor/town.json`), and
  executes routed commands in the target tracker after following redirects.
  Cases: setupx_route_*
- **S41.6** `ready` with custom ready status groups renders both JSON and plain text using the same key ordering and blocker rules as
  default `ready`.
  Cases: setupx_policy_ready_*
- **S41.7** `show --no-db` (JSON and text): reads all issues including wisps from JSONL, preserves raw JSONL `labels` and `comments`
  order, synthesizes `[missing issue: <id>]` placeholders (`status: "tombstone"`, `priority: 2`) for dangling dependencies, lowercases
  `dependency_type` without rewriting underscores, omits `rollup`, and emits `closed_at`/`Closed:` only when present in JSONL.
  Cases: setupx_show_nodb_*
- **S41.8** `inherited_context`: when enabled (`BR_INHERITED_CONTEXT` not `0`/`false`/`no`/empty, else `config.yaml`
  `inherited_context.enabled: true`) and not `--no-db`, walks `parent-child` edges (cycle-checked, skipping tombstones/deleted) to
  collect non-empty `agent_context` from the nearest epic or root ancestor and immediate parent. `show --json` appends
  `"inherited_context":[...]` to each issue object; `show` text prepends deduplicated `--- Inherited context ... ---` blocks; `update`
  text appends deduplicated blocks when transitioning to `in_progress`.
  Cases: setupx_inh_*
- **S41.9** `sync` external-dependency counting: when `fast::read` rejects a JSONL line solely due to an `external:` dependency target,
  counts unique issue IDs, outgoing non-wisp count, and wisp absence directly from valid JSONL objects.
  Cases: setupx_sync_ext_*
- **S41.10** `close_policy` gates on `br close`: evaluates all five close-policy gates in `.beads/policy.yaml` in `br`'s exact order —
  `require_close_reason` (`min_length` in Unicode scalar values of trimmed `--reason`, default 20, `0` disables; optional `regex`,
  S109), `require_acceptance_criteria_satisfied` (unchecked `- [ ]`/`* [ ]`/`+ [ ]` items across `acceptance_criteria`,
  `description`, `design`, `notes`, respecting `## Acceptance Criteria` sections and fenced code blocks),
  `forbid_self_close_after_in_progress` (rejecting when the closing actor matches the most recent `status_changed` to `in_progress`
  actor in SQLite `events` ordered by `(created_at DESC, id DESC)`), `require_typed_references` (`kind:value` tokens against
  `required_kinds` or built-in kinds `commit`, `pr`, `reviewer`, `investigation`, `agent-mail`, `dashboard`), and
  `forbid_close_with_deferred_dependents` (rejecting when any `blocks` dependent has `deferred` status). Rejects when any gate fires
  without `--bypass-policy`, rejects `--bypass-policy` when `allow_bypass: false`, and when `--bypass-policy --bypass-reason` waives
  at least one fired gate under `allow_bypass: true`, exports `bypassed_policy`, `bypass_reason`, and `policy_gates_fired` in `issues.jsonl`.
  Cases: setupx_cpol_*
