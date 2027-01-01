# Slice 51-setup-rest (`setupr_`, S72.1-S72.5):
# - S72.1: flush-failure DB-only fallback on mutating commands (`.br_history`, `.br-jsonl-write-*.lock`; `.sync.lock` left to slice 37)
# - S72.2: `ready` and `blocked` in read-only `.beads/` or beside non-writable `.write.lock`
# - S72.3: `gate list` with `.beads/policy.yaml` `workflow.gates` (`gated_transitions`, JSON/text/TOON/quiet)
# - S72.4: `--db` targeting `_beads` or symlinked `.beads` / `_beads`
# - S72.5: `.beads/policy.yaml` as one flow collection over several lines (JSON)
import json
import sqlite3 as _s51_sqlite3
import tempfile as _s51_tempfile


def _s51_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle starting from stored database `base_kind`, running SQL `orders` on beads.db."""
    files = {}
    with _s51_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s51_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


_S51_ALT_ISSUES = jsonl(
    issue("b-1", title="Alt one", issue_type="bug", priority=1, labels=["backend"]),
    issue("b-2", title="Alt two", labels=["ops"]),
    issue("b-3", title="Alt closed", status="closed", closed_at="2026-01-02T03:04:05Z"),
)
_S51_ALT_CFG = "issue_prefix: alt\n"

_S51_POL_SIMPLE = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)

_S51_POL_MULTI = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> in_progress\":\n"
    "      require_all:\n"
    "        - design_ok\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "        - min_reviewers: 1\n"
    "      require_if:\n"
    "        - label: auth\n"
    "          gate: security_sign_off\n"
    "        - priority: [0, 1]\n"
    "          gate:\n"
    "            min_reviewers: 2\n"
)

_S51_POL_EMPTY_RULE = (
    "workflow:\n"
    "  gates:\n"
    "    \"open -> closed\": {}\n"
)

_S51_POL_NULL_RULE = (
    "workflow:\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
)

_S51_POL_BAD_SPEC = (
    "workflow:\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - bogus: 1\n"
)

_S51_POL_MIN_REV_STRENGTH = (
    "workflow:\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - min_reviewers: 1\n"
    "      require_if:\n"
    "        - label: auth\n"
    "          gate:\n"
    "            min_reviewers: 2\n"
    "        - label: security\n"
    "          gate:\n"
    "            min_reviewers: 3\n"
)

_S51_AUTH_P1 = jsonl(issue("a-1", title="Auth fix", priority=1, labels=["Auth"], updated_at="2026-01-02T00:00:00Z"))
_S51_AUTH_SEC = jsonl(issue("a-1", title="Sec fix", priority=2, labels=["auth", "security"], updated_at="2026-01-02T00:00:00Z"))
_S51_CLOSED_ONE = jsonl(issue("a-1", title="Done", status="closed", closed_at="2026-01-02T03:04:05Z"))
_S51_EPIC_ELIG = jsonl(
    issue("a-1", title="Epic", issue_type="epic"),
    issue("a-2", title="Child", status="closed", closed_at="2026-01-02T03:04:05Z",
          dependencies=[dep("a-2", "a-1", "parent-child")]),
)
_S51_TWO_DEP = jsonl(
    issue("a-1", title="First"),
    issue("a-2", title="Second", dependencies=[dep("a-2", "a-1", "blocks")]),
)
_S51_NEWER_ONE = jsonl(issue("a-1", title="NEW", updated_at="2026-10-01T00:00:00Z"))

# ---- S72.1: flush-failure DB-only fallback on mutating commands (`.br_history` & `.br-jsonl-write-*.lock`)
case("setupr_flush_add_hist_file", bundle(**{"issues.jsonl": ONE, ".br_history": "x"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("setupr_flush_add_hist_nodb", bundle(**{"issues.jsonl": ONE, ".br_history": "x"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json", "--no-db"])
case("setupr_flush_update_hist_read", bundle(**{"issues.jsonl": ONE, ".br_history/": "mode:555"}),
     ["@bundle", "update", "a-1", "--title", "Updated", "--json"])
case("setupr_flush_update_hist_link", bundle(**{"issues.jsonl": ONE, "other__x": "", ".br_history": "link:other"}),
     ["@bundle", "update", "a-1", "--title", "Updated", "--json"])
case("setupr_flush_close_hist_file", bundle(**{"issues.jsonl": ONE, ".br_history": "x"}),
     ["@bundle", "close", "a-1", "--json"])
case("setupr_flush_close_hist_read", bundle(**{"issues.jsonl": ONE, ".br_history/": "mode:555"}),
     ["@bundle", "close", "a-1", "--json"])
case("setupr_flush_create_hist_link", bundle(**{"issues.jsonl": ONE, "other__x": "", ".br_history": "link:other"}),
     ["@bundle", "create", "New one", "--json"])
case("setupr_flush_create_hist_file", bundle(**{"issues.jsonl": ONE, ".br_history": "x"}),
     ["@bundle", "create", "New one", "--json"])
case("setupr_flush_reopen_hist_file", bundle(**{"issues.jsonl": _S51_CLOSED_ONE, ".br_history": "x"}),
     ["@bundle", "reopen", "a-1", "--json"])
case("setupr_flush_label_hist_read", bundle(**{"issues.jsonl": ONE, ".br_history/": "mode:555"}),
     ["@bundle", "label", "add", "a-1", "urgent", "--json"])
case("setupr_flush_dep_hist_file", bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2")), ".br_history": "x"}),
     ["@bundle", "dep", "add", "a-2", "a-1", "--json"])
case("setupr_flush_epic_hist_file", bundle(**{"issues.jsonl": _S51_EPIC_ELIG, ".br_history": "x"}),
     ["@bundle", "epic", "close-eligible", "--json"])
case("setupr_flush_db_file_lock_read", stored("clean", _S51_NEWER_ONE, **{".br-jsonl-write-<path-hash>.lock": "mode:444:"}),
     ["@bundle", "update", "a-1", "--title", "Updated", "--json"])
case("setupr_flush_db_file_lock_link", stored("clean", _S51_NEWER_ONE, **{"other__x": "", ".br-jsonl-write-<path-hash>.lock": "link:other"}),
     ["@bundle", "close", "a-1", "--json"])
# `--no-db` skips `.sync.lock`, and stale Phase-2 auto-import refuses unreadable `.sync.lock` (non-overlapping with slice 37):
case("setupr_flush_update_sync_read", bundle(**{"issues.jsonl": ONE, ".sync.lock": "mode:444:"}),
     ["@bundle", "update", "a-1", "--title", "Updated", "--no-db", "--json"])
case("setupr_flush_close_sync_folder", bundle(**{"issues.jsonl": ONE, ".sync.lock/": "mode:755"}),
     ["@bundle", "close", "a-1", "--no-db", "--json"])
case("setupr_flush_create_sync_folder", bundle(**{"issues.jsonl": ONE, ".sync.lock/": "mode:755"}),
     ["@bundle", "create", "New one", "--no-db", "--json"])
case("setupr_flush_reopen_sync_none", bundle(**{"issues.jsonl": _S51_CLOSED_ONE, ".sync.lock": "mode:0:"}),
     ["@bundle", "reopen", "a-1", "--no-db", "--json"])
case("setupr_flush_dep_sync_read", bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2")), ".sync.lock": "mode:444:"}),
     ["@bundle", "dep", "add", "a-2", "a-1", "--no-db", "--json"])
case("setupr_flush_epic_sync_read", bundle(**{"issues.jsonl": _S51_EPIC_ELIG, ".sync.lock": "mode:444:"}),
     ["@bundle", "epic", "close-eligible", "--no-db", "--json"])
case("setupr_flush_db_sync_read_stale", stored("clean", _S51_NEWER_ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- S72.2: `ready` and `blocked` in read-only `.beads/` or beside non-writable `.write.lock`
case("setupr_ready_ro_json", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "ready", "--json"])
case("setupr_ready_ro_text", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "ready"])
case("setupr_ready_ro_dirty", stored("dirty", ONE, root={".beads/": "mode:555"}),
     ["@bundle", "ready", "--json"])
case("setupr_ready_ro_no_file", bundle(root={".beads/": "mode:555"}),
     ["@bundle", "ready", "--json"])
case("setupr_blocked_ro_json", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "blocked", "--json"])
case("setupr_ready_lock_read", bundle(**{"issues.jsonl": ONE, ".write.lock": "mode:444:"}),
     ["@bundle", "ready", "--json"])
case("setupr_ready_lock_folder", bundle(**{"issues.jsonl": ONE, ".write.lock/": "mode:755"}),
     ["@bundle", "ready", "--json"])
case("setupr_ready_lock_link_text", bundle(**{"issues.jsonl": ONE, "other": "", ".write.lock": "link:other"}),
     ["@bundle", "ready"])
# The same places without `--no-db`: the oracle gives that to `br` only where `ready` or `blocked` is the first word. With an option
# before it `br` goes to make its database, as it does for a person.
case("setupr_made_file_link_dead", bundle(**{"issues.jsonl": "link:none.jsonl"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_lock_link", bundle(**{"issues.jsonl": ONE, "other": "", ".write.lock": "link:other"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_lock_link_text", bundle(**{"issues.jsonl": ONE, "other": "", ".write.lock": "link:other"}),
     ["@bundle", "--no-color", "ready"])
case("setupr_made_lock_read", bundle(**{"issues.jsonl": ONE, ".write.lock": "mode:444:"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_lock_folder", bundle(**{"issues.jsonl": ONE, ".write.lock/": "mode:755"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_ro_one", bundle(**{"issues.jsonl": ONE}, root={".beads/": "mode:555"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_ro_json", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_ro_text", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "--no-color", "ready"])
case("setupr_made_ro_blocked", bundle(**{"issues.jsonl": _S51_TWO_DEP}, root={".beads/": "mode:555"}),
     ["@bundle", "--json", "blocked"])
case("setupr_made_ro_no_file", bundle(root={".beads/": "mode:555"}),
     ["@bundle", "--json", "ready"])
case("setupr_made_ro_no_file_blocked", bundle(root={".beads/": "mode:555"}),
     ["@bundle", "--json", "blocked"])

# ---- S72.3: `gate list` with `.beads/policy.yaml` `workflow.gates`
case("setupr_gate_pol_simple_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_simple_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1"])
case("setupr_gate_pol_simple_toon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("setupr_gate_pol_simple_quiet", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "-q"])
case("setupr_gate_pol_simple_nodb", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--no-db", "--json"])
case("setupr_gate_pol_multi_json", bundle(**{"issues.jsonl": _S51_AUTH_P1, "policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_multi_text", bundle(**{"issues.jsonl": _S51_AUTH_P1, "policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1"])
case("setupr_gate_pol_nomatch_json", bundle(**{"issues.jsonl": _S51_CLOSED_ONE, "policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_empty_rule", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_EMPTY_RULE}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_null_rule", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_NULL_RULE}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_bad_spec", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_BAD_SPEC}),
     ["@bundle", "gate", "list", "a-1", "--json"])

# Satisfied / failed / superseded / min_reviewers / stale status_revision / legacy audit
_S51_SQL_SAT = [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'ok', 'bot', '2026-09-21T14:00:00Z')",
]
case("setupr_gate_pol_sat_json", _s51_with_sql("clean", _S51_SQL_SAT, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_sat_text", _s51_with_sql("clean", _S51_SQL_SAT, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1"])

_S51_SQL_SUPERSEDED = [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'first', 'bot', '2026-09-21T14:00:00Z'),"
    "(2, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 0, 'reverted', 'bot', '2026-09-21T14:05:00Z')",
]
case("setupr_gate_pol_superseded_fail", _s51_with_sql("clean", _S51_SQL_SUPERSEDED, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--json"])

_S51_SQL_REV_STALE = [
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
    "(5, 'a-1', 'status_changed', 'alice', 'in_progress', 'open', null, '2026-09-21T14:02:00Z')",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'old rev', 'bot', '2026-09-21T14:00:00Z')",
]
case("setupr_gate_pol_stale_rev", _s51_with_sql("clean", _S51_SQL_REV_STALE, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--json"])

_S51_SQL_REV_CURRENT = [
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
    "(5, 'a-1', 'status_changed', 'alice', 'in_progress', 'open', null, '2026-09-21T14:02:00Z')",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 5, 'ci_green', 'ci', 1, 'cur rev', 'bot', '2026-09-21T14:03:00Z')",
]
case("setupr_gate_pol_cur_rev", _s51_with_sql("clean", _S51_SQL_REV_CURRENT, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1", "--json"])

_S51_SQL_MIN_REV_ONE = [
    "update issues set title = 'Auth fix', priority = 1, updated_at = '2026-01-02T00:00:00+00:00' where id = 'a-1'",
    "insert into labels (issue_id, label) values ('a-1', 'Auth')",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, null, 'bot', '2026-09-21T14:00:00Z'),"
    "(2, 'a-1', 'open', 'closed', 0, 'security_sign_off', 'sec', 1, null, 'sec', '2026-09-21T14:00:00Z'),"
    "(3, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:alice', 1, null, 'alice', '2026-09-21T14:00:00Z'),"
    "(4, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'Reviewer:Alice', 1, null, 'alice', '2026-09-21T14:01:00Z')",
]
case("setupr_gate_pol_minrev_short", _s51_with_sql("clean", _S51_SQL_MIN_REV_ONE, _S51_AUTH_P1, **{"policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1", "--json"])

_S51_SQL_MIN_REV_TWO = _S51_SQL_MIN_REV_ONE + [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(5, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer-bob', 1, null, 'bob', '2026-09-21T14:02:00Z')",
]
case("setupr_gate_pol_minrev_ok_json", _s51_with_sql("clean", _S51_SQL_MIN_REV_TWO, _S51_AUTH_P1, **{"policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_gate_pol_minrev_ok_text", _s51_with_sql("clean", _S51_SQL_MIN_REV_TWO, _S51_AUTH_P1, **{"policy.yaml": _S51_POL_MULTI}),
     ["@bundle", "gate", "list", "a-1"])

_S51_SQL_MIN_REV_THREE = [
    "update issues set title = 'Sec fix', priority = 2, updated_at = '2026-01-02T00:00:00+00:00' where id = 'a-1'",
    "insert into labels (issue_id, label) values ('a-1', 'auth'), ('a-1', 'security')",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer', 1, null, 'a', '2026-09-21T14:00:00Z'),"
    "(2, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:bob', 1, null, 'b', '2026-09-21T14:01:00Z')",
]
case("setupr_gate_pol_minrev_max_short", _s51_with_sql("clean", _S51_SQL_MIN_REV_THREE, _S51_AUTH_SEC, **{"policy.yaml": _S51_POL_MIN_REV_STRENGTH}),
     ["@bundle", "gate", "list", "a-1", "--json"])

_S51_SQL_LEGACY_ONLY = [
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'ci_green', 'ci', 1, 'old', 'bot', '2026-09-21T14:00:00Z')",
]
case("setupr_gate_pol_legacy_unsat_text", _s51_with_sql("clean", _S51_SQL_LEGACY_ONLY, ONE, **{"policy.yaml": _S51_POL_SIMPLE}),
     ["@bundle", "gate", "list", "a-1"])

# ---- S72.5: policy.yaml as one flow collection over several lines (JSON with indentation, by blanks or tabs, with comments).
# 12-25: a real tracker's policy.yaml of JSON, which the port refused whole while br followed it.
_S51_POL_FLOW_JSON = (
    "{\n"
    "  \"allow_bypass\": true,\n"
    "  \"workflow\": {\n"
    "    \"strict\": false,\n"
    "    \"statuses\": [],\n"
    "    \"gates\": {}\n"
    "  }\n"
    "}\n"
)
_S51_POL_FLOW_TABS = "{\n\t\"workflow\": {\n\t\t\"statuses\": [\n\t\t\t\"review\"\n\t\t]\n\t}\n}\n"
_S51_POL_FLOW_COMMENTS = (
    "# the team's policy\n"
    "{ workflow: {   # custom statuses\n"
    "    statuses: [review, 'qa'],\n"
    "    # none of them blocks\n"
    "    status_groups: { ready: [open, review] }\n"
    "  }\n"
    "}  # end\n"
)
_S51_POL_FLOW_GATES = (
    "{\"workflow\": {\n"
    "  \"strict\": true,\n"
    "  \"gates\": {\n"
    "    \"open -> closed\": {\n"
    "      \"require_all\": [\"ci_green\", {\"min_reviewers\": 1}],\n"
    "      \"require_if\": [{\"label\": \"auth\", \"gate\": \"security_sign_off\"}]\n"
    "    }\n"
    "  }\n"
    "}}\n"
)
case("setupr_policy_flow_json_list", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_JSON}), ["@bundle", "list", "--json"])
case("setupr_policy_flow_json_show", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_JSON}), ["@bundle", "show", "a-1", "--json"])
case("setupr_policy_flow_json_update", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_JSON}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("setupr_policy_flow_tabs_update", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_TABS}),
     ["@bundle", "update", "a-1", "--status", "review", "--json"])
case("setupr_policy_flow_tabs_bad_status", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_TABS}),
     ["@bundle", "update", "a-1", "--status", "nowhere", "--json"])
case("setupr_policy_flow_comments_ready", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_COMMENTS}), ["@bundle", "ready", "--json"])
case("setupr_policy_flow_comments_update", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_COMMENTS}),
     ["@bundle", "update", "a-1", "--status", "qa", "--json"])
case("setupr_policy_flow_gates_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_GATES}),
     ["@bundle", "gate", "list", "a-1", "--json"])
case("setupr_policy_flow_gates_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S51_POL_FLOW_GATES}),
     ["@bundle", "gate", "list", "a-1"])
case("setupr_policy_flow_one_line_update", bundle(**{"issues.jsonl": ONE, "policy.yaml": "{\"workflow\": {\"statuses\": [\"review\"]}}\n"}),
     ["@bundle", "update", "a-1", "--status", "review", "--json"])

# ---- S72.4: `--db` targeting `_beads` or symlinked `.beads` / `_beads`
case("setupr_db_underscore_list", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _S51_ALT_ISSUES, "alt/_beads/config.yaml": _S51_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/beads.db", "list", "--json"])
case("setupr_db_underscore_show", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _S51_ALT_ISSUES, "alt/_beads/config.yaml": _S51_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/beads.db", "show", "b-1", "--json"])
case("setupr_db_underscore_named", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _S51_ALT_ISSUES, "alt/_beads/config.yaml": _S51_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/custom.db", "list", "--json"])
case("setupr_db_underscore_ready", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _S51_ALT_ISSUES, "alt/_beads/config.yaml": _S51_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/beads.db", "ready", "--json"])
case("setupr_db_underscore_doctor", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _S51_ALT_ISSUES, "alt/_beads/config.yaml": _S51_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/beads.db", "--no-db", "doctor", "--json"])
case("setupr_db_symlink_list", json.dumps({".beads": "x", "real/.beads/issues.jsonl": _S51_ALT_ISSUES, "real/.beads/config.yaml": _S51_ALT_CFG, "alt/.beads": "link:../real/.beads"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("setupr_db_symlink_to_underscore", json.dumps({".beads": "x", "real/_beads/issues.jsonl": _S51_ALT_ISSUES, "real/_beads/config.yaml": _S51_ALT_CFG, "alt/.beads": "link:../real/_beads"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("setupr_db_symlink_bad_target", json.dumps({".beads": "x", "real/store/issues.jsonl": _S51_ALT_ISSUES, "real/store/config.yaml": _S51_ALT_CFG, "alt/.beads": "link:../real/store"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("setupr_db_symlink_write", json.dumps({".beads": "x", "real/.beads/issues.jsonl": _S51_ALT_ISSUES, "real/.beads/config.yaml": _S51_ALT_CFG, "alt/.beads": "link:../real/.beads"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "comments", "add", "b-1", "hi", "--json"])
case("setupr_db_symlink_doctor", json.dumps({".beads": "x", "real/.beads/issues.jsonl": _S51_ALT_ISSUES, "real/.beads/config.yaml": _S51_ALT_CFG, "alt/.beads": "link:../real/.beads"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "--no-db", "doctor", "--json"])

# ---- S72.6: writes in a `.beads` that takes no new file, whose own files can be written: as `br` left it, beside a changed file, without the log
_S51_LEFT = {path: "" for path in (".write.lock", ".br-db-write-<path-hash>.lock", ".br-jsonl-write-<path-hash>.lock", ".sync.lock",
                                   ".br-db-openers-<path-hash>.lock", ".br-db-openers-<path-hash>.transition.lock")}
_S51_CLOSED_FOLDER = {
    "used": stored("clean", ONE, root={".beads/": "mode:555"}, **_S51_LEFT),
    "newer": stored("clean", _S51_NEWER_ONE, root={".beads/": "mode:555"}, **_S51_LEFT),
    "unlogged": bundle(root={".beads/": "mode:555"}, **{"issues.jsonl": ONE}, **_S51_LEFT,
                       **{path: data for path, data in DATABASES["clean"].items() if path not in ("beads.db-wal", "beads.db-shm")}),
}
for _state, _text in _S51_CLOSED_FOLDER.items():
    for _name, _words in {
            "update": ["update", "a-1", "--title", "Updated"], "update_json": ["update", "a-1", "--title", "Updated", "--json"], "close": ["close", "a-1", "--json"],
            "create": ["create", "New one", "--json"], "comment": ["comments", "add", "a-1", "hi"], "label": ["label", "add", "a-1", "urgent"],
            "delete": ["delete", "a-1", "--force", "--json"], "nodb": ["update", "a-1", "--title", "Updated", "--no-db"],
            "nodb_json": ["create", "New one", "--no-db", "--json"], "noflush": ["update", "a-1", "--title", "Updated", "--no-auto-flush"],
            "flush": ["sync", "--flush-only"], "flush_force": ["sync", "--flush-only", "--force"], "flush_force_json": ["sync", "--flush-only", "--force", "--json"],
            "import": ["sync", "--import-only"], "audit": ["audit", "log", "a-1"], "config": ["config", "set", "issue_prefix=q"],
            "config_json": ["config", "set", "issue_prefix=q", "--json"], "list": ["list", "--json"]}.items():
        case(f"setupr_closed_{_state}_{_name}", _text, ["@bundle", *_words])
