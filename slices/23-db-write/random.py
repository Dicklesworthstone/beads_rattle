"""Random workspaces and commands for slice 23-db-write (round 2)."""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[2]
DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

T = "2026-01-02T03:04:05Z"
ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"


def _issue(id_, **more):
    row = {"id": id_, "title": id_.upper(), "created_at": T, "updated_at": T, **more}
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith(".") else f".beads/{k}"] = v
    return json.dumps(base).encode()


def _stored(kind, text=None, **more):
    files = dict(DATABASES[kind])
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files)


def _with_sql(base_kind, orders, text=None, **more):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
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
    return _bundle(files)


def _noflush_case(rng):
    cmd = rng.choice(["add", "update", "close", "create", "reopen", "label_add", "q", "defer", "delete", "epic_close"])
    use_db = rng.random() < 0.45
    no_db = not use_db and rng.random() < 0.25
    jflag = ["--json"] if rng.random() < 0.7 else ([] if cmd in ("q", "add") else ["--json"])
    extra = ["--no-auto-flush"] + (["--no-db"] if no_db else [])
    if cmd == "add":
        msg = rng.choice(["note", "hello world", 'quoted "x" \u00e9'])
        data = _stored("clean", ONE) if use_db else _bundle({"issues.jsonl": ONE})
        return ["@bundle", "comments", "add", "a-1", msg, *extra, *jflag], data
    if cmd == "update":
        title = rng.choice(["New Title", "Fix #42", 'Title "ok" \u00fc'])
        data = _stored("clean", ONE) if use_db else _bundle({"issues.jsonl": ONE})
        return ["@bundle", "update", "a-1", "--title", title, *extra, "--json"], data
    if cmd == "close":
        data = _stored("clean", ONE) if use_db else _bundle({"issues.jsonl": ONE})
        return ["@bundle", "close", "a-1", *extra, "--json"], data
    if cmd == "create":
        title = rng.choice(["Task one", "Bug fix", "Item \u00e9"])
        data = _stored("clean", ONE) if use_db else _bundle({"issues.jsonl": ONE})
        return ["@bundle", "create", title, *extra, "--json"], data
    if cmd == "reopen":
        txt = _issue("a-1", status="closed", closed_at=T) + "\n"
        return ["@bundle", "reopen", "a-1", *extra, "--json"], _bundle({"issues.jsonl": txt})
    if cmd == "label_add":
        lbl = rng.choice(["alpha", "beta", "p1"])
        return ["@bundle", "label", "add", "a-1", lbl, *extra, "--json"], _bundle({"issues.jsonl": ONE})
    if cmd == "q":
        return ["@bundle", "q", "Quick item", *extra], _bundle({"issues.jsonl": ONE})
    if cmd == "defer":
        return ["@bundle", "defer", "a-1", *extra, "--json"], _bundle({"issues.jsonl": ONE})
    if cmd == "delete":
        return ["@bundle", "delete", "a-1", *extra, "--json"], _bundle({"issues.jsonl": ONE})
    child_status = rng.choice(["closed", "open"])
    dep_row = {"issue_id": "a-2", "depends_on_id": "a-1", "type": "parent-child", "created_at": T}
    child = _issue("a-2", status=child_status, **({"closed_at": T} if child_status == "closed" else {}), dependencies=[dep_row])
    txt = _issue("a-1", issue_type="epic") + "\n" + child + "\n"
    return ["@bundle", "epic", "close-eligible", *extra, "--json"], _bundle({"issues.jsonl": txt})


