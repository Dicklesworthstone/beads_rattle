"""Random inputs for slice 35: audit record/coordination/label options and capacity exempt/renew/revoke options."""
import base64
import gzip
import json
import pathlib
import sqlite3
import tempfile

ONE = b'{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'

CAP_POLICY_STD = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    groups:\n"
    "      wip:\n"
    "        statuses: [in_progress, blocked]\n"
    "        hard: 2\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)
CAP_POLICY_UPPER = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      In_Progress:\n"
    "        hard: 1\n"
    "    groups:\n"
    "      WIP:\n"
    "        statuses: [in_progress, blocked]\n"
    "        hard: 2\n"
    "    exemptions:\n"
    "      providers: [Lead, Ops]\n"
    "      require_expiry: false\n"
)

_CLEAN_DB_BYTES = None
_SEED_CACHE = {}


def _clean_db_bytes():
    global _CLEAN_DB_BYTES
    if _CLEAN_DB_BYTES is not None:
        return _CLEAN_DB_BYTES
    root = pathlib.Path(__file__).resolve().parents[2]
    db_json = root / "legacy" / "databases" / "databases.json"
    if db_json.exists():
        raw = json.loads(db_json.read_text())
        data = raw.get("clean", {}).get("beads.db", "")
        if data:
            _CLEAN_DB_BYTES = gzip.decompress(base64.b64decode(data.removeprefix("gz:")))
            return _CLEAN_DB_BYTES
    _CLEAN_DB_BYTES = b""
    return _CLEAN_DB_BYTES


def _make_cap_bundle(with_policy=True, upper_policy=False):
    pol = CAP_POLICY_UPPER if upper_policy else CAP_POLICY_STD
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE.decode()}
    if with_policy:
        files[".beads/policy.yaml"] = pol
    return json.dumps(files).encode()


def _seeded_db_bundle(sql_orders, policy_text=CAP_POLICY_STD):
    db_bytes = _clean_db_bytes()
    if not db_bytes:
        return None
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "beads.db"
        p.write_bytes(db_bytes)
        con = sqlite3.connect(str(p))
        for sql in sql_orders:
            con.execute(sql)
        con.commit()
        con.execute("pragma wal_checkpoint(truncate)")
        con.close()
        out_bytes = p.read_bytes()
    files = {
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/issues.jsonl": ONE.decode(),
        ".beads/beads.db": "hex:" + out_bytes.hex(),
    }
    if policy_text is not None:
        files[".beads/policy.yaml"] = policy_text
    return json.dumps(files).encode()


def _get_seed(key, sql_orders, policy_text=CAP_POLICY_STD):
    if key not in _SEED_CACHE:
        _SEED_CACHE[key] = _seeded_db_bundle(sql_orders, policy_text)
    return _SEED_CACHE[key]


def _rand_opt(rng, flag, val):
    if val.startswith("-") or rng.random() < 0.35:
        return [f"{flag}={val}"]
    return [flag, val]


