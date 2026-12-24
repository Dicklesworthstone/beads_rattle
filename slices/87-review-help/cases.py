# S107 (review of S37 & S24.4): `--help`, `-h`, `help`, `--version`, `-V`, `version`, and clap 4.6.7 texts.
# Covers all 102 commands/groups (`root` + 101 subcommands/groups) across `--help`, `-h`, `help CMD`, `CMD help SUB`,
# `CMD help help`, `@COLUMNS` (40/100/200), `@tty`/colors, `br --version`/`-V`/`version` (all flags/env/tty/config),
# nonexistent `help` commands, env var substitution (all 6 env commands in long+short+help), post-slice-17 options
# before `--help`/`-h`, and no-write verification on write commands.

_RH_COMMANDS = [
    [],
    ["agents"],
    ["audit"],
    ["blocked"],
    ["capabilities"],
    ["capacity"],
    ["changelog"],
    ["close"],
    ["comments"],
    ["completions"],
    ["config"],
    ["coordination"],
    ["count"],
    ["create"],
    ["defer"],
    ["delete"],
    ["dep"],
    ["doctor"],
    ["epic"],
    ["gate"],
    ["graph"],
    ["history"],
    ["info"],
    ["init"],
    ["label"],
    ["lint"],
    ["list"],
    ["orphans"],
    ["q"],
    ["query"],
    ["ready"],
    ["reopen"],
    ["robot-docs"],
    ["scheduler"],
    ["schema"],
    ["search"],
    ["show"],
    ["stale"],
    ["stats"],
    ["status"],
    ["sync"],
    ["undefer"],
    ["update"],
    ["vcs-status"],
    ["upgrade"],
    ["version"],
    ["where"],
    ["audit", "record"],
    ["audit", "coordination"],
    ["audit", "label"],
    ["audit", "log"],
    ["audit", "summary"],
    ["capacity", "exempt"],
    ["capacity", "renew"],
    ["capacity", "revoke"],
    ["capacity", "exemptions"],
    ["comments", "add"],
    ["comments", "list"],
    ["config", "list"],
    ["config", "get"],
    ["config", "schema"],
    ["config", "set"],
    ["config", "delete"],
    ["config", "edit"],
    ["config", "path"],
    ["coordination", "status"],
    ["dep", "add"],
    ["dep", "import"],
    ["dep", "remove"],
    ["dep", "list"],
    ["dep", "tree"],
    ["dep", "cycles"],
    ["doctor", "capabilities"],
    ["doctor", "robot-docs"],
    ["doctor", "health"],
    ["doctor", "ls"],
    ["doctor", "undo"],
    ["doctor", "migrate-schema"],
    ["doctor", "explain"],
    ["epic", "status"],
    ["epic", "close-eligible"],
    ["gate", "report"],
    ["gate", "list"],
    ["history", "list"],
    ["history", "diff"],
    ["history", "restore"],
    ["history", "prune"],
    ["label", "add"],
    ["label", "remove"],
    ["label", "list"],
    ["label", "list-all"],
    ["label", "rename"],
    ["query", "save"],
    ["query", "run"],
    ["query", "list"],
    ["query", "delete"],
    ["robot-docs", "guide"],
    ["doctor", "migrate-schema", "recover"],
    ["doctor", "migrate-schema", "plan"],
    ["doctor", "migrate-schema", "apply"],
    ["doctor", "migrate-schema", "undo"],
    ["doctor", "migrate-schema", "heal"],
]

_RH_GROUPS = [
    [],
    ["audit"],
    ["capacity"],
    ["comments"],
    ["config"],
    ["coordination"],
    ["dep"],
    ["doctor"],
    ["doctor", "migrate-schema"],
    ["epic"],
    ["gate"],
    ["history"],
    ["label"],
    ["query"],
    ["robot-docs"],
]

def _rh_tag(words):
    return "_".join(words).replace("-", "_") or "root"

# 1. All 102 commands & groups with `--help` (long help)
for _w in _RH_COMMANDS:
    case(f"revhelp_long_{_rh_tag(_w)}", "", _w + ["--help"])

