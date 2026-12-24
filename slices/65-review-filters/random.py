"""Adversarial random generator for slice 65 (`list`, `ready`, `search`, `blocked` filters, sorts, Unicode, dates, policy, TTY)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

ASSIGNEES = ["alice", "bob", "Alice", "\u00e9", "", "   ", "-"]
SEARCH_TERMS = [
    "a-", "hit", "HIT", "caf\u00e9", "CAF\u00c9", "\u03a3", "\u03c2", "\u044f", "\u00df",
    "\u65e5\u672c", "k", "\u00e9 k", "  hit  ", "note", "desc", "cmt", "missing",
]
SORTS = ["priority", "created_at", "created", "updated_at", "updated", "title"]
PRIOS = ["0", "1", "2", "3", "4", "P0", "p2", "0-1", "P1-P3", "0,2-3", " , "]
STATUSES = [
    "open", "in_progress", "INPROGRESS", "blocked", "deferred", "closed", "tombstone",
    "pinned", "review", "CAF\u00c9", "all", " all ", "\u00a0all\u00a0",
]
TYPES = ["task", "bug", "feature", "epic", "chore", "docs", "question", "BUG", "CAF\u00c9"]
LABELS = ["x", "y", "z", "X", "a-b", "a:b", "missing"]
TITLES = [
    "Alpha hit", "beta hit", "_under caf\u00e9", "a caf\u00e9", "A caf\u00e9", "ab caf\u00e9",
    "\u00c9clair caf\u00e9", "\u00e9clair caf\u00e9", "\u00c4pfel", "\u00e4pfel",
    "Zebra \u042f\u0431\u043b\u043e\u043a\u043e \u65e5\u672c", "Long " + "q" * 70,
]
DESCS = [
    "", "desc hit", "Visit the CAF\u00c9", "\u03a4\u0395\u039b\u039f\u03a3 \u03c4\u03ad\u03bb\u03bf\u03c2",
    "\u00c9 \u212a \u017f \u0130 \u00df \u1e9e", "ordinary body",
]
NOTES = ["", "note hit", "NOTE \u212a \u017f \u03c3", "only-in-notes CAF\u00c9"]
CMTS = ["cmt hit", "Old CAF\u00c9 handoff \u044f\u0431\u043b\u043e\u043a\u043e", "unrelated comment"]
DUE_DATES = [
    None,
    "2026-09-21T14:13:19.999999999Z",
    "2026-09-21T14:13:20Z",
    "2026-09-21T14:13:20.000000001Z",
    "2026-09-21T19:43:19+05:30",
    "2026-09-21T10:13:21-04:00",
]
DEFER_DATES = [
    None,
    "2026-09-21T14:13:19Z",
    "2026-09-21T14:13:20.500Z",
    "2026-09-21T14:13:21Z",
    "2026-09-21T16:13:20+02:00",
]
FIELDS_POOL = [
    "id,title", "id,status,priority,labels,dependency_count,dependent_count",
    "id,assignee,due_at,defer_until,closed_at,source_repo", "id,id,title",
]
POLICIES = [
    None,
    "workflow:\n  statuses:\n    - review\n    - staging\n    - CAF\u00c9\n",
    "workflow:\n  statuses:\n    - open\n    - review\n  status_groups:\n    ready:\n      - open\n      - review\n",
]


def _make_tracker(rng):
    if rng.random() < 0.35:
        pool = ["a-1", "a-1.1", "a-1.2", "a-1.2.1", "a-1.9", "a-1.10", "a-2", "a-3", "a-10", "a-11"]
        names = rng.sample(pool, rng.randint(2, len(pool)))
    else:
        count = rng.randint(2, 14)
        names = [f"a-{i}" for i in range(1, count + 1)]
    rows = []
    cid = 1
    for name in names:
        row = shared.issue(rng, False, name, names)
        row["title"] = rng.choice(TITLES)
        if rng.random() < 0.6:
            row["status"] = rng.choice(["open", "open", "in_progress", "blocked", "deferred", "closed", "tombstone", "review", "caf\u00e9", "pinned"])
            if row["status"] == "closed":
                row["closed_at"] = row["updated_at"]
                row.pop("deleted_at", None)
            elif row["status"] == "tombstone":
                row["deleted_at"] = row["updated_at"]
                row.pop("closed_at", None)
            else:
                row.pop("closed_at", None)
                row.pop("deleted_at", None)
        if rng.random() < 0.5:
            row["issue_type"] = rng.choice(["task", "bug", "feature", "epic", "chore", "docs", "question", "caf\u00e9"])
        if rng.random() < 0.5:
            row["assignee"] = rng.choice(ASSIGNEES)
        elif rng.random() < 0.3:
            row.pop("assignee", None)
        if rng.random() < 0.5:
            row["description"] = rng.choice(DESCS)
        if rng.random() < 0.4:
            row["notes"] = rng.choice(NOTES)
        if rng.random() < 0.55:
            row["labels"] = sorted(set(rng.choice(LABELS[:6]) for _ in range(rng.randint(0, 3))))
        due = rng.choice(DUE_DATES)
        if due is not None:
            row["due_at"] = due
        else:
            row.pop("due_at", None)
        defer = rng.choice(DEFER_DATES)
        if defer is not None:
            row["defer_until"] = defer
        else:
            row.pop("defer_until", None)
        if rng.random() < 0.3:
            row["comments"] = [{
                "id": cid,
                "issue_id": name,
                "author": "me",
                "text": rng.choice(CMTS),
                "created_at": row["created_at"],
            }]
            cid += 1
        if rng.random() < 0.12:
            deps = list(row.get("dependencies", []))
            deps.append({
                "issue_id": name,
                "depends_on_id": "external:proj:cap",
                "type": "blocks",
                "created_at": row["created_at"],
            })
            row["dependencies"] = deps
        rows.append(row)
    rng.shuffle(rows)
    text = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n"
    return names, text


def _maybe_many(rng, args, flag, pool, p):
    while rng.random() < p:
        args += [flag, rng.choice(pool)]


def case(rng, folder):
    cmd = rng.choice(["list", "list", "search", "search", "ready", "ready", "blocked"])
    names, text = _make_tracker(rng)
    prefix = []
    if rng.random() < 0.35:
        prefix.append("@clock=1790000000." + rng.choice(["000000001", "000000002", "5"]))
    if rng.random() < 0.15:
        prefix.append("@TZ=" + rng.choice(["UTC", "America/New_York", "Asia/Tokyo"]))

    pol = rng.choice(POLICIES) if (cmd in ("list", "ready") and rng.random() < 0.25) else None
    if pol is not None:
        prefix.append("@bundle")
        data = json.dumps({".beads/issues.jsonl": text, ".beads/policy.yaml": pol}).encode("utf-8")
    else:
        data = text.encode("utf-8")

    use_tty = rng.random() < 0.15
    if use_tty:
        prefix.append("@tty")
        if rng.random() < 0.4:
            prefix.append("@COLUMNS=" + rng.choice(["45", "60", "80", "100"]))
    elif cmd == "blocked" and rng.random() < 0.2:
        prefix.append("@COLUMNS=" + rng.choice(["45", "60", "80"]))

    fmt_choices = [[], [], ["--json"], ["--format", "json"], ["--format", "text"], ["--format", "toon"]]
    if cmd in ("list", "search"):
        fmt_choices.append(["--format", "csv"])
    else:
        fmt_choices.append(["--robot"])
    fmt = rng.choice(fmt_choices)
    if rng.random() < 0.08:
        fmt = fmt + ["-q"]
    no_db = ["--no-db"] if rng.random() < 0.25 else []
    lim = rng.choice([[], ["--limit", "0"], ["--limit", "1"], ["--limit", "2"], ["--limit", "4"]])

    if cmd in ("list", "search"):
        args = ["list"] if cmd == "list" else ["search", rng.choice(SEARCH_TERMS)]
        _maybe_many(rng, args, "-s", STATUSES, 0.25)
        _maybe_many(rng, args, "-t", TYPES, 0.22)
        _maybe_many(rng, args, "-l", LABELS, 0.22)
        _maybe_many(rng, args, "--label-any", LABELS, 0.20)
        _maybe_many(rng, args, "--exclude-label", LABELS, 0.20)
        _maybe_many(rng, args, "-p", PRIOS, 0.22)
        if rng.random() < 0.2:
            args += ["--assignee", rng.choice(ASSIGNEES)]
        if rng.random() < 0.15:
            args.append("--unassigned")
        if rng.random() < 0.18:
            for one in rng.sample(names, rng.randint(1, min(2, len(names)))):
                args += ["--id", one]
        if rng.random() < 0.15:
            args += ["--priority-min", rng.choice(["0", "1", "2", "3", "4"])]
        if rng.random() < 0.15:
            args += ["--priority-max", rng.choice(["0", "1", "2", "3", "4"])]
        if rng.random() < 0.04:
            args += rng.choice([["-s", "bogus"], ["-p", "4-0"], ["--sort", "bogus"], ["--fields", "bogus"], ["--priority-max", "5"]])
        if rng.random() < 0.18:
            args += ["--title-contains", rng.choice(["hit", "HIT", "caf\u00e9", "CAF\u00c9", "_under", ""])]
        if rng.random() < 0.18:
            args += ["--desc-contains", rng.choice(["hit", "caf\u00e9", "\u03c3", "\u03c2", "k", "i", ""])]
        if rng.random() < 0.15:
            args += ["--notes-contains", rng.choice(["note", "caf\u00e9", "\u03c3", "k", ""])]
        if rng.random() < 0.28:
            args.append("--all")
        if rng.random() < 0.18:
            args.append("--deferred")
        if rng.random() < 0.18:
            args.append("--overdue")
        if rng.random() < 0.35:
            args += ["--sort", rng.choice(SORTS)]
        if rng.random() < 0.25:
            args.append("-r")
        if rng.random() < 0.25:
            args += ["--offset", str(rng.choice([0, 1, 2, 4, 10]))]
        if cmd == "list":
            if rng.random() < 0.15:
                args.append("--long")
            if rng.random() < 0.15:
                args.append("--pretty")
            if rng.random() < 0.18:
                args.append("--tree")
        if rng.random() < 0.15:
            args.append("--wrap")
        if rng.random() < 0.22:
            args += ["--fields", rng.choice(FIELDS_POOL)]
        args += fmt + lim + no_db
    elif cmd == "ready":
        args = ["ready"]
        if rng.random() < 0.22:
            if rng.random() < 0.4:
                prefix.append("@BD_ACTOR=" + rng.choice(["alice", "bob"]))
                args.append("--assignee")
            else:
                args += ["--assignee", rng.choice(ASSIGNEES[:5])]
        elif rng.random() < 0.18:
            args.append("--unassigned")
        _maybe_many(rng, args, "-l", LABELS, 0.22)
        _maybe_many(rng, args, "--label-any", LABELS, 0.20)
        _maybe_many(rng, args, "--exclude-label", LABELS, 0.22)
        _maybe_many(rng, args, "-t", TYPES, 0.22)
        _maybe_many(rng, args, "-p", PRIOS, 0.22)
        if rng.random() < 0.3:
            target = rng.choice(names + (["missing-1"] if rng.random() < 0.15 else []))
            if rng.random() < 0.45:
                args += ["--epic", target]
            else:
                args += ["--parent", target]
                if rng.random() < 0.5:
                    args.append("-r")
        if rng.random() < 0.04:
            args += ["-p", rng.choice(["4-0", "5", ""])]
        if rng.random() < 0.35:
            args += ["--sort", rng.choice(["hybrid", "priority", "oldest"])]
        if rng.random() < 0.3:
            args.append("--include-deferred")
        if rng.random() < 0.22:
            args.append("--brief")
        if rng.random() < 0.15:
            args.append("--wrap")
        args += fmt + lim + no_db
    else:
        args = ["blocked"]
        _maybe_many(rng, args, "-t", TYPES, 0.3)
        _maybe_many(rng, args, "-p", PRIOS, 0.3)
        _maybe_many(rng, args, "-l", LABELS, 0.3)
        if rng.random() < 0.35:
            args.append("--detailed")
        if rng.random() < 0.3:
            args.append("--wrap")
        args += fmt + lim + no_db

    return prefix + args, data
