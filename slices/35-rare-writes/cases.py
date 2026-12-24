# S55: slice 35-rare-writes (`audit record` 6 text flags, `audit coordination --command`,
# `audit label --reason`, `capacity exempt --robot`, `capacity renew --reason --robot`,
# `capacity revoke --group --reason --robot`).
import sqlite3 as _s35_sqlite3
import tempfile as _s35_tempfile
import zlib as _s35_zlib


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
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s35_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


_S35_NO_BEADS = json.dumps({".beads": "not-a-dir"})
_S35_STDIN_MIN = '{"id":"int-fixed1","kind":"llm_call"}'
_S35_INT_EXIST = bundle(**{"issues.jsonl": ONE, "interactions.jsonl": '{"id":"int-1","kind":"llm_call"}\n'})
_S35_INT_SYM = json.dumps({".beads/issues.jsonl": ONE, ".beads/other.jsonl": "", ".beads/interactions.jsonl": "link:other.jsonl"})

_S35_CAP_POLICY = (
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
_S35_CAP_UPPER_POLICY = (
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

_S35_CAP_POL_ONLY = bundle(**{"issues.jsonl": ONE, "policy.yaml": _S35_CAP_POLICY})
_S35_CAP_UPOL_ONLY = bundle(**{"issues.jsonl": ONE, "policy.yaml": _S35_CAP_UPPER_POLICY})

_S35_ACTIVE_STATUS = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": _S35_CAP_POLICY})
_S35_ACTIVE_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": _S35_CAP_POLICY})
_S35_ACTIVE_GROUP_NOPOL = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE)
_S35_ENDED_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
], text=ONE, **{"policy.yaml": _S35_CAP_POLICY})
_S35_EXPIRED_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
], text=ONE, **{"policy.yaml": _S35_CAP_POLICY})
_S35_STATUS_NAMED_WIP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at) "
    "values ('a-1', 'status', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00')",
], text=ONE, **{"policy.yaml": _S35_CAP_POLICY})
_S35_CTRL_PROV_GROUP = _s35_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at) "
    "values ('a-1', 'group', 'wip', 'ops\x1b[31m', 'batch', 'alice', '2026-09-21 10:00:00')",
], text=ONE)

