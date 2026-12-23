"""Random trackers and filter/format questions for slice 29 (`list`, `search`, `ready`, `blocked`)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

ASSIGNEES = ["alice", "bob", "Alice", "=evil", "a,b", "carol", "\u00e9", ""]
SEARCH_TERMS = ["a-", "t", "T", "two", "line", "plain", "note", "desc", "\u00e9", "zzzz", "a-1", "  t  "]
SORT_KEYS = ["priority", "created_at", "updated_at", "title", "id", "status", "created", "updated", "bogus"]
PRIORITY_VALS = ["0", "1", "2", "3", "4", "P0", "P1", "p2", "0-2", "P1-P3", "1,3", "", "9", "high"]
JSON_FIELDS = [
    "id,title",
    "id,status,priority,labels,dependency_count,dependent_count",
    "id,assignee,due_at,defer_until,created_at,updated_at",
    "id,title,description,notes,issue_type,owner,external_ref",
    "id,id,title",
    "bogus",
    "",
]
CSV_FIELDS = [
    "id,title",
    "id,status,priority,assignee,owner,due_at,defer_until",
    "id,description,notes,closed_at",
    "id,bogus,title",
    "bogus",
    "",
]
TITLES_ASCII = [
    "Alpha task",
    "beta bug",
    "Gamma feature",
    "=SUM(1,2)",
    "+1+1",
    "-flag",
    "@mention",
    "has, comma",
    'has "quotes"',
    "two\nlines",
    "a" * 85,
]
TITLES_MIXED = TITLES_ASCII + ["caf\u00e9 fix", "\u00e9t\u00e9 plan", "plain title"]
DESCS = ["", "first desc", "Alpha DESC", "line\nbreak", "has, comma", "caf\u00e9 notes", "match-me"]
NOTES = ["", "note one", "BETA note", "two\nlines", "caf\u00e9 memo", "secret-tag"]
STATUS_FILTER = ["open", "in_progress", "blocked", "deferred", "closed", "done", "pinned", "all", "IN_PROGRESS", "bogus"]
TYPE_FILTER = ["task", "bug", "feature", "epic", "Epic", "docs", "custom"]
LABEL_FILTER = ["a", "B", "b", "a-b", "a:b", "z_9", "ab", "missing", "a,b", "a, b"]


def make_tracker(rng, ascii_titles=False):
    """Build a tracker with dotted ids, parent-child and blocks edges, dates, labels, and assignees."""
    if rng.random() < 0.35:
        pool = ["a-1", "a-1.1", "a-1.2", "a-1.1.1", "a-1.10", "a-2", "a-2.1", "a-3", "a-4", "a-5"]
        names = rng.sample(pool, rng.randint(1, len(pool)))
    else:
        count = min(int(rng.expovariate(0.18)) + 1, 18)
        names = [f"a-{i}" for i in range(1, count + 1)]

    titles = TITLES_ASCII if ascii_titles else TITLES_MIXED
    rows = []
    for name in names:
        row = shared.issue(rng, False, name, names)
        if rng.random() < 0.65:
            row["title"] = rng.choice(titles)
        elif ascii_titles and not row["title"].isascii():
            row["title"] = rng.choice(TITLES_ASCII)
        if rng.random() < 0.45:
            row["assignee"] = rng.choice(ASSIGNEES[:7])
        elif rng.random() < 0.25:
            row.pop("assignee", None)
        if rng.random() < 0.4:
            row["description"] = rng.choice(DESCS)
        if rng.random() < 0.4:
            row["notes"] = rng.choice(NOTES)
        if rng.random() < 0.45:
            row["labels"] = [rng.choice(shared.LABELS[:8]) for _ in range(rng.randint(0, 3))]
        rows.append(row)
    rng.shuffle(rows)
    data = ("\n".join(json.dumps(row, ensure_ascii=rng.random() < 0.4) for row in rows) + "\n").encode("utf-8")
    return names, data


def maybe_add_many(rng, args, flag, values, chance):
    while rng.random() < chance:
        args += [flag, rng.choice(values)]


def pick_format(rng, cmd, prefix):
    """Add CLI format flags and/or environment format variables."""
    env_r = rng.random()
    if env_r < 0.08:
        prefix.append("@BR_OUTPUT_FORMAT=text")
    elif env_r < 0.16:
        prefix.append("@BR_OUTPUT_FORMAT=csv")
    elif env_r < 0.26:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
    elif env_r < 0.36:
        prefix.append("@BR_OUTPUT_FORMAT=json")
    elif env_r < 0.41:
        prefix.append("@BR_OUTPUT_FORMAT=bogus")
        prefix.append("@TOON_DEFAULT_FORMAT=" + rng.choice(["text", "csv", "toon", "json"]))
    elif env_r < 0.47:
        prefix.append("@TOON_DEFAULT_FORMAT=" + rng.choice(["toon", "json", "csv"]))

    if rng.random() < 0.12:
        prefix.append("@TOON_STATS=1")

    cli_fmt = []
    fmts = [[], [], ["--format", "text"], ["--format", "toon"], ["--format", "json"], ["--json"]]
    if cmd in ("list", "search"):
        fmts += [["--format", "csv"], ["--format", "csv"]]
    else:
        fmts += [["--robot"]]
    cli_fmt += rng.choice(fmts)
    if rng.random() < 0.10:
        cli_fmt.append("--stats")
    if rng.random() < 0.07:
        cli_fmt.append("-q")
    return cli_fmt


def case(rng, folder):
    cmd = rng.choice(["list", "list", "list", "search", "search", "ready", "ready", "blocked"])
    want_wrap = rng.random() < 0.15
    if rng.random() < 0.08:
        _, data = shared.case(rng, folder)
        names = ["a-1", "a-2", "a-3"]
        want_wrap = False
    else:
        names, data = make_tracker(rng, ascii_titles=(cmd == "blocked" and want_wrap))

    prefix = []
    if rng.random() < 0.45:
        prefix.append("@clock=1790000000." + rng.choice(["5", "000001", "123456789", f"{rng.randrange(10**9):09}"]))

    args = []
    fmt_args = pick_format(rng, cmd, prefix)
    no_db = ["--no-db"] if rng.random() < 0.25 else []
    lim = rng.choice([[], [], ["--limit", str(rng.randint(0, 6))]])

    if cmd in ("list", "search"):
        if cmd == "list":
            args = ["list"]
        else:
            args = ["search", rng.choice(SEARCH_TERMS)]

        maybe_add_many(rng, args, "--status", STATUS_FILTER, 0.25)
        maybe_add_many(rng, args, "--type", TYPE_FILTER, 0.20)
        maybe_add_many(rng, args, "-l", LABEL_FILTER, 0.22)
        maybe_add_many(rng, args, "--label-any", LABEL_FILTER, 0.20)
        maybe_add_many(rng, args, "--exclude-label", LABEL_FILTER, 0.18)
        maybe_add_many(rng, args, "-p", PRIORITY_VALS, 0.22)

        if rng.random() < 0.20:
            args += ["--assignee", rng.choice(ASSIGNEES)]
        if rng.random() < 0.15:
            args.append("--unassigned")
        if rng.random() < 0.18:
            picked = rng.sample(names, min(len(names), rng.randint(1, 3)))
            if rng.random() < 0.4:
                args += ["--id", ",".join(picked)]
            else:
                for one in picked:
                    args += ["--id", one]
        if rng.random() < 0.15:
            args += ["--priority-min", str(rng.randint(0, 5))]
        if rng.random() < 0.15:
            args += ["--priority-max", str(rng.randint(0, 5))]
        if rng.random() < 0.20:
            args += ["--title-contains", rng.choice(["alpha", "ALPHA", "bug", "plain", "caf\u00e9", "missing", ""])]
        if rng.random() < 0.18:
            args += ["--desc-contains", rng.choice(["desc", "ALPHA", "match", "line", "missing", ""])]
        if rng.random() < 0.18:
            args += ["--notes-contains", rng.choice(["note", "beta", "secret", "missing", ""])]
        if rng.random() < 0.30:
            args.append("--all")
        if rng.random() < 0.16:
            args.append("--deferred")
        if rng.random() < 0.16:
            args.append("--overdue")
        if rng.random() < 0.30:
            # Avoid DISC-039 non-ASCII title sort refusal when client filters are active unless tested rarely.
            sort_pool = [k for k in SORT_KEYS if k != "title"] if rng.random() < 0.7 else SORT_KEYS
            args += ["--sort", rng.choice(sort_pool)]
        if rng.random() < 0.20:
            args.append("--reverse")
        if rng.random() < 0.25:
            args += ["--offset", str(rng.randint(0, 5))]
        if rng.random() < 0.18:
            args.append("--long")
        if rng.random() < 0.18:
            args.append("--pretty")
        if rng.random() < 0.18:
            args.append("--tree")
        if want_wrap:
            args.append("--wrap")
        if rng.random() < 0.28:
            args += ["--fields", rng.choice(JSON_FIELDS + CSV_FIELDS)]
        args += fmt_args + lim + no_db

    elif cmd == "ready":
        args = ["ready"]
        if rng.random() < 0.22:
            if rng.random() < 0.35:
                prefix.append("@BD_ACTOR=" + rng.choice(["alice", "bob", "carol"]))
                args.append("--assignee")
            else:
                args += ["--assignee", rng.choice(ASSIGNEES[:7])]
        if rng.random() < 0.15:
            args.append("--unassigned")
        maybe_add_many(rng, args, "-l", LABEL_FILTER, 0.22)
        maybe_add_many(rng, args, "--label-any", LABEL_FILTER, 0.20)
        maybe_add_many(rng, args, "--exclude-label", LABEL_FILTER, 0.18)
        maybe_add_many(rng, args, "--type", TYPE_FILTER, 0.20)
        maybe_add_many(rng, args, "-p", PRIORITY_VALS, 0.22)
        if rng.random() < 0.22:
            parent_id = rng.choice(names + ["missing-1"])
            if rng.random() < 0.45:
                args += ["--epic", parent_id]
            else:
                args += ["--parent", parent_id]
                if rng.random() < 0.5:
                    args.append("--recursive")
        if rng.random() < 0.25:
            args += ["--sort", rng.choice(["hybrid", "priority", "oldest"])]
        if rng.random() < 0.25:
            args.append("--include-deferred")
        if rng.random() < 0.22:
            args.append("--brief")
        if want_wrap:
            args.append("--wrap")
        args += fmt_args + lim + no_db

    else:
        args = ["blocked"]
        maybe_add_many(rng, args, "--type", TYPE_FILTER, 0.28)
        maybe_add_many(rng, args, "-p", PRIORITY_VALS, 0.28)
        maybe_add_many(rng, args, "-l", LABEL_FILTER, 0.28)
        if rng.random() < 0.35:
            args.append("--detailed")
        if want_wrap:
            args.append("--wrap")
        args += fmt_args + lim + no_db

    return prefix + args, data
