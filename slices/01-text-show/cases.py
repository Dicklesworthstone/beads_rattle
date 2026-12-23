# S21: text output of `show`, `comments`, `comments list`, and `dep cycles`, plus format/env/wrap/quiet/tty handling.

AST_FULL = jsonl(
    issue(
        "a-1",
        title="Main title",
        description="Line one.\nLine two.",
        design="Design text.",
        prerequisites="Prereq text.",
        acceptance_criteria="- [ ] first task\n- [x] done task",
        notes="Some notes.",
        status="in_progress",
        priority=1,
        issue_type="feature",
        assignee="bob",
        owner="alice",
        estimated_minutes=125,
        created_at="2026-01-02T03:04:05Z",
        updated_at="2026-01-05T06:07:08Z",
        due_at="2026-10-01T12:00:00Z",
        defer_until="2026-09-25T14:13:20Z",
        external_ref="GH-42",
        labels=["z", "a"],
        dependencies=[dep("a-1", "a-2", "blocks"), dep("a-1", "a-3", "related"), dep("a-1", "a-missing", "blocks")],
        comments=[
            comment("a-1", id=1, author="carol", text="First comment\nline 2\n", created_at="2026-01-03T04:05:06.789+02:00"),
            comment("a-1", id=2, author="dave", text="Second\n\n", created_at="2026-01-04T05:06:07Z"),
        ],
    ),
    issue("a-2", title="Blocker", priority=0),
    issue("a-3", title="Related", status="closed", closed_at="2026-01-06T00:00:00Z", close_reason="done it"),
    issue("a-4", title="Child open", status="open", dependencies=[dep("a-4", "a-1", "parent-child")]),
    issue("a-5", title="Child closed", status="closed", closed_at=T, dependencies=[dep("a-5", "a-1", "parent-child")]),
    issue("a-wisp-1", title="Ephemeral", ephemeral=True, dependencies=[dep("a-wisp-1", "a-1", "blocks")]),
)

# ---- S21.1: `show` header, statuses, priorities, types, owner, dates, estimates, closed, rollup
case("astext_show_min", ONE, ["show", "a-1"])
case("astext_show_full", AST_FULL, ["show", "a-1"])
case("astext_show_full_format_text", AST_FULL, ["show", "a-1", "--format", "text"])
case("astext_show_full_json", AST_FULL, ["show", "a-1", "--json"])
case("astext_show_full_format_json", AST_FULL, ["show", "a-1", "--format", "json"])

AST_STATES = jsonl(
    issue("a-1", status="open", priority=0, issue_type="bug"),
    issue("a-2", status="in_progress", priority=1, issue_type="feature"),
    issue("a-3", status="blocked", priority=2, issue_type="task"),
    issue("a-4", status="deferred", priority=3, issue_type="epic"),
    issue("a-5", status="draft", priority=4, issue_type="chore"),
    issue("a-6", status="closed", closed_at=T, issue_type="docs"),
    issue("a-7", status="tombstone", closed_at=T, close_reason="gone", issue_type="question"),
    issue("a-8", status="pinned", issue_type="custom"),
    issue("a-9", status="rework", issue_type="weird\t\x1b"),
    issue("a-10", status="", issue_type=""),
)
case("astext_show_states", AST_STATES, ["show", *(f"a-{n}" for n in range(1, 11))])

AST_EMPTY_OPT = jsonl(
    issue("a-1", description="", design="", prerequisites="", acceptance_criteria="", notes="", assignee="", owner="", external_ref="", estimated_minutes=0),
    issue("a-2", status="closed", close_reason="", estimated_minutes=1),
    issue("a-3", status="closed", estimated_minutes=45),
    issue("a-4", status="closed", estimated_minutes=60),
    issue("a-5", status="closed", estimated_minutes=61),
    issue("a-6", status="closed", estimated_minutes=120),
    issue("a-7", status="closed", estimated_minutes=525960),
    issue("a-8", status="open", closed_at=T, close_reason="ignored"),
)
case("astext_show_empty_opt", AST_EMPTY_OPT, ["show", *(f"a-{n}" for n in range(1, 9))])

# Owner fallback (USER vs owner vs BD_ACTOR)
case("astext_show_user_alice", ONE, ["@USER=alice", "show", "a-1"])
case("astext_show_user_empty", ONE, ["@USER=", "show", "a-1"])
case("astext_show_user_ctrl", ONE, ["@USER=a\tb\x1b", "show", "a-1"])
case("astext_show_user_overridden", jsonl(issue("a-1", owner="bob")), ["@USER=alice", "show", "a-1"])
case("astext_show_bd_actor_ignored", ONE, ["@BD_ACTOR=bob", "show", "a-1"])

