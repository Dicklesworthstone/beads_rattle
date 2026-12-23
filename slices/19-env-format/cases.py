# S38: Environment format variables (`BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`) and TOON on remaining commands.
ENVFMT_MD = bundle(**{"issues.jsonl": ONE, "f.md": "## One\n"})
ENVFMT_MD_RICH = bundle(**{
    "issues.jsonl": ONE,
    "f.md": '## Fix: "quotes" & 007abc\n\nLine 1\nLine 2\n\n### Priority\n1\n\n### Labels\n- true\n- a:b\n',
})
ENVFMT_LBL = jsonl(
    issue("a-1", title="First: one", labels=["a", "b", "007abc"]),
    issue("a-2", title="true", status="deferred", labels=["a"]),
)
ENVFMT_EPIC_NONE = jsonl(
    issue("e-1", title="Open epic", issue_type="epic"),
    issue("c-1", title="Child", dependencies=[dep("c-1", "e-1", "parent-child")]),
)
ENVFMT_EPIC_OK = jsonl(
    issue("e-1", title="Ready: epic", issue_type="epic"),
    issue("c-1", title="Done child", status="closed", closed_at=T, dependencies=[dep("c-1", "e-1", "parent-child")]),
)
ENVFMT_CL = jsonl(
    issue("a-1", title="Fix: colon", issue_type="bug", status="closed", closed_at=T),
    issue("a-2", title="007abc", issue_type="feature", status="closed", closed_at=T),
)

