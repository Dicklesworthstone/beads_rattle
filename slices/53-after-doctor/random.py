"""Random workspaces and commands for slice 53-after-doctor (round 2)."""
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

ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
NEWER_ONE = '{"id":"a-1","title":"Newer","created_at":"2026-01-02T03:04:05Z","updated_at":"2027-01-01T00:00:00Z"}\n'
OLDER_A2 = (
    '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
    '{"id":"a-2","title":"Old","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-01T00:00:00Z"}\n'
)
EMPTY_ID_JSONL = '{"id":" ","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
SQ_MINE = json.dumps({"name": "mine", "created_at": "2026-09-21T14:13:20Z", "filters": {"status": ["open"]}})


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith(".beads/") or k.startswith(".doctor/") else f".beads/{k}"] = v
    return json.dumps(base).encode()


def _db_bundle(kind, text=ONE, drop_ns=True, extra=None, drop_jsonl=False):
    files = dict(DATABASES[kind])
    if text is not None:
        files["issues.jsonl"] = text
    if drop_ns:
        files.pop("beads.db-fsqlite-ns-gate", None)
        files.pop("beads.db-fsqlite-ns-use", None)
    files[".gitignore"] = GOOD_INNER
    files[".write.lock"] = "old:"
    if drop_jsonl:
        files.pop("issues.jsonl", None)
    if extra:
        files.update(extra)
    return _bundle(files)


def _with_sql(kind, orders, text=ONE, drop_ns=True):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            if drop_ns and name in ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    if text is not None:
        files["issues.jsonl"] = text
    files[".gitignore"] = GOOD_INNER
    files[".write.lock"] = "old:"
    return _bundle(files)


def _random_db_state(rng):
    kind = rng.choice([
        "clean", "version_0", "version_12", "version_18", "version_20", "merging",
        "version_12_dirty", "version_12_superseded", "old_changed_newer",
        "old_label_nobody", "old_date_broken", "old_id_blank",
        "version_12_no_jsonl", "version_12_dup_jsonl", "version_12_empty_id",
        "version_18_dirty", "version_18_audit_err", "version_0_malformed",
        "foreign", "corrupt", "empty_db", "mode000",
        "v12_dbkey", "v18_dbkey", "v20_dbkey", "merge_dbkey", "merge_sq",
    ])
    extra = {".doctor/runs/20260921T141320Z__r1/actions.jsonl": ""} if rng.random() < 0.25 else {}
    if rng.random() < 0.2 and kind in ("version_20", "merging", "clean"):
        extra["config.yaml"] = "issue_prefix: zz\nsync:\n  auto_flush: true\n  auto_import: true\n"

    if kind == "clean":
        return _db_bundle("clean", ONE, extra=extra)
    if kind == "version_0":
        return _db_bundle("version_0", None, extra=extra)
    if kind == "version_12":
        return _db_bundle("version_12", None, extra=extra)
    if kind == "version_18":
        return _db_bundle("version_18", ONE, extra=extra)
    if kind == "version_20":
        return _db_bundle("version_20", ONE, extra=extra)
    if kind == "merging":
        return _db_bundle("merging", None, extra=extra)
    if kind == "version_12_dirty":
        return _db_bundle("version_12_dirty", None, extra=extra)
    if kind == "version_12_superseded":
        return _db_bundle("version_12_dirty", NEWER_ONE, extra=extra)
    if kind == "old_changed_newer":
        return _db_bundle("old_changed", OLDER_A2, extra=extra)
    if kind == "old_label_nobody":
        return _db_bundle("old_label_nobody", None, extra=extra)
    if kind == "old_date_broken":
        return _db_bundle("old_date_broken", None, extra=extra)
    if kind == "old_id_blank":
        return _db_bundle("old_id_blank", None, extra=extra)
    if kind == "version_12_no_jsonl":
        return _db_bundle("version_12", None, drop_jsonl=True, extra=extra)
    if kind == "version_12_dup_jsonl":
        return _db_bundle("version_12", ONE + ONE, extra=extra)
    if kind == "version_12_empty_id":
        return _db_bundle("version_12", EMPTY_ID_JSONL, extra=extra)
    if kind == "version_18_dirty":
        return _db_bundle("version_18_dirty", None, extra=extra)
    if kind == "version_18_audit_err":
        raw = dict(DATABASES["old_id_blank"])
        raw["beads.db"] = raw["beads.db"] + "|63=12"
        raw[".gitignore"] = GOOD_INNER
        raw[".write.lock"] = "old:"
        return _bundle(raw)
    if kind == "version_0_malformed":
        return _db_bundle("version_0_schema_table_gone", ONE, extra=extra)
    if kind == "foreign":
        return _bundle({"beads.db": "not a sqlite file\n", "issues.jsonl": ONE, **extra})
    if kind == "corrupt":
        return _bundle({"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE, **extra})
    if kind == "empty_db":
        return _bundle({"beads.db": "", "issues.jsonl": ONE, **extra})
    if kind == "mode000":
        return _db_bundle("clean", ONE, extra={"beads.db": "mode:000:", **extra})
    if kind == "v12_dbkey":
        return _with_sql("version_12", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None)
    if kind == "v18_dbkey":
        return _with_sql("version_18", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE)
    if kind == "v20_dbkey":
        return _with_sql("version_20", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE)
    if kind == "merge_dbkey":
        return _with_sql("merging", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None)
    return _with_sql("merging", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{SQ_MINE}')"], text=None)


def case(rng, folder):
    data = _random_db_state(rng)
    r = rng.random()
    if r < 0.45:
        fmt = rng.choice([[], ["--json"], ["-q"]])
        scope = rng.choice([[], [], [], ["--project"], ["--user"]])
        nodb = ["--no-db"] if rng.random() < 0.2 else []
        obs = ["--no-auto-import", "--no-auto-flush"] if rng.random() < 0.1 else []
        return ["@bundle", "config", "list", *scope, *nodb, *obs, *fmt], data
    if r < 0.65:
        key = rng.choice(["issue_prefix", "sync.auto_flush", "sync.auto_import", "default_priority"])
        fmt = rng.choice([[], ["--json"], ["-q"]])
        nodb = ["--no-db"] if rng.random() < 0.2 else []
        return ["@bundle", "config", "get", key, *nodb, *fmt], data
    fmt = rng.choice([[], ["--json"], ["-q"]])
    nodb = ["--no-db"] if rng.random() < 0.1 else []
    return ["@bundle", "query", "list", *nodb, *fmt], data
