"""Equations checking exit-0 `aftermerge_` goldens against proved core specs (S78)."""

PREFIXES = ("aftermerge_",)
MODULE = "VectorsAfterMerge"
HEAD = """
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Asking use query_list
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.SyncRest use merge_full_answer
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Ok
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes
"""


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    out = unpack(case["out"]).partition(NEXT)[0]
    raw = json.loads(text)

    if words[:2] == ["sync", "--merge"]:
        is_json = "--json" in words
        is_quiet = "-q" in words
        if name == "aftermerge_merge_del_ext_two_fj":
            kept_n, del_n = 0, 2
        elif name == "aftermerge_merge_del_ext_agent_ctx_fj":
            kept_n, del_n = 1, 1
        else:
            kept_n, del_n = 0, 1
        return f"merge_full_answer {str(is_json).lower()} {str(is_quiet).lower()} (bytes \"force-jsonl\") {kept_n} {del_n} [] [] ≡ {listed(out)}"

    if words[:2] == ["query", "list"] and "--json" in words:
        return f"query_list true [] ≡ {listed(out)}"

    jsonl_str = raw.get(".beads/issues.jsonl")
    if not isinstance(jsonl_str, str):
        return None
    jsonl_b = jsonl_str.encode("utf-8")

    if words[:2] == ["ready", "--json"] and name in ("aftermerge_ready_single_tomb_json", "aftermerge_ready_partial_json"):
        return f"ready {database_second(clock_in(arguments))} 0 Order.Hybrid false {listed(jsonl_b)} ≡ Ok {listed(out)}"

    if words[:2] == ["blocked", "--json"] and name == "aftermerge_blocked_partial_json":
        return f"blocked 50 {listed(jsonl_b)} ≡ Ok {listed(out)}"

    if name == "aftermerge_list_single_tomb_nodb_json":
        flt = "record { states = [ bytes \"tombstone\" ]; kinds = []; labels = []; all = false }"
        return f"list 0 ({flt}) {listed(jsonl_b)} ≡ Ok {listed(out)}"

    if name in ("aftermerge_list_single_tomb_json", "aftermerge_list_partial_json", "aftermerge_list_actor_tomb_json"):
        flt = "record { states = []; kinds = []; labels = []; all = false }"
        return f"list 0 ({flt}) {listed(jsonl_b)} ≡ Ok {listed(out)}"

    return None
