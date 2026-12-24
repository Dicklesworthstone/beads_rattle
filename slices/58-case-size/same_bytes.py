#!/usr/bin/env python3
"""Check that every case whose line changed between OLD and NEW cases.tsv decodes to the exact same bytes.

Usage:
    python3 slices/58-case-size/same_bytes.py OLD_CASES_TSV NEW_CASES_TSV
"""
import importlib.util
import json
import pathlib
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def load_oracle():
    spec = importlib.util.spec_from_file_location("oracle", ROOT / "legacy" / "oracle.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def decode_entry(oracle, value):
    """Decode one @bundle value exactly as legacy/oracle.py does, preserving special metadata."""
    if not isinstance(value, str):
        return ("raw", value)
    if value.startswith(("link:", "hard:")) or value == "fifo:":
        return ("special", value)
    meta = []
    data = value
    if data.startswith("group:"):
        meta.append("group")
        data = data[6:]
    if data.startswith("mode:"):
        mode, _, data = data[5:].partition(":")
        meta.append(f"mode:{mode}")
    if data.startswith("old:"):
        meta.append("old")
        data = data[4:]
    if data.startswith("hex:"):
        raw = bytes.fromhex(data[4:])
    elif data.startswith("zhex:"):
        raw = zlib.decompress(bytes.fromhex(data[5:]))
    elif data.startswith("stored:"):
        name, *changes = data[7:].split("|")
        buf = bytearray(oracle.stored(name))
        for change in changes:
            at, _, new = change.partition("=")
            buf[int(at):int(at) + len(new) // 2 if new else None] = bytes.fromhex(new)
        raw = bytes(buf)
    else:
        raw = data.encode("utf-8")
    return ("file", tuple(meta), raw)


def parse_stdin(cell):
    cell = cell.strip()
    if cell.startswith('"'):
        return json.loads(cell).encode("utf-8")
    if cell.startswith("hex:"):
        return bytes.fromhex(cell[4:])
    return pathlib.Path(cell).read_bytes() if cell else b""


def read_tsv(path):
    rows = {}
    order = []
    for line in pathlib.Path(path).read_text(encoding="utf-8").split("\n"):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        name = cells[0]
        args = json.loads(cells[1])
        stdin_cell = cells[2] if len(cells) > 2 else ""
        rows[name] = (args, stdin_cell, line)
        order.append(name)
    return order, rows


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: same_bytes.py OLD_CASES_TSV NEW_CASES_TSV")
    old_path, new_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    oracle = load_oracle()
    old_order, old_rows = read_tsv(old_path)
    new_order, new_rows = read_tsv(new_path)

    added = sorted(set(new_rows) - set(old_rows))
    removed = sorted(set(old_rows) - set(new_rows))
    changed = 0
    differ = []

    for name in old_order:
        if name not in new_rows:
            continue
        old_args, old_cell, old_line = old_rows[name]
        new_args, new_cell, new_line = new_rows[name]
        if old_line == new_line:
            continue
        changed += 1
        if old_args != new_args:
            differ.append((name, "arguments differ"))
            continue
        old_bytes = parse_stdin(old_cell)
        new_bytes = parse_stdin(new_cell)
        if "@bundle" not in old_args:
            if old_bytes != new_bytes:
                differ.append((name, "non-bundle stdin differs"))
            continue
        old_bundle = json.loads(old_bytes)
        new_bundle = json.loads(new_bytes)
        if set(old_bundle) != set(new_bundle):
            differ.append((name, f"bundle keys differ: {sorted(set(old_bundle) ^ set(new_bundle))}"))
            continue
        for k in sorted(old_bundle):
            if decode_entry(oracle, old_bundle[k]) != decode_entry(oracle, new_bundle[k]):
                differ.append((name, f"file {k} bytes differ"))
                break

    old_size = old_path.stat().st_size
    new_size = new_path.stat().st_size
    print(json.dumps({
        "old_cases": len(old_order),
        "new_cases": len(new_order),
        "order_same": old_order == new_order,
        "added": len(added),
        "removed": len(removed),
        "changed": changed,
        "differ": len(differ),
        "old_bytes": old_size,
        "new_bytes": new_size,
        "saved_bytes": old_size - new_size,
    }))
    for name, why in differ[:20]:
        print(f"DIFFER {name}: {why}", file=sys.stderr)
    ok = not added and not removed and old_order == new_order and not differ
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
