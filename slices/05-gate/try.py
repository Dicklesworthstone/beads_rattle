# Round 2 exploratory queries for slice 05: gate list, epic status, epic close-eligible
import sqlite3 as _sqlite3
import tempfile as _tempfile


def with_gates(base_kind, orders, text=None, **more):
    """Build a @bundle starting from stored database `base_kind`, running SQL `orders` on beads.db."""
    files = {}
    with _tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


# ---- 1. `gate list`: rich SQLite rows (passed=1, note, recorded_by, control chars, legacy-only, history-only, case-sensitivity, ordering)
GATES_FULL = with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(10, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'build #42', 'alice', '2026-09-21 14:13:20'),"
    "(2, 'a-1', 'in_progress', 'in_review', 3, 'lint\x07', 'bot\t1', 0, 'bad\nline', '', '2026-09-20 01:02:03'),"
    "(5, 'a-1', 'open', 'closed', 1, 'sec', 'ops', 1, '', NULL, '2026-09-21 00:00:00')",
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'ci_green', 'ci', 1, 'mirror', 'alice', '2026-09-21 14:13:20'),"
    "('a-1', 'CI_GREEN', 'ci', 1, 'case diff', 'bob', '2026-09-21 14:13:20'),"
    "('a-1', 'alpha', 'p1', 1, 'legacy note', 'bob', '2026-09-21 14:13:20'),"
    "('a-1', 'alpha', 'p0', 0, '', 'bob', '2026-09-21 14:13:20')",
], text=ONE)

GATES_LEGACY_ONLY = with_gates("clean", [
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'old_gate', 'old_prov', 1, 'legacy', 'bob', '2026-09-21 14:13:20')",
], text=ONE)

GATES_HIST_ONLY = with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, NULL, 'alice', '2026-09-21 14:13:20')",
], text=ONE)

