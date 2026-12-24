"""Random cases for slice 52-review-setup: covers every repaired area of slices 22-setup and 35-rare-writes."""
import base64
import gzip
import importlib.util
import json
import pathlib
import sqlite3
import tempfile

_SPEC = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
_SHARED = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_SHARED)

ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
TWO = (
    '{"id":"a-1","title":"A-1","status":"in_progress","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
    '{"id":"a-2","title":"A-2","status":"open","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
)
_CLEAN_DB = None


def _clean_db():
    global _CLEAN_DB
    if _CLEAN_DB is not None:
        return _CLEAN_DB
    p = pathlib.Path(__file__).resolve().parents[2] / "legacy" / "databases" / "databases.json"
    if p.exists():
        raw = json.loads(p.read_text())
        data = raw.get("clean", {}).get("beads.db", "")
        if data:
            _CLEAN_DB = gzip.decompress(base64.b64decode(data.removeprefix("gz:")))
            return _CLEAN_DB
    _CLEAN_DB = b""
    return _CLEAN_DB


def _bundle(beads=None, root=None, home=None, include_beads=True):
    doc = {".beads/config.yaml": "issue_prefix: zz\n"} if include_beads else {}
    for k, v in (beads or {}).items():
        doc[".beads/" + k] = v
    for k, v in (home or {}).items():
        doc["~/" + k] = v
    for k, v in (root or {}).items():
        doc[k] = v
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def _extract_ids(data):
    ids = []
    try:
        for line in data.decode("utf-8").splitlines():
            row = json.loads(line)
            if isinstance(row, dict) and isinstance(row.get("id"), str):
                ids.append(row["id"])
    except Exception:
        pass
    return ids