# 2. All 102 commands & groups with `-h` (short help — catches all 70 commands slice 17 skipped)
for _w in _RH_COMMANDS:
    case(f"revhelp_short_{_rh_tag(_w)}", "", _w + ["-h"])

# 3. All 102 commands & groups with `help <cmd...>`
for _w in _RH_COMMANDS:
    case(f"revhelp_word_{_rh_tag(_w)}", "", ["help"] + _w)

# 4. All 55 depth-2 and depth-3 subcommands via `<group> help <sub>`, plus `doctor help migrate-schema <leaf>` (60 cases)
for _w in _RH_COMMANDS:
    if len(_w) == 2:
        case(f"revhelp_sub_{_rh_tag(_w)}", "", [_w[0], "help", _w[1]])
    elif len(_w) == 3:
        case(f"revhelp_sub_{_rh_tag(_w)}", "", [_w[0], _w[1], "help", _w[2]])
        case(f"revhelp_sub2_{_rh_tag(_w)}", "", [_w[0], "help", _w[1], _w[2]])

# 5. All 15 groups with `<group> help help` (15 cases)
for _g in _RH_GROUPS:
    case(f"revhelp_gmeta_{_rh_tag(_g)}", "", _g + ["help", "help"])

# 6. `@COLUMNS` = 40, 100, 200 on help (pipe and `@tty`) and `version` (pipe and `@tty`)
for _col in (40, 100, 200):
    case(f"revhelp_col_{_col}_root_long", "", [f"@COLUMNS={_col}", "--help"])
    case(f"revhelp_col_{_col}_root_tty", "", ["@tty", f"@COLUMNS={_col}", "--help"])
    case(f"revhelp_col_{_col}_sync_long", "", [f"@COLUMNS={_col}", "sync", "--help"])
    case(f"revhelp_col_{_col}_sync_tty", "", ["@tty", f"@COLUMNS={_col}", "sync", "--help"])
    case(f"revhelp_col_{_col}_create_long", "", [f"@COLUMNS={_col}", "create", "--help"])
    case(f"revhelp_col_{_col}_create_short", "", [f"@COLUMNS={_col}", "create", "-h"])
    case(f"revhelp_col_{_col}_update_long", "", [f"@COLUMNS={_col}", "update", "--help"])
    case(f"revhelp_col_{_col}_list_short", "", [f"@COLUMNS={_col}", "list", "-h"])
    case(f"revhelp_col_{_col}_word_sync", "", [f"@COLUMNS={_col}", "help", "sync"])
    case(f"revhelp_col_{_col}_doc_ms_heal", "", [f"@COLUMNS={_col}", "doctor", "migrate-schema", "heal", "--help"])
    case(f"revhelp_col_{_col}_ver_flag", "", [f"@COLUMNS={_col}", "--version"])
    case(f"revhelp_col_{_col}_ver_pipe", "", [f"@COLUMNS={_col}", "version"])
    case(f"revhelp_col_{_col}_ver_tty", "", ["@tty", f"@COLUMNS={_col}", "version"])
    case(f"revhelp_col_{_col}_ver_json", "", [f"@COLUMNS={_col}", "version", "--json"])

