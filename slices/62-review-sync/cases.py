# S82: Review of `sync` in all its modes (slices 12-import, 39-sync-rest, S15, 23-db-write).
# Every modified database uses `zhex:` (zlib level 9 then hex), never `hex:`.
import hashlib as _s62_hashlib
import sqlite3 as _s62_sqlite3
import tempfile as _s62_tempfile
import zlib as _s62_zlib


def _s62_zhex(raw):
    return "zhex:" + _s62_zlib.compress(raw, 9).hex()


def _s62_jsonl_hash(text):
    h = _s62_hashlib.sha256()
    for line in text.encode("utf-8").splitlines():
        s = line.strip()
        if s:
            h.update(s + b"\n")
    return h.hexdigest()


def _s62_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle from stored DB `base_kind` after running SQL `orders` (DB stored as `zhex:`).
    Tuple orders `("meta", k, v)` / `("del_meta", k)` / `("dirty", id, ts)` update via rowid scan to avoid duplicate
    rows against fsqlite's autoindex layout."""
    files = {}
    with _s62_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s62_sqlite3.connect(str(p / "beads.db"))
        for order in orders:
            if isinstance(order, tuple):
                kind = order[0]
                if kind == "meta":
                    _, k, v = order
                    rows = db.execute("SELECT rowid FROM metadata WHERE key || '' = ?", (k,)).fetchall()
                    if rows:
                        db.execute("UPDATE metadata SET value = ? WHERE rowid = ?", (v, rows[0][0]))
                        for extra in rows[1:]:
                            db.execute("DELETE FROM metadata WHERE rowid = ?", (extra[0],))
                    else:
                        db.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, v))
                elif kind == "del_meta":
                    _, k = order
                    for (rid,) in db.execute("SELECT rowid FROM metadata WHERE key || '' = ?", (k,)).fetchall():
                        db.execute("DELETE FROM metadata WHERE rowid = ?", (rid,))
                elif kind == "dirty":
                    _, iid, ts = order
                    rows = db.execute("SELECT rowid FROM dirty_issues WHERE issue_id || '' = ?", (iid,)).fetchall()
                    if rows:
                        db.execute("UPDATE dirty_issues SET marked_at = ? WHERE rowid = ?", (ts, rows[0][0]))
                    else:
                        db.execute("INSERT INTO dirty_issues (issue_id, marked_at) VALUES (?, ?)", (iid, ts))
            else:
                db.execute(order)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            if name == "beads.db":
                files[name] = _s62_zhex((p / name).read_bytes())
            else:
                files[name] = DATABASES[base_kind][name]
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


def _s62_custom_meta(base_kind, orders=(), text=None, db_name="custom.db", jsonl_name="custom.jsonl", **more):
    """Build a @bundle with metadata.json pointing to custom database and jsonl_export names."""
    files = {}
    with _s62_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        if orders:
            db = _s62_sqlite3.connect(str(p / "beads.db"))
            for sql in orders:
                db.execute(sql)
            db.commit()
            db.execute("pragma wal_checkpoint(truncate)")
            db.close()
            files[db_name] = _s62_zhex((p / "beads.db").read_bytes())
        else:
            files[db_name] = DATABASES[base_kind]["beads.db"]
    if text is not None:
        files[jsonl_name] = text
    files["metadata.json"] = json.dumps({"database": db_name, "jsonl_export": jsonl_name}, separators=(",", ":"))
    files.update(more)
    return bundle(**files)


def _s62_canon(id_, **more):
    fields = {
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }
    fields.update(more)
    return issue(id_, **fields)


_S62_T0 = "2026-01-01T00:00:00Z"
_S62_T1 = T
_S62_T2 = "2026-02-01T00:00:00Z"
_S62_T3 = "2026-03-01T00:00:00Z"
_S62_T4 = "2026-04-01T00:00:00Z"
_S62_T5 = "2026-05-01T00:00:00Z"
_S62_OLD_DEL = "2026-01-10T00:00:00Z"
_S62_REC_DEL = "2026-09-15T00:00:00Z"
_S62_SHA = "a" * 64
_S62_NO_BEADS = json.dumps({".beads": "not-a-dir"})
_S62_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_S62_BASE_A1 = jsonl(_s62_canon("a-1", title="A-1", updated_at=_S62_T1))
_S62_BASE_A1_OLD = jsonl(_s62_canon("a-1", title="Base", updated_at=_S62_T0))
_S62_TWO_CANON = jsonl(_s62_canon("a-1", title="A-1"), _s62_canon("a-2", title="A-2"))

_S62_FLUSH = ["sync", "--flush-only"]
_S62_IMPORT = ["sync", "--import-only"]
_S62_RECON = ["sync", "--reconcile"]
_S62_DRY = ["sync", "--reconcile", "--dry-run"]
_S62_MERGE = ["sync", "--merge"]
_S62_STATUS = ["sync", "--status"]
_S62_WITNESS = ["sync", "--witness"]
_S62_ADDITIVE = ["sync", "--reconcile-additive"]
_S62_MIGRATE = ["sync", "--migrate-source-repo-path"]

