"""Equations checking representative `revshow_` goldens against proved core specs (S88)."""

PREFIXES = ("revshow_",)
MODULE = "VectorsRevShow"
HEAD = """
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.SaidShow use show_text
from Rattle.beads_rattle.specs.Show use show
from RattleGenerated.Prelude use Ok
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""

_SHOW_JSON_CASES = {
    "revshow_priorities_all_json",
    "revshow_types_all_json",
    "revshow_dates_defer_json",
    "revshow_estimate_all_json",
    "revshow_labels_db_json",
    "revshow_desc_empty_db_json",
    "revshow_sec_ac_only_json",
    "revshow_rollup_all_closed_json",
    "revshow_rollup_cycle_json",
    "revshow_rollup_custom_default_json",
    "revshow_comments_db_json",
    "revshow_id_exact_prefix_of_other",
    "revshow_id_multi_order",
    "revshow_id_duplicate_same",
}

_SHOW_TEXT_CASES = {
    "revshow_priorities_all_text",
    "revshow_types_all_text",
    "revshow_dates_defer_text",
    "revshow_estimate_all_text",
    "revshow_labels_db_text",
    "revshow_desc_empty_db_text",
    "revshow_sec_design_only",
    "revshow_sec_prereq_only",
    "revshow_sec_ac_only",
    "revshow_sec_notes_only",
    "revshow_rollup_all_closed_text",
    "revshow_rollup_cycle_text",
    "revshow_id_multi_text",
}


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    words = [w for w in arguments if not w.startswith("@") and not w.startswith("-")]
    if not words or words[0] != "show":
        return None
    ids = words[1:]
    out = unpack(case["out"]).partition(NEXT)[0]
    if name in _SHOW_JSON_CASES:
        return f"show [] {texts(ids)} {listed(text)} ≡ Ok {listed(out)}"
    if name in _SHOW_TEXT_CASES:
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        return f"show_text {now} 100 {listed(b'unknown')} [] {texts(ids)} {listed(text)} ≡ Ok {listed(out)}"
    return None
