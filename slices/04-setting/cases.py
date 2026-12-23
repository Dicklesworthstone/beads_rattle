# S24: `where`, `version`, `info`, `config` (path, schema, list, get, set, delete/unset, edit).

S_NO_TRACKER = json.dumps({".beads": "x"})
S_NO_TRACKER_HOME = json.dumps({".beads": "x", "~/.keep": ""})
S_EMPTY_TRACKER = json.dumps({".beads/issues.jsonl": ""})

# ---- S24.1 - S24.3: `where`
case("setting_where_text", ONE, ["where"])
case("setting_where_json", ONE, ["where", "--json"])
case("setting_where_quiet", ONE, ["where", "-q"])
case("setting_where_quiet_json", ONE, ["where", "-q", "--json"])
case("setting_where_no_db", ONE, ["where", "--no-db", "--json"])
case("setting_where_no_db_text", ONE, ["where", "--no-db"])
case("setting_where_sub", ONE, ["@in=a/b", "where", "--json"])
case("setting_where_no_tracker", S_NO_TRACKER, ["@bundle", "where", "--json"])
case("setting_where_underscore", json.dumps({".beads": "x", "_beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_beads_dir", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BEADS_DIR=alt/.beads", "where", "--json"])
case("setting_where_beads_dir_text", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BEADS_DIR=alt/.beads", "where"])
case("setting_where_beads_dir_missing", S_NO_TRACKER, ["@bundle", "@BEADS_DIR=nope/.beads", "where", "--json"])
case("setting_where_db_flag", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "where", "--db", "alt/.beads/beads.db", "--json"])
case("setting_where_db_external", ONE, ["where", "--db", "cache/custom.db", "--json"])
case("setting_where_db_external_dir", json.dumps({".beads/issues.jsonl": ONE, "cache/.keep": ""}), ["@bundle", "where", "--db", "cache/custom.db", "--json"])
case("setting_where_env_db", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BEADS_DB=alt/.beads/beads.db", "where", "--json"])
case("setting_where_env_bd_db", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BD_DB=alt/.beads/beads.db", "where", "--json"])
case("setting_where_env_bd_db_nodb", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BD_DB=alt/.beads/beads.db", "where", "--no-db", "--json"])
case("setting_where_env_bd_database", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BD_DATABASE=alt/.beads/beads.db", "where", "--json"])
case("setting_where_worktree", json.dumps({
    "main/.git/worktrees/wt/commondir": "../..\n",
    "main/.beads/issues.jsonl": ONE,
    "main/.beads/config.yaml": "issue_prefix: mainp\n",
    "wt/.git": "gitdir: ../main/.git/worktrees/wt\n",
    "wt/.beads/issues.jsonl": ONE,
}), ["@bundle", "@in=wt", "where", "--json"])
case("setting_where_worktree_no_local", json.dumps({
    "main/.git/worktrees/wt/commondir": "../..\n",
    "main/.beads/issues.jsonl": ONE,
    "main/.beads/config.yaml": "issue_prefix: mainp\n",
    "wt/.git": "gitdir: ../main/.git/worktrees/wt\n",
    ".beads": "x",
}), ["@bundle", "@in=wt", "where", "--json"])
case("setting_where_worktree_own_db", json.dumps({
    "main/.git/worktrees/wt/commondir": "../..\n",
    "main/.beads/issues.jsonl": ONE,
    "main/.beads/config.yaml": "issue_prefix: mainp\n",
    "wt/.git": "gitdir: ../main/.git/worktrees/wt\n",
    "wt/.beads/issues.jsonl": ONE,
    "wt/.beads/config.yaml": "issue_prefix: ownp\n",
    "wt/.beads/beads.db": DATABASES["clean"]["beads.db"],
}), ["@bundle", "@in=wt", "where", "--no-db", "--json"])
case("setting_where_redirect_text", json.dumps({
    ".beads/redirect": "../other/.beads\n",
    "other/.beads/issues.jsonl": ONE,
    "other/.beads/config.yaml": "issue_prefix: redir\n",
}), ["@bundle", "where"])
case("setting_where_redirect_json", json.dumps({
    ".beads/redirect": "../other/.beads\n",
    "other/.beads/issues.jsonl": ONE,
    "other/.beads/config.yaml": "issue_prefix: redir\n",
}), ["@bundle", "where", "--json"])
case("setting_where_redirect_chain", json.dumps({
    ".beads/redirect": "../mid/.beads\n",
    "mid/.beads/redirect": "../../end/.beads\n",
    "end/.beads/issues.jsonl": ONE,
}), ["@bundle", "where", "--json"])
case("setting_where_redirect_self", json.dumps({".beads/redirect": ".\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_redirect_empty", json.dumps({".beads/redirect": "  \n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_redirect_loop", json.dumps({
    ".beads/redirect": "../mid/.beads\n",
    "mid/.beads/redirect": "../../.beads\n",
}), ["@bundle", "where", "--json"])
case("setting_where_redirect_missing", json.dumps({".beads/redirect": "../nope/.beads\n"}), ["@bundle", "where", "--json"])
case("setting_where_redirect_badname", json.dumps({".beads/redirect": "..\n"}), ["@bundle", "where", "--json"])
case("setting_where_redirect_too_long", json.dumps({".beads/redirect": "a" * 4097}), ["@bundle", "where", "--json"])
case("setting_where_meta_custom", json.dumps({".beads/metadata.json": '{"database":"my.db","jsonl_export":"my.jsonl"}', ".beads/my.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_meta_blank", json.dumps({".beads/metadata.json": '{"database":" ","jsonl_export":""}', ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_meta_bad", json.dumps({".beads/metadata.json": '{bad'}), ["@bundle", "where", "--json"])
case("setting_where_beads_jsonl", json.dumps({".beads/beads.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_env_jsonl", ONE, ["@BEADS_JSONL=.beads/alt.jsonl", "where", "--json"])
case("setting_where_cache_dir", ONE, ["@BEADS_CACHE_DIR=cache", "where", "--json"])
case("setting_where_cache_dir_exists", json.dumps({".beads/issues.jsonl": ONE, "cache/.keep": ""}), ["@bundle", "@BEADS_CACHE_DIR=cache", "where", "--json"])
case("setting_where_cache_dir_nodb", ONE, ["@BEADS_CACHE_DIR=cache", "where", "--no-db", "--json"])
case("setting_where_empty", S_EMPTY_TRACKER, ["@bundle", "where", "--json"])
case("setting_where_empty_text", S_EMPTY_TRACKER, ["@bundle", "where"])
case("setting_where_cfg_hyphen", json.dumps({".beads/config.yaml": "issue-prefix: hp\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_cfg_alias", json.dumps({".beads/config.yaml": "prefix: al\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_cfg_env", json.dumps({".beads/issues.jsonl": ONE}), ["@bundle", "@BD_ISSUE_PREFIX=ev", "where", "--json"])
case("setting_where_cfg_user", json.dumps({"~/.config/beads/config.yaml": "issue_prefix: up\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_cfg_legacy", json.dumps({"~/.beads/config.yaml": "issue_prefix: lp\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_cfg_bad", json.dumps({".beads/config.yaml": "a: b: c\n", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_single", json.dumps({".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_hyphen", json.dumps({".beads/issues.jsonl": jsonl(issue("my-app-1a2"), issue("my-app-1a2.1"))}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_mixed", json.dumps({".beads/issues.jsonl": jsonl(issue("a-1"), issue("b-2"))}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_tombstone", json.dumps({".beads/issues.jsonl": jsonl(issue("old-1", status="tombstone"), issue("new-2"))}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_bad_line", json.dumps({".beads/issues.jsonl": "not json\n" + jsonl(issue("good-1a"))}), ["@bundle", "where", "--json"])
case("setting_where_jsonl_upper_id", json.dumps({".beads/issues.jsonl": jsonl(issue("UP-1"))}), ["@bundle", "where", "--json"])
case("setting_where_db_prefixed", stored("prefixed", jsonl(issue("a-1"), issue("b-2")), **{"config.yaml": ""}), ["@bundle", "where", "--no-db", "--json"])
case("setting_where_db_overrides_jsonl", stored("prefixed", ONE, **{"config.yaml": ""}), ["@bundle", "where", "--no-db", "--json"])
case("setting_where_db_first_issue", stored("prefixed_none", "", **{"config.yaml": ""}), ["@bundle", "where", "--no-db", "--json"])
case("setting_where_prefix_ctrl", json.dumps({".beads/config.yaml": 'issue_prefix: "a\\tb"\n', ".beads/issues.jsonl": ONE}), ["@bundle", "where"])
case("setting_where_prefix_ctrl_json", json.dumps({".beads/config.yaml": 'issue_prefix: "a\\tb"\n', ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_ro_dir", json.dumps({".beads/": "mode:555:", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--json"])
case("setting_where_ro_dir_nodb", json.dumps({".beads/": "mode:555:", ".beads/issues.jsonl": ONE}), ["@bundle", "where", "--no-db", "--json"])
case("setting_where_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "where"])
case("setting_where_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "where"])
case("setting_where_tty", ONE, ["@tty", "where"])
case("setting_where_tty_nocolor", ONE, ["@tty", "where", "--no-color"])
case("setting_where_tty_no_color_env", ONE, ["@tty", "@NO_COLOR=1", "where"])
case("setting_where_tty_dumb", ONE, ["@tty", "@TERM=dumb", "where"])
case("setting_where_word", ONE, ["where", "extra"])
case("setting_where_robot", ONE, ["where", "--robot"])

# ---- S24.4: `version`
case("setting_version_text", ONE, ["version"])
case("setting_version_json", ONE, ["version", "--json"])
case("setting_version_quiet", ONE, ["version", "-q"])
case("setting_version_quiet_json", ONE, ["version", "-q", "--json"])
case("setting_version_short", ONE, ["version", "--short"])
case("setting_version_short_flag", ONE, ["version", "-s"])
case("setting_version_short_json", ONE, ["version", "-s", "--json"])
case("setting_version_short_quiet", ONE, ["version", "-s", "-q"])
case("setting_version_short_check", ONE, ["version", "-s", "-c"])
case("setting_version_short_check_json", ONE, ["version", "-s", "-c", "--json"])
case("setting_version_check_json", ONE, ["version", "--check", "--json"])
case("setting_version_no_tracker", S_NO_TRACKER, ["@bundle", "version", "--json"])
case("setting_version_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "version"])
case("setting_version_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "version"])
case("setting_version_tty", ONE, ["@tty", "version"])
case("setting_version_tty_nocolor", ONE, ["@tty", "version", "--no-color"])
case("setting_version_short_tty", ONE, ["@tty", "version", "-s"])
case("setting_version_word", ONE, ["version", "extra"])

# ---- S24.5 - S24.7: `info`
case("setting_info_whats_new", S_NO_TRACKER, ["@bundle", "info", "--whats-new"])
case("setting_info_whats_new_json", S_NO_TRACKER, ["@bundle", "info", "--whats-new", "--json"])
case("setting_info_whats_new_quiet", S_NO_TRACKER, ["@bundle", "info", "--whats-new", "-q"])
case("setting_info_whats_new_quiet_json", S_NO_TRACKER, ["@bundle", "info", "--whats-new", "-q", "--json"])
case("setting_info_thanks", S_NO_TRACKER, ["@bundle", "info", "--thanks"])
case("setting_info_thanks_json", S_NO_TRACKER, ["@bundle", "info", "--thanks", "--json"])
case("setting_info_thanks_quiet", S_NO_TRACKER, ["@bundle", "info", "--thanks", "-q"])
case("setting_info_thanks_quiet_json", S_NO_TRACKER, ["@bundle", "info", "--thanks", "-q", "--json"])
case("setting_info_whats_new_toon", S_NO_TRACKER, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "info", "--whats-new"])
case("setting_info_thanks_tty", S_NO_TRACKER, ["@bundle", "@tty", "info", "--thanks"])
case("setting_info_conflict", ONE, ["info", "--whats-new", "--thanks"])
case("setting_info_text", ONE, ["info"])
case("setting_info_json", ONE, ["info", "--json"])
case("setting_info_quiet", ONE, ["info", "-q"])
case("setting_info_quiet_json", ONE, ["info", "-q", "--json"])
case("setting_info_no_tracker", S_NO_TRACKER, ["@bundle", "info", "--json"])
case("setting_info_no_jsonl", json.dumps({".beads/config.yaml": ""}), ["@bundle", "info", "--no-db"])
case("setting_info_no_jsonl_json", json.dumps({".beads/config.yaml": ""}), ["@bundle", "info", "--no-db", "--json"])
case("setting_info_mixed_jsonl", json.dumps({".beads/issues.jsonl": jsonl(issue("first-1"), issue("second-2"))}), ["@bundle", "info", "--no-db"])
case("setting_info_redirect", json.dumps({
    ".beads/redirect": "../other/.beads\n",
    "other/.beads/issues.jsonl": ONE,
    "other/.beads/config.yaml": "issue_prefix: redir\n",
}), ["@bundle", "info", "--no-db", "--json"])
case("setting_info_ro", json.dumps({".beads/": "mode:555:", ".beads/issues.jsonl": ONE}), ["@bundle", "info", "--json"])
case("setting_info_ro_nodb", json.dumps({".beads/": "mode:555:", ".beads/issues.jsonl": ONE}), ["@bundle", "info", "--no-db", "--json"])
case("setting_info_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "info"])
case("setting_info_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "info"])
case("setting_info_tty", ONE, ["@tty", "info"])
case("setting_info_tty_nocolor", ONE, ["@tty", "info", "--no-color"])
case("setting_info_size_0", json.dumps({".beads/issues.jsonl": ""}), ["@bundle", "info", "--no-db"])
case("setting_info_size_1023", json.dumps({".beads/issues.jsonl": "x" * 1023}), ["@bundle", "info", "--no-db"])
case("setting_info_size_1024", json.dumps({".beads/issues.jsonl": "x" * 1024}), ["@bundle", "info", "--no-db"])
case("setting_info_size_1075", json.dumps({".beads/issues.jsonl": "x" * 1075}), ["@bundle", "info", "--no-db"])
case("setting_info_size_1076", json.dumps({".beads/issues.jsonl": "x" * 1076}), ["@bundle", "info", "--no-db"])
case("setting_info_size_1536", json.dumps({".beads/issues.jsonl": "x" * 1536}), ["@bundle", "info", "--no-db"])
S_INFO_OLD = json.dumps({
    ".beads/issues.jsonl": "old:" + ONE,
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/beads.db-wal": "old:abcd",
    ".beads/.br-db-openers-000000000000000000000000.lock": "old:",
    ".beads/.br_recovery/run-1/old.db": "old:hello",
})
case("setting_info_engine_old_json", S_INFO_OLD, ["@bundle", "@clock=1790000000.5", "info", "--no-db", "--json"])
case("setting_info_engine_old_text", S_INFO_OLD, ["@bundle", "@clock=1790000000.5", "info", "--no-db"])
S_INFO_TRUNC = json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": "issue_prefix: zz\n",
    **{f".beads/.br_recovery/f{n:02d}.db": "old:x" for n in range(51)},
})
case("setting_info_engine_trunc_json", S_INFO_TRUNC, ["@bundle", "info", "--no-db", "--json"])
case("setting_info_engine_trunc_text", S_INFO_TRUNC, ["@bundle", "info", "--no-db"])
case("setting_info_db_clean_text", stored("clean", ONE), ["@bundle", "info"])
case("setting_info_db_clean_nodb_text", stored("clean", ONE), ["@bundle", "info", "--no-db"])
case("setting_info_db_clean_nodb_json", stored("clean", ONE), ["@bundle", "info", "--no-db", "--json"])
case("setting_info_db_schema_text", stored("clean", ONE), ["@bundle", "info", "--no-db", "--schema"])
case("setting_info_db_schema_json", stored("clean", ONE), ["@bundle", "info", "--no-db", "--schema", "--json"])
case("setting_info_db_schema_prefixed", stored("prefixed", ONE, **{"config.yaml": ""}), ["@bundle", "info", "--no-db", "--schema", "--json"])
case("setting_info_db_schema_v12", stored("version_12", ONE), ["@bundle", "info", "--no-db", "--schema", "--json"])
case("setting_info_db_schema_v18", stored("version_18", ONE), ["@bundle", "info", "--no-db", "--schema", "--json"])
case("setting_info_db_schema_v20", stored("version_20", ONE), ["@bundle", "info", "--no-db", "--schema", "--json"])
case("setting_info_db_proj_clean_text", stored("clean", ONE), ["@bundle", "info", "--no-db", "--projections"])
case("setting_info_db_proj_clean_json", stored("clean", ONE), ["@bundle", "info", "--no-db", "--projections", "--json"])
case("setting_info_db_proj_waits", stored("rich_waits", ONE), ["@bundle", "info", "--no-db", "--projections", "--json"])
case("setting_info_db_proj_stale", stored("rich_waits_stale", ONE), ["@bundle", "info", "--no-db", "--projections", "--json"])
case("setting_info_db_proj_stale_text", stored("rich_waits_stale", ONE), ["@bundle", "info", "--no-db", "--projections"])
case("setting_info_db_proj_more", stored("rich_waits_more", ONE), ["@bundle", "info", "--no-db", "--projections", "--json"])
case("setting_info_db_proj_less", stored("rich_waits_less", ONE), ["@bundle", "info", "--no-db", "--projections", "--json"])
case("setting_info_db_both", stored("clean", ONE), ["@bundle", "info", "--no-db", "--schema", "--projections", "--json"])
case("setting_info_nodb_missing_schema", ONE, ["info", "--schema", "--projections", "--json"])
case("setting_info_word", ONE, ["info", "extra"])

# ---- S24.8: `config path`
case("setting_cfg_path_text", ONE, ["config", "path"])
case("setting_cfg_path_json", ONE, ["config", "path", "--json"])
case("setting_cfg_path_quiet", ONE, ["config", "path", "-q"])
case("setting_cfg_path_quiet_json", ONE, ["config", "path", "-q", "--json"])
case("setting_cfg_path_no_tracker", S_NO_TRACKER, ["@bundle", "config", "path"])
case("setting_cfg_path_no_tracker_json", S_NO_TRACKER, ["@bundle", "config", "path", "--json"])
case("setting_cfg_path_user_all", bundle(home={".config/beads/config.yaml": "actor: u\n", ".beads/config.yaml": "actor: l\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "path"])
case("setting_cfg_path_bd_fallback", bundle(home={".config/bd/config.yaml": "actor: x\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "path"])
case("setting_cfg_path_bd_fallback_json", bundle(home={".config/bd/config.yaml": "actor: x\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "path", "--json"])
case("setting_cfg_path_no_project_file", S_EMPTY_TRACKER, ["@bundle", "config", "path"])
case("setting_cfg_path_redirect", json.dumps({
    ".beads/redirect": "../other/.beads\n",
    "other/.beads/config.yaml": "issue_prefix: r\n",
}), ["@bundle", "config", "path", "--json"])
case("setting_cfg_path_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "path"])
case("setting_cfg_path_tty", ONE, ["@tty", "config", "path"])
case("setting_cfg_path_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "path"])
case("setting_cfg_path_word", ONE, ["config", "path", "extra"])

# ---- S24.9: `config schema`
case("setting_cfg_schema_text", ONE, ["config", "schema"])
case("setting_cfg_schema_json", ONE, ["config", "schema", "--json"])
case("setting_cfg_schema_fmt_text", ONE, ["config", "schema", "--format", "text"])
case("setting_cfg_schema_fmt_json", ONE, ["config", "schema", "--format", "json"])
case("setting_cfg_schema_fmt_toon", ONE, ["config", "schema", "--format", "toon"])
case("setting_cfg_schema_json_fmt_text", ONE, ["config", "schema", "--json", "--format", "text"])
case("setting_cfg_schema_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "schema"])
case("setting_cfg_schema_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "schema"])
case("setting_cfg_schema_quiet", ONE, ["config", "schema", "-q"])
case("setting_cfg_schema_quiet_json", ONE, ["config", "schema", "-q", "--json"])
case("setting_cfg_schema_tty", ONE, ["@tty", "config", "schema"])
case("setting_cfg_schema_fmt_bad", ONE, ["config", "schema", "--format", "bogus"])
case("setting_cfg_schema_word", ONE, ["config", "schema", "extra"])

# ---- S24.10: `config list`
S_FULL_CFG = bundle(
    home={
        ".beads/config.yaml": "actor: leg\ndefault_priority: 1\ncustom_leg: a\n",
        ".config/beads/config.yaml": "actor: usr\ndefault_type: bug\ncustom_usr: b\n",
    },
    **{
        "issues.jsonl": ONE,
        "config.yaml": "issue-prefix: proj\nmin_hash_length: 4\ndisplay:\n  color: false\nexternal_projects:\n  My-App: ../my-app\n",
    },
)
case("setting_cfg_list_text", ONE, ["config", "list"])
case("setting_cfg_list_json", ONE, ["config", "list", "--json"])
case("setting_cfg_list_quiet", ONE, ["config", "list", "-q"])
case("setting_cfg_list_quiet_json", ONE, ["config", "list", "-q", "--json"])
case("setting_cfg_list_full_text", S_FULL_CFG, ["@bundle", "config", "list"])
case("setting_cfg_list_full_json", S_FULL_CFG, ["@bundle", "config", "list", "--json"])
case("setting_cfg_list_env_json", S_FULL_CFG, ["@bundle", "@BD_ACTOR=envact", "@BD_SYNC_AUTO_FLUSH=false", "@BEADS_FLUSH_DEBOUNCE=2s", "@BEADS_IDENTITY=id1", "@BEADS_REMOTE_SYNC_INTERVAL=30s", "@BEADS_AUTO_START_DAEMON=true", "@USER=bob", "config", "list", "--json"])
case("setting_cfg_list_env_user", ONE, ["@USER=bob", "config", "list"])
case("setting_cfg_list_cli_json", S_FULL_CFG, ["@bundle", "config", "list", "--actor", "cliact", "--no-db", "--no-daemon", "--no-auto-flush", "--no-auto-import", "--lock-timeout", "5000", "--no-color", "--json"])
case("setting_cfg_list_db_layer", stored("rich_config", ONE, **{"config.yaml": ""}), ["@bundle", "config", "list", "--no-db", "--json"])
case("setting_cfg_list_jsonl_infer", json.dumps({".beads/issues.jsonl": jsonl(issue("inf-1"))}), ["@bundle", "config", "list", "--json"])
case("setting_cfg_list_no_tracker", S_NO_TRACKER, ["@bundle", "config", "list"])
case("setting_cfg_list_no_tracker_json", S_NO_TRACKER, ["@bundle", "config", "list", "--json"])
case("setting_cfg_list_project_text", S_FULL_CFG, ["@bundle", "config", "list", "--project"])
case("setting_cfg_list_project_json", S_FULL_CFG, ["@bundle", "config", "list", "--project", "--json"])
case("setting_cfg_list_project_empty", S_EMPTY_TRACKER, ["@bundle", "config", "list", "--project"])
case("setting_cfg_list_project_none", S_NO_TRACKER, ["@bundle", "config", "list", "--project"])
case("setting_cfg_list_project_none_json", S_NO_TRACKER, ["@bundle", "config", "list", "--project", "--json"])
case("setting_cfg_list_user_text", S_FULL_CFG, ["@bundle", "config", "list", "--user"])
case("setting_cfg_list_user_json", S_FULL_CFG, ["@bundle", "config", "list", "--user", "--json"])
case("setting_cfg_list_user_empty", ONE, ["config", "list", "--user"])
case("setting_cfg_list_user_bd", bundle(home={".config/bd/config.yaml": "actor: bdusr\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "list", "--user"])
case("setting_cfg_list_seq", json.dumps({".beads/config.yaml": "tags: [a, b]\nempty_val: null\n", ".beads/issues.jsonl": ONE}), ["@bundle", "config", "list", "--project", "--json"])
case("setting_cfg_list_toon", S_FULL_CFG, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("setting_cfg_list_env_fmt_json", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "list"])
case("setting_cfg_list_tty", S_FULL_CFG, ["@bundle", "@tty", "config", "list"])
case("setting_cfg_list_tty_nocolor", S_FULL_CFG, ["@bundle", "@tty", "config", "list", "--no-color"])
case("setting_cfg_list_conflict", ONE, ["config", "list", "--project", "--user"])
case("setting_cfg_list_word", ONE, ["config", "list", "extra"])
case("setting_cfg_list_bad_yaml", json.dumps({".beads/config.yaml": "a: b: c\n"}), ["@bundle", "config", "list", "--json"])
case("setting_cfg_list_odd_yaml", json.dumps({".beads/config.yaml": "a: &ref x\nb: *ref\n"}), ["@bundle", "config", "list", "--json"])

# ---- S24.11: `config get`
case("setting_cfg_get_text", ONE, ["config", "get", "issue_prefix"])
case("setting_cfg_get_json", ONE, ["config", "get", "issue_prefix", "--json"])
case("setting_cfg_get_quiet", ONE, ["config", "get", "issue_prefix", "-q"])
case("setting_cfg_get_quiet_json", ONE, ["config", "get", "issue_prefix", "-q", "--json"])
case("setting_cfg_get_hyphen", S_FULL_CFG, ["@bundle", "config", "get", "issue-prefix"])
case("setting_cfg_get_upper", S_FULL_CFG, ["@bundle", "config", "get", "ISSUE_PREFIX", "--json"])
case("setting_cfg_get_startup", S_FULL_CFG, ["@bundle", "config", "get", "display.color"])
case("setting_cfg_get_ext", S_FULL_CFG, ["@bundle", "config", "get", "external-projects.My-App", "--json"])
case("setting_cfg_get_ext_miss", S_FULL_CFG, ["@bundle", "config", "get", "external_projects.my-app", "--json"])
case("setting_cfg_get_missing_text", ONE, ["config", "get", "no_such_key"])
case("setting_cfg_get_missing_quiet", ONE, ["config", "get", "no_such_key", "-q"])
case("setting_cfg_get_missing_json", ONE, ["config", "get", "no_such_key", "--json"])
case("setting_cfg_get_db_json", ONE, ["config", "get", "db", "--json"])
case("setting_cfg_get_db_exists", stored("clean", ONE), ["@bundle", "config", "get", "db", "--no-db", "--json"])
case("setting_cfg_get_db_notracker", S_NO_TRACKER, ["@bundle", "config", "get", "db", "--json"])
case("setting_cfg_get_db_set", ONE, ["config", "get", "db", "--db", ".beads/custom.db", "--json"])
case("setting_cfg_get_env", ONE, ["@BD_ACTOR=alice", "config", "get", "actor"])
case("setting_cfg_get_default", S_NO_TRACKER, ["@bundle", "config", "get", "issue_prefix"])
case("setting_cfg_get_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "get", "issue_prefix"])
case("setting_cfg_get_tty", ONE, ["@tty", "config", "get", "issue_prefix"])
case("setting_cfg_get_tty_nocolor", ONE, ["@tty", "config", "get", "issue_prefix", "--no-color"])
case("setting_cfg_get_no_key", ONE, ["config", "get"])
case("setting_cfg_get_two_keys", ONE, ["config", "get", "a", "b"])

# ---- S24.12: `config set`
case("setting_cfg_set_eq_text", ONE, ["config", "set", "actor=alice"])
case("setting_cfg_set_eq_json", ONE, ["config", "set", "actor=alice", "--json"])
case("setting_cfg_set_two_json", ONE, ["config", "set", "actor", "alice", "--json"])
case("setting_cfg_set_two_text", ONE, ["config", "set", "actor", "alice"])
case("setting_cfg_set_update", ONE, ["config", "set", "issue_prefix=newp", "--json"])
case("setting_cfg_set_nested", ONE, ["config", "set", "display.color=false", "--json"])
case("setting_cfg_set_nested_add", json.dumps({".beads/config.yaml": "display:\n  color: false\nactor: a\n"}), ["@bundle", "config", "set", "display.width=80", "--no-db", "--json"])
case("setting_cfg_set_nested_overwrite", json.dumps({".beads/config.yaml": "display: old\n"}), ["@bundle", "config", "set", "display.color=false", "--no-db", "--json"])
case("setting_cfg_set_ext", ONE, ["config", "set", "external-projects.app.v1=../app", "--no-db", "--json"])
case("setting_cfg_set_types_int", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "default_priority=3", "--no-db", "--json"])
case("setting_cfg_set_types_int_zeros", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "min_hash_length=04", "--no-db", "--json"])
case("setting_cfg_set_types_bool", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "no_db=true", "--no-db", "--json"])
case("setting_cfg_set_types_null", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor=null", "--no-db", "--json"])
case("setting_cfg_set_types_float", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "max_collision_prob=0.25", "--no-db", "--json"])
case("setting_cfg_set_str_empty", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor=", "--no-db", "--json"])
case("setting_cfg_set_str_eq", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor=a=b", "--no-db", "--json"])
case("setting_cfg_set_str_colon", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", "a: b", "--no-db", "--json"])
case("setting_cfg_set_str_hash", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", "a #b", "--no-db", "--json"])
case("setting_cfg_set_str_boolword", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", "True", "--no-db", "--json"])
case("setting_cfg_set_str_yes", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", "yes", "--no-db", "--json"])
case("setting_cfg_set_str_space", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", " lead", "--no-db", "--json"])
case("setting_cfg_set_comments", json.dumps({".beads/config.yaml": "# a comment\nissue_prefix: zz\n"}), ["@bundle", "config", "set", "actor=alice", "--no-db", "--json"])
case("setting_cfg_set_new_file", S_EMPTY_TRACKER, ["@bundle", "config", "set", "actor=alice", "--no-db", "--json"])
case("setting_cfg_set_unknown_none", ONE, ["config", "set", "foo=bar", "--no-db", "--json"])
case("setting_cfg_set_unknown_nearest", ONE, ["config", "set", "id.prefix=foo", "--no-db", "--json"])
case("setting_cfg_set_unknown_multi", ONE, ["config", "set", "auto.flush=false", "--no-db", "--json"])
case("setting_cfg_set_bad_prefix", ONE, ["config", "set", "issue_prefix=---", "--no-db", "--json"])
case("setting_cfg_set_no_args", ONE, ["config", "set"])
case("setting_cfg_set_no_eq", ONE, ["config", "set", "badarg", "--no-db"])
case("setting_cfg_set_three_args", ONE, ["config", "set", "a", "b", "c"])
case("setting_cfg_set_no_db", ONE, ["config", "set", "actor=alice", "--no-db", "--json"])
case("setting_cfg_set_no_tracker", S_NO_TRACKER_HOME, ["@bundle", "config", "set", "actor=alice", "--json"])
case("setting_cfg_set_quiet", ONE, ["config", "set", "actor=alice", "--no-db", "-q"])
case("setting_cfg_set_quiet_json", ONE, ["config", "set", "actor=alice", "--no-db", "-q", "--json"])
case("setting_cfg_set_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "set", "actor=alice", "--no-db"])
case("setting_cfg_set_tty", ONE, ["@tty", "config", "set", "actor=alice", "--no-db"])
case("setting_cfg_set_tty_nocolor", ONE, ["@tty", "config", "set", "actor=alice", "--no-db", "--no-color"])
case("setting_cfg_set_symlink", json.dumps({".beads/real.yaml": "actor: x\n", ".beads/config.yaml": "link:real.yaml"}), ["@bundle", "config", "set", "actor=y", "--no-db"])
case("setting_cfg_set_odd_val", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", "a\nb", "--no-db", "--json"])
case("setting_cfg_set_odd_yaml", json.dumps({".beads/config.yaml": "tags:\n  - one\n  - two\n"}), ["@bundle", "config", "set", "actor=alice", "--no-db", "--json"])

# ---- S24.13: `config delete` / `config unset`
case("setting_cfg_del_text", ONE, ["config", "delete", "issue_prefix", "--no-db"])
case("setting_cfg_del_json", ONE, ["config", "delete", "issue_prefix", "--no-db", "--json"])
case("setting_cfg_del_quiet", ONE, ["config", "delete", "issue_prefix", "--no-db", "-q"])
case("setting_cfg_del_quiet_json", ONE, ["config", "delete", "issue_prefix", "--no-db", "-q", "--json"])
case("setting_cfg_del_keep_other", json.dumps({".beads/config.yaml": "issue_prefix: zz\nactor: alice\n"}), ["@bundle", "config", "delete", "issue_prefix", "--no-db", "--json"])
case("setting_cfg_del_nested", json.dumps({".beads/config.yaml": "display:\n  color: true\nactor: a\n"}), ["@bundle", "config", "delete", "display.color", "--no-db", "--json"])
case("setting_cfg_del_alias", json.dumps({".beads/config.yaml": "issue-prefix: zz\n"}), ["@bundle", "config", "delete", "issue_prefix", "--no-db", "--json"])
case("setting_cfg_del_ext", json.dumps({".beads/config.yaml": "external-projects.app.v1: ../a\nactor: a\n"}), ["@bundle", "config", "delete", "external_projects.app.v1", "--no-db", "--json"])
case("setting_cfg_del_user", bundle(home={".config/beads/config.yaml": "actor: u\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "delete", "actor", "--no-db", "--json"])
case("setting_cfg_del_legacy_user", bundle(home={".beads/config.yaml": "actor: l\n"}, **{"issues.jsonl": ONE}), ["@bundle", "config", "delete", "actor", "--no-db", "--json"])
case("setting_cfg_del_both_proj_user", bundle(home={".config/beads/config.yaml": "actor: u\n"}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nactor: p\n"}), ["@bundle", "config", "delete", "actor", "--no-db"])
case("setting_cfg_del_missing_text", ONE, ["config", "delete", "nope", "--no-db"])
case("setting_cfg_del_missing_json", ONE, ["config", "delete", "nope", "--no-db", "--json"])
case("setting_cfg_del_unset", ONE, ["config", "unset", "issue_prefix", "--no-db", "--json"])
case("setting_cfg_del_notracker_text", S_NO_TRACKER_HOME, ["@bundle", "config", "delete", "nope"])
case("setting_cfg_del_notracker_json", S_NO_TRACKER_HOME, ["@bundle", "config", "delete", "nope", "--json"])
case("setting_cfg_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "delete", "issue_prefix", "--no-db"])
case("setting_cfg_del_tty", ONE, ["@tty", "config", "delete", "issue_prefix", "--no-db"])
case("setting_cfg_del_tty_nocolor", ONE, ["@tty", "config", "delete", "issue_prefix", "--no-db", "--no-color"])
case("setting_cfg_del_bad_yaml", json.dumps({".beads/config.yaml": "a: b: c\n"}), ["@bundle", "config", "delete", "a", "--no-db"])
case("setting_cfg_del_symlink", json.dumps({".beads/real.yaml": "actor: x\n", ".beads/config.yaml": "link:real.yaml"}), ["@bundle", "config", "delete", "actor", "--no-db"])
case("setting_cfg_del_no_key", ONE, ["config", "delete"])
case("setting_cfg_del_two_keys", ONE, ["config", "delete", "a", "b"])
case("setting_cfg_del_with_db", ONE, ["config", "delete", "issue_prefix", "--json"])

# ---- S24.14: `config edit`
case("setting_cfg_edit_dir", bundle(home={".config/beads/config.yaml/x": ""}, **{"issues.jsonl": ONE}), ["@bundle", "config", "edit"])
case("setting_cfg_edit_extra", ONE, ["config", "edit", "extra"])
