# Notes on slice 12, the other modes of `sync`

Prefix: `fetched_`
Modules: `Importing` (specs, proofs), `importing` (`beads_rattle/src/`, `shell/src/`)
Clauses: `S32.1`, `S32.2`, ...
Discrepancy numbers: `DISC-059`, `DISC-060`

## What `br` 0.7.6 does (source + 4 rounds of `ask`)

### 1. Argument parsing and mode validation (`src/cli/mod.rs`, `src/cli/commands/sync.rs`, `src/main.rs`)
- `shell/src/line.rt` already parses all 26 `sync` flags and clap conflicts (exit 2).
- `validate_sync_mode_args` runs in `main.rs` **before `.beads/` discovery and before any lock**, exiting 7 with no locks left:
  - `--skip-invalid-records` cannot combine with `--force`, `--rebuild`, or `--rename-prefix`.
  - `--dry-run` only allowed with `--reconcile`, `--reconcile-additive`, or `--migrate-source-repo-path`.
  - `--apply` only allowed with `--reconcile-additive` or `--migrate-source-repo-path`; requires `--expect-plan-sha256` with exactly 64 lowercase hex chars (`0-9a-f`).
  - `--reconcile-additive` rejects `--export-parallelism`, `--force`, `--force-db`, `--force-jsonl`, `--manifest`, `--error-policy`, `--orphans`, `--rename-prefix`, `--rebuild`, `--witness-parallelism`; each `--resolve-source-id` must be unique, nonblank, and trimmed.
  - `--migrate-source-repo-path` rejects `--force`, `--force-db`, `--force-jsonl`, `--manifest`, `--error-policy`, `--orphans`, `--rename-prefix`, `--rebuild`, `--skip-invalid-records`, `--resolve-source-id`.
  - Exactly one of the 8 mode flags (`--flush-only`, `--import-only`, `--merge`, `--reconcile`, `--reconcile-additive`, `--migrate-source-repo-path`, `--status`, `--witness`) must be set.
  - `--reconcile` rejects `--force`, `--rename-prefix`, `--orphans`.
  - `--witness` rejects `--witness-chunk-lines 0` and `--witness-parallelism 0`.
  - `--export-parallelism 0` rejected in all modes.
  - `--rebuild` only allowed with `--import-only`.
- Note: `--status` ignores `--force` (existing `sync_status_opt_force` passes).

### 2. `sync --import-only` (2,510 uses)
- Takes `.write.lock` and `.br-db-write-<path-hash>.lock`, opens DB (or in-memory DB under `--no-db` after checking any existing `beads.db` for pending merge / older schema), then takes `.br-jsonl-write-<path-hash>.lock`.
- **Missing `issues.jsonl`** (existing DB or `--no-db`, even with `--force`/`--rebuild`): leaves 3 locks; JSON (`--json`, `--robot`, `BR_OUTPUT_FORMAT=json`, `TOON_DEFAULT_FORMAT=json` when `BR_OUTPUT_FORMAT` unset) prints compact `{"created":0,"updated":0,"skipped":0,"tombstone_skipped":0,"orphans_removed":0,"blocked_cache_rebuilt":false}\n`; `-q` prints nothing; text prints `No JSONL file found at <canonical-path>\n`.
- **Current DB shortcut** (`!force && !rebuild && !skip_invalid_records`): checks `metadata.last_import_time` non-empty, `metadata.jsonl_content_hash == file_hash(issues.jsonl)` (trimmed non-empty lines + `\n`, SHA-256), and `!coverage_drift` (`db_exportable_issues == jsonl_unique_ids`).
  - `dirty_issues`, `needs_flush=true`, and `jsonl_unimported_source=true` still hit the shortcut.
  - `--orphans`, `--error-policy`, `--manifest`, `--no-auto-import`, `--no-auto-flush`, `--allow-stale`, `--no-daemon`, `--allow-external-jsonl` are ignored on the shortcut path; `routes.jsonl` is not read; empty `issue_prefix` in `config.yaml` does not fail with an existing DB unless `--rename-prefix` is passed.
  - Output: JSON prints all-zero compact JSON (`blocked_cache_rebuilt: false`, even with `-q`); `-q` without JSON prints nothing; plain text (even with `@tty`, `BR_OUTPUT_FORMAT=toon`, `TOON_DEFAULT_FORMAT=toon`) prints `JSONL is current (hash unchanged since last import)\n`.
  - Changes nothing in `beads.db` or `issues.jsonl`; leaves 3 locks.