# ============================================================================
# S82.1: `sync --flush-only` (multi-write flush, anchor refresh, retention &
# data-loss guards, dirty ephemerals, policies, config/metadata/--jsonl)
# ============================================================================
_S62_MULTI_DIRTY_DB = _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'Edited A-1', priority = 1, updated_at = '2026-09-21T14:13:20+00:00', source_repo_path = '/ws/app' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, close_reason, source_repo, compaction_level, original_size, source_repo_path) "
        "VALUES ('a-2', 'Closed Bug', 'closed', 0, 'bug', '2026-02-01T00:00:00+00:00', '2026-09-21T14:13:20+00:00', '2026-09-21T14:13:20+00:00', 'fixed', '.', 0, 0, '/ws/app')",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-3', 'Followup', 'open', 3, 'task', '2026-02-02T00:00:00+00:00', '2026-09-21T14:13:20+00:00', '.', 0, 0)",
        "INSERT INTO labels (issue_id, label) VALUES ('a-1', 'urgent'), ('a-2', 'backend')",
        "INSERT INTO dependencies (issue_id, depends_on_id, type, created_at, created_by, metadata, thread_id) "
        "VALUES ('a-3', 'a-1', 'blocks', '2026-02-02T00:00:00+00:00', 'alice', '{}', '')",
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'ready to flush', '2026-09-21T14:13:20+00:00')",
        ("dirty", "a-1", "2026-09-21 14:13:20"),
        ("dirty", "a-2", "2026-09-21 14:13:20"),
        ("dirty", "a-3", "2026-09-21 14:13:20"),
    ],
    text=ONE,
)
_S62_EMPTY_NOHASH_DB = _s62_with_sql(
    "clean",
    [
        "DELETE FROM issues",
        "DELETE FROM export_hashes",
        "DELETE FROM dirty_issues",
        ("del_meta", "jsonl_content_hash"),
    ],
    text="",
)
_S62_NONEMPTY_NOHASH_DB = _s62_with_sql(
    "clean",
    [("del_meta", "jsonl_content_hash")],
    text=ONE,
)
_S62_DIRTY_EPH_ONLY_DB = _s62_with_sql(
    "passing",
    [
        ("dirty", "a-2", "2026-09-21 14:13:20"),
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(ONE)),
    ],
    text=ONE,
)
_S62_DIRTY_EPH_IN_JSONL_DB = _s62_with_sql(
    "passing",
    [("dirty", "a-2", "2026-09-21 14:13:20")],
)
_S62_DIRTY_MIXED_EPH_DB = _s62_with_sql(
    "passing",
    [
        "UPDATE issues SET title = 'Live Dirty', updated_at = '2026-09-21T14:13:20+00:00' WHERE id = 'a-1'",
        ("dirty", "a-1", "2026-09-21 14:13:20"),
        ("dirty", "a-2", "2026-09-21 14:13:20"),
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(ONE)),
    ],
    text=ONE,
)
_S62_PURGED_TEXT = jsonl(_s62_canon("a-1", title="A-1"), _s62_canon("a-2", title="Purged"))
_S62_PURGED_DB = _s62_with_sql(
    "clean",
    [
        ("meta", "needs_flush", "true"),
        ("meta", "purged_ids_pending_export", '["a-2"]'),
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_PURGED_TEXT)),
    ],
    text=_S62_PURGED_TEXT,
)
_S62_OMITTED_DB = _s62_with_sql(
    "dirty",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'Omitted', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', '.', 0, 0)",
        ("meta", "import_omitted_ids", '["a-2"]'),
        ("meta", "needs_flush", "true"),
    ],
    text=ONE,
)
_S62_EXPIRED_TOMB_LINE = jsonl(
    _s62_canon("a-1", title="A-1", updated_at=_S62_T1),
    _s62_canon("a-2", title="OldT", status="tombstone", updated_at=_S62_OLD_DEL, closed_at=_S62_OLD_DEL, deleted_at=_S62_OLD_DEL, deleted_by="me", delete_reason="old", original_type="task"),
)
_S62_RET_EXPIRED_IN_JSONL_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'OldT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-10T00:00:00+00:00', '2026-01-10T00:00:00+00:00', '.', '2026-01-10T00:00:00+00:00', 'me', 'old', 'task', 0, 0)",
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_EXPIRED_TOMB_LINE)),
    ],
    text=_S62_EXPIRED_TOMB_LINE,
    **{"metadata.json": '{"deletions_retention_days":30}'},
)
_S62_RET_EXPIRED_DIVERGED_DB = _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'LocalDrift' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'OldT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-10T00:00:00+00:00', '2026-01-10T00:00:00+00:00', '.', '2026-01-10T00:00:00+00:00', 'me', 'old', 'task', 0, 0)",
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_EXPIRED_TOMB_LINE)),
    ],
    text=_S62_EXPIRED_TOMB_LINE,
    **{"metadata.json": '{"deletions_retention_days":30}'},
)
_S62_RET_RETAINED_MISSING_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'FreshT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-15T00:00:00+00:00', '2026-09-15T00:00:00+00:00', '.', '2026-09-15T00:00:00+00:00', 'me', 'fresh', 'task', 0, 0)",
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_BASE_A1)),
    ],
    text=_S62_BASE_A1,
    **{"metadata.json": '{"deletions_retention_days":30}'},
)
_S62_RET_OMITTED_NOOP_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'FreshT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-15T00:00:00+00:00', '2026-09-15T00:00:00+00:00', '.', '2026-09-15T00:00:00+00:00', 'me', 'fresh', 'task', 0, 0)",
        ("meta", "import_omitted_ids", '["a-2"]'),
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_BASE_A1)),
    ],
    text=_S62_BASE_A1,
    **{"metadata.json": '{"deletions_retention_days":30}'},
)
_S62_RET_ZERO_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'OldT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-10T00:00:00+00:00', '2026-01-10T00:00:00+00:00', '.', '2026-01-10T00:00:00+00:00', 'me', 'old', 'task', 0, 0)",
        ("dirty", "a-2", "2026-09-21 14:13:20"),
    ],
    text=ONE,
    **{"metadata.json": '{"deletions_retention_days":0}'},
)
_S62_PATH_DIRTY_DB = _s62_with_sql(
    "path",
    [
        "UPDATE issues SET title = 'PathEdited', updated_at = '2026-09-21T14:13:20+00:00' WHERE id = 'a-1'",
        ("dirty", "a-1", "2026-09-21 14:13:20"),
    ],
    text=ONE,
)
_S62_DIRTY_MATCH_TEXT = jsonl(_s62_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"))

case("revsync_flush_multi_writes_text", _S62_MULTI_DIRTY_DB, ["@bundle", *_S62_FLUSH])
case("revsync_flush_multi_writes_json", _S62_MULTI_DIRTY_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_multi_writes_q", _S62_MULTI_DIRTY_DB, ["@bundle", *_S62_FLUSH, "-q"])
case("revsync_flush_noop_base_missing", stored("clean", ONE), ["@bundle", *_S62_FLUSH])
case("revsync_flush_noop_base_stale", stored("clean", ONE, **{"beads.base.jsonl": jsonl(issue("a-1", title="OldBase"))}), ["@bundle", *_S62_FLUSH])
case("revsync_flush_noop_base_ws_drift", stored("clean", ONE, **{"beads.base.jsonl": ONE + "\n"}), ["@bundle", *_S62_FLUSH])
case("revsync_flush_noop_base_symlink", stored("clean", ONE, **{"beads.base.jsonl": "link:other", "other": ONE}), ["@bundle", *_S62_FLUSH])
case("revsync_flush_noop_empty_no_hash", _S62_EMPTY_NOHASH_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_noop_nonempty_no_hash", _S62_NONEMPTY_NOHASH_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_noop_jsonl_changed", stored("clean", jsonl(issue("a-1", title="HandEdited"))), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_noop_manifest_tty", stored("clean", ONE), ["@bundle", "@tty", *_S62_FLUSH, "--manifest"])
case("revsync_flush_dirty_jsonl_same_id_edit", stored("dirty", jsonl(issue("a-1", title="PeerEdit", updated_at=_S62_T3))), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_dirty_jsonl_new_id", stored("dirty", ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_dirty_jsonl_matches", stored("dirty", _S62_DIRTY_MATCH_TEXT), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_dirty_conflict_mark", stored("dirty", ONE + "=======\n"), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_force_dirty_new_id", stored("dirty", ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_FLUSH, "--force", "--json"])
case("revsync_flush_force_dirty_base_refresh", stored("dirty", ONE, **{"beads.base.jsonl": jsonl(issue("a-1", title="OldBase"))}), ["@bundle", *_S62_FLUSH, "--force", "--json"])
case("revsync_flush_dirty_ephemeral_only", _S62_DIRTY_EPH_ONLY_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_dirty_ephemeral_in_jsonl", _S62_DIRTY_EPH_IN_JSONL_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_dirty_mixed_ephemeral", _S62_DIRTY_MIXED_EPH_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_purged_pending", _S62_PURGED_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_omitted_refused", _S62_OMITTED_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_omitted_force", _S62_OMITTED_DB, ["@bundle", *_S62_FLUSH, "--force", "--json"])
case("revsync_flush_ret_expired_in_jsonl", _S62_RET_EXPIRED_IN_JSONL_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_ret_retained_missing_jsonl", _S62_RET_RETAINED_MISSING_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_ret_omitted_noop", _S62_RET_OMITTED_NOOP_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_ret_diverged_payload_err", _S62_RET_EXPIRED_DIVERGED_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_ret_zero_keeps_tomb", _S62_RET_ZERO_DB, ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_policy_aliases_be", stored("dirty", ONE), ["@bundle", *_S62_FLUSH, "--force", "--error-policy", "best_effort", "--json"])
case("revsync_flush_policy_aliases_core", stored("dirty", ONE), ["@bundle", *_S62_FLUSH, "--force", "--error-policy", "core"])
case("revsync_flush_policy_upper_strict", stored("dirty", ONE), ["@bundle", *_S62_FLUSH, "--force", "--error-policy", "STRICT"])
case("revsync_flush_cfg_nodb", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n"}), ["@bundle", *_S62_FLUSH, "--force", "--json"])
case("revsync_flush_global_jsonl_force", bundle(**{"issues.jsonl": ONE}), ["@bundle", "--jsonl", *_S62_FLUSH, "--force", "--json"])
case("revsync_flush_meta_custom", _s62_custom_meta("dirty", text=ONE), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_history_off", stored("dirty", ONE, **{"config.yaml": "issue_prefix: zz\nsync:\n  history_enabled: false\n"}), ["@bundle", *_S62_FLUSH, "--json"])
case("revsync_flush_preserves_srcpath", _S62_PATH_DIRTY_DB, ["@bundle", *_S62_FLUSH, "--json"])

# ============================================================================
# S82.2: `sync --import-only` incremental DB writes, collisions, comments,
# wisps/ephemerals, dirty DB interaction, config/metadata/--jsonl
# ============================================================================
_S62_MIXED_IMP_JSONL = jsonl(
    issue("a-1"),
    issue("a-2", title="Updated A-2", updated_at=_S62_T3),
    issue("a-3", title="Older A-3", updated_at=_S62_T2),
    issue("a-6", title="TryResurrect", updated_at=_S62_T4),
    issue("b-9", title="Brand New"),
    issue("a-wisp-1", title="Wisp"),
    issue("b-eph-1", title="Ephemeral", ephemeral=True),
)
_S62_EXACT_DUP_CMT_JSONL = jsonl(
    issue(
        "a-1",
        title="WithDupCmt",
        updated_at=_S62_T3,
        comments=[
            comment("a-1", id=1, author="bob", text="same", created_at=_S62_T2),
            comment("a-1", id=1, author="bob", text="same", created_at=_S62_T2),
        ],
    )
)
_S62_CONFLICT_DUP_CMT_JSONL = jsonl(
    issue(
        "a-1",
        title="ConflictCmt",
        updated_at=_S62_T3,
        comments=[
            comment("a-1", id=1, author="bob", text="one", created_at=_S62_T2),
            comment("a-1", id=1, author="bob", text="two", created_at=_S62_T2),
        ],
    )
)
_S62_COVG_DRIFT_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'ExtraInDB', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', '.', 0, 0)",
    ],
    text=ONE,
)

case("revsync_imp_mixed_text", stored("rich", _S62_MIXED_IMP_JSONL), ["@bundle", *_S62_IMPORT])
case("revsync_imp_mixed_json", stored("rich", _S62_MIXED_IMP_JSONL), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_mixed_q", stored("rich", _S62_MIXED_IMP_JSONL), ["@bundle", *_S62_IMPORT, "-q"])
case("revsync_imp_dirty_add_new_json", stored("dirty", ONE + jsonl(issue("b-9", title="Added"))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_dirty_newer_jsonl", _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'LocalFeb', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
        ("dirty", "a-1", "2026-02-01 00:00:00"),
    ],
    text=jsonl(issue("a-1", title="RemoteMar", updated_at=_S62_T3)),
), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_dirty_older_jsonl", stored("dirty", jsonl(issue("a-1", title="OldHand", updated_at=_S62_T2))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_coll_extref_update", stored("rich", jsonl(
    issue("b-9", title="MovedViaRef", external_ref="r-1", updated_at=_S62_T3),
    issue("b-10", title="Child", dependencies=[dep("b-10", "b-9")]),
)), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_coll_hash_update", stored("clean", jsonl(issue("b-9", title="A-1", updated_at=_S62_T3))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_id_coll_unresolved", stored("clean", jsonl(issue("a-1", title="OtherIssue", created_at=_S62_T4, updated_at=_S62_T4))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_id_coll_displaced", stored("clean", jsonl(
    issue("a-1", title="Winner", created_at=_S62_T4, updated_at=_S62_T4),
    issue("a-9", title="A-1", created_at=_S62_T1, updated_at=_S62_T1),
)), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_comment_union_on_update", _s62_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'db comment', '2026-01-05T00:00:00+00:00')",
        "UPDATE issues SET updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
    ],
    text=jsonl(issue("a-1", title="Newer", updated_at=_S62_T3, comments=[comment("a-1", id=1, author="bob", text="jsonl comment", created_at=_S62_T2)])),
), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_comment_union_on_skip", _s62_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'db comment', '2026-01-05T00:00:00+00:00')",
        "UPDATE issues SET updated_at = '2026-03-01T00:00:00+00:00' WHERE id = 'a-1'",
    ],
    text=jsonl(issue("a-1", title="Older", updated_at=_S62_T2, comments=[comment("a-1", id=2, author="bob", text="jsonl comment", created_at=_S62_T2)])),
), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_exact_dup_comment_json", stored("clean", _S62_EXACT_DUP_CMT_JSONL), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_exact_dup_comment_text", stored("clean", _S62_EXACT_DUP_CMT_JSONL), ["@bundle", *_S62_IMPORT])
case("revsync_imp_conflict_dup_comment_err", stored("clean", _S62_CONFLICT_DUP_CMT_JSONL), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_dangling_dep_cleaned", stored("clean", ONE + jsonl(issue("b-9", dependencies=[dep("b-9", "a-1"), dep("b-9", "missing-99")]))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_ext_dep_kept", stored("clean", ONE + jsonl(issue("b-9", dependencies=[dep("b-9", "external:proj:42")]))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_db_only_preserved", stored("rich", ONE), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_preserves_srcpath", stored("path", jsonl(issue("a-1", title="Updated", updated_at=_S62_T3))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_wisp_counted_skipped", stored("clean", ONE + jsonl(issue("a-wisp-1"), issue("b-9"))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_ephemeral_counted_skipped", stored("clean", ONE + jsonl(issue("b-8", ephemeral=True), issue("b-9"))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_cfg_nodb", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n"}), ["@bundle", *_S62_IMPORT, "--force", "--json"])
case("revsync_imp_global_jsonl", bundle(**{"issues.jsonl": ONE}), ["@bundle", "--jsonl", *_S62_IMPORT, "--force", "--json"])
case("revsync_imp_meta_custom", _s62_custom_meta("clean", text=ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_IMPORT, "--json"])
case("revsync_imp_env_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BEADS_NO_DB=1", *_S62_IMPORT, "--force", "--json"])
case("revsync_imp_shortcut_coverage_drift", _S62_COVG_DRIFT_DB, ["@bundle", *_S62_IMPORT, "--json"])

