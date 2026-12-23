# Notes on slice 38-doctor-writes (`docw_`, round 2)

- Not planted (owner order: planting is off).
- `run-all` is ON.

## Scope and Determinism Analysis (verified empirically against `br` 0.7.6 via `lane ask`)

Four probe batches (`try.py`, 170+ live runs of `br` 0.7.6 under `ORACLE_WS=/var/tmp/beads-rattle` + `fixed_clock.so`) established the exact determinism boundary for all six target modes:

### 1. `doctor --repair` (with `--dry-run`, `--json`, `-q`, `--only`, `--skip`, `--allow-repeated-repair`, `--unsafe-auto-fix`, `--robot-triage`)
- **Deterministic (answered in full in `S58.1`)**:
  - Missing `.beads/` workspace: text, `--json`, `--dry-run`, `-q` -> exit 66 (identical to flat `doctor`).
  - `--repair --robot-triage` (including on `version_20`): short-circuits to `br.doctor.triage.v1` JSON, exit 0.
  - WP1 refuse-unsafe Gate 1: `schema_version_downgrade` (`user_version > 19`, e.g. `version_20`), both live and `--dry-run`, JSON (exit 4) and text (exit 7).
  - WP1 refuse-unsafe Gate 2: `recovery_fingerprint_integrity` (recursive `.br_recovery/*.fingerprint.json` scan: SHA-256 mismatch, artifact path traversal, missing artifact, symlink/dir artifact), both live and `--dry-run`, JSON (exit 4) and text (exit 7). Gate 1 wins over Gate 2 when both are present.
  - Live-only Gate 3: `sync.merge_pending` (`refuse_doctor_mutation_if_merge_pending`, runs when `!dry_run && !robot_triage`): fires on `merging` DB (`sync_merge_pending_v2` malformed/pending/legacy) and any non-19 schema (`version_18` -> `migration_unfinished`, `version_12` -> `older_than_reviewed_range`, `version_0` -> `indeterminate`), JSON (exit 4) and text (exit 7). Gate 2 wins over Gate 3 when both are present.
  - Unwritable `.doctor` (e.g. `.doctor` is a regular file with `BR_DOCTOR_RUNS_DIR` unset): writes root `.gitignore` (`0600`, `# br doctor per-run artifacts\n.doctor/\n`) before `create_dir_all` fails -> exit 7.
  - Preservation failure marker (`.beads/.br_recovery/beads.db.*.verification-failed.json`): text refusal with and without `--allow-repeated-repair` -> exit 7.
- **Non-deterministic (`DISC-138`)**:
  - Any `--repair` or `--repair --dry-run` that passes the pre-session gates reaches `DoctorRepairSession::new` (`br-src/src/cli/commands/doctor.rs:14712`, `run_dir.rs:generate_run_id`), which unconditionally creates `.doctor/runs/<ts>__<6hex>/` and `.doctor/latest -> runs/<ts>__<6hex>` where `<6hex> = sha256(repo_root_display || ":" || std::process::id())[..6]`. Because `oracle.py` uses a fresh random `tmpXXXXXXXX` folder and fresh PID per invocation and dumps `.doctor/` in `files_in(place)`, 3 runs of `br` never agree even on a healthy tracker or with `--dry-run` (observed across 5 consecutive probes: `__52a134`, `__ae1895`, `__cfe5df`, `__23fec4`, `__beb698`).

### 2. `doctor undo RUN_ID|latest` (`--dry-run`, live, `--json`, text)
- **Deterministic (answered in full in `S58.2`)**:
  - `doctor undo RUN_ID|latest --dry-run` (BOTH text AND `--json`): never calls `create_run_dir` (`undo_run_id: null`). Replaces slice 23's stub with full `plan_one`, `plan_db_exec`, `validate_run_id_arg`, `find_latest_run` (canonical `.doctor/latest` symlink validated under `runs_root` + lexicographic max dir scan), `BR_DOCTOR_RUNS_DIR`, missing `actions.jsonl` (0 steps), reverse order, target/backup path validation, `write_file`/`append_file`/`chmod`/`rename` (quarantine hash, fallback, idempotence, outside-run-dir), `db_exec` (empty snapshots -> `skipped_no_snapshots` counted as `failed += 1`!, count mismatch, missing snapshot, sha mismatch, path traversal), and exact `br.doctor.undo.v1` pretty JSON / summary text (exit 0 even when `failed > 0`).
  - Live `doctor undo` (without `--dry-run`) pre-session gates: missing `.beads/` (exit 7), `sync.merge_pending` before `execute_undo` on `merging` / `version_18` / `version_12` / `version_20` / `version_0` (JSON exit 4, text exit 7), invalid `run_id`, missing `run_id`, empty runs dir (exit 7).
