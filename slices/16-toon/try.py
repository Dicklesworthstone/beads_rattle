TOON_RICH = jsonl(
    issue("a-1", title="Simple one", labels=["alpha", "beta"]),
    issue("a-2", title="007abc", description="desc", prerequisites="prereq", agent_context="ctx1", labels=["x", "y"]),
    issue("a-3", title="with:colon", description="line1\nline2\ttab\rcr\x1besc\u0085nel", status="closed", closed_at=T),
    issue("a-4", title="true", labels=["-dash", "007", "007abc", "123", "9_-", "a:b", "null", "true", "false", "1e5"],
          comments=[comment("a-4", text="c1\nc2\rc3\x07")]),
    issue("a-5", title="Blocked", dependencies=[dep("a-5", "a-1")]),
    issue("a-6", title="CycleA", dependencies=[dep("a-6", "a-7")]),
    issue("a-7", title="CycleB", dependencies=[dep("a-7", "a-6")]),
    issue("a-8", title="Gone", status="tombstone", deleted_at=T, deleted_by="me", delete_reason="bye", original_type="bug"),
    issue("a-9", title="Wisp", ephemeral=True),
)
TOON_ODD = jsonl(issue("a-1", title="é\u00a0", description="a\x01\x08\x0c\r\n\t\x1b\x7f\u0080\u0085\u009fb", compacted_at_commit=""))

case("p_ready_stats", TOON_RICH, ["ready", "--format", "toon", "--stats"])
case("p_blocked_stats", TOON_RICH, ["blocked", "--format", "toon", "--stats"])
case("p_show_stats", TOON_RICH, ["show", "a-1", "a-4", "--format", "toon", "--stats"])
case("p_show_odd", TOON_ODD, ["show", "a-1", "--format", "toon", "--stats"])
case("p_search_stats", TOON_RICH, ["search", "a", "--format", "toon", "--stats"])
case("p_list_odd_stats", TOON_ODD, ["list", "--format", "toon", "--stats"])
case("p_tty_stats", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "show", "a-1", "--stats"])
