"""Equations for slice 42 (`envk_`): EnvKeys specs against br 0.7.6 goldens."""

PREFIXES = ("envk_",)
MODULE = "VectorsEnvKeys"

HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.EnvKeys use
    is_fast_open_disabled, is_inherited_enabled, is_startup_cache_enabled, show_json_with_inherited,
    show_text_prefixes, stale_lock_threshold, startup_cache_warn_msg, update_inherited_suffix,
    yaml_inherited_enabled
from Rattle.beads_rattle.specs.Issues use and_then
from Rattle.beads_rattle.specs.SaidShow use show_text
from Rattle.beads_rattle.specs.Setting use is_known_config_key, is_startup_key
from Rattle.beads_rattle.specs.Show use show
from Rattle.beads_rattle.specs.Toon use toon
from Rattle.beads_rattle.specs.Update use issues_update
from Rattle.beads_rattle.types use Change, Date
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, cond, false, true
from std.List use List, [], ◌++◌, ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev opt_text : Result (List ℕ) ℕ → List ℕ
opt_text (Ok xs) = xs
opt_text (Err _) = []

abbrev show_json_inh : (enabled : Bool) → List (List ℕ) → (text : List ℕ) → Result (List ℕ) ℕ
show_json_inh enabled ids text =
    and_then (show [] ids text) λ out.
      cond enabled (show_json_with_inherited ids text out) (Ok out)

abbrev show_toon_inh : (enabled : Bool) → List (List ℕ) → (text : List ℕ) → Result (List ℕ) ℕ
show_toon_inh enabled ids text =
    and_then (show_json_inh enabled ids text) λ out. Ok (toon out)

abbrev join_show_text : (now : Date) → (is_first : Bool) → List (List ℕ) → List (List ℕ) → (text : List ℕ) → Result (List ℕ) ℕ
join_show_text _ _ [] _ _ = Ok []
join_show_text _ _ _ [] _ = Ok []
join_show_text now is_first (id ∷ ids) (pref ∷ prefs) text =
    and_then (show_text now 100 (bytes "unknown") [] [ id ] text) λ one.
      and_then (join_show_text now false ids prefs text) λ rest.
        Ok (cond is_first [] [ 10 ] ++ pref ++ one ++ rest)

abbrev show_text_inh : (now : Date) → (enabled : Bool) → List (List ℕ) → (text : List ℕ) → Result (List ℕ) ℕ
show_text_inh now enabled ids text =
    cond enabled
      (and_then (show_text_prefixes ids text) λ prefs. join_show_text now true ids prefs text)
      (show_text now 100 (bytes "unknown") [] ids text)

abbrev upd_text_inh : (now : Date) → (enabled is_ip : Bool) → Change → List (List ℕ) → (text : List ℕ) → Result (List ℕ) ℕ
upd_text_inh now enabled is_ip ch ids text =
    and_then (issues_update now false false ch ids text) λ upd.
      cond enabled
        (and_then (update_inherited_suffix ids is_ip text) λ suf. Ok (upd.out ++ suf))
        (Ok upd.out)
