# S26: `dep list`, `dep tree`, `dep import`, and `graph`.
# Every rule on both sides: JSON and text, mermaid/dot/compact, cycles, diamonds, max-depth, sibling order,
# dangling links, tombstones, closed, templates, deferred, wisps, dotted ids, quotes/controls/unicode, fractions/zones, --no-db.

T0 = "2026-01-01T00:00:00Z"
T1 = "2026-01-02T03:04:05.5+01:00"
T2 = "2026-01-03T00:00:00Z"
T3 = "2026-01-04T00:00:00Z"
T4 = "2026-01-05T00:00:00Z"
T5 = "2026-01-06T00:00:00Z"
T6 = "2026-01-07T00:00:00Z"

# Main graph fixture with multiple dep types, priorities, created_at order, closed, tombstone, template, deferred, dotted id, unicode/controls
G = jsonl(
    issue("a-1", title="Root", priority=1, created_at=T0, updated_at=T0,
          dependencies=[
              dep("a-1", "a-2", "waits-for"),
              dep("a-1", "a-3", "related"),
              dep("a-1", "a-2", "blocks"),
              dep("a-1", "a-4", "mycustom"),
              dep("a-1", "a-99", "blocks"),  # dangling: dropped on import
          ]),
    issue("a-2", title="Mid A", priority=2, created_at=T1, updated_at=T1,
          dependencies=[dep("a-2", "a-4", "blocks")]),
    issue("a-3", title="Mid B \u00e4\u65e5", priority=0, created_at=T2, updated_at=T2, status="in_progress",
          dependencies=[dep("a-3", "a-4", "parent-child")]),
    issue("a-4", title="Leaf \"Q\" \\b \x1b[31mred\x1b[0m\nline2", priority=2, created_at=T3, updated_at=T3),
    issue("a-5.1", title="Dependent", priority=1, created_at=T4, updated_at=T4,
          dependencies=[dep("a-5.1", "a-1", "blocks")]),
    issue("a-6", title="Closed", status="closed", closed_at=T5, created_at=T5, updated_at=T5,
          dependencies=[dep("a-6", "a-1", "related"), dep("a-6", "a-4", "blocks")]),
    issue("a-7", title="Tomb", status="tombstone", deleted_at=T6, closed_at=T6, created_at=T6, updated_at=T6,
          dependencies=[dep("a-7", "a-1", "blocks")]),
    issue("a-8", title="Template", is_template=True, created_at=T0, updated_at=T0),
    issue("a-9", title="Deferred", status="deferred", created_at=T0, updated_at=T0),
    issue("a-wisp-1", title="Wisp", ephemeral=True, created_at=T0, updated_at=T0,
          dependencies=[dep("a-wisp-1", "a-1", "blocks")]),
)

# ---- S26.1-S26.3: `dep list`
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"treed_list_{how}_down", G, ["dep", "list", "a-1", *words])
    case(f"treed_list_{how}_up", G, ["dep", "list", "a-1", "--direction", "up", *words])
    case(f"treed_list_{how}_both", G, ["dep", "list", "a-1", "--direction", "both", *words])
    case(f"treed_list_{how}_no_db", G, ["dep", "list", "a-1", "--no-db", *words])
    case(f"treed_list_{how}_type", G, ["dep", "list", "a-1", "-t", "BLOCKS", *words])
    case(f"treed_list_{how}_type_long", G, ["dep", "list", "a-1", "--type", "related", *words])
    case(f"treed_list_{how}_type_none", G, ["dep", "list", "a-1", "-t", "duplicates", *words])
    case(f"treed_list_{how}_empty_down", G, ["dep", "list", "a-4", *words])
    case(f"treed_list_{how}_empty_up", G, ["dep", "list", "a-5.1", "--direction", "up", *words])
    case(f"treed_list_{how}_empty_both", ONE, ["dep", "list", "a-1", "--direction", "both", *words])
    case(f"treed_list_{how}_tomb", G, ["dep", "list", "a-7", *words])
    case(f"treed_list_{how}_closed", G, ["dep", "list", "a-6", *words])
    case(f"treed_list_{how}_upper", G, ["dep", "list", "A-1", *words])
    case(f"treed_list_{how}_dotted", G, ["dep", "list", "a-5.1", *words])
    case(f"treed_list_{how}_quiet", G, ["dep", "list", "a-1", "-q", *words])
    case(f"treed_list_{how}_stats", G, ["dep", "list", "a-1", "--stats", *words])
    case(f"treed_list_{how}_bad_line", ONE + "{\n", ["dep", "list", "a-1", *words])

