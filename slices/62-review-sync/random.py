"""Random workspaces and commands for slice 62-review-sync (round 2)."""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3
import tempfile
import zlib

HERE = pathlib.Path(__file__).resolve().parents[2]
DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

T = "2026-01-02T03:04:05Z"
T_OLD = "2026-01-01T00:00:00Z"
T_FEB = "2026-02-01T00:00:00Z"
T_MAR = "2026-03-01T00:00:00Z"
T_APR = "2026-04-01T00:00:00Z"
T_MAY = "2026-05-01T00:00:00Z"
T_WRAP = "2026-03-01T00:00:00.999999Z"
ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
HEX_CHARS = "0123456789abcdef"

_SQL_CACHE = {}


def _zhex(raw):
    return "zhex:" + zlib.compress(raw, 9).hex()


def _canon(id_, **more):
    row = {
        "id": id_,
        "title": id_.upper(),
        "created_at": T,
        "updated_at": T,
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }
    row.update(more)
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _issue(id_, **more):
    row = {"id": id_, "title": id_.upper(), "created_at": T, "updated_at": T}
    row.update(more)
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _jsonl(*rows):
    return "".join(r + "\n" for r in rows)


def _content_hash(text):
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    return hashlib.sha256("".join(ln + "\n" for ln in lines).encode("utf-8")).hexdigest()


def _bundle(files, cfg="issue_prefix: zz\n"):
    base = {".beads/config.yaml": cfg}
    for k, v in files.items():
        base[k if k.startswith(".beads/") else f".beads/{k}"] = v
    return json.dumps(base).encode()


def _stored(kind, text=None, cfg="issue_prefix: zz\n", **more):
    files = dict(DATABASES[kind])
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files, cfg=cfg)


def _sql_db_files(base_kind, orders):
    key = (base_kind, tuple(orders))
    if key in _SQL_CACHE:
        return dict(_SQL_CACHE[key])
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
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
            raw = (p / name).read_bytes()
            if name == "beads.db":
                files[name] = _zhex(raw)
            else:
                files[name] = DATABASES[base_kind][name]
    _SQL_CACHE[key] = files
    return dict(files)


def _with_sql(base_kind, orders, text=None, cfg="issue_prefix: zz\n", **more):
    files = _sql_db_files(base_kind, orders)
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files, cfg=cfg)


