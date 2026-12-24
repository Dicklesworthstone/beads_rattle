"""Random workspaces and write commands without a pre-existing database for slice 40-db-made."""
import json

T0 = "2026-01-02T03:04:05Z"
T_LATER = "2099-01-01T00:00:00Z"


def _issue(iid, **more):
    row = {"id": iid, "title": iid.upper(), "created_at": T0, "updated_at": T0, **more}
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith(".") or k.startswith("~/") else f".beads/{k}"] = v
    return json.dumps(base).encode("utf-8")


def _base_jsonl(rng):
    n = rng.randint(1, 4)
    rows = []
    for i in range(1, n + 1):
        iid = f"a-{i}"
        extra = {}
        st = rng.choice(["open", "open", "in_progress", "closed", "deferred"])
        if st != "open":
            extra["status"] = st
        if st == "closed":
            extra["closed_at"] = T0
        if st == "deferred":
            extra["defer_until"] = "2026-10-01T00:00:00Z"
        if rng.random() < 0.2:
            extra["created_at"] = T_LATER
            extra["updated_at"] = T_LATER
        if rng.random() < 0.3:
            extra["labels"] = sorted(rng.sample(["alpha", "beta", "gamma", "p1"], rng.randint(1, 2)))
        if i > 1 and rng.random() < 0.25:
            kind = rng.choice(["blocks", "related", "parent-child"])
            extra["dependencies"] = [{"issue_id": iid, "depends_on_id": "a-1", "type": kind, "created_at": T0}]
        rows.append(_issue(iid, **extra))
    if rng.random() < 0.15:
        rows.append(_issue("a-wisp-1"))
    return "\n".join(rows) + "\n", n


def case(rng, folder):
    """Return `(arguments, stdin_bytes)` for a fresh-DB write or policy-read command."""
    kind = rng.choice([
        "create", "create", "update", "update", "add", "close", "delete",
        "dep", "label", "q", "defer", "init", "config_del", "policy_read",
    ])
    text, n = _base_jsonl(rng)
    jflag = ["--json"] if rng.random() < 0.8 else []
    nodb = ["--no-db"] if rng.random() < 0.15 else []

    if kind == "create":
        title = rng.choice(["Fresh item", "Fix #42", 'Quoted "hi" \u00e9', "Simple task"])
        opts = []
        if rng.random() < 0.25:
            opts += ["-s", rng.choice(["open", "done", "inprogress", "blocked", ""])]
        if rng.random() < 0.2:
            opts += ["--ephemeral"]
        elif rng.random() < 0.15:
            opts += ["--slug", "wisp"]
        if rng.random() < 0.2:
            opts += ["--external-ref", rng.choice(["", "gh-99"])]
        if rng.random() < 0.25:
            opts += ["-l", rng.choice(["x", "a,b"])]
        cfg = rng.choice(["issue_prefix: zz\n", ""])
        before = ["@bundle"] + (["@clock=1790000000.123456789"] if rng.random() < 0.2 else [])
        return [*before, "create", title, *opts, *nodb, *jflag], _bundle({"issues.jsonl": text, "config.yaml": cfg})

    if kind == "update":
        target = f"a-{rng.randint(1, n)}"
        sub = rng.choice(["title", "status", "srp", "label", "missing"])
        if sub == "title":
            opts = ["--title", rng.choice(["Updated", 'Title "ok" \u00fc'])]
        elif sub == "status":
            opts = ["--status", rng.choice(["open", "in_progress", "done", "complete", "resolved", "blocked"])]
        elif sub == "srp":
            opts = ["--source-repo-path", rng.choice(["/repo/p", "sub/dir"])]
        elif sub == "label":
            opts = ["--add-label", rng.choice(["alpha", "delta"])]
        else:
            target = "a-99"
            opts = ["--title", "Missing"]
        return ["@bundle", "update", target, *opts, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "add":
        target = f"a-{rng.randint(1, n)}"
        msg = rng.choice(["note", "tie check", 'msg "x" \u00e9'])
        return ["@bundle", "comments", "add", target, msg, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "close":
        targets = [f"a-{i}" for i in range(1, min(n, 2) + 1)]
        return ["@bundle", "close", *targets, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "delete":
        target = f"a-{rng.randint(1, n)}"
        extra = rng.choice([[], ["--hard"], ["--no-auto-flush"]])
        return ["@bundle", "delete", target, *extra, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "dep":
        if n < 2:
            text += _issue("a-2") + "\n"
        dtype = rng.choice(["blocks", "related", "caused-by"])
        return ["@bundle", "dep", "add", "a-1", "a-2", "--type", dtype, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "label":
        target = f"a-{rng.randint(1, n)}"
        act = rng.choice(["add", "remove"])
        lbl = rng.choice(["alpha", "beta", "newlbl"])
        return ["@bundle", "label", act, target, lbl, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "q":
        return ["@bundle", "q", rng.choice(["Quick one", "Quick \u00e9"]), *nodb], _bundle({"issues.jsonl": text})

    if kind == "defer":
        target = f"a-{rng.randint(1, n)}"
        return ["@bundle", "defer", target, *nodb, *jflag], _bundle({"issues.jsonl": text})

    if kind == "init":
        pfx = rng.choice(["proj", "My_App", "a-b", "p99"])
        return ["@bundle", "@in=sub", "init", "--prefix", pfx, *jflag], json.dumps({"sub/x": ""}).encode("utf-8")

    if kind == "config_del":
        cfg = "issue_prefix: zz\nactor: alice\n"
        return ["@bundle", "config", "delete", rng.choice(["actor", "missing_key"]), *jflag], _bundle({"issues.jsonl": text, "config.yaml": cfg})

    # policy_read
    pol = rng.choice([
        "workflow:\n  status_groups:\n    ready: [open, rework]\n",
        "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 10\nallow_bypass: false\n",
        "a: b: c\n",
        "close_policy: 5\n",
    ])
    cmd = rng.choice([["list", "--json", "--all"], ["show", "a-1", "--json"]])
    return ["@bundle", *cmd], _bundle({"issues.jsonl": text, "policy.yaml": pol})
