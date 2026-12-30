
## S30. `coordination status`, `scheduler`, `capacity`, `audit`

Reads use the same text as `list` (S13.3); `coordination status` and `scheduler` also validate the blocked cache (`store::Use::Ready`).
`capacity exemptions`, `audit log`, and `audit summary` also read `beads.db`'s auxiliary tables (`capacity_exemptions`,
`capacity_exemption_history`, `events`) when present without `--no-db`.

- **S30.1** `coordination status` (`coord status`) selects non-template, non-wisp issues whose status is `in_progress`, or whose trimmed
  `assignee` is non-empty and whose status is not `closed`, `tombstone`, `deferred`, or `pinned` (a `pinned: true` flag with status `open`
  still counts). Claims are ordered by `updated_at` descending (including nanoseconds), then `id` ascending. Workspace counts give non-template
  totals for `open`, `in_progress`, `deferred`, `closed`, ready issues (`is_ready` with `database_second`), and all issues with any blocker
  in this tracker (`local_blockers`: a link to another project counts for neither, S114.5). Relations match S4.9 (`dependency_count`, `dependent_count`); `latest_comments` returns up to `--comments` (default 2)
  newest comments (`created_at` descending, then `id` descending).
  Cases: swarmed_coord_json, swarmed_coord_text, swarmed_coord_json_empty, swarmed_coord_text_empty, swarmed_coord_json_one,
  swarmed_coord_text_one, swarmed_coord_json_one_claim, swarmed_coord_text_one_claim, swarmed_coord_json_workspace,
  swarmed_coord_text_workspace, swarmed_coord_json_subsec, swarmed_coord_text_subsec, swarmed_coord_comments_0, swarmed_coord_comments_1,
  swarmed_coord_comments_tie
- **S30.2** Each claim's `updated_age_minutes` is `max(0, trunc((now - updated_at) / 60s))`. Owner-kind thresholds are 120m/480m for
  `swarm-agent` (default) and 1440m/4320m for `human` and `unknown`. Blank trimmed assignees classify as `unassigned`/`observe`; ages below
  the stale threshold classify as `fresh`/`observe`; otherwise active reservation yields `blocked_by_active_reservation`/`leave_active`,
  no snapshot yields `no_mail_snapshot`/`inspect_mail`, and no/expired reservation yields `stale_candidate` or `abandoned_likely` with
  `reclaim_candidate` (`swarm-agent`, emitting two shell-quoted `suggested_commands`) or `ask_owner` (`human`/`unknown`, setting
  `required_human_confirmation`). Timestamps in `evidence_summary` and text `agent.last_active` format UTC as `YYYY-MM-DD HH:MM:SS[.fff...] UTC`.
  Cases: swarmed_coord_json_thresh_swarm, swarmed_coord_text_thresh_swarm, swarmed_coord_json_thresh_human,
  swarmed_coord_text_thresh_human, swarmed_coord_json_thresh_unknown, swarmed_coord_text_thresh_unknown,
  swarmed_coord_json_clock_frac, swarmed_coord_text_clock_frac
- **S30.3** `--reservations PATH` and `--agents PATH` (read relative to the working directory before `-q` returns) accept empty/whitespace
  files, JSON arrays, wrapper objects (`reservations` / `agents`), single objects, or JSONL streams; missing or malformed files fail with
  status 7. Agent rows match trimmed ASCII-lowercased `assignee` (last wins) and force that claim's `owner_kind` to `swarm_agent`.
  Reservation rows match on `holder_matches_assignee` (trimmed ASCII case-insensitive), `issue_id` (`reason` contains id or `thread_id`
  equals id), or `comment_path` (trimmed non-empty `path_pattern` contained in the latest `max(--comments, 1)` comments). The first active
  match (`released_ts` absent and `expires_ts > now`) wins over the first expired match, else `no_reservation`.
  Cases: swarmed_coord_json_res_active, swarmed_coord_text_res_active, swarmed_coord_json_res_expired, swarmed_coord_text_res_expired,
  swarmed_coord_res_single, swarmed_coord_res_jsonl_c0, swarmed_coord_res_empty_file, swarmed_coord_res_in_sub, swarmed_coord_res_missing,
  swarmed_coord_res_missing_q, swarmed_coord_res_bad_json, swarmed_coord_res_bad_row, swarmed_coord_res_scalar,
  swarmed_coord_agents_missing, swarmed_coord_agents_bad
