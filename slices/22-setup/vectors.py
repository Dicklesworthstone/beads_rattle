PREFIXES = ("setupx_",)
MODULE = "VectorsSetupMore"
HEAD = """
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.SetupMore use
    check_typed_refs, collect_inherited, eval_close_gates_all, has_unchecked_ac, is_int_128_rejected,
    list_with_statuses, optimal_hash_len, ready_text_with_statuses, ready_with_statuses, show_no_db,
    show_no_db_text, utf8_char_count, yaml_plain_scalar
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Ok, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes
"""


def _unpack_bundle_jsonl(raw_text):
    try:
        doc = json.loads(raw_text.decode("utf-8"))
        if isinstance(doc, dict) and ".beads/issues.jsonl" in doc:
            return doc[".beads/issues.jsonl"].encode("utf-8")
    except Exception:
        pass
    return raw_text


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or case["exit"] != 0:
        return None
    out = unpack(case["out"]).partition(NEXT)[0]
    words = [w for w in arguments if not w.startswith("@")]
    if not words:
        return None

    # Direct spec equations for `show --no-db` (JSON & text)
    if name in ("setupx_show_nodb_json", "setupx_show_nodb_wisp", "setupx_show_nodb_multi"):
        ids = [w for w in words[1:] if not w.startswith("-")]
        id_list = "[ " + ", ".join(listed(i.encode()) for i in ids) + " ]"
        return f"show_no_db {id_list} {listed(text)} ≡ Ok {listed(out)}"
    if name == "setupx_show_nodb_text":
        ids = [w for w in words[1:] if not w.startswith("-")]
        id_list = "[ " + ", ".join(listed(i.encode()) for i in ids) + " ]"
        at = clock_in(arguments)
        clock = f"or_no_date (date {listed(shown_at(at))})"
        return f"show_no_db_text ({clock}) 100 (bytes \"unknown\") {id_list} {listed(text)} ≡ Ok {listed(out)}"

    # Direct spec equations for custom ready status groups (JSON & text)
    if name == "setupx_policy_ready_json":
        j = _unpack_bundle_jsonl(text)
        at = clock_in(arguments)
        return f"ready_with_statuses {database_second(at)} 0 Order.Hybrid false [ bytes \"open\", bytes \"rework\" ] {listed(j)} ≡ Ok {listed(out)}"
    if name == "setupx_policy_ready_text":
        j = _unpack_bundle_jsonl(text)
        at = clock_in(arguments)
        return f"ready_text_with_statuses {database_second(at)} 0 Order.Hybrid false [ bytes \"open\", bytes \"rework\" ] {listed(j)} ≡ Ok {listed(out)}"

    # Direct spec equation for custom workflow statuses in `list --json`
    if name == "setupx_policy_list_custom":
        j = _unpack_bundle_jsonl(text)
        flt = "record { states = [ bytes \"rework\" ]; kinds = []; labels = []; all = false }"
        return f"list_with_statuses 0 ({flt}) [ bytes \"open\", bytes \"rework\" ] {listed(j)} ≡ Ok {listed(out)}"

    # Direct spec equations for YAML plain scalar formatting
    if name == "setupx_yaml_hex":
        return "yaml_plain_scalar (bytes \"0x10\") ≡ Some (bytes \"16\")"
    if name == "setupx_yaml_oct":
        return "yaml_plain_scalar (bytes \"0o10\") ≡ Some (bytes \"8\")"
    if name == "setupx_yaml_bin":
        return "yaml_plain_scalar (bytes \"0b101\") ≡ Some (bytes \"5\")"
    if name == "setupx_yaml_plus":
        return "yaml_plain_scalar (bytes \"+42\") ≡ Some (bytes \"42\")"
    if name == "setupx_yaml_int129_ok":
        return "is_int_128_rejected (bytes \"340282366920938463463374607431768211456\") ≡ false"

    # Direct spec equation for hash sizing bump at n=31, p=0.01
    if name == "setupx_cfg_hash_bump":
        return "optimal_hash_len 31 3 8 10000000000 ≡ 4"

    # Direct spec equation for inherited_context collection
    if name == "setupx_inh_show_json":
        j = _unpack_bundle_jsonl(text)
        return (
            f"collect_inherited (bytes \"c-1\") {listed(j)} ≡ Ok ["
            " record { source_id = bytes \"e-1\"; source_role = bytes \"epic\"; source_title = bytes \"Root Epic\"; content = bytes \"Epic guidance\" },"
            " record { source_id = bytes \"p-1\"; source_role = bytes \"parent\"; source_title = bytes \"Mid Parent\"; content = bytes \"Parent guidance\" }"
            " ]"
        )

    # Direct spec equations for S41.10 close_policy gates
    if name == "setupx_cpol_reason_utf8_ok":
        return f"utf8_char_count 0 {listed('αβγδε'.encode('utf-8'))} ≡ 5"
    if name == "setupx_cpol_refs_builtin_ok":
        return "check_typed_refs (bytes \"Fixed in commit:abc1234\") [] ≡ 0"
    if name == "setupx_cpol_refs_custom_ok":
        return "check_typed_refs (bytes \"Resolved (ticket:T-99)\") [ bytes \"ticket\" ] ≡ 0"
    if name == "setupx_cpol_ac_checked_ok":
        return "has_unchecked_ac (bytes \"- [x] step 1\\n- [x] step 2\\n\") ≡ false"
    if name == "setupx_cpol_ac_fence_ok":
        return "has_unchecked_ac (bytes \"## Acceptance Criteria\\n```md\\n- [ ] in code\\n```\\n- [x] done\\n\") ≡ false"
    if name == "setupx_cpol_bypass_all5":
        j = _unpack_bundle_jsonl(text)
        return (
            "eval_close_gates_all true 40 true true true true [ bytes \"commit\", bytes \"pr\" ] "
            "(Some (bytes \"short\")) (bytes \"alice\") [ bytes \"a-1\" ] [ Some (bytes \"alice\") ] "
            f"{listed(j)} ≡ Ok [ [ bytes \"close_reason_min_length\", bytes \"acceptance_criteria_unchecked\", "
            "bytes \"forbid_self_close_after_in_progress\", bytes \"typed_references_required\", "
            "bytes \"forbid_close_with_deferred_dependents\" ] ]"
        )

    return None
