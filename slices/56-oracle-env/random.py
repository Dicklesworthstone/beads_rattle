"""Random trackers and questions for slice 56 (`56-oracle-env`, S77): all 9 oracle-unlocked env vars."""
import hashlib
import importlib.util
import json
import pathlib
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("random_cases", ROOT / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

T = "2026-09-20T12:00:00Z"
NOW_TS = 1790000000

TZS = [
    "America/New_York",
    "America/Los_Angeles",
    "Europe/London",
    "Asia/Tokyo",
    "Asia/Kolkata",
    "Pacific/Auckland",
    "UTC",
    "",
    "EST5EDT",
    "UTC+5",
    "UTC-3",
    "IST-5:30",
    "FOO+03:30:15",
    "<+04>-4",
    "EST5EDT,M3.2.0/9,M11.1.0/9",
    "EST5EDT,M3.2.0/9,M11.1.0/10",
]

LOCAL_DATES = [
    "2026-01-15",
    "2026-03-08",
    "2026-06-15",
    "2026-10-01",
    "2026-11-01",
    "today",
    "yesterday",
    "tomorrow",
    "next-week",
    "2026-10-01T12:00:00Z",
    "+2h",
]

COLUMNS_VALS = ["19", "20", "35", "40", "55", "80", "120", "+40", "0", "abc", " 45 "]

NOSYS_VALS = ["1", "true", "TRUE", "yes", "on", "0", "false", "FALSE", "no", "off", "", "2", "-1", "bogus"]


def _iss(iid, title="Alpha", **kw):
    d = {
        "id": iid,
        "title": title,
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "created_at": T,
        "updated_at": T,
    }
    d.update(kw)
    return json.dumps(d, separators=(",", ":")) + "\n"


def _gobj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def _gtree(entries):
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=lambda x: x[1].encode() + (b"/" if x[0] == "40000" else b"")):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _gobj("tree", bytes(buf))


def _gcommit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents] + [
        f"author T <t@e> {ts} +0000",
        f"committer T <t@e> {ts} +0000",
    ]
    return _gobj("commit", ("\n".join(lines) + "\n\n" + msg).encode())


