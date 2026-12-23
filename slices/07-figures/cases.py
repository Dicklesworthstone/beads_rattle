# S27: `stats`, `status`, `count`, `stale`.
import datetime as _dt

def _closed_h(id_, secs, c_ns="", cl_ns=""):
    base = _dt.datetime(2026, 1, 1, tzinfo=_dt.timezone.utc)
    end = base + _dt.timedelta(seconds=secs)
    c = f"2026-01-01T00:00:00{c_ns}Z"
    cl = end.strftime("%Y-%m-%dT%H:%M:%S") + cl_ns + "Z"
    return issue(id_, status="closed", created_at=c, updated_at=cl, closed_at=cl)

FIG_RICH = jsonl(
    issue("a-1", title='Quote "hi" café', status="open", priority=0, issue_type="bug", assignee="alice", labels=["ui", "p0"]),
    issue("a-2.1", title="In prog", status="in_progress", priority=1, issue_type="feature", assignee="bob", labels=["api"]),
    issue("a-3", title="Manual blocked", status="blocked", priority=2, issue_type="task", assignee="", labels=[]),
    issue("a-4", title="Deferred", status="deferred", priority=3, issue_type="chore", defer_until="2099-01-01T00:00:00Z"),
    issue("a-5", title="Draft", status="draft", priority=4, issue_type="docs"),
    issue("a-6", title="Closed explicit", status="closed", priority=2, issue_type="task",
          created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T05:00:00Z", closed_at="2026-01-01T05:00:00Z"),
    issue("a-7", title="Tombstone", status="tombstone", priority=2, issue_type="task", pinned=True, labels=["gone"],
          created_at="2026-01-01T00:00:00Z", updated_at="2026-01-02T00:00:00Z", closed_at="2026-01-02T00:00:00Z"),
    issue("a-8", title="Status pinned", status="pinned", priority=2, issue_type="task", pinned=True),
    issue("a-9", title="Flag pinned", status="open", priority=2, issue_type="task", pinned=True, assignee="a\tb\x1bc\u0085d"),
    issue("a-10", title="Template", status="open", priority=2, issue_type="task", is_template=True, labels=["tpl"]),
    issue("a-11", title="Wisp", status="open", priority=2, issue_type="task", ephemeral=True, labels=["wisp"]),
    issue("a-12", title="Custom", status="review", priority=2, issue_type="custom_kind", assignee="carol"),
    issue("a-13", title="Dep blocked", status="open", priority=2, issue_type="task", dependencies=[dep("a-13", "a-1")]),
    issue("a-14", title="Both blocked", status="blocked", priority=2, issue_type="task", dependencies=[dep("a-14", "a-1")]),
    issue("a-15", title="Closed no closed_at", status="closed", priority=2, issue_type="task",
          created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T03:00:00Z"),
)

# ---- S27.1-S27.4: stats and status summary, epics, defer, blockers, lead time, breakdowns

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"figure_stats_{how}", FIG_RICH, ["stats"] + words)
    case(f"figure_status_{how}", FIG_RICH, ["status"] + words)
    case(f"figure_stats_no_db_{how}", FIG_RICH, ["stats", "--no-db"] + words)
    case(f"figure_stats_empty_{how}", "", ["stats"] + words)
    case(f"figure_stats_one_{how}", ONE, ["stats"] + words)
    case(f"figure_stats_tombstone_only_{how}", jsonl(issue("a-1", status="tombstone", closed_at=T)), ["stats"] + words)
    case(f"figure_stats_bad_line_{how}", ONE + "{\n", ["stats"] + words)

FIG_EPICS = jsonl(
    issue("e-1", status="open", issue_type="epic"),
    issue("e-1.1", status="closed", closed_at=T, dependencies=[dep("e-1.1", "e-1", "parent-child")]),
    issue("e-1.2", status="tombstone", closed_at=T, dependencies=[dep("e-1.2", "e-1", "parent-child")]),
    issue("e-1.3", status="open", is_template=True, dependencies=[dep("e-1.3", "e-1", "parent-child")]),
    issue("e-2", status="open", issue_type="epic"),
    issue("e-3", status="open", issue_type="epic"),
    issue("e-3.1", status="open", dependencies=[dep("e-3.1", "e-3", "parent-child")]),
    issue("e-4", status="closed", closed_at=T, issue_type="epic"),
    issue("e-4.1", status="closed", closed_at=T, dependencies=[dep("e-4.1", "e-4", "parent-child")]),
    issue("e-5", status="open", issue_type="epic", is_template=True),
    issue("e-5.1", status="closed", closed_at=T, dependencies=[dep("e-5.1", "e-5", "parent-child")]),
    issue("e-6", status="deferred", issue_type="epic"),
    issue("e-6.1", status="closed", closed_at=T, dependencies=[dep("e-6.1", "e-6", "parent-child")]),
    issue("e-7", status="open", issue_type="task"),
    issue("e-7.1", status="closed", closed_at=T, dependencies=[dep("e-7.1", "e-7", "parent-child")]),
    issue("d-1", status="open", defer_until="2026-09-21T14:13:20Z"),
    issue("d-2", status="open", defer_until="2026-09-21T14:13:20.5Z"),
    issue("d-3", status="open", defer_until="2026-09-21T14:13:21Z"),
    issue("t-1", status="open", is_template=True, dependencies=[dep("t-1", "e-3.1")]),
    issue("c-1", status="closed", closed_at=T, dependencies=[dep("c-1", "e-3.1")]),
)
case("figure_stats_epics_json", FIG_EPICS, ["stats", "--json"])
case("figure_stats_epics_text", FIG_EPICS, ["stats"])
case("figure_stats_epics_clock_half", FIG_EPICS, ["@clock=1790000000.5", "stats", "--json"])
case("figure_stats_defer_zone", jsonl(
    issue("z-1", status="open", defer_until="2026-09-21T19:43:20+05:30"),
    issue("z-2", status="open", defer_until="2026-09-21T19:43:21+05:30"),
), ["stats", "--json"])
case("figure_stats_pinned_flags", jsonl(
    issue("p-1", status="pinned"),
    issue("p-2", status="open", pinned=True),
    issue("p-3", status="pinned", pinned=True),
    issue("p-4", status="tombstone", pinned=True, closed_at=T),
), ["stats", "--json"])

# Lead times: zero, nanos borrow/exact, repeating fractions, ties, 23.95 vs 23.952 vs 24.0, double rounding 138/5, tiny, huge, zones, closed template
case("figure_stats_lead_zero_json", jsonl(_closed_h("a-1", 0)), ["stats", "--json"])
case("figure_stats_lead_zero_text", jsonl(_closed_h("a-1", 0)), ["stats"])
case("figure_stats_lead_ns_borrow", jsonl(_closed_h("a-1", 3600, ".500", ".400")), ["stats", "--json"])
case("figure_stats_lead_ns_exact", jsonl(_closed_h("a-1", 3600, ".500", ".500")), ["stats", "--json"])
THIRD = jsonl(_closed_h("a-1", 3600), _closed_h("a-2", 0), _closed_h("a-3", 0))
TWOTHIRDS = jsonl(_closed_h("a-1", 2 * 3600), _closed_h("a-2", 0), _closed_h("a-3", 0))
case("figure_stats_lead_third_json", THIRD, ["stats", "--json"])
case("figure_stats_lead_third_text", THIRD, ["stats"])
case("figure_stats_lead_twothirds_json", TWOTHIRDS, ["stats", "--json"])
case("figure_stats_lead_twothirds_text", TWOTHIRDS, ["stats"])
case("figure_stats_lead_tie_even_text", jsonl(_closed_h("a-1", 3600), _closed_h("a-2", 0), _closed_h("a-3", 0), _closed_h("a-4", 0)), ["stats"])
case("figure_stats_lead_tie_odd_text", jsonl(_closed_h("a-1", 3 * 3600), _closed_h("a-2", 0), _closed_h("a-3", 0), _closed_h("a-4", 0)), ["stats"])
LEAD_2395 = jsonl(*(_closed_h(f"a-{i}", 24 * 3600) for i in range(19)), _closed_h("a-20", 23 * 3600))
LEAD_23952 = jsonl(*(_closed_h(f"a-{i}", 24 * 3600) for i in range(20)), _closed_h("a-21", 23 * 3600))
case("figure_stats_lead_2395_json", LEAD_2395, ["stats", "--json"])
case("figure_stats_lead_2395_text", LEAD_2395, ["stats"])
case("figure_stats_lead_23952_text", LEAD_23952, ["stats"])
case("figure_stats_lead_24_json", jsonl(_closed_h("a-1", 24 * 3600)), ["stats", "--json"])
case("figure_stats_lead_24_text", jsonl(_closed_h("a-1", 24 * 3600)), ["stats"])
case("figure_stats_lead_days_even_text", jsonl(_closed_h("a-1", 30 * 3600)), ["stats"])
case("figure_stats_lead_days_odd_text", jsonl(_closed_h("a-1", 42 * 3600)), ["stats"])
DBL_ROUND = jsonl(_closed_h("a-1", 138 * 3600), *(_closed_h(f"a-{i}", 0) for i in range(2, 6)))
case("figure_stats_lead_double_round_json", DBL_ROUND, ["stats", "--json"])
case("figure_stats_lead_double_round_text", DBL_ROUND, ["stats"])
case("figure_stats_lead_eleventh_json", jsonl(_closed_h("a-1", 3600), *(_closed_h(f"a-{i}", 0) for i in range(2, 12))), ["stats", "--json"])
case("figure_stats_lead_small_json", jsonl(_closed_h("a-1", 3600), *(_closed_h(f"a-{i}", 0) for i in range(2, 102))), ["stats", "--json"])
HUGE_LEAD = jsonl(issue("a-1", status="closed", created_at="0000-01-01T00:00:00Z", updated_at="9999-12-31T23:59:59Z", closed_at="9999-12-31T23:59:59Z"))
case("figure_stats_lead_huge_json", HUGE_LEAD, ["stats", "--json"])
case("figure_stats_lead_huge_text", HUGE_LEAD, ["stats"])
case("figure_stats_lead_zone", jsonl(issue("a-1", status="closed", created_at="2026-01-01T05:30:00+05:30", updated_at="2026-01-01T00:00:00-04:00", closed_at="2026-01-01T00:00:00-04:00")), ["stats", "--json"])
case("figure_stats_lead_template", jsonl(issue("a-1", status="closed", is_template=True, created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T06:00:00Z", closed_at="2026-01-01T06:00:00Z")), ["stats", "--json"])

# Breakdowns
for dim in ("type", "priority", "assignee", "label"):
    case(f"figure_stats_by_{dim}_json", FIG_RICH, ["stats", f"--by-{dim}", "--json"])
    case(f"figure_stats_by_{dim}_text", FIG_RICH, ["stats", f"--by-{dim}"])
case("figure_stats_by_label_all_labeled", jsonl(issue("a-1", labels=["b", "a"]), issue("a-2", labels=["a"])), ["stats", "--by-label", "--json"])
case("figure_stats_by_all_json", FIG_RICH, ["stats", "--by-label", "--by-assignee", "--by-priority", "--by-type", "--json"])
case("figure_stats_by_all_text", FIG_RICH, ["stats", "--by-label", "--by-assignee", "--by-priority", "--by-type"])
case("figure_stats_by_empty_json", "", ["stats", "--by-type", "--by-label", "--json"])
case("figure_stats_by_empty_text", "", ["stats", "--by-type", "--by-label"])
case("figure_status_by_all_robot", FIG_RICH, ["status", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--robot"])

# Formats, quiet, env, tty, activity, git, CLI errors
case("figure_stats_robot", ONE, ["stats", "--robot"])
case("figure_stats_format_json", ONE, ["stats", "--format", "json"])
case("figure_stats_format_text", ONE, ["stats", "--format", "text"])
case("figure_stats_format_text_json", ONE, ["stats", "--format", "text", "--json"])
case("figure_stats_format_text_robot", ONE, ["stats", "--format", "text", "--robot"])
case("figure_stats_format_toon", ONE, ["stats", "--format", "toon"])
case("figure_stats_stats_json", ONE, ["stats", "--stats", "--json"])
case("figure_stats_stats_text", ONE, ["stats", "--stats"])
case("figure_stats_quiet_text", ONE, ["stats", "-q"])
case("figure_stats_quiet_json", ONE, ["stats", "-q", "--json"])
case("figure_stats_quiet_robot", ONE, ["stats", "-q", "--robot"])
case("figure_stats_quiet_format_json", ONE, ["stats", "-q", "--format", "json"])
case("figure_stats_quiet_format_toon", ONE, ["stats", "-q", "--format", "toon"])
case("figure_stats_activity", ONE, ["stats", "--activity", "--json"])
case("figure_stats_no_activity", ONE, ["stats", "--no-activity", "--json"])
case("figure_stats_activity_both", ONE, ["stats", "--activity", "--no-activity", "--json"])
case("figure_stats_activity_hours", ONE, ["stats", "--activity-hours", "48", "--json"])
case("figure_stats_activity_hours_zero", ONE, ["stats", "--activity-hours", "0", "--json"])
case("figure_stats_activity_hours_neg0", ONE, ["stats", "--activity-hours=-0", "--json"])
case("figure_stats_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "stats"])
case("figure_stats_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "stats", "-q"])
case("figure_stats_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats"])
case("figure_stats_env_toon_quiet", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats", "-q"])
case("figure_stats_env_toon_format_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats", "--format", "text"])
case("figure_stats_env_toon_format_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats", "--format", "json"])
case("figure_stats_env_tdf_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "stats"])
case("figure_stats_env_bogus_tdf_json", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=json", "stats"])
case("figure_stats_env_csv", ONE, ["@BR_OUTPUT_FORMAT=csv", "stats"])
case("figure_stats_env_plain", ONE, ["@BR_OUTPUT_FORMAT=plain", "stats"])
case("figure_stats_env_text_tdf_json", ONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=json", "stats"])
case("figure_stats_tty", ONE, ["@tty", "stats"])
case("figure_stats_tty_no_color", ONE, ["@tty", "stats", "--no-color"])
case("figure_stats_tty_env_no_color", ONE, ["@tty", "@NO_COLOR=1", "stats"])
case("figure_stats_tty_term_dumb", ONE, ["@tty", "@TERM=dumb", "stats"])
case("figure_stats_tty_json", ONE, ["@tty", "stats", "--json"])
GIT_BUNDLE = bundle(root={".git/HEAD": "0" * 40 + "\n"}, **{"issues.jsonl": ONE})
case("figure_stats_git", GIT_BUNDLE, ["@bundle", "stats", "--json"])
case("figure_stats_git_no_activity", GIT_BUNDLE, ["@bundle", "stats", "--no-activity", "--json"])
case("figure_stats_git_quiet", GIT_BUNDLE, ["@bundle", "stats", "-q"])
case("figure_status_git", GIT_BUNDLE, ["@bundle", "status", "--json"])
case("figure_status_git_no_activity", GIT_BUNDLE, ["@bundle", "status", "--no-activity", "--json"])
case("figure_stats_db_clean", stored("clean", ONE), ["@bundle", "stats", "--json"])
case("figure_stats_bad_format", ONE, ["stats", "--format", "csv"])
case("figure_stats_bad_hours", ONE, ["stats", "--activity-hours", "-1", "--json"])
case("figure_stats_word", ONE, ["stats", "extra", "--json"])

# ---- S27.5-S27.7: count

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"figure_count_{how}", FIG_RICH, ["count"] + words)
    case(f"figure_count_no_db_{how}", FIG_RICH, ["count", "--no-db"] + words)
    case(f"figure_count_empty_{how}", "", ["count"] + words)
    case(f"figure_count_one_{how}", ONE, ["count"] + words)
    case(f"figure_count_bad_line_{how}", ONE + "{\n", ["count"] + words)
    case(f"figure_count_include_closed_{how}", FIG_RICH, ["count", "--include-closed"] + words)
    case(f"figure_count_include_templates_{how}", FIG_RICH, ["count", "--include-templates"] + words)
case("figure_count_include_both", FIG_RICH, ["count", "--include-closed", "--include-templates", "--json"])

# count --status
case("figure_count_status_open", FIG_RICH, ["count", "--status", "open", "--json"])
case("figure_count_status_closed", FIG_RICH, ["count", "--status", "closed", "--json"])
case("figure_count_status_tombstone", FIG_RICH, ["count", "--status", "tombstone", "--json"])
case("figure_count_status_deferred", FIG_RICH, ["count", "--status", "deferred", "--json"])
case("figure_count_status_all", FIG_RICH, ["count", "--status", "all", "--json"])
case("figure_count_status_open_all", FIG_RICH, ["count", "--status", "open,all", "--json"])
case("figure_count_status_all_spaces", FIG_RICH, ["count", "--status", " ALL ", "--json"])
case("figure_count_status_comma_spaces", FIG_RICH, ["count", "--status", " open , closed ", "--json"])
case("figure_count_status_repeated", FIG_RICH, ["count", "--status", "open", "--status", "draft", "--json"])
case("figure_count_status_inprogress", FIG_RICH, ["count", "--status", "InProgress", "--json"])
case("figure_count_status_done", FIG_RICH, ["count", "--status", "done", "--json"])
case("figure_count_status_custom", FIG_RICH, ["count", "--status", "review", "--json"])
case("figure_count_status_bogus", FIG_RICH, ["count", "--status", "bogus", "--json"])
case("figure_count_status_empty", FIG_RICH, ["count", "--status=", "--json"])
case("figure_count_status_trailing_comma", FIG_RICH, ["count", "--status", "open,", "--json"])
case("figure_count_status_kelvin", FIG_RICH, ["count", "--status", "bloc\u212aed", "--json"])
case("figure_count_status_nbsp", FIG_RICH, ["count", "--status", "\u00a0open\u00a0", "--json"])
case("figure_count_status_open_include_closed", FIG_RICH, ["count", "--status", "open", "--include-closed", "--json"])

# count --type
case("figure_count_type_one", FIG_RICH, ["count", "--type", "bug", "--json"])
case("figure_count_type_comma_spaces", FIG_RICH, ["count", "--type", " BUG , feature ", "--json"])
case("figure_count_type_repeated", FIG_RICH, ["count", "--type", "bug", "--type", "docs", "--json"])
case("figure_count_type_custom", FIG_RICH, ["count", "--type", "custom_kind", "--json"])
case("figure_count_type_empty", FIG_RICH, ["count", "--type=", "--json"])
case("figure_count_type_kelvin", FIG_RICH, ["count", "--type", "tas\u212a", "--json"])

# count --priority
case("figure_count_prio_one", FIG_RICH, ["count", "--priority", "0", "--json"])
case("figure_count_prio_p_upper", FIG_RICH, ["count", "--priority", "P1", "--json"])
case("figure_count_prio_range", FIG_RICH, ["count", "--priority", "P0-P2", "--json"])
case("figure_count_prio_range_spaces", FIG_RICH, ["count", "--priority", " p0 - 1 ", "--json"])
case("figure_count_prio_mixed", FIG_RICH, ["count", "--priority", " 0 , 3-4 ", "--json"])
case("figure_count_prio_repeated", FIG_RICH, ["count", "--priority", "0", "--priority", "4", "--json"])
case("figure_count_prio_empty", FIG_RICH, ["count", "--priority=", "--json"])
case("figure_count_prio_empty_commas", FIG_RICH, ["count", "--priority", " , , ", "--json"])
case("figure_count_prio_neg0", FIG_RICH, ["count", "--priority=-0", "--json"])
case("figure_count_prio_plus0", FIG_RICH, ["count", "--priority=+0", "--json"])
case("figure_count_prio_pplus0", FIG_RICH, ["count", "--priority=P+0", "--json"])
case("figure_count_prio_zeros", FIG_RICH, ["count", "--priority", "00", "--json"])
case("figure_count_prio_same_range", FIG_RICH, ["count", "--priority", "1-1", "--json"])
case("figure_count_prio_nbsp", FIG_RICH, ["count", "--priority", "\u00a0p2\u00a0", "--json"])
case("figure_count_prio_bad_high", FIG_RICH, ["count", "--priority", "5", "--json"])
case("figure_count_prio_bad_rev", FIG_RICH, ["count", "--priority", "3-1", "--json"])
case("figure_count_prio_bad_word", FIG_RICH, ["count", "--priority", "high", "--json"])
case("figure_count_prio_bad_pneg0", FIG_RICH, ["count", "--priority=P-0", "--json"])
case("figure_count_prio_bad_range_neg0", FIG_RICH, ["count", "--priority=-0-1", "--json"])
case("figure_count_prio_bad_pspace", FIG_RICH, ["count", "--priority", "p 0", "--json"])
case("figure_count_prio_bad_triple", FIG_RICH, ["count", "--priority", "0-1-2", "--json"])
case("figure_count_prio_bad_dash", FIG_RICH, ["count", "--priority", "-", "--json"])

# count --assignee, --unassigned, --title-contains, --exclude-label
case("figure_count_assignee_match", FIG_RICH, ["count", "--assignee", "alice", "--json"])
case("figure_count_assignee_miss", FIG_RICH, ["count", "--assignee", "nobody", "--json"])
case("figure_count_assignee_empty", FIG_RICH, ["count", "--assignee=", "--json"])
case("figure_count_assignee_empty_by", FIG_RICH, ["count", "--assignee=", "--by-assignee", "--json"])
case("figure_count_assignee_empty_no_db", FIG_RICH, ["count", "--assignee=", "--no-db", "--json"])
case("figure_count_unassigned", FIG_RICH, ["count", "--unassigned", "--json"])
case("figure_count_assignee_and_unassigned", FIG_RICH, ["count", "--assignee", "alice", "--unassigned", "--json"])
TITLES = jsonl(
    issue("t-1", title="Hello %World_1\\x café"),
    issue("t-2", title="HELLO CAFÉ"),
    issue("t-3", title="hello CAFé"),
    issue("t-4", title="other"),
)
case("figure_count_title_ascii_ci", TITLES, ["count", "--title-contains", "hello", "--json"])
case("figure_count_title_like_escapes", TITLES, ["count", "--title-contains", "%world_1\\x", "--json"])
case("figure_count_title_empty", TITLES, ["count", "--title-contains=", "--json"])
case("figure_count_title_unicode_lower", TITLES, ["count", "--title-contains", "café", "--json"])
case("figure_count_title_unicode_upper", TITLES, ["count", "--title-contains", "CAFÉ", "--json"])
case("figure_count_title_miss", TITLES, ["count", "--title-contains", "zzzz", "--json"])
case("figure_count_exclude_one", FIG_RICH, ["count", "--exclude-label", "ui", "--json"])
case("figure_count_exclude_repeated", FIG_RICH, ["count", "--exclude-label", "ui", "--exclude-label", "api", "--json"])
case("figure_count_exclude_comma_literal", jsonl(issue("a-1", labels=["a"]), issue("a-2", labels=["b"])), ["count", "--exclude-label", "a,b", "--json"])
case("figure_count_exclude_with_by_label", FIG_RICH, ["count", "--exclude-label", "ui", "--by-label", "--json"])
case("figure_count_combined_json", FIG_RICH, ["count", "--include-closed", "--type", "task,bug", "--priority", "0-2", "--title-contains", "a", "--exclude-label", "ui", "--by-status", "--json"])
case("figure_count_combined_text", FIG_RICH, ["count", "--include-closed", "--type", "task,bug", "--priority", "0-2", "--title-contains", "a", "--exclude-label", "ui", "--by-status"])

# count --by and --by-*
for dim in ("status", "priority", "type", "assignee", "label"):
    case(f"figure_count_by_{dim}_json", FIG_RICH, ["count", f"--by-{dim}", "--json"])
    case(f"figure_count_by_{dim}_text", FIG_RICH, ["count", f"--by-{dim}"])
    case(f"figure_count_by_arg_{dim}", FIG_RICH, ["count", "--by", dim, "--json"])
case("figure_count_by_label_all_labeled", jsonl(issue("a-1", labels=["b", "a"]), issue("a-2", labels=["a"])), ["count", "--by-label", "--json"])
case("figure_count_by_empty_json", "", ["count", "--by-label", "--json"])
case("figure_count_by_empty_text", "", ["count", "--by-label"])
case("figure_count_by_conflict_flags", FIG_RICH, ["count", "--by-status", "--by-type", "--json"])
case("figure_count_by_conflict_mixed", FIG_RICH, ["count", "--by", "status", "--by-status", "--json"])

# count quiet, env, tty, db, CLI errors
case("figure_count_quiet_text", FIG_RICH, ["count", "-q"])
case("figure_count_quiet_json", FIG_RICH, ["count", "-q", "--json"])
case("figure_count_quiet_grouped_text", FIG_RICH, ["count", "--by-status", "-q"])
case("figure_count_quiet_grouped_json", FIG_RICH, ["count", "--by-status", "-q", "--json"])
case("figure_count_env_json", FIG_RICH, ["@BR_OUTPUT_FORMAT=json", "count"])
case("figure_count_env_json_quiet", FIG_RICH, ["@BR_OUTPUT_FORMAT=json", "count", "-q"])
case("figure_count_env_toon", FIG_RICH, ["@BR_OUTPUT_FORMAT=toon", "count"])
case("figure_count_env_toon_quiet", FIG_RICH, ["@BR_OUTPUT_FORMAT=toon", "count", "-q"])
case("figure_count_env_tdf_json", FIG_RICH, ["@TOON_DEFAULT_FORMAT=json", "count"])
case("figure_count_env_tdf_toon", FIG_RICH, ["@TOON_DEFAULT_FORMAT=toon", "count"])
case("figure_count_env_text_tdf_toon", FIG_RICH, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "count"])
case("figure_count_tty", FIG_RICH, ["@tty", "count"])
case("figure_count_tty_grouped", FIG_RICH, ["@tty", "count", "--by-status"])
case("figure_count_tty_no_color", FIG_RICH, ["@tty", "count", "--no-color"])
case("figure_count_tty_json", FIG_RICH, ["@tty", "count", "--json"])
case("figure_count_db_clean", stored("clean", ONE), ["@bundle", "count", "--json"])
case("figure_count_bad_by", ONE, ["count", "--by", "bogus", "--json"])
case("figure_count_robot", ONE, ["count", "--robot"])
case("figure_count_word", ONE, ["count", "extra", "--json"])

# ---- S27.8-S27.9: stale (NOW = 1790000000 = 2026-09-21T14:13:20Z; 30d earlier = 2026-08-22T14:13:20Z)

FIG_STALE = jsonl(
    issue("s-1.2", title='Oldest "q" café', status="open", priority=1, issue_type="bug", updated_at="2026-07-01T00:00:00Z", assignee="alice"),
    issue("s-2", title="Exact 30d", status="in_progress", updated_at="2026-08-22T14:13:20Z"),
    issue("s-3", title="30d minus 1ns", status="open", updated_at="2026-08-22T14:13:20.000000001Z"),
    issue("s-4", title="Exact 30d tie", status="deferred", updated_at="2026-08-22T14:13:20Z", assignee=""),
    issue("s-5", title="Closed old", status="closed", updated_at="2026-07-01T00:00:00Z", closed_at="2026-07-01T00:00:00Z"),
    issue("s-6", title="Tomb old", status="tombstone", updated_at="2026-07-01T00:00:00Z", closed_at="2026-07-01T00:00:00Z"),
    issue("s-7", title="Template old", status="open", is_template=True, updated_at="2026-07-01T00:00:00Z"),
    issue("s-8", title="Ctrl\x1b[31m\u0085", status="blocked", updated_at="2026-08-01T14:13:20.5Z", assignee="a\tb"),
    issue("s-9", title="Future", status="open", created_at="2026-09-22T00:00:00Z", updated_at="2026-09-22T00:00:00Z"),
    issue("s-10", title="Wisp old", status="open", ephemeral=True, updated_at="2026-07-01T00:00:00Z"),
)

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"figure_stale_{how}", FIG_STALE, ["stale"] + words)
    case(f"figure_stale_no_db_{how}", FIG_STALE, ["stale", "--no-db"] + words)
    case(f"figure_stale_empty_{how}", "", ["stale"] + words)
    case(f"figure_stale_none_match_{how}", jsonl(issue("n-1", created_at="2026-09-20T00:00:00Z", updated_at="2026-09-20T00:00:00Z")), ["stale"] + words)
    case(f"figure_stale_bad_line_{how}", ONE + "{\n", ["stale"] + words)
    case(f"figure_stale_clock_half_{how}", FIG_STALE, ["@clock=1790000000.5", "stale"] + words)
    case(f"figure_stale_days_zero_{how}", FIG_STALE, ["stale", "--days", "0"] + words)

case("figure_stale_tie_nanos", jsonl(
    issue("b-2", updated_at="2026-08-01T00:00:00.000000002Z"),
    issue("b-1", updated_at="2026-08-01T00:00:00.000000001Z"),
    issue("a-9", updated_at="2026-08-01T00:00:00.000000002Z"),
), ["stale", "--json"])
REPAIR_STALE = jsonl(issue("r-1", created_at="2026-09-20T00:00:00Z", updated_at="2026-07-01T00:00:00Z"))
case("figure_stale_repaired_30", REPAIR_STALE, ["stale", "--json"])
case("figure_stale_repaired_0", REPAIR_STALE, ["stale", "--days", "0", "--json"])
case("figure_stale_zone_dates", jsonl(
    issue("z-1", created_at="2026-01-01T05:30:00+05:30", updated_at="2026-08-22T19:43:20+05:30"),
    issue("z-2", created_at="2026-01-01T05:30:00+05:30", updated_at="2026-08-22T19:43:21+05:30"),
), ["stale", "--json"])

# stale --days boundaries
OLD_1900 = jsonl(issue("o-1", created_at="1900-01-01T00:00:00Z", updated_at="1900-01-01T00:00:00Z"))
case("figure_stale_days_neg0", FIG_STALE, ["stale", "--days=-0", "--json"])
case("figure_stale_days_max_json", OLD_1900, ["stale", "--days", "36500", "--json"])
case("figure_stale_days_max_text", OLD_1900, ["stale", "--days", "36500"])
case("figure_stale_days_over", FIG_STALE, ["stale", "--days", "36501", "--json"])
case("figure_stale_days_neg", FIG_STALE, ["stale", "--days=-1", "--json"])
case("figure_stale_days_bad", FIG_STALE, ["stale", "--days", "abc", "--json"])
case("figure_stale_days_bare_neg", FIG_STALE, ["stale", "--days", "-1", "--json"])

# stale --status
case("figure_stale_status_open", FIG_STALE, ["stale", "--status", "open", "--json"])
case("figure_stale_status_closed", FIG_STALE, ["stale", "--status", "closed", "--json"])
case("figure_stale_status_tombstone", FIG_STALE, ["stale", "--status", "tombstone", "--json"])
case("figure_stale_status_deferred", FIG_STALE, ["stale", "--status", "deferred", "--json"])
case("figure_stale_status_comma", FIG_STALE, ["stale", "--status", "open,closed", "--json"])
case("figure_stale_status_repeated", FIG_STALE, ["stale", "--status", "open", "--status", "in_progress", "--json"])
case("figure_stale_status_inprogress", FIG_STALE, ["stale", "--status", "inprogress", "--json"])
case("figure_stale_status_done", FIG_STALE, ["stale", "--status", "done", "--json"])
case("figure_stale_status_all", FIG_STALE, ["stale", "--status", "all", "--json"])
case("figure_stale_status_space", FIG_STALE, ["stale", "--status", " open ", "--json"])
case("figure_stale_status_empty", FIG_STALE, ["stale", "--status=", "--json"])
case("figure_stale_status_kelvin", FIG_STALE, ["stale", "--status", "bloc\u212aed", "--json"])

# stale quiet, env, tty, db, CLI errors
case("figure_stale_quiet_text", FIG_STALE, ["stale", "-q"])
case("figure_stale_quiet_json", FIG_STALE, ["stale", "-q", "--json"])
case("figure_stale_env_json", FIG_STALE, ["@BR_OUTPUT_FORMAT=json", "stale"])
case("figure_stale_env_json_quiet", FIG_STALE, ["@BR_OUTPUT_FORMAT=json", "stale", "-q"])
case("figure_stale_env_toon", FIG_STALE, ["@BR_OUTPUT_FORMAT=toon", "stale"])
case("figure_stale_env_toon_quiet", FIG_STALE, ["@BR_OUTPUT_FORMAT=toon", "stale", "-q"])
case("figure_stale_env_tdf_json", FIG_STALE, ["@TOON_DEFAULT_FORMAT=json", "stale"])
case("figure_stale_tty", FIG_STALE, ["@tty", "stale"])
case("figure_stale_tty_no_color", FIG_STALE, ["@tty", "stale", "--no-color"])
case("figure_stale_tty_json", FIG_STALE, ["@tty", "stale", "--json"])
case("figure_stale_db_clean", stored("clean", ONE), ["@bundle", "stale", "--json"])
case("figure_stale_robot", ONE, ["stale", "--robot"])
case("figure_stale_word", ONE, ["stale", "extra", "--json"])
