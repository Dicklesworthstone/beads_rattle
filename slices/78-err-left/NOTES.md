# Slice 78-err-left — Notes

Round 2 repair slice (`78-err-left`, base `join-37`, prefix `errleft_`, no new cases, no planted bugs).
Repairs the 21 error cases in `slices/78-err-left/err-cases.txt` left differing by slices 37, 42, 51, 56, and 59 (2 already matched in `join-37`; 19 fixed here; all 21 listed in `slices/78-err-left/errors.txt`), plus applies the joiner's 3-line `check_schema_alias_db_err` fix in `shell/src/doctordb.rt` so `dmgr_alias_show_later_json` also matches (`errors all`: `answered_differ: 0`).

---

## Accounting of All 21 Cases (`21 of 21` in `slices/78-err-left/errors.txt`)

### Already Equal to `br` in `join-37` (2 cases)
1. `envk_fastopen_qlist_off`
2. `left_q_wisp_existing_nodb`

### Fixed in `78-err-left` (19 cases across 9 root causes)

1. **`BR_DISABLE_READ_ONLY_FAST_OPEN=1` on `changelog` (1 case: `envk_fastopen_changelog_off`)**
   - `shell/src/lint.rt` (`More::Changelog`): when `write::is_shut_to_a_read_at(name, &target.jsonl_path)` triggers, call `crate::doctordb::report_read_failure(SHUT, ...)` (matching `dbpath.rt`) instead of `fail(SHUT, 7)`, reporting `CONFIG_ERROR: Failed to open workspace write lock at <folder>/.beads/.write.lock: Permission denied (os error 13)`.

2. **`BR_SESSION` + `workflow.capacity.scopes.session` hard limit on `update` (1 case: `envk_sess_pol_two_s1`)**
   - `shell/src/doctordb.rt`: added `policy_session_status_limit` and `diagnose_update_session_capacity_err`, matching `br-src/src/storage/sqlite.rs` (`enforce_workflow_capacity_in_tx` / `capacity_violation`) and `br-src/src/close_policy.rs` (`WorkflowCapacityViolation` Display + serde JSON context order).
   - `shell/src/lib.rt` (`updating`): inside the existing `pol.has_workflow_gates || pol.has_workflow_other` guard, checks `doctordb::diagnose_update_session_capacity_err(&it.ids, st, &opened.text)` and reports `WORKFLOW_CAPACITY_EXCEEDED` (status 4) when exceeded; leaves non-violating cases (`envk_sess_pol_one_s1`, `envk_sess_pol_two_def`, `envk_sess_pol_two_blank`) refused under DISC-025 as before.

3. **`br init` directory creation I/O errors (2 cases: `left_init_env_missing_parent`, `left_init_sym_dangle`)**
   - `shell/src/starting.rt` (`init`): matches `br-src/src/cli/commands/init.rs:219` (`fs::create_dir(&beads_dir)?`), reporting `IO_ERROR` (status 8) with `format!("{e}")` (`No such file or directory (os error 2)` for missing parent; `File exists (os error 17)` for dangling `.beads` symlink).

4. **`--agent-context @file.yaml` parse error details (3 cases: `left_yaml_ml_dquote_unclosed`, `left_yaml_ml_plain_cmt_mid`, `reverr_upd_agent_ctx_yaml_invalid`)**
   - `shell/src/changing.rt`: added `diagnose_agent_ctx_yaml_err` (matching `serde_yml` / libyaml diagnostics for unclosed quoted scalars, unclosed flow sequences/mappings, and orphaned mapping continuation lines after a comment) and formatted `agent-context: YAML parse failed for {path_str}: {detail}` matching `br-src/src/cli/commands/update.rs:2043`.

5. **`changelog --since-tag` / `--since-commit` without `git` on `PATH` (2 cases: `oenv_path_changelog_commit_nogit`, `oenv_path_changelog_tag_nogit`)**
   - Verified in `br-src/src/cli/commands/changelog.rs:88-90,453-469`: `git_repo_root_for_path` spawns `git rev-parse --show-toplevel` and returns `None` on spawn error, so `git_tag_date` / `git_commit_date` report `Cannot resolve git {tag|reference} '...' without a git repository for the targeted project`.
   - `shell/src/gitread.rt` (`resolve_changelog_tag_ex`, `resolve_changelog_commit_ex`): return `Err(ChangelogGitErr::NoRepo)` when `!has_git_on_path()` (after the leading-dash check).

