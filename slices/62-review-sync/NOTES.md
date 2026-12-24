# Notes on slice 62-review-sync (`revsync_`, round 2)

- Review of slices `12-import` (`S32`), `39-sync-rest` (`S59`), and `sync` paths in `S15` and `23-db-write` (`S42`).
- Tree: `trees/62-review-sync/` (copy of `join-31`).
- Prefix: `revsync_` (in `slices/62-review-sync/prefix`).
- Clauses: `S82.1`..`S82.9` (plus updated older clauses in `slices/62-review-sync/SPEC.md`).
- Discrepancy numbers: none opened (`DISC-162`/`DISC-262` unused; all 62 differences found against `join-31` were fixed in place).
- Not planted (round-2 rules).
- Status: **COMPLETE** — all 205 `revsync_` cases pass `run`, 0 DB-content diffs in `dbafter revsync_`, `random 1000 7` and `random 1000 42` pass with 0 differing / 0 refused, and `run-all` passes 21,315 of 21,354 cases (+ 35 agreed refusals), failing **only** the 4 pre-existing `join-31` `syncr_merge_*` cases the joiner instructed not to fix.

## Differences Found Against Unmodified `join-31`

- **Total confirmed differences found: 62 cases** (across **21** distinct root causes), all fixed in place with **0** new refusals:
  - **51** failures in `./lane 62-review-sync run` (`154 of 205` passed on unmodified `join-31`).
  - **11** additional silent database-content divergences caught only by `./lane 62-review-sync dbafter revsync_` (cases that passed `run` while silently losing/corrupting DB rows, metadata, or `source_repo_path`, or omitting DB writes on `--no-db --rebuild --rename-prefix`).

## Older Clauses Found Wrong or Missing (and Fixes Applied)

### 1. `sync --flush-only` (`S15.2`, `S15.9`, `S32.7`, `S42.2`, `S59.3`)
- **Dirty ephemerals/wisps (`br-src/src/sync/mod.rs:12810`, `sync.rs:2905`)**: `cleared_dirty` counted all rows in `dirty_issues` instead of only exported dirty rows (`exported_marked_at.len()`, excluding dirty ephemeral/`-wisp-` rows while clearing both). Fixed by adding `exported_dirty_count` to `sqlwrite::DbExport` and passing it into `flush_answer`.
- **Clean no-op anchor maintenance & guards (`sync.rs:2530-2660`)**: missing clean no-op refresh of `.beads/beads.base.jsonl` when missing or byte-divergent (including whitespace-only drift), symlink/directory anchor rejection, missing `jsonl_content_hash` rejection on non-empty DBs (allowed only when both DB and JSONL are empty), and `clean_retention_export_required` full-payload certification (failing closed on payload drift, honoring `import_omitted_ids` and `deletions_retention_days: 0`). Fixed in `shell/src/dbwrite.rt::run_flush_only_ex`.
- **Dirty DB / `needs_flush` data-loss guards (`sync.rs:2675-2725`)**: external JSONL edits or new unknown IDs while dirty must refuse non-force flush unless `full_export_matches_source` or the missing ID is in `purged_ids_pending_export`; non-empty `import_omitted_ids` must refuse non-force full export (`ensure_full_export_preserves_imported_omissions`). Fixed in `shell/src/dbwrite.rt::run_flush_only_ex` and `shell/src/sqlwrite.rt::finalize_flush` (which now clears `purged_ids_pending_export` and `import_omitted_ids`).
- **`--flush-only --manifest` on `@tty` (`dbwrite.rt`)**: previously refused rich TTY before checking whether flush was a clean no-op (`Nothing to export (no dirty issues)` writes no manifest and prints no rich panel). Moved the `DISC-041` check after the clean no-op path.
- **`config.yaml` `no-db: true` / `BEADS_NO_DB` / `metadata.json` custom names**: wired `setup::apply_config_flags` into `shell/src/importing.rt::run_flush_force` and `run_import_only` / `run_reconcile`.

