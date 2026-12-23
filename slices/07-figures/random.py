"""Random trackers and questions for slice 07 (`stats`, `status`, `count`, `stale`)."""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

STATUS_FILTERS = [
    "open", "in_progress", "INPROGRESS", "blocked", "deferred", "closed", "tombstone", "pinned",
    "draft", "all", "ALL", " Open ", "open,blocked", "closed,deferred", "in_progress,open",
    "unknown", "", "open,all", "tas\u212a",
]
TYPE_FILTERS = [
    "task", "bug", "feature", "epic", "Epic", "tas\u212a", "task,bug", " docs ", "unknown", "",
]
PRIO_FILTERS = [
    "0", "1", "2", "3", "4", "P0", "p2", "+1", "-0", "0-2", "1-4", "P1-P3", "0,3", "1-2,4",
    " 2 , p3 ", "5", "3-1", "P-1", "bad",
]
BY_OPTS = [
    [], [], [],
    ["--by-status"], ["--by-priority"], ["--by-type"], ["--by-assignee"], ["--by-label"],
    ["--by", "status"], ["--by", "priority"], ["--by", "type"], ["--by", "assignee"], ["--by", "label"],
    ["--by-status", "--by-type"],
]
STALE_STATUS_FILTERS = [
    "open", "in_progress", "INPROGRESS", "blocked", "deferred", "closed", "tombstone",
    "open,blocked", "all", " open ", "unknown",
]


def _clock_prefix(rng):
    if rng.random() < 0.5:
        frac = rng.choice(["5", "000001", "123456789", "9994", "9996", f"{rng.randrange(10**9):09}"])
        sec = rng.choice(["1790000000", "1772000000", "1768000000", "1767500000"])
        return [f"@clock={sec}.{frac}"]
    return []


def case(rng, folder):
    _, data = shared.case(rng, folder)
    prefix = _clock_prefix(rng)
    common = ["--no-db"] * (rng.random() < 0.3) + ["-q"] * (rng.random() < 0.08)
    cmd = rng.choice(["stats", "stats", "status", "count", "count", "count", "stale", "stale"])

    if cmd in ("stats", "status"):
        args = [cmd]
        for flag in ("--by-type", "--by-priority", "--by-assignee", "--by-label"):
            if rng.random() < 0.25:
                args.append(flag)
        fmt_pick = rng.random()
        if fmt_pick < 0.45:
            args.append("--json")
        elif fmt_pick < 0.55:
            args.append("--robot")
        elif fmt_pick < 0.65:
            args += ["--format", "json"]
        elif fmt_pick < 0.75:
            args += ["--format", "text"]
        if rng.random() < 0.15:
            args.append("--no-activity")
        if rng.random() < 0.1:
            args.append("--stats")
        if rng.random() < 0.1:
            args += ["--activity-hours", rng.choice(["0", "24", "48"])]
        if rng.random() < 0.1:
            prefix = [rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=text", "@BR_OUTPUT_FORMAT=plain", "@TOON_DEFAULT_FORMAT=json"]), *prefix]
        return [*prefix, *args, *common], data

    if cmd == "count":
        args = ["count"]
        args += rng.choice(BY_OPTS)
        if rng.random() < 0.55:
            args.append("--json")
        if rng.random() < 0.2:
            args.append("--include-closed")
        if rng.random() < 0.2:
            args.append("--include-templates")
        if rng.random() < 0.12:
            args.append("--unassigned")
        for _ in range(rng.choice([0, 0, 1, 2])):
            args += ["--status", rng.choice(STATUS_FILTERS)]
        for _ in range(rng.choice([0, 0, 1])):
            args += ["--type", rng.choice(TYPE_FILTERS)]
        for _ in range(rng.choice([0, 0, 1])):
            args += ["--priority", rng.choice(PRIO_FILTERS)]
        if rng.random() < 0.15:
            args += ["--assignee", rng.choice(["", "a", "two words", "\u00e9", "nobody"])]
        if rng.random() < 0.15:
            args += ["--title-contains", rng.choice(["t", "T", "two", "line", "\u00e9", "nope"])]
        for _ in range(rng.choice([0, 0, 1, 2])):
            args += ["--exclude-label", rng.choice(["a", "B", "b", "a-b", "a:b", "z_9", "missing"])]
        if rng.random() < 0.08:
            prefix = [rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=json"]), *prefix]
        return [*prefix, *args, *common], data

    # stale
    args = ["stale"]
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.7:
        d = rng.choice(["0", "-0", "1", "7", "30", "120", "250", "260", "270", "365", "36500", "-1", "36501"])
        args.append(f"--days={d}" if d.startswith("-") else "--days")
        if not d.startswith("-"):
            args.append(d)
    for _ in range(rng.choice([0, 0, 1, 2])):
        args += ["--status", rng.choice(STALE_STATUS_FILTERS)]
    if rng.random() < 0.08:
        prefix = [rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=json"]), *prefix]
    return [*prefix, *args, *common], data
