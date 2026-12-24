# Slice 72-review-labels: Notes

## Scope
- Tree: `trees/72-review-labels/` (copy of `join-33`)
- Review target: `label` (`list`, `list-all`, `add`, `remove`, `rename`), `reopen`, `defer`, `undefer`, and `delete`, plus post-write SQLite consistency (`dbafter revlab_`)
- Prefix: `revlab_` (in `slices/72-review-labels/prefix`)
- Cases: **311** `revlab_` cases in `slices/72-review-labels/cases.py` (**255** answered by `br`, **56** error/usage cases)
- Clauses: revised older clauses `S19.1`, `S29.2`, `S29.3`, `S29.9`, `S29.10`, `S29.11`, `S29.12` and new clauses `S92.1`–`S92.9` in `slices/72-review-labels/SPEC.md` (`S20` audited with 0 differences found)
- Discrepancies: **0** new `DISC-172` refusals needed (`differences.tsv` empty; `answered.txt` empty)
- No planted bugs (owner override; round-2 review rules)

## Summary of Differences Found and Fixed
- **Total distinct root-cause bugs found & fixed: 7** (**30** differing executions discovered: **26** failing cases in baseline `run` on unmodified `join-33` across the initial 303 cases, plus **4** differing cases discovered by adversarial `random 1000 7` and `random 1000 42` across 2,000 random runs — captured as **8** additional regression cases in `cases.py`, bringing the suite to **311** cases, **311/311** passing).
- **0** differences left unfixed.

### Root-Cause Bugs Fixed
1. **Missing configured / JSONL-inferred / default `issue_prefix` in `IdResolver` (`17` baseline `run` failures — revised `S19.1`, `S29.2`, `S29.3`, `S29.9`, `S29.10`, `S29.11`; `S92.1`)**:
   - Baseline failures: `revlab_ll_issue_part_pfx_{json,text,tty}`, `revlab_ll_part_default_br`, `revlab_ll_part_cfg_dash_pfx`, `revlab_ll_part_env_pfx`, `revlab_la_part_pfx_json`, `revlab_la_part_default_br`, `revlab_lr_part_pfx_json`, `revlab_reopen_part_pfx_json`, `revlab_def_part_pfx_json`, `revlab_undef_part_pfx_json`, `revlab_del_part_pfx_json`, `revlab_del_part_pfx_force_hard`, `revlab_del_part_force_hard_{text,tty}`, `revlab_del_part_default_br`.
   - Older clauses (`S19.1`, `S29.2`, `S29.3`, `S29.9`, `S29.10`, `S29.11`) still treated partial IDs as refused (`DISC-012`), and the core `resolve_or`/`resolve_all` always passed `None` for the prefix, breaking `IdResolver` step 2 (`<prefix>-<norm>` exact lookup before substring matching).
   - Fixed by adding proved `resolve_or_with_prefix` and `resolve_all_with_prefix` in `beads_rattle/specs/Relations.antt`, `beads_rattle/src/relations.rt`, and `beads_rattle/proofs/Invariants.antt`, adding proved `*_with_prefix` entrypoints in `Labels`, `Reopen`, `Later`, and `Deleting` (leaving existing signatures intact for backward compatibility with existing `Vectors*.antt`), adding `write::normalize_prefix`, `write::first_prefix_from_jsonl`, and `write::id_prefix_for` in `shell/src/write.rt` matching `br`'s `load_config` + `id_config_from_layer` precedence (env `BD_ISSUE_PREFIX`/`BD_PREFIX`, `.beads/config.yaml` `issue_prefix`/`issue-prefix`/`prefix`, home config, DB `config` table, first non-tombstone JSONL issue prefix, default `"br"`), and propagating `pfx` through `shell/src/{labels,later,deleting,lib,changing}.rt` and `tool/src/main.rt`.
2. **Unresolved raw issue ID in `label list` rich TTY output (`3` baseline `run` failures + 1 overlap — revised `S29.2`; `S92.2`)**:
   - Baseline failures: `revlab_ll_issue_upper_tty`, `revlab_ll_issue_padded_tty`, `revlab_ll_issue_part_substr_tty` (plus `revlab_ll_issue_part_pfx_tty`).
   - `shell/src/labels.rt` passed the raw CLI string `&issue` to `beads_rattle::panels::label_list_rich`.
   - Fixed in `shell/src/labels.rt` by resolving the canonical ID via `beads_rattle::relations::resolve_id_with_prefix(&pfx_opt, &kept_issues, raw)` before rendering the TTY header.