case("t2_gate_full_json", GATES_FULL, ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_full_text", GATES_FULL, ["@bundle", "gate", "list", "a-1"])
case("t2_gate_legacy_only_json", GATES_LEGACY_ONLY, ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_legacy_only_text", GATES_LEGACY_ONLY, ["@bundle", "gate", "list", "a-1"])
case("t2_gate_hist_only_json", GATES_HIST_ONLY, ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_hist_only_text", GATES_HIST_ONLY, ["@bundle", "gate", "list", "a-1"])

# Does auto-import preserve gate rows? And what about dirty/newer/modified jsonl?
case("t2_gate_import_keeps", with_gates("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci', 'gh', 1, 'ok', 'alice', '2026-09-21 14:13:20')",
], text=jsonl(issue("a-1", title="NEW", status="in_progress", updated_at="2026-10-01T00:00:00Z"))),
    ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_dirty", stored("dirty", ONE), ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_newer", stored("newer", FILE), ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_no_file", stored("rich_elsewhere", None, **{}), ["@bundle", "gate", "list", "a-1", "--json"])

# gate list with routes broken, tty+flags, env+flags, padded id, custom status
case("t2_gate_routes_bad", bundle(**{"issues.jsonl": ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("t2_gate_tty_json", ONE, ["@tty", "gate", "list", "a-1", "--json"])
case("t2_gate_tty_robot", ONE, ["@tty", "gate", "list", "a-1", "--robot"])
case("t2_gate_tty_no_color", ONE, ["@tty", "gate", "list", "a-1", "--no-color"])
case("t2_gate_tty_env_no_color", ONE, ["@tty", "@NO_COLOR=1", "gate", "list", "a-1"])
case("t2_gate_tty_dumb", ONE, ["@tty", "@TERM=dumb", "gate", "list", "a-1"])
case("t2_gate_tty_quiet", ONE, ["@tty", "gate", "list", "a-1", "-q"])
case("t2_gate_toon_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--json"])
case("t2_gate_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--robot"])
case("t2_gate_toon_quiet", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "-q"])
case("t2_gate_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "gate", "list", "a-1", "-q"])
case("t2_gate_padded", ONE, ["gate", "list", " a-1 ", "--json"])
case("t2_gate_custom_status", jsonl(issue("a-1", status="review")), ["gate", "list", "a-1", "--json"])

# ---- 2. `epic status`: all fields on Issue, special statuses, rounding, tty/color/env, routes
ALL_FIELDS_EPIC = jsonl(
    issue("e-full", title="Full\x07\t\nTitle", description="desc", design="des", acceptance_criteria="- [ ] a",
          prerequisites="- [x] p", notes="note", status="in_progress", priority=0, issue_type="EPIC",
          assignee="alice", owner="bob", estimated_minutes=30, created_by="carol",
          closed_at="2026-01-03T00:00:00Z", close_reason="cr", closed_by_session="sess",
          bypassed_policy=True, bypass_reason="br", policy_gates_fired=["g1"],
          due_at="2026-02-01T00:00:00Z", defer_until="2026-02-02T00:00:00Z",
          external_ref="EXT-1", source_system="sys", source_repo="repo", source_repo_path="/p",
          agent_context='{"k":1}', deleted_at="2026-01-04T00:00:00Z", deleted_by="del", delete_reason="dr",
          original_type="task", compaction_level=2, compacted_at="2026-01-05T00:00:00Z",
          compacted_at_commit="abc", original_size=42, sender="snd", pinned=True,
          labels=["l1", "l2"], comments=[comment("e-full")],
          dependencies=[dep("e-full", "t-1", "blocks")]),
    issue("t-1", status="closed", closed_at=T, dependencies=[
        dep("t-1", "e-full", "parent-child"),
        dep("t-1", "e-full", "parent-child"),
    ]),
    issue("t-2", status="open", dependencies=[dep("t-2", "e-full", "parent-child")]),
    issue("t-3", status="open", dependencies=[dep("t-3", "e-full", "parent-child")]),
    issue("t-wisp", status="open", ephemeral=True, dependencies=[dep("t-wisp", "e-full", "parent-child")]),
    issue("e-done", issue_type="epic", status="done"),
    issue("e-custom", issue_type="epic", status="review"),
    issue("e-pinned", issue_type="epic", status="pinned", pinned=True),
)
case("t2_epic_all_json", ALL_FIELDS_EPIC, ["epic", "status", "--json"])
case("t2_epic_all_text", ALL_FIELDS_EPIC, ["epic", "status"])
case("t2_epic_tty_no_color", ALL_FIELDS_EPIC, ["@tty", "epic", "status", "--no-color"])
case("t2_epic_tty_env_no_color", ALL_FIELDS_EPIC, ["@tty", "@NO_COLOR=1", "epic", "status"])
case("t2_epic_tty_dumb", ALL_FIELDS_EPIC, ["@tty", "@TERM=dumb", "epic", "status"])
case("t2_epic_tty_json", ALL_FIELDS_EPIC, ["@tty", "epic", "status", "--json"])
case("t2_epic_tty_quiet", ALL_FIELDS_EPIC, ["@tty", "epic", "status", "-q"])
case("t2_epic_cfg_color_term", configured("display:\n  color: true\n", **{"issues.jsonl": ALL_FIELDS_EPIC}),
     ["@bundle", "@TERM=xterm-256color", "epic", "status"])
case("t2_epic_cfg_color_under", configured("display_color: true\n", **{"issues.jsonl": ALL_FIELDS_EPIC}),
     ["@bundle", "@TERM=xterm-256color", "epic", "status"])
case("t2_epic_routes_bad", bundle(**{"issues.jsonl": ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "epic", "status", "--json"])
case("t2_epic_toon_quiet", ALL_FIELDS_EPIC, ["@BR_OUTPUT_FORMAT=toon", "epic", "status", "-q"])
case("t2_epic_env_json_quiet", ALL_FIELDS_EPIC, ["@BR_OUTPUT_FORMAT=json", "epic", "status", "-q"])
case("t2_epic_elig_none_text", jsonl(issue("e-1", issue_type="epic")), ["epic", "status", "--eligible-only"])

# ---- 3. `epic close-eligible`: locks on clean db, dry-run, 0 eligible, wisp, comment, deleted_at, last-touched, batch failure
ELIG_ONE = jsonl(
    issue("e-1", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
)
case("t2_ec_clean_none", stored("clean", ONE), ["@bundle", "epic", "close-eligible", "--json"])
case("t2_ec_clean_dry", stored("clean", ONE), ["@bundle", "epic", "close-eligible", "--dry-run", "--json"])
case("t2_ec_no_db_none", ONE, ["epic", "close-eligible", "--no-db", "--json"])
case("t2_ec_no_db_dry", ELIG_ONE, ["epic", "close-eligible", "--no-db", "--dry-run", "--json"])
case("t2_ec_no_flush_none", ONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("t2_ec_no_flush_one", ELIG_ONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("t2_ec_wisp_none_no_db", jsonl(issue("e-1", issue_type="epic"), issue("a-wisp-1", ephemeral=True)),
     ["epic", "close-eligible", "--no-db", "--json"])
case("t2_ec_wisp_dry_no_db", jsonl(issue("e-1", issue_type="epic"), issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]), issue("a-wisp-1", ephemeral=True)),
     ["epic", "close-eligible", "--no-db", "--dry-run", "--json"])
case("t2_ec_blank_comment_none", ONE, ["epic", "close-eligible", "--transition-comment", "   ", "--json"])
case("t2_ec_blank_comment_dry", ELIG_ONE, ["epic", "close-eligible", "--dry-run", "--transition-comment", "   ", "--json"])
case("t2_ec_comment_clock", ELIG_ONE, ["@clock=1790000000.123456789", "epic", "close-eligible", "--transition-comment", "  hi  ", "--json"])
case("t2_ec_comment_long_actor", ELIG_ONE, ["epic", "close-eligible", "--actor", "a" * 201, "--transition-comment", "hi", "--json"])
case("t2_ec_long_actor_no_comment", ELIG_ONE, ["epic", "close-eligible", "--actor", "a" * 201, "--json"])
case("t2_ec_deleted_at", jsonl(
    issue("e-1", issue_type="epic", deleted_at=T, deleted_by="u", delete_reason="r",
          closed_by_session="s", close_reason="old", bypassed_policy=True, bypass_reason="b", policy_gates_fired=["g"]),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("t2_ec_batch_one_later", jsonl(
    issue("e-1", issue_type="epic", priority=1),
    issue("e-2", issue_type="epic", priority=2, created_at="2027-01-01T00:00:00Z", updated_at="2027-01-01T00:00:00Z"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
    issue("t-2", status="closed", closed_at=T, dependencies=[dep("t-2", "e-2", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("t2_ec_nested_epics", jsonl(
    issue("e-1", issue_type="epic"),
    issue("e-2", issue_type="epic", dependencies=[dep("e-2", "e-1", "parent-child")]),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-2", "parent-child")]),
), ["epic", "close-eligible", "--json"])
case("t2_ec_last_touched_stays", bundle(**{"issues.jsonl": ELIG_ONE, "last-touched": "keep-me\nunknown\n"}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("t2_ec_tty_no_color", ELIG_ONE, ["@tty", "epic", "close-eligible", "--no-color"])
case("t2_ec_tty_env_no_color", ELIG_ONE, ["@tty", "@NO_COLOR=1", "epic", "close-eligible"])
case("t2_ec_tty_dumb", ELIG_ONE, ["@tty", "@TERM=dumb", "epic", "close-eligible"])
case("t2_ec_tty_json", ELIG_ONE, ["@tty", "epic", "close-eligible", "--json"])
case("t2_ec_tty_quiet", ELIG_ONE, ["@tty", "epic", "close-eligible", "-q"])
case("t2_ec_dry_quiet", ELIG_ONE, ["epic", "close-eligible", "--dry-run", "-q"])
case("t2_ec_dry_quiet_json", ELIG_ONE, ["epic", "close-eligible", "--dry-run", "-q", "--json"])
case("t2_ec_env_json", ELIG_ONE, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible"])
case("t2_ec_env_json_quiet", ELIG_ONE, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible", "-q"])
case("t2_ec_dry_toon", ELIG_ONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "--dry-run"])
case("t2_ec_dry_env_json", ELIG_ONE, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible", "--dry-run"])
case("t2_ec_routes_bad", bundle(**{"issues.jsonl": ELIG_ONE, "routes.jsonl": "{not json\n"}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("t2_ec_empty_file", "", ["epic", "close-eligible", "--json"])
case("t2_ec_no_file", bundle(), ["@bundle", "epic", "close-eligible", "--json"])
