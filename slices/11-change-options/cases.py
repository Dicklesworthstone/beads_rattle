# S31: the remaining options of `update` and `create`.
A_PAIR = jsonl(issue("a-1"), issue("a-2"))
A_TRIO = jsonl(issue("a-1"), issue("a-2"), issue("a-3"))
A_BURIED = {"status": "tombstone", "closed_at": T, "deleted_at": T}
A_CLOSED = {"status": "closed", "closed_at": T}
A_CHILD = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2"))
A_FRAC = "@clock=1790000000.123456789"


def a_file(md, issues_text=ONE, **more):
    return bundle(**{"issues.jsonl": issues_text, "f.md": md, **more})


# ---- S31.1: flexible timestamps (--due, --defer on update and create)
for name, val in (
    ("rfc_z", "2027-01-01T12:30:45Z"),
    ("rfc_lower_z", "2027-01-01t12:30:45z"),
    ("rfc_space", "2027-01-01 12:30:45Z"),
    ("rfc_offset_plus", "2027-01-01T12:00:00+05:30"),
    ("rfc_offset_minus", "2027-01-01T01:00:00-04:00"),
    ("rfc_offset_sec00", "2027-01-01T12:00:00+02:00:00"),
    ("rfc_frac", "2027-01-01T12:30:45.125Z"),
    ("rfc_pre1970", "1969-12-31T23:59:59.5Z"),
    ("rfc_trimmed", "  2027-01-01T12:00:00Z  "),
    ("date_plain", "2027-01-15"),
    ("date_1digit", "2027-1-5"),
    ("date_leap", "2028-02-29"),
    ("date_year0", "0000-01-01"),
    ("date_year9999", "9999-12-31"),
    ("rel_min", "+30m"),
    ("rel_hour", "+2h"),
    ("rel_day", "+3d"),
    ("rel_week", "+2w"),
    ("rel_zero_p", "+0m"),
    ("kw_today", "today"),
    ("kw_today_upper", "TODAY"),
    ("kw_yesterday", "yesterday"),
    ("kw_tomorrow", "tomorrow"),
    ("kw_next_week", "next-week"),
    ("kw_nextweek", "nextweek"),
    ("kw_next_week_upper", "NEXT-WEEK"),
):
    case(f"altered_due_{name}", ONE, ["update", "a-1", "--due", val, "--json"])

case("altered_due_rel_neg", ONE, ["update", "a-1", "--due=-7d", "--json"])
case("altered_due_rel_neg0", ONE, ["update", "a-1", "--due=-0h", "--json"])
case("altered_due_rel_frac_clock", ONE, [A_FRAC, "update", "a-1", "--due", "+1h", "--json"])
case("altered_due_kw_frac_clock", ONE, [A_FRAC, "update", "a-1", "--due", "today", "--json"])
case("altered_due_no_db", ONE, ["update", "a-1", "--due", "+1d", "--no-db", "--json"])
case("altered_due_human", ONE, ["update", "a-1", "--due", "+1d"])
case("altered_due_clear", jsonl(issue("a-1", due_at=T)), ["update", "a-1", "--due", "", "--json"])
case("altered_due_clear_unset", ONE, ["update", "a-1", "--due", "", "--json"])
case("altered_defer_set", ONE, ["update", "a-1", "--defer", "tomorrow", "--json"])
case("altered_defer_clear", jsonl(issue("a-1", defer_until=T)), ["update", "a-1", "--defer", "", "--json"])
case("altered_defer_clear_claim_fail", jsonl(issue("a-1", defer_until="2027-01-01T00:00:00Z")),
     ["update", "a-1", "--defer", "", "--claim", "--json"])

for name, val in (
    ("blank", "   "),
    ("bad_word", "notadate"),
    ("bad_leap", "2027-02-29"),
    ("bad_month", "2027-13-01"),
    ("bad_offset_sec", "2027-01-01T12:00:00+02:00:01"),
    ("bad_rel_upper", "+1H"),
    ("bad_rel_nosign", "2h"),
    ("bad_rel_doublesign", "++1h"),
    ("bad_rel_overflow", "+9999999999999d"),
    ("bad_rel_past9999", "+3000000d"),
):
    case(f"altered_due_fail_{name}", ONE, ["update", "a-1", "--due", val, "--json"])
