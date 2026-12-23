PREFIXES = ("tally_",)
MODULE = "VectorsTally"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Tally use list_all
from RattleGenerated.Prelude use Err, Ok, Result
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def equation(name, arguments, text, case, is_agreed_refusal):
    # What the line reader and the shell decide alone: wrong use, another format, and -q
    if case["exit"] == 2 or is_agreed_refusal or arguments[0].startswith("@") or ("-q" in arguments and "--json" not in arguments):
        return None
    asked = f"list_all {str('--json' in arguments).lower()} {listed(text)}"
    return f"{asked} ≡ Ok {listed(unpack(case['out']))}" if case["exit"] == 0 else f"is_refused ({asked}) ≡ true"
