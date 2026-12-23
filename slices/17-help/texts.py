#!/usr/bin/env python3
"""Generate shell/src/help/texts.rt from goldens.json (or a `lane 17-help golden` dump).

Usage:
    python3 -I slices/17-help/texts.py                       # reads goldens.json
    python3 -I slices/17-help/texts.py --from-dump DUMP.txt  # reads `lane 17-help golden` output
"""
import argparse
import base64
import gzip
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parents[2]
OUT = HERE / "shell" / "src" / "help" / "texts.rt"
NEXT = b"\x1e"

HELP_COMMANDS = [
    [], ["agents"], ["audit"], ["blocked"], ["capabilities"], ["capacity"], ["changelog"], ["close"],
    ["comments"], ["completions"], ["config"], ["coordination"], ["count"], ["create"], ["defer"],
    ["delete"], ["dep"], ["doctor"], ["epic"], ["gate"], ["graph"], ["history"], ["info"], ["init"],
    ["label"], ["lint"], ["list"], ["orphans"], ["q"], ["query"], ["ready"], ["reopen"], ["robot-docs"],
    ["scheduler"], ["schema"], ["search"], ["show"], ["stale"], ["stats"], ["status"], ["sync"],
    ["undefer"], ["update"], ["vcs-status"], ["upgrade"], ["version"], ["where"],
    ["audit", "record"], ["audit", "coordination"], ["audit", "label"], ["audit", "log"], ["audit", "summary"],
    ["capacity", "exempt"], ["capacity", "renew"], ["capacity", "revoke"], ["capacity", "exemptions"],
    ["comments", "add"], ["comments", "list"],
    ["config", "list"], ["config", "get"], ["config", "schema"], ["config", "set"], ["config", "delete"],
    ["config", "edit"], ["config", "path"],
    ["coordination", "status"],
    ["dep", "add"], ["dep", "import"], ["dep", "remove"], ["dep", "list"], ["dep", "tree"], ["dep", "cycles"],
    ["doctor", "capabilities"], ["doctor", "robot-docs"], ["doctor", "health"], ["doctor", "ls"],
    ["doctor", "undo"], ["doctor", "migrate-schema"], ["doctor", "explain"],
    ["epic", "status"], ["epic", "close-eligible"],
    ["gate", "report"], ["gate", "list"],
    ["history", "list"], ["history", "diff"], ["history", "restore"], ["history", "prune"],
    ["label", "add"], ["label", "remove"], ["label", "list"], ["label", "list-all"], ["label", "rename"],
    ["query", "save"], ["query", "run"], ["query", "list"], ["query", "delete"],
    ["robot-docs", "guide"],
    ["doctor", "migrate-schema", "recover"], ["doctor", "migrate-schema", "plan"],
    ["doctor", "migrate-schema", "apply"], ["doctor", "migrate-schema", "undo"],
    ["doctor", "migrate-schema", "heal"],
]

SHORTS_DIFF = [
    3, 4, 9, 13, 17, 26, 30, 33, 34, 35, 36, 38, 39, 40, 42, 43,
    60, 65, 69, 70, 72, 73, 81, 86, 92, 93, 96, 101,
]


def tag_of(words):
    return "_".join(words).replace("-", "_") or "root"


def unpack(value):
    if value.startswith("gz:"):
        return gzip.decompress(base64.b64decode(value[3:]))
    if value.startswith("b64:"):
        return base64.b64decode(value[4:])
    return value.encode("utf-8")


def load_from_goldens(path):
    raw = path.read_bytes()
    cases = json.loads(raw)["cases"]
    found = {}
    for idx, words in enumerate(HELP_COMMANDS):
        tag = tag_of(words)
        found[f"helped_long_{tag}"] = unpack(cases[f"helped_long_{tag}"]["out"]).partition(NEXT)[0]
        if idx in SHORTS_DIFF:
            found[f"helped_short_{tag}"] = unpack(cases[f"helped_short_{tag}"]["out"]).partition(NEXT)[0]
    return found, f"goldens.json sha256 {hashlib.sha256(raw).hexdigest()}"