# 7. Terminal (`@tty`) and color controls on help and `--version`/`-V`
for _name, _args in (
    ("tty_root_short", ["@tty", "-h"]),
    ("tty_help_word", ["@tty", "help"]),
    ("tty_help_list", ["@tty", "help", "list"]),
    ("tty_create_long", ["@tty", "create", "--help"]),
    ("tty_create_short", ["@tty", "create", "-h"]),
    ("tty_update_long", ["@tty", "update", "--help"]),
    ("tty_update_short", ["@tty", "update", "-h"]),
    ("tty_doctor_long", ["@tty", "doctor", "--help"]),
    ("tty_doctor_short", ["@tty", "doctor", "-h"]),
    ("tty_doc_ms_heal", ["@tty", "doctor", "migrate-schema", "heal", "--help"]),
    ("tty_dep_list_short", ["@tty", "dep", "list", "-h"]),
    ("tty_ver_short_flag", ["@tty", "-V"]),
    ("tty_nocolor_empty", ["@tty", "@NO_COLOR=", "sync", "--help"]),
    ("tty_nocolor_one", ["@tty", "@NO_COLOR=1", "sync", "--help"]),
    ("tty_nocolor_flag", ["@tty", "--no-color", "sync", "--help"]),
    ("tty_term_dumb", ["@tty", "@TERM=dumb", "sync", "--help"]),
    ("tty_term_dumb_upper", ["@tty", "@TERM=DUMB", "sync", "--help"]),
    ("tty_term_unknown", ["@tty", "@TERM=unknown", "sync", "--help"]),
    ("tty_term_empty", ["@tty", "@TERM=", "sync", "--help"]),
    ("tty_xterm_root_long", ["@tty", "@TERM=xterm-256color", "--help"]),
    ("tty_xterm_root_short", ["@tty", "@TERM=xterm-256color", "-h"]),
    ("tty_xterm_sync_long", ["@tty", "@TERM=xterm-256color", "sync", "--help"]),
    ("tty_xterm_sync_short", ["@tty", "@TERM=xterm-256color", "sync", "-h"]),
    ("tty_xterm_create_long", ["@tty", "@TERM=xterm-256color", "create", "--help"]),
    ("tty_xterm_create_short", ["@tty", "@TERM=xterm-256color", "create", "-h"]),
    ("tty_xterm_create_env_nl", [
        "@tty", "@TERM=xterm-256color", "@BR_AGENT_NAME=a\nOptions:\n  --fake", "create", "--help",
    ]),
    ("tty_xterm_comp_long", ["@tty", "@TERM=xterm-256color", "completions", "--help"]),
    ("tty_xterm_list_long", ["@tty", "@TERM=xterm-256color", "list", "--help"]),
    ("tty_xterm_list_short", ["@tty", "@TERM=xterm-256color", "list", "-h"]),
    ("tty_xterm_gate_report", ["@tty", "@TERM=xterm-256color", "gate", "report", "--help"]),
    ("tty_xterm_cap_exempt", ["@tty", "@TERM=xterm-256color", "capacity", "exempt", "--help"]),
    ("tty_xterm_doc_ms_apply", ["@tty", "@TERM=xterm-256color", "doctor", "migrate-schema", "apply", "--help"]),
    ("tty_xterm_help_help", ["@tty", "@TERM=xterm-256color", "help", "help"]),
    ("tty_xterm_doc_ms_help_help", ["@tty", "@TERM=xterm-256color", "doctor", "migrate-schema", "help", "help"]),
    ("tty_xterm_word_sync", ["@tty", "@TERM=xterm-256color", "help", "sync"]),
    ("tty_xterm_ver_long", ["@tty", "@TERM=xterm-256color", "--version"]),
    ("tty_xterm_ver_short", ["@tty", "@TERM=xterm-256color", "-V"]),
    ("tty_xterm_nocolor_one", ["@tty", "@TERM=xterm-256color", "@NO_COLOR=1", "sync", "--help"]),
    ("tty_xterm_nocolor_empty", ["@tty", "@TERM=xterm-256color", "@NO_COLOR=", "sync", "--help"]),
    ("tty_xterm_nocolor_flag", ["@tty", "@TERM=xterm-256color", "--no-color", "sync", "--help"]),
    ("pipe_xterm_sync_long", ["@TERM=xterm-256color", "sync", "--help"]),
    ("tty_help_bogus", ["@tty", "help", "nonexistent"]),
):
    case(f"revhelp_{_name}", "", _args)

