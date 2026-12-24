"""Adversarial random generator for TOON encoding and output format resolution across reads and writes."""
import json

T = "2026-01-02T03:04:05Z"

HARD_STRINGS = [
    "true", "false", "null", "True", "", "0", "-0", "00", "007", "007abc", "-007abc",
    "1.5", "1e5", "1E-5", "1.", ".5", "+1", "0x10", "-", "-flag", "a:b", "a,b",
    "a[0]", "a{b}", 'say "hi" \\ there', " lead", "trail ", "\u00a0nbsp", "wide\u3000",
    "line1\nline2\ttab", "cr\rhere", "esc\x1b[31m", "bell\x07", "c1\u0085\u009bx",
    "é日本語😀", "plain-ok", "a.b", "_x9", "1st",
]

HARD_LABELS = [
    "alpha", "007abc", "-007abc", "007", "true", "false", "null", "a:b",
    "-dash", "0x10", "1e5", "00", "0", "-0",
]

STATUSES = ["open", "open", "open", "in_progress", "blocked", "deferred", "closed"]
CUSTOM_STATUSES = ["open", "in-review", "a.b", "1st", "_x9", "true"]
TYPES = ["task", "bug", "feature", "epic", "chore"]


def make_tracker(rng):
    n = rng.choices([0, 1, 2, 3, 4], weights=[8, 22, 30, 25, 15])[0]
    rows = []
    ids = [f"a-{i + 1}" for i in range(n)]
    for idx, iid in enumerate(ids):
        st = rng.choice(STATUSES)
        if idx > 0 and rng.random() < 0.15:
            st = rng.choice(CUSTOM_STATUSES)
        row = {
            "id": iid,
            "title": rng.choice(HARD_STRINGS) or f"Title {idx + 1}",
            "status": st,
            "priority": rng.randint(0, 4),
            "issue_type": rng.choice(TYPES),
            "created_at": T,
            "updated_at": T,
        }
        if st == "closed":
            row["closed_at"] = T
            if rng.random() < 0.5:
                row["close_reason"] = rng.choice(HARD_STRINGS)
        if st == "deferred" and rng.random() < 0.5:
            row["defer_until"] = "2026-10-01T00:00:00Z"
        if rng.random() < 0.55:
            row["description"] = rng.choice(HARD_STRINGS)
        if rng.random() < 0.35:
            row["notes"] = rng.choice(HARD_STRINGS)
        if rng.random() < 0.30:
            row["assignee"] = rng.choice(["alice", "bob", "007abc", "a:b", "\u00a0sp"])
        if rng.random() < 0.45:
            k = rng.randint(1, 3)
            lbls = []
            for _ in range(k):
                l = rng.choice(HARD_LABELS)
                if l not in lbls:
                    lbls.append(l)
            row["labels"] = lbls
        if idx > 0 and rng.random() < 0.35:
            target = rng.choice(ids[:idx])
            kind = rng.choice(["blocks", "parent-child", "related"])
            row["dependencies"] = [{
                "issue_id": iid,
                "depends_on_id": target,
                "type": kind,
                "created_at": T,
            }]
        if rng.random() < 0.30:
            row["comments"] = [{
                "id": idx + 1,
                "issue_id": iid,
                "author": rng.choice(["me", "007abc", "a:b"]),
                "text": rng.choice(HARD_STRINGS) or "hi",
                "created_at": T,
            }]
        rows.append(row)
    data = "".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
    return ids, rows, data


def env_selector(rng, allow_format_flag, allow_csv, allow_robot):
    prefix = []
    extra = []
    roll = rng.random()
    if allow_format_flag and roll < 0.30:
        extra.extend(["--format", "toon"])
        if rng.random() < 0.35:
            extra.append("--stats")
        if rng.random() < 0.15:
            extra.append("-q")
    elif roll < 0.55:
        prefix.append(rng.choice([
            "@BR_OUTPUT_FORMAT=toon",
            "@BR_OUTPUT_FORMAT= TOON ",
            "@BR_OUTPUT_FORMAT=\u00a0toon\u00a0",
        ]))
        if allow_format_flag and rng.random() < 0.25:
            extra.append("--stats")
    elif roll < 0.72:
        prefix.append("@TOON_DEFAULT_FORMAT=toon")
    elif roll < 0.80:
        prefix.extend(["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon"])
    elif roll < 0.86:
        prefix.append("@BR_OUTPUT_FORMAT=json")
        if allow_format_flag and rng.random() < 0.5:
            extra.extend(["--format", "toon"])
            if rng.random() < 0.5:
                extra.append("-q")
    elif roll < 0.91:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
        extra.append("-q")
    elif roll < 0.95:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
        if allow_robot and rng.random() < 0.5:
            extra.append("--robot")
        else:
            extra.append("--json")
    else:
        if allow_format_flag:
            fmt = rng.choice(["text", "json", "toon"] + (["csv"] if allow_csv else []))
            extra.extend(["--format", fmt])
            if rng.random() < 0.3:
                prefix.append("@BR_OUTPUT_FORMAT=toon")
        else:
            prefix.append("@BR_OUTPUT_FORMAT=toon")
    return prefix, extra


