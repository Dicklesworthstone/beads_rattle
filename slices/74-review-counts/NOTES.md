# Notes on slice 74, `review-counts` (`revcnt_`, round 2)

- Round 2 review of `count`, `stats`/`status`, `stale`, `orphans`, `changelog`, `lint`, `history` (`list`, `diff`, `restore`, `prune`), and `audit` (`record`, `coordination`, `label`, `log`, `summary`) against `br` 0.7.6.
- Not planted (round 2 rules); `run-all` is ON.
- Prefix: `revcnt_` (262 cases captured, 3x deterministic each, 0 unstable, 0 discrepancies).
- Clauses: updated older clauses `S27.2`, `S27.4`, `S28.6`, `S28.7`, `S30.9`, `S30.10`, `S44.2`, `S44.3`, `S52.8` and added verification clauses `S94.1`–`S94.8` in `slices/74-review-counts/SPEC.md`.
- Discrepancies: 0 new (`slices/74-review-counts/DISCREPANCIES.md`; `differences.tsv` and `answered.txt` empty).

## Summary of Differences Found (10 total, all 10 fixed)

1. **`stats` SQLite-only negative lead time (updated clause `S27.2`, slice 07)**
   - **What was wrong/missing**: `S27.2` assumed `closed_at >= created_at` for all issues and clamped `elapsed_secs` to 0. While JSONL import rejects `closed_at < created_at`, SQLite rows read without JSONL import (`--no-auto-import`) may have `closed_at < created_at`. `br` averages signed whole hours (`closed_at.signed_duration_since(created_at).num_hours()`, truncating toward zero), emits `-<ryu>` in JSON, and formats negative averages as `N.N hours` (never `days`, even at `-36.0 hours`) in text/TTY.
   - **Fix**: Added `issues::read_db` / `issues::issues_in_db` (omitting `is_closed_late` for DB-sourced reads only; raw JSONL still rejects `closed_at < created_at`), added `lead_neg: u64` to `figures::Summary`, added `figures::stats_db` / `lead_json_signed` / `lead_text_signed` / `lead_hours_only_text` with proofs in `beads_rattle/proofs/Figures.antt`, and propagated `from_db: bool` through `shell/src/store.rt`, `shell/src/store/merge.rt`, `shell/src/dbpath.rt`, `shell/src/lib.rt`, and `shell/src/figures.rt`.

2. **`stats` `policy.yaml` `workflow.capacity` occupancy output (updated clauses `S27.4`, `S52.8`, slices 07 / 25 / 32)**
   - **What was wrong/missing**: `S27.4` and `S52.8` did not include `workflow.capacity` occupancy. When `.beads/policy.yaml` configures `workflow.capacity` (`statuses` and/or `groups`, under `all`, `weighted`, `leaf_work`, or `roots` counting modes, subtracting active non-expired authorized `capacity_exemptions`), `br stats`/`status` appends `"capacity":[...]` in JSON and TOON, prints the `\nCapacity:` table before the footer in plain text, and appends the `🚦 Capacity` section in rich TTY panels.
   - **Fix**: Added `gitread::CapStat` and `gitread::stats_full` (keeping `stats_git` intact for existing vectors) in `GitRead.antt` / `gitread.rt`, added `stats_capacity_segs` / `push_stats_capacity` to `Panels.antt` / `panels.rt`, and implemented capacity evaluation in `shell/src/figures.rt`.

3. **`policy.yaml` `workflow.capacity` validation on storage open (updated clause `S27.4`, caught by `random 1000 7` and `random 1000 42`)**
   - **What was wrong/missing**: `setup::load_policy()` only checked that `workflow.capacity` was a YAML map, missing `br`'s `Workflow::validate_capacity` + `#[serde(deny_unknown_fields)]` checks before opening storage (so invalid configs like `soft: 2, hard: 1`, zero thresholds, missing status thresholds, undeclared workflow statuses, duplicate names, unknown keys, or `counting.weights` under non-`weighted` modes exited 0 instead of 7).
   - **Fix**: Implemented `parse_validate_capacity` and `validate_workflow_capacity` in `shell/src/figures.rt` (matching `br-src/src/close_policy.rs`) and wired them into both `shell/src/setup.rt::load_policy` and `shell/src/figures.rt::load_cap_policy`. Added 5 regression cases (`revcnt_stats_cap_soft_gt_hard_err`, `revcnt_stats_cap_zero_hard_err`, `revcnt_stats_cap_undeclared_err`, `revcnt_stats_cap_weights_bad_mode_err`, `revcnt_cnt_cap_soft_gt_hard_err`).