- **S30.4** `coordination status` prints JSON for `--json`, `--robot`, `--format json`, or `BR_OUTPUT_FORMAT=json` (unless `-q` without
  explicit JSON); `-q` suppresses text and env-selected formats. Plain text is printed without colors (also on a terminal), sanitizing
  inline control characters and truncating titles to 72 columns and the newest comment to 96 columns. DISC-054 refuses TOON; DISC-110
  refuses text truncation of >72-byte titles or >96-byte latest comments containing unclassified non-ASCII characters.
  Cases: swarmed_coord_json_no_db, swarmed_coord_text_no_db, swarmed_coord_json_quiet, swarmed_coord_text_quiet,
  swarmed_coord_json_bad_line, swarmed_coord_text_bad_line, swarmed_coord_json_dirty_db, swarmed_coord_text_dirty_db,
  swarmed_coord_alias_robot, swarmed_coord_format_json, swarmed_coord_format_text, swarmed_coord_format_text_json,
  swarmed_coord_stats_json, swarmed_coord_quiet_robot, swarmed_coord_quiet_fmt_json, swarmed_coord_env_json, swarmed_coord_env_json_q,
  swarmed_coord_env_toon_q, swarmed_coord_env_toon_fmt_text, swarmed_coord_tty, swarmed_coord_format_toon, swarmed_coord_env_toon,
  swarmed_coord_env_toon_default, swarmed_coord_toon_stats, swarmed_coord_text_trunc, swarmed_coord_text_trunc_unclassified,
  swarmed_coord_no_tracker, swarmed_coord_cli_bad_owner, swarmed_coord_cli_word, swarmed_coord_cli_no_sub
- **S30.5** `scheduler` (`schedule`) takes ready issues in priority order (`priority ASC, created_at ASC, id ASC`), capped at
  `--candidate-limit` (default 512; 0 is unlimited, serialized as `null`). `--stale-claim-hours` (default 2) rejects negative values even
  with `-q` and multiplies saturatingly by 60 (and abandoned by 4). Each candidate scores `(4 - clamp(priority, 0, 4)) * 10`,
  `min(dependent_count * 3, 30)`, `+4` if assigned and age >= stale threshold else `0`, fairness (`+3` unassigned, `+1` stale assigned,
  `-2` fresh assigned), and `max(1, 6 / candidate_count_in_domain)` where domain is the first sorted label or `type:<issue_type>`. Sorted
  by `score DESC, fallback_rank ASC`, then truncated to `--limit` (default 0 = unlimited).
  Cases: swarmed_sched_json, swarmed_sched_text, swarmed_sched_json_empty, swarmed_sched_text_empty, swarmed_sched_json_one,
  swarmed_sched_text_one, swarmed_sched_json_limit, swarmed_sched_text_limit, swarmed_sched_cand_0, swarmed_sched_hours_0,
  swarmed_sched_hours_max, swarmed_sched_hours_neg, swarmed_sched_hours_neg_q, swarmed_sched_hours_neg_sep, swarmed_sched_many_deps,
  swarmed_sched_domains, swarmed_sched_json_clock_frac, swarmed_sched_text_clock_frac
- **S30.6** `scheduler` prints JSON or plain text (also on a terminal) with the same format and `-q` precedence as `coordination status`,
  refusing TOON (DISC-054).
  Cases: swarmed_sched_json_no_db, swarmed_sched_text_no_db, swarmed_sched_json_quiet, swarmed_sched_text_quiet,
  swarmed_sched_json_bad_line, swarmed_sched_text_bad_line, swarmed_sched_json_dirty_db, swarmed_sched_text_dirty_db,
  swarmed_sched_alias_robot, swarmed_sched_format_json, swarmed_sched_format_text, swarmed_sched_env_json, swarmed_sched_env_json_q,
  swarmed_sched_env_toon_q, swarmed_sched_tty, swarmed_sched_format_toon, swarmed_sched_env_toon, swarmed_sched_cli_word
