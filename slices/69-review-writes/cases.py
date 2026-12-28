# S89: Review of `comments add`, `update`, `create`, and `close` (`revwr_`, slice 69-review-writes, round 2).
import hashlib as _s69_hashlib
import json as _s69_json
import sqlite3 as _s69_sqlite3
import tempfile as _s69_tempfile
import zlib as _s69_zlib


def _s69_row_hashes_json(text):
    pairs = {}
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        obj = _s69_json.loads(s)
        pairs[obj["id"]] = _s69_hashlib.sha256(s.encode("utf-8")).hexdigest()
    return _s69_json.dumps(dict(sorted(pairs.items())), separators=(",", ":"))


def _s69_zdb(base_kind, orders, text=None, hash_text=None, **extra):
    """Build a compact @bundle from stored DB `base_kind` with SQL `orders`, using `zhex:` (never `hex:`)."""
    files = {}
    with _s69_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s69_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        if hash_text is not None:
            h = _s69_hashlib.sha256(hash_text.encode("utf-8")).hexdigest()
            rh = _s69_row_hashes_json(hash_text)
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
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm", "beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s69_zlib.compress(raw, 9).hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(extra)
    return bundle(**files)


def _s69_b(text, **extra):
    files = {"issues.jsonl": text}
    files.update(extra)
    return bundle(**files)


def _s69_b_root(text, root_files=None, **beads_extra):
    """Bundle with top-level workspace files (e.g. desc.txt, bulk.md) and `.beads/` files."""
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": text}
    for k, v in beads_extra.items():
        files[k if k.startswith(".beads/") or k.startswith("~/") else f".beads/{k}"] = v
    if root_files:
        files.update(root_files)
    return _s69_json.dumps(files)


# Shared compact JSONL fixtures
_S69_ONE = jsonl(issue("a-1", title="A-1"))
_S69_TWO = jsonl(issue("a-1", title="A-1"), issue("a-2", title="A-2"))
_S69_THREE = jsonl(
    issue("a-1", title="A-1", priority=2),
    issue("a-2", title="A-2", priority=1),
    issue("a-3", title="A-3", priority=3),
)
_S69_STATUSES = jsonl(
    issue("a-1", title="Open One", status="open"),
    issue("a-2", title="In Progress", status="in_progress", assignee="alice"),
    issue("a-3", title="Closed One", status="closed", closed_at=T, close_reason="old"),
    issue("a-4", title="Deferred One", status="deferred", defer_until="2026-12-01T00:00:00Z"),
    issue("a-5", title="Tomb One", status="tombstone", deleted_at=T, deleted_by="br"),
)
_S69_DEFER_TIMES = jsonl(
    issue("a-1", title="Future Defer", status="open", defer_until="2026-09-21T14:13:21Z"),
    issue("a-2", title="Exact Now Defer", status="open", defer_until="2026-09-21T14:13:20Z"),
    issue("a-3", title="Past Defer", status="open", defer_until="2026-09-21T14:13:19Z"),
    issue("a-4", title="Blank Assignee", status="open", assignee="   "),
    issue("a-5", title="Padded Assignee", status="open", assignee=" alice "),
)
_S69_RICH_FIELDS = jsonl(
    issue(
        "a-1",
        title="Original Title",
        description="First paragraph of existing description with several distinct words for testing.",
        design="Initial design notes covering architecture components and invariants.",
        notes="Existing note line one\nExisting note line two",
        acceptance_criteria="- [ ] item one\n- [x] item two\n- [ ] item three",
        prerequisites="prereq alpha beta gamma delta",
        assignee="alice",
        owner="owner1",
        priority=2,
        issue_type="task",
        estimated_minutes=30,
        external_ref="gh-10",
        labels=["alpha", "beta"],
        agent_context='{"rule":"stay-safe","mode":"strict"}',
    ),
    issue("a-2", title="Second Issue", description="Short", notes="Trailing newline\n", labels=["beta"]),
)
_S69_AC_TEN = jsonl(
    issue(
        "a-1",
        title="Big Checklist",
        acceptance_criteria="\n".join(f"- [ ] step {i}" for i in range(1, 11)),
    ),
)
_S69_UTF8_GUARD = jsonl(
    issue("a-1", title="Unicode", description="あいうえお"),  # 5 chars, 15 bytes
    issue("a-2", title="Emoji", description="🎉🚀🔥✨"),      # 4 chars, 16 bytes
)
_S69_BLOCKED_GRAPH = jsonl(
    issue("a-1", title="Blocker", status="open", priority=2, created_at="2026-01-02T03:04:05Z"),
    issue("a-2", title="Blocked High P1", status="open", priority=1, created_at="2026-01-01T00:00:00Z", dependencies=[dep("a-2", "a-1")]),
    issue("a-3", title="Blocked Low P3 Newer", status="open", priority=3, created_at="2026-01-05T00:00:00Z", dependencies=[dep("a-3", "a-1")]),
    issue("a-4", title="Blocked InProg", status="in_progress", priority=2, created_at="2026-01-02T03:04:05Z", dependencies=[dep("a-4", "a-1")]),
    issue("a-5", title="Blocked Deferred", status="deferred", priority=0, created_at="2026-01-06T00:00:00Z", dependencies=[dep("a-5", "a-1")]),
    issue("a-6", title="Blocked Status", status="blocked", priority=0, created_at="2026-01-07T00:00:00Z", dependencies=[dep("a-6", "a-1")]),
    issue("a-7", title="Other Blocker", status="open", priority=2),
    issue("a-8", title="Double Blocked", status="open", priority=0, dependencies=[dep("a-8", "a-1"), dep("a-8", "a-7")]),
)
_S69_FAMILY = jsonl(
    issue("a-1", title="Epic Parent", status="open", issue_type="epic"),
    issue("a-2", title="Formal Child", status="open", dependencies=[dep("a-2", "a-1", "parent-child")]),
    issue("a-3", title="Dot Parent", status="open"),
    issue("a-3.1", title="Dot Child", status="open"),
    issue("a-4", title="Closed Parent", status="closed", closed_at=T, close_reason="done"),
    issue("a-5", title="External Blocker", status="open"),
    issue("a-6", title="Blocked Parent", status="open", dependencies=[dep("a-6", "a-5")]),
    issue("a-7", title="Child Of Blocked Parent", status="open", dependencies=[dep("a-7", "a-6", "parent-child")]),
)
_S69_WITH_COMMENTS = jsonl(
    issue(
        "a-1",
        title="Commented",
        comments=[
            {"id": 1, "issue_id": "a-1", "author": "bob", "text": "first", "created_at": "2026-01-02T03:04:05Z"},
            {"id": 5, "issue_id": "a-1", "author": "bob", "text": "fifth", "created_at": "2026-01-03T03:04:05Z"},
        ],
    ),
    issue("a-2", title="Other"),
)
_S69_WISP = jsonl(
    issue("a-1", title="Real"),
    issue("a-wisp-1", title="Ephemeral Wisp", ephemeral=True),
)
_S69_PARENT_CHILDREN = jsonl(
    issue("a-1", title="Parent"),
    issue("a-1.1", title="Child 1"),
    issue("a-1.3", title="Child 3"),
    issue("a-2", title="Nested Parent"),
    issue("a-2.2.1", title="Grandchild"),
    issue("a-3", title="Closed Parent", status="closed", closed_at=T),
    issue("a-4", title="Exact Title Target"),
    issue("a-5", title="Duplicate Title"),
    issue("a-6", title="Duplicate Title"),
)
_S69_INHERIT = jsonl(
    issue("a-1", title="Root", agent_context='{"policy":"always-verify"}'),
    issue("a-2", title="Child", dependencies=[dep("a-2", "a-1", "parent-child")]),
)
_S69_BYPASS_OLD = jsonl(
    issue(
        "a-1",
        title="Bypassed Closed",
        status="closed",
        closed_at=T,
        close_reason="urgent",
        closed_by_session="s-old",
        bypassed_policy=True,
        bypass_reason="hotfix",
        policy_gates_fired=["require_close_reason"],
    ),
)
_S69_POLICY_REQ = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 10\n"
_S69_POLICY_NO_BYPASS = "allow_bypass: false\n" + _S69_POLICY_REQ
_S69_BULK_MD = (
    "## First Imported\n\n"
    "### Priority\nP1\n\n"
    "### Type\nbug\n\n"
    "### Labels\nalpha, beta\n\n"
    "### Description\nLine one\nLine two\n\n"
    "## Second Imported\n\n"
    "### Dependencies\n- First Imported\n"
)
_S69_DATED_CLEAR = jsonl(
    issue("a-1", title="Dated", due_at="2026-10-01T00:00:00Z", defer_until="2026-10-02T00:00:00Z"),
)
_S69_TIE_GRAPH = jsonl(
    issue("a-1", title="Blocker", status="open", priority=2, created_at="2026-01-01T00:00:00Z"),
    issue("a-2", title="P1 Older", status="open", priority=1, created_at="2026-01-01T00:00:00Z", dependencies=[dep("a-2", "a-1")]),
    issue("a-4", title="P1 Newer Z", status="open", priority=1, created_at="2026-01-05T00:00:00Z", dependencies=[dep("a-4", "a-1")]),
    issue("a-3", title="P1 Newer A", status="open", priority=1, created_at="2026-01-05T00:00:00Z", dependencies=[dep("a-3", "a-1")]),
    issue("a-5", title="P2 Newest", status="open", priority=2, created_at="2026-01-06T00:00:00Z", dependencies=[dep("a-5", "a-1")]),
)
_S69_COND_WAITS = jsonl(
    issue("a-1", title="Gate", status="open"),
    issue("a-2", title="Cond Blocked", status="open", dependencies=[dep("a-2", "a-1", "conditional-blocks")]),
    issue("a-3", title="Waits Blocked", status="open", dependencies=[dep("a-3", "a-1", "waits-for")]),
)

