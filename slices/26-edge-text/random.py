"""Random trackers and commands for slice 26 (`26-edge-text`, S45: all 11 DISC areas)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

EDGE_STATUSES = [
    "open",
    "in_progress",
    "blocked",
    "deferred",
    "closed",
    "in review",
    "a:b",
    "x\x01\u00e9",
    "\uA7CE\u16EA0",
    "\u039f\u03a3",
    "\u03a3\u0391",
    "\u00a0DONE\u00a0",
    "\x1fdone",
    "CAF\u00c9",
    "bloc\u212aed",
    "tombstone",
]

EDGE_TYPES = [
    "task",
    "bug",
    "feature",
    "epic",
    "CAF\u00c9",
    "tas\u212a",
    "a:b",
    "in review",
    "\u039f\u03a3",
    "x\x07y",
]

EDGE_DEP_KINDS = [
    "blocks",
    "parent-child",
    "related",
    "bloc\u212as",
    "\u00c9",
    "\u00e9",
    "CAF\u00c9",
    "a:b",
]

EDGE_TEXTS = [
    "caf\u00e9 latte",
    "SA\u00c9 brew",
    "\u017fa ascii",
    "\u00c9 upper",
    "\u00e4 umlaut",
    "e plain",
    "\u00e9 lower",
    "has i\u0307 dot",
    "greek \u03bf\u03c2 end",
    "\u0130 upper dot",
    "k\u00e9vin note",
    "\u212a\u00e9vin",
    "\u03a3\u0391 start",
    "plain text",
]

WIDE_CHUNKS = [
    "\U0001f468\u200d\U0001f469\u200d\U0001f467\u200d\U0001f466",
    "\U0001f1fa\U0001f1f8\U0001f1ef\U0001f1f5",
    "\u0644\u0627",
    "\U0001f44b\U0001f3fd",
    "\u2764\uFE0F",
    "\u2600\uFE0E",
    "1\uFE0F\u20E3",
    "\u1780\u17D2\u1780",
    "\u2D4F\u2D7F\u2D3E",
    "\u6F22e\u0301",
    "e\u0301",
    "a\u0300",
    "word",
    "\U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f",
]

EDGE_TASKS = [
    "- [ ] caf\u00e9",
    "- [ ] \u03bf\u03c2",
    "- [ ] \u0130",
    "- [ ] \u212a",
    "- [x] \u00fcber",
    "- [ ] \u03a3\u0391",
    "- [x] r\u00e9sum\u00e9",
    "- [ ] plain",
]


def _clock(rng):
    if rng.random() < 0.4:
        return ["@clock=1790000000." + rng.choice(["5", "000001", "123456789"])]
    return []


def _edge_tracker(rng, prefix="a"):
    count = rng.randint(2, 7)
    names = [f"{prefix}-{i}" for i in range(1, count + 1)]
    if count >= 4 and rng.random() < 0.5:
        names[1] = f"{prefix}-1.2"
        names[2] = f"{prefix}-1.2.1"
    if count >= 5 and rng.random() < 0.4:
        names[3] = f"{prefix}-2a"
        names[4] = f"{prefix}-3a"
    rows = []
    for idx, name in enumerate(names):
        row = shared.issue(rng, False, name, names)
        row["title"] = rng.choice(EDGE_TEXTS)
        row["status"] = rng.choice(EDGE_STATUSES)
        if row["status"].strip().lower() in ("closed", "done", "tombstone"):
            row["closed_at"] = "2026-03-01T00:00:00Z"
        row["issue_type"] = rng.choice(EDGE_TYPES)
        row["description"] = rng.choice(EDGE_TEXTS)
        row["notes"] = rng.choice(EDGE_TEXTS)
        row["assignee"] = rng.choice(["", "alice", "bob", "carol", "dave", "true", "42"])
        if rng.random() < 0.35:
            row["acceptance_criteria"] = "\n".join(rng.sample(EDGE_TASKS, rng.randint(2, 5)))
        if rng.random() < 0.3:
            row["external_ref"] = rng.choice([
                f"  gh-{idx}  ",
                f"\u00a0gh-{idx}\u3000",
                f"gh-{idx}",
                f" gh {idx} ",
                "  " + "x" * 200 + "  ",
            ])
        if idx > 0 and rng.random() < 0.45:
            dep_kind = "parent-child" if "." in name else rng.choice(EDGE_DEP_KINDS)
            target = names[0] if "." in name and name.count(".") == 1 else names[idx - 1]
            row["dependencies"] = [{
                "issue_id": name,
                "depends_on_id": target,
                "type": dep_kind,
                "created_at": "2026-01-02T03:04:05Z",
            }]
        rows.append(row)
    lines = [json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows]
    return rows, ("\n".join(lines) + "\n").encode("utf-8")


def _wide_text(rng, lo=10, hi=40):
    n = rng.randint(lo, hi)
    sep = rng.choice([" ", "", " "])
    return sep.join(rng.choice(WIDE_CHUNKS) for _ in range(n)) + " end"


def _raw_nul_or_lone(rng):
    base = (
        '{"id":"a-1","title":"Title","status":"open","priority":2,"issue_type":"task",'
        '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z",'
    )
    tail = (
        '\n{"id":"a-2","title":"Two","status":"open","priority":2,"issue_type":"task",'
        '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
    )
    variant = rng.choice([
        r'"sender":"a\u0000b","close_reason":"c\u0000d","extra_unknown":"e\u0000f",'
        r'"dependencies":[{"issue_id":"a-1","depends_on_id":"a-2","type":"k\u0000v",'
        r'"metadata":"{\"m\":\"\\u0000\"}","created_at":"2026-01-02T03:04:05Z"}],'
        r'"comments":[{"id":1,"issue_id":"a-1","author":"u\u0000v","text":"ok","created_at":"2026-01-02T03:04:05Z"}]',
        r'"extra":"\ud800","nested":{"k":"\udc00","arr":["\ud801"]}',
        r'"bad\ud800key":1',
        r'"sender":"\ud800"',
        r'"title":"a\u0000b"',
        r'"description":"a\u0000b"',
        r'"design":"a\u0000b"',
        r'"notes":"a\u0000b"',
        r'"status":"a\u0000b"',
        r'"issue_type":"a\u0000b"',
        r'"external_ref":"a\u0000b"',
        r'"comments":[{"id":1,"issue_id":"a-1","author":"a","text":"a\u0000b","created_at":"2026-01-02T03:04:05Z"}]',
        r'"dependencies":[{"issue_id":"a-1","depends_on_id":"a-2","type":"blocks","metadata":"\"\\ud800\"","created_at":"2026-01-02T03:04:05Z"}]',
    ])
    return (base + variant + "}" + tail).encode("utf-8")


def case(rng, folder):
    clock = _clock(rng)
    no_db = ["--no-db"] if rng.random() < 0.2 else []
    bucket = rng.random()

    if bucket < 0.14:
        # DISC-005 / DISC-013 / DISC-039: list with Unicode/space/colon/control status, type, desc/notes filters
        rows, data = _edge_tracker(rng)
        args = ["list", rng.choice(["--json", "--format", "text"][:1])]
        if rng.random() < 0.35:
            args += ["--status", rng.choice([
                "IN REVIEW", "\u03bf\u03c2", "\u03a3\u0391", "CAF\u00c9", " \u00a0ALL\t ", "closed", "a:b", "open",
            ])]
        if rng.random() < 0.35:
            args += ["--type", rng.choice(["CAF\u00c9", "task", "tas\u212a", "\u03bf\u03c2", "a:b"])]
        if rng.random() < 0.3:
            args += ["--desc-contains", rng.choice(["\u0130", "\u017f\u00e9", "CAF\u00c9", "i\u0307"])]
        if rng.random() < 0.3:
            args += ["--notes-contains", rng.choice(["\u039f\u03a3", "\u212a\u00c9", "k\u00e9"])]
        if rng.random() < 0.4:
            args.append("--all")
        return [*clock, *args, *no_db], data

    if bucket < 0.28:
        # DISC-016 / DISC-039: search with non-ASCII queries, filters, and --sort title (client filters vs none)
        rows, data = _edge_tracker(rng)
        q = rng.choice(["CAF\u00c9", "\u017fa\u00e9", "sa", "\u0130", "a-", "\u039f\u03a3", "\u212a\u00e9", "\u00e9"])
        fmt = rng.choice([["--json"], [], ["--format", "csv"]])
        args = ["search", q, *fmt]
        if rng.random() < 0.5:
            args += ["--sort", "title"]
            if rng.random() < 0.5:
                args.append("--reverse")
        if rng.random() < 0.5:
            args += ["--priority-min", "0"]
        if rng.random() < 0.25:
            args += ["--status", rng.choice(["CAF\u00c9", "open", " \u00a0all "])]
        if rng.random() < 0.25:
            args += ["--type", rng.choice(["CAF\u00c9", "task"])]
        if rng.random() < 0.25:
            args += ["--desc-contains", rng.choice(["\u017f\u00e9", "\u0130", "caf\u00e9"])]
        if rng.random() < 0.25:
            args += ["--notes-contains", rng.choice(["\u212a\u00c9", "\u039f\u03a3"])]
        if rng.random() < 0.35:
            args.append("--all")
        return [*clock, *args, *no_db], data

    if bucket < 0.38:
        # DISC-033 & DISC-005: update status / checklist with Unicode 17.0, sigma, İ, K, controls
        rows, data = _edge_tracker(rng)
        target = rng.choice(rows)["id"]
        sub = rng.random()
        if sub < 0.55:
            flag = rng.choice(["--check-acceptance", "--uncheck-acceptance"])
            pat = rng.choice(["CAF\u00c9", "\u039f\u03a3", "i\u0307", "k", "\u00dcBER", "\u03c3\u03b1", "\u00e9", "\u212a"])
            args = ["update", target, flag, pat, "--json"]
        else:
            st = rng.choice([
                "in review", "a:b", "x\x07y", "\u00e9" * 50, "\u00e9" * 51,
                "a" * 49 + "\u0130", "\uA7CE\u16EA0", "CAF\u00c9",
            ])
            args = ["update", target, "--status", st] + (["--json"] if rng.random() < 0.6 else [])
        return [*clock, *args, *no_db], data

    if bucket < 0.48:
        # DISC-005 & DISC-008: create / q / reopen / dep add / dep remove with Unicode, controls, extref, NUL meta
        rows, data = _edge_tracker(rng)
        sub = rng.random()
        if sub < 0.3:
            args = ["create", "New", "-s", rng.choice(["in review", "CAF\u00c9", "a:b"]),
                    "-t", rng.choice(["CAF\u00c9", "task", "a:b"])]
            if rng.random() < 0.4:
                args.append("--dry-run")
            if rng.random() < 0.35:
                args += ["--external-ref", rng.choice([" r ", "gh-new", "\u00a0r\u00a0"])]
            args.append("--json")
        elif sub < 0.5:
            args = ["q", "Hi", "-t", rng.choice(["CAF\u00c9", "task"]), "--json"]
        elif sub < 0.7:
            args = ["reopen", rows[0]["id"]] + (["--json"] if rng.random() < 0.5 else [])
        elif sub < 0.85:
            args = ["dep", "remove", rows[1]["id"], rows[0]["id"],
                    "-t", rng.choice(["\u00e9", "\u00c9", "bloc\u212as", "caf\u00e9", "blocks"]), "--json"]
        else:
            args = ["dep", "add", rows[0]["id"], rows[1]["id"],
                    "--metadata", rng.choice([r'{"k":"\u0000"}', r'{"ok":1}']), "--json"]
        return [*clock, *args, *no_db], data

    if bucket < 0.56:
        # DISC-013: lint -t / -s with Kelvin / Unicode
        rows, data = _edge_tracker(rng)
        args = ["lint", "--json"]
        if rng.random() < 0.6:
            args += ["-t", rng.choice(["tas\u212a", "caf\u00e9", "task", "BUG"])]
        if rng.random() < 0.6:
            args += ["-s", rng.choice([" bloc\u212aed ", "CAF\u00c9", "open", "\u03bf\u03c2"])]
        return [*clock, *args, *no_db], data

    if bucket < 0.72:
        # DISC-036 / DISC-038 / DISC-110: show wrap, blocked --wrap / --detailed --wrap, coordination status
        rows, data = _edge_tracker(rng)
        sub = rng.random()
        if sub < 0.4:
            row = shared.issue(rng, False, "a-1", ["a-1"])
            row["title"] = rng.choice(["Title", _wide_text(rng, 2, 6)])
            row["status"] = rng.choice(["open", "a:b", "x\x01\u00e9", "CAF\u00c9", "\u00df"])
            row["description"] = _wide_text(rng, 12, 35)
            d = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
            return [*clock, "show", "a-1", *no_db], d
        if sub < 0.75:
            r1 = shared.issue(rng, False, "a-1", ["a-1", "a-2"])
            r2 = shared.issue(rng, False, "a-2", ["a-1", "a-2"])
            r1["status"] = "open"
            r2["status"] = "open"
            r1["title"] = _wide_text(rng, 4, 35)
            r2["title"] = _wide_text(rng, 4, 30)
            r1["dependencies"] = [{
                "issue_id": "a-1",
                "depends_on_id": "a-2",
                "type": rng.choice(["blocks", "bloc\u212as"]),
                "created_at": "2026-01-02T03:04:05Z",
            }]
            d = ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in (r1, r2)) + "\n").encode("utf-8")
            args = ["blocked"]
            if rng.random() < 0.7:
                args.append("--wrap")
            if rng.random() < 0.5:
                args.append("--detailed")
            if rng.random() < 0.25:
                args += ["--type", rng.choice(["task", "CAF\u00c9"])]
            return [*clock, *args, *no_db], d
        r1 = shared.issue(rng, False, "a-1", ["a-1"])
        r1["status"] = "in_progress"
        r1["assignee"] = "alice"
        r1["title"] = _wide_text(rng, 10, 45)
        r1["comments"] = [{
            "id": 1,
            "issue_id": "a-1",
            "author": "alice",
            "text": _wide_text(rng, 15, 50),
            "created_at": "2026-09-21T13:00:00Z",
        }]
        d = (json.dumps(r1, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        return [*clock, "coordination", "status", *no_db], d

    if bucket < 0.88:
        # DISC-040: ready --parent / --epic partial & spaced IDs, custom issue_prefix, ready --assignee config/env/home
        pfx = rng.choice(["a", "proj"])
        rows, data = _edge_tracker(rng, prefix=pfx)
        sub = rng.random()
        if sub < 0.5:
            flag = rng.choice(["--parent", "--epic"])
            val = rng.choice(["1", "  " + pfx.upper() + "-1  ", "1.2", "a", "\u00e9", "2a", "999"])
            if pfx == "proj":
                bundle = json.dumps({
                    ".beads/issues.jsonl": data.decode("utf-8"),
                    ".beads/config.yaml": "issue_prefix: proj\n",
                }, ensure_ascii=False).encode("utf-8")
                return ["@bundle", *clock, "ready", "--json", flag, val, *no_db], bundle
            return [*clock, "ready", "--json", flag, val, *no_db], data
        cfg_kind = rng.choice(["cap", "bool", "num", "home", "env"])
        if cfg_kind == "env":
            who = rng.choice(["carol", "bob", "dave", "alice"])
            return [*clock, f"@BD_actor={who}", "ready", "--json", "--assignee", *no_db], data
        bundle_map = {".beads/issues.jsonl": data.decode("utf-8")}
        if cfg_kind == "cap":
            bundle_map[".beads/config.yaml"] = "issue_prefix: zz\nActor: bob\n"
        elif cfg_kind == "bool":
            bundle_map[".beads/config.yaml"] = "issue_prefix: zz\nactor: true\n"
        elif cfg_kind == "num":
            bundle_map[".beads/config.yaml"] = "issue_prefix: zz\nactor: 42\n"
        else:
            bundle_map[".beads/config.yaml"] = "issue_prefix: zz\n"
            bundle_map["~/.config/beads/config.yaml"] = "actor: dave\n"
        return ["@bundle", *clock, "ready", "--json", "--assignee", *no_db], json.dumps(bundle_map, ensure_ascii=False).encode("utf-8")

    # DISC-003 & DISC-008: NUL, lone surrogates, and external_ref whitespace edge cases
    if rng.random() < 0.75:
        data = _raw_nul_or_lone(rng)
        return [*clock, "list", "--json", "--all", *no_db], data
    rows, data = _edge_tracker(rng)
    return [*clock, "list", "--json", "--all", *no_db], data