- **`--import-only --no-db`**: runs strictly in memory (never creates or modifies `beads.db` on disk).
  - Validates JSONL (conflict markers, valid JSON, unique IDs, unique `external_ref` among non-ephemeral issues) and usable `issue_prefix` under 2 locks (before taking the 3rd file lock).
  - Without `--force`/`--rebuild`: hits shortcut if no wisp/ephemeral lines; if wisp/ephemeral lines exist (`coverage_drift`), validates `--orphans` (`strict|resurrect|skip|allow`, case-sensitive), refuses `@tty` (rich panel, DISC-021), prints `Imported from JSONL:` (`created=0, updated=0, skipped=non_tombstone_count, tombstone_skipped=tombstone_count, blocked_cache_rebuilt=true`).
  - With `--force` (not `--rebuild`, not `--rename-prefix`): validates `--orphans`, prints `created=kept_count, updated=0, skipped=ephemeral_count, tombstone_skipped=0, blocked_cache_rebuilt=true`.
  - With `--rebuild` (not `--rename-prefix`): validates `--orphans` and that every kept issue ID starts with configured prefix + `-`, then prints same counts as `--force`.
- **DB-mutating `--import-only`** (no DB without `--no-db`, hash mismatch, missing `last_import_time`, coverage drift on disk DB, `--force`/`--rebuild`/`--skip-invalid-records` without `--no-db`, older schema rebuild, unchecked schema witness): refused with status 7 under **DISC-059** (no SQLite engine, DISC-018).

### 3. `sync --reconcile --dry-run` (`--dry-run` 126 uses, `--reconcile` 74 uses)
- Read-only when DB exists or `--no-db` (no write locks left!). Without DB (`alone`), `br` builds a DB first and leaves 3 locks. Older schemas (`version_12`, `version_18`) fall back to `--no-db` with a warning on stderr.
- Validates JSONL (must exist and be a regular file, no conflict markers, valid JSON, unique IDs, unique `external_ref` among non-ephemeral issues).
- Classifies each non-ephemeral/non-wisp issue (`for_each_reconcile_classified_row`):
  - Phase 1: `external_ref` match against DB `issues` table (first row).
  - Phase 2: exact `id` match against DB `issues`.
  - Phase 3: `content_hash` match against first non-tombstone DB row.
  - Phase 4: `NewIssue` -> `Create`.
  - Matched row is `tombstone` -> `SkipTombstone` (regardless of incoming `updated_at` or status).
  - Otherwise compare incoming `updated_at` (clamped `>= created_at`) vs existing `updated_at`: `>` -> `Update`, `==` -> `SkipEqual`, `<` -> `SkipOlder`.
- `db_only`: count of exportable DB rows (`!ephemeral && !contains_ci("-wisp-")`) whose `id` is not in the set of matched `target_id`s.
- `events_before = events_after` = row count of `events` table (0 for `--no-db` / `alone`).
- False-equal note printed iff `stored_hash_matches_jsonl && (created > 0 || updated > 0)`.
- Text output is plain text even with `@tty`, `BR_OUTPUT_FORMAT=toon`, `TOON_DEFAULT_FORMAT=toon`; `-q` prints nothing.
- `--reconcile` without `--dry-run` mutates `beads.db` -> refused under **DISC-059**.

### 4. `sync --flush-only --force` (`-f`, `--force` 123 uses, `--flush-only` 21,864 uses)
- Answers `sync_flush_opt_force` and `sync_flush_opt_force_short` (from `differences-base.tsv`, listed in `answered.txt`).
- When `--no-db`, `alone`, or existing DB is settled (`is_settled && !is_ahead && !has_retention()`), and `!manifest`, and not `@tty` (rich box, DISC-021):
  - Exports all kept (non-ephemeral/non-wisp) issues sorted by `id` byte order via `write::export_line`, backs up existing `issues.jsonl` to `.br_history/`, writes `issues.jsonl` (mode 600) and `beads.base.jsonl` (mode 600, always taking base lock even if unchanged), leaves all 4 locks, and prints `Exported:` summary (with singular/plural) or compact JSON (with `content_hash = file_hash(exported_file)` and `--error-policy`) or nothing for `-q`.
  - `BR_OUTPUT_FORMAT=json` / `TOON_DEFAULT_FORMAT=json` print JSON; `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` print plain text.
- When DB is dirty, owes flush, differs from file, or has retention: refused under **DISC-059**. `--manifest`: refused under **DISC-060**.

