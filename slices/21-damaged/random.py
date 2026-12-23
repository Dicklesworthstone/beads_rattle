"""Random damaged-database workspaces and commands for slice 21-damaged (S40.1–S40.7)."""
import base64
import gzip
import hashlib
import json
import pathlib
import struct

_DB_PATH = pathlib.Path(__file__).resolve().parents[2] / "legacy" / "databases" / "databases.json"
_RAW_DBS = json.loads(_DB_PATH.read_text())
_DBS = {}
_BYTES = {}
for _kind, _files in _RAW_DBS.items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        _ref = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        _DBS.setdefault(_kind, {})[_name] = _ref
        _BYTES[_ref] = _raw

_MAIN, _WAL, _SHM, _CERT, _HEAD = "beads.db", "beads.db-wal", "beads.db-shm", "beads.db-wal-cert", "beads.db-wal-cert-head"
_ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'


def _patched(ref, *changes):
    return ref + "".join(f"|{at}={new.hex()}" for at, new in changes)


def _flipped(ref, *places):
    return _patched(ref, *((at, bytes([_BYTES[ref][at] ^ 1])) for at in places))


def _summed(data, order):
    a = b = 0
    for x, y in struct.iter_unpack(order + "II", data):
        a = (a + x + b) & 0xFFFFFFFF
        b = (b + y + a) & 0xFFFFFFFF
    return a, b


def _index(ref, at, new):
    one = bytearray(_BYTES[ref][:40])
    one[at:at + len(new)] = new
    return _patched(ref, (0, (bytes(one) + struct.pack("<II", *_summed(one, "<"))) * 2))


def _log(ref, at, new):
    head = bytearray(_BYTES[ref][:24])
    head[at:at + len(new)] = new
    return _patched(ref, (0, bytes(head) + struct.pack(">II", *_summed(head, ">" if head[3] & 1 else "<"))))


def _cert(ref, at, new):
    raw = _BYTES[ref]
    start = len(raw) - int.from_bytes(raw[-4:], "little")
    one = bytearray(raw[start:])
    one[at:at + len(new)] = new
    crc = 0xFFFFFFFF
    for byte in one[:-8]:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ (0x82F63B78 if crc & 1 else 0)
    one[-8:-4] = (crc ^ 0xFFFFFFFF).to_bytes(4, "little")
    return _patched(ref, (start, bytes(one)))


def _bundle(kind, **over):
    base = dict(_DBS[kind])
    if "issues.jsonl" not in base:
        base["issues.jsonl"] = _ONE
    out = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in (base | over).items():
        if v is not ...:
            out[".beads/" + k] = v
    return json.dumps(out, ensure_ascii=False).encode()


def _fmt(rng, words):
    is_json = rng.random() < 0.55
    if words and words[0] in ("ready", "blocked"):
        # Put a global flag before ready/blocked so legacy/oracle.py runs br against the DB rather than adding --no-db.
        return ["@bundle", "--json" if is_json else "--no-color", *words]
    if is_json:
        return ["@bundle", *words, "--json"]
    return ["@bundle", *words]


