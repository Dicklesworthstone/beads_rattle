# S52: Rich terminal output cases (`ttyp_`) covering all 11 DISCs, all statuses/priorities/types,
# empty lists, long & non-ASCII/wide titles, TERM=unknown/DUMB/dumb, NO_COLOR, --no-color, and display.color.
import sqlite3 as _ttyp_sqlite3
import tempfile as _ttyp_tempfile
import zlib as _ttyp_zlib


def _ttyp_with_sql(base_kind, orders, text=None, **more):
    files = {}
    with _ttyp_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _ttyp_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _ttyp_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


_TTYP_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_TTYP_GATE_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_TTYP_CAP_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)
_TTYP_SAVED_QUERY_DB = _ttyp_with_sql("clean", [
    "insert into config (key, value) values ('saved_query:mine', '{\"name\":\"mine\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{}}')",
], text=ONE)

_TTYP_T = "2026-01-02T03:04:05Z"
_TTYP_T2 = "2026-01-03T04:05:06Z"

_TTYP_ALL = jsonl(
    issue("a-1", title="Open critical bug", status="open", priority=0, issue_type="bug",
          assignee="alice", labels=["fe", "urgent"], description="Crash on startup with bad input.",
          created_at=_TTYP_T, updated_at=_TTYP_T,
          comments=[comment("a-1", id=1, author="alice", text="Reproduced locally", created_at=_TTYP_T)]),
    issue("a-2", title="In progress high feat", status="in_progress", priority=1, issue_type="feature",
          assignee="bob", labels=["be"], description="Add streaming parser",
          created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("a-3", title="Blocked med task", status="blocked", priority=2, issue_type="task",
          dependencies=[dep("a-3", "a-1")], created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("a-4", title="Deferred low epic", status="deferred", priority=3, issue_type="epic",
          defer_until="2027-01-01T00:00:00Z", created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("a-5", title="Closed backlog chore", status="closed", priority=4, issue_type="chore",
          closed_at=_TTYP_T2, close_reason="done", created_at=_TTYP_T, updated_at=_TTYP_T2),
    issue("a-6", title="Pinned docs", status="pinned", priority=2, issue_type="docs",
          created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("a-7", title="Custom question", status="review", priority=2, issue_type="question",
          created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("a-8", title="Tombstone", status="tombstone", priority=2, issue_type="customkind",
          deleted_at=_TTYP_T2, created_at=_TTYP_T, updated_at=_TTYP_T2),
)

_TTYP_WIDE = jsonl(
    issue("w-1", title="日本語の長いタイトルと絵文字🚀✨を含むテスト課題で幅の折り返しと省略を確認するためのとても長い文字列",
          status="open", priority=0, issue_type="bug", assignee="éloïse",
          labels=["i18n", "cafe"],
          description="First line with 日本語 and café accents and enough words to wrap cleanly inside an eighty column panel border.",
          prerequisites="Check UTF-8 widths",
          acceptance_criteria="- [ ] Wraps cleanly\n- [x] Preserves ANSI",
          created_at=_TTYP_T, updated_at=_TTYP_T,
          comments=[
              comment("w-1", id=1, author="alice", text="First comment with café and 日本語", created_at=_TTYP_T),
              comment("w-1", id=2, author="bob", text="Second comment that is quite long and has plenty of words so that wrapping across panel lines is exercised", created_at=_TTYP_T2),
          ]),
    issue("w-2", title="Child of wide issue", status="in_progress", priority=1, issue_type="task",
          dependencies=[dep("w-2", "w-1")], created_at=_TTYP_T, updated_at=_TTYP_T),
)

_TTYP_EPICS = jsonl(
    issue("e-1", title="Ready Epic", status="open", priority=1, issue_type="epic", created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("e-1.1", title="Done child", status="closed", closed_at=_TTYP_T2, dependencies=[dep("e-1.1", "e-1", "parent-child")],
          created_at=_TTYP_T, updated_at=_TTYP_T2),
    issue("e-2", title="Partial Epic", status="open", priority=2, issue_type="epic", created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("e-2.1", title="Closed half", status="closed", closed_at=_TTYP_T2, dependencies=[dep("e-2.1", "e-2", "parent-child")],
          created_at=_TTYP_T, updated_at=_TTYP_T2),
    issue("e-2.2", title="Open half", status="open", dependencies=[dep("e-2.2", "e-2", "parent-child")],
          created_at=_TTYP_T, updated_at=_TTYP_T),
    issue("e-3", title="Empty Epic", status="open", priority=3, issue_type="epic", created_at=_TTYP_T, updated_at=_TTYP_T),
)

_TTYP_RING = jsonl(
    issue("c-1", title="Cycle A", dependencies=[dep("c-1", "c-2")]),
    issue("c-2", title="Cycle B", dependencies=[dep("c-2", "c-1")]),
)

_TTYP_TREE = jsonl(
    issue("t-1", title="Root issue", status="open", priority=1, dependencies=[dep("t-1", "t-2"), dep("t-1", "t-3")]),
    issue("t-2", title="Mid closed", status="closed", closed_at=_TTYP_T2, priority=2, dependencies=[dep("t-2", "t-4")]),
    issue("t-3", title="Mid blocked", status="blocked", priority=0, dependencies=[dep("t-3", "t-4")]),
    issue("t-4", title="Leaf deferred", status="deferred", priority=3),
)

_TTYP_CFG_NOCOLOR = bundle(**{
    "issues.jsonl": ONE,
    "config.yaml": "issue_prefix: zz\ndisplay:\n  color: false\n",
})

# ---- Color/status/priority/type matrix (list, ready, blocked, search, show)
case("ttyp_list_all_colors", _TTYP_ALL, ["@tty", "list", "--all"])
case("ttyp_list_long", _TTYP_ALL, ["@tty", "list", "--long"])
case("ttyp_list_wrap_wide", _TTYP_WIDE, ["@tty", "list", "--wrap"])
case("ttyp_list_wide_trunc", _TTYP_WIDE, ["@tty", "list"])
case("ttyp_list_empty", "", ["@tty", "list"])
case("ttyp_list_term_unknown", _TTYP_ALL, ["@tty", "@TERM=unknown", "list", "--all"])
case("ttyp_list_term_dumb_upper", _TTYP_ALL, ["@tty", "@TERM=DUMB", "list"])
case("ttyp_list_term_dumb", _TTYP_ALL, ["@tty", "@TERM=dumb", "list"])
case("ttyp_list_no_color_env", _TTYP_ALL, ["@tty", "@NO_COLOR=1", "list"])
case("ttyp_list_no_color_empty", _TTYP_ALL, ["@tty", "@NO_COLOR=", "list"])
case("ttyp_list_cfg_nocolor", _TTYP_CFG_NOCOLOR, ["@bundle", "@tty", "list"])

case("ttyp_ready_colors", _TTYP_ALL, ["@tty", "ready"])
case("ttyp_ready_empty", "", ["@tty", "ready"])
case("ttyp_ready_wide", _TTYP_WIDE, ["@tty", "ready"])

case("ttyp_blocked_colors", _TTYP_ALL, ["@tty", "blocked"])
case("ttyp_blocked_detailed", _TTYP_ALL, ["@tty", "blocked", "--detailed"])
case("ttyp_blocked_empty", ONE, ["@tty", "blocked"])
case("ttyp_blocked_wide", _TTYP_WIDE, ["@tty", "blocked"])

case("ttyp_search_highlight", _TTYP_ALL, ["@tty", "search", "open"])
case("ttyp_search_context", _TTYP_ALL, ["@tty", "search", "startup"])
case("ttyp_search_empty", _TTYP_ALL, ["@tty", "search", "zzzznomatch"])
case("ttyp_search_hidden_closed", _TTYP_ALL, ["@tty", "search", "chore"])

case("ttyp_show_all_colors", _TTYP_ALL, ["@tty", "show", "a-1", "a-2", "a-3", "a-4", "a-5", "a-6", "a-7"])
case("ttyp_show_wide_wrap", _TTYP_WIDE, ["@tty", "show", "w-1"])
case("ttyp_show_wide_nowrap", _TTYP_WIDE, ["@tty", "show", "w-1", "--no-wrap"])
case("ttyp_show_term_unknown", _TTYP_ALL, ["@tty", "@TERM=unknown", "show", "a-1"])
case("ttyp_show_term_dumb_upper_all", _TTYP_ALL, ["@tty", "@TERM=DUMB", "show", "a-1", "a-4", "a-6"])
case("ttyp_show_cfg_nocolor", _TTYP_CFG_NOCOLOR, ["@bundle", "@tty", "show", "a-1"])

# ---- Comments & cycles
case("ttyp_comments_multi_wide", _TTYP_WIDE, ["@tty", "comments", "w-1"])
case("ttyp_comments_empty", ONE, ["@tty", "comments", "a-1"])
case("ttyp_comments_add", ONE, ["@tty", "comments", "add", "a-1", "Hello from TTY"])
case("ttyp_cycles_found", _TTYP_RING, ["@tty", "dep", "cycles"])
case("ttyp_cycles_blocking", _TTYP_RING, ["@tty", "dep", "cycles", "--blocking-only"])
case("ttyp_cycles_none", ONE, ["@tty", "dep", "cycles"])

# ---- Writes & sync (DISC-021)
case("ttyp_create_plain", ONE, ["@tty", "create", "TTY created"])
case("ttyp_create_dry", _TTYP_ALL, ["@tty", "create", "Dry item", "--dry-run", "-t", "bug", "-p", "1", "-l", "fe,be", "--parent", "a-1"])
case("ttyp_create_file_dry", bundle(**{"issues.jsonl": ONE, "f.md": "## Alpha\n## Beta\n"}), ["@bundle", "@tty", "create", "-f", ".beads/f.md", "--dry-run"])
case("ttyp_close_single", ONE, ["@tty", "close", "a-1"])
case("ttyp_close_next", _TTYP_ALL, ["@tty", "close", "a-1", "--suggest-next"])
case("ttyp_reopen_single", _TTYP_ALL, ["@tty", "reopen", "a-5"])
case("ttyp_reopen_reason", _TTYP_ALL, ["@tty", "reopen", "a-5", "-r", "needs work"])
case("ttyp_dep_add_blocks", _TTYP_ALL, ["@tty", "dep", "add", "a-2", "a-1"])
case("ttyp_dep_add_parent", _TTYP_ALL, ["@tty", "dep", "add", "a-2", "a-4", "-t", "parent-child"])
case("ttyp_dep_remove", _TTYP_ALL, ["@tty", "dep", "remove", "a-3", "a-1"])
case("ttyp_sync_status", stored("clean", ONE), ["@bundle", "@tty", "sync", "--status"])
case("ttyp_sync_flush_clean", stored("clean", ONE), ["@bundle", "@tty", "sync", "--flush-only"])
case("ttyp_sync_ff", stored("clean", ONE), ["@bundle", "@tty", "sync", "--flush-only", "--force"])
case("ttyp_sync_imp_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@tty", "sync", "--import-only", "--no-db", "--force"])

# ---- Setting (DISC-041) & list --pretty / --tree rich+DUMB
case("ttyp_where", ONE, ["@tty", "where"])
case("ttyp_version", ONE, ["@tty", "version"])
case("ttyp_info", ONE, ["@tty", "info"])
case("ttyp_info_thanks", json.dumps({".beads": "x"}), ["@bundle", "@tty", "info", "--thanks"])
case("ttyp_info_whats_new", json.dumps({".beads": "x"}), ["@bundle", "@tty", "info", "--whats-new"])
case("ttyp_cfg_list", ONE, ["@tty", "config", "list"])
case("ttyp_cfg_list_empty_user", ONE, ["@tty", "config", "list", "--user"])
case("ttyp_cfg_get", ONE, ["@tty", "config", "get", "issue_prefix"])
case("ttyp_cfg_set_new", ONE, ["@tty", "config", "set", "actor=alice", "--no-db"])
case("ttyp_cfg_set_update", ONE, ["@tty", "config", "set", "issue_prefix=newp", "--no-db"])
case("ttyp_cfg_del_hit", ONE, ["@tty", "config", "delete", "issue_prefix", "--no-db"])
case("ttyp_cfg_del_miss", ONE, ["@tty", "config", "delete", "nope", "--no-db"])
case("ttyp_list_pretty", _TTYP_ALL, ["@tty", "list", "--pretty"])
case("ttyp_list_tree", _TTYP_TREE, ["@tty", "list", "--tree"])
case("ttyp_list_pretty_dumb_upper", _TTYP_ALL, ["@tty", "@TERM=DUMB", "list", "--pretty"])
case("ttyp_list_tree_dumb_upper", _TTYP_TREE, ["@tty", "@TERM=DUMB", "list", "--tree"])

# ---- Gate & epic (DISC-044)
case("ttyp_gate_list_empty", ONE, ["@tty", "gate", "list", "a-1"])
case("ttyp_epic_status_multi", _TTYP_EPICS, ["@tty", "epic", "status"])
case("ttyp_epic_status_empty", ONE, ["@tty", "epic", "status"])
case("ttyp_epic_close", _TTYP_EPICS, ["@tty", "epic", "close-eligible"])
case("ttyp_epic_close_dry", _TTYP_EPICS, ["@tty", "epic", "close-eligible", "--dry-run"])
case("ttyp_epic_close_none", ONE, ["@tty", "epic", "close-eligible"])

# ---- Links, tree, graph (DISC-045)
case("ttyp_dep_list_both", _TTYP_TREE, ["@tty", "dep", "list", "t-2", "--direction", "both"])
case("ttyp_dep_list_empty", ONE, ["@tty", "dep", "list", "a-1"])
case("ttyp_dep_tree_multi", _TTYP_TREE, ["@tty", "dep", "tree", "t-1"])
case("ttyp_graph_single", _TTYP_TREE, ["@tty", "graph", "t-4"])
case("ttyp_graph_single_none", ONE, ["@tty", "graph", "a-1"])
case("ttyp_graph_all", _TTYP_TREE, ["@tty", "graph", "--all"])
case("ttyp_graph_all_empty", "", ["@tty", "graph", "--all"])
case("ttyp_dep_import", bundle(**{"issues.jsonl": _TTYP_ALL, "edges.jsonl": '{"issue_id":"a-2","depends_on_id":"a-1","type":"blocks"}\n'}),
     ["@bundle", "@tty", "dep", "import", ".beads/edges.jsonl", "--no-db"])

# ---- Stats, count, stale (DISC-048)
case("ttyp_stats_full", _TTYP_ALL, ["@tty", "stats", "--by-priority", "--by-type"])
case("ttyp_stats_empty", "", ["@tty", "stats"])
case("ttyp_stats_cfg_nocolor", _TTYP_CFG_NOCOLOR, ["@bundle", "@tty", "stats"])
case("ttyp_count_simple", _TTYP_ALL, ["@tty", "count"])
case("ttyp_count_by_status", _TTYP_ALL, ["@tty", "count", "--by-status"])
case("ttyp_count_by_priority", _TTYP_ALL, ["@tty", "count", "--by-priority"])
case("ttyp_stale_list", _TTYP_ALL, ["@tty", "stale"])
case("ttyp_stale_empty", "", ["@tty", "stale"])

# ---- Lint, orphans, changelog (DISC-049)
case("ttyp_lint_warn", _TTYP_ALL, ["@tty", "lint"])
case("ttyp_lint_clean", jsonl(issue("ok-1", title="Clean", issue_type="task", acceptance_criteria="- [ ] done")), ["@tty", "lint"])
case("ttyp_orphans_empty", ONE, ["@tty", "orphans"])
case("ttyp_changelog_items", _TTYP_ALL, ["@tty", "changelog"])
case("ttyp_changelog_empty", ONE, ["@tty", "changelog"])

# ---- Labels, q, defer, undefer, delete (DISC-051)
case("ttyp_label_list", _TTYP_ALL, ["@tty", "label", "list"])
case("ttyp_label_list_empty", ONE, ["@tty", "label", "list"])
case("ttyp_label_list_issue", _TTYP_ALL, ["@tty", "label", "list", "a-1"])
case("ttyp_label_list_issue_empty", ONE, ["@tty", "label", "list", "a-1"])
case("ttyp_label_add", ONE, ["@tty", "label", "add", "a-1", "backend"])
case("ttyp_label_remove", _TTYP_ALL, ["@tty", "label", "remove", "a-1", "fe"])
case("ttyp_label_rename", _TTYP_ALL, ["@tty", "label", "rename", "fe", "frontend"])
case("ttyp_label_rename_missing", ONE, ["@tty", "label", "rename", "nope", "other"])
case("ttyp_q_create", ONE, ["@tty", "q", "Quick task"])
case("ttyp_defer_one", ONE, ["@tty", "defer", "a-1"])
case("ttyp_undefer_one", _TTYP_ALL, ["@tty", "undefer", "a-4"])
case("ttyp_delete_one", ONE, ["@tty", "delete", "a-1"])
case("ttyp_delete_dry", _TTYP_ALL, ["@tty", "delete", "a-1", "--dry-run", "--cascade"])
case("ttyp_delete_blocked", _TTYP_ALL, ["@tty", "delete", "a-1"])

# ---- Capacity & audit (DISC-054)
case("ttyp_cap_empty", ONE, ["@tty", "capacity", "exemptions"])
case("ttyp_audit_log_empty", ONE, ["@tty", "audit", "log", "a-1"])
case("ttyp_audit_summary_empty", ONE, ["@tty", "audit", "summary"])

# ---- Saved queries (DISC-114)
case("ttyp_query_list_empty", ONE, ["@tty", "query", "list"])

# ---- Rebase / write-command terminal paths (join-18 audit)
case("ttyp_flush_dirty_tty", stored("dirty", ONE), ["@bundle", "@tty", "sync", "--flush-only"])
case("ttyp_flush_force_dirty_tty", stored("dirty", ONE), ["@bundle", "@tty", "sync", "--flush-only", "--force"])
case("ttyp_flush_needs_tty", stored("flush_needed", None), ["@bundle", "@tty", "sync", "--flush-only"])
case("ttyp_flush_nojsonl_tty", bundle(), ["@bundle", "@tty", "sync", "--flush-only"])
case("ttyp_flush_missing_file_tty", bundle(**_TTYP_CLEAN_NO_FILE), ["@bundle", "@tty", "sync", "--flush-only"])
case("ttyp_sync_status_dirty_tty", stored("dirty", ONE), ["@bundle", "@tty", "sync", "--status"])
case("ttyp_sync_imp_recover_tty", ONE, ["@tty", "sync", "--import-only"])
case("ttyp_sync_imp_rebuild_tty", stored("clean", ONE), ["@bundle", "@tty", "sync", "--import-only", "--rebuild"])
case("ttyp_sync_imp_rename_tty", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "@tty", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix"])
case("ttyp_sync_merge_tty", stored("clean", ONE, **{"beads.base.jsonl": ONE}), ["@bundle", "@tty", "sync", "--merge"])
case("ttyp_sync_merge_notes_tty", stored("clean", ONE), ["@bundle", "@tty", "sync", "--merge", "--force-db"])
case("ttyp_sync_reconcile_tty", stored("clean", ONE), ["@bundle", "@tty", "sync", "--reconcile"])
case("ttyp_update_tty", ONE, ["@tty", "update", "a-1", "--title", "Updated on TTY"])
case("ttyp_close_multi_tty", jsonl(issue("a-1", title="First"), issue("a-2", title="Second")), ["@tty", "close", "a-1", "a-2"])
case("ttyp_close_partial_tty", _TTYP_ALL, ["@tty", "close", "a-1", "a-5"])
case("ttyp_create_eph_tty", ONE, ["@tty", "create", "Temp wisp", "--ephemeral"])
case("ttyp_delete_hard_id_tty", ONE, ["@tty", "delete", "a-1", "--hard"])
case("ttyp_delete_hard_force_tty", _TTYP_ALL, ["@tty", "delete", "a-1", "--hard", "--force"])
case("ttyp_delete_hard_blocked_tty", _TTYP_ALL, ["@tty", "delete", "a-1", "--hard"])
case("ttyp_delete_hard_purge_tty", _TTYP_ALL, ["@tty", "delete", "--hard"])
case("ttyp_delete_hard_purge_dry_empty_tty", ONE, ["@tty", "delete", "--hard", "--dry-run"])
case("ttyp_dep_rm_missing_tty", jsonl(issue("a-1"), issue("a-2")), ["@tty", "dep", "remove", "a-1", "a-2"])
case("ttyp_gate_report_tty", bundle(**{"issues.jsonl": ONE, "policy.yaml": _TTYP_GATE_POLICY}),
     ["@bundle", "@tty", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed"])
case("ttyp_cap_exempt_tty", bundle(**{"issues.jsonl": ONE, "policy.yaml": _TTYP_CAP_POLICY}),
     ["@bundle", "@tty", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("ttyp_query_save_tty", stored("clean", ONE),
     ["@bundle", "@tty", "query", "save", "open-bugs", "--status", "open", "--description", "Active bugs"])
case("ttyp_query_del_tty", _TTYP_SAVED_QUERY_DB, ["@bundle", "@tty", "query", "delete", "mine"])
case("ttyp_noflush_update_tty", stored("clean", ONE), ["@bundle", "@tty", "update", "a-1", "--title", "Deferred title", "--no-auto-flush"])
case("ttyp_noflush_close_tty", stored("clean", ONE), ["@bundle", "@tty", "close", "a-1", "--no-auto-flush"])