# ============================================================================
# S82.3: `sync --import-only` `--force`, `--rebuild`, `--orphans`, `--rename-prefix`
# ============================================================================
_S62_CHANGED_ONE = ONE + jsonl(issue("b-9"))
_S62_RENAME_PAIR = jsonl(
    issue("old-1", title="First", comments=[comment("old-1", id=1, author="alice", text="hi", created_at=_S62_T1)]),
    issue("old-2", title="Second", dependencies=[dep("old-2", "old-1")]),
)
_S62_RENAME_25 = jsonl(*[issue(f"old-{i}", title=f"Item {i}") for i in range(1, 26)])
_S62_RENAME_34 = jsonl(*[issue(f"old-{i}", title=f"Item {i}") for i in range(1, 35)])

case("revsync_imp_orphans_strict", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "strict", "--json"])
case("revsync_imp_orphans_resurrect", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "resurrect", "--json"])
case("revsync_imp_orphans_skip", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "skip", "--json"])
case("revsync_imp_orphans_allow", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "allow", "--json"])
case("revsync_imp_orphans_invalid_db", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "bogus", "--json"])
case("revsync_imp_orphans_upper_db", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--orphans", "STRICT", "--json"])
case("revsync_imp_orphans_invalid_force", stored("clean", ONE), ["@bundle", *_S62_IMPORT, "--force", "--orphans", "bogus", "--json"])
case("revsync_imp_force_preserves_tomb_absent", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"))), ["@bundle", *_S62_IMPORT, "--force", "--json"])
case("revsync_imp_force_preserves_tomb_resurrect", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("a-2", title="Back", updated_at=_S62_T4))), ["@bundle", *_S62_IMPORT, "--force", "--json"])
case("revsync_imp_force_tomb_text", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("a-2", title="Back", updated_at=_S62_T4))), ["@bundle", *_S62_IMPORT, "--force"])
case("revsync_imp_rebuild_preserves_tomb_absent", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"))), ["@bundle", *_S62_IMPORT, "--rebuild", "--json"])
case("revsync_imp_rebuild_preserves_tomb_resurrect", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("a-2", title="Back", updated_at=_S62_T4))), ["@bundle", *_S62_IMPORT, "--rebuild", "--json"])
case("revsync_imp_rebuild_dirty_db", stored("dirty", ONE), ["@bundle", *_S62_IMPORT, "--rebuild", "--json"])
case("revsync_imp_rebuild_orphan_removed", stored("rich", ONE), ["@bundle", *_S62_IMPORT, "--rebuild", "--json"])
case("revsync_imp_force_rebuild_combo", stored("clean", _S62_CHANGED_ONE), ["@bundle", *_S62_IMPORT, "--force", "--rebuild", "--json"])
case("revsync_imp_rebuild_mismatch_prefix_db", stored("clean", ONE), ["@bundle", *_S62_IMPORT, "--rebuild", "--json"])
case("revsync_imp_rename_db_basic_json", stored("clean", _S62_RENAME_PAIR), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_basic_text", stored("clean", _S62_RENAME_PAIR), ["@bundle", *_S62_IMPORT, "--rename-prefix"])
case("revsync_imp_rename_db_doubled_prefix", stored("clean", jsonl(issue("old-old-abc", title="Doubled"))), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_collision_fallback", stored("clean", jsonl(issue("zz-1", title="Existing"), issue("old-1", title="Collides"))), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_dup_extref_cleared", stored("clean", jsonl(issue("old-1", external_ref="dup-1"), issue("old-2", external_ref="dup-1"))), ["@bundle", *_S62_IMPORT, "--force", "--rename-prefix", "--json"])
case("revsync_imp_rename_db_keeps_extref", stored("clean", jsonl(issue("old-1", external_ref="JIRA-9"))), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_rebuild", stored("clean", _S62_RENAME_PAIR), ["@bundle", *_S62_IMPORT, "--rebuild", "--rename-prefix", "--json"])
case("revsync_imp_rename_db_force", stored("clean", _S62_RENAME_PAIR), ["@bundle", *_S62_IMPORT, "--force", "--rename-prefix", "--json"])
case("revsync_imp_rename_db_tomb_skipped", stored("clean", jsonl(issue("old-1"), issue("old-2", status="tombstone"))), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_slug_match", stored("clean", jsonl(issue("zz-slug-1"), issue("old-1"))), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])
case("revsync_imp_rename_db_over_20_text", stored("clean", _S62_RENAME_25), ["@bundle", *_S62_IMPORT, "--force", "--rename-prefix"])
case("revsync_imp_rename_db_over_32_text", stored("clean", _S62_RENAME_34), ["@bundle", *_S62_IMPORT, "--force", "--rename-prefix"])
case("revsync_imp_rename_nodb_collision", bundle(**{"issues.jsonl": jsonl(issue("old-1", title="Collide"), issue("zz-1", title="Keep", created_at="2026-01-02T03:04:06Z", updated_at="2026-01-02T03:04:06Z"))}), ["@bundle", *_S62_IMPORT, "--no-db", "--rebuild", "--rename-prefix", "--json"])
case("revsync_imp_rename_alone_conflict", bundle(**{"issues.jsonl": _S62_RENAME_PAIR}), ["@bundle", *_S62_IMPORT, "--rename-prefix", "--json"])

# ============================================================================
# S82.4: `sync --import-only --skip-invalid-records`
# ============================================================================
_S62_SKIP = [*_S62_IMPORT, "--skip-invalid-records"]

case("revsync_skip_dirty_new_q", stored("dirty", ONE + jsonl(issue("b-2", title="New")) + "{bad\n"), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_dirty_upd_q", _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'LocalFeb', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
        ("dirty", "a-1", "2026-02-01 00:00:00"),
    ],
    text=jsonl(issue("a-1", title="RemoteMar", updated_at=_S62_T3)) + "{bad\n",
), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_bad_prio_q", stored("clean", ONE + jsonl(issue("b-2", priority=99))), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_bad_date_q", stored("clean", ONE + '{"id":"b-2","title":"Bad","created_at":"not-a-date","updated_at":"2026-01-02T03:04:05Z"}\n'), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_preserves_srcpath_q", stored("path", jsonl(issue("a-1", title="Upd", updated_at=_S62_T3)) + "{bad\n"), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_db_only_needs_flush_q", stored("rich", ONE + "{bad\n"), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_shortcut_bad_text", stored("clean", ONE + "not-json\n"), ["@bundle", *_S62_SKIP])
case("revsync_skip_dup_id_dirty_q", stored("dirty", ONE + jsonl(issue("a-1", title="Dup"), issue("b-2", title="Added"))), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_empty_title_dirty_q", stored("dirty", ONE + jsonl(issue("b-2", title=""), issue("b-3", title="Good"))), ["@bundle", *_S62_SKIP, "-q"])
case("revsync_skip_nodb_dup_id", bundle(**{"issues.jsonl": ONE + ONE}), ["@bundle", *_S62_SKIP, "--no-db", "--json"])
case("revsync_skip_cfg_nodb_bad", bundle(**{"issues.jsonl": ONE + "{bad\n", "config.yaml": "issue_prefix: zz\nno-db: true\n"}), ["@bundle", *_S62_SKIP, "--json"])

# ============================================================================
# S82.5: `sync --reconcile` (`--dry-run` and live apply)
# ============================================================================
_S62_FALSE_EQ_JSONL = jsonl(_s62_canon("a-1", title="JsonlNewer", updated_at=_S62_T3))
_S62_FALSE_EQ_DB = _s62_with_sql(
    "clean",
    [
        ("meta", "jsonl_content_hash", _s62_jsonl_hash(_S62_FALSE_EQ_JSONL)),
        ("del_meta", "jsonl_fast_witness"),
        ("del_meta", "jsonl_row_hashes"),
    ],
    text=_S62_FALSE_EQ_JSONL,
)
_S62_EVENTS_DB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO events (issue_id, event_type, actor, old_value, new_value, comment, created_at) VALUES "
        "('a-1', 'created', 'alice', NULL, NULL, 'init', '2026-01-02 03:04:05'),"
        "('a-1', 'updated', 'bob', NULL, NULL, 'edit1', '2026-01-03 03:04:05'),"
        "('a-1', 'commented', 'carol', NULL, NULL, 'note', '2026-01-04 03:04:05')",
    ],
    text=jsonl(issue("a-1", title="UpdatedRec", updated_at=_S62_T3)),
)
_S62_OLDER_SAME_DB = _s62_with_sql(
    "clean",
    ["UPDATE issues SET updated_at = '2026-04-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="A-1", updated_at=_S62_T1)),
)
_S62_OLDER_DIFF_DB = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalNewer', updated_at = '2026-04-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="A-1", updated_at=_S62_T1)),
)
_S62_REL_JSONL = ONE + jsonl(
    issue(
        "b-9",
        title="RichNew",
        labels=["alpha", "beta"],
        dependencies=[dep("b-9", "a-1")],
        comments=[
            comment("b-9", id=1, author="alice", text="c1", created_at=_S62_T1),
            comment("b-9", id=2, author="bob", text="c2", created_at=_S62_T2),
        ],
    )
)

