# S25: `gate report` (refused, DISC-043), `gate list`, `epic status`, and `epic close-eligible`.
import sqlite3 as _s05_sqlite3
import tempfile as _s05_tempfile
import zlib as _s05_zlib


def _s05_with_gates(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle starting from stored database `base_kind`, running SQL `orders` on beads.db."""
    files = {}
    with _s05_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s05_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s05_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


_S05_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)

# ---- S25.1: `gate report` (writes SQLite database only, never issues.jsonl -> refused under DISC-043)
case("gated_report_policy_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "build #42", "--json"])
case("gated_report_policy_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed"])
case("gated_report_policy_robot", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--robot"])
case("gated_report_policy_fail", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed", "--json"])
case("gated_report_policy_no_to", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("gated_report_no_db", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--no-db", "--json"])
case("gated_report_no_policy", ONE,
     ["gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("gated_report_missing_gate", ONE, ["gate", "report", "a-1", "--provider", "ci", "--status", "pass"])
case("gated_report_missing_provider", ONE, ["gate", "report", "a-1", "--gate", "g", "--status", "pass"])
case("gated_report_missing_status", ONE, ["gate", "report", "a-1", "--gate", "g", "--provider", "p"])
case("gated_report_bad_status", ONE, ["gate", "report", "a-1", "--gate", "g", "--provider", "p", "--status", "maybe"])
case("gated_report_no_id", ONE, ["gate", "report", "--gate", "g", "--provider", "p", "--status", "pass"])
case("gated_report_two_ids", ONE, ["gate", "report", "a-1", "a-2", "--gate", "g", "--provider", "p", "--status", "pass"])
case("gated_report_no_sub", ONE, ["gate"])

# ---- S25.2, S25.3, S25.4: `gate list`
_S05_GATES_FULL = _s05_with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(10, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'build \"#42\" \u00e9', 'alice', '2026-09-21 14:13:20'),"
    "(2, 'a-1', 'in_progress', 'in_review', 3, 'lint\x07', 'bot\t1', 0, 'bad\nline', '', '2026-09-20 01:02:03'),"
    "(5, 'a-1', 'open', 'closed', 1, 'sec', 'ops', 1, '', NULL, '2026-09-21 00:00:00')",
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'ci_green', 'ci', 1, 'mirror', 'alice', '2026-09-21 14:13:20'),"
    "('a-1', 'CI_GREEN', 'ci', 1, 'case diff', 'bob', '2026-09-21 14:13:20'),"
    "('a-1', 'alpha', 'p1', 1, 'legacy \"note\"', 'bob', '2026-09-21 14:13:20'),"
    "('a-1', 'alpha', 'p0', 0, '', 'bob', '2026-09-21 14:13:20'),"
    "('a-1', 'zeta', 'z', 0, NULL, 'bob', '2026-09-21 14:13:20')",
], text=ONE)

_S05_GATES_LEGACY_ONLY = _s05_with_gates("clean", [
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'old_gate', 'old_prov', 1, 'legacy', 'bob', '2026-09-21 14:13:20')",
], text=ONE)

_S05_GATES_HIST_ONLY = _s05_with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, NULL, 'alice', '2026-09-21 14:13:20')",
], text=ONE)

_S05_GATES_IMPORT = _s05_with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, 'ok', 'alice', '2026-09-21 14:13:20')",
], text=jsonl(issue("a-1", title="NEW", status="in_progress", updated_at="2026-10-01T00:00:00Z")))

_S05_GATES_EDGE = _s05_with_gates("rich", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(4294967297, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, NULL, NULL, '2026-09-21 14:13:20'),"
    "(5, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, NULL, NULL, '2026-09-21 14:13:20'),"
    "(6, 'a-2', 'open', 'closed', 0, 'other_only', 'p1', 1, NULL, NULL, '2026-09-21 14:13:20')",
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'other_only', 'p1', 1, NULL, NULL, '2026-09-21 14:13:20'),"
    "('a-1', 'ci', 'other_prov', 1, NULL, NULL, '2026-09-21 14:13:20'),"
    "('a-1', 'ab', 'a', 1, NULL, NULL, '2026-09-21 14:13:20'),"
    "('a-1', 'a', 'bc', 1, NULL, NULL, '2026-09-21 14:13:20')",
])

_S05_DOTTED = jsonl(issue("a-1.1", title='Quote "hi" \u00e9'))
_S05_CLOSED = jsonl(issue("a-1", status="closed", closed_at=T))
_S05_TOMB = jsonl(issue("a-1", status="tombstone", deleted_at=T))
_S05_WISP = jsonl(issue("a-1"), issue("a-wisp-1", ephemeral=True))
_S05_CUSTOM = jsonl(issue("a-1", status="review"))

case("gated_list_json", ONE, ["gate", "list", "a-1", "--json"])
case("gated_list_robot", ONE, ["gate", "list", "a-1", "--robot"])
case("gated_list_text", ONE, ["gate", "list", "a-1"])
case("gated_list_quiet", ONE, ["gate", "list", "a-1", "-q"])
case("gated_list_quiet_json", ONE, ["gate", "list", "a-1", "-q", "--json"])
case("gated_list_quiet_robot", ONE, ["gate", "list", "a-1", "-q", "--robot"])
case("gated_list_no_db_json", ONE, ["gate", "list", "a-1", "--no-db", "--json"])
case("gated_list_no_db_text", ONE, ["gate", "list", "a-1", "--no-db"])
case("gated_list_upper_json", ONE, ["gate", "list", "A-1", "--json"])
case("gated_list_upper_text", ONE, ["gate", "list", "A-1"])
case("gated_list_closed_json", _S05_CLOSED, ["gate", "list", "a-1", "--json"])
case("gated_list_tombstone_json", _S05_TOMB, ["gate", "list", "a-1", "--json"])
case("gated_list_tombstone_text", _S05_TOMB, ["gate", "list", "a-1"])
case("gated_list_custom_status_json", _S05_CUSTOM, ["gate", "list", "a-1", "--json"])
case("gated_list_dotted_id_json", _S05_DOTTED, ["gate", "list", "a-1.1", "--json"])
case("gated_list_dotted_id_text", _S05_DOTTED, ["gate", "list", "a-1.1"])
case("gated_list_missing_json", ONE, ["gate", "list", "a-9", "--json"])
case("gated_list_missing_text", ONE, ["gate", "list", "a-9"])
case("gated_list_empty_file_json", "", ["gate", "list", "a-1", "--json"])
case("gated_list_wisp_json", _S05_WISP, ["gate", "list", "a-wisp-1", "--json"])
case("gated_list_part_id_json", ONE, ["gate", "list", "1", "--json"])
case("gated_list_padded_id_json", ONE, ["gate", "list", " a-1 ", "--json"])
case("gated_list_bad_line_json", ONE + "{\n", ["gate", "list", "a-1", "--json"])
case("gated_list_bad_line_text", ONE + "{\n", ["gate", "list", "a-1"])
case("gated_list_no_id", ONE, ["gate", "list", "--json"])
case("gated_list_two_ids", ONE, ["gate", "list", "a-1", "a-2", "--json"])
case("gated_list_bad_opt", ONE, ["gate", "list", "a-1", "--frob"])

# Database rows for `gate list`
case("gated_list_rich_json", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_rich_text", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-1"])
case("gated_list_rich_robot", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-1", "--robot"])
case("gated_list_rich_quiet", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-1", "-q"])
case("gated_list_rich_no_db", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-1", "--no-db", "--json"])
case("gated_list_rich_other_json", stored("rich_elsewhere", None), ["@bundle", "gate", "list", "a-2", "--json"])
case("gated_list_full_json", _S05_GATES_FULL, ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_full_text", _S05_GATES_FULL, ["@bundle", "gate", "list", "a-1"])
case("gated_list_legacy_only_json", _S05_GATES_LEGACY_ONLY, ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_legacy_only_text", _S05_GATES_LEGACY_ONLY, ["@bundle", "gate", "list", "a-1"])
case("gated_list_hist_only_json", _S05_GATES_HIST_ONLY, ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_hist_only_text", _S05_GATES_HIST_ONLY, ["@bundle", "gate", "list", "a-1"])
case("gated_list_edge_json", _S05_GATES_EDGE, ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_edge_text", _S05_GATES_EDGE, ["@bundle", "gate", "list", "a-1"])
case("gated_list_import_keeps_json", _S05_GATES_IMPORT, ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_dirty_json", stored("dirty", ONE), ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_newer_json", stored("newer", FILE), ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_no_file_json", bundle(**{k: v for k, v in DATABASES["rich_elsewhere"].items() if k != "issues.jsonl"}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_old_schema_json", stored("version_12", ONE), ["@bundle", "gate", "list", "a-1", "--json"])

# Environment, TTY, policy, routes, no tracker for `gate list`
case("gated_list_toon_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("gated_list_toon_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--json"])
case("gated_list_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--robot"])
case("gated_list_toon_quiet", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "-q"])
case("gated_list_env_json_text", ONE, ["@BR_OUTPUT_FORMAT=json", "gate", "list", "a-1"])
case("gated_list_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "gate", "list", "a-1", "-q"])
case("gated_list_toon_default_text", ONE, ["@TOON_DEFAULT_FORMAT=toon", "gate", "list", "a-1"])
case("gated_list_tty_text", ONE, ["@tty", "gate", "list", "a-1"])
case("gated_list_tty_no_color", ONE, ["@tty", "gate", "list", "a-1", "--no-color"])
case("gated_list_tty_env_no_color", ONE, ["@tty", "@NO_COLOR=1", "gate", "list", "a-1"])
case("gated_list_tty_dumb", ONE, ["@tty", "@TERM=dumb", "gate", "list", "a-1"])
case("gated_list_tty_json", ONE, ["@tty", "gate", "list", "a-1", "--json"])
case("gated_list_tty_quiet", ONE, ["@tty", "gate", "list", "a-1", "-q"])
case("gated_list_policy_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_routes_bad_json", bundle(**{"issues.jsonl": ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("gated_list_no_tracker", json.dumps({}), ["@bundle", "gate", "list", "a-1", "--json"])

# ---- S25.5, S25.6, S25.7: `epic status`
_S05_EPICS = jsonl(
    issue("e-1", title="Eligible", issue_type="epic", priority=2, labels=["lbl"], description="desc",
          created_at="2026-01-01T00:00:00Z", updated_at="2026-01-02T00:00:00Z"),
    issue("e-2", title="Half", issue_type="epic", priority=1, created_at="2026-01-01T00:00:00Z"),
    issue("e-3", title="Empty", issue_type="epic", priority=2, created_at="2026-01-03T00:00:00Z"),
    issue("e-4", title="ClosedEpic", issue_type="epic", status="closed", closed_at=T),
    issue("e-5", title="DeferredEpic", issue_type="epic", status="deferred"),
    issue("e-6", title="TemplateEpic", issue_type="epic", is_template=True),
    issue("e-7", title="WispEpic", issue_type="epic", ephemeral=True),
    issue("e-8", title="TombEpic", issue_type="epic", status="tombstone", deleted_at=T),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("t-2", status="tombstone", deleted_at=T, dependencies=[dep("t-2", "e-1", "parent-child")]),
    issue("t-3", status="open", is_template=True, dependencies=[dep("t-3", "e-1", "parent-child")]),
    issue("t-4", status="closed", closed_at=T, dependencies=[dep("t-4", "e-2", "parent-child")]),
    issue("t-5", status="open", dependencies=[dep("t-5", "e-2", "parent-child")]),
    issue("t-6", status="open", dependencies=[dep("t-6", "e-2", "blocks")]),
    issue("t-7", status="closed", closed_at=T, dependencies=[dep("t-7", "e-5", "parent-child")]),
    issue("e-1.1", status="open"),
)

_S05_ALL_FIELDS = jsonl(
    issue("e-full.1", title='Full\x07\t\n"Title" \u00e9', description="desc", design="des", acceptance_criteria="- [ ] a",
          prerequisites="- [x] p", notes="note", status="in_progress", priority=0, issue_type="EPIC",
          assignee="alice", owner="bob", estimated_minutes=30, created_by="carol",
          created_at="2026-01-02T03:04:05.125+02:00", updated_at="2026-01-02T03:04:05.125+02:00",
          closed_at="2026-01-03T00:00:00Z", close_reason="cr", closed_by_session="sess",
          bypassed_policy=True, bypass_reason="br", policy_gates_fired=["g1"],
          due_at="2026-02-01T00:00:00Z", defer_until="2026-02-02T00:00:00Z",
          external_ref="EXT-1", source_system="sys", source_repo="repo", source_repo_path="/p",
          agent_context='{"k":1}', deleted_at="2026-01-04T00:00:00Z", deleted_by="del", delete_reason="dr",
          original_type="task", compaction_level=2, compacted_at="2026-01-05T00:00:00Z",
          compacted_at_commit="abc", original_size=42, sender="snd", pinned=True,
          labels=["l1", "l2"], comments=[comment("e-full.1")],
          dependencies=[dep("e-full.1", "t-1", "blocks")]),
    issue("t-1", status="closed", closed_at=T, dependencies=[
        dep("t-1", "e-full.1", "parent-child"),
        dep("t-1", "e-full.1", "parent-child"),
    ]),
    issue("t-2", status="open", dependencies=[dep("t-2", "e-full.1", "parent-child")]),
    issue("t-3", status="open", dependencies=[dep("t-3", "e-full.1", "parent-child")]),
    issue("t-wisp", status="open", ephemeral=True, dependencies=[dep("t-wisp", "e-full.1", "parent-child")]),
    issue("e-done", issue_type="epic", status="done"),
    issue("e-custom", issue_type="epic", status="review"),
    issue("e-pinned", issue_type="epic", status="pinned", pinned=True),
)

_S05_ROUNDING = jsonl(
    issue("e-a", title="Two Thirds", issue_type="epic", priority=1),
    issue("e-b", title="One Seventh", issue_type="epic", priority=2),
    issue("e-c", title="Zero One", issue_type="epic", priority=3),
    issue("a-1", status="closed", closed_at=T, dependencies=[dep("a-1", "e-a", "parent-child")]),
    issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "e-a", "parent-child")]),
    issue("a-3", status="open", dependencies=[dep("a-3", "e-a", "parent-child")]),
    issue("b-1", status="closed", closed_at=T, dependencies=[dep("b-1", "e-b", "parent-child")]),
    *(issue(f"b-{i}", status="open", dependencies=[dep(f"b-{i}", "e-b", "parent-child")]) for i in range(2, 8)),
    issue("c-1", status="open", dependencies=[dep("c-1", "e-c", "parent-child")]),
)

_S05_TIES = jsonl(
    issue("e-z", issue_type="epic", priority=2, created_at="2026-01-02T03:04:05.5Z", updated_at="2026-01-02T03:04:05.5Z"),
    issue("e-a", issue_type="epic", priority=2, created_at="2026-01-02T03:04:05.5Z", updated_at="2026-01-02T03:04:05.5Z"),
    issue("e-m", issue_type="epic", priority=2, created_at="2026-01-02T03:04:05.9Z", updated_at="2026-01-02T03:04:05.9Z"),
)

_S05_SHARED = jsonl(
    issue("e-1", issue_type="epic"),
    issue("e-2", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[
        dep("t-1", "e-1", "parent-child"),
        dep("t-1", "e-2", "parent-child"),
    ]),
)

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"gated_epic_status_{how}", _S05_EPICS, ["epic", "status", *words])
    case(f"gated_epic_status_eligible_{how}", _S05_EPICS, ["epic", "status", "--eligible-only", *words])
    case(f"gated_epic_status_eligible_none_{how}", jsonl(issue("e-1", issue_type="epic")), ["epic", "status", "--eligible-only", *words])
    case(f"gated_epic_status_empty_{how}", "", ["epic", "status", *words])
    case(f"gated_epic_status_no_epics_{how}", ONE, ["epic", "status", *words])
    case(f"gated_epic_status_one_{how}", jsonl(issue("e-1", issue_type="epic")), ["epic", "status", *words])
    case(f"gated_epic_status_all_fields_{how}", _S05_ALL_FIELDS, ["epic", "status", *words])
    case(f"gated_epic_status_rounding_{how}", _S05_ROUNDING, ["epic", "status", *words])
    case(f"gated_epic_status_no_db_{how}", _S05_EPICS, ["epic", "status", "--no-db", *words])
    case(f"gated_epic_status_quiet_{how}", _S05_EPICS, ["epic", "status", "-q", *words])
    case(f"gated_epic_status_bad_line_{how}", ONE + "{\n", ["epic", "status", *words])
case("gated_epic_status_ties_json", _S05_TIES, ["epic", "status", "--json"])
case("gated_epic_status_shared_child_json", _S05_SHARED, ["epic", "status", "--json"])
case("gated_epic_status_robot", _S05_EPICS, ["epic", "status", "--robot"])
case("gated_epic_status_word", _S05_EPICS, ["epic", "status", "e-1"])
case("gated_epic_no_sub", _S05_EPICS, ["epic"])

# Databases, env, TTY, policy, routes for `epic status`
case("gated_epic_status_db_rich_json", stored("rich", None), ["@bundle", "epic", "status", "--json"])
case("gated_epic_status_db_clean_json", stored("clean", ONE), ["@bundle", "epic", "status", "--json"])
case("gated_epic_status_db_dirty_json", stored("dirty", ONE), ["@bundle", "epic", "status", "--json"])
case("gated_epic_status_db_newer_json", stored("newer", FILE), ["@bundle", "epic", "status", "--json"])
case("gated_epic_status_toon_text", _S05_EPICS, ["@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("gated_epic_status_toon_json", _S05_EPICS, ["@BR_OUTPUT_FORMAT=toon", "epic", "status", "--json"])
case("gated_epic_status_toon_quiet", _S05_EPICS, ["@BR_OUTPUT_FORMAT=toon", "epic", "status", "-q"])
case("gated_epic_status_env_json_text", _S05_EPICS, ["@BR_OUTPUT_FORMAT=json", "epic", "status"])
case("gated_epic_status_env_json_quiet", _S05_EPICS, ["@BR_OUTPUT_FORMAT=json", "epic", "status", "-q"])
case("gated_epic_status_tty_text", _S05_EPICS, ["@tty", "epic", "status"])
case("gated_epic_status_tty_no_color", _S05_EPICS, ["@tty", "epic", "status", "--no-color"])
case("gated_epic_status_tty_env_no_color", _S05_EPICS, ["@tty", "@NO_COLOR=1", "epic", "status"])
case("gated_epic_status_tty_dumb", _S05_EPICS, ["@tty", "@TERM=dumb", "epic", "status"])
case("gated_epic_status_tty_json", _S05_EPICS, ["@tty", "epic", "status", "--json"])
case("gated_epic_status_tty_quiet", _S05_EPICS, ["@tty", "epic", "status", "-q"])
case("gated_epic_status_routes_bad_json", bundle(**{"issues.jsonl": ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "epic", "status", "--json"])
case("gated_epic_status_policy_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "epic", "status", "--json"])

# ---- S25.8, S25.9, S25.10: `epic close-eligible`
_S05_ELIG = jsonl(
    issue("e-1", title='First\x07 "hi" \u00e9', issue_type="epic", priority=2, labels=["l"], comments=[comment("e-1", id=5)]),
    issue("e-2", title="Second", issue_type="epic", priority=1),
    issue("e-3", title="OpenChild", issue_type="epic", priority=0),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("t-2", status="closed", closed_at=T, dependencies=[dep("t-2", "e-2", "parent-child")]),
    issue("t-3", status="open", dependencies=[dep("t-3", "e-3", "parent-child")]),
)
_S05_ELIG_ONE = jsonl(
    issue("e-1", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
)

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"gated_epic_close_{how}", _S05_ELIG, ["epic", "close-eligible", *words])
    case(f"gated_epic_close_quiet_{how}", _S05_ELIG, ["epic", "close-eligible", "-q", *words])
    case(f"gated_epic_close_no_db_{how}", _S05_ELIG, ["epic", "close-eligible", "--no-db", *words])
    case(f"gated_epic_close_none_{how}", ONE, ["epic", "close-eligible", *words])
    case(f"gated_epic_close_empty_{how}", "", ["epic", "close-eligible", *words])
    case(f"gated_epic_close_dry_{how}", _S05_ELIG, ["epic", "close-eligible", "--dry-run", *words])
    case(f"gated_epic_close_dry_quiet_{how}", _S05_ELIG, ["epic", "close-eligible", "--dry-run", "-q", *words])
    case(f"gated_epic_close_dry_none_{how}", ONE, ["epic", "close-eligible", "--dry-run", *words])
    case(f"gated_epic_close_dry_no_db_{how}", _S05_ELIG_ONE, ["epic", "close-eligible", "--dry-run", "--no-db", *words])
    case(f"gated_epic_close_comment_{how}", _S05_ELIG, ["epic", "close-eligible", "--transition-comment", "  all done  ", *words])
case("gated_epic_close_none_quiet", ONE, ["epic", "close-eligible", "-q"])
case("gated_epic_close_dry_no_flush_json", _S05_ELIG, ["epic", "close-eligible", "--dry-run", "--no-auto-flush", "--json"])
case("gated_epic_close_comment_clock_json", _S05_ELIG_ONE,
     ["@clock=1790000000.123456789", "epic", "close-eligible", "--transition-comment", "  hi  ", "--json"])
case("gated_epic_close_comment_blank_json", _S05_ELIG_ONE,
     ["epic", "close-eligible", "--transition-comment", "   ", "--json"])
case("gated_epic_close_comment_blank_none_json", ONE,
     ["epic", "close-eligible", "--transition-comment", "   ", "--json"])
case("gated_epic_close_comment_blank_dry_json", _S05_ELIG_ONE,
     ["epic", "close-eligible", "--dry-run", "--transition-comment", "   ", "--json"])
case("gated_epic_close_comment_actor_long_json", _S05_ELIG_ONE,
     ["epic", "close-eligible", "--actor", "a" * 201, "--transition-comment", "hi", "--json"])
case("gated_epic_close_actor_long_no_comment_json", _S05_ELIG_ONE,
     ["epic", "close-eligible", "--actor", "a" * 201, "--json"])
case("gated_epic_close_actor_cfg_json", configured("actor: zed\n", **{"issues.jsonl": _S05_ELIG_ONE}),
     ["@bundle", "epic", "close-eligible", "--transition-comment", "done", "--json"])
case("gated_epic_close_blocked_json", jsonl(
    issue("e-1", issue_type="epic", dependencies=[dep("e-1", "b-1", "blocks")]),
    issue("b-1", status="open"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_dotted_json", jsonl(
    issue("e-1", issue_type="epic"),
    issue("e-1.1", status="open"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_nested_json", jsonl(
    issue("e-1", issue_type="epic"),
    issue("e-2", issue_type="epic", dependencies=[dep("e-2", "e-1", "parent-child")]),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-2", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_deferred_json", jsonl(
    issue("e-1", issue_type="epic", status="deferred"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_deleted_no_at_json", jsonl(
    issue("e-1", issue_type="epic", deleted_by="u", delete_reason="r", defer_until="2027-01-01T00:00:00Z"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_deleted_with_at_json", jsonl(
    issue("e-1", issue_type="epic", deleted_at=T, deleted_by="u", delete_reason="r",
          closed_by_session="s", close_reason="old", bypassed_policy=True, bypass_reason="b", policy_gates_fired=["g"]),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_later_json", jsonl(
    issue("e-1", issue_type="epic", created_at="2027-01-01T00:00:00Z", updated_at="2027-01-01T00:00:00Z"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_batch_one_later_json", jsonl(
    issue("e-1", issue_type="epic", priority=1),
    issue("e-2", issue_type="epic", priority=2, created_at="2027-01-01T00:00:00Z", updated_at="2027-01-01T00:00:00Z"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("t-2", status="closed", closed_at=T, dependencies=[dep("t-2", "e-2", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("gated_epic_close_clock_json", _S05_ELIG_ONE, ["@clock=1790000000.123456789", "epic", "close-eligible", "--json"])
case("gated_epic_close_wisp_no_db_json", jsonl(
    issue("e-1", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("a-wisp-1", ephemeral=True),
), ["epic", "close-eligible", "--no-db", "--json"])
case("gated_epic_close_wisp_none_no_db_json", jsonl(
    issue("e-1", issue_type="epic"),
    issue("a-wisp-1", ephemeral=True),
), ["epic", "close-eligible", "--no-db", "--json"])
case("gated_epic_close_wisp_dry_no_db_json", jsonl(
    issue("e-1", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("a-wisp-1", ephemeral=True),
), ["epic", "close-eligible", "--no-db", "--dry-run", "--json"])
case("gated_epic_close_last_touched_stays", bundle(**{"issues.jsonl": _S05_ELIG_ONE, "last-touched": "keep-me\nunknown\n"}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_bad_line_json", ONE + "{\n", ["epic", "close-eligible", "--json"])
case("gated_epic_close_robot", _S05_ELIG_ONE, ["epic", "close-eligible", "--robot"])
case("gated_epic_close_word", _S05_ELIG_ONE, ["epic", "close-eligible", "e-1"])

# Databases, env, TTY, policy, routes, no file for `epic close-eligible`
case("gated_epic_close_no_flush_one_json", _S05_ELIG_ONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("gated_epic_close_no_flush_none_json", ONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("gated_epic_close_db_clean_none", stored("clean", ONE), ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_db_clean_dry", stored("clean", ONE), ["@bundle", "epic", "close-eligible", "--dry-run", "--json"])
case("gated_epic_close_db_dirty_dry", stored("dirty", ONE), ["@bundle", "epic", "close-eligible", "--dry-run", "--json"])
case("gated_epic_close_db_dirty_write", stored("dirty", ONE), ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_db_rich_json", stored("rich", None), ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_toon_text", _S05_ELIG_ONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("gated_epic_close_toon_json", _S05_ELIG_ONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "--json"])
case("gated_epic_close_dry_toon_text", _S05_ELIG_ONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "--dry-run"])
case("gated_epic_close_env_json_text", _S05_ELIG_ONE, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible"])
case("gated_epic_close_env_json_quiet", _S05_ELIG_ONE, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible", "-q"])
case("gated_epic_close_tty_text", _S05_ELIG_ONE, ["@tty", "epic", "close-eligible"])
case("gated_epic_close_dry_tty_text", _S05_ELIG_ONE, ["@tty", "epic", "close-eligible", "--dry-run"])
case("gated_epic_close_none_tty_text", ONE, ["@tty", "epic", "close-eligible"])
case("gated_epic_close_tty_no_color", _S05_ELIG_ONE, ["@tty", "epic", "close-eligible", "--no-color"])
case("gated_epic_close_tty_env_no_color", _S05_ELIG_ONE, ["@tty", "@NO_COLOR=1", "epic", "close-eligible"])
case("gated_epic_close_tty_dumb", _S05_ELIG_ONE, ["@tty", "@TERM=dumb", "epic", "close-eligible"])
case("gated_epic_close_tty_json", _S05_ELIG_ONE, ["@tty", "epic", "close-eligible", "--json"])
case("gated_epic_close_tty_quiet", _S05_ELIG_ONE, ["@tty", "epic", "close-eligible", "-q"])
case("gated_epic_close_policy_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S05_POLICY}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_routes_bad_json", bundle(**{"issues.jsonl": _S05_ELIG_ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("gated_epic_close_no_file_json", bundle(), ["@bundle", "epic", "close-eligible", "--json"])
