# S47: slice 28 (edge-misc) cases covering all 9 DISCs on both sides, JSON and text.

E_ONE = jsonl(issue("a-xyz1"))
E_PAIR = jsonl(issue("a-xyz1"), issue("a-uvw2"))
E_AMBIG = jsonl(issue("a-ab1"), issue("a-ab2"))
E_DOT = jsonl(issue("a-xyz1"), issue("a-xyz1.3"))
E_CLOSED = {"status": "closed", "closed_at": T}
E_EXT = jsonl(
    issue("a-1", dependencies=[dep("a-1", "external:proj:cap", "blocks")]),
    issue("a-2", dependencies=[dep("a-2", "external:proj:cap", "related")]),
)
E_EXT_CHILD = jsonl(
    issue("a-1", dependencies=[dep("a-1", "external:proj:cap", "blocks")]),
    issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]),
)
E_EXT_BAD = jsonl(issue("a-1", dependencies=[dep("a-1", "External:proj:cap", "blocks")]))
E_TWO_PAR = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-3", "parent-child")]),
    issue("a-2"),
    issue("a-3"),
)
E_WISP_BAD = jsonl(
    issue("a-wisp-1", dependencies=[dep("a-wisp-1", "a-wisp-1", "blocks")]),
    issue("a-1"),
)
E_CHAIN = jsonl(
    issue("a-1"),
    issue("a-2", dependencies=[dep("a-2", "a-1", "blocks")]),
    issue("a-3", dependencies=[dep("a-3", "a-2", "blocks")]),
)
E_PAR_CHILD = jsonl(
    issue("a-1", issue_type="epic"),
    issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]),
)
E_DOTTED_TWO = jsonl(
    issue("a-1"),
    issue("a-1.1"),
    issue("a-2"),
)
E_CHILD_MAX = jsonl(issue("a-1"), issue("a-1.4294967295"))
E_FRAC = "@clock=1790000000.123456789"

# ---- S47.1: partial, padded, and wide-case ID resolution (DISC-012)
case("edgems_part_show_json", E_PAIR, ["show", "xyz", "--json"])
case("edgems_part_show_text", E_PAIR, ["show", "xyz"])
case("edgems_part_ambig", E_AMBIG, ["show", "ab", "--json"])
case("edgems_part_padded_upper", E_ONE, ["show", "  A-XYZ1  ", "--json"])
case("edgems_part_dot_child", E_DOT, ["show", "xyz.3", "--json"])
case("edgems_part_comments_add", E_ONE, ["comments", "add", "xyz", "hello", "--json"])
case("edgems_part_update", E_ONE, ["update", "xyz", "--title", "Renamed", "--json"])
case("edgems_part_reopen", jsonl(issue("a-xyz1", **E_CLOSED)), ["reopen", "xyz", "--json"])
case("edgems_part_dep_list", E_PAIR, ["dep", "list", "xyz", "--json"])
case("edgems_part_dep_tree", E_PAIR, ["dep", "tree", "xyz", "--json"])
case("edgems_part_graph", E_PAIR, ["graph", "xyz", "--json"])
case("edgems_part_label_add", E_ONE, ["label", "add", "xyz", "tag1", "--json"])
case("edgems_part_defer", E_ONE, ["defer", "xyz", "--json"])
case("edgems_part_delete", E_ONE, ["delete", "xyz", "--json"])

# ---- S47.2: external:* dependencies across reads, writes, dep, and create (DISC-007)
case("edgems_ext_ready", E_EXT, ["ready", "--json"])
case("edgems_ext_blocked_json", E_EXT_CHILD, ["blocked", "--json"])
case("edgems_ext_show_json", E_EXT, ["show", "a-1", "--json"])
case("edgems_ext_show_text", E_EXT, ["show", "a-1"])
case("edgems_ext_list_count", E_EXT, ["list", "--json"])
case("edgems_ext_dep_list_json", E_EXT, ["dep", "list", "a-1", "--json"])
case("edgems_ext_dep_list_text", E_EXT, ["dep", "list", "a-1"])
case("edgems_ext_dep_tree_json", E_EXT, ["dep", "tree", "a-1", "--json"])
case("edgems_ext_dep_tree_text", E_EXT, ["dep", "tree", "a-1"])
case("edgems_ext_dep_add_blocks", ONE, ["dep", "add", "a-1", "external:proj:cap", "--json"])
case("edgems_ext_dep_add_parent_fail", ONE, ["dep", "add", "a-1", "external:proj:cap", "-t", "parent-child", "--json"])
case("edgems_ext_dep_remove", E_EXT, ["dep", "remove", "a-1", "external:proj:cap", "--json"])
case("edgems_ext_dep_import", bundle(**{
    "issues.jsonl": ONE,
    "edges.jsonl": '{"issue_id":"a-1","depends_on_id":"external:proj:cap"}\n',
}), ["@bundle", "dep", "import", ".beads/edges.jsonl", "--json", "--no-db"])
case("edgems_ext_create_deps", ONE, ["create", "ExtDep", "--deps", "external:proj:cap", "--json"])
case("edgems_ext_close_ok", E_EXT, ["close", "a-1", "--json"])
case("edgems_ext_upper_fail", E_EXT_BAD, ["ready", "--json"])

