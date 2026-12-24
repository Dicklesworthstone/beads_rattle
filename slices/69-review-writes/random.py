"""Randomized generator for slice 69-review-writes (`comments add`, `update`, `create`, `close`, S89)."""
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

T0 = "2026-01-02T03:04:05Z"
T1 = "2026-01-05T00:00:00Z"

TITLES = [
    "Alpha Task",
    "Beta Bug",
    "Gamma Spec",
    "Exact Target",
    "Dup Title",
    "日本語 🚀",
    "Title\tWith\nCtrl",
]
TEXTS = [
    "hello world",
    "  keep spaces\t",
    'a "b" \\ c',
    "- dashed line\nsecond line",
    "日本語 🎉\nline2",
    "short",
    "A much longer multi-word description covering several requirements and design details.",
]
LABELS = ["alpha", "beta", "gamma", "p-1", "x_y", "ns:tag"]
STATUSES = ["open", "in_progress", "deferred", "blocked", "closed", "tombstone", "in_review"]
UPDATE_STATUSES = ["open", "in_progress", "inprogress", "deferred", "blocked", "triage", "closed", "tombstone"]
TYPES = ["task", "bug", "feature", "epic", "chore", "spike"]
PRIOS = ["0", "1", "2", "3", "4", "P0", "P1", "P2", "+1"]
ACTORS = ["alice", "bob", "carol", ""]
DEP_TYPES = ["blocks", "blocked-by", "related", "discovered-from", "conditional-blocks", "waits-for"]


def _row_hashes_json(text):
    pairs = {}
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        obj = json.loads(s)
        pairs[obj["id"]] = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return json.dumps(dict(sorted(pairs.items())), separators=(",", ":"))


def _make_issue(iid, title, status="open", priority=2, issue_type="task", **extra):
    row = {
        "id": iid,
        "title": title,
        "status": status,
        "priority": priority,
        "issue_type": issue_type,
        "created_at": extra.pop("created_at", T0),
        "updated_at": extra.pop("updated_at", T0),
    }
    if status == "closed":
        row.setdefault("closed_at", T0)
        row.setdefault("close_reason", "old")
    if status == "tombstone":
        row.setdefault("deleted_at", T0)
        row.setdefault("deleted_by", "br")
    row.update(extra)
    return row


def _jsonl(rows):
    return "".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in rows)


_DB_CACHE = {}


def _zdb_bundle(key, orders, text):
    if key in _DB_CACHE:
        return _DB_CACHE[key]
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": text}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()
        rh = _row_hashes_json(text)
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
            files[f".beads/{name}"] = "zhex:" + zlib.compress((p / name).read_bytes(), 9).hex()
    raw = json.dumps(files).encode("utf-8")
    _DB_CACHE[key] = raw
    return raw


def _stored_clean_bundle(text):
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": text}
    for name, ref in DATABASES["clean"].items():
        files[f".beads/{name}"] = ref
    return json.dumps(files).encode("utf-8")


def _random_tracker(rng):
    n = rng.randint(2, 5)
    ids = [f"a-{i}" for i in range(1, n + 1)]
    rows = []
    for idx, iid in enumerate(ids):
        st = rng.choice(["open", "open", "open", "in_progress", "closed", "deferred", "tombstone"])
        if idx == 0:
            st = rng.choice(["open", "in_progress"])
        extra = {}
        if st == "in_progress" and rng.random() < 0.7:
            extra["assignee"] = rng.choice(["alice", "bob", "   "])
        if st == "deferred":
            extra["defer_until"] = rng.choice(["2026-12-01T00:00:00Z", "2026-09-21T14:13:20Z", "2026-09-21T14:13:19Z"])
        if rng.random() < 0.45:
            extra["labels"] = sorted(set(rng.sample(LABELS, rng.randint(1, 3))))
        if rng.random() < 0.35:
            extra["description"] = rng.choice(TEXTS)
        if rng.random() < 0.35:
            extra["notes"] = rng.choice(["line one\nline two", "trailing\n", "single"])
        if rng.random() < 0.35:
            extra["acceptance_criteria"] = "- [ ] item one\n- [x] item two\n- [ ] item three"
        if rng.random() < 0.25 and idx > 0:
            target = ids[rng.randint(0, idx - 1)]
            kind = rng.choice(["blocks", "parent-child", "related", "conditional-blocks"])
            extra["dependencies"] = [{"issue_id": iid, "depends_on_id": target, "type": kind, "created_at": T0}]
        if rng.random() < 0.25:
            extra["comments"] = [{
                "id": idx + 1,
                "issue_id": iid,
                "author": "bob",
                "text": "prior note",
                "created_at": T0,
            }]
        title = rng.choice(TITLES)
        rows.append(_make_issue(
            iid,
            title,
            status=st,
            priority=rng.randint(0, 4),
            issue_type=rng.choice(["task", "bug", "feature", "epic"]),
            created_at=rng.choice([T0, T1]),
            **extra,
        ))
    return ids, rows, _jsonl(rows)


