# Slice 72-review-labels: Specification Clauses and Revisions

Adversarial review of `label` (`list`, `list-all`, `add`, `remove`, `rename`), `reopen`, `defer`, `undefer`, and `delete`, updating older clauses `S19`, `S20`, and `S29` where implementation and review exposed gaps.

## Revised Older Clauses (`S19`, `S29`)

- **S19.1** (revised): `reopen` resolves each input id via `br`'s `IdResolver::resolve` (`Relations.resolve_id_with_prefix`): trims Unicode whitespace, lowercases Unicode, checks exact match, checks `<prefix>-<norm>` when no `-` is present (where `<prefix>` is the effective normalized issue prefix from env/config/DB, else the first non-tombstone issue's prefix in JSONL, else `"br"`), then falls back to unique hash-base substring matching (with optional `<prefix>-` and `.<child>` constraints). Missing, ambiguous, blank, or wisp ids are refused. Without an id, `reopen` reads `.beads/last-touched` in non-JSON/non-robot mode with the recorded actor.
  Cases: revlab_reopen_*

- **S29.2** (revised): `label list ISSUE` is a read that follows routes (`DISC-025`). It resolves `ISSUE` via `Relations.resolve_id_with_prefix` using the effective normalized issue prefix (env/config/DB, else first non-tombstone JSONL issue prefix, else `"br"`), refuses missing, ambiguous, blank, or wisp ids, and includes tombstones. `--json` prints a JSON array of that issue's sorted labels; plain text prints `Labels for ID:` followed by `  LABEL` lines, or `No labels for ID.`; rich TTY output (`label_list_rich`) prints the **resolved canonical issue id**, never the raw input string.
  Cases: revlab_ll_*

- **S29.3** (revised): `label add` and `label remove` resolve each issue id via `Relations.resolve_id_with_prefix` using the effective normalized issue prefix (env/config/DB, else first non-tombstone JSONL issue prefix, else `"br"`), refusing missing, ambiguous, blank, wisp, or tombstone ids. With `-l`/`--label` (repeatable), every positional word is an issue id (at least one) and `-l` values are comma-split, trimmed of Unicode whitespace, skipping empty segments (at least one). Without `-l`, at least two positional words are required; walking back from the last word while `split > 1` and the word fails `is_id` separates leading issue ids from trailing positional labels (not trimmed or comma-split). Every label must satisfy `is_label` (1..=50 bytes of `[A-Za-z0-9_:-]`).
  Cases: revlab_la_*, revlab_lr_*

- **S29.9** (revised): `defer` resolves all input ids via `Relations.resolve_id_with_prefix` using the effective normalized issue prefix (refusing missing, ambiguous, blank, or wisp ids), skips `closed`/`tombstone` (`cannot defer STATUS issue`) and already-`deferred` issues whose `defer_until` is already identical (`already deferred`), and defers the rest (`status = deferred`, `defer_until = until`, `updated_at = now`). `--until` accepts RFC 3339 (with optional `:00` offset seconds, space separator, lowercase `t`/`z`), `YYYY-MM-DD`, relative `[+-]N(m|h|d|w)` (requiring `=` for negative offsets due to clap), and ASCII case-insensitive keywords `today`, `yesterday`, `tomorrow`, `next-week`, `nextweek`.
  Cases: revlab_def_*

- **S29.10** (revised): `undefer` resolves all input ids via `Relations.resolve_id_with_prefix` using the effective normalized issue prefix (refusing missing, ambiguous, blank, or wisp ids), skips issues with `status != deferred` and no `defer_until` (`not deferred (status: STATUS)`), and skips `closed`/`tombstone` issues even with `defer_until` (`cannot undefer STATUS issue`). For `deferred` issues it restores `status = open`, clears `defer_until`, and validates/attaches `--transition-comment`; for non-deferred non-terminal issues with `defer_until` it keeps their status, clears `defer_until`, and ignores `--transition-comment`.
  Cases: revlab_undef_*

- **S29.11** (revised): `delete` collects ids from positional arguments and `--from-file PATH` (skipping blank and `#`-prefixed lines after trimming Unicode whitespace, handling both LF and CRLF), resolves each input id via `Relations.resolve_id_with_prefix` using the effective normalized issue prefix (refusing missing, ambiguous, blank, or wisp ids), deduplicates, and sorts by bytes. Direct dependents (`blocked_dependents`) and transitive closure (`cascade_delete`) govern preview, `--dry-run`, `--force`, and `--cascade` modes.
  Cases: revlab_del_*

- **S29.12** (revised): Actual `delete` counts and removes every valid dependency link touching `final_ids`, including both local bonds (`is_there b.target issues`) and `external:` bonds (`is_external_exact b.target`, `Deleting.is_valid_bond`). Soft delete normalizes `closed_at` from the issue's pre-delete status via `Record.closed_field (status_in parts)` (dropping stray `closed_at` on non-terminal issues and synthesizing `closed_at = updated_at` on terminal issues that lacked one). Under `delete --hard --json` and rich TTY output (`dbwrite.delete_hard_json`), `orphaned_issues` is computed from the resolved `deleted` ids (never raw unresolved CLI tokens), and `events_removed` counts 1 `remove_all_dependencies` event for every deleted issue having at least one touching local or `external:` dependency link (with `DISC-052` still refusing multi-node internal-edge sets whose `HashSet` iteration order is non-deterministic). Under `delete --hard` without `--no-db` beside wisps in `.beads/issues.jsonl`, `br`'s full-export stale-database guard fails auto-flush after taking the JSONL write lock and `.br_history` backup, leaving `.beads/issues.jsonl` unchanged while purging the SQLite database and clearing `last-touched` (exit 0).
  Cases: revlab_del_*