# ---- S55.1: `audit record` (--issue-id, --model, --prompt, --response, --tool-name, --error)
# Each of the 6 flags alone with --stdin (valid deterministic stdin JSON) and without --stdin (missing --kind error)
for _tag, _flag, _val in (
    ("issue_id", "--issue-id", "a-1"),
    ("model", "--model", "gpt-4"),
    ("prompt", "--prompt", "say hi"),
    ("response", "--response", "hello"),
    ("tool_name", "--tool-name", "bash"),
    ("error", "--error", "timeout"),
):
    case(f"rarew_arec_stdin_{_tag}_json", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", _flag, _val, "--json"])
    case(f"rarew_arec_stdin_{_tag}_text", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", _flag, _val])
    case(f"rarew_arec_nokind_{_tag}", ONE, ["audit", "record", _flag, _val, "--json"])
    case(f"rarew_arec_cli_dup_{_tag}", ONE, ["audit", "record", _flag, "a", _flag, "b"])
    case(f"rarew_arec_cli_noval_{_tag}", ONE, ["audit", "record", _flag])
    case(f"rarew_arec_cli_dash_{_tag}", ONE, ["audit", "record", _flag, "-x"])

_S35_AREC_ALL6 = [
    "--issue-id", "a-1", "--model", "gpt-4", "--prompt", "hi",
    "--response", "ok", "--tool-name", "sh", "--error", "none",
]
case("rarew_arec_stdin_all6_json", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6, "--json"])
case("rarew_arec_stdin_all6_text", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6])
case("rarew_arec_stdin_all6_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6])
case("rarew_arec_stdin_all6_default_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6])
case("rarew_arec_stdin_all6_quiet", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6, "-q"])
case("rarew_arec_stdin_all6_quiet_json", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6, "-q", "--json"])
case("rarew_arec_stdin_all6_nodb", ONE, [f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin", *_S35_AREC_ALL6, "--no-db", "--json"])
case("rarew_arec_stdin_dash_vals", ONE, [
    f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin",
    "--issue-id=-x", "--model=-m", "--prompt=-p", "--response=-r", "--tool-name=-t", "--error=-e", "--json",
])
case("rarew_arec_stdin_empty_vals", ONE, [
    f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin",
    "--issue-id", "", "--model", "", "--prompt", "", "--response", "", "--tool-name", "", "--error", "", "--json",
])
case("rarew_arec_stdin_unicode", ONE, [
    f"@stdin={_S35_STDIN_MIN}", "audit", "record", "--stdin",
    "--issue-id", "a-1", "--model", "mod-\u00e9", "--prompt", "a\tb\x1b[31m", "--response", "\u2713",
    "--tool-name", "run", "--error", "err\nline", "--json",
])
case("rarew_arec_stdin_bad_json", ONE, ["@stdin={bad", "audit", "record", "--stdin", *_S35_AREC_ALL6, "--json"])
case("rarew_arec_stdin_blank_kind", ONE, ['@stdin={"id":"int-1","kind":"   "}', "audit", "record", "--stdin", "--model", "m", "--json"])
case("rarew_arec_nokind_all6_text", ONE, ["audit", "record", *_S35_AREC_ALL6])
case("rarew_arec_blankkind_all6_json", ONE, ["audit", "record", "--kind", "   ", *_S35_AREC_ALL6, "--json"])
case("rarew_arec_sym_model_json", _S35_INT_SYM, ["@bundle", "audit", "record", "--kind", "llm_call", "--model", "gpt-4", "--json"])
case("rarew_arec_no_tracker_model", _S35_NO_BEADS, ["@bundle", "audit", "record", "--kind", "llm_call", "--model", "gpt-4", "--json"])
case("rarew_arec_cli_extra_word", ONE, ["audit", "record", "--model", "m", "extra", "--json"])
case("rarew_arec_cli_two_errs_exitcode", ONE, ["audit", "record", "--stdin", "--model", "m", "--exit-code", "bad", "--bogus"])
case("rarew_arec_cli_two_errs_dup_dash", ONE, ["audit", "record", "--prompt", "a", "--prompt", "b", "--error", "-x", "--json"])

# ---- S55.2: `audit coordination --command`
case("rarew_acoord_cmd_json", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "br coord status --json", "--json"])
case("rarew_acoord_cmd_text", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd"])
case("rarew_acoord_cmd_quiet", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd", "-q"])
case("rarew_acoord_cmd_quiet_json", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd", "-q", "--json"])
case("rarew_acoord_cmd_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd"])
case("rarew_acoord_cmd_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd"])
case("rarew_acoord_cmd_default_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd"])
case("rarew_acoord_cmd_nodb", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "custom cmd", "--no-db", "--json"])
case("rarew_acoord_cmd_array", ONE, ["@stdin=[]", "audit", "coordination", "--stdin", "--command", "custom cmd", "--json"])
case("rarew_acoord_cmd_jsonl", ONE, ['@stdin={"claims":[]}\n\n{"claims":[]}\n', "audit", "coordination", "--stdin", "--command", "custom cmd", "--json"])
case("rarew_acoord_cmd_norm", ONE, ['@stdin={"b":2,"claims":[],"a":{"d":4,"c":3}}', "audit", "coordination", "--stdin", "--command", "custom cmd", "--json"])
case("rarew_acoord_cmd_empty_val", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "", "--json"])
case("rarew_acoord_cmd_blank_val", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "   ", "--json"])
case("rarew_acoord_cmd_dash_eq", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command=-x", "--json"])
case("rarew_acoord_cmd_ctrl_long", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "a\x1b[31m\t\u00e9" + "x" * 300, "--json"])
case("rarew_acoord_cmd_nostdin_json", ONE, ["audit", "coordination", "--command", "x", "--json"])
case("rarew_acoord_cmd_nostdin_text", ONE, ["audit", "coordination", "--command", "x"])
case("rarew_acoord_cmd_empty_stdin", ONE, ["@stdin=", "audit", "coordination", "--stdin", "--command", "x", "--json"])
case("rarew_acoord_cmd_bad_json", ONE, ["@stdin={bad", "audit", "coordination", "--stdin", "--command", "x", "--json"])
case("rarew_acoord_cmd_bad_shape", ONE, ['@stdin={"other":1}', "audit", "coordination", "--stdin", "--command", "x", "--json"])
case("rarew_acoord_cmd_bad_claim", ONE, [
    '@stdin={"claims":[{"issue":{"id":"a-1"},"assessment":{"classification":"fresh"}}]}',
    "audit", "coordination", "--stdin", "--command", "x", "--json",
])
case("rarew_acoord_cmd_no_tracker", _S35_NO_BEADS, ["@bundle", '@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "x", "--json"])
case("rarew_acoord_cmd_cli_dup", ONE, ["audit", "coordination", "--command", "a", "--command", "b", "--json"])
case("rarew_acoord_cmd_cli_noval", ONE, ["audit", "coordination", "--command"])
case("rarew_acoord_cmd_cli_dash", ONE, ["audit", "coordination", "--command", "-x", "--json"])
case("rarew_acoord_cmd_cli_extra", ONE, ["audit", "coordination", "--stdin", "--command", "x", "extra", "--json"])
case("rarew_acoord_cmd_cli_two_errs", ONE, ["audit", "coordination", "--command", "a", "--command", "b", "extra", "--bogus"])

# ---- S55.3: `audit label --reason`
case("rarew_alabel_reason_nolabel_json", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-1", "--reason", "clear", "--json"])
case("rarew_alabel_reason_nolabel_text", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-1", "--reason", "clear"])
case("rarew_alabel_reason_blank_label", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-1", "--label", "   ", "--reason", "clear", "--json"])
case("rarew_alabel_reason_blank_id", _S35_INT_EXIST, ["@bundle", "audit", "label", "   ", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_nofile_json", ONE, ["audit", "label", "int-1", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_missing_json", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_missing_text", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason", "clear"])
case("rarew_alabel_reason_missing_quiet", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason", "clear", "-q"])
case("rarew_alabel_reason_missing_toon", _S35_INT_EXIST, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "audit", "label", "int-999", "--label", "good", "--reason", "clear"])
case("rarew_alabel_reason_empty_val", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason", "", "--json"])
case("rarew_alabel_reason_dash_eq", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason=-dash", "--json"])
case("rarew_alabel_reason_unicode", _S35_INT_EXIST, ["@bundle", "audit", "label", "int-999", "--label", "good", "--reason", "caf\u00e9\t\x1b[31m", "--json"])
case("rarew_alabel_reason_sym", _S35_INT_SYM, ["@bundle", "audit", "label", "int-1", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_nodb", ONE, ["audit", "label", "int-1", "--label", "good", "--reason", "clear", "--no-db", "--json"])
case("rarew_alabel_reason_no_tracker", _S35_NO_BEADS, ["@bundle", "audit", "label", "int-1", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_cli_dup", ONE, ["audit", "label", "int-1", "--reason", "a", "--reason", "b", "--json"])
case("rarew_alabel_reason_cli_noval", ONE, ["audit", "label", "int-1", "--reason"])
case("rarew_alabel_reason_cli_dash", ONE, ["audit", "label", "int-1", "--reason", "-x", "--json"])
case("rarew_alabel_reason_cli_noid", ONE, ["audit", "label", "--label", "good", "--reason", "clear", "--json"])
case("rarew_alabel_reason_cli_extra", ONE, ["audit", "label", "int-1", "extra", "--reason", "clear", "--json"])
case("rarew_alabel_reason_cli_two_errs", ONE, ["audit", "label", "--reason", "a", "--reason", "b", "--bogus"])

# ---- S55.4: `capacity exempt --robot` (plus TOON, uppercase policy, flexible expiry, re-grant, terminal)
case("rarew_cex_robot_status", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "urgent", "--robot",
])
case("rarew_cex_robot_group", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "batch", "--expires", "+2h", "--robot",
])
case("rarew_cex_robot_upper_group", _S35_CAP_UPOL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "Lead", "--reason", "urgent", "--robot",
])
case("rarew_cex_robot_upper_ws_status", _S35_CAP_UPOL_ONLY, [
    "@bundle", "capacity", "exempt", "A-1", "--status", "  In_Progress  ", "--provider", "  Lead  ", "--reason", "  ok  ", "--actor", "carol", "--robot",
])
case("rarew_cex_robot_exp_rfc", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "rfc", "--expires", "2026-09-21T18:00:00Z", "--robot",
])
case("rarew_cex_robot_exp_tomorrow", _S35_CAP_UPOL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "Lead", "--reason", "tmr", "--expires", "tomorrow", "--robot",
])
case("rarew_cex_robot_exp_nextweek", _S35_CAP_UPOL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "Lead", "--reason", "nw", "--expires", "next-week", "--robot",
])
case("rarew_cex_robot_exp_today", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "td", "--expires", "today", "--robot",
])
case("rarew_cex_robot_exp_ymd", _S35_CAP_UPOL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "WIP", "--provider", "Lead", "--reason", "ymd", "--expires", "2026-09-22", "--robot",
])
case("rarew_cex_robot_json", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "both", "--json", "--robot",
])
case("rarew_cex_robot_quiet", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "q", "-q", "--robot",
])
case("rarew_cex_robot_env_toon", _S35_CAP_POL_ONLY, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "rt", "--robot",
])
case("rarew_cex_robot_default_toon", _S35_CAP_POL_ONLY, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "rdt", "--robot",
])
case("rarew_cex_robot_tty", _S35_CAP_POL_ONLY, [
    "@bundle", "@tty", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "tty", "--robot",
])
case("rarew_cex_robot_nodb", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "mem", "--no-db", "--robot",
])
case("rarew_cex_robot_regrant_expired", _S35_EXPIRED_GROUP, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "fresh", "--robot",
])
case("rarew_cex_robot_regrant_ended", _S35_ENDED_GROUP, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "ops", "--reason", "fresh", "--robot",
])
case("rarew_cex_robot_regrant_active", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "exempt", "a-1", "--group", "wip", "--provider", "lead", "--reason", "override", "--robot",
])
case("rarew_cex_env_toon", _S35_CAP_POL_ONLY, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "toon",
])
case("rarew_cex_default_toon", _S35_CAP_POL_ONLY, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "dtoon",
])
case("rarew_cex_tty_nocolor", _S35_CAP_POL_ONLY, [
    "@bundle", "@tty", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "nc", "--no-color",
])
case("rarew_cex_tty_env_nocolor", _S35_CAP_POL_ONLY, [
    "@bundle", "@tty", "@NO_COLOR=1", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "enc",
])
case("rarew_cex_tty_dumb", _S35_CAP_POL_ONLY, [
    "@bundle", "@tty", "@TERM=dumb", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "dumb",
])
case("rarew_cex_tty", _S35_CAP_POL_ONLY, [
    "@bundle", "@tty", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "rich",
])
case("rarew_cex_robot_err_nopol", ONE, [
    "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cex_robot_err_nocap", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cex_robot_err_badprov", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "intruder", "--reason", "r", "--robot",
])
case("rarew_cex_robot_err_blank_reason", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "   ", "--robot",
])
case("rarew_cex_robot_err_exp_60s", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "+60s", "--robot",
])
case("rarew_cex_robot_err_missing_issue", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "exempt", "a-9", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cex_robot_err_no_tracker", _S35_NO_BEADS, [
    "@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cex_cli_dup_robot", ONE, [
    "capacity", "exempt", "a-1", "--status", "s", "--provider", "p", "--reason", "r", "--robot", "--robot",
])
case("rarew_cex_cli_conflict_robot", ONE, [
    "capacity", "exempt", "a-1", "--status", "s", "--group", "g", "--provider", "p", "--reason", "r", "--robot",
])
case("rarew_cex_cli_two_errs", ONE, [
    "capacity", "exempt", "--status", "s", "--group", "g", "--robot", "--robot", "--bogus",
])

