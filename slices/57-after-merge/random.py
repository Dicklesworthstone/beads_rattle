"""Random workspaces and commands for slice 57-after-merge (round 2)."""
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

OPEN_A1 = (
    '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
OPEN_A2 = (
    '{"id":"a-2","title":"A-2","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
OPEN_A3 = (
    '{"id":"a-3","title":"A-3","status":"open","priority":1,"issue_type":"bug",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
A1_CTX = (
    '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"agent_context":"{\\"workflow\\":\\"strict\\"}","compaction_level":0,"original_size":0}\n'
)


def _tomb_line(iid, actor="br", closed_at=None):
    obj = {
        "id": iid,
        "title": iid.upper(),
        "status": "tombstone",
        "priority": 2,
        "issue_type": "task",
        "created_at": "2026-01-02T03:04:05Z",
        "updated_at": "2026-09-21T14:13:20Z",
    }
    if closed_at is not None:
        obj["closed_at"] = closed_at
    obj["source_repo"] = "."
    obj["deleted_at"] = "2026-09-21T14:13:20Z"
    obj["deleted_by"] = actor
    obj["delete_reason"] = "merge deletion"
    obj["original_type"] = "task"
    obj["compaction_level"] = 0
    obj["original_size"] = 0
    return json.dumps(obj, separators=(",", ":")) + "\n"


def _row_hashes_json(text):
    pairs = {}
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        obj = json.loads(s)
        pairs[obj["id"]] = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return json.dumps(dict(sorted(pairs.items())), separators=(",", ":"))


def _make_bundle(orders, text, hash_text=None, base_text=None, drop_jsonl=False):
    files = {".beads/config.yaml": "issue_prefix: zz\n"}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        if hash_text is not None:
            h = hashlib.sha256(hash_text.encode("utf-8")).hexdigest()
            rh = _row_hashes_json(hash_text)
            for k, v in (
                ("jsonl_content_hash", h),
                ("jsonl_row_hashes", rh),
                ("jsonl_row_receipt_version", "1"),
                ("needs_flush", "false"),
                ("jsonl_unimported_source", "false"),
            ):
                db.execute("DELETE FROM metadata WHERE key = ?", (k,))
                db.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, v))
            db.execute("DELETE FROM dirty_issues")
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES["clean"].keys()):
            if name in ("beads.db-wal", "beads.db-shm", "beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            files[f".beads/{name}"] = "hex:" + (p / name).read_bytes().hex()
    if not drop_jsonl and text is not None:
        files[".beads/issues.jsonl"] = text
    if base_text is not None:
        files[".beads/beads.base.jsonl"] = base_text
    return json.dumps(files).encode("utf-8")


# Pre-build the fixed pool of post-merge and pre-merge DB states once per generator process
_STATES = {}


def _get_states():
    if _STATES:
        return _STATES
    t1_br = _tomb_line("a-1", "br")
    t1_alice = _tomb_line("a-1", "alice")
    t1_closed = _tomb_line("a-1", "br", closed_at="2026-09-21T14:13:20Z")
    t2_br = _tomb_line("a-2", "br")
    resurrect = (
        '{"id":"a-1","title":"Resurrected","status":"open","priority":2,"issue_type":"task",'
        '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-10-01T00:00:00Z","source_repo":".",'
        '"compaction_level":0,"original_size":0}\n'
    )
    _STATES["single_br"] = _make_bundle(
        [
            "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
            "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
            "original_type = 'task' WHERE id = 'a-1'",
        ],
        t1_br, hash_text=t1_br, base_text=t1_br,
    )
    _STATES["single_alice"] = _make_bundle(
        [
            "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
            "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'alice', delete_reason = 'merge deletion', "
            "original_type = 'task' WHERE id = 'a-1'",
        ],
        t1_alice, hash_text=t1_alice, base_text=t1_alice,
    )
    _STATES["partial"] = _make_bundle(
        [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
            "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
            "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
            "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
        ],
        OPEN_A1 + t2_br, hash_text=OPEN_A1 + t2_br, base_text=OPEN_A1 + t2_br,
    )
    _STATES["stale_add"] = _make_bundle(
        [
            "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
            "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
            "original_type = 'task' WHERE id = 'a-1'",
        ],
        t1_br + OPEN_A3, hash_text=t1_br, base_text=t1_br,
    )
    _STATES["stale_resurrect"] = _make_bundle(
        [
            "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
            "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
            "original_type = 'task' WHERE id = 'a-1'",
        ],
        resurrect, hash_text=t1_br, base_text=t1_br,
    )
    _STATES["mixed_tombs"] = _make_bundle(
        [
            "UPDATE issues SET status = 'tombstone', closed_at = '2026-09-21T14:13:20+00:00', "
            "updated_at = '2026-09-21T14:13:20+00:00', deleted_at = '2026-09-21T14:13:20+00:00', "
            "deleted_by = 'br', delete_reason = 'merge deletion', original_type = 'task' WHERE id = 'a-1'",
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
            "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
            "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
            "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
        ],
        t1_closed + t2_br, hash_text=t1_closed + t2_br, base_text=t1_closed + t2_br,
    )
    _STATES["wisp_tomb"] = _make_bundle(
        [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
            "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
            "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
            "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
            "source_repo, compaction_level, original_size, ephemeral) "
            "VALUES ('a-3', 'Wisp', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
            "'.', 0, 0, 1)",
        ],
        OPEN_A1 + t2_br, hash_text=OPEN_A1 + t2_br, base_text=OPEN_A1 + t2_br,
    )
    _STATES["pre_del_one"] = _make_bundle([], "", base_text=OPEN_A1)
    _STATES["pre_del_two"] = _make_bundle(
        [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
            "source_repo, compaction_level, original_size) "
            "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
            "'.', 0, 0)",
        ],
        "", base_text=OPEN_A1 + OPEN_A2,
    )
    _STATES["pre_del_ctx"] = _make_bundle(
        [
            "UPDATE issues SET agent_context = '{\"workflow\":\"strict\"}' WHERE id = 'a-1'",
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
            "source_repo, compaction_level, original_size) "
            "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
            "'.', 0, 0)",
        ],
        A1_CTX, base_text=A1_CTX + OPEN_A2,
    )
    _STATES["pre_del_miss"] = _make_bundle([], None, base_text=OPEN_A1, drop_jsonl=True)
    return _STATES


READ_STATES = ["single_br", "single_alice", "partial", "stale_add", "stale_resurrect", "mixed_tombs"]
MERGE_STATES = ["pre_del_one", "pre_del_two", "pre_del_ctx", "pre_del_miss"]


def case(rng, folder):
    states = _get_states()
    roll = rng.random()
    if roll < 0.2:
        st_name = rng.choice(MERGE_STATES)
        args = ["@bundle", "sync", "--merge", "--force-jsonl"]
        if rng.random() < 0.4:
            args += ["--actor", rng.choice(["alice", "bob"])]
        fmt = rng.choice(["--json", "", "-q"])
        if fmt:
            args.append(fmt)
        return args, states[st_name]

    if roll < 0.3:
        cmd = rng.choice([
            ["@bundle", "list", "--json"],
            ["@bundle", "list", "--json", "--all"],
            ["@bundle", "list", "--json", "--status", "tombstone"],
            ["@bundle", "show", "a-1", "--json"],
            ["@bundle", "show", "a-2", "--json"],
            ["@bundle", "--json", "ready"],
        ])
        return cmd, states["wisp_tomb"]

    if roll < 0.38:
        title = rng.choice(["Updated", "Changed", "Edited"])
        return ["@bundle", "update", "a-1", "--title", title, "--json"], states["partial"]

    st_name = rng.choice(READ_STATES)
    cmds = [
        ["@bundle", "list", "--json"],
        ["@bundle", "list", "--json", "--all"],
        ["@bundle", "list", "--json", "--status", "open"],
        ["@bundle", "list", "--json", "--status", "tombstone"],
        ["@bundle", "list", "--json", "--status", "tombstone", "--no-db"],
        ["@bundle", "list", "--json", "--no-auto-import"],
        ["@bundle", "list"],
        ["@bundle", "list", "--format", "csv"],
        ["@bundle", "list", "--json", "--limit", "5"],
        ["@bundle", "list", "--json", "--sort", "priority"],
        ["@bundle", "show", "a-1", "--json"],
        ["@bundle", "show", "a-1", "--json", "--no-db"],
        ["@bundle", "--json", "ready"],
        ["@bundle", "--json", "blocked"],
        ["@bundle", "search", "A-1", "--json"],
        ["@bundle", "stats", "--json"],
        ["@bundle", "count", "--json"],
        ["@bundle", "count", "--json", "--status", "tombstone"],
        ["@bundle", "stale", "--json"],
        ["@bundle", "dep", "cycles", "--json"],
        ["@bundle", "comments", "a-1", "--json"],
        ["@bundle", "query", "list", "--json"],
        ["@bundle", "sync", "--status", "--json"],
    ]
    if st_name in ("partial", "mixed_tombs"):
        cmds.extend([
            ["@bundle", "show", "a-2", "--json"],
            ["@bundle", "show", "a-1", "a-2", "--json"],
        ])
    return rng.choice(cmds), states[st_name]
