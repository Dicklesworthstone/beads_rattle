# S41: slice 22-setup (round 2) — YAML 1.2 scalars & 65..128-bit ints, config defaults & hash sizing,
# workspace discovery (_beads, redirects, worktrees, metadata, env), policy.yaml workflow/status groups,
# routes.jsonl & mayor/town.json routing, show --no-db (JSON & text), inherited_context, and sync external deps.

# ---- S41.1: YAML 1.2 scalars, escapes, and 65..128-bit integer rejection
for name, cfg in (
    ("hex", "issue_prefix: 0x10\n"),
    ("oct", "issue_prefix: 0o10\n"),
    ("bin", "issue_prefix: 0b101\n"),
    ("plus", "issue_prefix: +42\n"),
    ("double_esc", 'issue_prefix: "p\\x71\\u0032"\n'),
    ("single_esc", "issue_prefix: 'p''q'\n"),
):
    case(f"setupx_yaml_{name}", bundle(**{"issues.jsonl": ONE, "config.yaml": cfg}), ["@bundle", "create", "New", "--json"])
case("setupx_yaml_int65_fail", configured("x: 18446744073709551616\n"), ["@bundle", *LIST])
case("setupx_yaml_int129_ok", configured("x: 340282366920938463463374607431768211456\n"), ["@bundle", *LIST])

# ---- S41.2 & S41.3: Config defaults, hash sizing, startup flags
MANY_31 = jsonl(*(issue(f"a-{i}", title=f"Item {i}") for i in range(1, 32)))
case("setupx_cfg_priority_text", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 1\n"}),
     ["@bundle", "create", "New"])
case("setupx_cfg_priority_bad", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 9\n"}),
     ["@bundle", "create", "New", "--json"])
case("setupx_cfg_type_custom", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_type: spike\n"}),
     ["@bundle", "create", "New", "--json"])
case("setupx_cfg_hash_bump", bundle(**{"issues.jsonl": MANY_31, "config.yaml": "issue_prefix: zz\nmax_collision_prob: 0.01\n"}),
     ["@bundle", "create", "New", "--json"])
case("setupx_cfg_hash_minmax", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nmin_hash_length: 5\nmax_hash_length: 6\n"}),
     ["@bundle", "create", "New", "--json"])
case("setupx_cfg_q_defaults", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 1\ndefault_type: bug\nmin_hash_length: 5\n"}),
     ["@bundle", "q", "Quick", "--json"])
case("setupx_cfg_no_db_create", bundle(**{"issues.jsonl": ONE, "config.yaml": "no-db: true\nissue_prefix: zz\n"}),
     ["@bundle", "create", "New", "--json"])