- **Non-deterministic (`DISC-138`)**:
  - Succeeding live `doctor undo` on a valid run dir unconditionally calls `run_dir::create_run_dir(repo_root)` (`surface.rs:754`), writing `.doctor/runs/<ts>__<6hex>/`, `.doctor/latest`, and JSON `"undo_run_id"` with PID+repo-path hash (observed: `__d6cffd`, `__7cf456`, `__f29d78`).

### 3. `doctor migrate-schema heal` (`--dry-run`, live, `--json`, text, `--discard-db-only`, all schemas)
- **Deterministic (answered in full in `S58.3`)**:
  - Missing `.beads/` -> exit 7.
  - Missing `beads.db` or `effective_user_version >= 19` (`clean`, `version_20`) -> `NotNeeded` (exit 0, text and JSON).
  - Malformed SQLite schema (e.g. `version_0_schema_table_gone` where an index/trigger in `sqlite_master` references a missing table) -> exit 7.
  - Full `StaleSchemaAudit` for `< 19` (`v=0`, `v=12`, `v=18`): `absent_from_jsonl`, `unflushed_edit` (superseded when `db.updated_at <= jsonl.updated_at`), `newer_than_jsonl`, `unreadable`, orphan relations (`labels`, `dependencies`, `comments`), `unprovable` (missing `issues` table, missing `issues.jsonl`, duplicate/empty-id JSONL).
  - `--dry-run` (text and JSON, with and without `--discard-db-only`) on all schemas, including `emit_migration_dry_run_without_audit` on schema `13..18` audit errors.
  - Live rebuild (text and JSON, with and without `--discard-db-only`) on `< 13` AND on `13..18` databases whose reviewed migration falls back to JSONL rebuild (`version_18`, `version_18_dirty`, whose `dependencies` table lacks the pre-v19 2-column primary key), rebuilding `beads.db` via slice 23's `sqlwrite` and re-adding all restorable DB-only issues as dirty rows.
  - Exact lock-file parity: `.br-jsonl-write-<path-hash>.lock` is created only when `ver < 19` and `issues.jsonl` exists.
- **Non-deterministic (`DISC-138`)**:
  - Live `heal` on a migratable `13..18` DB where `plan_and_apply` succeeds calls `allocate_run_id`, embedding `std::process::id()` in stdout `backup` path.

### 4. `doctor migrate-schema apply` (`--plan-token`, `--json`, text)
- **Deterministic (answered in full in `S58.4`)**:
  - Missing `.beads/`, empty/whitespace `--plan-token`, canonical schema 19 (not eligible), schemas `< 13` / `> 19`, unmigratable schema `13..18` -> exit 7.
- **Non-deterministic (`DISC-138`)**:
  - Missing `beads.db` with non-empty `--plan-token`: `br` 0.7.6 calls `verify_migration_exchange_support` (`schema_migration.rs:3981`) which fails on `symlink_metadata(db_path)` and calls `probe.keep()`, leaking random `.beads/.br-schema-exchange-<6rand>/` (observed `.br-schema-exchange-4Dt5Lx/`).
  - Succeeding `apply` on a migratable `13..18` DB: `compute_plan_token` hashes the absolute tempdir path (`tmpXXXXXXXX`), and `allocate_run_id` embeds `std::process::id()` in stdout `run_id`, `undo_command`, and `before_dir`.

### 5. `doctor migrate-schema recover` (`--json`, text)
- **Deterministic (answered in full in `S58.5`)**:
  - Missing `.beads/`, missing `beads.db`, frame-bearing WAL (all schemas), WAL-mode DB missing `-wal` -> exit 7.
