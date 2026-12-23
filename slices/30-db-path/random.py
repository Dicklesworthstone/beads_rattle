"""Random workspaces, DB path shapes, env vars, and commands for slice 30 (`--db PATH`, S49)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

T1 = "2026-01-01T00:00:00Z"
T2 = "2026-01-02T03:04:05Z"


def _make_issues(rng, prefix, count):
    names = [f"{prefix}-{i}" for i in range(1, count + 1)]
    rows = []
    for i, name in enumerate(names):
        st = rng.choice(["open", "open", "open", "in_progress", "blocked", "deferred", "closed"])
        kind = rng.choice(["task", "task", "bug", "feature", "epic"])
        row = {
            "id": name,
            "title": rng.choice([f"Title {name}", f"Fix {name} alpha", f"Work on {name}"]),
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": kind,
            "created_at": T1,
            "updated_at": T1,
        }
        if st == "closed":
            row["closed_at"] = T2
        if st == "deferred" and rng.random() < 0.5:
            row["defer_until"] = "2027-01-01T00:00:00Z"
        if rng.random() < 0.4:
            row["labels"] = [rng.choice(["ops", "bug", "ui", "p1"]) for _ in range(rng.randint(1, 2))]
        if rng.random() < 0.35:
            row["description"] = rng.choice(["Details here", "## Acceptance Criteria\n- done\n", "Plain note"])
        if i > 0 and rng.random() < 0.35:
            row["dependencies"] = [{
                "issue_id": name,
                "depends_on_id": names[i - 1],
                "type": rng.choice(["blocks", "parent-child", "related"]),
                "created_at": T1,
            }]
        rows.append(row)
    text = "\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n"
    return rows, text


def _place_db(rng, cmd_words, db_path):
    """Place `--db PATH` or `--db=PATH` before or after the command, or test root+sub override."""
    roll = rng.random()
    if roll < 0.28:
        return ["--db", db_path, *cmd_words]
    if roll < 0.52:
        return [f"--db={db_path}", *cmd_words]
    if roll < 0.76:
        return [*cmd_words, "--db", db_path]
    if roll < 0.90:
        return [*cmd_words, f"--db={db_path}"]
    # Root + subcommand override: the later (subcommand) value wins.
    other = rng.choice(["nowhere.db", ".beads/beads.db", "alt/.beads/beads.db"])
    return ["--db", other, *cmd_words, "--db", db_path]


def _make_bundle(rng):
    root_rows, root_jsonl = _make_issues(rng, "r", rng.randint(1, 5))
    alt_rows, alt_jsonl = _make_issues(rng, "a", rng.randint(1, 5))
    sib_rows, sib_jsonl = _make_issues(rng, "s", rng.randint(1, 3))

    files = {
        ".beads/issues.jsonl": root_jsonl,
        ".beads/config.yaml": "issue_prefix: r\n",
        "alt/.beads/issues.jsonl": alt_jsonl,
        "alt/.beads/config.yaml": "issue_prefix: a\n",
        "sub/.keep": "",
        "other/.keep": "",
        ".beads/sub/.keep": "",
        "sym": "link:alt",
        "msg.txt": "comment from cwd\n",
        "desc.txt": "description from cwd\n",
        "ids.txt": alt_rows[0]["id"] + "\n",
    }
    if rng.random() < 0.35:
        files["issues.jsonl"] = sib_jsonl
    if rng.random() < 0.45:
        files["other/issues.jsonl"] = sib_jsonl
    if rng.random() < 0.4:
        files[".beads/sub/issues.jsonl"] = sib_jsonl
    # Occasionally put config.yaml `db:` or metadata.json `database:` that `--db` must override.
    if rng.random() < 0.25:
        files["alt/.beads/config.yaml"] += "db: ignored_by_cli.db\n"
    if rng.random() < 0.25:
        files["alt/.beads/metadata.json"] = '{"database":"ignored_meta.db","jsonl_export":"issues.jsonl"}\n'
    return files, root_rows, alt_rows, sib_rows


def _read_cmd(rng, target_rows, is_standard):
    """Pick a read command and format."""
    open_ids = [r["id"] for r in target_rows if r["status"] != "closed"] or [target_rows[0]["id"]]
    any_id = rng.choice(target_rows)["id"]
    nodb = ["--no-db"] * (rng.random() < 0.35)
    quiet = ["-q"] * (rng.random() < 0.12)

    pick = rng.choice([
        "list", "list", "list_sift", "ready", "blocked", "search", "show",
        "comments", "count", "stats", "status", "stale",
        "dep_list", "dep_tree", "dep_cycles", "graph",
        "label_list", "label_all", "epic_status", "gate_list",
        "lint", "orphans", "changelog", "vcs_status",
        "coord", "scheduler", "cap_ex", "audit_log", "audit_sum",
        "query_list", "where", "info", "config_list", "config_get", "config_path",
    ])
    if pick == "list":
        fmt = rng.choice([["--json"], [], ["--format", "csv"], ["--format", "toon"]])
        return ["list", *fmt, *nodb, *quiet]
    if pick == "list_sift":
        extra = rng.choice([
            ["--status", "open"],
            ["--priority-min", "1", "--priority-max", "3"],
            ["--fields", "id,title"],
            ["--sort", "priority", "--reverse"],
        ])
        return ["list", "--json", *extra, *nodb, *quiet]
    if pick == "ready":
        fmt = rng.choice([["--json"], [], ["--format", "toon"]])
        return ["ready", *fmt, *nodb, *quiet]
    if pick == "blocked":
        fmt = rng.choice([["--json"], [], ["--format", "toon"]])
        return ["blocked", *fmt, *nodb, *quiet]
    if pick == "search":
        fmt = rng.choice([["--json"], [], ["--format", "csv"], ["--format", "toon"]])
        return ["search", rng.choice(["Title", "Fix", "a-1", "nomatch"]), *fmt, *nodb, *quiet]
    if pick == "show":
        # `show --no-db` is DISC-015; test show without --no-db across JSON, text, and TOON.
        fmt = rng.choice([["--json"], [], ["--format", "toon"]])
        return ["show", any_id, *fmt, *quiet]
    if pick == "comments":
        return ["comments", any_id, *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "count":
        return ["count", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "stats":
        return ["stats", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "status":
        return ["status", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "stale":
        return ["stale", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "dep_list":
        return ["dep", "list", any_id, *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "dep_tree":
        return ["dep", "tree", any_id, *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "dep_cycles":
        return ["dep", "cycles", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "graph":
        return ["graph", any_id, *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "label_list":
        return ["label", "list", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "label_all":
        return ["label", "list-all", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "epic_status":
        return ["epic", "status", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "gate_list":
        return ["gate", "list", open_ids[0], *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "lint":
        return ["lint", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "orphans":
        return ["orphans", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "changelog":
        # Non-standard DB without --no-db would create a DB in br; force --no-db there.
        use_nodb = nodb if is_standard else ["--no-db"]
        return ["changelog", *(["--json"] * (rng.random() < 0.7)), *use_nodb, *quiet]
    if pick == "vcs_status":
        # Plain text is deterministic (JSON includes duration_ms).
        return ["vcs-status", *quiet]
    if pick == "coord":
        return ["coordination", "status", "--json", *nodb, *quiet]
    if pick == "scheduler":
        return ["scheduler", "--json", *nodb, *quiet]
    if pick == "cap_ex":
        return ["capacity", "exemptions", "--json", *nodb, *quiet]
    if pick == "audit_log":
        return ["audit", "log", any_id, "--json", *nodb, *quiet]
    if pick == "audit_sum":
        return ["audit", "summary", "--json", *nodb, *quiet]
    if pick == "query_list":
        return ["query", "list", "--json", *quiet]
    if pick == "where":
        return ["where", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "info":
        return ["info", "--no-db", *(["--json"] * (rng.random() < 0.7)), *quiet]
    if pick == "config_list":
        return ["config", "list", *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    if pick == "config_get":
        return ["config", "get", rng.choice(["issue_prefix", "actor", "db"]), *(["--json"] * (rng.random() < 0.7)), *nodb, *quiet]
    return ["config", "path", *(["--json"] * (rng.random() < 0.7)), *quiet]


def _write_cmd(rng, target_rows):
    """Pick a write or sync command targeting a standard `.beads/beads.db`."""
    open_ids = [r["id"] for r in target_rows if r["status"] != "closed"] or [target_rows[0]["id"]]
    closed_ids = [r["id"] for r in target_rows if r["status"] == "closed"]
    any_id = rng.choice(target_rows)["id"]
    flags = ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.4)

    pick = rng.choice([
        "create", "create_desc_file", "update", "close", "reopen",
        "comments_add", "comments_file", "label_add", "label_rem",
        "q", "defer", "undefer", "delete", "delete_file",
        "sync_status", "sync_flush", "sync_flush_force", "sync_import_nodb", "sync_reconcile",
        "audit_record",
    ])
    if pick == "create":
        return ["create", "New issue", *flags], []
    if pick == "create_desc_file":
        return ["create", "From file", "--description-file", "desc.txt", *flags], []
    if pick == "update":
        return ["update", open_ids[0], "--title", "Updated", *flags], []
    if pick == "close":
        return ["close", open_ids[0], *flags], []
    if pick == "reopen":
        tid = closed_ids[0] if closed_ids else open_ids[0]
        return ["reopen", tid, *flags], []
    if pick == "comments_add":
        return ["comments", "add", any_id, "hello", *flags], []
    if pick == "comments_file":
        return ["comments", "add", any_id, "--file", "msg.txt", *flags], []
    if pick == "label_add":
        return ["label", "add", open_ids[0], "newtag", *flags], []
    if pick == "label_rem":
        return ["label", "remove", open_ids[0], "ops", *flags], []
    if pick == "q":
        return ["q", "Quick task", *flags], []
    if pick == "defer":
        return ["defer", open_ids[0], "--until=+2d", *flags], []
    if pick == "undefer":
        return ["undefer", open_ids[0], *flags], []
    if pick == "delete":
        return ["delete", open_ids[0], "--force", *flags], []
    if pick == "delete_file":
        return ["delete", "--from-file", "ids.txt", "--force", *flags], []
    if pick == "sync_status":
        return ["sync", "--status", *flags], []
    if pick == "sync_flush":
        return ["sync", "--flush-only", *flags], []
    if pick == "sync_flush_force":
        return ["sync", "--flush-only", "--force", *flags], []
    if pick == "sync_import_nodb":
        return ["sync", "--import-only", "--no-db", "--json"], []
    if pick == "sync_reconcile":
        return ["sync", "--reconcile", "--dry-run", *(["--no-db"] * (rng.random() < 0.5))], []
    return ["audit", "record", "--stdin", "--json"], ['@stdin={"id":"int-fixed","kind":"llm_call"}']


def case(rng, _folder):
    files, root_rows, alt_rows, sib_rows = _make_bundle(rng)
    prefix = ["@bundle"]

    roll = rng.random()
    # 1. Error / invalid `--db` cases (18%)
    if roll < 0.18:
        err_kind = rng.choice([
            "missing_beads", "missing_parent", "dir_beads", "abs_missing",
            "empty_val", "dup_same", "missing_arg", "bad_env_ext",
        ])
        cmd = rng.choice([
            ["list", "--json"],
            ["list", "--no-db", "--json"],
            ["orphans", "--json"],
            ["doctor", "capabilities", "--json"],
            ["doctor", "robot-docs", "--json"],
            ["doctor", "explain", "--list", "--json"],
            ["doctor", "health"],
            ["doctor", "ls", "--json"],
            ["doctor", "--no-db", "--json"],
            ["capabilities", "--json"],
            ["schema", "all", "--json"],
            ["robot-docs", "guide", "--json"],
        ])
        if err_kind == "missing_beads":
            args = _place_db(rng, cmd, "missing/.beads/beads.db")
        elif err_kind == "missing_parent":
            args = _place_db(rng, cmd, "missing/nowhere.db")
        elif err_kind == "dir_beads":
            args = _place_db(rng, cmd, rng.choice([".beads", "alt/.beads"]))
        elif err_kind == "abs_missing":
            args = _place_db(rng, cmd, "/nonexistent_br_dir/beads.db")
        elif err_kind == "empty_val":
            args = ["--db=", *cmd] if rng.random() < 0.5 else ["--db", "", *cmd]
        elif err_kind == "dup_same":
            args = ["--db", "a.db", "--db", "b.db", *cmd] if rng.random() < 0.5 else [*cmd, "--db", "a.db", "--db", "b.db"]
        elif err_kind == "missing_arg":
            args = ["list", "--json", "--db"]
        else:
            prefix.append("@BEADS_DIR=missing")
            args = _place_db(rng, ["list", "--json"], "nowhere.db")
        return [*prefix, *args], json.dumps(files).encode("utf-8")

    # 2. Doctor & workspace-optional commands with valid `--db` (12%)
    if roll < 0.30:
        files["alt/.beads/.write.lock"] = "old:"
        files[".beads/.write.lock"] = "old:"
        db_path = rng.choice([".beads/beads.db", "./.beads/beads.db", "alt/.beads/beads.db", "sym/.beads/beads.db"])
        doc_cmd = rng.choice([
            ["capabilities", "--json"],
            ["schema", "all", "--json"],
            ["robot-docs", "guide", "--json"],
            ["doctor", "capabilities", "--json"],
            ["doctor", "robot-docs", "--json"],
            ["doctor", "explain", "--list", "--json"],
            ["doctor", "health"],
            ["doctor", "ls", "--json"],
            ["doctor", "--no-db", "--json"],
            ["doctor", "--json"],
        ])
        args = _place_db(rng, doc_cmd, db_path)
        return [*prefix, *args], json.dumps(files).encode("utf-8")

    # 3. Writes with `--db` pointing at a standard workspace DB (20%)
    if roll < 0.50:
        in_sub = rng.random() < 0.25
        if in_sub:
            prefix.append("@in=sub")
            db_path = rng.choice(["../.beads/beads.db", "../alt/.beads/beads.db"])
            target_rows = alt_rows if "alt" in db_path else root_rows
        else:
            db_path = rng.choice([
                ".beads/beads.db", "./.beads/beads.db", ".beads/beads.db/",
                "sub/../.beads/beads.db", "alt/.beads/beads.db", "sym/.beads/beads.db",
            ])
            target_rows = alt_rows if ("alt" in db_path or "sym" in db_path) else root_rows
        if rng.random() < 0.2:
            prefix.append(rng.choice(["@BEADS_DIR=missing", "@BD_DB=missing/.beads/beads.db"]))
        cmd, extra_prefix = _write_cmd(rng, target_rows)
        if in_sub and any(x in cmd for x in ("desc.txt", "msg.txt", "ids.txt")):
            files["sub/desc.txt"] = files["desc.txt"]
            files["sub/msg.txt"] = files["msg.txt"]
            files["sub/ids.txt"] = target_rows[0]["id"] + "\n"
        elif "ids.txt" in cmd:
            files["ids.txt"] = target_rows[0]["id"] + "\n"
        args = _place_db(rng, cmd, db_path)
        return [*prefix, *extra_prefix, *args], json.dumps(files).encode("utf-8")

    # 4. Reads across standard, named, and external DB paths + env precedence (50%)
    shape = rng.choice([
        "root_std", "root_dot", "root_slash", "root_sub_dotdot",
        "alt_std", "alt_sym", "from_sub_alt", "from_sub_root",
        "named_root", "named_alt", "ext_cwd", "ext_other", "ext_sub_beads",
    ])
    is_standard = False
    if shape == "root_std":
        db_path, target_rows, is_standard = ".beads/beads.db", root_rows, True
    elif shape == "root_dot":
        db_path, target_rows, is_standard = "./.beads/beads.db", root_rows, True
    elif shape == "root_slash":
        db_path, target_rows, is_standard = ".beads/beads.db/", root_rows, True
    elif shape == "root_sub_dotdot":
        db_path, target_rows, is_standard = "sub/../.beads/beads.db", root_rows, True
    elif shape == "alt_std":
        db_path, target_rows, is_standard = "alt/.beads/beads.db", alt_rows, True
    elif shape == "alt_sym":
        db_path, target_rows, is_standard = "sym/.beads/beads.db", alt_rows, True
    elif shape == "from_sub_alt":
        prefix.append("@in=sub")
        db_path, target_rows, is_standard = "../alt/.beads/beads.db", alt_rows, True
    elif shape == "from_sub_root":
        prefix.append("@in=sub")
        db_path, target_rows, is_standard = "../.beads/beads.db", root_rows, True
    elif shape == "named_root":
        db_path, target_rows = ".beads/custom.db", root_rows
    elif shape == "named_alt":
        db_path, target_rows = "alt/.beads/custom.db", alt_rows
    elif shape == "ext_cwd":
        db_path = rng.choice(["nowhere.db", "./nowhere.db"])
        target_rows = sib_rows if "issues.jsonl" in files else root_rows
    elif shape == "ext_other":
        db_path = "other/ext.db"
        target_rows = sib_rows if "other/issues.jsonl" in files else root_rows
    else:
        db_path = ".beads/sub/my.db"
        target_rows = sib_rows if ".beads/sub/issues.jsonl" in files else root_rows

    # Test env precedence: --db with `.beads` overrides BEADS_DIR / BD_DB; external --db uses BEADS_DIR / BD_DB for workspace.
    if ".beads" in db_path and rng.random() < 0.25:
        prefix.append(rng.choice(["@BEADS_DIR=missing", "@BEADS_DIR=alt/.beads", "@BD_DB=missing/.beads/beads.db"]))
    elif ".beads" not in db_path and rng.random() < 0.25:
        prefix.append(rng.choice(["@BEADS_DIR=alt/.beads", "@BD_DB=alt/.beads/beads.db"]))

    cmd = _read_cmd(rng, target_rows, is_standard)
    # `query list` / `where` / `info` / `config` on external DB with env var or non-standard path:
    # `info --no-db` / `where` / `config` handle all shapes via setting.rt; avoid `where` with missing BEADS_DIR when external.
    args = _place_db(rng, cmd, db_path)
    return [*prefix, *args], json.dumps(files).encode("utf-8")