# ---- S55.5: `capacity renew --reason --robot`
case("rarew_cren_reason_text", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "still blocked",
])
case("rarew_cren_reason_json", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "still blocked", "--json",
])
case("rarew_cren_reason_quiet", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "still blocked", "-q",
])
case("rarew_cren_reason_env_toon", _S35_ACTIVE_STATUS, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "ext",
])
case("rarew_cren_reason_default_toon", _S35_ACTIVE_STATUS, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "ext",
])
case("rarew_cren_robot_only", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--robot",
])
case("rarew_cren_reason_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "still blocked", "--robot",
])
case("rarew_cren_group_reason_robot", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "renew", "a-1", "--group", "WIP", "--provider", "ops", "--expires", "+2h", "--reason", "batch ext", "--robot",
])
case("rarew_cren_reason_blank_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "   ", "--robot",
])
case("rarew_cren_reason_empty_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "", "--robot",
])
case("rarew_cren_clear_exp_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "permanent now", "--robot",
])
case("rarew_cren_exact_ttl_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T14:13:20Z", "--reason", "max", "--robot",
])
case("rarew_cren_over_ttl_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T14:13:21Z", "--reason", "over", "--robot",
])
case("rarew_cren_ws_upper_dash_actor", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "A-1", "--status", "  IN_PROGRESS  ", "--provider", "  LEAD  ", "--expires", "+1h", "--reason=-dash", "--actor", "carol", "--robot",
])
case("rarew_cren_reason_unicode", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "caf\u00e9 \u2713", "--robot",
])
case("rarew_cren_robot_json", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "r", "--json", "--robot",
])
case("rarew_cren_robot_quiet", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "-q", "--robot",
])
case("rarew_cren_robot_env_toon", _S35_ACTIVE_STATUS, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--robot",
])
case("rarew_cren_robot_default_toon", _S35_ACTIVE_STATUS, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--robot",
])
case("rarew_cren_robot_tty", _S35_ACTIVE_STATUS, [
    "@bundle", "@tty", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--robot",
])
case("rarew_cren_tty_nocolor", _S35_ACTIVE_STATUS, [
    "@bundle", "@tty", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "nc", "--no-color",
])
case("rarew_cren_tty_env_nocolor", _S35_ACTIVE_STATUS, [
    "@bundle", "@tty", "@NO_COLOR=1", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "enc",
])
case("rarew_cren_tty_dumb", _S35_ACTIVE_STATUS, [
    "@bundle", "@tty", "@TERM=dumb", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h", "--reason", "dumb",
])
case("rarew_cren_tty", _S35_ACTIVE_STATUS, [
    "@bundle", "@tty", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+2h",
])
case("rarew_cren_err_expired", _S35_EXPIRED_GROUP, [
    "@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot",
])
case("rarew_cren_err_ended", _S35_ENDED_GROUP, [
    "@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot",
])
case("rarew_cren_err_missing", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "--robot",
])
case("rarew_cren_err_nodb", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "--no-db", "--robot",
])
case("rarew_cren_err_nocap", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cren_err_bad_exp", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "bogus", "--reason", "r", "--robot",
])
case("rarew_cren_err_no_tracker", _S35_NO_BEADS, [
    "@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot",
])
case("rarew_cren_cli_dup_reason", ONE, [
    "capacity", "renew", "a-1", "--status", "s", "--provider", "p", "--reason", "a", "--reason", "b", "--json",
])
case("rarew_cren_cli_dup_robot", ONE, [
    "capacity", "renew", "a-1", "--status", "s", "--provider", "p", "--robot", "--robot",
])
case("rarew_cren_cli_noval_reason", ONE, [
    "capacity", "renew", "a-1", "--status", "s", "--provider", "p", "--reason",
])
case("rarew_cren_cli_dash_reason", ONE, [
    "capacity", "renew", "a-1", "--status", "s", "--provider", "p", "--reason", "-x", "--robot",
])
case("rarew_cren_cli_two_errs", ONE, [
    "capacity", "renew", "--status", "s", "--group", "g", "--reason", "-x", "--robot", "--robot",
])