def _flush_case(rng):
    kind = rng.choice([
        "clean", "dirty", "flush_needed", "tomb", "rich", "version_12", "version_0",
        "bypassed_odd", "missing_file", "alone_missing", "extended_nodb", "indexed_nodb",
    ])
    force = rng.random() < 0.35 and kind in ("clean", "dirty", "flush_needed", "tomb", "rich")
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    pol = rng.choice([[], ["--error-policy", "strict"], ["--error-policy", "best-effort"], ["--error-policy", "bogus"]])
    if kind == "missing_file":
        files = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
        return ["@bundle", "sync", "--flush-only", *fmt, *pol], _bundle(files)
    if kind == "alone_missing":
        return ["@bundle", "sync", "--flush-only", *fmt, *pol], _bundle({})
    if kind == "extended_nodb":
        return ["@bundle", "sync", "--flush-only", "--no-db", *fmt], _stored("extended")
    if kind == "indexed_nodb":
        return ["@bundle", "sync", "--flush-only", "--no-db", *fmt], _stored("indexed")
    extra = {}
    if kind in ("rich", "tomb") and rng.random() < 0.5:
        extra["metadata.json"] = json.dumps({"deletions_retention_days": rng.choice([0, 30, 9999])})
    args = ["@bundle", "sync", "--flush-only"]
    if force:
        args.append("--force")
    args += fmt + pol
    return args, _stored(kind, **extra)


def _status_case(rng):
    fmt = ["--json"] if rng.random() < 0.6 else []
    sub = rng.choice(["mark_space", "bad_json", "dup", "bom", "v12", "v0", "dead_link"])
    if sub == "mark_space":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE + " =======\n")
    if sub == "bad_json":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE + "{\n")
    if sub == "dup":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE + ONE)
    if sub == "bom":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", "\ufeff" + ONE)
    if sub == "v12":
        return ["@bundle", "sync", "--status", *fmt], _stored("version_12")
    if sub == "v0":
        return ["@bundle", "sync", "--status", *fmt], _stored("version_0")
    return ["@bundle", "sync", "--status", *fmt], _bundle({"issues.jsonl": "link:missing"})


def _gate_case(rng):
    ambig = rng.random() < 0.15
    cond = not ambig and rng.random() < 0.35
    if ambig:
        pol = (
            "workflow:\n  strict: true\n  gates:\n"
            "    \"open -> closed\":\n      require_all: [ci_green]\n"
            "    \"open -> in_progress\":\n      require_all: [ci_green]\n"
        )
    elif cond:
        pol = (
            "workflow:\n  strict: true\n  gates:\n"
            "    \"open -> closed\":\n      require_if:\n"
            "        - label: prod\n          priority: [0, 1]\n          gate: ci_green\n"
        )
    else:
        pol = "workflow:\n  strict: true\n  gates:\n    \"open -> closed\":\n      require_all: [ci_green]\n"
    has_lbl = rng.random() < 0.6
    prio = rng.randint(0, 3)
    iid = rng.choice(["a-1", "a-1.1"])
    txt = _issue(iid, priority=prio, **({"labels": ["prod"]} if has_lbl else {})) + "\n"
    ask_id = rng.choice([iid, iid.upper(), "a-9"]) if rng.random() < 0.25 else iid
    gate = rng.choice(["ci_green", "ci_green", "other", "  "])
    prov = rng.choice(["ci", "gh", "  "])
    st = rng.choice(["pass", "fail"])
    args = ["@bundle", "gate", "report", ask_id, "--gate", gate, "--provider", prov, "--status", st]
    if rng.random() < 0.65:
        args += ["--to", rng.choice(["closed", "closed", "in_progress"])]
    if rng.random() < 0.45:
        args += ["--note", rng.choice(["ok", 'run "1" \u00e9', ""])]
    if rng.random() < 0.2:
        args.append("--no-db")
    args += rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    files = {"issues.jsonl": txt}
    if rng.random() < 0.9:
        files["policy.yaml"] = pol
    return args, _bundle(files)


