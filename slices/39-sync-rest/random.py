"""Random workspaces and commands for slice 39-sync-rest (round 2)."""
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

T = "2026-01-02T03:04:05Z"
T_OLD = "2026-01-01T00:00:00Z"
T_FEB = "2026-02-01T00:00:00Z"
T_MAR = "2026-03-01T00:00:00Z"
T_APR = "2026-04-01T00:00:00Z"
T_FUT = "2027-01-01T00:00:00Z"
ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
HEX_CHARS = "0123456789abcdef"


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


def _bundle(files):
    base = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in files.items():
        base[k if k.startswith(".beads/") else f".beads/{k}"] = v
    return json.dumps(base).encode()


def _stored(kind, text=None, **more):
    files = dict(DATABASES[kind])
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files)


def _with_sql(base_kind, orders, text=None, **more):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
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
    return _bundle(files)


def _sql_ts(rng, ts):
    """Mix Z and +00:00 in SQLite rows to exercise both formats."""
    if rng.random() < 0.5 and ts.endswith("Z"):
        return ts[:-1] + "+00:00"
    return ts


def _merge_case(rng):
    strategy = rng.choice([[], ["--force-db"], ["--force-jsonl"], ["--force"]])
    fmt = rng.choice([[], ["--json"], ["--robot"], ["-q"]])
    actor = ["--actor", rng.choice(["alice", "bob"])] if rng.random() < 0.25 else []
    args = ["@bundle", "sync", "--merge", *strategy, *actor, *fmt]
    kind = rng.choice([
        "both_title", "both_title", "both_prio", "both_status", "diff_field",
        "local_only", "ext_only", "same_edit", "new_both", "ambig",
        "del_local", "del_vs_mod", "del_ext_empty", "del_ext_partial",
        "tomb_prot", "comments_only", "comments_both", "id_collision",
        "no_base_conv", "missing_jsonl", "nodb", "bad_input",
    ])
    base_a1 = _jsonl(_canon("a-1", title="A-1", updated_at=T))
    base_old = _jsonl(_canon("a-1", title="Base", updated_at=T_OLD))

    if kind == "both_title":
        lt = rng.choice([T_FEB, T_MAR, T_APR, T_FUT])
        rt = rng.choice([T_FEB, T_MAR, T_APR])
        ltitle = rng.choice(["LocalTitle", "DB Edit", "Title #1"])
        rtitle = rng.choice(["ExtTitle", "JSONL Edit", "Title #2"])
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET title = '{ltitle}', updated_at = '{_sql_ts(rng, lt)}' WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title=rtitle, updated_at=rt)),
            **{"beads.base.jsonl": base_old},
        )
        return args, data

    if kind == "both_prio":
        lp = rng.choice([0, 1, 3, 4])
        rp = rng.choice([0, 1, 3, 4])
        if lp == rp:
            rp = (lp + 1) % 5
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET priority = {lp}, updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title="Base", priority=rp, updated_at=T_MAR)),
            **{"beads.base.jsonl": base_old},
        )
        return args, data

    if kind == "both_status":
        ls = rng.choice(["in_progress", "blocked", "deferred"])
        rs = rng.choice(["in_progress", "blocked", "deferred"])
        if ls == rs:
            rs = "blocked" if ls != "blocked" else "in_progress"
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET status = '{ls}', updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title="Base", status=rs, updated_at=T_MAR)),
            **{"beads.base.jsonl": base_old},
        )
        return args, data

    if kind == "diff_field":
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET title = 'LocalTitle', updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title="Base", description=rng.choice(["ExtDesc", "Details"]), updated_at=T_MAR)),
            **{"beads.base.jsonl": base_old},
        )
        return args, data

    if kind == "local_only":
        ltitle = rng.choice(["LocalOnly", "SoloDB"])
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET title = '{ltitle}', updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'"],
            text=base_a1,
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "ext_only":
        rtitle = rng.choice(["ExtOnly", "SoloJSONL"])
        data = _stored(
            "clean",
            _jsonl(_canon("a-1", title=rtitle, updated_at=T_MAR)),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "same_edit":
        data = _with_sql(
            "clean",
            [f"UPDATE issues SET title = 'SameEdit', updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title="SameEdit", updated_at=T_MAR)),
            **{"beads.base.jsonl": base_old},
        )
        return args, data

    if kind == "new_both":
        data = _with_sql(
            "clean",
            [
                "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
                f"VALUES ('a-2', 'LocalNew', 'open', 2, 'task', '{_sql_ts(rng, T)}', '{_sql_ts(rng, T_FEB)}', '.', 0, 0)"
            ],
            text=base_a1 + _jsonl(_canon("b-3", title="ExtNew", updated_at=T_MAR)),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "ambig":
        data = _stored(
            "clean",
            _jsonl(_canon("a-1", title="ExtStale", updated_at=rng.choice([T_OLD, T]))),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "del_local":
        data = _with_sql("clean", ["DELETE FROM issues WHERE id = 'a-1'"], text=base_a1, **{"beads.base.jsonl": base_a1})
        return args, data

    if kind == "del_vs_mod":
        data = _with_sql(
            "clean",
            ["DELETE FROM issues WHERE id = 'a-1'"],
            text=_jsonl(_canon("a-1", title="ExtMod", updated_at=T_MAR)),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "del_ext_empty":
        return args, _stored("clean", "", **{"beads.base.jsonl": base_a1})

    if kind == "del_ext_partial":
        two = _jsonl(_canon("a-1", title="A-1"), _canon("a-2", title="A-2"))
        data = _with_sql(
            "clean",
            [
                "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
                f"VALUES ('a-2', 'A-2', 'open', 2, 'task', '{_sql_ts(rng, T)}', '{_sql_ts(rng, T)}', '.', 0, 0)"
            ],
            text=base_a1,
            **{"beads.base.jsonl": two},
        )
        return args, data

    if kind == "tomb_prot":
        data = _stored(
            "tomb",
            _jsonl(
                _canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"),
                _canon("a-2", title="Resurrect", updated_at="2026-10-01T00:00:00Z"),
            ),
            **{
                "beads.base.jsonl": _jsonl(
                    _canon("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"),
                    _canon("a-2", title="A-2", updated_at=T),
                )
            },
        )
        return args, data

    if kind == "comments_only":
        c2 = {"id": 1, "issue_id": "a-1", "author": "bob", "text": rng.choice(["from jsonl", "note b"]), "created_at": T_MAR}
        data = _with_sql(
            "clean",
            [
                f"INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'from db', '{_sql_ts(rng, T_FEB)}')",
                f"UPDATE issues SET updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'",
            ],
            text=_jsonl(_canon("a-1", title="A-1", updated_at=T_MAR, comments=[c2])),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "comments_both":
        c2 = {"id": 1, "issue_id": "a-1", "author": "bob", "text": "from jsonl", "created_at": T_MAR}
        data = _with_sql(
            "clean",
            [
                f"INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'from db', '{_sql_ts(rng, T_FEB)}')",
                f"UPDATE issues SET title = 'LocalTitle', updated_at = '{_sql_ts(rng, T_FEB)}' WHERE id = 'a-1'",
            ],
            text=_jsonl(_canon("a-1", title="ExtTitle", updated_at=T_MAR, comments=[c2])),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "id_collision":
        created = rng.choice(["2026-05-01T00:00:00Z", "2026-06-01T00:00:00Z"])
        data = _stored(
            "clean",
            _jsonl(_canon("a-1", title=rng.choice(["Other", "CloneB"]), created_at=created, updated_at=created)),
            **{"beads.base.jsonl": base_a1},
        )
        return args, data

    if kind == "no_base_conv":
        return args, _stored("clean", _jsonl(_canon("a-1", title="ExtConv", updated_at=T_MAR)))

    if kind == "missing_jsonl":
        files = dict(CLEAN_NO_FILE)
        if rng.random() < 0.6:
            files["beads.base.jsonl"] = base_a1
        return args, _bundle(files)

    if kind == "nodb":
        row = _canon("a-1", title="Ext") if rng.random() < 0.5 else _issue("a-1", title="Ext")
        return ["@bundle", "sync", "--merge", "--no-db", *strategy, *fmt], _bundle({"issues.jsonl": _jsonl(row), "beads.base.jsonl": base_old})

    sub = rng.choice(["mark", "bad_json", "base_bad", "base_link"])
    if sub == "mark":
        return args, _stored("clean", base_a1 + "=======\n", **{"beads.base.jsonl": base_a1})
    if sub == "bad_json":
        return args, _stored("clean", "{bad\n", **{"beads.base.jsonl": base_a1})
    if sub == "base_bad":
        return args, _stored("clean", base_a1, **{"beads.base.jsonl": "{bad\n"})
    return args, _stored("clean", base_a1, **{"beads.base.jsonl": "link:other", "other": base_a1})


def _skip_invalid_case(rng):
    sub = rng.choice(["salvage_q", "salvage_q", "shortcut_text", "dup_ref_err", "mark", "missing", "nodb_bad", "symlink"])
    if sub == "salvage_q":
        valid = [ONE]
        if rng.random() < 0.5:
            valid.append(_issue("b-2", title=rng.choice(["Extra", "New Item"]), updated_at=T_MAR) + "\n")
        bad_pool = ["{bad json\n", "not-json\n", _issue("a-1", title="Dup") + "\n", _issue("a-9", title="") + "\n", _issue("") + "\n"]
        lines = valid + [rng.choice(bad_pool) for _ in range(rng.randint(1, 2))]
        if rng.random() < 0.3:
            lines.insert(0, "\n")
            lines.append("  \n")
        txt = "".join(lines)
        kind = rng.choice(["clean", "dirty", "rich", "alone"])
        data = _bundle({"issues.jsonl": txt}) if kind == "alone" else _stored(kind, txt)
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", "-q"], data
    if sub == "shortcut_text":
        txt = ONE + rng.choice(["{bad\n", "broken\n"])
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records"], _stored("clean", txt)
    if sub == "dup_ref_err":
        txt = _jsonl(_issue("a-1", external_ref="r-1"), _issue("b-2", external_ref="r-1")) + "{bad\n"
        fmt = rng.choice([["-q"], ["--json"]])
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", *fmt], _stored("clean", txt)
    if sub == "mark":
        txt = rng.choice([ONE + "=======\n", "{bad\n=======\n"])
        fmt = rng.choice([[], ["--json"]])
        nodb = ["--no-db"] if rng.random() < 0.3 else []
        data = _bundle({"issues.jsonl": txt}) if nodb else _stored("clean", txt)
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", *nodb, *fmt], data
    if sub == "missing":
        fmt = rng.choice([["-q"], ["--json"]])
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", *fmt], _bundle(CLEAN_NO_FILE)
    if sub == "nodb_bad":
        fmt = rng.choice([[], ["--json"], ["-q"]])
        return ["@bundle", "sync", "--import-only", "--skip-invalid-records", "--no-db", *fmt], _bundle({"issues.jsonl": ONE + "{bad\n"})
    return ["@bundle", "sync", "--import-only", "--skip-invalid-records"], _stored("clean", "link:other", **{"other": ONE + "{bad\n"})


def _additive_case(rng):
    sha = "".join(rng.choice(HEX_CHARS) for _ in range(64))
    fmt = rng.choice([[], ["--json"]])
    sub = rng.choice(["dry_nodb", "dry_alone", "dry_missing", "dry_bad", "dry_mark", "dry_res", "apply_wrong", "apply_missing", "apply_nodb"])
    if sub == "dry_nodb":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", "--no-db", *fmt], _bundle({"issues.jsonl": ONE})
    if sub == "dry_alone":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", *fmt], _bundle({"issues.jsonl": ONE})
    if sub == "dry_missing":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", *fmt], _bundle(CLEAN_NO_FILE)
    if sub == "dry_bad":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", *fmt], _stored("clean", "{bad\n")
    if sub == "dry_mark":
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", *fmt], _stored("clean", ONE + "=======\n")
    if sub == "dry_res":
        rid = rng.choice(["z-9", "a-1"])
        return ["@bundle", "sync", "--reconcile-additive", "--dry-run", "--resolve-source-id", rid, *fmt], _stored("clean", ONE)
    if sub == "apply_wrong":
        q = rng.choice([[], ["--json"], ["-q"]])
        return ["@bundle", "sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", sha, *q], _stored("clean", ONE)
    if sub == "apply_missing":
        return ["@bundle", "sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", sha], _bundle(CLEAN_NO_FILE)
    data = _stored("clean", ONE) if rng.random() < 0.5 else _bundle({"issues.jsonl": ONE})
    return ["@bundle", "sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", sha, "--no-db"], data


def _manifest_case(rng):
    sub = rng.choice(["clean_noop", "nodb_noop", "symlink", "dir", "bad_policy", "jsonl_link"])
    if sub == "clean_noop":
        fmt = rng.choice([[], ["--json"], ["-q"]])
        return ["@bundle", "sync", "--flush-only", "--manifest", *fmt], _stored("clean", ONE)
    if sub == "nodb_noop":
        fmt = rng.choice([["-q"], ["--json"]])
        return ["@bundle", "sync", "--flush-only", "--manifest", "--no-db", *fmt], _bundle({"issues.jsonl": ONE})
    if sub == "symlink":
        fmt = rng.choice([[], ["--json"], ["-q"]])
        nodb = ["--no-db"] if rng.random() < 0.3 else []
        data = _bundle({"issues.jsonl": ONE, ".manifest.json": "link:other", "other": "x"}) if nodb else _stored("clean", ONE, **{".manifest.json": "link:other", "other": "x"})
        return ["@bundle", "sync", "--flush-only", "--force", "--manifest", *nodb, *fmt], data
    if sub == "dir":
        return ["@bundle", "sync", "--flush-only", "--force", "--manifest", "-q"], _stored("clean", ONE, **{".manifest.json/x": "1"})
    if sub == "bad_policy":
        fmt = rng.choice([["-q"], ["--json"]])
        return ["@bundle", "sync", "--flush-only", "--force", "--manifest", "--error-policy", "bogus", *fmt], _stored("clean", ONE)
    return ["@bundle", "sync", "--flush-only", "--force", "--manifest", "-q"], _stored("clean", "link:other", **{"other": ONE})


def _reconcile_json_case(rng):
    dry = ["--dry-run"] if rng.random() < 0.6 else []
    fmt = rng.choice([["--json"], ["--robot"]])
    sub = rng.choice(["missing", "mark", "bad", "dup_id", "dup_ref", "nodb_bad"])
    if sub == "missing":
        return ["@bundle", "sync", "--reconcile", *dry, *fmt], _bundle(CLEAN_NO_FILE)
    if sub == "mark":
        return ["@bundle", "sync", "--reconcile", *dry, *fmt], _stored("clean", ONE + "=======\n")
    if sub == "bad":
        return ["@bundle", "sync", "--reconcile", *dry, *fmt], _stored("clean", "{bad\n")
    if sub == "dup_id":
        return ["@bundle", "sync", "--reconcile", *dry, *fmt], _stored("clean", ONE + _issue("a-1", title="Dup") + "\n")
    if sub == "dup_ref":
        txt = _jsonl(_issue("a-1", external_ref="r-1"), _issue("b-2", external_ref="r-1"))
        return ["@bundle", "sync", "--reconcile", *dry, *fmt], _stored("clean", txt)
    return ["@bundle", "sync", "--reconcile", *dry, "--no-db", *fmt], _bundle({"issues.jsonl": "{bad\n"})


def _witness_or_migrate_case(rng):
    if rng.random() < 0.5:
        sub = rng.choice(["q_ok", "missing", "mark", "jsonl_link", "base_link"])
        if sub == "q_ok":
            extra = []
            if rng.random() < 0.5:
                extra += ["--witness-chunk-lines", str(rng.randint(1, 5))]
            if rng.random() < 0.5:
                extra += ["--witness-parallelism", str(rng.randint(1, 4))]
            nodb = ["--no-db"] if rng.random() < 0.3 else []
            txt = ONE + (_issue("a-2") + "\n" if rng.random() < 0.5 else "")
            more = {"beads.base.jsonl": ONE} if rng.random() < 0.4 else {}
            data = _bundle({"issues.jsonl": txt, **more}) if nodb else _stored("clean", txt, **more)
            return ["@bundle", "sync", "--witness", *extra, *nodb, "-q"], data
        fmt = rng.choice([[], ["--json"]])
        if sub == "missing":
            return ["@bundle", "sync", "--witness", *fmt], _bundle(CLEAN_NO_FILE)
        if sub == "mark":
            return ["@bundle", "sync", "--witness", *fmt], _stored("clean", ONE + "=======\n")
        if sub == "jsonl_link":
            return ["@bundle", "sync", "--witness", *fmt], _stored("clean", "link:other", **{"other": ONE})
        return ["@bundle", "sync", "--witness", *fmt], _stored("clean", ONE, **{"beads.base.jsonl": "link:other", "other": ONE})

    sha = "".join(rng.choice(HEX_CHARS) for _ in range(64))
    sub = rng.choice(["dry_q_settled", "nodb_q_canon", "div", "apply_wrong", "mark", "bad"])
    fmt = rng.choice([[], ["--json"]])
    if sub == "dry_q_settled":
        return ["@bundle", "sync", "--migrate-source-repo-path", "--dry-run", "-q"], _stored("settled")
    if sub == "nodb_q_canon":
        return ["@bundle", "sync", "--migrate-source-repo-path", "--no-db", "-q"], _bundle({"issues.jsonl": _jsonl(_canon("a-1", title="A-1"))})
    if sub == "div":
        nodb = ["--no-db"] if rng.random() < 0.35 else []
        data = _bundle({"issues.jsonl": ONE}) if nodb else _stored("clean", ONE)
        return ["@bundle", "sync", "--migrate-source-repo-path", *nodb, *fmt], data
    if sub == "apply_wrong":
        nodb = ["--no-db"] if rng.random() < 0.35 else []
        data = _bundle({"issues.jsonl": ONE}) if nodb else _stored("settled")
        return ["@bundle", "sync", "--migrate-source-repo-path", "--apply", "--expect-plan-sha256", sha, *nodb, *fmt], data
    if sub == "mark":
        return ["@bundle", "sync", "--migrate-source-repo-path", *fmt], _stored("clean", ONE + "=======\n")
    return ["@bundle", "sync", "--migrate-source-repo-path", *fmt], _stored("clean", "{bad\n")


def case(rng, folder):
    r = rng.random()
    if r < 0.55:
        return _merge_case(rng)
    if r < 0.70:
        return _skip_invalid_case(rng)
    if r < 0.78:
        return _additive_case(rng)
    if r < 0.86:
        return _manifest_case(rng)
    if r < 0.93:
        return _reconcile_json_case(rng)
    return _witness_or_migrate_case(rng)
