# Notes on slice 15, `doctor`

## What the source says & what `br` printed (`try.py` / `ask`)

Sources read:
- `br-src/src/cli/commands/doctor_subsystems/surface.rs` (`dispatch_subcommand`, `execute_health`, `execute_ls`)
- `br-src/src/cli/commands/doctor_subsystems/exit_codes.rs` (`DoctorExitCode`: 0 Healthy, 1 FindingsPresent, 66 NoInput, ...)
- `br-src/src/cli/commands/doctor_subsystems/engine.rs` (`engine_block`, `EngineBlock::summary_line`, version `0.4.10`)
- `br-src/src/cli/commands/doctor_subsystems/run_dir.rs` (`ENV_RUNS_DIR = "BR_DOCTOR_RUNS_DIR"`)
- `br-src/src/cli/commands/doctor_subsystems/schema_migration.rs` (`execute`, `execute_plan`, `build_plan`, `logical_witness`, `raw_family_witness`, `compute_plan_token`)
- `br-src/src/cli/commands/doctor.rs` (`execute`, `collect_doctor_report_with_mode_and_db_override`, `inspect_doctor_jsonl`, `inspect_doctor_database`, `check_dependency_graph_jsonl`, `print_report`, `CHECK_NAME_TO_FINDING_ID`, `classify_doctor_checks`, and all file/setting/JSONL/sidecar/recovery check functions)
- `br-src/src/health.rs` (`WorkspaceHealth`, `AnomalyClass`, `classify_file_state`)
- `br-src/src/storage/sqlite.rs` (`database_header_user_version`)
- `br-src/src/main.rs` (`doctor_subcommand_needs_write_lock`)
- `br-src/src/config/mod.rs` (`KNOWN_CONFIG_KEYS`, `is_known_config_key`, `nearest_config_keys`, `resolve_paths`)
- `br-src/src/close_policy.rs` (`detect_unknown_policy_fields`, `unknown_policy_fields_message`)
- `br-src/src/sync/mod.rs` (`scan_conflict_markers`)

### Key behavioral findings (verified via `lane 15-doctor ask`)

1. **`doctor health`** (`--json` or plain text):
   - Pure filesystem + raw 100-byte SQLite header check (`bytes[0..16] == "SQLite format 3\0"`, big-endian `u32` at `bytes[60..64]`). Never writes files or locks.
   - Missing `.beads/` dir: `no_workspace  br=0.7.6 reason=missing_dot_beads`, exit 66.
   - Present `.beads/`: checks `beads.db` (`is_file`), `issues.jsonl || beads.jsonl` (`is_file`), `schema_user_version` (`0` or `None` treated as compatible; non-zero != `19` is `schema_incompatible`), `MERGE_*` / `*.bad_*` / `*.rej` (`merge_artifacts_present`), `.write.lock` (`orphan_write_lock`), `.sync.lock` (`orphan_sync_lock`).
   - Lock files alone do NOT make status `findings_present` (still `healthy`, exit 0, with `write_lock=present` / `sync_lock=present` tagged on the line).
   - `-q`, `@tty`, and `BR_OUTPUT_FORMAT=toon` do NOT alter `doctor health` output.
   - `doctor health --json` prints pretty-formatted JSON (`schema_version = "br.doctor.health.v1"`) including `"elapsed_ms": <u128>`.

2. **`doctor ls`** (`--json` or plain text):
   - Lists subdirectories of `$BR_DOCTOR_RUNS_DIR/runs` (if env var set) or `<repo_root>/.doctor/runs`.
   - For each subdirectory: `run_id`, `started_at` (prefix before first `"__"`), `exit_code` (JSON integer `"exit_code"` in `report.json`, if valid `i32`), `action_count` (line count of `actions.jsonl`).
   - Sorts descending by `started_at`. Always exits 0. Never writes locks.
   - `-q`, `@tty`, and `BR_OUTPUT_FORMAT=toon` do NOT alter `doctor ls` output.
   - Text: `no doctor runs in <runs_dir>` when empty, else `{:<32} {:<20} {:>8} {:>10}` table (`-` for `None` exit_code).
   - JSON: pretty-formatted JSON (`schema_version = "br.doctor.runs_list.v1"`).