## New Clauses (`S92`)

- **S92.1 (Prefix-aware `IdResolver` in proved core and shell)**: `Relations.resolve_or_with_prefix` and `Relations.resolve_all_with_prefix` propagate the effective normalized issue prefix into `Labels.label_list_with_prefix`, `Labels.label_change_with_prefix`, `Reopen.issues_reopen_with_prefix`, `Later.defer_issues_with_prefix`, `Later.undefer_issues_with_prefix`, and `Deleting.delete_issues_with_prefix`. The shell computes the effective prefix (`write::id_prefix_for`) matching `br`'s `load_config` + `id_config_from_layer`: `BD_ISSUE_PREFIX`/`BD_PREFIX`, `.beads/config.yaml` (`issue_prefix`, `issue-prefix`, `prefix`), home config, DB `config` table, first non-tombstone JSONL issue prefix, and default `"br"`, normalized via `write::normalize_prefix`, and passes it to both the proved core and `changing::diagnose_*` error diagnostics.
  Cases: revlab_ll_issue_part_pfx_*, revlab_ll_part_*, revlab_la_part_*, revlab_lr_part_*, revlab_reopen_part_*, revlab_def_part_*, revlab_undef_part_*, revlab_del_part_*

- **S92.2 (Canonical resolved issue id in `label list` rich TTY output)**: `shell::labels::run` resolves the requested issue id via `relations::resolve_id_with_prefix` before calling `panels::label_list_rich`, so uppercase (`A-1`), padded (`  a-1  `), substring (`xyz`), and prefix-disambiguated (`1`) inputs display the canonical issue id in TTY headers.
  Cases: revlab_ll_issue_upper_tty, revlab_ll_issue_padded_tty, revlab_ll_issue_part_substr_tty, revlab_ll_issue_part_pfx_tty

- **S92.3 (Resolved targets for `delete --force --hard` orphans)**: `shell::deleting::run` passes `&done.deleted` (already resolved, sorted, and deduplicated) rather than raw lowercased CLI tokens to `beads_rattle::dbwrite::delete_hard_json` for both `--json`/TOON and rich TTY rendering, ensuring `orphaned_issues` is populated accurately for partial, prefixed, and whitespace-padded issue ids.
  Cases: revlab_del_part_pfx_force_hard, revlab_del_part_force_hard_*, revlab_del_part_substr_force_hard*, revlab_del_padded_force_hard

- **S92.4 (`external:` dependencies in `Deleting.is_valid_bond`)**: `Deleting.is_valid_bond` accepts both local issues (`is_there b.target issues`) and external dependency targets (`is_external_exact b.target`), matching `br`'s `remove_all_dependencies` accounting for `dependencies_removed` and `events_removed` on soft and hard deletes while leaving surviving issues' `external:` links untouched.
  Cases: revlab_del_ext_soft_json, revlab_del_ext_hard_json, revlab_del_ext_and_local_hard, revlab_del_surv_ext_hard

- **S92.5 (`label list-all` and `label rename` parity verification)**: `label list-all` (`S20`) and `label rename` (`S29.5`) are verified across empty/single/multi-issue counts, ASCII byte sorting, case sensitivity, tombstones, closed/deferred/wisp exclusions, `--no-db`, `--no-auto-flush`, `-q`, `@tty`, `@TOON_DEFAULT_FORMAT=toon`, invalid JSONL labels, rename-onto-existing deduplication, same-name no-op, missing label, and `last-touched` preservation.
  Cases: revlab_lla_*, revlab_lren_*

- **S92.6 (Post-write SQLite consistency and output-mode matrix)**: All `revlab_` write commands (`label add`, `label remove`, `label rename`, `reopen`, `defer`, `undefer`, `delete`) are verified with post-write SQLite comparison (`dbafter revlab_`), including `--no-auto-flush`, blocked-cache recomputation on `reopen`, `ready` visibility of deferred issues with past `defer_until`, and `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT`/`--robot`/`-q`/`@tty` precedence combinations.
  Cases: revlab_*

- **S92.7 (TTY `delete --dry-run` blocked-dependents precedence)**: When `delete` (soft or `--hard`) has `--dry-run` alongside non-empty `blocked_dependents` without `--force`/`--cascade`, `shell::deleting::run` detects non-empty `blocked_dependents` and passes `is_dry = false` to `panels::delete_rich`, rendering `Blocked by Dependents` rather than `Dry Run Preview`.
  Cases: revlab_del_dry_blocked_tty, revlab_del_hard_dry_blocked_tty

- **S92.8 (`delete --hard` beside wisps auto-flush guard)**: On `delete --hard` (explicit ids or tombstone purge) without `--no-db` and without `--no-auto-flush`, when `.beads/issues.jsonl` contains any wisp (`has_wisp`), `shell::deleting::run` matches `br`'s stale-database `AUTO_FLUSH_FAILED` guard: acquires the JSONL write lock, writes the `.br_history` backup, updates `beads.db` via deferred mutation without overwriting `.beads/issues.jsonl`, clears `last-touched`, emits a warning on stderr, and exits 0.
  Cases: revlab_del_hard_wisp_db_json, revlab_del_hard_wisp_db_lt, revlab_del_hard_wisp_db_toon, revlab_del_purge_wisp_db_json

- **S92.9 (Soft `delete` `closed_at` normalization)**: `Deleting.tomb_dated` emits `closed_field (status_in parts) parts`, matching `br`'s JSONL import invariant (`normalize_issue`): non-terminal issues drop any stray `closed_at` when tombstoned, while terminal issues without `closed_at` receive `closed_at = updated_at`.
  Cases: revlab_del_soft_open_closed_at, revlab_del_soft_closed_no_closed_at
