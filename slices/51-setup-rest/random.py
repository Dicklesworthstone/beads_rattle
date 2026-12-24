"""Random workspaces and commands for slice 51 (`51-setup-rest`, S72.1-S72.4)."""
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

T1 = "2026-01-02T03:04:05Z"
T2 = "2026-01-03T04:05:06Z"
T_NEW = "2026-10-01T00:00:00Z"
ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'


def _issue(id_, **more):
    row = {"id": id_, "title": id_.upper(), "created_at": T1, "updated_at": T1, **more}
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False)


def _bundle(beads=None, root=None, include_cfg=True):
    doc = {".beads/config.yaml": "issue_prefix: zz\n"} if include_cfg else {}
    for k, v in (beads or {}).items():
        doc[f".beads/{k}"] = v
    for k, v in (root or {}).items():
        doc[k] = v
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def _stored(kind, text=None, root=None, **more):
    files = dict(DATABASES[kind])
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return _bundle(files, root=root)


def _with_sql(base_kind, orders, text=None, **more):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql, params in orders:
            db.execute(sql, params)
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


def _make_issues(rng, prefix, count):
    names = [f"{prefix}-{i}" for i in range(1, count + 1)]
    rows = []
    for i, name in enumerate(names):
        st = rng.choice(["open", "open", "in_progress", "blocked", "closed"])
        kind = rng.choice(["task", "bug", "feature"])
        row = {
            "id": name,
            "title": rng.choice([f"Title {name}", f"Fix {name}", f"Task {name}"]),
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": kind,
            "created_at": T1,
            "updated_at": T1,
        }
        if st == "closed":
            row["closed_at"] = T2
        if rng.random() < 0.4:
            row["labels"] = sorted(set(rng.choices(["ops", "auth", "ui", "p1"], k=rng.randint(1, 2))))
        if i > 0 and rng.random() < 0.35:
            row["dependencies"] = [{
                "issue_id": name,
                "depends_on_id": names[i - 1],
                "type": rng.choice(["blocks", "related"]),
                "created_at": T1,
            }]
        rows.append(row)
    text = "\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n"
    return rows, text