def _format_prefix_and_flags(rng, allow_tty=True):
    r = rng.random()
    if r < 0.45:
        return [], ["--json"]
    if r < 0.70:
        return [], []
    if r < 0.82:
        return [], ["-q"]
    if r < 0.92:
        return ["@TOON_DEFAULT_FORMAT=toon"], []
    if allow_tty:
        return ["@tty", "@COLUMNS=80"], []
    return [], ["--json"]


def _case_comments_add(rng):
    ids, _, text = _random_tracker(rng)
    one_text = _jsonl([_make_issue("a-1", "A-1")])
    if rng.random() < 0.15:
        data = _zdb_bundle(
            "seq40",
            ["DELETE FROM sqlite_sequence WHERE name = 'comments'", "INSERT INTO sqlite_sequence (name, seq) VALUES ('comments', 40)"],
            one_text,
        )
        return ["@bundle", "comments", "add", "a-1", rng.choice(["after seq", "hello"]), "--json"], data
    if rng.random() < 0.15:
        data = _stored_clean_bundle(one_text)
        args = ["@bundle", "comments", "add", "a-1", "on clean db", "--json"]
        if rng.random() < 0.5:
            args.append("--no-auto-flush")
        return args, data

    env, fmt = _format_prefix_and_flags(rng)
    cmd = [rng.choice(["comments", "comment"]), "add", rng.choice(ids + ["A-1", "a-404"])]
    r = rng.random()
    if r < 0.35:
        cmd += [rng.choice(["-m", "--message", "--content"]), rng.choice(TEXTS + ["   "])]
    elif r < 0.55 and "@tty" not in env:
        env.append("@stdin=" + rng.choice(["from stdin\nline 2", "   "]))
        cmd += ["-f", "-"]
    elif r < 0.75:
        cmd += ["hello", "world"]
    else:
        cmd += fmt + ["--", "--not-a-flag", "tail"]
        fmt = []
    if rng.random() < 0.3:
        cmd += ["--author", rng.choice(["carol", "   ", "é" * 100])]
    if rng.random() < 0.25:
        cmd += ["--actor", rng.choice(["dave", "alice"])]
    if rng.random() < 0.15:
        env.append("@clock=1790000000.123456789")
    if rng.random() < 0.15:
        cmd.append("--no-db")
    return env + cmd + fmt, text.encode("utf-8")


def _case_update(rng):
    ids, _, text = _random_tracker(rng)
    one_text = _jsonl([_make_issue("a-1", "A-1")])
    if rng.random() < 0.12:
        data = _stored_clean_bundle(one_text)
        args = ["@bundle", "update", "a-1", "--status", "in_progress", "--json"]
        if rng.random() < 0.5:
            args.append("--no-auto-flush")
        return args, data

    env, fmt = _format_prefix_and_flags(rng)
    targets = [rng.choice(ids)]
    if rng.random() < 0.25:
        targets.append(rng.choice(ids + ["a-404"]))
    cmd = ["update"] + targets
    kind = rng.randint(0, 7)
    if kind == 0:
        cmd += ["--status", rng.choice(UPDATE_STATUSES)]
        if rng.random() < 0.3:
            cmd += ["--transition-comment", rng.choice(["moving on", "  trimmed  "])]
    elif kind == 1:
        cmd += ["--claim", "--actor", rng.choice(["alice", "bob"])]
        if rng.random() < 0.35:
            cmd.append("--force")
    elif kind == 2:
        cmd += ["--priority", rng.choice(PRIOS)]
    elif kind == 3:
        if rng.random() < 0.5:
            cmd += ["--add-label", rng.choice(LABELS)]
        if rng.random() < 0.5:
            cmd += ["--remove-label", rng.choice(LABELS)]
        if rng.random() < 0.35:
            cmd += [rng.choice(["--set-labels", "--labels"]), ",".join(rng.sample(LABELS, rng.randint(1, 2)))]
    elif kind == 4:
        cmd += ["--append-notes", rng.choice(["line two", "extra note", "new line"])]
    elif kind == 5:
        cmd += ["--check-acceptance", rng.choice(["1", "2", "item one"])]
        if rng.random() < 0.4:
            cmd += ["--add-acceptance", "extra item"]
    elif kind == 6:
        cmd += ["--parent", rng.choice(ids + ["", "1"])]
    else:
        cmd += ["--title", rng.choice(TITLES)]
        if rng.random() < 0.4:
            cmd += ["--if-unchanged", rng.choice([T0, "2026-01-01T22:04:05-05:00", "2026-01-02T03:04:06Z"])]
    if rng.random() < 0.2:
        cmd += ["--assignee", rng.choice(["alice", ""])]
    if rng.random() < 0.15:
        env.append("@TZ=America/New_York")
        cmd += ["--due", rng.choice(["+2h", ""]), "--defer", rng.choice(["+1d", ""])]
    return env + cmd + fmt, text.encode("utf-8")


