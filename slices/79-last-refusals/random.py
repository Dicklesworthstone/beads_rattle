"""Random cases for slice 79-last-refusals (S99):
- rich `@tty` panels for `where`, `info`, `config set` (DISC-041)
- `update` under `.beads/policy.yaml` `workflow.capacity` & `BR_SESSION` (DISC-025)
- `ready`/`blocked` symlinked DB parity checks (DISC-022)
"""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

_DB_PATH = pathlib.Path(__file__).resolve().parents[2] / "legacy" / "databases" / "databases.json"
_DBS = json.loads(_DB_PATH.read_text(encoding="utf-8"))


def _stored_ref(kind, name):
    import base64
    import gzip
    import hashlib
    raw = gzip.decompress(base64.b64decode(_DBS[kind][name].removeprefix("gz:")))
    return f"stored:{kind}/{name}@{hashlib.sha256(raw).hexdigest()[:12]}"


def _bundle(files):
    return json.dumps(files).encode("utf-8")


def _tty_prefix(rng):
    roll = rng.random()
    if roll < 0.35:
        return ["@tty"]
    if roll < 0.60:
        return ["@tty", "@TERM=xterm-256color"]
    if roll < 0.78:
        return ["@tty", "@TERM=unknown"]
    if roll < 0.90:
        return ["@tty", "@TERM=dumb"]
    return ["@tty", "@NO_COLOR=1"]


def _small_issues(rng, n):
    rows = []
    for i in range(1, n + 1):
        st = rng.choice(["open", "open", "open", "in_progress"])
        rows.append({
            "id": f"a-{i}",
            "title": f"Task {i}",
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": rng.choice(["task", "bug"]),
            "created_at": "2026-01-02T03:04:05Z",
            "updated_at": "2026-01-02T03:04:05Z",
        })
    return ("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n").encode("utf-8")


