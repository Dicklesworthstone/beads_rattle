# Notes on slice 79-last-refusals (`lastref_`, round 2)

- Scope: the last 11 refused cases in `join-37` (21,936 passed + 11 agreed refusals = 21,947 total).
- Tree: `trees/79-last-refusals/` (copy of `join-37`).
- Prefix: `lastref_` (in `slices/79-last-refusals/prefix`).
- Clauses: `S99.1`–`S99.3`, plus updated `S24.2`, `S24.4`, `S24.11`, `S52.7`, `S62.6` in `slices/79-last-refusals/SPEC.md`.
- Discrepancy numbers: none added (`DISC-179`/`DISC-279` unused); `differences.tsv` is empty.
- Not planted (round-2 rules).
- Result: **10 of 11 answered** (all 7 `DISC-041` + all 3 `DISC-025`); **1 left refused** (`db_ready_link`, `DISC-022`).

## Answered Cases (`slices/79-last-refusals/answered.txt`, 10 of 11)

1. **`DISC-041` — all 7 cases answered**:
   - `setting_where_tty`, `setting_info_tty`, `setting_cfg_set_tty`, `ttyp_where`, `ttyp_info`, `ttyp_cfg_set_new`, `ttyp_cfg_set_update`.
   - After the `join-31` golden recapture, `ORACLE_WS` path length is uniform (33 bytes) across `cases`, `run`, `run-all`, and `random`, removing the old slice-32 blocker.
   - Wired `beads_rattle::panels::{where_rich, info_rich, config_set_rich}` in `shell/src/setting.rt`, removing `DISC_041` and all three `OutMode::Rich` refusals.
   - Extended `beads_rattle/specs/Panels.antt` and `beads_rattle/src/panels.rt` (`info_proj_opt_row` / `info_proj_opt` / `info_rich`) so `info --projections @tty` renders the `Graph projections` section matching `br-src/src/cli/commands/info.rs:709-757`.
   - Moved `config set` `OutMode::Rich` rendering after `write_config_atomically` and added `old_yaml_config_val` to show the `Previous` row when overwriting an existing key.
   - `lastref_cfgset_tty_user_scope` (and `try.py`'s `p1_cfg_set_user`) isolate user-scope writes via `@HOME=myhome`.

2. **`DISC-025` — all 3 cases answered**:
   - `envk_sess_pol_one_s1`, `envk_sess_pol_two_def`, `envk_sess_pol_two_blank` (and `envk_sess_pol_two_s1` passes `errors` with `same: 1, differ: 0`).
   - Added proved `CapEvidence` record and pure spec/code functions in `alone/types.antt`, `beads_rattle/specs/SetupRest.antt`, `beads_rattle/src/setup_rest.rt`, and `beads_rattle/proofs/Invariants.antt`: `cap_session_key`, `cap_check_decision`, `cap_warning_display`, `cap_violation_display`, `cap_evidence_json`, and `wrap_updated_with_warnings`.
   - Separated `workflow.capacity` from `pol.has_workflow_other` in `shell/src/setup.rt`; added `CapPolicy` parsing, `br-src/src/close_policy.rs:1605-2255` validation (`diagnose_policy_capacity_err`, hooked into `shell/src/doctordb.rt::diagnose_policy_err`), and `evaluate_workflow_capacity` covering repository `statuses`/`groups`/`admission`, `all`/`leaf_work`/`roots`/`weighted` counting, all six scopes (`repository`, `actor`, `assignee`, `harness`, `session`, `subtree`), DB `capacity_occupancy` and active `capacity_exemptions` tables, soft-warning sorting and wrapping (`{"updated":[...],"warnings":[...]}` in JSON/TOON; `Warning: ...` on stderr in plain text), and hard violations via `brerror::workflow_capacity_exceeded`.
   - Added `harness: Option<Vec<u8>>` to `Asked` in `shell/src/lib.rt` (`--harness`) and wired `evaluate_workflow_capacity` into `updating` before `finished(...)`, without taking extra `.br-jsonl-write` locks on hard failure (matching `br` when an existing up-to-date `beads.db` is opened).

## Remaining Refusal (1 of 11)

- **`db_ready_link` (`DISC-022`)**: `cases.py:1642` (`DATABASE_LINK`, `["@bundle", "ready", "--json"]`, where `.beads/beads.db` is `link:real.db`).
  - `br-src/src/storage/sqlite.rs:18056-18098` (`StableSchemaSource::open_optional`): real `br 0.7.6` checks `std::fs::symlink_metadata(path)` and opens with `O_NOFOLLOW | O_CLOEXEC`, refusing symlinked `beads.db` with `SyncConflict` (exit 7) whenever `--no-db` is absent.
  - `legacy/oracle.py:72,330,397`: `WITHOUT_DATABASE = ("ready", "blocked")` causes `oracle.py` to inject `--no-db` for `br` alone when `args[0]` is `ready` or `blocked` (`br --no-db ready --json` exits 0), while invoking the port without `--no-db` (`beads ready --json`).
  - Confirmed live against `br 0.7.6` via `left_db_ready_link_direct` and `lastref_ready_link_direct_json` (`["@bundle", "--json", "ready"]`, exiting 7 on both) vs `left_db_ready_link_nodb` and `lastref_ready_link_nodb_json` (`["@bundle", "ready", "--no-db", "--json"]`, exiting 0 on both).
  - Answering `db_ready_link` without modifying `legacy/oracle.py` (forbidden) would break `left_db_ready_link_direct` / `lastref_ready_link_direct_json` and diverge from real `br 0.7.6`. Left refused under `DISC-022`.

## Changed Files

- `alone/types.antt`: added `CapEvidence`.
- `beads_rattle/specs/Panels.antt`: extended `info_rich` with `info_proj_opt_row` / `info_proj_segs` / `info_proj_opt` (`Graph projections`).
- `beads_rattle/src/panels.rt`: added `push_info_proj_opt_row` / `push_info_proj_opt` in `info_rich`.
- `beads_rattle/src/setting.rt`: made `pub fn info_resolved_prefix`.
- `beads_rattle/specs/SetupRest.antt`: added S99.2 `cap_session_key`, `cap_check_decision`, `cap_warning_display`, `cap_violation_display`, `cap_evidence_json` (`_1`–`_4`), `cap_warning_json_rows`, `strip_trailing_lf`, `wrap_updated_with_warnings`.
- `beads_rattle/src/setup_rest.rt`: implemented and proved all S99.2 spec functions using `crate::lint::push_bytes`.
- `beads_rattle/proofs/Invariants.antt`: added `setup_rest-push_cap_warning_json_rows`.
- `beads_rattle/proofs/Lib.antt`: registered `VectorsLastRefusals`.
- `shell/src/setting.rt`: removed `DISC_041`; wired `where_rich`, `info_rich` (with projections), `config_set_rich` (with `old_yaml_config_val`).
- `shell/src/setup.rt`: separated `workflow.capacity` from `pol.has_workflow_other`; added `CapPolicy` parser, `diagnose_policy_capacity_err`, and `evaluate_workflow_capacity`.
- `shell/src/doctordb.rt`: called `crate::setup::diagnose_policy_capacity_err(&bytes)` in `diagnose_policy_err`.
- `shell/src/lib.rt`: added `harness` to `Asked`; wired `setup::evaluate_workflow_capacity`, soft-warning formatting, and hard-violation reporting in `updating`.
- `slices/79-last-refusals/`: `prefix`, `answered.txt`, `differences.tsv`, `DISCREPANCIES.md`, `SPEC.md`, `cases.py` (91 `lastref_*` cases), `vectors.py` (6 equations in `VectorsLastRefusals`), `random.py`, `NOTES.md`, `try.py`.

## Gate Results

- `cases`: `0 captured, each 3 times with equal results; 22038 in all` (exit 0; 91 `lastref_*` cases captured cleanly).
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 31, "declarations": 2087, "not_admitted": 0, "left_to_the_build": [], "only_equations": 6, "stand_in_types": true, "seconds": 0.98, "project": null}` (exit 0).
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0).
- `run`: `91 of 91 cases match the original (stderr not compared). 21947 others weren't asked` (`{"verdict": "PART", "passed": 91, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 91, "left_out": 21947, "stderr": false}`, exit 0).
- `run-all`: `22031 of 22038 cases match the original (stderr not compared), and 1 are refused as agreed in DISC-022` (`{"verdict": "FAIL", "passed": 22031, "refused_as_agreed": 1, "failed": 6, "unclear": 0, "pending": 0, "cases": 22038, "left_out": 0, "stderr": false}`).
  - All 10 `answered.txt` cases and all 91 `lastref_*` cases pass; `refused_as_agreed` dropped from 11 to 1 (`db_ready_link`, `DISC-022`).
  - The 6 failures (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`) are the exact 6 shared-oracle-home `config path` cases caused by the stray user config file written during early `ask` probing (per Joiner rule 3, not removed or touched).
- `errors all`: `{"verdict": "FAIL", "cases": 7033, "same": 7003, "differ": 30, "answered": 6974, "answered_differ": 1, "answered_not_captured": 0, "not_captured": 78}` (`errors envk_sess_pol_two_s1`: `PASS`, `same: 1, differ: 0`).
  - The single `answered_differ` (`dmgr_alias_show_later_json`, `show a-1 --json` on a schema-aliased DB with no `policy.yaml`) is a pre-existing `join-37` oversight in `shell/src/doctordb.rt:5205-5215`: when `join-37` routed `show`'s `source_named_for` error through `report_read_failure_ex` (`shell/src/lib.rt:5778`), it copied `store::diagnose_show_wide_btree` from `report_show_read_failure` (`doctordb.rt:5054`) but omitted `crate::conflict::check_schema_alias_db_err(name)` (`doctordb.rt:5057`). Unrelated to slice 79 and left untouched.
- `dbafter`: `{"cases": 57, "equal": 55, "differ": 2, "by_place": [["list --json", 2]]}` (exit 0).
  - The 2 differences (`lastref_cap_sess_db_occ_other`, `lastref_cap_exempt_ok`) are on `DATABASES["rich"]` issue `a-3`, which already has `updated_at == NOW` (`2026-09-21T14:13:20`) in `rich`'s `beads.db`; because the port's normal auto-flush updates `issues.jsonl` without rewriting `beads.db`, `list --json`'s merge ties on `updated_at == NOW` and keeps the DB row's pre-existing `status: "open"`.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 893, "7": 107}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0).
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 888, "7": 112}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0).
- `ready`: `gates not run: 0, stale: 0` (exit 0).

## OPEN
- None.