def _case_create(rng):
    ids, rows, text = _random_tracker(rng)
    one_text = _jsonl([_make_issue("a-1", "A-1")])
    r = rng.random()
    if r < 0.12:
        data = _zdb_bundle(
            "child7",
            ["DELETE FROM child_counters WHERE parent_id = 'a-1'", "INSERT INTO child_counters (parent_id, last_child) VALUES ('a-1', 7)"],
            one_text,
        )
        args = ["@bundle", "create", "Counter Child", "--parent", "a-1", "--json"]
        if rng.random() < 0.5:
            args.append("--no-auto-flush")
        return args, data
    if r < 0.22:
        cfg = "issue_prefix: zz\nmin_hash_length: 4\n"
        data = json.dumps({".beads/config.yaml": cfg, ".beads/issues.jsonl": one_text}).encode("utf-8")
        return ["@bundle", "create", "Sized Child", "--parent", rng.choice(["1", "a-1"]), "--json"], data

    env, fmt = _format_prefix_and_flags(rng)
    cmd = ["create", rng.choice(TITLES)]
    if rng.random() < 0.35:
        cmd += ["-t", rng.choice(TYPES), "-p", rng.choice(PRIOS)]
    if rng.random() < 0.25:
        cmd += ["-l", ",".join(rng.sample(LABELS, rng.randint(1, 3)))]
    if rng.random() < 0.35:
        cmd += ["--parent", rng.choice(ids + ["1", "a-404"])]
    if rng.random() < 0.45:
        dep_choices = [f"{rng.choice(DEP_TYPES)}:{rng.choice(ids)}", "external:proj:42"]
        if rows:
            dep_choices.append(rows[0]["title"])
            dep_choices.append(f"related:{rows[0]['title']}")
        cmd += ["--deps", ",".join(rng.sample(dep_choices, rng.randint(1, 2)))]
    if rng.random() < 0.2:
        cmd += ["--slug", rng.choice(["auth-flow", "wisp"])]
    if rng.random() < 0.2:
        cmd.append("--ephemeral")
    if rng.random() < 0.2:
        cmd.append("--dry-run")
    if rng.random() < 0.15:
        cmd.append("--silent")
    if rng.random() < 0.15:
        cmd += ["--status", rng.choice(["open", "closed", "deferred", "triage"])]
    if rng.random() < 0.15:
        cmd.append("--no-auto-flush")
    return env + cmd + fmt, text.encode("utf-8")


def _case_close(rng):
    ids, _, text = _random_tracker(rng)
    one_text = _jsonl([_make_issue("a-1", "A-1")])
    if rng.random() < 0.12:
        data = _stored_clean_bundle(one_text)
        args = ["@bundle", "close", "a-1", "--reason", "on db", "--json"]
        if rng.random() < 0.5:
            args.append("--no-auto-flush")
        return args, data

    env, fmt = _format_prefix_and_flags(rng)
    if rng.random() < 0.45:
        targets = rng.sample(ids, min(2, len(ids)))
    else:
        targets = [rng.choice(ids)]
    cmd = ["close"] + targets
    if rng.random() < 0.45:
        cmd += ["--reason", rng.choice(["Shipped", "", "- dashed reason", "完了 🎉"])]
    if rng.random() < 0.25:
        cmd += ["--transition-comment", rng.choice(["verified", "- cmt"])]
    if rng.random() < 0.2:
        cmd += ["--session", "sess-1"]
    if len(targets) == 1 and rng.random() < 0.4:
        cmd.append("--suggest-next")
    if rng.random() < 0.25:
        cmd.append("--force")
    if rng.random() < 0.15:
        cmd.append("--no-auto-flush")
    if rng.random() < 0.1:
        cmd.append("--no-db")
    if rng.random() < 0.15:
        env.append("@clock=1790000000.5")
    return env + cmd + fmt, text.encode("utf-8")


def case(rng, folder):
    """Returns `(args, stdin_bytes)` for `compare_random.py`."""
    _ = folder
    pick = rng.randint(0, 3)
    if pick == 0:
        return _case_comments_add(rng)
    if pick == 1:
        return _case_update(rng)
    if pick == 2:
        return _case_create(rng)
    return _case_close(rng)
