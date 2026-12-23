"""Random trackers and inputs for slice 10: coordination status, scheduler, capacity exemptions, audit."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

SNAP_DATES = [
    "2026-09-21T12:00:00Z",
    "2026-09-21T14:13:20Z",
    "2026-09-21T14:13:20.500Z",
    "2026-09-21T15:00:00Z",
    "2026-09-21T16:00:00+01:00",
]
CLAIM_DATES = [
    "2026-09-21T13:00:00Z",
    "2026-09-21T12:14:20Z",
    "2026-09-21T12:13:20Z",
    "2026-09-21T12:13:20.500Z",
    "2026-09-21T06:13:20Z",
    "2026-09-20T14:13:20Z",
    "2026-09-18T14:13:20Z",
    "2026-09-21T15:00:00Z",
]
HOLDERS = ["alice", "Bob", "  TopazFox ", "O'Brien", "x"]


def _clock(rng):
    if rng.random() < 0.5:
        return ["@clock=1790000000." + rng.choice(["5", "000001", "123456789", "9994", "9996", f"{rng.randrange(10**9):09}"])]
    return []


def _fmt_flags(rng, allow_format_opt=True):
    r = rng.random()
    if r < 0.45:
        return ["--json"]
    if r < 0.55:
        return ["--robot"]
    if allow_format_opt and r < 0.65:
        return ["--format", "json"]
    if allow_format_opt and r < 0.72:
        return ["--format", "text"]
    if r < 0.77:
        return ["-q"]
    if r < 0.80:
        return ["-q", "--json"]
    return []


def _make_coord_tracker(rng):
    _, data = shared.case(rng, None)
    if rng.random() < 0.5:
        # Build a clean tracker with rich claim timestamps/assignees/comments to exercise thresholds and matching
        count = rng.randint(0, 12)
        names = [f"a-{i}" for i in range(1, count + 1)]
        rows = []
        for name in names:
            row = shared.issue(rng, False, name, names)
            row["updated_at"] = rng.choice(CLAIM_DATES)
            if rng.random() < 0.5:
                row["status"] = rng.choice(["in_progress", "open", "open", "deferred", "closed", "pinned", "rework"])
            if rng.random() < 0.5:
                row["assignee"] = rng.choice(["", "   ", *HOLDERS])
            if rng.random() < 0.3:
                row["title"] = rng.choice(["T", "t" * 72, "t" * 75, "é" * 73, "中" * 37, "a\x07b\t" + "q" * 70])
            rows.append(row)
        data = ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n").encode()
    return data


def _rand_res_snapshot(rng):
    if rng.random() < 0.08:
        return rng.choice(["", "  \n", "{bad", "42", '[{"holder":"x"}]'])
    rows = []
    for _ in range(rng.randint(0, 4)):
        r = {
            "holder": rng.choice(HOLDERS),
            "path_pattern": rng.choice(["src/a.rs", "x", "   ", "y"]),
            "exclusive": rng.choice([True, False]),
            "expires_ts": rng.choice(SNAP_DATES),
        }
        if rng.random() < 0.5:
            r["reason"] = rng.choice([None, "work on a-1", "work on a-2", "misc"])
        if rng.random() < 0.4:
            r["released_ts"] = rng.choice([None, *SNAP_DATES[:3]])
        if rng.random() < 0.4:
            r["thread_id"] = rng.choice([None, "a-1", "a-3", "other"])
        rows.append(r)
    form = rng.choice(["array", "wrap", "single", "jsonl"])
    if form == "array":
        return json.dumps(rows)
    if form == "wrap":
        return json.dumps({"reservations": rows})
    if form == "single" and rows:
        return json.dumps(rows[0])
    return "\n\n".join(json.dumps(r) for r in rows) + "\n"


def _rand_agents_snapshot(rng):
    if rng.random() < 0.08:
        return rng.choice(["", "  \n", "{bad", '[{"name":"x"}]'])
    rows = []
    for _ in range(rng.randint(0, 3)):
        rows.append({
            "name": rng.choice(HOLDERS),
            "task_description": rng.choice(["work", "a\tb\x07", ""]),
            "last_active_ts": rng.choice(SNAP_DATES),
            "contact_policy": rng.choice(["open", "auto", "block"]),
        })
    form = rng.choice(["array", "wrap", "single", "jsonl"])
    if form == "array":
        return json.dumps(rows)
    if form == "wrap":
        return json.dumps({"agents": rows})
    if form == "single" and rows:
        return json.dumps(rows[0])
    return "\n".join(json.dumps(r) for r in rows) + "\n"


def _rand_json_val(rng, depth=0):
    if depth >= 2:
        return rng.choice([0, 1, -5, 42, True, False, None, "hi", "a\"b", ""])
    kind = rng.choice(["scalar", "scalar", "array", "object"])
    if kind == "scalar":
        return rng.choice([0, 1, -5, 42, True, False, None, "hi", "é"])
    if kind == "array":
        return [_rand_json_val(rng, depth + 1) for _ in range(rng.randint(0, 3))]
    keys = rng.sample(["z", "a", "m", "b", "k1"], rng.randint(0, 4))
    return {k: _rand_json_val(rng, depth + 1) for k in keys}


def case(rng, folder):
    pick = rng.random()
    clock = _clock(rng)

    if pick < 0.45:
        data = _make_coord_tracker(rng)
        cmd = [rng.choice(["coordination", "coord"]), "status"]
        args = [*_fmt_flags(rng, True), *["--no-db"] * (rng.random() < 0.3)]
        if rng.random() < 0.5:
            args += ["--owner-kind", rng.choice(["swarm-agent", "human", "unknown"])]
        if rng.random() < 0.4:
            args += ["--comments", str(rng.choice([0, 1, 2, 4]))]
        if rng.random() < 0.45 and data.isascii() or False:
            pass
        if rng.random() < 0.45:
            try:
                bundle_map = {".beads/issues.jsonl": data.decode("utf-8")}
            except UnicodeDecodeError:
                return [*clock, *cmd, *args], data
            if rng.random() < 0.8:
                bundle_map["r.json"] = _rand_res_snapshot(rng)
                args += ["--reservations", "r.json"]
            if rng.random() < 0.6:
                bundle_map["a.json"] = _rand_agents_snapshot(rng)
                args += ["--agents", "a.json"]
            return ["@bundle", *clock, *cmd, *args], json.dumps(bundle_map).encode("utf-8")
        return [*clock, *cmd, *args], data

    if pick < 0.75:
        data = _make_coord_tracker(rng)
        cmd = [rng.choice(["scheduler", "schedule"])]
        args = [*_fmt_flags(rng, True), *["--no-db"] * (rng.random() < 0.3)]
        if rng.random() < 0.4:
            args += ["--limit", str(rng.choice([0, 1, 2, 5]))]
        if rng.random() < 0.4:
            args += ["--candidate-limit", str(rng.choice([0, 1, 3, 10]))]
        if rng.random() < 0.4:
            h = rng.choice([0, 1, 2, 24, -1])
            args += [f"--stale-claim-hours={h}"]
        return [*clock, *cmd, *args], data

    if pick < 0.84:
        _, data = shared.case(rng, folder)
        args = ["capacity", "exemptions", *_fmt_flags(rng, False), *["--no-db"] * (rng.random() < 0.3)]
        if rng.random() < 0.5:
            args += [rng.choice(["a-1", "A-1", "a-2", "missing-9"])]
        if rng.random() < 0.5:
            args += ["--history"]
        return [*clock, *args], data

    if pick < 0.90:
        _, data = shared.case(rng, folder)
        if rng.random() < 0.5:
            args = ["audit", "log", rng.choice(["a-1", "A-1", "missing-9"]), *_fmt_flags(rng, False), *["--no-db"] * (rng.random() < 0.3)]
        else:
            args = ["audit", "summary", *_fmt_flags(rng, False), *["--no-db"] * (rng.random() < 0.3)]
            if rng.random() < 0.5:
                args += ["--days", str(rng.choice([0, 7, 30, 365]))]
        return [*clock, *args], data

    # audit coordination --stdin (0-claim deterministic or malformed)
    one_issue = json.dumps({"id": "a-1", "title": "A-1", "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z"}).encode() + b"\n"
    if rng.random() < 0.2:
        payload = rng.choice(["", "{bad", '{"other":1}', '{"claims":"nope"}'])
    else:
        form = rng.choice(["obj", "arr", "jsonl"])
        if form == "obj":
            obj = _rand_json_val(rng, 1)
            if not isinstance(obj, dict):
                obj = {}
            obj["claims"] = []
            payload = json.dumps(obj, ensure_ascii=False)
        elif form == "arr":
            payload = json.dumps([{"claims": [], "k": _rand_json_val(rng, 1)} for _ in range(rng.randint(0, 3))], ensure_ascii=False)
        else:
            lines = [json.dumps({"claims": [], "z": i, "a": _rand_json_val(rng, 2)}, ensure_ascii=False) for i in range(rng.randint(1, 3))]
            payload = "\n\n".join(lines) + "\n"
    args = [*clock, f"@stdin={payload}", "audit", "coordination", "--stdin", *_fmt_flags(rng, False), *["--no-db"] * (rng.random() < 0.3)]
    return args, one_issue
