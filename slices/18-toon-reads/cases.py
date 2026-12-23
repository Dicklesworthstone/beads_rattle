# S37: TOON output for remaining reads (`dep`, `graph`, `stats`, `count`, `stale`, swarm, `query`, slice-03 options, no-ID `show`).

TR_T0 = "2026-01-01T00:00:00Z"
TR_T1 = "2026-01-02T03:04:05.5+01:00"
TR_T2 = "2026-06-01T00:00:00Z"
TR_FRESH = "2026-09-21T13:00:00Z"
TR_STALE = "2026-09-21T12:13:20Z"

TR_GRAPH = jsonl(
    issue("a-1", title="Root: true", priority=1, issue_type="bug", assignee="alice", labels=["007", "a:b"],
          description="007abc", prerequisites="prereq text", created_at=TR_T0, updated_at=TR_T0,
          dependencies=[dep("a-1", "a-2", "blocks"), dep("a-1", "a-3.1", "related")]),
    issue("a-2", title="Mid \"quoted\" \\b", priority=2, issue_type="task", assignee="bob", labels=["be"],
          notes="line1\nline2\ttab", created_at=TR_T1, updated_at=TR_T1,
          dependencies=[dep("a-2", "a-3.1", "blocks")]),
    issue("a-3.1", title="Leaf \u00e4\u65e5", priority=0, status="in_progress", assignee="alice",
          created_at=TR_T2, updated_at=TR_STALE),
    issue("a-4", title="Closed item", status="closed", closed_at=TR_T2, created_at=TR_T0, updated_at=TR_T2),
    issue("a-5", title="Tomb item", status="tombstone", deleted_at=TR_T2, closed_at=TR_T2, created_at=TR_T0, updated_at=TR_T2),
)

TR_EMPTY = ""

TR_SWARM = jsonl(
    issue("a-1", title="Claimed: a,b", status="in_progress", assignee="TopazFox", priority=1, issue_type="bug",
          labels=["z", "a"], created_at=TR_T0, updated_at=TR_STALE,
          dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="Ready \"one\"", status="open", priority=2, issue_type="task",
          created_at=TR_T0, updated_at=TR_FRESH),
    issue("a-3.1", title="Ready dotted", status="open", priority=0, issue_type="feature", assignee="alice",
          created_at=TR_T1, updated_at=TR_FRESH),
)

TR_IMP_EDGES = jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"})
TR_IMP_BASE = jsonl(issue("a-1", title="One"), issue("a-2", title="Two"))
TR_IMP_BUNDLE = bundle(**{"issues.jsonl": TR_IMP_BASE, "edges.jsonl": TR_IMP_EDGES})