def _flush_case(rng):
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    force = ["--force"] if rng.random() < 0.35 else []
    pol = rng.choice([
        [], [], [],
        ["--error-policy", "strict"],
        ["--error-policy", "STRICT"],
        ["--error-policy", "best-effort"],
        ["--error-policy", "best_effort"],
        ["--error-policy", "partial"],
        ["--error-policy", "required-core"],
        ["--error-policy", "core"],
        ["--error-policy", "bogus"],
    ])
    sub = rng.choice([
        "noop_missing_base", "noop_stale_base", "noop_ws_base", "noop_link_base",
        "dirty_multi", "dirty_ephemeral", "dirty_ext_changed", "dirty_purged",
        "import_omitted", "empty_no_hash", "nonempty_no_hash", "retention",
        "cfg_nodb", "global_jsonl", "meta_custom", "history_off", "manifest_noop",
    ])
    if sub == "noop_missing_base":
        return ["@bundle", "sync", "--flush-only", *pol, *fmt], _stored("clean", ONE)
    if sub == "noop_stale_base":
        return ["@bundle", "sync", "--flush-only", *fmt], _stored("clean", ONE, **{"beads.base.jsonl": _jsonl(_canon("a-1", title="Old"))})
    if sub == "noop_ws_base":
        return ["@bundle", "sync", "--flush-only", *fmt], _stored("clean", ONE, **{"beads.base.jsonl": "  " + ONE})
    if sub == "noop_link_base":
        return ["@bundle", "sync", "--flush-only", *fmt], _stored("clean", ONE, **{"beads.base.jsonl": "link:other", "other": ONE})
    if sub == "dirty_multi":
        orders = [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size, source_repo_path) "
            "VALUES ('a-2', 'Two', 'in_progress', 1, 'feature', '2026-01-02T03:04:05+00:00', '2026-02-01T00:00:00+00:00', '.', 0, 0, '/local/repo')",
            "INSERT INTO labels (issue_id, label) VALUES ('a-2', 'backend')",
            ("dirty", "a-2", "2026-02-01 00:00:00"),
            ("meta", "needs_flush", "true"),
        ]
        return ["@bundle", "sync", "--flush-only", *force, *pol, *fmt], _with_sql("clean", orders, text=ONE)
    if sub == "dirty_ephemeral":
        orders = [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size, ephemeral) "
            "VALUES ('a-wisp-1', 'Temp', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-02-01T00:00:00+00:00', '.', 0, 0, 1)",
            ("dirty", "a-wisp-1", "2026-02-01 00:00:00"),
        ]
        if rng.random() < 0.5:
            orders.append("UPDATE issues SET title = 'Edited', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'")
            orders.append(("dirty", "a-1", "2026-02-01 00:00:00"))
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _with_sql("clean", orders, text=ONE)
    if sub == "dirty_ext_changed":
        txt = _jsonl(_canon("a-1", title="Ext"), _canon("b-2", title="New")) if rng.random() < 0.5 else _jsonl(_canon("a-1", title="ExtEdit", updated_at=T_MAR))
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _stored("dirty", txt)
    if sub == "dirty_purged":
        txt = ONE + _jsonl(_canon("a-9", title="Purged"))
        orders = [
            ("meta", "jsonl_content_hash", _content_hash(txt)),
            ("meta", "purged_ids_pending_export", '["a-9"]'),
            ("meta", "needs_flush", "true"),
        ]
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _with_sql("clean", orders, text=txt)
    if sub == "import_omitted":
        orders = [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
            "VALUES ('a-9', 'Omitted', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', '.', 0, 0)",
            ("meta", "import_omitted_ids", '["a-9"]'),
            ("meta", "needs_flush", "true"),
        ]
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _with_sql("clean", orders, text=ONE)
    if sub == "empty_no_hash":
        orders = ["DELETE FROM issues", ("del_meta", "jsonl_content_hash")]
        return ["@bundle", "sync", "--flush-only", *fmt], _with_sql("clean", orders, text="")
    if sub == "nonempty_no_hash":
        orders = [("del_meta", "jsonl_content_hash")]
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _with_sql("clean", orders, text=ONE)
    if sub == "retention":
        days = rng.choice([0, 30, 9999])
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _stored("tomb", **{"metadata.json": json.dumps({"deletions_retention_days": days})})
    if sub == "cfg_nodb":
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _stored("clean", ONE, cfg="issue_prefix: zz\nno-db: true\n")
    if sub == "global_jsonl":
        return ["@bundle", "--jsonl", "sync", "--flush-only", *force, *fmt], _stored("clean", ONE)
    if sub == "meta_custom":
        files = _sql_db_files("clean", [
            "UPDATE issues SET title = 'CustomFlush', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
            "INSERT INTO dirty_issues (issue_id, marked_at) VALUES ('a-1', '2026-02-01 00:00:00')",
        ])
        custom = {"custom.db": files["beads.db"], "custom.jsonl": ONE, "metadata.json": json.dumps({"database": "custom.db", "jsonl_export": "custom.jsonl"})}
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _bundle(custom)
    if sub == "history_off":
        return ["@bundle", "sync", "--flush-only", *force, *fmt], _stored("dirty", cfg="issue_prefix: zz\nsync:\n  history_enabled: false\n")
    return ["@bundle", "sync", "--flush-only", "--manifest", *fmt], _stored("clean", ONE)


