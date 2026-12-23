"""Random workspaces and commands for slice 15 (`doctor`, `doctor health`, `doctor ls`)."""
import base64
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

T = "2026-01-01T00:00:00Z"


def _sqlite_hdr(version):
    buf = bytearray(100)
    buf[:16] = b"SQLite format 3\x00"
    buf[60:64] = version.to_bytes(4, "big")
    return "base64:" + base64.b64encode(bytes(buf)).decode()


def _random_issues(rng):
    count = rng.randint(1, 8)
    names = [f"a-{i}" for i in range(1, count + 1)]
    rows = []
    for name in names:
        st = rng.choice(["open", "open", "open", "in_progress", "blocked", "deferred", "closed", "tombstone", "pinned"])
        kind = rng.choice(["task", "task", "bug", "feature", "epic"])
        it = {
            "id": name,
            "title": f"Issue {name}",
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": kind,
            "created_at": T,
            "updated_at": T,
        }
        if st in ("closed", "tombstone"):
            it["closed_at"] = T
        if rng.random() < 0.15:
            it["pinned"] = True
        if rng.random() < 0.12:
            it["is_template"] = True
        if rng.random() < 0.12:
            it["ephemeral"] = True
        if rng.random() < 0.15:
            it["defer_until"] = rng.choice(["2026-01-02T00:00:00Z", "2099-01-01T00:00:00Z"])
        if rng.random() < 0.5:
            deps = []
            for _ in range(rng.randint(1, 2)):
                target = rng.choice(names + ["missing-99", "external:proj:1"])
                if target != name:
                    deps.append({
                        "issue_id": name,
                        "depends_on_id": target,
                        "type": rng.choice(["blocks", "blocks", "parent-child", "conditional-blocks", "waits-for", "related"]),
                        "created_at": T,
                    })
            if deps:
                it["dependencies"] = deps
        rows.append(it)
    if rng.random() < 0.12 and len(rows) >= 2:
        dup = dict(rows[0])
        dup["title"] = "DUP"
        rows.append(dup)
    sep = "\r\n" if rng.random() < 0.1 else "\n"
    text = sep.join(json.dumps(r, separators=(",", ":")) for r in rows)
    if rng.random() < 0.85:
        text += sep
    if rng.random() < 0.08:
        text = "\ufeff" + text
    elif rng.random() < 0.08:
        text = "<<<<<<< HEAD\n" + text + "=======\n>>>>>>> main\n"
    return text


def _health_case(rng):
    if rng.random() < 0.15:
        files = {".beads": "not-a-dir"}
    else:
        files = {}
        db_choice = rng.choice(["none", "v19", "v18", "v20", "v0", "junk", "short"])
        if db_choice == "v19":
            files[".beads/beads.db"] = _sqlite_hdr(19)
        elif db_choice == "v18":
            files[".beads/beads.db"] = _sqlite_hdr(18)
        elif db_choice == "v20":
            files[".beads/beads.db"] = _sqlite_hdr(20)
        elif db_choice == "v0":
            files[".beads/beads.db"] = _sqlite_hdr(0)
        elif db_choice == "junk":
            files[".beads/beads.db"] = "not a db"
        elif db_choice == "short":
            files[".beads/beads.db"] = "SQLite format 3\x00tiny"
        jl = rng.choice(["issues", "beads", "none"])
        if jl == "issues":
            files[".beads/issues.jsonl"] = ""
        elif jl == "beads":
            files[".beads/beads.jsonl"] = ""
        if rng.random() < 0.2:
            files[".beads/" + rng.choice(["MERGE_1", "a.bad_2", "b.rej"])] = "x"
        if rng.random() < 0.25:
            files[".beads/.write.lock"] = ""
        if rng.random() < 0.25:
            files[".beads/.sync.lock"] = ""
    args = ["@bundle"]
    if ".beads" not in files and rng.random() < 0.2:
        args.append("@in=sub")
    args += ["doctor", "health"]
    if rng.random() < 0.15:
        args.append("-q")
    return args, json.dumps(files).encode()


def _ls_case(rng):
    files = {".beads": "not-a-dir"} if rng.random() < 0.1 else {".beads/issues.jsonl": ""}
    use_env = rng.random() < 0.25
    prefix = "customruns/runs" if use_env else ".doctor/runs"
    n_runs = rng.choice([0, 0, 1, 2, 3, 4])
    for i in range(n_runs):
        ts = f"20260921T1{rng.randint(0, 9)}0{i}00Z"
        rid = f"{ts}__r{i}" if rng.random() < 0.8 else f"plain{i}"
        base = f"{prefix}/{rid}"
        if rng.random() < 0.7:
            lines = rng.randint(0, 5)
            body = "\n".join("{}" for _ in range(lines)) + ("\n" if lines and rng.random() < 0.7 else "")
            files[f"{base}/actions.jsonl"] = body
        rep_kind = rng.choice(["ok", "neg", "none", "bad", "empty"])
        if rep_kind == "ok":
            files[f"{base}/report.json"] = json.dumps({"exit_code": rng.choice([0, 1, 5, 66])})
        elif rep_kind == "neg":
            files[f"{base}/report.json"] = json.dumps({"exit_code": rng.choice([-1, -7])})
        elif rep_kind == "bad":
            files[f"{base}/report.json"] = "not-json"
        elif rep_kind == "empty":
            files[f"{base}/report.json"] = ""
        if f"{base}/actions.jsonl" not in files and f"{base}/report.json" not in files:
            files[f"{base}/actions.jsonl"] = ""
    if n_runs > 0 and rng.random() < 0.2:
        files[f"{prefix}/stray_file"] = "x"
    args = ["@bundle"]
    if use_env:
        args.append("@BR_DOCTOR_RUNS_DIR=customruns")
    if ".beads" not in files and rng.random() < 0.15:
        args.append("@in=sub")
    args += ["doctor", "ls"]
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.15:
        args.append("-q")
    return args, json.dumps(files).encode()