# 8. `br --version`, `br -V`, and `br version` (full flag, env, tty, and config matrix)
for _name, _args in (
    ("ver_flag_long", ["--version"]),
    ("ver_flag_short", ["-V"]),
    ("ver_flag_nocolor", ["--no-color", "--version"]),
    ("ver_flag_env_json", ["@BR_OUTPUT_FORMAT=json", "--version"]),
    ("ver_flag_env_toon", ["@BR_OUTPUT_FORMAT=toon", "-V"]),
    ("ver_flag_tty_nocolor", ["@tty", "@NO_COLOR=1", "--version"]),
    ("ver_flag_tty_dumb", ["@tty", "@TERM=dumb", "-V"]),
    ("ver_cmd_plain", ["version"]),
    ("ver_cmd_json", ["version", "--json"]),
    ("ver_cmd_quiet", ["version", "-q"]),
    ("ver_cmd_quiet_json", ["version", "-q", "--json"]),
    ("ver_cmd_short", ["version", "--short"]),
    ("ver_cmd_s", ["version", "-s"]),
    ("ver_cmd_short_json", ["version", "--short", "--json"]),
    ("ver_cmd_short_quiet", ["version", "--short", "-q"]),
    ("ver_cmd_short_json_quiet", ["version", "--short", "--json", "-q"]),
    ("ver_cmd_short_check_json_quiet", ["version", "-s", "-c", "--json", "-q"]),
    ("ver_cmd_short_check_quiet", ["version", "-s", "-c", "-q"]),
    ("ver_cmd_env_json", ["@BR_OUTPUT_FORMAT=json", "version"]),
    ("ver_cmd_env_toon", ["@BR_OUTPUT_FORMAT=toon", "version"]),
    ("ver_cmd_env_text", ["@BR_OUTPUT_FORMAT=text", "version"]),
    ("ver_cmd_env_plain", ["@BR_OUTPUT_FORMAT=plain", "version"]),
    ("ver_cmd_env_csv", ["@BR_OUTPUT_FORMAT=csv", "version"]),
    ("ver_cmd_env_bad_fallback_toon", ["@BR_OUTPUT_FORMAT=invalid", "@TOON_DEFAULT_FORMAT=toon", "version"]),
    ("ver_cmd_env_text_over_toon", ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "version"]),
    ("ver_cmd_env_toon_cli_json", ["@BR_OUTPUT_FORMAT=toon", "version", "--json"]),
    ("ver_cmd_env_json_short_quiet", ["@BR_OUTPUT_FORMAT=json", "version", "--short", "-q"]),
    ("ver_cmd_env_toon_short_quiet", ["@BR_OUTPUT_FORMAT=toon", "version", "--short", "-q"]),
    ("ver_cmd_tty_rich", ["@tty", "version"]),
    ("ver_cmd_tty_nocolor_flag", ["@tty", "version", "--no-color"]),
    ("ver_cmd_tty_nocolor_one", ["@tty", "@NO_COLOR=1", "version"]),
    ("ver_cmd_tty_nocolor_empty", ["@tty", "@NO_COLOR=", "version"]),
    ("ver_cmd_tty_term_dumb", ["@tty", "@TERM=dumb", "version"]),
    ("ver_cmd_tty_term_dumb_upper", ["@tty", "@TERM=DUMB", "version"]),
    ("ver_cmd_tty_term_unknown", ["@tty", "@TERM=unknown", "version"]),
    ("ver_cmd_tty_term_empty", ["@tty", "@TERM=", "version"]),
    ("ver_cmd_tty_term_xterm", ["@tty", "@TERM=xterm", "version"]),
    ("ver_cmd_tty_term_xterm256", ["@tty", "@TERM=xterm-256color", "version"]),
    ("ver_cmd_tty_env_text", ["@tty", "@BR_OUTPUT_FORMAT=text", "version"]),
    ("ver_cmd_tty_env_plain", ["@tty", "@BR_OUTPUT_FORMAT=plain", "version"]),
    ("ver_cmd_tty_env_csv", ["@tty", "@BR_OUTPUT_FORMAT=csv", "version"]),
    ("ver_cmd_tty_tdf_text", ["@tty", "@TOON_DEFAULT_FORMAT=text", "version"]),
    ("ver_cmd_tty_env_json", ["@tty", "@BR_OUTPUT_FORMAT=json", "version"]),
    ("ver_cmd_tty_env_toon", ["@tty", "@BR_OUTPUT_FORMAT=toon", "version"]),
    ("ver_cmd_tty_quiet", ["@tty", "version", "-q"]),
    ("ver_cmd_tty_json", ["@tty", "version", "--json"]),
    ("ver_cmd_tty_short", ["@tty", "version", "--short"]),
    ("ver_cmd_tty_short_json_quiet", ["@tty", "version", "--short", "--json", "-q"]),
    ("ver_cmd_globals_ok", ["--no-db", "--allow-stale", "--no-auto-import", "--no-auto-flush", "--no-daemon", "-vv", "version"]),
    ("ver_cmd_bad_db_path_ok", ["--db", "/nonexistent/beads.db", "version"]),
    ("ver_cmd_empty_db_err", ["--db", "", "version"]),
    ("ver_cmd_bogus_opt_err", ["version", "--bogus"]),
    ("ver_cmd_extra_arg_err", ["version", "extra"]),
):
    case(f"revhelp_{_name}", "", _args)