def _import_case(rng):
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    sub = rng.choice([
        "mixed", "dirty_db", "orphans_ok", "orphans_bad", "force_tomb",
        "rebuild_tomb", "rename_db", "rename_nodb", "coll_extref", "coll_id",
        "displaced_id", "comments_union", "dup_comments", "dangling_dep",
        "wisp_ephemeral", "cfg_nodb", "global_jsonl", "meta_custom",
    ])
    if sub == "mixed":
        txt = _jsonl(
            _canon("a-1", title="Updated", updated_at=T_MAR),
            _canon("b-2", title="Created", updated_at=T_FEB),
            _canon("a-wisp-1", title="Wisp", updated_at=T_FEB),
        )
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "dirty_db":
        txt = _jsonl(
            _canon("a-1", title="Updated", updated_at=T_MAR),
            _canon("b-2", title="NewFromJsonl", updated_at=T_FEB),
        )
        orders = [
            "UPDATE issues SET title = 'DirtyA1', updated_at = '2026-02-01T00:00:00+00:00', source_repo_path = '/keep/me' WHERE id = 'a-1'",
            ("dirty", "a-1", "2026-02-01 00:00:00"),
            ("meta", "needs_flush", "true"),
        ]
        return ["@bundle", "sync", "--import-only", *fmt], _with_sql("clean", orders, text=txt)
    if sub == "orphans_ok":
        mode = rng.choice(["strict", "resurrect", "skip", "allow"])
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR))
        return ["@bundle", "sync", "--import-only", "--orphans", mode, *fmt], _stored("clean", txt)
    if sub == "orphans_bad":
        mode = rng.choice(["bogus", "STRICT", "Allow"])
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR))
        return ["@bundle", "sync", "--import-only", "--orphans", mode, *fmt], _stored("clean", txt)
    if sub == "force_tomb":
        txt = _jsonl(_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), _canon("a-2", title="Resurrect", updated_at="2026-10-01T00:00:00Z"))
        return ["@bundle", "sync", "--import-only", "--force", *fmt], _stored("tomb", txt)
    if sub == "rebuild_tomb":
        txt = _jsonl(_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), _canon("a-2", title="Resurrect", updated_at="2026-10-01T00:00:00Z"))
        return ["@bundle", "sync", "--import-only", "--rebuild", *fmt], _stored("tomb", txt)
    if sub == "rename_db":
        rows = [_canon("old-1", title="Old 1", updated_at=T_FEB)]
        if rng.random() < 0.5:
            rows.append(_canon("zz-1", title="Already zz-1", updated_at=T_FEB))
        if rng.random() < 0.5:
            rows.append(_canon("old-old-2", title="Doubled", updated_at=T_FEB, dependencies=[{"issue_id": "old-old-2", "depends_on_id": "old-1", "type": "blocks", "created_at": T}]))
        flag = ["--force"] if rng.random() < 0.4 else []
        return ["@bundle", "sync", "--import-only", "--rename-prefix", *flag, *fmt], _stored("clean", _jsonl(*rows))
    if sub == "rename_nodb":
        rows = [_canon("old-1", title="Old 1"), _canon("zz-2", title="Keep")]
        if rng.random() < 0.5:
            rows.append(_canon("old-2", title="Collides"))
        return ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix", *fmt], _bundle({"issues.jsonl": _jsonl(*rows)})
    if sub == "coll_extref":
        orders = ["UPDATE issues SET external_ref = 'GH-1' WHERE id = 'a-1'"]
        txt = _jsonl(
            _canon("b-1", title="A-1", external_ref="GH-1", updated_at=T_MAR),
            _canon("b-2", title="B-2", updated_at=T_FEB, dependencies=[{"issue_id": "b-2", "depends_on_id": "b-1", "type": "blocks", "created_at": T}]),
        )
        return ["@bundle", "sync", "--import-only", *fmt], _with_sql("clean", orders, text=txt)
    if sub == "coll_id":
        txt = _jsonl(_canon("a-1", title="Different", created_at=T_MAY, updated_at=T_MAY))
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "displaced_id":
        txt = _jsonl(
            _canon("a-1", title="NewOwner", created_at=T_MAY, updated_at=T_MAY),
            _canon("a-reloc", title="A-1", created_at=T, updated_at=T),
        )
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "comments_union":
        c2 = {"id": 1, "issue_id": "a-1", "author": "bob", "text": "extra", "created_at": T_FEB}
        txt = _jsonl(_canon("a-1", title="A-1", updated_at=T_OLD, comments=[c2]))
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "dup_comments":
        c = {"id": 1, "issue_id": "a-1", "author": "alice", "text": "same", "created_at": T_FEB}
        c_dup = dict(c) if rng.random() < 0.7 else {"id": 1, "issue_id": "a-1", "author": "bob", "text": "diff", "created_at": T_FEB}
        txt = _jsonl(_canon("a-1", title="A-1", updated_at=T_MAR, comments=[c, c_dup]))
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "dangling_dep":
        dep_target = rng.choice(["missing-9", "external:gh-99"])
        txt = _jsonl(_canon("a-1", title="WithDep", updated_at=T_MAR, dependencies=[{"issue_id": "a-1", "depends_on_id": dep_target, "type": "blocks", "created_at": T}]))
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "wisp_ephemeral":
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR), _canon("a-2", title="Eph", ephemeral=True))
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", txt)
    if sub == "cfg_nodb":
        return ["@bundle", "sync", "--import-only", *fmt], _stored("clean", _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR)), cfg="issue_prefix: zz\nno-db: true\n")
    if sub == "global_jsonl":
        return ["@bundle", "--jsonl", "sync", "--import-only", *fmt], _stored("clean", _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR)))
    files = _sql_db_files("clean", [])
    custom = {
        "custom.db": files["beads.db"],
        "custom.jsonl": _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR)),
        "metadata.json": json.dumps({"database": "custom.db", "jsonl_export": "custom.jsonl"}),
    }
    return ["@bundle", "sync", "--import-only", *fmt], _bundle(custom)