def case(rng, folder):
    words, data = _SHARED.case(rng, folder)
    r = rng.random()

    # 1. YAML floats, scientific notation, \U escapes, default_type UTF-8
    if r < 0.16:
        sub = rng.choice(["float", "sci_neg", "big_u", "utf8_type", "prob_sci"])
        if sub == "float":
            val = rng.choice(["1.00", "2.50", "0.00", "-1.20", "1e2", "1e-2", "1.5e-2"])
            return ["@bundle", "comments", "add", "a-1", "hi", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": f"actor: {val}\n"})
        if sub == "sci_neg":
            val = rng.choice(["1e-2", "5e-3", "0.25", "1.0"])
            return ["@bundle", "create", "New", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": f"issue_prefix: zz\nmax_collision_prob: {val}\n"})
        if sub == "big_u":
            esc = rng.choice(['"a\\U00000042c"', '"x\\u0041y"', '"\\x41\\U00000039"'])
            return ["@bundle", "comments", "add", "a-1", "hi", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": f"actor: {esc}\n"})
        if sub == "utf8_type":
            t = rng.choice(["café", "task", "bug", "naïve", "t" * 50, "t" * 51])
            return ["@bundle", "create", "New", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": f"issue_prefix: zz\ndefault_type: {t}\n"})
        return ["@bundle", "list", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": "x: -9223372036854775808\n"})

    # 2. Workspace discovery: redirects, linked worktrees, metadata priority, multi-route show
    if r < 0.32:
        sub = rng.choice(["redir_db", "wt_2nd", "wt_under", "meta_db", "multi_route"])
        if sub == "redir_db":
            db_b = _clean_db()
            beads = {"issues.jsonl": ONE, "redirect": "../other/.beads\n"}
            if db_b:
                beads["beads.db"] = "hex:" + db_b.hex()
            return ["@bundle", "list", "--json"], _bundle(beads, root={"other/.beads/issues.jsonl": ONE})
        if sub == "wt_2nd":
            return ["@bundle", "list", "--json"], _bundle(
                root={
                    "main/.git/worktrees/w/commondir": "../..\n",
                    "main/.beads/issues.jsonl": ONE,
                    "main/.beads/config.yaml": "issue_prefix: zz\n",
                    ".git": "\ngitdir: main/.git/worktrees/w\n",
                },
                include_beads=False,
            )
        if sub == "wt_under":
            return ["@bundle", "list", "--json"], _bundle(
                root={
                    "main/.git/worktrees/w/commondir": "../..\n",
                    "main/_beads/issues.jsonl": ONE,
                    "main/_beads/config.yaml": "issue_prefix: zz\n",
                    ".git": "gitdir: main/.git/worktrees/w\n",
                },
                include_beads=False,
            )
        if sub == "meta_db":
            if rng.random() < 0.5:
                return ["@bundle", "list", "--json"], _bundle({
                    "issues.jsonl": ONE,
                    "custom.jsonl": TWO,
                    "sub__issues.jsonl": ONE,
                    "metadata.json": '{"jsonl_export":"custom.jsonl"}',
                    "config.yaml": "issue_prefix: zz\ndb: sub/alt.db\n",
                })
            return ["@bundle", "list", "--json"], _bundle({
                "issues.jsonl": ONE,
                "sub__beads.jsonl": TWO,
                "config.yaml": "issue_prefix: zz\ndb: sub/alt.db\n",
            })
        ext1 = '{"id":"e1-1","title":"Ext 1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
        ext2 = '{"id":"e2-1","title":"Ext 2","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
        fmt = ["--json"] if rng.random() < 0.6 else []
        ids_pair = rng.choice([["a-1", "e1-1"], ["e1-1", "a-1"], ["e1-1", "e2-1"]])
        return ["@bundle", "show", *ids_pair, *fmt], _bundle(
            {"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"e1-","path":"d1"}\n{"prefix":"e2-","path":"d2"}\n'},
            root={"d1/.beads/issues.jsonl": ext1, "d2/.beads/issues.jsonl": ext2},
        )

    # 3. `show --no-db` with external dep + `inherited_context` pretty JSON + `update` transitions
    if r < 0.48:
        sub = rng.choice(["nodb_ext", "inh_show", "inh_update"])
        if sub == "nodb_ext":
            j = (
                '{"id":"a-1","title":"Ext Dep","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z",'
                '"dependencies":[{"issue_id":"a-1","depends_on_id":"external:proj:cap-1","type":"blocks","created_at":"2026-01-02T03:04:05Z"}]}\n'
            )
            fmt = ["--json"] if rng.random() < 0.5 else []
            return ["show", "a-1", "--no-db", *fmt], j.encode()
        ctx_val = rng.choice(['{"goal":"ship","step":1}', '{"a":[],"b":[1,2]}', "Plain prose rule"])
        inh_j = (
            json.dumps({"id": "e-1", "title": "Epic", "issue_type": "epic", "agent_context": ctx_val,
                        "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z"}) + "\n"
            + json.dumps({"id": "c-1", "title": "C1", "status": "in_progress",
                          "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z",
                          "dependencies": [{"issue_id": "c-1", "depends_on_id": "e-1", "type": "parent-child", "created_at": "2026-01-02T03:04:05Z"}]}) + "\n"
            + json.dumps({"id": "c-2", "title": "C2", "status": "open",
                          "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z",
                          "dependencies": [{"issue_id": "c-2", "depends_on_id": "e-1", "type": "parent-child", "created_at": "2026-01-02T03:04:05Z"}]}) + "\n"
        )
        cfg = "inherited_context:\n  enabled: true\n"
        if sub == "inh_show":
            fmt = ["--json"] if rng.random() < 0.4 else []
            nodb = ["--no-db"] if rng.random() < 0.4 else []
            return ["@bundle", "show", "c-1", *nodb, *fmt], _bundle({"issues.jsonl": inh_j, "config.yaml": cfg})
        cid = rng.choice(["c-1", "c-2"])
        return ["@bundle", "update", cid, "-s", "in_progress", "--notes", "work"], _bundle({"issues.jsonl": inh_j, "config.yaml": cfg})

    # 4. Custom workflow statuses in list (text/CSV/JSON), close_policy multi-ID, blocked history fallback
    if r < 0.66:
        sub = rng.choice(["list_custom", "close_multi", "hist_file"])
        if sub == "list_custom":
            st = rng.choice(["rework", "review"])
            pol = f"workflow:\n  statuses: [open, {st}]\n"
            fmt = rng.choice([[], ["--format", "csv"], ["--json"]])
            return ["@bundle", "list", "--status", st, *fmt], _bundle({"issues.jsonl": ONE, "policy.yaml": pol})
        if sub == "close_multi":
            j = (
                '{"id":"a-1","title":"Closed","status":"closed","closed_at":"2026-01-02T03:04:05Z","acceptance_criteria":"- [ ] ignored","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
                '{"id":"a-2","title":"Open","status":"open","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
            )
            pol = "close_policy:\n  require_acceptance_criteria_satisfied:\n    enabled: true\n"
            return ["@bundle", "close", "a-1", "a-2", "--json"], _bundle({"issues.jsonl": j, "policy.yaml": pol})
        cfg = rng.choice([
            "issue_prefix: zz\nno-history: true\n",
            "issue_prefix: zz\nno-history: true\nsync:\n  history_enabled: true\n",
        ])
        return ["@bundle", "comments", "add", "a-1", "hi", "--json"], _bundle({"issues.jsonl": ONE, "config.yaml": cfg, ".br_history": "not-a-dir"})

    # 5. Capacity policy validation, flow YAML, partial ID, config no-db, update/create enforcement & soft warnings
    if r < 0.88:
        sub = rng.choice(["flow_cap", "bad_cap", "partial_cap", "nodb_cfg_cap", "upd_cap", "create_cap"])
        if sub == "flow_cap":
            pol = "workflow: { statuses: [open, in_progress], capacity: { statuses: { in_progress: { hard: 1 } }, exemptions: { providers: [lead] } } }\n"
            return ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"], _bundle({"issues.jsonl": ONE, "policy.yaml": pol})
        if sub == "bad_cap":
            pol = rng.choice([
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 3\n        hard: 1\n    exemptions:\n      providers: [lead]\n",
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead, LEAD]\n",
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead]\n      max_ttl_seconds: 0\n",
            ])
            return ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"], _bundle({"issues.jsonl": ONE, "policy.yaml": pol})
        if sub == "partial_cap":
            j = '{"id":"zz-abc12","title":"T","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
            pol = "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead]\n"
            return ["@bundle", "capacity", "exempt", "abc", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"], _bundle({"issues.jsonl": j, "policy.yaml": pol})
        if sub == "nodb_cfg_cap":
            pol = "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead]\n"
            return ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"], _bundle({"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n", "policy.yaml": pol})
        if sub == "upd_cap":
            soft_v = rng.choice([None, 1])
            hard_v = rng.choice([1, 2])
            if soft_v is not None and soft_v > hard_v:
                soft_v = hard_v
            lim_lines = f"        hard: {hard_v}\n" + (f"        soft: {soft_v}\n" if soft_v is not None else "")
            pol = f"workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    statuses:\n      in_progress:\n{lim_lines}"
            target_id = rng.choice(["a-1", "a-2"])
            target_st = rng.choice(["in_progress", "open"])
            return ["@bundle", "update", target_id, "-s", target_st, "--json"], _bundle({"issues.jsonl": TWO, "policy.yaml": pol})
        pol = "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      open:\n        hard: 1\n"
        return ["@bundle", "create", "Extra", "--json"], _bundle({"issues.jsonl": ONE, "policy.yaml": pol})

    # 6. `audit record` i32 bounds & `audit coordination` canonical hash
    if rng.random() < 0.5:
        code = rng.choice([-1, 0, 1, -2147483648, 2147483648])
        return [f'@stdin={{"id":"int-r1","kind":"tool_call","exit_code":{code}}}', "audit", "record", "--stdin", "--json"], ONE.encode()
    payload = rng.choice(['{"claims":[]}', "[]", '{"b":2,"claims":[],"a":1}'])
    return [f"@stdin={payload}", "audit", "coordination", "--stdin", "--json"], ONE.encode()