# Dates: timezone rollovers, updated < created, closed without closed_at
AST_DATES = jsonl(
    issue("a-1", status="closed", created_at="2026-02-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z", closed_at="2026-03-01T23:59:59Z", close_reason="r"),
    issue("a-2", created_at="2026-01-01T00:30:00+02:00", updated_at="2026-12-31T23:30:00-02:00",
          due_at="2026-01-01T00:30:00+02:00", defer_until="2026-12-31T23:30:00-02:00"),
    issue("a-3", status="closed", created_at="2026-01-02T03:04:05Z", updated_at="2026-01-05T00:30:00+02:00"),
)
case("astext_show_dates", AST_DATES, ["show", "a-1", "a-2", "a-3"])

# Defer countdown boundaries (NOW = 1790000000 = 2026-09-21T14:13:20Z)
AST_DEFER = jsonl(
    issue("a-1", defer_until="2026-09-21T14:13:19Z"),
    issue("a-2", defer_until="2026-09-21T14:13:20Z"),
    issue("a-3", defer_until="2026-09-21T14:13:20.000000001Z"),
    issue("a-4", defer_until="2026-09-22T14:13:19.999999999Z"),
    issue("a-5", defer_until="2026-09-22T14:13:20Z"),
    issue("a-6", defer_until="2026-09-22T14:13:20.000000001Z"),
    issue("a-7", defer_until="2026-09-23T14:13:20Z"),
    issue("a-8", defer_until="2026-09-23T14:13:21Z"),
    issue("a-9", defer_until="2026-09-22T14:13:20.5Z"),
)
case("astext_show_defer", AST_DEFER, ["show", *(f"a-{n}" for n in range(1, 10))])
case("astext_show_defer_frac", AST_DEFER, ["@clock=1790000000.5", "show", "a-2", "a-3", "a-5", "a-6", "a-9"])

# Rollup variations: mixed, all-closed, custom status, grandchild, empty status child
AST_ROLLUP = jsonl(
    issue("e-1", issue_type="epic"),
    issue("e-2", issue_type="epic"),
    issue("c-1", status="closed", closed_at=T, dependencies=[dep("c-1", "e-1", "parent-child")]),
    issue("c-2", status="tombstone", closed_at=T, dependencies=[dep("c-2", "e-1", "parent-child")]),
    issue("c-3", status="", dependencies=[dep("c-3", "e-1", "parent-child")]),
    issue("c-4", status="blocked", dependencies=[dep("c-4", "e-2", "parent-child")]),
    issue("c-5", status="in_progress", dependencies=[dep("c-5", "c-4", "parent-child")]),
    issue("c-6", status="zeta", dependencies=[dep("c-6", "e-2", "parent-child")]),
)
case("astext_show_rollup", AST_ROLLUP, ["show", "e-1", "e-2"])

# ---- S21.2: `show` relations order, comments order, quotes, scripts, control characters, dotted ids
AST_RELS = jsonl(
    issue(
        "a-1.2",
        title="Child \"quoted\" 's' \\ 日本語 café",
        description="Short 日本語 and Привет and café line.",
        assignee="as\t\n\x1b",
        owner="ow\r\x07",
        external_ref="ref\x1b",
        dependencies=[
            dep("a-1.2", "b-1", "related"),
            dep("a-1.2", "b-2", "blocks"),
            dep("a-1.2", "b-3", "custom\t\x1b"),
            dep("a-1.2", "b-2", "discovered-from"),
        ],
        comments=[
            comment("a-1.2", id=5, author="second", text="late", created_at="2026-01-05T00:00:00Z"),
            comment("a-1.2", id=2, author="first", text="early", created_at="2026-01-02T00:00:59.999999999Z"),
            comment("a-1.2", id=1, author="tie1", text="same time 1", created_at="2026-01-03T00:00:00Z"),
            comment("a-1.2", id=3, author="tie3", text="same time 3", created_at="2026-01-03T00:00:00Z"),
        ],
    ),
    issue("b-1", title="Low prio", priority=3, created_at="2026-01-05T00:00:00Z"),
    issue("b-2", title="High prio", priority=1, created_at="2026-01-01T00:00:00Z"),
    issue("b-3", title="High newer", priority=1, created_at="2026-01-04T00:00:00Z", dependencies=[dep("b-3", "a-1.2", "waits-for")]),
    issue("b-4", title="Dep2", priority=0, dependencies=[dep("b-4", "a-1.2", "blocks")]),
)
case("astext_show_rels_order", AST_RELS, ["show", "A-1.2"])