3. **Unresolved raw IDs passed to `dbwrite::delete_hard_json` (`3` baseline `run` failures + 2 overlaps — revised `S29.12`; `S92.3`)**:
   - Baseline failures: `revlab_del_part_substr_force_hard`, `revlab_del_part_substr_force_hard_tty`, `revlab_del_padded_force_hard` (plus `revlab_del_part_pfx_force_hard`, `revlab_del_part_force_hard_tty`).
   - `shell/src/deleting.rt` built `raw_lower` by lowercasing raw CLI tokens without trimming or resolving partial/prefixed IDs and passed it to `beads_rattle::dbwrite::delete_hard_json`, emptying `orphaned_issues` on `delete --force --hard`.
   - Fixed at both JSON/TOON and rich TTY call sites in `shell/src/deleting.rt` by passing `&done.deleted` (already resolved, sorted, and deduplicated).
4. **Missing `external:` dependency links in `Deleting.is_valid_bond` (`3` baseline `run` failures — revised `S29.12`; `S92.4`)**:
   - Baseline failures: `revlab_del_ext_soft_json`, `revlab_del_ext_hard_json`, `revlab_del_ext_and_local_hard`.
   - `S29.12` and `Deleting.is_valid_bond` checked only `is_there b.target issues`, missing `is_external_exact b.target` and under-counting `dependencies_removed` and `events_removed` when deleted issues held `external:` links.
   - Fixed in `beads_rattle/specs/Deleting.antt` and `beads_rattle/src/deleting.rt` to `is_there b.target issues || is_external_exact b.target`.
5. **TTY `delete --dry-run` with blocked dependents (`seed-7-case-878`; `2` regression cases — `S92.7`)**:
   - Regression cases: `revlab_del_dry_blocked_tty`, `revlab_del_hard_dry_blocked_tty`.
   - `shell/src/deleting.rt` forwarded `is_dry = true` straight to `panels::delete_rich` even when non-empty `blocked_dependents` forced blocked-preview mode over `--dry-run`, rendering `Dry Run Preview` instead of `Blocked by Dependents`.
   - Fixed in `shell/src/deleting.rt` by computing `show_dry = is_dry && !contains(b"\"blocked_dependents\":[\"", &done.out)`.
6. **`delete --hard` without `--no-db` beside wisps in `.beads/issues.jsonl` (`seed-7-case-596`, `seed-42-case-750`; `4` regression cases — revised `S29.12`; `S92.8`)**:
   - Regression cases: `revlab_del_hard_wisp_db_json`, `revlab_del_hard_wisp_db_lt`, `revlab_del_hard_wisp_db_toon`, `revlab_del_purge_wisp_db_json`.
   - `br`'s `purge_issue` forces a full export (`force_flush = true`) whose stale-database guard refuses to overwrite `.beads/issues.jsonl` when wisps exist in the file (`AUTO_FLUSH_FAILED`): `br` still acquires the JSONL lock, writes the `.br_history` backup, purges SQLite, clears `last-touched`, leaves `.beads/issues.jsonl` unchanged, and exits `0`. The port previously overwrote `.beads/issues.jsonl` and dropped the wisps.
   - Fixed in `shell/src/deleting.rt` by checking `has_wisp` on `opened.disk` for non-`--no-db` hard deletes / purges, taking the JSONL lock, writing the `.br_history` backup, warning on stderr, and routing through `finished` with `it.no_flush = true` so SQLite is purged (verified by `dbafter revlab_`) while `.beads/issues.jsonl` stays untouched and `last-touched` is cleared.
7. **Soft `delete` `closed_at` normalization (`seed-42-case-771`; `2` regression cases — revised `S29.12`; `S92.9`)**:
   - Regression cases: `revlab_del_soft_open_closed_at`, `revlab_del_soft_closed_no_closed_at`.
   - `S29.12` and `Deleting.tomb_dated` blindly copied `date_field "closed_at" parts`, preserving stray `closed_at` on soft-deleted non-terminal issues and failing to repair missing `closed_at` on soft-deleted terminal issues (`br` runs `normalize_issue` on import before `delete_issue`).
   - Fixed in `beads_rattle/specs/Deleting.antt`, `beads_rattle/src/deleting.rt`, and `beads_rattle/proofs/Deleting.antt` by replacing `date_field (bytes "closed_at") parts` with `closed_field (status_in parts) parts`.

### Additional `br` 0.7.6 Non-Determinism Observed (Not a Port Bug)
- During `random 1000 7` (cases `445` and `708`), observed a sibling of `DISC-052` in `br-src/src/cli/commands/delete.rs:285`: because `br` iterates `final_delete_set: HashSet<String>` in hash-seeded random order, soft-deleting an already-tombstone issue `T` in `final_delete_set` that has 0 outgoing valid links, 0 incoming links from outside `final_delete_set`, and >=1 incoming link from inside `final_delete_set` updates `T.updated_at` non-deterministically (50/50 depending on whether `T` or its dependent is visited first). Guarded in `slices/72-review-labels/random.py` via `_has_nondet_tombstone` (same pattern as `_has_internal_edge` for `DISC-052`).

