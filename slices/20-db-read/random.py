"""Random workspaces and commands for slice 20-db-read (reads, writes, and sync beside SQLite databases)."""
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

with open(ROOT / "legacy/databases/databases.json", "rb") as _f:
    _DBS = json.load(_f)

_DB_REFS = {}
for _k, _files in _DBS.items():
    _DB_REFS[_k] = {}
    for _fn, _raw in _files.items():
        _data = gzip.decompress(base64.b64decode(_raw[3:])) if isinstance(_raw, str) and _raw.startswith("gz:") else _raw.encode("utf-8")
        _DB_REFS[_k][_fn] = (f"stored:{_k}/{_fn}@{hashlib.sha256(_data).hexdigest()[:8]}", _data)

# Stored database bundles spanning every state answered by slice 20-db-read.
READ_DBS = [
    "clean", "settled", "unchecked", "dirty", "newer", "kept", "lived", "lived_agreed",
    "lived_dirty", "lived_passing", "passing", "passing_by_id", "merging", "merging_old",
    "prefixed_again", "rich_prefix", "prefixed_empty", "prefixed_unusable",
    "rich_waits", "rich_waits_first", "rich_waits_less", "rich_waits_more", "rich_waits_done",
    "rich_link", "rich_turned", "rich_turned_parents", "rich_label", "rich_policy", "rich_title",
    "version_18", "version_18_dirty", "version_0_dirty", "version_12_dirty",
    "old_untracked", "old_date_later", "old_closed_broken",
    "flush_needed", "bypassed_odd", "sequence", "numbered", "tomb", "lone", "hashed",
]

WRITE_DBS = [
    "clean", "settled", "unchecked", "dirty", "dirty_same_second", "newer", "kept",
    "lived_agreed", "lived_dirty", "lone", "flush_needed", "rich_hashes", "rich_hashes_gone",
    "rich_older", "rich_unsealed", "rich_label", "rich_policy", "rich_title", "rich_link",
    "rich_turned", "rich_turned_parents", "rich_waits", "rich_waits_first", "rich_waits_less",
    "rich_waits_more", "rich_waits_done", "bypassed_odd", "sequence", "numbered",
    "tomb", "tomb_hidden", "loose_older", "version_18", "prefixed_again", "rich_prefix",
]

SYNC_DBS = [
    "clean", "settled", "unchecked", "dirty", "merging", "merging_old",
    "passing", "lived_passing", "prefixed_again", "prefixed_empty", "prefixed_unusable",
    "rich_prefix", "version_18", "version_18_dirty", "version_0_dirty", "version_12_dirty",
    "old_untracked", "old_date_later",
]

T0 = "2026-01-02T03:04:05Z"
T1 = "2026-02-02T03:04:05Z"
T2 = "2026-05-05T06:07:08Z"


def _db_files(name):
    files = {".beads/config.yaml": "issue_prefix: zz\n"}
    for fname, (ref, _data) in _DB_REFS[name].items():
        if fname == "issues.jsonl":
            continue
        files[f".beads/{fname}"] = ref
    return files


def _base_jsonl(name):
    if "issues.jsonl" in _DB_REFS[name]:
        return _DB_REFS[name]["issues.jsonl"][1].decode("utf-8")
    return '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'


def _parse_rows(text):
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            rows.append(json.loads(s))
        except Exception:
            pass
    return rows


def _encode_rows(rows):
    return "".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in rows)


def _mutate_jsonl(rng, base_text, allow_drop_file=False, for_write=False):
    """Randomly keeps or mutates `.beads/issues.jsonl` relative to the stored database."""
    choice = rng.random()
    if choice < 0.45:
        return base_text
    if allow_drop_file and choice < 0.52:
        return None
    rows = _parse_rows(base_text)
    if not rows:
        return base_text
    action = rng.choice(["add_new", "update_later", "update_older", "reorder", "add_comment", "drop_one"])
    ids = {r.get("id") for r in rows if isinstance(r.get("id"), str)}
    if action == "add_new":
        new_id = f"a-{rng.randint(20, 99)}"
        if new_id not in ids:
            rows.append({
                "id": new_id,
                "title": f"Added {new_id}",
                "status": rng.choice(["open", "open", "in_progress", "closed"]),
                "priority": rng.randint(0, 4),
                "issue_type": rng.choice(["task", "bug", "feature"]),
                "created_at": T0,
                "updated_at": T2,
            })
    elif action == "update_later":
        idx = rng.randrange(len(rows))
        row = dict(rows[idx])
        if row.get("status") != "tombstone":
            row["title"] = f"Later {rng.randint(1, 99)}"
            row["updated_at"] = T2
            rows[idx] = row
    elif action == "update_older":
        idx = rng.randrange(len(rows))
        row = dict(rows[idx])
        row["title"] = f"Older {rng.randint(1, 99)}"
        row["updated_at"] = T0
        rows[idx] = row
    elif action == "reorder" and len(rows) >= 2:
        rng.shuffle(rows)
    elif action == "add_comment":
        idx = rng.randrange(len(rows))
        row = dict(rows[idx])
        if row.get("status") != "tombstone":
            coms = list(row.get("comments") or [])
            coms.append({
                "id": rng.randint(50, 90),
                "issue_id": row["id"],
                "author": "bob",
                "text": f"note {rng.randint(1, 50)}",
                "created_at": T1,
            })
            row["comments"] = coms
            row["updated_at"] = T2
            rows[idx] = row
    elif action == "drop_one" and len(rows) >= 2 and not for_write:
        rows.pop(rng.randrange(len(rows)))
    return _encode_rows(rows)


