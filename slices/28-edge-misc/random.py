"""Random trackers and questions for slice 28 (edge-misc, S47)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def _tracker(rng, with_ext=False):
    count = min(int(rng.expovariate(0.25)) + 2, 10)
    odd = rng.random() < 0.08
    names = [f"a-{100 + i}" for i in range(count)]
    rows = [shared.issue(rng, odd, name, names) for name in names]
    if with_ext and rows:
        target = rng.choice(["external:proj:cap", "external:svc:auth", "external:raw"])
        kind = rng.choice(["blocks", "related", "waits-for", "conditional-blocks"])
        rows[0].setdefault("dependencies", []).append({
            "issue_id": rows[0]["id"],
            "depends_on_id": target,
            "type": kind,
            "created_at": rows[0]["created_at"],
            "created_by": "x",
        })
    rng.shuffle(rows)
    lines = [json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=(",", ":")) for row in rows]
    return rows, ("\n".join(lines) + "\n").encode("utf-8")


def _partial_id(rng, full_id):
    choice = rng.random()
    if choice < 0.3:
        return full_id.split("-", 1)[-1]
    if choice < 0.55:
        return " " + full_id.upper() + " "
    if choice < 0.8:
        sfx = full_id.split("-", 1)[-1]
        return sfx[1:] if len(sfx) > 1 else sfx
    return full_id


def _bundle(issues_bytes, **extra):
    files = {".beads/issues.jsonl": issues_bytes.decode("utf-8")}
    for k, v in extra.items():
        files[f".beads/{k}"] = v
    return json.dumps(files).encode("utf-8")


def case(rng, _folder):
    pick = rng.random()
    if pick < 0.22:
        # DISC-012: partial/padded ID resolution across read/write commands
        rows, data = _tracker(rng)
        target = _partial_id(rng, rng.choice(rows)["id"])
        cmd = rng.choice(["show", "show_text", "dep_list", "dep_tree", "graph", "update", "label_list", "defer", "lint"])
        if cmd == "show":
            return ["show", target, "--json"], data
        if cmd == "show_text":
            return ["show", target], data
        if cmd == "dep_list":
            return ["dep", "list", target, "--json"], data
        if cmd == "dep_tree":
            return ["dep", "tree", target, "--json"], data
        if cmd == "graph":
            return ["graph", target, "--json"], data
        if cmd == "update":
            return ["update", target, "--title", "Updated title", "--json"], data
        if cmd == "label_list":
            return ["label", "list", target, "--json"], data
        if cmd == "defer":
            return ["defer", target, "--json"], data
        return ["lint", target, "--json"], data

    if pick < 0.44:
        # DISC-007: external:* dependencies
        rows, data = _tracker(rng, with_ext=True)
        cid = rows[0]["id"]
        cmd = rng.choice(["ready", "blocked", "show", "list", "dep_list", "dep_list_t", "dep_tree", "dep_add", "dep_rm", "create"])
        if cmd == "ready":
            return ["ready", "--json"], data
        if cmd == "blocked":
            return ["blocked", "--json"], data
        if cmd == "show":
            return ["show", cid, "--json"], data
        if cmd == "list":
            return ["list", "--json"], data
        if cmd == "dep_list":
            return ["dep", "list", cid, "--json"], data
        if cmd == "dep_list_t":
            return ["dep", "list", cid], data
        if cmd == "dep_tree":
            return ["dep", "tree", cid, "--json"], data
        if cmd == "dep_add":
            kind = rng.choice(["blocks", "related", "parent-child"])
            return ["dep", "add", cid, "external:other:item", "-t", kind, "--json"], data
        if cmd == "dep_rm":
            return ["dep", "remove", cid, "external:proj:cap", "--json"], data
        return ["create", "WithExt", "--deps", "external:proj:cap", "--json"], data

    if pick < 0.68:
        # DISC-028: partial close across 2-4 IDs (JSON and text, with and without --no-db)
        rows, data = _tracker(rng)
        k = min(len(rows), rng.choice([2, 2, 3, 4]))
        picked = [r["id"] for r in rng.sample(rows, k)]
        flags = []
        if rng.random() < 0.65:
            flags.append("--json")
        if rng.random() < 0.35:
            flags.append("--no-db")
        if rng.random() < 0.2:
            flags.append("--force")
        return ["close", *picked, *flags], data

    if pick < 0.84:
        # DISC-029: create tombstone, blank external-ref, wisp slug, child wrap
        rows, data = _tracker(rng)
        kind = rng.choice(["tomb", "blank_ref", "wisp_slug", "wisp_slug_nodb"])
        if kind == "tomb":
            return ["create", "Dead", "-s", "tombstone", *(["--json"] if rng.random() < 0.6 else [])], data
        if kind == "blank_ref":
            return ["create", "BlankRef", "--external-ref", rng.choice(["", "  "]), "--json"], data
        if kind == "wisp_slug":
            return ["create", "Wisp", "--slug", "wisp", "--json"], data
        return ["create", "Wisp", "--slug", "wisp", "--json", "--no-db"], data

    if pick < 0.94:
        # DISC-104: extended YAML config
        _, data = _tracker(rng)
        kind = rng.choice(["anchor", "multiline", "seq", "del"])
        if kind == "anchor":
            cfg = "base: &b alice\nactor: *b\n"
            return ["@bundle", "config", "list", "--project", "--json"], _bundle(data, **{"config.yaml": cfg})
        if kind == "multiline":
            cfg = "issue_prefix: zz\n"
            val = rng.choice(["a\nb", "a\nb\n", "a\nb\n\n"])
            return ["@bundle", "config", "set", "notes", val, "--json"], _bundle(data, **{"config.yaml": cfg})
        if kind == "seq":
            cfg = "issue_prefix: zz\ntags:\n  - x\n  - y\n"
            return ["@bundle", "config", "set", "actor", "bob", "--json"], _bundle(data, **{"config.yaml": cfg})
        cfg = "issue_prefix: zz\n"
        return ["@bundle", "config", "delete", "issue_prefix", *(["--json"] if rng.random() < 0.6 else [])], _bundle(data, **{"config.yaml": cfg})

    # DISC-024: completions bash, BR_OUTPUT_FORMAT=json list --fields
    _, data = _tracker(rng)
    kind = rng.choice(["comp", "alias", "env_fields"])
    if kind == "comp":
        return ["completions", "bash"], data
    if kind == "alias":
        return ["completion", "bash"], data
    return ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id,title"], data