### 5. Refused modes (`DISC-060`)
- `--merge` (195 uses; `--force-jsonl` 30, `--force-db` 1): 3-way DB/JSONL merge saga.
- `--reconcile-additive` (100 uses; `--resolve-source-id` 8, `--apply` 7, `--expect-plan-sha256` 7): live SQLite integrity/FK/schema-catalog witnesses and transactional DB apply.
- `--witness` (0 uses), `--migrate-source-repo-path` (0 uses), `--flush-only --force --manifest` (0 uses), `--reconcile --dry-run` in JSON (`--json`/`--robot`/`BR_OUTPUT_FORMAT=json`).

## Shared files touched
- `alone/types.antt` (added `KnownRow`, `Exported`)
- `beads_rattle/specs/Lib.antt` (added `pub mod Importing`)
- `beads_rattle/proofs/Lib.antt` (added `pub mod VectorsImporting`; will add `pub mod Importing` + proof exports in Step 7)
- `beads_rattle/proofs/Invariants.antt` (added `use Rattle.beads_rattle.specs.Importing as importing` under `-- of slice 12` and loop invariants under `-- invariants of slice 12: the other modes of sync`)
- `beads_rattle/src/lib.rt` (added `pub mod importing;`, `KnownRow`, `Exported`)
- `beads_rattle/src/sync.rt` (made `has_mark`, `push_truth`, `policy_of` `pub`)
- `shell/src/store/standing.rt` (added `pub fn reconcile_state`)
- `shell/src/write.rt` (added `pub fn write_base`)
- `shell/src/lib.rt` (added `pub mod importing;`)
- `tool/src/main.rt` (wired `shell::importing::run(...)` before `shell::run(...)`)

## Open
1. **Oracle determinism for `sync` (`legacy/oracle.py`)**: `"sync"` is in `SETTLED`, so `oracle.py` does **not** scrub `<folder>`/`<name>` from `sync` stdout, and `fixed_clock.so` does not freeze filesystem `mtime`. Consequently, `golden-capture.sh` (which requires 3 identical runs in different tempdirs) cannot capture goldens for `sync` modes whose exit-0 stdout includes an absolute path or real-clock `mtime`:
   - `sync --import-only` (text, without `-q`) when `issues.jsonl` is missing (`No JSONL file found at /.../tmpXXXXXX/.beads/issues.jsonl`) — implemented in `shell/src/importing.rt`, while `cases.py` golden-tests `--json`, `--robot`, and `-q` which are deterministic.
   - `sync --reconcile --dry-run --json` / `--robot` / `BR_OUTPUT_FORMAT=json` (prints `"jsonl_path": "/.../tmpXXXXXX/.beads/issues.jsonl"` and real-clock `"mtime"`). Currently refused under DISC-060 because it cannot be golden-tested until `oracle.py` scrubs paths and mtimes for `sync` (observed in Round 1 & 2 `ask` cases `b_dry_fmt_json`, `e_witness_q`, `e_additive_q`, `e_migrate_settled`).
   - `sync --witness` (text/JSON), `sync --reconcile-additive` (all non-error runs, including `-q`), `sync --migrate-source-repo-path` (non-`-q`), `sync --flush-only --force --manifest` (prints manifest path), and `sync --import-only --skip-invalid-records` (leaves PID-named `.beads/issues.jsonl.<PID>.tmp` file).
2. **Not counted metrics** (repeated in `DISCREPANCIES.md` and final reply):
   - Under `DISC-059`: how many of the 2,510 `--import-only` calls hit a DB that does not already match `issues.jsonl` (changed hash, missing `last_import_time`, coverage drift, no DB without `--no-db`, or `--force`/`--rebuild`/`--skip-invalid-records` without `--no-db`), and how many of the `--flush-only --force` calls hit a dirty/diverged DB vs a settled DB.
   - Under `DISC-060`: how many of the `--reconcile --dry-run` calls (out of 74 `--reconcile` / 126 `--dry-run`) request JSON/robot output vs text output.

## Gates
- `cases`: `253 cases of the slice; 158 are answered by br` (`14008 in all`)
- `clauses`: `14008 cases, 14008 named by a clause`
- `spec`: `148 equations in VectorsImporting` (`819 declaration(s) admitted, 0 not, in 2.92 s`; `ADMITTED`)
- `plant spec`: `{"verdict": "PASS", "planted": 16, "CAUGHT": 16, "SURVIVED": 0, ...}` (before owner order; re-plant after saturation tweak: not planted)
- `plant code`: not planted (owner order: no more planted bugs)
- `plant shell`: not planted (owner order: no more planted bugs)
