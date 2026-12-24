# Specification of slice 75-review-coord (S95)

Round-2 review of `agents`, `capacity`, `gate`, `coordination`, `scheduler`, `q`, and `query` across JSON, text, TOON, quiet, partial IDs, policy YAML, stale-DB auto-import, and post-write database equality (`dbafter`).

## S95.1: YAML sequence-of-mappings parsing in `.beads/policy.yaml`

`shell/src/setup.rt::parse_yaml_seq` parses inline block mapping items (`- key: val` with optional sibling keys aligned at the first key's column, plus nested sequences/mappings), alongside existing flow maps (`- {key: val}`) and scalars. Policy files using `workflow.gates` `require_all: - min_reviewers: 2` and `require_if: - label: ...\n  gate: ...` now load cleanly across all commands (`show`, `list`, `ready`, `gate`, `coordination`, `scheduler`, `capacity`). Covered by `revcoord_gate_*`.

## S95.2: `br gate list` with `workflow.gates` (`gated_transitions`, answers `DISC-025`)

Replaces the `workflow.gates` refusal on `gate list` (updating S25.2–S25.4). `Gate.gate_list_with` computes `gated_transitions` for every rule in `workflow.gates` (in ascending key order, matching `BTreeMap`) whose `from` status matches the issue's current status case-insensitively (`revcoord_gate_list_*`):
- Required gates combine `require_all` and matching `require_if` entries (`label` matched case-insensitively; non-empty `priority` matched by exact membership), deduplicated by canonical gate id (`min_reviewers` for `MinReviewers(n)`, else gate name, case-insensitively), taking `max(n)` when multiple `min_reviewers` rules apply.
- Effective verdicts filter `gate_result_history` (sorted by `id` ascending) by `(issue_id, from_status ci, to_status ci, status_revision == current_rev)`, taking the latest verdict per `(gate ci, provider ci)`.
- `Named(name)` is satisfied when any effective verdict with `gate ci == name` has `passed == true`. `MinReviewers(n)` is satisfied when at least `n` distinct lowercased reviewer providers (`== "reviewer"` or starting with `"reviewer:"` / `"reviewer-"`) have an effective `passed == true` verdict.
- JSON emits `gated_transitions: [{"from", "to", "gates": [{"gate", "satisfied"}], "satisfied"}]`. Text appends `\nRequired gates for next transitions:\n` with `  <from> -> <to> [OK|BLOCKED]\n` and `    <gate>: satisfied|missing\n` when non-empty.

## S95.3: `br gate report` policy, TOON, partial ID, auto-import, and sanitization (updates S42.3)

Covered by `revcoord_gate_rep_*`:
- `DbWrite.gate_report_policy` uses `Gate.required_gates_for` so `gate report` honors `min_reviewers` gates, exact `priority` lists, and case-insensitive `label` conditions.
- `DbWrite.gate_report_with_to` lowercases both `from_status` and `to_status` before storing and formatting.
- `DbWrite.gate_report_text` sanitizes `gate`, `provider`, `issue_id`, `from_status`, and `to_status` with `clean 0`.
- `shell/src/dbwrite.rt::run_gate_report` honors TOON format (`BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon`), auto-imports stale `issues.jsonl` into `beads.db` while preserving auxiliary tables, resolves partial/prefix-stripped IDs, and reads `status_revision` for the resolved issue ID.

## S95.4: `br capacity` partial ID resolution and stale-DB auto-import (updates S30.7, S42.5)

Covered by `revcoord_cap_*`:
- `Auditing.capacity_exemptions` resolves optional `asked_id` via `Relations.resolve_id` (supporting exact case-insensitive and unique partial IDs).
- `shell/src/dbwrite.rt::run_capacity_mutate` (`capacity exempt`, `renew`, `revoke`) auto-imports stale `issues.jsonl` into `beads.db` and resolves partial/prefix-stripped IDs before looking up or mutating `capacity_exemptions`.

## S95.5: `br coordination status` ready status group and `capacity` snapshot (updates S30.1–S30.4)

Covered by `revcoord_coord_*`:
- `Coordination.coordination_status_with` accepts `ready_statuses`, `cap_rules`, `cap_providers`, and `cap_exs`.
- `workspace.ready` counts ready issues under `workflow.status_groups.ready` (validated via `SetupMore.validate_ready_status_group`, defaulting to `[open]`).
- When `workflow.capacity` is active (`statuses` sorted by key, then `groups` sorted by key, counting mode `all`), JSON/TOON output appends `"capacity": [...]` after `"claims"`. Each entry computes `counted`, `exempt` (omitted when 0; active, non-expired at `now`, authorized provider), optional `soft_limit`, `hard_limit`, `remaining` (`hard.saturating_sub(counted)`), `state` (`over-hard` / `at-hard` / `soft-limit` / `healthy`), `counting_mode: "all"`, and `policy_path`. Text output omits capacity (matching `br`). Acting-only `scopes` (`actor`/`harness`/`session`) with empty `capacity_occupancy` emit no scoped rows; populated acting scopes or other scope kinds refuse honestly.

## S95.6: `br scheduler` ready status group (updates S30.5–S30.6)

Covered by `revcoord_sched_*`:
- `Scheduler.schedule_with` selects ready candidates using `SetupMore.ready_items_in` under the validated `workflow.status_groups.ready` (defaulting to `[open]`).

## S95.7: `br agents` non-fatal backup failures (updates S33.9–S33.12)

Covered by `revcoord_ag_*`:
- In `shell/src/agents.rt` (`--add`, `--remove`, `--update`), when creating the `.md.bak` backup fails (e.g. `.md.bak` is a directory, symlink, or unwritable), the port writes a warning to stderr and still performs the write with `backup_path: null` in JSON and no `Backup created:` line in text.

## S95.8: `br q` and `br query` regression coverage (verifies S29.7, S34.5–S34.6, S42.4)

- `revcoord_q_*`: verifies `br q` shortcuts (`-t`, `-p`, `-l`, `-d`/`--body`, `-e`/`--estimate`, `--parent`, multi-word titles, `--no-db`, `--no-auto-flush`, `-q`, TOON) and post-write DB state (`dbafter`).
- `revcoord_qsave_*`, `revcoord_qlist_*`, `revcoord_qrun_*`, `revcoord_qdel_*`: verifies all 21 `SavedFilters` fields, CLI override merging (`--assignee` vs `--unassigned`, `--status`, `--limit`), CSV/TOON/JSON/long/text outputs, validation errors, and post-write DB state (`dbafter`).

## S25.2–S25.4 (updated by S95.2)

`br gate list` evaluates configured `workflow.gates` transitions into `gated_transitions` (JSON/TOON) and `Required gates for next transitions:` (text), answering `gated_list_policy_json` (`DISC-025`).

## S30.1–S30.7 (updated by S95.4, S95.5, S95.6)

`coordination status` honors `workflow.status_groups.ready` and emits `capacity` in JSON/TOON; `scheduler` honors `workflow.status_groups.ready`; `capacity exemptions` resolves partial issue IDs.

## S33.9–S33.12 (updated by S95.7)

`agents --add`/`--remove`/`--update` treat backup creation errors as non-fatal warnings with `backup_path: null`.

## S42.3, S42.5 (updated by S95.3, S95.4)

`gate report` supports TOON, `min_reviewers` / exact `priority` lists, lowercased `from_status`/`to_status`, terminal sanitization, partial IDs, and stale-DB auto-import; `capacity exempt`/`renew`/`revoke` support partial IDs and stale-DB auto-import.
