# Step 2 (round 4b): defer --until bounds and delete text/parent-child/hard-2node
CHAIN_PC = jsonl(
    issue("a-1"),
    issue("a-2", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", dependencies=[dep("a-3", "a-2", kind="blocks")]),
    issue("a-4", dependencies=[dep("a-4", "a-1", kind="conditional-blocks")]),
    issue("a-5", dependencies=[dep("a-5", "a-1", kind="waits-for")]),
    issue("a-6", dependencies=[dep("a-6", "a-1", kind="related")]),
)
LINK2 = jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]))
LINK3 = jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]), issue("a-3", dependencies=[dep("a-3", "a-2")]))

# 4. defer --until corner cases
case("r4_def_until_off_sec", ONE, ["defer", "a-1", "--until", "2027-01-01T00:00:00+02:00:00", "--json"])
case("r4_def_until_off_sec1", ONE, ["defer", "a-1", "--until", "2027-01-01T00:00:00+02:00:01", "--json"])
case("r4_def_until_y0000", ONE, ["defer", "a-1", "--until", "0000-01-01", "--json"])
case("r4_def_until_y9999", ONE, ["defer", "a-1", "--until", "9999-12-31T23:59:59Z", "--json"])
case("r4_def_until_y10000", ONE, ["defer", "a-1", "--until", "+3000000d", "--json"])
case("r4_def_until_neg_y", ONE, ["defer", "a-1", "--until=-1000000d", "--json"])
case("r4_def_until_today_frac", ONE, ["@clock=1790000000.123456789", "defer", "a-1", "--until", "today", "--json"])
case("r4_def_until_rel_frac", ONE, ["@clock=1790000000.123456789", "defer", "a-1", "--until", "+2h", "--json"])
case("r4_def_until_bad_nodb", ONE, ["defer", "a-1", "--until", "bogus", "--no-db", "--json"])
case("r4_def_skip_blank_tc", jsonl(issue("a-1", status="closed", closed_at=T)), ["defer", "a-1", "--transition-comment", "   ", "--json"])
case("r4_undef_mix_tc", jsonl(issue("a-1", defer_until="2027-01-01T00:00:00Z"), issue("a-2", status="deferred")),
     ["undefer", "a-1", "a-2", "--transition-comment", "back", "--json"])
case("r4_def_t_escapes", jsonl(issue("a-1", title="a\tb\nc\x1b[1m\x7f\u00e9")), ["defer", "a-1"])

# 5. delete parent-child direction, text outputs, --hard 2-node vs 3-node text
case("r4_del_pc_parent", CHAIN_PC, ["delete", "a-1", "--json"])
case("r4_del_pc_child", CHAIN_PC, ["delete", "a-2", "--json"])
case("r4_del_prev_direct_text", LINK2, ["delete", "a-1"])
case("r4_del_prev_trans_text", LINK3, ["delete", "a-1"])
case("r4_del_dry_text", LINK3, ["delete", "a-3", "--dry-run"])
case("r4_del_dry_casc_text", LINK3, ["delete", "a-1", "--cascade", "--dry-run"])
case("r4_del_dry_force_text", LINK3, ["delete", "a-1", "--force", "--dry-run"])
case("r4_del_soft_force_text", LINK3, ["delete", "a-1", "--force"])
case("r4_del_hard_2node_0", LINK2, ["delete", "a-1", "--cascade", "--hard", "--json"])
case("r4_del_hard_2node_1", LINK2, ["delete", "a-1", "--cascade", "--hard", "--json"])
case("r4_del_hard_3node_text", LINK3, ["delete", "a-1", "--cascade", "--hard"])
case("r4_del_purge_2_text", jsonl(issue("a-1", status="tombstone", closed_at=T), issue("a-2", status="tombstone", closed_at=T)), ["delete", "--hard"])
case("r4_del_purge_2_dry_text", jsonl(issue("a-1", status="tombstone", closed_at=T), issue("a-2", status="tombstone", closed_at=T)), ["delete", "--hard", "--dry-run"])
case("r4_del_hard_text_labels", jsonl(issue("a-1", labels=["x", "y"]), issue("a-2", dependencies=[dep("a-2", "a-1")])), ["delete", "a-1", "--force", "--hard"])
case("r4_del_title_esc_dry", jsonl(issue("a-1", title="x\ty\x1b[1m\nz")), ["delete", "a-1", "--dry-run"])
case("r4_del_title_esc_done", jsonl(issue("a-1", title="x\ty\x1b[1m\nz")), ["delete", "a-1"])
