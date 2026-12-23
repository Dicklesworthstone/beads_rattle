# Slice 30: `--db PATH` across all commands of the port (S49).

DB_ALT_ISSUES = jsonl(
    issue(
        "b-1",
        title="Alt one",
        issue_type="bug",
        priority=1,
        labels=["backend"],
        comments=[comment("b-1", id=1, author="alice", text="alt note")],
        dependencies=[dep("b-1", "b-2")],
    ),
    issue("b-2", title="Alt two", labels=["ops"]),
    issue("b-3", title="Alt closed", status="closed", closed_at="2026-01-02T03:04:05Z"),
    issue("b-4", title="Alt epic", issue_type="epic"),
)
DB_CYCLE_ISSUES = jsonl(
    issue("c-1", title="Cycle 1", dependencies=[dep("c-1", "c-2")]),
    issue("c-2", title="Cycle 2", dependencies=[dep("c-2", "c-1")]),
)
DB_ALT_CFG = "issue_prefix: alt\n"
DB_ZZ_CFG = "issue_prefix: zz\n"
DB_TWO_WS = json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    "alt/.beads/issues.jsonl": DB_ALT_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
    "msg.txt": "from cwd file\n",
    "ids.txt": "b-2\n",
    "plan.md": "# Deps\n- b-2 depends on b-3\n",
})
DB_CYCLE_WS = json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    "alt/.beads/issues.jsonl": DB_CYCLE_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
})

# ---- S49.1: placement, = form, twice, empty / missing value, help precedence
case("dbpath_before_show", ONE, ["--db", ".beads/beads.db", "show", "a-1", "--json"])
case("dbpath_after_show", ONE, ["show", "a-1", "--json", "--db", ".beads/beads.db"])
case("dbpath_before_eq_list", ONE, ["--db=.beads/beads.db", "list", "--json"])
case("dbpath_after_eq_list", ONE, ["list", "--json", "--db=.beads/beads.db"])
case("dbpath_twice_root_sub_wins_beads", ONE, ["--db", "nowhere.db", "list", "--json", "--db", ".beads/beads.db"])
case("dbpath_twice_root_sub_wins_ext", ONE, ["--db", ".beads/beads.db", "list", "--json", "--db", "nowhere.db"])
case("dbpath_twice_same_root", ONE, ["--db", "a.db", "--db", "b.db", "list", "--json"])
case("dbpath_twice_same_sub", ONE, ["list", "--json", "--db", "a.db", "--db", "b.db"])
case("dbpath_empty_eq", ONE, ["--db=", "list", "--json"])
case("dbpath_empty_word", ONE, ["--db", "", "list", "--json"])
case("dbpath_missing_value", ONE, ["list", "--json", "--db"])
case("dbpath_with_help_bad_db", ONE, ["--db", "missing/.beads/beads.db", "list", "--help"])

# ---- S49.2: path shapes (./, .., other folder, trailing slash, symlink parent, errors)
case("dbpath_dot_slash", ONE, ["--db", "./.beads/beads.db", "list", "--json"])
case("dbpath_dotdot_from_sub", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "sub/.keep": ""}),
     ["@bundle", "@in=sub", "--db", "../.beads/beads.db", "list", "--json"])
case("dbpath_sub_dotdot", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "sub/.keep": ""}),
     ["@bundle", "--db", "sub/../.beads/beads.db", "list", "--json"])