# dep list tie-breaking, formats, errors, env, tty, routes, external
DUP_UP = jsonl(
    issue("a-1", created_at=T0, updated_at=T0),
    issue("a-2", created_at=T2, updated_at=T2, dependencies=[dep("a-2", "a-1", "related"), dep("a-2", "a-1", "blocks")]),
    issue("a-3", created_at=T2, updated_at=T2, dependencies=[dep("a-3", "a-1", "blocks")]),
)
case("treed_list_up_ties_json", DUP_UP, ["dep", "list", "a-1", "--direction", "up", "--json"])
case("treed_list_up_ties_text", DUP_UP, ["dep", "list", "a-1", "--direction", "up"])
case("treed_list_ctrl_kind_text", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "k\x07v")]), issue("a-2")), ["dep", "list", "a-1"])
case("treed_list_format_json", G, ["dep", "list", "a-1", "--format", "json"])
case("treed_list_format_text_json", G, ["dep", "list", "a-1", "--format", "text", "--json"])
case("treed_list_format_toon", G, ["dep", "list", "a-1", "--format", "toon"])
case("treed_list_format_toon_quiet", G, ["dep", "list", "a-1", "--format", "toon", "-q"])
case("treed_list_format_toon_json", G, ["dep", "list", "a-1", "--format", "toon", "--json"])
case("treed_list_env_toon", G, ["@BR_OUTPUT_FORMAT=toon", "dep", "list", "a-1"])
case("treed_list_env_toon_quiet", G, ["@BR_OUTPUT_FORMAT=toon", "dep", "list", "a-1", "-q"])
case("treed_list_env_json", G, ["@BR_OUTPUT_FORMAT=json", "dep", "list", "a-1"])
case("treed_list_env_json_text", G, ["@BR_OUTPUT_FORMAT=json", "dep", "list", "a-1", "--format", "text"])
case("treed_list_env_toon_text", G, ["@BR_OUTPUT_FORMAT=toon", "dep", "list", "a-1", "--format", "text"])
case("treed_list_tty", G, ["@tty", "dep", "list", "a-1"])
case("treed_list_tty_empty", G, ["@tty", "dep", "list", "a-4"])
case("treed_list_tty_no_color", G, ["@tty", "dep", "list", "a-1", "--no-color"])
case("treed_list_tty_json", G, ["@tty", "dep", "list", "a-1", "--json"])
case("treed_list_missing", G, ["dep", "list", "a-99", "--json"])
case("treed_list_wisp", G, ["dep", "list", "a-wisp-1", "--json"])
case("treed_list_empty_tracker", "", ["dep", "list", "a-1", "--json"])
case("treed_list_part_id", ONE, ["dep", "list", "1", "--json"])
case("treed_list_type_bad", G, ["dep", "list", "a-1", "-t", "parent_child", "--json"])
case("treed_list_type_custom", G, ["dep", "list", "a-1", "-t", "mycustom", "--json"])
case("treed_list_no_id", G, ["dep", "list", "--json"])
case("treed_list_two_ids", G, ["dep", "list", "a-1", "a-2", "--json"])
case("treed_list_bad_dir", G, ["dep", "list", "a-1", "--direction", "sideways", "--json"])
case("treed_list_external", jsonl(issue("a-1", dependencies=[dep("a-1", "external:p:c")])), ["dep", "list", "a-1", "--json"])
case("treed_list_routes", bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"x-","path":"other"}\n'}), ["@bundle", "dep", "list", "a-1", "--json"])
case("treed_list_db_rich", stored("rich", None), ["@bundle", "dep", "list", "a-2", "--direction", "both", "--json"])

