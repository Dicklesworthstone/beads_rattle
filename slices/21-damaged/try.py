# Probe 8: wal_cert at offset 0 (no valid preceding record) for lengths 1..16
_c = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
def _b(raw_bytes):
    return bundle(**({"issues.jsonl": ONE} | _c | {CERT: "hex:" + raw_bytes.hex()}))

for name, data in (
    ("x1", b"x"),
    ("x7", b"xxxxxxx"),
    ("F1", b"F"),
    ("F5", b"FSQLC"),
    ("F7", b"FSQLCER"),
    ("F8", b"FSQLCERT"),
    ("F10_v4", b"FSQLCERT\x04\x00"),
    ("F14_sz156", b"FSQLCERT\x04\x00\x9c\x00\x00\x00"),
    ("F16_sz156", b"FSQLCERT\x04\x00\x9c\x00\x00\x00\x00\x00"),
):
    case(f"p8_{name}", _b(data), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