case("setupx_cfg_lock_timeout", bundle(**{"issues.jsonl": ONE, "config.yaml": "lock-timeout: 500\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("setupx_cfg_history_off", bundle(**{"issues.jsonl": ONE, "config.yaml": "sync:\n  history_enabled: false\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- S41.4 & S41.6: Policy workflow statuses and ready status groups (JSON & text)
SX_REWORK = jsonl(
    issue("a-1", title="Open one", status="open"),
    issue("a-2", title="Rework one", status="rework"),
    issue("a-3", title="Blocked one", status="open", dependencies=[dep("a-3", "a-2")]),
    issue("a-4", title="Deferred one", status="deferred"),
)
SX_POL_READY = "workflow:\n  status_groups:\n    ready: [open, rework]\n"
case("setupx_policy_ready_json", bundle(**{"issues.jsonl": SX_REWORK, "policy.yaml": SX_POL_READY}),
     ["@bundle", "ready", "--json"])
case("setupx_policy_ready_text", bundle(**{"issues.jsonl": SX_REWORK, "policy.yaml": SX_POL_READY}),
     ["@bundle", "ready"])
case("setupx_policy_list_custom", bundle(**{"issues.jsonl": SX_REWORK, "policy.yaml": "workflow:\n  statuses: [open, rework]\n"}),
     ["@bundle", "list", "--status", "rework", "--json"])
case("setupx_policy_strict_reject", bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  strict: true\n  statuses: [open]\n"}),
     ["@bundle", "update", "a-1", "-s", "review", "--json"])
case("setupx_policy_strict_allow", bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  strict: true\n  statuses: [open, review]\n"}),
     ["@bundle", "update", "a-1", "-s", "review", "--json"])

# ---- S41.5: Workspace discovery (_beads, redirects, env, metadata) & external routes.jsonl / town.json
EXT_ISSUES = jsonl(issue("ext-1", title="External one"))
case("setupx_ws_underscore_json", bundle(root={"_beads/issues.jsonl": ONE}), ["@bundle", *LIST])
case("setupx_ws_underscore_text", bundle(root={"_beads/issues.jsonl": ONE}), ["@bundle", "list"])
case("setupx_ws_redirect", bundle(root={"other/.beads/issues.jsonl": OTHER}, **{"redirect": "../other/.beads\n"}),
     ["@bundle", *LIST])
case("setupx_ws_beads_dir", bundle(root={"alt/.beads/issues.jsonl": OTHER}), ["@bundle", "@BEADS_DIR=alt/.beads", *LIST])
case("setupx_ws_beads_jsonl", bundle(root={"ext.jsonl": OTHER}, **{"issues.jsonl": ONE}), ["@bundle", "@BEADS_JSONL=ext.jsonl", *LIST])
case("setupx_ws_meta_jsonl", bundle(**{"custom.jsonl": OTHER, "metadata.json": '{"jsonl_export":"custom.jsonl"}'}),
     ["@bundle", *LIST])
case("setupx_ws_meta_db", bundle(**{"issues.jsonl": ONE, "metadata.json": '{"database":"custom.db"}'}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("setupx_ws_beads_jsonl_fallback", bundle(**{"beads.jsonl": OTHER}), ["@bundle", *LIST])
case("setupx_ws_no_file_create", bundle(), ["@bundle", "create", "First", "--json"])

case("setupx_route_show_ext_json",
     bundle(root={"ext/.beads/issues.jsonl": EXT_ISSUES},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext-","path":"ext"}\n'}),
     ["@bundle", "show", "ext-1", "--json"])
case("setupx_route_show_ext_text",
     bundle(root={"ext/.beads/issues.jsonl": EXT_ISSUES},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext-","path":"ext"}\n'}),
     ["@bundle", "show", "ext-1"])
case("setupx_route_comments_ext",
     bundle(root={"ext/.beads/issues.jsonl": jsonl(issue("ext-1", title="Ext", comments=[comment("ext-1", text="hi")]))},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext-","path":"ext"}\n'}),
     ["@bundle", "comments", "ext-1", "--json"])
case("setupx_route_town_ext",
     bundle(root={"mayor/town.json": "{}\n", "ext/.beads/issues.jsonl": EXT_ISSUES,
                  "sub/.beads/issues.jsonl": ONE},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext-","path":"ext"}\n'}),
     ["@bundle", "@in=sub", "show", "ext-1", "--json"])

# ---- S41.7: `show --no-db` (JSON & text)
SX_NODB = jsonl(
    issue("a-0", title="Parent"),
    issue("a-1", title="Rich", description="Body text", labels=["z", "a"], status="closed", closed_at=T,
          close_reason="done", acceptance_criteria="- [ ] step 1\n- [x] step 2\n",
          dependencies=[
              dep("a-1", "a-0", kind="parent-child"),
              dep("a-1", "a-99", kind="Discovered_From"),
          ],
          comments=[comment("a-1", id=2, author="bob", text="second"), comment("a-1", id=1, author="ann", text="first")]),
    issue("a-2", title="Child", dependencies=[dep("a-2", "a-1", kind="blocks")]),
    issue("a-wisp-1", title="Wisp", ephemeral=True),
)
case("setupx_show_nodb_json", SX_NODB, ["show", "a-1", "--no-db", "--json"])
case("setupx_show_nodb_text", SX_NODB, ["show", "a-1", "--no-db"])
case("setupx_show_nodb_wisp", SX_NODB, ["show", "a-wisp-1", "--no-db", "--json"])
case("setupx_show_nodb_multi", SX_NODB, ["show", "a-1", "a-2", "--no-db", "--json"])

# ---- S41.8: `inherited_context` on `show` (JSON & text) and `update` (text)
SX_INH = jsonl(
    issue("e-1", title="Root Epic", issue_type="epic", agent_context="Epic guidance"),
    issue("p-1", title="Mid Parent", agent_context="Parent guidance",
          dependencies=[dep("p-1", "e-1", kind="parent-child")]),
    issue("c-1", title="Child One", dependencies=[dep("c-1", "p-1", kind="parent-child")]),
    issue("c-2", title="Child Two", dependencies=[dep("c-2", "e-1", kind="parent-child")]),
)
SX_INH_CFG = "inherited_context:\n  enabled: true\n"
case("setupx_inh_show_json", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "show", "c-1", "--json"])
case("setupx_inh_show_text", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "show", "c-1"])
case("setupx_inh_show_multi_text", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "show", "c-1", "c-2"])
case("setupx_inh_show_env", bundle(**{"issues.jsonl": SX_INH}),
     ["@bundle", "@BR_INHERITED_CONTEXT=1", "show", "c-1", "--json"])
case("setupx_inh_show_env_off", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "@BR_INHERITED_CONTEXT=0", "show", "c-1", "--json"])
case("setupx_inh_show_nodb", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "show", "c-1", "--no-db", "--json"])
case("setupx_inh_update_text", bundle(**{"issues.jsonl": SX_INH, "config.yaml": SX_INH_CFG}),
     ["@bundle", "update", "c-1", "-s", "in_progress"])

# ---- S41.9: `sync` external dependency counting
SX_EXT_SYNC = jsonl(issue("a-1", dependencies=[dep("a-1", "external:other:b-1", kind="blocks")]))
case("setupx_sync_ext_status", bundle(**{"issues.jsonl": SX_EXT_SYNC}), ["@bundle", "sync", "--status", "--json"])
case("setupx_sync_ext_flush", bundle(**{"issues.jsonl": SX_EXT_SYNC}), ["@bundle", "sync", "--flush-only", "--json"])

# ---- S41.10: `close_policy` five gates & `--bypass-policy` JSONL audit export
SX_POL_REASON40 = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 40\n"
SX_POL_REASON80 = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 80\n"
SX_POL_REASON_DEF = "close_policy:\n  require_close_reason:\n    enabled: true\n"
SX_POL_REASON5 = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 5\n"
SX_POL_REASON6 = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 6\n"
SX_R40 = "Fixed root cause and verified unit tests"
SX_R80 = "Fixed root cause in parser, added regression tests, and verified commit:abc12345"

case("setupx_cpol_reason_short", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON40}),
     ["@bundle", "close", "a-1", "--reason", "too short", "--json"])
case("setupx_cpol_reason_none", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON40}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_reason_default20", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON_DEF}),
     ["@bundle", "close", "a-1", "--reason", "too short", "--json"])
case("setupx_cpol_reason_ok40", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON40}),
     ["@bundle", "close", "a-1", "--reason", SX_R40, "--json"])