def _query_case(rng):
    is_save = rng.random() < 0.6
    has_existing = rng.random() < 0.5
    data = _with_sql("clean", [
        "insert into config (key, value) values ('saved_query:mine', '{\"name\":\"mine\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{}}')",
    ], text=ONE) if has_existing else _stored("clean", ONE)
    fmt = rng.choice([[], ["--json"], ["-q"]])
    if is_save:
        qname = rng.choice(["q1", "open-bugs", "mine", "bad:q", "bad/q"])
        args = ["@bundle", "query", "save", qname]
        if rng.random() < 0.5:
            args += ["--status", rng.choice(["open", "closed"])]
        if rng.random() < 0.4:
            args += ["--type", rng.choice(["bug", "task"])]
        if rng.random() < 0.3:
            args += ["--priority-min", str(rng.randint(0, 2)), "--priority-max", str(rng.randint(2, 5))]
        if rng.random() < 0.35:
            args += ["--sort", rng.choice(["priority", "created", "updated", "title", "created_at", "updated_at", "bogus"])]
        if rng.random() < 0.25:
            args += ["--description", rng.choice(["saved", 'desc "1" \u00e9'])]
        if rng.random() < 0.2:
            args.append("--reverse")
        if rng.random() < 0.15:
            args += ["--unassigned", "--assignee", "bob"]
        if rng.random() < 0.15:
            args.append("--no-db")
        return args + fmt, data
    qname = rng.choice(["mine", "mine", "missing"])
    args = ["@bundle", "query", "delete", qname]
    if rng.random() < 0.15:
        args.append("--no-db")
    return args + fmt, data


def _cap_case(rng):
    req_exp = rng.random() < 0.25
    pol = (
        "workflow:\n  statuses: [open, in_progress, blocked, closed]\n  capacity:\n"
        "    statuses:\n      in_progress:\n        hard: 1\n"
        "    groups:\n      wip:\n        statuses: [in_progress, blocked]\n        hard: 2\n"
        f"    exemptions:\n      providers: [lead, ops]\n      require_expiry: {'true' if req_exp else 'false'}\n"
        "      max_ttl_seconds: 86400\n"
    )
    action = rng.choice(["exempt", "exempt", "renew", "revoke"])
    prov = rng.choice(["lead", "OPS", "badprov"])
    use_group = action == "exempt" and rng.random() < 0.35
    target = ["--group", rng.choice(["wip", "WIP", "nope"])] if use_group else ["--status", rng.choice(["in_progress", "closed"])]
    fmt = rng.choice([[], ["--json"], ["-q"]])
    args = ["@bundle", "capacity", action, "a-1", *target, "--provider", prov]
    if action == "exempt":
        args += ["--reason", rng.choice(["hotfix", "  ", 'why "1"'])]
    elif action == "revoke" and rng.random() < 0.5:
        args += ["--reason", "done"]
    if action != "revoke" and rng.random() < 0.6:
        args += ["--expires", rng.choice(["2026-09-21T18:00:00Z", "2026-09-20T00:00:00Z", "2026-09-25T00:00:00Z"])]
    if action == "exempt" and rng.random() < 0.2:
        args.append("--no-db")
    if action == "exempt":
        data = _bundle({"issues.jsonl": ONE, "policy.yaml": pol})
    else:
        state = rng.choice(["active", "ended", "none"])
        if state == "active":
            data = _with_sql("clean", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
                "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
            ], text=ONE, **{"policy.yaml": pol})
        elif state == "ended":
            data = _with_sql("clean", [
                "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, ended_at, ended_action, ended_by) "
                "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21 12:00:00', 'revoked', 'alice')",
            ], text=ONE, **{"policy.yaml": pol})
        else:
            data = _bundle({"issues.jsonl": ONE, "policy.yaml": pol})
    return args + fmt, data


def _del_hard_case(rng):
    if rng.random() < 0.55:
        pair = _issue("a-1", dependencies=[{"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": T}]) + "\n" + _issue("a-2") + "\n"
        args = ["@bundle", "delete", "a-1", "a-2", "--hard", "--json"]
        if rng.random() < 0.4:
            args.append("--force")
        return args, _bundle({"issues.jsonl": pair})
    n_ev = rng.randint(1, 3)
    vals = ",".join(f"('a-1', 'commented', 'u{i}', NULL, NULL, 'c{i}', '2026-09-21 14:13:20')" for i in range(n_ev))
    data = _with_sql("clean", [
        f"insert into events (issue_id, event_type, actor, old_value, new_value, comment, created_at) values {vals}",
    ], text=ONE)
    return ["@bundle", "delete", "a-1", "--hard", "--json"], data


