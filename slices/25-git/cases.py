# S44: `stats`/`status`, `orphans`, `changelog`, and `vcs-status` beside `.git` (DISC-047, DISC-050).
import struct as _gr_struct
import zlib as _gr_zlib


def _gr_obj(kind, payload, use256=False):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha256(raw).hexdigest() if use256 else hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _gr_zlib.compress(raw).hex()


def _gr_tree(entries, use256=False):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _gr_obj("tree", bytes(buf), use256=use256)


def _gr_commit(tree_sha, parents, ts, msg, author_ts=None, tz="+0000", use256=False):
    if author_ts is None:
        author_ts = ts
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {author_ts} {tz}", f"committer Test <t@example.com> {ts} {tz}"]
    body = ("\n".join(lines) + "\n\n" + msg).encode()
    return _gr_obj("commit", body, use256=use256)


def _gr_tag(target_sha, target_type, name, ts, msg="release\n", tz="+0000"):
    lines = [f"object {target_sha}", f"type {target_type}", f"tag {name}"]
    if ts is not None:
        lines.append(f"tagger Test <t@example.com> {ts} {tz}")
    body = ("\n".join(lines) + "\n\n" + msg).encode()
    return _gr_obj("tag", body)


def _gr_pack_header(obj_type, size):
    out = bytearray()
    c = (obj_type << 4) | (size & 0x0F)
    size >>= 4
    while size > 0:
        out.append(c | 0x80)
        c = size & 0x7F
        size >>= 7
    out.append(c)
    return bytes(out)


def _gr_varint_le(val):
    out = bytearray()
    while True:
        b = val & 0x7F
        val >>= 7
        if val:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _gr_ofs_encode(dist):
    parts = [dist & 0x7F]
    dist >>= 7
    while dist > 0:
        dist -= 1
        parts.append((dist & 0x7F) | 0x80)
        dist >>= 7
    return bytes(reversed(parts))


def _gr_make_pack(items):
    type_num = {"commit": 1, "tree": 2, "blob": 3, "tag": 4}
    pack = bytearray(b"PACK") + _gr_struct.pack(">II", 2, len(items))
    entries, offsets, shas, payloads = [], [], [], []
    for kind, payload, delta_mode in items:
        raw = f"{kind} {len(payload)}\0".encode() + payload
        sha = hashlib.sha1(raw).digest()
        shas.append(sha)
        payloads.append(payload)
        off = len(pack)
        offsets.append(off)
        start = off
        if delta_mode is None:
            pack += _gr_pack_header(type_num[kind], len(payload))
            pack += _gr_zlib.compress(payload)
        else:
            mode, base_idx = delta_mode
            base_payload = payloads[base_idx]
            delta = bytearray(_gr_varint_le(len(base_payload)) + _gr_varint_le(len(payload)))
            pos = 0
            if len(base_payload) >= 4 and payload[:4] == base_payload[:4]:
                delta += bytes([0x80 | 0x10, 4])
                pos = 4
            while pos < len(payload):
                chunk = payload[pos:pos + 127]
                delta.append(len(chunk))
                delta += chunk
                pos += len(chunk)
            if mode == "ofs":
                pack += _gr_pack_header(6, len(delta))
                pack += _gr_ofs_encode(off - offsets[base_idx])
                pack += _gr_zlib.compress(bytes(delta))
            else:
                pack += _gr_pack_header(7, len(delta))
                pack += shas[base_idx]
                pack += _gr_zlib.compress(bytes(delta))
        crc = _gr_zlib.crc32(pack[start:]) & 0xFFFFFFFF
        entries.append((sha, crc, off))
    pack_sha = hashlib.sha1(bytes(pack)).digest()
    pack += pack_sha
    entries.sort(key=lambda e: e[0])
    idx = bytearray(b"\xfftOc") + _gr_struct.pack(">I", 2)
    fanout = [0] * 256
    for sha, _, _ in entries:
        for b in range(sha[0], 256):
            fanout[b] += 1
    for c in fanout:
        idx += _gr_struct.pack(">I", c)
    for sha, _, _ in entries:
        idx += sha
    for _, crc, _ in entries:
        idx += _gr_struct.pack(">I", crc)
    for _, _, off in entries:
        idx += _gr_struct.pack(">I", off)
    idx += pack_sha
    idx += hashlib.sha1(bytes(idx)).digest()
    name = pack_sha.hex()
    return {
        f".git/objects/pack/pack-{name}.pack": "hex:" + bytes(pack).hex(),
        f".git/objects/pack/pack-{name}.idx": "hex:" + bytes(idx).hex(),
    }, [s.hex() for s in shas]


