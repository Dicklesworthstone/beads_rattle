# Probes for slice 19-env-format against br 0.7.6
F_MD = bundle(**{"issues.jsonl": ONE, "f.md": "## One\n"})
LBL = jsonl(
    issue("a-1", labels=["a", "b"]),
    issue("a-2", status="deferred", labels=["a"]),
)
EPIC_NONE = jsonl(issue("e-1", issue_type="epic"), issue("c-1", dependencies=[dep("c-1", "e-1", "parent-child")]))
EPIC_OK = jsonl(
    issue("e-1", issue_type="epic"),
    issue("c-1", status="closed", closed_at=T, dependencies=[dep("c-1", "e-1", "parent-child")]),
)

# 1. create --file
case("p_cfile_toon", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("p_cfile_toon_def", F_MD, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("p_cfile_json", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md"])
case("p_cfile_toon_q", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "-q"])
case("p_cfile_toon_silent", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "--silent"])
case("p_cfile_json_silent", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md", "--silent"])
case("p_cfile_tty_toon", F_MD, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("p_cfile_tty_json", F_MD, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md"])
case("p_cfile_dry_toon", F_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "--dry-run"])

# 2. where / version / info / config
case("p_where_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "where", "-q"])
case("p_where_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "where"])
case("p_ver_short_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "version", "--short"])
case("p_ver_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "version"])
case("p_info_thanks_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "info", "--thanks"])
case("p_info_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "info"])
case("p_info_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "info", "-q"])
case("p_cfg_schema_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "schema"])
case("p_cfg_schema_fmt_toon_q", ONE, ["config", "schema", "--format", "toon", "-q"])
case("p_cfg_schema_env_json_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "schema", "--format", "toon"])
case("p_cfg_schema_env_json_q_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "schema", "-q", "--format", "toon"])
case("p_cfg_schema_tty_fmt_toon", ONE, ["@tty", "config", "schema", "--format", "toon"])
case("p_cfg_list_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("p_cfg_list_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("p_cfg_get_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "get", "issue_prefix"])
case("p_cfg_set_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "set", "issue_prefix", "xy"])
case("p_cfg_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "delete", "issue_prefix"])
case("p_cfg_path_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "path"])

# 3. gate / epic
case("p_gate_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("p_gate_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "-q"])
case("p_gate_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--robot"])
case("p_epic_status_tty_toon", EPIC_OK, ["@tty", "@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("p_epic_status_toon_q", EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "status", "-q"])
case("p_epic_close_none_toon", EPIC_NONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("p_epic_close_dry_nodb_toon", EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "--dry-run", "--no-db"])
case("p_epic_close_tty_toon", EPIC_OK, ["@tty", "@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("p_epic_close_toon_q", EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "-q"])

# 4. lint / orphans / changelog / vcs-status
case("p_lint_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "lint"])
case("p_lint_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint", "-q"])
case("p_orphans_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "orphans"])
case("p_orphans_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--robot"])
case("p_orphans_toon_fix", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--fix"])
case("p_changelog_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "changelog"])
case("p_changelog_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "changelog", "--robot"])
case("p_vcs_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--robot"])
case("p_vcs_toon_runtime", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--runtime-files"])
case("p_vcs_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "-q"])

# 5. label / q / defer / undefer / delete
case("p_ll_issue_toon", LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "a-1"])
case("p_ll_tty_toon", LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "label", "list"])
case("p_ll_toon_q", LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "-q"])
case("p_ll_json_q", LBL, ["@BR_OUTPUT_FORMAT=json", "label", "list", "-q"])
case("p_la_toon_q", LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "add", "a-1", "z", "-q"])
case("p_lr_toon", LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "remove", "a-1", "a"])
case("p_lr_json", LBL, ["@BR_OUTPUT_FORMAT=json", "label", "remove", "a-1", "a"])
case("p_lren_json", LBL, ["@BR_OUTPUT_FORMAT=json", "label", "rename", "a", "alpha"])
case("p_lren_tty_toon", LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "label", "rename", "a", "alpha"])
case("p_q_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "q", "Hi"])
case("p_q_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Hi", "-q"])
case("p_q_json_q", ONE, ["@BR_OUTPUT_FORMAT=json", "q", "Hi", "-q"])
case("p_def_toon_robot", LBL, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--robot"])
case("p_def_tty_toon", LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "defer", "a-1"])
case("p_def_toon_q", LBL, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "-q"])
case("p_undef_json", LBL, ["@BR_OUTPUT_FORMAT=json", "undefer", "a-2"])
case("p_undef_toon_robot", LBL, ["@BR_OUTPUT_FORMAT=toon", "undefer", "a-2", "--robot"])
case("p_del_dry_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "--dry-run"])
case("p_del_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "delete", "a-1"])
case("p_del_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "-q"])
