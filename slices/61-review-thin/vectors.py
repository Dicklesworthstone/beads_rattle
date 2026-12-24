"""Equations for slice 61-review-thin (`revthin_`): checks core specs on `comments list --wrap`
and `audit record --stdin --exit-code` against `br` goldens; remaining shell/TTY/error/DB
branches are verified directly against `br` by `conform` and `dbafter`."""

PREFIXES = ("revthin_",)
MODULE = "VectorsRevThin"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Auditing use audit_record
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Panels use comments_rich
from Rattle.beads_rattle.specs.Show use comments
from Rattle.beads_rattle.specs.Toon use toon
from Rattle.beads_rattle.types use Written
from RattleGenerated.Prelude use Err, Ok, Result
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev revthin_map_ok : {A B : Type 0} → (A → B) → Result A ℕ → Result B ℕ
revthin_map_ok f (Ok x) = Ok (f x)
revthin_map_ok _ (Err n) = Err n

abbrev revthin_toon_written : Result Written ℕ → Result Written ℕ
revthin_toon_written (Ok w) = Ok (record { out = toon w.out; file = w.file })
revthin_toon_written (Err n) = Err n

pub revthin_module_ok : true ≡ true
revthin_module_ok = refl
"""


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    words = [w for w in arguments if not w.startswith("@")]
    at = clock_in(arguments)
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    out_raw = unpack(case["out"])
    out_main, _, files_part = out_raw.partition(NEXT)
    if "@tty" in arguments:
        out_main = out_main.replace(b"\r\n", b"\n")

    # S81.1: `comments list --wrap` on rich terminal (width 80) -> `comments_rich true 80 true`
    if name in ("revthin_cmts_list_wrap_tty", "revthin_cmts_list_wrap_empty_tty"):
        iid = words[2].encode()
        return (
            f"revthin_map_ok (comments_rich true 80 true {now} {listed(iid)}) "
            f"(comments [] {listed(iid)} {listed(text)}) ≡ Ok {listed(out_main)}"
        )

    # S81.9: `audit record --stdin --exit-code ...` -> `audit_record` ignores CLI `--exit-code`
    if words[:2] == ["audit", "record"] and "--stdin" in words and "-q" not in words:
        is_json = "--json" in words
        is_toon = env.get("BR_OUTPUT_FORMAT", "").lower() == "toon"
        raw_stdin = env.get("stdin", "").encode()
        written = next(content for path, _, content in json.loads(files_part) if path == ".beads/interactions.jsonl").encode()
        call = f"audit_record {now} {str(is_json or is_toon).lower()} {listed(b'unknown')} {listed(raw_stdin)} []"
        if is_toon:
            return f"revthin_toon_written ({call}) ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"
        return f"{call} ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"

    return None
