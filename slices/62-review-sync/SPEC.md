## S82. Review of `sync` in all its modes (slices 12-import, 39-sync-rest, S15, 23-db-write)

Adversarial review covering every branch of `br sync` (`--flush-only`, `--import-only`, `--reconcile`, `--merge`, `--status`, `--witness`, `--migrate-source-repo-path`, `--reconcile-additive`, mode validation, and post-sync database reads via `dbafter`).

- **S82.1** `sync --flush-only` (multi-write flush, anchor refresh, retention & data-loss guards, dirty ephemerals, policies, `config.yaml`, `metadata.json`, and `--jsonl`):
  - Multi-mutation flush exports all dirty issues, labels, dependencies, comments, and terminal states in canonical ID order, clears `dirty_issues` / `needs_flush` / `purged_ids_pending_export` / `import_omitted_ids`, updates `export_hashes` / `jsonl_content_hash` / `jsonl_row_hashes` / `last_export_time`, preserves machine-local `source_repo_path` in `beads.db` while omitting it from `issues.jsonl`, and honors `sync.history_enabled: false`.
  - Clean no-op flush verifies `jsonl_content_hash` (allowing absent hash only when both DB and JSONL are globally empty), rejects non-empty DB without stored hash or changed JSONL, refreshes `.beads/beads.base.jsonl` whenever missing or byte-divergent (including whitespace-only drift) while rejecting a symlinked anchor, and does not write a manifest or render a rich panel on `@tty --manifest` when nothing is exported.
  - Dirty/needs-flush non-force export refuses when `issues.jsonl` has unresolved conflict markers, changed content (same-ID edit or new unknown ID absent from `purged_ids_pending_export`), or non-empty `import_omitted_ids`, unless `full_export_matches_source` or `--force` is given; `cleared_dirty` counts only exported dirty rows (excluding dirty ephemeral/`-wisp-` rows) while clearing both from `dirty_issues`.
  - Clean retention checks (`deletions_retention_days > 0`) trigger full export when an expired tombstone remains in `issues.jsonl` or a retained tombstone not in `import_omitted_ids` is missing from `issues.jsonl`, refusing if any JSONL row's payload diverges from the DB; `deletions_retention_days: 0` disables tombstone expiration.
  - `--error-policy` accepts case-insensitive aliases (`best_effort`, `best`, `core`, `required_core`, `STRICT`, `partial`), and `config.yaml` `no-db: true`, global `--jsonl`, and `metadata.json` custom `database`/`jsonl_export` names work across flush modes.
  Cases: revsync_flush_*
- **S82.2** `sync --import-only` incremental DB writes, collisions, comments, wisps/ephemerals, dirty DB interaction, and config/metadata:
  - Incremental DB import applies mixed Create / Update / SkipOlder / SkipEqual / TombstoneProtected / EphemeralSkipped actions even when `beads.db` already holds dirty rows or `needs_flush=true`, preserving DB-only rows, dirty markers, and existing `source_repo_path` values.
  - Ephemeral and `-wisp-` JSONL rows increment `skipped`.
  - Collision detection resolves `external_ref` and `content_hash` matches (rewriting incoming dependencies to the matched target ID), rejects unresolved same-ID differing-`created_at` collisions, and accepts `DisplacedId` when the unchanged local issue appears under another ID in the JSONL.
  - Comments union across both Update and Skip actions; byte-identical duplicate comments on an issue are deduplicated (reporting `exact_duplicate_comments_deduplicated` in JSON and a warning line in text), while conflicting duplicate comment IDs fail.
  - Dangling non-`external:` dependencies on imported issues are dropped while `external:*` dependencies are kept.
  - Stored-hash shortcut rejects coverage drift when exportable DB count disagrees with unique JSONL ID count.
  - `config.yaml` `no-db: true`, `BEADS_NO_DB=1`, global `--jsonl`, and `metadata.json` custom `database`/`jsonl_export` are honored.
  Cases: revsync_imp_mixed_*, revsync_imp_dirty_*, revsync_imp_coll_*, revsync_imp_id_coll_*, revsync_imp_comment_*, revsync_imp_exact_dup_*, revsync_imp_conflict_dup_*, revsync_imp_dangling_*, revsync_imp_ext_dep_*, revsync_imp_db_only_*, revsync_imp_preserves_*, revsync_imp_wisp_*, revsync_imp_ephemeral_*, revsync_imp_cfg_*, revsync_imp_global_*, revsync_imp_meta_*, revsync_imp_env_*, revsync_imp_shortcut_*
