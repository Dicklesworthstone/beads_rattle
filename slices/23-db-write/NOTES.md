# Notes on slice 23-db-write (round 2, rebased onto join-14)

Status: **COMPLETE — ALL 7 REBASE GATES PASSED** (`cases`, `spec`, `build`, `run`, `run-all`, `random 1000 7`, `random 1000 42`).

Planted bugs: **not planted** (owner's order: `lane plant` is off).

## Summary

Slice `23-db-write` adds ONE SQLite 3 schema-19 B-tree page writer (`shell/src/sqlwrite.rt`, beside `shell/src/store.rt`) and proved core decisions (`beads_rattle/specs/DbWrite.antt`, `beads_rattle/src/dbwrite.rt`, `beads_rattle/proofs/DbWrite.antt`, plus surgical updates to `Sync.antt`/`sync.rt` and `Deleting.antt`/`deleting.rt`) covering all 9 assigned `DISC-*` numbers.

After passing round 2a (`17,869 / 17,869`) and round 2b on join-13 (`19,303 / 19,303`), the slice was rebased onto **join-14** (adding slice 20, `20-db-read`, the SQLite reader alongside our writer), resolving all **21** conflict points listed in `slices/23-db-write/REBASE.md` across `store.rt` (14), `lib.rt` (4), `setup.rt` (2), and `epic.rt` (1), plus clean integration in `store/standing.rt`, `importing.rt`, `dbwrite.rt`, and `sqlwrite.rt` so both slice 20's `DISC-022` coverage and slice 23's 9 assigned `DISC-*` numbers work together.

All **202 / 202** assigned cases across `differences-base.tsv` and `slices/*/differences.tsv` (including slice 30's `dbpath_wr_sync_import` under `DISC-059`) are in `slices/23-db-write/answered.txt` and match `br` 0.7.6's goldens (0 of our 9 assigned `DISC-*` numbers remain in `refused_as_agreed`, and 0 overlap with `slices/20-db-read/answered.txt`). All **124 / 124** new `dbwrite_*` cases pass, all **19,355 / 19,355** cases pass `run-all` (`19,022` matched + `333` agreed refusals, `0` failed), and both `random 1000 7` and `random 1000 42` pass `1,000 / 1,000` with `0` differing and `0` refused.

## Rebase onto join-14 (21 points from `REBASE.md` resolved, beside slice `20-db-read`)

- `shell/src/store.rt` (14 points): unified `issue_shown` with slice 20's `Shape::Flag` for `ephemeral` (removing the stale `allow_ephemeral` arm and duplicate wrapper, and calling `issue_shown` in `state_of`); restored `#[derive(Clone, Drop)]` on `Value`, `Row`, and `Table` and `pub(crate)` visibility on `Table::{name, rows}` (preserving all `pub(crate)` exports shared with slice 20); used `is_without(how)` in `aged()` and `state_of()`'s `is_wal_lost` check so `Use::FlushWithout` shares `--no-db` handling with `Use::Without`.
- `shell/src/lib.rt` (4 points):
  - `finished()`: applied slice 20's `dbread::shift_comments` first when `opened.plan` is `Some`; when `it.no_flush && !it.no_db`, wrote the deferred mutation to `beads.db` via `sqlwrite::apply_deferred_mutation` (skipping `--dry-run` `create`, `plan_flush`, file locks, `.br_history/`, and `issues.jsonl` writes); otherwise ran slice 20's `dbread::plan_flush` / standard flush path unchanged.
  - `standing_of()` / `standing()`: returned `Result<(Standing, bool, bool), bool>` (`(standing, has_issues, from_existing_db)`), keeping slice 20's `is_aged` / `is_remade_shm` / `is_empty_db` / `is_link_wal` handling while lifting slice 20's temporary `is_below_13_unexported` `DISC-027` refusal so carried `< 13` aged DBs are answered alongside slice 20's v13–v18 / dirty / untracked aged DBs, and dispatching `from_existing_db` to `beads_rattle::dbwrite::status_lenient`.
- `shell/src/setup.rt` (2 points): removed the auto-merged duplicate `retention_days` stub, keeping `has_retention()` delegating to the single `pub fn retention_days() -> Option<u64>` shared by slices 20 and 23.
- `shell/src/epic.rt` (1 point): preserved `if it.no_flush && !it.no_db` (`sqlwrite::apply_deferred_mutation` when `updated.file` is `Some`) ahead of slice 20's `else if let Some(plan) = &plan` (`dbread::plan_flush`) and standard flush path.
- Cross-slice integration beside `20-db-read`:
  - `shell/src/store/standing.rt`: removed the duplicate `ISSUE_EPHEMERAL == 1` check in `is_outgoing`.
  - `shell/src/importing.rt`: removed slice 20's temporary `state.is_unchecked` `DISC-059` guard in `run_import_only` so `fetched_imp_unchecked` and `dbwrite_imp_unchecked_text` flow to `dbwrite::run_import_db_write`.
  - `shell/src/dbwrite.rt` & `shell/src/sqlwrite.rt`: removed the pre-slice-20 `beads.db-shm` guard in `run_flush_only` Case A and extended Case A to cover both `state.olds.is_some()` (including slice 20's aged-indexed and v13–v18 schemas) and `state.is_replaced` (duplicate-config `rich_prefix`/`prefixed_again` rebuilds) with clean non-force guards (`has_mark`, `fast::read`, wisps, expired tombstones); handled `state.is_empty_db` (0-byte `beads.db`) alongside missing DBs in `run_flush_only`, `run_import_db_write`, `apply_deferred_mutation`, and `db_from_state` guards.

## Status by assigned DISC number (202 / 202 cases answered)

- **`DISC-027` — ANSWERED IN FULL** (147 / 147 cases in `answered.txt`):
  `sync --flush-only` (dirty rows, `needs_flush`, missing `issues.jsonl`, `--force`, `deletions_retention_days`, schema `< 13` healing, torn WAL certificate, non-boolean `close_metadata.bypassed_policy`, operator user indexes under `--no-db`) and `sync --status` (lenient line-ID counting without trimming leading spaces before conflict markers, carried schema `< 13` fallback to `issues.jsonl`, dead `issues.jsonl` symlinks).
- **`DISC-019` — ANSWERED IN FULL** (19 / 19 cases in `answered.txt`):
  `--no-auto-flush` on all mutating commands (`comments add`, `update`, `close`, `create`, `reopen`, `dep add`, `dep remove`, `dep import`, `label add`, `label rename`, `q`, `defer`, `undefer`, `delete`, `epic close-eligible`). Without `--no-db`, mutates `beads.db` and marks `dirty_issues` while leaving `issues.jsonl` and `.br_history/` untouched and taking no `.sync.lock`/`.br-jsonl-write-*.lock`; with `--no-db`, writes `issues.jsonl` normally.
- **`DISC-043` — ANSWERED IN FULL** (6 / 6 cases in `answered.txt`):
  `gate report` with `.beads/policy.yaml` `workflow.gates` (`require_all` and `require_if` with `label` / `priority`), writing `gate_result_history` and `gate_results` in `beads.db` and updating `.beads/last-touched`.
- **`DISC-064` — ANSWERED IN FULL** (4 / 4 cases in `answered.txt`):
  `query save` and `query delete`, writing/removing `saved_query:<name>` in `beads.db`'s `config` table.
- **`DISC-055` — ANSWERED IN FULL** (2 / 2 cases in `answered.txt`):
  `capacity exempt`, `capacity renew`, and `capacity revoke` with `.beads/policy.yaml` `workflow.capacity` (noting `revoke` is not policy/provider-gated and preserves the existing exemption's `capacity_name` and `provider` while recording the trimmed `--provider` in `capacity_exemption_history`).
- **`DISC-052` — ANSWERED IN PART** (1 / 1 case in `answered.txt`, `labelled_del_hard_linked_json`):
  Isolated 2-node internal dependency pairs (`events_removed = 1` per pair, independent of `HashSet` order) and pre-existing DB `events` row counts are answered in `--hard --json`, and all graphs are answered in plain text (`dbwrite_del_hard_chain3_text`). What remains: `delete --hard --json` when 3+ deleted issues form a connected internal dependency component. Directly observed as unstable across repeated `br` 0.7.6 runs by `lane cases` (`events_removed` varied between `1` and `2` on `a-1 -> a-2 -> a-3` due to `HashSet` iteration order); answering it deterministically would require changing `br` itself.
- **`DISC-059` — ANSWERED IN PART** (13 / 13 cases in `answered.txt`, including `dbpath_wr_sync_import` from slice 30):
  `sync --import-only` DB writes (missing DB auto-recovery, changed hash, coverage drift, `--force`, `--rebuild`, `passing`, `unchecked`, schema `< 13`, `--db` path), `sync --reconcile` apply, and `sync --flush-only --force` on dirty/diverged/marked DBs are all answered. What remains: `sync --import-only --skip-invalid-records` (would require adding malformed-line skipping and a recovery sidecar writer).
- **`DISC-060` — ANSWERED IN PART** (6 / 6 cases in `answered.txt`):
  `sync --merge` (settled, `--force-db`, `--force-jsonl`), `sync --import-only --no-db --rebuild --rename-prefix`, `sync --witness -q`, and `sync --migrate-source-repo-path -q` are answered. What remains: `--reconcile-additive` (`--apply`, `--expect-plan-sha256`, `--resolve-source-id`), `--flush-only --force --manifest`, `--reconcile --dry-run --json`, non-quiet `--witness` / `--migrate-source-repo-path`, and non-settled 3-way field-conflicting `--merge` (would require the additive planner, manifest serializer, JSON reconcile report, unscrubbed path/mtime output, and field-level 3-way merge resolver).
- **`DISC-070` — ANSWERED IN PART** (4 / 4 cases in `answered.txt`):
  `doctor --repair-indexes` (`--dry-run` and live with `.pre-repair-indexes` snapshot), `doctor undo <run_id|latest> --dry-run`, and `doctor migrate-schema heal` (`--dry-run`, live with `.beads/.br_recovery/` backup, and `--json` on current schema) are answered. What remains: `doctor --repair`, `doctor --selftest`, `doctor --bundle`, live `doctor undo` (without `--dry-run`) / `doctor undo --json`, and `doctor migrate-schema apply|recover|undo` (would require the general workspace repair runner, throwaway selftest harness, diagnostic bundle archiver, live undo replayer, and in-place schema migration runner).

## New files

- `beads_rattle/specs/DbWrite.antt` — S42 pure spec (`flush_export_*`, `gate_report*`, `query_save`, `query_delete`, `capacity_mutate` / `cap_grant` / `cap_renew` / `cap_revoke`, `delete_hard_json`, `import_recovery_answer`, `import_full_answer`, `reconcile_apply_text`, `merge_answer`, `doctor_repair_indexes_text`, `doctor_undo_text`, `doctor_heal_answer`).
- `beads_rattle/src/dbwrite.rt` — `#![total]` proved implementation matching `DbWrite.antt`.
- `beads_rattle/proofs/DbWrite.antt` — AnTT proof module (`dbwrite-push_bytes-returns`).
- `shell/src/sqlwrite.rt` — single SQLite 3 schema-19 B-tree page writer (all 15 tables, 55 indexes, overflow chains, `runtime_schema_witness_v1` cookie metadata, `populate_from_jsonl`, `export_db_jsonl`, `finalize_flush`, `apply_deferred_mutation`, `record_gate_verdict`, `apply_capacity_exemption`, `delete_hard_rows`, `normalize_source_repo_paths`).
- `shell/src/dbwrite.rt` — shell handlers (`run_flush_only`, `run_gate_report`, `run_query_mutate`, `run_capacity_mutate`, `run_import_nodb_rename`, `run_import_db_write`, `run_reconcile_apply`, `run_merge`, `run_witness_quiet`, `run_migrate_source_repo_path_quiet`, `run_doctor_repair_indexes`, `run_doctor_undo`, `run_doctor_migrate_heal`, `dirty_ids_between`).
- `slices/23-db-write/{prefix,cases.py,differences.tsv,answered.txt,SPEC.md,vectors.py,DISCREPANCIES.md,random.py,try.py,NOTES.md}`.

## Changed files and functions

- `alone/types.antt`: added stand-in record types `dbwrite-GateRule`, `dbwrite-GateReported`, `dbwrite-QuerySaved`, `dbwrite-CapPolicy`, `dbwrite-CapMutated`.
- `beads_rattle/specs/Lib.antt`, `beads_rattle/src/lib.rt`, `beads_rattle/proofs/Lib.antt`, `beads_rattle/proofs/Invariants.antt`: exported `DbWrite`, `VectorsDbWrite`, `dbwrite-push_bytes-returns`, and `sync-status_lenient` / `deleting-hard_events_loop` wiring.
- `beads_rattle/specs/Sync.antt`, `beads_rattle/src/sync.rt`: added `lenient_ids` and `status_lenient` (used when `0 < it.rows`).
- `beads_rattle/specs/Deleting.antt`, `beads_rattle/src/deleting.rt`: extended `hard_events_loop` to count isolated 2-node internal dependency pairs deterministically while returning `None` on components of size >= 3.
- `shell/src/store.rt`: integrated `Use::FlushWithout` and `Use::SyncImport` alongside slices 20/21, kept `Shape::Flag` on `ephemeral` and slice 20/21 helpers, added `Clone` on `Value`/`Row`/`Table`, `pub(crate)` fields on `Table`, `is_dead_link`, `count_events_for`, `status_revision`, `tables_of`, `stored_hash`, `is_replaced`, `is_strange`, `is_stale`, `is_receipted`, `schema_version`, and `is_without(how)` in `aged()` / `state_of()`.
- `shell/src/store/standing.rt`: single `ISSUE_EPHEMERAL == 1` check in `is_outgoing`.
- `shell/src/write.rt`: updated `locked_for`, added `locked_import`, `take_db_lock`, `take_base_lock`, `write_base`, `clear_last_touched`.
- `shell/src/setup.rt`: single `retention_days()` with `has_retention()` delegating to it.
- `shell/src/lib.rt`: wired `pub mod dbwrite`, `pub mod sqlwrite`; integrated `--no-auto-flush` with slice 20's `dbread::shift_comments` / `plan_flush` in `finished()`; integrated `standing_of()` / `standing()` for both slice 20 (`is_aged`, `is_remade_shm`, `is_empty_db`, `is_link_wal`) and slice 23 (carried `< 13`, dead links, `status_lenient`); wired `flushing` to `dbwrite::run_flush_only`.
- `shell/src/deleting.rt`: wired `beads_rattle::dbwrite::delete_hard_json` for explicit-ID (`!raw_ids.is_empty()`) `delete --hard --json` (and `--toon` fallback) with DB event counts, and `write::clear_last_touched`.
- `shell/src/epic.rt`, `shell/src/links.rt`: supported `--no-auto-flush` DB-only writes alongside slice 20's `dbread::plan_flush`.
- `shell/src/gate.rt`: wired `More::GateReport` to `dbwrite::run_gate_report`.
- `shell/src/asking.rt`: wired `query save` and `query delete` to `dbwrite::run_query_mutate` (preserving slice 30 `enter_write` and `is_unloadable_db`).
- `shell/src/auditing.rt`: wired `capacity exempt`, `capacity renew`, and `capacity revoke` to `dbwrite::run_capacity_mutate` (preserving slice 30 `enter_write`).
- `shell/src/importing.rt`: wired `--import-only` DB writes (including `unchecked` witnesses) / `--no-db --rebuild --rename-prefix`, `--reconcile` apply, `--flush-only --force`, `--merge`, `--witness -q`, and `--migrate-source-repo-path -q` to `dbwrite::*` (preserving slice 30 `--db` handling).
- `shell/src/examining.rt`: wired `doctor --repair-indexes`, `doctor undo --dry-run`, and `doctor migrate-schema heal` to `dbwrite::*` (passing `f.db.as_deref()`).

## Gate results on join-14 (exact last lines)

1. `cases`: `124 cases of the slice; 103 are answered by br` (exit 0)
2. `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 33, "declarations": 1896, "not_admitted": 0, "left_to_the_build": [], "only_equations": 86, "stand_in_types": true, "seconds": 1.5, "project": null}` (exit 0)
3. `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
4. `run`: `{"verdict": "PART", "passed": 124, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 124, "left_out": 19231, "stderr": false, "port": ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "legacy/oracle.py": "4504d307465387c7f3fbe7879ed3a65fd53bc05c5653f32cba709eb0c27770bc", "baz` (exit 0; preceded by `124 of 124 cases match the original (stderr not compared). 19231 others weren't asked`)
5. `run-all`: `{"verdict": "PASS", "passed": 19022, "refused_as_agreed": 333, "failed": 0, "unclear": 0, "pending": 0, "cases": 19355, "left_out": 0, "stderr": false, "port": ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads"], "port_identity": {"python3": "52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41", "legacy/oracle.py": "4504d307465387c7f3fbe7879ed3a65fd53bc05c5653f32cba709eb0c27770bc", "b` (exit 0; preceded by `19022 of 19355 cases match the original (stderr not compared), and 333 are refused as agreed in DISC-015, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114`)
6. `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 681, "7": 319}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
7. `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 355, "0": 645}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)

## OPEN

None blocking slice 23. Unported sub-modes under `DISC-052`, `DISC-059`, `DISC-060`, and `DISC-070` remain refused with status 7 and are documented above and in `slices/23-db-write/DISCREPANCIES.md`.