def _sync_other_case(rng):
    mode = rng.choice(["imp_alone", "imp_changed", "imp_force", "imp_rebuild", "imp_passing", "imp_unchecked", "imp_v12", "imp_rename", "rec_apply", "merge_settled", "merge_force_db", "merge_force_jsonl", "witness_q", "migrate_q"])
    fmt = rng.choice([[], ["--json"], ["-q"]])
    if mode == "imp_alone":
        return ["@bundle", "sync", "--import-only", *fmt], _bundle({"issues.jsonl": ONE})
    if mode == "imp_changed":
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", ONE + _issue("b-9") + "\n")
    if mode == "imp_force":
        return ["@bundle", "sync", "--import-only", "--force", *fmt], _stored("clean", ONE)
    if mode == "imp_rebuild":
        return ["@bundle", "sync", "--import-only", "--rebuild", *fmt], _stored("clean", ONE)
    if mode == "imp_passing":
        return ["@bundle", "sync", "--import-only", *fmt], _stored("passing")
    if mode == "imp_unchecked":
        return ["@bundle", "sync", "--import-only", *fmt], _stored("unchecked")
    if mode == "imp_v12":
        return ["@bundle", "sync", "--import-only", *fmt], _stored("version_12")
    if mode == "imp_rename":
        return ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix", *fmt], _bundle({"issues.jsonl": ONE})
    if mode == "rec_apply":
        txt = rng.choice([ONE, ONE + _issue("b-9") + "\n", _issue("a-1", title="New", updated_at="2026-02-02T00:00:00Z") + "\n"])
        q = ["-q"] if rng.random() < 0.3 else []
        return ["@bundle", "sync", "--reconcile", *q], _stored("clean", txt)
    if mode == "merge_settled":
        return ["@bundle", "sync", "--merge", *fmt], _stored("settled", **{"beads.base.jsonl": DATABASES["settled"]["issues.jsonl"]})
    if mode == "merge_force_db":
        return ["@bundle", "sync", "--merge", "--force-db", *fmt], _stored("clean", ONE)
    if mode == "merge_force_jsonl":
        return ["@bundle", "sync", "--merge", "--force-jsonl", *fmt], _stored("clean", ONE)
    if mode == "witness_q":
        return ["@bundle", "sync", "--witness", "-q"], _stored("clean", ONE)
    return ["@bundle", "sync", "--migrate-source-repo-path", "-q"], _stored("settled")


def _doctor_case(rng):
    sub = rng.choice(["repair_dry", "repair_live", "undo_dry", "heal_clean", "heal_clean_json", "heal_v12_dry", "heal_v12_live"])
    if sub == "repair_dry":
        return ["@bundle", "doctor", "--repair-indexes", "--dry-run"], _stored("clean", ONE)
    if sub == "repair_live":
        return ["@bundle", "doctor", "--repair-indexes"], _stored("clean", ONE)
    if sub == "undo_dry":
        rid = f"20260921T14132{rng.randint(0, 9)}Z__r1"
        files = {
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/issues.jsonl": ONE,
            ".beads/.gitignore": GOOD_INNER,
            f".doctor/runs/{rid}/actions.jsonl": "",
        }
        return ["@bundle", "doctor", "undo", "latest", "--dry-run"], json.dumps(files).encode()
    if sub == "heal_clean":
        return ["@bundle", "doctor", "migrate-schema", "heal"], _stored("clean", ONE)
    if sub == "heal_clean_json":
        return ["@bundle", "doctor", "migrate-schema", "heal", "--json"], _stored("clean", ONE)
    if sub == "heal_v12_dry":
        return ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"], _stored("version_12")
    return ["@bundle", "doctor", "migrate-schema", "heal"], _stored("version_12")


def case(rng, folder):
    r = rng.random()
    if r < 0.16:
        return _noflush_case(rng)
    if r < 0.34:
        return _flush_case(rng)
    if r < 0.44:
        return _status_case(rng)
    if r < 0.58:
        return _gate_case(rng)
    if r < 0.70:
        return _query_case(rng)
    if r < 0.82:
        return _cap_case(rng)
    if r < 0.88:
        return _del_hard_case(rng)
    if r < 0.95:
        return _sync_other_case(rng)
    return _doctor_case(rng)
