"""Random trackers and questions for slice 42 (`42-env-keys`, S62): all 15 oracle-testable env vars and config keys."""
import base64
import gzip
import hashlib
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("random_cases", ROOT / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

_DBS = json.loads((ROOT / "legacy" / "databases" / "databases.json").read_text())
_CLEAN_DB_BYTES = gzip.decompress(base64.b64decode(_DBS["clean"]["beads.db"].removeprefix("gz:")))
_CLEAN_DB = f"stored:clean/beads.db@{hashlib.sha256(_CLEAN_DB_BYTES).hexdigest()[:8]}"

T = "2026-01-01T00:00:00Z"

THRESHOLDS = [
    None, "0", "10", "300", "811692799", "811692800", "811692801", "900000000",
    "+900000000", " 900000000 ", "\t900000000", "abc", "", "+", "-1",
    "18446744073709551615", "18446744073709551616",
]

FASTOPEN_VALS = [
    None, "1", "true", "TRUE", "True", "yes", "YES", "on", "ON", " 1 ", " true ",
    "0", "false", "FALSE", "no", "off", "", "   ", "y", "bogus",
]

FASTOPEN_CMDS = [
    ["list", "--json"],
    ["show", "a-1", "--json"],
    ["search", "A", "--json"],
    ["count", "--json"],
    ["stale", "--json"],
    ["sync", "--status", "--json"],
    ["dep", "list", "a-1", "--json"],
    ["dep", "tree", "a-1", "--json"],
    ["dep", "cycles", "--json"],
    ["comments", "a-1", "--json"],
    ["label", "list-all", "--json"],
    ["query", "list", "--json"],
    ["lint", "--json"],
    ["changelog", "--json"],
    ["graph", "--all", "--json"],
    ["epic", "status", "--json"],
    ["coordination", "status", "--json"],
    ["scheduler", "--json"],
    ["stats", "--no-activity", "--json"],
]

SCACHE_OFF_VALS = [None, "0", "false", "FALSE", "no", "off", "", "   ", "bogus"]

INH_CFGS = [
    None,
    "issue_prefix: zz\ninherited_context:\n  enabled: true\n",
    "issue_prefix: zz\ninherited_context:\n  enabled: True\n",
    "issue_prefix: zz\ninherited_context:\n  enabled: TRUE\n",
    "issue_prefix: zz\ninherited_context:\n  enabled: false\n",
    'issue_prefix: zz\ninherited_context:\n  enabled: "true"\n',
    "issue_prefix: zz\ninherited_context.enabled: true\n",
    "issue_prefix: zz\ninherited_context:\n  enabled: true # comment\n",
    "issue_prefix: zz\r\ninherited_context:\r\n  enabled: true\r\n",
    "issue_prefix: zz\ninherited_context:\n  - x\n",
]

INH_ENVS = [None, "0", "false", "FALSE", "no", "NO", "", "   ", "1", "true", "yes", "anything"]

INH_TITLES = [
    "Plain Title",
    'With "Quotes" and \\ slash',
    "With\ttab and \u00e9",
    "Caf\u00e9 \u00e9",
    "Line 1",
]

INH_CONTEXTS = [
    None,
    "",
    "   \t\n  ",
    '{"rule":"top"}',
    '{"z":1,"a":2,"empty":{},"arr":[]}',
    '{"nested":{"k":[1,true,false,null,"hi"]},"dup":1,"dup":2}',
    '{"num":1.5,"neg":-0.0}',
    "raw non-json text",
    "line1\nline2",
    "line1\nline2\n",
]

COMPAT_KEYS = [
    ("json", "true"),
    ("no-git-ops", "true"),
    ("no-push", "true"),
    ("hierarchy.max-depth", "3"),
    ("git.author", "bot"),
    ("routing.mode", "auto"),
    ("validation.strict", "true"),
    ("directory.root", "work"),
]

POL_SESS = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    scopes:\n"
    "      session:\n"
    "        statuses:\n"
    "          in_progress:\n"
    "            hard: 1\n"
)


