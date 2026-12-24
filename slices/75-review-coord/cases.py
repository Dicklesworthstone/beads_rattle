# S95: Slice 75-review-coord (round-2 review):
# `agents`, `capacity`, `gate`, `coordination`, `scheduler`, `q`, `query`.
import sqlite3 as _s75_sqlite3
import tempfile as _s75_tempfile


def _s75_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle starting from stored DB `base_kind`, running SQL `orders`."""
    files = {}
    with _s75_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s75_sqlite3.connect(str(p / "beads.db"))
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


# ============================================================================
# 1. `agents` (36 cases)
# ============================================================================

_S75_BR_V1 = (
    "<!-- br-agent-instructions-v1 -->\n"
    "Current instructions.\n"
    "<!-- end-br-agent-instructions -->\n"
)
_S75_BR_V0 = (
    "<!-- br-agent-instructions-v0 -->\n"
    "Old v0 instructions.\n"
    "<!-- end-br-agent-instructions -->\n"
)
_S75_BR_V2 = (
    "<!-- br-agent-instructions-v2 -->\n"
    "Future v2 instructions.\n"
    "<!-- end-br-agent-instructions -->\n"
)
_S75_BV_LEGACY = (
    "<!-- bv-agent-instructions-v1 -->\n"
    "Legacy bv instructions.\n"
    "<!-- end-bv-agent-instructions -->\n"
)

# Check / bare detection variants
case("revcoord_ag_none_text", json.dumps({".beads/.keep": ""}), ["@bundle", "agents"])
case("revcoord_ag_none_json", json.dumps({".beads/.keep": ""}), ["@bundle", "agents", "--json"])
case("revcoord_ag_check_plain_text", json.dumps({"AGENTS.md": "# Project\n"}), ["@bundle", "agents", "--check"])
case("revcoord_ag_check_plain_json", json.dumps({"AGENTS.md": "# Project\n"}), ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_claude_precedence", json.dumps({"CLAUDE.md": "# Claude\n", "agents.md": "# lower\n"}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_lower_claude", json.dumps({"claude.md": "# lower\n"}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_dir_skip", json.dumps({"AGENTS.md/": "mode:755", "CLAUDE.md": "# Fallback\n"}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_v1_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V1}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_v0_text", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V0}),
     ["@bundle", "agents", "--check"])
case("revcoord_ag_check_v0_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V0}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_v2_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V2}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_legacy_text", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BV_LEGACY}),
     ["@bundle", "agents", "--check"])
case("revcoord_ag_check_both_blurbs_json", json.dumps({"AGENTS.md": _S75_BV_LEGACY + "\n" + _S75_BR_V1}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_unclosed_marker", json.dumps({"AGENTS.md": "<!-- br-agent-instructions-v1 -->\nNo end\n"}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_symlink", json.dumps({"real.md": "# Real\n", "AGENTS.md": "link:real.md"}),
     ["@bundle", "agents", "--check", "--json"])
case("revcoord_ag_check_subdir_root", json.dumps({".beads/.keep": "", "AGENTS.md": "# Root\n", "sub/.keep": ""}),
     ["@bundle", "@in=sub", "agents", "--check", "--json"])
case("revcoord_ag_check_subdir_noroot", json.dumps({"AGENTS.md": "# Outside\n", "sub/.keep": ""}),
     ["@bundle", "@in=sub", "agents", "--check", "--json"])
case("revcoord_ag_check_quiet_env_toon", json.dumps({"AGENTS.md": "# Hi\n"}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "agents", "--check", "-q"])

# Dry-run inferred (no action)
case("revcoord_ag_dry_create_text", json.dumps({".beads/.keep": ""}), ["@bundle", "agents", "--dry-run"])
case("revcoord_ag_dry_create_json", json.dumps({".beads/.keep": ""}), ["@bundle", "agents", "--dry-run", "--json"])
case("revcoord_ag_dry_add_json", json.dumps({"AGENTS.md": "# Hi\n"}), ["@bundle", "agents", "--dry-run", "--json"])
case("revcoord_ag_dry_upgrade_text", json.dumps({"AGENTS.md": _S75_BV_LEGACY}), ["@bundle", "agents", "--dry-run"])
case("revcoord_ag_dry_none_text", json.dumps({"AGENTS.md": _S75_BR_V1}), ["@bundle", "agents", "--dry-run"])
case("revcoord_ag_dry_unreadable_text", json.dumps({"real.md": "# R\n", "AGENTS.md": "link:real.md"}),
     ["@bundle", "agents", "--dry-run"])

# --add / --remove / --update mutations & edge cases
case("revcoord_ag_add_new_text", json.dumps({".beads/.keep": ""}), ["@bundle", "agents", "--add", "--force"])
case("revcoord_ag_add_new_json", json.dumps({".beads/.keep": ""}), ["@bundle", "agents", "--add", "--force", "--json"])
case("revcoord_ag_add_append_no_nl_text", json.dumps({"AGENTS.md": "# No trailing newline"}),
     ["@bundle", "agents", "--add", "--force"])
case("revcoord_ag_add_append_bak_dir_json", json.dumps({"AGENTS.md": "# Hi\n", "AGENTS.md.bak/": "mode:755"}),
     ["@bundle", "agents", "--add", "--force", "--json"])
case("revcoord_ag_add_legacy_delegates_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BV_LEGACY}),
     ["@bundle", "agents", "--add", "--force", "--json"])
case("revcoord_ag_add_current_noop_json", json.dumps({"AGENTS.md": _S75_BR_V1}),
     ["@bundle", "agents", "--add", "--force", "--json"])
case("revcoord_ag_add_stdin_abort", json.dumps({"AGENTS.md": "# Hi\n"}),
     ["@bundle", "@stdin=n\n", "agents", "--add"])
case("revcoord_ag_remove_crlf_text", json.dumps({"AGENTS.md": "# Top\r\n\r\n" + _S75_BR_V1.replace("\n", "\r\n") + "\r\n# Bottom\r\n"}),
     ["@bundle", "agents", "--remove", "--force"])
case("revcoord_ag_remove_both_blurbs_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BV_LEGACY + "\n" + _S75_BR_V1 + "\n# End\n"}),
     ["@bundle", "agents", "--remove", "--force", "--json"])
case("revcoord_ag_remove_only_blurb_json", json.dumps({"AGENTS.md": _S75_BR_V1}),
     ["@bundle", "agents", "--remove", "--force", "--json"])
case("revcoord_ag_update_v0_text", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V0}),
     ["@bundle", "agents", "--update", "--force"])
case("revcoord_ag_update_v0_json", json.dumps({"AGENTS.md": "# Top\n\n" + _S75_BR_V0}),
     ["@bundle", "agents", "--update", "--force", "--json"])
case("revcoord_ag_two_actions_err", json.dumps({"AGENTS.md": "# Hi\n"}),
     ["@bundle", "agents", "--add", "--check", "--json"])
case("revcoord_ag_add_remove_err", json.dumps({"AGENTS.md": "# Hi\n"}),
     ["@bundle", "agents", "--add", "--remove", "--force"])


# ============================================================================
# 2. `capacity` (36 cases)
# ============================================================================

_S75_CAP_POL = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, rework, closed]\n"
    "  status_groups:\n"
    "    ready: [open, rework]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        soft: 1\n"
    "        hard: 2\n"
    "      blocked:\n"
    "        hard: 1\n"
    "    groups:\n"
    "      wip:\n"
    "        statuses: [in_progress, blocked]\n"
    "        soft: 2\n"
    "        hard: 3\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)

_S75_CAP_REQ_EXP_POL = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
    "      require_expiry: true\n"
    "      max_ttl_seconds: 3600\n"
)

_S75_CAP_TWO = jsonl(
    issue("a-1", status="in_progress", title="One"),
    issue("a-2", status="open", title="Two"),
)

_S75_CAP_BUNDLE = bundle(**{"issues.jsonl": _S75_CAP_TWO, "policy.yaml": _S75_CAP_POL})
_S75_CAP_REQ_BUNDLE = bundle(**{"issues.jsonl": _S75_CAP_TWO, "policy.yaml": _S75_CAP_REQ_EXP_POL})

# Stale DB (clean has only a-1; issues.jsonl adds a-2)
_S75_CAP_STALE_DB = _s75_with_sql("clean", [], text=_S75_CAP_TWO, **{"policy.yaml": _S75_CAP_POL})

# Pre-seeded exemptions (active status, active group, expired, revoked + history)
_S75_CAP_SEEDED = _s75_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
    "('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00'),"
    "('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T12:00:00+00:00'),"
    "('a-1', 'status', 'blocked', 'lead', 'wait', 'bob', '2026-09-20 10:00:00', NULL)",
    "update capacity_exemptions set ended_at='2026-09-21 11:00:00', ended_action='revoked', ended_by='bob' "
    "where issue_id='a-1' and capacity_kind='status' and capacity_name='blocked'",
    "insert into capacity_exemption_history (id, issue_id, capacity_kind, capacity_name, action, provider, reason, actor, expires_at, recorded_at) values "
    "(1, 'a-1', 'status', 'in_progress', 'grant', 'lead', 'hotfix', 'alice', '2026-09-21T20:00:00+00:00', '2026-09-21 10:00:00'),"
    "(2, 'a-1', 'group', 'wip', 'grant', 'ops', 'batch', 'alice', '2026-09-21T12:00:00+00:00', '2026-09-21 10:00:00'),"
    "(3, 'a-1', 'status', 'blocked', 'grant', 'lead', 'wait', 'bob', NULL, '2026-09-20 10:00:00'),"
    "(4, 'a-1', 'status', 'blocked', 'revoke', 'ops', 'cleared', 'bob', NULL, '2026-09-21 11:00:00')",
    "update sqlite_sequence set seq=4 where name='capacity_exemption_history'",
], text=ONE, **{"policy.yaml": _S75_CAP_POL})

_S75_CAP_ACTIVE_BOTH = _s75_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
    "('a-1', 'status', 'in_progress', 'lead', 'initial', 'alice', '2026-09-21 10:00:00', '2026-09-21T18:00:00+00:00'),"
    "('a-1', 'group', 'wip', 'ops', 'group-init', 'alice', '2026-09-21 10:00:00', '2026-09-21T18:00:00+00:00')",
    "insert into capacity_exemption_history (id, issue_id, capacity_kind, capacity_name, action, provider, reason, actor, expires_at, recorded_at) values "
    "(1, 'a-1', 'status', 'in_progress', 'grant', 'lead', 'initial', 'alice', '2026-09-21T18:00:00+00:00', '2026-09-21 10:00:00'),"
    "(2, 'a-1', 'group', 'wip', 'grant', 'ops', 'group-init', 'alice', '2026-09-21T18:00:00+00:00', '2026-09-21 10:00:00')",
    "update sqlite_sequence set seq=2 where name='capacity_exemption_history'",
], text=ONE, **{"policy.yaml": _S75_CAP_POL})

# Grant (status, group, expiry forms, partial ID, stale DB, re-grant, --no-db, TOON, text, json, errors)
case("revcoord_cap_exempt_status_json", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent", "--json"])
case("revcoord_cap_exempt_status_text", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("revcoord_cap_exempt_status_toon", _S75_CAP_BUNDLE,
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent"])
case("revcoord_cap_exempt_group_rel_json", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "burst", "--expires", "+24h", "--json"])
case("revcoord_cap_exempt_rfc3339_text", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "window", "--expires", "2026-09-21T20:00:00Z"])
case("revcoord_cap_exempt_upper_norm_json", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "A-1", "--status", "IN_PROGRESS", "--provider", "LEAD", "--reason", "  spaced  ", "--json"])
case("revcoord_cap_exempt_partial_id_json", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "1", "--status", "in_progress", "--provider", "lead", "--reason", "short id", "--json"])
case("revcoord_cap_exempt_stale_db_json", _S75_CAP_STALE_DB,
     ["@bundle", "capacity", "exempt", "a-2", "--status", "in_progress", "--provider", "lead", "--reason", "imported", "--json"])
case("revcoord_cap_exempt_regrant_expired_json", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "re-granted", "--expires", "+6h", "--json"])
case("revcoord_cap_exempt_regrant_revoked_json", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "blocked", "--provider", "lead", "--reason", "re-enabled", "--json"])
case("revcoord_cap_exempt_nodb_json", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "mem", "--no-db", "--json"])
case("revcoord_cap_exempt_quiet", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "shh", "-q"])
case("revcoord_cap_exempt_ctrl_text", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "ok\x07\x1b[31m"])
case("revcoord_cap_exempt_unauth_err", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "stranger", "--reason", "no", "--json"])
case("revcoord_cap_exempt_blank_reason_err", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "   ", "--json"])
case("revcoord_cap_exempt_req_expiry_err", _S75_CAP_REQ_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "no exp", "--json"])
case("revcoord_cap_exempt_ttl_exceeded_err", _S75_CAP_REQ_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "too long", "--expires", "+2h", "--json"])
case("revcoord_cap_exempt_past_expiry_err", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "past", "--expires", "2026-09-21T10:00:00Z", "--json"])

# Renew
case("revcoord_cap_renew_extend_json", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "ops", "--expires", "+12h", "--reason", "more time", "--json"])
case("revcoord_cap_renew_extend_text", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "ops", "--expires", "+12h", "--reason", "more time"])
case("revcoord_cap_renew_clear_expiry_json", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "lead", "--json"])
case("revcoord_cap_renew_partial_id_json", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "renew", "1", "--status", "in_progress", "--provider", "lead", "--expires", "+4h", "--json"])
case("revcoord_cap_renew_expired_err", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+4h", "--json"])
case("revcoord_cap_renew_revoked_err", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "renew", "a-1", "--status", "blocked", "--provider", "lead", "--expires", "+4h", "--json"])
case("revcoord_cap_renew_missing_err", _S75_CAP_BUNDLE,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+4h", "--json"])

# Revoke
case("revcoord_cap_revoke_status_json", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "finished", "--json"])
case("revcoord_cap_revoke_status_text", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "finished"])
case("revcoord_cap_revoke_group_partial_json", _S75_CAP_ACTIVE_BOTH,
     ["@bundle", "capacity", "revoke", "1", "--group", "wip", "--provider", "anyone", "--json"])
case("revcoord_cap_revoke_expired_err", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--json"])
case("revcoord_cap_revoke_already_revoked_err", _S75_CAP_SEEDED,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "blocked", "--provider", "lead", "--json"])

# Exemptions listing (read)
case("revcoord_cap_list_empty_json", _S75_CAP_BUNDLE, ["@bundle", "capacity", "exemptions", "--json"])
case("revcoord_cap_list_empty_text", _S75_CAP_BUNDLE, ["@bundle", "capacity", "exemptions"])
case("revcoord_cap_list_all_states_json", _S75_CAP_SEEDED, ["@bundle", "capacity", "exemptions", "--history", "--json"])
case("revcoord_cap_list_all_states_text", _S75_CAP_SEEDED, ["@bundle", "capacity", "exemptions", "--history"])
case("revcoord_cap_list_partial_id_json", _S75_CAP_SEEDED, ["@bundle", "capacity", "exemptions", "1", "--json"])
case("revcoord_cap_list_toon", _S75_CAP_SEEDED, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions", "--history"])


# ============================================================================
# 3. `gate` (38 cases)
# ============================================================================

_S75_GATE_POL = (
    "workflow:\n"
    "  strict: true\n"
    "  statuses: [open, in_progress, in_review, closed]\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "        - min_reviewers: 2\n"
    "      require_if:\n"
    "        - label: security\n"
    "          gate: sec_signoff\n"
    "        - max_priority: 1\n"
    "          gate: {min_reviewers: 3}\n"
    "    \"open -> in_review\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "        - lint_ok\n"
)

_S75_GATE_SINGLE_POL = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)

_S75_GATE_ISSUES = jsonl(
    issue("a-1", status="open", priority=2, title="Normal"),
    issue("a-2", status="open", priority=1, labels=["security"], title="High Sec"),
    issue("a-3", status="in_review", priority=2, title="In review"),
)

_S75_GATE_BUNDLE = bundle(**{"issues.jsonl": _S75_GATE_ISSUES, "policy.yaml": _S75_GATE_POL})
_S75_GATE_SINGLE = bundle(**{"issues.jsonl": ONE, "policy.yaml": _S75_GATE_SINGLE_POL})
_S75_GATE_STALE_DB = _s75_with_sql("clean", [], text=_S75_GATE_ISSUES, **{"policy.yaml": _S75_GATE_POL})

# Pre-seeded gate DB with status_changed event (status_revision = 7) and mixed verdicts
_S75_GATE_REV_DB = _s75_with_sql("clean", [
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
    "(7, 'a-1', 'status_changed', 'alice', 'in_progress', 'open', NULL, '2026-09-21 10:00:00')",
    "update sqlite_sequence set seq=7 where name='events'",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'old rev', 'bot', '2026-09-20 10:00:00'),"
    "(2, 'a-1', 'open', 'closed', 7, 'ci_green', 'ci', 0, 'flaky', 'bot', '2026-09-21 11:00:00'),"
    "(3, 'a-1', 'open', 'closed', 7, 'ci_green', 'ci', 1, 'rerun green', 'bot', '2026-09-21 12:00:00'),"
    "(4, 'a-1', 'open', 'closed', 7, 'min_reviewers', 'reviewer:alice', 1, 'lgtm', 'alice', '2026-09-21 12:05:00')",
    "update sqlite_sequence set seq=4 where name='gate_result_history'",
    "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) values "
    "('a-1', 'ci_green', 'ci', 1, 'rerun green', 'bot', '2026-09-21 12:00:00'),"
    "('a-1', 'min_reviewers', 'reviewer:alice', 1, 'lgtm', 'alice', '2026-09-21 12:05:00'),"
    "('a-1', 'old_unscoped', 'legacy_ci', 1, 'pre-v15', 'bot', '2026-09-19 10:00:00')",
], text=ONE, **{"policy.yaml": _S75_GATE_POL})

# All gates satisfied on a-1 (ci_green + 2 distinct reviewers)
_S75_GATE_SAT_DB = _s75_with_sql("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'green', 'bot', '2026-09-21 12:00:00'),"
    "(2, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:alice', 1, NULL, 'alice', '2026-09-21 12:01:00'),"
    "(3, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:bob', 1, NULL, 'bob', '2026-09-21 12:02:00'),"
    "(4, 'a-1', 'open', 'in_review', 0, 'ci_green', 'ci', 1, NULL, 'bot', '2026-09-21 12:03:00'),"
    "(5, 'a-1', 'open', 'in_review', 0, 'lint_ok', 'linter', 1, NULL, 'bot', '2026-09-21 12:04:00')",
    "update sqlite_sequence set seq=5 where name='gate_result_history'",
], text=ONE, **{"policy.yaml": _S75_GATE_POL})

# Duplicate reviewer (same provider twice must count as 1, NOT 2) + pass then fail
_S75_GATE_DUPREV_DB = _s75_with_sql("clean", [
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'ok', 'bot', '2026-09-21 12:00:00'),"
    "(2, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 0, 'regressed', 'bot', '2026-09-21 12:01:00'),"
    "(3, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:alice', 1, NULL, 'alice', '2026-09-21 12:02:00'),"
    "(4, 'a-1', 'open', 'closed', 0, 'min_reviewers', 'reviewer:alice', 1, 'again', 'alice', '2026-09-21 12:03:00')",
    "update sqlite_sequence set seq=4 where name='gate_result_history'",
], text=ONE, **{"policy.yaml": _S75_GATE_POL})

# Stale revision only (rev 0 passed, current rev is 5 -> NOT satisfied!)
_S75_GATE_OLDREV_DB = _s75_with_sql("clean", [
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
    "(5, 'a-1', 'status_changed', 'alice', 'in_progress', 'open', NULL, '2026-09-21 10:00:00')",
    "update sqlite_sequence set seq=5 where name='events'",
    "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
    "(1, 'a-1', 'open', 'closed', 0, 'ci_green', 'ci', 1, 'stale', 'bot', '2026-09-20 10:00:00')",
    "update sqlite_sequence set seq=1 where name='gate_result_history'",
], text=ONE, **{"policy.yaml": _S75_GATE_SINGLE_POL})

# gate report write cases (checked by run + dbafter!)
case("revcoord_gate_rep_pass_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "build #1", "--json"])
case("revcoord_gate_rep_pass_text", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "build #1"])
case("revcoord_gate_rep_pass_toon", _S75_GATE_SINGLE,
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed"])
case("revcoord_gate_rep_fail_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed", "--note", "red", "--json"])
case("revcoord_gate_rep_implicit_to_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("revcoord_gate_rep_disambig_to_json", _S75_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "in_review", "--json"])
case("revcoord_gate_rep_ambig_err", _S75_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--json"])
case("revcoord_gate_rep_upper_to_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "CI_GREEN", "--provider", "ci", "--status", "pass", "--to", "CLOSED", "--json"])
case("revcoord_gate_rep_partial_id_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_rev7_json", _S75_GATE_REV_DB,
     ["@bundle", "gate", "report", "a-1", "--gate", "min_reviewers", "--provider", "reviewer:bob", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_overwrite_json", _S75_GATE_REV_DB,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed", "--note", "broke", "--json"])
case("revcoord_gate_rep_cond_label_json", _S75_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-2", "--gate", "sec_signoff", "--provider", "sec", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_cond_unmet_err", _S75_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "sec_signoff", "--provider", "sec", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_stale_db_json", _S75_GATE_STALE_DB,
     ["@bundle", "gate", "report", "a-2", "--gate", "sec_signoff", "--provider", "sec", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_ctrl_text", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci\x07bot", "--status", "pass", "--to", "closed"])
case("revcoord_gate_rep_quiet", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "-q"])
case("revcoord_gate_rep_robot", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--robot"])
case("revcoord_gate_rep_nodb_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--no-db", "--json"])
case("revcoord_gate_rep_empty_gate_err", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "  ", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_empty_prov_err", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", " ", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_blank_note_json", _S75_GATE_SINGLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "   ", "--json"])

# gate list with workflow.gates configured!
case("revcoord_gate_list_pol_empty_json", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_pol_empty_text", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-1"])
case("revcoord_gate_list_pol_cond_json", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-2", "--json"])
case("revcoord_gate_list_pol_cond_text", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-2"])
case("revcoord_gate_list_pol_partial_sat_json", _S75_GATE_REV_DB, ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_pol_partial_sat_text", _S75_GATE_REV_DB, ["@bundle", "gate", "list", "a-1"])
case("revcoord_gate_list_pol_full_sat_json", _S75_GATE_SAT_DB, ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_pol_full_sat_text", _S75_GATE_SAT_DB, ["@bundle", "gate", "list", "a-1"])
case("revcoord_gate_list_pol_duprev_json", _S75_GATE_DUPREV_DB, ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_pol_oldrev_json", _S75_GATE_OLDREV_DB, ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_pol_no_match_status_json", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-3", "--json"])
case("revcoord_gate_list_pol_toon", _S75_GATE_SAT_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("revcoord_gate_list_pol_robot", _S75_GATE_SAT_DB, ["@bundle", "gate", "list", "a-1", "--robot"])
case("revcoord_gate_list_pol_quiet", _S75_GATE_SAT_DB, ["@bundle", "gate", "list", "a-1", "-q"])
case("revcoord_gate_list_pol_partial_id_json", _S75_GATE_SAT_DB, ["@bundle", "gate", "list", "1", "--json"])
case("revcoord_gate_list_pol_nodb_json", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-1", "--no-db", "--json"])
case("revcoord_gate_list_missing_err", _S75_GATE_BUNDLE, ["@bundle", "gate", "list", "a-999", "--json"])


# ============================================================================
# 4. `coordination status` (30 cases)
# ============================================================================

_S75_COORD_ISSUES = jsonl(
    issue("a-1", status="in_progress", assignee="TopazFox", priority=1, labels=["backend", "api"],
          title="Fresh claimed work", updated_at="2026-09-21T13:30:00Z",
          comments=[
              comment("a-1", id=1, author="TopazFox", text="Working on src/auth.rs", created_at="2026-09-21T13:00:00Z"),
              comment("a-1", id=2, author="TopazFox", text="Second update", created_at="2026-09-21T13:20:00Z"),
              comment("a-1", id=3, author="TopazFox", text="Latest comment", created_at="2026-09-21T13:30:00Z"),
          ]),
    issue("a-2", status="in_progress", assignee="SilverOwl", priority=2,
          title="Stale claimed work", updated_at="2026-09-21T05:00:00Z",
          dependencies=[dep("a-2", "a-1")]),
    issue("a-3", status="in_progress", title="Unassigned ip", updated_at="2026-09-21T10:00:00Z"),
    issue("a-4", status="open", assignee="BlueJay", title="Assigned open claim", updated_at="2026-09-21T11:00:00Z"),
    issue("a-5", status="rework", assignee="GreenElk", title="Assigned rework claim", updated_at="2026-09-21T14:00:00Z"),
    issue("a-6", status="open", assignee="   ", title="Whitespace assignee not claim", updated_at="2026-09-21T14:00:00Z"),
    issue("a-7", status="closed", assignee="TopazFox", title="Closed not claim", closed_at="2026-09-21T12:00:00Z"),
    issue("a-8", status="deferred", assignee="TopazFox", title="Deferred not claim", defer_until="2026-10-01T00:00:00Z"),
    issue("a-9", status="pinned", assignee="TopazFox", title="Pinned not claim"),
    issue("a-10", status="in_progress", is_template=True, title="Template not claim"),
)

_S75_RES_ARRAY = json.dumps([
    {
        "holder": "TopazFox",
        "path_pattern": "src/auth.rs",
        "exclusive": True,
        "reason": "a-1 auth",
        "created_ts": "2026-09-21T13:00:00Z",
        "expires_ts": "2026-09-21T16:00:00Z",
    },
    {
        "holder": "SilverOwl",
        "path_pattern": "src/old.rs",
        "exclusive": True,
        "reason": "a-2 old",
        "created_ts": "2026-09-21T04:00:00Z",
        "expires_ts": "2026-09-21T06:00:00Z",
    },
])

_S75_RES_WRAPPER = json.dumps({"reservations": [
    {
        "holder": "TopazFox",
        "path_pattern": "src/auth.rs",
        "exclusive": True,
        "reason": "a-1",
        "created_ts": "2026-09-21T13:00:00Z",
        "expires_ts": "2026-09-21T16:00:00Z",
    },
]})

_S75_RES_JSONL = (
    '{"holder":"SilverOwl","path_pattern":"src/old.rs","exclusive":true,"reason":"a-2","created_ts":"2026-09-21T04:00:00Z","expires_ts":"2026-09-21T06:00:00Z"}\n'
)

_S75_AGENTS_SNAP = json.dumps({"agents": [
    {
        "name": "topazfox",
        "task_description": "Auth work",
        "last_active_ts": "2026-09-21T14:10:00Z",
        "contact_policy": "auto",
    },
    {
        "name": "SilverOwl",
        "task_description": "Old work",
        "last_active_ts": "2026-09-21T05:00:00Z",
        "contact_policy": "open",
    },
]})

_S75_COORD_SNAP_BUNDLE = json.dumps({
    ".beads/issues.jsonl": _S75_COORD_ISSUES,
    ".beads/config.yaml": "issue_prefix: zz\n",
    "res.json": _S75_RES_ARRAY,
    "res_wrap.json": _S75_RES_WRAPPER,
    "res.jsonl": _S75_RES_JSONL,
    "empty.json": "",
    "bad.json": "{not json",
    "agents.json": _S75_AGENTS_SNAP,
})

# Capacity snapshot with active + expired exemptions in DB for coordination status
_S75_COORD_CAP_DB = _s75_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
    "('a-1', 'status', 'in_progress', 'lead', 'exempted', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=jsonl(
    issue("a-1", status="in_progress", title="Exempt ip"),
    issue("a-2", status="in_progress", title="Counted ip"),
    issue("a-3", status="rework", title="Ready rework"),
    issue("a-4", status="open", title="Ready open"),
), **{"policy.yaml": _S75_CAP_POL})

case("revcoord_coord_empty_json", "", ["coordination", "status", "--json"])
case("revcoord_coord_empty_text", "", ["coordination", "status"])
case("revcoord_coord_claims_json", _S75_COORD_ISSUES, ["coordination", "status", "--json"])
case("revcoord_coord_claims_text", _S75_COORD_ISSUES, ["coordination", "status"])
case("revcoord_coord_robot", _S75_COORD_ISSUES, ["coordination", "status", "--robot"])
case("revcoord_coord_fmt_json", _S75_COORD_ISSUES, ["coordination", "status", "--format", "json"])
case("revcoord_coord_fmt_toon", _S75_COORD_ISSUES, ["coordination", "status", "--format", "toon"])
case("revcoord_coord_fmt_toon_stats", _S75_COORD_ISSUES, ["coordination", "status", "--format", "toon", "--stats"])
case("revcoord_coord_quiet", _S75_COORD_ISSUES, ["coordination", "status", "-q"])
case("revcoord_coord_quiet_json", _S75_COORD_ISSUES, ["coordination", "status", "-q", "--json"])
case("revcoord_coord_owner_human_json", _S75_COORD_ISSUES, ["coordination", "status", "--owner-kind", "human", "--json"])
case("revcoord_coord_owner_unknown_text", _S75_COORD_ISSUES, ["coordination", "status", "--owner-kind", "unknown"])
case("revcoord_coord_comments_0_json", _S75_COORD_ISSUES, ["coordination", "status", "--comments", "0", "--json"])
case("revcoord_coord_comments_3_json", _S75_COORD_ISSUES, ["coordination", "status", "--comments", "3", "--json"])
case("revcoord_coord_snap_both_json", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "res.json", "--agents", "agents.json", "--json"])
case("revcoord_coord_snap_both_text", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "res.json", "--agents", "agents.json"])
case("revcoord_coord_snap_wrapper_json", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "res_wrap.json", "--json"])
case("revcoord_coord_snap_jsonl_json", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "res.jsonl", "--json"])
case("revcoord_coord_snap_empty_json", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "empty.json", "--json"])
case("revcoord_coord_snap_human_agent_override", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--owner-kind", "human", "--agents", "agents.json", "--json"])
case("revcoord_coord_snap_comments0_with_res", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--comments", "0", "--reservations", "res.json", "--json"])
case("revcoord_coord_snap_missing_err", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "nope.json", "--json"])
case("revcoord_coord_snap_bad_err", _S75_COORD_SNAP_BUNDLE,
     ["@bundle", "coordination", "status", "--reservations", "bad.json", "--json"])
case("revcoord_coord_cap_policy_json", _S75_COORD_CAP_DB,
     ["@bundle", "coordination", "status", "--json"])
case("revcoord_coord_cap_policy_text", _S75_COORD_CAP_DB,
     ["@bundle", "coordination", "status"])
case("revcoord_coord_cap_nodb_json", bundle(**{"issues.jsonl": _S75_CAP_TWO, "policy.yaml": _S75_CAP_POL}),
     ["@bundle", "coordination", "status", "--no-db", "--json"])
case("revcoord_coord_env_toon", _S75_COORD_ISSUES, ["@BR_OUTPUT_FORMAT=toon", "coordination", "status"])
case("revcoord_coord_ctrl_text", jsonl(issue("a-1", status="in_progress", title="Bad\x07Title", assignee="A\x1b[31m")),
     ["coordination", "status"])
case("revcoord_coord_nodb_json", _S75_COORD_ISSUES, ["coordination", "status", "--no-db", "--json"])
case("revcoord_coord_no_sub_err", ONE, ["coordination"])


# ============================================================================
# 5. `scheduler` (28 cases)
# ============================================================================

_S75_SCHED_RICH = jsonl(
    issue("a-1", priority=0, issue_type="bug", labels=["z-area", "a-area"], title="Critical bug",
          updated_at="2026-09-21T14:00:00Z"),
    issue("a-2", priority=2, issue_type="task", assignee="fox", title="Stale assigned",
          updated_at="2026-09-21T01:00:00Z"),
    issue("a-3", priority=2, issue_type="task", assignee="owl", title="Fresh assigned",
          updated_at="2026-09-21T14:00:00Z"),
    issue("a-4", priority=2, issue_type="feature", assignee="  \t ", title="Blank assignee",
          updated_at="2026-09-21T14:00:00Z"),
    issue("a-5", priority=3, issue_type="task", labels=["a-area"], title="Same domain as a-1",
          updated_at="2026-09-21T14:00:00Z"),
    issue("a-6", priority=4, issue_type="chore", title="Low prio unblocker",
          updated_at="2026-09-21T14:00:00Z"),
    # Blocked by a-6 (makes a-6 have dependents)
    issue("a-7", priority=1, title="Blocked 1", dependencies=[dep("a-7", "a-6")]),
    issue("a-8", priority=1, title="Blocked 2", dependencies=[dep("a-8", "a-6")]),
    issue("a-9", priority=1, title="Blocked 3", dependencies=[dep("a-9", "a-6")]),
    # Non-ready statuses
    issue("a-10", status="in_progress", title="IP excluded"),
    issue("a-11", status="closed", title="Closed excluded", closed_at="2026-09-21T10:00:00Z"),
    issue("a-12", status="open", defer_until="2026-10-01T00:00:00Z", title="Future deferred excluded"),
    issue("a-13", status="open", defer_until="2026-09-20T00:00:00Z", title="Past deferred included"),
    issue("a-14", status="pinned", title="Pinned excluded"),
    issue("a-15", status="open", is_template=True, title="Template excluded"),
)

# 12 dependents to hit MAX_DEPENDENT_CONTRIBUTION = 30 cap
_S75_SCHED_CAP_DEPS = jsonl(
    issue("a-root", priority=4, title="Root blocker"),
    *[issue(f"a-d{i}", priority=2, title=f"Dep {i}", dependencies=[dep(f"a-d{i}", "a-root")]) for i in range(1, 13)],
)

# 7 candidates in same domain to hit domain_contribution floor = 1 (6/7 = 0 -> max 1)
_S75_SCHED_DOM7 = jsonl(
    *[issue(f"a-{i}", priority=2, labels=["shared"], title=f"Shared {i}") for i in range(1, 8)],
)

# Ready issue depending on a closed issue (still ready, dependency_count == 1!)
_S75_SCHED_CLOSED_DEP = jsonl(
    issue("a-1", status="closed", closed_at="2026-09-21T10:00:00Z", title="Done"),
    issue("a-2", status="open", title="Depends on done", dependencies=[dep("a-2", "a-1")]),
)

# Custom workflow.status_groups.ready
_S75_SCHED_READY_POL = bundle(**{
    "issues.jsonl": jsonl(
        issue("a-1", status="open", priority=2, title="Open one"),
        issue("a-2", status="rework", priority=1, title="Rework high"),
        issue("a-3", status="in_progress", priority=0, title="Not ready"),
    ),
    "policy.yaml": _S75_CAP_POL,
})

case("revcoord_sched_empty_json", "", ["scheduler", "--json"])
case("revcoord_sched_empty_text", "", ["scheduler"])
case("revcoord_sched_rich_json", _S75_SCHED_RICH, ["scheduler", "--json"])
case("revcoord_sched_rich_text", _S75_SCHED_RICH, ["scheduler"])
case("revcoord_sched_robot", _S75_SCHED_RICH, ["scheduler", "--robot"])
case("revcoord_sched_fmt_json", _S75_SCHED_RICH, ["scheduler", "--format", "json"])
case("revcoord_sched_fmt_toon", _S75_SCHED_RICH, ["scheduler", "--format", "toon"])
case("revcoord_sched_fmt_toon_stats", _S75_SCHED_RICH, ["scheduler", "--format", "toon", "--stats"])
case("revcoord_sched_quiet", _S75_SCHED_RICH, ["scheduler", "-q"])
case("revcoord_sched_quiet_json", _S75_SCHED_RICH, ["scheduler", "-q", "--json"])
case("revcoord_sched_limit_2_json", _S75_SCHED_RICH, ["scheduler", "--limit", "2", "--json"])
case("revcoord_sched_limit_2_text", _S75_SCHED_RICH, ["scheduler", "--limit", "2"])
case("revcoord_sched_cand_limit_3_json", _S75_SCHED_RICH, ["scheduler", "--candidate-limit", "3", "--json"])
case("revcoord_sched_cand_limit_0_json", _S75_SCHED_RICH, ["scheduler", "--candidate-limit", "0", "--json"])
case("revcoord_sched_stale_0_json", _S75_SCHED_RICH, ["scheduler", "--stale-claim-hours", "0", "--json"])
case("revcoord_sched_stale_24_json", _S75_SCHED_RICH, ["scheduler", "--stale-claim-hours", "24", "--json"])
case("revcoord_sched_stale_neg_err", _S75_SCHED_RICH, ["scheduler", "--stale-claim-hours", "-1", "--json"])
case("revcoord_sched_dep_cap_json", _S75_SCHED_CAP_DEPS, ["scheduler", "--json"])
case("revcoord_sched_dep_cap_text", _S75_SCHED_CAP_DEPS, ["scheduler"])
case("revcoord_sched_dom7_json", _S75_SCHED_DOM7, ["scheduler", "--json"])
case("revcoord_sched_closed_dep_json", _S75_SCHED_CLOSED_DEP, ["scheduler", "--json"])
case("revcoord_sched_ready_grp_json", _S75_SCHED_READY_POL, ["@bundle", "scheduler", "--json"])
case("revcoord_sched_ready_grp_text", _S75_SCHED_READY_POL, ["@bundle", "scheduler"])
case("revcoord_sched_nodb_json", _S75_SCHED_RICH, ["scheduler", "--no-db", "--json"])
case("revcoord_sched_env_toon", _S75_SCHED_RICH, ["@BR_OUTPUT_FORMAT=toon", "scheduler"])
case("revcoord_sched_ctrl_title_text", jsonl(issue("a-1", title="Hi\x07\x1b[2JThere")), ["scheduler"])
case("revcoord_sched_ctrl_title_json", jsonl(issue("a-1", title="Hi\x07\x1b[2JThere")), ["scheduler", "--json"])
case("revcoord_sched_from_db_json", stored("clean", ONE), ["@bundle", "scheduler", "--json"])


# ============================================================================
# 6. `q` (28 cases — writes checked by run + dbafter!)
# ============================================================================

_S75_Q_CFG = bundle(**{
    "issues.jsonl": ONE,
    "config.yaml": "issue_prefix: zz\ndefault_priority: 1\ndefault_type: bug\nactor: bot-q\n",
})

_S75_Q_SIZED_CFG = bundle(**{
    "issues.jsonl": ONE,
    "config.yaml": "issue_prefix: zz\nmin_hash_length: 5\nmax_hash_length: 8\n",
})

_S75_Q_PARENT_GAP = jsonl(
    issue("a-1", title="Parent"),
    issue("a-1.1", title="Child 1", dependencies=[dep("a-1.1", "a-1", kind="parent-child")]),
    issue("a-1.3", title="Child 3", dependencies=[dep("a-1.3", "a-1", kind="parent-child")]),
)

_S75_Q_TOMB_PARENT = jsonl(
    issue("a-1", status="tombstone", deleted_at=T, title="Dead parent"),
)

case("revcoord_q_basic_text", ONE, ["q", "Quick", "task"])
case("revcoord_q_basic_json", ONE, ["q", "Quick", "task", "--json"])
case("revcoord_q_trim_title_json", ONE, ["q", "  padded title  ", "--json"])
case("revcoord_q_quiet", ONE, ["q", "Silent", "-q"])
case("revcoord_q_quiet_json", ONE, ["q", "Silent", "json", "-q", "--json"])
case("revcoord_q_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Toon", "item"])
case("revcoord_q_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "q", "Env", "json"])
case("revcoord_q_prio_type_json", ONE, ["q", "High", "bug", "-p", "P1", "-t", "bug", "--json"])
case("revcoord_q_prio_num_text", ONE, ["q", "Backlog", "chore", "--priority", "4", "--type", "chore"])
case("revcoord_q_labels_dedup_json", ONE, ["q", "Labeled", "-l", "api,backend", "-l", "backend,ops", "--json"])
case("revcoord_q_labels_skip_bad_json", ONE, ["q", "Mixed labels", "-l", "good,bad label!,ok_2", "--json"])
case("revcoord_q_desc_hyphen_json", ONE, ["q", "With body", "-d", "- bullet item", "--json"])
case("revcoord_q_body_alias_json", ONE, ["q", "Alias body", "--body", "Details here", "--json"])
case("revcoord_q_estimate_json", ONE, ["q", "Timed", "-e", "45", "--json"])
case("revcoord_q_estimate_zero_json", ONE, ["q", "Zero est", "-e", "0", "--json"])
case("revcoord_q_parent_exact_json", ONE, ["q", "Child exact", "--parent", "a-1", "--json"])
case("revcoord_q_parent_partial_json", ONE, ["q", "Child partial", "--parent", "1", "--json"])
case("revcoord_q_parent_gap_json", _S75_Q_PARENT_GAP, ["q", "Next child", "--parent", "a-1", "--json"])
case("revcoord_q_all_shortcuts_json", ONE,
     ["q", "Combo", "work", "-t", "feature", "-p", "0", "-l", "a,b", "-l", "b,c", "-d", "- first", "-e", "30", "--parent", "a-1", "--json"])
case("revcoord_q_all_shortcuts_text", ONE,
     ["q", "Combo", "text", "-t", "docs", "-p", "3", "-l", "doc", "-d", "readme", "-e", "15", "--parent", "a-1"])
case("revcoord_q_cfg_defaults_json", _S75_Q_CFG, ["@bundle", "q", "From cfg", "--json"])
case("revcoord_q_sized_hash_json", _S75_Q_SIZED_CFG, ["@bundle", "q", "Long hash", "--json"])
case("revcoord_q_clock_frac_json", ONE, ["@clock=1790000000.123456789", "q", "Fractional clock", "--json"])
case("revcoord_q_nodb_json", ONE, ["q", "No db quick", "--no-db", "--json"])
case("revcoord_q_no_auto_flush_json", stored("clean", ONE), ["@bundle", "q", "Db only", "--no-auto-flush", "--json"])
case("revcoord_q_empty_title_err", ONE, ["q", "   ", "--json"])
case("revcoord_q_neg_est_err", ONE, ["q", "Neg", "-e", "-5", "--json"])
case("revcoord_q_tomb_parent_err", _S75_Q_TOMB_PARENT, ["q", "Orphan", "--parent", "a-1", "--json"])


# ============================================================================
# 7. `query` (`save`, `list`, `run`, `delete` — 48 cases, writes checked by dbafter!)
# ============================================================================

_S75_Q_ISSUES = jsonl(
    issue("a-1", status="open", issue_type="bug", priority=0, assignee="alice",
          labels=["backend", "urgent"], title="Auth crash", description="Null deref in login",
          notes="Repro steps", due_at="2026-09-20T00:00:00Z",
          updated_at="2026-09-10T00:00:00Z"),
    issue("a-2", status="open", issue_type="feature", priority=2,
          labels=["frontend", "ui"], title="Dark mode", description="Theme toggle",
          notes="Design review", created_at="2026-09-02T00:00:00Z", updated_at="2026-09-15T00:00:00Z"),
    issue("a-3", status="in_progress", issue_type="bug", priority=1, assignee="bob",
          labels=["backend", "skipme"], title="Slow query", description="Missing index",
          notes="Profiled", created_at="2026-09-03T00:00:00Z", updated_at="2026-09-18T00:00:00Z"),
    issue("a-4", status="deferred", issue_type="task", priority=3,
          labels=["ops"], title="Deferred cleanup", defer_until="2026-10-05T00:00:00Z",
          created_at="2026-09-04T00:00:00Z", updated_at="2026-09-12T00:00:00Z"),
    issue("a-5", status="closed", issue_type="bug", priority=1, assignee="alice",
          labels=["backend"], title="Old fixed bug", closed_at="2026-09-05T00:00:00Z",
          created_at="2026-09-05T00:00:00Z", updated_at="2026-09-05T00:00:00Z"),
)

_S75_SAVED_DB = _s75_with_sql("clean", [
    "insert into config (key, value) values "
    "('saved_query:open-bugs', '{\"name\":\"open-bugs\",\"description\":\"Open P0-P1 bugs\",\"created_at\":\"2026-09-20T10:00:00Z\",\"filters\":{\"status\":[\"open\"],\"type_\":[\"bug\"],\"priority\":[\"0\",\"1\"]}}'),"
    "('saved_query:unassigned-q', '{\"name\":\"unassigned-q\",\"created_at\":\"2026-09-20T10:01:00Z\",\"filters\":{\"unassigned\":true,\"sort\":\"priority\"}}'),"
    "('saved_query:alice-q', '{\"name\":\"alice-q\",\"description\":\"\",\"created_at\":\"2026-09-20T10:02:00Z\",\"filters\":{\"assignee\":\"alice\",\"all\":true}}'),"
    "('saved_query:labels-q', '{\"name\":\"labels-q\",\"description\":\"Label filter\",\"created_at\":\"2026-09-20T10:03:00Z\",\"filters\":{\"label\":[\"backend\"],\"exclude_label\":[\"skipme\"]}}'),"
    "('saved_query:text-q', '{\"name\":\"text-q\",\"created_at\":\"2026-09-20T10:04:00Z\",\"filters\":{\"title_contains\":\"mode\",\"desc_contains\":\"toggle\",\"notes_contains\":\"review\"}}'),"
    "('saved_query:paged-q', '{\"name\":\"paged-q\",\"created_at\":\"2026-09-20T10:05:00Z\",\"filters\":{\"all\":true,\"sort\":\"created\",\"reverse\":true,\"limit\":2,\"offset\":1}}'),"
    "('saved_query:overdue-q', '{\"name\":\"overdue-q\",\"created_at\":\"2026-09-20T10:06:00Z\",\"filters\":{\"overdue\":true}}'),"
    "('saved_query:deferred-q', '{\"name\":\"deferred-q\",\"created_at\":\"2026-09-20T10:07:00Z\",\"filters\":{\"deferred\":true}}'),"
    "('saved_query:prange-q', '{\"name\":\"prange-q\",\"created_at\":\"2026-09-20T10:08:00Z\",\"filters\":{\"priority_min\":1,\"priority_max\":2,\"label_any\":[\"backend\",\"ui\"]}}'),"
    "('saved_query:ids-q', '{\"name\":\"ids-q\",\"created_at\":\"2026-09-20T10:09:00Z\",\"filters\":{\"id\":[\"a-1\",\"a-3\"]}}'),"
    "('saved_query:unlim-q', '{\"name\":\"unlim-q\",\"created_at\":\"2026-09-20T10:10:00Z\",\"filters\":{\"limit\":0,\"all\":true}}'),"
    "('saved_query:broken', '{not valid json')",
], text=_S75_Q_ISSUES)

# query save (fresh DB, existing DB, all 21 filters, descriptions, TOON, quiet, errors)
case("revcoord_qsave_min_json", ONE, ["query", "save", "minimal", "--json"])
case("revcoord_qsave_min_text", ONE, ["query", "save", "minimal"])
case("revcoord_qsave_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "query", "save", "toon-q", "--status", "open"])
case("revcoord_qsave_quiet", ONE, ["query", "save", "quiet-q", "-q"])
case("revcoord_qsave_quiet_json", ONE, ["query", "save", "qj-q", "--json", "-q"])
case("revcoord_qsave_empty_desc_json", ONE, ["query", "save", "empty-desc", "--description", "", "--json"])
case("revcoord_qsave_trimmed_name_json", ONE, ["query", "save", "  spaced  ", "--description", "Trimmed", "--json"])
case("revcoord_qsave_status_type_json", ONE,
     ["query", "save", "st-q", "--status", "open", "--status", "in_progress", "--type", "bug", "--type", "feature", "--json"])
case("revcoord_qsave_labels_json", ONE,
     ["query", "save", "lab-q", "--label", "backend", "--label-any", "ui", "--exclude-label", "skipme", "--json"])
case("revcoord_qsave_prio_range_json", ONE,
     ["query", "save", "pr-q", "--priority", "0", "--priority", "1", "--priority-min", "0", "--priority-max", "2", "--json"])
case("revcoord_qsave_text_filters_json", ONE,
     ["query", "save", "txt-q", "--title-contains", "auth", "--desc-contains", "login", "--notes-contains", "repro", "--json"])
case("revcoord_qsave_flags_page_json", ONE,
     ["query", "save", "pg-q", "--assignee", "alice", "--id", "a-1", "--all", "--deferred", "--overdue", "--limit", "10", "--offset", "2", "--sort", "updated", "--reverse", "--json"])
case("revcoord_qsave_unassigned_lim0_json", ONE,
     ["query", "save", "un-q", "--unassigned", "--limit", "0", "--json"])
case("revcoord_qsave_onto_existing_db_json", _S75_SAVED_DB,
     ["@bundle", "query", "save", "extra-q", "--status", "open", "--description", "Added to existing DB", "--json"])
case("revcoord_qsave_dup_err", _S75_SAVED_DB, ["@bundle", "query", "save", "open-bugs", "--json"])
case("revcoord_qsave_bad_name_colon_err", ONE, ["query", "save", "bad:name", "--json"])
case("revcoord_qsave_bad_name_slash_err", ONE, ["query", "save", "bad/name", "--json"])
case("revcoord_qsave_bad_sort_err", ONE, ["query", "save", "bad-sort", "--sort", "bogus", "--json"])
case("revcoord_qsave_bad_prio_err", ONE, ["query", "save", "bad-prio", "--priority-max", "9", "--json"])
case("revcoord_qsave_nodb_err", ONE, ["query", "save", "no-db-q", "--no-db", "--json"])

# query list
case("revcoord_qlist_empty_json", ONE, ["query", "list", "--json"])
case("revcoord_qlist_empty_text", ONE, ["query", "list"])
case("revcoord_qlist_many_json", _S75_SAVED_DB, ["@bundle", "query", "list", "--json"])
case("revcoord_qlist_many_text", _S75_SAVED_DB, ["@bundle", "query", "list"])
case("revcoord_qlist_toon", _S75_SAVED_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "list"])
case("revcoord_qlist_quiet", _S75_SAVED_DB, ["@bundle", "query", "list", "-q"])
case("revcoord_qlist_quiet_json", _S75_SAVED_DB, ["@bundle", "query", "list", "-q", "--json"])
case("revcoord_qlist_nodb_err", ONE, ["query", "list", "--no-db", "--json"])

# query run (all saved filter types + CLI merge overrides + output modes)
case("revcoord_qrun_open_bugs_json", _S75_SAVED_DB, ["@bundle", "query", "run", "open-bugs", "--json"])
case("revcoord_qrun_open_bugs_text", _S75_SAVED_DB, ["@bundle", "query", "run", "open-bugs"])
case("revcoord_qrun_labels_json", _S75_SAVED_DB, ["@bundle", "query", "run", "labels-q", "--json"])
case("revcoord_qrun_text_filters_json", _S75_SAVED_DB, ["@bundle", "query", "run", "text-q", "--json"])
case("revcoord_qrun_paged_json", _S75_SAVED_DB, ["@bundle", "query", "run", "paged-q", "--json"])
case("revcoord_qrun_overdue_json", _S75_SAVED_DB, ["@bundle", "query", "run", "overdue-q", "--json"])
case("revcoord_qrun_deferred_json", _S75_SAVED_DB, ["@bundle", "query", "run", "deferred-q", "--json"])
case("revcoord_qrun_prange_label_any_json", _S75_SAVED_DB, ["@bundle", "query", "run", "prange-q", "--json"])
case("revcoord_qrun_ids_json", _S75_SAVED_DB, ["@bundle", "query", "run", "ids-q", "--json"])
case("revcoord_qrun_merge_assignee_clears_unassigned", _S75_SAVED_DB,
     ["@bundle", "query", "run", "unassigned-q", "--assignee", "alice", "--json"])
case("revcoord_qrun_merge_unassigned_clears_assignee", _S75_SAVED_DB,
     ["@bundle", "query", "run", "alice-q", "--unassigned", "--json"])
case("revcoord_qrun_merge_override_status_limit", _S75_SAVED_DB,
     ["@bundle", "query", "run", "open-bugs", "--status", "in_progress", "--limit", "1", "--json"])
case("revcoord_qrun_fmt_csv", _S75_SAVED_DB, ["@bundle", "query", "run", "open-bugs", "--format", "csv"])
case("revcoord_qrun_fmt_toon_fields", _S75_SAVED_DB,
     ["@bundle", "query", "run", "open-bugs", "--format", "toon", "--fields", "id,title"])
case("revcoord_qrun_long_text", _S75_SAVED_DB, ["@bundle", "query", "run", "open-bugs", "--long"])
case("revcoord_qrun_missing_err", _S75_SAVED_DB, ["@bundle", "query", "run", "does-not-exist", "--json"])
case("revcoord_qrun_malformed_err", _S75_SAVED_DB, ["@bundle", "query", "run", "broken", "--json"])

# query delete
case("revcoord_qdel_json", _S75_SAVED_DB, ["@bundle", "query", "delete", "open-bugs", "--json"])
case("revcoord_qdel_text", _S75_SAVED_DB, ["@bundle", "query", "delete", "open-bugs"])
case("revcoord_qdel_toon", _S75_SAVED_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "delete", "alice-q"])
case("revcoord_qdel_missing_err", _S75_SAVED_DB, ["@bundle", "query", "delete", "nope", "--json"])
case("revcoord_qdel_nodb_err", ONE, ["query", "delete", "open-bugs", "--no-db", "--json"])

# ============================================================================
# 8. Extra targeted edge cases (active/expired/over-hard capacity, priority-list require_if)
# ============================================================================

_S75_COORD_CAP_EXEMPT_DB = _s75_with_sql("clean", [
    "update issues set status='in_progress', title='Exempt ip', updated_at='2026-09-21T13:00:00+00:00' where id='a-1'",
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
    "('a-1', 'status', 'in_progress', 'lead', 'exempted', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=jsonl(
    issue("a-1", status="in_progress", title="Exempt ip", updated_at="2026-09-21T13:00:00Z"),
    issue("a-2", status="in_progress", title="Counted ip", updated_at="2026-09-21T13:00:00Z"),
    issue("a-3", status="rework", title="Ready rework", updated_at="2026-09-21T13:00:00Z"),
), **{"policy.yaml": _S75_CAP_POL})

_S75_COORD_CAP_EXPIRED_DB = _s75_with_sql("clean", [
    "update issues set status='in_progress', title='Expired exempt ip', updated_at='2026-09-21T13:00:00+00:00' where id='a-1'",
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
    "('a-1', 'status', 'in_progress', 'lead', 'old', 'alice', '2026-09-21 08:00:00', '2026-09-21T10:00:00+00:00')",
], text=jsonl(
    issue("a-1", status="in_progress", title="Expired exempt ip", updated_at="2026-09-21T13:00:00Z"),
    issue("a-2", status="in_progress", title="Counted ip", updated_at="2026-09-21T13:00:00Z"),
), **{"policy.yaml": _S75_CAP_POL})

_S75_COORD_CAP_OVERHARD_BUNDLE = bundle(**{
    "issues.jsonl": jsonl(
        issue("a-1", status="in_progress", title="IP 1", updated_at="2026-09-21T13:00:00Z"),
        issue("a-2", status="in_progress", title="IP 2", updated_at="2026-09-21T13:00:00Z"),
        issue("a-3", status="in_progress", title="IP 3", updated_at="2026-09-21T13:00:00Z"),
    ),
    "policy.yaml": _S75_CAP_POL,
})

_S75_GATE_PRIOLIST_POL = (
    "workflow:\n"
    "  strict: true\n"
    "  statuses: [open, in_progress, closed]\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "        - min_reviewers: 1\n"
    "      require_if:\n"
    "        - priority: [0, 1]\n"
    "          gate: sec_signoff\n"
    "        - priority: [0, 1]\n"
    "          gate:\n"
    "            min_reviewers: 2\n"
)
_S75_GATE_PRIOLIST_BUNDLE = bundle(**{
    "issues.jsonl": jsonl(
        issue("a-1", priority=1, title="High prio"),
        issue("a-2", priority=2, title="Normal prio"),
    ),
    "policy.yaml": _S75_GATE_PRIOLIST_POL,
})

case("revcoord_coord_cap_exempt_json", _S75_COORD_CAP_EXEMPT_DB,
     ["@bundle", "coordination", "status", "--json"])
case("revcoord_coord_cap_exempt_text", _S75_COORD_CAP_EXEMPT_DB,
     ["@bundle", "coordination", "status"])
case("revcoord_coord_cap_expired_json", _S75_COORD_CAP_EXPIRED_DB,
     ["@bundle", "coordination", "status", "--json"])
case("revcoord_coord_cap_overhard_json", _S75_COORD_CAP_OVERHARD_BUNDLE,
     ["@bundle", "coordination", "status", "--json"])
case("revcoord_gate_list_prio_list_p1_json", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "list", "a-1", "--json"])
case("revcoord_gate_list_prio_list_p1_text", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "list", "a-1"])
case("revcoord_gate_list_prio_list_p2_json", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "list", "a-2", "--json"])
case("revcoord_gate_rep_prio_list_p1_json", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "sec_signoff", "--provider", "sec", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_prio_list_p2_err", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "report", "a-2", "--gate", "sec_signoff", "--provider", "sec", "--status", "pass", "--to", "closed", "--json"])
case("revcoord_gate_rep_minrev_json", _S75_GATE_PRIOLIST_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "min_reviewers", "--provider", "reviewer:alice", "--status", "pass", "--to", "closed", "--json"])
