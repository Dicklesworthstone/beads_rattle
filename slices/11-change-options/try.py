PAIR = jsonl(issue("a-1"), issue("a-2"))
TRIO = jsonl(issue("a-1"), issue("a-2"), issue("a-3"))
BURIED = {"status": "tombstone", "closed_at": T, "deleted_at": T}

# 1. Parent + other update edge cases
case("q4_par_tomb_title", jsonl(issue("a-1"), issue("a-2", **BURIED)), ["update", "a-1", "--title", "New", "--parent", "a-2", "--json"])
case("q4_par_cycle_blocks", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["update", "a-1", "--parent", "a-2", "--json"])
case("q4_par_cycle_waits", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "waits-for")]), issue("a-2")), ["update", "a-1", "--parent", "a-2", "--json"])
case("q4_par_cycle_related", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "related")]), issue("a-2")), ["update", "a-1", "--parent", "a-2", "--json"])
case("q4_par_cycle_same", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-2", "blocks")]), issue("a-2")), ["update", "a-1", "--parent", "a-2", "--json"])
case("q4_par_multi_half_noop", jsonl(issue("a-1", dependencies=[dep("a-1", "a-3", "parent-child")]), issue("a-2"), issue("a-3")), ["update", "a-1", "a-2", "--parent", "a-3", "--json"])
case("q4_par_dup_title", PAIR, ["update", "a-1", "a-1", "--title", "New", "--parent", "a-2", "--json"])
case("q4_par_dup_clear", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2")), ["update", "a-1", "a-1", "--parent", "", "--json"])
case("q4_par_ws", PAIR, ["update", "a-1", "--parent", "   ", "--json"])
case("q4_par_clear_human", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2")), ["update", "a-1", "--parent", ""])
case("q4_par_set_human", PAIR, ["update", "a-1", "--parent", "a-2"])
case("q4_par_reparent_old_cycle", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2"), issue("a-3", dependencies=[dep("a-3", "a-2")])), ["update", "a-1", "--parent", "a-3", "--json"])

# 2. Other update fields in human output & guard
case("q4_upd_fields_human", jsonl(issue("a-1", due_at=T, defer_until=T, estimated_minutes=10, external_ref="old", source_repo="r1", agent_context='{"old":"value_that_is_very_long_indeed"}')),
     ["update", "a-1", "--due", "+1d", "--defer", "+2d", "--estimate", "20", "--external-ref", "new", "--source-repo", "r2", "--source-repo-path", "/tmp/p", "--agent-context", '{"a":1}', "--force"])
case("q4_upd_ext_tomb", jsonl(issue("a-1"), issue("a-2", external_ref="x-1", **BURIED)), ["update", "a-1", "--external-ref", "x-1", "--json"])
case("q4_upd_ctx_guard_shrink", jsonl(issue("a-1", agent_context='{"long_key":"long_value_1234567890"}')), ["update", "a-1", "--agent-context", '{"a":1}', "--json"])
case("q4_upd_ctx_guard_clear", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "", "--json"])
case("q4_upd_ctx_guard_blank", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "   ", "--json"])
case("q4_upd_ctx_guard_force", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", "", "--force", "--json"])
case("q4_upd_ctx_same_norm", jsonl(issue("a-1", agent_context='{"a":1}')), ["update", "a-1", "--agent-context", '  { "a" : 1 }  ', "--json"])
case("q4_upd_ctx_empty_yaml", configured("", **{"e.yaml": "   \n"}), ["@bundle", "update", "a-1", "--agent-context", "@.beads/e.yaml", "--json"])
case("q4_upd_ctx_empty_json", configured("", **{"e.json": "   \n"}), ["@bundle", "update", "a-1", "--agent-context", "@.beads/e.json", "--json"])
case("q4_upd_type_ws", ONE, ["update", "a-1", "--type", "   "])

# 3. Create dry-run & ephemeral edge cases
case("q4_dry_all_json", PAIR, ["create", "Full", "-d", "Desc", "-t", "BUG", "-p", "1", "-s", "closed", "-a", "bob", "--owner", "alice", "-e", "30",
     "--due", "2027-01-01", "--defer", "+2h", "--external-ref", "x-1", "--ephemeral", "--acceptance-criteria", "- [ ] ok", "--prerequisites", "pre",
     "--agent-context", '{"k":1}', "-l", "z,a,z", "--parent", "a-1", "--deps", "a-2,related:a-1", "--json", "--dry-run"])
case("q4_dry_tomb", ONE, ["create", "Dead", "--status", "tombstone", "--dry-run", "--json"])
case("q4_dry_wisp", ONE, ["create", "Ghost", "--slug", "wisp", "--dry-run", "--json"])
case("q4_dry_blank_ref", ONE, ["create", "Blank", "--external-ref", "   ", "--dry-run", "--json"])
case("q4_dry_noflush", ONE, ["create", "Dry", "--dry-run", "--no-auto-flush", "--json"])
case("q4_eph_noflush", ONE, ["create", "Eph", "--ephemeral", "--no-auto-flush", "--json"])
case("q4_create_ctx_empty_yaml", configured("", **{"e.yaml": "   \n"}), ["@bundle", "create", "New", "--agent-context", "@.beads/e.yaml", "--json"])

# 4. Create --file with CLI options & edge cases
case("q4_f_cli_opts", configured("", **{"f.md": "## Imported\n"}),
     ["@bundle", "create", "-f", ".beads/f.md", "-t", "bug", "-p", "1", "-a", "bob", "--owner", "alice", "-e", "30",
      "--due", "+2h", "--defer", "+1d", "-s", "closed", "--prerequisites", "pre", "-l", "c1", "--deps", "a-1", "--agent-context", '{"k":1}', "--json"])
case("q4_f_forward_parent_dry", configured("", **{"f.md": "## Child\n### Parent\nParent\n### Dependencies\nParent\n## Parent\n"}),
     ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--json"])
case("q4_f_back_parent_dry", configured("", **{"f.md": "## Parent\n## Child\n### Parent\nParent\n### Dependencies\nParent\n"}),
     ["@bundle", "create", "-f", ".beads/f.md", "--dry-run", "--json"])
case("q4_f_crlf", configured("", **{"f.md": "## One\r\nFirst line\r\nSecond line\r\n### Design\r\nD1\r\nD2\r\n"}),
     ["@bundle", "create", "-f", ".beads/f.md", "--json"])
case("q4_f_tomb", configured("", **{"f.md": "## Dead\n"}), ["@bundle", "create", "-f", ".beads/f.md", "--status", "tombstone", "--json"])
case("q4_f_tomb_dry", configured("", **{"f.md": "## Dead\n"}), ["@bundle", "create", "-f", ".beads/f.md", "--status", "tombstone", "--dry-run", "--json"])
case("q4_f_dup_parent", configured("", **{"f.md": "## P\n## P\n## C\n### Parent\nP\n"}), ["@bundle", "create", "-f", ".beads/f.md", "--json"])

# 5. Flexible timestamp edge cases
case("q4_due_p0m", ONE, ["update", "a-1", "--due", "+0m", "--json"])
case("q4_due_m0h", ONE, ["update", "a-1", "--due=-0h", "--json"])
case("q4_due_bad_leap", ONE, ["update", "a-1", "--due", "2027-02-29", "--json"])
case("q4_due_good_leap", ONE, ["update", "a-1", "--due", "2028-02-29", "--json"])
case("q4_due_upper_h", ONE, ["update", "a-1", "--due", "+1H", "--json"])
case("q4_due_off_00", ONE, ["update", "a-1", "--due", "2027-01-01T12:00:00+02:00:00", "--json"])
case("q4_due_off_01", ONE, ["update", "a-1", "--due", "2027-01-01T12:00:00+02:00:01", "--json"])
case("q4_due_1digit", ONE, ["update", "a-1", "--due", "2027-1-5", "--json"])
case("q4_due_frac_rel", ONE, ["@clock=1790000000.123456789", "update", "a-1", "--due", "+1h", "--json"])
case("q4_due_frac_today", ONE, ["@clock=1790000000.123456789", "update", "a-1", "--due", "today", "--json"])