AST_CTRL = jsonl(
    issue(
        "a-1",
        title="t\x01\x07\x08\t\n\x0b\x0c\r\x1b\x7f\u0080\u0085\u009b\u009f\u2028\u200b'\"\\",
        description="d\x01\x07\x08\t\n\x0b\x0c\r\x1b\x7f\u0080\u0085\u009b\u009f\u2028\u200b'\"\\",
        design="ds\r\x1b\u009b\t\nok",
        prerequisites="pr\r\x07\t\nok",
        acceptance_criteria="- [ ] ac\r\x1b\t\nok",
        notes="nt\r\x7f\t\nok",
        status="closed",
        closed_at=T,
        close_reason="cr\t\n\r\x1b\u009b",
        comments=[comment("a-1", author="au\t\n\r\x1b\u009b", text="body\t\n\r\x1b\u009b\r\n\n")],
    )
)
case("astext_show_ctrl", AST_CTRL, ["show", "a-1"])

# ---- S21.3: `show` wrapping (`--wrap`, `--no-wrap`, boundaries, DISC-036 non-ASCII long lines)
AST_WRAP = jsonl(
    issue(
        "a-1",
        description=" ".join(["word"] * 25) + "\n    " + " ".join(["indent"] * 20),
        design=" ".join(["des"] * 30),
        prerequisites=" ".join(["pre"] * 30),
        acceptance_criteria=" ".join(["acc"] * 30),
        notes=" ".join(["not"] * 30),
        comments=[comment("a-1", text=" ".join(["cword"] * 25))],
    )
)
case("astext_show_wrap_default", AST_WRAP, ["show", "a-1"])
case("astext_show_wrap_flag", AST_WRAP, ["show", "a-1", "--wrap"])
case("astext_show_no_wrap", AST_WRAP, ["show", "a-1", "--no-wrap"])
case("astext_show_wrap_conflict", AST_WRAP, ["show", "a-1", "--wrap", "--no-wrap"])

AST_WRAP_EDGE = jsonl(
    issue("a-1", description="a" * 100),
    issue("a-2", description="a" * 99 + " b"),
    issue("a-3", description="a" * 98 + " b"),
    issue("a-4", description="a" * 100 + " b"),
    issue("a-5", description="a" * 99 + "  b"),
    issue("a-6", description="a" * 100 + "  b"),
    issue("a-7", description=" " * 105),
    issue("a-8", description=" " * 99 + "ab cd"),
    issue("a-9", description=" " * 100 + "ab cd"),
    issue("a-10", description="a\n\nb\n"),
    issue("a-11", description="a" * 94 + "\x1b b"),
    issue("a-12", description="a" * 93 + "\x1b b"),
    issue("a-13", description="a" * 97 + "\t b"),
    issue("a-14", description="a" * 98 + "\t b"),
    issue("a-15", description="\t" + "a" * 97 + " b"),
    issue("a-16", description="\t" + "a" * 98 + " b"),
    issue("a-17", description="a" * 99 + " "),
    issue("a-18", description="a" * 100 + " "),
    issue("a-19", description="   " + "x" * 98 + " y"),
    issue("a-20", description="x" * 110),
)
case("astext_show_wrap_edge", AST_WRAP_EDGE, ["show", *(f"a-{n}" for n in range(1, 21))])
case("astext_show_wrap_cur_zero", jsonl(issue("a-1", description="a" * 100 + "  " + "b" * 100)), ["show", "a-1"])

AST_WIDE = jsonl(issue("a-1", description=" ".join(["café"] * 25)))
AST_WIDE_COMMENT = jsonl(issue("a-1", comments=[comment("a-1", text=" ".join(["日本語"] * 20))]))
AST_WIDE_COMB = jsonl(issue("a-1", description="e\u0301" * 50 + " z"))
AST_WIDE_SHORT = jsonl(issue("a-1", description=" ".join(["日本語"] * 10) + "\n" + " ".join(["word"] * 25)))
case("astext_show_wrap_wide", AST_WIDE, ["show", "a-1"])
case("astext_show_wrap_wide_comment", AST_WIDE_COMMENT, ["show", "a-1"])
case("astext_show_wrap_wide_comb", AST_WIDE_COMB, ["show", "a-1"])
case("astext_show_wrap_wide_no_wrap", AST_WIDE, ["show", "a-1", "--no-wrap"])
case("astext_show_wrap_wide_quiet", AST_WIDE, ["show", "a-1", "-q"])
case("astext_show_wrap_wide_short", AST_WIDE_SHORT, ["show", "a-1"])

