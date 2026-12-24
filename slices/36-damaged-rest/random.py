"""Random damaged-database workspaces and commands for slice 36-damaged-rest (S56.1-S56.7)."""
import base64
import gzip
import hashlib
import json
import pathlib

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

_MAIN = "beads.db"
_ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
_PAST = "2026-10-01T00:00:00Z"


def _patched(ref, *changes):
    return ref + "".join(f"|{at}={new.hex()}" for at, new in changes)


def _bundle(kind, **over):
    base = dict(_DBS[kind])
    if "issues.jsonl" not in base:
        base["issues.jsonl"] = _ONE
    out = {".beads/config.yaml": "issue_prefix: zz\n"}
    for k, v in (base | over).items():
        if v is not ...:
            out[".beads/" + k] = v
    return json.dumps(out, ensure_ascii=False).encode()


def _newer(kind, labels=None):
    raw = _BYTES[_DBS[kind]["issues.jsonl"]].decode()
    first, _, rest = raw.partition("\n")
    obj = json.loads(first) | {"title": "NEW", "updated_at": _PAST}
    if labels is not None:
        obj["labels"] = labels
    return (json.dumps(obj, separators=(",", ":")) + "\n" + rest)


def _fmt(rng, words, allow_toon=False):
    r = rng.random()
    if words and words[0] in ("ready", "blocked"):
        # Put global flag before ready/blocked so legacy/oracle.py runs br against the DB.
        if allow_toon and r < 0.25:
            return ["@bundle", "--no-color", *words, "--format", "toon"]
        if r < 0.7:
            return ["@bundle", "--json", *words]
        return ["@bundle", "--no-color", *words]
    if allow_toon and r < 0.25:
        return ["@bundle", *words, "--format", "toon"]
    if r < 0.7:
        return ["@bundle", *words, "--json"]
    if words and words[0] == "show":
        return ["@bundle", *words, "--no-color"]
    return ["@bundle", *words]


def _case_odd_labels(rng):
    rmain = _DBS["rich"][_MAIN]
    kind = rng.choice(["label", "row", "fewer", "turned"])
    patch = {
        "label": (118773, b"q"),
        "row": (118774, b"\x03"),
        "fewer": (114691, b"\x00\x02"),
        "turned": (114696, b"\x0f\xed\x0f\xf7"),
    }[kind]
    target = rng.choice(["a-1", "a-2", "a-4"])
    cmd = rng.choice([
        ["list", "--all"],
        ["list", "--status", "open"],
        ["ready"],
        ["show", target],
        ["show", "a-1", "a-2", "a-7"],
        ["search", "A"],
        ["comments", "add", target, "hi"],
        ["comments", "add", target, "hi", "--no-db"],
        ["sync", "--status"],
    ])
    allow_toon = cmd[0] in ("list", "ready", "show", "search")
    return _fmt(rng, cmd, allow_toon=allow_toon), _bundle("rich", **{_MAIN: _patched(rmain, patch)})


def _case_odd_key(rng):
    rmain = _DBS["rich"][_MAIN]
    patch = (180166, b"q")
    cmd = rng.choice([
        ["list", "--all"],
        ["ready"],
        ["show", "a-1", "a-2"],
        ["search", "A"],
        ["sync", "--status"],
        ["comments", "add", "a-2", "hi"],
        ["comments", "add", "a-2", "hi", "--no-db"],
    ])
    return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, patch)})


def _case_deps_and_partial(rng):
    rmain = _DBS["rich"][_MAIN]
    kind = rng.choice(["number", "active", "ready"])
    patch = {
        "number": (81814, b"\x09"),
        "active": (73731, b"\x00\x04"),
        "ready": (65539, b"\x00\x04"),
    }[kind]
    if kind == "number":
        target = rng.choice(["a-1", "a-2", "a-4"])
        cmd = rng.choice([
            ["list", "--all"],
            ["ready"],
            ["show", "a-1", "a-2", "a-7"],
            ["comments", "add", target, "hi"],
            ["comments", "add", target, "hi", "--no-db"],
            ["sync", "--status"],
        ])
    else:
        target = rng.choice(["a-2", "a-7"])
        cmd = rng.choice([
            ["list", "--all"],
            ["ready"],
            ["show", target],
            ["comments", "add", target, "hi"],
            ["comments", "add", target, "hi", "--no-db"],
            ["update", target, "--title", "Updated"],
            ["close", "a-7", "--force"],
            ["sync", "--status"],
        ])
    return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, patch)})


