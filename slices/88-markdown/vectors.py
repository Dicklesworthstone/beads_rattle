"""Equations for the cases of S108 that the core draws: the descriptions without a mark of Markdown, whose lines `wrap_cuts` breaks.

The shell reads and draws Markdown (`shell/src/markdown.rt`, `MdEmitter`), so the other cases are asked of the running program alone."""

PREFIXES = ("mdtext_",)
MODULE = "VectorsMarkdown"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Panels use show_rich
from Rattle.beads_rattle.specs.SaidShow use show_text
from Rattle.beads_rattle.specs.Show use show
from RattleGenerated.Prelude use Err, Ok, Result
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev map_ok : {A B : Type 0} → (A → B) → Result A ℕ → Result B ℕ
map_ok f (Ok x) = Ok (f x)
map_ok _ (Err n) = Err n
"""

_PLAIN = ("mdtext_wrap_two_spaces", "mdtext_wrap_full_lines", "mdtext_wrap_wide", "mdtext_wrap_wide_spaces", "mdtext_cut_wide",
          "mdtext_plain_not_wrapped")


def equation(name, arguments, text, case, is_agreed_refusal):
    out = unpack(case["out"]).partition(NEXT)[0]
    if name in _PLAIN:
        wrap = "false" if "--no-wrap" in arguments else "true"
        # A terminal makes CR LF of each line's end
        return f"map_ok (show_rich true 80 {wrap}) (show [] {texts(['a-1'])} {listed(text)}) ≡ Ok {listed(out.replace(bytes([13, 10]), bytes([10])))}"
    if name == "mdtext_piped":
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        return f"show_text {now} 100 {listed(b'unknown')} [] {texts(['a-1'])} {listed(text)} ≡ Ok {listed(out)}"
    return None
