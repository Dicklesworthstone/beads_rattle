"""Random trackers with varied folder setups (config.yaml, policy.yaml, metadata.json, routes.jsonl,
_beads, show --no-db, inherited_context, and custom hash sizing)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def _bundle(beads=None, root=None, home=None, include_beads=True):
    doc = {".beads/config.yaml": "issue_prefix: zz\n"} if include_beads else {}
    for k, v in (beads or {}).items():
        doc[".beads/" + k] = v
    for k, v in (home or {}).items():
        doc["~/" + k] = v
    for k, v in (root or {}).items():
        doc[k] = v
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def _extract_ids(data):
    ids = []
    try:
        for line in data.decode("utf-8").splitlines():
            row = json.loads(line)
            if isinstance(row, dict) and isinstance(row.get("id"), str):
                ids.append(row["id"])
    except Exception:
        pass
    return ids


def case(rng, folder):
    words, data = shared.case(rng, folder)
    roll = rng.random()

    # 1. `show --no-db` (JSON and plain text)
    if roll < 0.25:
        ids = _extract_ids(data)
        if ids:
            picked = rng.sample(ids, k=min(len(ids), rng.randint(1, 2)))
            fmt = ["--json"] if rng.random() < 0.5 else []
            return ["show", *picked, "--no-db", *fmt], data

    # 2. `policy.yaml` workflow status_groups.ready & workflow.statuses on ready/list
    if roll < 0.45:
        extra_st = rng.choice(["rework", "review", "triage"])
        pol = f"workflow:\n  statuses: [open, in_progress, {extra_st}, closed]\n  status_groups:\n    ready: [open, {extra_st}]\n"
        cmd = rng.choice([["ready", "--json"], ["ready"], ["list", "--json"], ["list", "--status", extra_st, "--json"]])
        return ["@bundle", *cmd], _bundle({"issues.jsonl": data.decode("utf-8", errors="ignore"), "policy.yaml": pol})

    # 3. `config.yaml` defaults, prefixes, hash sizing, no-db, YAML scalar forms
    if roll < 0.65:
        cfg_choice = rng.choice([
            "issue_prefix: zz\ndefault_priority: 1\n",
            "issue_prefix: zz\ndefault_type: bug\n",
            "prefix: pq\nmin_hash_length: 4\nmax_hash_length: 6\n",
            "issue_prefix: 0x10\n",
            "issue_prefix: !!str zz\n",
            "no-db: true\nissue_prefix: zz\n",
            "no-auto-import: true\n",
        ])
        cmd = rng.choice([["list", "--json"], ["create", "Random task", "--json"], ["q", "Quick task", "--json"]])
        return ["@bundle", *cmd], _bundle({"issues.jsonl": data.decode("utf-8", errors="ignore"), "config.yaml": cfg_choice})

    # 4. `metadata.json` custom jsonl_export / database or `_beads` or `beads.jsonl` fallback
    if roll < 0.80:
        sub = rng.random()
        txt = data.decode("utf-8", errors="ignore")
        if sub < 0.35:
            return ["@bundle", "list", "--json"], _bundle({"custom.jsonl": txt, "metadata.json": '{"jsonl_export":"custom.jsonl"}'})
        if sub < 0.65:
            return ["@bundle", "list", "--json"], _bundle(root={"_beads/issues.jsonl": txt, "_beads/config.yaml": "issue_prefix: zz\n"}, include_beads=False)
        return ["@bundle", "list", "--json"], _bundle({"beads.jsonl": txt})

    # 5. `inherited_context.enabled: true` on `show` (JSON & text)
    if roll < 0.92:
        ids = _extract_ids(data)
        if ids:
            picked = rng.choice(ids)
            fmt = ["--json"] if rng.random() < 0.5 else []
            cfg = "inherited_context:\n  enabled: true\n"
            return ["@bundle", "show", picked, *fmt], _bundle({"issues.jsonl": data.decode("utf-8", errors="ignore"), "config.yaml": cfg})

    # 6. `routes.jsonl` local route
    txt = data.decode("utf-8", errors="ignore")
    ids = _extract_ids(data)
    if ids:
        picked = rng.choice(ids)
        return ["@bundle", "show", picked, "--json"], _bundle({"issues.jsonl": txt, "routes.jsonl": '{"prefix":"other-","path":"."}\n'})

    return words, data
