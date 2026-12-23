# S48: slice 29 (`list`, `search`, `ready`, `blocked`, `count`, `stale` filters across text, CSV, TOON, and JSON).
# Every case name starts with `filt_`.

F = jsonl(
    issue("a-1", title="Alpha bug foo", priority=1, issue_type="bug", assignee="bob", labels=["x", "y"],
          description="desc \u0130\u212a\u017f foo", notes="note \u212a bar", due_at="2026-01-01T00:00:00Z",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-03T03:04:05Z"),
    issue("a-1.1", title="Child task", priority=2, issue_type="task", assignee="ann", labels=["x"],
          description="child desc", notes="child note",
          dependencies=[dep("a-1.1", "a-1", kind="parent-child")],
          created_at="2026-01-04T03:04:05Z", updated_at="2026-01-05T03:04:05Z"),
    issue("a-1.1.1", title="Grandchild feat", priority=3, issue_type="feature", assignee="ann", labels=["y"],
          dependencies=[dep("a-1.1.1", "a-1.1", kind="parent-child")],
          created_at="2026-01-06T03:04:05Z", updated_at="2026-01-07T03:04:05Z"),
    issue("a-2", title="Beta feat \u00e9 foo", priority=0, issue_type="feature", assignee="", labels=["y"],
          status="deferred", defer_until="2027-01-01T00:00:00Z", due_at="2026-09-21T14:13:20.1Z",
          created_at="2026-01-08T03:04:05Z", updated_at="2026-01-09T03:04:05Z"),
    issue("a-3", title="Gamma blocked", priority=2, issue_type="bug", labels=["x", "z"],
          dependencies=[dep("a-3", "a-1", kind="blocks")],
          created_at="2026-01-10T03:04:05Z", updated_at="2026-01-11T03:04:05Z"),
    issue("a-4", title="Delta closed foo", priority=1, issue_type="bug", assignee="bob", labels=["x"],
          status="closed", closed_at="2026-02-01T00:00:00Z",
          created_at="2026-01-12T03:04:05Z", updated_at="2026-01-13T03:04:05Z"),
    issue("a-5", title="Epsilon blocked two", priority=3, issue_type="task", labels=["x"],
          dependencies=[dep("a-5", "a-1", kind="blocks")],
          created_at="2026-01-14T03:04:05Z", updated_at="2026-01-15T03:04:05Z"),
    issue("a-6", title="Zeta open foo", priority=4, issue_type="task", assignee="\u00e9", labels=["tag"],
          created_at="2026-01-16T03:04:05Z", updated_at="2026-01-17T03:04:05Z"),
)

ONLY_CLOSED = jsonl(issue("a-1", status="closed", closed_at=T))
ONLY_DEFERRED = jsonl(issue("a-1", status="deferred", defer_until="2027-01-01T00:00:00Z"))
LONG_BLOCK = jsonl(
    issue("a-1", title="Blocker " + "b" * 60),
    issue("a-2", title="Blocked " + "x" * 70, priority=1, issue_type="bug", labels=["x"],
          dependencies=[dep("a-2", "a-1", kind="blocks")]),
    issue("a-3", title="Wide " + "\u00e9" * 70, priority=2, issue_type="task", labels=["y"],
          dependencies=[dep("a-3", "a-1", kind="blocks")]),
)

# ---- 1. `list` text, CSV, TOON, and env JSON with every filter, sort, offset, and fields option
case("filt_list_asn_txt", F, ["list", "--assignee", "bob"])
case("filt_list_asn_miss_txt", F, ["list", "--assignee", "nobody"])
case("filt_list_asn_empty_txt", F, ["list", "--assignee", ""])
case("filt_list_asn_utf8_txt", F, ["list", "--assignee", "\u00e9"])
case("filt_list_unasn_txt", F, ["list", "--unassigned"])
case("filt_list_id_txt", F, ["list", "--id", "a-1", "--id", "a-6"])
case("filt_list_id_miss_txt", F, ["list", "--id", "a-99"])
case("filt_list_id_utf8_txt", F, ["list", "--id", "a-\u00e9"])
case("filt_list_lbl_and_txt", F, ["list", "-l", "x", "-l", "y"])
case("filt_list_lbl_utf8_txt", F, ["list", "-l", "\u00e9"])
case("filt_list_lany_txt", F, ["list", "--label-any", "z", "--label-any", "tag"])
case("filt_list_lany_utf8_txt", F, ["list", "--label-any", "\u00e9"])
case("filt_list_exlbl_txt", F, ["list", "--exclude-label", "x", "--exclude-label", "y"])
case("filt_list_exlbl_utf8_txt", F, ["list", "--exclude-label", "\u00e9"])
case("filt_list_prio_range_txt", F, ["list", "-p", "0-1", "-p", "P4"])
case("filt_list_prio_empty_txt", F, ["list", "-p", ""])
case("filt_list_prio_bad_txt", F, ["list", "-p", "9"])
case("filt_list_pmin_max_txt", F, ["list", "--priority-min", "1", "--priority-max", "2"])
case("filt_list_pmin_bad_txt", F, ["list", "--priority-min", "5"])
case("filt_list_title_ci_txt", F, ["list", "--title-contains", "BETA"])
case("filt_list_title_utf8_txt", F, ["list", "--title-contains", "\u00e9"])
case("filt_list_title_empty_txt", F, ["list", "--title-contains", ""])
case("filt_list_desc_txt", F, ["list", "--desc-contains", "ik"])
case("filt_list_desc_empty_txt", F, ["list", "--desc-contains", ""])
case("filt_list_notes_txt", F, ["list", "--notes-contains", "k bar"])
case("filt_list_def_txt", F, ["list", "--deferred"])
case("filt_list_over_txt", F, ["list", "--overdue"])
case("filt_list_over_clock_txt", F, ["@clock=1790000000.5", "list", "--overdue", "--deferred"])
case("filt_list_combo_txt", F, ["list", "--assignee", "bob", "-l", "x", "-p", "1", "--all", "--limit", "1"])
case("filt_list_sort_title_rev_txt", F, ["list", "--sort", "title", "-r", "--offset", "1", "--limit", "3"])
case("filt_list_sort_created_txt", F, ["list", "--sort", "created_at", "--limit", "2"])
case("filt_list_sort_updated_txt", F, ["list", "--sort", "updated", "-r", "--limit", "2"])
case("filt_list_sort_bad_txt", F, ["list", "--sort", "bogus"])
case("filt_list_long_asn_txt", F, ["list", "--assignee", "bob", "--long"])
case("filt_list_pretty_prio_txt", F, ["list", "-p", "1", "--pretty"])
case("filt_list_pretty_long_txt", F, ["list", "-p", "1", "--pretty", "--long"])
case("filt_list_tree_asn_txt", F, ["list", "--assignee", "ann", "--tree"])
case("filt_list_txt_ign_fields", F, ["list", "--assignee", "bob", "--fields", "bogus"])
case("filt_list_quiet_asn_txt", F, ["list", "--assignee", "bob", "-q"])
case("filt_list_quiet_bad_prio", F, ["list", "-p", "9", "-q"])
case("filt_list_nodb_asn_txt", F, ["list", "--assignee", "bob", "--no-db"])
case("filt_list_db_clean_asn_txt", stored("clean", F), ["@bundle", "list", "--assignee", "bob"])
case("filt_list_csv_filt", F, ["list", "--assignee", "bob", "--all", "--sort", "title", "--format", "csv", "--fields", "id,title,assignee"])
case("filt_list_csv_off_lim", F, ["list", "--sort", "title", "--offset", "1", "--limit", "2", "--format", "csv"])
case("filt_list_csv_quiet", F, ["list", "--assignee", "bob", "--format", "csv", "-q"])
case("filt_list_env_csv_filt", F, ["@BR_OUTPUT_FORMAT=csv", "list", "--assignee", "bob"])
case("filt_list_toon_asn", F, ["list", "--assignee", "bob", "--format", "toon"])
case("filt_list_toon_asn_stats", F, ["list", "--assignee", "bob", "--format", "toon", "--stats"])
case("filt_list_toon_fields", F, ["list", "--fields", "id,title", "--format", "toon"])
case("filt_list_toon_fields_bad", F, ["list", "--fields", "bogus", "--format", "toon"])
case("filt_list_toon_quiet_fmt", F, ["list", "--assignee", "bob", "--format", "toon", "-q"])
case("filt_list_env_toon_asn", F, ["@BR_OUTPUT_FORMAT=toon", "list", "--assignee", "bob"])
case("filt_list_env_toon_quiet", F, ["@BR_OUTPUT_FORMAT=toon", "list", "--assignee", "bob", "-q"])
case("filt_list_env_toon_txt_fmt", F, ["@BR_OUTPUT_FORMAT=toon", "list", "--assignee", "bob", "--format", "text"])
case("filt_list_env_json_asn", F, ["@BR_OUTPUT_FORMAT=json", "list", "--assignee", "bob"])
case("filt_list_env_json_beats_txt", F, ["@BR_OUTPUT_FORMAT=json", "list", "--assignee", "bob", "--format", "text"])
case("filt_list_env_json_quiet", F, ["@BR_OUTPUT_FORMAT=json", "list", "--assignee", "bob", "-q"])
case("filt_list_toon_def_fields", F, ["@TOON_DEFAULT_FORMAT=json", "list", "--fields", "id,priority"])
case("filt_list_tty_asn", F, ["@tty", "list", "--assignee", "bob"])
case("filt_list_tty_csv_asn", F, ["@tty", "list", "--assignee", "bob", "--format", "csv"])
case("filt_list_tty_toon_asn", F, ["@tty", "list", "--assignee", "bob", "--format", "toon"])
case("filt_list_desc_wide_txt", F, ["list", "--desc-contains", "\u00e9"])
case("filt_list_bad_line_txt", ONE + "{\n", ["list", "--assignee", "bob"])

# ---- 2. `search` text, CSV, TOON, and env JSON with every filter, sort, offset, and fields option
case("filt_search_status_txt", F, ["search", "foo", "--status", "open"])
case("filt_search_status_all_txt", F, ["search", "foo", "--status", "all"])
case("filt_search_status_closed_txt", F, ["search", "foo", "--status", "closed"])
case("filt_search_status_rep_txt", F, ["search", "foo", "-s", "open", "-s", "deferred"])
case("filt_search_type_txt", F, ["search", "foo", "-t", "bug"])
case("filt_search_type_rep_txt", F, ["search", "foo", "-t", "bug", "-t", "task"])
case("filt_search_lbl_and_txt", F, ["search", "foo", "-l", "x", "-l", "y"])
case("filt_search_lany_txt", F, ["search", "foo", "--label-any", "y", "--label-any", "tag"])
case("filt_search_exlbl_txt", F, ["search", "foo", "--exclude-label", "x"])
case("filt_search_asn_txt", F, ["search", "foo", "--assignee", "bob"])
case("filt_search_asn_utf8_txt", F, ["search", "foo", "--assignee", "\u00e9"])
case("filt_search_unasn_txt", F, ["search", "foo", "--unassigned"])
case("filt_search_prio_txt", F, ["search", "foo", "-p", "0-1"])
case("filt_search_pmin_max_txt", F, ["search", "foo", "--priority-min", "1", "--priority-max", "4"])
case("filt_search_id_txt", F, ["search", "foo", "--id", "a-1", "--id", "a-6"])
case("filt_search_title_c_txt", F, ["search", "foo", "--title-contains", "ZETA"])
case("filt_search_desc_c_txt", F, ["search", "foo", "--desc-contains", "s foo"])
case("filt_search_notes_c_txt", F, ["search", "foo", "--notes-contains", "k bar"])
case("filt_search_def_txt", F, ["search", "foo", "--deferred"])
case("filt_search_over_txt", F, ["search", "foo", "--overdue"])
case("filt_search_sort_rev_txt", F, ["search", "foo", "--sort", "title", "-r"])
case("filt_search_off1_lim1_txt", F, ["search", "foo", "--offset", "1", "--limit", "1"])
case("filt_search_off10_lim1_txt", F, ["search", "foo", "--offset", "10", "--limit", "1"])
case("filt_search_lim0_txt", F, ["search", "foo", "-s", "open", "--limit", "0"])
case("filt_search_quiet_txt", F, ["search", "foo", "-s", "open", "-q"])
case("filt_search_nodb_txt", F, ["search", "foo", "-s", "open", "--no-db"])
case("filt_search_csv_filt", F, ["search", "foo", "-s", "open", "--sort", "title", "--offset", "1", "--format", "csv", "--fields", "id,status"])
case("filt_search_toon_filt", F, ["search", "foo", "-s", "open", "--format", "toon"])
case("filt_search_toon_fields", F, ["search", "foo", "--fields", "id,title", "--format", "toon"])
case("filt_search_toon_fields_bad", F, ["search", "foo", "--fields", "bad", "--format", "toon"])
case("filt_search_env_json", F, ["@BR_OUTPUT_FORMAT=json", "search", "foo", "-s", "open"])
case("filt_search_status_wide_txt", F, ["search", "foo", "-s", "\u00e9"])
case("filt_search_tty_status", F, ["@tty", "search", "foo", "-s", "open"])

# ---- 3. `ready` text, TOON, and env JSON with every filter, parent/epic, brief, and empty-message rule
case("filt_ready_asn_txt", F, ["ready", "--assignee", "bob"])
case("filt_ready_asn_bare_txt", F, ["@BD_ACTOR=bob", "ready", "--assignee"])
case("filt_ready_asn_utf8_txt", F, ["ready", "--assignee", "\u00e9"])
case("filt_ready_unasn_txt", F, ["ready", "--unassigned"])
case("filt_ready_lbl_and_txt", F, ["ready", "-l", "x", "-l", "y"])
case("filt_ready_lany_txt", F, ["ready", "--label-any", "x", "--label-any", "tag"])
case("filt_ready_exlbl_txt", F, ["ready", "--exclude-label", "x"])
case("filt_ready_type_txt", F, ["ready", "-t", "bug", "-t", "task"])
case("filt_ready_prio_txt", F, ["ready", "-p", "1-2"])
case("filt_ready_prio_bad_txt", F, ["ready", "-p", "9"])
case("filt_ready_parent_txt", F, ["ready", "--parent", "a-1"])
case("filt_ready_parent_rec_txt", F, ["ready", "--parent", "a-1", "-r"])
case("filt_ready_epic_txt", F, ["ready", "--epic", "A-1"])
case("filt_ready_parent_miss_txt", F, ["ready", "--parent", "a-99"])
case("filt_ready_brief_txt", F, ["ready", "--brief"])
case("filt_ready_combo_lim_txt", F, ["ready", "--parent", "a-1", "-r", "--assignee", "ann", "--limit", "1"])
case("filt_ready_empty_filt_txt", F, ["ready", "--assignee", "nobody"])
case("filt_ready_empty_closed_txt", ONLY_CLOSED, ["ready", "--assignee", "nobody"])
case("filt_ready_empty_prio_empty_txt", ONLY_DEFERRED, ["ready", "-p", ""])
case("filt_ready_empty_brief_txt", ONLY_DEFERRED, ["ready", "--brief"])
case("filt_ready_quiet_txt", F, ["ready", "--assignee", "bob", "-q"])
case("filt_ready_nodb_txt", F, ["ready", "--parent", "a-1", "--no-db"])
case("filt_ready_env_csv_txt", F, ["@BR_OUTPUT_FORMAT=csv", "ready", "--assignee", "bob"])
case("filt_ready_toon_parent", F, ["ready", "--parent", "a-1", "--format", "toon"])
case("filt_ready_toon_brief", F, ["ready", "--brief", "--format", "toon"])
case("filt_ready_robot_parent", F, ["ready", "--parent", "a-1", "--robot"])
case("filt_ready_env_json_asn", F, ["@BR_OUTPUT_FORMAT=json", "ready", "--assignee", "bob"])
case("filt_ready_parent_part_txt", jsonl(issue("a-xyz")), ["ready", "--parent", "xyz"])
case("filt_ready_tty_asn", F, ["@tty", "ready", "--assignee", "bob"])

# ---- 4. `blocked` text, TOON, and env JSON with every filter, detailed, wrap, and short-circuit rule
case("filt_blocked_type_txt", F, ["blocked", "-t", "bug"])
case("filt_blocked_type_rep_txt", F, ["blocked", "-t", "bug", "-t", "task"])
case("filt_blocked_prio_txt", F, ["blocked", "-p", "2"])
case("filt_blocked_prio_empty_txt", F, ["blocked", "-p", ""])
case("filt_blocked_prio_bad_txt", F, ["blocked", "-p", "9"])
case("filt_blocked_lbl_and_txt", F, ["blocked", "-l", "x", "-l", "z"])
case("filt_blocked_lbl_miss_txt", F, ["blocked", "-l", "nope"])
case("filt_blocked_lim1_txt", F, ["blocked", "-l", "x", "--limit", "1"])
case("filt_blocked_det_txt", F, ["blocked", "-t", "bug", "--detailed"])
case("filt_blocked_wrap_txt", LONG_BLOCK, ["blocked", "-t", "bug", "--detailed", "--wrap"])
case("filt_blocked_wrap_wide_txt", LONG_BLOCK, ["blocked", "-t", "task", "--wrap"])
case("filt_blocked_noblock_badp_txt", ONE, ["blocked", "-p", "9"])
case("filt_blocked_noblock_badp_toon", ONE, ["blocked", "-p", "9", "--format", "toon"])
case("filt_blocked_quiet_txt", F, ["blocked", "-t", "bug", "-q"])
case("filt_blocked_nodb_txt", F, ["blocked", "-t", "bug", "--no-db"])
case("filt_blocked_toon_type", F, ["blocked", "-t", "bug", "--format", "toon"])
case("filt_blocked_robot_type", F, ["blocked", "-t", "bug", "--robot"])
case("filt_blocked_env_json_type", F, ["@BR_OUTPUT_FORMAT=json", "blocked", "-t", "bug"])
case("filt_blocked_tty_type", F, ["@tty", "blocked", "-t", "bug"])

# ---- 5. `count` and `stale` filter coverage spot-checks (JSON + text)
case("filt_count_combo_txt", F, ["count", "--assignee", "bob", "--include-closed", "--status", "open,closed", "--priority", "1"])
case("filt_count_combo_json", F, ["count", "--assignee", "\u00e9", "--title-contains", "ZETA", "--exclude-label", "x", "--json"])
case("filt_stale_status_txt", F, ["stale", "--days", "10", "--status", "open,deferred"])
case("filt_stale_status_json", F, ["stale", "--days", "10", "--status", "open", "--json"])
