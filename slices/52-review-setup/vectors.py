PREFIXES = ("review_",)
MODULE = "VectorsReviewSetup"
HEAD = """
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.SetupMore use
    check_typed_refs, collect_inherited, has_unchecked_ac, is_int_128_rejected,
    list_csv_with_statuses, list_text_with_statuses, optimal_hash_len, parse_prob_p12,
    pretty_json_or_raw, ready_text_with_statuses, show_no_db, show_no_db_text,
    utf8_char_count, validate_default_type, yaml_plain_scalar, yaml_unescape_double
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Some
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
    if case["exit"] == 2 or is_agreed_refusal:
        return None
    out = unpack(case["out"]).partition(NEXT)[0]
    words = [w for w in arguments if not w.startswith("@")]
    if not words:
        return None

    # Group 1: YAML 1.2 scalars, integer widths, floats, escapes
    if name == "review_yaml_neg_int64_min_ok":
        return 'is_int_128_rejected (bytes "-9223372036854775808") ≡ false'
    if name == "review_yaml_neg_int65_fail":
        return 'is_int_128_rejected (bytes "-9223372036854775809") ≡ true'
    if name == "review_yaml_neg_int128_min_fail":
        return 'is_int_128_rejected (bytes "-170141183460469231731687303715884105728") ≡ true'
    if name == "review_yaml_neg_int129_ok":
        return 'is_int_128_rejected (bytes "-170141183460469231731687303715884105729") ≡ false'
    if name == "review_yaml_hex_int64_max_ok":
        return 'is_int_128_rejected (bytes "0xffffffffffffffff") ≡ false'
    if name == "review_yaml_hex_int65_fail":
        return 'is_int_128_rejected (bytes "0x10000000000000000") ≡ true'
    if name == "review_yaml_oct_int65_fail":
        return 'is_int_128_rejected (bytes "0o2000000000000000000000") ≡ true'
    if name == "review_yaml_bin_int65_fail":
        return 'is_int_128_rejected (bytes "0b10000000000000000000000000000000000000000000000000000000000000000") ≡ true'
    if name == "review_yaml_leading_zero_str":
        return 'yaml_plain_scalar (bytes "010") ≡ Some (bytes "010")'
    if name == "review_yaml_sci_pos":
        return 'yaml_plain_scalar (bytes "1e2") ≡ Some (bytes "100.0")'
    if name == "review_yaml_sci_neg_actor":
        return 'yaml_plain_scalar (bytes "1e-2") ≡ Some (bytes "0.01")'
    if name == "review_yaml_sci_neg_prob":
        return 'parse_prob_p12 (bytes "1e-2") ≡ Some 10000000000'
    if name == "review_yaml_float_trailing_zero":
        return 'yaml_plain_scalar (bytes "1.00") ≡ Some (bytes "1.0")'
    if name == "review_yaml_double_esc_big_u":
        return 'yaml_unescape_double (bytes "a\\\\U00000042c") ≡ Some (bytes "aBc")'

    # Group 2: default_type UTF-8 & hash length edge bounds
    if name == "review_cfg_type_nonascii_fail":
        return f"validate_default_type {listed('café'.encode('utf-8'))} ≡ Some {listed('café'.encode('utf-8'))}"
    if name == "review_cfg_type_50_ok":
        return f"validate_default_type {listed(b't' * 50)} ≡ Some {listed(b't' * 50)}"
    if name == "review_cfg_type_51_fail":
        return f"validate_default_type {listed(b't' * 51)} ≡ None"
    if name == "review_cfg_hash_prob_zero":
        return "optimal_hash_len 1 3 8 0 ≡ 8"
    if name == "review_cfg_hash_prob_over_one":
        return "optimal_hash_len 31 3 8 1000000000001 ≡ 3"
    if name == "review_cfg_hash_min_gt_max":
        return "optimal_hash_len 1 6 4 250000000000 ≡ 4"

    # Group 4: show --no-db external dep placeholder & inherited_context pretty JSON
    if name == "review_nodb_ext_dep_json" and case["exit"] == 0:
        return f'show_no_db [ bytes "a-1" ] {listed(text)} ≡ Ok {listed(out)}'
    if name == "review_nodb_ext_dep_text" and case["exit"] == 0:
        at = clock_in(arguments)
        clock = f"or_no_date (date {listed(shown_at(at))})"
        return f'show_no_db_text ({clock}) 100 (bytes "unknown") [ bytes "a-1" ] {listed(text)} ≡ Ok {listed(out)}'
    if name == "review_nodb_missing_id_fail":
        return f'show_no_db [ bytes "a-999" ] {listed(text)} ≡ Err 0'
    if name == "review_inh_json_pretty_text":
        raw = b'{"goal":"ship","step":1}'
        pretty = b'{\n  "goal": "ship",\n  "step": 1\n}'
        return f"pretty_json_or_raw {listed(raw)} ≡ {listed(pretty)}"
    if name == "review_inh_root_non_epic_json":
        j = _unpack_bundle_jsonl(text)
        return (
            f'collect_inherited (bytes "c-1") {listed(j)} ≡ Ok ['
            ' record { source_id = bytes "r-1"; source_role = bytes "root"; source_title = bytes "Root Task"; content = bytes "Root rules" },'
            ' record { source_id = bytes "p-1"; source_role = bytes "parent"; source_title = bytes "Parent Task"; content = bytes "Parent rules" }'
            " ]"
        )
    if name == "review_inh_mid_epic_over_root_task":
        j = _unpack_bundle_jsonl(text)
        return (
            f'collect_inherited (bytes "c-1") {listed(j)} ≡ Ok ['
            ' record { source_id = bytes "e-1"; source_role = bytes "epic"; source_title = bytes "Mid Epic"; content = bytes "Mid epic rules" },'
            ' record { source_id = bytes "p-1"; source_role = bytes "parent"; source_title = bytes "Parent Task"; content = bytes "Parent rules" }'
            " ]"
        )

    # Group 5: custom workflow statuses in list text/csv & close_policy gates
    if name == "review_pol_ready_text_empty_custom" and case["exit"] == 0:
        j = _unpack_bundle_jsonl(text)
        at = clock_in(arguments)
        return f'ready_text_with_statuses {database_second(at)} 0 Order.Hybrid false [ bytes "rework" ] {listed(j)} ≡ Ok {listed(out)}'
    if name == "review_pol_list_text_empty_custom" and case["exit"] == 0:
        j = _unpack_bundle_jsonl(text)
        flt = 'record { states = [ bytes "rework" ]; kinds = []; labels = []; all = false }'
        return f'list_text_with_statuses 0 ({flt}) false false false [ bytes "open", bytes "rework" ] {listed(j)} ≡ Ok {listed(out)}'
    if name == "review_pol_list_csv_empty_custom" and case["exit"] == 0:
        j = _unpack_bundle_jsonl(text)
        flt = 'record { states = [ bytes "rework" ]; kinds = []; labels = []; all = false }'
        return f'list_csv_with_statuses 0 ({flt}) None [ bytes "open", bytes "rework" ] {listed(j)} ≡ Ok {listed(out)}'
    if name == "review_cpol_reason_utf8_exact_ok":
        return f"utf8_char_count 0 {listed('éééé'.encode('utf-8'))} ≡ 4"
    if name == "review_cpol_ac_desc_other_heading_ok":
        return 'has_unchecked_ac (bytes "# Overview\\n- [ ] not ac\\n") ≡ false'
    if name == "review_cpol_ac_tilde_fence_ok":
        return 'has_unchecked_ac (bytes "~~~\\n- [ ] fenced\\n~~~\\n- [x] real\\n") ≡ false'
    if name == "review_cpol_ac_empty_brackets_ok":
        return 'has_unchecked_ac (bytes "- [] not a checkbox\\n") ≡ false'
    if name == "review_cpol_refs_1char_kind_fail":
        return 'check_typed_refs (bytes "a:123") [] ≡ 1'
    if name == "review_cpol_refs_upper_kind_fail":
        return 'check_typed_refs (bytes "COMMIT:abc") [] ≡ 1'
    if name == "review_cpol_refs_prefixed_kind_fail":
        return 'check_typed_refs (bytes "x-commit:abc") [ bytes "commit" ] ≡ 2'

    return None
