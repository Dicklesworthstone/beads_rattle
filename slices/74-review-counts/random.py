"""Random trackers and commands for slice 74-review-counts across all 8 reviewed commands."""
import base64
import gzip
import hashlib
import importlib.util
import json
import pathlib
import sqlite3
import tempfile
import zlib

HERE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("random_cases", HERE / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

T = "2026-01-02T03:04:05Z"
ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'

STATUSES = ["open", "in_progress", "blocked", "deferred", "draft", "pinned", "closed", "tombstone", "review"]
KINDS = ["task", "bug", "feature", "epic", "chore", "docs", "question", "custom", "éclair", "ßwork"]
ASSIGNEES = [None, "", "alice", "bob", "carol", "zoe"]
LABELS = [[], ["fe"], ["be", "urgent"], ["fe", "be"], ["ops"], ["fe", "fe"]]
DATES = [
    "2025-09-21T14:13:20Z",
    "2026-01-02T03:04:05Z",
    "2026-08-22T14:13:20Z",
    "2026-08-22T14:13:21Z",
    "2026-09-20T14:13:19Z",
    "2026-09-20T14:13:20Z",
    "2026-09-20T14:13:21Z",
    "2026-09-21T14:13:19Z",
    "2026-09-21T14:13:20Z",
    "2026-09-21T14:13:21Z",
    "2026-09-20T16:13:20+02:00",
]
MD_DESCS = [
    "",
    "Plain text",
    "## Steps to Reproduce\n1. click\n## Acceptance Criteria\n- ok\n",
    "   ## Steps to Reproduce: ###\n1. click\n```\n## Acceptance Criteria\n```\n",
    "## Success Criteria ###\ndone\n",
    "    ## Acceptance Criteria\nindented\n",
]


def _bundle(beads_files, root_files=None):
    out = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in beads_files.items():
        out[k if k.startswith(".") else f".beads/{k}"] = v
    if root_files:
        out.update(root_files)
    return json.dumps(out).encode()


def _with_sql(orders, text=ONE, **more):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES["clean"].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files)


def _git_obj(kind, body):
    raw = f"{kind} {len(body)}\0".encode() + body
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def _git_repo(commits, tag_name=None, tag_ts=None):
    files = {
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
    }
    parent = None
    shas = []
    for msg, ts, blob in commits:
        b_sha, b_p, b_d = _git_obj("blob", blob)
        t_sha, t_p, t_d = _git_obj("tree", b"100644 issues.jsonl\0" + bytes.fromhex(b_sha))
        p_line = f"parent {parent}\n" if parent else ""
        c_body = f"tree {t_sha}\n{p_line}author A <a@b> {ts} +0000\ncommitter A <a@b> {ts} +0000\n\n{msg}\n".encode()
        c_sha, c_p, c_d = _git_obj("commit", c_body)
        files[b_p], files[t_p], files[c_p] = b_d, t_d, c_d
        parent = c_sha
        shas.append(c_sha)
    files[".git/refs/heads/main"] = parent + "\n"
    if tag_name:
        tg_body = f"object {shas[0]}\ntype commit\ntag {tag_name}\ntagger A <a@b> {tag_ts} +0000\n\ntag\n".encode()
        tg_sha, tg_p, tg_d = _git_obj("tag", tg_body)
        files[tg_p] = tg_d
        files[f".git/refs/tags/{tag_name}"] = tg_sha + "\n"
    return shas, files


