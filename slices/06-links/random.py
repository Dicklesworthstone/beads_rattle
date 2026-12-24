"""Random trackers and questions for slice 06: dep list, dep tree, dep import, graph."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

VALID_KINDS = [
    "blocks", "parent-child", "conditional-blocks", "waits-for", "related",
    "discovered-from", "replies-to", "relates-to", "duplicates", "supersedes", "caused-by",
]


def _ids_from_data(data):
    """Best-effort extract non-ambiguous issue ids from valid JSONL lines (avoiding DISC-012 partial-ID matches)."""
    kept_ids = []
    wisp_ids = []
    for raw in data.splitlines():
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("id"), str) and obj["id"].strip():
            oid = obj["id"]
            if obj.get("ephemeral") or "-wisp-" in oid.lower():
                wisp_ids.append(oid)
            else:
                kept_ids.append(oid)
    # Keep wisps only if their id (or suffix after '-') is not a substring of any kept id (else br resolves partially: DISC-012).
    safe_wisps = [
        w for w in wisp_ids
        if not any(w.lower() in k.lower() or (w.rsplit("-", 1)[-1].lower() in k.lower()) for k in kept_ids)
    ]
    return kept_ids + safe_wisps


def _pick_id(rng, ids):
    if ids and rng.random() < 0.92:
        chosen = rng.choice(ids)
        return chosen.upper() if rng.random() < 0.12 else chosen
    return "zzz-999"


def _make_import_edges(rng, ids):
    """Generate a random edges.jsonl covering flat, nested, duplicates, blanks, invalid cases."""
    if rng.random() < 0.06:
        return "\n  \n"
    if rng.random() < 0.06:
        return "{\n"
    n = rng.randint(1, 5)
    lines = []
    pool = ids if ids else ["a-1", "a-2"]
    for _ in range(n):
        shape = rng.random()
        a = rng.choice(pool + ["zzz-999"] * (rng.random() < 0.08))
        b = rng.choice(pool + ["zzz-999"] * (rng.random() < 0.08))
        kind = rng.choice(VALID_KINDS + ["BLOCKS", " mycustom ", ""] * (rng.random() < 0.1))
        if shape < 0.55:
            obj = {"issue_id": a, "depends_on_id": b}
            if rng.random() < 0.7:
                obj["type"] = None if rng.random() < 0.15 else kind
            elif rng.random() < 0.2:
                obj["dep_type"] = kind
            lines.append(json.dumps(obj))
        elif shape < 0.9:
            deps = []
            for _ in range(rng.randint(1, 3)):
                t = rng.choice(pool)
                k = rng.choice(VALID_KINDS)
                entry = {"depends_on_id": t}
                if rng.random() < 0.4:
                    entry["issue_id"] = None if rng.random() < 0.3 else rng.choice(pool)
                if rng.random() < 0.6:
                    entry["type" if rng.random() < 0.7 else "dep_type"] = k
                deps.append(entry)
            lines.append(json.dumps({"id": a, "dependencies": deps}))
        else:
            lines.append(json.dumps({"id": a, "title": "plain"}))
        if rng.random() < 0.2:
            lines.append("  ")
    return "\n".join(lines) + ("\n" if rng.random() < 0.8 else "")


def case(rng, folder):
    orig_words, data = shared.case(rng, folder)
    clock = [w for w in orig_words if w.startswith("@clock=")]
    ids = _ids_from_data(data)
    cmd = rng.choice(["dep_list", "dep_list", "dep_tree", "dep_tree", "graph_single", "graph_all", "dep_import"])

    if cmd == "dep_list":
        target = _pick_id(rng, ids)
        words = ["dep", "list", target]
        d = rng.choice([None, "down", "up", "both"])
        if d is not None:
            words += ["--direction", d]
        if rng.random() < 0.35:
            k = rng.choice(VALID_KINDS + ["BLOCKS", "parent_child", "custom"])
            words += [rng.choice(["-t", "--type"]), k]
        fmt = rng.random()
        if fmt < 0.45:
            words.append("--json")
        elif fmt < 0.6:
            words += ["--format", "json"]
        elif fmt < 0.7:
            words += ["--format", "text"]
        if rng.random() < 0.15:
            words.append("--stats")
        if rng.random() < 0.3:
            words.append("--no-db")
        if rng.random() < 0.08:
            words.append("-q")
        return [*clock, *words], data

    if cmd == "dep_tree":
        target = _pick_id(rng, ids)
        words = ["dep", "tree", target]
        d = rng.choice([None, "down", "up", "both"])
        if d is not None:
            words += [rng.choice(["-d", "--direction"]), d]
        if rng.random() < 0.45:
            words += ["--max-depth", str(rng.choice([0, 1, 2, 3, 5, 10, 20]))]
        fmt = rng.random()
        if fmt < 0.4:
            words.append("--json")
        elif fmt < 0.7:
            words += ["--format", rng.choice(["mermaid", "MERMAID"])]
        elif fmt < 0.8:
            words += ["--format", rng.choice(["text", "json", "other"])]
        if rng.random() < 0.3:
            words.append("--no-db")
        if rng.random() < 0.08:
            words.append("-q")
        return [*clock, *words], data

    if cmd == "graph_single":
        target = _pick_id(rng, ids)
        words = ["graph", target]
        if rng.random() < 0.45:
            words.append("--dependencies")
        mode = rng.choice(["json", "text", "compact", "dot", "dot_json"])
        if mode == "json":
            words.append("--json")
        elif mode == "compact":
            words.append("--compact")
        elif mode == "dot":
            words.append("--dot")
        elif mode == "dot_json":
            words += ["--dot", "--json"]
        if rng.random() < 0.3:
            words.append("--no-db")
        if rng.random() < 0.08:
            words.append("-q")
        return [*clock, *words], data

    if cmd == "graph_all":
        words = ["graph", "--all"]
        mode = rng.choice(["json", "text", "compact", "dot", "dot_json"])
        if mode == "json":
            words.append("--json")
        elif mode == "compact":
            words.append("--compact")
        elif mode == "dot":
            words.append("--dot")
        elif mode == "dot_json":
            words += ["--dot", "--json"]
        if rng.random() < 0.3:
            words.append("--no-db")
        if rng.random() < 0.08:
            words.append("-q")
        return [*clock, *words], data

    # dep_import: always with --no-db and @bundle to avoid br 0.7.6's 30s auto-flush deadlock without pre-existing DB
    edges_text = _make_import_edges(rng, ids)
    try:
        issues_val = data.decode("utf-8")
        if issues_val.startswith(("hex:", "zhex:", "stored:", "link:", "hard:", "fifo:", "mode:", "old:", "group:")):
            issues_val = "hex:" + data.hex()
    except UnicodeDecodeError:
        issues_val = "hex:" + data.hex()
    bundle_bytes = json.dumps({".beads/issues.jsonl": issues_val, ".beads/edges.jsonl": edges_text}).encode("utf-8")
    words = ["@bundle", *clock, "dep", "import", ".beads/edges.jsonl", "--no-db"]
    fmt = rng.random()
    if fmt < 0.45:
        words.append("--json")
    elif fmt < 0.65:
        words.append("--robot")
    if rng.random() < 0.15:
        words += ["--actor", rng.choice(["bob", "ann", " bob "])]
    if rng.random() < 0.08:
        words.append("-q")
    return words, bundle_bytes
