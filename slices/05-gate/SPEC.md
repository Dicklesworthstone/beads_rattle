
## S25. `gate` and `epic`

`gate list` and `epic status` are reads from the same text as `list` (S13.3), with `gate list` also reading `gate_result_history` and
`gate_results` from `br`'s database. `epic close-eligible` writes as `close` does (S16), and `gate report` is refused. The definitions
are in `beads_rattle/specs/Gate.antt` and `beads_rattle/specs/Epic.antt`.

- **S25.1** `gate report` writes only to `br`'s SQLite database and `.beads/last-touched`, never to `issues.jsonl`. Wrong command-line
  use ends with status 2; valid invocations are refused with status 7 (DISC-043).
  Cases: gated_report_*
- **S25.2** `gate list ID` looks up a single issue by exact case-insensitive id (tombstones included, wisps excluded, missing id
  refused with status 7). Without `--no-db`, scoped history rows from `gate_result_history` for that issue are sorted by `id` ascending,
  and legacy rows from `gate_results` for that issue whose exact `(gate, provider)` pair does not appear in its history are sorted by
  `(gate, provider)` ascending in byte order. With `--no-db` or without a database (or on a replaced older schema), both lists are empty.
  An auto-import from a newer file updates `current_status` while keeping the database's gate rows. DISC-012: partial or padded id.
  Cases: gated_list_json, gated_list_robot, gated_list_no_db_json, gated_list_upper_json, gated_list_closed_json,
  gated_list_tombstone_json, gated_list_custom_status_json, gated_list_dotted_id_json, gated_list_missing_json,
  gated_list_missing_text, gated_list_empty_file_json, gated_list_wisp_json, gated_list_part_id_json, gated_list_padded_id_json,
  gated_list_bad_line_json, gated_list_bad_line_text, gated_list_no_id, gated_list_two_ids, gated_list_bad_opt,
  gated_list_rich_json, gated_list_rich_robot, gated_list_rich_no_db, gated_list_rich_other_json, gated_list_full_json,
  gated_list_legacy_only_json, gated_list_hist_only_json, gated_list_edge_json, gated_list_import_keeps_json, gated_list_dirty_json, gated_list_newer_json,
  gated_list_no_file_json, gated_list_old_schema_json, gated_list_no_tracker
- **S25.3** `gate list` with `--json` or `--robot` prints one JSON object with `issue_id`, `current_status`, `history`,
  `legacy_results`, and `gated_transitions` (always `[]`, since non-empty `.beads/policy.yaml` is refused under DISC-025). Optional
  `note` and `recorded_by` fields are omitted only when `NULL` (empty strings are printed). `-q` changes nothing with `--json` or `--robot`.
  Cases: gated_list_quiet_json, gated_list_quiet_robot, gated_list_toon_json, gated_list_toon_robot, gated_list_tty_json
- **S25.4** `gate list` without `--json` or `--robot` prints nothing with `-q`. Otherwise, if both lists are empty it prints
  `No gate results recorded for ID.`, and else `Scoped gate history for ID:`, each history line
  `  GATE [PROVIDER]: pass|fail (FROM -> TO, revision REV)` with ` — NOTE` if `note` is present, and if legacy results are non-empty,
  a warning on standard error followed by `  GATE [PROVIDER]: pass|fail (legacy, unscoped)` for each (without note). Control characters
  are written as in S14.13. Routes are ignored; non-empty `policy.yaml` is refused (DISC-025). DISC-044: TOON/JSON env format or rich
  terminal output.
  Cases: gated_list_text, gated_list_quiet, gated_list_no_db_text, gated_list_upper_text, gated_list_tombstone_text,
  gated_list_dotted_id_text, gated_list_rich_text, gated_list_rich_quiet, gated_list_full_text, gated_list_legacy_only_text,
  gated_list_hist_only_text, gated_list_edge_text, gated_list_toon_text, gated_list_toon_quiet, gated_list_env_json_text, gated_list_env_json_quiet,
  gated_list_toon_default_text, gated_list_tty_text, gated_list_tty_no_color, gated_list_tty_env_no_color, gated_list_tty_dumb,
  gated_list_tty_quiet, gated_list_policy_json, gated_list_routes_bad_json
- **S25.5** `epic status` lists non-wisp, non-template issues whose `issue_type` is `epic` (case-insensitive) and whose status is not
  terminal (`closed`, `done`, `tombstone`; `deferred` and custom statuses are included), ordered by priority ascending, creation time
  newest first, then id ascending. For each epic, `total_children` counts non-wisp, non-template issues with a `parent-child` dependency
  on it (once per child), and `closed_children` counts those whose status is terminal (`closed` or `tombstone`). Dotted children without
  a `parent-child` link and other dependency types do not count. `eligible_for_close` is true iff `total_children > 0` and
  `closed_children == total_children`. `--eligible-only` keeps only eligible epics.
  Cases: gated_epic_status_json, gated_epic_status_eligible_json, gated_epic_status_eligible_none_json, gated_epic_status_empty_json,
  gated_epic_status_no_epics_json, gated_epic_status_one_json, gated_epic_status_all_fields_json, gated_epic_status_rounding_json,
  gated_epic_status_no_db_json, gated_epic_status_bad_line_json, gated_epic_status_ties_json, gated_epic_status_shared_child_json,
  gated_epic_status_robot, gated_epic_status_word, gated_epic_no_sub, gated_epic_status_db_*
- **S25.6** `epic status --json` prints an array of `{epic, total_children, closed_children, eligible_for_close}` on one line, where
  `epic` has the issue fields of S5.5 without `labels`. `-q` changes nothing with `--json`.
  Cases: gated_epic_status_quiet_json, gated_epic_status_toon_json, gated_epic_status_tty_json