## Older Clauses Updated or Verified
- **Updated in `slices/72-review-labels/SPEC.md`**: `S19.1`, `S29.2`, `S29.3`, `S29.9`, `S29.10`, `S29.11`, `S29.12`.
- **Verified with 0 differences**: `S20` (`label list-all`), `S29.1`, `S29.4`, `S29.5`, `S29.8`, `S19.2`–`S19.5`.

## Changed Files
- `beads_rattle/specs/Relations.antt`: added `resolve_or_with_prefix`, `resolve_all_with_prefix`.
- `beads_rattle/src/relations.rt`: added proved `resolve_or_with_prefix`, `resolve_all_with_prefix`.
- `beads_rattle/proofs/Invariants.antt`: added `relations-resolve_all_with_prefix`.
- `beads_rattle/specs/Labels.antt`, `beads_rattle/src/labels.rt`: added `list_page_with_prefix`, `label_list_with_prefix`, `label_change_with_prefix`.
- `beads_rattle/specs/Reopen.antt`, `beads_rattle/src/reopen.rt`: added `issues_reopen_with_prefix`.
- `beads_rattle/specs/Later.antt`, `beads_rattle/src/later.rt`: added `defer_issues_with_prefix`, `undefer_issues_with_prefix`.
- `beads_rattle/specs/Deleting.antt`, `beads_rattle/src/deleting.rt`, `beads_rattle/proofs/Deleting.antt`: updated `is_valid_bond` (`|| is_external_exact b.target`), updated `tomb_dated` (`closed_field (status_in parts) parts`), added `delete_issues_with_prefix`.
- `beads_rattle/proofs/Lib.antt`: registered `VectorsRevLabels`.
- `shell/src/write.rt`: added `normalize_prefix`, `first_prefix_from_jsonl`, `id_prefix_for`.
- `shell/src/changing.rt`: added `resolve_ids_err_with_prefix`, `diagnose_label_list_id_err`, and threaded `pfx` through `diagnose_{reopen,defer,undefer,delete,label_change}_error`.
- `shell/src/labels.rt`, `shell/src/later.rt`, `shell/src/deleting.rt`, `shell/src/lib.rt`, `tool/src/main.rt`: wired prefix-aware entrypoints, canonical TTY ID in `label_list_rich`, `&done.deleted` in `delete_hard_json`, `show_dry` blocked-preview precedence on TTY, and `AUTO_FLUSH_FAILED` wisp guard on `delete --hard`.
- `slices/72-review-labels/{cases.py,SPEC.md,vectors.py,random.py,try.py,NOTES.md,DISCREPANCIES.md,differences.tsv,answered.txt,prefix}`.

## Gate Results
- `cases`: `311 cases of the slice; 255 are answered by br` (`22071 in all`, exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 30, "declarations": 1748, "not_admitted": 0, "left_to_the_build": [], "only_equations": 235, "stand_in_types": true, "seconds": 2.72, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `{"verdict": "PART", "passed": 311, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 311, "left_out": 21760, "stderr": false}` (exit 0)
- `dbafter revlab_`: `{"cases": 257, "equal": 219, "differ": 38, "by_place": [["status 7 and 4", 34], ["status 7 and 3", 3], ["status 7 and 8", 1]]}` (exit 0; all 219 answered write cases match SQLite state & post-write `br` reads with 0 DB/answer diffs; the 38 `status 7 and 4/3/8` entries are expected error cases where `brerror::report` emits `br`'s real exit code 4/3/8 while `oracle.py` normalizes `br` errors to 7)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 803, "7": 197}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 217, "0": 783}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (exit 0)
- `run-all`: `{"verdict": "FAIL", "passed": 22041, "refused_as_agreed": 24, "failed": 6, "unclear": 0, "pending": 0, "cases": 22071, "left_out": 0, "stderr": false}` (exit 1; see OPEN — all 6 failures are unrelated `setting_cfg_path_*` / `envfmt_cfg_path_toon` cases caused by pre-existing `$ORACLE_WS/home/.config/beads/config.yaml` on the build host; 0 failures across all 22,065 other cases)

## OPEN
- **`run-all` build-host shared `$ORACLE_WS/home` pollution (6 unrelated `config path` cases)**: On both `run-all` runs, `setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, and `envfmt_cfg_path_toon` printed `/beads/config.yaml (exists)` instead of `/beads/config.yaml (not found)` because `$ORACLE_WS/home/.config/beads/config.yaml` already exists in the build-host shared oracle home directory. Slice 72 did not modify `shell/src/setting.rt` or `shell/src/setup.rt`, and all other 22,065 cases (`22,041` passed + `24` refused as agreed) passed with 0 failures and 0 unclear.