AST_WRAP_PUNCT = jsonl(
    issue("a-1", description=" ".join(["—", "§", "→", "–", "…", "−", "≤", "×", "alpha"] * 12)),
)
case("astext_show_wrap_punct", AST_WRAP_PUNCT, ["show", "a-1"])

AST_WRAP_ZERO = jsonl(
    issue("a-1", description="a" * 50 + " " + "e\u0301" * 49 + " x"),
    issue("a-2", description="a" * 98 + " \u0301\u200b\u00ad\ufe0fb"),
    issue("a-3", description="a" * 98 + " \u0301\u200b\u00ad\ufe0fbb"),
)
case("astext_show_wrap_zero", AST_WRAP_ZERO, ["show", "a-1", "a-2", "a-3"])

AST_WRAP_CJK_EDGE = jsonl(
    issue("a-1", description="中" * 49 + " 中"),
    issue("a-2", description="a" * 97 + " 中 b"),
    issue("a-3", description="a" * 98 + " 中 b"),
    issue("a-4", description="中" * 25 + " " + "中" * 24 + " x"),
)
case("astext_show_wrap_cjk_edge", AST_WRAP_CJK_EDGE, ["show", "a-1", "a-2", "a-3", "a-4"])

AST_WRAP_CLASS3 = jsonl(
    issue("a-1", description="⚠" * 50 + " " + "⚠" * 49 + " x"),
    issue("a-2", description="⚠\ufe0f" * 49 + " ©\ufe0f"),
    issue("a-3", description="a" * 97 + " ©\ufe0f b"),
    issue("a-4", description="a" * 98 + " ©\ufe0f b"),
    issue("a-5", description="#\ufe0f" * 50 + " x"),
    issue("a-6", description="*\ufe0f" * 50 + " x"),
    issue("a-7", description="0\ufe0f" * 25 + "9\ufe0f" * 25 + " x"),
)
case("astext_show_wrap_class3", AST_WRAP_CLASS3, ["show", "a-1", "a-2", "a-3", "a-4", "a-5", "a-6", "a-7"])

AST_WRAP_CLASS4 = jsonl(
    issue("a-1", description="✅" * 49 + " 🚀"),
    issue("a-2", description="a" * 97 + " 🚀 b"),
    issue("a-3", description="a" * 98 + " 🚀 b"),
)
case("astext_show_wrap_class4", AST_WRAP_CLASS4, ["show", "a-1", "a-2", "a-3"])

AST_WRAP_ODD_INDENT = jsonl(
    issue("a-1", description="\u00a0\u00a0" + "a" * 96 + " b c"),
    issue("a-2", description="\u3000" + "a" * 96 + " b c"),
    issue("a-3", description="\u2003\u202f" + "x" * 97 + " y"),
)
case("astext_show_wrap_odd_indent", AST_WRAP_ODD_INDENT, ["show", "a-1", "a-2", "a-3"])

AST_SPECIAL_ZWJ = jsonl(issue("a-1", description="a" * 90 + " 👨‍👩‍👧 " + "b" * 20))
AST_SPECIAL_FLAG = jsonl(issue("a-1", description="a" * 90 + " 🇺🇸 " + "b" * 20))
AST_SPECIAL_ARABIC = jsonl(issue("a-1", description="a" * 90 + " ال " + "b" * 20))
AST_SPECIAL_COMMENT = jsonl(issue("a-1", comments=[comment("a-1", text="a" * 90 + " 👨‍👩‍👧 " + "b" * 20)]))
AST_SPECIAL_SHORT = jsonl(issue("a-1", description="🇺🇸 👨‍👩‍👧 ال\n" + " ".join(["word"] * 25)))
case("astext_show_wrap_special_zwj", AST_SPECIAL_ZWJ, ["show", "a-1"])
case("astext_show_wrap_special_flag", AST_SPECIAL_FLAG, ["show", "a-1"])
case("astext_show_wrap_special_arabic", AST_SPECIAL_ARABIC, ["show", "a-1"])
case("astext_show_wrap_special_comment", AST_SPECIAL_COMMENT, ["show", "a-1"])
case("astext_show_wrap_special_short", AST_SPECIAL_SHORT, ["show", "a-1"])
case("astext_show_wrap_special_no_wrap", AST_SPECIAL_ZWJ, ["show", "a-1", "--no-wrap"])
case("astext_show_wrap_special_quiet", AST_SPECIAL_ZWJ, ["show", "a-1", "-q"])
case("astext_show_wrap_special_json", AST_SPECIAL_ZWJ, ["show", "a-1", "--json"])

