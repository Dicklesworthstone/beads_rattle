PREFIXES = ("damaged_",)
MODULE = "VectorsDamaged"
HEAD = """
from Rattle.beads_rattle.specs.Sync use status_page
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


def _damaged_status_standing(text, has_issues=True):
    raw = json.loads(text)
    files = {k.removeprefix(".beads/"): bundled(v) for k, v in raw.items() if k.startswith(".beads/") and isinstance(v, str)}
    jsonl_bytes = files.get("issues.jsonl")
    main = bytearray(files["beads.db"])
    main[18:20] = b"\1\1"
    conn = sqlite3.connect(":memory:")
    conn.deserialize(bytes(main))
    conn.text_factory = bytes
    known = {k: v for k, v in conn.execute("select key, value from metadata") if v}
    dirty = conn.execute("select count(*) from dirty_issues").fetchone()[0]
    rows_cnt = outgoing = 0
    if has_issues:
        ids = [(id_.decode(), short) for id_, short in conn.execute("select id, ephemeral from issues")]
        rows_cnt = len(ids)
        outgoing = sum(short == 0 and not WISP.search(id_) for id_, short in ids)
    conn.close()
    h = known.get(b"jsonl_content_hash")
    newer = jsonl_bytes is not None and (known.get(b"jsonl_unimported_source") == b"true" or h != file_hash(jsonl_bytes).encode())
    it = {
        "dirty": dirty,
        "owes": known.get(b"needs_flush") == b"true",
        "rows": rows_cnt,
        "outgoing": outgoing,
        "exported": known.get(b"last_export_time"),
        "imported": known.get(b"last_import_time"),
        "hash": h,
        "newer": newer,
        "missing": False,
        "foreign": False,
        "lone": False,
        "torn": False,
        "journal": False,
        "held": ".beads.lock" in files,
    }
    return jsonl_bytes, it


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    if name in ("damaged_page_status_issues_json", "damaged_page_status_issues_text"):
        is_json = "--json" in arguments
        jsonl_bytes, it = _damaged_status_standing(text, has_issues=False)
        shown = "; ".join(f"{key} = {term(value)}" for key, value in it.items())
        file_arg = "None" if jsonl_bytes is None else f"(Some {listed(jsonl_bytes)})"
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"status_page {str(is_json).lower()} {file_arg} None (record {{ {shown} }}) ≡ {listed(out)}"
    if name in ("damaged_page_dirty_rich_status_json", "damaged_page_dirty_rich_status_text"):
        is_json = "--json" in arguments
        jsonl_bytes, it = _damaged_status_standing(text, has_issues=True)
        shown = "; ".join(f"{key} = {term(value)}" for key, value in it.items())
        file_arg = "None" if jsonl_bytes is None else f"(Some {listed(jsonl_bytes)})"
        ids = len(rust_lines(jsonl_bytes)) if jsonl_bytes is not None else 0
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"status_page {str(is_json).lower()} {file_arg} (Some {ids}) (record {{ {shown} }}) ≡ {listed(out)}"
    return None
