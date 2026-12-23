import zlib as _z

def _o(k, p):
    r = f"{k} {len(p)}\0".encode() + p
    s = hashlib.sha1(r).hexdigest()
    return s, f".git/objects/{s[:2]}/{s[2:]}", "hex:" + _z.compress(r).hex()

def _t(es):
    b = bytearray()
    for m, n, s in sorted(es, key=lambda x: x[1].encode() + (b"/" if x[0] == "40000" else b"")):
        b += f"{m} {n}\0".encode() + bytes.fromhex(s)
    return _o("tree", bytes(b))

def _c(tr, ps, ts, msg):
    ls = [f"tree {tr}"] + [f"parent {p}" for p in ps] + [f"author T <t@e> {ts} +0000", f"committer T <t@e> {ts} +0000"]
    return _o("commit", ("\n".join(ls) + "\n\n" + msg).encode())

_NOW = 1790000000
_CFG = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
_J1 = jsonl(issue("a-1", title="One", status="open"))
_J2 = jsonl(issue("a-1", title="Two", status="closed", closed_at="2026-09-21T12:00:00Z"))
_J3 = jsonl(issue("a-1", title="Three", status="open"))
b1s, b1p, b1d = _o("blob", _J1.encode())
b2s, b2p, b2d = _o("blob", _J2.encode())
b3s, b3p, b3d = _o("blob", _J3.encode())
tb1s, tb1p, tb1d = _t([("100644", "issues.jsonl", b1s)])
tb2s, tb2p, tb2d = _t([("100644", "issues.jsonl", b2s)])
tb3s, tb3p, tb3d = _t([("100644", "issues.jsonl", b3s)])
tr1s, tr1p, tr1d = _t([("40000", ".beads", tb1s)])
tr2s, tr2p, tr2d = _t([("40000", ".beads", tb2s)])
tr3s, tr3p, tr3d = _t([("40000", ".beads", tb3s)])
# Non-monotonic: C0 old (NOW-7200), C1 NEW (NOW-10), C2 HEAD old (NOW-7200)
c0s, c0p, c0d = _c(tr1s, [], _NOW - 7200, "c0\n")
c1s, c1p, c1d = _c(tr2s, [c0s], _NOW - 10, "c1\n")
c2s, c2p, c2d = _c(tr3s, [c1s], _NOW - 7200, "c2\n")
_SKEW = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _J3,
    b1p: b1d, b2p: b2d, b3p: b3d,
    tb1p: tb1d, tb2p: tb2d, tb3p: tb3d,
    tr1p: tr1d, tr2p: tr2d, tr3p: tr3d,
    c0p: c0d, c1p: c1d, c2p: c2d,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": c2s + "\n",
    ".git/config": _CFG,
})

# Non-leap Feb 29 date in dependency.created_at in commit 1
_J_BAD = jsonl(
    issue("a-1", title="One", status="tombstone", closed_at="2026-09-21T12:00:00Z"),
    issue("a-2", title="Two", status="open", dependencies=[{"issue_id": "a-2", "depends_on_id": "gone-1", "type": "parent-child", "created_at": "2026-02-29T03:04:05Z"}]),
)
_J_GOOD = jsonl(
    issue("a-1", title="One", status="closed", closed_at="2026-09-21T12:00:00Z"),
    issue("a-2", title="Two edited", status="open"),
)
bb1s, bb1p, bb1d = _o("blob", _J_BAD.encode())
bb2s, bb2p, bb2d = _o("blob", _J_GOOD.encode())
tbb1s, tbb1p, tbb1d = _t([("100644", "issues.jsonl", bb1s)])
tbb2s, tbb2p, tbb2d = _t([("100644", "issues.jsonl", bb2s)])
trb1s, trb1p, trb1d = _t([("40000", ".beads", tbb1s)])
trb2s, trb2p, trb2d = _t([("40000", ".beads", tbb2s)])
cb1s, cb1p, cb1d = _c(trb1s, [], _NOW - 60, "cb1\n")
cb2s, cb2p, cb2d = _c(trb2s, [cb1s], _NOW - 30, "cb2\n")
_FEB29 = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _J_GOOD,
    bb1p: bb1d, bb2p: bb2d,
    tbb1p: tbb1d, tbb2p: tbb2d,
    trb1p: trb1d, trb2p: trb2d,
    cb1p: cb1d, cb2p: cb2d,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": cb2s + "\n",
    ".git/config": _CFG,
})

case("rare_dbg_skew", _SKEW, ["@bundle", "status", "--activity-hours", "1", "--json"])
case("rare_dbg_feb29", _FEB29, ["@bundle", "status", "--activity-hours", "24", "--json"])
