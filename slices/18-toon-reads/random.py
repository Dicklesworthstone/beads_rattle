"""Random trackers and TOON questions across all slice-18 read commands."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

TOON_STRINGS = [
    "true", "false", "null", "007abc", "007", "0", "-0", "1e5", "-flag", "a:b", "a,b",
    "a[0]", "a{b}", " lead", "trail ", "line1\nline2\ttab", "cr\rhere", "esc\x1b[31m",
    'say "hi" \\ there', "plain-ok", "a.b", "1st",
]


def _parse_ids_and_sprinkle(rng, data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return [], data
    lines = [ln for ln in text.splitlines() if ln.strip()]
    rows = []
    ids = []
    sprinkle = rng.random() < 0.35
    for line in lines:
        try:
            row = json.loads(line)
        except Exception:
            return [], data
        if not isinstance(row, dict) or "id" not in row:
            return [], data
        ids.append(row["id"])
        if sprinkle:
            if rng.random() < 0.3:
                row["description"] = rng.choice(TOON_STRINGS)
            if rng.random() < 0.25:
                row["notes"] = rng.choice(TOON_STRINGS)
            if rng.random() < 0.15:
                row["labels"] = [rng.choice(["a", "007", "true", "a:b", "x-y", "-l"]) for _ in range(rng.randint(0, 2))]
        rows.append(row)
    if not sprinkle:
        return ids, data
    out = ("\n".join(json.dumps(r, ensure_ascii=rng.random() < 0.3) for r in rows) + ("\n" if rows else "")).encode("utf-8")
    return ids, out


def _env_prefix(rng):
    r = rng.random()
    if r < 0.50:
        return ["@BR_OUTPUT_FORMAT=toon"]
    if r < 0.72:
        return ["@TOON_DEFAULT_FORMAT=toon"]
    if r < 0.84:
        return ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon"]
    if r < 0.92:
        return ["@BR_OUTPUT_FORMAT=json"]
    return ["@BR_OUTPUT_FORMAT=toon"]


def _fmt_flags(rng, allow_robot=True):
    r = rng.random()
    if r < 0.38:
        return [], ["--format", "toon"] + (["--stats"] if rng.random() < 0.35 else []) + (["-q"] if rng.random() < 0.15 else [])
    if r < 0.58:
        return ["@BR_OUTPUT_FORMAT=toon"], (["--stats"] if rng.random() < 0.3 else [])
    if r < 0.72:
        return ["@TOON_DEFAULT_FORMAT=toon"], (["--stats"] if rng.random() < 0.25 else [])
    if r < 0.80:
        return ["@BR_OUTPUT_FORMAT=json"], ["--format", "toon"] + (["-q"] if rng.random() < 0.5 else [])
    if r < 0.88:
        return ["@BR_OUTPUT_FORMAT=toon"], ["--format", "json"]
    if r < 0.94:
        return ["@BR_OUTPUT_FORMAT=toon"], ["-q"]
    if allow_robot and rng.random() < 0.5:
        return [], ["--format", "toon", "--robot"]
    return [], ["--format", "toon", "--json"]


def case(rng, folder):
    words, data = shared.case(rng, folder)
    ids, data = _parse_ids_and_sprinkle(rng, data)
    prefix = [w for w in words if w.startswith("@clock=")]
    nodb = ["--no-db"] if rng.random() < 0.35 else []
    target = rng.choice(ids) if ids else "zz-1"

    pick = rng.randrange(13)
    if pick == 0:  # dep list
        ep, ef = _fmt_flags(rng, allow_robot=False)
        d = rng.choice([[], ["--direction", "up"], ["--direction", "both"]])
        return [*prefix, *ep, "dep", "list", target, *d, *nodb, *ef], data
    if pick == 1:  # dep tree
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        d = rng.choice([[], ["--direction", "up"], ["--direction", "both"], ["--format", "mermaid"]])
        return [*prefix, *ep, "dep", "tree", target, *d, *nodb, *q], data
    if pick == 2:  # graph
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        if rng.random() < 0.45:
            extra = rng.choice([[], ["--compact"], ["--dot"]])
            return [*prefix, *ep, "graph", "--all", *extra, *nodb, *q], data
        extra = rng.choice([[], ["--dependencies"], ["--compact"], ["--dot"]])
        return [*prefix, *ep, "graph", target, *extra, *nodb, *q], data
    if pick == 3:  # stats / status
        ep, ef = _fmt_flags(rng, allow_robot=True)
        cmd = rng.choice(["stats", "status"])
        flags = [f for f in ("--by-type", "--by-priority", "--by-assignee", "--by-label") if rng.random() < 0.25]
        return [*prefix, *ep, cmd, *flags, *nodb, *ef], data
    if pick == 4:  # count
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        by = rng.choice([[], ["--by", "status"], ["--by", "priority"], ["--by", "type"], ["--by-label"]])
        inc = ["--include-closed"] if rng.random() < 0.4 else []
        return [*prefix, *ep, "count", *by, *inc, *nodb, *q], data
    if pick == 5:  # stale
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        days = ["--days", str(rng.choice([0, 1, 7, 30, 365]))] if rng.random() < 0.6 else []
        return [*prefix, *ep, "stale", *days, *nodb, *q], data
    if pick == 6:  # coordination status
        ep, ef = _fmt_flags(rng, allow_robot=True)
        ok = rng.choice([[], ["--owner-kind", "human"], ["--owner-kind", "unknown"]])
        return [*prefix, *ep, "coordination", "status", *ok, *nodb, *ef], data
    if pick == 7:  # scheduler
        ep, ef = _fmt_flags(rng, allow_robot=True)
        lim = ["--limit", str(rng.choice([0, 1, 3]))] if rng.random() < 0.5 else []
        return [*prefix, *ep, "scheduler", *lim, *nodb, *ef], data
    if pick == 8:  # capacity exemptions / audit log / audit summary
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        sub = rng.randrange(3)
        if sub == 0:
            hist = ["--history"] if rng.random() < 0.4 else []
            return [*prefix, *ep, "capacity", "exemptions", *hist, *nodb, *q], data
        if sub == 1:
            return [*prefix, *ep, "audit", "log", target, *nodb, *q], data
        return [*prefix, *ep, "audit", "summary", "--days", str(rng.choice([7, 30])), *nodb, *q], data
    if pick == 9:  # query list
        ep = _env_prefix(rng)
        q = ["-q"] if rng.random() < 0.12 else []
        return [*prefix, *ep, "query", "list", *q], data
    if pick == 10:  # slice-03 list
        ep, ef = _fmt_flags(rng, allow_robot=False)
        opt = rng.choice([
            ["--priority", str(rng.randint(0, 4))],
            ["--fields", rng.choice(["id,title", "id,status,priority", "id,labels"])],
            ["--sort", rng.choice(["priority", "created", "updated"]), "--reverse"],
            ["--offset", str(rng.randint(0, 2)), "--limit", "3"],
        ])
        return [*prefix, *ep, "list", *opt, *nodb, *ef], data
    if pick == 11:  # slice-03 search / blocked
        ep, ef = _fmt_flags(rng, allow_robot=False)
        if rng.random() < 0.5:
            opt = rng.choice([["--priority", str(rng.randint(0, 4))], ["--fields", "id,title"]])
            return [*prefix, *ep, "search", rng.choice(["a", "e", "o", "1"]), *opt, *nodb, *ef], data
        return [*prefix, *ep, "blocked", "--priority", str(rng.randint(0, 4)), *nodb, *ef], data
    # pick == 12: slice-03 ready
    ep, ef = _fmt_flags(rng, allow_robot=True)
    opt = rng.choice([["--brief"], ["--priority", str(rng.randint(0, 4))], ["--unassigned"]])
    return [*prefix, *ep, "ready", *opt, *nodb, *ef], data
