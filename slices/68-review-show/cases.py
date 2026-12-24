# S88: Comprehensive review of `br show` across all fields, layouts, modes, ID forms, and DB states (`revshow_`).
import hashlib as _rs_hashlib
import json as _rs_json
import sqlite3 as _rs_sqlite3
import tempfile as _rs_tempfile
import zlib as _rs_zlib

_RS_T0 = "2026-01-01T00:00:00Z"
_RS_T1 = "2026-01-02T03:04:05Z"
_RS_T2 = "2026-02-03T04:05:06Z"
_RS_T3 = "2026-03-04T05:06:07Z"
# NOW = 1790000000 = 2026-09-21T14:13:20Z


def _rs_case(name, text, args):
    case("revshow_" + name, text, args)


def _rs_zhex_db(base_kind, sql_orders, jsonl_text, sync_meta=True, config_yaml="issue_prefix: zz\n", extra=None):
    files = {"config.yaml": config_yaml}
    if jsonl_text is not None:
        files["issues.jsonl"] = jsonl_text
    with _rs_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _rs_sqlite3.connect(str(p / "beads.db"))
        for sql in sql_orders:
            db.execute(sql)
        if sync_meta and jsonl_text is not None:
            h = _rs_hashlib.sha256(jsonl_text.encode("utf-8")).hexdigest()
            pairs = {}
            for line in jsonl_text.splitlines():
                s = line.strip()
                if s:
                    pairs[_rs_json.loads(s)["id"]] = _rs_hashlib.sha256(s.encode("utf-8")).hexdigest()
            rh = _rs_json.dumps(dict(sorted(pairs.items())), separators=(",", ":"))
            for k, v in (
                ("jsonl_content_hash", h),
                ("jsonl_row_hashes", rh),
                ("jsonl_row_receipt_version", "1"),
                ("needs_flush", "false"),
                ("jsonl_unimported_source", "false"),
            ):
                db.execute("DELETE FROM metadata WHERE key = ?", (k,))
                db.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, v))
            db.execute("DELETE FROM dirty_issues")
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        raw_db = (p / "beads.db").read_bytes()
        files["beads.db"] = "zhex:" + _rs_zlib.compress(raw_db, 9).hex()
    if extra:
        files.update(extra)
    return bundle(**files)


# ============================================================================
# 1. Kitchen-sink rich multi-issue tracker across all output modes & env flags
# ============================================================================
_RS_MD_DESC = (
    "# Overview\n\n"
    "Implement **fast** *streaming* `br show` with ~~legacy~~ cleanup and [docs](https://example.com).\n\n"
    "- first bullet point that is long enough to wrap nicely with a hanging indent\n"
    "- second item with `inline code` inside\n\n"
    "1. step one alpha beta gamma delta epsilon zeta\n"
    "2. step two\n\n"
    "- [x] completed checklist item\n"
    "- [ ] pending checklist item with enough words to trigger wrapping\n\n"
    "> quoted guidance line that wraps cleanly across narrow columns\n\n"
    "```rust\nfn main() { println!(\"ok\"); }\n```\n\n"
    "---"
)

_RS_FULL = jsonl(
    issue(
        "zz-epic",
        title="Platform Epic",
        issue_type="epic",
        status="open",
        priority=1,
        created_at=_RS_T0,
        updated_at=_RS_T1,
        agent_context='{"workflow":"strict","rules":["no-mocks"]}',
    ),
    issue(
        "zz-mid",
        title="Show Subsystem",
        issue_type="feature",
        status="in_progress",
        priority=1,
        created_at=_RS_T1,
        updated_at=_RS_T2,
        agent_context='{"scope":"show"}',
        dependencies=[dep("zz-mid", "zz-epic", "parent-child")],
    ),
    issue(
        "zz-blk",
        title="Blocking Dep",
        status="open",
        priority=0,
        created_at=_RS_T1,
    ),
    issue(
        "zz-rel",
        title="Related Issue",
        status="deferred",
        priority=2,
        created_at=_RS_T2,
    ),
    issue(
        "zz-disc",
        title="Origin Issue",
        status="closed",
        closed_at=_RS_T2,
        priority=3,
        created_at=_RS_T0,
    ),
    issue(
        "zz-wait",
        title="Waited Issue",
        status="blocked",
        priority=2,
        created_at=_RS_T3,
    ),
    issue(
        "zz-cblk",
        title="Cond Blocker",
        status="open",
        priority=1,
        created_at=_RS_T2,
    ),
    issue(
        "zz-cust",
        title="Custom Dep Target",
        status="open",
        priority=2,
        created_at=_RS_T1,
    ),
    issue(
        "zz-tombdep",
        title="Deleted Dep",
        status="tombstone",
        closed_at=_RS_T2,
        deleted_at=_RS_T2,
        deleted_by="alice",
        delete_reason="obsolete",
        original_type="task",
        priority=4,
        created_at=_RS_T0,
    ),
    issue(
        "zz-main",
        title="Full Featured Show Issue",
        issue_type="feature",
        status="in_progress",
        priority=1,
        assignee="bob",
        owner="alice",
        created_at=_RS_T1,
        updated_at=_RS_T3,
        due_at="2026-10-05T12:00:00Z",
        defer_until="2026-09-25T14:13:20Z",
        estimated_minutes=135,
        external_ref="JIRA-42",
        source_system="jira",
        source_repo="demo",
        sender="triage-bot",
        pinned=True,
        compaction_level=1,
        compacted_at=_RS_T2,
        compacted_at_commit="abc1234",
        original_size=4096,
        labels=["z-ui", "a-api", "m-core", "b-perf"],
        description=_RS_MD_DESC,
        design="Architecture uses a single pass over normalized rows with zero hidden mutation.",
        prerequisites="- [x] schema v19 verified\n- [ ] benchmark baseline captured",
        acceptance_criteria="- [x] JSON fields match br\n- [ ] Rich panel renders Markdown cleanly\n- [X] Wrapping honors COLUMNS",
        notes="Watch out for wide Unicode characters and indented continuation lines when wrapping.",
        dependencies=[
            dep("zz-main", "zz-mid", "parent-child"),
            dep("zz-main", "zz-blk", "blocks"),
            dep("zz-main", "zz-rel", "related"),
            dep("zz-main", "zz-disc", "discovered-from"),
            dep("zz-main", "zz-wait", "waits-for"),
            dep("zz-main", "zz-cblk", "conditional-blocks"),
            dep("zz-main", "zz-cust", "verifies"),
            dep("zz-main", "zz-tombdep", "duplicates"),
            dep("zz-main", "external:auth:sso", "blocks"),
        ],
        comments=[
            comment("zz-main", id=10, author="dave", text="Third comment with a long sentence that should wrap across lines when columns are narrow.", created_at=_RS_T3),
            comment("zz-main", id=2, author="alice", text="First comment", created_at=_RS_T1),
            comment("zz-main", id=5, author="bob", text="Same-second later id", created_at=_RS_T2),
            comment("zz-main", id=4, author="carol", text="Same-second earlier id", created_at=_RS_T2),
        ],
    ),
    issue("zz-ch1", title="Child One", status="in_progress", priority=1, created_at=_RS_T2,
          dependencies=[dep("zz-ch1", "zz-main", "parent-child")]),
    issue("zz-ch2", title="Child Two", status="blocked", priority=2, created_at=_RS_T2,
          dependencies=[dep("zz-ch2", "zz-main", "parent-child")]),
    issue("zz-ch3", title="Child Done", status="closed", closed_at=_RS_T3, close_reason="shipped", priority=2, created_at=_RS_T1,
          dependencies=[dep("zz-ch3", "zz-main", "parent-child")]),
    issue("zz-ch4", title="Child Tomb", status="tombstone", closed_at=_RS_T3, deleted_at=_RS_T3, priority=3, created_at=_RS_T1,
          dependencies=[dep("zz-ch4", "zz-main", "parent-child")]),
    issue("zz-gch1", title="Grandchild", status="open", priority=2, created_at=_RS_T3,
          dependencies=[dep("zz-gch1", "zz-ch1", "parent-child")]),
    issue("zz-dep1", title="Urgent Dependent", status="open", priority=0, created_at=_RS_T3,
          dependencies=[dep("zz-dep1", "zz-main", "blocks")]),
    issue("zz-dep2", title="Normal Dependent", status="open", priority=2, created_at=_RS_T1,
          dependencies=[dep("zz-dep2", "zz-main", "relates-to")]),
    issue("zz-dep3", title="Deleted Dependent", status="tombstone", closed_at=_RS_T3, deleted_at=_RS_T3, priority=1, created_at=_RS_T2,
          dependencies=[dep("zz-dep3", "zz-main", "supersedes")]),
)

