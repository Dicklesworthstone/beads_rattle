# Focused 15-case probe for subtle text/CSV/TOON/env-JSON filter behaviors.

F = jsonl(
    issue("a-1", title="Alpha bug foo", priority=1, issue_type="bug", assignee="bob", labels=["x", "y"],
          description="desc \u0130\u212a\u017f foo", notes="note \u212a bar", due_at="2026-01-01T00:00:00Z"),
    issue("a-1.1", title="Child task", priority=2, issue_type="task", assignee="ann", labels=["x"],
          dependencies=[dep("a-1.1", "a-1", kind="parent-child")]),
    issue("a-2", title="Beta feat \u00e9 foo", priority=0, issue_type="feature", assignee="", labels=["y"],
          status="deferred", defer_until="2027-01-01T00:00:00Z"),
    issue("a-3", title="Gamma blocked", priority=2, issue_type="bug", labels=["x"],
          dependencies=[dep("a-3", "a-1", kind="blocks")]),
    issue("a-4", title="Delta closed foo", priority=1, issue_type="bug", assignee="bob", labels=["x"],
          status="closed", closed_at=T),
    issue("a-5", title="Epsilon blocked two", priority=3, issue_type="task", labels=["x"],
          dependencies=[dep("a-5", "a-1", kind="blocks")]),
    issue("a-6", title="Zeta open foo", priority=4, issue_type="task", assignee="\u00e9", labels=["tag"]),
)

case("p1_list_long_lbl", F, ["list", "-l", "x", "--long"])
case("p2_list_tree_asn", F, ["list", "--assignee", "ann", "--tree"])
case("p3_list_txt_fields", F, ["list", "--assignee", "bob", "--fields", "bogus"])
case("p4_list_csv_filt", F, ["list", "--assignee", "bob", "--all", "--sort", "title", "--format", "csv", "--fields", "id,title,assignee"])
case("p5_list_toon_asn", F, ["list", "--assignee", "bob", "--format", "toon"])
case("p6_list_toon_fields", F, ["list", "--fields", "id,title", "--format", "toon"])
case("p7_list_toon_fields_stats", F, ["list", "--fields", "id,title", "--format", "toon", "--stats"])
case("p8_list_env_json_fields", F, ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id"])
case("p9_search_off1_lim1", F, ["search", "foo", "--offset", "1", "--limit", "1"])
case("p10_search_off10_lim1", F, ["search", "foo", "--offset", "10", "--limit", "1"])
case("p11_search_toon_fields", F, ["search", "foo", "--fields", "id,title", "--format", "toon"])
case("p12_ready_empty_filt", F, ["ready", "--assignee", "nobody"])
case("p13_ready_brief_toon", F, ["ready", "--brief", "--format", "toon"])
case("p14_blocked_lim1", F, ["blocked", "-l", "x", "--limit", "1"])
case("p15_list_asn_empty", F, ["list", "--assignee", ""])
