# Slice 75-review-coord NOTES

Status: **READY** (round-2 review rebased onto `join-41`, which includes slices 51/72/78).
- Note on rebase onto `join-41`: Resolved all 19 points from `REBASE.md` (`beads_rattle/specs/DbWrite.antt`, `beads_rattle/src/setup_more.rt`, `shell/src/coordination.rt`, `shell/src/dbwrite.rt`, `shell/src/gate.rt`, `shell/src/setup.rt`), unified duplicate `resolve_db_issue_id` and updated `diagnose_gate_report_err` to take `&[PolicyTrans]`, preserved slice 78's structured error reporting (`report_not_initialized_or_fail`, `report_ruled_failure`, `diagnose_show_id_err`) and full `policy.yaml` validation in `gate.rt`, and cleared `answered.txt` because `gated_list_policy_json` is already answered by `slices/51-setup-rest/answered.txt` in `join-41`.
Tree: `trees/75-review-coord/` (copy of `join-33`, baseline conform PASS 21,736 + 24 agreed, 0 failed).
Prefix: `revcoord_` (in `slices/75-review-coord/prefix`).
Commands under review: `agents`, `capacity`, `gate`, `coordination`, `scheduler`, `q`, `query`.
Not planted (round-2 rules).

## Summary of Differences Found and Fixed

Found **12 distinct root-cause differences** (33 baseline `run` failures across 258 `revcoord_` cases, 31 baseline `dbafter revcoord_` diffs, plus 1 previously refused `DISC-025` case `gated_list_policy_json`). All 12 were fixed in place with zero new refusals (`answered.txt`: `gated_list_policy_json`):

1. **YAML sequence-of-mappings parser (`shell/src/setup.rt`)**: `parse_yaml_seq` previously failed on inline block mapping sequence items (`- key: val` followed by sibling keys aligned at `item_col`), preventing `.beads/policy.yaml` files with `workflow.gates` `require_all: - min_reviewers: 2` or `require_if: - label: ... / gate: ...` from loading. Fixed by adding `parse_yaml_map_val` and `parse_yaml_map_more`.
2. **`agents` backup failure fatality (`shell/src/agents.rt`)**: `--add`, `--remove`, and `--update` previously aborted with exit 7 when `.md.bak` creation failed (e.g., `.md.bak` is a directory, symlink, or unwritable). `br` logs a warning to stderr and still writes the target file with `backup_path: null` (JSON) and no `Backup created:` line (text). Fixed via `try_backup`.
3. **`gate list` `workflow.gates` evaluation & `DISC-025` (`beads_rattle/src/gate.rt`, `shell/src/gate.rt`, `shell/src/store.rt`)**: `gate list` previously refused whenever `policy.yaml` configured `workflow.gates` and hardcoded `gated_transitions: []`. Implemented and proved `Gate.gate_list_with` (handling `require_all`, `require_if` by case-insensitive `label` and exact `priority` lists, `min_reviewers` distinct `reviewer`/`reviewer:`/`reviewer-` providers, `status_revision` filtering from `events`, and both JSON and text `Required gates for next transitions:` output). Answered `gated_list_policy_json` (`DISC-025` answered in part; remaining `DISC-025` refusals are on commands outside slice 75 such as `epic` and `update` session-capacity scopes).
4. **`gate report` `min_reviewers` and `priority` list policy rules (`beads_rattle/src/dbwrite.rt`, `shell/src/dbwrite.rt`)**: `gate report` previously only handled simple named gates and missed `min_reviewers` and `priority: [0, 1]` list conditions. Implemented and proved `DbWrite.gate_report_policy` delegating to `Gate.required_gates_for`.
5. **`gate report` uppercase `--to` status normalization (`beads_rattle/src/dbwrite.rt`)**: `gate_report_with_to` previously preserved uppercase `--to` (e.g. `CLOSED`), diverging from `br` in both `gate_result_history.to_status` and JSON/text output. Fixed by lowercasing `from_status` and `to_status`.
6. **`gate report` text output control-character sanitization (`beads_rattle/src/dbwrite.rt`)**: `gate_report_text` previously printed raw bytes for `gate`, `provider`, `issue_id`, `from_status`, and `to_status`. Fixed to sanitize via `clean 0` / `push_clean`.
7. **`gate report` TOON output (`shell/src/dbwrite.rt`)**: `run_gate_report` previously refused `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon`. Removed refusal and wired `toon::print_plain`.
8. **`gate report` stale-DB auto-import, partial ID resolution, and post-resolution `status_revision` (`shell/src/dbwrite.rt`)**: `run_gate_report` previously skipped stale-JSONL auto-import, required exact IDs, and queried `status_revision` before ID resolution. Added `hydrate_db_with_import`, `resolve_db_issue_id`, and `db_status_revision` (called after resolution).
9. **`capacity exemptions` partial ID resolution (`beads_rattle/src/auditing.rt`)**: `capacity_exemptions` previously only matched exact case-insensitive IDs. Updated `resolve_opt_id` to use `relations::resolve_id`.
10. **`capacity exempt`/`renew`/`revoke` stale-DB auto-import and partial ID resolution (`shell/src/dbwrite.rt`)**: `run_capacity_mutate` previously lacked stale-JSONL auto-import and partial/prefix-stripped ID resolution. Wired `hydrate_db_with_import` and `resolve_db_issue_id`.
11. **`coordination status` `workflow.status_groups.ready` and `capacity` snapshot (`beads_rattle/src/coordination.rt`, `shell/src/coordination.rt`, `shell/src/setup.rt`, `shell/src/store.rt`)**: `coordination status` previously counted ready issues only for `open` and omitted `"capacity": [...]` in JSON/TOON when `workflow.capacity` is configured. Implemented and proved `Coordination.coordination_status_with` (honoring `workflow.status_groups.ready`, repository `statuses`/`groups`, active/non-expired/authorized exemptions, `soft_limit`, `hard_limit`, `remaining`, `state`, `counting_mode`, `policy_path`; acting-only `scopes` with empty `capacity_occupancy` emit no scoped rows to preserve `envk_sess_pol_coord`).
12. **`scheduler` `workflow.status_groups.ready` (`beads_rattle/src/scheduler.rt`, `beads_rattle/src/setup_more.rt`, `shell/src/scheduler.rt`)**: `scheduler` previously ignored `workflow.status_groups.ready`. Exported `SetupMore.ready_items_in` and implemented/proved `Scheduler.schedule_with`.