for _name, _args in [
    ("full_json", ["show", "zz-main", "--json"]),
    ("full_fmt_json", ["show", "zz-main", "--format", "json"]),
    ("full_toon", ["show", "zz-main", "--format", "toon"]),
    ("full_toon_stats", ["show", "zz-main", "--format", "toon", "--stats"]),
    ("full_text", ["show", "zz-main"]),
    ("full_text_nowrap", ["show", "zz-main", "--no-wrap"]),
    ("full_text_wrap", ["show", "zz-main", "--wrap"]),
    ("full_quiet", ["show", "zz-main", "-q"]),
    ("full_quiet_json", ["show", "zz-main", "-q", "--json"]),
    ("full_quiet_fmt_text", ["show", "zz-main", "-q", "--format", "text"]),
    ("full_quiet_fmt_toon", ["show", "zz-main", "-q", "--format", "toon"]),
    ("full_nodb_json", ["show", "zz-main", "--no-db", "--json"]),
    ("full_nodb_text", ["show", "zz-main", "--no-db"]),
    ("full_nodb_toon", ["show", "zz-main", "--no-db", "--format", "toon"]),
    ("full_nodb_tty", ["@tty", "show", "zz-main", "--no-db"]),
    ("full_tty", ["@tty", "show", "zz-main"]),
    ("full_tty_nowrap", ["@tty", "show", "zz-main", "--no-wrap"]),
    ("full_tty_col50", ["@tty", "@COLUMNS=50", "show", "zz-main"]),
    ("full_tty_col120", ["@tty", "@COLUMNS=120", "show", "zz-main"]),
    ("full_tty_nocolor", ["@tty", "show", "zz-main", "--no-color"]),
    ("full_tty_env_nocolor", ["@tty", "@NO_COLOR=1", "show", "zz-main"]),
    ("full_tty_term_dumb", ["@tty", "@TERM=dumb", "show", "zz-main"]),
    ("full_tty_term_dumb_upper", ["@tty", "@TERM=DUMB", "show", "zz-main"]),
    ("full_tty_term_unknown", ["@tty", "@TERM=unknown", "show", "zz-main"]),
    ("full_col40", ["@COLUMNS=40", "show", "zz-main"]),
    ("full_col20", ["@COLUMNS=20", "show", "zz-main"]),
    ("full_col19", ["@COLUMNS=19", "show", "zz-main"]),
    ("full_tz_ny", ["@TZ=America/New_York", "show", "zz-main"]),
    ("full_tz_ny_json", ["@TZ=America/New_York", "show", "zz-main", "--json"]),
    ("full_env_toon", ["@BR_OUTPUT_FORMAT=toon", "show", "zz-main"]),
    ("full_env_toon_def", ["@TOON_DEFAULT_FORMAT=toon", "show", "zz-main"]),
    ("full_env_json", ["@BR_OUTPUT_FORMAT=json", "show", "zz-main"]),
]:
    _rs_case(_name, _RS_FULL, _args)

