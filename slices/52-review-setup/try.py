# Probe uncertain br 0.7.6 behaviors for slice 52-review-setup before locking cases.py
import sqlite3 as _s52_sq
import tempfile as _s52_tf


def _s52_sql(base_kind, orders, text=None, **more):
    files = {}
    with _s52_tf.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s52_sq.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


# 1. YAML 1.2 scalars + 4-layer prefix alias precedence
case("try_yaml_float_100", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: 1.00\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("try_yaml_sci_neg", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: 1e-2\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("try_yaml_esc_bigu", bundle(**{"issues.jsonl": ONE, "config.yaml": 'actor: "a\\U00000042c"\n'}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("try_prefix_alias_layers",
     bundle(home={".config/beads/config.yaml": "issue_prefix: usr\n"},
            **{"issues.jsonl": ONE, "config.yaml": "prefix: prj\n"}),
     ["@bundle", "create", "New", "--json"])

# 2. Inherited context: JSON pretty-print, Debug title, cycle, --no-db, already in_progress, 2 children update
_INH_J = jsonl(
    issue("e-1", title='Root "A" \\ \'B\'', issue_type="epic", agent_context='{"goal":"ship","step":1}'),
    issue("c-1", title="Child 1", status="in_progress", dependencies=[dep("c-1", "e-1", kind="parent-child")]),
    issue("c-2", title="Child 2", status="open", dependencies=[dep("c-2", "e-1", kind="parent-child")]),
    issue("c-3", title="Child 3", status="open", dependencies=[dep("c-3", "e-1", kind="parent-child")]),
)
_INH_CYC = jsonl(
    issue("p-1", title="P1", agent_context="ctx1", dependencies=[dep("p-1", "p-2", kind="parent-child")]),
    issue("p-2", title="P2", agent_context="ctx2", dependencies=[dep("p-2", "p-1", kind="parent-child")]),
    issue("c-1", title="C1", dependencies=[dep("c-1", "p-1", kind="parent-child")]),
)
case("try_inh_pretty_text", bundle(**{"issues.jsonl": _INH_J, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "show", "c-1"])
case("try_inh_nodb_json", bundle(**{"issues.jsonl": _INH_J, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "show", "c-1", "--no-db", "--json"])
case("try_inh_nodb_text", bundle(**{"issues.jsonl": _INH_J, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "show", "c-1", "--no-db"])
case("try_inh_upd_already_ip", bundle(**{"issues.jsonl": _INH_J, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "update", "c-1", "-s", "in_progress", "--notes", "hello"])
case("try_inh_upd_two_children", bundle(**{"issues.jsonl": _INH_J, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "update", "c-2", "c-3", "-s", "in_progress"])
case("try_inh_cycle_text", bundle(**{"issues.jsonl": _INH_CYC, "config.yaml": "inherited_context:\n  enabled: true\n"}),
     ["@bundle", "show", "c-1"])

# 3. Routes: mixed local + external, two externals
_EXT1 = jsonl(issue("ext1-1", title="Ext One"))
_EXT2 = jsonl(issue("ext2-1", title="Ext Two"))
_ROUTES_2 = '{"prefix":"ext1-","path":"e1"}\n{"prefix":"ext2-","path":"e2"}\n'
case("try_route_mixed_show",
     bundle(root={"e1/.beads/issues.jsonl": _EXT1, "e2/.beads/issues.jsonl": _EXT2},
            **{"issues.jsonl": ONE, "routes.jsonl": _ROUTES_2}),
     ["@bundle", "show", "a-1", "ext1-1", "--json"])
case("try_route_two_ext_show",
     bundle(root={"e1/.beads/issues.jsonl": _EXT1, "e2/.beads/issues.jsonl": _EXT2},
            **{"issues.jsonl": ONE, "routes.jsonl": _ROUTES_2}),
     ["@bundle", "show", "ext1-1", "ext2-1", "--json"])

# 4. close_policy edge cases: bypass with no violation, blank bypass-reason without flag, multi-id with closed+open
_CPOL_R = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 10\n"
case("try_cpol_bypass_noviol",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CPOL_R}),
     ["@bundle", "close", "a-1", "-r", "long enough close reason", "--bypass-policy", "--bypass-reason", "just in case", "--json"])
case("try_cpol_pass_writes_meta",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CPOL_R}),
     ["@bundle", "close", "a-1", "-r", "long enough close reason", "--json"])
case("try_cpol_blank_reason_noflag",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CPOL_R}),
     ["@bundle", "close", "a-1", "-r", "long enough close reason", "--bypass-reason", "   ", "--json"])
_CLOSED_AND_OPEN = jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2", status="open"))
case("try_cpol_multi_closed_open",
     bundle(**{"issues.jsonl": _CLOSED_AND_OPEN, "policy.yaml": _CPOL_R}),
     ["@bundle", "close", "a-1", "a-2", "-r", "short", "--json"])

# 5. Capacity policy edge cases & enforcement on update
_CAP_POL_ADV = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    extra_ignored: 1\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    admission:\n"
    "      - from: open\n"
    "        to: in_progress\n"
    "        require_below:\n"
    "          statuses:\n"
    "            blocked: 2\n"
    "    scopes:\n"
    "      actor:\n"
    "        statuses:\n"
    "          review:\n"
    "            hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
    "      unknown_opt: true\n"
)
case("try_cap_adm_status",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CAP_POL_ADV}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "blocked", "--provider", "lead", "--reason", "r", "--robot"])
case("try_cap_scope_status",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CAP_POL_ADV}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "review", "--provider", "lead", "--reason", "r", "--robot"])
case("try_cap_partial_id",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _CAP_POL_ADV}),
     ["@bundle", "capacity", "exempt", "1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("try_cap_update_hard_block",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="open")),
               "policy.yaml": "workflow:\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n"}),
     ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])

# 6. Audit edge cases
case("try_arec_neg_exit", ONE,
     ['@stdin={"id":"int-neg1","kind":"tool_call","exit_code":-1}', "audit", "record", "--stdin", "--json"])
case("try_arec_unknown_key", ONE,
     ['@stdin={"id":"int-u1","kind":"tool_call","foo_bar":123}', "audit", "record", "--stdin", "--json"])
case("try_arec_extra_order", ONE,
     ['@stdin={"id":"int-e1","kind":"tool_call","extra":{"z":1,"a":2}}', "audit", "record", "--stdin", "--json"])
case("try_arec_underscore", bundle(root={"_beads/issues.jsonl": ONE}),
     ["@bundle", '@stdin={"id":"int-u2","kind":"llm_call"}', "audit", "record", "--stdin", "--json"])