No differences were found in `q` or `query` across all new cases (including all 21 `SavedFilters` fields, CLI override merging, `--parent`, `-e`, `--no-db`, `--no-auto-flush`, TOON, `-q`, and `dbafter` post-write tables).

## Older Clauses Updated (recorded in `slices/75-review-coord/SPEC.md`)

- **S25.2–S25.4** (updated by S95.2): `gate list` now evaluates `workflow.gates` into `gated_transitions` (JSON/TOON) and `Required gates for next transitions:` (text), answering `gated_list_policy_json` (`DISC-025`).
- **S30.1–S30.4** (updated by S95.5): `coordination status` now honors `workflow.status_groups.ready` and emits `capacity` in JSON/TOON.
- **S30.5–S30.6** (updated by S95.6): `scheduler` now honors `workflow.status_groups.ready`.
- **S30.7** (updated by S95.4): `capacity exemptions` now resolves partial issue IDs.
- **S33.9–S33.12** (updated by S95.7): `agents --add`/`--remove`/`--update` treat `.md.bak` failure as a non-fatal stderr warning with `backup_path: null`.
- **S42.3** (updated by S95.3): `gate report` now supports TOON, `min_reviewers` / exact `priority` lists, lowercased `from_status`/`to_status`, control-character sanitization, partial IDs, and stale-DB auto-import.
- **S42.5** (updated by S95.4): `capacity exempt`/`renew`/`revoke` now support partial IDs and stale-DB auto-import.

## Files and Functions Changed

