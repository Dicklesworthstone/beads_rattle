"""Vectors for slice 62-review-sync (`revsync_`): proved core equations for sync modes."""

PREFIXES = ("revsync_",)
MODULE = "VectorsRevSync"
HEAD = """
from Rattle.beads_rattle.specs.DbWrite use flush_export_answer, import_full_answer_ex
from Rattle.beads_rattle.specs.SyncRest use merge_full_answer
from RattleGenerated.Prelude use None, Ok, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

pub revsync_marker : true ≡ true
revsync_marker = refl
"""


def _named_list(pairs):
    if not pairs:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in pairs) + " ]"


def _prefix_renames_list(renames):
    if not renames:
        return "[]"
    parts = []
    for r in renames:
        fb = f"(Some {listed(r['fallback'].encode())})" if "fallback" in r else "None"
        parts.append(
            f"record {{ old_id = {listed(r['old_id'].encode())}; new_id = {listed(r['new_id'].encode())}; fallback = {fb} }}"
        )
    return "[ " + ", ".join(parts) + " ]"


def _collisions_list(cols):
    if not cols:
        return "[]"
    parts = []
    for c in cols:
        parts.append(
            f"record {{ id = {listed(c['id'].encode())}; kept_side = {listed(c['kept_side'].encode())}; "
            f"relocated_side = {listed(c['relocated_side'].encode())}; relocated_id = {listed(c['relocated_id'].encode())}; "
            f"relocated_title = {listed(c['relocated_title'].encode())}; already_relocated = {str(c['already_relocated']).lower()} }}"
        )
    return "[ " + ", ".join(parts) + " ]"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words or "--robot" in words
    is_quiet = "-q" in words or "--quiet" in words
    out_bytes, _, _ = unpack(case["out"]).partition(NEXT)

    # Flush export formatting equations (pure JSON/text output)
    if name.startswith("revsync_flush_") and is_json and not name.startswith("revsync_flush_noop_"):
        try:
            obj = json.loads(out_bytes.decode("utf-8"))
        except ValueError:
            return None
        needed = (
            "policy", "content_hash", "exported_issues", "exported_dependencies",
            "exported_labels", "exported_comments", "cleared_dirty",
        )
        if (
            isinstance(obj, dict)
            and obj.get("errors") == []
            and "manifest_path" not in obj
            and "publication_atomicity" not in obj
            and all(k in obj for k in needed)
        ):
            pol = obj["policy"].encode("utf-8")
            h = obj["content_hash"].encode("utf-8")
            return (
                f"flush_export_answer true {str(is_quiet).lower()} {listed(pol)} {listed(h)} "
                f"{obj['exported_issues']} {obj['exported_dependencies']} {obj['exported_labels']} "
                f"{obj['exported_comments']} {obj['cleared_dirty']} ≡ Ok {listed(out_bytes)}"
            )

    # Import JSON formatting equations (including exact_duplicate_comments_deduplicated & prefix_renames)
    if name.startswith("revsync_imp_") and is_json:
        try:
            obj = json.loads(out_bytes.decode("utf-8"))
        except ValueError:
            return None
        i_needed = ("created", "updated", "skipped", "tombstone_skipped", "orphans_removed", "blocked_cache_rebuilt")
        if (
            isinstance(obj, dict)
            and obj.get("orphans_removed") == 0
            and obj.get("blocked_cache_rebuilt") is True
            and "salvage" not in obj
            and all(k in obj for k in i_needed)
        ):
            dedup = obj.get("exact_duplicate_comments_deduplicated", 0)
            renames = obj.get("prefix_renames", [])
            return (
                f"import_full_answer_ex true {str(is_quiet).lower()} "
                f"{obj['created']} {obj['updated']} {obj['skipped']} {obj['tombstone_skipped']} "
                f"{dedup} {_prefix_renames_list(renames)} ≡ {listed(out_bytes)}"
            )

    # Merge JSON formatting equations
    if name.startswith("revsync_merge_") and is_json:
        try:
            obj = json.loads(out_bytes.decode("utf-8"))
        except ValueError:
            return None
        m_needed = ("resolution", "merged_issues", "deleted_issues", "notes", "id_collisions")
        if (
            isinstance(obj, dict)
            and obj.get("status") == "success"
            and obj.get("warnings", []) == []
            and all(k in obj for k in m_needed)
        ):
            notes = [(k.encode("utf-8"), v.encode("utf-8")) for k, v in obj["notes"]]
            cols = obj["id_collisions"]
            return (
                f"merge_full_answer true {str(is_quiet).lower()} {listed(obj['resolution'].encode('utf-8'))} "
                f"{obj['merged_issues']} {obj['deleted_issues']} {_named_list(notes)} {_collisions_list(cols)} "
                f"≡ {listed(out_bytes)}"
            )

    return None
