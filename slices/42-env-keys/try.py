# Third probe batch: valid policy.yaml for BR_SESSION, inherited_context edge cases, fast_open command list

_POL_SESS = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            hard: 1
"""
_TWO_OPEN = jsonl(issue("a-1"), issue("a-2"))
case("try_s3_pol_one_sess", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("try_s3_pol_two_sess", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("try_s3_pol_two_nosess", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("try_s3_pol_two_blank", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=   ", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("try_s3_pol_coord", bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress", assignee="me")), "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "coordination", "status", "--json"])
case("try_s3_pol_create_sess", bundle(**{"issues.jsonl": _TWO_OPEN, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "create", "hi", "--json"])

# --- inherited_context edge cases ---
_CFG_INH_ON = "issue_prefix: zz\ninherited_context:\n  enabled: true\n"
_CFG_INH_FLAT = "issue_prefix: zz\ninherited_context.enabled: true\n"
_CFG_INH_STR = 'issue_prefix: zz\ninherited_context:\n  enabled: "true"\n'
_EDGE = jsonl(
    issue("a-1", title='Top "Q" \\ \t \u00e9', issue_type="epic", agent_context='{"z":1,"a":2,"empty":{},"arr":[]}'),
    issue("a-2", title="Child 1", status="open", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", title="Child 2", status="in_progress", dependencies=[dep("a-3", "a-1", kind="parent-child")]),
    issue("a-4", title="Tomb Parent", status="tombstone", agent_context='{"dead":1}'),
    issue("a-5", title="Orphan of Tomb", dependencies=[dep("a-5", "a-4", kind="parent-child")]),
    issue("a-6", title="Cyc A", agent_context='{"cyc":"a"}', dependencies=[dep("a-6", "a-7", kind="parent-child")]),
    issue("a-7", title="Cyc B", agent_context='{"cyc":"b"}', dependencies=[dep("a-7", "a-6", kind="parent-child")]),
    issue("a-8", title="Child of Cyc", dependencies=[dep("a-8", "a-6", kind="parent-child")]),
    issue("a-9", title="Child 3", status="open", dependencies=[dep("a-9", "a-1", kind="parent-child")]),
)
case("try_i3_flat_yaml", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_FLAT}),
     ["@bundle", "show", "a-2", "--json"])
case("try_i3_str_yaml", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_STR}),
     ["@bundle", "show", "a-2", "--json"])
case("try_i3_title_escape", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "show", "a-2"])
case("try_i3_tomb_parent", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "show", "a-5", "--json"])
case("try_i3_cycle", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "show", "a-8", "--json"])
case("try_i3_upd_two", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "update", "a-2", "a-9", "--status", "in_progress"])
case("try_i3_upd_already", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "update", "a-3", "--status", "in_progress"])
case("try_i3_show_nodb", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "show", "a-2", "--no-db", "--json"])
case("try_i3_env_empty", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "@BR_INHERITED_CONTEXT=", "show", "a-2", "--json"])
case("try_i3_env_no", bundle(**{"issues.jsonl": _EDGE, "config.yaml": _CFG_INH_ON}),
     ["@bundle", "@BR_INHERITED_CONTEXT=NO", "show", "a-2", "--json"])

# --- BR_DISABLE_READ_ONLY_FAST_OPEN remaining commands ---
_CLEAN_DB = DATABASES["clean"]["beads.db"]
_RO_LOCK = bundle(**{"issues.jsonl": ONE, "beads.db": _CLEAN_DB, ".write.lock": "mode:000:"})
for tag, cmd in (("ready", ["ready", "--json"]), ("blocked", ["blocked", "--json"]),
                 ("stale", ["stale", "--json"]), ("lint", ["lint", "--json"]),
                 ("orphans", ["orphans", "--json"]), ("changelog", ["changelog", "--json"]),
                 ("graph", ["graph", "--all", "--json"]), ("deplist", ["dep", "list", "a-1", "--json"]),
                 ("deptree", ["dep", "tree", "a-1", "--json"]), ("epic", ["epic", "status", "--json"]),
                 ("coord", ["coordination", "status", "--json"]), ("sched", ["scheduler", "--json"]),
                 ("lablist", ["label", "list", "a-1", "--json"]), ("stats_noact", ["stats", "--no-activity", "--json"])):
    case(f"try_fo3_{tag}_def", _RO_LOCK, ["@bundle", *cmd])
    case(f"try_fo3_{tag}_off", _RO_LOCK, ["@bundle", "@BR_DISABLE_READ_ONLY_FAST_OPEN=1", *cmd])
