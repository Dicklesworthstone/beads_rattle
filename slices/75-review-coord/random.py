"""Random workspaces and commands for slice 75-review-coord: agents, capacity, gate, coordination, scheduler, q, query."""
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
T_RECENT = "2026-09-21T13:30:00Z"
T_STALE = "2026-09-21T10:00:00Z"
T_OLD = "2026-09-19T10:00:00Z"

CAP_POL = (
    "workflow:\n"
    "  statuses: [open, rework, in_progress, blocked, closed]\n"
    "  status_groups:\n"
    "    ready: [open, rework]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        soft: 1\n"
    "        hard: 2\n"
    "    groups:\n"
    "      wip:\n"
    "        statuses: [in_progress, blocked]\n"
    "        soft: 2\n"
    "        hard: 3\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)

GATE_POL = (
    "workflow:\n"
    "  strict: true\n"
    "  statuses: [open, in_review, closed]\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
    "        - min_reviewers: 2\n"
    "      require_if:\n"
    "        - label: security\n"
    "          gate: sec_signoff\n"
    "        - priority: [0, 1]\n"
    "          gate: sec_signoff\n"
    "    \"open -> in_review\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)


def _issue(id_, **more):
    row = {"id": id_, "title": f"Issue {id_}", "created_at": T, "updated_at": T, **more}
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _jsonl(*rows):
    return "".join(r + "\n" for r in rows)


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith(".") else f".beads/{k}"] = v
    return json.dumps(base).encode()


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


def _agents_case(rng):
    files = {".beads/issues.jsonl": _jsonl(_issue("a-1"))}
    existing = rng.choice(["none", "plain", "v1", "v2"])
    fname = rng.choice(["AGENTS.md", "CLAUDE.md"])
    if existing == "plain":
        files[fname] = "# Notes\nProject guidelines.\n"
    elif existing == "v1":
        files[fname] = (
            "# Notes\n"
            "<!-- br-agent-instructions-v1 -->\nold blurb\n<!-- end-br-agent-instructions -->\n"
        )
    elif existing == "v2":
        files[fname] = (
            "# Notes\n"
            "<!-- br-agent-instructions-v2 -->\ncurrent blurb\n<!-- end-br-agent-instructions -->\n"
        )
    if existing != "none" and rng.random() < 0.2:
        files[fname + ".bak/keep"] = "dir"
    action = rng.choice(["--check", "--add", "--update", "--remove", "--dry-run"])
    args = ["@bundle", "agents"]
    if action != "--dry-run":
        args.append(action)
    if action == "--dry-run" or rng.random() < 0.35:
        args.append("--dry-run")
    if action in ("--add", "--update", "--remove") and "--dry-run" not in args:
        args.append("--force")
    if rng.random() < 0.5:
        args.append("--json")
    return args, json.dumps(files).encode()


def _capacity_case(rng):
    sub = rng.choice(["exempt", "renew", "revoke", "exemptions"])
    target_id = rng.choice(["a-1", "1", "a-2"])
    use_group = rng.random() < 0.4
    cap_flag = ["--group", "wip"] if use_group else ["--status", "in_progress"]
    prov = rng.choice(["lead", "ops", "stranger"])
    fmt = rng.choice([[], ["--json"], ["-q"]])
    env = ["@BR_OUTPUT_FORMAT=toon"] if (not fmt and rng.random() < 0.25) else []
    text = _jsonl(_issue("a-1", status="in_progress", updated_at=T_RECENT), _issue("a-2", status="open"))
    if sub == "exemptions":
        orders = [
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
            "('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
            "insert into capacity_exemption_history (id, issue_id, capacity_kind, capacity_name, action, provider, reason, actor, expires_at, recorded_at) values "
            "(1, 'a-1', 'status', 'in_progress', 'grant', 'lead', 'hotfix', 'alice', '2026-09-21T20:00:00+00:00', '2026-09-21 10:00:00')",
            "update sqlite_sequence set seq=1 where name='capacity_exemption_history'",
        ]
        data = _with_sql("clean", orders, text=text, **{"policy.yaml": CAP_POL})
        args = ["@bundle", *env, "capacity", "exemptions"]
        if rng.random() < 0.6:
            args.append(rng.choice(["a-1", "1", "a-2"]))
        if rng.random() < 0.5:
            args.append("--history")
        args += fmt
        return args, data
    if sub == "exempt":
        data = _with_sql("clean", [], text=text, **{"policy.yaml": CAP_POL})
        exp = rng.choice([[], ["--expires", "+4h"], ["--expires", "2026-09-21T20:00:00Z"]])
        args = ["@bundle", *env, "capacity", "exempt", target_id, *cap_flag, "--provider", prov, "--reason", "work", *exp, *fmt]
        return args, data
    orders = [
        "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
        "('a-1', 'status', 'in_progress', 'lead', 'init', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00'),"
        "('a-1', 'group', 'wip', 'ops', 'init-g', 'alice', '2026-09-21 10:00:00', '2026-09-21T12:00:00+00:00')",
        "insert into capacity_exemption_history (id, issue_id, capacity_kind, capacity_name, action, provider, reason, actor, expires_at, recorded_at) values "
        "(1, 'a-1', 'status', 'in_progress', 'grant', 'lead', 'init', 'alice', '2026-09-21T20:00:00+00:00', '2026-09-21 10:00:00'),"
        "(2, 'a-1', 'group', 'wip', 'grant', 'ops', 'init-g', 'alice', '2026-09-21T12:00:00+00:00', '2026-09-21 10:00:00')",
        "update sqlite_sequence set seq=2 where name='capacity_exemption_history'",
    ]
    data = _with_sql("clean", orders, text=text, **{"policy.yaml": CAP_POL})
    if sub == "renew":
        exp = rng.choice([[], ["--expires", "+6h"]])
        args = ["@bundle", *env, "capacity", "renew", rng.choice(["a-1", "1"]), *cap_flag, "--provider", prov, *exp, *fmt]
        return args, data
    args = ["@bundle", *env, "capacity", "revoke", rng.choice(["a-1", "1"]), *cap_flag, "--provider", prov, "--reason", "done", *fmt]
    return args, data


def _gate_case(rng):
    sub = rng.choice(["list", "report"])
    text = _jsonl(
        _issue("a-1", priority=2, status="open"),
        _issue("a-2", priority=1, status="open", labels=["security"]),
    )
    orders = []
    if rng.random() < 0.5:
        orders.append(
            "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) values "
            "(3, 'a-1', 'status_changed', 'alice', 'in_review', 'open', NULL, '2026-09-21 10:00:00')"
        )
        orders.append("update sqlite_sequence set seq=3 where name='events'")
        rev = 3
    else:
        rev = 0
    if rng.random() < 0.7:
        orders.append(
            "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) values "
            f"(1, 'a-1', 'open', 'closed', {rev}, 'ci_green', 'ci', 1, 'ok', 'bot', '2026-09-21 12:00:00'),"
            f"(2, 'a-1', 'open', 'closed', {rev}, 'min_reviewers', 'reviewer:alice', 1, NULL, 'alice', '2026-09-21 12:01:00')"
        )
        orders.append("update sqlite_sequence set seq=2 where name='gate_result_history'")
    data = _with_sql("clean", orders, text=text, **{"policy.yaml": GATE_POL})
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    env = ["@BR_OUTPUT_FORMAT=toon"] if (not fmt and rng.random() < 0.25) else []
    target_id = rng.choice(["a-1", "1", "a-2"])
    if sub == "list":
        no_db = ["--no-db"] if rng.random() < 0.25 else []
        return ["@bundle", *env, "gate", "list", target_id, *no_db, *fmt], data
    gate = rng.choice(["ci_green", "min_reviewers", "sec_signoff"])
    prov = rng.choice(["ci", "reviewer:bob", "sec", "ci\x07bot"])
    verdict = rng.choice(["pass", "fail"])
    to_flag = rng.choice([["--to", "closed"], ["--to", "CLOSED"], ["--to", "in_review"], []])
    note_flag = rng.choice([[], ["--note", "checked"], ["--note", "   "]])
    return ["@bundle", *env, "gate", "report", target_id, "--gate", gate, "--provider", prov, "--status", verdict, *to_flag, *note_flag, *fmt], data


def _coordination_case(rng):
    rows = [
        _issue("a-1", status=rng.choice(["open", "in_progress", "rework"]), assignee=rng.choice(["", "alice"]),
               updated_at=rng.choice([T_RECENT, T_STALE, T_OLD])),
        _issue("a-2", status=rng.choice(["open", "in_progress", "rework", "blocked"]), assignee=rng.choice(["", "bob"]),
               updated_at=rng.choice([T_RECENT, T_STALE])),
        _issue("a-3", status=rng.choice(["open", "in_progress", "closed"]),
               **({"closed_at": T_RECENT} if rng.random() < 0.3 else {}), updated_at=T_RECENT),
    ]
    # ensure valid closed_at if status == closed
    fixed = []
    for raw in rows:
        obj = json.loads(raw)
        if obj["status"] == "closed" and "closed_at" not in obj:
            obj["closed_at"] = T_RECENT
        if obj["status"] != "closed" and "closed_at" in obj:
            del obj["closed_at"]
        fixed.append(json.dumps(obj, separators=(",", ":")))
    text = _jsonl(*fixed)
    use_pol = rng.random() < 0.7
    more = {"policy.yaml": CAP_POL} if use_pol else {}
    if use_pol and rng.random() < 0.5:
        a1_obj = json.loads(fixed[0])
        a1_st = a1_obj["status"]
        a1_upd = a1_obj["updated_at"].replace("Z", "+00:00")
        orders = [
            f"update issues set status='{a1_st}', title='Issue a-1', updated_at='{a1_upd}' where id='a-1'",
            "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) values "
            f"('a-1', 'status', 'in_progress', 'lead', 'ex', 'alice', '2026-09-21 10:00:00', '{rng.choice(['2026-09-21T20:00:00+00:00', '2026-09-21T10:00:00+00:00'])}')",
        ]
        data = _with_sql("clean", orders, text=text, **more)
    else:
        data = _bundle({"issues.jsonl": text, **more})
    fmt = rng.choice([[], ["--json"], ["--robot"], ["--format", "toon"], ["-q"]])
    owner = rng.choice([[], ["--owner-kind", "human"], ["--owner-kind", "unknown"]])
    no_db = ["--no-db"] if rng.random() < 0.25 else []
    return ["@bundle", "coordination", "status", *owner, *no_db, *fmt], data


def _scheduler_case(rng):
    rows = [
        _issue("a-1", priority=rng.randint(0, 4), status=rng.choice(["open", "rework"]),
               labels=rng.choice([[], ["backend"], ["ui"]]), updated_at=rng.choice([T_RECENT, T_STALE])),
        _issue("a-2", priority=rng.randint(0, 4), status=rng.choice(["open", "rework", "in_progress"]),
               assignee=rng.choice(["", "fox"]), updated_at=rng.choice([T_RECENT, T_STALE, T_OLD])),
        _issue("a-3", priority=rng.randint(0, 4), status="open", labels=["backend"], updated_at=T_RECENT),
    ]
    more = {"policy.yaml": CAP_POL} if rng.random() < 0.65 else {}
    data = _bundle({"issues.jsonl": _jsonl(*rows), **more})
    fmt = rng.choice([[], ["--json"], ["--robot"], ["--format", "toon"], ["-q"]])
    lim = rng.choice([[], ["--limit", "1"], ["--limit", "2"]])
    stale = rng.choice([[], ["--stale-claim-hours", "1"], ["--stale-claim-hours", "24"]])
    return ["@bundle", "scheduler", *lim, *stale, *fmt], data


def _q_case(rng):
    data = _bundle({"issues.jsonl": _jsonl(_issue("a-1", issue_type="epic"))})
    title = rng.choice(["Quick fix", "Add metrics", "Handle edge"])
    args = ["@bundle", "q", title]
    if rng.random() < 0.5:
        args += ["-t", rng.choice(["bug", "task", "feature"])]
    if rng.random() < 0.5:
        args += ["-p", rng.choice(["0", "1", "P2", "3"])]
    if rng.random() < 0.4:
        args += ["-l", rng.choice(["ops", "ops,sec"])]
    if rng.random() < 0.3:
        args += ["--parent", "a-1"]
    if rng.random() < 0.3:
        args += ["-e", "30"]
    if rng.random() < 0.25:
        args.append("--no-db")
    return args, data


def _query_case(rng):
    saved_val = json.dumps({"name": "open-bugs", "filters": {"status": ["open"], "type": ["bug"]}, "created_at": T})
    orders = [
        f"insert into config (key, value) values ('saved_query:open-bugs', '{saved_val}')",
    ]
    text = _jsonl(
        _issue("a-1", issue_type="bug", status="open", priority=1, labels=["sec"]),
        _issue("a-2", issue_type="task", status="in_progress", priority=2, assignee="alice"),
    )
    data = _with_sql("clean", orders, text=text)
    sub = rng.choice(["save", "list", "run", "delete"])
    fmt = rng.choice([[], ["--json"]])
    if sub == "save":
        qname = rng.choice(["my-q", "open-bugs", "bad:q"])
        extra = rng.choice([["--status", "open"], ["--label", "sec", "--priority-max", "2"], ["--unassigned", "--limit", "5"]])
        return ["@bundle", "query", "save", qname, *extra, *fmt], data
    if sub == "list":
        return ["@bundle", "query", "list", *fmt], data
    if sub == "run":
        qname = rng.choice(["open-bugs", "missing-q"])
        override = rng.choice([[], ["--status", "in_progress"], ["--limit", "1"]])
        return ["@bundle", "query", "run", qname, *override, *fmt], data
    qname = rng.choice(["open-bugs", "nope"])
    return ["@bundle", "query", "delete", qname, *fmt], data


def case(rng, folder):
    pick = rng.choice([
        _agents_case,
        _capacity_case,
        _gate_case,
        _coordination_case,
        _scheduler_case,
        _q_case,
        _query_case,
    ])
    return pick(rng)
