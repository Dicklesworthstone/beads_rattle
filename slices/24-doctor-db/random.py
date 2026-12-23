"""Random workspaces and commands for slice 24 (`doctor-db`: S43.1-S43.5)."""
import base64
import gzip
import hashlib
import importlib.util
import json
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATABASES = {}
for _kind, _files in json.loads((ROOT / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"

spec = importlib.util.spec_from_file_location("random_cases", ROOT / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

T = "2026-01-01T00:00:00Z"

STORED_V19 = [
    "clean", "settled", "dirty", "rich", "closed", "flush_needed", "unimported",
    "rich_waits_stale", "rich_waits_less", "merging", "merging_old", "lived", "twins", "nobody",
]
STORED_NON19 = ["version_18", "version_12", "version_20", "version_0"]

EXPLAIN_TARGETS = [
    "base_jsonl",
    "sync.merge_pending",
    "counts.db_vs_jsonl",
    "policy.workflow_statuses",
    "gitignore.beads_inner_present",
    "fm-configs-gitignore-leaking-beads",
    "db.exists",
    "db.export_hash_cache",
    "sync.metadata",
    "db.no_db_mode",
    "git.tracked_runtime_files",
    "db.recoverable_anomalies",
    "db.null_defaults",
    "sqlite.integrity_check",
    "audit.suspect_close_reasons",
    "schema.tables",
    "dirty_bitmap",
    "comments.orphans",
    "labels.orphans",
    "dependencies.orphans",
    "fm-state_files-sync-merge-pending",
    "fm-state_files-jsonl-row-count-mismatch",
    "fm-caches_indexes-blocked-cache-stale",
]

GIT_CANDIDATES = [
    ".beads/issues.jsonl",
    ".beads/config.yaml",
    ".beads/metadata.json",
    ".beads/beads.db",
    ".beads/beads.db-wal",
    ".beads/beads.db-shm",
    ".beads/beads.db-journal",
    ".beads/beads.db-wal-cert",
    ".beads/beads.db-fsqlite-ns-gate",
    ".beads/beads.db-fsqlite-ns-use",
    ".beads/beads.db.stale_1",
    ".beads/beads.db.rebuild_2",
    ".beads/.write.lock",
    ".beads/.br_recovery/snap.bak",
    ".beads/.br_history/h1.jsonl",
    ".beads/.br-wal-index-abc123/x",
    ".beads/sub/beads.db",
    "proj/.beads/beads.db",
    "README.md",
]


def _git_index(paths):
    uniq = sorted(set(paths))
    entries = bytearray()
    for p in uniq:
        pb = p.encode("utf-8")
        hdr = struct.pack(
            ">IIIIIIIIII20sH",
            0, 0, 0, 0, 0, 0, 0o100644, 0, 0, 0, b"\x00" * 20, min(len(pb), 0xFFF),
        )
        entry = hdr + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        entries += entry
    body = b"DIRC" + struct.pack(">II", 2, len(uniq)) + bytes(entries)
    return "hex:" + (body + hashlib.sha1(body).digest()).hex()


def _git_root(paths):
    return {
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
        ".git/objects/info/": "mode:755:",
        ".git/refs/heads/": "mode:755:",
        ".git/index": _git_index(paths),
    }


def _random_jsonl(rng):
    count = rng.randint(1, 5)
    rows = []
    for i in range(1, count + 1):
        st = rng.choice(["open", "open", "in_progress", "closed"])
        row = {
            "id": f"zz-{i}",
            "title": f"Item {i}",
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": rng.choice(["task", "bug", "feature"]),
            "created_at": T,
            "updated_at": T,
        }
        if st == "closed":
            row["closed_at"] = T
        rows.append(json.dumps(row, separators=(",", ":")))
    return "\n".join(rows) + "\n"


def _make_db_files(rng, allow_non19=True):
    pool = STORED_V19 + (STORED_NON19 if allow_non19 else [])
    kind = rng.choice(pool)
    entry = DATABASES[kind]
    files = {}
    for fname, content in entry.items():
        if fname == "issues.jsonl":
            files[".beads/issues.jsonl"] = content
        else:
            files[f".beads/{fname}"] = content
    if ".beads/config.yaml" not in files:
        files[".beads/config.yaml"] = "issue_prefix: zz\n"
    ns_mode = rng.choice(["drop", "drop", "drop", "keep", "incomplete"])
    if ns_mode == "drop":
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    elif ns_mode == "incomplete":
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
        files[".beads/beads.db-fsqlite-ns-gate"] = ""

    # JSONL variants
    jl_mode = rng.choice(["keep", "keep", "keep", "custom", "empty", "missing"])
    if jl_mode == "custom":
        files[".beads/issues.jsonl"] = _random_jsonl(rng)
    elif jl_mode == "empty":
        files[".beads/issues.jsonl"] = ""
    elif jl_mode == "missing":
        files.pop(".beads/issues.jsonl", None)

    gi_mode = rng.choice(["good", "good", "missing", "partial"])
    if gi_mode == "good":
        files[".beads/.gitignore"] = GOOD_INNER
    elif gi_mode == "partial":
        kept = [p for p in GOOD_INNER.splitlines() if rng.random() < 0.65]
        files[".beads/.gitignore"] = "\n".join(kept) + "\n"

    files[".beads/.write.lock"] = "old:"

    if rng.random() < 0.2:
        files[".beads/beads.base.jsonl"] = files.get(".beads/issues.jsonl", "")

    pol = rng.choice(["none", "none", "none", "strict_ok", "strict_warn", "nonstrict"])
    if pol == "strict_ok":
        files[".beads/policy.yaml"] = "workflow:\n  strict: true\n  statuses:\n    - open\n    - in_progress\n    - blocked\n    - deferred\n    - closed\n    - tombstone\n"
    elif pol == "strict_warn":
        files[".beads/policy.yaml"] = "workflow:\n  strict: true\n  statuses:\n    - closed\n"
    elif pol == "nonstrict":
        files[".beads/policy.yaml"] = "workflow:\n  strict: false\n  statuses:\n    - closed\n"

    if rng.random() < 0.12:
        files[".beads/.br_recovery/beads.db.bak"] = rng.choice(["old:abc", "abc"])

    return files


def _doctor_db_case(rng):
    files = _make_db_files(rng, allow_non19=True)
    args = ["@bundle"]
    if rng.random() < 0.12:
        args.append("@in=sub")
    args.append("doctor")
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.3:
        args.append("--quick")
    if rng.random() < 0.12:
        args.append("-q")
    return args, json.dumps(files).encode()


def _triage_case(rng):
    if rng.random() < 0.08:
        return ["@bundle", "doctor", "--robot-triage"], json.dumps({".beads": "not-a-dir"}).encode()
    no_db = rng.random() < 0.25
    if no_db:
        files = {
            ".beads/issues.jsonl": _random_jsonl(rng),
            ".beads/config.yaml": "issue_prefix: zz\n",
        }
        if rng.random() < 0.5:
            files[".beads/.gitignore"] = GOOD_INNER
    else:
        files = _make_db_files(rng, allow_non19=True)
    args = ["@bundle", "doctor", "--robot-triage"]
    if no_db:
        args.append("--no-db")
    if rng.random() < 0.2:
        args.append("--quick")
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.2:
        args.append("--json")
    return args, json.dumps(files).encode()


def _git_case(rng):
    no_db = rng.random() < 0.5
    if no_db:
        files = {
            ".beads/issues.jsonl": _random_jsonl(rng),
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/.gitignore": GOOD_INNER,
        }
    else:
        files = _make_db_files(rng, allow_non19=False)
    if rng.random() < 0.8:
        k = rng.randint(0, 6)
        picked = [rng.choice(GIT_CANDIDATES) for _ in range(k)]
        files.update(_git_root(picked))
    args = ["@bundle"]
    if rng.random() < 0.15:
        args.append("@in=sub")
    args += ["doctor", "--git-runtime-files"]
    if no_db:
        args.append("--no-db")
    if rng.random() < 0.6:
        args.append("--json")
    return args, json.dumps(files).encode()


def _explain_case(rng):
    no_db = rng.random() < 0.35
    if no_db:
        files = {
            ".beads/issues.jsonl": _random_jsonl(rng),
            ".beads/config.yaml": "issue_prefix: zz\n",
        }
        if rng.random() < 0.5:
            files[".beads/.gitignore"] = GOOD_INNER
    else:
        files = _make_db_files(rng, allow_non19=True)
    target = rng.choice(EXPLAIN_TARGETS)
    args = ["@bundle", "doctor"]
    if no_db:
        args.append("--no-db")
    args += ["explain", target]
    if rng.random() < 0.55:
        args.append("--json")
    return args, json.dumps(files).encode()


def _plan_case(rng):
    files = _make_db_files(rng, allow_non19=True)
    args = ["@bundle", "doctor", "migrate-schema", "plan"]
    if rng.random() < 0.65:
        args.append("--json")
    return args, json.dumps(files).encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.32:
        return _doctor_db_case(rng)
    if r < 0.50:
        return _triage_case(rng)
    if r < 0.66:
        return _git_case(rng)
    if r < 0.84:
        return _explain_case(rng)
    return _plan_case(rng)