def _issue_obj(iid, title="A", status="open", kind="task", parent=None, ctx=None):
    obj = {
        "id": iid,
        "title": title,
        "status": status,
        "priority": 2,
        "issue_type": kind,
        "created_at": T,
        "updated_at": T,
    }
    if status == "closed":
        obj["closed_at"] = T
    if status == "tombstone":
        obj["deleted_at"] = T
    if ctx is not None:
        obj["agent_context"] = ctx
    if parent is not None:
        obj["dependencies"] = [
            {
                "issue_id": iid,
                "depends_on_id": parent,
                "type": "parent-child",
                "created_at": T,
                "created_by": "tester",
            }
        ]
    return obj


def _to_jsonl(rows):
    return "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows)


def _one_jsonl():
    return _to_jsonl([_issue_obj("a-1", title="A")])


def _bundle(files):
    return json.dumps(files, ensure_ascii=False).encode("utf-8")


def _case_s62_1(rng):
    nodb = rng.random() < 0.40
    lock_spec = "mode:000:old:" if nodb else "old:"
    data = _bundle({".beads/issues.jsonl": _one_jsonl(), ".beads/.write.lock": lock_spec})
    args = ["@bundle"]
    val = rng.choice(THRESHOLDS)
    if val is not None:
        args.append(f"@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS={val}")
    args.append("doctor")
    if nodb:
        args.append("--no-db")
    if rng.random() < 0.45:
        args.append("--json")
    return args, data


def _case_s62_2(rng):
    if rng.random() < 0.60:
        kind = rng.choice(["missing", "empty", "file", "dir000"])
        files = {".beads/issues.jsonl": _one_jsonl(), ".beads/.write.lock": "old:"}
        if kind == "empty":
            files["scache/.keep"] = ""
        elif kind == "file":
            files["scache"] = "not-a-dir"
        elif kind == "dir000":
            files["scache/"] = "mode:000:"
        args = ["@bundle"]
        if rng.random() < 0.85:
            args.append("@BR_STARTUP_CACHE_DIR=scache")
        args.append("doctor")
        # For missing/empty, JSON is deterministic (no temp-path hash in poisoned path).
        if kind in ("missing", "empty") and rng.random() < 0.50:
            args.append("--json")
        return args, _bundle(files)
    val = rng.choice(SCACHE_OFF_VALS)
    args = ["@bundle", "@BR_STARTUP_CACHE_DIR=scache"]
    if val is not None:
        args.append(f"@BR_STARTUP_CACHE={val}")
    if rng.random() < 0.65:
        args += ["list", "--json"]
    else:
        args += ["create", "hi", "--json"]
    return args, _bundle({".beads/issues.jsonl": _one_jsonl()})


def _case_s62_3(rng):
    files = {".beads/issues.jsonl": _one_jsonl(), ".beads/beads.db": _CLEAN_DB, ".beads/.write.lock": "mode:000:"}
    args = ["@bundle"]
    val = rng.choice(FASTOPEN_VALS)
    if val is not None:
        args.append(f"@BR_DISABLE_READ_ONLY_FAST_OPEN={val}")
    cmd = list(rng.choice(FASTOPEN_CMDS))
    if cmd[0] == "list" and rng.random() < 0.15:
        cmd.insert(1, "--no-db")
    args += cmd
    return args, _bundle(files)


