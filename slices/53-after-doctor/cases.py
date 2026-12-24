# S74: Post-doctor and non-current-schema behavior of `config list`, `config get`, and `query list`
# (`afterdoc_`, slice 53-after-doctor, round 2).
import json as _s53_json
import sqlite3 as _s53_sqlite3
import tempfile as _s53_tempfile
import zlib as _s53_zlib

_S53_GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"


def _s53_db_bundle(kind, text=ONE, drop_ns=True, extra=None, drop_jsonl=False):
    files = _s53_json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = _S53_GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if extra:
        files.update(extra)
    return _s53_json.dumps(files)


def _s53_with_sql(kind, orders, text=ONE, drop_ns=True, extra=None):
    files = {}
    with _s53_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s53_sqlite3.connect(str(p / "beads.db"))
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
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s53_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files[".gitignore"] = _S53_GOOD_INNER
    files[".write.lock"] = "old:"
    if extra:
        files.update(extra)
    return bundle(**files)


_S53_NEWER_ONE = jsonl(issue("a-1", title="Newer", updated_at="2027-01-01T00:00:00Z"))
_S53_OLDER_A2 = jsonl(issue("a-1", title="A-1"), issue("a-2", title="Old", updated_at="2026-01-01T00:00:00Z"))
_S53_V18_IDBLANK = _s53_json.loads(stored("old_id_blank", None))
_S53_V18_IDBLANK[".beads/beads.db"] = _S53_V18_IDBLANK[".beads/beads.db"] + "|63=12"
_S53_V18_IDBLANK[".beads/.gitignore"] = _S53_GOOD_INNER
_S53_V18_IDBLANK[".beads/.write.lock"] = "old:"
_S53_V18_IDBLANK_BUNDLE = _s53_json.dumps(_S53_V18_IDBLANK)

_S53_SQ = _s53_json.dumps({
    "name": "mine",
    "created_at": "2026-09-21T14:13:20Z",
    "filters": {"status": ["open"]},
})
_S53_YAML_TRUE = "issue_prefix: zz\nsync:\n  auto_flush: true\n  auto_import: true\n"
_S53_EMPTY_ID_JSONL = '{"id":" ","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'

