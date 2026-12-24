"""Random trackers and TTY commands for slice 32 (`32-tty-panels`, S52: all 11 DISCs)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

STATUSES = ["open", "in_progress", "blocked", "deferred", "closed", "pinned", "review"]
TYPES = ["task", "bug", "feature", "epic", "chore", "docs", "question"]
LABELS = ["fe", "be", "urgent", "i18n", "cafe", "ops", "ui"]
TITLES = [
    "Fix startup crash",
    "Add streaming JSON parser",
    "Short",
    "Long title with enough words to trigger width truncation or wrapping inside an eighty column rich table border",
    "日本語のタイトルと絵文字🚀を含む課題",
    "Café résumé naïve layout check",
    "Update docs & release notes",
]
DESCS = [
    "",
    "Concise description.",
    "First line with café and 日本語.\nSecond line with plenty of words so wrapping across an eighty column panel border is exercised cleanly.",
    "Matchable startup keyword inside description text for search context snippet rendering.",
]


def _clock(rng):
    return ["@clock=1790000000." + rng.choice(["0", "5", "000001", "123456789"])]


def _tty_env(rng, allow_dumb=True):
    r = rng.random()
    if r < 0.62:
        return ["@tty"]
    if r < 0.74:
        return ["@tty", "@TERM=unknown"]
    if r < 0.82:
        return ["@tty", "@NO_COLOR="]
    if r < 0.88:
        return ["@tty", "@NO_COLOR=1"]
    if allow_dumb and r < 0.94:
        return ["@tty", "@TERM=DUMB"]
    return ["@tty", "@TERM=dumb"]


def _tracker(rng, allow_empty=True, force_epics=False, force_cycle=False):
    if allow_empty and rng.random() < 0.12:
        return [], b""
    if force_cycle:
        r1 = shared.issue(rng, False, "a-1", ["a-1", "a-2"])
        r2 = shared.issue(rng, False, "a-2", ["a-1", "a-2"])
        r1["status"], r2["status"] = "open", "open"
        r1["title"], r2["title"] = rng.choice(TITLES), rng.choice(TITLES)
        r1["dependencies"] = [{"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": "2026-01-02T03:04:05Z"}]
        r2["dependencies"] = [{"issue_id": "a-2", "depends_on_id": "a-1", "type": "blocks", "created_at": "2026-01-02T03:04:05Z"}]
        rows = [r1, r2]
        return rows, ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n").encode("utf-8")

    count = rng.randint(2, 6)
    names = [f"a-{i}" for i in range(1, count + 1)]
    rows = []
    for idx, name in enumerate(names):
        row = shared.issue(rng, False, name, names)
        row["title"] = rng.choice(TITLES)
        row["description"] = rng.choice(DESCS)
        row["status"] = "open" if (force_epics and idx == 0) else rng.choice(STATUSES)
        if row["status"] == "closed":
            row["closed_at"] = "2026-01-03T04:05:06Z"
            row["close_reason"] = rng.choice(["done", "fixed", ""])
            row.pop("defer_until", None)
        elif row["status"] == "deferred":
            row["defer_until"] = "2027-01-01T00:00:00Z"
            row.pop("closed_at", None)
        else:
            row.pop("closed_at", None)
            row.pop("defer_until", None)
        row["priority"] = rng.randint(0, 4)
        row["issue_type"] = "epic" if (force_epics and idx == 0) else rng.choice(TYPES)
        row["assignee"] = rng.choice(["", "alice", "bob", "éloïse"])
        row["labels"] = rng.sample(LABELS, rng.randint(0, 3))
        row["created_at"] = "2026-01-02T03:04:05Z"
        row["updated_at"] = "2026-01-02T03:04:05Z"
        if rng.random() < 0.35:
            row["comments"] = [{
                "id": 1,
                "issue_id": name,
                "author": rng.choice(["alice", "bob"]),
                "text": rng.choice(["Looks good", "Comment with café and 日本語", "Second note with extra words to wrap"]),
                "created_at": "2026-01-02T03:04:05Z",
            }]
        else:
            row.pop("comments", None)
        if force_epics and idx > 0 and idx <= 2:
            row["dependencies"] = [{
                "issue_id": name,
                "depends_on_id": names[0],
                "type": "parent-child",
                "created_at": "2026-01-02T03:04:05Z",
            }]
            if rng.random() < 0.65:
                row["status"] = "closed"
                row["closed_at"] = "2026-01-03T04:05:06Z"
        elif idx > 0 and rng.random() < 0.45:
            dep_kind = rng.choice(["blocks", "parent-child", "related"])
            target = names[rng.randint(0, idx - 1)]
            row["dependencies"] = [{
                "issue_id": name,
                "depends_on_id": target,
                "type": dep_kind,
                "created_at": "2026-01-02T03:04:05Z",
            }]
        else:
            row.pop("dependencies", None)
        rows.append(row)
    return rows, ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n").encode("utf-8")


def _maybe_cfg_nocolor(rng, data, env_flags, args):
    if rng.random() < 0.08:
        bundle = json.dumps({
            ".beads/issues.jsonl": data.decode("utf-8"),
            ".beads/config.yaml": "issue_prefix: zz\ndisplay:\n  color: false\n",
        }, ensure_ascii=False).encode("utf-8")
        return ["@bundle", *env_flags, *args], bundle
    if rng.random() < 0.08:
        return [*env_flags, *args, "--no-color"], data
    return [*env_flags, *args], data


def case(rng, folder):
    clock = _clock(rng)
    env_flags = _tty_env(rng)
    b = rng.random()

    # 1. list / ready / blocked / search (DISC-037)
    if b < 0.24:
        rows, data = _tracker(rng)
        sub = rng.choice(["list", "list", "ready", "blocked", "search"])
        if sub == "list":
            args = ["list"]
            if rng.random() < 0.4:
                args.append("--all")
            mode = rng.choice(["", "--long", "--pretty", "--tree"])
            if mode:
                args.append(mode)
            if rng.random() < 0.3:
                args.append("--wrap")
        elif sub == "ready":
            args = ["ready"]
            if rng.random() < 0.3:
                args.append("--wrap")
        elif sub == "blocked":
            args = ["blocked"]
            if rng.random() < 0.5:
                args.append("--detailed")
            if rng.random() < 0.3:
                args.append("--wrap")
        else:
            q = rng.choice(["startup", "fix", "日本語", "zzzz", "a-", "docs"])
            args = ["search", q]
            if rng.random() < 0.4:
                args.append("--all")
            if rng.random() < 0.3:
                args.append("--wrap")
        full, payload = _maybe_cfg_nocolor(rng, data, [*clock, *env_flags], args)
        return full, payload

    # 2. show / comments / dep cycles (DISC-035)
    if b < 0.38:
        sub = rng.choice(["show", "show", "comments", "cycles"])
        if sub == "cycles":
            rows, data = _tracker(rng, allow_empty=False, force_cycle=rng.random() < 0.6)
            args = ["dep", "cycles"]
            if rng.random() < 0.4:
                args.append("--blocking-only")
            return [*clock, *env_flags, *args], data
        rows, data = _tracker(rng, allow_empty=False)
        if sub == "show":
            picked = [r["id"] for r in rng.sample(rows, rng.randint(1, min(3, len(rows))))]
            args = ["show", *picked]
            if rng.random() < 0.35:
                args.append("--no-wrap")
            return _maybe_cfg_nocolor(rng, data, [*clock, *env_flags], args)
        target = rng.choice(rows)["id"]
        return [*clock, *env_flags, "comments", target], data

    # 3. Writes & sync (DISC-021)
    if b < 0.50:
        rows, data = _tracker(rng, allow_empty=False)
        open_ids = [r["id"] for r in rows if r["status"] not in ("closed", "tombstone")]
        closed_ids = [r["id"] for r in rows if r["status"] == "closed"]
        sub = rng.choice(["add", "create", "close", "reopen", "dep_add", "dep_rm"])
        if sub == "add":
            target = rng.choice(rows)["id"]
            return [*clock, *env_flags, "comments", "add", target, rng.choice(["Hello", "Note with café"])], data
        if sub == "create":
            args = ["create", rng.choice(["Fresh item", "Another task"])]
            if rng.random() < 0.4:
                args.append("--dry-run")
            if rng.random() < 0.3:
                args += ["-t", rng.choice(["bug", "task", "feature"]), "-p", str(rng.randint(0, 4))]
            return [*clock, *env_flags, *args], data
        if sub == "close" and open_ids:
            args = ["close", open_ids[0], "--force"]
            if rng.random() < 0.4:
                args.append("--suggest-next")
            return [*clock, *env_flags, *args], data
        if sub == "reopen" and closed_ids:
            args = ["reopen", closed_ids[0]]
            if rng.random() < 0.5:
                args += ["-r", "reopened in test"]
            return [*clock, *env_flags, *args], data
        if sub == "dep_add" and len(rows) >= 2:
            kind = rng.choice(["blocks", "related"])
            return [*clock, *env_flags, "dep", "add", rows[-1]["id"], rows[0]["id"], "-t", kind], data
        if len(rows) >= 2:
            return [*clock, *env_flags, "dep", "remove", rows[-1]["id"], rows[0]["id"]], data
        return [*clock, *env_flags, "create", "Fallback"], data

    # 4. version / info --thanks|--whats-new / config list|get|delete (DISC-041)
    if b < 0.60:
        rows, data = _tracker(rng, allow_empty=False)
        sub = rng.choice(["version", "thanks", "whats_new", "cfg_list", "cfg_get", "cfg_del"])
        if sub == "version":
            return [*clock, *env_flags, "version"], data
        if sub == "thanks":
            return [*clock, *env_flags, "info", "--thanks"], data
        if sub == "whats_new":
            return [*clock, *env_flags, "info", "--whats-new"], data
        if sub == "cfg_list":
            extra = rng.choice([[], ["--user"], ["--project"]])
            return [*clock, *env_flags, "config", "list", *extra], data
        if sub == "cfg_get":
            return [*clock, *env_flags, "config", "get", "issue_prefix"], data
        k = rng.choice(["issue_prefix", "nope"])
        return [*clock, *env_flags, "config", "delete", k, "--no-db"], data

    # 5. gate / epic (DISC-044)
    if b < 0.68:
        sub = rng.choice(["gate", "epic_status", "epic_close"])
        if sub == "gate":
            rows, data = _tracker(rng, allow_empty=False)
            return [*clock, *env_flags, "gate", "list", rows[0]["id"]], data
        rows, data = _tracker(rng, allow_empty=False, force_epics=rng.random() < 0.75)
        if sub == "epic_status":
            args = ["epic", "status"]
            if rng.random() < 0.35:
                args.append("--eligible-only")
            return [*clock, *env_flags, *args], data
        args = ["epic", "close-eligible"]
        if rng.random() < 0.5:
            args.append("--dry-run")
        return [*clock, *env_flags, *args], data

    # 6. dep list / dep tree / graph (DISC-045)
    if b < 0.78:
        rows, data = _tracker(rng)
        sub = rng.choice(["dep_list", "dep_tree", "graph_single", "graph_all"])
        if not rows or sub == "graph_all":
            args = ["graph", "--all"]
            if rng.random() < 0.35:
                args.append("--compact")
            return [*clock, *env_flags, *args], data
        target = rng.choice(rows)["id"]
        if sub == "dep_list":
            d = rng.choice(["down", "up", "both"])
            return [*clock, *env_flags, "dep", "list", target, "--direction", d], data
        if sub == "dep_tree":
            return [*clock, *env_flags, "dep", "tree", target], data
        args = ["graph", target]
        if rng.random() < 0.4:
            args.append("--dependencies")
        if rng.random() < 0.35:
            args.append("--compact")
        return [*clock, *env_flags, *args], data

    # 7. stats / count / stale (DISC-048)
    if b < 0.86:
        rows, data = _tracker(rng)
        sub = rng.choice(["stats", "count", "stale"])
        if sub == "stats":
            args = ["stats"]
            if rng.random() < 0.4:
                args.append("--by-priority")
            if rng.random() < 0.4:
                args.append("--by-type")
            return _maybe_cfg_nocolor(rng, data, [*clock, *env_flags], args)
        if sub == "count":
            by = rng.choice([[], ["--by-status"], ["--by-priority"], ["--by-type"], ["--by-assignee"], ["--by-label"]])
            return [*clock, *env_flags, "count", *by], data
        days = rng.choice(["7", "30", "365"])
        return [*clock, *env_flags, "stale", "--days", days], data

    # 8. lint / orphans / changelog (DISC-049)
    if b < 0.91:
        rows, data = _tracker(rng)
        sub = rng.choice(["lint", "orphans", "changelog"])
        return [*clock, *env_flags, sub], data

    # 9. label / q / defer / undefer / delete (DISC-051)
    if b < 0.97:
        rows, data = _tracker(rng, allow_empty=False)
        sub = rng.choice(["ll", "ll_one", "la", "lr", "lren", "q", "defer", "undefer", "del"])
        if sub == "ll":
            return [*clock, *env_flags, "label", "list"], data
        if sub == "ll_one":
            return [*clock, *env_flags, "label", "list", rows[0]["id"]], data
        if sub == "la":
            return [*clock, *env_flags, "label", "add", rows[0]["id"], rng.choice(LABELS)], data
        if sub == "lr":
            return [*clock, *env_flags, "label", "remove", rows[0]["id"], rng.choice(LABELS)], data
        if sub == "lren":
            return [*clock, *env_flags, "label", "rename", rng.choice(LABELS), "renamed"], data
        if sub == "q":
            return [*clock, *env_flags, "q", rng.choice(["Quick item", "Fix bug fast"])], data
        if sub == "defer":
            return [*clock, *env_flags, "defer", rows[0]["id"]], data
        if sub == "undefer":
            return [*clock, *env_flags, "undefer", rows[0]["id"]], data
        args = ["delete", rows[0]["id"]]
        if rng.random() < 0.5:
            args.append("--dry-run")
        if rng.random() < 0.4:
            args.append("--cascade")
        if rng.random() < 0.3:
            args.append("--force")
        return [*clock, *env_flags, *args], data

    # 10 & 11. capacity / audit / query list (DISC-054, DISC-114)
    rows, data = _tracker(rng, allow_empty=False)
    sub = rng.choice(["cap", "alog", "asum", "qlist"])
    if sub == "cap":
        return [*clock, *env_flags, "capacity", "exemptions"], data
    if sub == "alog":
        return [*clock, *env_flags, "audit", "log", rows[0]["id"]], data
    if sub == "asum":
        return [*clock, *env_flags, "audit", "summary"], data
    return [*clock, *env_flags, "query", "list"], data
