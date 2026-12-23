"""Random trackers and questions for slice 27-edge-num (round 2): all 9 DISC areas."""
import datetime
import json
import math
import pathlib
import importlib.util

spec = importlib.util.spec_from_file_location(
    "random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py"
)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

BIG = (1 << 63) - 1
F64_LIM = ((1 << 54) - 1) * (1 << 970)

LENIENT_DATES = [
    "2026-01-02T03:04:05Z",
    "1-01-02T03:04:05Z",
    "999-1-2T3:4:5Z",
    "+0000-01-02T03:04:05Z",
    "-0000-01-02T03:04:05Z",
    "+00001-01-02T03:04:05Z",
    "00001-01-02T03:04:05Z",
    "\t 2026-01-02T03:04:05Z \n",
    "2026-01-02T\t03:04:05Z",
    "2026-01-02 \t03:04:05Z",
    "2026-01-02 T03:04:05Z",
    "2026-01-02T03:04:05UtC",
    "2026-01-02T03:04:05 +0530",
    "2026-01-02T03:04:05\u22120530",
    "2026-01-02T03:04:05+2400",
    "2026-01-02T23:59:60Z",
    "2026-01-02T23:59:60.5Z",
    "2026-01-02T23:59:60.999999999Z",
    "2026-01-02T03:04:60+05:30",
    "9999-12-31T23:59:60Z",
]

CLI_DATES = [
    "2026-01-02T23:59:60Z",
    "2026-01-02T23:59:60.25+02:00",
    "99-1-5",
    "+2027-01-05",
    "-0000-1-5",
    "00001-01-05",
    "2026-1-5",
    "2027-01-05T03:04:05+0530",
    "2027-01-05T03:04:05UTC",
    "+2h",
    "tomorrow",
]

META_VALS = [
    "{}",
    "",
    "1e308",
    "1e309",
    "-1e308",
    "-1e309",
    "0e99999999999999999999",
    "1e-99999999999999999999",
    "1e99999999999999999999",
    str(F64_LIM - 1),
    str(F64_LIM),
    "-" + str(F64_LIM - 1),
    "-" + str(F64_LIM),
    "0." + "0" * 350 + "1e351",
    '{"x":1.5e-6,"y":-0.0}',
    "[" * 127 + "]" * 127,
    "[" * 128 + "]" * 128,
    "{bad",
]

CTX_JSON = [
    "0.0",
    "-0.0",
    "-0",
    "1e15",
    "1e16",
    "1e-5",
    "1e-6",
    "1.5",
    "-1.25e2",
    "18446744073709551615",
    "18446744073709551616",
    "-9223372036854775808",
    "-9223372036854775809",
    "1e-400",
    "-1e-400",
    "1e400",
    "5e-324",
    "9007199254740993.0",
    str(F64_LIM - 1),
    str(F64_LIM),
    '{"a":1.5,"b":-0,"c":1e-6,"d":1e16}',
    "[" * 127 + "]" * 127,
    "[" * 128 + "]" * 128,
]

CTX_YAML = [
    "a: &x 42\nb: *x\n",
    "a: &x\n  - 1\n  - 2\nb: *x\n",
    "base: &b\n  k: 1\nchild:\n  <<: *b\n  m: 2\n",
    "items:\n  - a: 1\n    b: 2\n  - a: 3\n",
    "s: |\n  hello\n  world\n",
    "s: |-\n  hello\n  world\n",
    "s: |+\n  hello\n\n",
    "s: >\n  hello\n  world\n",
    "s: >-\n  hello\n  world\n",
    "f: 1.5\ne: 1e2\nz: -0.0\np: +7\n",
    "a: .inf\nb: -.inf\nc: .nan\n",
    "h: 0x10\no: 0o10\nl: 010\n",
    "---\na: 1\n...\n",
    "a: &n\n  k: 1.5e-6\nb: *n\n",
    "seq:\n  - name: first\n    val: 0xff\n  - name: second\n    val: .5\n",
]


