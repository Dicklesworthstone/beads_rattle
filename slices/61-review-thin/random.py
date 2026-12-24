"""Random workspaces and commands for slice 61-review-thin: all 69 thin options."""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3
import tempfile
import zlib

HERE = pathlib.Path(__file__).resolve().parents[2]
DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

T1 = "2026-01-02T03:04:05Z"
T2 = "2026-01-03T04:05:06Z"
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
GATE_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)


def _issue(id_, **more):
    row = {"id": id_, "title": id_.upper(), "created_at": T1, "updated_at": T1, **more}
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _jsonl(*rows):
    return "".join(r + "\n" for r in rows).encode("utf-8")


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith((".beads/", ".git/", ".doctor/", "sub/")) else f".beads/{k}"] = v
    return json.dumps(base).encode("utf-8")


def _make_qdb_ref():
    base_ref = DATABASES["clean"]["beads.db"]
    orig = BYTES[base_ref]
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for stmt in (
            "DELETE FROM issues",
            "DELETE FROM labels",
            "DELETE FROM dependencies",
            "DELETE FROM comments",
            "DELETE FROM dirty_issues",
            "DELETE FROM metadata WHERE key = 'jsonl_content_hash'",
        ):
            db.execute(stmt)
        for qname, flt in (
            ("all", {"all": True}),
            ("assigned", {"all": True, "assignee": "alice"}),
            ("excl_be", {"all": True, "exclude_label": ["be"]}),
            ("pmax1", {"all": True, "priority_max": 1}),
        ):
            val = json.dumps({"name": qname, "created_at": T1, "filters": flt}, separators=(",", ":"))
            db.execute("INSERT INTO config (key, value) VALUES (?, ?)", (f"saved_query:{qname}", val))
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        mod = (p / "beads.db").read_bytes()
    if len(mod) != len(orig):
        return "zhex:" + zlib.compress(mod, 9).hex()
    diffs = []
    i, n = 0, len(orig)
    while i < n:
        if mod[i] != orig[i]:
            start = i
            while i < n and mod[i] != orig[i]:
                i += 1
            diffs.append(f"{start}={mod[start:i].hex()}")
        else:
            i += 1
    return base_ref + ("|" + "|".join(diffs) if diffs else "")


QDB_REF = _make_qdb_ref()


def _rand_issues(rng, force_status=None, long_titles=False):
    statuses = ["open", "in_progress", "blocked", "deferred", "closed"]
    types = ["bug", "feature", "task", "epic", "chore"]
    labels_pool = ["fe", "be", "urgent", "ops"]
    assignees = [None, "alice", "bob", ""]
    n = rng.randint(1, 5)
    rows = []
    for i in range(1, n + 1):
        iid = f"a-{i}"
        st = force_status if (force_status and i == 1) else rng.choice(statuses)
        title = (
            f"Long descriptive alpha issue {i} with many words designed to exceed terminal columns cleanly"
            if long_titles
            else f"Alpha issue {i} title"
        )
        kw = {
            "title": title,
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": rng.choice(types),
            "description": f"Alpha description {i} with searchable words",
            "notes": f"Alpha note {i}",
            "created_at": T1,
            "updated_at": T2 if i % 2 == 0 else T1,
        }
        a = rng.choice(assignees)
        if a is not None:
            kw["assignee"] = a
        lbls = sorted(rng.sample(labels_pool, rng.randint(0, 2)))
        if lbls:
            kw["labels"] = lbls
        if st == "closed":
            kw["closed_at"] = T2
            kw["close_reason"] = "done"
        if st == "deferred":
            kw["defer_until"] = "2027-01-01T00:00:00Z"
        if i == 1:
            kw["comments"] = [{
                "id": 1, "issue_id": iid, "author": "alice",
                "text": "Long comment text with plenty of words so wrapping across panel borders is exercised on terminal output.",
                "created_at": T1,
            }]
        rows.append(_issue(iid, **kw))
    return _jsonl(*rows)


def _fmt_mode(rng, allow_format_flag=False, allow_tty=True):
    pre, post = [], []
    r = rng.random()
    if r < 0.25:
        post.append("--json")
    elif r < 0.45:
        if allow_format_flag:
            post += ["--format", "toon"]
        else:
            pre.append("@BR_OUTPUT_FORMAT=toon")
    elif r < 0.60:
        post.append("-q")
    elif r < 0.80 and allow_tty:
        pre.append("@tty")
        if rng.random() < 0.35:
            pre.append(rng.choice(["@COLUMNS=50", "@COLUMNS=100"]))
        if rng.random() < 0.35:
            post.append("--no-color")
    return pre, post