# ---- S26.4-S26.7: `dep tree`
DIAMOND = jsonl(
    issue("a-1", title="Root", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-3")]),
    issue("a-2", title="A mid", dependencies=[dep("a-2", "a-3")]),
    issue("a-3", title="X shared", dependencies=[dep("a-3", "a-4")]),
    issue("a-4", title="Y leaf"),
)
CYCLE2 = jsonl(
    issue("a-1", title="One", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="Two", dependencies=[dep("a-2", "a-1")]),
)
CYCLE3 = jsonl(
    issue("a-1", title="One", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="Two", dependencies=[dep("a-2", "a-3")]),
    issue("a-3", title="Three", dependencies=[dep("a-3", "a-1")]),
)
STATUSES = jsonl(
    issue("a-0", title="Root", dependencies=[
        dep("a-0", "a-1"), dep("a-0", "a-2"), dep("a-0", "a-3"), dep("a-0", "a-4"),
        dep("a-0", "a-5"), dep("a-0", "a-6"), dep("a-0", "a-7"), dep("a-0", "a-8"),
        dep("a-0", "a-9"),
    ]),
    issue("a-1", title="T", status="custom"),
    issue("a-2", title="T", status="tombstone", deleted_at=T, closed_at=T),
    issue("a-3", title="T", status="closed", closed_at=T),
    issue("a-4", title="T", status="deferred"),
    issue("a-5", title="T", status="blocked"),
    issue("a-6", title="T", status="in_progress"),
    issue("a-7", title="T", status="open"),
    issue("a-8", title="T", status="draft"),
    issue("a-9", title="A", status="open"),  # ties priority+status, title "A" < "T"
)
# Deep chain > 10 to test default --max-depth 10
CHAIN12 = jsonl(*(issue(f"a-{i:02}", title=f"N{i:02}", dependencies=[dep(f"a-{i:02}", f"a-{i+1:02}")] if i < 11 else []) for i in range(12)))

for how, words in (("json", ["--json"]), ("text", []), ("mermaid", ["--format", "mermaid"])):
    case(f"treed_tree_{how}_down", G, ["dep", "tree", "a-1", *words])
    case(f"treed_tree_{how}_up", G, ["dep", "tree", "a-4", "-d", "up", *words])
    case(f"treed_tree_{how}_both", G, ["dep", "tree", "a-1", "-d", "both", *words])
    case(f"treed_tree_{how}_diamond", DIAMOND, ["dep", "tree", "a-1", *words])
    case(f"treed_tree_{how}_diamond_d2", DIAMOND, ["dep", "tree", "a-1", "--max-depth", "2", *words])
    case(f"treed_tree_{how}_d0", G, ["dep", "tree", "a-1", "--max-depth", "0", *words])
    case(f"treed_tree_{how}_d1", G, ["dep", "tree", "a-1", "--max-depth", "1", *words])
    case(f"treed_tree_{how}_cycle2", CYCLE2, ["dep", "tree", "a-1", *words])
    case(f"treed_tree_{how}_cycle3", CYCLE3, ["dep", "tree", "a-1", *words])
    case(f"treed_tree_{how}_single", ONE, ["dep", "tree", "a-1", *words])
    case(f"treed_tree_{how}_no_db", G, ["dep", "tree", "a-1", "--no-db", *words])

case("treed_tree_chain_default", CHAIN12, ["dep", "tree", "a-00", "--json"])
case("treed_tree_chain_d12", CHAIN12, ["dep", "tree", "a-00", "--max-depth", "12", "--json"])
case("treed_tree_statuses", STATUSES, ["dep", "tree", "a-0", "--json"])
case("treed_tree_cycle2_both", CYCLE2, ["dep", "tree", "a-1", "-d", "both", "--json"])
case("treed_tree_cycle_tail", jsonl(
    issue("a-1", title="Root", priority=2, dependencies=[dep("a-1", "a-2"), dep("a-1", "a-3")]),
    issue("a-2", title="First", priority=0, dependencies=[dep("a-2", "a-1")]),
    issue("a-3", title="Tail", priority=1),
), ["dep", "tree", "a-1", "--json"])
case("treed_tree_tomb_root", G, ["dep", "tree", "a-7", "--json"])
case("treed_tree_upper", G, ["dep", "tree", "A-1", "--json"])
case("treed_tree_maxdepth_max", CYCLE2, ["dep", "tree", "a-1", "--max-depth", "18446744073709551615", "--json"])
case("treed_tree_mermaid_upper", G, ["dep", "tree", "a-1", "--format", "MERMAID"])
case("treed_tree_mermaid_json", G, ["dep", "tree", "a-1", "--format", "mermaid", "--json"])
case("treed_tree_mermaid_quiet", G, ["dep", "tree", "a-1", "--format", "mermaid", "-q"])
case("treed_tree_mermaid_tty", G, ["@tty", "dep", "tree", "a-1", "--format", "mermaid"])
case("treed_tree_format_json_is_text", G, ["dep", "tree", "a-1", "--format", "json"])
case("treed_tree_format_bogus", G, ["dep", "tree", "a-1", "--format", "bogus"])
case("treed_tree_quiet_text", G, ["dep", "tree", "a-1", "-q"])
case("treed_tree_quiet_json", G, ["dep", "tree", "a-1", "-q", "--json"])
case("treed_tree_tty_text", G, ["@tty", "dep", "tree", "a-1"])
case("treed_tree_tty_no_color", G, ["@tty", "dep", "tree", "a-1", "--no-color"])
case("treed_tree_tty_json", G, ["@tty", "dep", "tree", "a-1", "--json"])
case("treed_tree_env_json", G, ["@BR_OUTPUT_FORMAT=json", "dep", "tree", "a-1"])
case("treed_tree_env_toon", G, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-1"])
case("treed_tree_env_toon_quiet", G, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-1", "-q"])
case("treed_tree_missing", G, ["dep", "tree", "a-99", "--json"])
case("treed_tree_wisp", G, ["dep", "tree", "a-wisp-1", "--json"])
case("treed_tree_part_id", ONE, ["dep", "tree", "1", "--json"])
case("treed_tree_no_id", G, ["dep", "tree", "--json"])
case("treed_tree_bad_line", ONE + "{\n", ["dep", "tree", "a-1", "--json"])
case("treed_tree_external", jsonl(issue("a-1", dependencies=[dep("a-1", "external:p:c")])), ["dep", "tree", "a-1", "--json"])
case("treed_tree_routes", bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"x-","path":"other"}\n'}), ["@bundle", "dep", "tree", "a-1", "--json"])
case("treed_tree_db_rich", stored("rich", None), ["@bundle", "dep", "tree", "a-7", "--json"])

# ---- S26.8-S26.12: `graph`
ROOT_CYCLE = jsonl(
    issue("a-0", title="Start", priority=2),
    issue("a-1", title="One", priority=2, dependencies=[dep("a-1", "a-0"), dep("a-1", "a-2")]),
    issue("a-2", title="Two", priority=2, dependencies=[dep("a-2", "a-1")]),
    issue("a-3", title="After", priority=1, dependencies=[dep("a-3", "a-2")]),
)
DIAM_GR = jsonl(
    issue("a-1", title="Root", priority=2),
    issue("a-2", title="B1", priority=1, dependencies=[dep("a-2", "a-1", "blocks"), dep("a-2", "a-1", "waits-for")]),
    issue("a-3", title="B2", priority=1, dependencies=[dep("a-3", "a-1", "conditional-blocks")]),
    issue("a-4", title="Join", priority=2, dependencies=[dep("a-4", "a-2"), dep("a-4", "a-3")]),
    issue("a-5", title="Deep", priority=2, dependencies=[dep("a-5", "a-4")]),
)
ALL_COLORS = jsonl(
    issue("a-1", title="Open", status="open", priority=1, created_at=T0, updated_at=T0),
    issue("a-2", title="Prog", status="in_progress", priority=2, created_at=T1, updated_at=T1, dependencies=[dep("a-2", "a-1")]),
    issue("a-3", title="Blk", status="blocked", priority=2, created_at=T2, updated_at=T2, dependencies=[dep("a-3", "a-2")]),
    issue("a-4", title="Def", status="deferred", priority=3, created_at=T3, updated_at=T3, dependencies=[dep("a-4", "a-1")]),
    issue("a-5", title="Cust", status="custom", priority=4, created_at=T4, updated_at=T4),
    issue("a-6", title="Closed", status="closed", closed_at=T5, created_at=T5, updated_at=T5, dependencies=[dep("a-6", "a-1")]),
    issue("a-7", title="Tomb", status="tombstone", deleted_at=T6, closed_at=T6, created_at=T6, updated_at=T6, dependencies=[dep("a-7", "a-1")]),
)
COMP_TIE = jsonl(
    issue("a-1", priority=2, created_at=T0, updated_at=T0, dependencies=[dep("a-1", "a-2")]),
    issue("a-2", priority=2, created_at=T0, updated_at=T0),
    issue("a-3", priority=1, created_at=T0, updated_at=T0, dependencies=[dep("a-3", "a-4")]),
    issue("a-4", priority=2, created_at=T0, updated_at=T0),
)
REV_EDGES = jsonl(
    issue("a-1", priority=1, created_at=T0, updated_at=T0, dependencies=[dep("a-1", "a-4"), dep("a-1", "a-2")]),
    issue("a-2", priority=2, created_at=T0, updated_at=T0),
    issue("a-4", priority=2, created_at=T0, updated_at=T0),
)

for how, words in (("json", ["--json"]), ("text", []), ("compact", ["--compact"]), ("dot", ["--dot"])):
    case(f"treed_graph_single_{how}", G, ["graph", "a-4", *words])
    case(f"treed_graph_deps_{how}", G, ["graph", "a-5.1", "--dependencies", *words])
    case(f"treed_graph_diam_{how}", DIAM_GR, ["graph", "a-1", *words])
    case(f"treed_graph_diam_deps_{how}", DIAM_GR, ["graph", "a-5", "--dependencies", *words])
    case(f"treed_graph_none_{how}", G, ["graph", "a-5.1", *words])
    case(f"treed_graph_none_deps_{how}", G, ["graph", "a-9", "--dependencies", *words])
    case(f"treed_graph_all_{how}", G, ["graph", "--all", *words])
    case(f"treed_graph_all_empty_{how}", "", ["graph", "--all", *words])
    case(f"treed_graph_all_cycle_{how}", CYCLE2, ["graph", "--all", *words])
    case(f"treed_graph_all_root_cycle_{how}", ROOT_CYCLE, ["graph", "--all", *words])

case("treed_graph_parent_dep", G, ["graph", "a-3", "--json"])
case("treed_graph_parent_deps", G, ["graph", "a-4", "--dependencies", "--json"])
case("treed_graph_cycle_single", CYCLE2, ["graph", "a-1", "--json"])
case("treed_graph_cycle_single_deps", CYCLE2, ["graph", "a-1", "--dependencies", "--json"])
case("treed_graph_root_cycle_single", ROOT_CYCLE, ["graph", "a-0", "--json"])
case("treed_graph_colors_single_dot", ALL_COLORS, ["graph", "a-1", "--dot"])
case("treed_graph_colors_all_dot", ALL_COLORS, ["graph", "--all", "--dot"])
case("treed_graph_all_comp_tie", COMP_TIE, ["graph", "--all", "--json"])
case("treed_graph_all_edge_order", REV_EDGES, ["graph", "--all", "--json"])
case("treed_graph_all_only_closed", jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2", is_template=True)), ["graph", "--all"])
case("treed_graph_all_with_id", G, ["graph", "a-1", "--all", "--json"])
case("treed_graph_dot_json", G, ["graph", "a-4", "--dot", "--json"])
case("treed_graph_dot_compact", G, ["graph", "a-4", "--dot", "--compact"])
case("treed_graph_dot_quiet", G, ["graph", "a-4", "--dot", "-q"])
case("treed_graph_dot_quiet_json", G, ["graph", "a-4", "--dot", "-q", "--json"])
case("treed_graph_dot_tty", G, ["@tty", "graph", "a-4", "--dot"])
case("treed_graph_dot_env_toon", G, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-4", "--dot"])
case("treed_graph_all_dot_quiet", G, ["graph", "--all", "--dot", "-q"])
case("treed_graph_all_quiet_json", G, ["graph", "--all", "-q", "--json"])
case("treed_graph_quiet_text", G, ["graph", "a-4", "-q"])
case("treed_graph_quiet_json", G, ["graph", "a-4", "-q", "--json"])
case("treed_graph_compact_tty", G, ["@tty", "graph", "a-4", "--compact"])
case("treed_graph_all_compact_tty", G, ["@tty", "graph", "--all", "--compact"])
case("treed_graph_none_compact_tty", ONE, ["@tty", "graph", "a-1", "--compact"])
case("treed_graph_all_empty_compact_tty", "", ["@tty", "graph", "--all", "--compact"])
case("treed_graph_tty_single", G, ["@tty", "graph", "a-4"])
case("treed_graph_tty_all", G, ["@tty", "graph", "--all"])
case("treed_graph_tty_no_color", G, ["@tty", "graph", "a-4", "--no-color"])
case("treed_graph_env_toon", G, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-4"])
case("treed_graph_env_json", G, ["@BR_OUTPUT_FORMAT=json", "graph", "a-4"])
case("treed_graph_no_db", G, ["graph", "a-4", "--no-db", "--json"])
case("treed_graph_all_no_db", G, ["graph", "--all", "--no-db", "--json"])
case("treed_graph_upper", G, ["graph", "A-4", "--json"])
case("treed_graph_tomb_root", G, ["graph", "a-7", "--json"])
case("treed_graph_missing", G, ["graph", "a-99", "--json"])
case("treed_graph_part_id", ONE, ["graph", "1", "--json"])
case("treed_graph_no_args", G, ["graph", "--json"])
case("treed_graph_all_deps_clash", G, ["graph", "--all", "--dependencies"])
case("treed_graph_bad_line", ONE + "{\n", ["graph", "--all", "--json"])
case("treed_graph_routes_single", bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"x-","path":"other"}\n'}), ["@bundle", "graph", "a-1", "--json"])
case("treed_graph_routes_all", bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"x-","path":"other"}\n'}), ["@bundle", "graph", "--all", "--json"])
case("treed_graph_db_rich", stored("rich", None), ["@bundle", "graph", "--all", "--json"])

# ---- S26.13-S26.17: `dep import`
# Note: in br 0.7.6, dep import on a workspace without an existing beads.db and without --no-db hits a 30s
# self-deadlock on its inner auto_flush_if_enabled(); cases here use --no-db or pre-existing stored DBs.
IMP_BASE = jsonl(
    issue("a-1", title="One"),
    issue("a-2", title="Two"),
    issue("a-3", title="Three"),
    issue("a-4", title="Closed", status="closed", closed_at=T),
    issue("a-5", title="Tomb", status="tombstone", deleted_at=T, closed_at=T),
)
E_ONE = jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"})
E_NESTED = jsonl(
    {"id": "a-1", "dependencies": [
        {"depends_on_id": "a-2"},
        {"issue_id": "a-2", "depends_on_id": "a-3", "dep_type": "RELATED"},
    ]},
    {"id": "a-3", "title": "plain issue no deps"},
)
E_BOTH = jsonl(
    {"id": "a-3", "issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks",
     "dependencies": [{"depends_on_id": "a-2", "type": "related"}]},
)
E_DUP = jsonl(
    {"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"},
    {"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"},
)
IMP_ALREADY = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "blocks")]), issue("a-2"))
IMP_PAR = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]), issue("a-2"), issue("a-3"))
IMP_WISP = jsonl(issue("a-1"), issue("a-2"), issue("a-wisp-1", ephemeral=True))
IMP_WISP_DONE = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2"), issue("a-wisp-1", ephemeral=True))