4. **`changelog` Unicode custom `issue_type` capitalization (updated clause `S28.7`, slice 08)**
   - **What was wrong/missing**: `S28.7` / `Lint.antt::capitalize` uppercased only ASCII `a..=z`, emitting `"éclair"` instead of `"Éclair"` (and leaving `"ßwork"` uncapitalized instead of `"SSwork"`).
   - **Fix**: Exported `edgetext::utf8_len` and updated `Lint.antt::capitalize` / `lint.rt::capitalize` to uppercase the first UTF-8 character via `edgetext::uni_upper`.

5. **`changelog` stale-DB auto-import lock files (updated clause `S28.6`, slice 08)**
   - **What was wrong/missing**: When an existing standard SQLite database is stale relative to `issues.jsonl` and auto-import runs, `br changelog` acquires and leaves `.write.lock` and `.br-db-write-<path-hash>.lock` (not `.br-jsonl-write-*`), whereas the port skipped acquiring those locks on stale DBs.
   - **Fix**: Updated `shell/src/lint.rt::changelog` to acquire `.write.lock` and `.br-db-write-<path-hash>.lock` when an existing standard DB is stale (`is_importing`). Verified with `dbafter revcnt_` (46/46 equal).

6. **`changelog --since-tag` and `--since-commit` rich TTY panel rendering (updated clause `S44.3`, slice 25)**
   - **What was wrong/missing**: `S44.3` routed `--since-tag` and `--since-commit` straight to plain text on color terminals instead of rendering the `Changelog` panel via `changelog_rich`.
   - **Fix**: Updated `shell/src/lint.rt::changelog` to use `panels::changelog_rich` on color terminals for `--since-tag` and `--since-commit`.

7. **`orphans` zero-candidate short-circuit and `--db` config prefix (updated clause `S44.2`, slice 25)**
   - **What was wrong/missing**: `shell/src/lint.rt::orphans` invoked `gitread::collect_orphan_commits` before checking whether any active (`open` or `in_progress`, non-template) candidate issue exists, causing status-7 failures beside broken `.git` dirs or unsupported packfiles when 0 candidates exist; it also read CWD `.beads/config.yaml` instead of `target.jsonl_dir/config.yaml`.
   - **Fix**: Exported `lint::has_active`, short-circuited before git inspection when `!has_active(...)`, and read `issue_prefix` from `target.jsonl_dir/config.yaml` in `shell/src/lint.rt::orphans`.

8. **`audit log ID` partial/prefix/whitespace ID resolution (updated clause `S30.9`, slice 10)**
   - **What was wrong/missing**: `S30.9` / `Auditing.antt::audit_log` matched only exact lowercased IDs rather than full `resolve_id` semantics (configured `issue_prefix` priority from `target.jsonl_dir/config.yaml`, Unicode whitespace trimming, unique partial hash matching, ambiguity rejection, and `--no-db` parity).
   - **Fix**: Added `auditing::audit_log_with(default_prefix, ...)` using `edgetext::resolve_id` (keeping `audit_log` delegating with `b"br"` for existing vectors) and wired `default_prefix_at(&target.jsonl_dir)` in `shell/src/auditing.rt` and `tool/src/main.rt`.

9. **`audit log` `@tty` blank event timestamps and raw panel title (updated clause `S52.8`, slice 32)**
   - **What was wrong/missing**: `Panels.antt` / `panels.rt::audit_log_events_segs` looked up JSON key `"created_at"` instead of `"timestamp"`, printing blank timestamps on TTY, and `audit_log_rich` put the raw CLI argument into `Audit Log: <id>` instead of the resolved `"issue_id"`.
   - **Fix**: Changed key lookup to `"timestamp"` and resolved panel title from `"issue_id"` (falling back to the CLI argument if absent) in `Panels.antt` / `panels.rt`.

10. **`audit summary --days` chrono `MIN_UTC` underflow bound (updated clause `S30.10`, slice 10)**
    - **What was wrong/missing**: `Auditing.antt::audit_summary` computed the cutoff in unbounded `ℕ`/`u128`, exiting 0 on huge `--days` values where `br`'s `now - Duration::days(days)` underflows `chrono::DateTime::<Utc>::MIN_UTC` and exits 7 (exact boundary at `NOW=1790000000`: `96486009` succeeds, `96486010` exits 7).
    - **Fix**: Added `is_valid_summary_days(now, days)` (`days * 86400 <= now.at + 8259816412800`) to `Auditing.antt` and `auditing.rt`.