def _gr_index_v2(entries, use256=False):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + _gr_struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage, assume in entries:
        pb = path.encode()
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12) | (0x8000 if assume else 0)
        entry = bytearray(_gr_struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + _gr_struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += (hashlib.sha256(bytes(buf)).digest() if use256 else hashlib.sha1(bytes(buf)).digest())
    return "hex:" + bytes(buf).hex()


def _gr_index_v3_skip(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + _gr_struct.pack(">II", 3, len(entries))
    for path, mode, sha, stage, skip in entries:
        pb = path.encode()
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12) | (0x4000 if skip else 0)
        entry = bytearray(_gr_struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + _gr_struct.pack(">H", flags)
        if skip:
            entry += _gr_struct.pack(">H", 0x4000)
        entry += pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def _gr_index_v4(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + _gr_struct.pack(">II", 4, len(entries))
    prev = b""
    for path, mode, sha, stage in entries:
        pb = path.encode()
        common = 0
        while common < len(prev) and common < len(pb) and prev[common] == pb[common]:
            common += 1
        strip = len(prev) - common
        suffix = pb[common:]
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12)
        buf += _gr_struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0)
        buf += bytes.fromhex(sha) + _gr_struct.pack(">H", flags)
        buf += _gr_ofs_encode(strip) + suffix + b"\x00"
        prev = pb
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


_GR_NOW = 1790000000
_GR_CFG = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
_GR_CFG_BARE = "[core]\n\trepositoryformatversion = 0\n\tbare = true\n"
_GR_CFG_NO_FM = "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
_GR_CFG_CRLF = "[core]\n\trepositoryformatversion = 0\n\tautocrlf = true\n\tbare = false\n"
_GR_CFG_256 = "[core]\n\trepositoryformatversion = 1\n\tfilemode = true\n\tbare = false\n[extensions]\n\tobjectformat = sha256\n"

# 3-commit chain for stats recent_activity + orphans + vcs-status
_GR_J1 = jsonl(
    issue("a-1", title="First", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z"),
    issue("a-2", title="Second", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z"),
    issue("a-3", title="Tomb", status="tombstone", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z", closed_at="2026-09-21T10:00:00Z"),
)
_GR_J2 = jsonl(
    issue("a-1", title="First", status="closed", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T11:00:00Z", closed_at="2026-09-21T11:00:00Z"),
    issue("a-2", title="Second edited", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T11:00:00Z"),
    issue("a-3", title="Tomb", status="tombstone", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z", closed_at="2026-09-21T10:00:00Z"),
)
_GR_J3 = jsonl(
    issue("a-1", title="First", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T12:00:00Z"),
    issue("a-2", title="Second edited", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T12:00:00Z"),
    issue("a-3", title="Tomb", status="tombstone", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z", closed_at="2026-09-21T10:00:00Z"),
)

_GR_B1_S, _GR_B1_P, _GR_B1_D = _gr_obj("blob", _GR_J1.encode())
_GR_B2_S, _GR_B2_P, _GR_B2_D = _gr_obj("blob", _GR_J2.encode())
_GR_B3_S, _GR_B3_P, _GR_B3_D = _gr_obj("blob", _GR_J3.encode())
_GR_TB1_S, _GR_TB1_P, _GR_TB1_D = _gr_tree([("100644", "issues.jsonl", _GR_B1_S)])
_GR_TB2_S, _GR_TB2_P, _GR_TB2_D = _gr_tree([("100644", "issues.jsonl", _GR_B2_S)])
_GR_TB3_S, _GR_TB3_P, _GR_TB3_D = _gr_tree([("100644", "issues.jsonl", _GR_B3_S)])
_GR_TR1_S, _GR_TR1_P, _GR_TR1_D = _gr_tree([("40000", ".beads", _GR_TB1_S)])
_GR_TR2_S, _GR_TR2_P, _GR_TR2_D = _gr_tree([("40000", ".beads", _GR_TB2_S)])
_GR_TR3_S, _GR_TR3_P, _GR_TR3_D = _gr_tree([("40000", ".beads", _GR_TB3_S)])

_GR_C1_S, _GR_C1_P, _GR_C1_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 7200, "Init issues\n")
_GR_C2_S, _GR_C2_P, _GR_C2_D = _gr_commit(_GR_TR2_S, [_GR_C1_S], _GR_NOW - 3600, "Fix a-1\ncontinue a-2\n\nBody mentions a-3\n")
_GR_C3_S, _GR_C3_P, _GR_C3_D = _gr_commit(_GR_TR3_S, [_GR_C2_S], _GR_NOW - 60, "Reopen A-1\n")

_GR_OBJS_3 = {
    _GR_B1_P: _GR_B1_D, _GR_B2_P: _GR_B2_D, _GR_B3_P: _GR_B3_D,
    _GR_TB1_P: _GR_TB1_D, _GR_TB2_P: _GR_TB2_D, _GR_TB3_P: _GR_TB3_D,
    _GR_TR1_P: _GR_TR1_D, _GR_TR2_P: _GR_TR2_D, _GR_TR3_P: _GR_TR3_D,
    _GR_C1_P: _GR_C1_D, _GR_C2_P: _GR_C2_D, _GR_C3_P: _GR_C3_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _GR_C3_S + "\n",
    ".git/config": _GR_CFG,
}
_GR_REPO_3 = json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3})

# Older repo for changelog tags & commits (2026-02-01 = 1769904000, tag v2 = 2026-02-10 = 1770681600)
_GR_COLD_S, _GR_COLD_P, _GR_COLD_D = _gr_commit(_GR_TR1_S, [], 1769904000, "Old commit a-1\n")
_GR_CNEW_S, _GR_CNEW_P, _GR_CNEW_D = _gr_commit(_GR_TR2_S, [_GR_COLD_S], 1770249600, "Second old commit\n")
_GR_TAGA_S, _GR_TAGA_P, _GR_TAGA_D = _gr_tag(_GR_COLD_S, "commit", "v2", 1770681600, "Release v2\n")
_GR_TAG_NT_S, _GR_TAG_NT_P, _GR_TAG_NT_D = _gr_tag(_GR_COLD_S, "commit", "v_nt", None)
_GR_TAG_CH_S, _GR_TAG_CH_P, _GR_TAG_CH_D = _gr_tag(_GR_TAG_NT_S, "tag", "v_ch", 1770681600)
_GR_TAG_BL_S, _GR_TAG_BL_P, _GR_TAG_BL_D = _gr_tag(_GR_B1_S, "blob", "v_blob", None)

_GR_CL_ISSUES = jsonl(
    issue("a-1", title="Open", status="open"),
    issue("a-2", title="Closed Jan", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-15T00:00:00Z", closed_at="2026-01-15T00:00:00Z"),
    issue("a-3", title="Closed Feb 5", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-02-05T00:00:00Z", closed_at="2026-02-05T00:00:00Z"),
    issue("a-4", title="Closed Feb 15", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-02-15T00:00:00Z", closed_at="2026-02-15T00:00:00Z"),
)
_GR_REPO_OLD = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _GR_CL_ISSUES,
    _GR_B1_P: _GR_B1_D, _GR_B2_P: _GR_B2_D,
    _GR_TB1_P: _GR_TB1_D, _GR_TB2_P: _GR_TB2_D,
    _GR_TR1_P: _GR_TR1_D, _GR_TR2_P: _GR_TR2_D,
    _GR_COLD_P: _GR_COLD_D, _GR_CNEW_P: _GR_CNEW_D,
    _GR_TAGA_P: _GR_TAGA_D, _GR_TAG_NT_P: _GR_TAG_NT_D,
    _GR_TAG_CH_P: _GR_TAG_CH_D, _GR_TAG_BL_P: _GR_TAG_BL_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _GR_CNEW_S + "\n",
    ".git/refs/tags/v1": _GR_COLD_S + "\n",
    ".git/refs/tags/v2": _GR_TAGA_S + "\n",
    ".git/refs/tags/v_nt": _GR_TAG_NT_S + "\n",
    ".git/refs/tags/v_ch": _GR_TAG_CH_S + "\n",
    ".git/refs/tags/v_blob": _GR_TAG_BL_S + "\n",
    ".git/config": _GR_CFG,
})

# Boundary, author-vs-committer, code-only, merge, sync_equals repos
_GR_CEQ_S, _GR_CEQ_P, _GR_CEQ_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 86400, "Eq\n")
_GR_CLT_S, _GR_CLT_P, _GR_CLT_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 86401, "Lt\n")
_GR_CAC_S, _GR_CAC_P, _GR_CAC_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 100, "AC\n", author_ts=1700000000, tz="+0530")
_GR_BR_S, _GR_BR_P, _GR_BR_D = _gr_obj("blob", b"readme\n")
_GR_TR1R_S, _GR_TR1R_P, _GR_TR1R_D = _gr_tree([("40000", ".beads", _GR_TB1_S), ("100644", "README", _GR_BR_S)])
_GR_TR2R_S, _GR_TR2R_P, _GR_TR2R_D = _gr_tree([("40000", ".beads", _GR_TB2_S), ("100644", "README", _GR_BR_S)])
_GR_CCODE_S, _GR_CCODE_P, _GR_CCODE_D = _gr_commit(_GR_TR1R_S, [_GR_COLD_S], _GR_NOW - 50, "Readme only\n")
_GR_MB_S, _GR_MB_P, _GR_MB_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 500, "base\n")
_GR_MLF_S, _GR_MLF_P, _GR_MLF_D = _gr_commit(_GR_TR2_S, [_GR_MB_S], _GR_NOW - 300, "left\n")
_GR_MRT_S, _GR_MRT_P, _GR_MRT_D = _gr_commit(_GR_TR1R_S, [_GR_MB_S], _GR_NOW - 200, "right\n")
_GR_MM_S, _GR_MM_P, _GR_MM_D = _gr_commit(_GR_TR2R_S, [_GR_MLF_S, _GR_MRT_S], _GR_NOW - 100, "merge\n")

# sync_equals edge cases (label reorder = no update; label add = update; open->tombstone = update; closed->tombstone = update; deleted issue = 0)
_GR_SY1 = jsonl(
    issue("a-1", title="One", status="open", labels=["b", "a"]),
    issue("a-2", title="Two", status="open", labels=["x"]),
    issue("a-3", title="Three", status="closed", closed_at="2026-01-05T00:00:00Z"),
    issue("a-4", title="Drop", status="open"),
)
_GR_SY2 = jsonl(
    issue("a-1", title="One", status="open", labels=["a", "b"]),
    issue("a-2", title="Two", status="tombstone", labels=["x", "y"], closed_at="2026-09-21T10:00:00Z"),
    issue("a-3", title="Three", status="tombstone", closed_at="2026-01-05T00:00:00Z"),
)
_GR_SB1_S, _GR_SB1_P, _GR_SB1_D = _gr_obj("blob", _GR_SY1.encode())
_GR_SB2_S, _GR_SB2_P, _GR_SB2_D = _gr_obj("blob", _GR_SY2.encode())
_GR_STB1_S, _GR_STB1_P, _GR_STB1_D = _gr_tree([("100644", "issues.jsonl", _GR_SB1_S)])
_GR_STB2_S, _GR_STB2_P, _GR_STB2_D = _gr_tree([("100644", "issues.jsonl", _GR_SB2_S)])
_GR_STR1_S, _GR_STR1_P, _GR_STR1_D = _gr_tree([("40000", ".beads", _GR_STB1_S)])
_GR_STR2_S, _GR_STR2_P, _GR_STR2_D = _gr_tree([("40000", ".beads", _GR_STB2_S)])
_GR_SC1_S, _GR_SC1_P, _GR_SC1_D = _gr_commit(_GR_STR1_S, [], _GR_NOW - 100000, "Old base\n")
_GR_SC2_S, _GR_SC2_P, _GR_SC2_D = _gr_commit(_GR_STR2_S, [_GR_SC1_S], _GR_NOW - 60, "Sync edge\n")

# Packfile v2 with OFS_DELTA + REF_DELTA + packed-refs
_GR_PACK_FILES, _GR_PACK_SHAS = _gr_make_pack([
    ("blob", _GR_J1.encode(), None),
    ("blob", _GR_J2.encode(), ("ofs", 0)),
    ("tree", b"100644 issues.jsonl\0" + bytes.fromhex(_GR_B2_S), None),
    ("tree", b"40000 .beads\0" + bytes.fromhex(_GR_TB2_S), None),
    ("commit", f"tree {_GR_TR2_S}\nauthor T <t@e> {_GR_NOW - 120} +0000\ncommitter T <t@e> {_GR_NOW - 120} +0000\n\nPacked a-1\n".encode(), None),
    ("commit", f"tree {_GR_TR2_S}\nauthor T <t@e> {_GR_NOW - 60} +0000\ncommitter T <t@e> {_GR_NOW - 60} +0000\n\nRefDelta a-2\n".encode(), ("ref", 4)),
])

# Subdir tree: sub/.beads/issues.jsonl
_GR_TSUB_S, _GR_TSUB_P, _GR_TSUB_D = _gr_tree([("40000", ".beads", _GR_TB3_S)])
_GR_TROOT_SUB_S, _GR_TROOT_SUB_P, _GR_TROOT_SUB_D = _gr_tree([("40000", "sub", _GR_TSUB_S)])
_GR_CSUB_S, _GR_CSUB_P, _GR_CSUB_D = _gr_commit(_GR_TROOT_SUB_S, [], _GR_NOW - 60, "Sub a-1\n")

# SHA-256 git repo
_GR_256_B_S, _GR_256_B_P, _GR_256_B_D = _gr_obj("blob", _GR_J3.encode(), use256=True)
_GR_256_TB_S, _GR_256_TB_P, _GR_256_TB_D = _gr_tree([("100644", "issues.jsonl", _GR_256_B_S)], use256=True)
_GR_256_TR_S, _GR_256_TR_P, _GR_256_TR_D = _gr_tree([("40000", ".beads", _GR_256_TB_S)], use256=True)
_GR_256_C_S, _GR_256_C_P, _GR_256_C_D = _gr_commit(_GR_256_TR_S, [], _GR_NOW - 60, "Sha256 a-1\n", use256=True)

# Orphans multi-branch, mixed prefixes, control chars
_GR_PREF_ISSUES = jsonl(
    issue("zz-1", title="Default prefix", status="open"),
    issue("my-proj-2", title="Slug prefix", status="in_progress"),
    issue("my-proj-2.1", title="Child id", status="open"),
    issue("a-1", title="Ctrl\x1b[31mTitle", status="open"),
    issue("a-closed", title="Closed", status="closed", closed_at=T),
    issue("a-tmpl", title="Tmpl", status="open", is_template=True),
)
_GR_CP1_S, _GR_CP1_P, _GR_CP1_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 200, "Older (ZZ-1) and my-proj-2.1 and xa-1 and a-1x\n")
_GR_CP2_S, _GR_CP2_P, _GR_CP2_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 100, "Newer my-proj-2 and a-1 \x1b[32mctrl\n")
_GR_CNOM_S, _GR_CNOM_P, _GR_CNOM_D = _gr_commit(_GR_TR1_S, [], _GR_NOW - 100, "Nothing referenced here\n")

# ---- S44.1: `stats` and `status` recent_activity beside `.git`
case("gitread_stats_old_json", _GR_REPO_OLD, ["@bundle", "stats", "--json"])
case("gitread_stats_old_text", _GR_REPO_OLD, ["@bundle", "stats"])
case("gitread_status_old_json", _GR_REPO_OLD, ["@bundle", "status", "--json"])
case("gitread_status_old_text", _GR_REPO_OLD, ["@bundle", "status"])
case("gitread_stats_recent_json", _GR_REPO_3, ["@bundle", "stats", "--json"])
case("gitread_stats_recent_text", _GR_REPO_3, ["@bundle", "stats"])
case("gitread_stats_recent_by_type_json", _GR_REPO_3, ["@bundle", "stats", "--by-type", "--json"])
case("gitread_stats_recent_by_type_text", _GR_REPO_3, ["@bundle", "stats", "--by-type"])
case("gitread_stats_hours_0", _GR_REPO_3, ["@bundle", "stats", "--activity-hours", "0", "--json"])
case("gitread_stats_hours_1", _GR_REPO_3, ["@bundle", "stats", "--activity-hours", "1", "--json"])
case("gitread_stats_hours_48", _GR_REPO_3, ["@bundle", "stats", "--activity-hours", "48", "--json"])
case("gitread_stats_boundary_eq", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J1, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CEQ_P: _GR_CEQ_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CEQ_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_boundary_lt", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J1, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CLT_P: _GR_CLT_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CLT_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_auth_vs_comm", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J1, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CAC_P: _GR_CAC_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CAC_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_code_only", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J1, _GR_B1_P: _GR_B1_D, _GR_BR_P: _GR_BR_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_TR1R_P: _GR_TR1R_D, _GR_COLD_P: _GR_COLD_D, _GR_CCODE_P: _GR_CCODE_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CCODE_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_merge", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J2, _GR_B1_P: _GR_B1_D, _GR_B2_P: _GR_B2_D, _GR_BR_P: _GR_BR_D, _GR_TB1_P: _GR_TB1_D, _GR_TB2_P: _GR_TB2_D, _GR_TR1_P: _GR_TR1_D, _GR_TR2_P: _GR_TR2_D, _GR_TR1R_P: _GR_TR1R_D, _GR_TR2R_P: _GR_TR2R_D, _GR_MB_P: _GR_MB_D, _GR_MLF_P: _GR_MLF_D, _GR_MRT_P: _GR_MRT_D, _GR_MM_P: _GR_MM_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_MM_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_sync_fields", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_SY2, _GR_SB1_P: _GR_SB1_D, _GR_SB2_P: _GR_SB2_D, _GR_STB1_P: _GR_STB1_D, _GR_STB2_P: _GR_STB2_D, _GR_STR1_P: _GR_STR1_D, _GR_STR2_P: _GR_STR2_D, _GR_SC1_P: _GR_SC1_D, _GR_SC2_P: _GR_SC2_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_SC2_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_packed", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J2, **_GR_PACK_FILES, ".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"{_GR_PACK_SHAS[5]} refs/heads/main\n", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_unborn", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "ref: refs/heads/main\n", ".git/objects/.keep": "", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "stats", "--json"])
case("gitread_stats_broken", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "0" * 40 + "\n"}), ["@bundle", "stats", "--json"])
case("gitread_stats_sub", json.dumps({"sub/.beads/config.yaml": "issue_prefix: zz\n", "sub/.beads/issues.jsonl": _GR_J3, _GR_B3_P: _GR_B3_D, _GR_TB3_P: _GR_TB3_D, _GR_TSUB_P: _GR_TSUB_D, _GR_TROOT_SUB_P: _GR_TROOT_SUB_D, _GR_CSUB_P: _GR_CSUB_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CSUB_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "@in=sub", "stats", "--json"])
case("gitread_stats_no_activity", _GR_REPO_3, ["@bundle", "stats", "--no-activity", "--json"])
case("gitread_stats_quiet", _GR_REPO_3, ["@bundle", "stats", "-q"])
case("gitread_stats_no_db", _GR_REPO_3, ["@bundle", "stats", "--no-db", "--json"])

# ---- S44.2: `orphans` beside `.git`
case("gitread_orphans_json", _GR_REPO_3, ["@bundle", "orphans", "--json"])
case("gitread_orphans_robot", _GR_REPO_3, ["@bundle", "orphans", "--robot"])
case("gitread_orphans_text", _GR_REPO_3, ["@bundle", "orphans"])
case("gitread_orphans_details", _GR_REPO_3, ["@bundle", "orphans", "--details"])
case("gitread_orphans_quiet", _GR_REPO_3, ["@bundle", "orphans", "-q"])
case("gitread_orphans_no_db", _GR_REPO_3, ["@bundle", "orphans", "--no-db", "--json"])
case("gitread_orphans_multiline", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, _GR_B1_P: _GR_B1_D, _GR_B2_P: _GR_B2_D, _GR_TB1_P: _GR_TB1_D, _GR_TB2_P: _GR_TB2_D, _GR_TR1_P: _GR_TR1_D, _GR_TR2_P: _GR_TR2_D, _GR_C1_P: _GR_C1_D, _GR_C2_P: _GR_C2_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_C2_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_branches_json", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_PREF_ISSUES, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CP1_P: _GR_CP1_D, _GR_CP2_P: _GR_CP2_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CP1_S + "\n", ".git/refs/heads/feat": _GR_CP2_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_branches_details", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_PREF_ISSUES, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CP1_P: _GR_CP1_D, _GR_CP2_P: _GR_CP2_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CP1_S + "\n", ".git/refs/heads/feat": _GR_CP2_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--details"])
case("gitread_orphans_detached", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_COLD_P: _GR_COLD_D, ".git/HEAD": _GR_COLD_S + "\n", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_packed", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J2, **_GR_PACK_FILES, ".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"{_GR_PACK_SHAS[5]} refs/heads/main\n{_GR_PACK_SHAS[4]} refs/heads/other\n", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_unborn", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "ref: refs/heads/main\n", ".git/objects/.keep": "", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_broken", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "0" * 40 + "\n"}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_bare", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/config": _GR_CFG_BARE}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_no_match", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, _GR_B1_P: _GR_B1_D, _GR_TB1_P: _GR_TB1_D, _GR_TR1_P: _GR_TR1_D, _GR_CNOM_P: _GR_CNOM_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CNOM_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "orphans", "--json"])
case("gitread_orphans_sub", json.dumps({"sub/.beads/config.yaml": "issue_prefix: zz\n", "sub/.beads/issues.jsonl": _GR_J3, _GR_B3_P: _GR_B3_D, _GR_TB3_P: _GR_TB3_D, _GR_TSUB_P: _GR_TSUB_D, _GR_TROOT_SUB_P: _GR_TROOT_SUB_D, _GR_CSUB_P: _GR_CSUB_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CSUB_S + "\n", ".git/config": _GR_CFG}), ["@bundle", "@in=sub", "orphans", "--json"])
case("gitread_orphans_fix_skip", _GR_REPO_3, ["@bundle", "@stdin=n\nn\n", "orphans", "--fix"])

# ---- S44.3: `changelog --since-tag` and `--since-commit` beside `.git`
case("gitread_cl_tag_light_json", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v1", "--no-db", "--json"])
case("gitread_cl_tag_light_text", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v1", "--no-db"])
case("gitread_cl_tag_annot_json", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v2", "--no-db", "--json"])
case("gitread_cl_tag_annot_text", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v2", "--no-db"])
case("gitread_cl_tag_notagger", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v_nt", "--no-db", "--json"])
case("gitread_cl_tag_chain", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v_ch", "--no-db", "--json"])
case("gitread_cl_tag_branch_fail", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "main", "--no-db", "--json"])
case("gitread_cl_tag_missing", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "nope", "--no-db", "--json"])
case("gitread_cl_tag_blob_fail", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v_blob", "--no-db", "--json"])
case("gitread_cl_tag_packed", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": jsonl(issue("a-1", status="closed", closed_at="2026-09-21T14:13:00Z")), **_GR_PACK_FILES, ".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"{_GR_PACK_SHAS[5]} refs/heads/main\n{_GR_PACK_SHAS[4]} refs/tags/vpack\n", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "changelog", "--since-tag", "vpack", "--no-db", "--json"])
case("gitread_cl_commit_full_json", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", _GR_COLD_S, "--no-db", "--json"])
case("gitread_cl_commit_full_text", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", _GR_COLD_S, "--no-db"])
case("gitread_cl_commit_short", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", _GR_COLD_S[:7], "--no-db", "--json"])
case("gitread_cl_commit_head", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "HEAD", "--no-db", "--json"])
case("gitread_cl_commit_tilde", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "HEAD~1", "--no-db", "--json"])
case("gitread_cl_commit_caret", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "HEAD^", "--no-db", "--json"])
case("gitread_cl_commit_branch", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "main", "--no-db", "--json"])
case("gitread_cl_commit_light_tag", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "v1", "--no-db", "--json"])
case("gitread_cl_commit_annot_fail", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "v2", "--no-db", "--json"])
case("gitread_cl_commit_peeled_tag", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "v2^{commit}", "--no-db", "--json"])
case("gitread_cl_commit_packed", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": jsonl(issue("a-1", status="closed", closed_at="2026-09-21T14:13:00Z")), **_GR_PACK_FILES, ".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"{_GR_PACK_SHAS[5]} refs/heads/main\n", ".git/refs/.keep": "", ".git/config": _GR_CFG}), ["@bundle", "changelog", "--since-commit", "main", "--no-db", "--json"])
case("gitread_cl_commit_missing", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "deadbeef", "--no-db", "--json"])
case("gitread_cl_commit_robot", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "main", "--no-db", "--robot"])
case("gitread_cl_commit_quiet", _GR_REPO_OLD, ["@bundle", "changelog", "--since-commit", "main", "--no-db", "-q"])
case("gitread_cl_tag_with_db", _GR_REPO_OLD, ["@bundle", "changelog", "--since-tag", "v1", "--json"])

