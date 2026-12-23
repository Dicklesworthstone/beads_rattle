"""Random inputs for slice 34: doctor --selftest/--bundle CLI & pre-spawn checks, status/stats --activity/--activity-hours, scheduler --robot."""
import hashlib
import importlib.util
import json
import pathlib
import zlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

DEFAULT_NOW = 1790000000
CFG_STD = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
CLAIM_DATES = [
    "2026-09-21T13:00:00Z",
    "2026-09-21T12:14:20Z",
    "2026-09-21T12:13:20Z",
    "2026-09-21T12:13:20.500Z",
    "2026-09-21T06:13:20Z",
    "2026-09-20T14:13:20Z",
    "2026-09-21T15:00:00Z",
]


def _git_obj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def _git_tree(entries):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _git_obj("tree", bytes(buf))


def _git_commit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    return _git_obj("commit", ("\n".join(lines) + "\n\n" + msg).encode())


def _rand_jsonl(rng, max_n=6, valid_dates=False):
    count = rng.randint(0, max_n)
    names = [f"a-{i}" for i in range(1, count + 1)]
    rows = []
    for name in names:
        row = shared.issue(rng, False, name, names)
        row["updated_at"] = rng.choice(CLAIM_DATES)
        if rng.random() < 0.35:
            row["status"] = rng.choice(["open", "in_progress", "closed", "deferred", "tombstone"])
            if row["status"] in ("closed", "tombstone"):
                row["closed_at"] = row["updated_at"]
        rows.append(row)
    text = "\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + ("\n" if rows else "")
    if valid_dates:
        text = text.replace("2026-02-29", "2026-02-28")
    return text.encode()


def _make_git_bundle(rng):
    n_commits = rng.randint(1, 3)
    files = {".beads/config.yaml": "issue_prefix: zz\n", ".git/config": CFG_STD, ".git/HEAD": "ref: refs/heads/main\n"}
    prev_sha = None
    last_data = b""
    base_ts = DEFAULT_NOW - rng.choice([0, 60, 1800, 3600, 7200, 86400, 100000])
    for step in range(n_commits):
        data = _rand_jsonl(rng, max_n=4, valid_dates=True)
        bs, bp, bd = _git_obj("blob", data)
        tbs, tbp, tbd = _git_tree([("100644", "issues.jsonl", bs)])
        trs, trp, trd = _git_tree([("40000", ".beads", tbs)])
        ts = min(DEFAULT_NOW, base_ts + step * rng.choice([0, 60, 1800, 3600]))
        cs, cp, cd = _git_commit(trs, [prev_sha] if prev_sha else [], ts, f"Commit {step}\n")
        files[bp] = bd
        files[tbp] = tbd
        files[trp] = trd
        files[cp] = cd
        prev_sha = cs
        last_data = data
    files[".beads/issues.jsonl"] = last_data.decode()
    files[".git/refs/heads/main"] = prev_sha + "\n"
    return json.dumps(files).encode()


def _activity_case(rng):
    cmd = rng.choice(["status", "stats"])
    use_git = rng.random() < 0.72
    args = ["@bundle"] if use_git else []
    data = _make_git_bundle(rng) if use_git else _rand_jsonl(rng, max_n=6)
    if use_git and rng.random() < 0.12:
        args.append("@in=sub")
    if rng.random() < 0.15:
        args.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@BR_OUTPUT_FORMAT=json", "@TOON_DEFAULT_FORMAT=toon"]))
    args.append(cmd)
    if rng.random() < 0.75:
        args.append("--activity")
    if rng.random() < 0.2:
        args.append("--no-activity")
    r_hrs = rng.random()
    if r_hrs < 0.72:
        choice = rng.choice([
            "0", "-0", "1", "2", "12", "+12", "00024", "24", "48", "100",
            "497222", "497223", "596523", "596524", "1193046", "1193047", "1193048",
            "9999999", "99999999", "100000000", "1789999940", "1789999941", "4294967295",
        ])
        if choice.startswith(("-", "+")) or rng.random() < 0.3:
            args.append(f"--activity-hours={choice}")
        else:
            args += ["--activity-hours", choice]
    elif r_hrs < 0.85:
        # Invalid --activity-hours / two-error CLI cases
        bad = rng.choice(["-1", "4294967296", "abc", ""])
        args.append(f"--activity-hours={bad}")
        if rng.random() < 0.4:
            args.append("--bogus")
        return args, data
    if rng.random() < 0.2:
        args.append("--no-db")
    if rng.random() < 0.2:
        args.append(rng.choice(["--by-type", "--by-priority", "--by-assignee", "--by-label"]))
    fmt_r = rng.random()
    if fmt_r < 0.45:
        args.append("--json")
    elif fmt_r < 0.58:
        args.append("--robot")
    elif fmt_r < 0.74:
        args += ["--format", "toon"]
        if rng.random() < 0.4:
            args.append("--stats")
    elif fmt_r < 0.84:
        args.append("-q")
        if rng.random() < 0.4:
            args.append("--json")
    return args, data