case("revhelp_ver_no_tracker_plain", json.dumps({}), ["@bundle", "version"])
case("revhelp_ver_no_tracker_tty", json.dumps({}), ["@bundle", "@tty", "version"])
case("revhelp_ver_cfg_nocolor_tty",
     json.dumps({".beads/config.yaml": "display:\n  color: false\n"}),
     ["@bundle", "@tty", "version"])
case("revhelp_ver_cfg_json_ignored",
     json.dumps({".beads/config.yaml": "json: true\n"}),
     ["@bundle", "version"])
case("revhelp_ver_cfg_corrupt_ok",
     json.dumps({".beads/config.yaml": ":\t:\n", ".beads/issues.jsonl": "{\n"}),
     ["@bundle", "version"])

# 9. `help` of nonexistent commands (root, every group, typos, extra words, flags, odd UTF-8)
for _name, _args in (
    ("missing_root_bogus", ["help", "nonexistent"]),
    ("missing_root_typo_list", ["help", "lst"]),
    ("missing_root_typo_sync", ["help", "syn"]),
    ("missing_audit_bogus", ["audit", "help", "bogus"]),
    ("missing_capacity_bogus", ["capacity", "help", "bogus"]),
    ("missing_comments_bogus", ["comments", "help", "bogus"]),
    ("missing_config_bogus", ["config", "help", "bogus"]),
    ("missing_coord_bogus", ["coordination", "help", "bogus"]),
    ("missing_dep_bogus", ["dep", "help", "bogus"]),
    ("missing_dep_typo", ["dep", "help", "cyc"]),
    ("missing_doctor_bogus", ["doctor", "help", "bogus"]),
    ("missing_doc_ms_bogus", ["doctor", "migrate-schema", "help", "bogus"]),
    ("missing_epic_bogus", ["epic", "help", "bogus"]),
    ("missing_gate_bogus", ["gate", "help", "bogus"]),
    ("missing_history_bogus", ["history", "help", "bogus"]),
    ("missing_label_bogus", ["label", "help", "bogus"]),
    ("missing_query_bogus", ["query", "help", "bogus"]),
    ("missing_robot_docs_bogus", ["robot-docs", "help", "bogus"]),
    ("missing_help_doc_ms_bogus", ["help", "doctor", "migrate-schema", "bogus"]),
    ("missing_help_ver_extra", ["help", "version", "extra"]),
    ("missing_help_help_bogus", ["help", "help", "bogus"]),
    ("missing_dep_help_help_bogus", ["dep", "help", "help", "bogus"]),
    ("missing_bogus_flag_long", ["nonexistent", "--help"]),
    ("missing_bogus_flag_short", ["nonexistent", "-h"]),
    ("missing_dep_bogus_flag", ["dep", "nonexistent", "--help"]),
    ("missing_doc_ms_bogus_flag", ["doctor", "migrate-schema", "nonexistent", "--help"]),
    ("missing_dep_help_odd", ["dep", "help", ODD_WORD]),
    ("missing_help_list_odd", ["help", "list", ODD_WORD]),
):
    case(f"revhelp_{_name}", "", _args)

# 10. All 6 env commands (`create`, `update`, `defer`, `undefer`, `close`, `reopen`) with multiline,
#     edge-whitespace, UTF-8, and non-UTF-8 env values in both `--help` and `-h` and `help <cmd>`
for _cmd in ("create", "update", "defer", "undefer", "close", "reopen"):
    case(f"revhelp_env_nl_{_cmd}_long", "", ["@BR_AGENT_NAME=a\nb", _cmd, "--help"])
    case(f"revhelp_env_nl_{_cmd}_short", "", ["@BR_AGENT_NAME=a\nb", _cmd, "-h"])
