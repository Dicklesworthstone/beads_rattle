# Round 3 probe: subsec formatting, unicode-width verification, uppercase id, actor edge cases, stored DBs.
FRESH = "2026-09-21T13:00:00Z"

# 1. Subsec formatting in evidence_summary and agent.last_active_ts
SUBSEC = jsonl(
    issue("a-1", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1Z"),
    issue("a-2", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1234Z"),
    issue("a-3", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1234567Z"),
)
case("p3_coord_subsec", SUBSEC, ["coordination", "status", "--json"])

# 2. unicode-width 0.2.2 checks on common non-ASCII chars in >72-byte titles
UWIDTH = jsonl(
    issue("a-1", status="in_progress", assignee="u", updated_at=FRESH, title="—" * 72),
    issue("a-2", status="in_progress", assignee="u", updated_at=FRESH, title="—" * 73),
    issue("a-3", status="in_progress", assignee="u", updated_at=FRESH, title="→" * 72),
    issue("a-4", status="in_progress", assignee="u", updated_at=FRESH, title="→" * 73),
    issue("a-5", status="in_progress", assignee="u", updated_at=FRESH, title="✓" * 72),
    issue("a-6", status="in_progress", assignee="u", updated_at=FRESH, title="✓" * 73),
    issue("a-7", status="in_progress", assignee="u", updated_at=FRESH, title="…" * 72),
    issue("a-8", status="in_progress", assignee="u", updated_at=FRESH, title="…" * 73),
    issue("a-9", status="in_progress", assignee="u", updated_at=FRESH, title="’" * 72),
    issue("a-10", status="in_progress", assignee="u", updated_at=FRESH, title="😀" * 36),
    issue("a-11", status="in_progress", assignee="u", updated_at=FRESH, title="😀" * 37),
)
case("p3_coord_uwidth", UWIDTH, ["coordination", "status"])

# 3. coordination status and scheduler on stored DBs
case("p3_coord_dirty", stored("dirty", ONE), ["@bundle", "coordination", "status", "--json"])
case("p3_sched_dirty", stored("dirty", ONE), ["@bundle", "scheduler", "--json"])

# 4. audit log & capacity exemptions with uppercase id
case("p3_alog_upper", ONE, ["audit", "log", "A-1", "--json"])
case("p3_cap_upper", ONE, ["capacity", "exemptions", "A-1", "--json"])

# 5. audit record actor edge cases & extra fields
case("p3_arec_blank_actor", ONE, ["@BD_ACTOR=   ", "@stdin={\"id\":\"int-1\",\"kind\":\"llm_call\",\"actor\":\"from-stdin\"}", "audit", "record", "--stdin", "--json"])
case("p3_arec_all_fields", ONE, ["@stdin={\"id\":\"int-1\",\"kind\":\"tool_call\",\"issue_id\":\"a-1\",\"model\":\"m\",\"prompt\":\"p\",\"response\":\"r\",\"error\":\"e\",\"tool_name\":\"t\",\"exit_code\":-1,\"parent_id\":\"int-0\",\"label\":\"ok\",\"reason\":\"why\",\"extra\":{\"k\":[1,true,null,\"s\"]}}", "audit", "record", "--stdin", "--json"])
case("p3_arec_extra_null", ONE, ["@stdin={\"id\":\"int-1\",\"kind\":\"llm_call\",\"extra\":null,\"issue_id\":null,\"exit_code\":null}", "audit", "record", "--stdin", "--json"])
case("p3_arec_unknown_field", ONE, ["@stdin={\"id\":\"int-1\",\"kind\":\"llm_call\",\"unknown_key\":123}", "audit", "record", "--stdin", "--json"])
case("p3_arec_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "@stdin={\"id\":\"int-1\",\"kind\":\"llm_call\"}", "audit", "record", "--stdin"])
case("p3_arec_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "@stdin={\"id\":\"int-1\",\"kind\":\"llm_call\"}", "audit", "record", "--stdin"])

# 6. audit coordination edge cases
case("p3_acoord_bad_claim", ONE, ["@stdin={\"claims\":[{\"issue\":{\"id\":\"a-1\"},\"assessment\":{\"classification\":\"fresh\"}}]}", "audit", "coordination", "--stdin", "--json"])
case("p3_acoord_array_empty", ONE, ["@stdin=[]", "audit", "coordination", "--stdin", "--json"])
case("p3_acoord_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "@stdin={\"claims\":[]}", "audit", "coordination", "--stdin"])
case("p3_acoord_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "@stdin={\"claims\":[]}", "audit", "coordination", "--stdin"])

# 7. audit label edge cases (blank label, missing label, symlink interactions.jsonl)
case("p3_alabel_no_label", ONE, ["audit", "label", "int-1", "--json"])
case("p3_alabel_blank_label", ONE, ["audit", "label", "int-1", "--label", "   ", "--json"])
case("p3_alabel_blank_id", ONE, ["audit", "label", "   ", "--label", "good", "--json"])
case("p3_alabel_no_file", ONE, ["audit", "label", "int-1", "--label", "good", "--json"])

# 8. capacity exempt/renew/revoke with --expires edge cases (no policy)
case("p3_cap_exempt_exp_date", ONE, ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "2026-10-01", "--json"])
case("p3_cap_exempt_exp_kw", ONE, ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "tomorrow", "--json"])
case("p3_cap_exempt_exp_empty", ONE, ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "   ", "--json"])
case("p3_cap_renew_bad_exp", ONE, ["capacity", "renew", "a-1", "--status", "in_progress", "--provider", "operator", "--expires", "bogus", "--json"])
case("p3_cap_exempt_policy_no_flag", bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, in_progress, closed]\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--provider", "operator", "--reason", "r", "--json"])

# 9. Check two-error precedence for coordination status
case("p3_coord_two_err_bad_file_bad_res", ONE + "{\n", ["coordination", "status", "--reservations", "missing.json", "--json"])
case("p3_coord_two_err_bad_res_bad_agents", ONE, ["coordination", "status", "--reservations", "missing_r.json", "--agents", "missing_a.json", "--json"])
case("p3_coord_two_err_toon_bad_res", ONE, ["coordination", "status", "--format", "toon", "--reservations", "missing.json"])
case("p3_coord_two_err_bad_res_no_tracker", bundle(root={"r.json": "[]"}), ["@bundle", "coordination", "status", "--reservations", "missing.json", "--json"])
case("p3_sched_two_err_neg_toon", ONE, ["scheduler", "--stale-claim-hours=-1", "--format", "toon"])
case("p3_sched_two_err_neg_q", ONE, ["scheduler", "--stale-claim-hours=-1", "-q"])