# DB-backed compact zhex: bundles
_S69_DB_SEQ = _s69_zdb(
    "clean",
    [
        "DELETE FROM sqlite_sequence WHERE name = 'comments'",
        "INSERT INTO sqlite_sequence (name, seq) VALUES ('comments', 40)",
    ],
    text=_S69_ONE,
    hash_text=_S69_ONE,
)
_S69_DB_CHILD_CTR = _s69_zdb(
    "clean",
    [
        "DELETE FROM child_counters WHERE parent_id = 'a-1'",
        "INSERT INTO child_counters (parent_id, last_child) VALUES ('a-1', 7)",
    ],
    text=_S69_ONE,
    hash_text=_S69_ONE,
)
_S69_DB_SRCPATH = _s69_zdb(
    "clean",
    [
        "UPDATE issues SET source_repo_path = '/work/repo' WHERE id = 'a-1'",
    ],
    text=_S69_ONE,
    hash_text=_S69_ONE,
)

# ============================================================================
# Section 1: `comments add` (S89.1) — 36 cases
# ============================================================================
case("revwr_cmt_pos_json", _S69_ONE, ["comments", "add", "a-1", "hello", "world", "--json"])
case("revwr_cmt_pos_text", _S69_ONE, ["comments", "add", "a-1", "hello", "world"])
case("revwr_cmt_pos_quiet", _S69_ONE, ["comments", "add", "a-1", "hello", "world", "-q"])
case("revwr_cmt_alias_json", _S69_ONE, ["comment", "add", "a-1", "via", "alias", "--json"])
case("revwr_cmt_msg_json", _S69_ONE, ["comments", "add", "a-1", "-m", "from message flag", "--json"])
case("revwr_cmt_msg_text", _S69_ONE, ["comments", "add", "a-1", "--message", "from message flag"])
case("revwr_cmt_dashdash_json", _S69_ONE, ["comments", "add", "a-1", "--", "--not-a-flag", "-q", "--json"])
case("revwr_cmt_file_json", _s69_b_root(_S69_ONE, {"note.txt": "line 1\nline 2\n  indented 🎉\n"}), ["@bundle", "comments", "add", "a-1", "-f", "note.txt", "--json"])
case("revwr_cmt_stdin_json", _S69_ONE, ["@stdin=from stdin\nsecond line", "comments", "add", "a-1", "-f", "-", "--json"])
case("revwr_cmt_prec_file_msg_pos", _s69_b_root(_S69_ONE, {"c.txt": "file wins"}), ["@bundle", "comments", "add", "a-1", "-f", "c.txt", "-m", "msg loses", "pos", "--json"])
case("revwr_cmt_prec_msg_pos", _S69_ONE, ["comments", "add", "a-1", "-m", "msg wins", "pos", "--json"])
case("revwr_cmt_preserve_ws", _S69_ONE, ["comments", "add", "a-1", "-m", "  keep spaces\t\n", "--json"])
case("revwr_cmt_utf8_ctrl_text", _S69_ONE, ["comments", "add", "a-1", "-m", "日本語 🚀\nline2\t\x1b[31mred", "--json"])
case("revwr_cmt_quotes_bs", _S69_ONE, ["comments", "add", "a-1", "-m", 'a "b" \\ c', "--json"])
case("revwr_cmt_author_flag", _S69_ONE, ["comments", "add", "a-1", "hi", "--author", "carol", "--actor", "dave", "--json"])
case("revwr_cmt_author_blank_falls", _S69_ONE, ["comments", "add", "a-1", "hi", "--author", "   ", "--actor", "dave", "--json"])
case("revwr_cmt_actor_flag", _S69_ONE, ["comments", "add", "a-1", "hi", "--actor", "dave", "--json"])
case("revwr_cmt_env_bd_actor", _S69_ONE, ["@BD_ACTOR=bd_act", "@USER=u1", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_env_beads_actor", _S69_ONE, ["@BEADS_ACTOR=beads_act", "@USER=u1", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_env_user", _S69_ONE, ["@USER=usr1", "@LOGNAME=log1", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_env_logname", _S69_ONE, ["@LOGNAME=log1", "@USERNAME=win1", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_env_username", _S69_ONE, ["@USERNAME=win1", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_home_config_actor", _s69_b_root(_S69_ONE, {"myhome/.config/beads/config.yaml": "actor: home_act\n"}), ["@HOME=myhome", "@bundle", "comments", "add", "a-1", "hi", "--json"])
case("revwr_cmt_frac_clock", _S69_ONE, ["@clock=1790000000.123456789", "comments", "add", "a-1", "frac", "--json"])
case("revwr_cmt_toon", _S69_ONE, ["@TOON_DEFAULT_FORMAT=toon", "comments", "add", "a-1", "toon body"])
case("revwr_cmt_tty_nocolor", _S69_ONE, ["@tty", "comments", "add", "a-1", "hi", "--no-color"])
case("revwr_cmt_tty_rich", _S69_ONE, ["@tty", "@COLUMNS=80", "comments", "add", "a-1", "hi"])
case("revwr_cmt_closed_issue", _S69_STATUSES, ["comments", "add", "a-3", "post-close note", "--json"])
case("revwr_cmt_deferred_issue", _S69_STATUSES, ["comments", "add", "a-4", "deferred note", "--json"])
case("revwr_cmt_tomb_refused", _S69_STATUSES, ["comments", "add", "a-5", "nope", "--json"])
case("revwr_cmt_missing_refused", _S69_ONE, ["comments", "add", "a-404", "nope", "--json"])
case("revwr_cmt_blank_refused", _S69_ONE, ["comments", "add", "a-1", "-m", "   \n\t ", "--json"])
case("revwr_cmt_partial_upper_id", _S69_ONE, ["comments", "add", "A-1", "case ok", "--json"])
case("revwr_cmt_existing_next_id", _S69_WITH_COMMENTS, ["comments", "add", "a-1", "sixth", "--json"])
case("revwr_cmt_db_seq_next_id", _S69_DB_SEQ, ["@bundle", "comments", "add", "a-1", "after seq", "--json"])
case("revwr_cmt_db_clean_noflush", stored("clean", _S69_ONE), ["@bundle", "comments", "add", "a-1", "deferred flush", "--no-auto-flush", "--json"])
case("revwr_cmt_nodb_ok", _S69_TWO, ["comments", "add", "a-1", "nodb note", "--no-db", "--json"])
case("revwr_cmt_nodb_wisp_refused", _S69_WISP, ["comments", "add", "a-1", "wisp block", "--no-db", "--json"])
case("revwr_cmt_author_200b_utf8_ok", _S69_ONE, ["comments", "add", "a-1", "ok", "--author", "é" * 100, "--json"])
case("revwr_cmt_author_202b_utf8_err", _S69_ONE, ["comments", "add", "a-1", "err", "--author", "é" * 101, "--json"])
case("revwr_cmt_dashdash_before_json", _S69_ONE, ["comments", "add", "a-1", "--json", "--", "--not-a-flag", "-q"])
case("revwr_cmt_content_alias_hyphen", _S69_ONE, ["comments", "add", "a-1", "--content", "- starts with dash", "--json"])
case("revwr_cmt_tty_rich_multiline", _S69_ONE, ["@tty", "@COLUMNS=80", "comments", "add", "a-1", "-m", 'line 1 "q" \\ slash\nline 2\n\n'])
case("revwr_cmt_other_issue_next_id", _S69_WITH_COMMENTS, ["comments", "add", "a-2", "on a-2", "--json"])
case("revwr_cmt_db_clean_flush", stored("clean", _S69_ONE), ["@bundle", "comments", "add", "a-1", "flushed on db", "--json"])
case("revwr_cmt_db_srcpath_flush", _S69_DB_SRCPATH, ["@bundle", "comments", "add", "a-1", "keep path", "--json"])

# ============================================================================
# Section 2: `update` (S89.2) — 64 cases
# ============================================================================
case("revwr_upd_status_ip_json", _S69_ONE, ["update", "a-1", "--status", "in_progress", "--json"])
case("revwr_upd_status_ip_text", _S69_ONE, ["update", "a-1", "--status", "in_progress"])
case("revwr_upd_status_ip_quiet", _S69_ONE, ["update", "a-1", "--status", "in_progress", "-q"])
case("revwr_upd_status_same_json", _S69_ONE, ["update", "a-1", "--status", "open", "--json"])
case("revwr_upd_status_same_text", _S69_ONE, ["update", "a-1", "--status", "open"])
case("revwr_upd_status_inprogress_alias", _S69_ONE, ["update", "a-1", "--status", "inprogress", "--json"])
case("revwr_upd_status_custom_json", _S69_ONE, ["update", "a-1", "--status", "in_review", "--json"])
case("revwr_upd_status_closed_refused", _S69_ONE, ["update", "a-1", "--status", "closed", "--json"])
case("revwr_upd_status_tomb_refused", _S69_ONE, ["update", "a-1", "--status", "tombstone", "--json"])
case("revwr_upd_reopen_via_status", _S69_BYPASS_OLD, ["update", "a-1", "--status", "open", "--json"])
case("revwr_upd_reopen_to_ip", _S69_STATUSES, ["update", "a-3", "--status", "in_progress", "--json"])
case("revwr_upd_claim_open_json", _S69_ONE, ["update", "a-1", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_open_text", _S69_ONE, ["update", "a-1", "--claim", "--actor", "alice"])
case("revwr_upd_claim_self_idem", _S69_STATUSES, ["update", "a-2", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_self_excl_err", _s69_b(_S69_STATUSES, **{"config.yaml": "issue_prefix: zz\nclaim:\n  exclusive: true\n"}), ["@bundle", "update", "a-2", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_other_err", _S69_STATUSES, ["update", "a-2", "--claim", "--actor", "bob", "--json"])
case("revwr_upd_claim_closed_err", _S69_STATUSES, ["update", "a-3", "--claim", "--actor", "alice", "--force", "--json"])
case("revwr_upd_claim_deferred_err", _S69_STATUSES, ["update", "a-4", "--claim", "--actor", "alice", "--force", "--json"])
case("revwr_upd_claim_future_defer_err", _S69_DEFER_TIMES, ["update", "a-1", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_exact_now_defer_ok", _S69_DEFER_TIMES, ["update", "a-2", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_past_defer_ok", _S69_DEFER_TIMES, ["update", "a-3", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_blank_assignee_ok", _S69_DEFER_TIMES, ["update", "a-4", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_padded_self_ok", _S69_DEFER_TIMES, ["update", "a-5", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_overrides_assignee", _S69_ONE, ["update", "a-1", "--claim", "--assignee", "bob", "--actor", "alice", "--json"])
case("revwr_upd_claim_blocked_err", _S69_BLOCKED_GRAPH, ["update", "a-2", "--claim", "--actor", "alice", "--json"])
case("revwr_upd_claim_blocked_force_ok", _S69_BLOCKED_GRAPH, ["update", "a-2", "--claim", "--actor", "alice", "--force", "--json"])
case("revwr_upd_start_epic_open_child_ok", _S69_FAMILY, ["update", "a-1", "--status", "in_progress", "--json"])
case("revwr_upd_start_child_blocked_parent_ok", _S69_FAMILY, ["update", "a-7", "--status", "in_progress", "--json"])
case("revwr_upd_prio_same_noop_json", _S69_ONE, ["update", "a-1", "--priority", "2", "--json"])
case("revwr_upd_prio_same_noop_text", _S69_ONE, ["update", "a-1", "--priority", "2"])
case("revwr_upd_prio_change_p0_text", _S69_ONE, ["update", "a-1", "--priority", "P0"])
case("revwr_upd_no_flags_json", _S69_ONE, ["update", "a-1", "--json"])
case("revwr_upd_no_flags_text", _S69_ONE, ["update", "a-1"])
case("revwr_upd_assignee_clear_text", _S69_RICH_FIELDS, ["update", "a-1", "--assignee", ""])
case("revwr_upd_owner_set_text", _S69_ONE, ["update", "a-1", "--owner", "bob"])
case("revwr_upd_type_change_text", _S69_ONE, ["update", "a-1", "--type", "Bug"])
case("revwr_upd_label_add_existing_noop", _S69_RICH_FIELDS, ["update", "a-1", "--add-label", "alpha", "--json"])
case("revwr_upd_label_add_existing_text", _S69_RICH_FIELDS, ["update", "a-1", "--add-label", "alpha"])
case("revwr_upd_label_rem_absent_noop", _S69_RICH_FIELDS, ["update", "a-1", "--remove-label", "missing", "--json"])
case("revwr_upd_label_add_rem_cancel_text", _S69_RICH_FIELDS, ["update", "a-1", "--add-label", "gamma", "--remove-label", "gamma"])
case("revwr_upd_label_set_same_noop", _S69_RICH_FIELDS, ["update", "a-1", "--set-labels", "alpha,beta", "--json"])
case("revwr_upd_label_set_diff_text", _S69_RICH_FIELDS, ["update", "a-1", "--set-labels", "gamma,delta"])
case("revwr_upd_notes_append_new_json", _S69_RICH_FIELDS, ["update", "a-1", "--append-notes", "line three", "--json"])
case("revwr_upd_notes_append_new_text", _S69_RICH_FIELDS, ["update", "a-1", "--append-notes", "line three"])
case("revwr_upd_notes_append_trailing_nl", _S69_RICH_FIELDS, ["update", "a-2", "--append-notes", "after nl", "--json"])
case("revwr_upd_notes_append_idem_json", _S69_RICH_FIELDS, ["update", "a-1", "--append-notes", "Existing note line two", "--json"])
case("revwr_upd_notes_append_idem_text", _S69_RICH_FIELDS, ["update", "a-1", "--append-notes", "Existing note line two"])
case("revwr_upd_notes_append_multi_vals", _S69_ONE, ["update", "a-1", "--append-notes", "first", "--append-notes", "second", "--json"])
case("revwr_upd_ac_check_uncheck_add_json", _S69_RICH_FIELDS, ["update", "a-1", "--check-acceptance", "1", "--uncheck-acceptance", "2", "--add-acceptance", "item four", "--json"])
case("revwr_upd_ac_check_uncheck_add_text", _S69_RICH_FIELDS, ["update", "a-1", "--check-acceptance", "1", "--uncheck-acceptance", "2", "--add-acceptance", "item four"])
case("revwr_upd_ac_idem_noop_json", _S69_RICH_FIELDS, ["update", "a-1", "--check-acceptance", "2", "--json"])
case("revwr_upd_ac_ten_items_text", _S69_AC_TEN, ["update", "a-1", "--check-acceptance", "1,10"])
case("revwr_upd_guard_half_utf8_err", _S69_UTF8_GUARD, ["update", "a-1", "--description", "あい", "--json"])
case("revwr_upd_guard_half_utf8_ok", _S69_UTF8_GUARD, ["update", "a-2", "--description", "🎉🚀", "--json"])
case("revwr_upd_guard_force_clear", _S69_RICH_FIELDS, ["update", "a-1", "--description", "", "--force", "--json"])
case("revwr_upd_guard_rewrite_advisory", _S69_RICH_FIELDS, ["update", "a-1", "--description", "Completely unrelated replacement text of comparable length without original tokens.", "--json"])
case("revwr_upd_desc_file_stdin", _S69_ONE, ["@stdin=line1\nline2 🎉\n", "update", "a-1", "--description-file", "-", "--json"])
case("revwr_upd_desc_file_disk", _s69_b_root(_S69_ONE, {"d.txt": "from file\nsecond line"}), ["@bundle", "update", "a-1", "--description-file", "d.txt", "--json"])
case("revwr_upd_trans_cmt_changed", _S69_ONE, ["update", "a-1", "--status", "in_progress", "--transition-comment", "  starting work  ", "--json"])
case("revwr_upd_trans_cmt_same_status", _S69_ONE, ["update", "a-1", "--status", "open", "--transition-comment", "same status", "--json"])
case("revwr_upd_if_unchanged_offset_ok", _S69_ONE, ["update", "a-1", "--title", "CAS OK", "--if-unchanged", " 2026-01-01T22:04:05-05:00 ", "--json"])
case("revwr_upd_if_unchanged_stale_err", _S69_ONE, ["update", "a-1", "--title", "CAS Fail", "--if-unchanged", "2026-01-02T03:04:06Z", "--json"])
case("revwr_upd_multi_one_missing_err", _S69_TWO, ["update", "a-1", "a-404", "--title", "Nope", "--json"])
case("revwr_upd_multi_dup_title_err", _S69_ONE, ["update", "a-1", "a-1", "--title", "Dup", "--json"])
case("revwr_upd_multi_dup_label_ok", _S69_ONE, ["update", "a-1", "a-1", "--add-label", "dup", "--json"])
case("revwr_upd_multi_one_already_p1", _S69_THREE, ["update", "a-1", "a-2", "--priority", "1", "--json"])
case("revwr_upd_parent_set_closed_ok", _S69_FAMILY, ["update", "a-3", "--parent", "a-4", "--json"])
case("revwr_upd_parent_clear_ok", _S69_FAMILY, ["update", "a-2", "--parent", "", "--json"])
case("revwr_upd_parent_same_noop", _S69_FAMILY, ["update", "a-2", "--parent", "a-1", "--json"])
case("revwr_upd_parent_cycle_err", _S69_FAMILY, ["update", "a-1", "--parent", "a-2", "--json"])
case("revwr_upd_utf8_ctrl_title_text", _S69_ONE, ["update", "a-1", "--title", "日本語\nline\x1b[31m"])
case("revwr_upd_due_defer_rel_tz", _S69_ONE, ["@TZ=America/New_York", "update", "a-1", "--due", "+2h", "--defer", "+1d", "--json"])
case("revwr_upd_inherit_ctx_text", _s69_b(_S69_INHERIT), ["@bundle", "@BR_INHERIT_CONTEXT=1", "update", "a-2", "--status", "in_progress"])
case("revwr_upd_toon", _S69_ONE, ["@TOON_DEFAULT_FORMAT=toon", "update", "a-1", "--status", "in_progress"])
case("revwr_upd_db_clean_json", stored("clean", _S69_ONE), ["@bundle", "update", "a-1", "--status", "in_progress", "--assignee", "alice", "--add-label", "hot", "--json"])
case("revwr_upd_db_clean_noflush", stored("clean", _S69_ONE), ["@bundle", "update", "a-1", "--status", "in_progress", "--no-auto-flush", "--json"])
case("revwr_upd_last_touched_text", _s69_b(_S69_ONE, **{"last-touched": "a-1\n"}), ["@bundle", "update", "--priority", "1"])
case("revwr_upd_db_srcpath_flush", _S69_DB_SRCPATH, ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("revwr_upd_clear_dates_text", _S69_DATED_CLEAR, ["update", "a-1", "--due", "", "--defer", ""])
case("revwr_upd_clear_dates_json", _S69_DATED_CLEAR, ["update", "a-1", "--due", "", "--defer", "", "--json"])
case("revwr_upd_hyphen_fields", _S69_ONE, ["update", "a-1", "-d", "- bullet desc", "--design", "- design", "--notes", "- note", "--prerequisites", "- pre", "--acceptance", "- [ ] ac", "--json"])
case("revwr_upd_ac_text_selector", _S69_RICH_FIELDS, ["update", "a-1", "--check-acceptance", "item one", "--uncheck-acceptance", "item two", "--json"])
case("revwr_upd_labels_alias_repeat", _S69_ONE, ["update", "a-1", "--labels", "x,y", "--set-labels", "z", "--json"])
case("revwr_upd_parent_partial", _S69_FAMILY, ["update", "a-3", "--parent", "1", "--json"])
case("revwr_upd_estimate_zero", _S69_RICH_FIELDS, ["update", "a-1", "--estimate", "0", "--json"])
case("revwr_upd_source_repo_path_set", stored("clean", _S69_ONE), ["@bundle", "update", "a-1", "--source-repo", "myrepo", "--source-repo-path", "/work/myrepo", "--json"])
case("revwr_upd_source_repo_path_clear", _S69_DB_SRCPATH, ["@bundle", "update", "a-1", "--source-repo-path", "", "--json"])
case("revwr_upd_tty_rich", _S69_ONE, ["@tty", "@COLUMNS=80", "update", "a-1", "--status", "in_progress", "--assignee", "alice"])
case("revwr_upd_claim_tty_rich", _S69_ONE, ["@tty", "@COLUMNS=80", "update", "a-1", "--claim", "--actor", "alice"])
case("revwr_upd_ac_tty_rich", _S69_RICH_FIELDS, ["@tty", "@COLUMNS=80", "update", "a-1", "--check-acceptance", "1"])
case("revwr_upd_body_alias", _S69_ONE, ["update", "a-1", "--body", "via body alias", "--json"])
case("revwr_upd_agent_ctx_yaml", _s69_b_root(_S69_ONE, {"ctx.yaml": "policy: strict\nretries: 2\n"}), ["@bundle", "update", "a-1", "--agent-context", "@ctx.yaml", "--json"])
case("revwr_upd_agent_ctx_clear", _S69_RICH_FIELDS, ["update", "a-1", "--agent-context", "", "--force", "--json"])

# ============================================================================
# Section 3: `create` (S89.3) — 46 cases
# ============================================================================
case("revwr_crt_basic_json", _S69_ONE, ["create", "New Task", "--json"])
case("revwr_crt_basic_text", _S69_ONE, ["create", "New Task"])
case("revwr_crt_basic_quiet", _S69_ONE, ["create", "New Task", "-q"])
case("revwr_crt_silent_flag", _S69_ONE, ["create", "New Task", "--silent"])
case("revwr_crt_silent_with_json", _S69_ONE, ["create", "New Task", "--silent", "--json"])
case("revwr_crt_silent_with_quiet", _S69_ONE, ["create", "New Task", "--silent", "-q"])
case("revwr_crt_title_flag_json", _S69_ONE, ["create", "--title", "Via Flag", "--type", "bug", "--priority", "P1", "--json"])
case("revwr_crt_rich_options_json", _S69_ONE, [
    "create", "Full Spec", "-t", "feature", "-p", "0", "--assignee", "alice", "--owner", "bob",
    "-e", "90", "--external-ref", "gh-99", "--acceptance-criteria", "- [ ] ship",
    "--prerequisites", "have tests", "--agent-context", '{"k": 1, "a": true}',
    "-l", "b, a, a, ", "-l", "c", "--json",
])
case("revwr_crt_utf8_ctrl_text", _S69_ONE, ["create", "日本語\tタイトル\n🚀\x1b[32m"])
case("revwr_crt_utf8_ctrl_json", _S69_ONE, ["create", "日本語\tタイトル\n🚀", "--description", "body\nline2 🎉", "--json"])
case("revwr_crt_desc_file_disk", _s69_b_root(_S69_ONE, {"desc.md": "para 1\n\npara 2 🎉\n"}), ["@bundle", "create", "From File", "--description-file", "desc.md", "--json"])
case("revwr_crt_desc_file_stdin", _S69_ONE, ["@stdin=stdin body\nsecond line", "create", "From Stdin", "--description-file", "-", "--json"])
case("revwr_crt_desc_file_empty", _S69_ONE, ["@stdin=", "create", "Empty Stdin", "--description-file", "-", "--json"])
case("revwr_crt_parent_open_json", _S69_PARENT_CHILDREN, ["create", "Child Four", "--parent", "a-1", "--json"])
case("revwr_crt_parent_nested_json", _S69_PARENT_CHILDREN, ["create", "Under Nested", "--parent", "a-2", "--json"])
case("revwr_crt_parent_closed_json", _S69_PARENT_CHILDREN, ["create", "Under Closed", "--parent", "a-3", "--json"])
case("revwr_crt_parent_ignores_slug", _S69_PARENT_CHILDREN, ["create", "Child Slug", "--parent", "a-1", "--slug", "ignored", "--json"])
case("revwr_crt_parent_tomb_err", _S69_STATUSES, ["create", "Under Tomb", "--parent", "a-5", "--json"])
case("revwr_crt_parent_missing_err", _S69_ONE, ["create", "Under Missing", "--parent", "a-404", "--json"])
case("revwr_crt_parent_db_counter", _S69_DB_CHILD_CTR, ["@bundle", "create", "Counter Child", "--parent", "a-1", "--json"])
case("revwr_crt_parent_partial_minlen", _s69_b(_S69_ONE, **{"config.yaml": "issue_prefix: zz\nmin_hash_length: 4\n"}), ["@bundle", "create", "Partial Par", "--parent", "1", "--json"])
case("revwr_crt_deps_multi_types", _S69_TWO, ["create", "With Deps", "--deps", "blocks:a-1,related:a-2", "--deps", "blocked-by:a-2", "--json"])
case("revwr_crt_deps_external_ok", _S69_ONE, ["create", "Ext Dep", "--deps", "external:proj:42", "--json"])
case("revwr_crt_deps_exact_title_ok", _S69_PARENT_CHILDREN, ["create", "Title Dep", "--deps", "Exact Title Target", "--json"])
case("revwr_crt_deps_typed_title_ok", _S69_PARENT_CHILDREN, ["create", "Typed Title Dep", "--deps", "related:Exact Title Target", "--json"])
case("revwr_crt_deps_ambig_title_err", _S69_PARENT_CHILDREN, ["create", "Ambig Title Dep", "--deps", "Duplicate Title", "--json"])
case("revwr_crt_deps_parent_cycle_err", _S69_BLOCKED_GRAPH, ["create", "Cycle Child", "--parent", "a-1", "--deps", "blocks:a-2", "--json"])
case("revwr_crt_status_closed_json", _S69_ONE, ["create", "Born Closed", "--status", "closed", "--json"])
case("revwr_crt_status_deferred_json", _S69_ONE, ["create", "Born Deferred", "--status", "deferred", "--defer", "+3d", "--json"])
case("revwr_crt_status_custom_json", _S69_ONE, ["create", "Born Custom", "--status", "triage", "--type", "spike", "--json"])
case("revwr_crt_slug_normal_json", _S69_ONE, ["create", "Slugged", "--slug", "Auth Flow!!", "--json"])
case("revwr_crt_slug_wisp_json", _S69_ONE, ["create", "Slug Wisp", "--slug", "wisp", "--json"])
case("revwr_crt_ephemeral_json", _S69_ONE, ["create", "Temp Wisp", "--ephemeral", "--json"])
case("revwr_crt_ephemeral_nodb_json", _S69_ONE, ["create", "Temp Wisp NoDB", "--ephemeral", "--no-db", "--json"])
case("revwr_crt_dry_run_json", _S69_TWO, ["create", "Dry Full", "-t", "bug", "-p", "1", "-l", "x,y", "--parent", "a-1", "--deps", "related:a-2", "--due", "+1h", "--ephemeral", "--dry-run", "--json"])
case("revwr_crt_dry_run_text", _S69_TWO, ["create", "Dry Full", "-t", "bug", "-p", "1", "-l", "x,y", "--parent", "a-1", "--deps", "related:a-2", "--dry-run"])
case("revwr_crt_dry_run_quiet", _S69_ONE, ["create", "Dry Quiet", "--dry-run", "-q"])
case("revwr_crt_dry_run_silent", _S69_ONE, ["create", "Dry Silent", "--dry-run", "--silent"])
case("revwr_crt_dry_run_closed_json", _S69_ONE, ["create", "Dry Closed", "--status", "closed", "--dry-run", "--json"])
case("revwr_crt_due_defer_tz_rel", _S69_ONE, ["@TZ=America/New_York", "create", "TZ Rel", "--due", "+2h", "--defer", "+1d", "--json"])
case("revwr_crt_toon", _S69_ONE, ["@TOON_DEFAULT_FORMAT=toon", "create", "Toon Task"])
case("revwr_crt_tty_rich", _S69_ONE, ["@tty", "@COLUMNS=80", "create", "Rich Task"])
case("revwr_crt_bulk_md_json", _s69_b_root(_S69_ONE, {"bulk.md": _S69_BULK_MD}), ["@bundle", "create", "-f", "bulk.md", "--json"])
case("revwr_crt_bulk_md_dry_json", _s69_b_root(_S69_ONE, {"bulk.md": _S69_BULK_MD}), ["@bundle", "create", "-f", "bulk.md", "--dry-run", "--json"])
case("revwr_crt_db_clean_json", stored("clean", _S69_ONE), ["@bundle", "create", "On Clean DB", "--type", "task", "--priority", "1", "--json"])
case("revwr_crt_db_clean_noflush", stored("clean", _S69_ONE), ["@bundle", "create", "Deferred Create", "--no-auto-flush", "--json"])
case("revwr_crt_empty_tracker_json", "", ["create", "First Ever", "--json"])
case("revwr_crt_deps_title_trim_ok", _S69_PARENT_CHILDREN, ["create", "Trim Title Dep", "--deps", "  Exact Title Target  ", "--json"])
case("revwr_crt_deps_title_tomb_err", _S69_STATUSES, ["create", "Tomb Title Dep", "--deps", "Tomb One", "--json"])
case("revwr_crt_deps_multi_noflush", _S69_TWO, ["create", "Defer Multi Deps", "--deps", "blocks:a-1,related:a-2", "--deps", "blocked-by:a-2", "--no-auto-flush", "--json"])
case("revwr_crt_parent_db_counter_noflush", _S69_DB_CHILD_CTR, ["@bundle", "create", "Counter NoFlush", "--parent", "a-1", "--no-auto-flush", "--json"])
case("revwr_crt_ephemeral_noflush", stored("clean", _S69_ONE), ["@bundle", "create", "Eph NoFlush", "--ephemeral", "--no-auto-flush", "--json"])
case("revwr_crt_slug_wisp_text", _S69_ONE, ["create", "Slug Wisp Text", "--slug", "wisp"])
case("revwr_crt_ephemeral_text", _S69_ONE, ["create", "Temp Wisp Text", "--ephemeral"])
case("revwr_crt_hyphen_values", _S69_ONE, ["create", "Hyphen Vals", "-d", "- desc line", "--acceptance", "- [ ] ac", "--prerequisites", "- pre", "--json"])
case("revwr_crt_body_alias", _S69_ONE, ["create", "Body Alias", "--body", "via body", "--json"])
case("revwr_crt_estimate_zero", _S69_ONE, ["create", "Est Zero", "-e", "0", "--json"])
case("revwr_crt_agent_ctx_yaml", _s69_b_root(_S69_ONE, {"ctx.yaml": "rule: check\n"}), ["@bundle", "create", "With Ctx", "--agent-context", "@ctx.yaml", "--json"])
case("revwr_crt_bulk_md_text", _s69_b_root(_S69_ONE, {"bulk.md": _S69_BULK_MD}), ["@bundle", "create", "-f", "bulk.md"])

# ============================================================================
# Section 4: `close` (S89.4) — 42 cases
# ============================================================================
case("revwr_cls_single_json", _S69_ONE, ["close", "a-1", "--json"])
case("revwr_cls_single_robot", _S69_ONE, ["close", "a-1", "--robot"])
case("revwr_cls_single_text", _S69_ONE, ["close", "a-1"])
case("revwr_cls_single_quiet", _S69_ONE, ["close", "a-1", "-q"])
case("revwr_cls_reason_json", _S69_ONE, ["close", "a-1", "-r", "Shipped in v2", "--json"])
case("revwr_cls_reason_empty_json", _S69_ONE, ["close", "a-1", "-r", "", "--json"])
case("revwr_cls_reason_empty_text", _S69_ONE, ["close", "a-1", "-r", ""])
case("revwr_cls_reason_utf8_ctrl_text", _S69_ONE, ["close", "a-1", "-r", "完了 🎉\nline2\x1b[31m"])
case("revwr_cls_trans_cmt_session", _S69_ONE, ["close", "a-1", "--reason", "Fixed", "--transition-comment", "  Verified in CI  ", "--session", "sess-9", "--json"])
case("revwr_cls_frac_clock_json", _S69_ONE, ["@clock=1790000000.5", "close", "a-1", "--json"])
case("revwr_cls_toon", _S69_ONE, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-1"])
case("revwr_cls_tty_rich", _S69_ONE, ["@tty", "@COLUMNS=80", "close", "a-1", "--reason", "Done"])
case("revwr_cls_suggest_none_json", _S69_ONE, ["close", "a-1", "--suggest-next", "--json"])
case("revwr_cls_suggest_none_text", _S69_ONE, ["close", "a-1", "--suggest-next"])
case("revwr_cls_suggest_multi_order_json", _S69_BLOCKED_GRAPH, ["close", "a-1", "--suggest-next", "--json"])
case("revwr_cls_suggest_multi_order_text", _S69_BLOCKED_GRAPH, ["close", "a-1", "--suggest-next"])
case("revwr_cls_suggest_quiet", _S69_BLOCKED_GRAPH, ["close", "a-1", "--suggest-next", "-q"])
case("revwr_cls_suggest_toon", _S69_BLOCKED_GRAPH, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-1", "--suggest-next"])
case("revwr_cls_suggest_two_ids_err", _S69_TWO, ["close", "a-1", "a-2", "--suggest-next", "--json"])
case("revwr_cls_multi_ok_json", _S69_TWO, ["close", "a-1", "a-2", "--reason", "Batch", "--transition-comment", "batch note", "--json"])
case("revwr_cls_multi_ok_text", _S69_TWO, ["close", "a-1", "a-2", "--reason", "Batch"])
case("revwr_cls_multi_dup_id_json", _S69_ONE, ["close", "a-1", "a-1", "--json"])
case("revwr_cls_multi_missing_err", _S69_TWO, ["close", "a-1", "a-404", "--json"])
case("revwr_cls_partial_closed_json", _S69_STATUSES, ["close", "a-1", "a-3", "--json"])
case("revwr_cls_partial_closed_text", _S69_STATUSES, ["close", "a-1", "a-3"])
case("revwr_cls_partial_closed_quiet", _S69_STATUSES, ["close", "a-1", "a-3", "-q"])
case("revwr_cls_partial_closed_toon", _S69_STATUSES, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-1", "a-3"])
case("revwr_cls_partial_tomb_json", _S69_STATUSES, ["close", "a-1", "a-5", "--json"])
case("revwr_cls_partial_blocked_json", _S69_BLOCKED_GRAPH, ["close", "a-7", "a-2", "--json"])
case("revwr_cls_batch_unblock_both_ok", _S69_BLOCKED_GRAPH, ["close", "a-2", "a-1", "--json"])
case("revwr_cls_batch_dot_child_ok", _S69_FAMILY, ["close", "a-3", "a-3.1", "--json"])
case("revwr_cls_batch_formal_child_partial", _S69_FAMILY, ["close", "a-1", "a-2", "--json"])
case("revwr_cls_child_of_blocked_parent_ok", _S69_FAMILY, ["close", "a-7", "--json"])
case("revwr_cls_blocked_err", _S69_BLOCKED_GRAPH, ["close", "a-2", "--json"])
case("revwr_cls_blocked_force_ok", _S69_BLOCKED_GRAPH, ["close", "a-2", "--force", "--json"])
case("revwr_cls_open_child_force_ok", _S69_FAMILY, ["close", "a-1", "--force", "--json"])
case("revwr_cls_already_closed_force_err", _S69_STATUSES, ["close", "a-3", "--force", "--json"])
case("revwr_cls_tomb_force_err", _S69_STATUSES, ["close", "a-5", "--force", "--json"])
case("revwr_cls_policy_bypass_ok", _s69_b(_S69_ONE, **{"policy.yaml": _S69_POLICY_REQ}), ["@bundle", "close", "a-1", "--bypass-policy", "--bypass-reason", "emergency fix", "--json"])
case("revwr_cls_policy_no_bypass_err", _s69_b(_S69_ONE, **{"policy.yaml": _S69_POLICY_NO_BYPASS}), ["@bundle", "close", "a-1", "--bypass-policy", "--bypass-reason", "nope", "--json"])
case("revwr_cls_last_touched_text", _s69_b(_S69_ONE, **{"last-touched": "a-1\n"}), ["@bundle", "close", "--reason", "via lt"])
case("revwr_cls_db_clean_json", stored("clean", _S69_ONE), ["@bundle", "close", "a-1", "--reason", "on db", "--json"])
case("revwr_cls_db_clean_noflush", stored("clean", _S69_ONE), ["@bundle", "close", "a-1", "--reason", "no flush", "--no-auto-flush", "--json"])
case("revwr_cls_nodb_ok", _S69_TWO, ["close", "a-1", "--no-db", "--json"])
case("revwr_cls_db_srcpath_flush", _S69_DB_SRCPATH, ["@bundle", "close", "a-1", "--reason", "done", "--json"])
case("revwr_cls_partial_noflush", _S69_STATUSES, ["close", "a-1", "a-3", "--no-auto-flush", "--json"])
case("revwr_cls_partial_nodb_json", _S69_STATUSES, ["close", "a-1", "a-3", "--no-db", "--json"])
case("revwr_cls_partial_tty_rich", _S69_STATUSES, ["@tty", "@COLUMNS=80", "close", "a-1", "a-3"])
case("revwr_cls_suggest_tie_order", _S69_TIE_GRAPH, ["close", "a-1", "--suggest-next", "--json"])
case("revwr_cls_cond_waits_unblock", _S69_COND_WAITS, ["close", "a-1", "--suggest-next", "--json"])
case("revwr_cls_reason_hyphen", _S69_ONE, ["close", "a-1", "-r", "- dashed reason", "--transition-comment", "- dashed cmt", "--json"])
case("revwr_cls_multi_empty_reason_json", _S69_TWO, ["close", "a-1", "a-2", "-r", "", "--json"])
case("revwr_cls_multi_empty_reason_text", _S69_TWO, ["close", "a-1", "a-2", "-r", ""])
# S89.1 (12-26): a wisp isn't there for `comments list`, by name or as `ephemeral`, with --no-db too, where `show --no-db` finds it
# (random reads seed 601, case 970)
_S69_WISP_CMT = jsonl(
    issue("a-1", title="Real"),
    issue("a-wisp-2", comments=[comment("a-wisp-2", id=1, author="a", text="y", created_at=T)]),
    issue("a-3", ephemeral=True, comments=[comment("a-3", id=2, author="a", text="y", created_at=T)]),
)
case("revwr_cmt_list_wisp_name_nodb", _S69_WISP_CMT, ["comments", "list", "a-wisp-2", "--no-db", "--json"])
case("revwr_cmt_list_wisp_name_nodb_text", _S69_WISP_CMT, ["comments", "list", "a-wisp-2", "--no-db"])
case("revwr_cmt_list_wisp_eph_nodb", _S69_WISP_CMT, ["comments", "list", "a-3", "--no-db", "--json"])
case("revwr_cmt_list_wisp_name", _S69_WISP_CMT, ["comments", "list", "a-wisp-2", "--json"])
case("revwr_show_wisp_name_nodb", _S69_WISP_CMT, ["show", "a-wisp-2", "--no-db", "--json"])
# 12-26 (S89.1): a wisp (by name, or `ephemeral: true`) isn't there for `dep list`, `dep tree` and `graph` either, also with --no-db,
# where br says ISSUE_NOT_FOUND (probe_wisp_ids; the port had refused); a whole id and a part of one, JSON and text
_S69_WISP_DEP = jsonl(
    issue("a-1", title="Real", dependencies=[dep("a-1", "a-wisp-2")]),
    issue("a-wisp-2", title="Wisp"),
    issue("a-3", title="Ephemeral", ephemeral=True),
)
case("revwr_dep_list_wisp_name_nodb", _S69_WISP_DEP, ["dep", "list", "a-wisp-2", "--no-db", "--json"])
case("revwr_dep_list_wisp_name_nodb_text", _S69_WISP_DEP, ["dep", "list", "a-wisp-2", "--no-db"])
case("revwr_dep_list_wisp_eph_nodb", _S69_WISP_DEP, ["dep", "list", "a-3", "--no-db", "--json"])
case("revwr_dep_list_wisp_part_nodb", _S69_WISP_DEP, ["dep", "list", "wisp-2", "--no-db", "--json"])
case("revwr_dep_list_wisp_name", _S69_WISP_DEP, ["dep", "list", "a-wisp-2", "--json"])
case("revwr_dep_list_real_nodb", _S69_WISP_DEP, ["dep", "list", "a-1", "--no-db", "--json"])
case("revwr_dep_tree_wisp_name_nodb", _S69_WISP_DEP, ["dep", "tree", "a-wisp-2", "--no-db", "--json"])
case("revwr_dep_tree_wisp_name_nodb_text", _S69_WISP_DEP, ["dep", "tree", "a-wisp-2", "--no-db"])
case("revwr_dep_tree_wisp_eph_nodb", _S69_WISP_DEP, ["dep", "tree", "a-3", "--no-db", "--json"])
case("revwr_dep_tree_wisp_part_nodb", _S69_WISP_DEP, ["dep", "tree", "wisp-2", "--no-db", "--json"])
case("revwr_dep_tree_real_nodb", _S69_WISP_DEP, ["dep", "tree", "a-1", "--no-db", "--json"])
case("revwr_graph_wisp_name_nodb", _S69_WISP_DEP, ["graph", "a-wisp-2", "--no-db", "--json"])
case("revwr_graph_wisp_name_nodb_text", _S69_WISP_DEP, ["graph", "a-wisp-2", "--no-db"])
case("revwr_graph_wisp_eph_nodb", _S69_WISP_DEP, ["graph", "a-3", "--no-db", "--json"])
case("revwr_graph_wisp_name", _S69_WISP_DEP, ["graph", "a-wisp-2", "--json"])