# Additional column-boundary wrapping cases at default 100 columns (`legacy/oracle.py` omits `COLUMNS` from ENVIRONMENT)
case("astext_show_wrap_cols_40", jsonl(issue("a-1", description="中" * 40 + " " + "a" * 19 + " b")), ["show", "a-1"])
case("astext_show_wrap_cols_20", jsonl(issue("a-1", description=" ".join(["a" * 20] * 5))), ["show", "a-1"])
case("astext_show_wrap_cols_19", jsonl(issue("a-1", description=" ".join(["a" * 19] * 6))), ["show", "a-1"])
case("astext_show_wrap_cols_bad", jsonl(issue("a-1", description="a" * 90 + "\x1b " + "中" * 3)), ["show", "a-1"])
case(
    "astext_show_wrap_cols_40_special",
    jsonl(issue("a-1", description="a" * 40 + " 🇺🇸 " + "b" * 70)),
    ["show", "a-1"],
)
case(
    "astext_show_wrap_cols_40_special_short",
    jsonl(issue("a-1", description="a" * 30 + " 🇺🇸")),
    ["show", "a-1"],
)

# ---- S21.4: `show` multiple ids, missing ids, empty tracker, bad line, last-touched, --no-db
case("astext_show_multi", AST_FULL, ["show", "a-1", "a-2"])
case("astext_show_dup", ONE, ["show", "a-1", "A-1"])
case("astext_show_missing", ONE, ["show", "a-99"])
case("astext_show_missing_among", AST_FULL, ["show", "a-1", "a-99"])
case("astext_show_missing_first", AST_FULL, ["show", "a-99", "a-1"])
case("astext_show_wisp", AST_FULL, ["show", "a-wisp-1"])
case("astext_show_part_id", ONE, ["show", "1"])
case("astext_show_empty_file", "", ["show", "a-1"])
case("astext_show_bad_line", ONE + "{\n", ["show", "a-1"])
case("astext_show_no_db", AST_FULL, ["show", "a-1", "--no-db"])
case("astext_show_no_id_none", ONE, ["show"])
case("astext_show_no_id_touched", bundle(**{"issues.jsonl": ONE, "last-touched": "a-1\nother\n"}), ["@bundle", "show"])
case("astext_show_no_id_touched_spaces", bundle(**{"issues.jsonl": ONE, "last-touched": "  A-1  \r\n"}), ["@bundle", "show"])
case("astext_show_no_id_touched_json", bundle(**{"issues.jsonl": ONE, "last-touched": "a-1\nother\n"}), ["@bundle", "show", "--json"])
case("astext_show_no_id_touched_quiet", bundle(**{"issues.jsonl": ONE, "last-touched": "a-1\n"}), ["@bundle", "show", "-q"])
case("astext_show_no_id_touched_blank", bundle(**{"issues.jsonl": ONE, "last-touched": "   \n"}), ["@bundle", "show"])
case("astext_show_no_id_touched_missing", bundle(**{"issues.jsonl": ONE, "last-touched": "a-99\n"}), ["@bundle", "show"])
case("astext_show_no_id_touched_big", bundle(**{"issues.jsonl": ONE, "last-touched": "a-1\n" + "x" * 4096}), ["@bundle", "show"])
case("astext_show_no_id_touched_notutf8", bundle(**{"issues.jsonl": ONE, "last-touched": "hex:" + b"a-1\n\xff".hex()}), ["@bundle", "show"])
case("astext_show_no_id_touched_part", bundle(**{"issues.jsonl": ONE, "last-touched": "1\n"}), ["@bundle", "show"])

# Stored DB with own comments (S6.4)
case("astext_show_db_own", stored("lived", lived()), ["@bundle", "show", "a-1"])
case("astext_comments_db_own", stored("lived", lived()), ["@bundle", "comments", "a-1"])

