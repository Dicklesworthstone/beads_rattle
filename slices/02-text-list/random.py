"""Random trackers and text/CSV questions for slice 02 (`list`, `ready`, `blocked`, `search`)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

CSV_FIELD_ARGS = [
    "",
    "id,title",
    " id , title , status , priority , issue_type , assignee , owner ",
    "id,description,notes,external_ref,created_at,updated_at,closed_at,due_at,defer_until",
    "id,id,bogus,title",
    "bogus,also_bogus",
    "   ",
    "id,status,closed_at",
]

CSV_TITLES = [
    "=SUM(1,2)",
    "+1+1",
    "-flag",
    "@mention",
    "\tleading tab",
    "has, comma",
    'has "quotes"',
    "two\nlines",
    "cr\rline",
    "plain title",
    "a" * 85,
]


def tree_tracker(rng):
    """Build a valid tracker with hierarchical dotted ids and CSV-tricky titles."""
    names = ["a-1", "a-1.1", "a-1.2", "a-1.10", "a-1.1.1", "a-2", "a-2.3.1", "a-3"]
    chosen = rng.sample(names, rng.randint(1, len(names)))
    rows = []
    for name in chosen:
        row = shared.issue(rng, False, name, chosen)
        if rng.random() < 0.5:
            row["title"] = rng.choice(CSV_TITLES)
        if rng.random() < 0.3:
            row["assignee"] = rng.choice(["alice", "=evil", "a,b", ""])
        rows.append(row)
    rng.shuffle(rows)
    return ("\n".join(json.dumps(row) for row in rows) + "\n").encode("utf-8")


def case(rng, folder):
    if rng.random() < 0.25:
        data = tree_tracker(rng)
    else:
        _, data = shared.case(rng, folder)
    prefix = []
    if rng.random() < 0.5:
        prefix.append("@clock=1790000000." + rng.choice(["5", "000001", "123456789", f"{rng.randrange(10**9):09}"]))

    env_kind = rng.random()
    env_is_json = False
    if env_kind < 0.06:
        prefix.append("@BR_OUTPUT_FORMAT=plain")
    elif env_kind < 0.12:
        prefix.append("@BR_OUTPUT_FORMAT=csv")
    elif env_kind < 0.16:
        prefix.append("@BR_OUTPUT_FORMAT=json")
        env_is_json = True
    elif env_kind < 0.20:
        prefix.append("@BR_OUTPUT_FORMAT=bogus")
        prefix.append("@TOON_DEFAULT_FORMAT=csv")
    elif env_kind < 0.23:
        prefix.append("@TOON_DEFAULT_FORMAT=json")
        env_is_json = True

    cmd = rng.choice(["list", "list", "ready", "blocked", "search"])
    quiet = rng.random() < 0.06
    no_db = rng.random() < 0.25
    lim = rng.choice([[], [], ["--limit", str(rng.randint(0, 6))]])

    if cmd == "list":
        fmt = rng.choice([[], [], ["--format", "text"], ["--format", "csv"], ["--format", "csv"]])
        args = ["list", *fmt]
        for opt, vals, chance in (
            ("--status", shared.STATUSES[8:17] + ["open", "all", "IN_PROGRESS", "nothing"], 0.25),
            ("--type", shared.TYPES[4:11], 0.15),
            ("--label", shared.LABELS[:7], 0.15),
        ):
            while rng.random() < chance:
                args += [opt, rng.choice(vals)]
        if rng.random() < 0.4:
            args.append("--all")
        if rng.random() < 0.2:
            args.append("--long")
        if rng.random() < 0.2:
            args.append("--pretty")
        if rng.random() < 0.15:
            args.append("--tree")
        if rng.random() < 0.1:
            args.append("--wrap")
        if rng.random() < 0.1:
            args.append("--stats")
        if not env_is_json and rng.random() < 0.35:
            args += ["--fields", rng.choice(CSV_FIELD_ARGS)]
        args += lim
    elif cmd == "ready":
        fmt = rng.choice([[], [], ["--format", "text"]])
        args = ["ready", *fmt]
        args += rng.choice([[], [], ["--sort", "priority"], ["--sort", "oldest"], ["--sort", "hybrid"]])
        if rng.random() < 0.3:
            args.append("--include-deferred")
        if rng.random() < 0.15:
            args.append("--wrap")
        if rng.random() < 0.1:
            args.append("--stats")
        args += lim
    elif cmd == "blocked":
        fmt = rng.choice([[], [], ["--format", "text"]])
        args = ["blocked", *fmt]
        if rng.random() < 0.45:
            args.append("--detailed")
        if rng.random() < 0.35:
            args.append("--wrap")
        if rng.random() < 0.1:
            args.append("--stats")
        args += lim
    else:
        fmt = rng.choice([[], [], ["--format", "text"], ["--format", "csv"]])
        word = rng.choice(["a-", "t", "T", "two words", "line", "x", "zzzz", "a-1", "  t  ", "plain"])
        args = ["search", word, *fmt]
        if rng.random() < 0.4:
            args.append("--all")
        if rng.random() < 0.1:
            args.append("--long")
        if rng.random() < 0.1:
            args.append("--pretty")
        if rng.random() < 0.1:
            args.append("--tree")
        if rng.random() < 0.1:
            args.append("--wrap")
        if rng.random() < 0.1:
            args.append("--stats")
        if not env_is_json and rng.random() < 0.3:
            args += ["--fields", rng.choice(CSV_FIELD_ARGS)]
        args += lim

    if quiet:
        args.append("-q")
    if no_db:
        args.append("--no-db")
    return prefix + args, data