_rs_case("full_display_color_true", bundle(**{"issues.jsonl": _RS_FULL, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n"}),
         ["@bundle", "show", "zz-main"])
_rs_case("full_display_color_false_tty", bundle(**{"issues.jsonl": _RS_FULL, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: false\n"}),
         ["@bundle", "@tty", "show", "zz-main"])

# ============================================================================
# 2. All statuses, priorities, and issue types
# ============================================================================
_RS_VARIANTS = jsonl(
    issue("zz-s0", title="Open P0 Bug", status="open", priority=0, issue_type="bug"),
    issue("zz-s1", title="InProg P1 Feat", status="in_progress", priority=1, issue_type="feature"),
    issue("zz-s2", title="Blocked P2 Task", status="blocked", priority=2, issue_type="task"),
    issue("zz-s3", title="Deferred P3 Epic", status="deferred", priority=3, issue_type="epic"),
    issue("zz-s4", title="Draft P4 Chore", status="draft", priority=4, issue_type="chore"),
    issue("zz-s5", title="Closed Docs", status="closed", closed_at=_RS_T2, close_reason="done", priority=2, issue_type="docs"),
    issue("zz-s6", title="Tomb Question", status="tombstone", closed_at=_RS_T2, deleted_at=_RS_T2, deleted_by="u", delete_reason="rm", original_type="question", priority=2, issue_type="question"),
    issue("zz-s7", title="Pinned Custom", status="pinned", priority=1, issue_type="spike"),
    issue("zz-s8", title="Custom Status", status="review", priority=2, issue_type="task"),
    issue("zz-s9", title="Unicode Status", status="über", priority=2, issue_type="task"),
)
_rs_case("statuses_all_json", _RS_VARIANTS, ["show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9", "--json"])
_rs_case("statuses_all_text", _RS_VARIANTS, ["show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9"])
_rs_case("statuses_all_nodb_text", _RS_VARIANTS, ["show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9", "--no-db"])
_rs_case("statuses_all_tty", _RS_VARIANTS, ["@tty", "show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9"])
_rs_case("statuses_all_dumb_upper", _RS_VARIANTS, ["@tty", "@TERM=DUMB", "show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9"])
_rs_case("statuses_all_toon", _RS_VARIANTS, ["show", "zz-s0", "zz-s1", "zz-s2", "zz-s3", "zz-s4", "zz-s5", "zz-s6", "zz-s7", "zz-s8", "zz-s9", "--format", "toon"])

# ============================================================================
# 3. Header metadata fields, empty strings, defer countdowns, estimates, closed
# ============================================================================
_rs_case("owner_user_fallback", ONE, ["@USER=carol", "show", "a-1"])
_rs_case("owner_empty_db_text", jsonl(issue("a-1", owner="")), ["@USER=carol", "show", "a-1"])
_rs_case("owner_empty_db_json", jsonl(issue("a-1", owner="")), ["show", "a-1", "--json"])
_rs_case("owner_empty_nodb_text", jsonl(issue("a-1", owner="")), ["@USER=carol", "show", "a-1", "--no-db"])
_rs_case("owner_empty_nodb_json", jsonl(issue("a-1", owner="")), ["show", "a-1", "--no-db", "--json"])
_rs_case("assignee_empty_db_text", jsonl(issue("a-1", assignee="")), ["show", "a-1"])
_rs_case("assignee_empty_db_json", jsonl(issue("a-1", assignee="")), ["show", "a-1", "--json"])
_rs_case("assignee_empty_nodb_text", jsonl(issue("a-1", assignee="")), ["show", "a-1", "--no-db"])
_rs_case("assignee_empty_nodb_json", jsonl(issue("a-1", assignee="")), ["show", "a-1", "--no-db", "--json"])
_rs_case("assignee_empty_tty", jsonl(issue("a-1", assignee="")), ["@tty", "show", "a-1"])
_rs_case("extref_empty_text", jsonl(issue("a-1", external_ref="")), ["show", "a-1"])
_rs_case("extref_empty_nodb_json", jsonl(issue("a-1", external_ref="")), ["show", "a-1", "--no-db", "--json"])
_rs_case("due_offset_tz", jsonl(issue("a-1", due_at="2026-10-01T01:30:00+05:30")), ["show", "a-1"])
_rs_case("due_offset_json", jsonl(issue("a-1", due_at="2026-10-01T01:30:00+05:30")), ["show", "a-1", "--json"])

# Defer countdowns (#489) relative to NOW = 2026-09-21T14:13:20Z
_RS_DEFERS = jsonl(
    issue("zz-d0", title="Elapsed", status="deferred", defer_until="2026-09-20T14:13:20Z"),
    issue("zz-d1", title="ExactNow", status="deferred", defer_until="2026-09-21T14:13:20Z"),
    issue("zz-d2", title="Plus1s", status="open", defer_until="2026-09-21T14:13:21Z"),
    issue("zz-d3", title="Plus23h59m", status="deferred", defer_until="2026-09-22T14:12:20Z"),
    issue("zz-d4", title="Exact1d", status="open", defer_until="2026-09-22T14:13:20Z"),
    issue("zz-d5", title="Plus1d1s", status="deferred", defer_until="2026-09-22T14:13:21Z"),
    issue("zz-d6", title="Plus47h", status="open", defer_until="2026-09-23T13:13:20Z"),
    issue("zz-d7", title="Exact2d", status="deferred", defer_until="2026-09-23T14:13:20Z"),
    issue("zz-d8", title="Plus7d1h", status="closed", closed_at=_RS_T2, defer_until="2026-09-28T15:13:20Z"),
)
_rs_case("defer_all_text", _RS_DEFERS, ["show", "zz-d0", "zz-d1", "zz-d2", "zz-d3", "zz-d4", "zz-d5", "zz-d6", "zz-d7", "zz-d8"])
_rs_case("defer_all_nodb_text", _RS_DEFERS, ["show", "zz-d0", "zz-d1", "zz-d2", "zz-d3", "zz-d4", "zz-d5", "zz-d6", "zz-d7", "zz-d8", "--no-db"])
_rs_case("defer_subsec_clock", jsonl(issue("zz-d1", defer_until="2026-09-22T14:13:20Z")), ["@clock=1790000000.5", "show", "zz-d1"])
_rs_case("defer_subsec_over", jsonl(issue("zz-d1", defer_until="2026-09-22T14:13:20.5Z")), ["@clock=1790000000.1", "show", "zz-d1"])

# Estimates
_RS_EST = jsonl(
    issue("zz-e0", estimated_minutes=0),
    issue("zz-e1", estimated_minutes=1),
    issue("zz-e2", estimated_minutes=45),
    issue("zz-e3", estimated_minutes=60),
    issue("zz-e4", estimated_minutes=90),
    issue("zz-e5", estimated_minutes=125),
)
_rs_case("estimate_all_text", _RS_EST, ["show", "zz-e0", "zz-e1", "zz-e2", "zz-e3", "zz-e4", "zz-e5"])
_rs_case("estimate_all_json", _RS_EST, ["show", "zz-e0", "zz-e1", "zz-e2", "zz-e3", "zz-e4", "zz-e5", "--json"])
_rs_case("estimate_all_nodb_text", _RS_EST, ["show", "zz-e0", "zz-e1", "zz-e2", "zz-e3", "zz-e4", "zz-e5", "--no-db"])

# Closed & tombstone & bypass & ephemeral fields
_RS_CLOSED = jsonl(
    issue("zz-c1", status="closed", closed_at=_RS_T2, close_reason="fixed"),
    issue("zz-c2", status="closed", closed_at=_RS_T2),
    issue("zz-c3", status="closed", closed_at=_RS_T2, close_reason=""),
    issue("zz-c4", status="closed", updated_at=_RS_T3),
    issue("zz-c5", status="open", closed_at=_RS_T2, close_reason="reopened-stale"),
    issue("zz-c6", status="tombstone", updated_at=_RS_T3, deleted_at=_RS_T3, deleted_by="bob", delete_reason="dup", original_type="bug"),
    issue("zz-c7", status="closed", closed_at=_RS_T2, close_reason="override", bypassed_policy=True, bypass_reason="emergency", policy_gates_fired=["acceptance_checklist"]),
)
_rs_case("closed_variants_db_text", _RS_CLOSED, ["show", "zz-c1", "zz-c2", "zz-c3", "zz-c4", "zz-c5", "zz-c6", "zz-c7"])
_rs_case("closed_variants_db_json", _RS_CLOSED, ["show", "zz-c1", "zz-c2", "zz-c3", "zz-c4", "zz-c5", "zz-c6", "zz-c7", "--json"])
_rs_case("closed_variants_nodb_text", _RS_CLOSED, ["show", "zz-c1", "zz-c2", "zz-c3", "zz-c4", "zz-c5", "zz-c6", "zz-c7", "--no-db"])
_rs_case("closed_variants_nodb_json", _RS_CLOSED, ["show", "zz-c1", "zz-c2", "zz-c3", "zz-c4", "zz-c5", "zz-c6", "zz-c7", "--no-db", "--json"])

_RS_FLAGS = jsonl(
    issue("zz-f1", ephemeral=True, pinned=True, is_template=True, sender="bot", source_system="gh", source_repo="r"),
)
_rs_case("flags_nodb_json", _RS_FLAGS, ["show", "zz-f1", "--no-db", "--json"])
_rs_case("flags_nodb_text", _RS_FLAGS, ["show", "zz-f1", "--no-db"])

# Labels sorting / dedup DB vs --no-db
_RS_LBL = jsonl(issue("zz-l1", labels=["z-last", "a-first", "m-mid", "a-first"]))
_rs_case("labels_db_json", _RS_LBL, ["show", "zz-l1", "--json"])
_rs_case("labels_db_text", _RS_LBL, ["show", "zz-l1"])
_rs_case("labels_nodb_json", _RS_LBL, ["show", "zz-l1", "--no-db", "--json"])
_rs_case("labels_nodb_text", _RS_LBL, ["show", "zz-l1", "--no-db"])

# ============================================================================
# 4. Body sections, wrapping, sanitization, and Rich Markdown
# ============================================================================
_rs_case("desc_empty_db_text", jsonl(issue("a-1", description="")), ["show", "a-1"])
_rs_case("desc_empty_db_json", jsonl(issue("a-1", description="")), ["show", "a-1", "--json"])
_rs_case("desc_empty_nodb_text", jsonl(issue("a-1", description="")), ["show", "a-1", "--no-db"])
_rs_case("desc_empty_nodb_json", jsonl(issue("a-1", description="")), ["show", "a-1", "--no-db", "--json"])
_rs_case("desc_empty_tty", jsonl(issue("a-1", description="")), ["@tty", "show", "a-1"])

# Every body section individually & empty & pairs
_rs_case("sec_design_only", jsonl(issue("a-1", design="Design text")), ["show", "a-1"])
_rs_case("sec_prereq_only", jsonl(issue("a-1", prerequisites="Prereq text")), ["show", "a-1"])
_rs_case("sec_ac_only", jsonl(issue("a-1", acceptance_criteria="- [ ] one\n- [x] two\n- [X] three")), ["show", "a-1"])
_rs_case("sec_ac_only_json", jsonl(issue("a-1", acceptance_criteria="Intro\n- [ ] one\n  * [x] two\n1. [ ] three\n- [X] four")), ["show", "a-1", "--json"])
_rs_case("sec_ac_only_toon", jsonl(issue("a-1", acceptance_criteria="- [ ] one\n- [x] two")), ["show", "a-1", "--format", "toon"])
_rs_case("sec_notes_only", jsonl(issue("a-1", notes="Notes text")), ["show", "a-1"])
_rs_case("sec_all_empty_text", jsonl(issue("a-1", design="", prerequisites="", acceptance_criteria="", notes="")), ["show", "a-1"])
_rs_case("sec_all_empty_tty", jsonl(issue("a-1", design="", prerequisites="", acceptance_criteria="", notes="")), ["@tty", "show", "a-1"])
_rs_case("sec_all_four_tty", jsonl(issue("a-1", design="D", prerequisites="P", acceptance_criteria="A", notes="N")), ["@tty", "show", "a-1"])
_rs_case("sec_desc_and_notes", jsonl(issue("a-1", description="Desc", notes="Note")), ["show", "a-1"])
_rs_case("sec_prereq_and_ac_tty", jsonl(issue("a-1", prerequisites="- [x] p1", acceptance_criteria="- [ ] a1")), ["@tty", "show", "a-1"])

# Wrapping edge cases (piped text)
_RS_WRAP = jsonl(
    issue(
        "zz-w1",
        description=(
            "  indented line with several short words that wrap under indent\n"
            "                      deeply_indented_past_20_cols word1 word2 word3\n"
            "superlongunbrokenwordexceedingthirtycolumns next\n"
            "\ttabbed indent line with enough words to wrap over thirty\n"
            "double  spaces  between  words  keep  wrapping  cleanly\n"
            "CJK文字テスト漢字幅計算と絵文字🚀✨ wrapping test here"
        ),
        notes="short\n    four space indent wrapping past twenty cols easily",
    )
)
_rs_case("wrap_col30", _RS_WRAP, ["@COLUMNS=30", "show", "zz-w1"])
_rs_case("wrap_col20", _RS_WRAP, ["@COLUMNS=20", "show", "zz-w1"])
_rs_case("wrap_nowrap", _RS_WRAP, ["@COLUMNS=20", "show", "zz-w1", "--no-wrap"])
_rs_case("wrap_col30_nodb", _RS_WRAP, ["@COLUMNS=30", "show", "zz-w1", "--no-db"])

# Terminal control-character sanitization in every field
_RS_CTRL = jsonl(
    issue(
        "zz-ctrl",
        title="Bad\x1b[31mTitle\x07\r\tEnd",
        owner="own\x1b[1m\x07",
        assignee="asg\x07\r\t",
        external_ref="REF\x1b[2J",
        close_reason="why\x07\x1b",
        status="closed",
        closed_at=_RS_T2,
        labels=["lbl\x1b[32m", "tab\there", "bel\x07"],
        description="Line1\tTabbed\nLine2\rCR\x1b[31mESC\x07BEL\x7fDEL\u0085NEL",
        design="Des\x07\r\nOk",
        prerequisites="Pre\x1b[1m",
        acceptance_criteria="AC\x07",
        notes="Note\r\x1b",
        dependencies=[dep("zz-ctrl", "zz-peer", "bad\x07type")],
        comments=[comment("zz-ctrl", id=1, author="au\x07th", text="body\t\n\x1b[31m\x07\r")],
    ),
    issue("zz-peer", title="Peer\x07Title"),
)
_rs_case("ctrl_text", _RS_CTRL, ["show", "zz-ctrl"])
_rs_case("ctrl_nodb_text", _RS_CTRL, ["show", "zz-ctrl", "--no-db"])
_rs_case("ctrl_tty", _RS_CTRL, ["@tty", "show", "zz-ctrl"])

# Bullet-bracket pattern in title / description under colored plain text
_RS_BULLET = jsonl(
    issue("zz-bul", title="Check [● P1] badge", description="Line with [● P2] inside body\nAnother line"),
)
_rs_case("bullet_in_body_dumb_upper", _RS_BULLET, ["@tty", "@TERM=DUMB", "show", "zz-bul"])
_rs_case("bullet_in_body_display_color", bundle(**{"issues.jsonl": _RS_BULLET, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n"}),
         ["@bundle", "show", "zz-bul"])

# Rich @tty Markdown rendering cases (#529, #530 — PTY width is 80, inner width 76)
for _mname, _mdesc, _mextra in [
    ("md_headings", "# Title One\n\n## Section Two\n\n### Sub Three\n\nBody text.", []),
    ("md_inline_styles", "Use **bold**, *italic*, ~~strike~~, and `make build` then `x`.", []),
    ("md_code_wrap_narrow", "alpha beta gamma delta `make build` epsilon zeta eta theta iota kappa `long_identifier_name` lambda mu nu xi", []),
    ("md_bullet_wrap", "* alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma\n- one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen", []),
    ("md_ordered_wrap", "1. alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma\n2. second ordered list item with enough words to wrap past seventy six columns cleanly here", []),
    ("md_task_wrap", "- [ ] write the regression test first please so that this task item wraps past seventy six columns cleanly\n- [x] verify hanging indent width on a checked task list item that also wraps across multiple lines", []),
    ("md_nested_list", "- outer item\n  - inner list item with plenty of words so that it wraps past seventy six columns with proper hanging indent\n    - deep nested item wrapping past seventy six columns cleanly across two lines here too", []),
    ("md_blockquote", "> one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen", []),
    ("md_fenced_code", "Before:\n\n```rust\nfn add(a: i32, b: i32) -> i32 { a + b }\n```\n\nAfter.", []),
    ("md_link_rule", "See [the manual](https://example.com/docs) below.\n\n---\n\nDone.", []),
    ("md_nowrap_tty", "* alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma", ["--no-wrap"]),
    ("md_plain_no_trigger", "Plain prose without any special triggers wraps at panel width cleanly across two lines when exceeding seventy six columns.", []),
    ("md_plain_nowrap", "Plain prose without any special triggers stays on one line with nowrap even when exceeding seventy six columns.", ["--no-wrap"]),
    ("md_deep_indent_min", "    indented code line with four spaces\n\n- l1\n  - l2\n    - l3\n      - l4\n        - l5\n          - l6\n            - l7\n              - l8", []),
]:
    _rs_case(_mname, jsonl(issue("zz-md", title="MD", description=_mdesc)), ["@tty", *_mextra, "show", "zz-md"])

# ============================================================================
# 5. Dependencies, Dependents, External deps, Parent, Rollup, Comments
# ============================================================================
_RS_ALL_DEPS = jsonl(
    issue("zz-a", title="Target A", priority=1, created_at=_RS_T1),
    issue("zz-b", title="Target B", priority=1, created_at=_RS_T2),
    issue("zz-c", title="Target C", priority=1, created_at=_RS_T2),
    issue("zz-d", title="Target D", priority=0, created_at=_RS_T0),
    issue("zz-e", title="Target E", priority=3, created_at=_RS_T3),
    issue("zz-hub", title="Hub", priority=2, created_at=_RS_T1, dependencies=[
        dep("zz-hub", "zz-a", "blocks"),
        dep("zz-hub", "zz-a", "related"),
        dep("zz-hub", "zz-b", "replies-to"),
        dep("zz-hub", "zz-c", "caused-by"),
        dep("zz-hub", "zz-d", "parent-child"),
        dep("zz-hub", "zz-e", "parent-child"),
        dep("zz-hub", "zz-missing", "blocks"),
        dep("zz-hub", "external:svc:db", "blocks"),
        dep("zz-hub", "external:malformed", "related"),
    ]),
    issue("zz-in1", title="In 1", priority=1, created_at=_RS_T2, dependencies=[dep("zz-in1", "zz-hub", "blocks")]),
    issue("zz-in2", title="In 2", priority=1, created_at=_RS_T2, dependencies=[dep("zz-in2", "zz-hub", "discovered-from")]),
    issue("zz-in3", title="In 3", priority=1, created_at=_RS_T1, dependencies=[dep("zz-in3", "zz-hub", "waits-for")]),
)
_rs_case("deps_all_db_json", _RS_ALL_DEPS, ["show", "zz-hub", "--json"])
_rs_case("deps_all_db_text", _RS_ALL_DEPS, ["show", "zz-hub"])
_rs_case("deps_all_db_tty", _RS_ALL_DEPS, ["@tty", "show", "zz-hub"])
_rs_case("deps_all_nodb_json", _RS_ALL_DEPS, ["show", "zz-hub", "--no-db", "--json"])
_rs_case("deps_all_nodb_text", _RS_ALL_DEPS, ["show", "zz-hub", "--no-db"])

# Satisfied external dependency via external_projects in config.yaml
_RS_EXT_DEP_SRC = jsonl(
    issue("zz-ext", title="Needs Auth", dependencies=[dep("zz-ext", "external:other:cap1", "blocks")]),
)
_RS_EXT_OTHER = jsonl(
    issue("ot-1", title="Provides Cap1", status="closed", closed_at=_RS_T2, labels=["provides:cap1"]),
)
_RS_EXT_DB = _rs_zhex_db(
    "clean",
    [
        "DELETE FROM issues",
        "DELETE FROM labels",
        "DELETE FROM dependencies",
        "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, compaction_level, original_size) "
        "VALUES ('ot-1', 'Provides Cap1', '', '', '', '', 'closed', 2, 'task', '2026-01-02T03:04:05Z', '2026-02-03T04:05:06Z', '2026-02-03T04:05:06Z', '.', 0, 0)",
        "INSERT INTO labels (issue_id, label) VALUES ('ot-1', 'provides:cap1')",
    ],
    _RS_EXT_OTHER,
    sync_meta=True,
    config_yaml="issue_prefix: ot\n",
)
_RS_EXT_OTHER_FILES = _rs_json.loads(_RS_EXT_DB)
_RS_EXT_BUNDLE = bundle(
    **{
        "issues.jsonl": _RS_EXT_DEP_SRC,
        "config.yaml": "issue_prefix: zz\nexternal_projects:\n  other: extproj\n",
    },
    root={
        "extproj/.beads/beads.db": _RS_EXT_OTHER_FILES[".beads/beads.db"],
        "extproj/.beads/issues.jsonl": _RS_EXT_OTHER,
        "extproj/.beads/config.yaml": "issue_prefix: ot\n",
    },
)
_rs_case("ext_dep_satisfied_json", _RS_EXT_BUNDLE, ["@bundle", "show", "zz-ext", "--json"])
_rs_case("ext_dep_satisfied_text", _RS_EXT_BUNDLE, ["@bundle", "show", "zz-ext"])
_rs_case("ext_dep_satisfied_nodb_json", _RS_EXT_BUNDLE, ["@bundle", "show", "zz-ext", "--no-db", "--json"])

# Rollup edge cases: all-closed, cycle, custom status, custom workflow.statuses
_RS_ROLLUP_CLOSED = jsonl(
    issue("zz-p", title="Parent", status="open"),
    issue("zz-c1", title="C1", status="closed", closed_at=_RS_T2, dependencies=[dep("zz-c1", "zz-p", "parent-child")]),
    issue("zz-c2", title="C2", status="tombstone", closed_at=_RS_T2, deleted_at=_RS_T2, dependencies=[dep("zz-c2", "zz-p", "parent-child")]),
)
_rs_case("rollup_all_closed_json", _RS_ROLLUP_CLOSED, ["show", "zz-p", "--json"])
_rs_case("rollup_all_closed_text", _RS_ROLLUP_CLOSED, ["show", "zz-p"])
_rs_case("rollup_all_closed_tty", _RS_ROLLUP_CLOSED, ["@tty", "show", "zz-p"])

_RS_ROLLUP_CYCLE = jsonl(
    issue("zz-r1", title="R1", status="open", dependencies=[dep("zz-r1", "zz-r2", "parent-child")]),
    issue("zz-r2", title="R2", status="blocked", dependencies=[dep("zz-r2", "zz-r1", "parent-child")]),
)
_rs_case("rollup_cycle_json", _RS_ROLLUP_CYCLE, ["show", "zz-r1", "--json"])
_rs_case("rollup_cycle_text", _RS_ROLLUP_CYCLE, ["show", "zz-r1"])

_RS_ROLLUP_CUSTOM = jsonl(
    issue("zz-p", title="Parent", status="open"),
    issue("zz-c1", title="C1", status="qa", dependencies=[dep("zz-c1", "zz-p", "parent-child")]),
    issue("zz-c2", title="C2", status="review", dependencies=[dep("zz-c2", "zz-p", "parent-child")]),
    issue("zz-c3", title="C3", status="open", dependencies=[dep("zz-c3", "zz-p", "parent-child")]),
)
_rs_case("rollup_custom_default_json", _RS_ROLLUP_CUSTOM, ["show", "zz-p", "--json"])
_rs_case("rollup_custom_policy_json", bundle(**{
    "issues.jsonl": _RS_ROLLUP_CUSTOM,
    "policy.yaml": "workflow:\n  statuses:\n    - open\n    - review\n    - qa\n    - closed\n",
}), ["@bundle", "show", "zz-p", "--json"])
_rs_case("rollup_custom_policy_text", bundle(**{
    "issues.jsonl": _RS_ROLLUP_CUSTOM,
    "policy.yaml": "workflow:\n  statuses:\n    - open\n    - review\n    - qa\n    - closed\n",
}), ["@bundle", "show", "zz-p"])

# Comments ordering, multi-line wrapping, DB vs --no-db
_RS_CMTS = jsonl(
    issue("zz-cm", title="Talked", comments=[
        comment("zz-cm", id=9, author="zoe", text="Later comment with multiple lines\n  indented second line wrapping past thirty five columns easily", created_at=_RS_T3),
        comment("zz-cm", id=3, author="amy", text="Earlier same second high id", created_at=_RS_T1),
        comment("zz-cm", id=1, author="bob", text="Earlier same second low id", created_at=_RS_T1),
        comment("zz-cm", id=2, author="cal", text="Middle day", created_at=_RS_T2),
    ])
)
_rs_case("comments_db_json", _RS_CMTS, ["show", "zz-cm", "--json"])
_rs_case("comments_db_text_col35", _RS_CMTS, ["@COLUMNS=35", "show", "zz-cm"])
_rs_case("comments_nodb_json", _RS_CMTS, ["show", "zz-cm", "--no-db", "--json"])
_rs_case("comments_nodb_text", _RS_CMTS, ["show", "zz-cm", "--no-db"])

# ============================================================================
# 6. Inherited context (BR_INHERITED_CONTEXT=1 and config.yaml)
# ============================================================================
_RS_INH = jsonl(
    issue("zz-ep", title="Top Epic", issue_type="epic", agent_context='{"tier":"epic","must":["verify"]}'),
    issue("zz-pa", title="Mid Parent", issue_type="task", agent_context='{"tier":"parent"}',
          dependencies=[dep("zz-pa", "zz-ep", "parent-child")]),
    issue("zz-k1", title="Kid One", dependencies=[dep("zz-k1", "zz-pa", "parent-child")]),
    issue("zz-k2", title="Kid Two", dependencies=[dep("zz-k2", "zz-pa", "parent-child")]),
    issue("zz-ep2", title="Direct Epic", issue_type="epic", agent_context='raw non-json guidance'),
    issue("zz-k3", title="Direct Kid", dependencies=[dep("zz-k3", "zz-ep2", "parent-child")]),
    issue("zz-rt", title="NonEpic Root", issue_type="feature", agent_context='{"root":true}'),
    issue("zz-mid2", title="NoCtx Mid", dependencies=[dep("zz-mid2", "zz-rt", "parent-child")]),
    issue("zz-k4", title="Grandkid", dependencies=[dep("zz-k4", "zz-mid2", "parent-child")]),
    issue("zz-tpa", title="Tomb Parent", status="tombstone", closed_at=_RS_T2, deleted_at=_RS_T2, agent_context='{"skip":true}'),
    issue("zz-k5", title="Orphan Kid", dependencies=[dep("zz-k5", "zz-tpa", "parent-child")]),
)
_rs_case("inh_chain_json", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "--json"])
_rs_case("inh_chain_toon", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "--format", "toon"])
_rs_case("inh_chain_text", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1"])
_rs_case("inh_chain_tty", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "@tty", "show", "zz-k1"])
_rs_case("inh_siblings_text_dedup", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "zz-k2"])
_rs_case("inh_siblings_tty_dedup", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "@tty", "show", "zz-k1", "zz-k2"])
_rs_case("inh_siblings_json_nodedup", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "zz-k2", "--json"])
_rs_case("inh_direct_epic_raw", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k3"])
_rs_case("inh_nonepic_root", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k4", "--json"])
_rs_case("inh_tomb_parent_skip", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k5", "--json"])
_rs_case("inh_nodb_json", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "--no-db", "--json"])
_rs_case("inh_nodb_text", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "show", "zz-k1", "--no-db"])
_rs_case("inh_config_enabled", bundle(**{"issues.jsonl": _RS_INH, "config.yaml": "issue_prefix: zz\ninherited_context:\n  enabled: true\n"}),
         ["@bundle", "show", "zz-k1"])
_rs_case("inh_dumb_upper_color", _RS_INH, ["@BR_INHERITED_CONTEXT=1", "@tty", "@TERM=DUMB", "show", "zz-k1", "zz-k2"])

# ============================================================================
# 7. ID resolution (prefixes of others, partial, child IDs, order, last-touched)
# ============================================================================
_RS_IDS = jsonl(
    issue("zz-ab", title="Short AB"),
    issue("zz-abc", title="Medium ABC"),
    issue("zz-abcd", title="Long ABCD"),
    issue("xx-ab", title="Other Prefix AB"),
    issue("zz-64up6", title="Base Parent"),
    issue("zz-64up6.1", title="Child 1"),
    issue("zz-64up6.12", title="Child 12"),
)
for _iname, _iargs in [
    ("id_exact_prefix_of_other", ["show", "zz-ab", "--json"]),
    ("id_nopfx_exact_wins", ["show", "ab", "--json"]),
    ("id_nopfx_exact_abc", ["show", "abc", "--json"]),
    ("id_unique_substr", ["show", "bcd", "--json"]),
    ("id_ambig_substr", ["show", "bc", "--json"]),
    ("id_child_nopfx", ["show", "64up6.1", "--json"]),
    ("id_child_partial", ["show", "up6.1", "--json"]),
    ("id_child_12", ["show", "64up6.12", "--json"]),
    ("id_upper_padded", ["show", " ZZ-AB ", "--json"]),
    ("id_nodb_exact_nopfx", ["show", "ab", "--no-db", "--json"]),
    ("id_nodb_unique_substr", ["show", "bcd", "--no-db", "--json"]),
    ("id_nodb_child_partial", ["show", "up6.1", "--no-db", "--json"]),
    ("id_nodb_text_partial", ["show", "bcd", "--no-db"]),
    ("id_nodb_ambig", ["show", "bc", "--no-db", "--json"]),
    ("id_multi_order", ["show", "zz-abcd", "zz-ab", "zz-abc", "--json"]),
    ("id_multi_text", ["show", "zz-abcd", "zz-ab"]),
    ("id_multi_tty", ["@tty", "show", "zz-abcd", "zz-ab"]),
    ("id_duplicate_same", ["show", "zz-ab", "zz-ab", "--json"]),
    ("id_mixed_missing", ["show", "zz-ab", "zz-nope", "--json"]),
    ("id_after_dd", ["show", "--json", "--", "zz-ab"]),
]:
    _rs_case(_iname, _RS_IDS, _iargs)

_rs_case("last_touched_text", bundle(**{"issues.jsonl": _RS_IDS, "last-touched": "zz-abc\n"}), ["@bundle", "show"])
_rs_case("last_touched_json", bundle(**{"issues.jsonl": _RS_IDS, "last-touched": "zz-abc\n"}), ["@bundle", "show", "--json"])
_rs_case("last_touched_toon", bundle(**{"issues.jsonl": _RS_IDS, "last-touched": "zz-abc\n"}), ["@bundle", "show", "--format", "toon"])
_rs_case("last_touched_tty", bundle(**{"issues.jsonl": _RS_IDS, "last-touched": "zz-abc\n"}), ["@bundle", "@tty", "show"])
_rs_case("last_touched_missing", bundle(**{"issues.jsonl": _RS_IDS}), ["@bundle", "show", "--json"])

# ============================================================================
# 8. Databases beside JSONL (stored: and zhex: — newer, older, dirty, passing)
# ============================================================================
_rs_case("db_clean_text", stored("clean", ONE), ["@bundle", "show", "a-1"])
_rs_case("db_clean_tty", stored("clean", ONE), ["@bundle", "@tty", "show", "a-1"])
_rs_case("db_settled_text", stored("settled", None), ["@bundle", "show", "a-1"])
_rs_case("db_rich_text", stored("rich", None), ["@bundle", "show", "a-1"])
_rs_case("db_rich_tty", stored("rich", None), ["@bundle", "@tty", "show", "a-1"])
_rs_case("db_newer_text", stored("newer", jsonl(issue("a-1", title="OLDER_JSONL"))), ["@bundle", "show", "a-1"])
_rs_case("db_newer_json", stored("newer", jsonl(issue("a-1", title="OLDER_JSONL"))), ["@bundle", "show", "a-1", "--json"])
_rs_case("db_dirty_text", stored("dirty", ONE), ["@bundle", "show", "a-1"])
_rs_case("db_dirty_json", stored("dirty", ONE), ["@bundle", "show", "a-1", "--json"])
_rs_case("db_flush_needed_text", stored("flush_needed", None), ["@bundle", "show", "a-1"])
_rs_case("db_passing_text", stored("passing", None), ["@bundle", "show", "a-1"])
_rs_case("db_passing_tty", stored("passing", None), ["@bundle", "@tty", "show", "a-1"])
_rs_case("db_passing_json", stored("passing", None), ["@bundle", "show", "a-1", "--json"])
_rs_case("db_lived_passing_text", stored("lived_passing", None), ["@bundle", "show", "a-1"])
_rs_case("db_v18_text", stored("version_18", None), ["@bundle", "show", "a-1"])
_rs_case("db_v12_dirty_text", stored("version_12_dirty", None), ["@bundle", "show", "a-1"])
_rs_case("db_v12_dirty_json", stored("version_12_dirty", None), ["@bundle", "show", "a-1", "--json"])
_rs_case("db_merging_text", stored("merging", None), ["@bundle", "show", "a-1"])
_rs_case("db_tomb_text", stored("tomb", None), ["@bundle", "show", "a-1"])
_rs_case("db_bypassed_json", stored("bypassed", None), ["@bundle", "show", "a-1", "--json"])
_rs_case("db_bypassed_text", stored("bypassed", None), ["@bundle", "show", "a-1"])

# zhex: custom SQLite DB states (JSONL newer -> auto-import, DB dirty, unclosed tombstone, partial ID on passing)
_RS_ZHEX_OLDER_JSONL = jsonl(issue("zz-1", title="From Old JSONL"))
_RS_ZHEX_NEWER_JSONL = jsonl(issue("zz-1", title="From Newer JSONL", description="Updated in JSONL", labels=["fresh"]))
_rs_case("zhex_jsonl_newer_autoimport_json",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
             "VALUES ('zz-1', 'From Old DB', '', '', '', '', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z', '.', 0, 0)",
         ], _RS_ZHEX_NEWER_JSONL, sync_meta=False),
         ["@bundle", "show", "zz-1", "--json"])