## Verified Non-Differences (checked against `br` 0.7.6 via `ask` probes)
- `history` TTY panels use fixed width 80 in `br` (`Console::default()`), not `COLUMNS`.
- `audit record --stdin` `exit_code` already accepts `-2147483648..=2147483647` and rejects `-0`, `2147483648`, and `-2147483649`.
- `stats` on `@tty` already honors `display.color: false` in `.beads/config.yaml`.
- `DISC-056`: `audit record` without `--stdin`, `audit coordination` with non-empty claims, `audit label` on an existing entry, and tied actor totals in `audit summary` remain nondeterministic in `br` and are avoided in deterministic cases and `random.py`.

## Shared Files and Functions Touched
- `alone/types.antt`: added `lead_neg : ℕ` to `figures-Summary`; added `gitread-CapStat`.
- `beads_rattle/specs/Issues.antt`, `beads_rattle/src/issues.rt`: added `is_issue_db`, `add_db`, `add_line_db`, `read_raw_db`, `read_db`, `issues_in_db`.
- `beads_rattle/specs/Figures.antt`, `beads_rattle/src/figures.rt`: added `Summary.lead_neg`, `lead_hours_neg`, `lead_hours_only_text`, `lead_text_signed`, `lead_json_signed`, `stats_db`.
- `beads_rattle/proofs/Figures.antt`, `beads_rattle/proofs/Lib.antt`: added proofs `figures-push_lead_hours_only-returns`, `figures-push_lead_text_signed-returns`, `figures-push_lead_json_signed-returns`, `figures-stats_db-returns`; registered `VectorsReviewCounts`.
- `beads_rattle/specs/GitRead.antt`, `beads_rattle/src/gitread.rt`: added `CapStat`, `cap_state`, `cap_remaining`, `cap_json_*`, `cap_text_*`, `splice_capacity`, `stats_full`.
- `beads_rattle/src/edgetext.rt`: made `utf8_len` `pub`.
- `beads_rattle/specs/Lint.antt`, `beads_rattle/src/lint.rt`: Unicode `capitalize` via `utf8_len` + `uni_upper`; made `has_active` `pub`; switched `extend_from_slice` to `push_bytes` in `capitalize` and `push_changelog_groups_text`.
- `beads_rattle/specs/Auditing.antt`, `beads_rattle/src/auditing.rt`: added `audit_log_with` (`resolve_id`), `is_valid_summary_days`.
- `beads_rattle/specs/Panels.antt`, `beads_rattle/src/panels.rt`: fixed `audit_log_events_segs` (`"timestamp"`), resolved title in `audit_log_rich`, added `stats_capacity_segs` / `push_stats_capacity`.
- `beads_rattle/proofs/Invariants.antt`: added loop invariants for `issues-read_raw_db`, `gitread-push_cap_json_list`, `gitread-push_cap_text_list`, `panels-push_stats_capacity`.
- `shell/src/store.rt`, `shell/src/store/merge.rt`: added `told_db` fallback for DB-row validation.
- `shell/src/dbpath.rt`, `shell/src/lib.rt`: added `read_target_issues_src` and `issues_with_target_src` returning `from_db: bool`.
- `shell/src/figures.rt`: implemented `parse_validate_capacity`, `validate_workflow_capacity`, `load_cap_policy`, `compute_capacity_stats`, and wired `stats_full`.
- `shell/src/setup.rt`: wired `crate::figures::validate_workflow_capacity(&pol.statuses, wf)?;` in `load_policy`.
- `shell/src/lint.rt`: updated `orphans` (zero-candidate short-circuit + `target.jsonl_dir` prefix) and `changelog` (stale-DB import locks + rich TTY for `--since-tag`/`--since-commit`).
- `shell/src/auditing.rt`: passed `default_prefix_at(&target.jsonl_dir)` to `audit_log_with`.
- `tool/src/main.rt`: wired `beads_rattle::gitread::stats_full` and `beads_rattle::auditing::audit_log_with`.