case("dbpath_alt_beads_list", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_alt_no_root_beads", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": DB_ALT_ISSUES, "alt/.beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_alt_from_sub", json.dumps({".beads": "x", "sub/.keep": "", "alt/.beads/issues.jsonl": DB_ALT_ISSUES, "alt/.beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "@in=sub", "--db", "../alt/.beads/beads.db", "list", "--json"])
case("dbpath_trailing_slash", ONE, ["--db", ".beads/beads.db/", "list", "--json"])
case("dbpath_symlink_parent", json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    "alt/.beads/issues.jsonl": DB_ALT_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
    "sym": "link:alt",
}), ["@bundle", "--db", "sym/.beads/beads.db", "list", "--json"])
case("dbpath_in_beads_dir_bare", ONE, ["@in=.beads", "--db", "beads.db", "list", "--json"])
case("dbpath_missing_beads_dir", ONE, ["--db", "missing/.beads/beads.db", "list", "--json"])
case("dbpath_db_is_beads_dir", ONE, ["--db", ".beads", "list", "--json"])
case("dbpath_db_is_beads_dir_nodb", ONE, ["--db", ".beads", "--no-db", "list", "--json"])
case("dbpath_abs_missing", ONE, ["--db", "/nonexistent_br_dir/beads.db", "list", "--json"])
case("dbpath_abs_missing_beads", ONE, ["--db", "/nonexistent_br_dir/.beads/beads.db", "list", "--json"])
case("dbpath_underscore_beads_refused", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": DB_ALT_ISSUES, "alt/_beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "--db", "alt/_beads/beads.db", "list", "--json"])
case("dbpath_symlink_beads_refused", json.dumps({".beads": "x", "real/.beads/issues.jsonl": DB_ALT_ISSUES, "real/.beads/config.yaml": DB_ALT_CFG, "alt/.beads": "link:../real/.beads"}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_redirect_in_alt", json.dumps({".beads": "x", "alt/.beads/redirect": "../real/.beads\n", "real/.beads/issues.jsonl": DB_ALT_ISSUES, "real/.beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])

# ---- S49.3: custom DB name inside .beads/ (reads)
case("dbpath_named_alt_list", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/custom.db", "list", "--json"])
case("dbpath_named_alt_show", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/custom.db", "show", "b-1", "--json"])
case("dbpath_named_alt_nodb", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/custom.db", "--no-db", "list", "--json"])
case("dbpath_named_existing_dirty", json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    **{".beads/" + k.replace("beads.db", "custom.db", 1): v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", ".beads/custom.db", "list", "--json"])
case("dbpath_named_existing_clean", json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    "alt/.beads/issues.jsonl": ONE,
    "alt/.beads/config.yaml": DB_ZZ_CFG,
    **{"alt/.beads/" + k.replace("beads.db", "custom.db", 1): v for k, v in DATABASES["clean"].items()},
}), ["@bundle", "--db", "alt/.beads/custom.db", "list", "--json"])

# ---- S49.4: external DB outside .beads/ and subdir inside .beads/ (sibling JSONL, reads, --no-db, existing DB)
case("dbpath_ext_cwd_empty", ONE, ["--db", "nowhere.db", "list", "--json"])
case("dbpath_ext_cwd_sibling", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "nowhere.db", "list", "--json"])
case("dbpath_ext_cwd_nodb", ONE, ["--db", "nowhere.db", "--no-db", "list", "--json"])
case("dbpath_ext_other_sibling", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "list", "--json"])
case("dbpath_ext_other_empty", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/.keep": ""}),
     ["@bundle", "--db", "other/my.db", "list", "--json"])
case("dbpath_ext_other_nodb", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "--no-db", "list", "--json"])
case("dbpath_ext_other_nodb_empty", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/.keep": ""}),
     ["@bundle", "--db", "other/my.db", "--no-db", "list", "--json"])
case("dbpath_ext_nodir", ONE, ["--db", "nodir/my.db", "list", "--json"])
case("dbpath_ext_nodir_nodb", ONE, ["--db", "nodir/my.db", "--no-db", "list", "--json"])
case("dbpath_ext_no_ws", json.dumps({".beads": "x", "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "list", "--json"])
case("dbpath_ext_ready_after", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "ready", "--json", "--db", "other/my.db"])
case("dbpath_ext_ready_before", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "ready", "--json"])
case("dbpath_ext_blocked_before", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "blocked", "--json"])
case("dbpath_ext_show_text", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "show", "b-1"])
case("dbpath_ext_list_text", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "list"])
case("dbpath_ext_list_toon", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "other/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", "other/my.db", "list", "--format", "toon"])
case("dbpath_ext_sub_inside_beads", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, ".beads/sub/issues.jsonl": DB_ALT_ISSUES}),
     ["@bundle", "--db", ".beads/sub/my.db", "list", "--json"])