case("revsync_rec_false_equal_apply", _S62_FALSE_EQ_DB, ["@bundle", *_S62_RECON])
case("revsync_rec_false_equal_dry", _S62_FALSE_EQ_DB, ["@bundle", *_S62_DRY])
case("revsync_rec_equal_diverged_apply", stored("clean", jsonl(issue("a-1", title="SameTsDiffTitle", updated_at=_S62_T1))), ["@bundle", *_S62_RECON])
case("revsync_rec_older_same_payload_apply", _S62_OLDER_SAME_DB, ["@bundle", *_S62_RECON])
case("revsync_rec_older_diff_payload_apply", _S62_OLDER_DIFF_DB, ["@bundle", *_S62_RECON])
case("revsync_rec_db_only_apply", stored("rich", ONE), ["@bundle", *_S62_RECON])
case("revsync_rec_dangling_dep_create", stored("clean", ONE + jsonl(issue("b-9", dependencies=[dep("b-9", "missing-99")]))), ["@bundle", *_S62_RECON])
case("revsync_rec_dangling_dep_update", stored("clean", jsonl(issue("a-1", title="Upd", updated_at=_S62_T3, dependencies=[dep("a-1", "missing-99"), dep("a-1", "b-9")]), issue("b-9"))), ["@bundle", *_S62_RECON])
case("revsync_rec_ext_dep_not_orphan", stored("clean", ONE + jsonl(issue("b-9", dependencies=[dep("b-9", "external:other:1")]))), ["@bundle", *_S62_RECON])
case("revsync_rec_dirty_create_apply", stored("dirty", ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_RECON])
case("revsync_rec_dirty_update_apply", _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'LocalFeb', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
        ("dirty", "a-1", "2026-02-01 00:00:00"),
    ],
    text=jsonl(issue("a-1", title="RemoteMar", updated_at=_S62_T3)),
), ["@bundle", *_S62_RECON])
case("revsync_rec_extref_update_apply", stored("rich", jsonl(issue("b-9", title="RefUpd", external_ref="r-1", updated_at=_S62_T3))), ["@bundle", *_S62_RECON])
case("revsync_rec_hash_update_apply", stored("clean", jsonl(issue("b-9", title="A-1", updated_at=_S62_T3))), ["@bundle", *_S62_RECON])
case("revsync_rec_tomb_protected_apply", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("a-2", title="Resurrect", updated_at=_S62_T4))), ["@bundle", *_S62_RECON])
case("revsync_rec_relations_counts_apply", stored("clean", _S62_REL_JSONL), ["@bundle", *_S62_RECON])
case("revsync_rec_events_preserved_apply", _S62_EVENTS_DB, ["@bundle", *_S62_RECON])
case("revsync_rec_preserves_srcpath_apply", stored("path", jsonl(issue("a-1", title="RecUpd", updated_at=_S62_T3))), ["@bundle", *_S62_RECON])
case("revsync_rec_wisp_skipped_apply", stored("clean", ONE + jsonl(issue("a-wisp-3"), issue("b-9", ephemeral=True))), ["@bundle", *_S62_RECON])
case("revsync_rec_nodb_live", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S62_RECON, "--no-db"])
case("revsync_rec_alone_live", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S62_RECON])
case("revsync_rec_aged_12_live", stored("version_12", None), ["@bundle", *_S62_RECON])
case("revsync_rec_global_jsonl_dry", bundle(**{"issues.jsonl": ONE}), ["@bundle", "--jsonl", *_S62_DRY])