case("altered_due_fail_bad_rel_pre0000", ONE, ["update", "a-1", "--due=-800000d", "--json"])
case("altered_defer_fail_blank", ONE, ["update", "a-1", "--defer", "   ", "--json"])
case("altered_due_neg_clap", ONE, ["update", "a-1", "--due", "-7d", "--json"])

case("altered_create_due_rel", ONE, ["create", "New", "--due", "+2h", "--json"])
case("altered_create_due_neg", ONE, ["create", "New", "--due=-1d", "--json"])
case("altered_create_due_empty", ONE, ["create", "New", "--due", "", "--json"])
case("altered_create_due_blank", ONE, ["create", "New", "--due", "   ", "--json"])
case("altered_create_defer_kw", ONE, ["create", "New", "--defer", "next-week", "--json"])
case("altered_create_defer_blank", ONE, ["create", "New", "--defer", "   ", "--json"])
case("altered_create_due_human", ONE, ["create", "New", "--due", "tomorrow"])

# ---- S31.2: update --type / -t
case("altered_upd_type_upper", ONE, ["update", "a-1", "--type", "BUG", "--json"])
case("altered_upd_type_short_human", ONE, ["update", "a-1", "-t", "Feature"])
case("altered_upd_type_same_human", ONE, ["update", "a-1", "--type", "task"])
case("altered_upd_type_custom_space", ONE, ["update", "a-1", "--type", "my bug"])
case("altered_upd_type_empty", ONE, ["update", "a-1", "--type", ""])
case("altered_upd_type_ws", ONE, ["update", "a-1", "--type", "   "])
case("altered_upd_type_ctrl", ONE, ["update", "a-1", "--type", "a\tb"])
case("altered_upd_type_len50", ONE, ["update", "a-1", "--type", "x" * 50, "--json"])
case("altered_upd_type_len51", ONE, ["update", "a-1", "--type", "x" * 51, "--json"])
case("altered_upd_type_non_ascii", ONE, ["update", "a-1", "--type", "café", "--json"])
case("altered_upd_type_diff_order", ONE,
     ["update", "a-1", "--status", "in_progress", "-p", "1", "-t", "bug", "--assignee", "bob", "--owner", "alice"])
case("altered_upd_type_no_db", ONE, ["update", "a-1", "-t", "epic", "--no-db", "--json"])

# ---- S31.3: update --estimate
case("altered_upd_est_zero", ONE, ["update", "a-1", "--estimate", "0", "--json"])
case("altered_upd_est_plus", ONE, ["update", "a-1", "--estimate", "+30", "--json"])
case("altered_upd_est_neg0", ONE, ["update", "a-1", "--estimate=-0", "--json"])
case("altered_upd_est_max", ONE, ["update", "a-1", "--estimate", "525960", "--json"])
case("altered_upd_est_over", ONE, ["update", "a-1", "--estimate", "525961", "--json"])
case("altered_upd_est_neg", ONE, ["update", "a-1", "--estimate=-1", "--json"])
case("altered_upd_est_neg_clap", ONE, ["update", "a-1", "--estimate", "-1", "--json"])
case("altered_upd_est_same", jsonl(issue("a-1", estimated_minutes=30)), ["update", "a-1", "--estimate", "30", "--json"])
case("altered_upd_est_human", ONE, ["update", "a-1", "--estimate", "45"])
case("altered_upd_est_no_db", ONE, ["update", "a-1", "--estimate", "15", "--no-db", "--json"])