def _audit_record_case(rng):
    flags = ["--issue-id", "--model", "--prompt", "--response", "--tool-name", "--error"]
    kind = rng.random()
    if kind < 0.14:
        f1 = rng.choice(flags)
        f2 = rng.choice(flags)
        err = rng.choice([
            [f1],
            [f1, "-x"],
            [f1, "a", f1, "b"],
            [f1, "a", "extra"],
            ["--stdin", f1, "a", "--exit-code", "bad"],
            [f1, "a", f1, "b", f2, "-x"],
            [f1, "a", "--bogus", "--exit-code", "nope"],
        ])
        tail = ["--json"] if rng.random() < 0.5 else []
        return ["audit", "record", *err, *tail], ONE
    if kind < 0.32:
        chosen = rng.sample(flags, rng.randint(1, len(flags)))
        if rng.random() < 0.7:
            args = ["audit", "record"]
            if rng.random() < 0.35:
                args += ["--kind", rng.choice(["", "   ", "\t"])]
            for f in chosen:
                args += _rand_opt(rng, f, rng.choice(["a-1", "gpt-4", "", "ok"]))
            if rng.random() < 0.5:
                args.append("--json")
            return args, ONE
        bad_stdin = rng.choice(["", "{bad", '{"id":"int-1","kind":"   "}'])
        args = [f"@stdin={bad_stdin}", "audit", "record", "--stdin"]
        for f in chosen:
            args += _rand_opt(rng, f, "val")
        args.append("--json")
        return args, ONE
    chosen = rng.sample(flags, rng.randint(1, len(flags)))
    pre = []
    if rng.random() < 0.25:
        pre.append(rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=toon", "@TOON_DEFAULT_FORMAT=toon"]))
    entry = {"id": f"int-r{rng.randint(1, 999)}", "kind": rng.choice(["llm_call", "tool_call", "  step  "])}
    if rng.random() < 0.4:
        entry["model"] = rng.choice(["m1", "gpt-4"])
    pre.append(f"@stdin={json.dumps(entry, separators=(',', ':'))}")
    args = [*pre, "audit", "record", "--stdin"]
    for f in chosen:
        val = rng.choice(["-x", "", "a-1", "gpt-4", "hi\t\u00e9", "err"])
        args += _rand_opt(rng, f, val)
    fmt_r = rng.random()
    if fmt_r < 0.45:
        args.append("--json")
    elif fmt_r < 0.65:
        args.append("-q")
        if rng.random() < 0.4:
            args.append("--json")
    if rng.random() < 0.25:
        args.append("--no-db")
    return args, ONE


def _audit_coord_case(rng):
    kind = rng.random()
    if kind < 0.14:
        err = rng.choice([
            ["--command"],
            ["--command", "-x"],
            ["--command", "a", "--command", "b"],
            ["--stdin", "--command", "x", "extra"],
            ["--command", "a", "--command", "b", "--bogus"],
        ])
        tail = ["--json"] if rng.random() < 0.5 else []
        return ["audit", "coordination", *err, *tail], ONE
    if kind < 0.30:
        val = rng.choice(["br coord status", "", "-x", "custom"])
        if rng.random() < 0.45:
            return ["audit", "coordination", *_rand_opt(rng, "--command", val), *(["--json"] if rng.random() < 0.5 else [])], ONE
        bad = rng.choice(["", "{bad", '{"other":1}', '{"claims":[{"issue":{"id":"a-1"}}]}'])
        return [f"@stdin={bad}", "audit", "coordination", "--stdin", *_rand_opt(rng, "--command", val), "--json"], ONE
    pre = []
    if rng.random() < 0.28:
        pre.append(rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=toon", "@TOON_DEFAULT_FORMAT=toon"]))
    payload = rng.choice([
        '{"claims":[]}',
        "[]",
        '{"claims":[]}\n\n{"claims":[]}\n',
        '{"z":1,"claims":[],"a":2}',
    ])
    pre.append(f"@stdin={payload}")
    cmd_val = rng.choice(["br coord status", "", "   ", "-x", "a\x1b[31m\t\u00e9" + "x" * 280, "custom cmd"])
    args = [*pre, "audit", "coordination", "--stdin", *_rand_opt(rng, "--command", cmd_val)]
    fmt_r = rng.random()
    if fmt_r < 0.45:
        args.append("--json")
    elif fmt_r < 0.65:
        args.append("-q")
        if rng.random() < 0.4:
            args.append("--json")
    if rng.random() < 0.25:
        args.append("--no-db")
    return args, ONE


def _audit_label_case(rng):
    kind = rng.random()
    if kind < 0.28:
        err = rng.choice([
            ["int-1", "--reason"],
            ["int-1", "--reason", "-x"],
            ["int-1", "--reason", "a", "--reason", "b"],
            ["--label", "good", "--reason", "r"],
            ["int-1", "extra", "--reason", "r"],
            ["--reason", "a", "--reason", "b", "--bogus"],
        ])
        tail = ["--json"] if rng.random() < 0.5 else []
        return ["audit", "label", *err, *tail], ONE
    val = rng.choice(["clear", "", "   ", "-x", "caf\u00e9\t\x1b[31m"])
    pre = ["@bundle"]
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE.decode()}
    if rng.random() < 0.6:
        files[".beads/interactions.jsonl"] = '{"id":"int-1","kind":"llm_call"}\n'
    data = json.dumps(files).encode()
    if rng.random() < 0.2:
        pre.append(rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=toon"]))
    sub_kind = rng.random()
    if sub_kind < 0.30:
        args = [*pre, "audit", "label", "int-1", *_rand_opt(rng, "--reason", val)]
    elif sub_kind < 0.55:
        if rng.random() < 0.5:
            args = [*pre, "audit", "label", "int-1", "--label", "   ", *_rand_opt(rng, "--reason", val)]
        else:
            args = [*pre, "audit", "label", "   ", "--label", "good", *_rand_opt(rng, "--reason", val)]
    else:
        args = [*pre, "audit", "label", "int-999", "--label", "good", *_rand_opt(rng, "--reason", val)]
    if rng.random() < 0.5:
        args.append("--json")
    elif rng.random() < 0.3:
        args.append("-q")
    if rng.random() < 0.2:
        args.append("--no-db")
    return args, data


def _cap_format_prefix_and_tail(rng):
    pre = []
    tail = []
    mode = rng.random()
    if mode < 0.45:
        tail.append("--robot")
        if rng.random() < 0.2:
            tail.append("--json")
        if rng.random() < 0.25:
            tail.append("-q")
        if rng.random() < 0.25:
            pre.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@TOON_DEFAULT_FORMAT=toon"]))
        if rng.random() < 0.15:
            pre.append("@tty")
    elif mode < 0.65:
        pre.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@TOON_DEFAULT_FORMAT=toon"]))
        if rng.random() < 0.2:
            pre.append("@tty")
    elif mode < 0.80:
        tail.append("--json")
    elif mode < 0.88:
        tail.append("-q")
    else:
        if rng.random() < 0.5:
            pre.append("@tty")
            how = rng.choice(["flag", "env", "dumb"])
            if how == "flag":
                tail.append("--no-color")
            elif how == "env":
                pre.append("@NO_COLOR=1")
            else:
                pre.append("@TERM=dumb")
    return pre, tail


def _capacity_exempt_case(rng):
    kind = rng.random()
    if kind < 0.14:
        err = rng.choice([
            ["a-1", "--status", "s", "--provider", "p", "--reason", "r", "--robot", "--robot"],
            ["a-1", "--status", "s", "--group", "g", "--provider", "p", "--reason", "r", "--robot"],
            ["a-1", "--status", "s", "--reason", "r", "--robot"],
            ["a-1", "--status", "s", "--provider", "p", "--robot"],
            ["--status", "s", "--provider", "p", "--reason", "r", "--robot"],
            ["a-1", "extra", "--status", "s", "--provider", "p", "--reason", "r", "--robot"],
            ["--status", "s", "--group", "g", "--robot", "--robot", "--bogus"],
        ])
        return ["capacity", "exempt", *err], ONE
    if kind < 0.30:
        # Single-fault deterministic exit 7
        fault = rng.choice(["nopol", "nocap", "badprov", "badcap", "blankrsn", "badexp", "pastexp", "missid"])
        data = _make_cap_bundle(with_policy=(fault != "nopol"), upper_policy=False)
        issue_id = "a-9" if fault == "missid" else "a-1"
        cap_flag = [] if fault == "nocap" else (["--status", "closed"] if fault == "badcap" else ["--status", "in_progress"])
        prov = "intruder" if fault == "badprov" else "lead"
        rsn = "   " if fault == "blankrsn" else "urgent"
        args = ["@bundle", "capacity", "exempt", issue_id, *cap_flag, "--provider", prov, "--reason", rsn]
        if fault == "badexp":
            args += ["--expires", rng.choice(["+60s", "bogus"])]
        elif fault == "pastexp":
            args += ["--expires", rng.choice(["2026-09-20T00:00:00Z", "2026-09-25T00:00:00Z"])]
        args.append("--robot")
        return args, data
    # Valid grant or re-grant (exit 0)
    upper_pol = rng.random() < 0.4
    data = None
    if not upper_pol and rng.random() < 0.35:
        seed_kind = rng.choice(["active_grp", "expired_grp", "ended_grp"])
        if seed_kind == "active_grp":
            data = _get_seed("active_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
            ])
        elif seed_kind == "expired_grp":
            data = _get_seed("expired_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
            ])
        else:
            data = _get_seed("ended_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
            ])
    if data is None:
        data = _make_cap_bundle(with_policy=True, upper_policy=upper_pol)
    pre, tail = _cap_format_prefix_and_tail(rng)
    issue_id = rng.choice(["a-1", "a-1", "A-1"])
    if rng.random() < 0.5:
        cap_flag = ["--status", rng.choice(["in_progress", "IN_PROGRESS", "  In_Progress  "])]
    else:
        cap_flag = ["--group", rng.choice(["wip", "WIP", "  WIP  "])]
    prov = rng.choice(["lead", "Lead", "  ops  ", "Ops"])
    rsn = rng.choice(["urgent", "  ok  ", "caf\u00e9", "-dash"])
    if upper_pol:
        exp = rng.choice([None, "+1h", "+2h", "2026-09-21T18:00:00Z", "today", "tomorrow", "next-week", "2026-09-22"])
    else:
        exp = rng.choice([None, "+1h", "+2h", "2026-09-21T18:00:00Z", "today", "tomorrow", "2026-09-22"])
    args = ["@bundle", *pre, "capacity", "exempt", issue_id, *cap_flag, *_rand_opt(rng, "--provider", prov), *_rand_opt(rng, "--reason", rsn)]
    if exp is not None:
        args += _rand_opt(rng, "--expires", exp)
    if rng.random() < 0.2:
        args += ["--actor", rng.choice(["carol", "bob"])]
    if rng.random() < 0.15:
        args.append("--no-db")
    args += tail
    return args, data