def _reconcile_case(rng):
    dry = ["--dry-run"] if rng.random() < 0.45 else []
    q = ["-q"] if (not dry and rng.random() < 0.25) else []
    sub = rng.choice([
        "false_equal", "dirty_apply", "dangling_dep", "ext_dep",
        "skip_equal_diff", "skip_older_same", "db_only", "nodb", "global_jsonl",
        "err_json",
    ])
    if sub == "false_equal":
        txt = _jsonl(_canon("a-1", title="NewerInJsonl", updated_at=T_MAR))
        orders = [
            ("meta", "jsonl_content_hash", _content_hash(txt)),
            ("del_meta", "jsonl_fast_witness"),
            ("del_meta", "jsonl_row_hashes"),
        ]
        return ["@bundle", "sync", "--reconcile", *dry, *q], _with_sql("clean", orders, text=txt)
    if sub == "dirty_apply":
        txt = _jsonl(_canon("a-1", title="Newer", updated_at=T_MAR), _canon("b-2", title="Added", updated_at=T_FEB))
        orders = [
            "UPDATE issues SET title = 'LocalDirty', updated_at = '2026-02-01T00:00:00+00:00', source_repo_path = '/keep' WHERE id = 'a-1'",
            ("dirty", "a-1", "2026-02-01 00:00:00"),
        ]
        return ["@bundle", "sync", "--reconcile", *dry, *q], _with_sql("clean", orders, text=txt)
    if sub == "dangling_dep":
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR, dependencies=[{"issue_id": "a-1", "depends_on_id": "ghost-9", "type": "blocks", "created_at": T}]))
        return ["@bundle", "sync", "--reconcile", *dry, *q], _stored("clean", txt)
    if sub == "ext_dep":
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR, dependencies=[{"issue_id": "a-1", "depends_on_id": "external:jira-1", "type": "blocks", "created_at": T}]))
        return ["@bundle", "sync", "--reconcile", *dry, *q], _stored("clean", txt)
    if sub == "skip_equal_diff":
        txt = _jsonl(_canon("a-1", title="DivergentSameTs", updated_at=T))
        return ["@bundle", "sync", "--reconcile", *dry, *q], _stored("clean", txt)
    if sub == "skip_older_same":
        orders = ["UPDATE issues SET updated_at = '2026-03-01T00:00:00+00:00' WHERE id = 'a-1'"]
        return ["@bundle", "sync", "--reconcile", *dry, *q], _with_sql("clean", orders, text=ONE)
    if sub == "db_only":
        orders = [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
            "VALUES ('a-2', 'OnlyInDb', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', '.', 0, 0)"
        ]
        return ["@bundle", "sync", "--reconcile", *dry, *q], _with_sql("clean", orders, text=ONE)
    if sub == "nodb":
        return ["@bundle", "sync", "--reconcile", "--no-db", *dry, *q], _bundle({"issues.jsonl": ONE})
    if sub == "global_jsonl":
        return ["@bundle", "--jsonl", "sync", "--reconcile", *dry, *q], _stored("clean", ONE)
    bad = rng.choice(["{bad\n", ONE + "=======\n", ONE + ONE])
    return ["@bundle", "sync", "--reconcile", *dry, "--json"], _stored("clean", bad)