# ---- S31.4: update --parent
case("altered_upd_parent_set_human", A_PAIR, ["update", "a-1", "--parent", "a-2"])
case("altered_upd_parent_trim_case", A_PAIR, ["update", "a-1", "--parent", " A-2 ", "--json"])
case("altered_upd_parent_dotted", jsonl(issue("a-1"), issue("a-2.1")), ["update", "a-1", "--parent", "a-2.1", "--json"])
case("altered_upd_parent_closed", jsonl(issue("a-1"), issue("a-2", **A_CLOSED)), ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_no_db", A_PAIR, ["update", "a-1", "--parent", "a-2", "--no-db", "--json"])
case("altered_upd_parent_replace", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2"), issue("a-3")),
     ["update", "a-1", "--parent", "a-3", "--json"])
case("altered_upd_parent_two_same",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-3", "parent-child")]), issue("a-2"), issue("a-3")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_clear", A_CHILD, ["update", "a-1", "--parent", "", "--json"])
case("altered_upd_parent_clear_human", A_CHILD, ["update", "a-1", "--parent", ""])
case("altered_upd_parent_noop_set", A_CHILD, ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_noop_set_human", A_CHILD, ["update", "a-1", "--parent", "a-2"])
case("altered_upd_parent_noop_set_nodb", A_CHILD, ["update", "a-1", "--parent", "a-2", "--no-db", "--json"])
case("altered_upd_parent_noop_clear", A_PAIR, ["update", "a-1", "--parent", "", "--json"])
case("altered_upd_parent_noop_with_title", A_CHILD, ["update", "a-1", "--parent", "a-2", "--title", "New", "--json"])
case("altered_upd_parent_multi_half_noop",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-3", "parent-child")]), issue("a-2"), issue("a-3")),
     ["update", "a-1", "a-2", "--parent", "a-3", "--json"])
case("altered_upd_parent_dup_id", A_PAIR, ["update", "a-1", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_dup_id_clear", A_CHILD, ["update", "a-1", "a-1", "--parent", "", "--json"])
case("altered_upd_parent_dup_id_with_title", A_PAIR, ["update", "a-1", "a-1", "--title", "New", "--parent", "a-2", "--json"])
case("altered_upd_parent_future_created", jsonl(issue("a-1", created_at="2027-01-01T00:00:00Z", updated_at="2027-01-01T00:00:00Z"), issue("a-2")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_self", A_PAIR, ["update", "a-1", "--parent", "a-1", "--json"])
case("altered_upd_parent_missing", A_PAIR, ["update", "a-1", "--parent", "a-9", "--json"])
case("altered_upd_parent_ws", A_PAIR, ["update", "a-1", "--parent", "   ", "--json"])
case("altered_upd_parent_tomb", jsonl(issue("a-1"), issue("a-2", **A_BURIED)), ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_tomb_with_title", jsonl(issue("a-1"), issue("a-2", **A_BURIED)),
     ["update", "a-1", "--title", "New", "--parent", "a-2", "--json"])
case("altered_upd_parent_wisp", jsonl(issue("a-1"), issue("a-wisp-1")), ["update", "a-1", "--parent", "a-wisp-1", "--json"])
case("altered_upd_parent_partial", A_PAIR, ["update", "a-1", "--parent", "2", "--json"])
case("altered_upd_parent_cycle_blocks", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_cycle_waits", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "waits-for")]), issue("a-2")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_cycle_chain",
     jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]), issue("a-3", dependencies=[dep("a-3", "a-2", "parent-child")])),
     ["update", "a-1", "--parent", "a-3", "--json"])
case("altered_upd_parent_cycle_same",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-2", "blocks")]), issue("a-2")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_related_ok", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "related")]), issue("a-2")),
     ["update", "a-1", "--parent", "a-2", "--json"])
case("altered_upd_parent_parallel_ok", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")])),
     ["update", "a-1", "--parent", "a-2", "--claim", "--json"])

# ---- S31.5: update --external-ref, --source-repo, --source-repo-path
case("altered_upd_ext_clear", jsonl(issue("a-1", external_ref="x-1")), ["update", "a-1", "--external-ref", "", "--json"])
case("altered_upd_ext_clear_multi", jsonl(issue("a-1", external_ref="x-1"), issue("a-2", external_ref="x-2")),
     ["update", "a-1", "a-2", "--external-ref", "", "--json"])