# ---- S38.1: `create --file`
case("envfmt_cfile_toon", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_toon_rich", ENVFMT_MD_RICH, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_toon_def", ENVFMT_MD, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_fallback", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_json", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_toon_q", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "-q"])
case("envfmt_cfile_toon_silent", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "--silent"])
case("envfmt_cfile_json_silent", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md", "--silent"])
case("envfmt_cfile_tty_toon", ENVFMT_MD, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_tty_json", ENVFMT_MD, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=json", "create", "-f", ".beads/f.md"])
case("envfmt_cfile_dry_toon", ENVFMT_MD, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/f.md", "--dry-run"])

# ---- S38.2: `where`, `version`, `info`, `config`
case("envfmt_where_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "where"])
case("envfmt_where_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "where", "-q"])
case("envfmt_where_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "where"])
case("envfmt_where_fallback", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "where"])

case("envfmt_ver_toon_upper", ONE, ["@BR_OUTPUT_FORMAT= TOON ", "version"])
case("envfmt_ver_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "version"])
case("envfmt_ver_short_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "version", "--short"])
case("envfmt_ver_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "version"])
case("envfmt_ver_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "version", "-q"])

case("envfmt_info_thanks_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "info", "--thanks"])
case("envfmt_info_whats_new_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "info", "--whats-new"])
case("envfmt_info_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "info"])
case("envfmt_info_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "info", "-q"])

case("envfmt_cfg_schema_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "schema"])
case("envfmt_cfg_schema_fmt_toon_q", ONE, ["config", "schema", "--format", "toon", "-q"])
case("envfmt_cfg_schema_env_json_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "schema", "--format", "toon"])
case("envfmt_cfg_schema_env_json_q_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "config", "schema", "-q", "--format", "toon"])
case("envfmt_cfg_schema_tty_fmt_toon", ONE, ["@tty", "config", "schema", "--format", "toon"])
case("envfmt_cfg_list_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("envfmt_cfg_list_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("envfmt_cfg_get_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "get", "issue_prefix"])
case("envfmt_cfg_get_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "config", "get", "issue_prefix"])
case("envfmt_cfg_set_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "set", "issue_prefix", "xy", "--no-db"])
case("envfmt_cfg_set_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "config", "set", "issue_prefix", "xy", "--no-db"])
case("envfmt_cfg_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "delete", "issue_prefix", "--no-db"])
case("envfmt_cfg_del_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "config", "delete", "issue_prefix", "--no-db"])
case("envfmt_cfg_path_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "path"])

# ---- S38.3: `gate list`, `epic status`, `epic close-eligible`
case("envfmt_gate_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("envfmt_gate_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "gate", "list", "a-1"])
case("envfmt_gate_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("envfmt_gate_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "-q"])
case("envfmt_gate_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--robot"])

case("envfmt_epic_status_toon", ENVFMT_EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("envfmt_epic_status_elig_toon", ENVFMT_EPIC_OK, ["@TOON_DEFAULT_FORMAT=toon", "epic", "status", "--eligible-only"])
case("envfmt_epic_status_tty_toon", ENVFMT_EPIC_OK, ["@tty", "@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("envfmt_epic_status_toon_q", ENVFMT_EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "status", "-q"])

case("envfmt_epic_close_toon", ENVFMT_EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("envfmt_epic_close_none_toon", ENVFMT_EPIC_NONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("envfmt_epic_close_dry_nodb_toon", ENVFMT_EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "--dry-run", "--no-db"])
case("envfmt_epic_close_tty_toon", ENVFMT_EPIC_OK, ["@tty", "@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("envfmt_epic_close_toon_q", ENVFMT_EPIC_OK, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible", "-q"])

# ---- S38.4: `lint`, `orphans`, `changelog`, `vcs-status`
case("envfmt_lint_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint"])
case("envfmt_lint_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "lint"])
case("envfmt_lint_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "lint"])
case("envfmt_lint_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint", "-q"])

case("envfmt_orphans_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans"])
case("envfmt_orphans_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "orphans"])
case("envfmt_orphans_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--robot"])
case("envfmt_orphans_toon_fix", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--fix"])

case("envfmt_changelog_toon", ENVFMT_CL, ["@BR_OUTPUT_FORMAT=toon", "changelog"])
case("envfmt_changelog_tty_toon", ENVFMT_CL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "changelog"])
case("envfmt_changelog_toon_robot", ENVFMT_CL, ["@BR_OUTPUT_FORMAT=toon", "changelog", "--robot"])

case("envfmt_vcs_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("envfmt_vcs_toon_robot", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--robot"])
case("envfmt_vcs_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "-q"])
case("envfmt_vcs_toon_bad_timeout", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--timeout-ms", "24"])

# ---- S38.5: `label`, `q`, `defer`, `undefer`, `delete`
case("envfmt_ll_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "list"])
case("envfmt_ll_issue_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "a-1"])
case("envfmt_ll_tty_toon", ENVFMT_LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "label", "list"])
case("envfmt_ll_toon_q", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "-q"])
case("envfmt_ll_json_q", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=json", "label", "list", "-q"])

case("envfmt_la_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "add", "a-1", "z"])
case("envfmt_la_toon_q", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "add", "a-1", "z", "-q"])

case("envfmt_lr_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "remove", "a-1", "a"])
case("envfmt_lr_json", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=json", "label", "remove", "a-1", "a"])

case("envfmt_lren_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "label", "rename", "a", "alpha"])
case("envfmt_lren_json", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=json", "label", "rename", "a", "alpha"])
case("envfmt_lren_tty_toon", ENVFMT_LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "label", "rename", "a", "alpha"])

case("envfmt_q_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Hi: there"])
case("envfmt_q_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "q", "Hi"])
case("envfmt_q_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Hi", "-q"])
case("envfmt_q_json_q", ONE, ["@BR_OUTPUT_FORMAT=json", "q", "Hi", "-q"])

case("envfmt_def_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1"])
case("envfmt_def_toon_robot", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--robot"])
case("envfmt_def_tty_toon", ENVFMT_LBL, ["@tty", "@BR_OUTPUT_FORMAT=toon", "defer", "a-1"])
case("envfmt_def_toon_q", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "-q"])

case("envfmt_undef_toon", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "undefer", "a-2"])
case("envfmt_undef_json", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=json", "undefer", "a-2"])
case("envfmt_undef_toon_robot", ENVFMT_LBL, ["@BR_OUTPUT_FORMAT=toon", "undefer", "a-2", "--robot"])

case("envfmt_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1"])
case("envfmt_del_dry_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "--dry-run"])
case("envfmt_del_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "delete", "a-1"])
case("envfmt_del_toon_q", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "-q"])