3. **`doctor` (flat)** (text, `--json`, `-q`, `--quick`, `--no-db`, `--only`, `--skip`, `--dry-run`, `--allow-repeated-repair`, `--unsafe-auto-fix`):
   - **Honesty boundary (when `br` leaves out `sqlite.integrity_check`, `db.write_probe`, `sqlite3.integrity_check`)**:
     - `--only` and `--skip` in `br 0.7.6` ONLY filter `--repair` fixers (`FixerFilter`); they do NOT suppress any diagnostic check!
     - `--quick` suppresses `db.recoverable_anomalies`, `counts.db_vs_jsonl`, `sync.metadata`, `sqlite.cli_integrity`, `sqlite3.integrity_check`, `db.write_probe`, AND `dep.*` — **but STILL runs `sqlite.integrity_check` (`PRAGMA integrity_check`)** whenever `beads.db` exists without `--no-db`!
     - `br` leaves out ALL THREE uncheckable probes (`sqlite.integrity_check`, `db.write_probe`, `sqlite3.integrity_check`) in exactly these cases:
       1. No `.beads/` directory (exits 66 with 1 check: `beads_dir`).
       2. `--no-db` flag or `no_db: true` / `no-db: true` in `config.yaml` (runs all ~35 file/settings/JSONL/dep-graph/recovery-preservation checks + `db.namespace_identity` [if DB exists] + `sync.merge_pending` + `db.no_db_mode`; acquires NO locks!).
       3. Missing `beads.db` without `--no-db` (acquires `.write.lock` + `.br-db-write-<hash>.lock` at startup; runs all file/settings/JSONL/dep-graph checks + `permissions.recovery_dir`, `db_bloat`, `wal_size`, `db.recovery_artifacts`, `db.recovery_artifacts.aged`, `db.foreign_recovery_debris`, `db.sidecars`, `db.exists`).
     - When `beads.db` exists without `--no-db` (both full `doctor` and `doctor --quick`), the port **refuses with status 7 (DISC-069)** rather than falsely printing `OK sqlite.integrity_check` / `OK db.write_probe` / `OK sqlite3.integrity_check`.
   - `BR_OUTPUT_FORMAT=toon` is ignored by `br doctor` (prints plain text); `BR_OUTPUT_FORMAT=json` enables JSON; `@tty` without `--no-color`/`NO_COLOR`/`TERM=dumb` prints a rich Unicode panel (refused with DISC-069).
   - `-q` without `--json` suppresses stdout while keeping the exit status (0, 1, or 66); `-q --json` still prints JSON.
   - `--json` prints compact single-line JSON with `preserve_order` key order (`ok`, `workspace_health`, `reliability_audit`, `checks`, `engine`).
   - Without `--repair`, `ok` is `!has_non_ok(&checks)` (after `--quick` filtering), and exit status is 0 if `ok`, 1 if `!ok`, 66 if no `.beads/`.
   - `--dry-run`, `--allow-repeated-repair`, `--unsafe-auto-fix` without `--repair` do not mutate and run the normal diagnostic report.
   - Mutating modes (`--repair`, `--repair-indexes`, `undo`, `migrate-schema apply|recover|heal|undo`, `--selftest`, `--bundle`) refuse with status 7 (DISC-070).
   - `--git-runtime-files` (spawns `git`) and `--robot-triage` (0 calls in 30 days) refuse with status 7 (DISC-069).
   - `capabilities`, `robot-docs`, `explain` belong to slice 14 (unhandled here; `return None`).

4. **`doctor migrate-schema plan`** (68 calls in 30 days):
   - `build_plan()` calls `logical_witness(db_path)` which executes `PRAGMA integrity_check` TWICE, embeds `"integrity_check": "ok"` in `logical_witness`, hashes `logical_witness` into `plan_token`, and uses `integrity_check_is_clean()` to decide `eligible` (`false` vs `true` for page-layout maintenance).
   - Because the port cannot honestly run `PRAGMA integrity_check` without lying about page-level integrity, `doctor migrate-schema plan` refuses with status 7 (DISC-069) on an existing database (and fails with status 7 where `br` itself fails when missing `.beads/` or missing `beads.db`).