# Saved-query DB patches (same clean/beads.db patches as slice 14) for query list / query run TOON tests.
_TR_QP1 = "27=02|95=02|163844=0a0a89000fed0f850ee90e550db10ba80b550b330ac30a89|166537=380a033d4773617665645f71756572793a6d697373696e675f646174657b226e616d65223a20226d64222c202266696c74657273223a207b7d7d6e090435813973617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a203330307d7d200803351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e51070425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d840606042d877173617665645f71756572793a66756c6c7b226e616d65223a202266756c6c222c20226465736372697074696f6e223a202245766572792066696c746572222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3030303030315a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d2c202261737369676e6565223a2022616c696365222c2022756e61737369676e6564223a20747275652c20226964223a205b22612d31225d2c20226c6162656c223a205b226665225d2c20226c6162656c5f616e79223a205b226265225d2c20226578636c7564655f6c6162656c223a205b22736b6970225d2c20227072696f72697479223a205b22302d31225d2c20227072696f726974795f6d696e223a20302c20227072696f726974795f6d6178223a20322c20227469746c655f636f6e7461696e73223a202274222c2022646573635f636f6e7461696e73223a202264222c20226e6f7465735f636f6e7461696e73223a20226e222c2022616c6c223a20747275652c20226c696d6974223a20352c20226f6666736574223a20312c2022736f7274223a20227469746c65222c202272657665727365223a20747275652c20226465666572726564223a20747275652c20226f766572647565223a20747275657d7d8121050439821b73617665645f71756572793a656d7074795f646573637b226e616d65223a202269676e6f7265645f696e6e65725f6e616d65222c20226465736372697074696f6e223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b2265787472615f69676e6f726564223a20312c20226c696d6974223a206e756c6c7d7d811104042d820773617665645f71756572793a6374726c7b226e616d65223a20226374726c222c20226465736372697074696f6e223a2022615c75303031625b33316d5c745c725c6e5c22625c22222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352b30323a3030222c202266696c74657273223a207b226c696d6974223a20317d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6602042b813373617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3132335a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0a0f22000ff00f710fdc0f580f3f0fc70fb20f970f820f22|171810=1c033d0173617665645f71756572793a6d697373696e675f646174650a1803350173617665645f71756572793a6261645f7072696f091803350173617665645f71756572793a6261645f6a736f6e081003250173617665645f71756572793a0714032d0173617665645f71756572793a66756c6c061a03390173617665645f71756572793a656d7074795f646573630514032d0173617665645f71756572793a6374726c0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02"
_TR_QP2 = "27=02|95=02|4100=001000000000|8018=0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|12281=000000000000000a000000001000000000|16376=00000000000000000a000000001000000000|20475=00000000000a000000001000000000|24568=0000000000000000|28676=001000000000|32739=00000000000000000000000000000000000000000000000000000000000a000000001000000000|36835=00000000000000000000000000000000000000000000000000000000000a000000001000000000|40891=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|65540=001000000000|69596=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|73692=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|77793=00000000000000000000000000000000000000000000000000000000000000|163844=0b0bd3000fed0f890eed0e900e2a0db80d390cb60c940c260bd3|166867=510b0425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d6c0a0435813573617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a20357d7d200903351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e8100080435815d73617665645f71756572793a756e61737369676e7b226e616d65223a2022756e61737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022756e61737369676e6564223a20747275657d7d7d070431815b73617665645f71756572793a61737369676e7b226e616d65223a202261737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c202261737369676e6565223a2022616c696365227d7d7006042d814573617665645f71756572793a6c696d317b226e616d65223a20226c696d31222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c20226c696d6974223a20317d7d64050429813173617665645f71756572793a6f647b226e616d65223a20226f64222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b226f766572647565223a20747275657d7d5b04042f811973617665645f71756572793a706c61696e7b226e616d65223a2022706c61696e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6202042b812b73617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0b0f16000ff00f160fdc0f720f400f270fc70f890f9e0fb10f59|171798=1003250173617665645f71756572793a0b1803350173617665645f71756572793a6261645f7072696f0a1803350173617665645f71756572793a6261645f6a736f6e091803350173617665645f71756572793a756e61737369676e081603310173617665645f71756572793a61737369676e0714032d0173617665645f71756572793a6c696d31061203290173617665645f71756572793a6f640515032f0173617665645f71756572793a706c61696e0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02|172033=0f7b000b|172045=480f370f220ef40e7b0dd80d780d590d38|175995=00000058000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|176129=0fd2000b0ef5000fe90fbb0fab0f960f780f690f4d0f380f230f130ef5|180178=0000001700000000000000000000000000000000000000"

TR_QDB_LIST = bundle(**{"issues.jsonl": ONE, "beads.db": DATABASES["clean"]["beads.db"] + "|" + _TR_QP1})
TR_QDB_RUN = bundle(**{"issues.jsonl": TR_GRAPH, "beads.db": DATABASES["clean"]["beads.db"] + "|" + _TR_QP2})
TR_SHOW_LT = bundle(**{"issues.jsonl": TR_GRAPH, "last-touched": "a-1\n"})

