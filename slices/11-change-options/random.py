"""Random trackers and questions for slice 11 (`update` and `create` options)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

FLEX_DATES = [
    "",
    "   ",
    "2027-01-15",
    "2027-2-5",
    "2028-02-29",
    "2027-01-01T12:30:45Z",
    "2027-01-01t12:30:45.25z",
    "2027-01-01T12:00:00+05:30",
    "2027-01-01T12:00:00+02:00:00",
    "+30m",
    "+2h",
    "+3d",
    "+2w",
    "today",
    "TODAY",
    "yesterday",
    "tomorrow",
    "next-week",
    "nextweek",
    "notadate",
    "2027-02-29",
]

INLINE_CTX = [
    "",
    "   ",
    '{"a":1,"b":true}',
    ' { "z" : [ 1 , null , false ] , "a" : "hi\\n\\"q\\"" } ',
    '{"k":1,"m":2,"k":3}',
    '"scalar"',
    "42",
    "{bad",
]

YAML_CTX = [
    "# comment\npolicy: strict\nlimit: 5\n",
    "rules:\n  ok: true\n  empty: null\n  tags: [a, b]\nsteps:\n  - one\n  - two\n",
    "   \n# empty\n",
    "a: 'it''s ok'\nb: \"line\\nnext\"\n",
]


def _tracker(rng):
    count = min(int(rng.expovariate(0.2)) + 1, 15)
    odd = rng.random() < 0.08
    names = [f"a-{100 + i}" for i in range(count)]
    rows = [shared.issue(rng, odd, name, names) for name in names]
    rng.shuffle(rows)
    lines = [json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=(",", ":")) for row in rows]
    data = ("\n".join(lines) + "\n").encode("utf-8")
    return rows, data


def _bundle(issues_bytes, **extra):
    files = {".beads/issues.jsonl": issues_bytes.decode("utf-8")}
    for k, v in extra.items():
        files[f".beads/{k}"] = v
    return json.dumps(files).encode("utf-8")


def _clock_prefix(rng):
    if rng.random() < 0.45:
        return ["@clock=1790000000." + rng.choice(["5", "000001", "123456789", f"{rng.randrange(10**9):09}"])]
    return []


def _update_case(rng, rows, data):
    ids = shared.some_of(rng, rows, ("tombstone",))
    all_ids = [r["id"] for r in rows]
    words = []
    extra = {}
    if rng.random() < 0.35:
        words += [rng.choice(["--type", "-t"]), rng.choice(["bug", "FEATURE", "task", "my bug", "", "   ", "a\tb"])]
    if rng.random() < 0.35:
        d = rng.choice(FLEX_DATES + ["--due=-7d"])
        if d.startswith("--due="):
            words.append(d)
        else:
            words += ["--due", d]
    if rng.random() < 0.3:
        d = rng.choice(FLEX_DATES + ["--defer=-2h"])
        if d.startswith("--defer="):
            words.append(d)
        else:
            words += ["--defer", d]
    if rng.random() < 0.35:
        est = rng.choice(["0", "15", "+30", "525960", "525961", "--estimate=-0", "--estimate=-1"])
        if est.startswith("--estimate="):
            words.append(est)
        else:
            words += ["--estimate", est]
    if rng.random() < 0.35:
        words += ["--parent", rng.choice(["", "   ", rng.choice(all_ids), rng.choice(all_ids).upper(), "missing-99"])]
    if rng.random() < 0.25:
        words += ["--external-ref", rng.choice(["", "gh-1", "gh-99", "has space", rows[0]["id"] + "-x"])]
    if rng.random() < 0.25:
        words += ["--source-repo", rng.choice(["", "my-repo", "other"])]
    if rng.random() < 0.25:
        words += ["--source-repo-path", rng.choice(["", "/tmp/fake-repo"])]
    if rng.random() < 0.35:
        kind = rng.random()
        if kind < 0.55:
            words += ["--agent-context", rng.choice(INLINE_CTX)]
        elif kind < 0.8:
            extra["ctx.json"] = rng.choice(['{"from":"file","n":2}\n', ' [ 1 , 2 ] ', '   \n'])
            words += ["--agent-context", "@.beads/ctx.json"]
        else:
            extra["ctx.yml"] = rng.choice(YAML_CTX)
            words += ["--agent-context", "@.beads/ctx.yml"]
    if not words:
        words += ["--type", rng.choice(["bug", "feature", "task"])]
    flags = (
        ["--force"] * (rng.random() < 0.5)
        + ["--json"] * (rng.random() < 0.65)
        + ["--no-db"] * (rng.random() < 0.25)
        + ["-q"] * (rng.random() < 0.1)
    )
    args = [*_clock_prefix(rng), *(["@bundle"] if extra else []), "update", *ids, *words, *flags]
    return args, (_bundle(data, **extra) if extra else data)


def _create_case(rng, rows, data):
    names = shared.some_of(rng, rows, ("tombstone",))
    title = rng.choice(["New", "Two words", "Title\tOne", "\u00e9"])
    words = []
    extra = {}
    is_dry = rng.random() < 0.45
    is_eph = rng.random() < 0.4
    if is_dry:
        words.append("--dry-run")
    if is_eph:
        words.append("--ephemeral")
    if rng.random() < 0.4:
        d = rng.choice(FLEX_DATES + ["--due=-1d"])
        if d.startswith("--due="):
            words.append(d)
        else:
            words += ["--due", d]
    if rng.random() < 0.35:
        d = rng.choice(FLEX_DATES + ["--defer=-30m"])
        if d.startswith("--defer="):
            words.append(d)
        else:
            words += ["--defer", d]
    if rng.random() < 0.4:
        kind = rng.random()
        if kind < 0.55:
            words += ["--agent-context", rng.choice(INLINE_CTX)]
        elif kind < 0.8:
            extra["ctx.json"] = rng.choice(['{"role":"dev"}\n', '   \n'])
            words += ["--agent-context", "@.beads/ctx.json"]
        else:
            extra["ctx.yaml"] = rng.choice(YAML_CTX)
            words += ["--agent-context", "@.beads/ctx.yaml"]
    if rng.random() < 0.3:
        words += ["--type", rng.choice(["bug", "feature", "EPIC", "task"])]
    if rng.random() < 0.3:
        words += ["--priority", rng.choice(["0", "1", "P2", "4"])]
    if rng.random() < 0.25:
        words += ["--labels", rng.choice(["a,b", "b,a,b", "x", ""])]
    if rng.random() < 0.25 and names:
        words += ["--parent", names[0]]
    if rng.random() < 0.25 and names:
        words += ["--deps", rng.choice(["", "related:", "blocked-by:"]) + names[-1]]
    if rng.random() < 0.2:
        words += ["--estimate", rng.choice(["0", "45", "525960"])]
    if rng.random() < 0.2:
        words += ["--external-ref", rng.choice(["gh-77", rows[0]["id"] + "-x"])]
    if is_dry and rng.random() < 0.2:
        words += ["--status", rng.choice(["open", "closed", "tombstone"])]
    flags = (
        ["--silent"] * (rng.random() < 0.15)
        + ["--json"] * (rng.random() < 0.65)
        + ["--no-db"] * (rng.random() < 0.25)
        + ["-q"] * (rng.random() < 0.1)
        + ["--no-auto-flush"] * (is_dry and rng.random() < 0.25)
    )
    args = [*_clock_prefix(rng), *(["@bundle"] if extra else []), "create", title, *words, *flags]
    return args, (_bundle(data, **extra) if extra else data)


def _import_case(rng, rows, data):
    all_ids = [r["id"] for r in rows]
    n = rng.choice([0, 1, 1, 2, 2, 3, 4])
    blocks = []
    titles = [f"Task {i}" for i in range(1, n + 1)]
    standins = [f"id-{i}" for i in range(1, n + 1)]
    for i in range(n):
        lines = [f"## {titles[i]}"]
        if rng.random() < 0.35:
            lines.append(f"Implicit desc {i}")
        if rng.random() < 0.5:
            lines += ["### ID", standins[i]]
        if rng.random() < 0.45:
            lines += ["### Priority", rng.choice(["0", "P1", "2", "4", "9"])]
        if rng.random() < 0.45:
            lines += ["### Type", rng.choice(["task", "bug", "feature", "epic"])]
        if rng.random() < 0.4:
            lines += ["### Description", f"Explicit body {i}", "second line"]
        if rng.random() < 0.25:
            lines += ["### Design", f"Design {i}"]
        if rng.random() < 0.25:
            lines += ["### Acceptance Criteria", "- [ ] check"]
        if rng.random() < 0.3:
            lines += ["### Assignee", rng.choice(["alice", "bob"])]
        if rng.random() < 0.4:
            lines += ["### Labels", rng.choice(["a, b", "- x\n- y", "good, bad label"])]
        if rng.random() < 0.3 and (i > 0 or all_ids):
            cands = ([standins[0], titles[0]] if i > 0 else []) + ([all_ids[0]] if all_ids else [])
            if i + 1 < n and rng.random() < 0.4:
                cands.append(standins[i + 1])
            lines += ["### Parent", rng.choice(cands)]
        if rng.random() < 0.45 and (n > 1 or all_ids):
            dep_cands = []
            if n > 1:
                other = (i + 1) % n
                dep_cands += [standins[other], f"related:{titles[other]}", f"blocked-by:{standins[other]}"]
            if all_ids:
                dep_cands += [all_ids[0], f"related:{all_ids[0]}"]
            if dep_cands:
                lines += ["### Dependencies", "- " + rng.choice(dep_cands)]
        if rng.random() < 0.3:
            lines += ["### Agent Context", '{"raw":true}']
        blocks.append("\n".join(lines))
    md = "\n\n".join(blocks) + ("\n" if blocks else "   \n")
    ext = rng.choice(["f.md", "f.md", "f.markdown", "f.MD"])
    is_dry = rng.random() < 0.35
    is_eph = rng.random() < 0.25
    words = ["-f", f".beads/{ext}"]
    if is_dry:
        words.append("--dry-run")
    if is_eph:
        words.append("--ephemeral")
    if rng.random() < 0.3:
        words += ["--due", rng.choice(["+2h", "2027-01-15", "tomorrow", ""])]
    if rng.random() < 0.25:
        words += ["--defer", rng.choice(["+1d", "next-week", ""])]
    if rng.random() < 0.25:
        words += ["--labels", "cli-lbl"]
    if rng.random() < 0.2:
        words += ["--assignee", "cli-user"]
    if rng.random() < 0.2:
        words += ["--owner", "owner-1"]
    if rng.random() < 0.2:
        words += ["--estimate", rng.choice(["0", "30"])]
    flags = (
        ["--silent"] * (rng.random() < 0.15)
        + ["--json"] * (rng.random() < 0.65)
        + ["--no-db"] * (rng.random() < 0.25)
        + ["-q"] * (rng.random() < 0.1)
        + ["--no-auto-flush"] * (is_dry and rng.random() < 0.2)
    )
    args = [*_clock_prefix(rng), "@bundle", "create", *words, *flags]
    return args, _bundle(data, **{ext: md})


def case(rng, _folder):
    rows, data = _tracker(rng)
    pick = rng.random()
    if pick < 0.4:
        return _update_case(rng, rows, data)
    if pick < 0.75:
        return _create_case(rng, rows, data)
    return _import_case(rng, rows, data)