def _make_tracker(rng, max_n=25, allow_closed=True):
    n = rng.choice([0, 1, rng.randint(2, 8), rng.randint(10, max_n)])
    rows = []
    ids = []
    for i in range(1, n + 1):
        st = rng.choice(STATUSES if allow_closed else ["open", "in_progress", "blocked", "deferred", "draft", "pinned"])
        kd = rng.choice(KINDS)
        pr = rng.randint(0, 4)
        cr = "2025-01-01T00:00:00Z"
        upd = rng.choice(DATES)
        pfx = rng.choice(["a", "zz", "foo"])
        iid = f"{pfx}-wisp-{i}" if (rng.random() < 0.05 and st == "open") else f"{pfx}-{i}"
        ids.append(iid)
        row = {
            "id": iid,
            "title": rng.choice([f"Item {i} {kd}", f"Éclair {i} 100% ok_now", f"Task {i}"]),
            "status": st,
            "issue_type": kd,
            "priority": pr,
            "created_at": cr,
            "updated_at": upd,
        }
        asn = rng.choice(ASSIGNEES)
        if asn is not None:
            row["assignee"] = asn
        lbls = rng.choice(LABELS)
        if lbls:
            row["labels"] = lbls
        if st == "closed":
            if rng.random() < 0.85:
                row["closed_at"] = upd
        elif st == "tombstone":
            row["deleted_at"] = upd
        elif st == "deferred" and rng.random() < 0.7:
            row["defer_until"] = rng.choice(["2026-09-21T14:13:19Z", "2026-09-21T14:13:20Z", "2026-09-21T14:13:21Z"])
        if rng.random() < 0.12 and st != "tombstone":
            row["is_template"] = True
        if rng.random() < 0.1 and st == "open":
            row["pinned"] = True
        if rng.random() < 0.45:
            row["description"] = rng.choice(MD_DESCS)
        if rng.random() < 0.3:
            row["acceptance_criteria"] = rng.choice(["- ok", "   ", ""])
        if i > 1 and rng.random() < 0.25 and st != "tombstone":
            parent_id = rng.choice(ids[:-1])
            dep_kind = rng.choice(["blocks", "parent-child"])
            row["dependencies"] = [{"issue_id": iid, "depends_on_id": parent_id, "type": dep_kind, "created_at": cr}]
        rows.append(row)
    text = ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + ("\n" if rows else "")).encode()
    return rows, text


def _clock(rng):
    if rng.random() < 0.4:
        frac = rng.choice(["0", "5", "000001", "123456789"])
        return [f"@clock=1790000000.{frac}"]
    return []