case("setupx_cpol_reason_ok80", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON80}),
     ["@bundle", "close", "a-1", "--reason", SX_R80, "--json"])
case("setupx_cpol_reason_utf8_ok", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON5}),
     ["@bundle", "close", "a-1", "--reason", "αβγδε", "--json"])
case("setupx_cpol_reason_utf8_short", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REASON6}),
     ["@bundle", "close", "a-1", "--reason", "αβγδε", "--json"])

SX_POL_REFS = "close_policy:\n  require_typed_references:\n    enabled: true\n"
SX_POL_REFS_CUSTOM = "close_policy:\n  require_typed_references:\n    enabled: true\n    required_kinds: [commit, pr]\n"
SX_POL_REFS_TICKET = "close_policy:\n  require_typed_references:\n    enabled: true\n    required_kinds: [ticket]\n"
case("setupx_cpol_refs_none", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REFS}),
     ["@bundle", "close", "a-1", "--reason", "fixed without typed refs", "--json"])
case("setupx_cpol_refs_builtin_ok", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REFS}),
     ["@bundle", "close", "a-1", "--reason", "Fixed in commit:abc1234", "--json"])
case("setupx_cpol_refs_wrong_kind", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REFS_CUSTOM}),
     ["@bundle", "close", "a-1", "--reason", "Reviewed by reviewer:alice", "--json"])
case("setupx_cpol_refs_custom_ok", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_REFS_TICKET}),
     ["@bundle", "close", "a-1", "--reason", "Resolved (ticket:T-99)", "--json"])

