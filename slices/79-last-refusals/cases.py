# S99: slice 79-last-refusals — rich `@tty` panels for `where`/`info`/`config set` (DISC-041),
# `update` under `.beads/policy.yaml` `workflow.capacity` & `BR_SESSION` (DISC-025), and
# `db_ready_link` symlink parity checks (DISC-022).
import hashlib as _s79_hashlib
import sqlite3 as _s79_sqlite3
import tempfile as _s79_tempfile
import zlib as _s79_zlib


def _s79_with_sql(base_kind, orders, text=None, **more):
    files = {}
    with _s79_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s79_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        if text is not None:
            h = _s79_hashlib.sha256(text.encode("utf-8")).hexdigest()
            db.execute("INSERT OR REPLACE INTO metadata (key, value) VALUES ('jsonl_content_hash', ?)", (h,))
            db.execute("DELETE FROM metadata WHERE key IN ('jsonl_fast_witness', 'jsonl_row_hashes')")
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s79_zlib.compress(raw, 9).hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


# ============================================================================
# S99.1: Rich `@tty` panels for `where`, `info`, and `config set` (DISC-041)
# ============================================================================
_S79_REDIR = json.dumps({
    "real/.beads/issues.jsonl": ONE,
    "real/.beads/config.yaml": "issue_prefix: rr\n",
    ".beads/redirect": "../real/.beads\n",
})
_S79_NOPFX = json.dumps({
    ".beads/issues.jsonl": "",
    ".beads/config.yaml": "actor: alice\n",
})
_S79_NO_JSONL = bundle(**{k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"})
_S79_NESTED_CFG = bundle(**{
    "issues.jsonl": ONE,
    "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n",
})
_S79_USER_SCOPE = json.dumps({
    ".beads": "not-a-dir",
})

# where
case("lastref_where_tty_default", ONE, ["@tty", "where"])
case("lastref_where_tty_xterm", ONE, ["@tty", "@TERM=xterm-256color", "where"])
case("lastref_where_tty_unknown", ONE, ["@tty", "@TERM=unknown", "where"])
case("lastref_where_tty_dumb", ONE, ["@tty", "@TERM=dumb", "where"])
case("lastref_where_tty_nocolor", ONE, ["@tty", "where", "--no-color"])
case("lastref_where_tty_json", ONE, ["@tty", "where", "--json"])
case("lastref_where_tty_q", ONE, ["@tty", "where", "-q"])
case("lastref_where_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "where"])
case("lastref_where_tty_nodb", ONE, ["@tty", "where", "--no-db"])
case("lastref_where_tty_cols100", ONE, ["@tty", "@COLUMNS=100", "where"])
case("lastref_where_tty_redir", _S79_REDIR, ["@bundle", "@tty", "@TERM=xterm-256color", "where"])
case("lastref_where_tty_nopfx", _S79_NOPFX, ["@bundle", "@tty", "where"])
case("lastref_where_plain", ONE, ["where"])
case("lastref_where_json", ONE, ["where", "--json"])

# info
case("lastref_info_tty_default", ONE, ["@tty", "info"])
case("lastref_info_tty_xterm", ONE, ["@tty", "@TERM=xterm-256color", "info"])
case("lastref_info_tty_unknown", ONE, ["@tty", "@TERM=unknown", "info"])
case("lastref_info_tty_nocolor", ONE, ["@tty", "info", "--no-color"])
case("lastref_info_tty_json", ONE, ["@tty", "info", "--json"])
case("lastref_info_tty_q", ONE, ["@tty", "info", "-q"])
case("lastref_info_tty_toon", ONE, ["@tty", "@BR_OUTPUT_FORMAT=toon", "info"])
case("lastref_info_tty_nodb", ONE, ["@tty", "info", "--no-db"])
case("lastref_info_tty_db", stored("clean", ONE), ["@bundle", "@tty", "@TERM=xterm-256color", "info"])
case("lastref_info_tty_schema", stored("clean", ONE), ["@bundle", "@tty", "@TERM=xterm-256color", "info", "--schema"])
case("lastref_info_tty_proj", stored("clean", ONE), ["@bundle", "@tty", "@TERM=xterm-256color", "info", "--projections"])
case("lastref_info_tty_schema_proj", stored("clean", ONE), ["@bundle", "@tty", "info", "--schema", "--projections"])
case("lastref_info_tty_no_jsonl", _S79_NO_JSONL, ["@bundle", "@tty", "info"])
case("lastref_info_plain_proj", stored("clean", ONE), ["@bundle", "info", "--projections"])
case("lastref_info_json_proj", stored("clean", ONE), ["@bundle", "info", "--projections", "--no-db", "--json"])

# config set
case("lastref_cfgset_tty_new", ONE, ["@tty", "config", "set", "actor=alice", "--no-db"])
case("lastref_cfgset_tty_xterm_upd", ONE, ["@tty", "@TERM=xterm-256color", "config", "set", "issue_prefix=newp", "--no-db"])
case("lastref_cfgset_tty_unknown_term", ONE, ["@tty", "@TERM=unknown", "config", "set", "issue_prefix=newp", "--no-db"])
case("lastref_cfgset_tty_nocolor", ONE, ["@tty", "config", "set", "actor=alice", "--no-db", "--no-color"])
case("lastref_cfgset_tty_json", ONE, ["@tty", "config", "set", "actor=alice", "--no-db", "--json"])
case("lastref_cfgset_tty_q", ONE, ["@tty", "config", "set", "actor=alice", "--no-db", "-q"])
case("lastref_cfgset_tty_bool", ONE, ["@tty", "config", "set", "json=true", "--no-db"])
case("lastref_cfgset_tty_int", ONE, ["@tty", "config", "set", "lock_timeout=5000", "--no-db"])
case("lastref_cfgset_tty_two_args", ONE, ["@tty", "config", "set", "actor", "alice", "--no-db"])
case("lastref_cfgset_tty_nested_upd", _S79_NESTED_CFG, ["@bundle", "@tty", "config", "set", "display.color=false", "--no-db"])
case("lastref_cfgset_tty_user_scope", _S79_USER_SCOPE, ["@bundle", "@HOME=myhome", "@tty", "config", "set", "actor=bob", "--no-db"])
case("lastref_cfgset_tty_with_db", stored("clean", ONE), ["@bundle", "@tty", "config", "set", "actor=alice"])
case("lastref_cfgset_tty_unknown_key", ONE, ["@tty", "config", "set", "bogus_key=1", "--no-db"])
case("lastref_cfgset_plain_upd", ONE, ["config", "set", "issue_prefix=newp", "--no-db"])
case("lastref_cfgset_json_upd", ONE, ["config", "set", "issue_prefix=newp", "--no-db", "--json"])

# ============================================================================
# S99.2: `update` under `.beads/policy.yaml` `workflow.capacity` & `BR_SESSION` (DISC-025)
# ============================================================================
_S79_TWO = jsonl(issue("a-1"), issue("a-2"))
_S79_THREE = jsonl(issue("a-1"), issue("a-2"), issue("a-3"))
_S79_ONE_INPROG = jsonl(issue("a-1", status="in_progress"), issue("a-2"))
_S79_SUBTREE = jsonl(
    issue("a-1", title="Root1", issue_type="epic"),
    issue("a-2", title="Child1A", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", title="Child1B", dependencies=[dep("a-3", "a-1", kind="parent-child")]),
    issue("b-1", title="Root2", issue_type="epic"),
)

_S79_POL_SESS = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            hard: 1
"""
_S79_POL_SESS_SOFT = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      session:
        statuses:
          in_progress:
            soft: 1
            hard: 2
"""
_S79_POL_SESS_GRP = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    scopes:
      session:
        groups:
          wip:
            statuses: [in_progress, review]
            soft: 1
            hard: 1
"""
_S79_POL_SESS_GRP_SOFT = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    scopes:
      session:
        groups:
          wip:
            statuses: [in_progress, review]
            soft: 1
            hard: 2
"""
_S79_POL_REPO = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    statuses:
      in_progress:
        soft: 1
        hard: 2
"""
_S79_POL_GROUP = """workflow:
  statuses: [open, in_progress, review, closed]
  capacity:
    groups:
      active:
        statuses: [in_progress, review]
        soft: 1
        hard: 2
"""
_S79_POL_ACTOR = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      actor:
        statuses:
          in_progress:
            hard: 1
"""
_S79_POL_ASSIGNEE = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      assignee:
        statuses:
          in_progress:
            hard: 1
"""
_S79_POL_HARNESS = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      harness:
        statuses:
          in_progress:
            hard: 1
"""
_S79_POL_SUBTREE = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    scopes:
      subtree:
        statuses:
          in_progress:
            hard: 1
"""
_S79_POL_EXEMPT = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    statuses:
      in_progress:
        hard: 1
    exemptions:
      providers: [lead]
"""

_S79_DB_OCC_S1 = _s79_with_sql(
    "rich",
    [
        "UPDATE issues SET status = 'in_progress' WHERE id = 'a-1'",
        "INSERT OR REPLACE INTO dirty_issues (issue_id, marked_at) VALUES ('a-1', '2026-09-21 10:00:00')",
        "INSERT INTO capacity_occupancy (issue_id, actor, session, recorded_at) VALUES ('a-1', 'alice', 's1', '2026-09-21 10:00:00')",
    ],
    text=None,
    **{"policy.yaml": _S79_POL_SESS},
)

_S79_DB_EXEMPT_A1 = _s79_with_sql(
    "rich",
    [
        "INSERT INTO capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
        "VALUES ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
    ],
    text=None,
    **{"policy.yaml": _S79_POL_EXEMPT},
)

# Session scope: pass, trim, fail, unset, blank, claim, non-status, same-status, soft, group, DB occupancy
case("lastref_cap_sess_one_json", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_sess_one_text", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress"])
case("lastref_cap_sess_one_q", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "-q"])
case("lastref_cap_sess_one_toon", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "@BR_OUTPUT_FORMAT=toon", "update", "a-1", "--status", "in_progress"])
case("lastref_cap_sess_trimmed_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=  s1  ", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_sess_two_err_json", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_sess_two_err_text", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress"])
case("lastref_cap_sess_two_nodb_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--no-db", "--json"])
case("lastref_cap_sess_unset_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_sess_blank_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=   ", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_sess_claim_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--claim", "--json"])
case("lastref_cap_sess_claim_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--claim", "--json"])
case("lastref_cap_sess_nonstatus_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--title", "New", "--json"])
case("lastref_cap_sess_same_status_ok", bundle(**{"issues.jsonl": _S79_ONE_INPROG, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_sess_soft_json", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_sess_soft_text", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress"])
case("lastref_cap_sess_soft_toon", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "@BR_OUTPUT_FORMAT=toon", "update", "a-1", "--status", "in_progress"])
case("lastref_cap_sess_soft_q", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "-q"])
case("lastref_cap_sess_soft_hard_err", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("lastref_cap_sess_group_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS_GRP}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_sess_group_soft_json", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_SESS_GRP_SOFT}),
     ["@bundle", "@BR_SESSION=s1", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_sess_db_occ_hit", _S79_DB_OCC_S1,
     ["@bundle", "@BR_SESSION=s1", "update", "a-3", "--status", "in_progress", "--json"])
case("lastref_cap_sess_db_occ_other", _S79_DB_OCC_S1,
     ["@bundle", "@BR_SESSION=s2", "update", "a-3", "--status", "in_progress", "--json"])

# Repository statuses/groups, actor/assignee/harness/subtree scopes, exemptions
case("lastref_cap_repo_soft_json", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_REPO}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_repo_hard_err", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_REPO}),
     ["@bundle", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("lastref_cap_group_soft_json", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_GROUP}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_group_hard_err", bundle(**{"issues.jsonl": _S79_THREE, "policy.yaml": _S79_POL_GROUP}),
     ["@bundle", "update", "a-1", "a-2", "a-3", "--status", "in_progress", "--json"])
case("lastref_cap_actor_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_ACTOR}),
     ["@bundle", "update", "a-1", "a-2", "--actor", "alice", "--status", "in_progress", "--json"])
case("lastref_cap_assignee_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_ASSIGNEE}),
     ["@bundle", "update", "a-1", "a-2", "--assignee", "bob", "--status", "in_progress", "--json"])
case("lastref_cap_assignee_unset_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_ASSIGNEE}),
     ["@bundle", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_harness_env_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_HARNESS}),
     ["@bundle", "@BR_HARNESS=h1", "update", "a-1", "a-2", "--status", "in_progress", "--json"])
