# Quick inspection of the 5 remaining spec diffs
_T1 = "2026-01-02T03:04:05Z"
_T2 = "2026-01-03T04:05:06Z"

_ALL = jsonl(
    issue("a-1", title="Open critical bug", status="open", priority=0, issue_type="bug",
          assignee="alice", labels=["fe", "urgent"], description="Crash on startup with bad input.",
          created_at=_T1, updated_at=_T1,
          comments=[comment("a-1", id=1, author="alice", text="Reproduced locally", created_at=_T1)]),
    issue("a-2", title="In progress high feat", status="in_progress", priority=1, issue_type="feature",
          assignee="bob", labels=["be"], description="Add streaming parser",
          created_at=_T1, updated_at=_T1),
    issue("a-3", title="Blocked med task", status="blocked", priority=2, issue_type="task",
          dependencies=[dep("a-3", "a-1")], created_at=_T1, updated_at=_T1),
    issue("a-4", title="Deferred low epic", status="deferred", priority=3, issue_type="epic",
          defer_until="2027-01-01T00:00:00Z", created_at=_T1, updated_at=_T1),
    issue("a-5", title="Closed backlog chore", status="closed", priority=4, issue_type="chore",
          closed_at=_T2, close_reason="done", created_at=_T1, updated_at=_T2),
    issue("a-6", title="Pinned docs", status="pinned", priority=2, issue_type="docs",
          created_at=_T1, updated_at=_T1),
    issue("a-7", title="Custom question", status="review", priority=2, issue_type="question",
          created_at=_T1, updated_at=_T1),
    issue("a-8", title="Tombstone", status="tombstone", priority=2, issue_type="customkind",
          deleted_at=_T2, created_at=_T1, updated_at=_T2),
)

_WIDE = jsonl(
    issue("w-1", title="日本語の長いタイトルと絵文字🚀✨を含むテスト課題で幅の折り返しと省略を確認するためのとても長い文字列",
          status="open", priority=0, issue_type="bug", assignee="éloïse",
          labels=["i18n", "cafe"],
          description="First line with 日本語 and café accents and enough words to wrap cleanly inside an eighty column panel border.",
          prerequisites="Check UTF-8 widths",
          acceptance_criteria="- [ ] Wraps cleanly\n- [x] Preserves ANSI",
          created_at=_T1, updated_at=_T1,
          comments=[
              comment("w-1", id=1, author="alice", text="First comment with café and 日本語", created_at=_T1),
              comment("w-1", id=2, author="bob", text="Second comment that is quite long and has plenty of words so that wrapping across panel lines is exercised", created_at=_T2),
          ]),
    issue("w-2", title="Child of wide issue", status="in_progress", priority=1, issue_type="task",
          dependencies=[dep("w-2", "w-1")], created_at=_T1, updated_at=_T1),
)

_TREE = jsonl(
    issue("t-1", title="Root issue", status="open", priority=1, dependencies=[dep("t-1", "t-2"), dep("t-1", "t-3")]),
    issue("t-2", title="Mid closed", status="closed", closed_at=_T2, priority=2, dependencies=[dep("t-2", "t-4")]),
    issue("t-3", title="Mid blocked", status="blocked", priority=0, dependencies=[dep("t-3", "t-4")]),
    issue("t-4", title="Leaf deferred", status="deferred", priority=3),
)

case("d_search_hi", _ALL, ["@tty", "search", "open"])
case("d_search_ctx", _ALL, ["@tty", "search", "startup"])
case("d_show_wrap", _WIDE, ["@tty", "show", "w-1"])
case("d_show_dumb", _ALL, ["@tty", "@TERM=DUMB", "show", "a-1", "a-4", "a-6"])
case("d_tree", _TREE, ["@tty", "dep", "tree", "t-1"])
case("d_cfg_user", ONE, ["@tty", "config", "list", "--user"])
