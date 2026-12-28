PREFIXES = ("aslist_",)
MODULE = "VectorsSaidList"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.SaidList use blocked_text, list_csv, list_text, ready_text, search_csv, search_text
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

ORDER_NAME = {"hybrid": "Order.Hybrid", "priority": "Order.Priority", "oldest": "Order.Oldest"}


def equation(name, arguments, text, case, is_agreed_refusal):
    # Skip clap errors, env/tty cases, too-large inputs, and shell-only refusals (TOON, JSON --fields, quiet Ok).
    if case["exit"] == 2 or len(text) > LIMIT:
        return None
    if any(w.startswith("@") and not w.startswith("@clock=") for w in arguments):
        return None
    words = [w for w in arguments if not w.startswith("@")]
    cmd = words[0]
    rest = words[1:]
    # Shell-only refusals or quiet-suppressed Ok answers
    if "--format" in rest and rest[rest.index("--format") + 1] == "toon":
        return None
    if "--json" in rest or "--robot" in rest:
        return None
    if "-q" in rest and case["exit"] == 0:
        return None
    if is_agreed_refusal and name not in ("aslist_blocked_wrap_wide", "aslist_blocked_detailed_wrap_wide", "aslist_search_wide"):
        return None
    if cmd == "list":
        asked = {"--status": [], "--type": [], "--label": []}
        short = {"-s": "--status", "-t": "--type", "-l": "--label", "-a": "--all"}
        limit, every, long_, pretty, tree, fmt, fields = "0", "false", "false", "false", "false", "text", None
        i = 0
        while i < len(rest):
            w = short.get(rest[i], rest[i])
            i += 1
            if w in ("--no-db", "-q", "--wrap", "--stats"):
                continue
            elif w == "--all":
                every = "true"
            elif w == "--long":
                long_ = "true"
            elif w == "--pretty":
                pretty = "true"
            elif w == "--tree":
                tree = "true"
            elif w == "--limit":
                limit = rest[i]; i += 1
            elif w == "--format":
                fmt = rest[i]; i += 1
            elif w == "--fields":
                fields = rest[i].encode(); i += 1
            elif w in asked:
                asked[w].append(rest[i]); i += 1
            else:
                return None
        states, kinds, labels = map(texts, asked.values())
        flt = f"(record {{ states = {states}; kinds = {kinds}; labels = {labels}; all = {every} }})"
        if fmt == "csv":
            call = f"list_csv {limit} {flt} ({maybe(fields)}) {listed(text)}"
        else:
            call = f"list_text {limit} {flt} {long_} {pretty} {tree} {listed(text)}"
    elif cmd == "ready":
        limit, sort, deferred = "0", "Order.Hybrid", "false"
        i = 0
        while i < len(rest):
            w = rest[i]; i += 1
            if w in ("--no-db", "-q", "--wrap", "--stats"):
                continue
            elif w == "--include-deferred":
                deferred = "true"
            elif w == "--limit":
                limit = rest[i]; i += 1
            elif w == "--sort":
                sort = ORDER_NAME[rest[i]]; i += 1
            elif w == "--format":
                i += 1
            else:
                return None
        now = database_second(clock_in(arguments))
        call = f"ready_text {now} {limit} {sort} {deferred} {listed(text)}"
    elif cmd == "blocked":
        limit, detailed, width = "50", "false", "0"  # 0: no title is cut
        i = 0
        while i < len(rest):
            w = rest[i]; i += 1
            if w in ("--no-db", "-q", "--stats"):
                continue
            elif w == "--detailed":
                detailed = "true"
            elif w == "--wrap":
                width = "80"  # of a run without a terminal, as all of these are
            elif w == "--limit":
                limit = rest[i]; i += 1
            elif w == "--format":
                i += 1
            else:
                return None
        call = f"blocked_text {limit} {detailed} {width} {listed(text)}"
    elif cmd == "search":
        limit, over_too, fmt, fields, pos = "50", "false", "text", None, []
        i = 0
        while i < len(rest):
            w = rest[i]; i += 1
            if w in ("--no-db", "-q", "--long", "--pretty", "--tree", "--wrap", "--stats"):
                continue
            elif w in ("--all", "-a"):
                over_too = "true"
            elif w == "--limit":
                limit = rest[i]; i += 1
            elif w == "--format":
                fmt = rest[i]; i += 1
            elif w == "--fields":
                fields = rest[i].encode(); i += 1
            else:
                pos.append(w)
        if len(pos) != 1:
            return None
        if fmt == "csv":
            call = f"search_csv {limit} {over_too} {listed(pos[0].encode())} ({maybe(fields)}) {listed(text)}"
        else:
            call = f"search_text {limit} {over_too} {listed(pos[0].encode())} {listed(text)}"
    else:
        return None
    if case["exit"] == 0 and not is_agreed_refusal:
        return f"{call} ≡ Ok {listed(unpack(case['out']))}"
    return f"is_refused ({call}) ≡ true"