"""


def _envs(arguments):
    out = {}
    for a in arguments:
        if a.startswith("@") and "=" in a and not a.startswith(("@in=", "@stdin=", "@clock=")):
            k, _, v = a[1:].partition("=")
            out[k] = v.encode()
    return out


def _opt_bytes(b):
    return "None" if b is None else f"(Some {listed(b)})"


def _list_bytes(xs):
    return "[ " + ", ".join(listed(x) for x in xs) + " ]" if xs else "[]"


def _bundle_files(text):
    obj = json.loads(text.decode())
    jsonl_b = obj.get(".beads/issues.jsonl", "").encode() if isinstance(obj.get(".beads/issues.jsonl"), str) else b""
    cfg_b = obj.get(".beads/config.yaml", "").encode() if isinstance(obj.get(".beads/config.yaml"), str) else b""
    return jsonl_b, cfg_b


def equation(name, arguments, text, case, is_agreed_refusal):
    envs = _envs(arguments)
    out = unpack(case["out"]).partition(b"\x1e")[0]
    words = [w for w in arguments if not w.startswith("@")]

    # S62.1: BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS
    if name.startswith("envk_lock_"):
        raw = envs.get("BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS")
        # Extract expected threshold from golden output (either "within Ns threshold", "threshold Ns", or default 300)
        m = re.search(rb"(?:within |threshold )(\d+)s", out)
        if m:
            exp = int(m.group(1))
        else:
            # When age >= threshold and lock is held, verify exact threshold value
            s = raw.decode() if raw is not None else ""
            if s.startswith("+") and s[1:].isdigit() and int(s[1:]) <= (1 << 64) - 1:
                exp = int(s[1:])
            elif s.isdigit() and int(s) <= (1 << 64) - 1:
                exp = int(s)
            else:
                exp = 300
        return f"stale_lock_threshold {_opt_bytes(raw)} ≡ {exp}"

    # S62.2: BR_STARTUP_CACHE_DIR & BR_STARTUP_CACHE
    if name.startswith("envk_scache_"):
        if name in ("envk_scache_doc_file_text", "envk_scache_doc_dir000_text"):
            d = envs["BR_STARTUP_CACHE_DIR"]
            line = next(l for l in out.splitlines() if b"startup_cache.health" in l)
            msg = line.split(b": ", 1)[1]
            return f"startup_cache_warn_msg {listed(d)} ≡ {listed(msg)}"
        raw = envs.get("BR_STARTUP_CACHE")
        exp = "true" if name == "envk_scache_list_on" else "false"
        return f"is_startup_cache_enabled {_opt_bytes(raw)} ≡ {exp}"

    # S62.3: BR_DISABLE_READ_ONLY_FAST_OPEN
    if name.startswith("envk_fastopen_"):
        raw = envs.get("BR_DISABLE_READ_ONLY_FAST_OPEN")
        if name in ("envk_fastopen_ok_list", "envk_fastopen_ok_show", "envk_fastopen_nodb_list"):
            exp = "true"
        else:
            exp = "true" if case["exit"] == 7 else "false"
        return f"is_fast_open_disabled {_opt_bytes(raw)} ≡ {exp}"

    # S62.7: inherited_context.enabled + BR_INHERITED_CONTEXT
    if name.startswith("envk_inh_"):
        jsonl_b, cfg_b = _bundle_files(text)
        raw_env = envs.get("BR_INHERITED_CONTEXT")
        if words[:1] == ["show"] and "-q" not in words:
            ids = [w.encode() for w in words[1:] if not w.startswith("-") and w not in ("toon",)]
            en_expr = f"(is_inherited_enabled {_opt_bytes(raw_env)} (yaml_inherited_enabled {listed(cfg_b)}))"
            if "--json" in words:
                return f"show_json_inh {en_expr} {_list_bytes(ids)} {listed(jsonl_b)} ≡ Ok {listed(out)}"
            if "--format" in words and "toon" in words:
                return f"show_toon_inh {en_expr} {_list_bytes(ids)} {listed(jsonl_b)} ≡ Ok {listed(out)}"
            return f"show_text_inh (or_no_date (date (bytes \"2026-09-21T14:13:20Z\"))) {en_expr} {_list_bytes(ids)} {listed(jsonl_b)} ≡ Ok {listed(out)}"
        if words[:1] == ["update"] and "--json" not in words and "-q" not in words:
            ids = []
            status_val = None
            title_val = None
            claim = False
            i = 1
            while i < len(words):
                w = words[i]
                i += 1
                if w == "--status":
                    status_val = words[i].encode(); i += 1
                elif w == "--title":
                    title_val = words[i].encode(); i += 1
                elif w == "--claim":
                    claim = True
                elif not w.startswith("-"):
                    ids.append(w.encode())
            texts_rec = f"[ record {{ key = bytes \"title\"; text = {listed(title_val)} }} ]" if title_val is not None else "[]"
            ch = (
                f"(record {{ texts = {texts_rec}; status = {_opt_bytes(status_val)}; level = None; "
                f"comment = None; unchanged = None; added = []; ticked = []; unticked = []; more = []; "
                f"labels_in = []; labels_out = []; labels_set = None; claim = {'true' if claim else 'false'}; "
                f"force = false; actor = bytes \"unknown\" }})"
            )
            is_ip = "true" if (claim or status_val == b"in_progress") else "false"
            en_expr = f"(is_inherited_enabled {_opt_bytes(raw_env)} (yaml_inherited_enabled {listed(cfg_b)}))"
            return f"upd_text_inh (or_no_date (date (bytes \"2026-09-21T14:13:20Z\"))) {en_expr} {is_ip} {ch} {_list_bytes(ids)} {listed(jsonl_b)} ≡ Ok {listed(out)}"
        if name == "envk_inh_doc_text" or name == "envk_inh_doc_json":
            return "is_known_config_key (bytes \"inherited_context.enabled\") ≡ false"
        return f"yaml_inherited_enabled {listed(cfg_b)} ≡ true"

    # S62.8: Tolerated startup compatibility keys
    if name.startswith("envk_compat_") and words[:2] in (["config", "get"], ["config", "set"], ["config", "delete"]):
        key = words[2].encode()
        return f"is_startup_key {listed(key)} ≡ true"

    return None