def _doctor_case(rng):
    if rng.random() < 0.08:
        args = ["@bundle", "doctor"]
        if rng.random() < 0.5:
            args.append("--json")
        if rng.random() < 0.3:
            args.append("-q")
        return args, json.dumps({".beads": "not-a-dir"}).encode()

    no_db = rng.random() < 0.75
    files = {}
    if rng.random() < 0.9:
        jl_mode = "mode:666:" if rng.random() < 0.1 else ("mode:444:" if rng.random() < 0.08 else "")
        files[".beads/issues.jsonl"] = jl_mode + _random_issues(rng)

    gi_kind = rng.choice(["good", "good", "good", "missing", "partial", "symlink"])
    if gi_kind == "good":
        files[".beads/.gitignore"] = GOOD_INNER
    elif gi_kind == "partial":
        kept = [p for p in GOOD_INNER.splitlines() if rng.random() < 0.6]
        files[".beads/.gitignore"] = "\n".join(kept) + "\n"
    elif gi_kind == "symlink":
        files[".beads/.gitignore"] = "link:config.yaml"

    if rng.random() < 0.35:
        root_gi = rng.choice(["target/\n", ".beads/\n", "/.beads/*\n", "mode:444:target/\n"])
        files[".gitignore"] = root_gi

    cfg_kind = rng.choice(["basic", "basic", "missing", "empty", "unknown", "secrets644", "secrets600"])
    if cfg_kind == "basic":
        files[".beads/config.yaml"] = "issue_prefix: zz\n"
    elif cfg_kind == "empty":
        files[".beads/config.yaml"] = ""
    elif cfg_kind == "unknown":
        files[".beads/config.yaml"] = "issue_prefix: zz\nid.prefix: foo\ndefaults.priority: 1\n"
    elif cfg_kind == "secrets644":
        files[".beads/config.yaml"] = "mode:644:issue_prefix: zz\napi_key: secret123\n"
    elif cfg_kind == "secrets600":
        files[".beads/config.yaml"] = "mode:600:issue_prefix: zz\napi_key: secret123\n"

    if rng.random() < 0.15:
        files[".beads/policy.yaml"] = rng.choice(["allow_bypass: false\n", "bogus_key: true\n"])

    if rng.random() < 0.2:
        files[".beads/metadata.json"] = rng.choice([
            '{"jsonl_export":"issues.jsonl"}',
            '{"database":"missing.db","jsonl_export":"issues.jsonl"}',
            "",
            "[1,2]",
        ])

    if rng.random() < 0.15:
        if rng.random() < 0.5:
            files["other/.beads/issues.jsonl"] = ""
            files[".beads/routes.jsonl"] = '{"prefix":"ot-","path":"other"}\n'
        else:
            files[".beads/routes.jsonl"] = '{"prefix":"ot-","path":"missing_proj"}\n'

    if rng.random() < 0.12:
        files[".beads/foo.left.jsonl"] = rng.choice(["{}\n", "<<<<<<< HEAD\n"])
    if rng.random() < 0.12:
        files[".beads/beads.base.jsonl"] = rng.choice(["link:issues.jsonl", "old:{}\n"])
    if rng.random() < 0.12:
        files[".beads/stale.tmp"] = "old:x"
    if rng.random() < 0.15:
        files[".beads/.write.lock"] = rng.choice(["old:", "mode:444:old:", "link:issues.jsonl"])
    if rng.random() < 0.12:
        ver = rng.choice(["0.7.6", "0.8.0", "0.6.0"])
        files["Cargo.toml"] = f'[package]\nname = "beads_rust"\nversion = "{ver}"\n'
    if rng.random() < 0.1:
        files[".doctor/"] = "mode:555:"

    if not no_db:
        # Ensure .write.lock exists as old: so lock acquisition is deterministic, or test sidecars/recovery
        if ".beads/.write.lock" not in files:
            files[".beads/.write.lock"] = "old:"
        if files.get(".beads/.write.lock") == "link:issues.jsonl" or files.get(".beads/.write.lock") == "mode:444:old:":
            no_db = True
        if not no_db and rng.random() < 0.25:
            files[".beads/.br_recovery/beads.db.bak"] = rng.choice(["old:abc", "abc"])
        if not no_db and rng.random() < 0.2:
            files[".beads/beads.db-shm"] = "x"
        if not no_db and rng.random() < 0.2:
            files[".beads/beads.db.rebuild_1"] = "hi"
        if not no_db and rng.random() < 0.15:
            files[".beads/recovery_manual/x.txt"] = "hello"

    args = ["@bundle"]
    if rng.random() < 0.12:
        args.append("@in=sub")
    args.append("doctor")
    if no_db:
        args.append("--no-db")
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.25:
        args.append("--quick")
    if rng.random() < 0.15:
        args.append("-q")
    if rng.random() < 0.1:
        args.append("--dry-run")
    return args, json.dumps(files).encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.25:
        return _health_case(rng)
    if r < 0.5:
        return _ls_case(rng)
    return _doctor_case(rng)