# ============================================================================
# S82.6: `sync --merge` (two-machine 3-way merge, ID collisions, tombstones,
# comments, source_repo_path, events, retention, actors, pending receipts)
# ============================================================================
_S62_M_DEL_CLOSED = _s62_with_sql(
    "clean",
    ["UPDATE issues SET status = 'closed', closed_at = '2026-02-01T00:00:00+00:00', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text="",
    **{"beads.base.jsonl": jsonl(_s62_canon("a-1", title="A-1", status="closed", closed_at=_S62_T2, updated_at=_S62_T2))},
)
_S62_M_DEL_ALREADY_TOMB = stored(
    "tomb",
    jsonl(_s62_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z")),
    **{"beads.base.jsonl": jsonl(
        _s62_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"),
        _s62_canon("a-2", title="T", status="tombstone", updated_at=_S62_T1),
    )},
)
_S62_M_DEL_CLOSED_BYPASS = _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET status = 'closed', closed_at = '2026-02-01T00:00:00+00:00', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
        # `recorded_at` is given: its default, CURRENT_TIMESTAMP, put the hour of each build of cases.tsv into the bundle, so that
        # each join asked br again for this case (30 of the first 64 repins)
        "INSERT INTO close_metadata (issue_id, bypassed_policy, bypass_reason, recorded_at) VALUES ('a-1', 1, 'emergency', '2026-02-01 00:00:00')",
    ],
    text="",
    **{"beads.base.jsonl": jsonl(_s62_canon("a-1", title="A-1", status="closed", closed_at=_S62_T2, updated_at=_S62_T2, bypassed_policy=True, bypass_reason="emergency"))},
)
_S62_M_LOCAL_MOD_EXT_DEL = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalModified', status = 'closed', closed_at = '2026-01-10T00:00:00+00:00', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text="",
    **{"beads.base.jsonl": jsonl(_s62_canon("a-1", title="A-1", status="closed", closed_at="2026-01-10T00:00:00Z", updated_at="2026-01-10T00:00:00Z"))},
)
_S62_M_COLL_EXT_EARLIER = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalLater', created_at = '2026-05-01T00:00:00+00:00', updated_at = '2026-05-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="ExtEarlier", created_at=_S62_T1, updated_at=_S62_T1)),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_COLL_LOCAL_EARLIER = stored(
    "clean",
    jsonl(_s62_canon("a-1", title="ExtLater", created_at=_S62_T5, updated_at=_S62_T5)),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_COLL_EXT_DEPS = stored(
    "clean",
    jsonl(
        _s62_canon("a-1", title="ExtLater", created_at=_S62_T5, updated_at=_S62_T5),
        _s62_canon("b-2", title="ExtDependent", created_at=_S62_T5, updated_at=_S62_T5, dependencies=[dep("b-2", "a-1", created_at=_S62_T5)]),
    ),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_COLL_LOCAL_DEPS = _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'LocalLater', created_at = '2026-05-01T00:00:00+00:00', updated_at = '2026-05-01T00:00:00+00:00' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('b-2', 'LocalDep', 'open', 2, 'task', '2026-05-01T00:00:00+00:00', '2026-05-01T00:00:00+00:00', '.', 0, 0)",
        "INSERT INTO dependencies (issue_id, depends_on_id, type, created_at, created_by, metadata, thread_id) "
        "VALUES ('b-2', 'a-1', 'blocks', '2026-05-01T00:00:00+00:00', '', '{}', '')",
    ],
    text=jsonl(_s62_canon("a-1", title="ExtEarlier", created_at=_S62_T1, updated_at=_S62_T1)),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_COLL_ALREADY_REL = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalLater', created_at = '2026-05-01T00:00:00+00:00', updated_at = '2026-05-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(
        _s62_canon("a-1", title="ExtEarlier", created_at=_S62_T1, updated_at=_S62_T1),
        _s62_canon("a-9", title="LocalLater", created_at=_S62_T5, updated_at=_S62_T5),
    ),
    **{"beads.base.jsonl": ""},
)
_S62_M_COLL_CHILD = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-1.1', 'LocalChild', 'open', 2, 'task', '2026-02-01T00:00:00+00:00', '2026-02-01T00:00:00+00:00', '.', 0, 0)",
    ],
    text=_S62_BASE_A1 + jsonl(_s62_canon("a-1.1", title="ExtChild", created_at=_S62_T4, updated_at=_S62_T4)),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_COLL_LOCAL_TOMB = _s62_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'DeadLocal', status = 'tombstone', created_at = '2026-05-01T00:00:00+00:00', updated_at = '2026-05-01T00:00:00+00:00', "
        "closed_at = '2026-05-01T00:00:00+00:00', deleted_at = '2026-05-01T00:00:00+00:00', deleted_by = 'me', delete_reason = 'gone', original_type = 'task' WHERE id = 'a-1'",
    ],
    text=jsonl(_s62_canon("a-1", title="LiveExternal", created_at=_S62_T1, updated_at=_S62_T1)),
    **{"beads.base.jsonl": ""},
)
_S62_M_CMTS_SHARED = _s62_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES "
        "(1, 'a-1', 'shared', 'common', '2026-01-10T00:00:00+00:00'),"
        "(2, 'a-1', 'alice', 'from db', '2026-02-01T00:00:00+00:00')",
        "UPDATE issues SET updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
    ],
    text=jsonl(_s62_canon(
        "a-1",
        title="A-1",
        updated_at=_S62_T3,
        comments=[
            comment("a-1", id=1, author="shared", text="common", created_at="2026-01-10T00:00:00Z"),
            comment("a-1", id=2, author="bob", text="from ext", created_at=_S62_T3),
        ],
    )),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_CMTS_WRAP = _s62_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'db', '2026-02-01T00:00:00+00:00')",
        "UPDATE issues SET updated_at = '2026-03-01T00:00:00.999999+00:00' WHERE id = 'a-1'",
    ],
    text=jsonl(_s62_canon(
        "a-1",
        title="A-1",
        updated_at="2026-03-01T00:00:00.999999Z",
        comments=[comment("a-1", id=1, author="bob", text="ext", created_at=_S62_T2)],
    )),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_AMBIG_OLDER = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'MarTitle', updated_at = '2026-03-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="FebDiff", updated_at=_S62_T2)),
    **{"beads.base.jsonl": jsonl(_s62_canon("a-1", title="MarTitle", updated_at=_S62_T3))},
)
_S62_M_TOMB_WINNER = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalEdit', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="Base", status="tombstone", updated_at=_S62_T3, closed_at=_S62_T3, deleted_at=_S62_T3, deleted_by="bob", delete_reason="rm", original_type="task")),
    **{"beads.base.jsonl": _S62_BASE_A1_OLD},
)
_S62_M_LABELS_DEPS = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', '.', 0, 0)",
        "INSERT INTO labels (issue_id, label) VALUES ('a-1', 'local_lbl')",
        "UPDATE issues SET updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
    ],
    text=jsonl(
        _s62_canon("a-1", title="A-1", updated_at=_S62_T3, labels=["ext_lbl"], dependencies=[dep("a-1", "a-2")]),
        _s62_canon("a-2", title="A-2"),
    ),
    **{"beads.base.jsonl": _S62_TWO_CANON},
)
_S62_M_SRCPATH = stored(
    "path",
    jsonl(_s62_canon("a-1", title="ExtUpdated", updated_at=_S62_T3)),
    **{"beads.base.jsonl": _S62_BASE_A1},
)
_S62_M_RET_TOMB = _s62_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'OldT', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-10T00:00:00+00:00', '2026-01-10T00:00:00+00:00', '.', '2026-01-10T00:00:00+00:00', 'me', 'old', 'task', 0, 0)",
    ],
    text=jsonl(_s62_canon("a-1", title="ExtNew", updated_at=_S62_T3)),
    **{"beads.base.jsonl": _S62_BASE_A1, "metadata.json": '{"deletions_retention_days":30}'},
)
_S62_M_BOTH_CONFLICT = _s62_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'"],
    text=jsonl(_s62_canon("a-1", title="ExtTitle", updated_at=_S62_T3)),
    **{"beads.base.jsonl": _S62_BASE_A1_OLD},
)

