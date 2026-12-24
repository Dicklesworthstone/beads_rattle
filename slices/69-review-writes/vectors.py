"""Slice 69-review-writes: AnTT core equations for `revwr_` goldens (S89)."""

PREFIXES = ("revwr_",)
MODULE = "VectorsRevWr"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Close use issues_close
from Rattle.beads_rattle.specs.Create use issue_create, issue_create_sized
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Update use issues_update
from Rattle.beads_rattle.specs.Write use comments_add
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev pub is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_S69_SKIP_ENV = ("@tty", "@HOME=", "@TZ=", "@TOON_DEFAULT_FORMAT=", "@BR_OUTPUT_FORMAT=", "@BR_INHERIT_CONTEXT=")
_S69_SKIP_ARGS = ("--no-auto-flush", "--ephemeral", "--dry-run", "--robot", "--bypass-policy", "--source-repo", "--source-repo-path", "--agent-context", "--due", "--defer")


def _s69_has_db_or_shell_only(arguments, text):
    if any(w.startswith(_S69_SKIP_ENV) for w in arguments):
        return True
    if any(w in _S69_SKIP_ARGS for w in arguments):
        return True
    if "@bundle" in arguments:
        raw = json.loads(text)
        if any(k.startswith(".beads/beads.db") or k == ".beads/last-touched" or k == ".beads/policy.yaml" for k in raw):
            return True
    return False


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] not in (0, 7):
        return None
    if name == "revwr_crt_parent_partial_minlen" and case["exit"] == 0:
        files = json.loads(text)
        jbytes = files[".beads/issues.jsonl"].encode()
        out, _, after_files = unpack(case["out"]).partition(NEXT)
        left_there = {p: c for p, _, c in json.loads(after_files)}
        cid = left_there[".beads/last-touched"].splitlines()[0].encode()
        cfile = left_there[".beads/issues.jsonl"].encode()
        creation = (
            f"(record {{ title = {listed(b'Partial Par')}; kind = None; level = None; status = None;"
            f" texts = []; minutes = None; labels = []; parent = Some {listed(b'1')}; needs = [];"
            f" slug = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')};"
            f" repo = {listed(b'<name>')}; place = {listed(b'<folder>')}; silent = false }})"
        )
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        call = f"issue_create_sized {now} false true {creation} [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 ] {listed(jbytes)} 4 8"
        return f"{call} ≡ Ok (record {{ id = {listed(cid)}; out = {listed(out)}; file = {listed(cfile)} }})"

    if _s69_has_db_or_shell_only(arguments, text):
        return None

    words = [w for w in arguments if not w.startswith("@")]
    if not words:
        return None

    if words[:2] == ["comments", "add"]:
        made = added(arguments, text)
        if made is None or len(made[1]) > LIMIT:
            return None
        answer = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0:
            out, _, files = unpack(case["out"]).partition(NEXT)
            jfile = next(c for p, _, c in json.loads(files) if p == ".beads/issues.jsonl")
            return f"{answer} ≡ Ok (record {{ out = {listed(out)}; file = {listed(jfile.encode())} }})"
        return f"is_refused ({answer}) ≡ true"

    if words[0] in ("update", "close"):
        made = (changed if words[0] == "update" else closed)(arguments, text)
        if made is None or len(made[1]) > LIMIT:
            return None
        answer = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0:
            out, jfile = after(case)
            return f"{answer} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(jfile)} }})"
        return f"is_refused ({answer}) ≡ true"

    if words[0] == "create":
        if "-f" in words or "--file" in words or "--slug" in words and "wisp" in words:
            return None
        made = created(arguments, text)
        if made is None or len(made[1]) > LIMIT:
            return None
        answer = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0:
            out, _, files = unpack(case["out"]).partition(NEXT)
            left_there = {p: c for p, _, c in json.loads(files)}
            cid = left_there[".beads/last-touched"].splitlines()[0].encode()
            jfile = left_there[".beads/issues.jsonl"].encode()
            return f"{answer} ≡ Ok (record {{ id = {listed(cid)}; out = {listed(out)}; file = {listed(jfile)} }})"
        return f"is_refused ({answer}) ≡ true"

    return None
