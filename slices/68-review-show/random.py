"""Random workspaces and commands for slice 68-review-show (round 2)."""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[2]
DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

T0 = "2026-01-02T03:04:05Z"
T1 = "2026-02-03T04:05:06Z"
T2 = "2026-03-04T05:06:07Z"
T_FUT1 = "2026-09-22T14:13:20Z"
T_FUT2 = "2026-09-25T14:13:20Z"
T_PAST = "2026-09-20T14:13:20Z"

STATUSES = ["open", "in_progress", "blocked", "deferred", "draft", "pinned", "closed", "tombstone", "review", "über"]
TYPES = ["task", "bug", "feature", "epic", "chore", "docs", "question", "custom_t"]
MD_DESCS = [
    None,
    "",
    "Plain prose description with multiple words that wraps cleanly across narrow widths when needed.",
    "# Heading One\n\nUse **bold**, *italic*, ~~strike~~, and `make test` inline.",
    "- alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho\n- second bullet item",
    "1. first ordered item with enough words to exceed seventy six columns when rendered in a rich terminal panel\n2. second item",
    "- [ ] unchecked task item with plenty of words so that it wraps past seventy six columns cleanly\n- [x] done item",
    "> quoted paragraph containing many words that should wrap cleanly with a continuing vertical bar prefix on every line",
    "Before:\n\n```rust\nfn main() { println!(\"hi\"); }\n```\n\nAfter.",
    "See [docs](https://example.com/manual) below.\n\n---\n\nEnd.",
    "  indented line with words that wrap cleanly\nLine2\tTabbed\rCR",
]


def _issue_obj(rng, iid, extra_deps=None):
    st = rng.choice(STATUSES)
    it = {
        "id": iid,
        "title": rng.choice([
            f"Title {iid}",
            f"Check [● P1] in {iid}",
            f"Unicode 日本語 {iid}",
            f"Short {iid}",
        ]),
        "status": st,
        "priority": rng.randint(0, 4),
        "issue_type": rng.choice(TYPES),
        "created_at": T0,
        "updated_at": rng.choice([T0, T1, T2]),
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }
    desc = rng.choice(MD_DESCS)
    if desc is not None:
        it["description"] = desc
    if rng.random() < 0.4:
        it["owner"] = rng.choice(["alice", "bob", ""])
    if rng.random() < 0.4:
        it["assignee"] = rng.choice(["carol", "dave", ""])
    if rng.random() < 0.35:
        it["labels"] = rng.sample(["alpha", "beta", "gamma", "z-last"], k=rng.randint(1, 3))
    if rng.random() < 0.3:
        it["design"] = "Design notes with some words to wrap."
    if rng.random() < 0.3:
        it["prerequisites"] = "- [x] ready\n- [ ] pending"
    if rng.random() < 0.35:
        it["acceptance_criteria"] = "- [ ] step one\n- [x] step two"
    if rng.random() < 0.3:
        it["notes"] = "Extra notes line one\n  indented line two"
    if rng.random() < 0.25:
        it["external_ref"] = rng.choice(["GH-42", "JIRA-9", ""])
    if rng.random() < 0.25:
        it["due_at"] = rng.choice([T_PAST, T_FUT2])
    if rng.random() < 0.25:
        it["defer_until"] = rng.choice([T_PAST, T_FUT1, T_FUT2])
    if rng.random() < 0.3:
        it["estimated_minutes"] = rng.choice([0, 30, 60, 90, 125])
    if st == "closed":
        it["closed_at"] = T2
        if rng.random() < 0.6:
            it["close_reason"] = rng.choice(["done", "fixed", ""])
    elif st == "tombstone":
        it["closed_at"] = T2
        it["deleted_at"] = T2
        it["deleted_by"] = "br"
        it["delete_reason"] = "cleanup"
        it["original_type"] = "task"
    if rng.random() < 0.35:
        it["comments"] = [
            {"id": 1, "issue_id": iid, "author": "amy", "text": "First comment", "created_at": T1},
            {"id": 2, "issue_id": iid, "author": "bob", "text": "Second comment with longer text to wrap", "created_at": T2},
        ]
    if extra_deps:
        it["dependencies"] = extra_deps
    return it


def _jsonl_of(objs):
    return "".join(json.dumps(o, separators=(",", ":")) + "\n" for o in objs)


_STORED_KINDS = ["clean", "settled", "rich", "dirty", "passing", "lived_passing", "tomb", "bypassed", "closed"]