def _read_case(rng):
    if rng.random() < 0.06:
        # 0-byte beads.db
        files = {
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/beads.db": "",
            ".beads/issues.jsonl": '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n',
        }
        cmd = rng.choice([["list", "--json"], ["--json", "ready"], ["--json", "blocked"]])
        if rng.random() < 0.3:
            cmd.append(rng.choice(["--no-auto-import", "--allow-stale"]))
        return ["@bundle", *cmd], json.dumps(files).encode()

    db_name = rng.choice(READ_DBS)
    files = _db_files(db_name)
    if db_name in ("prefixed_again", "rich_prefix", "prefixed_empty", "prefixed_unusable", "prefixed_short"):
        files[".beads/config.yaml"] = ""
    base = _base_jsonl(db_name)
    # Keep aged/old/passing schemas predictable when mutating, and allow full mutations on v19 DBs
    if db_name.startswith(("old_", "version_")) or db_name in ("passing", "passing_by_id"):
        jl = base if rng.random() < 0.7 else _mutate_jsonl(rng, base)
    else:
        jl = _mutate_jsonl(rng, base, allow_drop_file=(db_name in ("clean", "settled", "dirty", "lived", "lived_agreed")))
    if jl is not None:
        files[".beads/issues.jsonl"] = jl

    rows = _parse_rows(jl) if jl else []
    ids = [r["id"] for r in rows if isinstance(r.get("id"), str)] or ["a-1"]

    # Avoid non-JSON/blocked on passing/ephemeral DBs (documented in DISCREPANCIES.md)
    is_passing = db_name in ("passing", "passing_by_id", "lived_passing")
    choices = ["list", "ready", "show", "comments"] if is_passing else ["list", "ready", "blocked", "show", "comments"]
    kind = rng.choice(choices)
    # Note: put --json BEFORE ready/blocked so legacy/oracle.py does not inject --no-db!
    if kind == "list":
        cmd = ["list", "--json"]
        if rng.random() < 0.5:
            cmd.append("--all")
        if rng.random() < 0.25:
            cmd += ["--limit", str(rng.choice([0, 1, 2, 5]))]
    elif kind == "ready":
        cmd = ["--json", "ready"]
        if rng.random() < 0.3:
            cmd += ["--sort", rng.choice(["hybrid", "priority", "oldest"])]
    elif kind == "blocked":
        cmd = ["--json", "blocked"]
    elif kind == "show":
        target = rng.choice(ids)
        cmd = ["show", target, "--json"]
    else:
        target = rng.choice(ids)
        cmd = ["comments", target, "--json"]

    if rng.random() < 0.2 and db_name not in ("version_18", "version_18_dirty", "version_0_dirty", "version_12_dirty") and not db_name.startswith("old_"):
        cmd.append(rng.choice(["--no-auto-import", "--allow-stale"]))
    return ["@bundle", *cmd], json.dumps(files).encode()


