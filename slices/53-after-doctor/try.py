import json
import sqlite3
import tempfile

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

def db_bundle(kind, text=ONE, drop_ns=True, extra=None, drop_jsonl=False):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if extra:
        files.update(extra)
    return json.dumps(files)

def with_sql(kind, orders, text=ONE, drop_ns=True, extra=None):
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
    if extra:
        files.update(extra)
    return bundle(**files)

SQ = json.dumps({"name": "mine", "created_at": "2026-09-21T14:13:20Z", "filters": {"status": ["open"]}})

# 1. Custom DB config key on v12, v18, v20, merging
case("p2_cfg_v12_dbkey", with_sql("version_12", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None), ["@bundle", "config", "list", "--json"])
case("p2_cfg_v18_dbkey", with_sql("version_18", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE), ["@bundle", "config", "list", "--json"])
case("p2_cfg_v20_dbkey", with_sql("version_20", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE), ["@bundle", "config", "list", "--json"])
case("p2_cfg_merge_dbkey", with_sql("merging", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None), ["@bundle", "config", "list", "--json"])

# 2. Project YAML has sync.auto_flush: true on v20 -> does CLI forced override win?
case("p2_cfg_v20_yaml_true", db_bundle("version_20", ONE, extra={".beads/config.yaml": "issue_prefix: zz\nsync:\n  auto_flush: true\n  auto_import: true\n"}), ["@bundle", "config", "list", "--json"])
case("p2_cfg_v20_yaml_true_text", db_bundle("version_20", ONE, extra={".beads/config.yaml": "issue_prefix: zz\nsync:\n  auto_flush: true\n  auto_import: true\n"}), ["@bundle", "config", "list"])

# 3. config get on dirty v12, v20, merging, corrupt
case("p2_get_v12_dirty", db_bundle("version_12_dirty", None), ["@bundle", "config", "get", "issue_prefix", "--json"])
case("p2_get_v20_ai", db_bundle("version_20", ONE), ["@bundle", "config", "get", "sync.auto_import", "--json"])
case("p2_get_merge_af", db_bundle("merging", None), ["@bundle", "config", "get", "sync.auto_flush", "--json"])
case("p2_get_corrupt_af", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "config", "get", "sync.auto_flush", "--json"])
case("p2_get_v20_nodb_af", db_bundle("version_20", ONE), ["@bundle", "config", "get", "sync.auto_flush", "--no-db", "--json"])

# 4. config list on unreadable/mode000 DB, symlink DB, empty 0-byte DB, missing DB
case("p2_cfg_empty_db", bundle(**{"beads.db": "", "issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("p2_cfg_no_db_file", bundle(**{"issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("p2_cfg_mode000_db", db_bundle("clean", ONE, extra={".beads/beads.db": "mode:000:"}), ["@bundle", "config", "list", "--json"])
case("p2_cfg_v12_user", db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--user", "--json"])
case("p2_cfg_v12_path", db_bundle("version_12_dirty", None), ["@bundle", "config", "path", "--json"])

# 5. query list on v0_notbl, foreign, corrupt, empty_db, merging WITH saved query, clean WITH saved query
case("p2_q_v0_notbl", db_bundle("version_0_schema_table_gone", ONE), ["@bundle", "query", "list", "--json"])
case("p2_q_foreign", bundle(**{"beads.db": "not a sqlite file\n", "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("p2_q_corrupt", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("p2_q_empty_db", bundle(**{"beads.db": "", "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("p2_q_merge_sq", with_sql("merging", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{SQ}')"], text=None), ["@bundle", "query", "list", "--json"])
case("p2_q_v0_text", db_bundle("version_0", None), ["@bundle", "query", "list"])
case("p2_q_v12_text", db_bundle("version_12", None), ["@bundle", "query", "list"])
case("p2_q_v18_text", db_bundle("version_18", ONE), ["@bundle", "query", "list"])
case("p2_q_v12_orphan", db_bundle("old_label_nobody", None), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_unr", db_bundle("old_date_broken", None), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_nojl", db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_dupjl", db_bundle("version_12", ONE + ONE), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_idblk", db_bundle("old_id_blank", None), ["@bundle", "query", "list", "--json"])
case("p2_q_v18_auderr", db_bundle("old_id_blank", None, extra={".beads/beads.db": json.loads(stored("old_id_blank", None))[".beads/beads.db"] + "|63=12"}), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_sup", db_bundle("version_12_dirty", jsonl(issue("a-1", title="Newer", updated_at="2027-01-01T00:00:00Z"))), ["@bundle", "query", "list", "--json"])
case("p2_q_v12_newer", db_bundle("old_changed", jsonl(issue("a-1", title="A-1"), issue("a-2", title="Old", updated_at="2026-01-01T00:00:00Z"))), ["@bundle", "query", "list", "--json"])
