"""Equations for slice 27-edge-num (round 2) in VectorsEdgeNum.antt."""

PREFIXES = ("edgenm_",)
MODULE = "VectorsEdgeNum"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use ready
from Rattle.beads_rattle.specs.Changing use flexible_date
from Rattle.beads_rattle.specs.Close use issues_close
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Dep use dep_add
from Rattle.beads_rattle.specs.Later use defer_issues, parse_until
from Rattle.beads_rattle.specs.Lint use changelog, parse_since
from Rattle.beads_rattle.specs.Reopen use issues_reopen
from Rattle.beads_rattle.specs.SaidShow use comments_plain, show_text
from Rattle.beads_rattle.specs.Show use show
from Rattle.beads_rattle.specs.Update use issues_update
from Rattle.beads_rattle.specs.Write use comments_add
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_EDGENM_UPDATE_OPTS = {
    **CHANGES,
    "--due": "due_at",
    "--defer": "defer_until",
    "--parent": "parent",
    "--agent-context": "agent_context",
}

# Direct DISC-068 equations for short/signed calendar dates when is_utc = false.
_NOW_TERM = f"(or_no_date (date {listed(shown_at(NOW * 10**9))}))"
lines.extend([
    f"pub edgenm_disc068_short_due : flexible_date {_NOW_TERM} false {listed(b'+2027-01-05')} ≡ None\n"
    "edgenm_disc068_short_due = refl\n",
    f"pub edgenm_disc068_short_until : parse_until {_NOW_TERM} false {listed(b'99-1-5')} ≡ None\n"
    "edgenm_disc068_short_until = refl\n",
    f"pub edgenm_disc068_short_since : parse_since {_NOW_TERM} false {listed(b'2026-1-5')} ≡ None\n"
    "edgenm_disc068_short_since = refl\n",
])


def _edgenm_split(arguments):
    i = 0
    while i < len(arguments) and arguments[i].startswith("@"):
        i += 1
    return arguments[:i], arguments[i:]


def _edgenm_now(arguments):
    return f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"


def _edgenm_touched(case):
    _, _, tail = unpack(case["out"]).partition(NEXT)
    left = {p: c for p, _, c in json.loads(tail)}
    lt = left.get(".beads/last-touched", "")
    return (lt.splitlines() or [""])[0].encode()