def _stored_bundle(kind):
    files = {}
    for name, ref in DATABASES[kind].items():
        files[f".beads/{name}"] = ref
    return json.dumps(files).encode("utf-8")


def case(rng, folder):
    roll = rng.random()
    # 1. Stored database bundles (20%)
    if roll < 0.20:
        kind = rng.choice(_STORED_KINDS)
        mode = rng.choice([
            ["show", "a-1"],
            ["show", "a-1", "--json"],
            ["show", "a-1", "--format", "toon"],
            ["@tty", "show", "a-1"],
            ["@tty", "show", "a-1", "--no-wrap"],
            ["show", "a-1", "-q"],
        ])
        return ["@bundle"] + mode, _stored_bundle(kind)

    # 2. Custom workspace with rich issues, deps, rollup, inherited context, partial/prefix IDs (80%)
    pfx = rng.choice(["zz", "ab"])
    ids = [f"{pfx}-ab", f"{pfx}-abc", f"{pfx}-c1", f"{pfx}-c2", f"{pfx}-c1.1"]
    objs = []
    for idx, iid in enumerate(ids):
        deps = []
        if idx == 1:
            deps.append({"issue_id": iid, "depends_on_id": ids[0], "type": rng.choice(["blocks", "related", "caused-by"]), "created_at": T1})
            if rng.random() < 0.4:
                deps.append({"issue_id": iid, "depends_on_id": "external:svc:auth", "type": "blocks", "created_at": T1})
        if idx in (2, 3):
            deps.append({"issue_id": iid, "depends_on_id": ids[0], "type": "parent-child", "created_at": T1})
        if idx == 4:
            deps.append({"issue_id": iid, "depends_on_id": ids[2], "type": "parent-child", "created_at": T1})
        obj = _issue_obj(rng, iid, extra_deps=deps if deps else None)
        if idx == 0 and rng.random() < 0.3:
            obj["issue_type"] = "epic"
            obj["agent_context"] = '{"tier":"epic"}'
        objs.append(obj)
    jsonl_text = _jsonl_of(objs)

    # Choose target IDs (exact, partial, child, multi, or last-touched)
    id_style = rng.choice(["exact", "multi", "nopfx", "substr", "child", "last_touched"])
    if id_style == "exact":
        targets = [rng.choice(ids)]
    elif id_style == "multi":
        targets = rng.sample(ids, k=rng.randint(2, 3))
    elif id_style == "nopfx":
        targets = [rng.choice(["ab", "abc", "c1"])]
    elif id_style == "substr":
        targets = [rng.choice(["c1.1", "abc"])]
    elif id_style == "child":
        targets = [rng.choice(["c1.1", f"{pfx}-c1.1"])]
    else:
        targets = []

    use_bundle = (id_style == "last_touched") or (rng.random() < 0.35)
    env_args = []
    if rng.random() < 0.25:
        env_args.append("@BR_INHERITED_CONTEXT=1")
    if rng.random() < 0.25:
        env_args.append(rng.choice(["@COLUMNS=30", "@COLUMNS=50", "@COLUMNS=120"]))

    mode_roll = rng.random()
    cmd_tail = []
    if mode_roll < 0.25:
        cmd_tail = ["--json"]
    elif mode_roll < 0.40:
        cmd_tail = ["--format", "toon"]
    elif mode_roll < 0.65:
        env_args.append("@tty")
        if rng.random() < 0.25:
            env_args.append(rng.choice(["@TERM=dumb", "@TERM=DUMB", "@TERM=unknown", "@NO_COLOR=1"]))
        if rng.random() < 0.25:
            cmd_tail.append("--no-wrap")
        if rng.random() < 0.2:
            cmd_tail.append("--no-color")
    elif mode_roll < 0.75:
        cmd_tail = ["-q"]
    else:
        if rng.random() < 0.3:
            cmd_tail.append("--no-wrap")
    if rng.random() < 0.3:
        cmd_tail.append("--no-db")

    args = env_args + ["show"] + targets + cmd_tail
    if use_bundle:
        files = {".beads/issues.jsonl": jsonl_text}
        if rng.random() < 0.5:
            files[".beads/config.yaml"] = f"issue_prefix: {pfx}\n"
        if id_style == "last_touched":
            files[".beads/last-touched"] = ids[1] + "\n"
        if rng.random() < 0.2:
            files[".beads/policy.yaml"] = "workflow:\n  statuses:\n    - open\n    - review\n    - in_progress\n    - closed\n"
        return ["@bundle"] + args, json.dumps(files).encode("utf-8")
    return args, jsonl_text.encode("utf-8")