- **Non-deterministic (`DISC-138`)**:
  - Succeeding `recover` (e.g. bare 32-byte WAL or 0-frame WAL + zero-page `-shm`, such as `settled`) calls `allocate_run_id`, printing `std::process::id()` in stdout `backup_path` (empirically observed `20260921T141320.000000Z-1644150-0` vs `20260921T141320.000000Z-1644884-0`).

### 6. `doctor migrate-schema undo RUN_ID` (`--dry-run`, live, `--json`, text)
- **Deterministic (answered in full in `S58.6`)**:
  - Missing `.beads/`, invalid `RUN_ID`, missing `applied.json`, malformed receipt, wrong `database_path` -> exit 7.
- **Non-deterministic (`DISC-138`)**:
  - Succeeding `migrate-schema undo` requires `receipt.database_path == migration.db_path` (matching `oracle.py`'s random `tmpXXXXXXXX` dir) AND fresh `undo` (both live and `--dry-run`, `schema_migration.rs:4496`) embeds `std::process::id()` in stdout `quarantine_path`.

## New Files
- `slices/38-doctor-writes/prefix` (`docw_`)
- `slices/38-doctor-writes/cases.py` (163 cases)
- `slices/38-doctor-writes/differences.tsv` (empty)
- `slices/38-doctor-writes/answered.txt` (empty)
- `slices/38-doctor-writes/DISCREPANCIES.md` (`DISC-070`, `DISC-138`)
- `slices/38-doctor-writes/SPEC.md` (`S58.1`..`S58.6`)
- `slices/38-doctor-writes/vectors.py` (92 equations -> `VectorsDoctorWrites`)
- `slices/38-doctor-writes/random.py` (randomized generator across all 6 modes)
- `beads_rattle/specs/DoctorWrites.antt`
- `beads_rattle/src/doctor_writes.rt` (`#![total]`, proved, zero manual lemmas)
- `shell/src/doctor_writes.rt`

## Changed Shared Files and Functions
- `alone/types.antt`: added 6 stand-in records (`doctor_writes-FpMismatch`, `doctor_writes-UndoStep`, `doctor_writes-DbOnlyItem`, `doctor_writes-OrphanRel`, `doctor_writes-HealAudit`, `doctor_writes-HealOutcome`).
- `beads_rattle/specs/Lib.antt`: added `pub mod DoctorWrites` under `-- modules of slice 38: doctor-writes`.
- `beads_rattle/src/lib.rt`: added `pub mod doctor_writes;` under `// modules of slice 38: doctor-writes`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsDoctorWrites` under `-- modules of slice 38: doctor-writes`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.DoctorWrites as doctor_writes` and 16 `doctor_writes-*` loop invariants at end of file.
- `shell/src/lib.rt`: added `pub mod doctor_writes;` under `// modules of slice 38: doctor-writes`.
- `shell/src/examining.rt`: added `has_workspace_with_db`; in `run_flat`, routed `f.mutating && !f.robot_triage` to `crate::doctor_writes::run_doctor_repair`; in `run`, routed `DoctorUndo`, `DoctorMigrateSchemaHeal`, `DoctorMigrateSchemaApply`, `DoctorMigrateSchemaRecover`, `DoctorMigrateSchemaUndo` to `crate::doctor_writes::*` (rejecting `--git-runtime-files` on subcommands).

## Gate Results (All Passed)
- `cases`: `163 cases of the slice; 103 are answered by br. 19681 in all` (`exit 0`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 25, "declarations": 1252, "not_admitted": 0, "left_to_the_build": [], "only_equations": 92, "stand_in_types": true, "seconds": 1.34, "project": null}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `163 of 163 cases match the original (stderr not compared). 19518 others weren't asked` (`"verdict": "PART", "passed": 163, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0`, `exit 0`)
- `run-all`: `19348 of 19681 cases match the original (stderr not compared), and 333 are refused as agreed in DISC-015, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`"verdict": "PASS", "passed": 19348, "refused_as_agreed": 333, "failed": 0, "unclear": 0, "pending": 0, "cases": 19681, "left_out": 0`, `exit 0`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 461, "4": 121, "7": 399, "66": 19}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 471, "66": 25, "7": 392, "4": 112}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`exit 0`)

## OPEN
- None. All gates passed. See `DISCREPANCIES.md` (`DISC-138`) for the `"not counted"` items where `br` 0.7.6 embeds per-process PID or temp-folder entropy.