def load_from_dump(path):
    raw = path.read_bytes()
    blocks = re.split(rb"^===== ([^\n]+)\n", raw, flags=re.M)
    found = {}
    for i in range(1, len(blocks), 2):
        name = blocks[i].decode("utf-8").split(":", 1)[0]
        body = blocks[i + 1]
        _, sep, rest = body.partition(b"\n--- exit 0, output\n")
        if not sep:
            raise ValueError(f"missing exit 0 output for {name}")
        if b"\n--- folder " in rest:
            out = rest.split(b"\n--- folder ", 1)[0]
        elif b"\n[lane 17-help golden: exit 0]" in rest:
            out = rest.split(b"\n[lane 17-help golden: exit 0]", 1)[0]
        else:
            out = rest[:-1] if rest.endswith(b"\n\n") else rest
        if out.endswith(b"\n\n"):
            out = out[:-1]
        found[name] = out
    return found, None


def rust_string(data):
    text = data.decode("utf-8")
    out = ['"']
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 32:
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit_chunk(fn_name, pairs):
    lines = [f"#[partial]", f"fn {fn_name}(cmd: usize) -> &'static str {{", "    match cmd {"]
    for idx, data in pairs:
        lines.append(f"        {idx} => {rust_string(data)},")
    lines.append('        _ => "",')
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--goldens", type=pathlib.Path, default=HERE / "goldens.json")
    parser.add_argument("--from-dump", type=pathlib.Path, default=None)
    parser.add_argument("--out", type=pathlib.Path, default=OUT)
    args = parser.parse_args()

    if args.from_dump is not None:
        found, src_note = load_from_dump(args.from_dump)
    else:
        found, src_note = load_from_goldens(args.goldens)

    longs = []
    shorts = []
    hasher = hashlib.sha256()
    for idx, words in enumerate(HELP_COMMANDS):
        tag = tag_of(words)
        L = found[f"helped_long_{tag}"]
        assert L.endswith(b"\n") and not L.endswith(b"\n\n"), f"unexpected trailing newline in helped_long_{tag}"
        longs.append((idx, L))
        hasher.update(f"L:{idx}:".encode() + L)
        if idx in SHORTS_DIFF:
            S = found[f"helped_short_{tag}"]
            assert S.endswith(b"\n") and not S.endswith(b"\n\n"), f"unexpected trailing newline in helped_short_{tag}"
            assert S != L, f"expected helped_short_{tag} to differ from long"
            shorts.append((idx, S))
            hasher.update(f"S:{idx}:".encode() + S)

    texts_sha = hasher.hexdigest()
    origin = f"{src_note}, texts sha256 {texts_sha}" if src_note else f"goldens dump, texts sha256 {texts_sha}"
    header = (
        f"//! Generated from {origin} by slices/17-help/texts.py: don't edit.\n"
        "//! The 130 fixed clap help texts of br 0.7.6 (102 long, 28 distinct short).\n"
    )
    chunks = [
        ("long_0", longs[0:26]),
        ("long_1", longs[26:52]),
        ("long_2", longs[52:77]),
        ("long_3", longs[77:102]),
    ]
    parts = [header]
    for name, pairs in chunks:
        parts.append(emit_chunk(name, pairs))
    parts.append(
        "#[partial]\n"
        "pub fn long_text(cmd: usize) -> &'static str {\n"
        "    if cmd < 26 {\n"
        "        long_0(cmd)\n"
        "    } else if cmd < 52 {\n"
        "        long_1(cmd)\n"
        "    } else if cmd < 77 {\n"
        "        long_2(cmd)\n"
        "    } else {\n"
        "        long_3(cmd)\n"
        "    }\n"
        "}"
    )
    parts.append(emit_chunk("short_0", shorts[0:14]))
    parts.append(emit_chunk("short_1", shorts[14:]))
    parts.append(
        "#[partial]\n"
        "pub fn short_text(cmd: usize) -> &'static str {\n"
        "    if cmd <= 40 {\n"
        "        short_0(cmd)\n"
        "    } else {\n"
        "        short_1(cmd)\n"
        "    }\n"
        "}"
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    content = "\n\n".join(parts) + "\n"
    args.out.write_text(content, encoding="utf-8")
    print(f"Wrote {args.out}: {len(longs)} long, {len(shorts)} short, {len(content)} bytes, texts sha256 {texts_sha}")


if __name__ == "__main__":
    main()