# ---- S44.4: `vcs-status` export & `--runtime-files` beside `.git` (plain text and `-q`; JSON deferred for duration_ms masking)
case("gitread_vcs_clean", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_modified", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B2_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_modified_mode", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": "mode:755:" + _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_filemode_off", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": "mode:755:" + _GR_J3, **_GR_OBJS_3, ".git/config": _GR_CFG_NO_FM, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_staged", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J2, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B2_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_untracked", _GR_REPO_3, ["@bundle", "vcs-status"])
case("gitread_vcs_ignored_root", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".gitignore": ".beads/issues.jsonl\n", **_GR_OBJS_3}), ["@bundle", "vcs-status"])
case("gitread_vcs_ignored_neg", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".gitignore": "*.jsonl\n!issues.jsonl\n", **_GR_OBJS_3}), ["@bundle", "vcs-status"])
case("gitread_vcs_ignored_sub", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".beads/.gitignore": "issues.jsonl\n", **_GR_OBJS_3}), ["@bundle", "vcs-status"])
case("gitread_vcs_ignored_exclude", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".git/info/exclude": "*.jsonl\n", **_GR_OBJS_3}), ["@bundle", "vcs-status"])
case("gitread_vcs_deleted", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_absent", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", **_GR_OBJS_3}), ["@bundle", "vcs-status"])
case("gitread_vcs_unmerged", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B1_S, 1, False), (".beads/issues.jsonl", 0o100644, _GR_B2_S, 2, False), (".beads/issues.jsonl", 0o100644, _GR_B3_S, 3, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_assume", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, True)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_skip", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v3_skip([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, True)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_autocrlf", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/config": _GR_CFG_CRLF, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_gitattrs_text", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".gitattributes": "*.jsonl text\n", **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_gitattrs_unset", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".gitattributes": "*.jsonl -text\n", **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_index_mode_link", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o120000, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_index_v4", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v4([(".beads/beads.db", 0o100644, _GR_B1_S, 0), (".beads/issues.jsonl", 0o100644, _GR_B3_S, 0)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_unborn_staged", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, ".git/HEAD": "ref: refs/heads/main\n", ".git/objects/.keep": "", ".git/refs/.keep": "", ".git/config": _GR_CFG, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_broken_git", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "0" * 40 + "\n"}), ["@bundle", "vcs-status"])
case("gitread_vcs_bare_git", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, **_GR_OBJS_3, ".git/config": _GR_CFG_BARE}), ["@bundle", "vcs-status"])
case("gitread_vcs_packed", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J2, **_GR_PACK_FILES, ".git/HEAD": "ref: refs/heads/main\n", ".git/packed-refs": f"{_GR_PACK_SHAS[5]} refs/heads/main\n", ".git/refs/.keep": "", ".git/config": _GR_CFG, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_B2_S, 0, False)])}), ["@bundle", "vcs-status"])
case("gitread_vcs_sha256", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, _GR_256_B_P: _GR_256_B_D, _GR_256_TB_P: _GR_256_TB_D, _GR_256_TR_P: _GR_256_TR_D, _GR_256_C_P: _GR_256_C_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_256_C_S + "\n", ".git/config": _GR_CFG_256, ".git/index": _gr_index_v2([(".beads/issues.jsonl", 0o100644, _GR_256_B_S, 0, False)], use256=True)}), ["@bundle", "vcs-status"])
case("gitread_vcs_sub", json.dumps({"sub/.beads/config.yaml": "issue_prefix: zz\n", "sub/.beads/issues.jsonl": _GR_J3, _GR_B3_P: _GR_B3_D, _GR_TB3_P: _GR_TB3_D, _GR_TSUB_P: _GR_TSUB_D, _GR_TROOT_SUB_P: _GR_TROOT_SUB_D, _GR_CSUB_P: _GR_CSUB_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CSUB_S + "\n", ".git/config": _GR_CFG, ".git/index": _gr_index_v2([("sub/.beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "@in=sub", "vcs-status"])
case("gitread_vcs_quiet", _GR_REPO_3, ["@bundle", "vcs-status", "-q"])

# --runtime-files
case("gitread_vcs_rt_empty", _GR_REPO_3, ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_all_kinds", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([
    (".beads/beads.db", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db-wal", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db-shm", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db-journal", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db-wal-cert", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db-fsqlite-ns-gate", 0o100644, _GR_B1_S, 0, False),
    (".beads/beads.db.fsqlite-migration-state", 0o100644, _GR_B1_S, 0, False),
    (".beads/.br_recovery/run/a", 0o100644, _GR_B1_S, 0, False),
    (".beads/.br_history/x.jsonl", 0o100644, _GR_B1_S, 0, False),
    (".beads/.write.lock", 0o100644, _GR_B1_S, 0, False),
    (".beads/issues.jsonl", 0o100644, _GR_B3_S, 0, False),
    (".beads/docs/beads.db", 0o100644, _GR_B1_S, 0, False),
    (".beads/X.LOCK", 0o100644, _GR_B1_S, 0, False),
])}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_unmerged_dedup", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads/beads.db", 0o100644, _GR_B1_S, 1, False), (".beads/beads.db", 0o100644, _GR_B2_S, 2, False), (".beads/beads.db", 0o100644, _GR_B3_S, 3, False)])}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_index_v4", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v4([(".beads/beads.db", 0o100644, _GR_B1_S, 0), (".beads/issues.jsonl", 0o100644, _GR_B3_S, 0)])}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_non_dir", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _GR_J3, **_GR_OBJS_3, ".git/index": _gr_index_v2([(".beads", 0o160000, _GR_C3_S, 0, False)])}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_sub", json.dumps({"sub/.beads/config.yaml": "issue_prefix: zz\n", "sub/.beads/issues.jsonl": _GR_J3, _GR_B3_P: _GR_B3_D, _GR_TB3_P: _GR_TB3_D, _GR_TSUB_P: _GR_TSUB_D, _GR_TROOT_SUB_P: _GR_TROOT_SUB_D, _GR_CSUB_P: _GR_CSUB_D, ".git/HEAD": "ref: refs/heads/main\n", ".git/refs/heads/main": _GR_CSUB_S + "\n", ".git/config": _GR_CFG, ".git/index": _gr_index_v2([("sub/.beads/beads.db", 0o100644, _GR_B3_S, 0, False)])}), ["@bundle", "@in=sub", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_broken", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".git/HEAD": "0" * 40 + "\n"}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_bare", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, **_GR_OBJS_3, ".git/config": _GR_CFG_BARE}), ["@bundle", "vcs-status", "--runtime-files"])
case("gitread_vcs_rt_quiet", _GR_REPO_3, ["@bundle", "vcs-status", "--runtime-files", "-q"])
