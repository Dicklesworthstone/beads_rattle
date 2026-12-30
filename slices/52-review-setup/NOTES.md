# Notes on slice 52, `52-review-setup` (round 2, review of slices 22 & 35)

Status: **READY** (rebased onto `join-32`) — clause-by-clause and branch-by-branch review of slice 22 (`22-setup`: `S13.1`, `S13.5`, `S15.2`, `S17.2`, `S21.1`, `S41.1`–`S41.10`) and slice 35 (`35-rare-writes`: `S55.1`–`S55.6`) against `br 0.7.6` source (`br-src/`) and the joined port (`join-21`, rebased onto `join-32`).

- **220 new deterministic golden cases** (`review_*`) added in `slices/52-review-setup/cases.py` (153 answered by `br`, 67 error cases), all 220 + 1 pre-existing `review_*` case (`221/221`) passing with 0 failures and 0 new refusals.
- **22 root-cause differences found and fixed in place** (6 in `beads_rattle` core, 16 in `shell`), including all 9 read-after-write differences uncovered by `dbafter review_`.
- **3 previously refused `DISC-020` cases newly answered** (`add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file` in `slices/52-review-setup/answered.txt`).
- **Not planted** (round-2 rules).

---

## 1. Branch-by-Branch Audit & Coverage Map

### A. Slice 22 (`22-setup`)

1. **YAML 1.2 scalars, integers, floats, escapes, blocks, tags (`S41.1` / `S73.1`; `br-src/src/config/mod.rs`)**
   - Signed 64-bit minimum (`-2^63`) accepted vs 65..128-bit negative integers (`-2^63-1`, `-2^128`) rejected vs `-2^128-1` accepted as float/string: `review_yaml_neg_int64_min_ok`, `review_yaml_neg_int65_fail`, `review_yaml_neg_int128_min_fail`, `review_yaml_neg_int129_ok`.
   - 64-bit hex max accepted vs 65-bit `0x`/`0o`/`0b` rejected: `review_yaml_hex_int64_max_ok`, `review_yaml_hex_int65_fail`, `review_yaml_oct_int65_fail`, `review_yaml_bin_int65_fail`.
   - Leading-zero decimal string (`010`), YAML 1.1 `yes` string, `!!str` tag, duplicate keys: `review_yaml_leading_zero_str`, `review_yaml_bool_yaml11_yes`, `review_yaml_tag_str`, `review_yaml_dup_key_fail`.
   - Scientific notation (`1e2`, `1e-2` in string & `max_collision_prob`) and trailing-zero floats (`1.00` -> `1.0`): `review_yaml_sci_pos`, `review_yaml_sci_neg_actor`, `review_yaml_sci_neg_prob`, `review_yaml_float_trailing_zero`.
   - Double-quoted `\UXXXXXXXX` 8-hex escape, block literal strip `|-`, block folded strip `>-`: `review_yaml_double_esc_big_u`, `review_yaml_block_literal_strip`, `review_yaml_block_folded`.
   - *Unshowable branch*: `serde_yaml` YAML anchor/merge-key alias expansion (`br-src/src/config/mod.rs:1497-1535`, `flatten_yaml_value` relies on `serde_yaml` deserializer) and Windows `USERPROFILE`/`APPDATA` home-dir branches (`br-src/src/config/mod.rs:1572-1600`, Linux-only target).

2. **Four-layer config precedence, aliases, sync/history/display flags, creation defaults, hash sizing (`S13.5`, `S17.2`, `S41.2`, `S41.3` / `S73.2`; `br-src/src/config/mod.rs`, `src/validation.rs` / `src/model/mod.rs`)**
   - Layer order (`~/.beads/config.yaml` < `~/.config/beads/config.yaml` else `~/.config/bd/config.yaml` < `<beads_dir>/config.yaml` < `BD_*`/`BEADS_*` env, all over SQLite `config` table): `review_cfg_layer_legacy_vs_user`, `review_cfg_layer_user_bd_fallback`, `review_cfg_layer_user_shadows_bd`, `review_cfg_layer_proj_beats_user`, `review_cfg_prefix_proj_overrides_user_alias`, `review_cfg_layer_env_beats_proj`, `review_cfg_layer_db_below_yaml`, `review_cfg_layer_db_used_when_unset`.
   - `sync.auto_import` vs `no-auto-import`, `sync.auto_flush` vs `no-auto-flush`, `sync.history_enabled` vs `no-history`, and history-blocked DB-only auto-flush fallback: `review_cfg_sync_auto_import_beats_no`, `review_cfg_sync_auto_import_false`, `review_cfg_sync_auto_flush_beats_no`, `review_cfg_sync_auto_flush_false`, `review_cfg_no_history_true`, `review_cfg_history_enabled_false`, `review_cfg_history_enabled_beats_no_history` (+ newly answered `add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file`).
   - `display.color: true` vs `--no-color`, `NO_COLOR=1`, `TERM=dumb`: `review_cfg_display_color_true_no_color`, `review_cfg_display_color_true_env_nocolor`, `review_cfg_display_color_true_term_dumb`.
   - `default_priority` (`P0`..`P4`, `p0`..`p4` trimmed, out-of-range `5`/`-1`/`P5`/alpha): `review_cfg_priority_p_upper`, `review_cfg_priority_p_lower_trim`, `review_cfg_priority_5_fail`, `review_cfg_priority_neg_fail`, `review_cfg_priority_p5_fail`, `review_cfg_priority_alpha_fail`.
   - `default_type` (50 chars ok, 51 chars fail, whitespace-only fail, non-ASCII UTF-8 `café` ok & Unicode-lowercased): `review_cfg_type_50_ok`, `review_cfg_type_51_fail`, `review_cfg_type_blank_fail`, `review_cfg_type_nonascii_fail`.
   - Hash-length sizing boundaries (`max_collision_prob` `0`, `>1`, negative/alpha/1.5; `min_hash_length > max_hash_length`; `min_hash_length` 0/2/9): `review_cfg_hash_prob_zero`, `review_cfg_hash_prob_over_one`, `review_cfg_hash_prob_neg_fail`, `review_cfg_hash_prob_alpha_fail`, `review_cfg_hash_min_gt_max`, `review_cfg_hash_min_zero_fail`, `review_cfg_hash_min_2_fail`, `review_cfg_hash_max_9_fail`.
   - *Unshowable branches*:
     - Cross-alias precedence (`issue_prefix` in user layer + `prefix` in project layer): `br-src/src/config/mod.rs:7466` iterates `&layer.runtime` (`HashMap`), which is randomized per process (see Section 3 below).
     - `BR_HISTORY_MIN_INTERVAL_SECS` wall-clock elapsed delta > 0 between consecutive invocations: fixed clock in oracle always returns identical timestamp; `br-src/src/sync/history.rs:144-160`.
     - Concurrent `flock` wait timeout expiry against another live writer process (`lock-timeout`): `br-src/src/sync/mod.rs:1168-1215` requires multi-process timing race outside single-invocation golden harness.