def _flush_fallback_case(rng):
    """S72.1: flush-failure DB-only fallback on `.br_history` or `.br-jsonl-write-*.lock`."""
    if rng.random() < 0.30:
        # DB + newer JSONL + broken `.br-jsonl-write-<path-hash>.lock`
        newer = _issue("a-1", title="NEW", updated_at=T_NEW) + "\n"
        obs = (
            {".br-jsonl-write-<path-hash>.lock": "mode:444:"}
            if rng.random() < 0.5
            else {"other__x": "", ".br-jsonl-write-<path-hash>.lock": "link:other"}
        )
        cmd = rng.choice([
            ["comments", "add", "a-1", rng.choice(["hi", "note 1"]), "--json"],
            ["update", "a-1", "--title", rng.choice(["Upd", "Fixed"]), "--json"],
            ["close", "a-1", "--json"],
            ["label", "add", "a-1", rng.choice(["urgent", "p1"]), "--json"],
            ["create", rng.choice(["Followup", "More"]), "--json"],
        ])
        return ["@bundle", *cmd], _stored("clean", newer, **obs)

    # `.br_history` obstacle (regular file, read-only dir, or symlink)
    obs = rng.choice([
        {".br_history": "x"},
        {".br_history/": "mode:555"},
        {"other__x": "", ".br_history": "link:other"},
    ])
    nodb = ["--no-db"] if rng.random() < 0.15 else []
    pick = rng.choice(["add", "update", "close", "create", "reopen", "label", "dep", "epic", "q", "defer", "delete"])
    if pick == "add":
        return ["@bundle", "comments", "add", "a-1", "hi", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "update":
        return ["@bundle", "update", "a-1", "--title", "Updated", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "close":
        return ["@bundle", "close", "a-1", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "create":
        return ["@bundle", "create", "New task", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "reopen":
        txt = _issue("a-1", status="closed", closed_at=T1) + "\n"
        return ["@bundle", "reopen", "a-1", "--json", *nodb], _bundle({"issues.jsonl": txt, **obs})
    if pick == "label":
        return ["@bundle", "label", "add", "a-1", "urgent", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "dep":
        txt = _issue("a-1") + "\n" + _issue("a-2") + "\n"
        return ["@bundle", "dep", "add", "a-2", "a-1", "--json", *nodb], _bundle({"issues.jsonl": txt, **obs})
    if pick == "epic":
        dep_row = {"issue_id": "a-2", "depends_on_id": "a-1", "type": "parent-child", "created_at": T1}
        txt = _issue("a-1", issue_type="epic") + "\n" + _issue("a-2", status="closed", closed_at=T1, dependencies=[dep_row]) + "\n"
        return ["@bundle", "epic", "close-eligible", "--json", *nodb], _bundle({"issues.jsonl": txt, **obs})
    if pick == "q":
        return ["@bundle", "q", "Quick", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    if pick == "defer":
        return ["@bundle", "defer", "a-1", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})
    return ["@bundle", "delete", "a-1", "--force", "--json", *nodb], _bundle({"issues.jsonl": ONE, **obs})


def _plain_ro_case(rng):
    """S72.2: `ready` and `blocked` in read-only `.beads/` or beside non-writable `.write.lock`."""
    count = rng.randint(0, 4)
    _, text = _make_issues(rng, "a", count) if count > 0 else ([], "")
    cmd_base = rng.choice(["ready", "blocked"])
    fmt = rng.choice([["--json"], [], ["--format", "toon"]])
    extra = []
    if cmd_base == "ready" and rng.random() < 0.3:
        extra += rng.choice([["--sort", "priority"], ["--sort", "oldest"], ["--include-deferred"], ["--limit", "2"]])
    elif cmd_base == "blocked" and rng.random() < 0.3:
        extra += ["--limit", "2"]
    cmd = [cmd_base, *fmt, *extra]

    mode = rng.choice(["ro_plain", "ro_db", "ro_no_file", "lock_read", "lock_dir", "lock_link"])
    if mode == "ro_plain":
        return ["@bundle", *cmd], _bundle({"issues.jsonl": text}, root={".beads/": "mode:555"})
    if mode == "ro_db":
        kind = rng.choice(["clean", "dirty"])
        return ["@bundle", *cmd], _stored(kind, ONE, root={".beads/": "mode:555"})
    if mode == "ro_no_file":
        return ["@bundle", *cmd], _bundle({}, root={".beads/": "mode:555"})
    if mode == "lock_read":
        return ["@bundle", *cmd], _bundle({"issues.jsonl": text, ".write.lock": "mode:444:"})
    if mode == "lock_dir":
        return ["@bundle", *cmd], _bundle({"issues.jsonl": text, ".write.lock/": "mode:755"})
    return ["@bundle", *cmd], _bundle({"issues.jsonl": text, "other": "", ".write.lock": "link:other"})


def _gate_policy_case(rng):
    """S72.3: `gate list` with randomized `workflow.gates`, verdicts, revisions, and legacy rows."""
    if rng.random() < 0.06:
        bad_pol = "workflow:\n  gates:\n    \"open -> closed\":\n      require_all:\n        - bogus: 1\n"
        return ["@bundle", "gate", "list", "a-1", "--json"], _bundle({"issues.jsonl": ONE, "policy.yaml": bad_pol})

    status = rng.choice(["open", "open", "open", "in_progress", "closed"])
    prio = rng.randint(0, 4)
    labels = sorted(set(rng.sample(["Auth", "security", "ops", "ui"], k=rng.randint(0, 2))))
    more = {"title": "Pol issue", "status": status, "priority": prio, "updated_at": T2}
    if status == "closed":
        more["closed_at"] = T2
    if labels:
        more["labels"] = labels
    issue_jsonl = _issue("a-1", **more) + "\n"

    # Build a random valid `workflow.gates` YAML
    trans_pool = ["open -> closed", "open -> in_progress", "in_progress -> closed", "open -> review"]
    chosen_trans = rng.sample(trans_pool, k=rng.randint(1, 3))
    lines = ["workflow:", f"  strict: {'true' if rng.random() < 0.7 else 'false'}", "  gates:"]
    for tr in chosen_trans:
        if rng.random() < 0.15:
            lines.append(f'    "{tr}": {{}}')
            continue
        lines.append(f'    "{tr}":')
        req_all = []
        for g in rng.sample(["ci_green", "docs_ok", "lint_pass"], k=rng.randint(0, 2)):
            req_all.append(f"        - {g}")
        if rng.random() < 0.45:
            req_all.append(f"        - min_reviewers: {rng.randint(1, 2)}")
        if req_all:
            lines.append("      require_all:")
            lines.extend(req_all)
        req_if = []
        for _ in range(rng.randint(0, 2)):
            cond_parts = []
            if rng.random() < 0.6:
                cond_parts.append(("label", rng.choice(["auth", "security", "ops"])))
            if rng.random() < 0.5:
                ps = rng.choice([[0, 1], [1, 2], [2], [-1]])
                cond_parts.append(("priority", "[" + ", ".join(str(p) for p in ps) + "]"))
            if rng.random() < 0.45:
                gate_lines = [f"          gate:", f"            min_reviewers: {rng.randint(1, 3)}"]
            else:
                gate_lines = [f"          gate: {rng.choice(['security_sign_off', 'qa_ok', 'ci_green'])}"]
            if cond_parts:
                k0, v0 = cond_parts[0]
                req_if.append(f"        - {k0}: {v0}")
                for k1, v1 in cond_parts[1:]:
                    req_if.append(f"          {k1}: {v1}")
                req_if.extend(gate_lines)
            else:
                if len(gate_lines) == 1:
                    req_if.append("        - " + gate_lines[0].lstrip())
                else:
                    req_if.append("        - gate:")
                    req_if.append(gate_lines[1])
        if req_if:
            lines.append("      require_if:")
            lines.extend(req_if)
    pol_yaml = "\n".join(lines) + "\n"

    fmt_pick = rng.choice(["json", "text", "toon", "quiet", "nodb"])
    prefix = ["@bundle"]
    cmd = ["gate", "list", "a-1"]
    if fmt_pick == "json":
        cmd.append("--json")
    elif fmt_pick == "toon":
        prefix.append("@BR_OUTPUT_FORMAT=toon")
    elif fmt_pick == "quiet":
        cmd.append("-q")
    elif fmt_pick == "nodb":
        cmd += ["--no-db", "--json"]

    if fmt_pick == "nodb" or rng.random() < 0.25:
        return [*prefix, *cmd], _bundle({"issues.jsonl": issue_jsonl, "policy.yaml": pol_yaml})

    # Populate SQLite DB with matching issue, labels, events, gate_result_history, and optional legacy rows
    db_upd = T2.replace("Z", "+00:00")
    orders = [
        ("update issues set title = ?, status = ?, priority = ?, updated_at = ?, closed_at = ? where id = 'a-1'",
         ("Pol issue", status, prio, db_upd, db_upd if status == "closed" else None)),
    ]
    for lbl in labels:
        orders.append(("insert into labels (issue_id, label) values ('a-1', ?)", (lbl,)))
    rev = rng.choice([0, 0, 5])
    if rev > 0:
        orders.append((
            "insert into events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) "
            "values (?, 'a-1', 'status_changed', 'alice', 'open', ?, null, '2026-09-21T14:00:00Z')",
            (rev, status),
        ))
    next_id = 1
    for _ in range(rng.randint(0, 5)):
        tr_from, tr_to = rng.choice([("open", "closed"), ("open", "in_progress"), ("in_progress", "closed"), ("open", "review")])
        row_rev = rev if rng.random() < 0.75 else 0
        gname = rng.choice(["ci_green", "docs_ok", "lint_pass", "security_sign_off", "qa_ok", "min_reviewers"])
        prov = rng.choice(["ci", "sec", "reviewer", "reviewer:alice", "Reviewer:Alice", "reviewer-bob", "reviewer:carol"])
        passed = 1 if rng.random() < 0.7 else 0
        note = rng.choice([None, "ok", "re-run"])
        orders.append((
            "insert into gate_result_history (id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) "
            "values (?, 'a-1', ?, ?, ?, ?, ?, ?, ?, 'bot', '2026-09-21T14:01:00Z')",
            (next_id, tr_from, tr_to, row_rev, gname, prov, passed, note),
        ))
        next_id += 1
    if rng.random() < 0.25:
        orders.append((
            "insert into gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) "
            "values ('a-1', ?, 'legacy-bot', 1, 'old', 'bot', '2026-09-21T13:00:00Z')",
            (rng.choice(["ci_green", "old_gate"]),),
        ))
    return [*prefix, *cmd], _with_sql("clean", orders, issue_jsonl, **{"policy.yaml": pol_yaml})


def _db_path_case(rng):
    """S72.4: `--db` targeting `_beads` or symlinked `.beads` / `_beads`."""
    rows, text = _make_issues(rng, "b", rng.randint(1, 3))
    shape = rng.choice(["under_std", "under_named", "sym_beads", "sym_under", "sym_bad"])
    files = {".beads": "x"}
    if shape in ("under_std", "under_named"):
        files["alt/_beads/issues.jsonl"] = text
        files["alt/_beads/config.yaml"] = "issue_prefix: b\n"
        db_path = "alt/_beads/beads.db" if shape == "under_std" else "alt/_beads/custom.db"
    elif shape == "sym_beads":
        files["real/.beads/issues.jsonl"] = text
        files["real/.beads/config.yaml"] = "issue_prefix: b\n"
        files["alt/.beads"] = "link:../real/.beads"
        db_path = "alt/.beads/beads.db"
    elif shape == "sym_under":
        files["real/_beads/issues.jsonl"] = text
        files["real/_beads/config.yaml"] = "issue_prefix: b\n"
        files["alt/.beads"] = "link:../real/_beads"
        db_path = "alt/.beads/beads.db"
    else:
        files["real/store/issues.jsonl"] = text
        files["real/store/config.yaml"] = "issue_prefix: b\n"
        files["alt/.beads"] = "link:../real/store"
        db_path = "alt/.beads/beads.db"

    any_id = rows[0]["id"]
    open_ids = [r["id"] for r in rows if r["status"] != "closed"]
    # `legacy/oracle.py` only strips `beads.db*` and normalizes `<path-hash>` inside `.beads/` (not `_beads/`),
    # so write checks target `sym_beads` (`real/.beads`), while reads + `doctor --no-db` test all five shapes.
    cmds = [
        ["list", "--json"],
        ["show", any_id, "--json"],
        ["ready", "--json"],
        ["blocked", "--json"],
        ["gate", "list", any_id, "--json"],
        ["--no-db", "doctor", "--json"],
    ]
    if shape == "sym_beads":
        cmds.append(["comments", "add", any_id, "hi", "--json"])
        if open_ids:
            cmds.append(["update", open_ids[0], "--title", "Changed", "--json"])
    cmd = rng.choice(cmds)
    args = ["--db", db_path, *cmd] if rng.random() < 0.5 else [*cmd, "--db", db_path]
    return ["@bundle", *args], json.dumps(files, ensure_ascii=False).encode("utf-8")


def case(rng, _folder):
    roll = rng.random()
    if roll < 0.25:
        return _flush_fallback_case(rng)
    if roll < 0.45:
        return _plain_ro_case(rng)
    if roll < 0.75:
        return _gate_policy_case(rng)
    return _db_path_case(rng)