case("altered_upd_ext_same_self", jsonl(issue("a-1", external_ref="x-1")), ["update", "a-1", "--external-ref", "x-1", "--json"])
case("altered_upd_ext_dup_other", jsonl(issue("a-1"), issue("a-2", external_ref="x-1")), ["update", "a-1", "--external-ref", "x-1", "--json"])
case("altered_upd_ext_dup_tomb", jsonl(issue("a-1"), issue("a-2", external_ref="x-1", **A_BURIED)),
     ["update", "a-1", "--external-ref", "x-1", "--json"])
case("altered_upd_ext_multi_fail", A_PAIR, ["update", "a-1", "a-2", "--external-ref", "x-1", "--json"])
case("altered_upd_ext_dup_id_fail", ONE, ["update", "a-1", "a-1", "--external-ref", "x-1", "--json"])
case("altered_upd_ext_ws_fail", ONE, ["update", "a-1", "--external-ref", " ", "--json"])
case("altered_upd_ext_space_fail", ONE, ["update", "a-1", "--external-ref", "a b", "--json"])
case("altered_upd_ext_len200", ONE, ["update", "a-1", "--external-ref", "x" * 200, "--json"])
case("altered_upd_ext_len201", ONE, ["update", "a-1", "--external-ref", "x" * 201, "--json"])
case("altered_upd_ext_human", ONE, ["update", "a-1", "--external-ref", "GH-42"])
case("altered_upd_ext_no_db", ONE, ["update", "a-1", "--external-ref", "GH-42", "--no-db", "--json"])

case("altered_upd_repo_clear", jsonl(issue("a-1", source_repo="r1")), ["update", "a-1", "--source-repo", "", "--json"])
case("altered_upd_repo_space_long", ONE, ["update", "a-1", "--source-repo", "my repo " + "x" * 210, "--json"])
case("altered_upd_repo_human", ONE, ["update", "a-1", "--source-repo", "r2"])
case("altered_upd_repopath_clear", ONE, ["update", "a-1", "--source-repo-path", "", "--json"])
case("altered_upd_repopath_human", ONE, ["update", "a-1", "--source-repo-path", "/some/path"])

# ---- S31.6: --agent-context (update and create)
case("altered_upd_ctx_order", ONE, ["update", "a-1", "--agent-context", ' { "z" : 1 , "a" : [ true , false , null , -42 , "hi\\n\\"q\\"" ] } ', "--json"])
case("altered_upd_ctx_dup_key", ONE, ["update", "a-1", "--agent-context", '{"a":1,"b":2,"a":3}', "--json"])
case("altered_upd_ctx_scalar_str", ONE, ["update", "a-1", "--agent-context", '"hello"', "--json"])
case("altered_upd_ctx_scalar_int", ONE, ["update", "a-1", "--agent-context", "0", "--json"])
case("altered_upd_ctx_scalar_u64", ONE, ["update", "a-1", "--agent-context", "18446744073709551615", "--json"])
case("altered_upd_ctx_scalar_i64min", ONE, ["update", "a-1", "--agent-context=-9223372036854775808", "--json"])
case("altered_upd_ctx_invalid", ONE, ["update", "a-1", "--agent-context", "{bad", "--json"])
case("altered_upd_ctx_float", ONE, ["update", "a-1", "--agent-context", "1.5", "--json"])
case("altered_upd_ctx_exp", ONE, ["update", "a-1", "--agent-context", "1e2", "--json"])
case("altered_upd_ctx_neg_zero", ONE, ["update", "a-1", "--agent-context=-0", "--json"])
case("altered_upd_ctx_clear_empty_ok", ONE, ["update", "a-1", "--agent-context", "", "--json"])
case("altered_upd_ctx_guard_clear_fail", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "", "--json"])
case("altered_upd_ctx_guard_blank_fail", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "   ", "--json"])
case("altered_upd_ctx_guard_shrink_fail", jsonl(issue("a-1", agent_context='{"long_key":"long_value_1234567890"}')),
     ["update", "a-1", "--agent-context", '{"a":1}', "--json"])