# ---- S37.1: dep list, dep tree, dep import, graph
case("toonr_deplist_ftoon", TR_GRAPH, ["dep", "list", "a-1", "--format", "toon"])
case("toonr_deplist_ftoon_stats", TR_GRAPH, ["dep", "list", "a-1", "--format", "toon", "--stats"])
case("toonr_deplist_ftoon_empty", TR_GRAPH, ["dep", "list", "a-3.1", "--format", "toon"])
case("toonr_deplist_ftoon_up", TR_GRAPH, ["dep", "list", "a-3.1", "--direction", "up", "--format", "toon"])
case("toonr_deplist_ftoon_tty", TR_GRAPH, ["@tty", "dep", "list", "a-1", "--format", "toon"])
case("toonr_deplist_ftoon_nodb", TR_GRAPH, ["dep", "list", "a-1", "--no-db", "--format", "toon"])
case("toonr_deplist_ftoon_missing", TR_GRAPH, ["dep", "list", "a-999", "--format", "toon"])
case("toonr_deplist_envjson_ftoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "dep", "list", "a-1", "--format", "toon"])
case("toonr_deplist_envjson_q_ftoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "dep", "list", "a-1", "-q", "--format", "toon"])
case("toonr_deplist_tdf_toon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "dep", "list", "a-1"])

case("toonr_deptree_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-1"])
case("toonr_deptree_envtoon_mermaid", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-1", "--format", "mermaid"])
case("toonr_deptree_envtoon_tty", TR_GRAPH, ["@tty", "@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-1"])
case("toonr_deptree_tdf_toon", TR_GRAPH, ["@TOON_DEFAULT_FORMAT=toon", "dep", "tree", "a-1", "--direction", "both"])
case("toonr_deptree_ftoon_is_text", TR_GRAPH, ["dep", "tree", "a-1", "--format", "toon"])
case("toonr_deptree_envjson_mermaid", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "dep", "tree", "a-1", "--format", "mermaid"])

case("toonr_graph_single_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-3.1"])
case("toonr_graph_all_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all"])
case("toonr_graph_compact_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-3.1", "--compact"])
case("toonr_graph_dot_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-3.1", "--dot"])
case("toonr_graph_all_empty_envtoon", TR_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all"])
case("toonr_graph_tty_envtoon", TR_GRAPH, ["@tty", "@BR_OUTPUT_FORMAT=toon", "graph", "--all"])
case("toonr_graph_envtoon_q", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all", "-q"])

case("toonr_depimport_envtoon", TR_IMP_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("toonr_depimport_tdf_toon", TR_IMP_BUNDLE, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("toonr_depimport_tty_envtoon", TR_IMP_BUNDLE, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--no-db"])
case("toonr_depimport_envtoon_q", TR_IMP_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "-q", "--no-db"])

# ---- S37.2: stats, status, count, stale
case("toonr_stats_ftoon_stats", TR_GRAPH, ["stats", "--format", "toon", "--stats"])
case("toonr_stats_ftoon_breakdowns", TR_GRAPH, ["stats", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--format", "toon"])
case("toonr_stats_status_ftoon", TR_GRAPH, ["status", "--format", "toon"])
case("toonr_stats_empty_ftoon", TR_EMPTY, ["stats", "--format", "toon"])
case("toonr_stats_envjson_ftoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "stats", "--format", "toon"])
case("toonr_stats_tty_ftoon", TR_GRAPH, ["@tty", "stats", "--format", "toon"])
case("toonr_stats_tdf_toon", TR_GRAPH, ["@TOON_DEFAULT_FORMAT=toon", "stats"])

case("toonr_count_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "count"])
case("toonr_count_by_status_envtoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "count", "--by", "status", "--include-closed"])
case("toonr_count_empty_envtoon", TR_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "count"])
case("toonr_count_tty_envtoon", TR_GRAPH, ["@tty", "@BR_OUTPUT_FORMAT=toon", "count", "--by-type"])

case("toonr_stale_envtoon", TR_GRAPH, ["@clock=1790000000.5", "@BR_OUTPUT_FORMAT=toon", "stale", "--days", "30"])
case("toonr_stale_empty_envtoon", TR_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "stale"])
case("toonr_stale_tdf_toon", TR_GRAPH, ["@TOON_DEFAULT_FORMAT=toon", "stale", "--days", "1"])
case("toonr_stale_tty_envtoon", TR_GRAPH, ["@tty", "@BR_OUTPUT_FORMAT=toon", "stale"])

# ---- S37.3: coordination status, scheduler, capacity exemptions, audit
case("toonr_coord_ftoon", TR_SWARM, ["coordination", "status", "--format", "toon"])
case("toonr_coord_ftoon_stats", TR_SWARM, ["coordination", "status", "--format", "toon", "--stats"])
case("toonr_coord_ftoon_q", TR_SWARM, ["coordination", "status", "-q", "--format", "toon"])
case("toonr_coord_envjson_ftoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=json", "coordination", "status", "--format", "toon"])
case("toonr_coord_envjson_q_ftoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=json", "coordination", "status", "-q", "--format", "toon"])
case("toonr_coord_empty_ftoon", TR_EMPTY, ["coordination", "status", "--format", "toon"])

case("toonr_sched_ftoon", TR_SWARM, ["scheduler", "--format", "toon"])
case("toonr_sched_ftoon_stats", TR_SWARM, ["scheduler", "--format", "toon", "--stats"])
case("toonr_sched_ftoon_q", TR_SWARM, ["scheduler", "-q", "--format", "toon"])
case("toonr_sched_envjson_ftoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=json", "scheduler", "--format", "toon"])
case("toonr_sched_tdf_toon", TR_SWARM, ["@TOON_DEFAULT_FORMAT=toon", "scheduler", "--limit", "1"])

case("toonr_cap_envtoon_empty", TR_SWARM, ["@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions"])
case("toonr_cap_tdf_toon_tty", TR_SWARM, ["@tty", "@TOON_DEFAULT_FORMAT=toon", "capacity", "exemptions", "--history"])

case("toonr_audit_log_envtoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=toon", "audit", "log", "a-1"])
case("toonr_audit_log_tty_envtoon", TR_SWARM, ["@tty", "@BR_OUTPUT_FORMAT=toon", "audit", "log", "a-1"])
case("toonr_audit_sum_envtoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=toon", "audit", "summary", "--days", "7"])
case("toonr_audit_rec_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", '@stdin={"id":"int-tr1","kind":"llm_call","actor":"bot"}', "audit", "record", "--stdin"])
case("toonr_audit_coord_tdf_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", '@stdin={"claims":[]}', "audit", "coordination", "--stdin"])

