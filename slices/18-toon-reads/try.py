P_G = jsonl(
    issue("a-1", title="Root", priority=1, labels=["x"], dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="Child", priority=2, status="open"),
    issue("a-3", title="007abc", priority=2, prerequisites="pre", agent_context="ctx", status="in_progress", assignee="bob"),
)
P_TOUCHED = bundle(**{"issues.jsonl": P_G, "last-touched": "a-1\nother\n"})
P_EDGES = '{"issue_id":"a-2","depends_on_id":"a-3","type":"blocks"}\n'
P_IMP = bundle(**{"issues.jsonl": P_G, "edges.jsonl": P_EDGES})

case("p_show_noid_ftoon", P_TOUCHED, ["@bundle", "show", "--format", "toon", "--stats"])
case("p_show_noid_envtoon", P_TOUCHED, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "show"])
case("p_depimp_envtoon", P_IMP, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("p_depimp_tty_envtoon", P_IMP, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("p_depimp_tdf_toon", P_IMP, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("p_depimp_envtoon_q", P_IMP, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "-q", "--no-db"])