# ---- S47.3: partial close across 2+ IDs (DISC-028)
case("edgems_close_partial_json", jsonl(issue("a-1"), issue("a-2", **E_CLOSED)), ["close", "a-1", "a-2", "--json"])
case("edgems_close_partial_text", jsonl(issue("a-1"), issue("a-2", **E_CLOSED)), ["close", "a-1", "a-2"])
case("edgems_close_partial_no_db", jsonl(issue("a-1"), issue("a-2", **E_CLOSED)), ["close", "a-1", "a-2", "--json", "--no-db"])
case("edgems_close_partial_chain_gap", E_CHAIN, ["close", "a-1", "a-3", "--json"])
case("edgems_close_partial_parent_child", E_PAR_CHILD, ["close", "a-1", "a-2", "--json"])
case("edgems_close_partial_dotted", E_DOTTED_TWO, ["close", "a-1", "a-2", "--json"])
case("edgems_close_partial_all_ok", PAIR, ["close", "a-1", "a-2", "--json"])
case("edgems_close_partial_all_skipped", jsonl(issue("a-1", **E_CLOSED), issue("a-2", **E_CLOSED)), ["close", "a-1", "a-2", "--json"])
case("edgems_close_partial_frac", jsonl(issue("a-1"), issue("a-2", **E_CLOSED)), [E_FRAC, "close", "a-1", "a-2", "--json"])

# ---- S47.4: create edge cases (DISC-029)
case("edgems_create_tombstone_json", ONE, ["create", "Dead", "-s", "tombstone", "--json"])
case("edgems_create_tombstone_text", ONE, ["create", "Dead", "-s", "tombstone"])
case("edgems_create_empty_ref", ONE, ["create", "EmptyRef", "--external-ref", "", "--json"])
case("edgems_create_blank_ref", ONE, ["create", "BlankRef", "--external-ref", "  ", "--json"])
case("edgems_create_child_wrap", E_CHILD_MAX, ["create", "Wrapped", "--parent", "a-1", "--json"])
case("edgems_create_wisp_slug", ONE, ["create", "Wisp", "--slug", "wisp", "--json"])
case("edgems_create_wisp_slug_no_db", ONE, ["create", "Wisp", "--slug", "wisp", "--json", "--no-db"])
case("edgems_create_wisp_prefix", bundle(**{"config.yaml": "issue_prefix: b-wisp\n", "issues.jsonl": ONE}),
     ["@bundle", "create", "WispPfx", "--json"])
case("edgems_create_wisp_first", bundle(**{
    "config.yaml": "",
    "issues.jsonl": jsonl(issue("b-wisp-9"), issue("a-1")),
}), ["@bundle", "create", "WispFirst", "--json"])

# ---- S47.5: two existing parents on dep add -t parent-child (DISC-031)
case("edgems_two_parents_first", E_TWO_PAR, ["dep", "add", "a-1", "a-2", "-t", "parent-child", "--json"])
case("edgems_two_parents_second", E_TWO_PAR, ["dep", "add", "a-1", "a-3", "-t", "parent-child", "--json"])

# ---- S47.6: wisp invalid dep/comment skipped after JSON shape check (DISC-009)
case("edgems_wisp_bad_dep", E_WISP_BAD, ["list", "--json"])
case("edgems_wisp_bad_dep_date", jsonl(
    issue("a-100", ephemeral=True, dependencies=[
        {"issue_id": "a-100", "depends_on_id": "a-1", "type": "blocks", "created_at": "2026-02-29T03:04:05Z"},
    ]),
    issue("a-1"),
), ["list", "--json"])

# ---- S47.7: Unicode case folding in create --file (DISC-058)
case("edgems_file_unicode_fold", bundle(**{
    "issues.jsonl": ONE,
    "f.md": "## Über\n\n## Child\n\n### Parent\nüber\n",
}), ["@bundle", "create", "--file", ".beads/f.md", "--json"])
case("edgems_file_tombstone", bundle(**{
    "issues.jsonl": ONE,
    "f.md": "## Tomb\n",
}), ["@bundle", "create", "--file", ".beads/f.md", "-s", "tombstone", "--json"])
case("edgems_file_ext_dep", bundle(**{
    "issues.jsonl": ONE,
    "f.md": "## Task\n\n### Dependencies\n- external:proj:cap\n",
}), ["@bundle", "create", "--file", ".beads/f.md", "--json"])

# ---- S47.8: extended YAML config & config delete with DB (DISC-104)
case("edgems_cfg_anchor_list", bundle(**{
    "config.yaml": "base: &b hello\nactor: *b\n",
    "issues.jsonl": ONE,
}), ["@bundle", "config", "list", "--project", "--json"])
case("edgems_cfg_set_multiline", bundle(**{
    "config.yaml": "issue_prefix: zz\n",
    "issues.jsonl": ONE,
}), ["@bundle", "config", "set", "notes", "line1\nline2", "--json"])
case("edgems_cfg_set_preserves_seq", bundle(**{
    "config.yaml": "issue_prefix: zz\ntags:\n  - alpha\n  - beta\n",
    "issues.jsonl": ONE,
}), ["@bundle", "config", "set", "actor", "alice", "--json"])
case("edgems_cfg_del_with_db_json", bundle(**{
    "config.yaml": "issue_prefix: zz\n",
    "issues.jsonl": ONE,
}), ["@bundle", "config", "delete", "issue_prefix", "--json"])
case("edgems_cfg_del_with_db_text", bundle(**{
    "config.yaml": "issue_prefix: zz\n",
    "issues.jsonl": ONE,
}), ["@bundle", "config", "delete", "issue_prefix"])

# ---- S47.9: completions bash, BR_OUTPUT_FORMAT=json list --fields (DISC-024; --db PATH left to slice 30)
case("edgems_completions_bash", ONE, ["completions", "bash"])
case("edgems_completion_alias_bash", ONE, ["completion", "bash"])
case("edgems_list_db_missing", ONE, ["list", "--json", "--db", "nowhere.db"])
case("edgems_env_json_list_fields", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id"])