for _name, _args in (
    ("env_nl_word_create", ["@BR_AGENT_NAME=a\nb", "help", "create"]),
    ("env_nl_word_update", ["@BR_HARNESS=x\ny", "help", "update"]),
    ("env_nl_all3_update", ["@BR_AGENT_NAME=a\nb", "@BR_HARNESS=c\nd", "@BR_MODEL=e\nf", "update", "--help"]),
    ("env_nl_all3_reopen", ["@BR_AGENT_NAME=a\nb", "@BR_HARNESS=c\nd", "@BR_MODEL=e\nf", "reopen", "--help"]),
    ("env_trailing_nl_create", ["@BR_AGENT_NAME=a\n", "create", "--help"]),
    ("env_leading_nl_close", ["@BR_MODEL=\nb", "close", "--help"]),
    ("env_crlf_defer", ["@BR_HARNESS=a\r\nb", "defer", "--help"]),
    ("env_utf8_undefer", ["@BR_AGENT_NAME=αβγ", "@BR_MODEL=🚀", "undefer", "--help"]),
    ("env_nonutf8_create_short", ["@BR_AGENT_NAME=hex:ff", "create", "-h"]),
    ("env_col40_create", ["@COLUMNS=40", "@BR_AGENT_NAME=very-long-agent-name-value", "create", "--help"]),
):
    case(f"revhelp_{_name}", "", _args)

