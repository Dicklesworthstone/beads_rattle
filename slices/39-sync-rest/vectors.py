PREFIXES = ("syncr_",)
MODULE = "VectorsSyncRest"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.SyncRest use
    flush_manifest_answer, merge_full_answer, merge_one, salvage_backup_meta, salvage_lines
from Rattle.beads_rattle.types use syncrest-SalvageOut as SalvageOut
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev kept_of : Result SalvageOut ℕ → List ℕ
kept_of (Ok s) = s.kept
kept_of (Err _) = []
"""


def _opt_bytes(v):
    return "None" if v is None else f"(Some {listed(v)})"


def _named_list(pairs):
    if not pairs:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in pairs) + " ]"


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


def _bundle_files(text):
    raw = json.loads(text.decode("utf-8"))
    out = {}
    for path, value in raw.items():
        if not path.startswith(".beads/") or not isinstance(value, str):
            continue
        rel = path[len(".beads/"):]
        if value.startswith(("mode:", "link:", "fifo:", "hard:")):
            continue
        out[rel] = bundled(value.removeprefix("old:"))
    return out


def _date_term(shown_bytes):
    return f"(or_no_date (date {listed(shown_bytes)}))"


def _entry_term(id_b, upd_b, tomb, sig_b):
    return f"(Some (record {{ id = {listed(id_b)}; updated = {_date_term(upd_b)}; is_tombstone = {str(tomb).lower()}; sig = {listed(sig_b)} }}))"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words or "--robot" in words
    is_quiet = "-q" in words or "--quiet" in words
    out_bytes, _, files_json = unpack(case["out"]).partition(NEXT)
    left = {p: content for p, _, content in json.loads(files_json)} if files_json else {}

    # S59.1: salvage_lines and salvage_backup_meta
    if name.startswith("syncr_skip_"):
        files = _bundle_files(text)
        raw_jsonl = files.get("issues.jsonl")
        if name in ("syncr_skip_mark", "syncr_skip_mark_json", "syncr_skip_bad_and_mark"):
            return f"salvage_lines {listed(raw_jsonl)} ≡ Err 1"
        if name in (
            "syncr_skip_bad_text", "syncr_skip_bad_q", "syncr_skip_multi_bad_q",
            "syncr_skip_dup_id_q", "syncr_skip_empty_title_q", "syncr_skip_empty_id_q",
            "syncr_skip_blank_q", "syncr_skip_dirty_text", "syncr_skip_dirty_q",
            "syncr_skip_new_q", "syncr_skip_update_q", "syncr_skip_rich_extra_q",
            "syncr_skip_alone_q", "syncr_skip_bad_then_dupref_q", "syncr_skip_bad_then_dupref_json",
        ):
            recovered = left[".beads/issues.jsonl"].encode("utf-8")
            meta_key = ".beads/.br_history/issues.pre-salvage.20260921_141320_000000000.jsonl.meta.json"
            if name == "syncr_skip_bad_text" and meta_key in left:
                raw_sha = hashlib.sha256(raw_jsonl).hexdigest().encode("ascii")
                return f"salvage_backup_meta {listed(raw_sha)} ≡ {listed(left[meta_key].encode('utf-8'))}"
            return f"kept_of (salvage_lines {listed(raw_jsonl)}) ≡ {listed(recovered)}"
        return None

    # S59.3: flush_manifest_answer (bad policy error check)
    if name in ("syncr_man_bad_policy", "syncr_man_bad_policy_json", "syncr_man_two_err_policy_link"):
        return f"is_refused (flush_manifest_answer {str(is_json).lower()} {str(is_quiet).lower()} (bytes \"bogus\") [] 0 0 0 0 0 None) ≡ true"

    # S59.6: merge_one and merge_full_answer
    if name.startswith("syncr_merge_"):
        strategy = 1 if "--force-db" in words else (2 if "--force-jsonl" in words else (3 if "--force" in words else 0))
        res_name = b"force-db" if strategy == 1 else (b"force-jsonl" if strategy == 2 else (b"force-newer" if strategy == 3 else b"manual"))
        # Direct merge_one decision checks for every conflict/resolution case
        if name in ("syncr_merge_both_manual", "syncr_merge_both_manual_json", "syncr_merge_both_manual_q"):
            b = _entry_term(b"a-1", b"2026-01-01T00:00:00Z", False, b"base")
            l = _entry_term(b"a-1", b"2026-02-01T00:00:00Z", False, b"local")
            r = _entry_term(b"a-1", b"2026-03-01T00:00:00Z", False, b"ext")
            return f"merge_one {b} {l} {r} 0 ≡ record {{ kind = 3; note = None }}"
        if name == "syncr_merge_ambig_manual":
            b = _entry_term(b"a-1", b"2026-01-02T03:04:05Z", False, b"base")
            l = _entry_term(b"a-1", b"2026-01-02T03:04:05Z", False, b"base")
            r = _entry_term(b"a-1", b"2026-01-02T03:04:05Z", False, b"ext")
            return f"merge_one {b} {l} {r} 0 ≡ record {{ kind = 4; note = None }}"
        if name == "syncr_merge_del_vs_mod_man":
            b = _entry_term(b"a-1", b"2026-01-02T03:04:05Z", False, b"base")
            r = _entry_term(b"a-1", b"2026-03-01T00:00:00Z", False, b"ext")
            return f"merge_one {b} None {r} 0 ≡ record {{ kind = 5; note = None }}"
        if name == "syncr_merge_diff_field_man":
            b = _entry_term(b"a-1", b"2026-01-01T00:00:00Z", False, b"base")
            l = _entry_term(b"a-1", b"2026-02-01T00:00:00Z", False, b"local-title")
            r = _entry_term(b"a-1", b"2026-03-01T00:00:00Z", False, b"ext-desc")
            return f"merge_one {b} {l} {r} 0 ≡ record {{ kind = 3; note = None }}"
        if name == "syncr_merge_both_priority_man":
            b = _entry_term(b"a-1", b"2026-01-01T00:00:00Z", False, b"p2")
            l = _entry_term(b"a-1", b"2026-02-01T00:00:00Z", False, b"p0")
            r = _entry_term(b"a-1", b"2026-03-01T00:00:00Z", False, b"p1")
            return f"merge_one {b} {l} {r} 0 ≡ record {{ kind = 3; note = None }}"
        if case["exit"] == 0:
            if is_json:
                obj = json.loads(out_bytes.decode("utf-8"))
                notes = [(k.encode(), v.encode()) for k, v in obj["notes"]]
                cols = obj["id_collisions"]
                return (
                    f"merge_full_answer true {str(is_quiet).lower()} {listed(obj['resolution'].encode())} "
                    f"{obj['merged_issues']} {obj['deleted_issues']} {_named_list(notes)} {_collisions_list(cols)} "
                    f"≡ {listed(out_bytes)}"
                )
            elif is_quiet:
                return f"merge_full_answer false true {listed(res_name)} 1 0 [] [] ≡ {listed(out_bytes)}"
            else:
                # Parse text counts and notes directly from golden
                lines = out_bytes.decode("utf-8").splitlines()
                merged = int(lines[1].split(":")[1].strip().split()[0])
                deleted = int(lines[2].split(":")[1].strip().split()[0])
                notes = []
                for ln in lines:
                    if ln.startswith("    - "):
                        k, v = ln[6:].split(": ", 1)
                        notes.append((k.encode(), v.encode()))
                return (
                    f"merge_full_answer false false {listed(res_name)} {merged} {deleted} "
                    f"{_named_list(notes)} [] ≡ {listed(out_bytes)}"
                )

    return None
