PREFIXES = ("figure_",)
MODULE = "VectorsFigures"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Counting use count, stale
from Rattle.beads_rattle.specs.Figures use stats
from Rattle.beads_rattle.types use counting-GroupBy as GroupBy
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_DAYS_TO_1970 = 865565


def _date_term(at_ns):
    secs, nanos = divmod(at_ns, 10**9)
    return f"(record {{ at = {_DAYS_TO_1970 * 86400 + secs}; nanos = {nanos}; shown = [] }})"


def _env_format(env):
    for var in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        if var in env:
            val = env[var].strip().lower()
            if val in ("text", "plain", "csv"):
                return "text"
            if val in ("json", "toon"):
                return val
    return None


def _split_eq(args):
    out = []
    for word in args:
        if word.startswith("--") and "=" in word:
            k, _, v = word.partition("=")
            out.extend([k, v])
        else:
            out.append(word)
    return out


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or len(text) > LIMIT:
        return None
    if "@bundle" in arguments or "@tty" in arguments:
        return None
    env = {}
    words = []
    for arg in arguments:
        if arg.startswith("@clock="):
            continue
        if arg.startswith("@") and "=" in arg:
            k, _, v = arg[1:].partition("=")
            env[k] = v
            continue
        if arg.startswith("@"):
            return None
        words.append(arg)
    words = _split_eq(words)
    cmd = words[0]
    rest = words[1:]
    now_term = _date_term(clock_in(arguments))
    quiet = "-q" in rest or "--quiet" in rest
    flag_json = "--json" in rest
    if cmd in ("stats", "status"):
        robot = "--robot" in rest
        fmt = None
        i = 0
        while i < len(rest):
            if rest[i] == "--format" and i + 1 < len(rest):
                fmt = rest[i + 1]
                i += 2
            else:
                i += 1
        if flag_json or robot or fmt == "json":
            is_json = True
        elif fmt == "toon":
            return None
        elif fmt == "text":
            if quiet:
                return None
            is_json = False
        elif quiet:
            return None
        else:
            ef = _env_format(env)
            if ef == "toon":
                return None
            is_json = ef == "json"
        by_type = str("--by-type" in rest).lower()
        by_priority = str("--by-priority" in rest).lower()
        by_assignee = str("--by-assignee" in rest).lower()
        by_label = str("--by-label" in rest).lower()
        asked = f"stats {now_term} {str(is_json).lower()} {by_type} {by_priority} {by_assignee} {by_label} {listed(text)}"
    elif cmd == "count":
        if flag_json:
            is_json = True
        elif quiet:
            return None
        else:
            ef = _env_format(env)
            if ef == "toon":
                return None
            is_json = ef == "json"
        by_list = []
        states, kinds, levels, exclude = [], [], [], []
        assignee, title_contains = None, None
        unassigned = include_closed = include_templates = False
        i = 0
        while i < len(rest):
            w = rest[i]
            if w == "--by" and i + 1 < len(rest):
                by_list.append(rest[i + 1])
                i += 2
            elif w in ("--by-status", "--by-priority", "--by-type", "--by-assignee", "--by-label"):
                by_list.append(w[5:])
                i += 1
            elif w == "--status" and i + 1 < len(rest):
                states.append(rest[i + 1])
                i += 2
            elif w == "--type" and i + 1 < len(rest):
                kinds.append(rest[i + 1])
                i += 2
            elif w == "--priority" and i + 1 < len(rest):
                levels.append(rest[i + 1])
                i += 2
            elif w == "--assignee" and i + 1 < len(rest):
                assignee = rest[i + 1].encode()
                i += 2
            elif w == "--title-contains" and i + 1 < len(rest):
                title_contains = rest[i + 1].encode()
                i += 2
            elif w == "--exclude-label" and i + 1 < len(rest):
                exclude.append(rest[i + 1])
                i += 2
            elif w == "--unassigned":
                unassigned = True
                i += 1
            elif w == "--include-closed":
                include_closed = True
                i += 1
            elif w == "--include-templates":
                include_templates = True
                i += 1
            else:
                i += 1
        by_map = {"status": "GroupBy.Status", "priority": "GroupBy.Priority", "type": "GroupBy.Kind",
                  "assignee": "GroupBy.Assignee", "label": "GroupBy.Label"}
        if len(by_list) == 0:
            by_term = "GroupBy.Plain"
        elif len(by_list) > 1:
            by_term = "GroupBy.Conflict"
        else:
            by_term = by_map[by_list[0]]
        opt_a = "None" if assignee is None else f"(Some {listed(assignee)})"
        opt_t = "None" if title_contains is None else f"(Some {listed(title_contains)})"
        ask_rec = (
            f"(record {{ json = {str(is_json).lower()}; by = {by_term}; states = {texts(states)}; "
            f"kinds = {texts(kinds)}; levels = {texts(levels)}; assignee = {opt_a}; "
            f"unassigned = {str(unassigned).lower()}; include_closed = {str(include_closed).lower()}; "
            f"include_templates = {str(include_templates).lower()}; title_contains = {opt_t}; "
            f"exclude_labels = {texts(exclude)} }})"
        )
        asked = f"count {ask_rec} {listed(text)}"
    elif cmd == "stale":
        if flag_json:
            is_json = True
        elif quiet:
            return None
        else:
            ef = _env_format(env)
            if ef == "toon":
                return None
            is_json = ef == "json"
        days = 30
        neg = False
        states = []
        i = 0
        while i < len(rest):
            w = rest[i]
            if w == "--days" and i + 1 < len(rest):
                raw = rest[i + 1]
                if raw.startswith("-"):
                    d = int(raw[1:])
                    days = d
                    neg = d != 0
                elif raw.startswith("+"):
                    days = int(raw[1:])
                    neg = False
                else:
                    days = int(raw)
                    neg = False
                i += 2
            elif w == "--status" and i + 1 < len(rest):
                states.append(rest[i + 1])
                i += 2
            else:
                i += 1
        asked = f"stale {now_term} {str(is_json).lower()} {days} {str(neg).lower()} {texts(states)} {listed(text)}"
    else:
        return None
    return f"{asked} ≡ Ok {listed(unpack(case['out']))}" if case["exit"] == 0 else f"is_refused ({asked}) ≡ true"