# ---- S55.6: `capacity revoke --group --reason --robot`
case("rarew_crev_group_text", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops",
])
case("rarew_crev_group_json", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--json",
])
case("rarew_crev_group_quiet", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "-q",
])
case("rarew_crev_group_env_toon", _S35_ACTIVE_GROUP, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done",
])
case("rarew_crev_group_default_toon", _S35_ACTIVE_GROUP, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done",
])
case("rarew_crev_group_reason_text", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done",
])
case("rarew_crev_group_robot", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--robot",
])
case("rarew_crev_group_reason_robot", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done", "--robot",
])
case("rarew_crev_status_reason_robot", _S35_ACTIVE_STATUS, [
    "@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "finished", "--robot",
])
case("rarew_crev_group_upper_nopol", _S35_ACTIVE_GROUP_NOPOL, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "WIP", "--provider", "intruder", "--reason", "no policy needed", "--robot",
])
case("rarew_crev_group_blank_prov", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "", "--reason", "done", "--robot",
])
case("rarew_crev_group_ws_prov_reason", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "   ", "--reason", "   ", "--robot",
])
case("rarew_crev_group_ws_upper_actor", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "A-1", "--group", "  WIP  ", "--provider", "  OPS  ", "--reason=-dash", "--actor", "carol", "--robot",
])
case("rarew_crev_group_reason_unicode", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "caf\u00e9 \u2713", "--robot",
])
case("rarew_crev_group_ctrl_prov_text", _S35_CTRL_PROV_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "any", "--reason", "sanitized",
])
case("rarew_crev_group_robot_json", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done", "--json", "--robot",
])
case("rarew_crev_group_robot_quiet", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "-q", "--robot",
])
case("rarew_crev_group_robot_env_toon", _S35_ACTIVE_GROUP, [
    "@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--robot",
])
case("rarew_crev_group_robot_default_toon", _S35_ACTIVE_GROUP, [
    "@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "done", "--robot",
])
case("rarew_crev_group_robot_tty", _S35_ACTIVE_GROUP, [
    "@bundle", "@tty", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--robot",
])
case("rarew_crev_group_tty_nocolor", _S35_ACTIVE_GROUP, [
    "@bundle", "@tty", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "nc", "--no-color",
])
case("rarew_crev_group_tty_env_nocolor", _S35_ACTIVE_GROUP, [
    "@bundle", "@tty", "@NO_COLOR=1", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "enc",
])
case("rarew_crev_group_tty_dumb", _S35_ACTIVE_GROUP, [
    "@bundle", "@tty", "@TERM=dumb", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "dumb",
])
case("rarew_crev_group_tty", _S35_ACTIVE_GROUP, [
    "@bundle", "@tty", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops",
])
case("rarew_crev_group_err_ended", _S35_ENDED_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "again", "--robot",
])
case("rarew_crev_group_err_expired", _S35_EXPIRED_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "too late", "--robot",
])
case("rarew_crev_group_err_missing", _S35_CAP_POL_ONLY, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "none", "--robot",
])
case("rarew_crev_group_err_wrong_kind", _S35_STATUS_NAMED_WIP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "wrong", "--robot",
])
case("rarew_crev_group_err_nodb", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--no-db", "--robot",
])
case("rarew_crev_err_nocap", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-1", "--provider", "ops", "--reason", "r", "--robot",
])
case("rarew_crev_group_err_missing_issue", _S35_ACTIVE_GROUP, [
    "@bundle", "capacity", "revoke", "a-9", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot",
])
case("rarew_crev_group_err_no_tracker", _S35_NO_BEADS, [
    "@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot",
])
case("rarew_crev_cli_conflict", ONE, [
    "capacity", "revoke", "a-1", "--status", "s", "--group", "g", "--provider", "p", "--reason", "r", "--robot",
])
case("rarew_crev_cli_dup_group", ONE, [
    "capacity", "revoke", "a-1", "--group", "a", "--group", "b", "--provider", "p", "--json",
])
case("rarew_crev_cli_dup_reason", ONE, [
    "capacity", "revoke", "a-1", "--group", "g", "--provider", "p", "--reason", "a", "--reason", "b", "--json",
])
case("rarew_crev_cli_dup_robot", ONE, [
    "capacity", "revoke", "a-1", "--group", "g", "--provider", "p", "--robot", "--robot",
])
case("rarew_crev_cli_noval_group", ONE, [
    "capacity", "revoke", "a-1", "--group",
])
case("rarew_crev_cli_dash_group", ONE, [
    "capacity", "revoke", "a-1", "--group", "-x", "--provider", "p", "--robot",
])
case("rarew_crev_cli_dash_reason", ONE, [
    "capacity", "revoke", "a-1", "--group", "g", "--provider", "p", "--reason", "-x", "--robot",
])
case("rarew_crev_cli_two_errs", ONE, [
    "capacity", "revoke", "--status", "s", "--group", "g", "--reason", "-x", "--robot", "--robot",
])