def _capacity_renew_case(rng):
    kind = rng.random()
    if kind < 0.14:
        err = rng.choice([
            ["a-1", "--status", "s", "--provider", "p", "--reason", "a", "--reason", "b"],
            ["a-1", "--status", "s", "--provider", "p", "--robot", "--robot"],
            ["a-1", "--status", "s", "--provider", "p", "--reason"],
            ["a-1", "--status", "s", "--provider", "p", "--reason", "-x", "--robot"],
            ["a-1", "--status", "s", "--group", "g", "--provider", "p", "--reason", "r", "--robot"],
            ["--status", "s", "--group", "g", "--reason", "-x", "--robot", "--robot"],
        ])
        return ["capacity", "renew", *err], ONE
    if kind < 0.30:
        fault = rng.choice(["expired", "ended", "missing", "nodb", "nocap", "badexp", "overttl", "badprov"])
        if fault == "expired":
            data = _get_seed("expired_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
            ])
            return ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot"], data
        if fault == "ended":
            data = _get_seed("ended_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
            ])
            return ["@bundle", "capacity", "renew", "a-1", "--group", "wip", "--provider", "ops", "--expires", "+1h", "--reason", "r", "--robot"], data
        if fault == "missing":
            return ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "--robot"], _make_cap_bundle()
        data = _get_seed("active_st", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        if fault == "nodb":
            return ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--reason", "r", "--no-db", "--robot"], data
        if fault == "nocap":
            return ["@bundle", "capacity", "renew", "a-1", "--provider", "lead", "--reason", "r", "--robot"], data
        if fault == "badexp":
            return ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "bogus", "--reason", "r", "--robot"], data
        if fault == "overttl":
            return ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T14:13:21Z", "--reason", "r", "--robot"], data
        return ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "intruder", "--expires", "+1h", "--reason", "r", "--robot"], data
    # Valid renewal (exit 0)
    use_group = rng.random() < 0.45
    if use_group:
        data = _get_seed("active_grp", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        cap_flag = ["--group", rng.choice(["wip", "WIP", "  WIP  "])]
    else:
        data = _get_seed("active_st", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        cap_flag = ["--status", rng.choice(["in_progress", "  IN_PROGRESS  "])]
    pre, tail = _cap_format_prefix_and_tail(rng)
    issue_id = rng.choice(["a-1", "a-1", "A-1"])
    prov = rng.choice(["lead", "  LEAD  ", "ops", "OPS"])
    exp = rng.choice([None, "+1h", "+2h", "2026-09-22T14:13:20Z", "today", "tomorrow", "2026-09-22"])
    args = ["@bundle", *pre, "capacity", "renew", issue_id, *cap_flag, *_rand_opt(rng, "--provider", prov)]
    if exp is not None:
        args += _rand_opt(rng, "--expires", exp)
    if rng.random() < 0.8:
        rsn = rng.choice(["still blocked", "", "   ", "-dash", "caf\u00e9 \u2713"])
        args += _rand_opt(rng, "--reason", rsn)
    if rng.random() < 0.25:
        args += ["--actor", rng.choice(["carol", "bob"])]
    args += tail
    return args, data


def _capacity_revoke_case(rng):
    kind = rng.random()
    if kind < 0.14:
        err = rng.choice([
            ["a-1", "--status", "s", "--group", "g", "--provider", "p", "--reason", "r", "--robot"],
            ["a-1", "--group", "a", "--group", "b", "--provider", "p"],
            ["a-1", "--group", "g", "--provider", "p", "--reason", "a", "--reason", "b"],
            ["a-1", "--group", "g", "--provider", "p", "--robot", "--robot"],
            ["a-1", "--group"],
            ["a-1", "--group", "-x", "--provider", "p", "--robot"],
            ["a-1", "--group", "g", "--provider", "p", "--reason", "-x", "--robot"],
            ["--status", "s", "--group", "g", "--reason", "-x", "--robot", "--robot"],
        ])
        return ["capacity", "revoke", *err], ONE
    if kind < 0.30:
        fault = rng.choice(["expired", "ended", "missing", "wrong_kind", "nodb", "nocap", "missid"])
        if fault == "expired":
            data = _get_seed("expired_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
            ])
            return ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"], data
        if fault == "ended":
            data = _get_seed("ended_grp", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
                "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
            ])
            return ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"], data
        if fault == "wrong_kind":
            data = _get_seed("wrong_kind", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at) "
                "values ('a-1', 'status', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00')",
            ])
            return ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"], data
        if fault == "missing":
            return ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"], _make_cap_bundle()
        data = _get_seed("active_grp", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        if fault == "nodb":
            return ["@bundle", "capacity", "revoke", "a-1", "--group", "wip", "--provider", "ops", "--no-db", "--robot"], data
        if fault == "nocap":
            return ["@bundle", "capacity", "revoke", "a-1", "--provider", "ops", "--reason", "r", "--robot"], data
        return ["@bundle", "capacity", "revoke", "a-9", "--group", "wip", "--provider", "ops", "--reason", "r", "--robot"], data
    # Valid revocation (exit 0)
    seed_choice = rng.choice(["active_grp", "active_grp_nopol", "ctrl_prov", "active_st"])
    if seed_choice == "active_grp":
        data = _get_seed("active_grp", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        cap_flag = ["--group", rng.choice(["wip", "WIP", "  WIP  "])]
    elif seed_choice == "active_grp_nopol":
        data = _get_seed("active_grp_nopol", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'group', 'wip', 'ops', 'batch', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ], policy_text=None)
        cap_flag = ["--group", rng.choice(["wip", "WIP", "  WIP  "])]
    elif seed_choice == "ctrl_prov":
        data = _get_seed("ctrl_prov", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at) "
            "values ('a-1', 'group', 'wip', 'ops\x1b[31m', 'batch', 'alice', '2026-09-21 10:00:00')",
        ], policy_text=None)
        cap_flag = ["--group", "wip"]
    else:
        data = _get_seed("active_st", [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
            "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
        ])
        cap_flag = ["--status", rng.choice(["in_progress", "  IN_PROGRESS  "])]
    pre, tail = _cap_format_prefix_and_tail(rng)
    issue_id = rng.choice(["a-1", "a-1", "A-1"])
    prov = rng.choice(["ops", "  OPS  ", "intruder", "", "   "])
    args = ["@bundle", *pre, "capacity", "revoke", issue_id, *cap_flag, *_rand_opt(rng, "--provider", prov)]
    if rng.random() < 0.8:
        rsn = rng.choice(["done", "", "   ", "-dash", "caf\u00e9 \u2713"])
        args += _rand_opt(rng, "--reason", rsn)
    if rng.random() < 0.25:
        args += ["--actor", rng.choice(["carol", "bob"])]
    args += tail
    return args, data


def case(rng, folder):
    r = rng.random()
    if r < 0.18:
        return _audit_record_case(rng)
    if r < 0.34:
        return _audit_coord_case(rng)
    if r < 0.44:
        return _audit_label_case(rng)
    if r < 0.63:
        return _capacity_exempt_case(rng)
    if r < 0.82:
        return _capacity_renew_case(rng)
    return _capacity_revoke_case(rng)