case("lastref_cap_harness_flag_err", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_HARNESS}),
     ["@bundle", "update", "a-1", "a-2", "--harness", "h1", "--status", "in_progress", "--json"])
case("lastref_cap_subtree_err", bundle(**{"issues.jsonl": _S79_SUBTREE, "policy.yaml": _S79_POL_SUBTREE}),
     ["@bundle", "update", "a-2", "a-3", "--status", "in_progress", "--json"])
case("lastref_cap_subtree_diff_ok", bundle(**{"issues.jsonl": _S79_SUBTREE, "policy.yaml": _S79_POL_SUBTREE}),
     ["@bundle", "update", "a-2", "b-1", "--status", "in_progress", "--json"])
case("lastref_cap_exempt_ok", _S79_DB_EXEMPT_A1,
     ["@bundle", "update", "a-1", "a-3", "--status", "in_progress", "--json"])

# Capacity policy validation errors & close/create parity
case("lastref_cap_val_bad_scope", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      bogus:\n        statuses:\n          in_progress:\n            hard: 1\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_val_empty_scope", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      session: {}\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_val_undeclared", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": "workflow:\n  statuses: [open]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n"}),
     ["@bundle", "update", "a-1", "--status", "open", "--json"])
case("lastref_cap_val_soft_gt_hard", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 3\n        hard: 1\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_val_zero_hard", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 0\n"}),
     ["@bundle", "update", "a-1", "--status", "in_progress", "--json"])
case("lastref_cap_close_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "close", "a-1", "--json"])
case("lastref_cap_create_ok", bundle(**{"issues.jsonl": _S79_TWO, "policy.yaml": _S79_POL_SESS}),
     ["@bundle", "@BR_SESSION=s1", "create", "Hi", "-s", "in_progress", "--json"])

# ============================================================================
# S99.3: `db_ready_link` symlinked DB parity checks (DISC-022)
# ============================================================================
_S79_LINK_DB = stored("clean", ONE, name="real.db", **{"beads.db": "link:real.db"})
case("lastref_ready_link_nodb_json", _S79_LINK_DB, ["@bundle", "ready", "--no-db", "--json"])
case("lastref_ready_link_nodb_text", _S79_LINK_DB, ["@bundle", "ready", "--no-db"])
case("lastref_ready_link_direct_json", _S79_LINK_DB, ["@bundle", "--json", "ready"])
case("lastref_blocked_link_nodb_json", _S79_LINK_DB, ["@bundle", "blocked", "--no-db", "--json"])
case("lastref_blocked_link_direct_json", _S79_LINK_DB, ["@bundle", "--json", "blocked"])