- **S82.3** `sync --import-only` `--force`, `--rebuild`, `--orphans`, and `--rename-prefix`:
  - `--orphans` validates exact lowercase values (`strict`, `resurrect`, `skip`, `allow`) on all non-shortcut DB imports (rejecting invalid or uppercase values with `VALIDATION_FAILED`).
  - `--force` and `--rebuild` preserve local DB tombstones missing from JSONL or threatened with resurrection, counting resurrection attempts in `tombstone_skipped`; `--rebuild` without `--rename-prefix` delegates to auto-recovery rebuild (preserving dirty live issues and tombstones while removing non-JSONL orphans).
  - `--rename-prefix` (both on real DB and `--no-db`) renames non-tombstone IDs that do not match the configured prefix family (keeping `<prefix>-<slug>-*`, collapsing one doubled prefix segment, falling back to `regenerated-on-collision` when the target ID is occupied), stashes `old_id` in `external_ref` when absent, clears duplicate `external_ref`s, rewrites dependency and comment IDs, formats `prefix_renames` in JSON and up to `HUMAN_WITNESS_LIMIT` (`32`) entries in text, and handles absent-DB rename deferral / conflict rules.
  Cases: revsync_imp_orphans_*, revsync_imp_force_*, revsync_imp_rebuild_*, revsync_imp_rename_*
- **S82.4** `sync --import-only --skip-invalid-records`:
  - Salvages valid lines alongside malformed JSON, out-of-range priority, or invalid dates while preserving dirty DB rows, DB-only rows (`needs_flush=true`), and existing `source_repo_path` values; honors shortcut on clean valid JSONL, and enforces `--no-db` / `config.yaml` `no-db: true` parse-before-salvage errors.
  Cases: revsync_skip_*
- **S82.5** `sync --reconcile` (`--dry-run` and live apply):
  - Repairs false-equal states (matching stored hash with older DB rows) and dirty DB states by applying Created/Updated JSONL rows directly into `beads.db` without losing DB-only rows, `events`, `gate_results*`, `capacity_*`, `dirty_issues`, or `source_repo_path`.
  - Sets `needs_flush=true` iff `uncertified_local_wins > 0` (any skipped row whose DB payload differs from JSONL, including `SkipEqual` with divergent fields) or `db_only > 0`, leaving `needs_flush=false` when `SkipOlder` rows match JSONL payload.
  - Counts and removes dangling non-`external:` dependencies on Created/Updated rows (`Dangling dependency rows removed: N`), preserves `external:*` dependencies, counts relation rows written, handles `external_ref` / `content_hash` matches, tombstones, wisps, `--no-db` live, absent DB live, aged schema 12 live, and global `--jsonl`.
  Cases: revsync_rec_*
- **S82.6** `sync --merge` (two-machine 3-way merge, ID collisions, tombstones, comments, `source_repo_path`, `events`, retention, actors, pending receipts):
  - External deletions under `--force-jsonl` tombstone non-terminal local issues with `closed_at = NULL`, `deleted_by = actor`, `delete_reason = "merge deletion"`, `original_type`, an `EventType::Deleted` row, and `close_metadata` cleared, leaving `beads.db` consistent with `issues.jsonl` for subsequent reads (`dbafter`); already-closed and already-tombstoned rows preserve their prior closure/tombstone fields, and local-modified vs external-deleted keeps local under `LocalExport` base policy for manual/`--force-db`/`--force` while tombstoning under `--force-jsonl`.
  - ID collisions (`created_at` differs) keep the earlier issue (ties favor local), relocate the later side (whether external or local), rewrite `depends_on_id` references across all issues on the relocated side, converge with `already_relocated: true` when the counterpart already exists on the other side, allocate `.N` child IDs cleanly, and remap local tombstone IDs.
  - Comment multiset union preserves shared comments and bumps `updated_at` by `+1us` (wrapping `.999999Z` to the next second); `AmbiguousBase` under `--force` favors local on older/equal external timestamps; tombstone winners do not receive `br-sync` merge comments.
  - Preserves local `source_repo_path` in `beads.db` (`#528`), applies `deletions_retention_days` on export, records `EventType::Commented` for merge notes, rejects blank or untrimmed `--actor`, resumes or validates pending merge receipts, enforces missing-base / missing-JSONL / symlink-base / conflict-marker-base guards, and honors `--no-db`, global `--jsonl`, and `config.yaml` `no-db: true`.
  Cases: revsync_merge_*
- **S82.7** `sync --status`:
  - Reports combined `jsonl_newer` + `db_newer` anomalies (prioritizing JSONL-newer in text), `jsonl_unimported_source`, `needs_flush`, `coverage_drift` (including JSONL wisps counted in `jsonl_unique_ids` vs DB ephemerals excluded from `db_exportable_issues`), start-of-line conflict markers (`unsafe`), truncated WAL (`1..31` bytes, `recoverable`), lone SHM (`sidecar_mismatch`), 0-byte journal (`journal_sidecar_present`), stale (>30m) vs fresh `.beads.lock`, empty vs non-empty DB without `issues.jsonl`, absent DB (`alone` and `--no-db`), `config.yaml` `no-db: true`, `metadata.json` custom names, `@tty`, and `TOON_DEFAULT_FORMAT=toon`.
  Cases: revsync_status_*
