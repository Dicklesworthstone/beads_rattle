"""Random trackers, and the questions of slice 08 (`lint`, `orphans`, `changelog`, `vcs-status`)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

MD_PARTS = [
    "## Steps to Reproduce\n1. run it\n",
    "## Acceptance Criteria:\n- passes\n",
    "## Success Criteria ##\nAll green\n",
    "### Steps to Reproduce\n```\ninside fence\n```\n",
    "```\n## Acceptance Criteria\nnot a heading\n```\n",
    "## Acceptance Criteria\n### Subheading only\n",
    "    ## Acceptance Criteria\nindented 4 spaces\n",
    "## Steps to Reproduce\r\n\r\nbody line\r\n",
    "~~~rust\n## Success Criteria\n~~~\n",
    "plain text only",
    "",
]

LINT_TYPES = ["bug", "BUG", "feature", "task", "epic", "chore", "docs", "question", "custom", " task ", ""]
LINT_STATUSES = [
    "open", "OPEN", "  open  ", "in_progress", "inprogress", "INPROGRESS",
    "closed", "done", "deferred", "blocked", "all", "ALL", "", "   ", "unknown",
]
SINCES = [
    "+2h", "-7d", "-30m", "-2w", "+0d", "-0m", "-999999999999w", "+999999999999w",
    "today", "TODAY", "yesterday", "tomorrow", "next-week", "nextweek", "  today  ",
    "2026-01-01T00:00:00Z", "2026-03-01T00:00:00Z", "2026-01-05T10:00:00+02:00",
    "2026-01-05T10:00:00+02:00:00", "2026-03-01T00:00:00.500Z", "2026-09-21T14:13:20Z",
    "2026-01-01", "2026-03-01", "2026-09-21", "2025-12-31", "  2026-03-01  ",
    "bogus", "", "2026-02-30", "+5x",
]


def parse_rows(data):
    """Return parsed JSONL dicts if `data` is clean UTF-8 JSONL of objects, else None."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    rows = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return None
        if not isinstance(obj, dict) or not isinstance(obj.get("id"), str):
            return None
        rows.append(obj)
    return rows


def enrich_markdown(rng, rows):
    """Give some issues rich markdown descriptions so `lint` exercises headings, fences, and CRLF."""
    out = []
    for row in rows:
        item = dict(row)
        if rng.random() < 0.45:
            item["description"] = "\n".join(rng.choice(MD_PARTS) for _ in range(rng.randint(1, 3)))
        out.append(json.dumps(item, ensure_ascii=rng.random() < 0.3, separators=(",", ":")))
    return ("\n".join(out) + "\n").encode("utf-8")


def lint_question(rng, rows):
    args = ["lint"]
    if rows and rng.random() < 0.35:
        usable = [r["id"] for r in rows if "-wisp-" not in r["id"] and not r.get("ephemeral")]
        if usable:
            count = rng.choice([1, 1, 2, 3])
            ids = [rng.choice(usable) for _ in range(count)]
            ids = [i.upper() if rng.random() < 0.15 else i for i in ids]
            if rng.random() < 0.15:
                ids.append("zz-999")
            args += ids
            if rng.random() < 0.25:
                args += ["-t", rng.choice(LINT_TYPES)]
            if rng.random() < 0.25:
                args += ["-s", rng.choice(LINT_STATUSES)]
    else:
        if rng.random() < 0.35:
            args += [rng.choice(["-t", "--type"]), rng.choice(LINT_TYPES)]
        if rng.random() < 0.5:
            args += [rng.choice(["-s", "--status"]), rng.choice(LINT_STATUSES)]
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.3:
        args.append("--no-db")
    return args


def orphans_question(rng):
    args = ["orphans"]
    mode = rng.random()
    if mode < 0.4:
        args.append("--json")
    elif mode < 0.6:
        args.append("--robot")
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.25:
        args.append("--details")
    if rng.random() < 0.2:
        args.append("--fix")
    if rng.random() < 0.35:
        args.append("--no-db")
    return args


def changelog_question(rng):
    args = ["changelog"]
    pick = rng.random()
    if pick < 0.65:
        since = rng.choice(SINCES)
        if since.startswith("-"):
            args.append(f"--since={since}")
        else:
            args += ["--since", since]
    elif pick < 0.72:
        args += ["--since-tag", "v1.0"]
    elif pick < 0.78:
        args += ["--since-commit", "deadbeef"]
    mode = rng.random()
    if mode < 0.45:
        args.append("--json")
    elif mode < 0.65:
        args.append("--robot")
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.4:
        args.append("--no-db")
    return args


def vcs_question(rng):
    args = ["vcs-status"]
    kind = rng.random()
    is_error = False
    if kind < 0.25:
        args.append("--runtime-files")
    elif kind < 0.45:
        pass
    elif kind < 0.6:
        args += ["--jsonl", rng.choice([".beads/issues.jsonl", ".beads/other.jsonl", ".beads/missing/a.jsonl"])]
    elif kind < 0.72:
        args += ["--jsonl", "/nonexistent_beads_dir_08/a.jsonl", "--allow-external-jsonl"]
    elif kind < 0.82:
        args += ["--jsonl", "/nonexistent_beads_dir_08/a.jsonl"]
        is_error = True
    elif kind < 0.9:
        args += ["--jsonl", rng.choice([".beads/other.txt", ".beads/.git/a.jsonl"])]
        is_error = True
    else:
        args += ["--timeout-ms", rng.choice(["24", "30001"])]
        is_error = True

    if not is_error and rng.random() < 0.4:
        args += ["--timeout-ms", rng.choice(["25", "500", "2000", "30000"])]
    if is_error and rng.random() < 0.5:
        args.append(rng.choice(["--json", "--robot"]))
    elif rng.random() < 0.2:
        args.append("-q")
    return args


def case(rng, folder):
    words, data = shared.case(rng, folder)
    clock = [words[0]] if words and words[0].startswith("@clock=") else []
    rows = parse_rows(data)
    cmd = rng.choice(["lint", "lint", "lint", "changelog", "changelog", "orphans", "vcs-status"])
    if cmd == "lint":
        if rows and rng.random() < 0.4:
            data = enrich_markdown(rng, rows)
        return [*clock, *lint_question(rng, rows)], data
    if cmd == "orphans":
        return [*clock, *orphans_question(rng)], data
    if cmd == "changelog":
        return [*clock, *changelog_question(rng)], data
    return [*clock, *vcs_question(rng)], data