# ---- S21.5: `comments` and `comments list` as text
AST_CMTS = jsonl(
    issue("a-1", comments=[]),
    issue(
        "a-2.5",
        comments=[
            comment("a-2.5", id=10, author="bob", text="Second\n\n\n", created_at="2026-01-04T05:06:59.999999999Z"),
            comment("a-2.5", id=2, author="alice", text="First\nline 2\n", created_at="2026-01-01T00:30:00+02:00"),
            comment("a-2.5", id=2, author="alice", text="First\nline 2\n", created_at="2026-01-01T00:30:00+02:00"),
            comment("a-2.5", id=3, author="carol", text=" ".join(["longword"] * 20) + " 日本語 café", created_at="2026-01-03T12:00:00Z"),
        ],
    ),
    issue("a-wisp-1", ephemeral=True, comments=[comment("a-wisp-1", text="hidden")]),
)
for tag, cmd in (("comments", ["comments"]), ("clist", ["comments", "list"])):
    case(f"astext_{tag}_none", AST_CMTS, cmd + ["a-1"])
    case(f"astext_{tag}_some", AST_CMTS, cmd + ["A-2.5"])
    case(f"astext_{tag}_wrap", AST_CMTS, cmd + ["a-2.5", "--wrap"])
    case(f"astext_{tag}_no_db", AST_CMTS, cmd + ["a-2.5", "--no-db"])
    case(f"astext_{tag}_quiet", AST_CMTS, cmd + ["a-2.5", "-q"])
    case(f"astext_{tag}_verbose", AST_CMTS, cmd + ["a-2.5", "-v"])
    case(f"astext_{tag}_ctrl", AST_CTRL, cmd + ["a-1"])
    case(f"astext_{tag}_missing", AST_CMTS, cmd + ["a-99"])
    case(f"astext_{tag}_wisp", AST_CMTS, cmd + ["a-wisp-1"])
    case(f"astext_{tag}_empty_file", "", cmd + ["a-1"])
    case(f"astext_{tag}_bad_line", ONE + "{\n", cmd + ["a-1"])
    case(f"astext_{tag}_json", AST_CMTS, cmd + ["a-2.5", "--json"])
case("astext_comments_alias", AST_CMTS, ["comment", "a-2.5"])
case("astext_clist_alias", AST_CMTS, ["comment", "list", "a-2.5"])
case("astext_comments_no_id", ONE, ["comments"])
case("astext_clist_no_id", ONE, ["comments", "list"])
case("astext_comments_part_id", ONE, ["comments", "1"])

