# Slice 51 (`51-setup-rest`): Notes

## Scope (13 target cases; 5 `.sync.lock` cases left to slice 37)

Coordinator update: slice 37 already answers the 5 `.sync.lock` cases (`add_setup_lock_sync_folder`, `add_setup_lock_sync_read`, `add_setup_lock_sync_none`, `add_db_version_0_lock_sync_read_write`, `add_db_rich_aged_12_lock_sync_read_write`). Those 5 cases are left untouched (all `.sync.lock` checks in `shell/src/{lib,epic,links}.rt` remain identical to `join-21`).

Slice 51 answers the remaining **13** refused cases (12 `DISC-020`, 1 `DISC-025`):
- **S72.1 (Group D, 5 `DISC-020` cases)**: `add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file`, `add_db_lock_file_link_later_write`, `add_db_lock_file_read_later_write` — DB-only fallback on auto-flush failure (`.br_history` symlink/file/read-only dir, `.br-jsonl-write-<hash>.lock` failure) when `!no_db`, keeping `issues.jsonl` untouched and committing to SQLite (`beads.db`) with `dirty_issues` and accurate `jsonl_content_hash` / `jsonl_row_hashes`.
- **S72.2 (Group C, 5 `DISC-020` cases)**: `setup_ready_mode_folder_read`, `setup_ready_mode_folder_read_db`, `setup_ready_mode_folder_read_locks`, `setup_ready_mode_folder_read_no_file`, `setup_ready_link_lock` — `ready` and `blocked` in read-only `.beads/` (`mode:555`) or beside a non-writable/symlinked `.write.lock` (with no existing DB) fall back to reading `issues.jsonl` directly (matching `br --no-db`).
- **S72.3 (Group B, 1 `DISC-025` case — last remaining `DISC-025` refusal)**: `gated_list_policy_json` — `gate list` evaluates `.beads/policy.yaml` `workflow.gates` (`require_all`, `require_if`, `min_reviewers`, empty `{}` and YAML null rules, lexicographical raw-key `BTreeMap` order) against effective latest scoped verdicts in `gate_result_history` for `(issue_id, from_status, to_status, status_revision)` and renders `gated_transitions` in JSON, TOON, and plain text.
- **S72.4 (Group A, 2 `DISC-020` cases)**: `dbpath_underscore_beads_refused`, `dbpath_symlink_beads_refused` — global `--db PATH` accepts `_beads` directories and symlinks whose canonical target basename is `.beads` or `_beads` (refusing symlinks to other directory basenames and directories containing `redirect`), resolving `issues.jsonl` and workspace config inside the canonical beads directory for reads, writes, and `doctor`.

## Changed and new files