def _edgenm_update(arguments, text, case, is_agreed_refusal):
    directives, cli_words = _edgenm_split(arguments)
    if "@bundle" in directives or len(text) > LIMIT:
        return None
    words = cli_words[1:]
    ids, given, flags = [], {}, set()
    while words:
        word = words.pop(0)
        opt_name, eq, val = word.partition("=")
        if not word.startswith("-"):
            ids.append(word)
        elif word in ("--json", "--no-db", "--claim", "--force"):
            flags.add(word)
        elif opt_name in _EDGENM_UPDATE_OPTS:
            given[_EDGENM_UPDATE_OPTS[opt_name]] = (val if eq else words.pop(0)).encode()
        else:
            return None
    if not ids:
        return None
    if "agent_context" in given and given["agent_context"].startswith(b"@"):
        return None
    status, level, comment, unchanged = (maybe(given.pop(k, None)) for k in ("status", "level", "comment", "unchanged"))
    named = ", ".join(
        f"record {{ key = {listed(k.encode())}; text = {listed(v)} }}" for k, v in given.items()
    )
    change = (
        f"(record {{ texts = {'[ ' + named + ' ]' if named else '[]'}; status = {status}; level = {level};"
        f" comment = {comment}; unchanged = {unchanged}; added = []; ticked = []; unticked = []; more = [];"
        f" labels_in = []; labels_out = []; labels_set = None;"
        f" claim = {str('--claim' in flags).lower()}; force = {str('--force' in flags).lower()};"
        f" actor = {listed(b'unknown')} }})"
    )
    asked = (
        f"issues_update {_edgenm_now(arguments)} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()}"
        f" {change} {texts(ids)} {listed(text)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _edgenm_defer(arguments, text, case, is_agreed_refusal):
    directives, cli_words = _edgenm_split(arguments)
    if "@bundle" in directives or len(text) > LIMIT:
        return None
    words = cli_words[1:]
    ids, until, comment, is_json, no_db = [], None, None, False, False
    while words:
        w = words.pop(0)
        k, eq, v = w.partition("=")
        if w == "--json":
            is_json = True
        elif w == "--no-db":
            no_db = True
        elif k == "--until":
            until = (v if eq else words.pop(0)).encode()
        elif k == "--transition-comment":
            comment = (v if eq else words.pop(0)).encode()
        elif not w.startswith("-"):
            ids.append(w)
        else:
            return None
    asked = (
        f"defer_issues {_edgenm_now(arguments)} {str(no_db).lower()} {str(is_json).lower()} true"
        f" {listed(b'unknown')} ({maybe(until)}) ({maybe(comment)}) {texts(ids)} {listed(text)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        return f"{asked} ≡ Ok (record {{ id = {listed(_edgenm_touched(case))}; out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _edgenm_changelog(arguments, text, case, is_agreed_refusal):
    directives, cli_words = _edgenm_split(arguments)
    if "@bundle" in directives or len(text) > LIMIT:
        return None
    words = cli_words[1:]
    since, is_json, quiet = None, False, False
    while words:
        w = words.pop(0)
        k, eq, v = w.partition("=")
        if w == "--json":
            is_json = True
        elif w in ("-q", "--quiet"):
            quiet = True
        elif k == "--since":
            since = (v if eq else words.pop(0)).encode()
        else:
            return None
    asked = f"changelog {_edgenm_now(arguments)} true {str(is_json).lower()} {str(quiet).lower()} ({maybe(since)}) {listed(text)}"
    if case["exit"] == 0 and not is_agreed_refusal:
        return f"{asked} ≡ Ok {listed(unpack(case['out']).partition(NEXT)[0])}"
    return f"is_refused ({asked}) ≡ true"


def equation(name, arguments, text, case, is_agreed_refusal):
    directives, words = _edgenm_split(arguments)
    if case["exit"] == 2 or "@bundle" in directives or len(text) > LIMIT or not words:
        return None
    cmd = words[0]
    if cmd == "ready":
        asked = f"ready {database_second(clock_in(arguments))} 0 Order.Hybrid false {listed(text)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "show":
        is_json = "--json" in words
        ids = [w for w in words[1:] if not w.startswith("-")]
        if is_json:
            asked = f"show [] {texts(ids)} {listed(text)}"
        else:
            asked = f"show_text {_edgenm_now(arguments)} 100 {listed(b'unknown')} [] {texts(ids)} {listed(text)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "comments":
        if len(words) >= 2 and words[1] == "add":
            made = added(arguments, text)
            if made is None:
                return None
            asked = f"{made[0]} {listed(made[1])}"
            if case["exit"] == 0 and not is_agreed_refusal:
                out, _, files = unpack(case["out"]).partition(NEXT)
                file = next(c for p, _, c in json.loads(files) if p == ".beads/issues.jsonl")
                return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {listed(file.encode())} }})"
            return f"is_refused ({asked}) ≡ true"
        ids = [w for w in words[1:] if not w.startswith("-")]
        asked = f"comments_plain [] {listed(ids[0].encode())} {listed(text)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "dep":
        made = linked(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0 and not is_agreed_refusal:
            out, file = after(case)
            return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "update":
        return _edgenm_update(arguments, text, case, is_agreed_refusal)
    if cmd == "defer":
        return _edgenm_defer(arguments, text, case, is_agreed_refusal)
    if cmd == "close":
        made = closed(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0 and not is_agreed_refusal:
            out, file = after(case)
            return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "reopen":
        made = reopened(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] == 0 and not is_agreed_refusal:
            out, file = after(case)
            return f"{asked} ≡ Ok (record {{ id = {listed(_edgenm_touched(case))}; out = {listed(out)}; file = {maybe(file)} }})"
        return f"is_refused ({asked}) ≡ true"
    if cmd == "changelog":
        return _edgenm_changelog(arguments, text, case, is_agreed_refusal)
    return None
