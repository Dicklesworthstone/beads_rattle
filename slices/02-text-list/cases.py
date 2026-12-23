# S22: text and CSV output of `list`, `ready`, `blocked`, and `search`.

AL_RICH = jsonl(
    issue("a-1", title="First open", priority=1, issue_type="bug", labels=["z", "a"],
          assignee="alice", owner="bob", description="desc one", notes="note one",
          external_ref="EXT-1", due_at="2026-10-05T23:30:00-02:00",
          defer_until="2026-09-20T01:00:00+02:00",
          created_at="2026-01-02T03:04:05.123400Z", updated_at="2026-01-03T04:05:06.500Z"),
    issue("a-2", title="In prog", status="in_progress", priority=2, issue_type="feature",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z"),
    issue("a-3", title="Blocked one", status="blocked", priority=0, issue_type="epic",
          dependencies=[dep("a-3", "a-1")]),
    issue("a-4", title="Deferred one", status="deferred", priority=3, issue_type="chore",
          defer_until="2026-12-31T23:30:00-02:00"),
    issue("a-5", title="Draft one", status="draft", priority=4, issue_type="docs"),
    issue("a-6", title="Pinned one", status="pinned", priority=2, issue_type="question", pinned=True),
    issue("a-7", title="Custom one", status="review", priority=2, issue_type="mykind"),
    issue("a-8", title="Closed one", status="closed", closed_at="2026-02-03T04:05:06Z"),
    issue("a-9", title="Closed no date", status="closed", updated_at="2026-03-04T05:06:07Z"),
    issue("a-10", title="Tombstone one", status="tombstone", closed_at="2026-02-04T00:00:00Z"),
    issue("a-11", title="Template hidden", is_template=True),
    issue("a-12", title="Wisp hidden", ephemeral=True),
)

AL_LONG_TEXT = jsonl(
    issue("a-1", title="Plain " + "x" * 95 + " 漢字 é\u0301 \"quoted\"", priority=1, issue_type="a\tb",
          assignee="", owner="", created_at="2026-05-10T12:00:00Z", updated_at="2026-05-01T12:00:00Z"),
    issue("a-2", title="ctrl\x07\x1b[31m\x7f\u0085\t\n\rend", priority=2, issue_type="bad\x07type",
          assignee="al\x07ice", owner="b\x1bob\n2", labels=["only"],
          due_at="2026-05-06T07:08:09Z", defer_until="2026-06-07T08:09:10Z"),
)

AL_TREE = jsonl(
    issue("a-1", title="Root A", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.10", title="Child 10", priority=1, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.2", title="Child 2", priority=3, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.2.1", title="Grandchild 2.1", priority=0, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.2.1.1", title="Great-grandchild", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.1", title="Child 1", priority=4, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.01", title="Child 01", priority=0, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.0", title="Child 0", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.3", title="Closed middle", status="closed", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.3.1", title="Skipped parent 3.1", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.3.2", title="Skipped parent 3.2", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.b-2", title="Dotted prefix b", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.c-2", title="Dotted prefix c", priority=1, created_at="2026-01-01T00:00:00Z"),
    issue("a-1.2-3", title="Dotted num dash", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("x.y-1", title="Dot prefix no parent", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-2", title="Root B", priority=0, created_at="2026-01-01T00:00:00Z"),
)

AL_CHAIN4 = jsonl(
    issue("a-1", title="L0"),
    issue("a-1.1", title="L1"),
    issue("a-1.1.1", title="L2"),
    issue("a-1.1.1.1", title="L3"),
)

AL_CSV = jsonl(
    issue("a-1", title='=say "hi"', status="-weird", issue_type="+kind,with,comma",
          description="a,b\"c\nd\re", notes="=1+1", assignee="+bob", owner="-carol",
          external_ref="@ref",
          created_at="2026-01-02T03:04:05.5Z", updated_at="2026-01-02T03:04:05.12Z",
          due_at="2026-01-02T03:04:05.1234Z", defer_until="2026-01-02T03:04:05.000000001Z"),
    issue("a-2", title="\ttab", description="\nleadnl", notes="\rleadcr", status="closed",
          created_at="2026-01-02T03:04:05+02:00", updated_at="2026-01-02T03:04:05+02:00"),
    issue("a-3", title="ctrl\x07\x7f\u0085end", description=" =not formula", notes='plain "quote"',
          assignee="@at\"q", owner="\tt\"q", external_ref="   ",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-02T03:04:05Z", closed_at="2026-01-02T04:00:00Z"),
    issue("a-4", title="closed explicit", status="closed",
          created_at="2026-01-05T03:04:05Z", updated_at="2026-01-04T04:05:06Z", closed_at="2026-01-06T00:00:00Z"),
    issue("a-5", title="tomb no date", status="tombstone",
          created_at="2026-01-02T03:04:05Z", updated_at="2026-01-03T04:05:06Z"),
)

AL_READY_MANY = jsonl(
    issue("a-1", title="P1 older", priority=1, issue_type="bug", created_at="2026-01-01T00:00:00Z"),
    issue("a-2", title="P0 newer", priority=0, issue_type="feature", created_at="2026-01-05T00:00:00Z"),
    issue("a-3", title="P2 oldest", priority=2, issue_type="a\tb", created_at="2025-12-01T00:00:00Z"),
    issue("a-4", title="Deferred ready", status="deferred", priority=1, defer_until="2027-01-01T00:00:00Z",
          created_at="2026-01-02T00:00:00Z"),
    issue("a-5", title="Long " + "w" * 95 + " 漢字 \x07", priority=3, created_at="2026-01-03T00:00:00Z"),
)

AL_BLOCKED = jsonl(
    issue("b-1", title="x" * 47 + "123", priority=1, status="open"),      # len 50 = exact fit for detailed --wrap
    issue("b-2", title="x" * 48 + "123", priority=2, status="review"),    # len 51 = truncates to 47 + ...
    issue("b-3", title="x" * 45 + "\x1b[31m", priority=0, status="in_progress"),  # mid-escape cut under --detailed --wrap
    issue("c-1", title="High prio 2 blk", priority=0, created_at="2026-01-02T00:00:00Z",
          dependencies=[dep("c-1", "b-1"), dep("c-1", "b-2")]),
    issue("c-2", title="High prio 1 blk", priority=0, created_at="2026-01-03T00:00:00Z",
          dependencies=[dep("c-2", "b-3")]),
    issue("c-3", title="café 漢字", priority=2, pinned=True,
          dependencies=[dep("c-3", "b-1")]),
    issue("c-4", title="Template blocked", priority=3, is_template=True,
          dependencies=[dep("c-4", "b-1")]),
)

AL_BLOCKED_BOUNDS = jsonl(
    issue("a-1", title="Blocker", priority=1),
    issue("b" * 64 + "-12345", title="abcdef", priority=2, dependencies=[dep("b" * 64 + "-12345", "a-1")]),  # max_len 0
    issue("b" * 64 + "-1234", title="abcdef", priority=2, dependencies=[dep("b" * 64 + "-1234", "a-1")]),   # max_len 1
    issue("b" * 64 + "-123", title="abcdef", priority=2, dependencies=[dep("b" * 64 + "-123", "a-1")]),    # max_len 2
    issue("b" * 64 + "-12", title="abcdef", priority=2, dependencies=[dep("b" * 64 + "-12", "a-1")]),     # max_len 3
    issue("b" * 64 + "-1", title="abcdef", priority=2, dependencies=[dep("b" * 64 + "-1", "a-1")]),      # max_len 4
    issue("b" * 63 + "-1", title="abcdef", priority=2, dependencies=[dep("b" * 63 + "-1", "a-1")]),      # max_len 5
    issue("b" * 62 + "-1", title="abcdef", priority=2, dependencies=[dep("b" * 62 + "-1", "a-1")]),      # max_len 6 exact
    issue("b" * 62 + "-2", title="a\tbcd", priority=2, dependencies=[dep("b" * 62 + "-2", "a-1")]),      # clean len 6 exact
    issue("b" * 62 + "-3", title="a\tbcde", priority=2, dependencies=[dep("b" * 62 + "-3", "a-1")]),     # clean len 7 -> cut
    issue("b" * 61 + "-1", title="ab\x07cd", priority=2, dependencies=[dep("b" * 61 + "-1", "a-1")]),    # mid-escape cut
)

AL_BLOCKED_DUP = jsonl(
    issue("p-1", title="Root blocker"),
    issue("p-2", title="Parent also blocked", dependencies=[dep("p-2", "p-1")]),
    issue("p-3", title="Child blocked twice by parent",
          dependencies=[dep("p-3", "p-2", "blocks"), dep("p-3", "p-2", "parent-child")]),
)

AL_BLOCKED_51 = jsonl(
    issue("a-0", title="Root blocker"),
    *(issue(f"b-{i:02}", title=f"Blocked {i}", dependencies=[dep(f"b-{i:02}", "a-0")]) for i in range(1, 52)),
)

AL_SEARCH = jsonl(
    issue("a-1", title="Alpha title", priority=1, issue_type="bug", assignee="alice",
          created_at="2026-01-02T03:04:05.5Z", updated_at="2026-01-02T03:04:05.5Z"),
    issue("a-2", title="Other", description="alpha in desc", priority=2),
    issue("a-3", title="Comment hit", priority=3,
          comments=[{"id": 1, "issue_id": "a-3", "author": "me", "text": "alpha in comment", "created_at": "2026-01-02T03:04:05Z"}]),
    issue("alpha-4", title="ID hit \x07", priority=4),
    issue("a-5", title="Alpha closed 1", status="closed"),
    issue("a-6", title="Alpha closed 2", status="closed"),
    issue("a-7", title="Alpha tomb", status="tombstone"),
    issue("a-8", title="Alpha template", is_template=True),
)

AL_SEARCH_51 = jsonl(*(issue(f"s-{i:02}", title=f"Match item {i}") for i in range(1, 52)))

# ---- S22.1: `list` plain text
case("aslist_list_empty", "", ["list"])
case("aslist_list_one", ONE, ["list"])
case("aslist_list_statuses", AL_RICH, ["list", "--all"])
case("aslist_list_tombstone", AL_RICH, ["list", "-s", "tombstone"])
case("aslist_list_no_db", AL_RICH, ["list", "--no-db"])
case("aslist_list_format_text", AL_RICH, ["list", "--format", "text"])
case("aslist_list_filters", AL_RICH, ["list", "-s", "open", "-t", "bug", "-l", "a"])
case("aslist_list_limit", AL_RICH, ["list", "--limit", "2"])
case("aslist_list_limit_0", AL_RICH, ["list", "--limit", "0"])
case("aslist_list_controls", AL_LONG_TEXT, ["list"])
case("aslist_list_wrap", AL_LONG_TEXT, ["list", "--wrap"])
case("aslist_list_stats", ONE, ["list", "--stats"])
case("aslist_list_fields_text", ONE, ["list", "--fields", "bogus"])
case("aslist_list_quiet", AL_RICH, ["list", "-q"])
case("aslist_list_bad_status", ONE, ["list", "-s", "bogus"])
case("aslist_list_bad_status_quiet", ONE, ["list", "-s", "bogus", "-q"])
case("aslist_list_bad_line", ONE + "{\n", ["list"])

# ---- S22.2: `list --long` and `list --pretty`
case("aslist_list_long", AL_RICH, ["list", "--long", "--all"])
case("aslist_list_long_one", ONE, ["list", "--long"])
case("aslist_list_long_empty", "", ["list", "--long"])
case("aslist_list_long_controls", AL_LONG_TEXT, ["list", "--long"])
case("aslist_list_long_no_db", AL_RICH, ["list", "--long", "--no-db"])
case("aslist_list_pretty", AL_RICH, ["list", "--pretty", "--all"])
case("aslist_list_pretty_one", ONE, ["list", "--pretty"])
case("aslist_list_pretty_long", AL_RICH, ["list", "--pretty", "--long", "--all"])
case("aslist_list_pretty_empty", "", ["list", "--pretty"])
case("aslist_list_pretty_controls", AL_LONG_TEXT, ["list", "--pretty"])

# ---- S22.3: `list --tree`
case("aslist_list_tree", AL_TREE, ["list", "--tree"])
case("aslist_list_tree_precedence", AL_TREE, ["list", "--tree", "--pretty", "--long"])
case("aslist_list_tree_limit", AL_TREE, ["list", "--tree", "--limit", "3"])
case("aslist_list_tree_empty", "", ["list", "--tree"])
case("aslist_list_tree_chain", AL_CHAIN4, ["list", "--tree"])
case("aslist_list_tree_all", AL_TREE, ["list", "--tree", "--all"])

# ---- S22.4: `list --format csv` and `--fields`
ALL_CSV_FIELDS = "id,title,description,status,priority,issue_type,assignee,owner,created_at,updated_at,closed_at,due_at,defer_until,notes,external_ref"
case("aslist_list_csv", AL_CSV, ["list", "--format", "csv", "--all"])
case("aslist_list_csv_empty", "", ["list", "--format", "csv"])
case("aslist_list_csv_no_db", AL_CSV, ["list", "--format", "csv", "--no-db"])
case("aslist_list_csv_all_fields", AL_CSV, ["list", "--format", "csv", "--all", "--fields", ALL_CSV_FIELDS])
case("aslist_list_csv_tombstone", AL_CSV, ["list", "--format", "csv", "-s", "tombstone", "--fields", "id,status,closed_at"])
case("aslist_list_csv_fields_empty", AL_CSV, ["list", "--format", "csv", "--fields", ""])
case("aslist_list_csv_fields_custom", AL_CSV, ["list", "--format", "csv", "--fields", "\u3000id\u00a0 , bad , title , id "])
case("aslist_list_csv_fields_only_bad", AL_CSV, ["list", "--format", "csv", "--fields", "bad,nope"])
case("aslist_list_csv_fields_blank", AL_CSV, ["list", "--format", "csv", "--fields", "   "])
case("aslist_list_csv_limit", AL_CSV, ["list", "--format", "csv", "--limit", "1"])
case("aslist_list_csv_quiet", AL_CSV, ["list", "--format", "csv", "-q"])
case("aslist_list_csv_tty", ONE, ["@tty", "list", "--format", "csv"])
case("aslist_list_csv_bad_status", ONE, ["list", "--format", "csv", "-s", "bogus"])
case("aslist_list_csv_quote_each", jsonl(
    issue("a-1", title="only,comma", description="only\nnewline", notes="only\rcarriage", assignee='only"quote'),
), ["list", "--format", "csv", "--fields", "id,title,description,notes,assignee"])

# ---- S22.5: `ready` text
case("aslist_ready_empty", "", ["ready"])
case("aslist_ready_only_closed", jsonl(issue("a-1", status="closed")), ["ready"])
case("aslist_ready_only_tombstone", jsonl(issue("a-1", status="tombstone")), ["ready"])
case("aslist_ready_only_template", jsonl(issue("a-1", is_template=True)), ["ready"])
case("aslist_ready_only_wisp", jsonl(issue("a-1", ephemeral=True)), ["ready"])
case("aslist_ready_only_deferred", jsonl(issue("a-1", status="deferred")), ["ready"])
case("aslist_ready_only_pinned", jsonl(issue("a-1", pinned=True)), ["ready"])
case("aslist_ready_only_inprog", jsonl(issue("a-1", status="in_progress")), ["ready"])
case("aslist_ready_only_blocked", jsonl(issue("a-1", status="in_progress"), issue("a-2", dependencies=[dep("a-2", "a-1")])), ["ready"])
case("aslist_ready_one", ONE, ["ready"])
case("aslist_ready_many", AL_READY_MANY, ["ready"])
case("aslist_ready_sort_priority", AL_READY_MANY, ["ready", "--sort", "priority"])
case("aslist_ready_sort_oldest", AL_READY_MANY, ["ready", "--sort", "oldest"])
case("aslist_ready_deferred_too", AL_READY_MANY, ["ready", "--include-deferred"])
case("aslist_ready_limit_1", AL_READY_MANY, ["ready", "--limit", "1"])
case("aslist_ready_wrap", AL_READY_MANY, ["ready", "--wrap"])
case("aslist_ready_format_text", ONE, ["ready", "--format", "text"])
case("aslist_ready_format_csv", ONE, ["ready", "--format", "csv"])
case("aslist_ready_stats", ONE, ["ready", "--stats"])
case("aslist_ready_quiet", ONE, ["ready", "-q"])
case("aslist_ready_bad_line", ONE + "{\n", ["ready"])
AL_DEFER = jsonl(issue("a-1", title="Defer edge", defer_until="2026-09-21T14:13:21Z"))
case("aslist_ready_clock_before", AL_DEFER, ["@clock=1790000000.999510884", "ready"])
case("aslist_ready_clock_from", AL_DEFER, ["@clock=1790000000.999510885", "ready"])

# ---- S22.6: `blocked` text, `--detailed`, and `--wrap`
case("aslist_blocked_empty", ONE, ["blocked"])
case("aslist_blocked_one", jsonl(issue("a-1", title="Blocker"), issue("a-2", title="Waiting", dependencies=[dep("a-2", "a-1")])), ["blocked"])
case("aslist_blocked_many", AL_BLOCKED, ["blocked"])
case("aslist_blocked_dup", AL_BLOCKED_DUP, ["blocked"])
case("aslist_blocked_limit_1", AL_BLOCKED, ["blocked", "--limit", "1"])
case("aslist_blocked_limit_51", AL_BLOCKED_51, ["blocked"])
case("aslist_blocked_limit_0", AL_BLOCKED_51, ["blocked", "--limit", "0"])
case("aslist_blocked_detailed", AL_BLOCKED, ["blocked", "--detailed"])
case("aslist_blocked_detailed_dup", AL_BLOCKED_DUP, ["blocked", "--detailed"])
case("aslist_blocked_wrap", AL_BLOCKED, ["blocked", "--wrap"])
case("aslist_blocked_wrap_bounds", AL_BLOCKED_BOUNDS, ["blocked", "--wrap"])
case("aslist_blocked_detailed_wrap", AL_BLOCKED, ["blocked", "--detailed", "--wrap"])
case("aslist_blocked_wrap_nodet_wide_blk", jsonl(
    issue("a-1", title="漢" * 60), issue("a-2", title="short ascii", dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--wrap"])
case("aslist_blocked_wrap_wide", jsonl(
    issue("a-1", title="Blocker"), issue("a-2", title="A" * 50 + "漢字" * 10, dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--wrap"])
case("aslist_blocked_detailed_wrap_wide", jsonl(
    issue("a-1", title="Blocker " + "漢" * 30), issue("a-2", title="short", dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--detailed", "--wrap"])
case("aslist_blocked_wrap_wide_past_limit", jsonl(
    issue("a-1", title="Blocker"),
    issue("a-2", title="short ascii", priority=0, dependencies=[dep("a-2", "a-1")]),
    issue("a-3", title="漢" * 40, priority=2, dependencies=[dep("a-3", "a-1")]),
), ["blocked", "--wrap", "--limit", "1"])
case("aslist_blocked_format_text", AL_BLOCKED_DUP, ["blocked", "--format", "text"])
case("aslist_blocked_format_csv", ONE, ["blocked", "--format", "csv"])
case("aslist_blocked_stats", AL_BLOCKED_DUP, ["blocked", "--stats"])
case("aslist_blocked_quiet", AL_BLOCKED_DUP, ["blocked", "-q"])
case("aslist_blocked_bad_line", ONE + "{\n", ["blocked"])

# ---- S22.7: `search` text and CSV
case("aslist_search_found", AL_SEARCH, ["search", "alpha"])
case("aslist_search_all", AL_SEARCH, ["search", "alpha", "--all"])
case("aslist_search_none", AL_SEARCH, ["search", "zzzz"])
case("aslist_search_none_hidden", AL_SEARCH, ["search", "closed"])
case("aslist_search_limit", AL_SEARCH, ["search", "alpha", "--limit", "1"])
case("aslist_search_limit_exact", AL_SEARCH, ["search", "alpha", "--limit", "4"])
case("aslist_search_limit_51", AL_SEARCH_51, ["search", "match"])
case("aslist_search_limit_0", AL_SEARCH_51, ["search", "match", "--limit", "0"])
case("aslist_search_long", AL_SEARCH, ["search", "alpha", "--long"])
case("aslist_search_pretty", AL_SEARCH, ["search", "alpha", "--pretty"])
case("aslist_search_tree", AL_SEARCH, ["search", "alpha", "--tree"])
case("aslist_search_wrap", AL_SEARCH, ["search", "alpha", "--wrap"])
case("aslist_search_stats", AL_SEARCH, ["search", "alpha", "--stats"])
case("aslist_search_fields_text", AL_SEARCH, ["search", "alpha", "--fields", "bogus"])
case("aslist_search_query_white_ctrl", AL_SEARCH, ["search", "\u3000a\tb\u00a0"])
case("aslist_search_no_db", AL_SEARCH, ["search", "alpha", "--no-db"])
case("aslist_search_format_text", AL_SEARCH, ["search", "alpha", "--format", "text"])
case("aslist_search_csv", AL_SEARCH, ["search", "alpha", "--format", "csv"])
case("aslist_search_csv_fields", AL_SEARCH, ["search", "alpha", "--format", "csv", "--fields", "id,title", "--limit", "1", "--all"])
case("aslist_search_csv_empty", AL_SEARCH, ["search", "zzzz", "--format", "csv"])
case("aslist_search_csv_no_db", AL_SEARCH, ["search", "alpha", "--format", "csv", "--no-db"])
case("aslist_search_quiet", AL_SEARCH, ["search", "alpha", "-q"])
case("aslist_search_csv_quiet", AL_SEARCH, ["search", "alpha", "--format", "csv", "-q"])
case("aslist_search_empty", AL_SEARCH, ["search", "   "])
case("aslist_search_empty_csv", AL_SEARCH, ["search", "   ", "--format", "csv"])
case("aslist_search_empty_quiet", AL_SEARCH, ["search", "   ", "-q"])
case("aslist_search_limit_max", AL_SEARCH, ["search", "alpha", "--limit", "9223372036854775807"])
case("aslist_search_limit_max_csv", AL_SEARCH, ["search", "alpha", "--format", "csv", "--limit", "9223372036854775807"])
case("aslist_search_wide", AL_SEARCH, ["search", "café"])
case("aslist_search_bad_line", ONE + "{\n", ["search", "a"])

# ---- S22.8: format environment variables, terminal, and refused forms
case("aslist_env_list_json_over_text", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--format", "text"])
case("aslist_env_list_json_over_csv", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--format", "csv"])
case("aslist_env_list_toon_under_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "text"])
case("aslist_env_list_toon_under_csv", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "csv"])
case("aslist_env_list_csv", ONE, ["@BR_OUTPUT_FORMAT=csv", "list"])
case("aslist_env_list_plain", ONE, ["@BR_OUTPUT_FORMAT=plain", "list"])
case("aslist_env_list_toon_default_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "list"])
case("aslist_env_list_bad_then_csv", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=csv", "list"])
case("aslist_env_list_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "-q"])
case("aslist_env_list_toon_quiet", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "-q"])
case("aslist_env_list_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "list"])
case("aslist_env_ready_json_over_text", ONE, ["@BR_OUTPUT_FORMAT=json", "ready", "--format", "text"])
case("aslist_env_ready_csv_to_text", ONE, ["@BR_OUTPUT_FORMAT=csv", "ready"])
case("aslist_env_ready_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready"])
case("aslist_env_blocked_json_over_text", ONE, ["@BR_OUTPUT_FORMAT=json", "blocked", "--format", "text"])
case("aslist_env_blocked_csv_to_text", ONE, ["@BR_OUTPUT_FORMAT=csv", "blocked"])
case("aslist_env_blocked_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "blocked"])
case("aslist_env_search_json_over_text", ONE, ["@BR_OUTPUT_FORMAT=json", "search", "a", "--format", "text"])
case("aslist_env_search_csv", ONE, ["@BR_OUTPUT_FORMAT=csv", "search", "a"])
case("aslist_env_search_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "search", "a"])
case("aslist_env_list_json_fields", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id"])
case("aslist_search_fields_json", ONE, ["search", "a", "--fields", "id", "--json"])
case("aslist_list_format_toon", ONE, ["list", "--format", "toon"])
case("aslist_blocked_format_toon", ONE, ["blocked", "--format", "toon"])
case("aslist_search_format_toon", ONE, ["search", "a", "--format", "toon"])
case("aslist_tty_list", ONE, ["@tty", "list"])
case("aslist_tty_list_nocolor", ONE, ["@tty", "list", "--no-color"])
case("aslist_tty_ready", ONE, ["@tty", "ready"])
case("aslist_tty_blocked", AL_BLOCKED_DUP, ["@tty", "blocked"])
case("aslist_tty_search", ONE, ["@tty", "search", "a"])
case("aslist_tty_list_quiet", ONE, ["@tty", "list", "-q"])
case("aslist_tty_list_json", ONE, ["@tty", "list", "--json"])