def _case_s62_4_5(rng):
    if rng.random() < 0.65:
        n = rng.choice([1, 3, 15])
        rows = [_issue_obj(f"a-{i}", title=f"Item {i}") for i in range(1, n + 1)]
        args = []
        val = rng.choice([None, "1", "0", "false", "true"])
        if val is not None:
            args.append(f"@BR_DISABLE_PARALLEL_JSONL_EXPORT={val}")
        if rng.random() < 0.60:
            args += ["create", "new item", "--json"]
        else:
            args += ["update", "a-1", "--title", "Updated", "--json"]
        return args, _to_jsonl(rows).encode("utf-8")
    args = []
    if rng.random() < 0.70:
        args.append("@BR_MCP_READ_SNAPSHOT=1")
    args += rng.choice([["list", "--json"], ["capabilities", "--json"]])
    return args, _one_jsonl().encode("utf-8")


def _case_s62_6(rng):
    if rng.random() < 0.15:
        # Exceeding hard cap under policy.yaml exits 7 on both br and port.
        rows = [_issue_obj("a-1"), _issue_obj("a-2")]
        data = _bundle({".beads/issues.jsonl": _to_jsonl(rows), ".beads/policy.yaml": POL_SESS})
        return ["@bundle", "@BR_SESSION=s1", "update", "a-1", "a-2", "--status", "in_progress", "--json"], data
    sess = rng.choice([None, "s1", "sess-2", "   ", ""])
    args = []
    if sess is not None:
        args.append(f"@BR_SESSION={sess}")
    op = rng.choice(["update", "create", "close", "reopen", "defer", "undefer"])
    if op == "reopen":
        rows = [_issue_obj("a-1", status="closed")]
        args += ["reopen", "a-1", "--json"]
    elif op == "undefer":
        rows = [_issue_obj("a-1", status="deferred")]
        args += ["undefer", "a-1", "--json"]
    elif op == "update":
        rows = [_issue_obj("a-1"), _issue_obj("a-2")]
        args += ["update", "a-1", "--status", "in_progress", "--json"]
    elif op == "create":
        rows = [_issue_obj("a-1")]
        args += ["create", "hello", "--json"]
    elif op == "close":
        rows = [_issue_obj("a-1")]
        args += ["close", "a-1", "--json"]
    else:
        rows = [_issue_obj("a-1")]
        args += ["defer", "a-1", "--json"]
    return args, _to_jsonl(rows).encode("utf-8")


def _random_chain_tracker(rng):
    n = rng.randint(3, 8)
    ids = [f"a-{i}" for i in range(1, n + 1)]
    rows = []
    cycle = rng.random() < 0.15
    for idx, iid in enumerate(ids):
        if idx == 0:
            parent = ids[1] if cycle else None
        elif idx == 1 and cycle:
            parent = ids[0]
        else:
            parent = rng.choice([None] + ids[:idx]) if rng.random() < 0.85 else None
        kind = rng.choice(["epic", "task", "bug"]) if idx < 2 else rng.choice(["task", "bug", "epic"])
        if idx == 0 and rng.random() < 0.12:
            status = "tombstone"
        else:
            status = rng.choice(["open", "open", "in_progress"])
        title = rng.choice(INH_TITLES)
        ctx = rng.choice(INH_CONTEXTS)
        rows.append(_issue_obj(iid, title=title, status=status, kind=kind, parent=parent, ctx=ctx))
    return ids, rows, _to_jsonl(rows)