case("altered_upd_ctx_guard_force", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "", "--force", "--json"])
case("altered_upd_ctx_same_norm", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", '  { "a" : 1 }  ', "--json"])
case("altered_upd_ctx_file_json", bundle(**{"issues.jsonl": ONE, "c.json": '{\n  "k": [1, 2]\n}\n'}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/c.json", "--json"])
case("altered_upd_ctx_file_sub", bundle(root={"sub/c.json": '{"ok":true}'}, **{"issues.jsonl": ONE}),
     ["@bundle", "@in=sub", "update", "a-1", "--agent-context", "@c.json", "--json"])
case("altered_upd_ctx_file_yaml",
     bundle(**{"issues.jsonl": ONE, "c.yml": "# comment\nrules:\n  max: 5\n  ok: true\n  empty: null\n  list: [a, b]\nsteps:\n  - first\n  - second\n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/c.yml", "--json"])
case("altered_upd_ctx_file_yaml_empty", bundle(**{"issues.jsonl": ONE, "e.yaml": "   \n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/e.yaml", "--json"])
case("altered_upd_ctx_file_json_empty", bundle(**{"issues.jsonl": ONE, "e.json": "   \n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/e.json", "--json"])
case("altered_upd_ctx_file_missing", ONE, ["update", "a-1", "--agent-context", "@.beads/missing.json", "--json"])
case("altered_upd_ctx_yaml_anchor", bundle(**{"issues.jsonl": ONE, "a.yaml": "x: &a\n  k: 1\ny: *a\n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--json"])

case("altered_create_ctx_inline", ONE, ["create", "New", "--agent-context", '{"z":1,"a":"hi"}', "--json"])
case("altered_create_ctx_empty", ONE, ["create", "New", "--agent-context", "", "--json"])
case("altered_create_ctx_blank", ONE, ["create", "New", "--agent-context", "   ", "--json"])
case("altered_create_ctx_yaml", bundle(**{"issues.jsonl": ONE, "c.YAML": "policy: strict\nlimit: 3\n"}),
     ["@bundle", "create", "New", "--agent-context", "@.beads/c.YAML", "--json"])
case("altered_create_ctx_float", ONE, ["create", "New", "--agent-context", "2.5", "--json"])

# ---- S31.7: create --ephemeral
case("altered_create_eph_human", ONE, ["create", "Temp", "--ephemeral"])
case("altered_create_eph_silent", ONE, ["create", "Temp", "--ephemeral", "--silent"])
case("altered_create_eph_quiet", ONE, ["create", "Temp", "--ephemeral", "-q"])
case("altered_create_eph_empty_nodb", "", ["create", "Temp", "--ephemeral", "--no-db", "--json"])
case("altered_create_eph_with_fields", A_PAIR,
     ["create", "Temp", "--ephemeral", "--parent", "a-1", "--deps", "a-2", "-l", "b,a", "--due", "+1d", "--agent-context", '{"e":1}', "--json"])
case("altered_create_eph_ring", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")])),
     ["create", "Temp", "--ephemeral", "--parent", "a-1", "--deps", "a-2", "--json"])
case("altered_create_eph_dup_ref", jsonl(issue("a-1", external_ref="x-1")),
     ["create", "Temp", "--ephemeral", "--external-ref", "x-1", "--json"])
case("altered_create_eph_wisp_nodb", jsonl(issue("a-1"), issue("a-wisp-1")),
     ["create", "Temp", "--ephemeral", "--no-db", "--json"])
case("altered_create_eph_no_flush", ONE, ["create", "Temp", "--ephemeral", "--no-auto-flush", "--json"])

# ---- S31.8: create --dry-run
case("altered_create_dry_all_json", A_PAIR,
     ["create", "Full", "-d", "Desc", "-t", "BUG", "-p", "1", "-s", "closed", "-a", "bob", "--owner", "alice", "-e", "30",
      "--due", "2027-01-01", "--defer", "+2h", "--external-ref", "x-1", "--ephemeral", "--acceptance-criteria", "- [ ] ok",
      "--prerequisites", "pre", "--agent-context", '{"k":1}', "-l", "z,a,z", "--parent", "a-1", "--deps", "a-2,related:a-1,a-2",
      "--json", "--dry-run"])
case("altered_create_dry_tomb", ONE, ["create", "Dead", "--status", "tombstone", "--dry-run", "--json"])
case("altered_create_dry_wisp_slug", ONE, ["create", "Ghost", "--slug", "wisp", "--dry-run", "--json"])
case("altered_create_dry_ring_ok", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")])),
     ["create", "Ring", "--dry-run", "--parent", "a-1", "--deps", "a-2", "--json"])
case("altered_create_dry_dup_ref_ok", jsonl(issue("a-1", external_ref="x-1")),
     ["create", "Dup", "--dry-run", "--external-ref", "x-1", "--json"])
case("altered_create_dry_wisp_nodb", jsonl(issue("a-1"), issue("a-wisp-1")),
     ["create", "New", "--dry-run", "--no-db", "--json"])
case("altered_create_dry_no_flush", ONE, ["create", "Dry", "--dry-run", "--no-auto-flush", "--json"])
case("altered_create_dry_silent", ONE, ["create", "New", "--dry-run", "--silent"])
case("altered_create_dry_quiet", ONE, ["create", "New", "--dry-run", "-q"])
case("altered_create_dry_quiet_json", ONE, ["create", "New", "--dry-run", "-q", "--json"])
case("altered_create_dry_quiet_silent", ONE, ["create", "New", "--dry-run", "-q", "--silent"])
case("altered_create_dry_human_ctrl", A_PAIR,
     ["create", "A\tB", "--dry-run", "-t", "MY\tTYPE", "-l", "x,y", "--parent", "a-1", "--deps", "a-1,related:a-2"])
case("altered_create_dry_blank_ref", ONE, ["create", "Blank", "--external-ref", "   ", "--dry-run", "--json"])
case("altered_create_dry_tty", ONE, ["@tty", "create", "New", "--dry-run"])
case("altered_create_dry_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "New", "--dry-run"])

# ---- S31.9: create --file / -f
case("altered_create_file_conflict_title", a_file("## One\n"), ["@bundle", "create", "Title", "-f", ".beads/f.md", "--json"])
case("altered_create_file_conflict_title_flag", a_file("## One\n"), ["@bundle", "create", "--title", "Title", "-f", ".beads/f.md", "--json"])
case("altered_create_file_conflict_extref", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--external-ref", "x-1", "--json"])
case("altered_create_file_bad_ext", bundle(**{"issues.jsonl": ONE, "f.txt": "## One\n"}),
     ["@bundle", "create", "-f", ".beads/f.txt", "--json"])
case("altered_create_file_upper_ext", bundle(**{"issues.jsonl": ONE, "f.MARKDOWN": "## One\n"}),
     ["@bundle", "create", "-f", ".beads/f.MARKDOWN", "--json"])
case("altered_create_file_dotdot", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/../.beads/f.md", "--json"])
case("altered_create_file_missing", ONE, ["create", "-f", ".beads/missing.md", "--json"])
case("altered_create_file_symlink", bundle(**{"issues.jsonl": ONE, "t.md": "## One\n", "l.md": "link:t.md"}),
     ["@bundle", "create", "-f", ".beads/l.md", "--json"])
case("altered_create_file_dir", bundle(**{"issues.jsonl": ONE, "d.md/": "mode:755"}),
     ["@bundle", "create", "-f", ".beads/d.md", "--json"])
case("altered_create_file_bad_utf8", bundle(**{"issues.jsonl": ONE, "f.md": "hex:232320ff0a"}),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_sub", bundle(root={"sub/f.md": "## Sub\n"}, **{"issues.jsonl": ONE}),
     ["@bundle", "@in=sub", "create", "-f", "f.md", "--json"])
case("altered_create_file_empty_json", a_file("   \n\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_empty_human", a_file("   \n\n"), ["@bundle", "create", "-f", ".beads/f.md"])
case("altered_create_file_no_h2", a_file("### Description\nno heading\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_empty_tracker", a_file("## First\n", issues_text=""),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])

case("altered_create_file_sections",
     a_file(
         "## First \"One\"\nfirst implicit\nignored second\n### ID\ns1\n### Priority\nP1\n### Type\nBUG\n"
         "### Design\nD1\nD2\n### Acceptance\n- [ ] check\n### Assignee\nbob\n"
         "### Labels\n- [ ] l1\n* [x] l2\n+ l3, bad!lbl\n### Agent-Context\nraw text\n### Unknown\nignored\n\n"
         "## Second\nimplicit\n### Description\nexplicit\nline2\n### Parent\ns1\n"
         "### Deps\nblocks: a-1 related:a-2\n"
         "## Third\n### Deps\n- First \"One\"\n",
         issues_text=A_PAIR,
     ),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])

case("altered_create_file_forward_parent",
     a_file("## Child\n### Parent\nParent\n## Parent\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_colon_title",
     a_file("## Step 1: Init\n## Step 2\n### Dependencies\n- Step 1: Init\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_crlf",
     a_file("## One\r\nFirst\r\nSecond\r\n### Design\r\nD1\r\nD2\r\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_storage_title_dep",
     a_file("## New\n### Dependencies\n- Existing Title\n", issues_text=jsonl(issue("a-1", title="Existing Title"))),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_same_title", a_file("## Same\n## Same\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_count_164",
     a_file("## One\n## Two\n", issues_text=jsonl(*(issue(f"a-{i}") for i in range(163)))),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_cli_opts",
     a_file("## Imported\n", issues_text=A_PAIR),
     ["@bundle", "create", "-f", ".beads/f.md", "-t", "bug", "-p", "1", "-a", "bob", "--owner", "alice", "-e", "30",
      "--due", "+2h", "--defer", "+1d", "-s", "closed", "--prerequisites", "pre", "-l", "c1", "--parent", "a-1", "--deps", "a-2",
      "--agent-context", '{"k":1}', "--json"])

case("altered_create_file_human", a_file("## One\n## Two\n"), ["@bundle", "create", "-f", ".beads/f.md"])
case("altered_create_file_silent", a_file("## One\n## Two\n"), ["@bundle", "create", "-f", ".beads/f.md", "--silent"])
case("altered_create_file_quiet", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "-q"])
case("altered_create_file_quiet_json", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "-q", "--json"])
case("altered_create_file_quiet_silent", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "-q", "--silent"])
case("altered_create_file_no_db", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--no-db", "--json"])
case("altered_create_file_eph", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--ephemeral", "--json"])
case("altered_create_file_eph_nodb", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--ephemeral", "--no-db", "--json"])
case("altered_create_file_wisp_nodb", a_file("## One\n", issues_text=jsonl(issue("a-1"), issue("a-wisp-1"))),
     ["@bundle", "create", "-f", ".beads/f.md", "--no-db", "--json"])

case("altered_create_file_dry_json", a_file("## One\n## Two\n"), ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--json"])
case("altered_create_file_dry_human", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--dry-run"])
case("altered_create_file_dry_silent", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--silent"])
case("altered_create_file_dry_no_flush", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--no-auto-flush", "--json"])
case("altered_create_file_dry_forward_parent", a_file("## Child\n### Parent\nParent\n## Parent\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--json"])
case("altered_create_file_dry_back_parent", a_file("## Parent\n## Child\n### Parent\nParent\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--json"])
case("altered_create_file_tomb_dry", a_file("## Dead\n"), ["@bundle", "create", "-f", ".beads/f.md", "--status", "tombstone", "--dry-run", "--json"])

case("altered_create_file_partial_fail", a_file("## Bad\n### Priority\n9\n##   \n## Good\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_all_fail", a_file("## Bad\n### Priority\n9\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_self_dep", a_file("## A\n### ID\nx\n### Dependencies\nx\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_ambig_ref", a_file("## A\n### ID\nx\n## B\n### ID\nx\n## C\n### Dependencies\nx\n### Parent\nx\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_unres_dep", a_file("## One\n### Dependencies\nmissing-99\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
# What br says on standard error as it imports (create.rs 975-1420): in Phase 1, for each item in its order, why it isn't created
# or each label that it skips; then, but under --dry-run, Phase 2's deferred parents and then each dependency that it can't wire
for name, md, more in (
    ("self_parent", "## A\n### ID\nx\n### Parent\nx\n", []),
    ("unres_parent", "## Child\n### Parent\nBad\n## Bad\n### Priority\n9\n", []),
    ("deferred_parent_bad_prio", "## Child\n### Parent\nP\n### Priority\n9\n## P\n", []),
    ("resolve_parent_partial", "## Good\n## Child\n### Parent\nnope-9\n", []),
    ("dry_back_parent_prio", "## Parent\n## Child\n### Parent\nParent\n### Priority\n9\n", ["--dry-run"]),
    ("typed_ambig_dep", "## A\n### ID\nx\n## B\n### ID\nx\n## C\n### Dependencies\nrelated:x\n", []),
    ("typed_self_dep", "## A\n### ID\nx\n### Dependencies\nrelated:x\n", []),
    ("unknown_type_dep", "## A\n### Dependencies\nfoo:a-1\n", []),
    ("long_label", "## A\n### Labels\n" + "l" * 51 + ", ok\n", []),
    ("dry_bad_label", "## A\n### Labels\nbad!x\n", ["--dry-run"]),
    ("cli_bad_label", "## A\n## B\n", ["-l", "ok,bad!"]),
    ("ctrl_label", "## A\n### Labels\nbad\x1bx\n", []),
    ("cycle_parent", "## A\n### Parent\nB\n## B\n### Dependencies\nA\n", []),
    ("fail_then_label", "##   \n## A\n### Labels\nbad!\n## B\n### Priority\n7\n", []),
    ("phase_order", "## A\n### ID\nx\n## B\n### ID\nx\n## C\n### Parent\nx\n### Dependencies\nmissing-9, C, x\n### Labels\nno!\n", []),
    ("dry_phase_order", "## A\n### ID\nx\n## B\n### ID\nx\n## C\n### Parent\nx\n### Dependencies\nmissing-9, C, x\n### Labels\nno!\n",
     ["--dry-run"]),
):
    case(f"altered_create_file_{name}", a_file(md), ["@bundle", "create", "-f", ".beads/f.md", *more, "--json"])
case("altered_create_file_ambig_parent_human", a_file("## A\n### ID\nx\n## B\n### ID\nx\n## C\n### Parent\nx\n"),
     ["@bundle", "create", "-f", ".beads/f.md"])
case("altered_create_file_storage_dup_title_dep",
     a_file("## New\n### Dependencies\nSame\n", issues_text=jsonl(issue("a-1", title="Same"), issue("a-2", title="Same"))),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_cycle", a_file("## A\n### Dependencies\nB\n## B\n### Dependencies\nA\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_tomb", a_file("## Dead\n"), ["@bundle", "create", "-f", ".beads/f.md", "--status", "tombstone", "--json"])
case("altered_create_file_ext_dep", a_file("## A\n### Dependencies\nexternal:x:y\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_partial_parent", a_file("## Child\n### Parent\n1\n"), ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_non_ascii_ref", a_file("## Café\n## Next\n### Dependencies\n- CAFÉ\n"),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("altered_create_file_tty", a_file("## One\n"), ["@bundle", "@tty", "create", "-f", ".beads/f.md", "--dry-run"])
case("altered_create_file_toon", a_file("## One\n"), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("altered_create_file_no_flush", a_file("## One\n"), ["@bundle", "create", "-f", ".beads/f.md", "--no-auto-flush", "--json"])