case("revsync_merge_del_ext_check_db", _S62_M_DEL_CLOSED_BYPASS, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_del_ext_already_closed", _S62_M_DEL_CLOSED, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_del_ext_already_tomb", _S62_M_DEL_ALREADY_TOMB, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_del_ext_local_mod_man", _S62_M_LOCAL_MOD_EXT_DEL, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_del_ext_local_mod_fdb", _S62_M_LOCAL_MOD_EXT_DEL, ["@bundle", *_S62_MERGE, "--force-db", "--json"])
case("revsync_merge_del_ext_local_mod_force", _S62_M_LOCAL_MOD_EXT_DEL, ["@bundle", *_S62_MERGE, "--force", "--json"])
case("revsync_merge_del_ext_local_mod_fj", _S62_M_LOCAL_MOD_EXT_DEL, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_coll_ext_earlier", _S62_M_COLL_EXT_EARLIER, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_coll_local_earlier_text", _S62_M_COLL_LOCAL_EARLIER, ["@bundle", *_S62_MERGE])
case("revsync_merge_coll_rewrites_deps", _S62_M_COLL_EXT_DEPS, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_coll_rewrites_local_deps", _S62_M_COLL_LOCAL_DEPS, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_coll_already_relocated", _S62_M_COLL_ALREADY_REL, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_coll_child_dot_id", _S62_M_COLL_CHILD, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_coll_local_tombstone", _S62_M_COLL_LOCAL_TOMB, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_comments_dup_same", _S62_M_CMTS_SHARED, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_comments_subsec_wrap", _S62_M_CMTS_WRAP, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_ambig_ext_older_force", _S62_M_AMBIG_OLDER, ["@bundle", *_S62_MERGE, "--force", "--json"])
case("revsync_merge_ambig_ext_equal_force", stored("clean", jsonl(_s62_canon("a-1", title="EqDiff", updated_at=_S62_T1)), **{"beads.base.jsonl": _S62_BASE_A1}), ["@bundle", *_S62_MERGE, "--force", "--json"])
case("revsync_merge_both_note_tomb_winner", _S62_M_TOMB_WINNER, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_both_labels_deps_fdb", _S62_M_LABELS_DEPS, ["@bundle", *_S62_MERGE, "--force-db", "--json"])
case("revsync_merge_both_labels_deps_fj", _S62_M_LABELS_DEPS, ["@bundle", *_S62_MERGE, "--force-jsonl", "--json"])
case("revsync_merge_preserves_srcpath", _S62_M_SRCPATH, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_retention_expires_tomb", _S62_M_RET_TOMB, ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_pending_receipt", stored("merging", None), ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_clean_events_audit", _S62_M_BOTH_CONFLICT, ["@bundle", *_S62_MERGE, "--force-db", "--actor", "alice", "--json"])
case("revsync_merge_actor_empty_err", _S62_M_BOTH_CONFLICT, ["@bundle", *_S62_MERGE, "--force-db", "--actor", "", "--json"])
case("revsync_merge_actor_spaces_err", _S62_M_BOTH_CONFLICT, ["@bundle", *_S62_MERGE, "--force-db", "--actor", "   ", "--json"])
case("revsync_merge_actor_untrimmed_err", _S62_M_BOTH_CONFLICT, ["@bundle", *_S62_MERGE, "--force-db", "--actor", " alice ", "--json"])
case("revsync_merge_no_base_equal", stored("clean", _S62_BASE_A1), ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_no_base_force_only_err", stored("clean", jsonl(_s62_canon("a-1", title="Diff", updated_at=_S62_T3))), ["@bundle", *_S62_MERGE, "--force", "--json"])
case("revsync_merge_missing_jsonl_force_only_err", bundle(**_S62_CLEAN_NO_FILE), ["@bundle", *_S62_MERGE, "--force", "--json"])
case("revsync_merge_base_symlink_err", stored("clean", _S62_BASE_A1, **{"beads.base.jsonl": "link:other", "other": _S62_BASE_A1}), ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_base_conflict_mark_err", stored("clean", _S62_BASE_A1, **{"beads.base.jsonl": _S62_BASE_A1 + "<<<<<<< HEAD\n"}), ["@bundle", *_S62_MERGE, "--json"])
case("revsync_merge_nodb_clean", bundle(**{"issues.jsonl": _S62_BASE_A1, "beads.base.jsonl": _S62_BASE_A1}), ["@bundle", *_S62_MERGE, "--no-db", "--json"])
case("revsync_merge_global_jsonl", bundle(**{"issues.jsonl": _S62_BASE_A1, "beads.base.jsonl": _S62_BASE_A1}), ["@bundle", "--jsonl", *_S62_MERGE, "--json"])
case("revsync_merge_cfg_nodb", bundle(**{"issues.jsonl": _S62_BASE_A1, "beads.base.jsonl": _S62_BASE_A1, "config.yaml": "issue_prefix: zz\nno-db: true\n"}), ["@bundle", *_S62_MERGE, "--json"])

# ============================================================================
# S82.7: `sync --status` (health signals, priority ordering, sidecars,
# coverage drift, absent DB/JSONL, config/metadata/formats)
# ============================================================================
_S62_EMPTY_DB_NO_JSONL = _s62_with_sql(
    "clean",
    ["DELETE FROM issues", "DELETE FROM export_hashes", "DELETE FROM dirty_issues"],
    text=None,
)
# Remove issues.jsonl from clean for no-jsonl empty DB
_S62_EMPTY_DB_NO_JSONL_BUNDLE = json.dumps({
    k: v for k, v in json.loads(_S62_EMPTY_DB_NO_JSONL).items() if k != ".beads/issues.jsonl"
})
_S62_CLEAN_NO_WAL_SHM = {
    k: v for k, v in DATABASES["clean"].items() if k not in ("beads.db-wal", "beads.db-shm")
}

case("revsync_status_both_newer_json", stored("dirty", ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_both_newer_text", stored("dirty", ONE + jsonl(issue("b-9"))), ["@bundle", *_S62_STATUS])
case("revsync_status_unimported_text", stored("unimported", None), ["@bundle", *_S62_STATUS])
case("revsync_status_needs_flush_text", stored("flush_needed", None), ["@bundle", *_S62_STATUS])
case("revsync_status_coverage_drift_text", _S62_COVG_DRIFT_DB, ["@bundle", *_S62_STATUS])
case("revsync_status_coverage_drift_json", _S62_COVG_DRIFT_DB, ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_coverage_wisp_jsonl", stored("clean", ONE + jsonl(issue("a-wisp-1"))), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_coverage_ephemeral_db", stored("passing", None), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_conflict_mark_start_json", stored("clean", ONE + "<<<<<<< HEAD\n"), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_truncated_wal_json", bundle(**(_S62_CLEAN_NO_WAL_SHM | {"issues.jsonl": ONE, "beads.db-wal": "1234567890"})), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_lone_shm_json", bundle(**(_S62_CLEAN_NO_WAL_SHM | {"issues.jsonl": ONE, "beads.db-shm": ""})), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_journal_json", bundle(**(_S62_CLEAN_NO_WAL_SHM | {"issues.jsonl": ONE, "beads.db-journal": ""})), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_stale_lock_json", stored("clean", ONE, **{".beads.lock": "old:"}), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_fresh_lock_json", stored("clean", ONE, **{".beads.lock": ""}), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_no_jsonl_empty_db_json", _S62_EMPTY_DB_NO_JSONL_BUNDLE, ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_no_jsonl_nonempty_db_json", bundle(**_S62_CLEAN_NO_FILE), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_alone_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_nodb_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S62_STATUS, "--no-db", "--json"])
case("revsync_status_cfg_nodb_json", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n"}), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_meta_custom_json", _s62_custom_meta("clean", text=ONE), ["@bundle", *_S62_STATUS, "--json"])
case("revsync_status_tty_dirty", stored("dirty", ONE), ["@bundle", "@tty", *_S62_STATUS])
case("revsync_status_toon", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", *_S62_STATUS])

# ============================================================================
# S82.8: `sync --migrate-source-repo-path`, `--witness`, `--reconcile-additive`
# ============================================================================
case("revsync_mig_path_col_diff_q", stored("path", _S62_BASE_A1), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_dup_extref_err", stored("rich", jsonl(_s62_canon("b-2", title="DupRef", external_ref="r-1"))), ["@bundle", *_S62_MIGRATE, "--json"])
case("revsync_mig_source_newer_q", stored("settled", jsonl(_s62_canon("a-1", title="Newer", updated_at="2026-10-01T00:00:00Z"))), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_db_newer_q", stored("dirty", _S62_BASE_A1), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_tomb_q", stored("tomb", jsonl(_s62_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), _s62_canon("a-2", title="Resurrect", updated_at=_S62_T4))), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_wisp_q", stored("settled", BYTES[DATABASES["settled"]["issues.jsonl"]].decode("utf-8") + jsonl(issue("a-wisp-1"))), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_missing_jsonl_q", bundle(**_S62_CLEAN_NO_FILE), ["@bundle", *_S62_MIGRATE, "-q"])
case("revsync_mig_apply_missing_jsonl", bundle(**_S62_CLEAN_NO_FILE), ["@bundle", *_S62_MIGRATE, "--apply", "--expect-plan-sha256", _S62_SHA, "--json"])
case("revsync_wit_empty_q", stored("clean", ""), ["@bundle", *_S62_WITNESS, "-q"])
case("revsync_wit_base_mark_err", stored("clean", ONE, **{"beads.base.jsonl": ONE + "=======\n"}), ["@bundle", *_S62_WITNESS, "--json"])
case("revsync_wit_base_dir_err", stored("clean", ONE, **{"beads.base.jsonl/x": ""}), ["@bundle", *_S62_WITNESS, "--json"])
case("revsync_wit_jsonl_dir_err", bundle(**(_S62_CLEAN_NO_FILE | {"issues.jsonl/x": ""})), ["@bundle", *_S62_WITNESS, "--json"])
case("revsync_add_dry_empty_db_err", bundle(**{"beads.db": "", "issues.jsonl": ONE}), ["@bundle", *_S62_ADDITIVE, "--dry-run", "--json"])
case("revsync_add_apply_nodb_mark", bundle(**{"issues.jsonl": ONE + "=======\n"}), ["@bundle", *_S62_ADDITIVE, "--apply", "--expect-plan-sha256", _S62_SHA, "--no-db", "--json"])

# ============================================================================
# S82.9: Mode & flag validation edge cases
# ============================================================================
for _name, _args in (
    ("val_skip_without_import", [*_S62_FLUSH, "--skip-invalid-records"]),
    ("val_apply_with_status", [*_S62_STATUS, "--apply"]),
    ("val_add_force_db", [*_S62_ADDITIVE, "--force-db"]),
    ("val_add_wit_par", [*_S62_ADDITIVE, "--witness-parallelism", "2"]),
    ("val_mig_skip", [*_S62_MIGRATE, "--skip-invalid-records"]),
    ("val_mig_resolve", [*_S62_MIGRATE, "--resolve-source-id", "a-1"]),
    ("val_mig_force_jsonl", [*_S62_MIGRATE, "--force-jsonl"]),
    ("val_flush_rebuild", [*_S62_FLUSH, "--rebuild"]),
):
    case(f"revsync_{_name}", _S62_NO_BEADS, ["@bundle", *_args])