- **S30.7** `capacity exemptions [ID] [--history] [--robot]` reads `capacity_exemptions` (ordered by `issue_id`, `capacity_kind`,
  `capacity_name`) and optionally `capacity_exemption_history` (ordered by `id`) from `beads.db` (empty without a database or with
  `--no-db`). An optional `ID` is resolved case-insensitively as a whole issue id. Each exemption's `state` is `ended_action` if present,
  else `expired` if `expires_at` is absent-parseable or `<= now`, else `active`. Refuses TOON and terminal rich output (DISC-054).
  Cases: swarmed_cap_list_json_empty, swarmed_cap_list_text_empty, swarmed_cap_list_json_id, swarmed_cap_list_text_id,
  swarmed_cap_list_json_id_hist, swarmed_cap_list_text_id_hist, swarmed_cap_list_json_rich, swarmed_cap_list_text_rich,
  swarmed_cap_list_json_rich_hist, swarmed_cap_list_text_rich_hist, swarmed_cap_list_json_rich_other_id,
  swarmed_cap_list_text_rich_other_id, swarmed_cap_list_json_no_db, swarmed_cap_list_text_no_db, swarmed_cap_list_json_quiet,
  swarmed_cap_list_text_quiet, swarmed_cap_list_robot, swarmed_cap_list_robot_q, swarmed_cap_list_upper_id, swarmed_cap_list_missing_id,
  swarmed_cap_list_env_json, swarmed_cap_list_toon, swarmed_cap_list_tty
- **S30.8** `capacity exempt`, `capacity renew`, and `capacity revoke` validate CLI flags (`--status` vs `--group`, required `--provider`
  and `--reason`), `--expires` (checking local-time dates and keywords against UTC, DISC-068), and leave the workspace, database, and
  (without `--no-db`) JSONL locks on refusal. Writes to SQLite's capacity tables require `.beads/policy.yaml` and database mutation, so
  they are refused (DISC-055).
  Cases: swarmed_cap_exempt_no_policy, swarmed_cap_exempt_no_db, swarmed_cap_exempt_no_flag, swarmed_cap_exempt_bad_exp,
  swarmed_cap_exempt_exp_rel, swarmed_cap_exempt_exp_date, swarmed_cap_exempt_exp_kw, swarmed_cap_exempt_policy,
  swarmed_cap_exempt_policy_text, swarmed_cap_renew_no_policy, swarmed_cap_renew_bad_exp, swarmed_cap_revoke_no_policy,
  swarmed_cap_cli_conflict, swarmed_cap_cli_no_provider, swarmed_cap_cli_no_sub
- **S30.9** `audit log ID` resolves `ID` (with `routes.jsonl` refusal, S13) and reads `events` for that issue from `beads.db` (empty
  without a database or with `--no-db`), sorted by `created_at DESC, id DESC`. Prints JSON (`issue_id`, `events`) or plain text
  (`Audit Log: <id>`, 40 dashes, `YYYY-MM-DD HH:MM  @{:<10}  <type>`, value diffs, comment, attribution) or nothing with `-q`. Refuses
  TOON and terminal rich panels (DISC-054).
  Cases: swarmed_alog_json_empty, swarmed_alog_text_empty, swarmed_alog_json_dirty, swarmed_alog_text_dirty, swarmed_alog_json_rich,
  swarmed_alog_text_rich, swarmed_alog_json_lived, swarmed_alog_text_lived, swarmed_alog_json_closed, swarmed_alog_text_closed,
  swarmed_alog_json_no_db, swarmed_alog_text_no_db, swarmed_alog_json_quiet, swarmed_alog_text_quiet,
  swarmed_alog_upper, swarmed_alog_missing, swarmed_alog_env_json, swarmed_alog_toon, swarmed_alog_tty, swarmed_alog_cli_no_id