## Duration fields (`elapsed_ms`) for the oracle
- `br doctor health --json` emits `"elapsed_ms": <u128>` (monotonic `Instant::elapsed().as_millis()`). Because `doctor health` runs in <1ms, it typically prints `0`, but on a loaded host it could print `1` or more. Suggest the oracle normalize `"elapsed_ms": \d+` -> `"elapsed_ms": 0` (or mask it) at join.
- `br doctor --selftest` and `br doctor --bundle` also emit `elapsed_ms` (both refused here under DISC-070).

## Cases for the join (`RUST_LOG`)
`legacy/oracle.py` does not currently allow `@RUST_LOG=...` in `ENVIRONMENT`. The core's `rust_log_check` implements the exact `rust_log_volume` logic from `doctor.rs`. When `RUST_LOG` is supported by the oracle at join, add cases for:
- `RUST_LOG=error` -> `OK rust_log: RUST_LOG=error (quiet)`, details `{"rust_log":"error","finding_id":"fm-observability-rust-log-noisy-breaks-json"}`
- `RUST_LOG=warn` -> `OK rust_log: RUST_LOG=warn (quiet)`, details `{"rust_log":"warn","finding_id":"fm-observability-rust-log-noisy-breaks-json"}`
- `RUST_LOG=off` -> `OK rust_log: RUST_LOG=off (quiet)`, details `{"rust_log":"off","finding_id":"fm-observability-rust-log-noisy-breaks-json"}`
- `RUST_LOG=""` -> `OK rust_log: RUST_LOG= (quiet)`, details `{"rust_log":"","finding_id":"fm-observability-rust-log-noisy-breaks-json"}`
- `RUST_LOG=info` -> `WARN rust_log: RUST_LOG=info would dump verbose tracing to stderr and break agents parsing --json. Run \`export RUST_LOG=error\` as documented in README.md.`, details `{"rust_log":"info","reason":"bare_level_info","recommended_fix":"export RUST_LOG=error","finding_id":"fm-observability-rust-log-noisy-breaks-json"}`
- `RUST_LOG=debug` -> `WARN rust_log: ...`, `reason: "bare_level_debug"`
- `RUST_LOG=trace` -> `WARN rust_log: ...`, `reason: "bare_level_trace"`
- `RUST_LOG=warn,beads_rust=debug` -> `WARN rust_log: ...`, `reason: "directive_debug"`
- `RUST_LOG=beads_rust` -> `WARN rust_log: ...`, `reason: "directive_target_only"`
- `RUST_LOG=beads_rust=verbose` -> `WARN rust_log: ...`, `reason: "directive_unclassified"`
(All 10 branches are directly verified by AnTT equations on the core spec `rust_log_check`!)

## Shared files touched
Only the standard slice-15 registration marks and stand-in types were added (zero behavioral changes to any other slice):
- `alone/types.antt`: added the 8 `examining-*` stand-in record types (`examining-HealthInput`, `examining-RunEntry`, `examining-CheckItem`, `examining-EngineFile`, `examining-OpenerLease`, `examining-EngineInfo`, `examining-AnomalyItem`, `examining-ReportInput`).
- `beads_rattle/specs/Lib.antt`: added `pub mod Examining` under `-- modules of slice 15: doctor`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsExamining` under `-- modules of slice 15: doctor` (zero manual proof lemmas needed; all core goals proved automatically by `auto`).
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Examining as examining` under `-- of slice 15` and the slice 15 loop invariants/measures under `-- invariants of slice 15: doctor`.
- `beads_rattle/src/lib.rt`: added `pub mod examining;` under `// modules of slice 15: doctor`.
- `shell/src/lib.rt`: added `pub mod examining;` under `// modules of slice 15: doctor`.
- `tool/src/main.rt`: added the single `if let Some(status) = shell::examining::run(...)` dispatch under `// commands of slice 15: doctor`.