def _scheduler_case(rng):
    data = _rand_jsonl(rng, max_n=8)
    args = []
    if rng.random() < 0.12:
        args.append("@clock=1790000000." + rng.choice(["5", "123456789", "000001"]))
    if rng.random() < 0.2:
        args.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon"]))
    if rng.random() < 0.15:
        args.append("@tty")
    cmd = rng.choice(["scheduler", "scheduler", "schedule"])
    args += [cmd, "--robot"]
    if rng.random() < 0.08:
        # CLI error / duplicate / two-error
        args.append(rng.choice(["--robot", "extra", "--format=bogus", "--limit=-1"]))
        if rng.random() < 0.4:
            args.append("--bogus")
        return args, data
    if rng.random() < 0.2:
        args.append("--json")
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.35:
        args += ["--format", rng.choice(["text", "json", "toon"])]
        if rng.random() < 0.4:
            args.append("--stats")
    if rng.random() < 0.4:
        args += ["--limit", rng.choice(["0", "1", "2", "5"])]
    if rng.random() < 0.35:
        args += ["--candidate-limit", rng.choice(["0", "1", "4", "512"])]
    if rng.random() < 0.4:
        sh = rng.choice(["0", "-0", "1", "2", "24", "-1"])
        args.append(f"--stale-claim-hours={sh}")
    if rng.random() < 0.25:
        args.append("--no-db")
    return args, data


def _doctor_case(rng):
    one = b'{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
    kind = rng.random()
    if kind < 0.42:
        # CLI requires/conflicts/bounds/subcommand validation (exit 2)
        sub = rng.choice([[], [], ["health"], ["ls"], ["capabilities"], ["robot-docs"], ["explain", "--list"]])
        bad_flags = rng.choice([
            ["--selftest-dir", "d"],
            ["--keep"],
            ["--include-jsonl"],
            ["--bundle-events", "10"],
            ["--bundle-events", "0"],
            ["--selftest", "--bundle", "out.tar.gz"],
            ["--selftest", "--quick"],
            ["--selftest", "--repair"],
            ["--selftest", "--repair-indexes"],
            ["--selftest", "--robot-triage"],
            ["--selftest", "--git-runtime-files"],
            ["--bundle", "out.tar.gz", "--quick"],
            ["--bundle", "out.tar.gz", "--repair"],
            ["--bundle", "out.tar.gz", "--git-runtime-files"],
            ["--selftest", "--selftest-dir="],
            ["--selftest", "--selftest-dir", "-x"],
            ["--bundle="],
            ["--bundle", "-x"],
            ["--bundle", "out.tar.gz", "--bundle-events=-1"],
            ["--bundle", "out.tar.gz", "--bundle-events=-0"],
            ["--bundle", "out.tar.gz", "--bundle-events", "abc"],
            ["--bundle", "out.tar.gz", "--bundle-events", "18446744073709551616"],
            ["--selftest", "--selftest"],
            ["--bundle", "a", "--bundle", "b"],
            ["--selftest", "--bogus", "--bundle", "x"],
            ["--bundle-events", "abc", "--bogus"],
        ])
        return ["doctor", *bad_flags, *sub], one
    if kind < 0.68:
        # Conflict cancels requires -> flat doctor --no-db / triage / git-runtime-files
        mode = rng.choice(["--quick", "--robot-triage", "--git-runtime-files"])
        extra = rng.choice([
            ["--selftest-dir", "d"],
            ["--keep"],
            ["--include-jsonl"],
            ["--bundle-events", "5"],
        ])
        tail = ["--json"] if mode != "--robot-triage" and rng.random() < 0.7 else []
        return ["doctor", "--no-db", mode, *extra, *tail], one
    if kind < 0.78:
        # --help precedence
        pre = rng.choice([["--selftest"], ["--bundle", "out.tar.gz"], ["--selftest-dir", "d"], ["--include-jsonl"]])
        return ["doctor", *pre, "--help"], one
    # Deterministic pre-spawn failures for --selftest / --bundle (exit 7, untouched files)
    sub = rng.choice([[], [], ["health"], ["ls"], ["capabilities"], ["robot-docs"], ["explain", "--list"]])
    if rng.random() < 0.5:
        b = json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": one.decode(), "f": "x", "ro/": "mode:555:"}).encode()
        bad_dir = rng.choice(["no_such", "f", "ro", "-"])
        extra = rng.choice([[], ["--json"], ["-q"], ["--keep"]])
        return ["@bundle", "doctor", "--selftest", "--selftest-dir", bad_dir, *extra, *sub], b
    if rng.random() < 0.35:
        b = json.dumps({".beads": "not-a-dir"}).encode()
        extra = rng.choice([[], ["--include-jsonl"], ["--include-jsonl", "--bundle-events", "0"], ["--json"]])
        return ["@bundle", "doctor", "--bundle", "out.tar.gz", *extra, *sub], b
    b = json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": one.decode(), "out.tar.gz": "old"}).encode()
    target = rng.choice(["out.tar.gz", "no_dir/out.tar.gz", "."])
    extra = rng.choice([[], ["--include-jsonl"], ["--bundle-events=+5"], ["--include-db", "--include-jsonl", "--bundle-events", "0"], ["--json"]])
    return ["@bundle", "doctor", "--bundle", target, *extra, *sub], b


def case(rng, folder):
    r = rng.random()
    if r < 0.38:
        return _activity_case(rng)
    if r < 0.70:
        return _scheduler_case(rng)
    return _doctor_case(rng)
