# Probes for slice 79-last-refusals against br 0.7.6

# 1. DISC-041: rich @tty panels for where, info, config set
case("p1_where_tty", ONE, ["@tty", "where"])
case("p1_where_tty_xterm", ONE, ["@tty", "@TERM=xterm-256color", "where"])
case("p1_where_tty_cols100", ONE, ["@tty", "@COLUMNS=100", "where"])
case("p1_where_tty_redir", json.dumps({
    "real/.beads/issues.jsonl": ONE,
    "real/.beads/config.yaml": "issue_prefix: rr\n",
    ".beads/redirect": "../real/.beads\n",
}), ["@bundle", "@tty", "@TERM=xterm-256color", "where"])
case("p1_info_tty", ONE, ["@tty", "info"])
case("p1_info_tty_xterm", ONE, ["@tty", "@TERM=xterm-256color", "info"])
case("p1_info_tty_schema", ONE, ["@tty", "info", "--schema"])
case("p1_info_tty_proj", stored("clean", ONE), ["@bundle", "@tty", "info", "--projections"])
case("p1_cfg_set_new", ONE, ["@tty", "config", "set", "actor=alice", "--no-db"])
case("p1_cfg_set_upd", ONE, ["@tty", "@TERM=xterm-256color", "config", "set", "issue_prefix=newp", "--no-db"])
case("p1_cfg_set_bool", ONE, ["@tty", "config", "set", "json=true", "--no-db"])
case("p1_cfg_set_user", json.dumps({".beads": "not-a-dir"}), ["@bundle", "@HOME=myhome", "@tty", "config", "set", "actor=bob", "--no-db"])

# 2. DISC-025: update under policy.yaml workflow.capacity & BR_SESSION
_TWO = jsonl(issue("a-1"), issue("a-2"))
_THREE = jsonl(issue("a-1"), issue("a-2"), issue("a-3"))
_POL_SESS = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            hard: 1
"""
_POL_SESS_SOFT = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            soft: 1
            hard: 2
"""
_POL_REPO = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    statuses:
      in_progress:
        soft: 1
        hard: 2
"""
_POL_GROUP = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    groups:
      active:
        statuses: [in_progress, review]
        soft: 1
        hard: 2
"""
_POL_SCOPES = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      actor:
        statuses:
          in_progress:
            hard: 1
      assignee:
        statuses:
          in_progress:
            hard: 1
      harness:
        statuses:
          in_progress:
            hard: 1
      subtree:
        statuses:
          in_progress:
            hard: 1
"""

case("p2_sess_two_s1_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("p2_sess_two_s1_txt_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress"])
case("p2_sess_one_s1_txt", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress"])
case("p2_sess_nodb_two_s1", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--no-db", "--json"])
case("p2_sess_soft_json", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("p2_sess_soft_txt", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress"])
case("p2_sess_soft_toon", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "@BR_OUTPUT_FORMAT=toon", "update", "a-1", "--status", "in_progress"])
case("p2_sess_soft_hard_err", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("p2_sess_claim_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--claim", "--json"])
case("p2_sess_nonstatus_ok", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--title", "T", "--json"])
case("p2_repo_soft_json", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_REPO}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("p2_repo_hard_err", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_REPO}),
     ["@bundle", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("p2_group_soft_json", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_GROUP}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("p2_group_hard_err", bundle(**{"issues.jsonl": _THREE, "policy.yaml": _POL_GROUP}),
     ["@bundle", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("p2_scopes_actor_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SCOPES}),
     ["@bundle", "update", "a-1", "a-2", "--actor", "alice", "--status", "in_progress", "--json"])
case("p2_scopes_assignee_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SCOPES}),
     ["@bundle", "update", "a-1", "a-2", "--assignee", "bob", "--status", "in_progress", "--json"])
case("p2_scopes_harness_err", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SCOPES}),
     ["@bundle", "@BR_HARNESS=h1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("p2_pol_bad_scope", bundle(**{"issues.jsonl": _TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      bogus:\n        statuses:\n          in_progress:\n            hard: 1\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("p2_pol_empty_scope", bundle(**{"issues.jsonl": _TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      session: {}\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("p2_close_with_cap", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "close", "a-1", "--json"])
case("p2_create_with_cap", bundle(**{"issues.jsonl": _TWO, "policy.yaml": _POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "create", "Hi", "-s", "in_progress", "--json"])
