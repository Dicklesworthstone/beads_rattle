"""Equations for the cases of S114 that the core answers from this tracker's file and from the targets that other projects provide.

The shell asks the other projects (`shell/src/providing.rt`). For `dep tree` it hands the core the targets that are met. For `ready`,
`blocked`, `scheduler`, `stats` and `show` it hands over rows in which a met link no longer blocks, so where a target is met those cases
are asked of the running program alone, as is everything that ends before the core is asked."""

PREFIXES = ("extproj_",)
MODULE = "VectorsOtherProjects"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Coordination use coordination_status
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Figures use stats
from Rattle.beads_rattle.specs.Tree use dep_tree_met
from Rattle.beads_rattle.types use links-Direction as Direction, tree-TreeMode as TreeMode
from RattleGenerated.Prelude use None, Ok
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""

# No project provides anything here: none is named, or no link blocks. The other cases of such places have the same file and answer
_NOTHING_MET = ("extproj_place_none_stats", "extproj_related_stats")
_TREES = {"extproj_tree_json": ("Json", "Down", ["external:x:y"]), "extproj_tree_text": ("Text", "Down", ["external:x:y"]),
          "extproj_tree_mermaid": ("Mermaid", "Down", ["external:x:y"]), "extproj_tree_both": ("Text", "Both", ["external:x:y"]),
          "extproj_tree_not_met": ("Json", "Down", []), "extproj_related_tree": ("Text", "Down", [])}


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal:
        return None
    file = bundled(json.loads(text)[".beads/issues.jsonl"])
    out = listed(unpack(case["out"]).partition(NEXT)[0])
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    if name in _NOTHING_MET:
        return f"stats {now} true false false false false {listed(file)} ≡ Ok {out}"
    if name in _TREES:
        mode, direction, met = _TREES[name]
        id_ = arguments[arguments.index("tree") + 1]
        return f"dep_tree_met {texts(met)} TreeMode.{mode} Direction.{direction} 10 {listed(id_.encode())} {listed(file)} ≡ Ok {out}"
    if name in ("extproj_coordination_json", "extproj_coordination_text"):
        is_json = str(name.endswith("json")).lower()
        return f"coordination_status {now} {database_second(clock_in(arguments))} {is_json} 0 2 None None [] {listed(file)} ≡ Ok {out}"
    return None