def _case_s62_7(rng):
    ids, rows, text = _random_chain_tracker(rng)
    files = {".beads/issues.jsonl": text}
    cfg = rng.choice(INH_CFGS)
    if cfg is not None:
        files[".beads/config.yaml"] = cfg
    args = ["@bundle"]
    env_v = rng.choice(INH_ENVS)
    if env_v is not None:
        args.append(f"@BR_INHERITED_CONTEXT={env_v}")
    active_ids = [r["id"] for r in rows if r["status"] != "tombstone"]
    if not active_ids:
        active_ids = [ids[-1]]
    kind = rng.random()
    if kind < 0.55:
        k = rng.choices([1, 2, 3], weights=[5, 4, 2])[0]
        chosen = [rng.choice(active_ids) for _ in range(min(k, len(active_ids)))]
        # Deduplicate while preserving order for clean multi-id show
        seen = set()
        uniq = []
        for c in chosen:
            if c not in seen:
                seen.add(c)
                uniq.append(c)
        fmt = rng.choice(["json", "text", "toon", "quiet"])
        args += ["show", *uniq]
        if fmt == "json":
            args.append("--json")
        elif fmt == "toon":
            args += ["--format", "toon"]
        elif fmt == "quiet":
            args.append("-q")
    elif kind < 0.85:
        target = rng.choice(active_ids)
        targets = [target]
        if len(active_ids) >= 2 and rng.random() < 0.35:
            other = rng.choice([x for x in active_ids if x != target])
            targets.append(other)
        args += ["update", *targets]
        action = rng.choice(["in_progress", "claim", "title"])
        if action == "in_progress":
            args += ["--status", "in_progress"]
        elif action == "claim":
            args.append("--claim")
        else:
            args += ["--title", "Renamed"]
        fmt = rng.choice(["text", "text", "json", "quiet"])
        if fmt == "json":
            args.append("--json")
        elif fmt == "quiet":
            args.append("-q")
    elif kind < 0.92:
        args += rng.choice([["list", "--json"], ["create", "hi", "--json"]])
    elif kind < 0.96:
        args += rng.choice([["config", "list", "--json"], ["config", "get", "inherited_context.enabled", "--json"]])
    else:
        files[".beads/.write.lock"] = "old:"
        args += rng.choice([["doctor"], ["doctor", "--json"]])
    return args, _bundle(files)


def _case_s62_8(rng):
    picked = rng.sample(COMPAT_KEYS, rng.randint(1, len(COMPAT_KEYS)))
    lines = ["issue_prefix: zz"]
    nested = {}
    for k, v in picked:
        if "." in k:
            sec, sub = k.split(".", 1)
            nested.setdefault(sec, []).append((sub, v))
        else:
            lines.append(f"{k}: {v}")
    for sec, subs in nested.items():
        lines.append(f"{sec}:")
        for sub, v in subs:
            lines.append(f"  {sub}: {v}")
    cfg = "\n".join(lines) + "\n"
    files = {".beads/issues.jsonl": _one_jsonl(), ".beads/config.yaml": cfg}
    args = ["@bundle"]
    if rng.random() < 0.25:
        args.append(rng.choice(["@BD_JSON=true", "@BD_NO_GIT_OPS=true", "@BD_NO_PUSH=true"]))
    op = rng.choice(["cfg_list_json", "cfg_list_text", "cfg_get", "cfg_set", "cfg_del", "doc", "list", "create"])
    if op == "cfg_list_json":
        args += ["config", "list", "--json"]
    elif op == "cfg_list_text":
        args += ["config", "list"]
    elif op == "cfg_get":
        k, _ = rng.choice(picked)
        args += ["config", "get", k, "--json"]
    elif op == "cfg_set":
        k, v = rng.choice(COMPAT_KEYS)
        args += ["config", "set", k, v, "--json"]
    elif op == "cfg_del":
        k, _ = rng.choice(picked)
        args += ["config", "delete", k, "--no-db", "--json"]
    elif op == "doc":
        files[".beads/.write.lock"] = "old:"
        args += rng.choice([["doctor"], ["doctor", "--json"]])
    elif op == "list":
        args.append("list")
    else:
        args += ["create", "hi", "--json"]
    return args, _bundle(files)


def case(rng, folder):
    r = rng.random()
    if r < 0.14:
        return _case_s62_1(rng)
    if r < 0.24:
        return _case_s62_2(rng)
    if r < 0.42:
        return _case_s62_3(rng)
    if r < 0.48:
        return _case_s62_4_5(rng)
    if r < 0.56:
        return _case_s62_6(rng)
    if r < 0.84:
        return _case_s62_7(rng)
    return _case_s62_8(rng)
