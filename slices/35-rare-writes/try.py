# Round 2 probes for slice 35-rare-writes against br 0.7.6
import sqlite3 as _s35_sqlite3
import tempfile as _s35_tempfile


def _s35_with_sql(base_kind, orders, text=None, **more):
    files = {}
    with _s35_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s35_sqlite3.connect(str(p / "beads.db"))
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


P_CAP_POLICY = (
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
P_CAP_UPPER_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      In_Progress:\n"
    "        hard: 1\n"
    "    groups:\n"
    "      WIP:\n"
    "        statuses: [in_progress, blocked]\n"
    "        hard: 2\n"
    "    exemptions:\n"
    "      providers: [Lead]\n"
    "      require_expiry: false\n"
)
P_ACTIVE_STATUS = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": P_CAP_POLICY})
P_ACTIVE_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": P_CAP_POLICY})
P_ENDED_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
], text=ONE, **{"policy.yaml": P_CAP_POLICY})
P_EXPIRED_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
], text=ONE, **{"policy.yaml": P_CAP_POLICY})
P_STATUS_NAMED_WIP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at) "
    "values ('a-1', 'status', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00')",
], text=ONE, **{"policy.yaml": P_CAP_POLICY})
P_NO_TRACKER = bundle(root={"x": "1"})
P_STDIN_MIN = '{"id":"int-fixed1","kind":"llm_call"}'

# ---- A. @tty + TERM=xterm-256color checks
case("p2_cex_tty_xterm", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=xterm-256color", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("p2_cex_tty_xterm_nocolor", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=xterm-256color", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent", "--no-color"])
case("p2_cex_tty_xterm_env_nocolor", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=xterm-256color", "@NO_COLOR=1", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("p2_cex_tty_dumb", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=dumb", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("p2_cex_tty_xterm_robot", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=xterm-256color", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent", "--robot"])
case("p2_cex_tty_xterm_toon", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "@tty", "@TERM=xterm-256color", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("p2_cren_tty_xterm", P_ACTIVE_STATUS,
     ["@bundle", "@tty", "@TERM=xterm-256color", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h"])
case("p2_crev_tty_xterm", P_ACTIVE_GROUP,
     ["@bundle", "@tty", "@TERM=xterm-256color", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops"])
case("p2_arec_tty_xterm", ONE,
     ["@tty", "@TERM=xterm-256color", f"@stdin={P_STDIN_MIN}", "audit", "record", "--stdin", "--issue-id", "a-1", "--model", "m"])
case("p2_acoord_tty_xterm", ONE,
     ["@tty", "@TERM=xterm-256color", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "mycmd"])

# ---- B. Lock behavior on pre-mutation failures
case("p2_cex_no_cap_flag", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--provider", "lead", "--reason", "r", "--robot"])
case("p2_cren_no_cap_flag", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--provider", "lead", "--reason", "r", "--robot"])
case("p2_crev_no_cap_flag", P_ACTIVE_GROUP,
     ["@bundle", "capacity", "revoke", "a-1", "--provider", "ops", "--reason", "r", "--robot"])
case("p2_cren_bad_exp_locks", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "bogus", "--reason", "r", "--robot"])
case("p2_cex_no_tracker", P_NO_TRACKER,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("p2_cren_no_tracker", P_NO_TRACKER,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("p2_crev_no_tracker", P_NO_TRACKER,
     ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"])

# ---- C. Re-granting over active/expired/ended + --no-db + expires variants
case("p2_cex_regrant_expired", P_EXPIRED_GROUP,
     ["@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "fresh", "--robot"])
case("p2_cex_regrant_ended", P_ENDED_GROUP,
     ["@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "fresh", "--robot"])
case("p2_cex_regrant_active", P_ACTIVE_GROUP,
     ["@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "lead", "--reason", "override", "--robot"])
case("p2_cex_nodb_robot", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--no-db", "--robot"])
case("p2_cex_exp_60s", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "+60s", "--robot"])
case("p2_cex_exp_nextweek", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_UPPER_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "Lead", "--reason", "r", "--expires", "next-week", "--robot"])
case("p2_cex_upper_ws_status", bundle(**{"issues.jsonl": ONE, "policy.yaml": P_CAP_UPPER_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "  In_Progress  ", "--provider", "  Lead  ", "--reason", "  ok  ", "--robot"])

# ---- D. capacity renew edge cases
case("p2_cren_clear_exp", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "permanent now", "--robot"])
case("p2_cren_exact_ttl", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T14:13:20Z", "--reason", "max", "--robot"])
case("p2_cren_over_ttl", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T14:13:21Z", "--reason", "over", "--robot"])
case("p2_cren_ws_upper", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "A-1", "--status", "  IN_PROGRESS  ", "--provider", "  LEAD  ", "--expires", "+1h", "--reason=-dash", "--actor", "carol", "--robot"])
case("p2_cren_nodb", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "--no-db", "--robot"])
case("p2_cren_expired", P_EXPIRED_GROUP,
     ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot"])
case("p2_cren_ended", P_ENDED_GROUP,
     ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot"])
case("p2_cren_quiet_no_robot", P_ACTIVE_STATUS,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "-q"])

# ---- E. capacity revoke --group --reason --robot edge cases
case("p2_crev_ws_upper_actor", P_ACTIVE_GROUP,
     ["@bundle", "capacity", "revoke", "A-1", "--group", "  WIP  ", "--provider", "  OPS  ", "--reason=-dash", "--actor", "carol", "--robot"])
case("p2_crev_wrong_kind", P_STATUS_NAMED_WIP,
     ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "wrong", "--robot"])
case("p2_crev_ws_prov", P_ACTIVE_GROUP,
     ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "   ", "--reason", "   ", "--robot"])
case("p2_crev_quiet_no_robot", P_ACTIVE_GROUP,
     ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done", "-q"])
case("p2_crev_default_toon", P_ACTIVE_GROUP,
     ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done"])
case("p2_crev_default_toon_robot", P_ACTIVE_GROUP,
     ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done", "--robot"])

# ---- F. audit missing .beads/ checks
case("p2_arec_no_tracker", P_NO_TRACKER, ["@bundle", "audit", "record", "--kind", "llm_call", "--model", "m", "--json"])
case("p2_acoord_no_tracker", P_NO_TRACKER, ["@bundle", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "cmd", "--json"])
case("p2_alabel_no_tracker", P_NO_TRACKER, ["@bundle", "audit", "label", "int-1", "--label", "good", "--reason", "r", "--json"])
