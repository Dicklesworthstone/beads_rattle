# S36: TOON output (`--format toon`, `--stats`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`) for every command in the port.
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
TOON_DOT_ID = jsonl(issue("a-1.2", title="Dotted"))
TOON_SINGLE = jsonl(issue("a-1", title="007abc", prerequisites="pre1", agent_context="ctx1"))
TOON_PAIR = jsonl(issue("a-1", title="One"), issue("a-2", title="Two"))
TOON_DEP = jsonl(issue("a-1", title="One", dependencies=[dep("a-1", "a-2")]), issue("a-2", title="Two"))
TOON_CLOSED = jsonl(issue("a-1", title="Done", status="closed", closed_at=T))
TOON_CLOSED_PAIR = jsonl(issue("a-1", title="Open"), issue("a-2", title="Done", status="closed", closed_at=T))
TOON_ODD = jsonl(issue("a-1", title="é\u00a0", description="a\x01\x08\x0c\r\n\t\x1b\x7f\u0080\u0085\u009fb", compacted_at_commit=""))
TOON_EDGES = jsonl(
    issue("a-01", title=" lead"),
    issue("a-02", title="trail "),
    issue("a-03", title="\u00a0nbsp"),
    issue("a-04", title="a\u3000"),
    issue("a-05", title="true"),
    issue("a-06", title="false"),
    issue("a-07", title="null"),
    issue("a-08", title="True"),
    issue("a-09", title="-"),
    issue("a-10", title="-dash"),
    issue("a-11", title="0"),
    issue("a-12", title="-0"),
    issue("a-13", title="007"),
    issue("a-14", title="-05"),
    issue("a-15", title="007abc"),
    issue("a-16", title="1.5"),
    issue("a-17", title="1e5"),
    issue("a-18", title="1E-5"),
    issue("a-19", title="1e+5"),
    issue("a-20", title="1."),
    issue("a-21", title=".5"),
    issue("a-22", title="1e"),
    issue("a-23", title="1e+"),
    issue("a-24", title="a:b"),
    issue("a-25", title="a,b"),
    issue("a-26", title='a"b'),
    issue("a-27", title="a\\b"),
    issue("a-28", title="a[b"),
    issue("a-29", title="a]b"),
    issue("a-30", title="a{b"),
    issue("a-31", title="a}b"),
    issue("a-32", title="a\nb"),
    issue("a-33", title="a\rb"),
    issue("a-34", title="a\tb"),
    issue("a-35", title="a\u00a0b"),
    issue("a-36", title="é日本語😀"),
    issue("a-37", title="-007abc"),
    issue("a-38", title="0x10"),
    issue("a-39", title="+1"),
    issue("a-40", title="00"),
)
TOON_LIST_FULL = jsonl(
    issue("a-1", title="Full", description="d", design="ds", acceptance_criteria="ac", prerequisites="pre",
          notes="n", status="closed", priority=1, issue_type="bug", assignee="bob", owner="ann",
          estimated_minutes=30, created_by="me", closed_at=T, close_reason="done", closed_by_session="s1",
          due_at=T, defer_until=T, external_ref="EXT-1", source_system="sys", source_repo="repo",
          agent_context="ctx", original_type="task", compaction_level=2, compacted_at=T,
          compacted_at_commit="abc", original_size=99, sender="snd", pinned=True,
          labels=["l1", "007abc", "a:b"]),
)
TOON_SHOW_FULL = jsonl(
    issue("a-0", title="Parent"),
    issue("a-1", title="Main", acceptance_criteria="- [ ] todo\n- [x] done\n", labels=["l1", "l2"],
          dependencies=[dep("a-1", "a-0", kind="parent-child")], comments=[comment("a-1", text="hi")]),
    issue("a-2", title="Child", status="open", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
)
TOON_ROLLUP_CUSTOM = jsonl(issue("a-1"), issue("a-2", status="in-review", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
TOON_ROLLUP_DOT = jsonl(issue("a-1"), issue("a-2", status="a.b", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
TOON_ROLLUP_TRUE = jsonl(issue("a-1"), issue("a-2", status="true", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
TOON_ROLLUP_UNDER = jsonl(issue("a-1"), issue("a-2", status="_x9", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
TOON_ROLLUP_DIGIT = jsonl(issue("a-1"), issue("a-2", status="1st", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
TOON_ROLLUP_MANY = jsonl(
    issue("a-1"),
    issue("a-2", status="a.b", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", status="1st", dependencies=[dep("a-3", "a-1", kind="parent-child")]),
    issue("a-4", status="ok_key", dependencies=[dep("a-4", "a-1", kind="parent-child")]),
    issue("a-5", status="in-review", dependencies=[dep("a-5", "a-1", kind="parent-child")]),
)
TOON_CYCLES_BOTH = jsonl(
    issue("a-1", status="closed", closed_at=T, dependencies=[dep("a-1", "a-2")]),
    issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "a-1")]),
    issue("a-3", dependencies=[dep("a-3", "a-4")]),
    issue("a-4", dependencies=[dep("a-4", "a-3")]),
)
TOON_BIG_COMMENTS = jsonl(issue("a-1", comments=[comment("a-1", id=9007199254740993), comment("a-1", id=4611686018427387903)]))
TOON_DATED = jsonl(issue("a-1", title="Zoned", created_at="2026-01-02T05:04:05.123456+02:00", updated_at="2026-01-02T05:04:05.123456+02:00"))
TOON_LAST = {"last-touched": "a-1\nunknown\n"}

# ---- S36.1: Commands with --format toon and --stats (ready, blocked, list, show, search)
case("tooned_ready", TOON_RICH, ["ready", "--format", "toon"])
case("tooned_ready_stats", TOON_RICH, ["ready", "--format", "toon", "--stats"])
case("tooned_ready_empty", "", ["ready", "--format", "toon"])
case("tooned_ready_empty_stats", "", ["ready", "--format", "toon", "--stats"])
case("tooned_ready_one", ONE, ["ready", "--format", "toon"])
case("tooned_ready_dot", TOON_DOT_ID, ["ready", "--format", "toon"])
case("tooned_ready_dated", TOON_DATED, ["ready", "--format", "toon"])
case("tooned_ready_no_db", TOON_RICH, ["ready", "--format", "toon", "--no-db"])
case("tooned_ready_bad_line", ONE + "{\n", ["ready", "--format", "toon"])

case("tooned_blocked", TOON_RICH, ["blocked", "--format", "toon"])
case("tooned_blocked_stats", TOON_RICH, ["blocked", "--format", "toon", "--stats"])
case("tooned_blocked_empty", ONE, ["blocked", "--format", "toon"])
case("tooned_blocked_empty_stats", ONE, ["blocked", "--format", "toon", "--stats"])
case("tooned_blocked_max_limit", TOON_DEP, ["blocked", "--limit", "18446744073709551615", "--format", "toon"])
case("tooned_blocked_no_db", TOON_RICH, ["blocked", "--format", "toon", "--no-db"])

case("tooned_show", TOON_RICH, ["show", "a-1", "a-4", "--format", "toon"])
case("tooned_show_stats", TOON_RICH, ["show", "a-1", "a-4", "--format", "toon", "--stats"])
case("tooned_show_one", ONE, ["show", "a-1", "--format", "toon"])
case("tooned_show_full", TOON_SHOW_FULL, ["show", "a-1", "--format", "toon"])
case("tooned_show_dot", TOON_DOT_ID, ["show", "a-1.2", "--format", "toon"])
case("tooned_show_missing", ONE, ["show", "a-404", "--format", "toon"])
case("tooned_show_no_id", ONE, ["show", "--format", "toon"])
case("tooned_show_odd", TOON_ODD, ["show", "a-1", "--format", "toon", "--stats"])
case("tooned_show_big_comment", TOON_BIG_COMMENTS, ["show", "a-1", "--format", "toon"])

case("tooned_search", TOON_RICH, ["search", "a", "--format", "toon"])
case("tooned_search_stats", TOON_RICH, ["search", "a", "--format", "toon", "--stats"])
case("tooned_search_empty", ONE, ["search", "zzz", "--format", "toon"])
case("tooned_search_empty_stats", ONE, ["search", "zzz", "--format", "toon", "--stats"])
case("tooned_search_one", ONE, ["search", "a", "--format", "toon"])
case("tooned_search_max_limit", ONE, ["search", "a", "--limit", "9223372036854775806", "--format", "toon"])
case("tooned_search_no_db", TOON_RICH, ["search", "a", "--format", "toon", "--no-db"])

# ---- S36.2: `list` streamed TOON vs `tru` fallback with `--stats`
case("tooned_list_single", TOON_SINGLE, ["list", "--format", "toon"])
case("tooned_list_single_stats", TOON_SINGLE, ["list", "--format", "toon", "--stats"])
case("tooned_list_pair", TOON_PAIR, ["list", "--format", "toon"])
case("tooned_list_pair_stats", TOON_PAIR, ["list", "--format", "toon", "--stats"])
case("tooned_list_dep", TOON_DEP, ["list", "--format", "toon"])
case("tooned_list_dep_stats", TOON_DEP, ["list", "--format", "toon", "--stats"])
case("tooned_list_empty", "", ["list", "--format", "toon"])
case("tooned_list_empty_stats", "", ["list", "--format", "toon", "--stats"])
case("tooned_list_rich", TOON_RICH, ["list", "--format", "toon"])
case("tooned_list_rich_stats", TOON_RICH, ["list", "--format", "toon", "--stats"])
case("tooned_list_full", TOON_LIST_FULL, ["list", "-a", "--format", "toon"])
case("tooned_list_full_stats", TOON_LIST_FULL, ["list", "-a", "--format", "toon", "--stats"])
case("tooned_list_tomb", TOON_RICH, ["list", "--status", "tombstone", "--format", "toon"])
case("tooned_list_tomb_stats", TOON_RICH, ["list", "--status", "tombstone", "--format", "toon", "--stats"])
case("tooned_list_odd", TOON_ODD, ["list", "--format", "toon"])
case("tooned_list_odd_stats", TOON_ODD, ["list", "--format", "toon", "--stats"])
case("tooned_list_max_limit", ONE, ["list", "--limit", "18446744073709551615", "--format", "toon"])
case("tooned_list_max_limit_stats", ONE, ["list", "--limit", "18446744073709551615", "--format", "toon", "--stats"])
case("tooned_list_no_db", TOON_SINGLE, ["list", "--format", "toon", "--no-db"])

# ---- S36.3: Quoting, escaping, control characters, Unicode whitespace, numeric strings
case("tooned_edges_ready", TOON_EDGES, ["ready", "--format", "toon"])
case("tooned_edges_list", TOON_EDGES, ["list", "--format", "toon"])
case("tooned_edges_list_stats", TOON_EDGES, ["list", "--format", "toon", "--stats"])

# ---- S36.4: Key quoting and safe key folding (`rollup.descendants`)
case("tooned_fold_open", TOON_SHOW_FULL, ["show", "a-1", "--format", "toon"])
case("tooned_fold_true", TOON_ROLLUP_TRUE, ["show", "a-1", "--format", "toon"])
case("tooned_fold_under", TOON_ROLLUP_UNDER, ["show", "a-1", "--format", "toon"])
case("tooned_fold_custom", TOON_ROLLUP_CUSTOM, ["show", "a-1", "--format", "toon"])
case("tooned_fold_dot", TOON_ROLLUP_DOT, ["show", "a-1", "--format", "toon"])
case("tooned_fold_digit", TOON_ROLLUP_DIGIT, ["show", "a-1", "--format", "toon"])
case("tooned_fold_many", TOON_ROLLUP_MANY, ["show", "a-1", "--format", "toon"])

# ---- S36.5: Commands without `--format` via `BR_OUTPUT_FORMAT` and `TOON_DEFAULT_FORMAT`
case("tooned_comments_env", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-4"])
case("tooned_comments_list_env", TOON_RICH, ["@TOON_DEFAULT_FORMAT=toon", "comments", "list", "a-4"])
case("tooned_comments_empty_env", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-1"])
case("tooned_comments_big_env", TOON_BIG_COMMENTS, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-1"])
case("tooned_comments_missing_env", ONE, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-404"])
case("tooned_comments_format_err", ONE, ["comments", "a-1", "--format", "toon"])

case("tooned_cycles_env", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles"])
case("tooned_cycles_none_env", ONE, ["@TOON_DEFAULT_FORMAT=toon", "dep", "cycles"])
case("tooned_cycles_both_env", TOON_CYCLES_BOTH, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles", "--include-closed"])
case("tooned_cycles_format_err", ONE, ["dep", "cycles", "--format", "toon"])

case("tooned_label_env", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "label", "list-all"])
case("tooned_label_empty_env", "", ["@TOON_DEFAULT_FORMAT=toon", "label", "list-all"])
case("tooned_label_env_json", TOON_RICH, ["@BR_OUTPUT_FORMAT=json", "label", "list-all"])
case("tooned_label_env_tty", TOON_RICH, ["@tty", "@BR_OUTPUT_FORMAT=toon", "label", "list-all"])

# ---- S36.6: Writes and `sync` via `BR_OUTPUT_FORMAT` and `TOON_DEFAULT_FORMAT`
case("tooned_add_env", ONE, ["@clock=1790000000.123456789", "@BR_OUTPUT_FORMAT=toon", "comments", "add", "a-1", "hi:there\nline2\rcr\x1b"])
case("tooned_add_env_no_db", ONE, ["@TOON_DEFAULT_FORMAT=toon", "comments", "add", "a-1", "hi", "--no-db"])
case("tooned_add_env_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "comments", "add", "a-1", "hi", "-q"])

case("tooned_update_env", TOON_PAIR, ["@BR_OUTPUT_FORMAT=toon", "update", "a-1", "a-2", "--title", "Same"])
case("tooned_update_check_env", jsonl(issue("a-1", acceptance_criteria="- [ ] one\n- [ ] two")),
     ["@TOON_DEFAULT_FORMAT=toon", "update", "a-1", "--check-acceptance", "1"])
case("tooned_update_env_noid", bundle(**{"issues.jsonl": ONE} | TOON_LAST),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "update", "--title", "New"])
case("tooned_update_env_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "update", "a-1", "--title", "New", "-q"])

case("tooned_close_env", ONE, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-1"])
case("tooned_close_next_env", TOON_DEP, ["@BR_OUTPUT_FORMAT=toon", "close", "a-2", "--suggest-next"])
case("tooned_close_env_noid", bundle(**{"issues.jsonl": ONE} | TOON_LAST),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "close"])
case("tooned_close_env_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", "-q"])

case("tooned_create_env", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "New: issue"])
case("tooned_create_env_tty", ONE, ["@tty", "@TOON_DEFAULT_FORMAT=toon", "create", "New issue"])
case("tooned_create_env_silent", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "New issue", "--silent"])
case("tooned_create_env_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "New issue", "-q"])

case("tooned_link_env", TOON_PAIR, ["@TOON_DEFAULT_FORMAT=toon", "dep", "add", "a-1", "a-2"])
case("tooned_link_env_q", TOON_PAIR, ["@BR_OUTPUT_FORMAT=toon", "dep", "add", "a-1", "a-2", "-q"])
case("tooned_unlink_env", TOON_DEP, ["@BR_OUTPUT_FORMAT=toon", "dep", "remove", "a-1", "a-2"])
case("tooned_unlink_missing_env", TOON_PAIR, ["@BR_OUTPUT_FORMAT=toon", "dep", "remove", "a-1", "a-2"])

case("tooned_reopen_env", TOON_CLOSED, ["@TOON_DEFAULT_FORMAT=toon", "reopen", "a-1"])
case("tooned_reopen_mixed_env", TOON_CLOSED_PAIR, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", "a-2"])
case("tooned_reopen_env_noid", bundle(**{"issues.jsonl": TOON_CLOSED} | TOON_LAST),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "reopen"])
case("tooned_reopen_env_q", TOON_CLOSED, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", "-q"])

case("tooned_sync_status_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "sync", "--status"])
case("tooned_sync_status_env_toon_tty", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "sync", "--status"])
case("tooned_sync_status_env_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "sync", "--status"])
case("tooned_sync_flush_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "sync", "--flush-only"])
case("tooned_sync_flush_env_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "sync", "--flush-only"])

# ---- S36.7: Precedence of `--format`, `--json`, `--robot`, `-q`, `@tty`, and environment variables
case("tooned_prec_upper_spaces", ONE, ["@BR_OUTPUT_FORMAT= TOON ", "ready"])
case("tooned_prec_fallback", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "ready"])
case("tooned_prec_env_json_over_format_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "ready", "--format", "toon", "--stats"])
case("tooned_prec_env_json_q_format_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "ready", "-q", "--format", "toon"])
case("tooned_prec_json_over_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "--json", "--stats"])
case("tooned_prec_robot_over_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "--robot", "--stats"])
case("tooned_prec_format_json_over_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "--format", "json", "--stats"])
case("tooned_prec_env_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "-q"])
case("tooned_prec_env_json_q", ONE, ["@BR_OUTPUT_FORMAT=json", "ready", "-q"])
case("tooned_prec_env_toon_q_format_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "-q", "--format", "toon"])
case("tooned_prec_list_q_format_toon", ONE, ["list", "-q", "--format", "toon"])
case("tooned_prec_show_q_format_toon", ONE, ["show", "a-1", "-q", "--format", "toon"])
case("tooned_prec_search_q_format_toon", ONE, ["search", "a", "-q", "--format", "toon"])
case("tooned_prec_blocked_q_format_toon", TOON_DEP, ["blocked", "-q", "--format", "toon"])
case("tooned_prec_env_toon_reads_tty", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "show", "a-1", "--stats"])
case("tooned_prec_env_json_read", TOON_RICH, ["@BR_OUTPUT_FORMAT=json", "ready"])
case("tooned_prec_env_toon_comments_q", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-4", "-q"])
case("tooned_prec_env_toon_cycles_q", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles", "-q"])
case("tooned_prec_env_toon_label_q", TOON_RICH, ["@BR_OUTPUT_FORMAT=toon", "label", "list-all", "-q"])
