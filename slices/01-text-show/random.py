"""Random trackers and plain-text/format questions for show, comments, comments list, and dep cycles."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

# Wide/non-ASCII tokens without class-9 characters (classes 0, 1, 2, 3+FE0F, 4)
WIDE_WORDS = [
    "alpha", "word", "—", "§", "→", "–", "…", "−", "≤", "×",
    "café", "e\u0301", "e\u0301\u0301", "a\u200bb", "中", "日本語",
    "⚠", "⚠\ufe0f", "©", "©\ufe0f", "#\ufe0f", "*\ufe0f", "0\ufe0f", "9\ufe0f",
    "✅", "🚀", "0123456789", "foo\tbar",
]
INDENTS = ["", "  ", "\t", "   ", "\u00a0\u00a0", "\u3000", "\u2003\u202f"]


def _wide_body(rng):
    lines = []
    for _ in range(rng.randint(1, 3)):
        indent = rng.choice(INDENTS)
        words = [rng.choice(WIDE_WORDS) for _ in range(rng.randint(8, 35))]
        lines.append(indent + " ".join(words))
    return "\n".join(lines)


def _parse_and_maybe_enrich(rng, data):
    """Parse bytes JSONL, optionally inject wide class-0..4 bodies, and return (bytes, live_ids)."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data, []
    enrich = rng.random() < 0.45
    out_lines = []
    live_ids = []
    for raw in text.splitlines():
        if not raw.strip():
            out_lines.append(raw)
            continue
        try:
            obj = json.loads(raw)
        except Exception:
            out_lines.append(raw)
            continue
        if isinstance(obj, dict) and isinstance(obj.get("id"), str) and obj["id"]:
            ident = obj["id"]
            if not obj.get("ephemeral") and "-wisp-" not in ident:
                live_ids.append(ident)
            if enrich and rng.random() < 0.6:
                field = rng.choice(["description", "design", "notes", "prerequisites", "acceptance_criteria"])
                obj[field] = _wide_body(rng)
            if enrich and isinstance(obj.get("comments"), list) and obj["comments"] and rng.random() < 0.5:
                if isinstance(obj["comments"][0], dict):
                    obj["comments"][0]["text"] = _wide_body(rng)
            if enrich:
                out_lines.append(json.dumps(obj, ensure_ascii=False))
                continue
        out_lines.append(raw)
    if enrich:
        data = ("\n".join(out_lines) + ("\n" if text.endswith("\n") else "")).encode("utf-8")
    return data, live_ids


def case(rng, folder):
    _, data = shared.case(rng, folder)
    data, ids = _parse_and_maybe_enrich(rng, data)

    prefix = []
    if rng.random() < 0.25:
        prefix.append("@USER=" + rng.choice(["alice", "", "bob\t1", "carol"]))
    if rng.random() < 0.2:
        prefix.append(rng.choice(["@clock=1790000000.5", "@clock=1790000000.123456789", "@clock=1767225600"]))
    if rng.random() < 0.2:
        prefix.append("@BR_OUTPUT_FORMAT=" + rng.choice(["text", "plain", "csv", "json", " Text ", "bogus"]))

    kind = rng.random()
    if kind < 0.50:
        if ids:
            chosen = rng.sample(ids, min(len(ids), rng.choice([1, 1, 1, 2, 3])))
            if rng.random() < 0.15:
                chosen = [c.upper() for c in chosen]
            if rng.random() < 0.08:
                chosen.append("zz-missing-999")
        else:
            chosen = ["zz-missing-999"]
        args = ["show", *chosen]
        r = rng.random()
        if r < 0.20:
            args.append("--no-wrap")
        elif r < 0.35:
            args.append("--wrap")
        if rng.random() < 0.15:
            args += ["--format", rng.choice(["text", "json"])]
        if rng.random() < 0.15:
            args.append("--json")
        if rng.random() < 0.10:
            args.append("-q")
        if rng.random() < 0.15:
            args.append("--stats")
        if rng.random() < 0.10:
            args.append("-v")
        if rng.random() < 0.10:
            args.append("--no-color")
        return prefix + args, data

    if kind < 0.78:
        target = rng.choice(ids) if (ids and rng.random() < 0.9) else "zz-missing-999"
        if rng.random() < 0.15:
            target = target.upper()
        base = rng.choice([["comments"], ["comments", "list"], ["comment"], ["comment", "list"]])
        args = [*base, target]
        if rng.random() < 0.20:
            args.append("--wrap")
        if rng.random() < 0.25:
            args.append("--no-db")
        if rng.random() < 0.15:
            args.append("--json")
        if rng.random() < 0.10:
            args.append("-q")
        if rng.random() < 0.10:
            args.append("-v")
        if rng.random() < 0.10:
            args.append("--no-color")
        return prefix + args, data

    args = ["dep", "cycles"]
    if rng.random() < 0.35:
        args.append("--blocking-only")
    if rng.random() < 0.35:
        args.append("--include-closed")
    if rng.random() < 0.25:
        args.append("--no-db")
    if rng.random() < 0.15:
        args.append("--json")
    if rng.random() < 0.10:
        args.append("-q")
    if rng.random() < 0.10:
        args.append("-v")
    if rng.random() < 0.10:
        args.append("--no-color")
    return prefix + args, data