### Proved core, specs, and proofs (`#![total]`, zero manual lemmas)
- `alone/types.antt`: added stand-in records `setup_rest-PolicyGateSpec`, `setup_rest-PolicyCondGate`, `setup_rest-PolicyTransitionRule`, `setup_rest-GateStatus`, `setup_rest-TransitionStatus`, `setup_rest-EffectiveVerdict`.
- `beads_rattle/specs/SetupRest.antt` (new): AnTT specification for `S72.3` (`gate_list_with_policy` and helpers).
- `beads_rattle/specs/Lib.antt`: added `pub mod SetupRest`.
- `beads_rattle/src/setup_rest.rt` (new): `#![total]` proved implementation of `S72.3` (`PolicyGateSpec`, `PolicyCondGate`, `PolicyTransitionRule`, `GateStatus`, `TransitionStatus`, `EffectiveVerdict`, `gate_list_with_policy`).
- `beads_rattle/src/gate.rt`: widened visibility (`fn` -> `pub(crate) fn`) of `sorted_history`, `sorted_legacy`, `push_history_json_rows`, `push_legacy_json_rows`, `gate_text` (no behavioral or contract change).
- `beads_rattle/src/lib.rt`: added `pub mod setup_rest;`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsSetupRest`.
- `beads_rattle/proofs/Invariants.antt`: imported `Rattle.beads_rattle.specs.SetupRest as setup_rest` and added 19 loop invariant records for `setup_rest.rt`.

### Shell
- `shell/src/dbpath.rt`:
  - `is_beads_dir_name`, `resolve_explicit`, `discover_doctor_beads_dir`: allow `_beads` and symlinks whose canonical basename is `.beads` or `_beads`; use canonical directory basename (`_beads` or `.beads`) for `StandardDb` / `NamedDb` `jsonl_path` and `jsonl_dir`.
  - `read_target_issues`: fall back to `db_name = None` when `kind == setup::Kind::Plain` and `write::is_plain_nodb_fallback(name)`.
- `shell/src/setup.rt`:
  - `parse_yaml_map_value`, `parse_yaml_map_rest`, `parse_yaml_seq`, `parse_yaml_map`: support block mappings inside YAML sequences (`- min_reviewers: 1`, multi-line `- label: ...\n  gate: ...`).
  - `Policy::workflow_gates`, `parse_gate_spec`, `parse_priority_i32_to_u64`, `parse_cond_gate`, `split_transition_arrow`, `parse_workflow_gates`, `load_policy`: parse and validate `workflow.gates` (supporting `{}` and YAML null rules, rejecting unknown `GateSpec` keys / invalid `min_reviewers`, sorting by raw key bytes).
- `shell/src/gate.rt`:
  - `read_with_gates`: compute `store::status_revision(&state, &resolved)`.
  - `run`: remove `if pol.has_workflow_gates` refusal and invoke `beads_rattle::setup_rest::gate_list_with_policy` when `!pol.workflow_gates.is_empty()`.
- `shell/src/write.rt`:
  - `back_up_at`: reject symlink `.br_history` (`setup::is_link(hist.as_str())`) before `create_dir_all`.
  - `is_plain_nodb_fallback`: detect read-only beads dir or non-writable/symlinked `.write.lock` with no existing DB for `ready`/`blocked`.
- `shell/src/sqlwrite.rt`:
  - `row_hashes_of_jsonl`, `apply_deferred_mutation_ex`: preserve/recompute `jsonl_content_hash`, `jsonl_row_hashes`, and `last_import_time` against `disk_jsonl` when `was_imported` or when initializing a fresh/upgraded DB.
- `shell/src/lib.rt`:
  - `Opened::was_imported`, `opened_from`: remove upfront `setup::is_history_blocked`; record `was_imported` when `store::merge::is_importing` holds.
  - `commit_deferred_db`, `finished`, `closing`: fall back to `commit_deferred_db` when auto-flush fails (`file_locked_at`, `takes_file_at`, `back_up_at`, `replace_at`) and `!it.no_db` (keeping `needs_lock` on `NoChange | Skipped` and keeping `--no-db` exiting 7 on flush/history failure).
  - `run`: fall back to `db_name = None` on `Command::Ready | Command::Blocked` when `write::is_plain_nodb_fallback(name)` holds.
- `shell/src/epic.rt` & `shell/src/links.rt`:
  - Remove upfront `setup::is_history_blocked`; track `was_imported`; mirror flush-failure DB-only fallback in `epic::run`.

### Slice metadata and tests (`slices/51-setup-rest/`)
- `prefix`, `answered.txt` (13 cases), `differences.tsv` (empty), `SPEC.md` (`S72.1`–`S72.4`), `DISCREPANCIES.md` (`DISC-020`, `DISC-025`), `cases.py` (60 `setupr_` cases, 56 answered by `br`), `vectors.py` (18 equations in `VectorsSetupRest`), `random.py`, `try.py`.

## Rebase onto `join-32` (`join-31 + 57 + 60 + 37`)

Rebased cleanly from `join-21` onto `join-32`, resolving all 7 conflict points in `REBASE.md` plus the auto-merge gap in `shell/src/sqlwrite.rt`:
- `shell/src/sqlwrite.rt`: added `apply_deferred_mutation_full` combining `join-32`'s `source_repo_path` updates and `own_comment_dates` restoration with slice 51's `disk_jsonl` / `was_imported` / `row_hashes_of_jsonl` receipt tracking; delegated `apply_deferred_mutation_ex`, `apply_deferred_mutation_with_paths`, and `apply_deferred_mutation` to it.
- `shell/src/dbpath.rt` (`read_target_info_tomb`, Point 1): preserved `join-32`'s `doctordb::report_read_failure` on non-fallback paths while keeping slice 51's `Kind::Plain` read-only / broken `.write.lock` fallback to `db_name = None`.
- `shell/src/lib.rt` (Points 2–7):
  - Upgraded `commit_deferred_db` to include `join-32`'s `bootstrap_prefix_for` and `source_path_mutation` and call `sqlwrite::apply_deferred_mutation_full` (which also resolved the prior `setupr_flush_create_hist_{file,link}` `source_repo_path` diff in `dbafter`).
  - Preserved slice 37's `sync_shut` and `auto_flush_fail` branches in `finished` and `closing`, `join-32`'s `unchanged_on_disk`, `apply_flushed_source_paths` (skipped when `deferred_db_wrote`), and `doctordb::report_write_failure` on `--no-db` lock failures, while restoring slice 51's DB-only fallback on `.br_history` / file-lock auto-flush failure across `finished` (`plan` and non-`plan`) and `closing` (`done.status == 3`).
  - Preserved `join-32`'s `doctordb::report_read_failure_ex` in `run` while applying slice 51's `Kind::Plain` fallback (`write::is_plain_nodb_fallback`).

## Discrepancy status
- `DISC-020`: **0 remaining golden refusals across the entire `join-32` + slice 51 tree** (12 cases answered by slice 51 + 5 `.sync.lock` cases answered by slice 37 in `join-32`; `DISC-020` no longer appears in `run-all` `refused_as_agreed`).
- `DISC-025`: `gated_list_policy_json` answered in `answered.txt` (all `gate list` `workflow.gates` cases pass).

## OPEN
- **`legacy/oracle.py` and `_beads/` writes**: `is_database_file` and `files_in` in `legacy/oracle.py` only filter `beads.db*` / `.br_recovery/*` / `.br-db-openers-*` and normalize `<path-hash>` inside `.beads/` directories, not `_beads/`. Observed during `random 1000 7` and `ask` where `br`'s `_beads/beads.db*` and PID-stamped `_beads/.br_recovery/*` were included in the post-write file snapshot. `random.py` restricts `--db` write tests to `sym_beads` (`real/.beads`), while reads and `doctor --no-db` cover all five `_beads` / symlink shapes.
- **Known `join-32` base `run-all` failures (9 cases, not slice 51)**: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q` (per joiner note: slice 50's `closed_at` fallback in `sqlwrite::populate_from_jsonl`, fixed by joiner for `join-33`; left untouched per instructions).
- **`dbafter setupr_flush_`**: 20/21 equal (both `setupr_flush_create_hist_{file,link}` now match identically in `dbafter` via `source_path_mutation` in `commit_deferred_db`); the single diff is `setupr_flush_db_sync_read_stale` (`the answer`, exit-7 Phase-2 `.sync.lock` refusal handled by slice 37/48). All 5/5 answered write cases (`add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file`, `add_db_lock_file_link_later_write`, `add_db_lock_file_read_later_write`) have 0 diffs in `dbafter`.

## Gate results on `join-32` (last lines, with build-host paths omitted)

- `cases`: `60 cases of the slice; 56 are answered by br` (`60 captured, each 3 times with equal results; 21820 in all`, exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 27, "declarations": 1394, "not_admitted": 0, "left_to_the_build": [], "only_equations": 18, "stand_in_types": true, "seconds": 1.31, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `{"verdict": "PART", "passed": 60, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 60, "left_out": 21760, "stderr": false}` (exit 0)
- `run-all`: `21800 of 21820 cases match the original (stderr not compared), and 11 are refused as agreed in DISC-022, DISC-025, DISC-041` / `{"verdict": "FAIL", "passed": 21800, "refused_as_agreed": 11, "failed": 9, "unclear": 0, "pending": 0, "cases": 21820, "left_out": 0, "stderr": false}` (the 9 failures are exclusively the 9 known `join-32` `syncr_merge_*` / `aftermerge_merge_*` cases noted by the joiner; 0 slice-51 failures)
- `dbafter add_setup_link_history add_setup_mode_history_read add_setup_history_file add_db_lock_file_link_later_write add_db_lock_file_read_later_write`: `{"cases": 5, "equal": 5, "differ": 0, "by_place": []}` (exit 0)
- `dbafter add_db_lock_`: `{"cases": 12, "equal": 5, "differ": 7, "by_place": [["the answer", 7]]}` (0 diffs on slice 51 cases; all 7 are `write`/`db`/`sync`/`openers` lock error messages) (exit 0)
- `dbafter add_setup_`: `{"cases": 396, "equal": 266, "differ": 130, "by_place": [["the answer", 76], ["status 7 and 8", 27], ["status 7 and 2", 9], ["config list", 8], ["status 7 and 6", 8], ["status 7 and 3", 1], ["show a-1", 1]]}` (0 diffs on slice 51 cases) (exit 0)
- `dbafter setupr_flush_`: `{"cases": 21, "equal": 20, "differ": 1, "by_place": [["the answer", 1]]}` (20/20 DB-writing cases equal; sole diff is `setupr_flush_db_sync_read_stale` exit-7 error text) (exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 858, "7": 107, "1": 35}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 108, "0": 866, "1": 26}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)

## S72.6: a closed folder (12-31)

`br` against the port in a `.beads` of mode 555, twelve commands beside each set of missing side files of the database, with the same and with a newer `issues.jsonl` (216 pairs, by status). What still
differs, without a case, is rare and always the same way round: `br` fails and the port answers.

- Without `beads.db-wal-cert` (and `br`'s own log line says that it had begun to write): each write, and a read that first takes in a newer file, end with 2.
- `list` and `stats` without `beads.db-shm`, or without `beads.db-wal` beside a newer file; `stats` without `beads.db-wal`; `list` beside a newer file without one of the two files of the engine's record.