def case(rng, folder):
    ids, rows, data = make_tracker(rng)
    # Pick across all read and write commands cleanly
    bucket = rng.random()
    if bucket < 0.16:
        # list
        prefix, extra = env_selector(rng, True, True, False)
        args = ["list"]
        if rng.random() < 0.35:
            args.append("--all")
        if rng.random() < 0.20:
            args.append("--no-db")
        if rng.random() < 0.18:
            args.extend(["--fields", rng.choice(["id,title", "id,title,labels", "id,status,priority"])])
        return [*prefix, *args, *extra], data

    if bucket < 0.24:
        # ready / blocked
        cmd = rng.choice(["ready", "blocked"])
        prefix, extra = env_selector(rng, True, False, True)
        args = [cmd]
        if cmd == "ready" and rng.random() < 0.25:
            args.append("--brief")
        if cmd == "blocked" and rng.random() < 0.25:
            args.append("--detailed")
        return [*prefix, *args, *extra], data

    if bucket < 0.32 and ids:
        # show
        prefix, extra = env_selector(rng, True, False, False)
        picked = rng.sample(ids, k=rng.randint(1, min(3, len(ids))))
        return [*prefix, "show", *picked, *extra], data

    if bucket < 0.40:
        # search
        prefix, extra = env_selector(rng, True, True, False)
        q = rng.choice(["a", "007", "true", "plain", "zzz"])
        return [*prefix, "search", q, *extra], data

    if bucket < 0.56:
        # stats, count, stale, lint, changelog, epic status, label list/list-all, dep list/tree/cycles, graph, comments, scheduler
        choice = rng.choice([
            "stats", "count", "stale", "lint", "changelog", "epic", "label_all",
            "dep_list", "dep_tree", "dep_cycles", "graph", "comments", "scheduler",
        ])
        if choice == "stats":
            prefix, extra = env_selector(rng, True, False, True)
            args = ["stats", "--no-activity"]
            if rng.random() < 0.4:
                args.extend(["--by-type", "--by-label"])
            return [*prefix, *args, *extra], data
        if choice == "scheduler":
            prefix, extra = env_selector(rng, True, False, True)
            return [*prefix, "scheduler", *extra], data
        if choice == "dep_list" and ids:
            prefix, extra = env_selector(rng, True, False, False)
            return [*prefix, "dep", "list", rng.choice(ids), "--direction", rng.choice(["down", "up", "both"]), *extra], data
        if choice == "dep_tree" and ids:
            prefix, extra = env_selector(rng, False, False, False)
            args = ["dep", "tree", rng.choice(ids)]
            if rng.random() < 0.25:
                args.extend(["--format", rng.choice(["mermaid", "text", "toon"])])
            return [*prefix, *args, *extra], data
        if choice == "dep_cycles":
            prefix, extra = env_selector(rng, False, False, False)
            return [*prefix, "dep", "cycles", *extra], data
        if choice == "graph":
            prefix, extra = env_selector(rng, False, False, False)
            if ids and rng.random() < 0.5:
                args = ["graph", rng.choice(ids)]
            else:
                args = ["graph", "--all"]
            if rng.random() < 0.25:
                args.append(rng.choice(["--dot", "--compact"]))
            return [*prefix, *args, *extra], data
        if choice == "comments" and ids:
            prefix, extra = env_selector(rng, False, False, False)
            return [*prefix, "comments", rng.choice(ids), *extra], data
        if choice == "count":
            prefix, extra = env_selector(rng, False, False, False)
            args = ["count"]
            if rng.random() < 0.5:
                args.extend(["--by", rng.choice(["status", "priority", "type", "assignee", "label"])])
            return [*prefix, *args, *extra], data
        if choice == "stale":
            prefix, extra = env_selector(rng, False, False, False)
            return [*prefix, "stale", "--days", "1", *extra], data
        if choice == "lint":
            prefix, extra = env_selector(rng, False, False, False)
            return [*prefix, "lint", *extra], data
        if choice == "changelog":
            prefix, extra = env_selector(rng, False, False, True)
            return [*prefix, "changelog", *extra], data
        if choice == "epic":
            prefix, extra = env_selector(rng, False, False, False)
            return [*prefix, "epic", "status", *extra], data
        prefix, extra = env_selector(rng, False, False, False)
        return [*prefix, "label", "list-all", *extra], data

    if bucket < 0.72:
        # Introspection & config & doctor & sync --status
        choice = rng.choice(["where", "version", "info_thanks", "caps", "schema", "rdoc", "cfg_schema", "cfg_list", "sync_status"])
        if choice == "caps":
            prefix, extra = env_selector(rng, True, False, False)
            return [*prefix, "capabilities", "--command", rng.choice(["list", "ready", "show"]), *extra], data
        if choice == "schema":
            prefix, extra = env_selector(rng, True, False, False)
            return [*prefix, "schema", rng.choice(["issue", "error"]), *extra], data
        if choice == "rdoc":
            prefix, extra = env_selector(rng, True, False, False)
            return [*prefix, "robot-docs", "guide", *extra], data
        if choice == "cfg_schema":
            prefix, extra = env_selector(rng, True, False, False)
            return [*prefix, "config", "schema", *extra], data
        prefix, extra = env_selector(rng, False, False, False)
        if choice == "where":
            return [*prefix, "where", *extra], data
        if choice == "version":
            return [*prefix, "version", *(["--short"] if rng.random() < 0.4 else []), *extra], data
        if choice == "info_thanks":
            return [*prefix, "info", rng.choice(["--thanks", "--whats-new"]), *extra], data
        if choice == "cfg_list":
            return [*prefix, "config", "list", *extra], data
        return [*prefix, "sync", "--status", *extra], data

    # Writes in TOON / env formats
    wchoice = rng.choice(["create", "q", "update", "close", "reopen", "defer", "delete", "comments_add", "label_add", "dep_add"])
    if wchoice == "create":
        prefix, extra = env_selector(rng, False, False, False)
        title = rng.choice(["007abc", "true", "a:b, c", "plain", "-dash", "é日本語"])
        args = ["create", title]
        if rng.random() < 0.4:
            args.extend(["-d", rng.choice(["a:b", "line1\nline2", "007abc"])])
        if rng.random() < 0.25:
            args.append("--dry-run")
        return [*prefix, *args, *extra], data
    if wchoice == "q":
        prefix, extra = env_selector(rng, False, False, False)
        return [*prefix, "q", rng.choice(["007abc", "a:b, c", "true"]), *extra], data
    if ids and wchoice == "update":
        prefix, extra = env_selector(rng, False, False, False)
        picked = rng.sample(ids, k=rng.randint(1, min(2, len(ids))))
        return [*prefix, "update", *picked, "--title", rng.choice(["007abc", "a:b", "true"]), *extra], data
    if ids and wchoice == "close":
        prefix, extra = env_selector(rng, False, False, True)
        open_ids = [r["id"] for r in rows if r["status"] != "closed"]
        target = rng.choice(open_ids) if open_ids else rng.choice(ids)
        return [*prefix, "close", target, "--reason", rng.choice(["done: 007abc", "ok"]), *extra], data
    if ids and wchoice == "reopen":
        prefix, extra = env_selector(rng, False, False, True)
        return [*prefix, "reopen", rng.choice(ids), *extra], data
    if ids and wchoice == "defer":
        prefix, extra = env_selector(rng, False, False, True)
        return [*prefix, "defer", rng.choice(ids), *extra], data
    if ids and wchoice == "delete":
        prefix, extra = env_selector(rng, False, False, False)
        args = ["delete", rng.choice(ids)]
        if rng.random() < 0.4:
            args.append("--dry-run")
        return [*prefix, *args, *extra], data
    if ids and wchoice == "comments_add":
        prefix, extra = env_selector(rng, False, False, False)
        return [*prefix, "comments", "add", rng.choice(ids), rng.choice(["msg: 007abc", "a,b\nc"]), *extra], data
    if ids and wchoice == "label_add":
        prefix, extra = env_selector(rng, False, False, False)
        return [*prefix, "label", "add", rng.choice(ids), rng.choice(["007abc", "true", "a:b"]), *extra], data
    if len(ids) >= 2 and wchoice == "dep_add":
        prefix, extra = env_selector(rng, False, False, False)
        a, b = rng.sample(ids, 2)
        return [*prefix, "dep", "add", a, b, *extra], data
    # Fallback valid read when ids empty
    prefix, extra = env_selector(rng, True, True, False)
    return [*prefix, "list", *extra], data