- `alone/types.antt`: added stand-in types `PolicyGateSpec`, `PolicyCond`, `PolicyTrans`, `GateRev`, `EffGate`, `CapRule`.
- `beads_rattle/specs/Auditing.antt`, `beads_rattle/src/auditing.rt`: `resolve_opt_id`, `capacity_exemptions`.
- `beads_rattle/specs/DbWrite.antt`, `beads_rattle/src/dbwrite.rt`: `gate_report_with_to`, `gate_report_text`, `gate_report_policy`.
- `beads_rattle/specs/Gate.antt`, `beads_rattle/src/gate.rt`, `beads_rattle/proofs/{Gate,Invariants,Lib}.antt`: `PolicyGateSpec`, `PolicyCond`, `PolicyTrans`, `GateRev`, `EffGate`, `required_gates_for`, `eval_policy_transitions`, `push_trans_json_rows`, `push_trans_text_rows`, `has_matching_trans`, `gate_list_with` (kept `gate_list` intact for `VectorsGate`).
- `beads_rattle/src/setup_more.rt`, `beads_rattle/proofs/SetupMore.antt`: exported `pub fn is_ready_in`, `pub fn ready_items_in`, `ready_in-placed`.
- `beads_rattle/specs/Coordination.antt`, `beads_rattle/src/coordination.rt`, `beads_rattle/proofs/{Coordination,Invariants,Lib}.antt`: `CapRule`, `push_json_cap_limits`, `cap_policy_path`, `push_json_cap_tail`, `push_json_cap_one`, `json_page_with`, `status_on_with`, `coordination_status_with` (kept `coordination_status` intact for `VectorsSwarm`).
- `beads_rattle/specs/Scheduler.antt`, `beads_rattle/src/scheduler.rt`, `beads_rattle/proofs/{Scheduler,Lib}.antt`: `schedule_on_with`, `schedule_with` (kept `schedule` intact for `VectorsSwarm`).
- `tool/src/main.rt`: wired `gate_list_with`, `coordination_status_with`, `schedule_with`.
- `shell/src/agents.rt`: `try_backup`, `run_add`, `run_remove`, `run_update`.
- `shell/src/setup.rt`: `parse_yaml_seq`, `parse_yaml_map_val`, `parse_yaml_map_more`, `load_gate_transitions`, `load_capacity_snapshot_policy`.
- `shell/src/store.rt`: `status_revisions`, `has_capacity_occupancy`.
- `shell/src/gate.rt`: `run` (removed `workflow.gates` refusal; wired `gate_list_with`).
- `shell/src/coordination.rt`: `run` (wired `load_capacity_snapshot_policy`, `has_capacity_occupancy`, `coordination_status_with`).
- `shell/src/scheduler.rt`: `run` (wired `load_ready_statuses`, `schedule_with`).
- `shell/src/dbwrite.rt`: `hydrate_db_with_import`, `resolve_db_issue_id`, `db_status_revision`, `run_gate_report`, `run_capacity_mutate`.
- `slices/75-review-coord/`: `prefix`, `cases.py` (258 cases), `answered.txt` (`gated_list_policy_json`), `SPEC.md`, `vectors.py` (29 equations in `VectorsRevCoord`), `random.py`, `NOTES.md`, `try.py`.

## Gate Results

- `cases`: `258 cases of the slice; 222 are answered by br`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 43, "declarations": 2684, "not_admitted": 0, "left_to_the_build": [], "only_equations": 29, "stand_in_types": true, "seconds": 1.71, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `258 of 258 cases match the original (stderr not compared). 21760 others weren't asked`
- `dbafter revcoord_`: `{"cases": 145, "equal": 130, "differ": 15, "by_place": [["status 7 and 4", 15]]}`
  - Note: All 130 succeeding DB reads and writes (every table/row/column) are 100% equal. The 15 `"status 7 and 4"` entries are validation-error cases (`revcoord_cap_*_err`, `revcoord_qsave_*_err`, `revcoord_qdel_missing_err`) where both real `br` and the port exit 4 (slices 46/47), while `db_after_check.py` compares oracle-normalized exit 7 against raw port exit 4.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 843, "7": 157}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 858, "7": 142}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `run-all`: `21989 of 22018 cases match the original (stderr not compared), and 23 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` (`"failed": 6`, `"refused_as_agreed": 23`)
  - Note on the 6 `run-all` failures (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`): all 6 are `config path` printing `User config: <home>/.config/beads/config.yaml (exists)` instead of `(not found)`. Verified via `./lane 75-review-coord ask` that real `br` itself prints `(exists)` and `User configuration: (empty)` on the build host right now because an empty `.config/beads/config.yaml` is present in the build host's shared oracle home directory. Slice 75 never touches `setting.rt` or `$HOME`. All 22,012 other cases (`21,989 passed + 23 refused_as_agreed`, down from 24 agreed because `gated_list_policy_json` is now answered) passed with 0 failures.
- `clauses`: 0 `revcoord_*` warnings (all 258 `revcoord_*` cases are named by S95 clauses in `slices/75-review-coord/SPEC.md`).
