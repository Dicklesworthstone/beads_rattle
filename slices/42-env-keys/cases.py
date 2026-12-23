# S62: Slice 42-env-keys — coverage of the 15 oracle-testable zero-case env vars and config keys from SURFACE-ENV.md.

_CLEAN_DB = DATABASES["clean"]["beads.db"]

# ---- S62.1: BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS
_LOCK_OLD = bundle(**{"issues.jsonl": ONE, ".write.lock": "old:"})
_LOCK_OLD0 = bundle(**{"issues.jsonl": ONE, ".write.lock": "mode:000:old:"})

case("envk_lock_old_def_text", _LOCK_OLD, ["@bundle", "doctor"])
case("envk_lock_old_def_json", _LOCK_OLD, ["@bundle", "doctor", "--json"])
case("envk_lock_old_900m_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=900000000", "doctor"])
case("envk_lock_old_900m_json", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=900000000", "doctor", "--json"])
case("envk_lock_old_exact_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=811692800", "doctor"])
case("envk_lock_old_plus1_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=811692801", "doctor"])
case("envk_lock_old_space_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS= 900000000 ", "doctor"])
case("envk_lock_old_space_json", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS= 900000000 ", "doctor", "--json"])
case("envk_lock_old_plus_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=+900000000", "doctor"])
case("envk_lock_old_plus_json", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=+900000000", "doctor", "--json"])
case("envk_lock_old_zero_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=0", "doctor"])
case("envk_lock_old_bad_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=abc", "doctor"])
case("envk_lock_old_empty_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=", "doctor"])
case("envk_lock_old_max_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=18446744073709551615", "doctor"])
case("envk_lock_old_ovf_text", _LOCK_OLD, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=18446744073709551616", "doctor"])

case("envk_lock_nodb_def_text", _LOCK_OLD0, ["@bundle", "doctor", "--no-db"])
case("envk_lock_nodb_def_json", _LOCK_OLD0, ["@bundle", "doctor", "--no-db", "--json"])
case("envk_lock_nodb_10_text", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=10", "doctor", "--no-db"])
case("envk_lock_nodb_10_json", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=10", "doctor", "--no-db", "--json"])
case("envk_lock_nodb_900m_text", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=900000000", "doctor", "--no-db"])
case("envk_lock_nodb_900m_json", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=900000000", "doctor", "--no-db", "--json"])
case("envk_lock_nodb_space_text", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS= 900000000 ", "doctor", "--no-db"])
case("envk_lock_nodb_plus_text", _LOCK_OLD0, ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=+900000000", "doctor", "--no-db"])

# ---- S62.2: BR_STARTUP_CACHE_DIR (and BR_STARTUP_CACHE boolean parsing)
_SC_FILE = bundle(root={"scache": "not-a-dir"}, **{"issues.jsonl": ONE, ".write.lock": "old:"})
_SC_DIR0 = bundle(root={"scache/": "mode:000:"}, **{"issues.jsonl": ONE, ".write.lock": "old:"})
_SC_EMPTY = bundle(root={"scache/.keep": ""}, **{"issues.jsonl": ONE, ".write.lock": "old:"})

case("envk_scache_doc_missing_text", _LOCK_OLD, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor"])
case("envk_scache_doc_missing_json", _LOCK_OLD, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor", "--json"])
case("envk_scache_doc_empty_text", _SC_EMPTY, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor"])
case("envk_scache_doc_empty_json", _SC_EMPTY, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor", "--json"])
case("envk_scache_doc_file_text", _SC_FILE, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor"])
case("envk_scache_doc_file_def_text", _SC_FILE, ["@bundle", "doctor"])
case("envk_scache_doc_dir000_text", _SC_DIR0, ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "doctor"])
case("envk_scache_list_unset", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_STARTUP_CACHE_DIR=scache", "list", "--json"])
case("envk_scache_list_off", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_STARTUP_CACHE=0", "@BR_STARTUP_CACHE_DIR=scache", "list", "--json"])
case("envk_scache_list_false", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_STARTUP_CACHE=false", "@BR_STARTUP_CACHE_DIR=scache", "list", "--json"])
case("envk_scache_list_on", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_STARTUP_CACHE=1", "@BR_STARTUP_CACHE_DIR=scache", "list", "--json"])
case("envk_scache_create_off", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_STARTUP_CACHE=0", "@BR_STARTUP_CACHE_DIR=scache", "create", "hi", "--json"])

# ---- S62.3: BR_DISABLE_READ_ONLY_FAST_OPEN
_RO_LOCK = bundle(**{"issues.jsonl": ONE, "beads.db": _CLEAN_DB, ".write.lock": "mode:000:"})
case("envk_fastopen_list_def", _RO_LOCK, ["@bundle", "list", "--json"])
for _tag, _val in (("1", "1"), ("true", "true"), ("upper", "TRUE"), ("yes", "yes"), ("on", "on"), ("space", " 1 "),
                   ("0", "0"), ("false", "false"), ("no", "no"), ("off", "off"), ("empty", ""), ("bogus", "bogus")):
    case(f"envk_fastopen_list_{_tag}", _RO_LOCK, ["@bundle", f"@BR_DISABLE_READ_ONLY_FAST_OPEN={_val}", "list", "--json"])

for _tag, _cmd in (
    ("show", ["show", "a-1", "--json"]),
    ("search", ["search", "A", "--json"]),
    ("count", ["count", "--json"]),
    ("stale", ["stale", "--json"]),
    ("syncst", ["sync", "--status", "--json"]),
    ("deplist", ["dep", "list", "a-1", "--json"]),
    ("deptree", ["dep", "tree", "a-1", "--json"]),
    ("cycles", ["dep", "cycles", "--json"]),
    ("comm", ["comments", "a-1", "--json"]),
    ("laball", ["label", "list-all", "--json"]),
    ("qlist", ["query", "list", "--json"]),
    ("lint", ["lint", "--json"]),
    ("changelog", ["changelog", "--json"]),
    ("graph", ["graph", "--all", "--json"]),
    ("epic", ["epic", "status", "--json"]),
    ("coord", ["coordination", "status", "--json"]),
    ("sched", ["scheduler", "--json"]),
    ("stats_noact", ["stats", "--no-activity", "--json"]),
):
    case(f"envk_fastopen_{_tag}_def", _RO_LOCK, ["@bundle", *_cmd])
    case(f"envk_fastopen_{_tag}_off", _RO_LOCK, ["@bundle", "@BR_DISABLE_READ_ONLY_FAST_OPEN=1", *_cmd])

case("envk_fastopen_ok_list", ONE, ["@BR_DISABLE_READ_ONLY_FAST_OPEN=1", "list", "--json"])
case("envk_fastopen_ok_show", ONE, ["@BR_DISABLE_READ_ONLY_FAST_OPEN=1", "show", "a-1", "--json"])
case("envk_fastopen_nodb_list", _RO_LOCK, ["@bundle", "@BR_DISABLE_READ_ONLY_FAST_OPEN=1", "list", "--no-db", "--json"])

# ---- S62.4: BR_DISABLE_PARALLEL_JSONL_EXPORT
_MANY = jsonl(*(issue(f"a-{n}", title=f"Item {n}") for n in range(1, 26)))
case("envk_parexp_create_def", ONE, ["create", "hi", "--json"])
case("envk_parexp_create_1", ONE, ["@BR_DISABLE_PARALLEL_JSONL_EXPORT=1", "create", "hi", "--json"])
case("envk_parexp_create_0", ONE, ["@BR_DISABLE_PARALLEL_JSONL_EXPORT=0", "create", "hi", "--json"])
case("envk_parexp_create_false", ONE, ["@BR_DISABLE_PARALLEL_JSONL_EXPORT=false", "create", "hi", "--json"])
case("envk_parexp_many_def", _MANY, ["create", "hi", "--json"])
case("envk_parexp_many_1", _MANY, ["@BR_DISABLE_PARALLEL_JSONL_EXPORT=1", "create", "hi", "--json"])
case("envk_parexp_update_1", ONE, ["@BR_DISABLE_PARALLEL_JSONL_EXPORT=1", "update", "a-1", "--title", "New", "--json"])

# ---- S62.5: BR_MCP_READ_SNAPSHOT
case("envk_mcp_list_def", ONE, ["list", "--json"])
case("envk_mcp_list_1", ONE, ["@BR_MCP_READ_SNAPSHOT=1", "list", "--json"])
case("envk_mcp_caps", ONE, ["@BR_MCP_READ_SNAPSHOT=1", "capabilities", "--json"])

# ---- S62.6: BR_SESSION
_TWO_OPEN = jsonl(issue("a-1"), issue("a-2"))
_POL_SESS = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            hard: 1
"""
case("envk_sess_upd_def", _TWO_OPEN, ["update", "a-1", "--status", "in_progress", "--json"])
case("envk_sess_upd_s1", _TWO_OPEN, ["@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("envk_sess_upd_blank", _TWO_OPEN, ["@BR_SESSION=   ", "update", "a-1", "--status", "in_progress", "--json"])
case("envk_sess_create_def", _TWO_OPEN, ["create", "hello", "--json"])
case("envk_sess_create_s1", _TWO_OPEN, ["@BR_SESSION=s1", "create", "hello", "--json"])
case("envk_sess_close_s1", _TWO_OPEN, ["@BR_SESSION=s1", "close", "a-1", "--json"])
case("envk_sess_reopen_s1", jsonl(issue("a-1", status="closed", closed_at=T)), ["@BR_SESSION=s1", "reopen", "a-1", "--json"])
case("envk_sess_defer_s1", _TWO_OPEN, ["@BR_SESSION=s1", "defer", "a-1", "--json"])
case("envk_sess_undefer_s1", jsonl(issue("a-1", status="deferred")), ["@BR_SESSION=s1", "undefer", "a-1", "--json"])
case("envk_sess_pol_two_s1", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("envk_sess_pol_one_s1", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("envk_sess_pol_two_def", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("envk_sess_pol_two_blank", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=   ", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("envk_sess_pol_coord", bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress", assignee="me")), "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "coordination", "status", "--json"])

# ---- S62.7: inherited_context.enabled in .beads/config.yaml (+ BR_INHERITED_CONTEXT)
_CFG_INH_ON = "issue_prefix: zz\ninherited_context:\n  enabled: true\n"
_CFG_INH_OFF = "issue_prefix: zz\ninherited_context:\n  enabled: false\n"
_CFG_INH_FLAT = "issue_prefix: zz\ninherited_context.enabled: true\n"
_CFG_INH_STR = 'issue_prefix: zz\ninherited_context:\n  enabled: "true"\n'
_CFG_INH_CAP = "issue_prefix: zz\ninherited_context:\n  enabled: True\n"

_CHAIN = jsonl(
    issue("a-1", title="Top Epic", issue_type="epic", agent_context='{"rule":"top"}'),
    issue("a-2", title="Mid Parent", issue_type="task", agent_context='{"rule":"mid"}',
          dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", title="Leaf Child", issue_type="task",
          dependencies=[dep("a-3", "a-2", kind="parent-child")]),
)
_DEEP = jsonl(
    issue("a-1", title='Top "Q" \\ \t \u00e9', issue_type="epic", agent_context='{"z":1,"a":2,"empty":{},"arr":[]}'),
    issue("a-2", title="Skip Mid", issue_type="task", agent_context='{"skip":true}',
          dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", title="Direct Parent", issue_type="task", agent_context="not json raw text",
          dependencies=[dep("a-3", "a-2", kind="parent-child")]),
    issue("a-4", title="Child 1", status="open", dependencies=[dep("a-4", "a-3", kind="parent-child")]),
    issue("a-5", title="Child 2", status="open", dependencies=[dep("a-5", "a-3", kind="parent-child")]),
    issue("a-6", title="Root Task", issue_type="task", agent_context='{"root":"only"}'),
    issue("a-7", title="Child of Root Task", dependencies=[dep("a-7", "a-6", kind="parent-child")]),
    issue("a-8", title="Root Epic Only", issue_type="epic", agent_context='{"epic":"only"}'),
    issue("a-9", title="Child of Epic Only", dependencies=[dep("a-9", "a-8", kind="parent-child")]),
    issue("a-10", title="Root NonEpic", issue_type="task", agent_context='{"r":1}'),
    issue("a-11", title="Sub NonEpic", issue_type="task", agent_context='{"p":2}',
          dependencies=[dep("a-11", "a-10", kind="parent-child")]),
    issue("a-12", title="Leaf NonEpic", dependencies=[dep("a-12", "a-11", kind="parent-child")]),
    issue("a-13", title="Empty Parent", issue_type="task", dependencies=[dep("a-13", "a-8", kind="parent-child")]),
    issue("a-14", title="Under Empty Parent", dependencies=[dep("a-14", "a-13", kind="parent-child")]),
    issue("a-15", title="Tomb Parent", status="tombstone", agent_context='{"dead":1}'),
    issue("a-16", title="Under Tomb", dependencies=[dep("a-16", "a-15", kind="parent-child")]),
    issue("a-17", title="Cyc A", agent_context='{"cyc":"a"}', dependencies=[dep("a-17", "a-18", kind="parent-child")]),
    issue("a-18", title="Cyc B", agent_context='{"cyc":"b"}', dependencies=[dep("a-18", "a-17", kind="parent-child")]),
    issue("a-19", title="Under Cyc", dependencies=[dep("a-19", "a-17", kind="parent-child")]),
    issue("a-20", title="Blank Ctx Parent", agent_context="   \n\t  "),
    issue("a-21", title="Under Blank Ctx", dependencies=[dep("a-21", "a-20", kind="parent-child")]),
    issue("a-22", title="Already Running", status="in_progress", dependencies=[dep("a-22", "a-1", kind="parent-child")]),
)

case("envk_inh_show_json_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_json_off", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_OFF}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_json_none", bundle(**{"issues.jsonl": _CHAIN}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_json_flat", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_FLAT}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_json_str", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_STR}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_json_cap", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_CAP}), ["@bundle", "show", "a-3", "--json"])
case("envk_inh_show_text_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-3"])
case("envk_inh_show_text_off", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_OFF}), ["@bundle", "show", "a-3"])
case("envk_inh_show_toon_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-3", "--format", "toon"])
case("envk_inh_show_quiet_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-3", "-q"])

case("envk_inh_env_off_0", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "@BR_INHERITED_CONTEXT=0", "show", "a-3", "--json"])
case("envk_inh_env_off_false", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "@BR_INHERITED_CONTEXT=FALSE", "show", "a-3", "--json"])
case("envk_inh_env_off_no", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "@BR_INHERITED_CONTEXT=NO", "show", "a-3", "--json"])
case("envk_inh_env_off_empty", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "@BR_INHERITED_CONTEXT=", "show", "a-3", "--json"])
case("envk_inh_env_on_1", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_OFF}), ["@bundle", "@BR_INHERITED_CONTEXT=1", "show", "a-3", "--json"])
case("envk_inh_env_on_word", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_OFF}), ["@bundle", "@BR_INHERITED_CONTEXT=anything", "show", "a-3", "--json"])

case("envk_inh_deep_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-4", "--json"])
case("envk_inh_deep_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-4"])
case("envk_inh_sib_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-4", "a-5"])
case("envk_inh_sib_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-4", "a-5", "--json"])
case("envk_inh_root_epic_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-9", "--json"])
case("envk_inh_root_epic_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-9"])
case("envk_inh_root_task_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-7", "--json"])
case("envk_inh_root_task_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-7"])
case("envk_inh_nonepic_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-12", "--json"])
case("envk_inh_nonepic_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-12"])
case("envk_inh_skip_parent_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-14", "--json"])
case("envk_inh_skip_parent_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-14"])
case("envk_inh_tomb_parent_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-16", "--json"])
case("envk_inh_cycle_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-19", "--json"])
case("envk_inh_cycle_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-19"])
case("envk_inh_blank_ctx_json", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "show", "a-21", "--json"])

case("envk_inh_upd_text_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-3", "--status", "in_progress"])
case("envk_inh_upd_text_off", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_OFF}), ["@bundle", "update", "a-3", "--status", "in_progress"])
case("envk_inh_upd_claim_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-4", "--claim"])
case("envk_inh_upd_json_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-3", "--status", "in_progress", "--json"])
case("envk_inh_upd_quiet_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-3", "--status", "in_progress", "-q"])
case("envk_inh_upd_already_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-22", "--status", "in_progress"])
case("envk_inh_upd_two_text", bundle(**{"issues.jsonl": _DEEP, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-4", "a-5", "--status", "in_progress"])
case("envk_inh_upd_title_text", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "update", "a-3", "--title", "Renamed"])

case("envk_inh_list_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "list", "--json"])
case("envk_inh_create_on", bundle(**{"issues.jsonl": _CHAIN, "config.yaml": _CFG_INH_ON}), ["@bundle", "create", "hi", "--json"])
case("envk_inh_cfg_list_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_INH_ON}), ["@bundle", "config", "list", "--json"])
case("envk_inh_cfg_get_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_INH_ON}), ["@bundle", "config", "get", "inherited_context.enabled", "--json"])
case("envk_inh_doc_text", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_INH_ON, ".write.lock": "old:"}), ["@bundle", "doctor"])
case("envk_inh_doc_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_INH_ON, ".write.lock": "old:"}), ["@bundle", "doctor", "--json"])

# ---- S62.8: Tolerated startup compatibility keys (json, no-git-ops, no-push, hierarchy.max-depth, git.*, routing.*, validation.*, directory.*)
_CFG_COMPAT = """issue_prefix: zz
json: true
no-git-ops: true
no-push: true
hierarchy:
  max-depth: 3
git:
  author: bot
routing:
  mode: auto
validation:
  strict: true
directory:
  root: work
"""
case("envk_compat_all_cfg_list_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}), ["@bundle", "config", "list", "--json"])
case("envk_compat_all_cfg_list_text", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}), ["@bundle", "config", "list"])
case("envk_compat_none_cfg_list_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("envk_compat_all_doc_text", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT, ".write.lock": "old:"}), ["@bundle", "doctor"])
case("envk_compat_all_doc_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT, ".write.lock": "old:"}), ["@bundle", "doctor", "--json"])
case("envk_compat_json_list_text", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}), ["@bundle", "list"])
case("envk_compat_json_list_none", bundle(**{"issues.jsonl": ONE}), ["@bundle", "list"])
case("envk_compat_all_create_json", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}), ["@bundle", "create", "hi", "--json"])

for _k, _v in (
    ("json", "true"),
    ("no-git-ops", "true"),
    ("no-push", "true"),
    ("hierarchy.max-depth", "3"),
    ("git.author", "bot"),
    ("routing.mode", "auto"),
    ("validation.strict", "true"),
    ("directory.root", "work"),
):
    _slug = _k.replace(".", "_").replace("-", "_")
    case(f"envk_compat_get_{_slug}", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}),
         ["@bundle", "config", "get", _k, "--json"])
    case(f"envk_compat_set_{_slug}", bundle(**{"issues.jsonl": ONE}),
         ["@bundle", "config", "set", _k, _v, "--json"])
    case(f"envk_compat_del_{_slug}", bundle(**{"issues.jsonl": ONE, "config.yaml": _CFG_COMPAT}),
         ["@bundle", "config", "delete", _k, "--no-db", "--json"])

case("envk_compat_bd_json", ONE, ["@BD_JSON=true", "config", "list", "--json"])
case("envk_compat_bd_no_git_ops", ONE, ["@BD_NO_GIT_OPS=true", "config", "list", "--json"])
case("envk_compat_bd_no_push", ONE, ["@BD_NO_PUSH=true", "config", "list", "--json"])
