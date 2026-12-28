# S42: Database writes, flush, gate report, query save/delete, capacity exemptions,
# deterministic delete --hard, sync modes, and doctor repairs (slice 23-db-write, round 2).
import sqlite3 as _s23_sqlite3
import tempfile as _s23_tempfile
import zlib as _s23_zlib


def _s23_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle starting from stored database `base_kind`, running SQL `orders` on beads.db."""
    files = {}
    with _s23_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s23_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s23_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


_S23_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_S23_GATE_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_S23_GATE_AMBIG_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "    \"open -> in_progress\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_S23_GATE_COND_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_if:\n"
    "        - label: prod\n"
    "          priority: [0, 1]\n"
    "          gate: ci_green\n"
)
_S23_CAP_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    groups:\n"
    "      wip:\n"
    "        statuses: [in_progress, blocked]\n"
    "        hard: 2\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)
_S23_CAP_REQ_EXP_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
    "      require_expiry: true\n"
    "      max_ttl_seconds: 86400\n"
)
_S23_GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

# ---- S42.1: `--no-auto-flush` deferred database mutations (DISC-019)
_S23_EPIC_ONE = jsonl(
    issue("a-1", issue_type="epic"),
    issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "a-1", "parent-child")]),
)
_S23_EPIC_NONE = jsonl(
    issue("a-1", issue_type="epic"),
    issue("a-2", status="open", dependencies=[dep("a-2", "a-1", "parent-child")]),
)
_S23_TWO_OPEN = jsonl(issue("a-1", labels=["alpha"]), issue("a-2", dependencies=[dep("a-2", "a-1")]))
_S23_CLOSED = jsonl(issue("a-1", status="closed", closed_at=T))
_S23_DEFERRED = jsonl(issue("a-1", status="deferred", defer_until="2026-10-01T00:00:00Z"))
_S23_DOTTED = jsonl(issue("a-1.1", title='Quote "hi" \u00e9'))

case("dbwrite_noflush_add_json", stored("clean", ONE), ["@bundle", "comments", "add", "a-1", "hello", "--no-auto-flush", "--json"])
case("dbwrite_noflush_add_text", ONE, ["comments", "add", "a-1", "hello", "--no-auto-flush"])
case("dbwrite_noflush_update_json", stored("clean", ONE), ["@bundle", "update", "a-1", "--title", "Changed", "--no-auto-flush", "--json"])
case("dbwrite_noflush_close_json", stored("clean", ONE), ["@bundle", "close", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_create_json", stored("clean", ONE), ["@bundle", "@clock=1790000000.123456789", "create", "Deferred", "--no-auto-flush", "--json"])
case("dbwrite_noflush_reopen_json", _S23_CLOSED, ["reopen", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_dep_add_json", jsonl(issue("a-1"), issue("a-2")), ["dep", "add", "a-1", "a-2", "--no-auto-flush", "--json"])
case("dbwrite_noflush_dep_rm_json", _S23_TWO_OPEN, ["dep", "remove", "a-2", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_label_add_json", _S23_TWO_OPEN, ["label", "add", "a-1", "beta", "--no-auto-flush", "--json"])
case("dbwrite_noflush_label_ren_json", _S23_TWO_OPEN, ["label", "rename", "alpha", "gamma", "--no-auto-flush", "--json"])
case("dbwrite_noflush_q_text", ONE, ["q", "Quick deferred", "--no-auto-flush"])
case("dbwrite_noflush_defer_json", ONE, ["defer", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_undefer_json", _S23_DEFERRED, ["undefer", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_delete_json", ONE, ["delete", "a-1", "--no-auto-flush", "--json"])
case("dbwrite_noflush_epic_close_one_json", _S23_EPIC_ONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("dbwrite_noflush_epic_close_none_json", _S23_EPIC_NONE, ["epic", "close-eligible", "--no-auto-flush", "--json"])
case("dbwrite_noflush_nodb_create_json", ONE, ["create", "Still flushed", "--no-auto-flush", "--no-db", "--json"])
case("dbwrite_noflush_unicode_title_json", _S23_DOTTED, ["update", "a-1.1", "--title", 'Updated "ok" \u00fc', "--no-auto-flush", "--json"])

# ---- S42.2: `sync --flush-only` DB writes & `sync --status` lenient/aged/dead-link (DISC-027, DISC-059)
case("dbwrite_flush_dirty_text", stored("dirty", ONE), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_dirty_json", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "--json"])
case("dbwrite_flush_dirty_quiet", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "-q"])
case("dbwrite_flush_needs_text", stored("flush_needed", None), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_needs_json", stored("flush_needed", None), ["@bundle", "sync", "--flush-only", "--json"])
case("dbwrite_flush_force_dirty_text", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "--force"])
case("dbwrite_flush_force_dirty_json", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "--force", "--json"])
case("dbwrite_flush_force_mark_text", stored("clean", ONE + "=======\n"), ["@bundle", "sync", "--flush-only", "--force"])
case("dbwrite_flush_force_policy_json", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "--force", "--error-policy", "best-effort", "--json"])
case("dbwrite_flush_force_policy_bad", stored("dirty", ONE), ["@bundle", "sync", "--flush-only", "--force", "--error-policy", "bogus", "--json"])
case("dbwrite_flush_missing_file_text", bundle(**_S23_CLEAN_NO_FILE), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_missing_file_json", bundle(**_S23_CLEAN_NO_FILE), ["@bundle", "sync", "--flush-only", "--json"])
case("dbwrite_flush_alone_missing_text", bundle(), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_retention_rich_text", stored("rich", None, **{"metadata.json": '{"deletions_retention_days":30}'}), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_retention_tomb_text", stored("tomb", None, **{"metadata.json": '{"deletions_retention_days":30}'}), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_aged_12_text", stored("version_12", None), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_aged_0_text", stored("version_0", None), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_bypassed_odd_text", stored("bypassed_odd", None), ["@bundle", "sync", "--flush-only"])
case("dbwrite_flush_extended_nodb_text", stored("extended", None), ["@bundle", "sync", "--flush-only", "--no-db"])
case("dbwrite_status_lenient_mark_space_json", stored("clean", ONE + " =======\n"), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_lenient_bad_json", stored("clean", ONE + "{\n"), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_lenient_dup_json", stored("clean", ONE + ONE), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_aged_12_json", stored("version_12", None), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_dead_link_json", bundle(**{"issues.jsonl": "link:missing"}), ["@bundle", "sync", "--status", "--json"])

# ---- S42.3: `gate report` (DISC-043)
_S23_PROD_P1 = jsonl(issue("a-1", labels=["prod"], priority=1))
_S23_PROD_P3 = jsonl(issue("a-1", labels=["prod"], priority=3))
_S23_NOPROD_P1 = jsonl(issue("a-1", priority=1))

case("dbwrite_gate_pass_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "build #42", "--json"])
case("dbwrite_gate_pass_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed"])
case("dbwrite_gate_pass_robot", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--robot"])
case("dbwrite_gate_pass_quiet", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "-q"])
case("dbwrite_gate_fail_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed", "--json"])
case("dbwrite_gate_note_unicode_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "@clock=1790000000.5", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", 'ok "quoted" \u00e9', "--json"])
case("dbwrite_gate_no_to_unique_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("dbwrite_gate_no_to_ambig_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_AMBIG_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("dbwrite_gate_cond_ok_json", bundle(**{"issues.jsonl": _S23_PROD_P1, "policy.yaml": _S23_GATE_COND_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_cond_label_miss_json", bundle(**{"issues.jsonl": _S23_NOPROD_P1, "policy.yaml": _S23_GATE_COND_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_cond_prio_miss_json", bundle(**{"issues.jsonl": _S23_PROD_P3, "policy.yaml": _S23_GATE_COND_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_nodb_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--no-db", "--json"])
case("dbwrite_gate_upper_id_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "A-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_dotted_id_json", bundle(**{"issues.jsonl": _S23_DOTTED, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1.1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_missing_id_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-9", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_blank_gate_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_GATE_POLICY}),
     ["@bundle", "gate", "report", "a-1", "--gate", "   ", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("dbwrite_gate_no_policy_json", ONE,
     ["gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])

# ---- S42.4: `query save` and `query delete` (DISC-064)
_S23_SAVED_QUERY_DB = _s23_with_sql("clean", [
    "insert into config (key, value) values ('saved_query:mine', '{\"name\":\"mine\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{}}')",
], text=ONE)

case("dbwrite_query_save_json", stored("clean", ONE), ["@bundle", "query", "save", "open-bugs", "--status", "open", "--type", "bug", "--json"])
case("dbwrite_query_save_text", stored("clean", ONE), ["@bundle", "query", "save", "open-bugs", "--status", "open"])
case("dbwrite_query_save_quiet", stored("clean", ONE), ["@bundle", "query", "save", "open-bugs", "-q"])
case("dbwrite_query_save_filters_json", stored("clean", ONE), [
    "@bundle", "query", "save", "rich-q", "--description", 'High "prio" \u00e9', "--status", "open", "--priority-min", "0",
    "--priority-max", "2", "--label", "urgent", "--sort", "priority", "--reverse", "--limit", "10", "--json",
])
case("dbwrite_query_save_dup_json", _S23_SAVED_QUERY_DB, ["@bundle", "query", "save", "mine", "--json"])
case("dbwrite_query_save_bad_colon_json", stored("clean", ONE), ["@bundle", "query", "save", "bad:name", "--json"])
case("dbwrite_query_save_bad_slash_json", stored("clean", ONE), ["@bundle", "query", "save", "bad/name", "--json"])
case("dbwrite_query_save_bad_sort_json", stored("clean", ONE), ["@bundle", "query", "save", "q1", "--sort", "bogus", "--json"])
case("dbwrite_query_save_unassigned_assignee_json", stored("clean", ONE), ["@bundle", "query", "save", "q2", "--unassigned", "--assignee", "bob", "--json"])
case("dbwrite_query_save_nodb_json", ONE, ["query", "save", "q3", "--no-db", "--json"])
case("dbwrite_query_del_json", _S23_SAVED_QUERY_DB, ["@bundle", "query", "delete", "mine", "--json"])
case("dbwrite_query_del_text", _S23_SAVED_QUERY_DB, ["@bundle", "query", "delete", "mine"])
case("dbwrite_query_del_quiet", _S23_SAVED_QUERY_DB, ["@bundle", "query", "delete", "mine", "-q"])
case("dbwrite_query_del_missing_json", stored("clean", ONE), ["@bundle", "query", "delete", "nope", "--json"])
case("dbwrite_query_del_nodb_json", ONE, ["query", "delete", "mine", "--no-db", "--json"])

# ---- S42.5: `capacity exempt`, `capacity renew`, `capacity revoke` (DISC-055)
_S23_CAP_ACTIVE_DB = _s23_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": _S23_CAP_POLICY})
_S23_CAP_ENDED_DB = _s23_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
], text=ONE, **{"policy.yaml": _S23_CAP_POLICY})

case("dbwrite_cap_exempt_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent hotfix", "--json"])
case("dbwrite_cap_exempt_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent hotfix"])
case("dbwrite_cap_exempt_quiet", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent hotfix", "-q"])
case("dbwrite_cap_exempt_group_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "OPS", "--reason", "batch", "--expires", "2026-09-21T18:00:00Z", "--json"])
case("dbwrite_cap_exempt_ttl_exceeded_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "long", "--expires", "2026-09-25T00:00:00Z", "--json"])
case("dbwrite_cap_exempt_past_expiry_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "past", "--expires", "2026-09-20T00:00:00Z", "--json"])
case("dbwrite_cap_exempt_req_expiry_miss_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_REQ_EXP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "missing exp", "--json"])
case("dbwrite_cap_exempt_bad_prov_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "unknown", "--reason", "nope", "--json"])
case("dbwrite_cap_exempt_bad_status_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "closed", "--provider", "lead", "--reason", "nope", "--json"])
case("dbwrite_cap_exempt_nodb_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "mem", "--no-db", "--json"])
case("dbwrite_cap_renew_json", _S23_CAP_ACTIVE_DB,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T00:00:00Z", "--json"])
case("dbwrite_cap_renew_text", _S23_CAP_ACTIVE_DB,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T00:00:00Z"])
case("dbwrite_cap_renew_missing_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S23_CAP_POLICY}),
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--json"])
case("dbwrite_cap_revoke_json", _S23_CAP_ACTIVE_DB,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "done", "--json"])
case("dbwrite_cap_revoke_text", _S23_CAP_ACTIVE_DB,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead"])
case("dbwrite_cap_revoke_already_ended_json", _S23_CAP_ENDED_DB,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--json"])

# ---- S42.6: `delete --hard --json` with isolated 2-node pairs and DB `events` (DISC-052)
_S23_PAIR = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2"))
_S23_CHAIN3 = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", dependencies=[dep("a-2", "a-3")]),
    issue("a-3"),
)
_S23_DEL_EVENTS_DB = _s23_with_sql("clean", [
    "insert into events (issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
    "('a-1', 'status_changed', 'alice', 'open', 'in_progress', 'go', '2026-09-21 14:13:20'),"
    "('a-1', 'commented', 'bob', NULL, NULL, 'ok', '2026-09-21 14:13:20')",
], text=ONE)

case("dbwrite_del_hard_pair_json", _S23_PAIR, ["delete", "a-1", "a-2", "--hard", "--json"])
case("dbwrite_del_hard_pair_force_json", _S23_PAIR, ["delete", "a-1", "a-2", "--hard", "--force", "--json"])
case("dbwrite_del_hard_db_events_json", _S23_DEL_EVENTS_DB, ["@bundle", "delete", "a-1", "--hard", "--json"])
# Note: 3-node `delete a-1 a-2 a-3 --hard --json` is non-deterministic in `br` 0.7.6 (`events_removed` varies 1 vs 2 across runs,
# DISC-052), so golden-capture rejects it as unstable; plain text is deterministic and tested below.
case("dbwrite_del_hard_chain3_text", _S23_CHAIN3, ["delete", "a-1", "a-2", "a-3", "--hard"])

# ---- S42.7: `sync --import-only` DB writes / rename-prefix, `--reconcile` apply, `--merge`, `--witness -q`, `--migrate-source-repo-path -q` (DISC-059, DISC-060)
case("dbwrite_imp_alone_text", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only"])
case("dbwrite_imp_alone_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only", "--json"])
case("dbwrite_imp_alone_quiet", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only", "-q"])
case("dbwrite_imp_changed_text", stored("clean", ONE + jsonl(issue("b-9"))), ["@bundle", "sync", "--import-only"])
case("dbwrite_imp_changed_json", stored("clean", ONE + jsonl(issue("b-9"))), ["@bundle", "sync", "--import-only", "--json"])
case("dbwrite_imp_force_text", stored("clean", ONE), ["@bundle", "sync", "--import-only", "--force"])
case("dbwrite_imp_rebuild_text", stored("clean", ONE), ["@bundle", "sync", "--import-only", "--rebuild"])
case("dbwrite_imp_passing_text", stored("passing", None), ["@bundle", "sync", "--import-only"])
case("dbwrite_imp_unchecked_text", stored("unchecked", None), ["@bundle", "sync", "--import-only"])
case("dbwrite_imp_v12_text", stored("version_12", None), ["@bundle", "sync", "--import-only"])
case("dbwrite_imp_nodb_rename_text", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix"])
case("dbwrite_imp_nodb_rename_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix", "--json"])
case("dbwrite_imp_nodb_rename_quiet", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix", "-q"])
case("dbwrite_rec_apply_clean_text", stored("clean", ONE), ["@bundle", "sync", "--reconcile"])
case("dbwrite_rec_apply_create_text", stored("clean", ONE + jsonl(issue("b-9"))), ["@bundle", "sync", "--reconcile"])
case("dbwrite_rec_apply_update_text", stored("clean", jsonl(issue("a-1", title="Updated", updated_at="2026-02-02T00:00:00Z"))), ["@bundle", "sync", "--reconcile"])
case("dbwrite_rec_apply_quiet", stored("clean", ONE), ["@bundle", "sync", "--reconcile", "-q"])
case("dbwrite_merge_settled_text", stored("settled", None, **{"beads.base.jsonl": DATABASES["settled"]["issues.jsonl"]}), ["@bundle", "sync", "--merge"])
case("dbwrite_merge_force_db_json", stored("clean", ONE), ["@bundle", "sync", "--merge", "--force-db", "--json"])
case("dbwrite_merge_force_jsonl_json", stored("clean", ONE), ["@bundle", "sync", "--merge", "--force-jsonl", "--json"])
case("dbwrite_merge_force_jsonl_text", stored("clean", ONE), ["@bundle", "sync", "--merge", "--force-jsonl"])
case("dbwrite_witness_quiet", stored("clean", ONE), ["@bundle", "sync", "--witness", "-q"])
case("dbwrite_migrate_quiet", stored("settled", None), ["@bundle", "sync", "--migrate-source-repo-path", "-q"])

# ---- S42.8: `doctor --repair-indexes`, `doctor undo --dry-run`, `doctor migrate-schema heal` (DISC-070)
case("dbwrite_doc_repair_idx_dry", stored("clean", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run"])
case("dbwrite_doc_repair_idx_live", stored("clean", ONE), ["@bundle", "doctor", "--repair-indexes"])
case("dbwrite_doc_undo_dry", bundle(root={".doctor/runs/20260921T141320Z__r1/actions.jsonl": ""}, **{"issues.jsonl": ONE, ".gitignore": _S23_GOOD_INNER}),
     ["@bundle", "doctor", "undo", "latest", "--dry-run"])
case("dbwrite_doc_heal_clean_text", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal"])
case("dbwrite_doc_heal_clean_json", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("dbwrite_doc_heal_v12_dry", stored("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("dbwrite_doc_heal_v12_live", stored("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal"])

# 12-27 (S42.2): beside a database on schema 0, in its header and as read, `sync --status` and `--reconcile --dry-run` warn and read
# issues.jsonl as with --no-db, so the database's rows count for nothing: a file whose a-1 has another creation date, which an
# import into the database would refuse as an ID collision, is healthy (store_check on a real tracker)
_S23_AGED_OTHER = jsonl(issue("a-1", created_at="2026-01-02T03:04:05.123456Z"))
case("dbwrite_status_aged_0_json", stored("version_0", None), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_aged_0_text", stored("version_0", None), ["@bundle", "sync", "--status"])
case("dbwrite_status_aged_0_dirty_json", stored("version_0_dirty", None), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_aged_0_other_json", stored("version_0", _S23_AGED_OTHER), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_aged_0_other_text", stored("version_0", _S23_AGED_OTHER), ["@bundle", "sync", "--status"])
case("dbwrite_status_aged_12_other_json", stored("version_12", _S23_AGED_OTHER), ["@bundle", "sync", "--status", "--json"])
# (`sync --reconcile --dry-run --json` there prints the file's path in the oracle's folder, which changes from run to run: no case)
# and beside each other database on schema 0 that DISC-022's cases made, also those whose schema or indexes the port's reader
# refuses: with --no-db nothing of it is read (the real tracker's database was one of these)
for _s23_kind in sorted(k for k in DATABASES if k.startswith(("version_0_index_", "version_0_schema_")) or k in ("version_0_viewed", "version_0_indexed")):
    case(f"dbwrite_status_aged_{_s23_kind[len('version_'):]}_other_json", stored(_s23_kind, _S23_AGED_OTHER), ["@bundle", "sync", "--status", "--json"])
# and on schema 18, which br also never upgrades from a read: the port read the database's dirty rows there
for _s23_kind in ("version_12_dirty", "version_12_in_wal", "version_18", "version_18_dirty", "version_18_in_wal", "version_20", "version_20_dirty"):
    case(f"dbwrite_status_aged_{_s23_kind[len('version_'):]}_json", stored(_s23_kind, None), ["@bundle", "sync", "--status", "--json"])
    case(f"dbwrite_status_aged_{_s23_kind[len('version_'):]}_other_json", stored(_s23_kind, _S23_AGED_OTHER), ["@bundle", "sync", "--status", "--json"])
case("dbwrite_status_aged_18_dirty_text", stored("version_18_dirty", None), ["@bundle", "sync", "--status"])
# and beside each database on schema 12 of DISC-022's cases with rows that the port's reader refuses, where it read the rows
# after the warning and compared them with the file, as on the real tracker
for _s23_kind in sorted(k for k in DATABASES if k.startswith("old_")):
    case(f"dbwrite_status_aged_{_s23_kind}_other_json", stored(_s23_kind, _S23_AGED_OTHER), ["@bundle", "sync", "--status", "--json"])
    case(f"dbwrite_status_aged_{_s23_kind}_json", stored(_s23_kind, None), ["@bundle", "sync", "--status", "--json"])
# and beside a database on schema 0 with a table that no br made: br's engine reads its schema, and br warns and reads the
# file; the port's reader of older schemas doesn't know the table, and read the rows another way after the warning
for _s23_name, _s23_text in (("", None), ("_other", _S23_AGED_OTHER)):
    case(f"dbwrite_status_aged_0_tabled{_s23_name}_json", stored("version_0_tabled", _s23_text), ["@bundle", "sync", "--status", "--json"])
    case(f"dbwrite_status_aged_0_tabled{_s23_name}_text", stored("version_0_tabled", _s23_text), ["@bundle", "sync", "--status"])

# 12-27 (S42.9): each read that br may answer from the file beside a database on an older schema (`supports_read_only_fast_open`),
# beside one with a table that no br made: as it starts, br upgrades the schema where its audit allows, and else warns and reads
# issues.jsonl as with --no-db; with --no-auto-import --no-auto-flush it never upgrades, and warns
_S23_READS = {
    "list": ["list", "--json"], "show": ["show", "a-1", "--json"], "ready": ["ready", "--json"], "blocked": ["blocked", "--json"],
    "count": ["count", "--json"], "stale": ["stale", "--json"], "stats": ["stats", "--json"], "status": ["status", "--json"],
    "lint": ["lint", "--json"], "changelog": ["changelog", "--json"], "graph": ["graph", "a-1", "--json"],
    "orphans": ["orphans", "--json"], "comments": ["comments", "a-1", "--json"], "epic_status": ["epic", "status", "--json"],
    "dep_list": ["dep", "list", "a-1", "--json"], "label_list": ["label", "list", "a-1", "--json"],
    "query_list": ["query", "list", "--json"], "search": ["search", "a", "--json"], "list_text": ["list"],
    "recon_dry": ["sync", "--reconcile", "--dry-run"],
}
for _s23_name, _s23_words in _S23_READS.items():
    case(f"dbwrite_tabled_{_s23_name}", stored("version_0_tabled", None), ["@bundle", *_s23_words])
    case(f"dbwrite_tabled_{_s23_name}_fixed", stored("version_0_tabled", None), ["@bundle", *_s23_words, "--no-auto-import", "--no-auto-flush"])
# 12-27: the oracle runs `br` with --no-db where the first word is `ready` or `blocked` (legacy/oracle.py, WITHOUT_DATABASE), so the
# four of those above compare the port with `br --no-db`, which never reads the database, and the warnings gate fails on them: there
# `br` with its database heals, as the port does. With an option before the command `br` keeps its database, as in db_ready_version_*
for _s23_name in ("ready", "blocked"):
    case(f"dbwrite_tabled_{_s23_name}_db", stored("version_0_tabled", None), ["@bundle", "--json", _s23_name])
    case(f"dbwrite_tabled_{_s23_name}_db_fixed", stored("version_0_tabled", None),
         ["@bundle", "--json", _s23_name, "--no-auto-import", "--no-auto-flush"])