3. **Workspace discovery: redirects, linked worktrees, `metadata.json`, `db:` sibling JSONL, env overrides (`S13.1`, `S15.2` / `S73.3`; `br-src/src/config/mod.rs`, `src/config/routing.rs`)**
   - `.beads/redirect`: alongside local `beads.db`, blank/whitespace staying local, `.` staying local, target `_beads`, non-beads dir fail, missing target fail, self/2-node cycle fail, exact 10-hop chain ok vs 11-hop fail, 4096-byte boundary vs 4097-byte fail, invalid UTF-8 fail: `review_redir_beside_db`, `review_redir_blank_local`, `review_redir_dot_local`, `review_redir_to_underscore_beads`, `review_redir_non_beads_fail`, `review_redir_missing_target_fail`, `review_redir_self_cycle_fail`, `review_redir_two_cycle_fail`, `review_redir_10_hops_ok`, `review_redir_11_hops_fail`, `review_redir_over_4096_fail`, `review_redir_bad_utf8_fail`.
   - Linked git worktrees (`.git` file): own `.beads/beads.db` stays local, own `.beads/` with custom `metadata.json` DB stays local, own `.beads/redirect` stays local, own `_beads` stays local, empty `.beads/` falls back to primary `.beads`, primary has only `_beads` (NOT used — fails), `.git` with `gitdir:` on line 2, relative `gitdir:` with `commondir`, worktree without `commondir` using trailing `/worktrees/<name>`, submodule (`.git/modules/...`) stays local, bare repo (`gitdir:` without `worktrees/` or `commondir`) stays local: `review_wt_own_beads_db_stays_local`, `review_wt_own_metadata_db_stays_local`, `review_wt_own_redirect_stays_local`, `review_wt_own_underscore_beads_stays_local`, `review_wt_empty_beads_uses_primary`, `review_wt_primary_underscore_beads_ignored`, `review_wt_gitdir_second_line`, `review_wt_relative_gitdir_commondir`, `review_wt_no_commondir_fallback`, `review_wt_submodule_stays_local`, `review_wt_bare_repo_stays_local`.
   - `metadata.json` & JSONL path priority (`BEADS_JSONL` > non-default non-excluded `metadata.jsonl_export` > `db:` sibling `issues.jsonl`/`beads.jsonl` > `<beads_dir>/issues.jsonl`/`beads.jsonl`): `review_meta_malformed_json_fail`, `review_meta_custom_db_and_jsonl`, `review_meta_jsonl_default_ignored_for_db_sibling`, `review_meta_jsonl_beats_db_sibling`, `review_meta_abs_jsonl_export`, `review_meta_beads_jsonl_fallback`, `review_db_sibling_beads_jsonl_fallback`, `review_env_beads_jsonl_beats_metadata`, `review_env_bd_db_beats_bd_database`, `review_env_bd_database_beats_beads_db`, `review_env_beads_dir_blank_ignored`, `review_env_beads_dir_nonexistent_fail`.
   - *Unshowable branches*:
     - Discovery ceiling (`discover_beads_dir_with_env_and_ceiling`, `br-src/src/config/mod.rs:300`) is a test-only Rust parameter, never exposed via CLI.
     - Symlink loop in parent-dir canonicalization / permission-denied ancestor directory (`br-src/src/config/mod.rs:325-350`) is environment-dependent above sandbox root.

4. **Routing (`routes.jsonl` & `mayor/town.json`) (`S41.5` / `S73.3`; `br-src/src/config/routing.rs`, `src/cli/commands/show.rs`)**
   - Local route overrides town route, blank/`#` comment lines in `routes.jsonl`, malformed `routes.jsonl` fails, missing target tracker fails, route target following `.beads/redirect`, unmatched prefix stays local, multi-route `show` (local + external, external1 + external2, JSON / text / TOON, preserving requested ID order): `review_route_local_overrides_town`, `review_route_comments_and_blanks`, `review_route_malformed_fail`, `review_route_missing_target_fail`, `review_route_follows_redirect`, `review_route_unmatched_local`, `review_route_show_mixed_local_ext_json`, `review_route_show_two_exts_json`, `review_route_show_mixed_text`, `review_route_show_mixed_toon`.
   - *Unshowable branch*: `routes.jsonl` entries with `path: "."` self-loop in town mode (`br-src/src/config/routing.rs:410-425`) resolves to same canonical workspace (equivalent to local).

5. **`show --no-db`, `inherited_context`, and `sync` with `external:` deps (`S21.1`, `S41.7`, `S41.8`, `S41.9` / `S73.4`; `br-src/src/cli/commands/show.rs`, `src/inheritance.rs`, `src/cli/commands/update.rs`, `src/sync/mod.rs`)**
   - `show --no-db`: missing ID fails, dangling `external:<rest>` renders `"⏳ <rest>"` (`blocked`, priority `2`) in JSON and text, dangling non-external renders `[missing issue: <id>]` (`tombstone`, priority `2`), `dependency_type` lowercased without underscore rewrite, raw label & comment order, wisps included, `closed_at` absent when omitted, `inherited_context` omitted under `--no-db`: `review_nodb_missing_id_fail`, `review_nodb_ext_dep_json`, `review_nodb_ext_dep_text`, `review_nodb_missing_dep_json`, `review_nodb_dep_type_case`, `review_nodb_raw_labels_comments_order`, `review_nodb_wisp_included`, `review_nodb_no_closed_at`, `review_nodb_omits_inherited`.
   - `inherited_context`: non-epic root (`root ancestor`), mid-chain epic beats non-epic root, tombstone parent skipped, blank `agent_context` skipped, cycle terminates cleanly, valid JSON `agent_context` pretty-printed with 2-space indent preserving key order, non-JSON raw fallback, `BR_INHERITED_CONTEXT` truthy/falsy overrides (`0`/`false`/`no`/empty/`1`/`true`), `show` text deduplicates shared ancestor across multiple IDs, `update` emits only on actual transition to `in_progress` (NOT when already `in_progress`) and emits per transitioned ID without cross-ID dedup, `--claim` emits inherited context: `review_inh_root_non_epic`, `review_inh_mid_epic_over_root`, `review_inh_tombstone_parent_skipped`, `review_inh_blank_context_skipped`, `review_inh_cycle_terminates`, `review_inh_json_pretty_printed`, `review_inh_non_json_raw`, `review_inh_env_zero_disables`, `review_inh_env_false_disables`, `review_inh_env_no_disables`, `review_inh_env_empty_disables`, `review_inh_env_one_enables`, `review_inh_show_multi_dedup`, `review_inh_update_already_in_progress_silent`, `review_inh_update_multi_no_dedup`, `review_inh_update_claim_emits`.
   - `sync` external deps: `sync --status --json`, `sync --flush-only --json`, `sync --status` with external dep + wisp: `review_sync_ext_status_json`, `review_sync_ext_flush_json`, `review_sync_ext_with_wisp_status`.
   - *Unshowable branch*: `br-src/src/cli/commands/show.rs:1129-1160` live external cross-repo resolution via `external_projects` config pointing outside the sandbox (requires external workspace outside sandbox directory; dangling placeholder branch IS covered).