- **S82.8** `sync --migrate-source-repo-path`, `--witness`, and `--reconcile-additive`:
  - `--migrate-source-repo-path` inspects column `36` (`source_repo_path`, not column `23` `source_repo`), rejects duplicate `external_ref` across DB and JSONL, handles source-newer, DB-newer, tombstones, wisps, and missing `issues.jsonl` (`-q` and `--apply`).
  - `--witness` handles empty `issues.jsonl` (`-q`) and rejects conflict markers in `beads.base.jsonl` or directory `beads.base.jsonl` / `issues.jsonl`.
  - `--reconcile-additive` rejects empty 0-byte `beads.db` on `--dry-run` and conflict-marked `issues.jsonl` on `--apply --no-db`.
  Cases: revsync_mig_*, revsync_wit_*, revsync_add_*
- **S82.9** Mode and flag validation edge cases:
  - Rejects `--flush-only --skip-invalid-records`, `--status --apply`, `--reconcile-additive --force-db`, `--reconcile-additive --witness-parallelism`, `--migrate-source-repo-path --skip-invalid-records`, `--migrate-source-repo-path --resolve-source-id`, `--migrate-source-repo-path --force-jsonl`, and `--flush-only --rebuild` before opening `.beads/`.
  Cases: revsync_val_*

### Updated older clauses

- **S15.2** `sync --flush-only` refreshes missing or byte-divergent `beads.base.jsonl` on certified no-op flushes, excludes dirty ephemerals from `cleared_dirty`, enforces `import_omitted_ids` / `purged_ids_pending_export` / `clean_retention_export_required` / `full_export_matches_source`, and honors `config.yaml` `no-db`, global `--jsonl`, and `metadata.json` custom paths (see S82.1).
  Cases: revsync_flush_*
- **S15.6** `sync --status` evaluates all file-state anomalies (`truncated_wal`, `sidecar_mismatch`, `journal_sidecar_present`, stale `.beads.lock`, conflict markers), `jsonl_newer` / `db_newer` priority, and `coverage_drift` against exportable DB rows vs unique JSONL IDs (see S82.7).
  Cases: revsync_status_*
- **S32.2** `sync --import-only` rejects stored-hash shortcut on coverage drift, validates `--orphans` on all non-shortcut DB imports, counts ephemeral/wisp rows in `skipped`, preserves dirty DB rows / tombstones / `source_repo_path`, handles `DisplacedId` and exact duplicate comment deduplication, and implements full `--rename-prefix` with `HUMAN_WITNESS_LIMIT = 32` (see S82.2, S82.3).
  Cases: revsync_imp_*
- **S32.6** `sync --reconcile` applies Created/Updated rows on false-equal and dirty DBs, cleans and counts dangling non-`external:` dependencies, sets `needs_flush` from `uncertified_local_wins > 0 || db_only > 0`, and preserves DB-only rows, events, and `source_repo_path` (see S82.5).
  Cases: revsync_rec_*
- **S42.2** Updates `sync --flush-only` and `sync --status` with the full S82.1 and S82.7 certification, retention, dirty-ephemeral, and custom-metadata rules.
  Cases: revsync_flush_*, revsync_status_*
- **S42.7** Updates `sync --import-only`, `sync --reconcile`, and `sync --merge` with the full S82.2, S82.3, S82.5, and S82.6 behaviors (`HUMAN_WITNESS_LIMIT = 32`, tombstone preservation, collision renames, dangling dep counts, and `dbafter` DB consistency).
  Cases: revsync_imp_*, revsync_rec_*, revsync_merge_*
- **S59.1** `sync --import-only --skip-invalid-records` applies salvaged rows even onto dirty DBs and preserves `source_repo_path` and `jsonl_row_hashes` (see S82.4).
  Cases: revsync_skip_*
- **S59.4** `sync --reconcile` populates `orphan_dependencies_cleaned`, `uncertified_local_wins`, `blocked_cache_entries`, and `child_counter_entries` accurately on live apply (see S82.5).
  Cases: revsync_rec_*
- **S59.5** `sync --migrate-source-repo-path` reads column 36 (`source_repo_path`, not column 23 `source_repo`) and rejects duplicate `external_ref` (see S82.8).
  Cases: revsync_mig_*, revsync_wit_*
- **S59.6** `sync --merge` keeps `closed_at = NULL` on newly tombstoned non-terminal issues, writes `EventType::Deleted`/`Commented` events, preserves local `source_repo_path`, rewrites cross-issue dependencies and `already_relocated` collisions, validates trimmed nonblank `--actor`, and refreshes `jsonl_row_hashes` from the exported file (see S82.6).
  Cases: revsync_merge_*