## Notes on non-deterministic mutating commands
- `br doctor --repair` (including `--dry-run`) creates `<repo>/.doctor/runs/<UTC-ISO>__<random-hex>/` using per-process entropy in `run_dir.rs`, so its files-after output varies across runs and cannot be captured as a deterministic golden. Deterministic DISC-070 goldens cover `--repair-indexes --dry-run`, `undo latest --dry-run` (with an existing run), `migrate-schema heal --dry-run`, and `migrate-schema heal`.

## Gate results (last line of each)
- `cases`: `131 cases of the slice; 114 are answered by br` (`[lane 15-doctor cases: exit 0]`)
- `clauses`: `13886 cases, 13886 named by a clause` (`[lane 15-doctor clauses: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 11, "declarations": 526, "not_admitted": 0, "left_to_the_build": [], "only_equations": 46, "stand_in_types": true, "seconds": 0.74, "project": null}` (`[lane 15-doctor spec: exit 0]`)
- `spec-all`: `{"verdict": "ADMITTED", "status": 0, "modules": 45, "declarations": 6049, "not_admitted": 0, ...}` (`[lane 15-doctor spec-all: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 15-doctor build: exit 0]`)
- `run`: `119 of 131 cases match the original (stderr not compared), and 12 are refused as agreed in DISC-069, DISC-070. 13755 others weren't asked` (`[lane 15-doctor run: exit 0]`)
- `run-all`: `RUN-ALL IS OFF (12-22 21:27): the join runs all cases. Your gates are build and run; print READY when they pass` (`[lane 15-doctor run-all: exit 9]`)
- `random 1000 1`: `{"verdict": "PASS", "cases": 1000, "seed": 1, "statuses": {"0": 332, "66": 85, "1": 583}, "asked": {}, "differing": [], "refused": 181, ...}` (`[lane 15-doctor random: exit 0]`)
- `random 1000 2`: `{"verdict": "PASS", "cases": 1000, "seed": 2, "statuses": {"1": 585, "0": 340, "66": 75}, "asked": {}, "differing": [], "refused": 165, ...}` (`[lane 15-doctor random: exit 0]`)
- `plant`: skipped per owner override ("NO planted bugs").

## OPEN
1. **Honest handling of `doctor` / `doctor --quick` / `doctor migrate-schema plan` when `beads.db` exists without `--no-db` (DISC-069)**:
   - Because `br 0.7.6` runs `sqlite.integrity_check` (`PRAGMA integrity_check`) even under `--quick`, and runs `db.write_probe` + `sqlite3.integrity_check` in full mode, and `doctor migrate-schema plan` runs `PRAGMA integrity_check` twice inside `logical_witness()`, refusing with DISC-069 is the only honest response under exact byte-for-byte parity.
   - How we could answer honestly in a future revision if desired:
     - For `doctor --quick` and `doctor migrate-schema plan`: extend `shell/src/store.rt` with a complete SQLite B-tree/freelist/cell-overlap/overflow/key-order page integrity verifier (matching `PRAGMA integrity_check`), plus canonical DDL/row-hash witnesses for `migrate-schema plan`. That would still leave full `doctor` needing either (a) a schema extension allowing `"status": "skipped"` / `"unverified"` for `db.write_probe` and `sqlite3.integrity_check`, or (b) keeping DISC-069 for full `doctor` while answering `--quick` and `migrate-schema plan` in full.
2. **Non-deterministic `br` library error strings**:
   - Malformed YAML in `config.yaml`, malformed JSON in `metadata.json` / `routes.jsonl`, and arbitrary JSON syntax errors in `issues.jsonl` (other than BOM, conflict markers, and duplicate IDs) embed raw `serde_yml` / `serde_json` Display messages verbatim in `check.message` and `details.parse_error`. The port refuses those with DISC-069 (same rationale as DISC-001).
3. **Counts not measured on real trackers**:
   - In `DISCREPANCIES.md`, counts depending on workspace contents (existing `beads.db` without `--no-db`, malformed YAML/JSON, `policy.yaml` / `routes.jsonl` forms) are marked "not counted" with what to count.