## Gate Results (all run after final code edit; host paths omitted)
- `cases` (exit 0): `262 cases of the slice; 234 are answered by br` (`5 captured, each 3 times with equal results; 22022 in all`)
- `clauses` (0 warnings for `revcnt_*`; all 262 `revcnt_*` cases named in `SPEC.md`): `22022 cases, 21562 named by a clause`
- `spec` (exit 0): `{"verdict": "ADMITTED", "status": 0, "modules": 35, "declarations": 2707, "not_admitted": 0, "left_to_the_build": [], "only_equations": 92, "stand_in_types": true, "seconds": 2.6, "project": null}`
- `build` (exit 0): `BUILT AND PROVED: bazel build //... exit 0`
- `run` (exit 0): `262 of 262 cases match the original (stderr not compared). 21760 others weren't asked` (`{"verdict": "PART", "passed": 262, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 262, "left_out": 21760, "stderr": false}`)
- `dbafter revcnt_` (exit 0): `{"cases": 46, "equal": 46, "differ": 0, "by_place": []}`
- `random 1000 7` (exit 0): `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 824, "7": 163, "1": 13}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `random 1000 42` (exit 0): `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 819, "7": 165, "1": 16}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `run-all` (exit 1 — see OPEN below): `21992 of 22022 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` (`{"verdict": "FAIL", "passed": 21992, "refused_as_agreed": 24, "failed": 6, "unclear": 0, "pending": 0, "cases": 22022, "left_out": 0, "stderr": false}`)
- `errors all` (exit 1 — see OPEN below): `{"verdict": "FAIL", "cases": 7020, "same": 6139, "differ": 881, "answered": 5889, "answered_differ": 15, "answered_not_captured": 0, "not_captured": 84}` (`errors revcnt_`: `answered_differ: 0`)
- `ready` (exit 0): `gates not run: 0, stale: 0`

## OPEN
- **`run-all` build-host shared `home/.config/beads/config.yaml` pollution (6 `config path` cases, not slice 74)**: All 6 failures in `run-all` (`setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`) fail only at byte 47 because `<home>/.config/beads/config.yaml` currently exists in the build host's shared `ORACLE_WS/home` folder (`wanted '(not found)'`, `got '(exists)'`). Verified via `lane 74-review-counts ask` (`p_cfg_path_check`) that `br` 0.7.6 itself ALSO prints `User config: <home>/.config/beads/config.yaml (exists)` on the build host right now. Slice 74 never touched `config path` or `shell/src/setting.rt`; all other 22,016 cases in `run-all` (21,992 passed + 24 agreed refusals) match with 0 failures.
- **`errors all` pre-existing join-31/join-33 ordering conflicts between slices 44, 54, and 55 (15 `answered_differ` cases, 0 from slice 74)**:
  - **9 cases (`slices/55-err-schema/errors.txt`)**: `add_db_aged_unindexed_name_twice`, `add_db_aged_unindexed_name_twice_later_write`, `add_db_aged_unindexed_row_twice`, `add_db_aged_unindexed_row_twice_later_write`, `add_db_schema_root_in_schema`, `close_db_aged_unindexed_row_twice`, `create_db_aged_unindexed_row_twice`, `sync_flush_db_aged_unindexed_row_twice`, `update_db_aged_unindexed_row_twice` — `shell/src/doctordb.rt:4919` calls slice 44's `conflict::try_write_conflict` (status 6 `SYNC_CONFLICT`) before line 4922 calls slice 55's `classify_write_failure` (`classify_private_recovery_failure` / `diagnose_table_payload_width`, status 2 `DATABASE_ERROR`).
  - **2 cases (`slices/54-err-btree/errors.txt`)**: `db_list_page_schema_cell`, `db_list_page_schema_cell_later` — `shell/src/doctordb.rt:4762` calls slice 55's `store::diagnose_sqlite_master` (`sqlite_master row 73 has 0 columns instead of 5`) before line 4782 calls slice 54's `store::diagnose_btree_schema_open` (`cell pointer outside the cell content area: pointers span [5, 5], valid range is [10, 4096)`).
  - **1 case (`slices/54-err-btree/errors.txt`)**: `db_show_wide_leaves` — `shell/src/lib.rt:5231` calls slice 44's `conflict::try_show_seek_divergence` (status 6 `SYNC_CONFLICT`) before line 5234 calls slice 54's `doctordb::report_show_read_failure` (status 3 `AMBIGUOUS_ID`).
  - **3 cases (`slices/44-err-conflict/errors.txt`)**: `db_show_lived_created`, `db_show_lived_created_fraction_alone`, `db_show_lived_created_later` — `shell/src/lib.rt:5184-5195` routes `Command::Show` `Err(why)` to slice 54's `doctordb::report_show_read_failure` (which delegates with `file = None`) instead of `report_read_failure_ex(..., file.as_deref(), ...)`, so slice 44's `diagnose_id_collision` receives `None` and falls back to status 7.
  - None of these files/sites (`doctordb.rt`, `conflict.rt`, `damaged_rest.rt`, `lib.rt:5184-5234`) were touched by slice 74.