def _case_freed(rng):
    main = _DBS["freed"][_MAIN]
    kind = rng.choice(["cycle", "next_far", "fewer", "many", "leaf_0", "leaf_far", "leaf_table", "leaf_index", "leaf_schema", "count", "first"])
    patch = {
        "cycle": (79 * 4096, bytes([0, 0, 0, 80])),
        "next_far": (79 * 4096, bytes([0, 0, 9, 0])),
        "fewer": (79 * 4096 + 4, bytes([0, 0, 0, rng.randint(0, 5)])),
        "many": (79 * 4096 + 4, bytes([0, 0, 9, 0])),
        "leaf_0": (79 * 4096 + 8, bytes(4)),
        "leaf_far": (79 * 4096 + 8, bytes([0, 0, rng.randint(2, 9), 0])),
        "leaf_table": (79 * 4096 + 8, bytes([0, 0, 0, 2])),
        "leaf_index": (79 * 4096 + 8, bytes([0, 0, 0, 74])),
        "leaf_schema": (79 * 4096 + 8, bytes([0, 0, 0, 76])),
        "count": (36, bytes([0, 0, 0, rng.randint(1, 20)])),
        "first": (32, bytes([0, 0, 0, 81])),
    }[kind]
    cmds = [["list"], ["show", "a-1"], ["ready"], ["comments", "a-1"], ["comments", "add", "a-1", "hi"], ["sync", "--status"], ["sync", "--flush-only"]]
    cmd = rng.choice(cmds)
    if kind in ("many", "leaf_table", "leaf_index", "leaf_schema") and cmd[0] == "sync" and cmd[1] == "--flush-only":
        # Avoid DISC-027 lock-order difference on flush with bad freelist
        cmd = ["comments", "add", "a-1", "hi"]
    return _fmt(rng, cmd), _bundle("freed", **{_MAIN: _patched(main, patch)})


def _case_cert(rng):
    base = rng.choice(["clean", "settled"])
    cert = _DBS[base][_CERT]
    head = _DBS["settled"][_HEAD]
    rec = len(_BYTES[cert])
    kind = rng.choice(["torn_tail", "short_tail", "more_garbage", "right_size", "flipped", "head_torn"])
    if kind == "torn_tail":
        cut = rng.randint(1, 140)
        over = {_CERT: _patched(cert, (rec - cut, b""))}
    elif kind == "short_tail":
        tail = bytes(rng.randint(0, 255) for _ in range(rng.randint(1, 15)))
        over = {_CERT: _patched(cert, (rec, tail))}
    elif kind == "more_garbage":
        over = {_CERT: _patched(cert, (rec, b"garbage behind it"))}
    elif kind == "right_size":
        over = {_CERT: _cert(cert, 10, b"\x9d")}
    elif kind == "flipped":
        over = {_CERT: _flipped(cert, rec - 40)}
    else:
        base = "settled"
        over = {_HEAD: _patched(head, (len(_BYTES[head]) - rng.randint(1, 20), b""))}
    cmd = rng.choice([["comments", "add", "a-1", "hi"], ["sync", "--flush-only"], ["list"]])
    return _fmt(rng, cmd), _bundle(base, **over)


def _case_ext(rng):
    kind = rng.choice(["extended", "extended", "indexed_nodb", "row_twice", "name_twice", "short", "triggered"])
    if kind == "extended":
        cmd = rng.choice([["list"], ["show", "a-1"], ["ready"], ["comments", "a-1"], ["comments", "add", "a-1", "hi"], ["sync", "--status"], ["sync", "--flush-only"]])
        return _fmt(rng, cmd), _bundle("extended")
    if kind == "indexed_nodb":
        cmd = rng.choice([["comments", "add", "a-1", "hi", "--no-db"], ["sync", "--flush-only", "--no-db"]])
        return _fmt(rng, cmd), _bundle("indexed")
    cmd = rng.choice([["list"], ["show", "a-1"], ["comments", "add", "a-1", "hi"]])
    return _fmt(rng, cmd), _bundle(kind)