def case(rng, folder):
    group = rng.randint(1, 10)

    # Group 1: write attribution (13 options)
    if group == 1:
        cmd = rng.choice(["close", "reopen", "defer", "undefer", "update"])
        opts_for = {
            "close": ["--harness", "--model"],
            "reopen": ["--agent-name", "--harness", "--model"],
            "defer": ["--agent-name", "--harness", "--model"],
            "undefer": ["--agent-name", "--harness", "--model"],
            "update": ["--harness", "--model"],
        }
        opt = rng.choice(opts_for[cmd])
        val = rng.choice(["claude-code", "codex", "opus-4", "", "  "])
        st = {"close": "open", "reopen": "closed", "defer": "open", "undefer": "deferred", "update": "open"}[cmd]
        data = _rand_issues(rng, force_status=st)
        pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
        if rng.random() < 0.25:
            post.append("--no-db")
        args = [*pre, cmd, "a-1"]
        if cmd == "defer":
            args += ["--until", "2027-06-01"]
        elif cmd == "update":
            args += ["--title", "Updated title"]
        if rng.random() < 0.12:
            args.append(opt)  # missing value -> clap exit 2
            return args, data
        if rng.random() < 0.5:
            args.append(f"{opt}={val}")
        else:
            args += [opt, val]
        return [*args, *post], data

    # Group 2: --wrap (5 options)
    if group == 2:
        which = rng.choice(["comments", "list", "ready", "search", "qrun"])
        data = _rand_issues(rng, force_status="open", long_titles=True)
        pre, post = _fmt_mode(rng, allow_format_flag=True, allow_tty=True)
        if which == "comments":
            return [*pre, "comments", "list", "a-1", "--wrap", *post], data
        if which == "list":
            extra = rng.choice([[], ["--long"], ["--tree"], ["--pretty"]])
            return [*pre, "list", *extra, "--wrap", *post], data
        if which == "ready":
            return [*pre, "ready", "--wrap", *post], data
        if which == "search":
            return [*pre, "search", "alpha", "--wrap", *post], data
        qname = rng.choice(["all", "assigned", "excl_be"])
        b = _bundle({"issues.jsonl": data.decode("utf-8"), "beads.db": QDB_REF})
        extra = rng.choice([[], ["--long"], ["--tree"]])
        return ["@bundle", *pre, "query", "run", qname, *extra, "--wrap", *post], b

    # Group 3: --robot (6 options)
    if group == 3:
        which = rng.choice(["close", "reopen", "gate", "cap", "coord", "status"])
        pre = []
        if rng.random() < 0.35:
            pre.append("@BR_OUTPUT_FORMAT=toon")
        if rng.random() < 0.3:
            pre.append("@tty")
        q = ["-q"] if rng.random() < 0.35 else []
        if which == "close":
            return [*pre, "close", "a-1", "--robot", *q], _rand_issues(rng, force_status="open")
        if which == "reopen":
            return [*pre, "reopen", "a-1", "--robot", *q], _rand_issues(rng, force_status="closed")
        if which == "gate":
            st = rng.choice(["pass", "fail"])
            b = _bundle({"issues.jsonl": _rand_issues(rng, force_status="open").decode("utf-8"), "policy.yaml": GATE_POLICY})
            return ["@bundle", *pre, "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", st, "--to", "closed", "--robot", *q], b
        if which == "cap":
            if rng.random() < 0.5:
                files = dict(DATABASES["rich_elsewhere"])
                return ["@bundle", *pre, "capacity", "exemptions", "--robot", *q], _bundle(files)
            return [*pre, "capacity", "exemptions", "--robot", *q], _rand_issues(rng)
        if which == "coord":
            fmt = rng.choice([[], ["--format", "toon"], ["--format", "text"]])
            return [*pre, "coordination", "status", "--robot", *fmt, *q], _rand_issues(rng)
        fmt = rng.choice([[], ["--format", "toon"], ["--format", "text"]])
        return [*pre, "status", "--robot", *fmt, *q], _rand_issues(rng)

    # Group 4: --stats (5 options)
    if group == 4:
        which = rng.choice(["capabilities", "rdocs", "scheduler", "schema", "status"])
        fmt = rng.choice([["--format", "toon"], ["--format", "json"], ["--format", "text"], []])
        pre = ["@BR_OUTPUT_FORMAT=toon"] if (not fmt and rng.random() < 0.6) else []
        q = ["-q"] if rng.random() < 0.25 else []
        data = _rand_issues(rng)
        if which == "capabilities":
            return [*pre, "capabilities", "--stats", *fmt, *q], data
        if which == "rdocs":
            return [*pre, "robot-docs", "guide", "--stats", *fmt, *q], data
        if which == "scheduler":
            return [*pre, "scheduler", "--stats", *fmt, *q], data
        if which == "schema":
            tgt = rng.choice(["issue", "commands"])
            return [*pre, "schema", tgt, "--stats", *fmt, *q], data
        return [*pre, "status", "--stats", *fmt, *q], data

    # Group 5: count & status (7 options)
    if group == 5:
        which = rng.choice([
            "count_prio", "count_unassigned",
            "status_assign", "status_label", "status_prio", "status_type", "status_noact",
        ])
        data = b"" if rng.random() < 0.15 else _rand_issues(rng)
        if which.startswith("count_"):
            pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
            if which == "count_prio":
                extra = rng.choice([[], ["--include-closed"], ["--by-status"]])
                return [*pre, "count", "--by-priority", *extra, *post], data
            extra = rng.choice([[], ["--assignee", "alice"], ["--by-priority"]])
            return [*pre, "count", "--unassigned", *extra, *post], data
        pre, post = _fmt_mode(rng, allow_format_flag=True, allow_tty=True)
        flag = {
            "status_assign": "--by-assignee",
            "status_label": "--by-label",
            "status_prio": "--by-priority",
            "status_type": "--by-type",
            "status_noact": "--no-activity",
        }[which]
        extra = ["--activity"] if (which == "status_noact" and rng.random() < 0.4) else []
        return [*pre, "status", *extra, flag, *post], data

    # Group 6: search (4 options)
    if group == 6:
        flag = rng.choice(["--long", "--pretty", "--tree", "--unassigned"])
        data = _rand_issues(rng)
        pre, post = _fmt_mode(rng, allow_format_flag=True, allow_tty=True)
        extra = ["--assignee", "alice"] if (flag == "--unassigned" and rng.random() < 0.25) else []
        return [*pre, "search", "alpha", flag, *extra, *post], data

    # Group 7: query run (5 options)
    if group == 7:
        data = _rand_issues(rng)
        b = _bundle({"issues.jsonl": data.decode("utf-8"), "beads.db": QDB_REF})
        qname = rng.choice(["all", "assigned", "excl_be", "pmax1"])
        pre, post = _fmt_mode(rng, allow_format_flag=True, allow_tty=True)
        which = rng.choice(["excl", "id", "lany", "pmax", "unassigned"])
        if which == "excl":
            opt = ["--exclude-label", rng.choice(["fe", "be", "ops"])]
        elif which == "id":
            opt = ["--id", rng.choice(["a-1", "a-2", "z-9"])]
        elif which == "lany":
            opt = ["--label-any", rng.choice(["fe", "be", "nope"])]
        elif which == "pmax":
            opt = ["--priority-max", rng.choice(["0", "1", "2", "4", "5"])]
        else:
            opt = ["--unassigned"] + (["--assignee", "alice"] if rng.random() < 0.25 else [])
        return ["@bundle", *pre, "query", "run", qname, *opt, *post], b

    # Group 8: query save (13 options, zero DB!)
    if group == 8:
        data = _rand_issues(rng)
        pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
        which = rng.choice([
            "--deferred", "--desc-contains", "--exclude-label", "--fields", "--id",
            "--label-any", "--long", "--notes-contains", "--pretty", "--stats",
            "--title-contains", "--tree", "--wrap",
        ])
        val_opts = {
            "--desc-contains": ["alpha", "words"],
            "--exclude-label": ["fe", "be"],
            "--fields": ["id,title", "bogus"],
            "--id": ["a-1", "a-2"],
            "--label-any": ["fe", "ops"],
            "--notes-contains": ["note", "alpha"],
            "--title-contains": ["alpha", "issue"],
        }
        args = [*pre, "query", "save", f"q_{rng.randint(1, 99)}"]
        if which in val_opts:
            args += [which, rng.choice(val_opts[which])]
        else:
            args.append(which)
        if rng.random() < 0.15:
            post.append("--no-db")
        return [*args, *post], data

    # Group 9: misc (6 options)
    if group == 9:
        which = rng.choice(["delete", "lrm", "arec", "init", "upg_check", "upg_force"])
        if which == "delete":
            data = _rand_issues(rng, force_status="open")
            pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
            extra = rng.choice([[], ["--dry-run"], ["--hard"], ["--force"]])
            rsn = rng.choice(["obsolete", "", "duplicate"])
            return [*pre, "delete", "a-1", "--reason", rsn, *extra, *post], data
        if which == "lrm":
            data = _rand_issues(rng, force_status="open")
            pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
            lbl = rng.choice(["fe", "fe,be", "missing", ""])
            return [*pre, "label", "remove", "a-1", "--label", lbl, *post], data
        if which == "arec":
            pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=False)
            code = rng.choice(["0", "-1", "2147483647", "-2147483648"])
            raw_in = json.dumps({"id": "int-rand-1", "kind": "tool_call"}, separators=(",", ":"))
            return [*pre, f"@stdin={raw_in}", "audit", "record", "--stdin", f"--exit-code={code}", *post], _rand_issues(rng)
        if which == "init":
            pre, post = _fmt_mode(rng, allow_format_flag=False, allow_tty=True)
            backend = rng.choice(["sqlite", "postgres", "custom"])
            b = json.dumps({".beads": "x", "sub/.keep": ""}).encode("utf-8")
            return ["@bundle", "@in=sub", *pre, "init", "--backend", backend, *post], b
        flag = "--check" if which == "upg_check" else "--force"
        extra = rng.choice([[], ["--json"], ["-q"], ["--dry-run"]])
        return ["upgrade", flag, *extra], _rand_issues(rng)

    # Group 10: doctor (5 options, deterministic branches only)
    which = rng.choice(["allowrep", "incdb", "only", "skip", "unsafe"])
    healthy = _bundle({"issues.jsonl": _rand_issues(rng).decode("utf-8"), ".gitignore": GOOD_INNER, ".write.lock": "old:"})
    if which == "incdb":
        mode = rng.choice(["nobundle", "conflict", "noparent", "exists"])
        if mode == "nobundle":
            return ["doctor", "--include-db", "--json"], _rand_issues(rng)
        if mode == "conflict":
            return ["doctor", "--bundle", "out.tar.gz", "--include-db", rng.choice(["--repair", "--quick"])], _rand_issues(rng)
        if mode == "noparent":
            return ["doctor", "--bundle", "no_dir/out.tar.gz", "--include-db", "--json"], _rand_issues(rng)
        b = json.dumps({"out.tar.gz": "old", ".beads/issues.jsonl": _rand_issues(rng).decode("utf-8"), ".beads/config.yaml": "issue_prefix: zz\n"}).encode("utf-8")
        return ["@bundle", "doctor", "--bundle", "out.tar.gz", "--include-db"], b
    flag_args = {
        "allowrep": ["--allow-repeated-repair"],
        "only": ["--only", rng.choice(["fm-a", "fm-a,fm-b"])],
        "skip": ["--skip", rng.choice(["fm-a", "fm-a,fm-b"])],
        "unsafe": ["--unsafe-auto-fix"],
    }[which]
    if rng.random() < 0.7:
        extra = rng.choice([[], ["--json"], ["--quick", "--json"], ["-q"]])
        return ["@bundle", "doctor", "--no-db", *flag_args, *extra], healthy
    # Gate 1 (version_20): deterministic exit 4 in JSON
    files = dict(DATABASES["version_20"])
    files.pop("beads.db-fsqlite-ns-gate", None)
    files.pop("beads.db-fsqlite-ns-use", None)
    files["issues.jsonl"] = _rand_issues(rng).decode("utf-8")
    files[".gitignore"] = GOOD_INNER
    files[".write.lock"] = "old:"
    dry = ["--dry-run"] if rng.random() < 0.5 else []
    return ["@bundle", "doctor", "--repair", *dry, *flag_args, "--json"], _bundle(files)