_rs_case("zhex_jsonl_newer_autoimport_text",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
             "VALUES ('zz-1', 'From Old DB', '', '', '', '', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z', '.', 0, 0)",
         ], _RS_ZHEX_NEWER_JSONL, sync_meta=False),
         ["@bundle", "show", "zz-1"])

_RS_ZHEX_UNCLOSED_TOMB = jsonl(
    issue("zz-t1", title="Unclosed Tomb", status="tombstone", updated_at=_RS_T3, deleted_at=_RS_T3, deleted_by="br", delete_reason="merge", original_type="task"),
)
_rs_case("zhex_unclosed_tomb_text",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, deleted_at, deleted_by, delete_reason, original_type, source_repo, compaction_level, original_size) "
             "VALUES ('zz-t1', 'Unclosed Tomb', '', '', '', '', 'tombstone', 2, 'task', '2026-01-02T03:04:05Z', '2026-03-04T05:06:07Z', '2026-03-04T05:06:07Z', 'br', 'merge', 'task', '.', 0, 0)",
         ], _RS_ZHEX_UNCLOSED_TOMB, sync_meta=True),
         ["@bundle", "show", "zz-t1"])
_rs_case("zhex_unclosed_tomb_json",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, deleted_at, deleted_by, delete_reason, original_type, source_repo, compaction_level, original_size) "
             "VALUES ('zz-t1', 'Unclosed Tomb', '', '', '', '', 'tombstone', 2, 'task', '2026-01-02T03:04:05Z', '2026-03-04T05:06:07Z', '2026-03-04T05:06:07Z', 'br', 'merge', 'task', '.', 0, 0)",
         ], _RS_ZHEX_UNCLOSED_TOMB, sync_meta=True),
         ["@bundle", "show", "zz-t1", "--json"])