### 2. `sync --import-only` (`S32.2`–`S32.5`, `S42.7`, `S59.1`)
- **`HUMAN_WITNESS_LIMIT` off by 12 (`beads_rattle/src/dbwrite.rt`, `beads_rattle/specs/DbWrite.antt`)**: truncated prefix-rename text output at `20` instead of `br`'s `32` (`sync.rs:344, 4158`), and lacked `fallback` (`regenerated-on-collision`) and `exact_duplicate_comments_deduplicated` formatting. Fixed in proved core (`PrefixRename`, `import_full_answer_ex`, `rename_more`, `rename_block`, `Invariants.antt`, `alone/types.antt`) with 81 equations in `VectorsRevSync`.
- **`--orphans` validation dropped on DB writes (`importing.rt`, `dbwrite.rt`)**: `importing.rt` never forwarded `flags.orphans` to `run_import_db_write`, so invalid (`bogus`) or uppercase (`STRICT`) `--orphans` silently succeeded on real DB imports. Fixed by passing `flags.orphans.as_deref()` and validating on all non-shortcut DB import paths.
- **`--rename-prefix` unimplemented on DB writes & `--no-db --rebuild/--force` DB write (`dbwrite.rt`, `syncrest.rt`, `importing.rt`)**: implemented `prefix_preserving_rename` (single doubled-prefix collapse, `<prefix>-<slug>-*` matching, `IdGenerator` SHA-256 fallback on collision, `old_id` -> `external_ref` stash, duplicate `external_ref` clearing, dependency/comment ID rewriting, `should_defer_jsonl_recovery` on absent DB). Also fixed `importing.rt` so `--no-db --rebuild/--force --rename-prefix` routes through `run_import_db_write`, matching `br`'s `replace_database_from_jsonl_snapshot` which writes the rebuilt `.beads/beads.db` on disk.
- **`--force` and `--rebuild` tombstone & dirty-live-row preservation (`dbwrite.rt`)**: previously wiped `db_empty()`, losing unflushed DB tombstones and dirty live rows and reporting `tombstone_skipped: 0`. Added `restore_preserved_into_db` with scoped `source_repo_path` restoration and `preserved_resurrection_attempts` accounting.
- **Incremental DB import silent data loss & collisions (`dbwrite.rt`, `syncrest.rt::apply_direct_db_import`)**: previously called `store::merge::source(..., Use::Read, false)` which skipped importing whenever `beads.db` was dirty (`is_newer == true`), silently overwrote unresolved ID collisions, wiped `source_repo_path`, dropped comment unions on Skip, and missed `exact_duplicate_comments_deduplicated`. Replaced with `syncrest::apply_direct_db_import` indexing all DB rows (including ephemeral rows, matching `load_import_metadata_maps`), resolving `external_ref` / ID / `content_hash` collisions and `DisplacedId`, unioning comments on Update and Skip, deduplicating exact duplicate comments, preserving `source_repo_path` and DB extras, and recording `export_hashes` / `import_omitted_ids` / `needs_flush`.
- **`--skip-invalid-records` (`syncrest.rt::run_import_skip_invalid`)**: fixed dirty-DB data loss, `source_repo_path` preservation, and `jsonl_row_hashes` updates.

### 3. `sync --reconcile` (`S32.6`, `S42.7`, `S59.4`)
- **False-equal & dirty-DB silent no-op on apply (`dbwrite.rt::run_reconcile_apply`, `syncrest.rt::run_reconcile_json_mode`)**: switched to `syncrest::apply_direct_db_import` so Created/Updated JSONL rows are actually applied onto false-equal and dirty DBs without dropping DB-only rows, `events`, `gate_results*`, `capacity_*`, `dirty_issues`, or `source_repo_path`.
- **Missing `orphan_dependencies_cleaned` & wrong `needs_flush` / `uncertified_local_wins`**: now counts dangling non-`external:` dependencies on Created/Updated rows and computes `uncertified_local_wins` via `sync_equals_with_defaults`, setting `needs_flush = uncertified_local_wins > 0 || db_only > 0`.

### 4. `sync --merge` (`S32.8`, `S42.7`, `S59.6`)
- **Post-merge DB consistency (`syncrest.rt::run_merge_full`)**: cleared `bypassed_policy`/`bypass_reason`/`policy_gates_fired` on merge-deleted tombstones, preserved local `source_repo_path` (`#528`), enforced nonblank trimmed `--actor`, defaulted `dep.created_by = "import"`, guarded missing base, switched lock open to `Use::FlushMeta` for pending merge receipts, and implemented full `CounterpartIndex` + `CollisionGroups` + `rekey_issue_map` (rewriting cross-issue `depends_on_id`, converging `already_relocated: true`, and remapping local tombstones).