- **S25.7** `epic status` without `--json` prints nothing with `-q`, `No open epics found` when empty, and else for each epic
  `✓|○ ID TITLE`, `   Progress: CLOSED/TOTAL children closed (PCT%)` with `PCT = floor(min(CLOSED, TOTAL) * 100 / TOTAL)` (or 0 when
  `TOTAL == 0`), `   Eligible for closure` when eligible, and a blank line. Control characters are written as in S14.13. Routes are
  ignored; non-empty `policy.yaml` is refused (DISC-025). DISC-044: TOON/JSON env format or rich terminal output.
  Cases: gated_epic_status_text, gated_epic_status_eligible_text, gated_epic_status_eligible_none_text, gated_epic_status_empty_text,
  gated_epic_status_no_epics_text, gated_epic_status_one_text, gated_epic_status_all_fields_text, gated_epic_status_rounding_text,
  gated_epic_status_no_db_text, gated_epic_status_quiet_text, gated_epic_status_bad_line_text, gated_epic_status_toon_text,
  gated_epic_status_toon_quiet, gated_epic_status_env_json_text, gated_epic_status_env_json_quiet, gated_epic_status_tty_text,
  gated_epic_status_tty_no_color, gated_epic_status_tty_env_no_color, gated_epic_status_tty_dumb, gated_epic_status_tty_quiet,
  gated_epic_status_routes_bad_json, gated_epic_status_policy_json
- **S25.8** `epic close-eligible` finds all eligible epics as in S25.5. Without `--dry-run`, if none are eligible it writes nothing,
  ignores blank `--transition-comment` and `--no-db` beside wisps, and answers `{"closed":[],"count":0}` (JSON) or
  `No epics eligible for closure` (text). If one or more are eligible, it refuses atomically (status 7, nothing written) if any eligible
  epic has `created_at > now`, or if `--transition-comment` is blank/refused or the actor exceeds 200 bytes beside a comment. Blockers
  and open dotted children do not stop it. Beside a wisp with `--no-db`, it copies the file into history before failing (S12.11).
  Cases: gated_epic_close_none_json, gated_epic_close_none_text, gated_epic_close_none_quiet, gated_epic_close_empty_json,
  gated_epic_close_empty_text, gated_epic_close_comment_blank_json, gated_epic_close_comment_blank_none_json,
  gated_epic_close_comment_actor_long_json, gated_epic_close_actor_long_no_comment_json, gated_epic_close_blocked_json,
  gated_epic_close_dotted_json, gated_epic_close_nested_json, gated_epic_close_deferred_json, gated_epic_close_later_json,
  gated_epic_close_batch_one_later_json, gated_epic_close_wisp_no_db_json, gated_epic_close_wisp_none_no_db_json,
  gated_epic_close_bad_line_json, gated_epic_close_robot, gated_epic_close_word
- **S25.9** Each eligible epic is closed in `epic status` order: `status` becomes `closed`, `updated_at` and `closed_at` become `now`,
  `close_reason` becomes `All children completed`, `deleted_by` and `delete_reason` go only with `deleted_at` (S14.11), and
  `--transition-comment` appends a trimmed comment by the actor with sequential ids starting after the file's greatest comment id and a
  whole-second `created_at`. Lines are updated in place (or rewritten sorted by id with `--no-db`, S12.11); `.beads/last-touched` is
  never written. With `--json` it prints `{"closed":[...],"count":N}` (also with `-q`); without `--json`, `✓ Closed N epic(s)` and
  `  - ID` per epic (nothing with `-q`).
  Cases: gated_epic_close_json, gated_epic_close_text, gated_epic_close_quiet_json, gated_epic_close_quiet_text,
  gated_epic_close_no_db_json, gated_epic_close_no_db_text, gated_epic_close_comment_json, gated_epic_close_comment_text,
  gated_epic_close_comment_clock_json, gated_epic_close_actor_cfg_json, gated_epic_close_deleted_no_at_json,
  gated_epic_close_deleted_with_at_json, gated_epic_close_clock_json, gated_epic_close_last_touched_stays
- **S25.10** `epic close-eligible --dry-run` writes nothing, takes no locks with `--no-db`, allows `--no-auto-flush`, ignores blank
  `--transition-comment`, and prints the eligible epics as in S25.6 (`--json`) or `Would close N epic(s):` with `  - ID: TITLE` per
  epic (text; nothing with `-q`). Routes are ignored; non-empty `policy.yaml` is refused (DISC-025); non-dry-run `--no-auto-flush` is
  refused (DISC-019); non-dry-run beside a diverged database is refused (DISC-022); TOON/JSON env format or rich terminal output is
  refused (DISC-044).
  Cases: gated_epic_close_dry_json, gated_epic_close_dry_text, gated_epic_close_dry_quiet_json, gated_epic_close_dry_quiet_text,
  gated_epic_close_dry_none_json, gated_epic_close_dry_none_text, gated_epic_close_dry_no_db_json, gated_epic_close_dry_no_db_text,
  gated_epic_close_dry_no_flush_json, gated_epic_close_comment_blank_dry_json, gated_epic_close_wisp_dry_no_db_json,
  gated_epic_close_no_flush_*, gated_epic_close_db_*, gated_epic_close_toon_*, gated_epic_close_dry_toon_text,
  gated_epic_close_env_json_*, gated_epic_close_tty_*, gated_epic_close_dry_tty_text, gated_epic_close_none_tty_text,
  gated_epic_close_policy_json, gated_epic_close_routes_bad_json, gated_epic_close_no_file_json