def _gindex(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage in entries:
        pb = path.encode()
        flags = min(len(pb), 0x0FFF) | ((stage & 3) << 12)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def _vcs_bundle(one_jsonl, exec_mode=False, extra=None):
    b_s, b_p, b_d = _gobj("blob", one_jsonl.encode())
    tb_s, tb_p, tb_d = _gtree([("100644", "issues.jsonl", b_s)])
    tr_s, tr_p, tr_d = _gtree([("40000", ".beads", tb_s)])
    c_s, c_p, c_d = _gcommit(tr_s, [], NOW_TS - 3600, "Fix a-1\n")
    files = {
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/issues.jsonl": ("mode:755:" + one_jsonl) if exec_mode else one_jsonl,
        b_p: b_d,
        tb_p: tb_d,
        tr_p: tr_d,
        c_p: c_d,
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/refs/heads/main": c_s + "\n",
        ".git/refs/tags/v1": c_s + "\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tbare = false\n",
        ".git/index": _gindex([(".beads/issues.jsonl", 0o100644, b_s, 0)]),
    }
    if extra:
        files.update(extra)
    return files


ONE = _iss("a-1")
LONG_TEXT = _iss(
    "a-1",
    title="Long random title " + "word " * 20,
    description=("alpha beta gamma delta epsilon " * 5).strip(),
)
CLOSED = (
    _iss("a-1", title="Closed one", status="closed", closed_at="2026-09-21T10:00:00Z")
    + _iss("a-2", title="Closed two", status="closed", closed_at="2026-09-21T13:30:00Z")
)


def make(rng):
    choice = rng.randrange(7)

    # 0: TZ across create, update, defer, changelog
    if choice == 0:
        tz = rng.choice(TZS)
        dval = rng.choice(LOCAL_DATES)
        sub = rng.randrange(4)
        clk = ["@clock=1789956000"] if rng.random() < 0.25 else []
        if sub == 0:
            flag = rng.choice(["--due", "--defer"])
            fmt = ["--json"] if rng.random() < 0.7 else []
            return ONE.encode(), [*clk, f"@TZ={tz}", "create", "hi", flag, dval, *fmt]
        if sub == 1:
            flag = rng.choice(["--due", "--defer"])
            return ONE.encode(), [*clk, f"@TZ={tz}", "update", "a-1", flag, dval, "--json"]
        if sub == 2:
            fmt = ["--json"] if rng.random() < 0.5 else []
            return ONE.encode(), [*clk, f"@TZ={tz}", "defer", "a-1", "--until", dval, *fmt]
        fmt = ["--json"] if rng.random() < 0.5 else []
        return CLOSED.encode(), [f"@TZ={tz}", "changelog", "--since", rng.choice(["2026-09-21", "today", "yesterday"]), "--no-db", *fmt]

    # 1: COLUMNS on show (piped & @tty --no-color) and plain @tty list/ready/search
    if choice == 1:
        col = rng.choice(COLUMNS_VALS)
        sub = rng.randrange(5)
        if sub == 0:
            if rng.random() < 0.5:
                return LONG_TEXT.encode(), ["@tty", f"@COLUMNS={col}", "show", "a-1", "--no-color"]
            return LONG_TEXT.encode(), [f"@COLUMNS={col}", "show", "a-1"]
        nocolor_arg = rng.choice([["--no-color"], [], [], []])
        nocolor_env = [] if nocolor_arg else rng.choice([["@NO_COLOR=1"], ["@TERM=dumb"], []])
        wrap_arg = ["--wrap"] if rng.random() < 0.25 else []
        if sub == 1:
            style = rng.choice([[], ["--long"], ["--pretty"], ["--tree"]])
            return LONG_TEXT.encode(), ["@tty", *nocolor_env, f"@COLUMNS={col}", "list", *style, *wrap_arg, *nocolor_arg]
        if sub == 2:
            return LONG_TEXT.encode(), ["@tty", *nocolor_env, f"@COLUMNS={col}", "ready", *wrap_arg, *nocolor_arg]
        if sub == 3:
            return LONG_TEXT.encode(), ["@tty", *nocolor_env, f"@COLUMNS={col}", "search", "Long", *wrap_arg, *nocolor_arg]
        return LONG_TEXT.encode(), ["@tty", *nocolor_env, f"@COLUMNS={col}", "list", "--sort", "priority", *wrap_arg, *nocolor_arg]

    # 2: XDG_CACHE_HOME
    if choice == 2:
        mode = rng.randrange(3)
        files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:"}
        if mode == 0:
            files["xdg/beads/startup"] = "not-a-dir"
            return json.dumps(files).encode(), ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor"]
        if mode == 1:
            files["xdg/beads/startup/.keep"] = ""
            return json.dumps(files).encode(), ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor"]
        files["xdg/.keep"] = ""
        return json.dumps(files).encode(), ["@bundle", "@BR_STARTUP_CACHE=1", "@XDG_CACHE_HOME=xdg", "list", "--json"]

    # 3: HOME
    if choice == 3:
        sub = rng.randrange(4)
        pfx = rng.choice(["hm", "usr", "my"])
        if sub == 0:
            key = rng.choice(["~/.config/beads/config.yaml", "myhome/.config/beads/config.yaml", "myhome/.config/bd/config.yaml", "myhome/.beads/config.yaml"])
            files = {".beads/issues.jsonl": ONE, key: f"issue_prefix: {pfx}\nactor: bot\n"}
            cmd = rng.choice([["config", "list", "--json"], ["config", "path"], ["create", "hi", "--json"]])
            return json.dumps(files).encode(), ["@bundle", "@HOME=myhome", *cmd]
        if sub == 1:
            files = {".beads": "x", "sub/.keep": "", "~/.config/beads/config.yaml": "actor: old\n"}
            return json.dumps(files).encode(), ["@bundle", "@in=sub", "@HOME=myhome", "config", "set", "actor=new"]
        if sub == 2:
            files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "myhome/.cache/beads/startup": "not-a-dir"}
            return json.dumps(files).encode(), ["@bundle", "@HOME=myhome", "doctor"]
        files = _vcs_bundle(ONE, exec_mode=True, extra={"myhome/.gitconfig": "[core]\n\tfilemode = false\n"})
        return json.dumps(files).encode(), ["@bundle", "@HOME=myhome", "vcs-status"]

    # 4: PATH
    if choice == 4:
        sub = rng.randrange(5)
        if sub == 0:
            files = _vcs_bundle(ONE)
            cmd = rng.choice([["stats", "--json"], ["status", "--json"], ["orphans", "--json"], ["vcs-status"], ["vcs-status", "--runtime-files"]])
            return json.dumps(files).encode(), ["@bundle", "@PATH=", *cmd]
        if sub == 1:
            files = _vcs_bundle(ONE)
            flag = rng.choice([["--since-tag", "v1"], ["--since-commit", "HEAD"]])
            return json.dumps(files).encode(), ["@bundle", "@PATH=", "changelog", *flag, "--no-db", "--json"]
        if sub == 2:
            files = _vcs_bundle(ONE, extra={"b1/git": "mode:644:#!/bin/sh\n"})
            return json.dumps(files).encode(), ["@bundle", "@PATH=b1", "vcs-status"]
        if sub == 3:
            b2 = rng.choice(["mode:755:#!/bin/sh\n", "mode:644:#!/bin/sh\n", "link:../b1/br"])
            files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": b2}
            fmt = ["--json"] if rng.random() < 0.5 else []
            return json.dumps(files).encode(), ["@bundle", "@PATH=b1:b2", "doctor", *fmt]
        files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE}
        return json.dumps(files).encode(), ["@bundle", "@PATH=", "vcs-status"]

    # 5: TMPDIR (always pass explicit --no-db for ready/blocked!)
    if choice == 5:
        sub = rng.randrange(5)
        bad_kind = rng.randrange(3)
        extra = {}
        tname = "missing"
        if bad_kind == 1:
            extra["tmpf"] = "not-a-dir"
            tname = "tmpf"
        elif bad_kind == 2:
            extra["tmpro/"] = "mode:555:"
            tname = "tmpro"
        if sub == 0:
            files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, **extra}
            cmd = rng.choice([
                ["list", "--no-db", "--json"],
                ["ready", "--no-db", "--json"],
                ["blocked", "--no-db", "--json"],
                ["search", "Alpha", "--no-db", "--json"],
                ["create", "hi", "--no-db", "--json"],
            ])
            return json.dumps(files).encode(), ["@bundle", f"@TMPDIR={tname}", *cmd]
        if sub == 1:
            files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, "tmp/.keep": ""}
            return json.dumps(files).encode(), ["@bundle", "@TMPDIR=tmp", "create", "hi", "--no-db", "--json"]
        if sub == 2:
            files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, **extra}
            cmd = rng.choice([["show", "a-1", "--no-db", "--json"], ["list", "--json"]])
            return json.dumps(files).encode(), ["@bundle", f"@TMPDIR={tname}", *cmd]
        if sub == 3:
            files = _vcs_bundle(ONE, extra=extra)
            cmd = rng.choice([["vcs-status"], ["vcs-status", "--runtime-files"]])
            return json.dumps(files).encode(), ["@bundle", f"@TMPDIR={tname}", *cmd]
        files = {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", **extra}
        return json.dumps(files).encode(), ["@bundle", f"@TMPDIR={tname}", "doctor", "--no-db"]

    # 6: GIT_CONFIG_SYSTEM, GIT_CONFIG_GLOBAL, GIT_CONFIG_NOSYSTEM
    extra = {
        "scfg": "[core]\n\tfilemode = false\n",
        "gcfg_t": "[core]\n\tfilemode = true\n",
        "gcfg_f": "[core]\n\tfilemode = false\n",
        "crlfcfg": "[core]\n\tautocrlf = true\n",
        "attrcfg": "[core]\n\tattributesFile = myattrs\n",
    }
    files = _vcs_bundle(ONE, exec_mode=True, extra=extra)
    sub = rng.randrange(4)
    if sub == 0:
        return json.dumps(files).encode(), ["@bundle", f"@GIT_CONFIG_SYSTEM={rng.choice(['scfg', 'nope'])}", "vcs-status"]
    if sub == 1:
        return json.dumps(files).encode(), ["@bundle", f"@GIT_CONFIG_GLOBAL={rng.choice(['gcfg_f', 'gcfg_t', 'crlfcfg', 'attrcfg', 'nope'])}", "vcs-status"]
    if sub == 2:
        ns = rng.choice(NOSYS_VALS)
        return json.dumps(files).encode(), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", f"@GIT_CONFIG_NOSYSTEM={ns}", "vcs-status"]
    return json.dumps(files).encode(), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_GLOBAL=gcfg_t", "vcs-status"]


def case(rng, folder):
    text, args = make(rng)
    return args, text