def _case_wal(rng):
    base = rng.choice(["clean", "settled"])
    wal = _DBS[base][_WAL]
    kind = rng.choice(["magic", "salt", "version", "right_magic", "size_100", "right_version", "right_size"])
    if kind == "magic":
        over = {_WAL: _flipped(wal, 0)}
    elif kind == "salt":
        over = {_WAL: _flipped(wal, 17)}
    elif kind == "version":
        over = {_WAL: _flipped(wal, 7)}
    elif kind == "right_magic":
        over = {_WAL: _log(wal, 3, b"\x84")}
    elif kind == "size_100":
        over = {_WAL: _log(wal, 8, b"\0\0\0\x64")}
    elif kind == "right_version":
        over = {_WAL: _log(wal, 4, b"\0\x2d\xe2\x19")}
    else:
        over = {_WAL: _log(wal, 8, b"\0\0\x20\0")}
    cmds = [["list"], ["show", "a-1"], ["ready"], ["comments", "a-1"], ["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]]
    return _fmt(rng, rng.choice(cmds)), _bundle(base, **over)


def _case_shm(rng):
    shm, wal = _DBS["clean"][_SHM], _DBS["clean"][_WAL]
    kind = rng.choice(["mark0", "salt", "stock", "blank", "page_size", "more", "wal_hdr_done", "mark2", "gone"])
    if kind == "mark0":
        over = {_SHM: _index(shm, 12, b"\0")}
        cmd = rng.choice([["sync", "--status"], ["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "salt":
        over = {_SHM: _index(shm, 32, b"\1\2\3\4")}
        cmd = rng.choice([["sync", "--status"], ["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "stock":
        over = {_SHM: _index(shm, 12, b"\1" + bytes(27))}
        cmd = rng.choice([["sync", "--status"], ["comments", "add", "a-1", "hi", "--no-db"]])
    elif kind == "blank":
        over = {_SHM: _patched(shm, (0, bytes(136)))}
        cmd = rng.choice([["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "page_size":
        over = {_SHM: _index(shm, 14, b"\0\2")}
        cmd = rng.choice([["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "more":
        over = {_SHM: _index(shm, 16, b"\5\0\0\0")}
        cmd = rng.choice([["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "wal_hdr_done":
        over = {_WAL: _patched(wal, (32, b"")), _SHM: _patched(shm, (96, b"\t\0\0\0"))}
        cmd = rng.choice([["comments", "add", "a-1", "hi", "--no-db"], ["comments", "add", "a-1", "hi"]])
    elif kind == "mark2":
        over = {_SHM: _index(shm, 12, b"\2")}
        cmd = ["sync", "--status"]
    else:
        over = {_SHM: ...}
        cmd = ["sync", "--status"]
    return _fmt(rng, cmd), _bundle("clean", **over)


def _case_btree(rng):
    rmain = _DBS["rich"][_MAIN]
    kind = rng.choice(["begin_late", "begin_empty", "side_low", "side_high", "begin_beyond", "begin_early"])
    patch = {
        "begin_late": (4096 + 5, b"\x0a\0"),
        "begin_empty": (44 * 4096 + 5, b"\x7f"),
        "side_low": (4095, b"\x0c"),
        "side_high": (4095, b"\x0e"),
        "begin_beyond": (4096 + 5, b"\x42"),
        "begin_early": (4096 + 5, b"\0\x10"),
    }[kind]
    cmds = [["list", "--all"], ["show", "a-1", "a-2"], ["ready"], ["comments", "add", "a-2", "hi"], ["comments", "add", "a-2", "hi", "--no-db"]]
    return _fmt(rng, rng.choice(cmds)), _bundle("rich", **{_MAIN: _patched(rmain, patch)})


def _case_pages(rng):
    sub = rng.choice(["settled_safe", "rich_labels", "dirty_status", "nodb_meta", "odd_unused"])
    if sub == "settled_safe":
        smain = _DBS["settled"][_MAIN]
        page, cmds = rng.choice([
            (2, [["list"], ["show", "a-1"], ["sync", "--status"]]),
            (3, [["list"], ["search", "A"], ["dep", "cycles"], ["comments", "add", "a-1", "hi"], ["sync", "--status"]]),
            (4, [["list"], ["show", "a-1"], ["comments", "a-1"], ["search", "A"], ["dep", "cycles"], ["comments", "add", "a-1", "hi"]]),
            (20, [["comments", "a-1"]]),
            (21, [["list"], ["show", "a-1"], ["comments", "a-1"], ["search", "A"], ["dep", "cycles"], ["comments", "add", "a-1", "hi"]]),
            (22, [["list"], ["comments", "add", "a-1", "hi"]]),
            (23, [["list"], ["comments", "a-1"], ["search", "A"], ["dep", "cycles"]]),
            (28, [["list"], ["comments", "a-1"], ["dep", "cycles"]]),
            (29, [["comments", "a-1"], ["dep", "cycles"]]),
            (32, [["list"], ["search", "A"], ["dep", "cycles"], ["show", "a-1"]]),
            (33, [["list"], ["comments", "a-1"], ["search", "A"], ["dep", "cycles"], ["sync", "--status"], ["sync", "--flush-only"]]),
            (36, [["list"], ["show", "a-1"], ["comments", "a-1"], ["search", "A"], ["dep", "cycles"], ["comments", "add", "a-1", "hi"]]),
            (41, [["list"], ["search", "A"], ["dep", "cycles"], ["comments", "add", "a-1", "hi"]]),
            (45, [["list"], ["sync", "--status"]]),
            (48, [["list"]]),
            (50, [["list"]]),
            (70, [["list"]]),
        ])
        return _fmt(rng, rng.choice(cmds)), _bundle("settled", **{_MAIN: _patched(smain, ((page - 1) * 4096, b"\xff"))})
    if sub == "rich_labels":
        rmain = _DBS["rich"][_MAIN]
        cmd = rng.choice([["list", "--all"], ["list"], ["list", "--status", "open"], ["list", "--type", "task"], ["list", "--label", "a"]])
        return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, (27 * 4096, b"\xff"))})
    if sub == "dirty_status":
        dmain = _DBS["dirty"][_MAIN]
        if rng.random() < 0.3:
            cmd = rng.choice([["sync", "--status"], ["list"]])
            return _fmt(rng, cmd), _bundle("dirty", **{_MAIN: _patched(dmain, (44 * 4096, b"\xff"), (45 * 4096, b"\xff"))})
        cmd = rng.choice([["sync", "--status"], ["list"], ["show", "a-1"]])
        return _fmt(rng, cmd), _bundle("dirty", **{_MAIN: _patched(dmain, (44 * 4096, b"\xff"))})
    if sub == "nodb_meta":
        if rng.random() < 0.3:
            mmain = _DBS["merging"][_MAIN]
            return _fmt(rng, ["comments", "add", "a-1", "hi", "--no-db"]), _bundle("merging", **{_MAIN: _patched(mmain, (42 * 4096, b"\xff"))})
        smain = _DBS["settled"][_MAIN]
        patch = rng.choice([((42 * 4096, b"\xff"),), ((43 * 4096, b"\xff"),)])
        return _fmt(rng, ["comments", "add", "a-1", "hi", "--no-db"]), _bundle("settled", **{_MAIN: _patched(smain, *patch)})
    rmain = _DBS["rich"][_MAIN]
    kind = rng.choice(["active", "ready", "link"])
    if kind == "active":
        patch = (18 * 4096 + 3, b"\0\4")
        cmd = rng.choice([["list", "--all"], ["show", "a-1", "a-2"], ["ready"]])
    elif kind == "ready":
        patch = (16 * 4096 + 3, b"\0\4")
        cmd = rng.choice([["list", "--all"], ["show", "a-1", "a-2"], ["ready"]])
    else:
        patch = (20 * 4096 + 4070, b"x")
        cmd = rng.choice([["list", "--all"], ["show", "a-1", "a-2"], ["ready"], ["comments", "add", "a-2", "hi"]])
    return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, patch)})


def case(rng, folder):
    r = rng.random()
    if r < 0.14:
        return _case_freed(rng)
    if r < 0.28:
        return _case_cert(rng)
    if r < 0.42:
        return _case_ext(rng)
    if r < 0.56:
        return _case_wal(rng)
    if r < 0.70:
        return _case_shm(rng)
    if r < 0.82:
        return _case_btree(rng)
    return _case_pages(rng)