def _case_issues_tree(rng):
    kind = rng.choice(["rows_turned", "wide_low", "wide_high", "wide_leaves"])
    if kind == "rows_turned":
        rmain = _DBS["rich"][_MAIN]
        patch = (4104, b"\x0e\x44\x0e\xf2")
        target = rng.choice(["a-1", "a-2", "a-4"])
        cmd = rng.choice([
            ["list", "--all"],
            ["ready"],
            ["show", target],
            ["comments", "add", target, "hi"],
            ["comments", "add", target, "hi", "--no-db"],
            ["update", target, "--title", "X"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, patch)})
    wmain = _DBS["wide"][_MAIN]
    patch = {
        "wide_low": (8191, b"\x13"),
        "wide_high": (8191, b"\x15"),
        "wide_leaves": (8182, b"\x00\x00\x00\x03\x2b\x00\x00\x00\x04"),
    }[kind]
    target = rng.choice(["a-1", "a-20", "a-21", "a-40"])
    cmd = rng.choice([
        ["list", "--limit", "3"],
        ["show", target],
        ["comments", "add", target, "hi"],
        ["comments", "add", target, "hi", "--no-db"],
        ["update", target, "--title", "X"],
        ["sync", "--status"],
    ])
    return _fmt(rng, cmd), _bundle("wide", **{_MAIN: _patched(wmain, patch)})


def _case_phantom(rng):
    sub = rng.choice(["labels_idx_settled", "labels_idx_rich", "comments_idx", "both_meta"])
    bad_byte = rng.choice([b"\xff", b"\x00", b"\x77"])
    if sub == "labels_idx_settled":
        smain = _DBS["settled"][_MAIN]
        cmd = rng.choice([
            ["show", "a-1"],
            ["comments", "add", "a-1", "hi"],
            ["comments", "add", "a-1", "hi", "--no-db"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("settled", **{_MAIN: _patched(smain, (28 * 4096, bad_byte))})
    if sub == "labels_idx_rich":
        rmain = _DBS["rich"][_MAIN]
        cmd = rng.choice([
            ["show", "a-1"],
            ["show", "a-2"],
            ["comments", "add", "a-2", "hi"],
            ["comments", "add", "a-2", "hi", "--no-db"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, (28 * 4096, bad_byte))})
    if sub == "comments_idx":
        smain = _DBS["settled"][_MAIN]
        cmd = rng.choice([
            ["show", "a-1"],
            ["list"],
            ["comments", "add", "a-1", "hi", "--no-db"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("settled", **{_MAIN: _patched(smain, (32 * 4096, bad_byte))})
    smain = _DBS["settled"][_MAIN]
    cmd = rng.choice([
        ["comments", "add", "a-1", "hi", "--no-db"],
        ["sync", "--status"],
    ])
    return _fmt(rng, cmd), _bundle("settled", **{_MAIN: _patched(smain, (42 * 4096, bad_byte), (43 * 4096, bad_byte))})


def _case_labels_table_and_autoflush(rng):
    sub = rng.choice(["settled_labels", "rich_labels", "deps_on"])
    if sub == "settled_labels":
        smain = _DBS["settled"][_MAIN]
        cmd = rng.choice([
            ["show", "a-1"],
            ["search", "A"],
            ["ready"],
            ["list"],
            ["comments", "add", "a-1", "hi", "--no-db"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("settled", **{_MAIN: _patched(smain, (27 * 4096, b"\xff"))})
    if sub == "rich_labels":
        rmain = _DBS["rich"][_MAIN]
        cmd = rng.choice([
            ["show", "a-1"],
            ["show", "a-2"],
            ["search", "ZZZZ"],
            ["search", "A"],
            ["ready"],
            ["list", "--all"],
            ["list", "--status", "open"],
            ["comments", "add", "a-2", "hi", "--no-db"],
            ["sync", "--status"],
        ])
        return _fmt(rng, cmd), _bundle("rich", **{_MAIN: _patched(rmain, (27 * 4096, b"\xff"))})
    smain = _DBS["settled"][_MAIN]
    bad_byte = rng.choice([b"\xff", b"\x00"])
    cmd = rng.choice([
        ["comments", "add", "a-1", "hi"],
        ["comments", "add", "a-1", "hi", "--no-db"],
        ["list"],
        ["search", "A"],
        ["sync", "--status"],
    ])
    return _fmt(rng, cmd), _bundle("settled", **{_MAIN: _patched(smain, (22 * 4096, bad_byte))})


def _case_schema_alias(rng):
    smain = _DBS["settled"][_MAIN]
    jsonl_mode = rng.choice(["same", "later", "later_labeled"])
    over = {_MAIN: _patched(smain, (308740, b"\x4b"))}
    if jsonl_mode == "later":
        over["issues.jsonl"] = _newer("settled")
    elif jsonl_mode == "later_labeled":
        over["issues.jsonl"] = _newer("settled", labels=["x"])
    cmd = rng.choice([
        ["list"],
        ["ready"],
        ["search", "A" if jsonl_mode == "same" else "NEW"],
        ["show", "a-1"],
        ["comments", "add", "a-1", "hi"],
        ["comments", "add", "a-1", "hi", "--no-db"],
        ["sync", "--status"],
    ])
    return _fmt(rng, cmd), _bundle("settled", **over)


def case(rng, folder):
    r = rng.random()
    if r < 0.22:
        return _case_odd_labels(rng)
    if r < 0.34:
        return _case_odd_key(rng)
    if r < 0.50:
        return _case_deps_and_partial(rng)
    if r < 0.68:
        return _case_issues_tree(rng)
    if r < 0.80:
        return _case_phantom(rng)
    if r < 0.91:
        return _case_labels_table_and_autoflush(rng)
    return _case_schema_alias(rng)