6. **`policy.yaml` workflow, gates, and five `close_policy` gates (`S41.4`, `S41.6`, `S41.10` / `S73.5`; `br-src/src/close_policy.rs`, `src/cli/commands/close.rs`, `src/cli/commands/list.rs`, `src/cli/commands/ready.rs`)**
   - Workflow statuses & ready groups: blank `status_groups.ready` defaults to `[open]`, case-insensitive dedup, strict vs non-strict ready validation, strict `create`/`q`/`update` allow & reject, `list --status` custom status with 0 matching issues across JSON, text, and CSV, unknown top-level `policy.yaml` key warning (accepted), malformed `policy.yaml` fails, `workflow.gates` two gates on one transition (inline block-mapping sequence items): `review_pol_ready_blank_defaults_open`, `review_pol_ready_case_dedup`, `review_pol_ready_strict_bad_fail`, `review_pol_ready_nonstrict_unknown_ok`, `review_pol_create_strict_allow`, `review_pol_create_strict_reject`, `review_pol_q_strict_reject`, `review_pol_update_strict_reject`, `review_pol_list_json_empty_custom`, `review_pol_list_text_empty_custom`, `review_pol_list_csv_empty_custom`, `review_pol_unknown_top_key_ok`, `review_pol_malformed_yaml_fail`, `review_gate_two_gates_one_transition_fail`.
   - Gate 1 (`require_close_reason`): `min_length: 0` disables gate, default 20 boundary (19 fail / 20 ok), UTF-8 multi-byte char count (not byte count), trimming before counting: `review_cpol_reason_min0_ok`, `review_cpol_reason_19_fail`, `review_cpol_reason_20_ok`, `review_cpol_reason_utf8_chars_ok`, `review_cpol_reason_trimmed_fail`.
   - Gate 2 (`require_acceptance_criteria_satisfied`): unchecked items in `acceptance_criteria`, `description` (under `## Acceptance Criteria` vs outside), `design`, `notes`; checked `- [x]`/`- [X]`; `* [ ]` and `+ [ ]` bullets; `- []` (not a checkbox); fenced code blocks (`` ``` `` and `~~~`) ignored: `review_cpol_ac_desc_heading_fail`, `review_cpol_ac_desc_no_heading_ok`, `review_cpol_ac_design_heading_fail`, `review_cpol_ac_notes_heading_fail`, `review_cpol_ac_checked_upper_ok`, `review_cpol_ac_star_bullet_fail`, `review_cpol_ac_plus_bullet_fail`, `review_cpol_ac_no_space_box_ok`, `review_cpol_ac_backtick_fence_ok`, `review_cpol_ac_tilde_fence_ok`.
   - Gate 3 (`forbid_self_close_after_in_progress`): same actor fail, different actor ok, case-sensitive actor (`Alice` vs `alice`) ok, no `in_progress` event ok, tie-breaking by `(created_at DESC, id DESC)`, bypass JSON: `review_cpol_self_same_actor_fail`, `review_cpol_self_other_actor_ok`, `review_cpol_self_case_diff_ok`, `review_cpol_self_no_event_ok`, `review_cpol_self_latest_id_tiebreak_ok`, `review_cpol_self_bypass_json`.
   - Gate 4 (`require_typed_references`): all 6 built-in kinds (`commit`, `pr`, `reviewer`, `investigation`, `agent-mail`, `dashboard`), negative syntax cases (1-char kind, uppercase kind, space after `:`, comma value, prefixed `x-commit:`, custom `required_kinds` case sensitivity): `review_cpol_refs_builtin_pr_ok`, `review_cpol_refs_builtin_reviewer_ok`, `review_cpol_refs_builtin_investigation_ok`, `review_cpol_refs_builtin_agent_mail_ok`, `review_cpol_refs_builtin_dashboard_ok`, `review_cpol_refs_1char_kind_fail`, `review_cpol_refs_upper_kind_fail`, `review_cpol_refs_space_val_fail`, `review_cpol_refs_comma_val_fail`, `review_cpol_refs_prefixed_kind_fail`, `review_cpol_refs_custom_case_fail`.
   - Gate 5 (`forbid_close_with_deferred_dependents`): `related` deferred dependent allowed, open `blocks` dependent allowed, deferred `blocks` dependent bypassed: `review_cpol_defdep_related_ok`, `review_cpol_defdep_open_dep_ok`, `review_cpol_defdep_bypass_ok`.
   - All 5 gates fired + `--bypass-policy` canonical gate order, bypass when 0 violations, blank `--bypass-reason` without/with `--bypass-policy`, multi-ID close skipping already-closed issue with unchecked AC: `review_cpol_all5_bypass_order`, `review_cpol_bypass_no_violation`, `review_cpol_bypass_reason_blank_no_flag`, `review_cpol_bypass_reason_no_flag_fail`, `review_cpol_bypass_blank_reason_fail`, `review_cpol_multi_closed_and_open_pass`.
   - *Unshowable / refused-elsewhere branches*: `require_close_reason.regex` (`br-src/src/close_policy.rs:2470-2490`, refused under `DISC-025`), `gate list --json` showing `workflow.gates` (`gated_list_policy_json`, refused under `DISC-025`).

### B. Slice 35 (`35-rare-writes`: `audit` & `capacity`)

1. **`audit record`, `audit coordination`, `audit label` (`S55.1`–`S55.3` / `S73.6`; `br-src/src/cli/commands/audit.rs`)**
   - `audit record`: `exit_code` `i32` min/max (`-2147483648`, `2147483647`) ok vs `i32` overflow/underflow fail; `extra` map key order & unknown top-level JSON keys ignored; CLI `--actor` overrides stdin actor; stdin `created_at` preserved; appending to existing `interactions.jsonl`; blank/empty stdin or non-object JSON or missing/blank `kind` fail; `--stdin` ignores CLI `--issue-id`/`--model`/`--prompt`/`--response`/`--tool-name`/`--error`; TOON & quiet outputs: `review_arec_exit_i32_min`, `review_arec_exit_i32_max`, `review_arec_exit_i32_over_fail`, `review_arec_exit_i32_under_fail`, `review_arec_extra_map_and_unknown_key`, `review_arec_cli_actor_overrides`, `review_arec_preserves_created_at`, `review_arec_appends_existing`, `review_arec_blank_stdin_fail`, `review_arec_non_object_fail`, `review_arec_blank_kind_fail`, `review_arec_stdin_ignores_flags`, `review_arec_env_toon`, `review_arec_quiet`.
   - `audit coordination`: empty JSON array `[]`, `{"claims":[]}`, JSONL with empty claims, custom `--command` with special chars, malformed claim (missing `agent`, bad `ttl_seconds`, non-array `claims`, non-object JSON, blank stdin, missing `--stdin`), TOON & quiet outputs: `review_acoord_empty_array`, `review_acoord_empty_claims_obj`, `review_acoord_jsonl_empty_claims`, `review_acoord_cmd_special_chars`, `review_acoord_bad_claim_missing_agent_fail`, `review_acoord_bad_claims_type_fail`, `review_acoord_non_obj_fail`, `review_acoord_blank_stdin_fail`, `review_acoord_no_stdin_fail`, `review_acoord_env_toon`, `review_acoord_quiet`.
   - `audit label`: blank `<ENTRY_ID>` fail, blank `--label` fail, missing `interactions.jsonl` fail, entry absent from `interactions.jsonl` fail, malformed JSON line in `interactions.jsonl` skipped when searching for missing ID, symlink `interactions.jsonl` fail, `--no-db` missing entry fail: `review_alabel_blank_id_fail`, `review_alabel_blank_label_fail`, `review_alabel_no_file_fail`, `review_alabel_missing_id_fail`, `review_alabel_malformed_line_missing_fail`, `review_alabel_symlink_fail`, `review_alabel_no_db_missing_fail`.
   - *Unshowable branches*: `audit record` without `--stdin` with non-blank `--kind` (`br-src/src/cli/commands/audit.rs:780`), `audit record --stdin` with omitted/blank `id` (`audit.rs:779-781`), `audit coordination --stdin` with >= 1 valid claim (`audit.rs:629`), and `audit label` matching an existing entry ID (`audit.rs:514`): all call `new_audit_id()` (`audit.rs:873`), which hashes `SystemTime::now()` nanos + `std::process::id()` (non-deterministic across runs; see Section 3).

2. **`capacity exempt`, `renew`, `revoke`, policy validation, and `update`/`create` enforcement (`S55.4`–`S55.6` / `S73.6`; `br-src/src/cli/commands/capacity.rs`, `src/close_policy.rs`, `src/cli/commands/update.rs`, `src/cli/commands/create.rs`, `src/storage/sqlite.rs`)**
   - Policy parsing & validation: flow-style YAML (`{statuses: {in_progress: {hard: 1}}, ...}`), `max_ttl_seconds: 0` fail, `soft > hard` fail, `hard: 0` fail, `soft: 0` fail, unknown key under `workflow.capacity` (`deny_unknown_fields`) fail, duplicate provider (case-insensitive) fail, blank provider fail, undeclared status in `capacity.statuses` fail, undeclared status in `capacity.groups` fail, `admission` target status & `scopes` target status/group recognized by `capacity exempt`: `review_cap_policy_flow_yaml_ok`, `review_cap_policy_max_ttl_zero_fail`, `review_cap_policy_soft_gt_hard_fail`, `review_cap_policy_hard_zero_fail`, `review_cap_policy_soft_zero_fail`, `review_cap_policy_unknown_key_fail`, `review_cap_policy_dup_provider_fail`, `review_cap_policy_blank_provider_fail`, `review_cap_policy_undeclared_status_fail`, `review_cap_policy_undeclared_group_member_fail`, `review_cap_exempt_admission_status_ok`, `review_cap_exempt_scoped_group_ok`.
   - Config/DB interaction & ID resolution: `no-db: true` from `config.yaml` rejected on `capacity exempt`, auto-import of newer `issues.jsonl` on `capacity exempt` / `renew` / `revoke` (preserving `capacity_exemptions`), partial ID resolution on `capacity exempt` / `renew` / `revoke`: `review_cap_config_nodb_fail`, `review_cap_auto_import_new_issue`, `review_cap_partial_id_exempt`, `review_cap_partial_id_renew`, `review_cap_partial_id_revoke`.
   - Expiry & renew/revoke edge cases: `require_expiry: true` missing `--expires` fail vs present ok, `max_ttl_seconds` exact equality ok vs +1s fail, `--expires` at/before now fail, blank `--expires` treated as `None`, `renew` clearing `expires_at` when `require_expiry: false` vs failing when `true`, `renew` preserving original `reason` in stdout, `renew` on expired/revoked/missing fail, `revoke` without `policy.yaml` and with unauthorized `--provider` ok, `revoke` `--group` vs `--status` isolation, text / quiet / TOON outputs: `review_cap_req_expiry_missing_fail`, `review_cap_req_expiry_ok`, `review_cap_max_ttl_exact_ok`, `review_cap_max_ttl_over_fail`, `review_cap_expires_now_fail`, `review_cap_expires_blank_is_none`, `review_cap_renew_clears_expiry`, `review_cap_renew_req_expiry_missing_fail`, `review_cap_renew_preserves_reason`, `review_cap_renew_expired_fail`, `review_cap_renew_revoked_fail`, `review_cap_revoke_no_policy_ok`, `review_cap_revoke_unauth_provider_ok`, `review_cap_revoke_group_vs_status_fail`, `review_cap_exempt_text_output`, `review_cap_exempt_quiet`, `review_cap_exempt_env_toon`.
   - Enforcement on `update` & `create`: status hard limit fail, active authorized exemption allows entering at hard limit, leaving exempted status ends exemption (`left_status` in `capacity_exemptions` & `capacity_exemption_history`), expired exemption does NOT exempt, unauthorized-provider exemption does NOT exempt, group hard limit fail, soft limit warns (`{"updated":...,"warnings":[...]}`), draining overfull status allowed, same-status update allowed, `create` into full status rejected: `review_cap_update_hard_limit_fail`, `review_cap_update_exempt_allows`, `review_cap_update_leave_ends_exemption`, `review_cap_update_expired_exemption_blocks`, `review_cap_update_unauth_exemption_blocks`, `review_cap_update_group_hard_limit_fail`, `review_cap_update_soft_limit_warns`, `review_cap_update_drain_overfull_ok`, `review_cap_update_same_status_ok`, `review_cap_create_hard_limit_fail`.
   - *Unshowable branches*:
     - Color-TTY ANSI styling on `capacity exempt`/`renew`/`revoke` (`br-src/src/output/context.rs:321`, already covered & refused under `DISC-054` in slice 35).
     - Non-`all` hierarchy counting (`leaf_work`/`roots`/`weighted`), `scopes` per-actor/assignee/harness/session/subtree enforcement, and `admission` enforcement during `update`/`create`: validated in `load_workflow_capacity` (and targets accepted by `capacity exempt`), refused with status 7 during `update`/`create` (`evaluate_capacity`).

---

## 2. Differences Found and Fixed (22 Root-Cause Bugs)

All 22 differences uncovered by our `review_*` cases and `dbafter review_` were fixed in place:

1. **YAML 1.2 plain float & scientific notation normalization** (`S41.1` clause incomplete, port wrong)
   - Failing cases: `review_yaml_sci_neg_actor`, `review_yaml_sci_neg_prob`, `review_yaml_float_trailing_zero`.
   - `br` (`serde_yaml` -> `f64::to_string`): `1.00` -> `1.0`, `1e-2` -> `0.01`, `1e2` -> `100.0`, and `max_collision_prob: 1e-2` parses as `0.01`.
   - Fix: `format_yaml_float`, `shift_float_parts`, `strip_trail_zeros`, `last_nonzero_len` in `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt` (plus loop invariant in `beads_rattle/proofs/Invariants.antt`).
2. **YAML 1.2 `\UXXXXXXXX` 8-hex Unicode escape** (`S41.1` clause incomplete, port wrong)
   - Failing case: `review_yaml_double_esc_big_u`.
   - Fix: `hex8_utf8`, `escape_skip`, `escape_bytes` in `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt`.
3. **`default_type` Unicode scalar validation** (`S41.3` clause wrong — said "printable ASCII up to 50 bytes"; port wrong)
   - Failing case: `review_cfg_type_nonascii_fail` (`café` accepted and Unicode-lowercased by `br`'s `IssueValidator::validate_custom_issue_type`).
   - Fix: `validate_default_type` in `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt` checks valid UTF-8, `1..=50` Unicode scalar values, no NUL, and lowercases with `edgetext::uni_lower`.
   - Gone since slice 96: `br` takes an empty type too, and finds one that is too long only when it looks through the whole issue (S116.3, S116.4). The shell reads the setting now (`shell/src/newids.rt`), and the core checks the issue.
4. **History-blocked auto-flush DB-only fallback** (`S13.5` clause missing behavior, port refused)
   - Failing cases: `review_cfg_history_enabled_beats_no_history` + 3 `DISC-020` cases (`add_setup_link_history`, `add_setup_mode_history_read`, `add_setup_history_file`).
   - `br` (`src/sync/mod.rs:11539`) commits DB mutation, warns non-fatally when `.br_history` backup fails (symlink, file, or read-only dir), leaves `issues.jsonl` unchanged, updates `last-touched`, and exits 0.
   - Fix: removed `is_history_blocked` upfront refusal in `shell/src/lib.rt`, hardened `back_up_at` in `shell/src/write.rt` to reject symlink/non-dir/unwritable `.br_history`, and fell back to `sqlwrite::apply_deferred_mutation` in `shell/src/lib.rt:finished`.
5. **Linked worktree `.git` file multi-line scan & `_beads` primary exclusion** (`S13.1` clause incomplete, port wrong)
   - Failing cases: `review_wt_gitdir_second_line`, `review_wt_primary_underscore_beads_ignored`.
   - `br` scans all lines of `.git` for `gitdir:` and ONLY checks `primary_root/.beads` (never `primary_root/_beads`).
   - Fix: `primary_beads_dir_from_git_file` in `shell/src/setup.rt`.
6. **`jsonl_path` priority between `metadata.json`, `db:` sibling, and `beads.jsonl`** (`S13.1` clause incomplete, port wrong)
   - Failing cases: `review_meta_jsonl_default_ignored_for_db_sibling`, `review_meta_jsonl_beats_db_sibling`, `review_db_sibling_beads_jsonl_fallback`.
   - `br` (`src/config/mod.rs:5968`): `BEADS_JSONL` > non-default non-excluded `metadata.jsonl_export` > `db:` sibling (`issues.jsonl` falling back to `beads.jsonl`) > `<beads_dir>/issues.jsonl` falling back to `beads.jsonl`.
   - Fix: `jsonl_path` in `shell/src/setup.rt`.
7. **Multi-route `show` across 2+ workspaces** (`S41.5` clause incomplete, port refused)
   - Failing cases: `review_route_show_mixed_local_ext_json`, `review_route_show_two_exts_json`, `review_route_show_mixed_text`, `review_route_show_mixed_toon`.
   - `br` (`src/cli/commands/show.rs`) executes each distinct routed tracker and stitches results back in original requested ID order (with deduplicated `inherited_context` in text mode).
   - Fix: `setup::route_groups` in `shell/src/setup.rt`, wired in `shell/src/lib.rt` (JSON/TOON) and `shell/src/saidshow.rt` (text/JSON/TOON).
8. **`show --no-db` dangling `external:` dependency placeholder** (`S41.7` clause incomplete, port wrong)
   - Failing cases: `review_nodb_ext_dep_json`, `review_nodb_ext_dep_text`.
   - `br` (`src/cli/commands/show.rs:1019-1075`): dangling `external:<rest>` renders title `"⏳ <rest>"`, status `"blocked"`, priority `2`.
   - Fix: `no_db_dep_lookup` in `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt`.
9. **`inherited_context` 2-space JSON pretty-printing** (`S41.8` clause incomplete, port wrong)
   - Failing case: `review_inh_json_pretty_printed`.
   - `br` (`src/inheritance.rs:294`): pretty-prints valid JSON `agent_context` with `serde_json::to_string_pretty` (2-space indent, preserving key order via `preserve_order`), raw fallback for non-JSON.
   - Fix: `pretty_json_or_raw`, `pretty_json_tokens`, `push_indent` in `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt` (plus loop invariants in `beads_rattle/proofs/Invariants.antt`).
10. **`update` `inherited_context` transition check & no cross-ID dedup** (`S41.8` clause wrong — said "deduplicated blocks", port wrong)
    - Failing cases: `review_inh_update_already_in_progress_silent`, `review_inh_update_multi_no_dedup`.
    - `br` (`src/cli/commands/update.rs`) emits inherited context only for issues whose previous status was NOT `in_progress`, once per transitioned issue without cross-ID deduplication.
    - Fix: `updating` in `shell/src/lib.rt`.
11. **`list --status` custom `workflow.statuses` in text & CSV modes** (`S41.4` clause incomplete, port wrong)
    - Failing cases: `review_pol_list_text_empty_custom`, `review_pol_list_csv_empty_custom`.
    - Fix: `list_text_with_statuses`, `list_csv_with_statuses`, `lower_all_trimmed` in `beads_rattle/specs/SetupMore.antt`, `beads_rattle/src/setup_more.rt`, `beads_rattle/proofs/{SetupMore,Lib}.antt`, wired in `shell/src/saidlist.rt`.
12. **YAML parser inline block-mapping sequence items (`- name: ...`)** (port bug in `shell/src/setup.rt`)
    - Failing case: `review_gate_two_gates_one_transition_fail` (and `workflow.capacity.admission` rules).
    - Fix: `parse_yaml_seq` in `shell/src/setup.rt`.
13. **Multi-ID `close` skipping already-terminal / missing issues before `close_policy` gates** (`S41.10` clause incomplete, port wrong)
    - Failing case: `review_cpol_multi_closed_and_open_pass`.
    - `br` (`src/cli/commands/close.rs:1051-1068`) filters out already-terminal/missing issues before evaluating close-policy gates.
    - Fix: `closing` in `shell/src/lib.rt`.
14. **SQLite `Z` RFC 3339 timestamps in `issues`/`dependencies`** (`S41.10` / store bug)
    - Failing case: `review_cpol_all5_bypass_order`.
    - `br` (`parse_datetime`) accepts both `Z` and `+00:00` in SQLite timestamps, whereas `store::date_shown` only accepted `+00:00`.
    - Fix: `date_shown` in `shell/src/store.rt`.
15. **`capacity` honoring `no-db: true` from `config.yaml`** (`S55.4` / `auditing.rt` bug)
    - Failing case: `review_cap_config_nodb_fail`.
    - Fix: `run_cap_mutate` in `shell/src/auditing.rt` calls `setup::apply_config_flags` and `setup::is_unloadable_db`.
16. **Full YAML 1.2 parsing & validation of `workflow.capacity`** (`S55.4` / `dbwrite.rt` bug)
    - Failing cases: `review_cap_policy_flow_yaml_ok`, `review_cap_policy_max_ttl_zero_fail`, `review_cap_policy_soft_gt_hard_fail`, `review_cap_policy_hard_zero_fail`, `review_cap_policy_soft_zero_fail`, `review_cap_policy_unknown_key_fail`, `review_cap_policy_dup_provider_fail`, `review_cap_policy_blank_provider_fail`, `review_cap_policy_undeclared_status_fail`, `review_cap_policy_undeclared_group_member_fail`, `review_cap_exempt_admission_status_ok`, `review_cap_exempt_scoped_group_ok`.
    - Fix: replaced line-by-line parser with `load_workflow_capacity` (on `setup::parse_yaml_doc`, split into `validate_cap_counting`, `validate_cap_weights`, `validate_cap_exemptions`, `validate_admission_require_below`, `validate_admission_rule`, `validate_cap_scopes`, `parse_status_capacities_map`, `parse_group_capacities_map`) and `load_capacity_policy` in `shell/src/dbwrite.rt`.
17. **`capacity` auto-import of newer `issues.jsonl`** (`S55.4`–`S55.6` / `dbwrite.rt` bug)
    - Failing case: `review_cap_auto_import_new_issue`.
    - Fix: `run_capacity_mutate` in `shell/src/dbwrite.rt` auto-imports fresher `issues.jsonl` into the DB snapshot (preserving `capacity_exemptions` and history) and checks `is_set_up_otherwise_db`.
18. **`capacity` partial issue ID resolution** (`S55.4`–`S55.6` / `dbwrite.rt` bug)
    - Failing cases: `review_cap_partial_id_exempt`, `review_cap_partial_id_renew`, `review_cap_partial_id_revoke`.
    - Fix: `resolve_db_issue_id` in `shell/src/dbwrite.rt`.
19. **`workflow.capacity` enforcement on `update` & `create`, soft warnings JSON wrapper, and `left_status` exemption termination** (`S55.4` / `S73.6` missing in port)
    - Failing cases: `review_cap_update_hard_limit_fail`, `review_cap_update_exempt_allows`, `review_cap_update_leave_ends_exemption`, `review_cap_update_expired_exemption_blocks`, `review_cap_update_unauth_exemption_blocks`, `review_cap_update_group_hard_limit_fail`, `review_cap_update_soft_limit_warns`, `review_cap_create_hard_limit_fail`.
    - Fix: `evaluate_capacity`, `collect_departed_exemptions`, `wrap_update_warnings_json` in `shell/src/dbwrite.rt`, `apply_left_status_exemptions` in `shell/src/sqlwrite.rt`, wired in `updating` and `creating` in `shell/src/lib.rt`.
20. **Nullable `issues.original_size` in SQLite (`NULL` vs `0`) on DB-backed reads & writes** (port bug in `store.rt`, `store/merge.rt`, `dbread.rt`, `dbpath.rt`, `sqlwrite.rt`, `lib.rt`)
    - Failing cases (`run` & `dbafter review_`): `review_cpol_all5_bypass_order`, `review_cap_update_exempt_allows`, `review_cap_update_leave_ends_exemption`, `review_cap_update_expired_exemption_blocks`, `review_cap_update_unauth_exemption_blocks`.
    - `br-src/src/storage/schema.rs:275` defines `original_size INTEGER` (nullable), `sqlite.rs:16835` reads `Option<i32>`, `sync/mod.rs:15383` canonicalizes only incoming JSONL (`original_size.get_or_insert(0)` -> `None != Some(0)` triggers full export), and `model/mod.rs:637` omits `original_size` when `None` in JSON `list`/`show`. Previously, `store/merge.rt:source_with_waits` rejected rows with SQLite `original_size IS NULL` as `UNSURE` (exit 7), `list`/`show` JSON output emitted `"original_size":0`, and `sqlwrite.rt` overwrote `NULL` with `0`.
    - Fix: changed `FIELDS` col 31 in `shell/src/store.rt` from `Shape::Count` to `Shape::Number`; tracked `WritePlan.null_orig_size` in `shell/src/dbread.rt` and `SourceInfo.null_orig_ids` across `store/merge.rt`, `dbpath.rt`, and `lib.rt`; added depth-/string-aware `dbread::strip_null_orig_size` and `dbread::strip_null_orig_in_json`; added `collect_null_orig_size_ids` / `restore_null_orig_size` in `shell/src/sqlwrite.rt` (called from `apply_deferred_mutation_with_paths`, `apply_flushed_source_paths`, and `apply_left_status_exemptions`); and persisted flushed DB updates in `lib.rt:finished` when `!plan.null_orig_size.is_empty()`.
21. **`setup::is_ruled` missing `workflow.capacity` validation on storage-opening reads/queries** (`S55.4` / `setup.rt` bug)
    - Failing `dbafter review_` cases: `review_cap_policy_max_ttl_zero_fail`, `review_cap_policy_soft_gt_hard_fail`, `review_cap_policy_dup_provider_fail`.
    - `br-src/src/close_policy.rs:2938` (`load_for_beads_dir`) calls `document.workflow.validate_capacity()?` on every command that opens storage (`list`, `show`, `query list`, `sync`, writes), while `config list` does not load `policy.yaml`. Previously, `setup::is_ruled` only called `setup::load_policy()` without `dbwrite::load_workflow_capacity()`, letting `query list` / `list` answer on invalid `workflow.capacity`.
    - Fix: `setup::is_ruled` in `shell/src/setup.rt` now also checks `crate::dbwrite::load_workflow_capacity().is_err()`.
22. **Partial `close` (exit 3, `CLOSE_INCOMPLETE`) not persisting closed issues to `beads.db`** (`S41.10` / `lib.rt` bug)
    - Failing `dbafter review_` case: `review_cpol_multi_closed_and_open_pass`.
    - When `close` with multiple IDs closes some issues and skips others, `br` commits the closed issues to `beads.db` (marked in `dirty_issues`), skips auto-flush (leaving `issues.jsonl` unchanged), and exits 3. Previously, `lib.rt:closing` (`done.status == 3`) received `done.file == None` for `!no_db` and wrote nothing to `beads.db`, causing a subsequent `list --json` to read stale `open` status from `issues.jsonl`.
    - Fix: in `shell/src/lib.rt:closing` (`done.status == 3`, `done.file.is_none() && !it.no_db && !done.last_id.is_empty()`), extract the closed IDs from the partial-close JSON summary, compute the updated JSONL snapshot via `beads_rattle::close::issues_close`, and persist only to `beads.db` via `sqlwrite::apply_deferred_mutation` (leaving `issues.jsonl` untouched).

---

## 2b. `dbafter review_` Audit of All 18 Previously-Differing Cases

Initial `join-32` `dbafter review_` reported `18` differing of `130` (`status 7 and 4`: 9, `show`: 3, `config list`: 3, `show a-1`: 2, `list --json`: 1). All 18 have been individually investigated:

### Fixed — 9 read-after-write differences (all 9 now EQUAL in `dbafter review_`)
1. `review_cap_policy_max_ttl_zero_fail` (was `config list`) — **fixed** (#21): `setup::is_ruled` now rejects `workflow.capacity` validation errors (`max_ttl_seconds: 0`) on `list`/`show`/`query list` just like `br`'s `load_for_beads_dir`, leaving only `config list` answered.
2. `review_cap_policy_soft_gt_hard_fail` (was `config list`) — **fixed** (#21): same (`soft > hard`).
3. `review_cap_policy_dup_provider_fail` (was `config list`) — **fixed** (#21): same (case-insensitive duplicate `providers`).
4. `review_cpol_all5_bypass_order` (was `show: other ids`) — **fixed** (#20): `store/merge.rt` no longer rejects rows with SQLite `original_size IS NULL` as `UNSURE`, `finished` persists `beads.db` preserving `original_size = NULL` on `a-2`, and `show`/`list` omit `"original_size"` on `null_orig_ids`.
5. `review_cap_update_expired_exemption_blocks` (was `show: other ids`) — **fixed** (#20): `store/merge.rt` + `strip_null_orig_in_json` read `a-2` (`original_size IS NULL`) cleanly instead of returning `UNSURE` on post-failure `list`/`show`.
6. `review_cap_update_unauth_exemption_blocks` (was `show: other ids`) — **fixed** (#20): same as #5.
7. `review_cap_update_exempt_allows` (was `show a-1`: `"original_size":0` vs omitted) — **fixed** (#20): `finished` persists the flushed `update` to `beads.db` preserving `a-2`'s `original_size = NULL`, and `show`/`list` omit `"original_size"` for `null_orig_ids`.
8. `review_cap_update_leave_ends_exemption` (was `show a-1`: `"original_size":0` vs omitted) — **fixed** (#20): `sqlwrite::apply_left_status_exemptions` preserves `a-2`'s `original_size = NULL`, and `show`/`list` omit `"original_size"` for `null_orig_ids`.
9. `review_cpol_multi_closed_and_open_pass` (was `list --json`: `a-2` `open` vs `closed`) — **fixed** (#22): `closing` (`done.status == 3`) persists closed issue `a-2` to `beads.db` via `sqlwrite::apply_deferred_mutation` without modifying `issues.jsonl`.

### Remaining — 9 `status 7 and 4` cases (harness mapping mismatch in `oracle_db.py`, tracked by slice 77; NOT port bugs)
In `dbafter`, `oracle_db.py` maps `br`'s exit code `4` to `7` (via `legacy/oracle.py`, `DISC-001`) while running the port without `oracle_port.py`'s mapping, comparing `7` against the port's native `br` exit code `4` (`VALIDATION_FAILED`, S63 / slices 46 & 49). All 9 were checked with `./lane 52-review-setup errors-show <NAME>` (note: `br`'s error answers for new `review_*` cases are not yet in `errors-goldens.json`) and verified byte-for-byte against `br-src/` (`code`, `message`, `hint: null`, `retryable: true`, `context`, exit `4`), and all 9 had equal DB reads on `join-21` before slices 46 & 49 migrated them from exit `7` to exit `4`:
10. `review_cpol_bypass_reason_no_flag_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "bypass-policy"`, `reason: "--bypass-reason was set without --bypass-policy"` (`br-src/src/cli/commands/close.rs:98-101`).
11. `review_cpol_bypass_blank_reason_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "bypass-reason"`, `reason: "--bypass-policy requires --bypass-reason \"<text>\""` (`br-src/src/cli/commands/close.rs:87-90`).
12. `review_cap_require_expiry_exempt_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "expires"`, `reason: "policy requires every capacity exemption to carry an expiration (workflow.capacity.exemptions.require_expiry)"` (`br-src/src/storage/sqlite.rs:4939-4943`).
13. `review_cap_require_expiry_renew_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "expires"`, same message (`br-src/src/storage/sqlite.rs:4939-4943`).
14. `review_cap_max_ttl_exempt_over_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "expires"`, `reason: "capacity exemption expiry exceeds the policy maximum of 3600 seconds from now (workflow.capacity.exemptions.max_ttl_seconds)"` (`br-src/src/storage/sqlite.rs:4957-4964`).
15. `review_cap_expires_now_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "expires"`, `reason: "capacity exemption expiry must be in the future"` (`br-src/src/storage/sqlite.rs:4948-4951`).
16. `review_cap_policy_empty_providers_fail` — port emits `VALIDATION_FAILED` (exit 4), `field: "workflow.capacity.exemptions"`, `reason: "capacity exemptions are not enabled: list authorized providers under workflow.capacity.exemptions.providers in .beads/policy.yaml"` (`br-src/src/storage/sqlite.rs:4871-4875`).
17. `review_cap_renew_expired_marks_db` — port emits `VALIDATION_FAILED` (exit 4), `field: "capacity"`, `reason: "capacity exemption for a-1 on status 'in_progress' is expired; grant a new exemption instead of renewing"` (`br-src/src/storage/sqlite.rs:5172-5179`; `with_connection_write_transaction` at `sqlite.rs:2333` rolls back on `Err`, so neither `br` nor the port mutates `beads.db`).
18. `review_cap_revoke_expired_marks_db` — port emits `VALIDATION_FAILED` (exit 4), `field: "capacity"`, `reason: "capacity exemption for a-1 on status 'in_progress' is already expired"` (`br-src/src/storage/sqlite.rs:5304-5310`; same rollback on `Err`).

---

## 3. Non-Deterministic `br 0.7.6` Cases Left Out

1. **Cross-alias `issue_prefix` (user layer) vs `prefix` (project layer)**: `br-src/src/config/mod.rs:7466` iterates `&layer.runtime` (a Rust `HashMap` with per-process random hash seed), so setting `issue_prefix: usr` in user config and `prefix: prj` in project config randomly chooses `usr-*` or `prj-*` across runs. Replaced in `cases.py` with deterministic same-key `prefix` project-over-user (`review_cfg_prefix_proj_overrides_user_alias`).
2. **PID-hashed `new_audit_id()` writes**: `audit record` without `--stdin` (`--kind <k>`), `audit record --stdin` with omitted/blank `id`, `audit coordination --stdin` with >= 1 valid claim, and `audit label` matching an existing `<ENTRY_ID>` all call `new_audit_id()` (`br-src/src/cli/commands/audit.rs:780,873`), hashing wall-clock nanos + `std::process::id()` into a different `int-<16hex>` ID on every run (`DISC-056`).

---

## 4. Changed Files and Functions

### Core (`beads_rattle/`)
- `beads_rattle/specs/SetupMore.antt` & `beads_rattle/src/setup_more.rt`:
  - `last_nonzero_len`, `strip_trail_zeros`, `shift_float_parts`, `strip_sign_bytes`, `format_yaml_float_body`, `format_yaml_float`, `or_raw`, `yaml_plain_scalar`, `parse_prob_p12`
  - `hex8_utf8`, `escape_skip`, `escape_bytes`
  - `validate_default_type`
  - `no_db_dep_lookup`
  - `push_indent`, `push_pretty_open_sep`, `push_pretty_json_step`, `pretty_next_depth`, `pretty_next_open`, `pretty_json_tokens`, `pretty_json_opt`, `pretty_json_or_raw`, `render_inherited_body`
  - `lower_all_trimmed`, `is_good_filter_with`, `list_text_page_with`, `list_text_with_statuses`, `list_csv_page_with`, `list_csv_with_statuses`
- `beads_rattle/proofs/Invariants.antt`: added loop invariants for `setup_more-last_nonzero_len`, `setup_more-push_indent`, `setup_more-pretty_json_tokens`.
- `beads_rattle/proofs/SetupMore.antt` & `beads_rattle/proofs/Lib.antt`: added and exported `setup_more-list_text_page_with-sorted-requires-clause-placed`, `setup_more-list_csv_page_with-sorted-requires-clause-placed`, and `pub mod VectorsReviewSetup`.

### Shell (`shell/`)
- `shell/src/store.rt`: `FIELDS` (`original_size` `Shape::Count` -> `Shape::Number`), `date_shown` (accept canonical RFC 3339 `Z`).
- `shell/src/store/merge.rt`: `source_with_waits` tracks SQLite `original_size IS NULL` rows (`null_orig_ids`) and normalizes `read.held.issues` against `held.issues` so DB-backed reads do not refuse nullable `original_size` rows as `UNSURE`.
- `shell/src/dbpath.rt`: propagated `null_orig_ids` through `SourceInfo` in `source_named_for` and `read_target_info_tomb`.
- `shell/src/dbread.rt`: `WritePlan.null_orig_size`, `entry_sync_equals`, `prepare_write`, depth-/string-aware `pub fn strip_null_orig_size`, `pub fn strip_null_orig_in_json`, `adjust_orig_size`, `plan_flush`.
- `shell/src/write.rt`: `back_up_at` (reject symlink, non-dir, unwritable `.br_history` cleanly).
- `shell/src/setup.rt`: `parse_yaml_seq` (inline block-mapping sequence items), `primary_beads_dir_from_git_file` (multi-line scan, `.beads`-only), `route_groups` (multi-route `show`), `jsonl_path` (exact `br` priority order), split `Policy.has_workflow_capacity` out of `has_workflow_other` so `updating` enforces `workflow.capacity` without tripping `RULED`, and `is_ruled` also validates `dbwrite::load_workflow_capacity()`.
- `shell/src/saidlist.rt`: wired `list_text_with_statuses`, `list_csv_with_statuses`, and `list_with_statuses` across CSV, rich TTY, plain TTY, and plain text modes.
- `shell/src/saidshow.rt`: multi-route `show` support (text/JSON/TOON, input-order stitching, deduplicated `inherited_context`, `crate::splice_inherited_json`).
- `shell/src/auditing.rt`: `run_cap_mutate` calls `setup::apply_config_flags` and `setup::is_unloadable_db`.
- `shell/src/sqlwrite.rt`: added `apply_left_status_exemptions`, `collect_null_orig_size_ids`, and `restore_null_orig_size` (preserving SQLite `original_size IS NULL` across `apply_deferred_mutation_with_paths`, `apply_flushed_source_paths`, and `apply_left_status_exemptions`).
- `shell/src/dbwrite.rt`: `CapLimit`, `CapGroupDef`, `WorkflowCapacity`, `CapWarning`, `load_workflow_capacity` (+ helpers `validate_cap_weights`, `validate_cap_counting`, `validate_cap_exemptions`, `check_opt_map_nonempty`, `check_opt_seq_nonempty`, `validate_admission_require_below`, `validate_admission_rule`, `validate_cap_scopes`, `parse_status_capacities_map`, `parse_group_capacities_map`), `load_capacity_policy`, `evaluate_capacity`, `collect_departed_exemptions`, `wrap_update_warnings_json`, `resolve_db_issue_id`, `run_capacity_mutate` (auto-import + partial ID + `is_set_up_otherwise_db`).
- `shell/src/lib.rt`: `SourceInfo.null_orig_ids`, `opened_from`, `finished` (history-blocked DB-only fallback preserving `join-32`'s `apply_flushed_source_paths` when not deferred, also persisting when `!plan.null_orig_size.is_empty()`), `updating` (keeping `envkeys::update_inherited_suffix` alongside capacity enforcement, soft-warning JSON wrapping, and `left_status` persistence), `closing` (skip terminal/missing before `close_policy` gates; check `pol.has_workflow_capacity`; persist partial-close exit-3 mutations to `beads.db` via `apply_deferred_mutation` while leaving `issues.jsonl` untouched), `creating` (capacity enforcement), `run` (multi-route `show` updated for `join-32`'s 9-arg `source_named_for` and `SourceInfo.{has_unclosed_tomb, null_orig_ids, damaged}`; strip `null_orig_ids` on JSON reads).

### Rebase onto `join-32`
Resolved all 7 points in `REBASE.md` keeping both `join-32` (`32-tty-panels`, `42-env-keys`, `50-source-path`, etc.) and slice 52:
- `shell/src/lib.rt` (`finished`): preserved `join-32`'s `apply_flushed_source_paths` alongside slice 52's `!backed && !it.no_db` `apply_deferred_mutation` fallback (gated with `deferred` so deferred DB-only writes do not overwrite `beads.db` as flushed).
- `shell/src/lib.rt` (`updating`): kept `join-32`'s `envkeys::update_inherited_suffix` (which implements 2-space pretty JSON, transition-only check, and non-deduped multi-ID output), and restored `cap_warnings` JSON wrapping and `apply_left_status_exemptions` after `finished`.
- `shell/src/setup.rt` & `shell/src/lib.rt`: split `Policy.has_workflow_capacity` out of `has_workflow_other` so `42-env-keys`'s guard in `updating` continues refusing `gates`/`required_fields`/`transitions` while allowing `updating` to enforce `workflow.capacity`; updated multi-route `show` for `join-32`'s 9-arg `source_named_for` and extended `SourceInfo`.
- `shell/src/saidlist.rt`: wired `list_csv_with_statuses`, `list_text_with_statuses`, and `list_with_statuses` across CSV, rich TTY (`panels`), plain TTY, and non-TTY text modes when `!pol.statuses.is_empty()`.
- `shell/src/saidshow.rt`: qualified `crate::splice_inherited_json` in multi-route `show`.

### Slice 52 (`slices/52-review-setup/`)
- `prefix`, `try.py`, `cases.py`, `SPEC.md`, `DISCREPANCIES.md`, `differences.tsv`, `answered.txt`, `vectors.py`, `random.py`, `NOTES.md`.

---

## 5. OPEN

- None.

---

## 6. Gates (on `join-32`)

- `cases`: `220 captured, each 3 times with equal results; 21980 in all` / `220 cases of the slice; 153 are answered by br` (`[lane 52-review-setup wait: exit 0]`)
- `clauses`: `21980 cases, 21520 named by a clause` (0 warnings and 0 unnamed cases on `review_*`; exit 1 solely from pre-existing broad-wildcard warnings and unnamed cases in other `join-32` slices)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 38, "declarations": 2104, "not_admitted": 0, "left_to_the_build": [], "only_equations": 37, "stand_in_types": true, "seconds": 3.8, "project": null}` (`[lane 52-review-setup spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 52-review-setup wait: exit 0]`)
- `run`: `221 of 221 cases match the original (stderr not compared). 21759 others weren't asked` (`{"verdict": "PART", "passed": 221, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 221, "left_out": 21759, "stderr": false}`, `[lane 52-review-setup run: exit 0]`)
- `run-all`: `21950 of 21980 cases match the original (stderr not compared), and 21 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` (`{"verdict": "FAIL", "passed": 21950, "refused_as_agreed": 21, "failed": 9, "unclear": 0, "pending": 0, "cases": 21980, "left_out": 0, "stderr": false}`, `[lane 52-review-setup wait: exit 1]` — all 9 failures are the exact pre-existing `join-32` failures noted by the joiner and already fixed for `join-33`: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`; 0 other failures)
- `dbafter review_`: `{"cases": 130, "equal": 121, "differ": 9, "by_place": [["status 7 and 4", 9]]}` (`[lane 52-review-setup dbafter: exit 0]`; all 9 former read-after-write diffs — 3 `show`, 3 `config list`, 2 `show a-1`, 1 `list --json` — are fixed and now equal; all 9 remaining entries are `status 7 and 4` where `oracle_db.py` maps `br`'s exit 4 to 7 while running the port without `oracle_port.py`'s mapping, tracked by slice 77; see Section 2b for all 18 cases)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 810, "7": 134, "3": 56}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`[lane 52-review-setup wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 784, "3": 71, "7": 145}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`[lane 52-review-setup wait: exit 0]`)