# ---- S37.4: query list & query run
case("toonr_qlist_empty_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "query", "list"])
case("toonr_qlist_db_tdf_toon", TR_QDB_LIST, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "query", "list"])
case("toonr_qlist_db_tty_envtoon", TR_QDB_LIST, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "query", "list"])
case("toonr_qlist_envtoon_q", TR_QDB_LIST, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "list", "-q"])

case("toonr_qrun_ftoon_stream", TR_QDB_RUN, ["@bundle", "query", "run", "all", "--format", "toon"])
case("toonr_qrun_ftoon_stats", TR_QDB_RUN, ["@bundle", "query", "run", "bugs", "--format", "toon", "--stats"])
case("toonr_qrun_ftoon_fields", TR_QDB_RUN, ["@bundle", "query", "run", "all", "--format", "toon", "--fields", "id,title,priority"])
case("toonr_qrun_ftoon_fields_stats", TR_QDB_RUN, ["@bundle", "query", "run", "all", "--format", "toon", "--fields", "id,title", "--stats"])
case("toonr_qrun_envtoon_fields", TR_QDB_RUN, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "run", "bugs", "--fields", "id,status"])
case("toonr_qrun_tty_ftoon", TR_QDB_RUN, ["@bundle", "@tty", "query", "run", "bugs", "--format", "toon"])

# ---- S37.5: no-ID show + slice-03 list/search/ready/blocked TOON & env JSON
case("toonr_show_noid_ftoon", TR_SHOW_LT, ["@bundle", "show", "--format", "toon"])
case("toonr_show_noid_ftoon_stats", TR_SHOW_LT, ["@bundle", "show", "--format", "toon", "--stats"])
case("toonr_show_noid_envtoon_tty", TR_SHOW_LT, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "show"])

case("toonr_list_prio_ftoon", TR_GRAPH, ["list", "--priority", "1", "--format", "toon"])
case("toonr_list_prio_ftoon_stats", TR_GRAPH, ["list", "--priority", "1", "--format", "toon", "--stats"])
case("toonr_list_fields_ftoon", TR_GRAPH, ["list", "--fields", "id,title,priority", "--format", "toon"])
case("toonr_list_fields_ftoon_stats", TR_GRAPH, ["list", "--fields", "id,title", "--format", "toon", "--stats"])
case("toonr_list_fields_envjson", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id,status"])
case("toonr_list_prio_envjson_ftoon", TR_GRAPH, ["@BR_OUTPUT_FORMAT=json", "list", "--priority", "1", "--format", "toon"])
case("toonr_list_prio_envtoon_q", TR_GRAPH, ["@BR_OUTPUT_FORMAT=toon", "list", "--priority", "1", "-q"])

case("toonr_search_prio_ftoon", TR_GRAPH, ["search", "Root", "--priority", "1", "--format", "toon"])
case("toonr_search_fields_ftoon", TR_GRAPH, ["search", "Mid", "--fields", "id,title", "--format", "toon", "--stats"])

case("toonr_ready_brief_ftoon", TR_SWARM, ["ready", "--brief", "--format", "toon"])
case("toonr_ready_prio_envtoon", TR_SWARM, ["@BR_OUTPUT_FORMAT=toon", "ready", "--priority", "0", "--stats"])

case("toonr_blocked_prio_ftoon", TR_GRAPH, ["blocked", "--priority", "1", "--format", "toon"])
case("toonr_blocked_empty_envtoon", TR_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "blocked", "--priority", "bogus"])