def imp(name, files, *words, before=("@bundle",)):
    case("treed_import_" + name, files, [*before, "dep", "import", *words])

# With pre-existing DB (no --no-db: partial line rewrite, no 30s deadlock)
imp("db_json", stored("imported_two", None, **{"edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json")
imp("db_robot", stored("imported_two", None, **{"edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--robot")
imp("db_text", stored("imported_two", None, **{"edges.jsonl": E_ONE}), ".beads/edges.jsonl")
imp("db_rich", stored("rich", None, **{"edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-3", "type": "related"})}), ".beads/edges.jsonl", "--json")
imp("db_rich_two_par_same", stored("rich", None, **{"edges.jsonl": jsonl({"issue_id": "a-7", "depends_on_id": "a-4", "type": "parent-child"})}), ".beads/edges.jsonl", "--json")
imp("db_rich_two_par_other", stored("rich", None, **{"edges.jsonl": jsonl({"issue_id": "a-7", "depends_on_id": "a-2", "type": "parent-child"})}), ".beads/edges.jsonl", "--json")
imp("db_no_flush", stored("imported_two", None, **{"edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-auto-flush")

# With --no-db (full rewrite S12.11)
for how, words in (("json", ["--json"]), ("robot", ["--robot"]), ("text", []), ("quiet", ["-q"]), ("quiet_json", ["-q", "--json"]), ("quiet_robot", ["-q", "--robot"])):
    imp(how, bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", *words, "--no-db")

imp("nested", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_NESTED}), ".beads/edges.jsonl", "--json", "--no-db")
imp("both_shapes", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_BOTH}), ".beads/edges.jsonl", "--json", "--no-db")
imp("dup_in_file", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_DUP}), ".beads/edges.jsonl", "--json", "--no-db")
imp("all_skipped", bundle(**{"issues.jsonl": IMP_ALREADY, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db")
imp("all_skipped_text", bundle(**{"issues.jsonl": IMP_ALREADY, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--no-db")
imp("trimmed", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": " a-1 ", "depends_on_id": " a-2 ", "type": " WAITS-FOR "})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("null_type", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"issue_id":"a-1","depends_on_id":"a-2","type":null}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("nested_null_id", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"id":"a-1","dependencies":[{"issue_id":null,"depends_on_id":"a-2"}]}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("no_trailing_nl", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"issue_id":"a-1","depends_on_id":"a-2"}'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("crlf_blanks", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '\r\n  \r\n{"issue_id":"a-1","depends_on_id":"a-2"}\r\n\r\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("closed_both", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-4", "depends_on_id": "a-1"}, {"issue_id": "a-1", "depends_on_id": "a-4", "type": "related"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("two_touched", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-2", "depends_on_id": "a-3"}, {"issue_id": "a-1", "depends_on_id": "a-2"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("with_existing_other", bundle(**{"issues.jsonl": jsonl(issue("a-1", dependencies=[dep("a-1", "a-3", "related")]), issue("a-2"), issue("a-3")), "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db")
imp("parent_same_twice", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "parent-child"}, {"issue_id": "a-1", "depends_on_id": "a-2", "type": "parent-child"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("parent_existing_same", bundle(**{"issues.jsonl": IMP_PAR, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "parent-child"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("clock_frac", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db", before=("@bundle", "@clock=1790000000.123456789"))
imp("actor", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--actor", "ann", "--no-db")
imp("sub_rel", bundle(root={"edges.jsonl": E_ONE}, **{"issues.jsonl": IMP_BASE}), "../edges.jsonl", "--json", "--no-db", before=("@bundle", "@in=sub"))
imp("routes_ignored", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE, "routes.jsonl": '{"prefix":"x-","path":"other"}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("wisp_beside", bundle(**{"issues.jsonl": IMP_WISP, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db")
imp("wisp_beside_skipped", bundle(**{"issues.jsonl": IMP_WISP_DONE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db")
imp("external", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "external:p:c"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("external_parent", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "external:p:c", "type": "parent-child"})}), ".beads/edges.jsonl", "--json", "--no-db")

# dep import refusals / errors
imp("missing_file", bundle(**{"issues.jsonl": IMP_BASE}), "nope.jsonl", "--json", "--no-db")
imp("empty_file", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": "\n  \n"}), ".beads/edges.jsonl", "--json", "--no-db")
imp("only_plain_issue", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"id": "a-1"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("bad_json", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": "{\n"}), ".beads/edges.jsonl", "--json", "--no-db")
imp("both_type_keys", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"issue_id":"a-1","depends_on_id":"a-2","type":"blocks","dep_type":"related"}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("null_deps_arr", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"id":"a-1","dependencies":null}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("nested_no_owner", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"dependencies":[{"issue_id":"a-1","depends_on_id":"a-2"}]}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("no_id_no_edge", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"title":"x"}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("no_id_beside_edge", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"issue_id":"a-1","depends_on_id":"a-2"}\n{"title":"x"}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("empty_id", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": '{"issue_id":"  ","depends_on_id":"a-2"}\n'}), ".beads/edges.jsonl", "--json", "--no-db")
imp("upper_id", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "A-1", "depends_on_id": "a-2"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("custom_type", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "custom"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("self_dep", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-1"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("missing_src", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-9", "depends_on_id": "a-2"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("missing_dst", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-9"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("tomb_src", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-5", "depends_on_id": "a-1"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("tomb_dst", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-5"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("parent_twice_diff", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "parent-child"}, {"issue_id": "a-1", "depends_on_id": "a-3", "type": "parent-child"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("parent_existing_diff", bundle(**{"issues.jsonl": IMP_PAR, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-3", "type": "parent-child"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("batch_cycle", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2"}, {"issue_id": "a-2", "depends_on_id": "a-1"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("parent_batch_cycle", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "parent-child"}, {"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("existing_cycle_related", bundle(**{"issues.jsonl": CYCLE2, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "related"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("existing_cycle_dup", bundle(**{"issues.jsonl": CYCLE2, "edges.jsonl": jsonl({"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks"})}), ".beads/edges.jsonl", "--json", "--no-db")
imp("bad_issues_line", bundle(**{"issues.jsonl": ONE + "{\n", "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--json", "--no-db")
imp("no_path", bundle(**{"issues.jsonl": IMP_BASE}), "--json", "--no-db")
imp("tty", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--no-db", before=("@bundle", "@tty"))
imp("tty_no_color", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--no-color", "--no-db", before=("@bundle", "@tty"))
imp("env_toon", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--no-db", before=("@bundle", "@BR_OUTPUT_FORMAT=toon"))
imp("env_json", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "--no-db", before=("@bundle", "@BR_OUTPUT_FORMAT=json"))
imp("env_json_quiet", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE}), ".beads/edges.jsonl", "-q", "--no-db", before=("@bundle", "@BR_OUTPUT_FORMAT=json"))
imp("policy", bundle(**{"issues.jsonl": IMP_BASE, "edges.jsonl": E_ONE, "policy.yaml": "a: 1\n"}), ".beads/edges.jsonl", "--json", "--no-db")