6. **`--no-db` with missing / non-directory / read-only `TMPDIR` (7 cases: `oenv_tmp_nodb_blocked_missing`, `oenv_tmp_nodb_create_missing`, `oenv_tmp_nodb_list_file`, `oenv_tmp_nodb_list_missing`, `oenv_tmp_nodb_list_ro`, `oenv_tmp_nodb_ready_missing`, `oenv_tmp_nodb_search_missing`)**
   - Verified in `br-src/src/storage/sqlite.rs:3110-3139` (`open_memory`): `ENOENT`/`ENOTDIR` fail immediately as `DATABASE_ERROR` `Database error: I/O error: ...`; read-only `TMPDIR` retries `OPEN_ATTEMPTS = 8` (`count = 0..=7`) on `FrankenError::CannotOpen` and reports `Database error: unable to open database file: '<TMPDIR>/beads_mem_<pid>_7.db-fsqlite-ns-gate'`.
   - `shell/src/doctordb.rt`: added `diagnose_nodb_tmpdir_err` and `report_nodb_tmpdir_err`, and wired `diagnose_nodb_tmpdir_err` into `classify_write_failure` for `no_db`.
   - `shell/src/dbpath.rt` and `shell/src/lib.rt`: replaced `fail("error: temporary directory is not writable for --no-db\n", 7)` with `report_nodb_tmpdir_err`.

7. **`--db` symlinked `.beads` pointing to a non-`.beads`/`_beads` directory (1 case: `setupr_db_symlink_bad_target`)**
   - `shell/src/doctordb.rt` (`report_not_initialized_or_fail`): called existing `invalid_redirect_target(&cand)` for `db_arg` derived `.beads` directories and wrapped in `database override '...' is invalid` context.

8. **`--no-db` auto-flush backup failure when `.beads/.br_history` is not a directory (1 case: `setupr_flush_add_hist_nodb`)**
   - `shell/src/doctordb.rt`: added `diagnose_history_dir_err` matching `br-src/src/sync/history.rs:252-273` (`validate_history_dir_path`).
   - `shell/src/lib.rt` (`finished`): when `!write_ok && it.no_db && lock_ok`, reports `diagnose_history_dir_err()` before falling back to the generic write-error refusal.

9. **`gate list` with invalid `workflow.gates` `GateSpec` in `.beads/policy.yaml` (1 case: `setupr_gate_pol_bad_spec`)**
   - `shell/src/doctordb.rt`: added `check_policy_workflow_gates` inside `diagnose_policy_err`, matching `br-src/src/close_policy.rs:914-936` (`GateSpec::deserialize`) line/column formatting (`unknown gate spec key '...' (expected a bare gate name or \`min_reviewers: N\`) at line L column C`).
   - `shell/src/gate.rt`: replaced `fail(RULED, 7)` on `setup::is_ruled(false)` / `setup::load_policy()` errors with `crate::doctordb::report_ruled_failure(false, RULED, it.err_json)`.

### Additional Joiner-Suggested Fix (1 case in `errors all`)
- `shell/src/doctordb.rt` (`report_read_failure_ex`): added `crate::conflict::check_schema_alias_db_err(name)` in the `show_ids` fallback branch (matching `report_show_read_failure`), resolving `dmgr_alias_show_later_json` so `errors all` has `answered_differ: 0`.

---

## Gate Results
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 137, "declarations": 15524, "not_admitted": 0, ...}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `errors @slices/78-err-left/err-cases.txt`: `{"verdict": "PASS", "cases": 21, "same": 21, "differ": 0, "answered": 21, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (exit 0)
- `errors all`: `{"verdict": "PASS", "cases": 7033, "same": 7022, "differ": 11, "answered": 6995, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 56}` (exit 0)
- `run-all`: `{"verdict": "FAIL", "passed": 21930, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 21947, "left_out": 0, "stderr": false}` (exit 1 — see OPEN below)

---

## OPEN (Blocker for `run-all`)
- **6 unrelated `config path` failures in `run-all` caused by a stray empty `<home>/.config/beads/config.yaml` in the build host's shared oracle home directory**:
  - Failing cases (all 6): `setting_cfg_path_text`, `setting_cfg_path_no_tracker`, `setting_cfg_path_no_project_file`, `setting_cfg_path_toon`, `setting_cfg_path_tty`, `envfmt_cfg_path_toon`.
  - Every other case of the 21,947 passes (`21930 + 11 agreed = 21941`, 0 regressions from slice 78).
  - `./lane 78-err-left diff setting_cfg_path_text` shows:
    - golden: `User config: <home>/.config/beads/config.yaml (not found)`
    - port: `User config: <home>/.config/beads/config.yaml (exists)`
  - `./lane 78-err-left diff setting_cfg_list_user_empty` and `./lane 78-err-left diff setting_cfg_path_json` both pass (`the same output`), confirming the stray `<home>/.config/beads/config.yaml` on the build host is empty.
  - None of the 8 files modified by slice 78 (`lint.rt`, `starting.rt`, `gitread.rt`, `gate.rt`, `dbpath.rt`, `lib.rt`, `changing.rt`, `doctordb.rt`) writes any file or is even reached by `config path` (`setting.rt` was not touched).
  - Needs the stray `.config/beads/config.yaml` removed from the build host's shared oracle `home` directory so `run-all` can pass cleanly (`21936 + 11 agreed, 0 failed`).