# ---- S74.1: `config list` and `config get` on stale schemas (versions 0, 12, 18)
case("afterdoc_cfg_v0_clean_json", _s53_db_bundle("version_0", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v0_clean_text", _s53_db_bundle("version_0", None), ["@bundle", "config", "list"])
case("afterdoc_cfg_v12_clean_json", _s53_db_bundle("version_12", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_clean_text", _s53_db_bundle("version_12", None), ["@bundle", "config", "list"])
case("afterdoc_cfg_v12_clean_q", _s53_db_bundle("version_12", None), ["@bundle", "config", "list", "-q"])
case("afterdoc_cfg_v12_dbkey_wiped_json", _s53_with_sql("version_12", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_obs_json", _s53_db_bundle("version_12", None), ["@bundle", "config", "list", "--no-auto-import", "--no-auto-flush", "--json"])
case("afterdoc_cfg_v18_clean_json", _s53_db_bundle("version_18", ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v18_clean_text", _s53_db_bundle("version_18", ONE), ["@bundle", "config", "list"])
case("afterdoc_cfg_v18_dbkey_wiped_json", _s53_with_sql("version_18", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE), ["@bundle", "config", "list", "--json"])

case("afterdoc_cfg_v12_dirty_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_dirty_text", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list"])
case("afterdoc_cfg_v12_dirty_proj_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--project", "--json"])
case("afterdoc_cfg_v12_dirty_user_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--user", "--json"])
case("afterdoc_cfg_v12_dirty_nodb_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--no-db", "--json"])
case("afterdoc_cfg_v12_dirty_path_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "path", "--json"])
case("afterdoc_cfg_v12_superseded_json", _s53_db_bundle("version_12_dirty", _S53_NEWER_ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_newer_json", _s53_db_bundle("old_changed", _S53_OLDER_A2), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_orphan_json", _s53_db_bundle("old_label_nobody", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_unreadable_row_json", _s53_db_bundle("old_date_broken", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_no_jsonl_json", _s53_db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_dup_jsonl_json", _s53_db_bundle("version_12", ONE + ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_empty_id_jsonl_json", _s53_db_bundle("version_12", _S53_EMPTY_ID_JSONL), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v12_id_blank_json", _s53_db_bundle("old_id_blank", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v18_dirty_json", _s53_db_bundle("version_18_dirty", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v18_audit_err_json", _S53_V18_IDBLANK_BUNDLE, ["@bundle", "config", "list", "--json"])
case("afterdoc_get_v12_dirty_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "get", "issue_prefix", "--json"])
case("afterdoc_get_v18_dirty_json", _s53_db_bundle("version_18_dirty", None), ["@bundle", "config", "get", "issue_prefix", "--json"])

# ---- S74.2: `config list` and `config get` on newer schema (v20), pending merge, and unreadable/malformed DBs
case("afterdoc_cfg_v20_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v20_text", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list"])
case("afterdoc_cfg_v20_q", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "-q"])
case("afterdoc_cfg_v20_nodb_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "--no-db", "--json"])
case("afterdoc_cfg_v20_proj_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "--project", "--json"])
case("afterdoc_cfg_v20_dbkey_json", _s53_with_sql("version_20", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v20_yaml_override_json", _s53_db_bundle("version_20", ONE, extra={".beads/config.yaml": _S53_YAML_TRUE}), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v20_yaml_override_text", _s53_db_bundle("version_20", ONE, extra={".beads/config.yaml": _S53_YAML_TRUE}), ["@bundle", "config", "list"])
case("afterdoc_get_v20_auto_flush_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "get", "sync.auto_flush", "--json"])
case("afterdoc_get_v20_auto_import_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "get", "sync.auto_import", "--json"])
case("afterdoc_get_v20_nodb_af_json", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "get", "sync.auto_flush", "--no-db", "--json"])

case("afterdoc_cfg_merge_json", _s53_db_bundle("merging", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_merge_text", _s53_db_bundle("merging", None), ["@bundle", "config", "list"])
case("afterdoc_cfg_merge_nodb_json", _s53_db_bundle("merging", None), ["@bundle", "config", "list", "--no-db", "--json"])
case("afterdoc_cfg_merge_dbkey_json", _s53_with_sql("merging", ["INSERT OR REPLACE INTO config (key, value) VALUES ('default_priority', '1')"], text=None), ["@bundle", "config", "list", "--json"])
case("afterdoc_get_merge_af_json", _s53_db_bundle("merging", None), ["@bundle", "config", "get", "sync.auto_flush", "--json"])

case("afterdoc_cfg_foreign_json", bundle(**{"beads.db": "not a sqlite file\n", "issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_corrupt_json", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_empty_db_json", bundle(**{"beads.db": "", "issues.jsonl": ONE}), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_mode000_db_json", _s53_db_bundle("clean", ONE, extra={".beads/beads.db": "mode:000:"}), ["@bundle", "config", "list", "--json"])
case("afterdoc_cfg_v0_malformed_json", _s53_db_bundle("version_0_schema_table_gone", ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_get_corrupt_af_json", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "config", "get", "sync.auto_flush", "--json"])

# ---- S74.3: `query list` across schema versions 0, 12, 18, 20, merging, and unreadable/malformed DBs
case("afterdoc_q_v0_json", _s53_db_bundle("version_0", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v0_text", _s53_db_bundle("version_0", None), ["@bundle", "query", "list"])
case("afterdoc_q_v0_q", _s53_db_bundle("version_0", None), ["@bundle", "query", "list", "-q"])
case("afterdoc_q_v12_json", _s53_db_bundle("version_12", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_text", _s53_db_bundle("version_12", None), ["@bundle", "query", "list"])
case("afterdoc_q_v12_sq_wiped_json", _s53_with_sql("version_12", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{_S53_SQ}')"], text=None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v18_json", _s53_db_bundle("version_18", ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v18_text", _s53_db_bundle("version_18", ONE), ["@bundle", "query", "list"])
case("afterdoc_q_v18_sq_wiped_json", _s53_with_sql("version_18", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{_S53_SQ}')"], text=ONE), ["@bundle", "query", "list", "--json"])

case("afterdoc_q_v12_dirty_json", _s53_db_bundle("version_12_dirty", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_superseded_json", _s53_db_bundle("version_12_dirty", _S53_NEWER_ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_newer_json", _s53_db_bundle("old_changed", _S53_OLDER_A2), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_orphan_json", _s53_db_bundle("old_label_nobody", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_unreadable_json", _s53_db_bundle("old_date_broken", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_no_jsonl_json", _s53_db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_dup_jsonl_json", _s53_db_bundle("version_12", ONE + ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v12_id_blank_json", _s53_db_bundle("old_id_blank", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v18_dirty_json", _s53_db_bundle("version_18_dirty", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v18_audit_err_json", _S53_V18_IDBLANK_BUNDLE, ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v18_no_jsonl_json", _s53_db_bundle("version_18", ONE, drop_jsonl=True), ["@bundle", "query", "list", "--json"])

case("afterdoc_q_v20_json", _s53_db_bundle("version_20", ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_v20_text", _s53_db_bundle("version_20", ONE), ["@bundle", "query", "list"])
case("afterdoc_q_v0_malformed_json", _s53_db_bundle("version_0_schema_table_gone", ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_foreign_json", bundle(**{"beads.db": "not a sqlite file\n", "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_corrupt_json", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_empty_db_json", bundle(**{"beads.db": "", "issues.jsonl": ONE}), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_merge_json", _s53_db_bundle("merging", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_merge_sq_json", _s53_with_sql("merging", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{_S53_SQ}')"], text=None), ["@bundle", "query", "list", "--json"])
case("afterdoc_q_merge_sq_text", _s53_with_sql("merging", [f"INSERT INTO config (key, value) VALUES ('saved_query:mine', '{_S53_SQ}')"], text=None), ["@bundle", "query", "list"])

# ---- S74.4: Post-doctor workspace artifacts (after doctor --repair, undo, migrate-schema heal/apply/recover/undo)
_S53_RUN_DIR = {".doctor/runs/20260921T141320Z__r1/actions.jsonl": ""}
_S53_MS_DIR = {
    ".beads/.br_recovery/schema-migrations/r1/applied.json": _s53_json.dumps({
        "schema_version": "br.doctor.schema_migration.applied.v1",
        "run_id": "r1",
        "database_path": "/other/.beads/beads.db",
    })
}
case("afterdoc_post_repair_v20_cfg", _s53_db_bundle("version_20", ONE, extra=_S53_RUN_DIR), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_repair_v18_q", _s53_db_bundle("version_18", ONE, extra=_S53_RUN_DIR), ["@bundle", "query", "list", "--json"])
case("afterdoc_post_undo_v20_cfg", _s53_db_bundle("version_20", ONE, extra=_S53_RUN_DIR), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_undo_v12_q", _s53_db_bundle("version_12", None, extra=_S53_RUN_DIR), ["@bundle", "query", "list", "--json"])
case("afterdoc_post_heal_dirty_cfg", _s53_db_bundle("version_12_dirty", None), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_heal_v0_q", _s53_db_bundle("version_0", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_post_apply_v20_cfg", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_apply_v18_q", _s53_db_bundle("version_18", ONE), ["@bundle", "query", "list", "--json"])
case("afterdoc_post_recover_v20_cfg", _s53_db_bundle("version_20", ONE), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_recover_v12_q", _s53_db_bundle("version_12", None), ["@bundle", "query", "list", "--json"])
case("afterdoc_post_msu_clean_cfg", _s53_db_bundle("clean", ONE, extra=_S53_MS_DIR), ["@bundle", "config", "list", "--json"])
case("afterdoc_post_msu_clean_q", _s53_db_bundle("clean", ONE, extra=_S53_MS_DIR), ["@bundle", "query", "list", "--json"])
