# Probe batch 4: Final corner cases across Modes 1-6
import sqlite3 as _p_sqlite3
import tempfile as _p_tempfile

def _p_with_sql(base_kind, orders, text=None, **more):
    files = {}
    with _p_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _p_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)

def _c_issue(id_, **more):
    return issue(id_, status="open", priority=2, issue_type="task", source_repo=".", compaction_level=0, original_size=0, **more)

_SHA_A = "a" * 64
_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_BASE_A1 = jsonl(_c_issue("a-1", title="A-1", updated_at="2026-01-02T03:04:05Z"))
_BASE_A1_OLD = jsonl(_c_issue("a-1", title="Base", updated_at="2026-01-01T00:00:00Z"))
_DB_CHANGED = _p_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_c_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _BASE_A1_OLD},
)
_DB_FUTURE = _p_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalFuture', updated_at = '2027-01-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_c_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _BASE_A1_OLD},
)

# Merge corner cases
case("p4_merge_tty_ok", _DB_CHANGED, ["@bundle", "@tty", "sync", "--merge", "--force-db"])
case("p4_merge_tty_err", _DB_CHANGED, ["@bundle", "@tty", "sync", "--merge"])
case("p4_merge_future_note", _DB_FUTURE, ["@bundle", "sync", "--merge", "--force-db", "--json"])
case("p4_merge_actor_del", stored("clean", "", **{"beads.base.jsonl": _BASE_A1}), ["@bundle", "sync", "--merge", "--force-jsonl", "--actor", "alice", "--json"])
case("p4_merge_miss_base_fdb", bundle(**_CLEAN_NO_FILE, **{"beads.base.jsonl": _BASE_A1}), ["@bundle", "sync", "--merge", "--force-db", "--json"])
case("p4_merge_miss_base_fj", bundle(**_CLEAN_NO_FILE, **{"beads.base.jsonl": _BASE_A1}), ["@bundle", "sync", "--merge", "--force-jsonl", "--json"])
case("p4_merge_base_bad", stored("clean", _BASE_A1, **{"beads.base.jsonl": "{bad\n"}), ["@bundle", "sync", "--merge"])
case("p4_merge_base_link", stored("clean", _BASE_A1, **{"beads.base.jsonl": "link:other", "other": _BASE_A1}), ["@bundle", "sync", "--merge"])

# Manifest corner cases
case("p4_man_empty_json", bundle(**{"issues.jsonl": ""}), ["@bundle", "sync", "--flush-only", "--force", "--manifest", "--no-db", "--json"])
case("p4_man_nodb_noforce", bundle(**{"issues.jsonl": ONE}), ["@bundle", "sync", "--flush-only", "--manifest", "--no-db", "-q"])
case("p4_man_dir", stored("clean", ONE, **{".manifest.json/x": "1"}), ["@bundle", "sync", "--flush-only", "--force", "--manifest", "-q"])

# Additive reconcile corner cases
case("p4_add_apply_nodb_with_db", stored("clean", ONE), ["@bundle", "sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", _SHA_A, "--no-db"])
case("p4_add_res_equal", stored("clean", ONE), ["@bundle", "sync", "--reconcile-additive", "--dry-run", "--resolve-source-id", "a-1"])

# Migrate corner cases
case("p4_mig_settled_dry_q", stored("settled", None), ["@bundle", "sync", "--migrate-source-repo-path", "--dry-run", "-q"])
case("p4_mig_nodb_canon_q", bundle(**{"issues.jsonl": _BASE_A1}), ["@bundle", "sync", "--migrate-source-repo-path", "--no-db", "-q"])

# Salvage alone quiet
case("p4_skip_alone_q", bundle(**{"issues.jsonl": ONE + "{bad\n"}), ["@bundle", "sync", "--import-only", "--skip-invalid-records", "-q"])