# 11. Options added after slice 17 & parser edge cases before `--help`, `-h`, `help`, `--version`
for _name, _args in (
    ("opt_doc_only_one_help", ["doctor", "--only", "a", "--help"]),
    ("opt_doc_only_two_help", ["doctor", "--only", "a", "b", "--help"]),
    ("opt_doc_only_missing_help", ["doctor", "--only", "--help"]),
    ("opt_doc_skip_two_help", ["doctor", "--skip", "a", "b", "--help"]),
    ("opt_doc_skip_missing_help", ["doctor", "--skip", "--help"]),
    ("opt_doc_only_eats_sub_help", ["doctor", "--only", "a", "health", "--help"]),
    ("opt_doc_bundle_ok_help", ["doctor", "--bundle", "/tmp/a.tgz", "--help"]),
    ("opt_doc_bundle_empty_help", ["doctor", "--bundle", "", "--help"]),
    ("opt_doc_bundle_empty_sub_help", ["doctor", "--bundle", "", "health", "--help"]),
    ("opt_doc_repair_help_word", ["doctor", "--repair", "help"]),
    ("opt_doc_repair_help_health", ["doctor", "--repair", "help", "health"]),
    ("opt_cmts_add_content_help", ["comments", "add", "a-1", "--content", "hi", "--help"]),
    ("opt_cmts_add_content_hyphen", ["comments", "add", "a-1", "--content", "--help", "-h"]),
    ("opt_cmts_wrap_id_help", ["comments", "--wrap", "a-1", "--help"]),
    ("opt_cmts_id_wrap_help", ["comments", "a-1", "--wrap", "--help"]),
    ("opt_cmts_odd_help_flag", ["comments", ODD_WORD, "--help"]),
    ("opt_cmts_odd_help_word", ["comments", ODD_WORD, "help"]),
    ("opt_comp_pwsh_long", ["completions", "pwsh", "--help"]),
    ("opt_comp_pwsh_short", ["completions", "pwsh", "-h"]),
    ("opt_upd_new_opts_help", [
        "update", "a-1", "--source-repo-path", "/tmp", "--agent-context", "{}",
        "--labels", "a,b", "--acceptance", "ok", "--help",
    ]),
    ("opt_upd_notes_hyphen", ["update", "a-1", "--notes", "--help", "-h"]),
    ("opt_upd_design_hyphen", ["update", "a-1", "--design", "-h", "--help"]),
    ("opt_upd_check_ac_hyphen", ["update", "a-1", "--check-acceptance", "-h", "--help"]),
    ("opt_upd_append_notes_hyphen", ["update", "a-1", "--append-notes", "--help", "-h"]),
    ("opt_upd_trans_cmt_hyphen", ["update", "a-1", "--transition-comment", "--help", "-h"]),
    ("opt_create_new_opts_help", [
        "create", "Title", "--ephemeral", "--slug", "my-slug",
        "--body", "-h", "--acceptance", "ok", "--prerequisites", "-h", "--help",
    ]),
    ("opt_create_desc_file_help", ["create", "--description-file", "/tmp/x.md", "--help"]),
    ("opt_close_reason_hyphen", ["close", "a-1", "-r", "--help", "-h"]),
    ("opt_close_trans_cmt_hyphen", ["close", "a-1", "--transition-comment", "--help", "-h"]),
    ("opt_reopen_reason_hyphen", ["reopen", "a-1", "-r", "--help", "-h"]),
    ("opt_defer_trans_cmt_hyphen", ["defer", "a-1", "--transition-comment", "--help", "-h"]),
    ("opt_undefer_trans_cmt_hyphen", ["undefer", "a-1", "--transition-comment", "--help", "-h"]),
    ("opt_epic_ce_trans_cmt_hyphen", ["epic", "close-eligible", "--transition-comment", "--help", "-h"]),
    ("opt_sync_merge_forcedb_help", ["sync", "--merge", "--force-db", "--help"]),
    ("opt_sync_imp_opts_help", ["sync", "--import-only", "--rename-prefix", "--skip-invalid-records", "--help"]),
    ("opt_sync_witness_opts_help", ["sync", "--witness", "--witness-chunk-lines", "10", "--help"]),
    ("opt_sync_rec_add_opts_help", ["sync", "--reconcile-additive", "--resolve-source-id", "a-1", "--help"]),
    ("opt_sync_apply_sha_help", ["sync", "--apply", "--expect-plan-sha256", "deadbeef", "--help"]),
    ("opt_list_new_opts_help", [
        "list", "--deferred", "--overdue", "--format", "toon", "--fields", "id,title", "--help",
    ]),
    ("opt_list_short_attach_h", ["list", "-la", "-h"]),
    ("opt_list_short_lh_help", ["list", "-lh", "--help"]),
    ("opt_ready_opts_help", ["ready", "--sort", "priority", "--include-deferred", "--brief", "--robot", "--help"]),
    ("opt_blocked_opts_help", ["blocked", "--detailed", "--robot", "--help"]),
    ("opt_show_opts_help", ["show", "a-1", "--no-wrap", "--format", "toon", "--help"]),
    ("opt_query_run_fields_help", ["query", "run", "myq", "--fields", "id", "--help"]),
    ("opt_glob_lock_ok_help", ["--lock-timeout", "100", "--help"]),
    ("opt_glob_lock_bad_help", ["--lock-timeout", "abc", "--help"]),
    ("opt_glob_lock_bad_sub_help", ["--lock-timeout", "abc", "list", "--help"]),
    ("opt_glob_lock_bad_word_help", ["--lock-timeout", "abc", "help", "list"]),
    ("opt_glob_db_empty_help", ["--db", "", "--help"]),
    ("opt_glob_db_empty_sub_help", ["--db", "", "list", "--help"]),
    ("opt_glob_db_empty_word_help", ["--db", "", "help", "list"]),
    ("opt_glob_all_flags_help", [
        "--allow-stale", "--no-auto-import", "--no-auto-flush", "--no-daemon", "-vv", "--help",
    ]),
    ("opt_cluster_vvh", ["-vvh"]),
    ("opt_cluster_qvv", ["-qvV"]),
    ("opt_cluster_qvh", ["-qvh"]),
):
    case(f"revhelp_{_name}", "", _args)

# 12. Write commands with `--help` in a real bundle leave disk/DB completely untouched (`dbafter revhelp_`)
_RH_BUNDLE = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: a\n"})
for _name, _args in (
    ("nowrite_create", ["@bundle", "create", "--help"]),
    ("nowrite_update", ["@bundle", "update", "--help"]),
    ("nowrite_close", ["@bundle", "close", "--help"]),
    ("nowrite_sync", ["@bundle", "sync", "--help"]),
    ("nowrite_init", ["@bundle", "init", "--help"]),
    ("nowrite_delete", ["@bundle", "delete", "--help"]),
):
    case(f"revhelp_{_name}", _RH_BUNDLE, _args)