def _write_case(rng):
    db_name = rng.choice(WRITE_DBS)
    files = _db_files(db_name)
    if db_name in ("prefixed_again", "rich_prefix", "prefixed_short"):
        files[".beads/config.yaml"] = ""
    base = _base_jsonl(db_name)
    # Keep aged/special DBs on their base JSONL more often; mutate freely on lived/clean/dirty/settled
    if db_name in ("version_18", "prefixed_again", "rich_prefix", "prefixed_short", "bypassed_odd", "loose_older", "flush_needed", "numbered", "sequence"):
        jl = base
    else:
        jl = _mutate_jsonl(rng, base, allow_drop_file=(db_name in ("settled", "clean")), for_write=True)
    if jl is not None:
        files[".beads/issues.jsonl"] = jl

    rows = _parse_rows(jl) if jl else _parse_rows(base)
    non_tomb = [r["id"] for r in rows if isinstance(r.get("id"), str) and r.get("status") != "tombstone"] or ["a-1"]
    open_ids = [r["id"] for r in rows if isinstance(r.get("id"), str) and r.get("status", "open") in ("open", "in_progress", "blocked", "deferred")] or non_tomb
    closed_ids = [r["id"] for r in rows if isinstance(r.get("id"), str) and r.get("status") == "closed"]

    op = rng.choice(["add", "add", "update", "close", "create", "link", "unlink", "reopen"])
    use_json = rng.random() < 0.75
    jflag = ["--json"] if use_json else []
    extra = []
    if rng.random() < 0.2 and jl is not None and db_name not in ("version_18", "prefixed_again", "rich_prefix", "prefixed_short"):
        extra.append(rng.choice(["--no-auto-import", "--allow-stale"]))

    if op == "add":
        target = rng.choice(non_tomb)
        cmd = ["comments", "add", target, rng.choice(["hi", "note from test", "check"]), *jflag, *extra]
    elif op == "update":
        target = rng.choice(non_tomb)
        upd = rng.choice([
            ["--title", f"Updated {rng.randint(1, 50)}"],
            ["--priority", str(rng.randint(0, 4))],
            ["--status", "in_progress"],
            ["--add-label", rng.choice(["x", "y", "urgent"])],
        ])
        cmd = ["update", target, *upd, *jflag, *extra]
    elif op == "close":
        target = rng.choice(open_ids)
        flags = []
        if rng.random() < 0.55:
            flags.append("--force")
        if rng.random() < 0.45:
            flags.append("--suggest-next")
        cmd = ["close", target, *flags, *jflag, *extra]
    elif op == "create":
        cmd = ["create", f"New item {rng.randint(1, 99)}", *jflag, *extra]
        if rng.random() < 0.35 and non_tomb:
            cmd += ["--parent", rng.choice(non_tomb)]
    elif op == "link":
        if len(non_tomb) >= 2:
            a, b = rng.sample(non_tomb, 2)
            kind = rng.choice(["blocks", "related", "parent-child"])
            cmd = ["dep", "add", a, b, "-t", kind, *jflag, *extra]
        else:
            cmd = ["comments", "add", non_tomb[0], "fallback", *jflag, *extra]
    elif op == "unlink":
        if len(non_tomb) >= 2:
            a, b = rng.sample(non_tomb, 2)
            cmd = ["dep", "remove", a, b, *jflag, *extra]
        else:
            cmd = ["comments", "add", non_tomb[0], "fallback", *jflag, *extra]
    else:
        target = rng.choice(closed_ids) if closed_ids else rng.choice(non_tomb)
        cmd = ["reopen", target, *jflag, *extra]

    return ["@bundle", *cmd], json.dumps(files).encode()


def _sync_case(rng):
    if rng.random() < 0.12:
        files = {
            ".beads/config.yaml": "issue_prefix: zz\n",
            ".beads/beads.db": "",
            ".beads/issues.jsonl": '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n',
        }
        return ["@bundle", "sync", "--status", "--json"], json.dumps(files).encode()

    db_name = rng.choice(SYNC_DBS)
    files = _db_files(db_name)
    if db_name in ("prefixed_again", "rich_prefix", "prefixed_empty", "prefixed_unusable"):
        files[".beads/config.yaml"] = ""
    files[".beads/issues.jsonl"] = _base_jsonl(db_name)

    mode = rng.choice(["status_json", "status_text", "reconcile", "flush"])
    if mode == "status_json":
        cmd = ["sync", "--status", "--json"]
    elif mode == "status_text":
        cmd = ["sync", "--status"]
    elif mode == "reconcile":
        cmd = ["sync", "--reconcile", "--dry-run"]
    else:
        # sync --flush-only (no-op / settled / aged / unchecked / passing)
        if db_name in ("dirty", "merging", "merging_old", "version_18_dirty", "version_0_dirty", "version_12_dirty", "old_untracked", "old_date_later"):
            cmd = ["sync", "--status", "--json"]
        else:
            cmd = ["sync", "--flush-only", "--json"] if rng.random() < 0.5 else ["sync", "--flush-only"]
    return ["@bundle", *cmd], json.dumps(files).encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.40:
        return _read_case(rng)
    if r < 0.80:
        return _write_case(rng)
    return _sync_case(rng)