### 5. `sync --migrate-source-repo-path`, `--witness`, `--reconcile-additive`, `--status` (`S15.6`, `S59.5`)
- **`run_migrate_source_repo_path` wrong column (`syncrest.rt`)**: read column `23` (`source_repo`) instead of column `36` (`store::ISSUE_PATH` = `source_repo_path`), failed on missing `issues.jsonl`, and missed duplicate `external_ref` checking across DB + JSONL projection. Fixed while preserving raw `sync_equals_sig` comparison matching `br-src/src/cli/commands/sync.rs:4959`.
- **`run_witness` & `run_reconcile_additive` (`syncrest.rt`)**: added base-file conflict-marker check in `--witness` and 0-byte DB check in `--reconcile-additive --dry-run`.

## Files Modified

- Core & specs:
  - `beads_rattle/specs/DbWrite.antt`
  - `beads_rattle/src/dbwrite.rt`
  - `beads_rattle/proofs/Invariants.antt`
  - `beads_rattle/proofs/Lib.antt`
  - `alone/types.antt`
- Shell:
  - `shell/src/sqlwrite.rt`
  - `shell/src/dbwrite.rt`
  - `shell/src/importing.rt`
  - `shell/src/syncrest.rt`
- Slice 62 artifacts:
  - `slices/62-review-sync/prefix`
  - `slices/62-review-sync/cases.py` (205 `revsync_` cases, `stored:`/`zhex:` only, zero `hex:` DBs)
  - `slices/62-review-sync/SPEC.md`
  - `slices/62-review-sync/vectors.py` (81 equations in `VectorsRevSync`)
  - `slices/62-review-sync/random.py`
  - `slices/62-review-sync/DISCREPANCIES.md`
  - `slices/62-review-sync/differences.tsv`
  - `slices/62-review-sync/answered.txt`
  - `slices/62-review-sync/NOTES.md`

## Gate Results (After Final Edit)

- `cases`: `205 cases of the slice; 157 are answered by br` (exit 0; 21,354 total)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 40, "declarations": 2437, "not_admitted": 0, "left_to_the_build": [], "only_equations": 82, "stand_in_types": true, "seconds": 0.57, "project": null}` (exit 0; `81 equations in VectorsRevSync`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `205 of 205 cases match the original (stderr not compared). 21149 others weren't asked` / `{"verdict": "PART", "passed": 205, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 205, "left_out": 21149, "stderr": false}` (exit 0)
- `dbafter revsync_`: `{"cases": 205, "equal": 191, "differ": 14, "by_place": [["status 7 and 6", 5], ["status 7 and 4", 5], ["the answer", 4]]}` (exit 0)
  - **0 DB-content (`list --json`) diffs.** All 14 diffs are pure `brerror::report` (slice 45) harness differences where `legacy/oracle.py` normalizes `br`'s non-zero exits (`4` `VALIDATION_FAILED`, `6` `SYNC_CONFLICT`) to `7` and strips JSON error stdout, whereas `dbafter` compares against raw `port` output/exit code (all 14 pass `run` and `run-all` under `oracle_port.py`):
    - `status 7 and 6` (5 `SYNC_CONFLICT` cases): `revsync_flush_dirty_jsonl_same_id_edit`, `revsync_flush_dirty_jsonl_new_id`, `revsync_flush_dirty_jsonl_matches`, `revsync_flush_omitted_refused`, `revsync_flush_ret_diverged_payload_err`.
    - `status 7 and 4` (5 `VALIDATION_FAILED` cases): `revsync_imp_orphans_invalid_db`, `revsync_imp_orphans_upper_db`, `revsync_imp_orphans_invalid_force`, `revsync_val_apply_with_status`, `revsync_val_flush_rebuild`.
    - `the answer` (4 `CONFIG_ERROR` exit-7 `--json` cases emitting structured `{"error":...}`): `revsync_flush_noop_nonempty_no_hash`, `revsync_flush_noop_jsonl_changed`, `revsync_flush_dirty_conflict_mark`, `revsync_flush_dirty_ephemeral_in_jsonl`.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 786, "7": 154, "2": 60}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 804, "2": 60, "7": 136}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `run-all`: `21315 of 21354 cases match the original (stderr not compared), and 35 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` / `{"verdict": "FAIL", "passed": 21315, "refused_as_agreed": 35, "failed": 4, "unclear": 0, "pending": 0, "cases": 21354, "left_out": 0, "stderr": false}`
  - The **4** failures are **exclusively** the 4 pre-existing `join-31` `syncr_merge_*` cases the joiner instructed not to fix (fixed by the joiner for `join-33`): `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`. Zero other failures across all 21,354 cases.

## OPEN

- None.