def _merge_case(rng):
    strategy = rng.choice([[], ["--force-db"], ["--force-jsonl"], ["--force"]])
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    base_a1 = _jsonl(_canon("a-1", title="A-1", updated_at=T))
    base_old = _jsonl(_canon("a-1", title="Base", updated_at=T_OLD))
    sub = rng.choice([
        "del_ext_open", "del_ext_closed", "del_ext_local_mod",
        "coll_local_wins_dep", "coll_ext_wins", "coll_already_reloc",
        "comments_wrap", "ambig_older", "bad_actor", "keep_srcpath",
        "retention", "global_jsonl", "tomb_winner",
    ])
    if sub == "del_ext_open":
        actor = ["--actor", rng.choice(["alice", "bob"])] if rng.random() < 0.5 else []
        orders = ["UPDATE issues SET status = 'closed', closed_at = '2026-01-10T00:00:00+00:00', close_reason = 'done', updated_at = '2026-01-10T00:00:00+00:00' WHERE id = 'a-1'"]
        b = _jsonl(_canon("a-1", title="A-1", status="closed", closed_at="2026-01-10T00:00:00Z", close_reason="done", updated_at="2026-01-10T00:00:00Z"))
        return ["@bundle", "sync", "--merge", "--force-jsonl", *actor, *fmt], _with_sql("clean", orders, text="", **{"beads.base.jsonl": b})
    if sub == "del_ext_closed":
        orders = ["UPDATE issues SET status = 'closed', closed_at = '2026-01-10T00:00:00+00:00', close_reason = 'done', updated_at = '2026-01-10T00:00:00+00:00' WHERE id = 'a-1'"]
        b = _jsonl(_canon("a-1", title="A-1", status="closed", closed_at="2026-01-10T00:00:00Z", close_reason="done", updated_at="2026-01-10T00:00:00Z"))
        return ["@bundle", "sync", "--merge", "--force-jsonl", *fmt], _with_sql("clean", orders, text="", **{"beads.base.jsonl": b})
    if sub == "del_ext_local_mod":
        orders = ["UPDATE issues SET title = 'LocalEdit', status = 'closed', closed_at = '2026-01-10T00:00:00+00:00', updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'"]
        b = _jsonl(_canon("a-1", title="A-1", status="closed", closed_at="2026-01-10T00:00:00Z", updated_at="2026-01-10T00:00:00Z"))
        return ["@bundle", "sync", "--merge", *strategy, *fmt], _with_sql("clean", orders, text="", **{"beads.base.jsonl": b})
    if sub == "coll_local_wins_dep":
        txt = _jsonl(
            _canon("a-1", title="Other", created_at=T_MAY, updated_at=T_MAY),
            _canon("b-2", title="Follower", created_at=T_MAY, updated_at=T_MAY, dependencies=[{"issue_id": "b-2", "depends_on_id": "a-1", "type": "blocks", "created_at": T_MAY}]),
        )
        return ["@bundle", "sync", "--merge", *strategy, *fmt], _stored("clean", txt, **{"beads.base.jsonl": base_a1})
    if sub == "coll_ext_wins":
        txt = _jsonl(_canon("a-1", title="OlderExt", created_at=T_OLD, updated_at=T_OLD))
        return ["@bundle", "sync", "--merge", *strategy, *fmt], _stored("clean", txt, **{"beads.base.jsonl": base_old})
    if sub == "coll_already_reloc":
        orders = [
            "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
            "VALUES ('a-reloc', 'Other', 'open', 2, 'task', '2026-05-01T00:00:00+00:00', '2026-05-01T00:00:00+00:00', '.', 0, 0)"
        ]
        txt = _jsonl(_canon("a-1", title="Other", created_at=T_MAY, updated_at=T_MAY))
        return ["@bundle", "sync", "--merge", *strategy, *fmt], _with_sql("clean", orders, text=txt, **{"beads.base.jsonl": base_a1})
    if sub == "comments_wrap":
        c2 = {"id": 1, "issue_id": "a-1", "author": "bob", "text": "wrap", "created_at": T_WRAP}
        orders = [
            "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'local', '2026-02-01T00:00:00+00:00')",
            "UPDATE issues SET updated_at = '2026-02-01T00:00:00+00:00' WHERE id = 'a-1'",
        ]
        txt = _jsonl(_canon("a-1", title="A-1", updated_at=T_WRAP, comments=[c2]))
        return ["@bundle", "sync", "--merge", *fmt], _with_sql("clean", orders, text=txt, **{"beads.base.jsonl": base_a1})
    if sub == "ambig_older":
        txt = _jsonl(_canon("a-1", title="Stale", updated_at=T_OLD))
        return ["@bundle", "sync", "--merge", *strategy, *fmt], _stored("clean", txt, **{"beads.base.jsonl": base_a1})
    if sub == "bad_actor":
        actor = rng.choice(["", "   ", " alice", "bob "])
        return ["@bundle", "sync", "--merge", "--force-jsonl", "--actor", actor, *fmt], _stored("clean", "", **{"beads.base.jsonl": base_a1})
    if sub == "keep_srcpath":
        orders = ["UPDATE issues SET source_repo_path = '/machine/local' WHERE id = 'a-1'"]
        txt = _jsonl(_canon("a-1", title="ExtEdit", updated_at=T_MAR))
        return ["@bundle", "sync", "--merge", *fmt], _with_sql("clean", orders, text=txt, **{"beads.base.jsonl": base_a1})
    if sub == "retention":
        return ["@bundle", "sync", "--merge", "--force-db", *fmt], _stored("tomb", **{"beads.base.jsonl": base_a1, "metadata.json": json.dumps({"deletions_retention_days": 30})})
    if sub == "global_jsonl":
        return ["@bundle", "--jsonl", "sync", "--merge", *strategy, *fmt], _stored("clean", _jsonl(_canon("a-1", title="Ext", updated_at=T_MAR)), **{"beads.base.jsonl": base_a1})
    return ["@bundle", "sync", "--merge", *strategy, *fmt], _stored("tomb", _jsonl(_canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), _canon("a-2", title="Live", updated_at=T_MAR)), **{"beads.base.jsonl": base_a1})


