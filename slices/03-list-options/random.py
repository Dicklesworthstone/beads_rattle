"""Random trackers and rich slice-03 option combinations for list, search, ready, and blocked."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

ALL_FIELDS = [
    "id", "title", "status", "priority", "issue_type", "assignee", "owner",
    "created_at", "updated_at", "created_by", "description", "design",
    "acceptance_criteria", "prerequisites", "notes", "closed_at", "close_reason",
    "due_at", "defer_until", "estimated_minutes", "external_ref", "source_repo",
    "source_repo_path", "labels", "dependency_count", "dependent_count",
]
PRIO_GOOD = ["0", "1", "2", "3", "4", "P0", "p2", "+1", "-0", "0-2", "P1-P3", "0,4", "1,3-4", " P0 - p2 ", "", " , "]
PRIO_BAD = ["5", "bogus", "3-1", "1-", "P-0"]
SORTS = ["priority", "created_at", "created", "updated_at", "updated", "title"]
STATUS_GOOD = ["open", "in_progress", "INPROGRESS", "blocked", "deferred", "closed", "tombstone", "pinned", "review", "all", " all "]
TYPES_GOOD = ["task", "epic", "bug", "feature", "EPIC", "docs"]
LABELS_POOL = ["a", "B", "b", "a-b", "a:b", "z_9", "ab", "missing"]


def _rows_of(data):
    rows = []
    try:
        for line in data.decode("utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                if isinstance(obj, dict) and isinstance(obj.get("id"), str):
                    rows.append(obj)
    except Exception:
        return []
    return rows


def _pick_fields(rng):
    if rng.random() < 0.05:
        return rng.choice(["", "id,", "bogus", "ID", "type"])
    k = rng.randint(1, 7)
    chosen = [rng.choice(ALL_FIELDS) for _ in range(k)]
    if rng.random() < 0.2:
        chosen = [f" {c} " for c in chosen]
    return ",".join(chosen)


def _pick_prio(rng):
    return rng.choice(PRIO_BAD if rng.random() < 0.05 else PRIO_GOOD)


def _list_or_search_opts(rng, cmd, rows):
    opts = []
    ids = [r["id"] for r in rows]
    assignees = [r["assignee"] for r in rows if isinstance(r.get("assignee"), str)] or ["a", ""]
    has_non_ascii_title = any(
        isinstance(r.get("title"), str) and not r["title"].isascii() for r in rows
    )

    # Guarantee at least one slice-03 option
    must = rng.choice([
        "assignee", "unassigned", "id", "label-any", "exclude-label", "priority",
        "priority-min", "priority-max", "title-contains", "desc-contains", "notes-contains",
        "offset", "sort", "reverse", "deferred", "overdue", "fields",
    ] + (["status", "type", "label"] if cmd == "search" else []))

    if must == "status" or rng.random() < 0.25:
        opts += [rng.choice(["-s", "--status"]), rng.choice(STATUS_GOOD)]
    if must == "type" or rng.random() < 0.2:
        opts += [rng.choice(["-t", "--type"]), rng.choice(TYPES_GOOD)]
    if must == "label" or rng.random() < 0.2:
        opts += [rng.choice(["-l", "--label"]), rng.choice(LABELS_POOL)]
    if must == "label-any" or rng.random() < 0.25:
        for _ in range(rng.randint(1, 2)):
            opts += ["--label-any", rng.choice(LABELS_POOL)]
    if must == "exclude-label" or rng.random() < 0.25:
        opts += ["--exclude-label", rng.choice(LABELS_POOL)]
    if must == "assignee" or rng.random() < 0.2:
        opts += ["--assignee", rng.choice(assignees + ["", "nobody"])]
    if must == "unassigned" or rng.random() < 0.15:
        opts += ["--unassigned"]
    if must == "id" or (ids and rng.random() < 0.2):
        for _ in range(rng.randint(1, 2)):
            opts += ["--id", rng.choice(ids + ["z-999"]) if ids else "z-999"]
    if must == "priority" or rng.random() < 0.25:
        opts += [f"--priority={_pick_prio(rng)}"]
    if must == "priority-min" or rng.random() < 0.2:
        opts += ["--priority-min", str(rng.choice([0, 1, 2, 3, 4, 5]))]
    if must == "priority-max" or rng.random() < 0.2:
        opts += ["--priority-max", str(rng.choice([0, 1, 2, 3, 4, 5]))]
    if must == "title-contains" or rng.random() < 0.2:
        opts += ["--title-contains", rng.choice(["t", "T", "two", "%", "_", "\\", "\u00e9", ""])]
    if must == "desc-contains" or rng.random() < 0.2:
        opts += ["--desc-contains", rng.choice(["a", "TWO", "line", "k", "i", "s", ""])]
    if must == "notes-contains" or rng.random() < 0.15:
        opts += ["--notes-contains", rng.choice(["a", "TWO", "k", "i", "s", ""])]
    if must == "deferred" or rng.random() < 0.2:
        opts += ["--deferred"]
    if must == "overdue" or rng.random() < 0.25:
        opts += ["--overdue"]
    if rng.random() < 0.3:
        opts += [rng.choice(["-a", "--all"])]
    if must == "offset" or rng.random() < 0.35:
        opts += ["--offset", str(rng.choice([0, 1, 2, 3, 5, 20]))]
    if rng.random() < 0.4:
        opts += ["--limit", str(rng.choice([0, 1, 2, 4, 10]))]

    has_client = any(
        o in opts
        for o in ("--id", "--priority-min", "--priority-max", "--desc-contains", "--notes-contains", "--deferred", "--overdue")
    )
    if must == "sort" or rng.random() < 0.35:
        pool = SORTS if not (cmd == "search" and has_client and has_non_ascii_title) else SORTS[:-1]
        val = "bogus" if rng.random() < 0.04 else rng.choice(pool)
        opts += ["--sort", val]
    if must == "reverse" or rng.random() < 0.35:
        opts += [rng.choice(["-r", "--reverse"])]
    if must == "fields" or rng.random() < 0.35:
        opts += ["--fields", _pick_fields(rng)]

    return opts


def _ready_opts(rng, rows):
    opts = []
    living = [r["id"] for r in rows if not r.get("ephemeral") and "-wisp-" not in r["id"]]
    assignees = [r["assignee"] for r in rows if isinstance(r.get("assignee"), str) and r["assignee"]] or ["alice"]

    must = rng.choice([
        "assignee", "assignee_bare", "unassigned", "label", "label-any",
        "exclude-label", "type", "priority", "parent", "epic", "brief",
    ])

    if must == "assignee":
        opts += ["--assignee", rng.choice(assignees + ["nobody"])]
    elif must == "assignee_bare":
        opts += ["--assignee"]
        if rng.random() < 0.5:
            opts += ["--actor", rng.choice(assignees + ["bob", "  "])]
    elif must == "unassigned" or (rng.random() < 0.15 and "--assignee" not in opts):
        opts += ["--unassigned"]

    if must == "label" or rng.random() < 0.25:
        opts += [rng.choice(["-l", "--label"]), rng.choice(LABELS_POOL)]
    if must == "label-any" or rng.random() < 0.25:
        for _ in range(rng.randint(1, 2)):
            opts += ["--label-any", rng.choice(LABELS_POOL)]
    if must == "exclude-label" or rng.random() < 0.25:
        opts += ["--exclude-label", rng.choice(LABELS_POOL)]
    if must == "type" or rng.random() < 0.25:
        opts += [rng.choice(["-t", "--type"]), rng.choice(TYPES_GOOD)]
    if must == "priority" or rng.random() < 0.25:
        opts += [f"--priority={_pick_prio(rng)}"]

    if must == "epic":
        target = rng.choice(living) if living and rng.random() < 0.9 else "z-999"
        opts += ["--epic", target.upper() if rng.random() < 0.2 else target]
    elif must == "parent" or (living and rng.random() < 0.25):
        target = rng.choice(living) if living and rng.random() < 0.9 else "z-999"
        opts += ["--parent", target.upper() if rng.random() < 0.2 else target]
        if rng.random() < 0.5:
            opts += [rng.choice(["-r", "--recursive"])]
    elif rng.random() < 0.1:
        opts += ["--recursive"]

    if must == "brief" or rng.random() < 0.35:
        opts += ["--brief"]
    if rng.random() < 0.3:
        opts += ["--sort", rng.choice(["hybrid", "priority", "oldest"])]
    if rng.random() < 0.3:
        opts += ["--include-deferred"]
    if rng.random() < 0.35:
        opts += ["--limit", str(rng.choice([0, 1, 2, 5]))]

    return opts


def _blocked_opts(rng):
    opts = []
    must = rng.choice(["type", "priority", "label"])
    if must == "type" or rng.random() < 0.4:
        opts += [rng.choice(["-t", "--type"]), rng.choice(TYPES_GOOD)]
    if must == "priority" or rng.random() < 0.4:
        opts += [f"--priority={_pick_prio(rng)}"]
    if must == "label" or rng.random() < 0.4:
        opts += [rng.choice(["-l", "--label"]), rng.choice(LABELS_POOL)]
    if rng.random() < 0.35:
        opts += ["--limit", str(rng.choice([0, 1, 2, 5, 50]))]
    return opts


def case(rng, folder):
    base_words, data = shared.case(rng, folder)
    clock = [w for w in base_words if w.startswith("@clock=")]
    rows = _rows_of(data)
    cmd = rng.choice(["list", "list", "search", "search", "ready", "ready", "blocked"])
    no_db = ["--no-db"] * (rng.random() < 0.3)

    if rng.random() < 0.08:
        out_flags = ["-q"] + (["--format", "csv"] if cmd in ("list", "search") and rng.random() < 0.4 else [])
    elif cmd in ("ready", "blocked") and rng.random() < 0.2:
        out_flags = ["--robot"]
    elif rng.random() < 0.15:
        out_flags = ["--format", "json"]
    else:
        out_flags = ["--json"] + (["-q"] if rng.random() < 0.1 else [])

    if cmd == "list":
        args = ["list", *out_flags, *no_db, *_list_or_search_opts(rng, "list", rows)]
    elif cmd == "search":
        word = rng.choice(["a-", "t", "T", "x", "two", "line", "a", "hi"])
        args = ["search", word, *out_flags, *no_db, *_list_or_search_opts(rng, "search", rows)]
    elif cmd == "ready":
        args = ["ready", *out_flags, *no_db, *_ready_opts(rng, rows)]
    else:
        args = ["blocked", *out_flags, *no_db, *_blocked_opts(rng)]

    return [*clock, *args], data
