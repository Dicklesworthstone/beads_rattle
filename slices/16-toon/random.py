"""Random trackers, and TOON questions across all ported read commands."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

TOON_STRINGS = [
    "true", "false", "null", "007abc", "007", "0", "-0", "1e5", "-flag", "a:b", "a,b",
    "a[0]", "a{b}", " lead", "trail ", "line1\nline2\ttab", "cr\rhere", "esc\x1b[31m",
    "c1\u0085x", 'say "hi" \\ there', "plain-ok", "a.b", "1st",
]


def sprinkle_toon_strings(rng, data):
    """Occasionally inject TOON-sensitive strings and statuses into a valid JSONL tracker."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    lines = text.splitlines()
    if not lines:
        return data
    rows = []
    for line in lines:
        try:
            row = json.loads(line)
        except Exception:
            return data
        if not isinstance(row, dict):
            return data
        if rng.random() < 0.35:
            row["description"] = rng.choice(TOON_STRINGS)
        if rng.random() < 0.25:
            row["notes"] = rng.choice(TOON_STRINGS)
        if rng.random() < 0.20 and row.get("status") == "open":
            row["status"] = rng.choice(["open", "in_progress", "in-review", "a.b", "_x9", "true", "1st"])
        if rng.random() < 0.15:
            row["labels"] = [rng.choice(["a", "007", "true", "a:b", "x-y", "a.b", "-l"]) for _ in range(rng.randint(0, 3))]
        rows.append(json.dumps(row, ensure_ascii=rng.random() < 0.3))
    return ("\n".join(rows) + "\n").encode("utf-8")


def case(rng, folder):
    words, data = shared.case(rng, folder)
    if rng.random() < 0.35:
        data = sprinkle_toon_strings(rng, data)
    prefix = []
    rest = list(words)
    while rest and rest[0].startswith("@"):
        prefix.append(rest.pop(0))
    if rng.random() < 0.12:
        rest = ["label", "list-all"] + (["--no-db"] if rng.random() < 0.3 else [])
    else:
        rest = [w for w in rest if w != "--json"]
    cmd = rest[0] if rest else ""
    if cmd in ("ready", "blocked", "show", "list", "search"):
        roll = rng.random()
        if roll < 0.35:
            extra = ["--format", "toon"] + (["--stats"] if rng.random() < 0.35 else []) + (["-q"] if rng.random() < 0.12 else [])
        elif roll < 0.55:
            prefix.append("@BR_OUTPUT_FORMAT=toon")
            extra = ["--stats"] if rng.random() < 0.3 else []
        elif roll < 0.70:
            prefix.append("@TOON_DEFAULT_FORMAT=toon")
            extra = ["--stats"] if rng.random() < 0.25 else []
        elif roll < 0.78:
            prefix.extend(["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon"])
            extra = []
        elif roll < 0.84:
            prefix.append("@BR_OUTPUT_FORMAT=json")
            extra = ["--format", "toon"] + (["-q"] if rng.random() < 0.5 else [])
        elif roll < 0.90:
            prefix.append("@BR_OUTPUT_FORMAT=toon")
            extra = ["--format", "json"]
        elif roll < 0.95:
            prefix.append("@BR_OUTPUT_FORMAT=toon")
            extra = ["-q"]
        else:
            extra = ["--format", "toon", "--json"]
        return [*prefix, *rest, *extra], data
    roll = rng.random()
    if roll < 0.45:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
        extra = []
    elif roll < 0.70:
        prefix.append("@TOON_DEFAULT_FORMAT=toon")
        extra = []
    elif roll < 0.82:
        prefix.extend(["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon"])
        extra = []
    elif roll < 0.90:
        prefix.append("@BR_OUTPUT_FORMAT=json")
        extra = []
    elif roll < 0.95:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
        extra = ["-q"]
    else:
        prefix.append("@BR_OUTPUT_FORMAT=toon")
        extra = ["--json"]
    return [*prefix, *rest, *extra], data