def _rand_f64_str(rng):
    choice = rng.random()
    if choice < 0.4:
        return rng.choice(CTX_JSON)
    sign = "-" if rng.random() < 0.5 else ""
    digits = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(1, 22)))
    if digits.startswith("0") and len(digits) > 1:
        digits = str(rng.randint(1, 9)) + digits[1:]
    if rng.random() < 0.5:
        frac = "." + "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(1, 8)))
    else:
        frac = ""
    if rng.random() < 0.6:
        exp = rng.choice(["e", "E"]) + rng.choice(["", "+", "-"]) + str(rng.randint(0, 340))
    else:
        exp = ""
    return sign + digits + frac + exp


def _base_issue(iid, **extra):
    it = {
        "id": iid,
        "title": "T " + iid,
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "created_at": "2026-01-02T03:04:05Z",
        "updated_at": "2026-01-02T03:04:05Z",
    }
    it.update(extra)
    return it


def _jsonl(rows):
    return ("\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n").encode("utf-8")


def _bundle(issues_bytes, **extra):
    files = {".beads/issues.jsonl": issues_bytes.decode("utf-8")}
    for k, v in extra.items():
        files[f".beads/{k}"] = v
    return json.dumps(files).encode("utf-8")


def case(rng, _folder):
    pick = rng.randrange(9)
    # 0: DISC-004 lenient JSONL dates + leap second :60
    if pick == 0:
        dt1 = rng.choice(LENIENT_DATES)
        dt2 = rng.choice(LENIENT_DATES)
        extra = {"created_at": dt1, "updated_at": dt2}
        if rng.random() < 0.35:
            extra["defer_until"] = rng.choice(LENIENT_DATES)
        if rng.random() < 0.25:
            extra["status"] = "closed"
            extra["closed_at"] = rng.choice(LENIENT_DATES)
        rows = [_base_issue("a-1", **extra)]
        cmd = rng.choice([
            ["ready", "--json"],
            ["@clock=2000000000.0", "ready", "--json"],
            ["show", "a-1", "--json"],
            ["show", "a-1"],
        ])
        return cmd, _jsonl(rows)

    # 1: DISC-004 CLI dates (defer --until, update --due/--defer, changelog --since)
    if pick == 1:
        dt = rng.choice(CLI_DATES)
        row = _base_issue("a-1", status="closed", closed_at="2026-01-02T23:59:60Z") if rng.random() < 0.3 else _base_issue("a-1")
        sub = rng.randrange(4)
        if sub == 0:
            return ["defer", "a-1", "--until=" + dt, "--json"], _jsonl([row])
        if sub == 1:
            return ["update", "a-1", "--due=" + dt, "--json"], _jsonl([row])
        if sub == 2:
            return ["update", "a-1", "--defer=" + dt, "--json"], _jsonl([row])
        return ["changelog", "--since=" + dt, "--json"], _jsonl([row])

    # 2: DISC-014 + DISC-011 + DISC-006 comments (big IDs, <= 0, duplicates, revision)
    if pick == 2:
        id_pool = [0, -1, -5, -6, 1, 2, (1 << 62) + 7, BIG - 2, BIG - 1, BIG]
        comments = []
        for _ in range(rng.randint(1, 4)):
            c = {
                "id": rng.choice(id_pool),
                "issue_id": "a-1",
                "author": rng.choice(["me", "you"]),
                "text": rng.choice(["a", "b"]),
                "created_at": rng.choice(["2026-01-02T03:04:05Z", "2026-01-02T03:04:05+00:00"]),
            }
            if rng.random() < 0.3:
                c["revision"] = rng.choice([1, "v2", {"k": [1, 2]}, None])
            comments.append(c)
        rows = [_base_issue("a-1", status=rng.choice(["open", "closed"]), comments=comments)]
        if rng.random() < 0.35:
            rows.append(_base_issue("a-2", comments=[{
                "id": rng.choice([0, 1, BIG]),
                "issue_id": "a-2",
                "author": "me",
                "text": "x",
                "created_at": "2026-01-02T03:04:05Z",
            }]))
        sub = rng.randrange(6)
        if sub == 0:
            return ["show", "a-1", "--json"], _jsonl(rows)
        if sub == 1:
            return ["comments", "a-1"], _jsonl(rows)
        if sub == 2:
            return ["comments", "add", "a-1", "hi", "--json"], _jsonl(rows)
        if sub == 3:
            return ["update", "a-1", "-s", "in_progress", "--transition-comment", "go", "--json"], _jsonl(rows)
        if sub == 4:
            return ["close", "a-1", "--transition-comment", "done", "--json"], _jsonl(rows)
        return ["reopen", "a-1", "-r", "again", "--json"], _jsonl(rows)

    # 3: DISC-010 metadata f64 boundary & duplicate dep dropped before metadata check
    if pick == 3:
        deps = []
        for _ in range(rng.randint(1, 3)):
            deps.append({
                "issue_id": "a-1",
                "depends_on_id": "a-2",
                "type": rng.choice(["blocks", "related"]),
                "created_at": rng.choice(["2026-01-02T03:04:05Z", "2026-01-03T00:00:00Z"]),
                "metadata": rng.choice(META_VALS) if rng.random() < 0.7 else _rand_f64_str(rng),
            })
        rows = [_base_issue("a-1", dependencies=deps), _base_issue("a-2")]
        if rng.random() < 0.35:
            return ["dep", "add", "a-1", "a-2", "--metadata=" + rng.choice(META_VALS), "--json"], _jsonl([_base_issue("a-1"), _base_issue("a-2")])
        return [rng.choice(["ready", "list"]), "--json"], _jsonl(rows)

    # 4: DISC-057 --agent-context inline JSON floats / huge ints / exponents / -0
    if pick == 4:
        val = _rand_f64_str(rng)
        if rng.random() < 0.35:
            val = '{"x":' + val + ',"y":' + _rand_f64_str(rng) + '}'
        fmt = ["--json"] if rng.random() < 0.75 else []
        return ["update", "a-1", "--agent-context=" + val, *fmt], _jsonl([_base_issue("a-1")])

    # 5: DISC-057 --agent-context YAML
    if pick == 5:
        yml = rng.choice(CTX_YAML)
        return ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--json"], _bundle(_jsonl([_base_issue("a-1")]), **{"a.yaml": yml})

    # 6: DISC-030 ready clock precision across 1970..9999
    if pick == 6:
        sec = rng.choice([
            0, 86399, 1000000000, 1380000000, 1415577599, 4294967296, 4330000000, 7258118400,
            rng.randint(0, 253402300700),
        ])
        nanos = rng.choice([999000000, 999486446, 999486447, 999500000, 999513983, 999513984, 999999999, rng.randint(999000000, 999999999)])
        dt = datetime.datetime.fromtimestamp(sec + 1, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows = [_base_issue("a-1", created_at="1970-01-01T00:00:00Z", updated_at="1970-01-01T00:00:00Z", defer_until=dt)]
        return [f"@clock={sec}.{nanos:09d}", "ready", "--json"], _jsonl(rows)

    # 7: DISC-002 deep JSON in ignored fields
    if pick == 7:
        d = rng.choice([127, 128, 150, 210])
        if rng.random() < 0.5:
            blob = '{"a":' * d + '1' + '}' * d
        else:
            blob = '[' * d + ']' * d
        raw = '{"id":"a-1","title":"T","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","zz":' + blob + '}\n'
        return ["ready", "--json"], raw.encode("utf-8")

    # 8: DISC-057 create --agent-context with floats + DISC-004 create --due/--defer
    val = _rand_f64_str(rng)
    dt = rng.choice(CLI_DATES)
    return ["create", "New", "--due=" + dt, "--agent-context=" + val, "--json"], _jsonl([_base_issue("a-1")])
