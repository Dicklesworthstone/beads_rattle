"""Random cases for slice 37-leftovers (S57)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

_GOOD_GI = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*",
    "*-fsqlite-ns-gate", "*-fsqlite-ns-use", "*.vacuum-wal-cert*",
    "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".write.lock", ".write-waiters.lock/", "*.lock", "last-touched",
    "*.tmp", ".br_history/", ".sync.lock", "sync_base.jsonl",
    "beads.base.jsonl", "beads.base.meta.json", "beads.left.jsonl",
    "beads.left.meta.json", "beads.right.jsonl", "beads.right.meta.json",
    "daemon.lock", "daemon.log", "daemon.pid", "bd.sock",
    "sync-state.json", "redirect", ".bv.lock",
]) + "\n"

def _tracker(rng):
    count = min(int(rng.expovariate(0.3)) + 1, 8)
    names = [f"a-{100 + i}" for i in range(count)]
    rows = [shared.issue(rng, False, name, names) for name in names]
    lines = [json.dumps(row, separators=(",", ":")) for row in rows]
    return rows, ("\n".join(lines) + "\n").encode("utf-8")


def _doc_issues(rng):
    count = rng.randint(1, 5)
    names = [f"a-{i}" for i in range(1, count + 1)]
    rows = []
    for name in names:
        st = rng.choice(["open", "open", "in_progress", "blocked", "closed"])
        it = {
            "id": name,
            "title": f"Issue {name}",
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": rng.choice(["task", "bug", "feature"]),
            "created_at": "2026-01-02T03:04:05Z",
            "updated_at": "2026-01-02T03:04:05Z",
        }
        if st == "closed":
            it["closed_at"] = "2026-01-03T00:00:00Z"
        rows.append(it)
    sep = "\r\n" if rng.random() < 0.15 else "\n"
    text = sep.join(json.dumps(r, separators=(",", ":")) for r in rows)
    if rng.random() < 0.85:
        text += sep
    return text


def _bundle(files):
    return json.dumps(files).encode("utf-8")


def _tty_env(rng):
    roll = rng.random()
    if roll < 0.35:
        return ["@tty"]
    if roll < 0.55:
        return ["@tty", "@TERM=xterm-256color"]
    if roll < 0.75:
        return ["@tty", "@TERM=unknown"]
    if roll < 0.88:
        return ["@tty", "@TERM=dumb"]
    return ["@tty", "@NO_COLOR=1"]


def case(rng, _folder):
    pick = rng.random()

    # 1. `br q` with wisp prefix (normal, --no-db, --no-auto-flush, text/json, labels)
    if pick < 0.22:
        _, data = _tracker(rng)
        prefix = rng.choice(["b-wisp", "my-wisp", "x-wisp-y"])
        files = {".beads/issues.jsonl": data.decode("utf-8"), ".beads/config.yaml": f"issue_prefix: {prefix}\n"}
        title = rng.choice([["Quick", "item"], ["Fix", "bug"], ["Note"]])
        args = ["@bundle", "q", *title]
        if rng.random() < 0.5:
            args += ["-l", rng.choice(["bug", "a,b", "bad label,ok"])]
        if rng.random() < 0.4:
            args += ["-p", rng.choice(["0", "1", "2", "3"])]
        mode = rng.choice(["", "--json", "--no-db", "--no-db,--json", "--no-auto-flush,--json", "-q"])
        if mode:
            args += mode.split(",")
        return args, _bundle(files)

    # 2. `br init` with BEADS_DIR and symlinked .beads
    if pick < 0.45:
        kind = rng.choice(["env_new", "env_exist", "env_blank", "env_miss", "sym_ok", "sym_dangle", "sym_file"])
        args = ["@bundle"]
        if kind == "env_new":
            sub = rng.choice(["sub", "My_Proj"])
            files = {".beads": "x", f"{sub}/other/.keep": ""}
            args += [f"@in={sub}", "@BEADS_DIR=other/.beads"]
        elif kind == "env_exist":
            files = {".beads": "x", "sub/other/.beads/.keep": ""}
            args += ["@in=sub", "@BEADS_DIR=other/.beads"]
        elif kind == "env_blank":
            files = {".beads": "x", "sub/.keep": ""}
            args += ["@in=sub", "@BEADS_DIR=  "]
        elif kind == "env_miss":
            files = {"sub/.keep": ""}
            args += ["@in=sub", "@BEADS_DIR=missing/.beads"]
        elif kind == "sym_ok":
            files = {"real/.beads/.keep": "", ".beads": "link:real/.beads"}
            if rng.random() < 0.35:
                files["real/.beads/metadata.json"] = "{}\n"
        elif kind == "sym_dangle":
            files = {".beads": "link:real/.beads"}
        else:
            files = {"f": "x", ".beads": "link:f"}
        if rng.random() < 0.35:
            args += _tty_env(rng)
        args.append("init")
        if rng.random() < 0.5:
            args.append("--json")
        if rng.random() < 0.3:
            args += ["--prefix", rng.choice(["myp", "Ab-1", "test_x"])]
        if rng.random() < 0.3:
            args.append("--force")
        return args, _bundle(files)

    # 3. `br doctor` on TTY (no-workspace, workspace with --no-db, warnings, quick, plain/json)
    if pick < 0.66:
        if rng.random() < 0.25:
            files = {".beads": "not-a-dir"}
            args = ["@bundle", *_tty_env(rng), "doctor"]
            if rng.random() < 0.2:
                args.append("--json")
            return args, _bundle(files)
        files = {
            ".beads/issues.jsonl": _doc_issues(rng),
            ".beads/config.yaml": rng.choice(["issue_prefix: zz\n", "issue_prefix: zz\nunknown_key: 1\n"]),
        }
        if rng.random() < 0.6:
            files[".beads/.gitignore"] = rng.choice([_GOOD_GI, "*.db\n"])
        if rng.random() < 0.2:
            files[".beads/metadata.json"] = '{"database":"beads.db","jsonl_export":"issues.jsonl"}\n'
        args = ["@bundle", *_tty_env(rng)]
        if rng.random() < 0.25:
            args.append("@RUST_LOG=debug")
        args += ["doctor", "--no-db"]
        extra = rng.choice(["", "--quick", "--no-color", "--json", "-q"])
        if extra:
            args.append(extra)
        return args, _bundle(files)

    # 4. Unwritable `.beads/.sync.lock` on mutating writes
    if pick < 0.83:
        rows, data = _tracker(rng)
        target = rows[0]["id"]
        lock_val = rng.choice(["mode:444:", "mode:000:", "link:nope"])
        files = {
            ".beads/issues.jsonl": data.decode("utf-8"),
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/.sync.lock": lock_val,
        }
        cmd = rng.choice([
            ["comments", "add", target, "hello", "--json"],
            ["comments", "add", target, "hello"],
            ["comments", "add", target, "hello", "--no-db", "--json"],
            ["update", target, "--title", "Changed", "--json"],
            ["close", target, "--json"],
        ])
        return ["@bundle", *cmd], _bundle(files)

    # 6. YAML 1.2 multiline scalars in `--agent-context @.beads/a.yaml`
    rows, data = _tracker(rng)
    target = rows[0]["id"]
    w1 = rng.choice(["hello", "first", "alpha", "step"])
    w2 = rng.choice(["world", "second", "beta", "done"])
    yml = rng.choice([
        f"a: {w1}\n  {w2}\n",
        f"a: {w1}\n\n  {w2}\n",
        f"a: {w1}\n\n\n  {w2}\n",
        f"a:\n  {w1}\n  {w2}\nb: 2\n",
        f"a: {w1}\n  {w2} # comment\n",
        f"a: {w1} # stops\n  {w2}\n",
        f"- {w1}\n  {w2}\n- third\n",
        f'a: "{w1}\n  {w2}"\n',
        f'a: "{w1}\\\n  {w2}"\n',
        f'a: "{w1}\n\n  {w2}"\n',
        f"a: '{w1}\n  {w2}'\n",
        f"a: '{w1}''s\n  {w2}'\n",
        f'a: "{w1}\n  {w2}\n',
    ])
    files = {
        ".beads/issues.jsonl": data.decode("utf-8"),
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/a.yaml": yml,
    }
    mode = rng.choice(["--json", "", "--no-db,--json"])
    extra = mode.split(",") if mode else []
    return ["@bundle", "update", target, "--agent-context", "@.beads/a.yaml", *extra], _bundle(files)