case("dbpath_ext_existing_dirty", json.dumps({
    ".beads/issues.jsonl": DB_ALT_ISSUES,
    ".beads/config.yaml": DB_ALT_CFG,
    "other/issues.jsonl": ONE,
    **{"other/" + k.replace("beads.db", "my.db", 1): v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", "other/my.db", "list", "--json"])
case("dbpath_ext_existing_dirty_nodb", json.dumps({
    ".beads/issues.jsonl": DB_ALT_ISSUES,
    ".beads/config.yaml": DB_ALT_CFG,
    "other/issues.jsonl": ONE,
    **{"other/" + k.replace("beads.db", "my.db", 1): v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", "other/my.db", "--no-db", "list", "--json"])
case("dbpath_ext_query_list", ONE, ["--db", "nowhere.db", "query", "list", "--json"])

# ---- S49.5: existing DB in alt/.beads/beads.db, BEADS_DIR, BEADS_DB/BD_DB, config.yaml, metadata.json
case("dbpath_alt_existing_dirty_list", json.dumps({
    ".beads/issues.jsonl": DB_ALT_ISSUES,
    ".beads/config.yaml": DB_ALT_CFG,
    "alt/.beads/issues.jsonl": ONE,
    "alt/.beads/config.yaml": DB_ZZ_CFG,
    **{"alt/.beads/" + k: v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_alt_existing_dirty_show", json.dumps({
    ".beads/issues.jsonl": DB_ALT_ISSUES,
    ".beads/config.yaml": DB_ALT_CFG,
    "alt/.beads/issues.jsonl": ONE,
    "alt/.beads/config.yaml": DB_ZZ_CFG,
    **{"alt/.beads/" + k: v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", "alt/.beads/beads.db", "show", "a-1", "--json"])
case("dbpath_alt_existing_dirty_nodb", json.dumps({
    ".beads/issues.jsonl": DB_ALT_ISSUES,
    ".beads/config.yaml": DB_ALT_CFG,
    "alt/.beads/issues.jsonl": ONE,
    "alt/.beads/config.yaml": DB_ZZ_CFG,
    **{"alt/.beads/" + k: v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", "alt/.beads/beads.db", "--no-db", "list", "--json"])
case("dbpath_alt_no_jsonl", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "alt/.beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_alt_no_jsonl_nodb", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": DB_ZZ_CFG, "alt/.beads/config.yaml": DB_ALT_CFG}),
     ["@bundle", "--db", "alt/.beads/beads.db", "--no-db", "list", "--json"])
case("dbpath_beads_dir_overridden", json.dumps({
    ".beads": "x",
    "alt/.beads/issues.jsonl": DB_ALT_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
    "dir/.beads/issues.jsonl": ONE,
    "dir/.beads/config.yaml": DB_ZZ_CFG,
}), ["@bundle", "@BEADS_DIR=dir/.beads", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_beads_dir_missing_overridden", json.dumps({
    ".beads": "x",
    "alt/.beads/issues.jsonl": DB_ALT_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
}), ["@bundle", "@BEADS_DIR=missing", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_beads_dir_used_for_ext", json.dumps({
    ".beads": "x",
    "dir/.beads/issues.jsonl": ONE,
    "dir/.beads/config.yaml": DB_ZZ_CFG,
    "other/issues.jsonl": DB_ALT_ISSUES,
}), ["@bundle", "@BEADS_DIR=dir/.beads", "--db", "other/my.db", "list", "--json"])
case("dbpath_beads_db_overridden", DB_TWO_WS,
     ["@bundle", "@BEADS_DB=missing/.beads/beads.db", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_bd_db_overridden", DB_TWO_WS,
     ["@bundle", "@BD_DB=missing/.beads/beads.db", "--db", "alt/.beads/beads.db", "list", "--json"])
case("dbpath_beads_db_supplies_dir_for_ext", json.dumps({
    ".beads": "x",
    "alt/.beads/issues.jsonl": DB_ALT_ISSUES,
    "alt/.beads/config.yaml": DB_ALT_CFG,
    "other/issues.jsonl": ONE,
}), ["@bundle", "@BEADS_DB=alt/.beads/beads.db", "--db", "other/my.db", "list", "--json"])
case("dbpath_cfg_db_overridden", json.dumps({".beads/issues.jsonl": ONE, ".beads/config.yaml": "issue_prefix: zz\ndb: bogus.db\n"}),
     ["@bundle", "--db", ".beads/beads.db", "list", "--json"])
case("dbpath_meta_db_overridden", json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": DB_ZZ_CFG,
    ".beads/metadata.json": '{"database":"other.db"}',
    **{".beads/" + k.replace("beads.db", "other.db", 1): v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", ".beads/beads.db", "list", "--json"])

# ---- S49.6: read commands across all ported slices with --db alt/.beads/beads.db
case("dbpath_cmd_show_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "show", "b-1", "--json"])
case("dbpath_cmd_show_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "show", "b-1"])
case("dbpath_cmd_show_toon", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "show", "b-1", "--format", "toon"])
case("dbpath_cmd_list_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "list"])
case("dbpath_cmd_list_csv", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "list", "--format", "csv"])
case("dbpath_cmd_list_toon", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "list", "--format", "toon"])
case("dbpath_cmd_list_sift", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "list", "--sort", "title", "--json"])
case("dbpath_cmd_ready_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "ready", "--json"])
case("dbpath_cmd_ready_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "ready"])
case("dbpath_cmd_ready_brief", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "ready", "--brief", "--json"])
case("dbpath_cmd_blocked_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "blocked", "--json"])
case("dbpath_cmd_blocked_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "blocked"])
case("dbpath_cmd_search_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "search", "Alt", "--json"])
case("dbpath_cmd_search_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "search", "Alt"])
case("dbpath_cmd_comments_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "comments", "b-1", "--json"])
case("dbpath_cmd_comments_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "comments", "b-1"])
case("dbpath_cmd_cycles_json", DB_CYCLE_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "cycles", "--json"])
case("dbpath_cmd_cycles_text", DB_CYCLE_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "cycles"])
case("dbpath_cmd_label_list_all_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "list-all", "--json"])
case("dbpath_cmd_label_list_all_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "list-all"])
case("dbpath_cmd_label_list_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "list", "b-1", "--json"])
case("dbpath_cmd_where", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "where", "--json"])
case("dbpath_cmd_info", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "info", "--json"])
case("dbpath_cmd_config_get", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "config", "get", "issue_prefix", "--json"])
case("dbpath_cmd_gate_list", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "gate", "list", "b-1", "--json"])
case("dbpath_cmd_epic_status", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "epic", "status", "--json"])
case("dbpath_cmd_dep_list", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "list", "b-1", "--json"])
case("dbpath_cmd_dep_tree", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "tree", "b-1", "--json"])
case("dbpath_cmd_graph", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "graph", "--json"])
case("dbpath_cmd_stats_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "stats", "--json"])
case("dbpath_cmd_stats_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "stats"])
case("dbpath_cmd_status_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "status", "--json"])
case("dbpath_cmd_count_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "count", "--json"])
case("dbpath_cmd_stale_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "stale", "--json"])
case("dbpath_cmd_lint_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "lint", "--json"])
case("dbpath_cmd_orphans_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "orphans", "--json"])
case("dbpath_cmd_orphans_bad_db", ONE, ["--db", "missing/.beads/beads.db", "orphans", "--json"])
case("dbpath_cmd_changelog_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "changelog", "--json"])
case("dbpath_cmd_vcs_status_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "vcs-status"])
case("dbpath_cmd_vcs_status_ext", ONE, ["--db", "nowhere.db", "vcs-status", "--json"])
case("dbpath_cmd_coord_status", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "coordination", "status", "--json"])
case("dbpath_cmd_scheduler", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "scheduler", "--json"])
case("dbpath_cmd_cap_exemptions", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "capacity", "exemptions", "--json"])
case("dbpath_cmd_audit_log", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "audit", "log", "b-1", "--json"])
case("dbpath_cmd_audit_summary", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "audit", "summary", "--json"])
case("dbpath_cmd_query_list", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "query", "list", "--json"])

# ---- S49.7: write commands and sync modes with --db alt/.beads/beads.db (including CWD-relative input files)
case("dbpath_wr_comments_add", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "comments", "add", "b-1", "added", "--json"])
case("dbpath_wr_comments_add_file", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "comments", "add", "b-1", "--file", "msg.txt", "--json"])
case("dbpath_wr_update_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "update", "b-1", "--title", "Updated alt", "--json"])
case("dbpath_wr_update_file", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "update", "b-1", "--description-file", "msg.txt", "--json"])
case("dbpath_wr_close_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "close", "b-2", "--json"])
case("dbpath_wr_reopen_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "reopen", "b-3", "--json"])
case("dbpath_wr_create_json", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "create", "Created in alt", "--json"])
case("dbpath_wr_create_file", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "create", "From file", "--description-file", "msg.txt", "--json"])
case("dbpath_wr_dep_add", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "add", "b-2", "b-3", "--json"])
case("dbpath_wr_dep_remove", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "remove", "b-1", "b-2", "--json"])
case("dbpath_wr_dep_import", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "dep", "import", "plan.md", "--json"])
case("dbpath_wr_label_add", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "add", "b-2", "urgent", "--json"])
case("dbpath_wr_label_remove", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "remove", "b-1", "backend", "--json"])
case("dbpath_wr_label_rename", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "label", "rename", "ops", "infra", "--json"])
case("dbpath_wr_q_text", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "q", "Quick in alt"])
case("dbpath_wr_defer", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "defer", "b-2", "--json"])
case("dbpath_wr_undefer", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "undefer", "b-2", "--json"])
case("dbpath_wr_delete_file", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "delete", "--from-file", "ids.txt", "--force", "--json"])
case("dbpath_wr_epic_close", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "epic", "close-eligible", "--json"])
case("dbpath_wr_audit_record", DB_TWO_WS, ["@bundle", '@stdin={"id":"int-fixed","kind":"llm_call"}', "--db", "alt/.beads/beads.db", "audit", "record", "--stdin", "--json"])
case("dbpath_wr_sync_status", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--status", "--json"])
case("dbpath_wr_sync_flush", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--flush-only", "--json"])
case("dbpath_wr_sync_flush_force", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--flush-only", "--force", "--json"])
case("dbpath_wr_sync_import", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--import-only", "--json"])
case("dbpath_wr_sync_import_nodb", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--import-only", "--no-db", "--json"])
case("dbpath_wr_sync_reconcile", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "sync", "--reconcile", "--dry-run"])

# ---- S49.8: workspace-optional commands and doctor with --db
case("dbpath_opt_caps_bad_db", ONE, ["--db", "missing/.beads/beads.db", "capabilities", "--json"])
case("dbpath_opt_schema_bad_db", ONE, ["--db", "missing/.beads/beads.db", "schema", "all", "--json"])
case("dbpath_opt_robot_docs_bad_db", ONE, ["--db", "missing/.beads/beads.db", "robot-docs", "guide", "--json"])
case("dbpath_opt_doc_caps_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "capabilities", "--json"])
case("dbpath_opt_doc_caps_bad_db", ONE, ["--db", "missing/.beads/beads.db", "doctor", "capabilities", "--json"])
case("dbpath_opt_doc_robot_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "robot-docs", "--json"])
case("dbpath_opt_doc_robot_bad_db", ONE, ["--db", "missing/.beads/beads.db", "doctor", "robot-docs", "--json"])
case("dbpath_opt_doc_explain_list_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "explain", "--list", "--json"])
case("dbpath_opt_doc_explain_list_bad", ONE, ["--db", "missing/.beads/beads.db", "doctor", "explain", "--list", "--json"])
case("dbpath_opt_doc_health_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "health"])
case("dbpath_opt_doc_health_bad", ONE, ["--db", "missing/.beads/beads.db", "doctor", "health", "--json"])
case("dbpath_opt_doc_ls_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "ls", "--json"])
case("dbpath_opt_doc_ls_bad", ONE, ["--db", "missing/.beads/beads.db", "doctor", "ls", "--json"])
case("dbpath_opt_doc_flat_alt", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "--json"])
case("dbpath_opt_doc_flat_alt_nodb", DB_TWO_WS, ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "--no-db", "--json"])
case("dbpath_opt_doc_flat_bad", ONE, ["--db", "missing/.beads/beads.db", "doctor", "--json"])