SX_POL_DEFDEP = "close_policy:\n  forbid_close_with_deferred_dependents:\n    enabled: true\n"
SX_DEFDEP_BLOCK = jsonl(
    issue("a-1", title="Prereq"),
    issue("a-2", title="Deferred dep", status="deferred", dependencies=[dep("a-2", "a-1", kind="blocks")]),
)
SX_DEFDEP_OPEN = jsonl(
    issue("a-1", title="Prereq"),
    issue("a-2", title="Open dep", status="open", dependencies=[dep("a-2", "a-1", kind="blocks")]),
)
SX_DEFDEP_REL = jsonl(
    issue("a-1", title="Prereq"),
    issue("a-2", title="Deferred rel", status="deferred", dependencies=[dep("a-2", "a-1", kind="related")]),
)
case("setupx_cpol_defdep_block", bundle(**{"issues.jsonl": SX_DEFDEP_BLOCK, "policy.yaml": SX_POL_DEFDEP}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_defdep_open_ok", bundle(**{"issues.jsonl": SX_DEFDEP_OPEN, "policy.yaml": SX_POL_DEFDEP}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_defdep_rel_ok", bundle(**{"issues.jsonl": SX_DEFDEP_REL, "policy.yaml": SX_POL_DEFDEP}),
     ["@bundle", "close", "a-1", "--json"])

SX_POL_AC = "close_policy:\n  require_acceptance_criteria_satisfied:\n    enabled: true\n"
case("setupx_cpol_ac_unchecked",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="- [ ] step 1\n- [x] step 2\n")), "policy.yaml": SX_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_ac_checked_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="- [x] step 1\n- [x] step 2\n")), "policy.yaml": SX_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_ac_desc_sec",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="## Overview\nOk\n## Acceptance Criteria\n* [ ] verify\n")), "policy.yaml": SX_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_ac_desc_other_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="## Overview\n- [ ] not AC\n")), "policy.yaml": SX_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("setupx_cpol_ac_fence_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="## Acceptance Criteria\n```md\n- [ ] in code\n```\n- [x] done\n")), "policy.yaml": SX_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])

SX_POL_SELF = "close_policy:\n  forbid_self_close_after_in_progress:\n    enabled: true\n"
case("setupx_cpol_self_no_event_ok", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_SELF}),
     ["@bundle", "close", "a-1", "--actor", "alice", "--json"])

SX_POL_ALL5 = (
    "allow_bypass: true\n"
    "close_policy:\n"
    "  require_close_reason:\n"
    "    enabled: true\n"
    "    min_length: 40\n"
    "  require_acceptance_criteria_satisfied:\n"
    "    enabled: true\n"
    "  forbid_self_close_after_in_progress:\n"
    "    enabled: true\n"
    "  require_typed_references:\n"
    "    enabled: true\n"
    "    required_kinds: [commit, pr]\n"
    "  forbid_close_with_deferred_dependents:\n"
    "    enabled: true\n"
)
SX_POL_NO_BYPASS = (
    "allow_bypass: false\n"
    "close_policy:\n"
    "  require_close_reason:\n"
    "    enabled: true\n"
    "    min_length: 80\n"
    "  require_typed_references:\n"
    "    enabled: true\n"
    "  forbid_close_with_deferred_dependents:\n"
    "    enabled: true\n"
)
SX_ALL5_FAIL_ISSUES = jsonl(
    issue("a-1", title="Prereq", acceptance_criteria="- [ ] unfinished\n"),
    issue("a-2", title="Deferred dep", status="deferred", dependencies=[dep("a-2", "a-1", kind="blocks")]),
)
case("setupx_cpol_bypass_all5", bundle(**{"issues.jsonl": SX_ALL5_FAIL_ISSUES, "policy.yaml": SX_POL_ALL5}),
     ["@bundle", "close", "a-1", "--reason", "short", "--bypass-policy", "--bypass-reason", "emergency hotfix", "--json"])
case("setupx_cpol_bypass_clean_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="- [x] done\n")), "policy.yaml": SX_POL_ALL5}),
     ["@bundle", "close", "a-1", "--reason", SX_R80, "--bypass-policy", "--bypass-reason", "unused", "--json"])
case("setupx_cpol_bypass_denied", bundle(**{"issues.jsonl": ONE, "policy.yaml": SX_POL_NO_BYPASS}),
     ["@bundle", "close", "a-1", "--reason", "short", "--bypass-policy", "--bypass-reason", "override", "--json"])
case("setupx_cpol_combo_pass",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="- [x] done\n")), "policy.yaml": SX_POL_ALL5}),
     ["@bundle", "close", "a-1", "--reason", SX_R80, "--json"])