def case(rng, _folder):
    pick = rng.random()

    # 1. `where` on @tty / plain / json / toon / redirect (20%)
    if pick < 0.20:
        if rng.random() < 0.25:
            data = _bundle({
                "real/.beads/issues.jsonl": _small_issues(rng, 2).decode("utf-8"),
                "real/.beads/config.yaml": f"issue_prefix: {rng.choice(['rr', 'zz', 'app'])}\n",
                ".beads/redirect": "../real/.beads\n",
            })
            args = ["@bundle"]
        else:
            data = _small_issues(rng, rng.randint(1, 3))
            args = []
        if rng.random() < 0.80:
            args += _tty_prefix(rng)
        args.append("where")
        opt = rng.choice(["", "--json", "--no-color", "-q", "--no-db"])
        if opt:
            args.append(opt)
        return args, data

    # 2. `info` on @tty / plain / json / --schema / --projections (20%)
    if pick < 0.40:
        use_db = rng.random() < 0.55
        if use_db:
            files = {f".beads/{k}": _stored_ref("clean", k) for k in _DBS["clean"]}
            files[".beads/config.yaml"] = "issue_prefix: zz\n"
            data = _bundle(files)
            args = ["@bundle"]
        else:
            data = _small_issues(rng, rng.randint(1, 3))
            args = []
        if rng.random() < 0.80:
            args += _tty_prefix(rng)
        args.append("info")
        if rng.random() < 0.35:
            args.append("--schema")
        if use_db and rng.random() < 0.45:
            args.append("--projections")
        opt = rng.choice(["", "", "--no-color", "-q", "--no-db"] if use_db else ["", "", "--json", "--no-color", "-q", "--no-db"])
        if opt:
            args.append(opt)
        return args, data

    # 3. `config set` on @tty / plain / json (20%)
    if pick < 0.60:
        key, val = rng.choice([
            ("actor", "alice"),
            ("actor", "bob"),
            ("issue_prefix", "newp"),
            ("issue_prefix", "zz"),
            ("json", "true"),
            ("json", "false"),
            ("lock_timeout", "5000"),
            ("display.color", "false"),
        ])
        cfg = rng.choice([
            "issue_prefix: zz\n",
            "issue_prefix: zz\nactor: old\n",
            "issue_prefix: zz\ndisplay:\n  color: true\n",
        ])
        data = _bundle({
            ".beads/issues.jsonl": _small_issues(rng, 1).decode("utf-8"),
            ".beads/config.yaml": cfg,
        })
        args = ["@bundle"]
        if rng.random() < 0.80:
            args += _tty_prefix(rng)
        if rng.random() < 0.5:
            args += ["config", "set", f"{key}={val}"]
        else:
            args += ["config", "set", key, val]
        if rng.random() < 0.7:
            args.append("--no-db")
        opt = rng.choice(["", "", "--json", "--no-color", "-q"])
        if opt:
            args.append(opt)
        return args, data

    # 4. `update` under `.beads/policy.yaml` `workflow.capacity` & `BR_SESSION` (33%)
    if pick < 0.93:
        n = rng.randint(2, 4)
        issues = _small_issues(rng, n).decode("utf-8")
        mode = rng.choice(["sess", "sess_soft", "sess_grp", "repo", "group", "actor", "assignee", "harness", "invalid"])
        if mode == "sess":
            hard = rng.choice([1, 2])
            pol = f"workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    scopes:\n      session:\n        statuses:\n          in_progress:\n            hard: {hard}\n"
        elif mode == "sess_soft":
            pol = "workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    scopes:\n      session:\n        statuses:\n          in_progress:\n            soft: 1\n            hard: 2\n"
        elif mode == "sess_grp":
            pol = "workflow:\n  statuses: [open, in_progress, review, closed]\n  capacity:\n    scopes:\n      session:\n        groups:\n          wip:\n            statuses: [in_progress, review]\n            soft: 1\n            hard: 2\n"
        elif mode == "repo":
            pol = "workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 1\n        hard: 2\n"
        elif mode == "group":
            pol = "workflow:\n  statuses: [open, in_progress, review, closed]\n  capacity:\n    groups:\n      active:\n        statuses: [in_progress, review]\n        soft: 1\n        hard: 2\n"
        elif mode == "actor":
            pol = "workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    scopes:\n      actor:\n        statuses:\n          in_progress:\n            hard: 1\n"
        elif mode == "assignee":
            pol = "workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    scopes:\n      assignee:\n        statuses:\n          in_progress:\n            hard: 1\n"
        elif mode == "harness":
            pol = "workflow:\n  statuses: [open, in_progress, closed]\n  capacity:\n    scopes:\n      harness:\n        statuses:\n          in_progress:\n            hard: 1\n"
        else:
            pol = rng.choice([
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      bogus:\n        statuses:\n          in_progress:\n            hard: 1\n",
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    scopes:\n      session: {}\n",
                "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 3\n        hard: 1\n",
            ])
        data = _bundle({
            ".beads/issues.jsonl": issues,
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/policy.yaml": pol,
        })
        args = ["@bundle"]
        sess = rng.choice([None, "s1", "  s1  ", "   ", "s2"])
        if sess is not None:
            args.append(f"@BR_SESSION={sess}")
        if mode == "harness" and rng.random() < 0.6:
            args.append(f"@BR_HARNESS={rng.choice(['h1', '  '])}")
        fmt = rng.choice(["--json", "", "-q", "toon"])
        if fmt == "toon":
            args.append("@BR_OUTPUT_FORMAT=toon")
        k = rng.randint(1, min(3, n))
        ids = [f"a-{i}" for i in range(1, k + 1)]
        args += ["update", *ids]
        if rng.random() < 0.85:
            args += ["--status", "in_progress"]
        else:
            args += ["--title", "Updated"]
        if mode == "actor" and rng.random() < 0.7:
            args += ["--actor", rng.choice(["alice", "bob"])]
        if mode == "assignee" and rng.random() < 0.7:
            args += ["--assignee", rng.choice(["bob", "carol"])]
        if rng.random() < 0.25:
            args.append("--no-db")
        if fmt in ("--json", "-q"):
            args.append(fmt)
        return args, data

    # 5. Symlinked DB parity for `ready` / `blocked` (7%)
    files = {
        ".beads/issues.jsonl": _small_issues(rng, rng.randint(1, 3)).decode("utf-8"),
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/real.db": _stored_ref("clean", "beads.db"),
        ".beads/beads.db": "link:real.db",
    }
    cmd = rng.choice(["ready", "blocked"])
    if rng.random() < 0.5:
        args = ["@bundle", cmd, "--no-db", "--json"]
    else:
        args = ["@bundle", "--json", cmd]
    return args, _bundle(files)