_rs_case("zhex_ephemeral_partial_json",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size, ephemeral) "
             "VALUES ('zz-eph9', 'Ephemeral Note', 'Temp body', '', '', '', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z', '.', 0, 0, 1)",
         ], "", sync_meta=True),
         ["@bundle", "show", "eph9", "--json"])
_rs_case("zhex_ephemeral_partial_text",
         _rs_zhex_db("clean", [
             "DELETE FROM issues",
             "INSERT INTO issues (id, title, description, design, acceptance_criteria, notes, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size, ephemeral) "
             "VALUES ('zz-eph9', 'Ephemeral Note', 'Temp body', '', '', '', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z', '.', 0, 0, 1)",
         ], "", sync_meta=True),
         ["@bundle", "show", "eph9"])

# ============================================================================
# 9. Write cases for `dbafter revshow_` (verify post-write DB state for `show`)
# ============================================================================
_rs_case("write_create_full", stored("clean", ONE), [
    "@bundle", "create", "Rich Created",
    "--description", "# Plan\n\nUse **bold** and `code`.",
    "--acceptance", "- [ ] check one\n- [x] check two",
    "--prerequisites", "- [x] ready",
    "--labels", "z-b,a-a",
    "--priority", "1",
    "--estimate", "90",
    "--external-ref", "EXT-9",
    "--assignee", "alice",
    "--owner", "bob",
    "--json",
])
_rs_case("write_update_rich", stored("clean", ONE), [
    "@bundle", "update", "a-1",
    "--description", "Updated **markdown** body",
    "--design", "New design",
    "--acceptance-criteria", "- [ ] first\n- [ ] second",
    "--prerequisites", "- [x] prereq",
    "--notes", "Some notes",
    "--assignee", "carol",
    "--external-ref", "JIRA-7",
    "--add-label", "ui",
    "--add-label", "api",
    "--json",
])
_rs_case("write_update_tick", stored("clean", jsonl(issue("a-1", updated_at=_RS_T2, acceptance_criteria="- [ ] step 1\n- [ ] step 2"))), [
    "@bundle", "update", "a-1", "--check-acceptance", "1", "--json",
])
_rs_case("write_comment_add", stored("clean", ONE), [
    "@bundle", "comments", "add", "a-1", "Detailed comment body", "--author", "alice", "--json",
])
_rs_case("write_dep_add_parent", stored("clean", jsonl(issue("a-1"), issue("a-2", updated_at=_RS_T2))), [
    "@bundle", "dep", "add", "a-2", "a-1", "--type", "parent-child", "--json",
])
_rs_case("write_label_add", stored("clean", ONE), [
    "@bundle", "label", "add", "a-1", "urgent", "--json",
])
_rs_case("write_defer", stored("clean", ONE), [
    "@bundle", "defer", "a-1", "--until", "2026-09-25T14:13:20Z", "--json",
])
_rs_case("write_close_reason", stored("clean", ONE), [
    "@bundle", "close", "a-1", "--reason", "verified", "--json",
])
_rs_case("write_reopen", stored("closed", None), [
    "@bundle", "reopen", "a-1", "--reason", "regression", "--json",
])
_rs_case("write_delete_tomb", stored("clean", jsonl(issue("a-1"), issue("a-2", updated_at=_RS_T2))), [
    "@bundle", "delete", "a-2", "--reason", "duplicate", "--json",
])