def case(rng, folder):
    cmd = rng.choice(["count", "stats", "stale", "orphans", "changelog", "lint", "history", "audit"])
    clk = _clock(rng)

    if cmd == "count":
        _, data = _make_tracker(rng)
        args = [*clk, "count"]
        by = rng.choice([[], ["--by", "status"], ["--by", "priority"], ["--by", "type"], ["--by", "assignee"], ["--by", "label"], ["--by-status"], ["--by-label"], ["--by", "status", "--by-priority"]])
        args += by
        if rng.random() < 0.25:
            args.append("--include-closed")
        if rng.random() < 0.2:
            args.append("--include-templates")
        if rng.random() < 0.15:
            args.append("--unassigned")
        if rng.random() < 0.25:
            args += ["--status", rng.choice(["open", "closed", "tombstone", "all", "all,tombstone", "deferred,closed,inprogress", "unknown"])]
        if rng.random() < 0.2:
            args += ["--type", rng.choice(["bug", "bug,custom", "éclair", "task"])]
        if rng.random() < 0.2:
            args += ["--priority", rng.choice(["0", "P0-P2", "1,3", "9"])]
        if rng.random() < 0.15:
            args += ["--assignee", rng.choice(["", "alice", "nobody"])]
        if rng.random() < 0.15:
            args += ["--title-contains", rng.choice(["BUG", "éclair", "100%", "ok_now"])]
        if rng.random() < 0.2:
            args += ["--exclude-label", rng.choice(["fe", "ops", "be"])]
        mode = rng.choice(["json", "text", "toon", "tty", "quiet"])
        if mode == "json":
            args.append("--json")
        elif mode == "toon":
            args = ["@BR_OUTPUT_FORMAT=toon", *args]
        elif mode == "tty":
            args = ["@tty", *args]
        elif mode == "quiet":
            args.append("-q")
        if rng.random() < 0.25:
            args.append("--no-db")
        return args, data

    if cmd == "stats":
        pick = rng.random()
        if pick < 0.2:
            # DB negative lead time with --no-auto-import
            hrs = rng.choice([1, 5, 24, 36, 50])
            created_h = 12
            created = f"2026-01-05T{created_h:02d}:00:00Z"
            closed_day = 5 - (hrs + 11) // 24
            closed_h = (created_h - hrs) % 24
            closed = f"2026-01-{closed_day:02d}T{closed_h:02d}:00:00Z"
            data = _with_sql([
                f"UPDATE issues SET status = 'closed', created_at = '{created}', updated_at = '{created}', closed_at = '{closed}' WHERE id = 'a-1'",
            ])
            mode = rng.choice(["json", "text", "tty"])
            args = ["@bundle", *(["@tty"] if mode == "tty" else []), "stats", "--no-auto-import", *(["--json"] if mode == "json" else [])]
            return args, data
        if pick < 0.5:
            # policy.yaml workflow.capacity
            _, jbytes = _make_tracker(rng, max_n=12)
            hmode = rng.choice(["all", "weighted", "leaf_work", "roots"])
            soft = rng.choice([None, 1, 2])
            hard = rng.choice([None, 1, 2, 4])
            if soft is None and hard is None:
                hard = 2
            pol_lines = ["workflow:", "  statuses: [open, in_progress, blocked, deferred, draft, pinned, closed, review]", "  capacity:"]
            if hmode != "all":
                pol_lines += ["    counting:", f"      hierarchy: {hmode}"]
                if hmode == "weighted":
                    pol_lines += ["      weights:", "        default: 2", "        types:", "          bug: 3"]
            pol_lines += ["    statuses:", "      in_progress:"]
            if soft is not None:
                pol_lines.append(f"        soft: {soft}")
            if hard is not None:
                pol_lines.append(f"        hard: {hard}")
            if rng.random() < 0.6:
                pol_lines += ["    groups:", "      active:", "        statuses: [open, in_progress]", "        hard: 3"]
            data = _bundle({"issues.jsonl": jbytes.decode(), "policy.yaml": "\n".join(pol_lines) + "\n"})
            mode = rng.choice(["json", "text", "tty", "toon"])
            args = ["@bundle", *clk]
            if mode == "tty":
                args.append("@tty")
            args.append(rng.choice(["stats", "status"]))
            if mode == "json":
                args.append("--json")
            elif mode == "toon":
                args += ["--format", "toon"]
            return args, data
        _, data = _make_tracker(rng)
        args = [*clk, rng.choice(["stats", "status"])]
        for fl in ("--by-type", "--by-priority", "--by-assignee", "--by-label"):
            if rng.random() < 0.35:
                args.append(fl)
        mode = rng.choice(["json", "robot", "text", "toon", "tty", "quiet"])
        if mode == "json":
            args.append("--json")
        elif mode == "robot":
            args.append("--robot")
        elif mode == "toon":
            args += ["--format", "toon"]
        elif mode == "tty":
            args = ["@tty", *args]
        elif mode == "quiet":
            args.append("-q")
        return args, data

    if cmd == "stale":
        _, data = _make_tracker(rng)
        args = [*clk, "stale"]
        d = rng.choice(["0", "1", "30", "365", "36500", "36501", "-1"])
        if d.startswith("-"):
            args.append(f"--days={d}")
        else:
            args += ["--days", d]
        if rng.random() < 0.3:
            args += ["--status", rng.choice(["open", "closed", "tombstone", "deferred,closed", " open ", "all"])]
        mode = rng.choice(["json", "text", "toon", "tty", "quiet"])
        if mode == "json":
            args.append("--json")
        elif mode == "toon":
            args = ["@BR_OUTPUT_FORMAT=toon", *args]
        elif mode == "tty":
            args = ["@tty", *args]
        elif mode == "quiet":
            args.append("-q")
        return args, data

    if cmd == "orphans":
        if rng.random() < 0.25:
            # 0 active issues beside packfile or broken git
            jtext = json.dumps({"id": "a-1", "title": "Closed", "status": "closed", "created_at": T, "updated_at": T, "closed_at": T}) + "\n"
            root = {
                ".git/HEAD": "ref: refs/heads/main\n",
                ".git/config": "[core]\n\trepositoryformatversion = 0\n\tbare = false\n",
                ".git/refs/heads/main": "0" * 40 + "\n",
                ".git/objects/pack/pack-abc.pack": "PACK\x00\x00\x00\x02\x00\x00\x00\x00",
            }
            data = _bundle({"issues.jsonl": jtext}, root)
            return ["@bundle", "orphans", rng.choice(["--json", "--robot"])], data
        rows, jbytes = _make_tracker(rng, max_n=10)
        targets = [r["id"] for r in rows[:3]] or ["a-1"]
        msg = "fix " + " and ".join(targets)
        _, gfiles = _git_repo([(msg, 1789990000, b"1\n"), ("follow-up " + targets[0], 1789995000, b"2\n")])
        data = _bundle({"issues.jsonl": jbytes.decode()}, gfiles)
        mode = rng.choice(["json", "robot", "details", "text", "toon", "quiet"])
        args = ["@bundle", "orphans"]
        if mode == "json":
            args.append("--json")
        elif mode == "robot":
            args.append("--robot")
        elif mode == "details":
            args.append("--details")
        elif mode == "toon":
            args = ["@bundle", "@BR_OUTPUT_FORMAT=toon", "orphans"]
        elif mode == "quiet":
            args.append("-q")
        return args, data

    if cmd == "changelog":
        _, jbytes = _make_tracker(rng, max_n=12)
        pick = rng.random()
        if pick < 0.35:
            shas, gfiles = _git_repo([("release v1", 1789913600, b"x\n")], tag_name="v1", tag_ts=1789913600)
            data = _bundle({"issues.jsonl": jbytes.decode()}, gfiles)
            ref_args = ["--since-tag", "v1"] if rng.random() < 0.5 else ["--since-commit", shas[0][:7]]
            mode = rng.choice(["json", "text", "tty", "toon", "quiet"])
            args = ["@bundle", *clk, *(["@tty"] if mode == "tty" else []), *(["@BR_OUTPUT_FORMAT=toon"] if mode == "toon" else []), "changelog", *ref_args]
            if mode == "json":
                args.append("--json")
            elif mode == "quiet":
                args.append("-q")
            return args, data
        args = [*clk, "changelog"]
        if rng.random() < 0.6:
            since = rng.choice(["-1d", "-365d", "+1d", "2026-09-20", "yesterday", "2026-09-20T14:13:20Z", " -1d "])
            if since.startswith("-"):
                args.append(f"--since={since}")
            else:
                args += ["--since", since]
        mode = rng.choice(["json", "robot", "text", "tty", "toon", "quiet"])
        if mode == "json":
            args.append("--json")
        elif mode == "robot":
            args.append("--robot")
        elif mode == "tty":
            args = ["@tty", *args]
        elif mode == "toon":
            args = ["@BR_OUTPUT_FORMAT=toon", *args]
        elif mode == "quiet":
            args.append("-q")
        return args, jbytes

    if cmd == "lint":
        rows, data = _make_tracker(rng, max_n=12)
        args = ["lint"]
        usable = [r["id"] for r in rows if "-wisp-" not in r["id"]]
        if usable and rng.random() < 0.35:
            pick_id = rng.choice(usable)
            args.append(pick_id.upper() if rng.random() < 0.3 else pick_id)
        else:
            if rng.random() < 0.4:
                args += ["--status", rng.choice(["open", "all", "", "closed", "deferred", "tombstone"])]
            if rng.random() < 0.35:
                args += ["--type", rng.choice(["bug", "task", "feature", "epic", "chore", "custom"])]
        mode = rng.choice(["json", "text", "tty", "toon", "quiet"])
        if mode == "json":
            args.append("--json")
        elif mode == "tty":
            args = ["@tty", *args]
        elif mode == "toon":
            args = ["@BR_OUTPUT_FORMAT=toon", *args]
        elif mode == "quiet":
            args.append("-q")
        return args, data

    if cmd == "history":
        meta = json.dumps({"target": {"kind": "relative", "path": "issues.jsonl"}, "protected": rng.random() < 0.3, "raw_sha256": None})
        bfiles = {"issues.jsonl": ONE}
        names = [
            "issues.20250921_141320.jsonl",
            "issues.20260920_141319.jsonl",
            "issues.20260921_141319.jsonl",
            "issues.20260921_141320.jsonl",
            "issues.20260921_141321.jsonl",
        ]
        k = rng.randint(0, len(names))
        chosen = names[:k]
        for idx, fn in enumerate(chosen):
            bfiles[f".br_history/{fn}"] = ONE if idx % 2 == 0 else ONE + "\n"
            bfiles[f".br_history/{fn}.meta.json"] = meta
        data = _bundle(bfiles)
        sub = rng.choice(["list", "default", "diff", "restore", "prune"])
        mode = rng.choice(["json", "text", "tty", "toon"])
        pre = ["@bundle", *clk] + (["@tty"] if mode == "tty" else []) + (["@BR_OUTPUT_FORMAT=toon"] if mode == "toon" else [])
        suf = ["--json"] if mode == "json" else []
        if sub == "list":
            return [*pre, "history", "list", *suf], data
        if sub == "default":
            return [*pre, "history", *suf], data
        if sub == "diff":
            fn = rng.choice(chosen) if chosen else "issues.20260921_141320.jsonl"
            return [*pre, "history", "diff", fn, *suf], data
        if sub == "restore":
            fn = rng.choice(chosen) if chosen else "issues.20260921_141320.jsonl"
            force = ["--force"] if rng.random() < 0.7 else []
            return [*pre, "history", "restore", fn, *force, *suf], data
        keep = str(rng.choice([0, 1, 2, 10]))
        extra = []
        if rng.random() < 0.4:
            extra += ["--older-than", str(rng.choice([0, 1, 365]))]
        if rng.random() < 0.4:
            extra += ["--max-bytes", str(rng.choice([0, 200, 1500]))]
        return [*pre, "history", "prune", "--keep", keep, *extra, *suf], data

    # audit
    sub = rng.choice(["log", "summary", "record", "coordination", "label"])
    if sub == "log":
        evs = [
            "INSERT INTO events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) "
            "VALUES (1, 'a-1', 'created', 'alice', NULL, 'open', NULL, '2026-09-20T14:13:20Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at, agent_name, harness, model) "
            "VALUES (2, 'a-1', 'status_changed', 'bob', 'open', 'closed', 'done', '2026-09-21T14:13:20Z', 'ag', 'h', 'm')",
        ]
        data = _with_sql(evs, text=ONE)
        qid = rng.choice(["a-1", "A-1", "1", " a-1 ", "a-9"])
        mode = rng.choice(["json", "text", "tty", "toon"])
        pre = ["@bundle"] + (["@tty"] if mode == "tty" else []) + (["@BR_OUTPUT_FORMAT=toon"] if mode == "toon" else [])
        return [*pre, "audit", "log", qid, *(["--json"] if mode == "json" else [])], data
    if sub == "summary":
        # Strictly distinct actor totals at every window (d0: bob=3, carol=1; d1: bob=3, alice=2, carol=1; d30: alice=4, bob=3, carol=1; d365+: alice=5, bob=3, carol=1)
        evs = [
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (1, 'a-1', 'created', 'alice', '2025-09-21 14:13:20')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (2, 'a-1', 'commented', 'alice', '2026-09-10T10:00:00Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (3, 'a-1', 'commented', 'alice', '2026-09-11T10:00:00Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (4, 'a-1', 'commented', 'alice', '2026-09-20T14:13:20Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (5, 'a-1', 'updated', 'alice', '2026-09-20T14:13:21Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (6, 'a-1', 'closed', 'bob', '2026-09-21T14:13:20Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (7, 'a-1', 'reopened', 'bob', '2026-09-21T14:13:21Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (8, 'a-1', 'updated', 'bob', '2026-09-21T14:13:22Z')",
            "INSERT INTO events (id, issue_id, event_type, actor, created_at) VALUES (9, 'a-1', 'label_added', 'carol_long_actor_name', '2026-09-21T14:13:20.500Z')",
        ]
        data = _with_sql(evs, text=ONE)
        days = str(rng.choice([0, 1, 30, 365, 96486009, 96486010, 100000000]))
        mode = rng.choice(["json", "text", "tty", "toon"])
        pre = ["@bundle"] + (["@tty"] if mode == "tty" else []) + (["@BR_OUTPUT_FORMAT=toon"] if mode == "toon" else [])
        return [*pre, "audit", "summary", "--days", days, *(["--json"] if mode == "json" else [])], data
    if sub == "record":
        ec = rng.choice([0, -1, 42, -2147483648, 2147483647, 2147483648, -2147483649])
        payload = f'{{"id":"int-rnd","kind":"tool_call","exit_code":{ec},"extra":{{"z":1,"a":2}}}}'
        data = _with_sql([], text=ONE)
        args = ["@bundle", f"@stdin={payload}", "audit", "record", "--stdin", *(["--json"] if rng.random() < 0.6 else [])]
        return args, data
    if sub == "coordination":
        payload = rng.choice(['{"claims":[]}', '{"claims":[{"issue_id":"a-1"}]}'])
        data = _with_sql([], text=ONE)
        return ["@bundle", f"@stdin={payload}", "audit", "coordination", "--stdin", *(["--json"] if rng.random() < 0.6 else [])], data
    # label error paths (deterministic; non-error existing entry is DISC-056)
    data = _with_sql([], text=ONE)
    lbl = rng.choice(["good", "   "])
    return ["@bundle", "audit", "label", "int-missing", "--label", lbl, "--json"], data