- **S30.10** `audit summary [--days N]` (default 30) reads `events` from `beads.db` (empty without a database or with `--no-db`), keeps
  rows with `created_at >= now - days * 86400`, counts `created`, `closed`, `commented`, and other (`updated`) per actor, and sorts actors
  by `total DESC`. Prints JSON or aligned plain text table, or nothing with `-q`. Refuses TOON and terminal rich panels (DISC-054), and
  refuses tied actor totals whose order varies with `br`'s `HashMap` seed (DISC-056).
  Cases: swarmed_asum_json_empty, swarmed_asum_text_empty, swarmed_asum_json_dirty, swarmed_asum_text_dirty, swarmed_asum_json_lived,
  swarmed_asum_text_lived, swarmed_asum_json_closed, swarmed_asum_text_closed, swarmed_asum_json_days0,
  swarmed_asum_text_days0, swarmed_asum_json_days7, swarmed_asum_text_days7, swarmed_asum_json_no_db, swarmed_asum_text_no_db,
  swarmed_asum_json_quiet, swarmed_asum_text_quiet, swarmed_asum_env_json, swarmed_asum_toon, swarmed_asum_tty, swarmed_asum_cli_bad_days
- **S30.11** `audit record` takes workspace and database locks. With `--stdin` and a non-empty `"id"`, it trims `kind`, overrides `actor`
  with the resolved actor, fills missing `created_at` from the clock, appends a compact JSON line to `.beads/interactions.jsonl`, and
  prints `{"id", "kind"}` (JSON) or `<id>` (text, plain even on a terminal; silent with `-q`). Refuses TOON (DISC-054) and refuses calls
  that omit `"id"` because `br`'s `new_audit_id()` hashes `std::process::id()` (DISC-056).
  Cases: swarmed_arec_json_min, swarmed_arec_text_min, swarmed_arec_json_full, swarmed_arec_text_full, swarmed_arec_json_no_db,
  swarmed_arec_text_no_db, swarmed_arec_json_quiet, swarmed_arec_text_quiet, swarmed_arec_json_clock_frac, swarmed_arec_text_clock_frac,
  swarmed_arec_actor_env, swarmed_arec_actor_cli, swarmed_arec_append, swarmed_arec_nulls_unknown, swarmed_arec_env_json,
  swarmed_arec_toon, swarmed_arec_err_no_kind, swarmed_arec_err_blank_kind, swarmed_arec_err_empty_stdin, swarmed_arec_err_bad_stdin,
  swarmed_arec_err_stdin_blank_kind, swarmed_arec_err_no_db, swarmed_arec_cli_bad_exit
- **S30.12** `audit coordination --stdin [--command CMD]` parses a coordination status JSON object/array or JSONL stream, validates every
  claim's required fields, and computes `snapshot_hash` as the SHA-256 hex digest of the compact JSON array with recursively sorted object
  keys. When there are 0 claims it prints `{"recorded":0,"snapshot_hash":...,"ids":[]}` or `recorded 0 coordination audit entries` (silent
  with `-q`). Refuses TOON (DISC-054) and refuses non-empty valid claims because `br` mints PID-hashed IDs (DISC-056).
  Cases: swarmed_acoord_json_empty, swarmed_acoord_text_empty, swarmed_acoord_json_array, swarmed_acoord_text_array,
  swarmed_acoord_json_jsonl, swarmed_acoord_text_jsonl, swarmed_acoord_json_quiet, swarmed_acoord_text_quiet, swarmed_acoord_norm1,
  swarmed_acoord_norm2, swarmed_acoord_no_db, swarmed_acoord_env_json, swarmed_acoord_toon, swarmed_acoord_err_no_stdin,
  swarmed_acoord_err_empty, swarmed_acoord_err_bad_json, swarmed_acoord_err_shape, swarmed_acoord_err_bad_claim
- **S30.13** `audit label ENTRY_ID --label LABEL [--reason REASON]` takes workspace and database locks, validates non-blank `--label` and
  `ENTRY_ID`, and checks `.beads/interactions.jsonl` for `ENTRY_ID`; missing/invalid calls fail with status 7 and the same locks as `br`.
  When `ENTRY_ID` exists, `br` mints a PID-hashed ID, so the port refuses (DISC-056); TOON is refused (DISC-054).
  Cases: swarmed_alabel_err_no_label, swarmed_alabel_err_blank_label, swarmed_alabel_err_blank_id, swarmed_alabel_err_no_file,
  swarmed_alabel_err_missing, swarmed_alabel_err_no_db, swarmed_alabel_cli_no_id, swarmed_audit_cli_no_sub