def _status_case(rng):
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    sub = rng.choice([
        "combined", "unimported", "wisp_drift", "torn_wal", "lone_shm",
        "zero_journal", "stale_lock", "fresh_lock", "empty_db_no_file",
        "cfg_nodb", "meta_custom",
    ])
    if sub == "combined":
        return ["@bundle", "sync", "--status", *fmt], _stored("dirty", _jsonl(_canon("a-1", title="Ext", updated_at=T_MAR)))
    if sub == "unimported":
        orders = [("meta", "jsonl_unimported_source", "true")]
        return ["@bundle", "sync", "--status", *fmt], _with_sql("clean", orders, text=ONE)
    if sub == "wisp_drift":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE + _jsonl(_canon("a-wisp-1", title="W")))
    if sub == "torn_wal":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE, **{"beads.db-wal": "hex:" + "00" * rng.choice([1, 16, 31])})
    if sub == "lone_shm":
        files = {k: v for k, v in DATABASES["clean"].items() if k != "beads.db-wal"}
        files["issues.jsonl"] = ONE
        files["beads.db-shm"] = "hex:" + "00" * 32
        return ["@bundle", "sync", "--status", *fmt], _bundle(files)
    if sub == "zero_journal":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE, **{"beads.db-journal": ""})
    if sub == "stale_lock":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE, **{".beads.lock": "old:"})
    if sub == "fresh_lock":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE, **{".beads.lock": ""})
    if sub == "empty_db_no_file":
        files = _sql_db_files("clean", ["DELETE FROM issues"])
        files.pop("issues.jsonl", None)
        return ["@bundle", "sync", "--status", *fmt], _bundle(files)
    if sub == "cfg_nodb":
        return ["@bundle", "sync", "--status", *fmt], _stored("clean", ONE, cfg="issue_prefix: zz\nno-db: true\n")
    files = _sql_db_files("clean", [])
    return ["@bundle", "sync", "--status", *fmt], _bundle({"custom.db": files["beads.db"], "custom.jsonl": ONE, "metadata.json": json.dumps({"database": "custom.db", "jsonl_export": "custom.jsonl"})})