# ---- S21.6: `dep cycles` as text
AST_CYC_NONE = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", dependencies=[dep("a-2", "a-3", "related")]),
    issue("a-3", dependencies=[dep("a-3", "a-2", "related")]),
)
AST_CYC_ARCH = jsonl(
    issue("b-1", status="closed", closed_at=T, dependencies=[dep("b-1", "b-2")]),
    issue("b-2", status="tombstone", closed_at=T, dependencies=[dep("b-2", "b-1")]),
    issue("c-1", status="closed", closed_at=T, dependencies=[dep("c-1", "c-2")]),
    issue("c-2", status="closed", closed_at=T, dependencies=[dep("c-2", "c-1")]),
)
AST_CYC_MIX = jsonl(
    issue("a-1.1", dependencies=[dep("a-1.1", "a-2")]),
    issue("a-2", dependencies=[dep("a-2", "a-3")]),
    issue("a-3", dependencies=[dep("a-3", "a-1.1")]),
    issue("b-1", status="closed", closed_at=T, dependencies=[dep("b-1", "b-2")]),
    issue("b-2", status="closed", closed_at=T, dependencies=[dep("b-2", "b-1")]),
    issue("p-1", dependencies=[dep("p-1", "p-2", "parent-child")]),
    issue("p-2", dependencies=[dep("p-2", "p-1", "parent-child")]),
)
case("astext_cycles_empty", "", ["dep", "cycles"])
case("astext_cycles_none", AST_CYC_NONE, ["dep", "cycles"])
case("astext_cycles_none_block", AST_CYC_NONE, ["dep", "cycles", "--blocking-only"])
case("astext_cycles_none_quiet", AST_CYC_NONE, ["dep", "cycles", "-q"])
case("astext_cycles_arch_hidden", AST_CYC_ARCH, ["dep", "cycles"])
case("astext_cycles_arch_hidden_block", AST_CYC_ARCH, ["dep", "cycles", "--blocking-only"])
case("astext_cycles_arch_shown", AST_CYC_ARCH, ["dep", "cycles", "--include-closed"])
case("astext_cycles_arch_shown_block", AST_CYC_ARCH, ["dep", "cycles", "--include-closed", "--blocking-only"])
case("astext_cycles_arch_shown_quiet", AST_CYC_ARCH, ["dep", "cycles", "--include-closed", "-q"])
case("astext_cycles_active", AST_CYC_MIX, ["dep", "cycles"])
case("astext_cycles_active_block", AST_CYC_MIX, ["dep", "cycles", "--blocking-only"])
case("astext_cycles_active_closed", AST_CYC_MIX, ["dep", "cycles", "--include-closed"])
case("astext_cycles_active_closed_block", AST_CYC_MIX, ["dep", "cycles", "--include-closed", "--blocking-only"])
case("astext_cycles_active_quiet", AST_CYC_MIX, ["dep", "cycles", "-q"])
case("astext_cycles_active_verbose", AST_CYC_MIX, ["dep", "cycles", "-v"])
case("astext_cycles_active_no_db", AST_CYC_MIX, ["dep", "cycles", "--no-db"])
case("astext_cycles_active_json", AST_CYC_MIX, ["dep", "cycles", "--json"])
case("astext_cycles_bad_line", ONE + "{\n", ["dep", "cycles"])
case("astext_cycles_self", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1")])), ["dep", "cycles"])

# ---- S21.7: formats, flags (--stats, -v, -q, --no-color), BR_OUTPUT_FORMAT, TOON_DEFAULT_FORMAT, TTY, display.color
case("astext_show_stats_text", ONE, ["show", "a-1", "--stats"])
case("astext_show_verbose_text", ONE, ["show", "a-1", "-v"])
case("astext_show_quiet_text", ONE, ["show", "a-1", "-q"])
case("astext_show_quiet_fmt_text", ONE, ["show", "a-1", "-q", "--format", "text"])
case("astext_show_quiet_fmt_json", ONE, ["show", "a-1", "-q", "--format", "json"])
case("astext_show_quiet_fmt_toon", ONE, ["show", "a-1", "-q", "--format", "toon"])
case("astext_show_fmt_toon", ONE, ["show", "a-1", "--format", "toon"])
case("astext_show_fmt_toon_json", ONE, ["show", "a-1", "--format", "toon", "--json"])
case("astext_show_fmt_text_json", ONE, ["show", "a-1", "--format", "text", "--json"])

case("astext_show_env_text", ONE, ["@BR_OUTPUT_FORMAT=text", "show", "a-1"])
case("astext_show_env_plain", ONE, ["@BR_OUTPUT_FORMAT=plain", "show", "a-1"])
case("astext_show_env_csv", ONE, ["@BR_OUTPUT_FORMAT=csv", "show", "a-1"])
case("astext_show_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "show", "a-1"])
case("astext_show_env_json_fmt_text", ONE, ["@BR_OUTPUT_FORMAT=json", "show", "a-1", "--format", "text"])
case("astext_show_env_json_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "show", "a-1", "--format", "toon"])
case("astext_show_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "show", "a-1", "-q"])
case("astext_show_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1"])
case("astext_show_env_toon_fmt_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1", "--format", "text"])
case("astext_show_env_toon_fmt_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1", "--format", "json"])
case("astext_show_env_toon_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1", "--json"])
case("astext_show_env_toon_quiet", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1", "-q"])
case("astext_show_env_toon_def_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "show", "a-1"])
case("astext_show_env_toon_def_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "show", "a-1"])
case("astext_show_env_toon_def_text", ONE, ["@TOON_DEFAULT_FORMAT=text", "show", "a-1"])
case("astext_show_env_bogus_then_toon", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "show", "a-1"])
case("astext_show_env_text_over_toon", ONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "show", "a-1"])

case("astext_show_tty", ONE, ["@tty", "show", "a-1"])
case("astext_show_tty_nocolor", ONE, ["@tty", "show", "a-1", "--no-color"])
case("astext_show_tty_env_nocolor", ONE, ["@tty", "@NO_COLOR=1", "show", "a-1"])
case("astext_show_tty_term_dumb", ONE, ["@tty", "@TERM=dumb", "show", "a-1"])
case("astext_show_tty_term_dumb_upper", ONE, ["@tty", "@TERM=DUMB", "show", "a-1"])
case("astext_show_tty_quiet", ONE, ["@tty", "show", "a-1", "-q"])
case("astext_show_tty_json", ONE, ["@tty", "show", "a-1", "--json"])
case("astext_show_disp_color_yaml", bundle(**{"issues.jsonl": ONE, "config.yaml": "display:\n  color: true\n"}), ["@bundle", "show", "a-1"])
case("astext_show_disp_color_env", ONE, ["@BD_DISPLAY_COLOR=true", "show", "a-1"])
case("astext_show_disp_color_env_nc", ONE, ["@BD_DISPLAY_COLOR=true", "show", "a-1", "--no-color"])
case("astext_show_disp_color_env_nocolor", ONE, ["@BD_DISPLAY_COLOR=true", "@NO_COLOR=1", "show", "a-1"])
case("astext_show_disp_color_env_dumb", ONE, ["@BD_DISPLAY_COLOR=true", "@TERM=dumb", "show", "a-1"])
case("astext_show_disp_color_env_dumb_upper", ONE, ["@BD_DISPLAY_COLOR=true", "@TERM=DUMB", "show", "a-1"])

case("astext_comments_env_json", AST_CMTS, ["@BR_OUTPUT_FORMAT=json", "comments", "a-2.5"])
case("astext_comments_env_json_q", AST_CMTS, ["@BR_OUTPUT_FORMAT=json", "comments", "a-2.5", "-q"])
case("astext_comments_env_json_flag_q", AST_CMTS, ["@BR_OUTPUT_FORMAT=json", "comments", "a-2.5", "--json", "-q"])
case("astext_comments_env_toon", AST_CMTS, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-2.5"])
case("astext_comments_env_toon_q", AST_CMTS, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-2.5", "-q"])
case("astext_comments_env_toon_json", AST_CMTS, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-2.5", "--json"])
case("astext_comments_env_toon_def_json", AST_CMTS, ["@TOON_DEFAULT_FORMAT=json", "comments", "list", "a-2.5"])
case("astext_comments_env_toon_def_toon", AST_CMTS, ["@TOON_DEFAULT_FORMAT=toon", "comments", "list", "a-2.5"])
case("astext_comments_env_text_over_toon", AST_CMTS, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "comments", "a-2.5"])
case("astext_comments_env_csv", AST_CMTS, ["@BR_OUTPUT_FORMAT=csv", "comments", "a-2.5"])
case("astext_comments_tty", AST_CMTS, ["@tty", "comments", "a-2.5"])
case("astext_comments_tty_none", AST_CMTS, ["@tty", "comments", "a-1"])
case("astext_comments_tty_nocolor", AST_CMTS, ["@tty", "comments", "a-2.5", "--no-color"])
case("astext_comments_tty_env_nocolor", AST_CMTS, ["@tty", "@NO_COLOR=1", "comments", "a-2.5"])
case("astext_comments_tty_term_dumb", AST_CMTS, ["@tty", "@TERM=dumb", "comments", "a-2.5"])
case("astext_comments_tty_term_dumb_upper", AST_CMTS, ["@tty", "@TERM=DUMB", "comments", "a-2.5"])
case("astext_comments_tty_quiet", AST_CMTS, ["@tty", "comments", "a-2.5", "-q"])
case("astext_comments_tty_json", AST_CMTS, ["@tty", "comments", "a-2.5", "--json"])

case("astext_cycles_env_json", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=json", "dep", "cycles"])
case("astext_cycles_env_json_q", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=json", "dep", "cycles", "-q"])
case("astext_cycles_env_json_flag_q", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=json", "dep", "cycles", "--json", "-q"])
case("astext_cycles_env_toon", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles"])
case("astext_cycles_env_toon_q", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles", "-q"])
case("astext_cycles_env_toon_json", AST_CYC_MIX, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles", "--json"])
case("astext_cycles_env_toon_def_json", AST_CYC_NONE, ["@TOON_DEFAULT_FORMAT=json", "dep", "cycles"])
case("astext_cycles_env_toon_def_toon", AST_CYC_NONE, ["@TOON_DEFAULT_FORMAT=toon", "dep", "cycles"])
case("astext_cycles_env_text_over_toon", AST_CYC_NONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "dep", "cycles"])
case("astext_cycles_env_csv", AST_CYC_NONE, ["@BR_OUTPUT_FORMAT=csv", "dep", "cycles"])
case("astext_cycles_tty", AST_CYC_MIX, ["@tty", "dep", "cycles"])
case("astext_cycles_tty_none", AST_CYC_NONE, ["@tty", "dep", "cycles"])
case("astext_cycles_tty_nocolor", AST_CYC_MIX, ["@tty", "dep", "cycles", "--no-color"])
case("astext_cycles_tty_env_nocolor", AST_CYC_MIX, ["@tty", "@NO_COLOR=1", "dep", "cycles"])
case("astext_cycles_tty_term_dumb", AST_CYC_MIX, ["@tty", "@TERM=dumb", "dep", "cycles"])
case("astext_cycles_tty_term_dumb_upper", AST_CYC_MIX, ["@tty", "@TERM=DUMB", "dep", "cycles"])
case("astext_cycles_tty_quiet", AST_CYC_MIX, ["@tty", "dep", "cycles", "-q"])
case("astext_cycles_tty_json", AST_CYC_MIX, ["@tty", "dep", "cycles", "--json"])
