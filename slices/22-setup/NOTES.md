# Notes on slice 22-setup (round 2 — rebased onto join-18 + five `close_policy` gates)

Status: **READY** — rebased onto `join-18` (round 1 + round-2 slices 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 30, 31, 33, 34) keeping both behaviors at all 18 rebase points, keeping all five `close_policy` gates + `--bypass-policy` JSONL audit export (`S41.10`), and passing every gate (`cases`, `spec`, `build`, `run`, `run-all`, `random 1000 7`, `random 1000 42`, `dbafter`); not planted (steps 6 and 9 off by owner's order).

## DISC breakdown (205 remaining refused cases after join-14 -> 189 answered, 16 remaining)

- **DISC-015 (8 cases): answered in full (8/8, 0 remaining).**
  - `show --no-db` JSON & text (`show_no_db`, `astext_show_no_db`, plus `setupx_show_nodb_*` and `setupx_inh_show_nodb`), preserving raw `Status::Deserialize` values (e.g. `"done"`), unclamped `updated_at`, raw `external_ref`, wisps, and missing-dependency placeholders.
  - `inherited_context` on `show` (JSON & deduplicated text, with and without `--no-db`) and `update --status in_progress` (text), selecting the immediate parent by lexicographically smallest `depends_on_id` (`ORDER BY depends_on_id`), plus `setupx_inh_*` cases (`inherited_context.enabled: true` and `BR_INHERITED_CONTEXT`).
- **DISC-025 (45 cases): answered in part (44/45 answered, 1 remaining) + all five `close_policy` gates answered.**
  - Answered: `.beads/policy.yaml` workflow (`strict`, `statuses`, `status_groups.ready` including `ready` custom-group empty text message, `allow_bypass`, permissive/unknown fields), `.beads/routes.jsonl` / `mayor/town.json` local & external routing, and all five `close_policy` gates on `br close` (`require_close_reason.min_length` in Unicode scalar values with default 20, `require_acceptance_criteria_satisfied`, `forbid_self_close_after_in_progress` via SQLite `events` ordered by `(created_at DESC, id DESC)`, `require_typed_references`, `forbid_close_with_deferred_dependents`, plus `--bypass-policy` JSONL export of `bypassed_policy`/`bypass_reason`/`policy_gates_fired`, covering the 5 of 462 real trackers with close gates enabled).
  - Remaining 1 golden case (kept refused under `DISC-025` in `slices/05-gate/differences.tsv`): `gated_list_policy_json` (where `policy.yaml` defines `workflow.gates` and `br gate list --json` emits those `policy_gates` transition definitions).
  - Remaining uncounted refusals on `br close` (`not counted`: count how many real trackers set `require_close_reason.regex` or workflow `gates`/`required_fields`/`transitions`/`capacity`).
- **DISC-020 (152 cases left after slice 28 answered 5 `sync_*_db_elsewhere*`): answered in part (137/152 answered, 15 remaining).**
  - Answered: 4-layer YAML 1.2 + env + SQLite `config` table loading, 65..128-bit integer rejection, YAML scalar formatting/escapes/block/next-line/sequences/tags, `default_priority`/`default_type`/`min_hash_length`/`max_hash_length`/`max_collision_prob`/`prefix`, `create` without `issues.jsonl`, `no-db`/`no-auto-import`/`no-auto-flush` (`add_setup_auto_flush_off`, `add_setup_env_no_auto_flush` now answered via slice 23's SQLite writer)/`history_enabled`/`lock-timeout`/`BR_HISTORY_MIN_INTERVAL_SECS`, actor resolution across layers, `metadata.json` (`database`, `jsonl_export`), `BEADS_DIR`/`BEADS_JSONL`/`BEADS_DB`/`BD_DATABASE`/`db:` sibling/`beads.jsonl` fallback, `_beads`, `.beads/redirect` chains, linked git worktrees vs submodules, symlinked `.beads`, live & dangling `-wal-cert` symlinks, dangling `issues.jsonl` on `list`/`show`, `sync` with `external:` deps.
  - Remaining 15 cases (kept refused under `DISC-020` in `differences-base.tsv`):
    - 10 flush-failure DB-only fallback write cases (where `br` commits to SQLite alone and warns when history/sync/jsonl locks fail mid-flush): `add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file`, `add_setup_lock_sync_folder`, `add_setup_lock_sync_read`, `add_setup_lock_sync_none`, `add_db_lock_file_link_later_write`, `add_db_lock_file_read_later_write`, `add_db_version_0_lock_sync_read_write`, `add_db_rich_aged_12_lock_sync_read_write`.
    - 5 oracle `--no-db` mismatch `ready` cases (`legacy/oracle.py` passes `--no-db` to `br` only, not to the port): `setup_ready_mode_folder_read`, `setup_ready_mode_folder_read_db`, `setup_ready_mode_folder_read_locks`, `setup_ready_mode_folder_read_no_file`, `setup_ready_link_lock`.

## Rebase onto `join-18`
Resolved all 18 points in `REBASE.md` keeping `22-setup` alongside slices `23-db-write`, `33-query-text`, and `34-rare-options`:
- `beads_rattle/specs/Sync.antt`: restored `Issue` and `setup_more-SyncInfo as SyncInfo` imports alongside slice 23's `Token`.
- `shell/src/epic.rt`, `shell/src/links.rt`, `shell/src/lib.rt` (`opened_from`): kept slice 23's `!it.no_flush` deferred SQLite write path (removing the old `--no-auto-flush` refusal) while using `write::open_sync_lock()` (redirect/`_beads`-aware + dangling symlink handling) instead of hardcoded `store::is_open(".beads/.sync.lock")`.
- `shell/src/lib.rt` (`standing`, `run`): allowed dead symlinks on `jpath` (slice 23 `DISC-027`) while still refusing live symlinks/unusable files on `jpath` and supporting custom DB names; removed the duplicate unreachable `Command::Standing` dispatch.
- `shell/src/lib.rt` (`flushing`), `shell/src/dbwrite.rt` (`run_flush_only`), `shell/src/importing.rt`: restored `flushing(mut it, start, _flushed)` computing `jpath`, passed `jpath` into `dbwrite::run_flush_only` (using `locked_at`, `file_there_at`, `file_locked_at`/`takes_file_at`, `back_up_at`, `replace_at`, `setup::is_link`/`is_jsonl_unusable`, `setup_more::sync_external_info` fallback, and only calling `db_save` when `populate_from_jsonl` succeeds), and pointed `dbwrite.rt`'s `policy.yaml` reads at `setup::beads_path("policy.yaml")`.
- `shell/src/write.rt`: restored `pub fn locked_at` delegating to `locked_for_at`.
- `shell/src/sqlwrite.rt` (`db_save`): resolved `"beads.db"` via `setup::database_name()` and `store::db_file(...)` so `_beads` and custom `metadata.json` `database` names persist properly.
- `slices/22-setup/answered.txt` & `DISCREPANCIES.md`: added `add_setup_auto_flush_off` and `add_setup_env_no_auto_flush` (now answered by slice 23's SQLite writer + `apply_config_flags`; 189 answered in `answered.txt`, 0 overlaps).

## Rebase onto `join-14`
Resolved all 26 points in `REBASE.md` keeping `22-setup` alongside slices `20-db-read` and `28-edge-misc`:
- `beads_rattle/specs/Close.antt` & `beads_rattle/src/close.rt`: re-added `S41.10` `gate_tokens`..`issues_close_bypass`, updated `issues_close_bypass` to use slice 28's `resolve_all (kept all) ids`.
- `beads_rattle/specs/Quickly.antt` & `beads_rattle/src/quickly.rt`: re-added `quick_create_sized` with slice 28's `-wisp-` ID refusal check.
- `beads_rattle/specs/Create.antt` & `beads_rattle/src/create.rt`: synced `create_page_sized` with slice 28's `needs(&issues, new)`, `is_dry_ext_refused`, and `created_dry(..., &issues, new, id)`.
- `shell/src/epic.rt`, `shell/src/links.rt`, `shell/src/quickly.rt`: kept slice 20's `dbread::WritePlan`/`disk`/`create_input`/`core_no_db` and slice 28's `ahead_text` while wiring `file_there_at`, `is_db_hidden`, `file_locked_at`, `back_up_at`, `replace_at`, `Opened.{jsonl,had_file}`, and `quick_create_sized`.
- `shell/src/setup.rt` & `shell/src/write.rt`: unified `has_retention()` (via `load_metadata()`) and slice 20's `retention_days()` (via `beads_path("metadata.json")`); pointed `has_configured_prefix()` at `beads_path("config.yaml")` and `found.has_dup_config` at `file_path`; skipped DB `config` rows in `write::prefix` and `creation_config` whenever `olds.is_some() || is_replaced || has_dup_config || is_empty_db` and removed the stale `has_db_prefix_only` refusal so slice 20's S39.3 DB-prefix cases pass.
- `shell/src/lib.rt`: unified `opened_from` (`file_there_at(jpath)` allowing missing JSONL when `locks.state.is_some() || is_creation`), `opened()` wrapper, `finished`/`refused` (`_at` + `had_file` + `takes_file_at` + `WritePlan`), `updating` (inherited context over `resolved_ids` + `touched`), `closing` (5 `close_policy` gates over `resolved_ids` + multi-ID bypass + slice 28 partial close with `_at` + single-ID `issues_close_bypass` with slice 20 `closing_for_core`/`close_suggest_next_out`), `creating` (`issue_create_sized` with `create_text`/`core_no_db`/`file_locked_at`/`takes_file_at`), and `run` `Ready`/`Show`/`List` combining slice 20 (`has_passing`/`waits`/`show_fallback`), slice 28 (`resolve_in_text`), and slice 22 (`policy.yaml`, `show --no-db`, `inherited_context`).
- `slices/22-setup/answered.txt`: removed the 5 `sync_*_db_elsewhere*` cases already published by slice 28 in `join-14` (187 cases remaining, 0 overlaps across all joined slices).

## Rebase onto `join-12`
Resolved all 66 points in `REBASE.md` keeping both `22-setup` and round-2 slices `18, 19, 21, 24, 25, 26, 27, 29, 30, 31`:
- `beads_rattle/src/saidlist.rt`: kept `pub fn` on `picked`, `has_active`, `ready_text_of`.
- `beads_rattle/src/saidshow.rt`: kept `26-edge-text`'s `can_wrap` body while exposing `pub(crate) fn can_wrap`.
- `shell/src/setup.rt`: unified `load_metadata`, `is_unloadable_db`, `is_history_blocked`, `is_set_up_otherwise_db` so CLI `--db` overrides (`30-db-path`) coexist with `22-setup` config/metadata/redirect/worktree/`_beads` discovery; removed auto-merge duplicates.
- `shell/src/dbpath.rt`: added `Target.jsonl_valid`, `refresh_jsonl`, `read_jsonl_for`; updated `enter(None)` and `read_target_issues` to honor `setup::jsonl_path`, `setup::apply_config_flags`, `setup::beads_dir()`, and dead-vs-live symlink rules while preserving `--db` behavior.
- `shell/src/store.rt`: parameterized `db_file` (`starts_with('/')` for absolute external `--db` paths, else `beads_path(name)` for relative/subdir/`_beads` names), allowed symlinked `-wal-cert-head`, kept `21-damaged` WAL/cert recovery, removed auto-merge duplicates.
- `shell/src/write.rt`: restored `authority_path` (supporting both absolute external `--db` lock folders and `<beads_dir>/`), unified `locked`/`locked_at`/`locked_for` into `locked_for_at` combining `21-damaged` (`Use::Add`/`Use::FlushMeta`/`has_bad_add_import_idx`/`has_bad_dep_idx`) with `22-setup` (`setup::database_name()`, `file_path`, `!is_no_file` FIFO guard).
- `shell/src/{lib,epic,gate,links,quickly,saidlist,saidshow,sifting,lint}.rt`: reconciled `dbpath::Target`, `enter_write`, `apply_config_flags`, `switch_to_route` + `refresh_jsonl`, `read_jsonl_for`, `is_history_blocked`, `quick_create_sized` with TOON (`it.json || it.toon`), `RULED`/`is_same` imports, and `read_target_issues` 8-arg call in `lint.rt`.

## Open
- None.

## New files
- `beads_rattle/specs/SetupMore.antt`
- `beads_rattle/src/setup_more.rt`
- `beads_rattle/proofs/SetupMore.antt`
- `slices/22-setup/{prefix,answered.txt,cases.py,SPEC.md,DISCREPANCIES.md,differences.tsv,vectors.py,random.py,NOTES.md}`

## Changed files and functions
- `alone/types.antt`: added `setup_more-NoDbTie`, `setup_more-InheritedBlock`, `setup_more-SyncInfo`.
- `beads_rattle/specs/Lib.antt`: added `pub mod SetupMore`.
- `beads_rattle/specs/Close.antt` & `beads_rattle/src/close.rt` & `beads_rattle/proofs/Closing.antt`: added `gate_tokens`, `gate_tokens_arr`, `bypass_parts`, `push_bypass_parts`, `closed_parts_bypass`, `push_closed_bypass`, `closed_lines_bypass`, `close_page_bypass`, `issues_close_bypass` and their proofs for `--bypass-policy` JSONL export.
- `beads_rattle/specs/Create.antt` & `beads_rattle/src/create.rt`: added `free_from_to`, `hashed_id_sized`, `id_for_sized`, `create_page_sized`, `issue_create_sized`.
- `beads_rattle/specs/Quickly.antt` & `beads_rattle/src/quickly.rt`: added `quick_create_sized`.
- `beads_rattle/specs/Sync.antt` & `beads_rattle/src/sync.rt`: updated `ids_of` to fall back to `setup_more::sync_external_info`.
- `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt`: added YAML 1.2 scalars/ints, hash-length sizing, policy status groups, routes, `show --no-db`, `inherited_context`, `sync_external_info`, and all five `close_policy` gate evaluators (`utf8_char_count`, `has_unchecked_ac`, `check_typed_refs`, `has_deferred_dependent`, `eval_close_gates_all`).
- `beads_rattle/src/{saidshow,listing,show}.rt`: changed existing helper visibility `fn` -> `pub(crate) fn` for reuse in `setup_more.rt`.
- `beads_rattle/proofs/Invariants.antt`: added `create-free_from_to`, `close-gate_tokens`, `close-closed_lines_bypass`, and `setup_more-*` loop invariants.
- `beads_rattle/proofs/Lib.antt`: added `pub mod SetupMore` and `pub mod VectorsSetupMore`, and exported all proved `SetupMore` and `close-push_closed_bypass` lemmas above `pub ruleset default_tactic`.
- `shell/src/setup.rt`: YAML 1.2 parser, 4-layer + DB `load_config`, `apply_config_flags`, `load_policy` (including all five `close_policy` gates, `min_length` default 20, `regex`, `required_kinds`, `workflow.gates`/`required_fields`/`transitions`/`capacity`), `is_inherited_enabled`, `load_metadata`, `beads_dir`/`beads_path`, `go_to_tracker`, `check_routes`/`switch_to_route`, `database_name`, `jsonl_path`/`is_jsonl_unusable`/`is_jsonl_dead_link`, `is_unloadable_db`/`is_history_blocked`/`is_set_up_otherwise_db`, `is_actor_set_otherwise`.
- `shell/src/dbpath.rt`: `Target.jsonl_valid`, `enter(None)` using `setup::jsonl_path`, `refresh_jsonl`, `read_jsonl_for`, `read_target_issues` applying `setup::apply_config_flags`.
- `shell/src/store.rt`: `db_file` via `beads_path` (with absolute-path passthrough for external `--db`), `is_cert_open`, symlinked `-wal-cert-head`, `last_in_progress_actor` over SQLite `events`.
- `shell/src/store/standing.rt`: `setup_more::sync_external_info` fallback in `is_settled`.
- `shell/src/write.rt`: `authority_path`, `open_sync_lock`, `BR_HISTORY_MIN_INTERVAL_SECS`, `back_up_at`/`replace_at`/`file_locked_at`/`locked_for_at`/`locked_at`, upgraded `layer_actor` & `prefix`.
- `shell/src/lib.rt`: `Opened.{jsonl,had_file}`, `is_db_hidden`, `creation_config`, `splice_inherited_json`, `opened_from`, `file_there_at`, `closing` five `close_policy` gates + `issues_close_bypass`, `standing`, `flushing`, `query_source`, `issues_with_target`, `run`.
- `shell/src/{saidshow,saidlist,sifting,quickly,links,epic,gate,labels,later,deleting,changing,lint}.rt`: wired rebased `dbpath`/`setup_more`/`write`/`is_db_hidden`/`apply_config_flags`/`quick_create_sized`/`has_workflow_gates`.

## Gates
- `cases`: `72 cases of the slice; 58 are answered by br` (`[lane 22-setup cases: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 32, "declarations": 1743, "not_admitted": 0, "left_to_the_build": [], "only_equations": 20, "stand_in_types": true, "seconds": 1.29, "project": null}` (`[lane 22-setup spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 22-setup wait: exit 0]`)
- `run`: `{"verdict": "PART", "passed": 72, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 72, "left_out": 19748, "stderr": false, ...}` (`72 of 72 cases match the original (stderr not compared). 19748 others weren't asked`, `[lane 22-setup run: exit 0]`)
- `run-all`: `{"verdict": "PASS", "passed": 19679, "refused_as_agreed": 141, "failed": 0, "unclear": 0, "pending": 0, "cases": 19820, "left_out": 0, "stderr": false, ...}` (`19679 of 19820 cases match the original (stderr not compared), and 141 are refused as agreed ...`, `[lane 22-setup wait: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 681, "7": 319}, "asked": {}, "differing": [], "refused": 32, ...}` (`[lane 22-setup wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 686, "7": 314}, "asked": {}, "differing": [], "refused": 25, ...}` (`[lane 22-setup wait: exit 0]`)
- `dbafter`: `{"cases": 46, "equal": 35, "differ": 11, "by_place": [["list --json", 11]]}` (`[lane 22-setup dbafter: exit 0]`; all 11 diffs are solely `source_repo_path` in `list --json` after normal auto-flushed `create`, which `br` stores only in `beads.db` and omits from `issues.jsonl`).
- `plant`: not planted (steps 6 and 9 off by owner's order).