def _other_case(rng):
    sub = rng.choice(["skip_dirty_q", "mig_srcpath_q", "mig_dupref", "wit_empty_q", "wit_base_mark", "add_empty_db", "val_conflict"])
    if sub == "skip_dirty_q":
        txt = _jsonl(_canon("a-1", title="Upd", updated_at=T_MAR)) + "{bad\n"
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", "-q"], _stored("dirty", txt)
    if sub == "mig_srcpath_q":
        orders = ["UPDATE issues SET source_repo_path = '/old/path' WHERE id = 'a-1'"]
        return ["@bundle", "sync", "--migrate-source-repo-path", "--dry-run", "-q"], _with_sql("settled", orders)
    if sub == "mig_dupref":
        txt = _jsonl(_canon("a-1", external_ref="r-1"), _canon("b-2", external_ref="r-1"))
        return ["@bundle", "sync", "--migrate-source-repo-path", "--json"], _stored("clean", txt)
    if sub == "wit_empty_q":
        return ["@bundle", "sync", "--witness", "-q"], _stored("clean", "")
    if sub == "wit_base_mark":
        return ["@bundle", "sync", "--witness", "--json"], _stored("clean", ONE, **{"beads.base.jsonl": ONE + "=======\n"})
    if sub == "add_empty_db":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", "--json"], _bundle({"beads.db": "", "issues.jsonl": ONE})
    flags = rng.choice([
        ["--flush-only", "--skip-invalid-records"],
        ["--status", "--apply"],
        ["--reconcile-additive", "--force-db"],
        ["--migrate-source-repo-path", "--skip-invalid-records"],
        ["--flush-only", "--rebuild"],
    ])
    return ["@bundle", "sync", *flags], _stored("clean", ONE)


def case(rng, folder):
    r = rng.random()
    if r < 0.22:
        return _flush_case(rng)
    if r < 0.46:
        return _import_case(rng)
    if r < 0.62:
        return _reconcile_case(rng)
    if r < 0.82:
        return _merge_case(rng)
    if r < 0.92:
        return _status_case(rng)
    return _other_case(rng)
