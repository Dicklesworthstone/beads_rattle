"""Slice 65-review-filters (`revfilt_`, S85): core spec equations for pure-JSONL filter/sort review cases."""

PREFIXES = ("revfilt_",)
MODULE = "VectorsRevFilt"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Filters use blocked_text, list_text, ready_text, search_csv, search_text
from Rattle.beads_rattle.specs.Sifting use blocked, list, ready, search
from Rattle.beads_rattle.specs.Toon use toon
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev map_ok : (List ℕ → List ℕ) → Result (List ℕ) ℕ → Result (List ℕ) ℕ
map_ok f (Ok out) = Ok (f out)
map_ok _ (Err at) = Err at
"""


def _opt_bytes(value):
    return "None" if value is None else f"Some {listed(value.encode())}"


def _opt_nat(value):
    return "None" if value is None else f"Some {value}"


def _parse_args(raw):
    env, words = {}, []
    for w in raw:
        if w.startswith("@"):
            if "=" in w:
                k, v = w[1:].split("=", 1)
                env[k] = v
            else:
                env[w[1:]] = True
        else:
            words.append(w)
    return env, words


def _split_opt(word):
    if word.startswith("--") and "=" in word:
        k, v = word.split("=", 1)
        return k, v
    return word, None


def _parse_env_fmt(val):
    w = val.strip(WHITE).lower()
    if w in ("text", "plain"):
        return "text"
    if w in ("json", "csv", "toon"):
        return w
    return None


def _env_format(env):
    if "BR_OUTPUT_FORMAT" in env:
        f = _parse_env_fmt(env["BR_OUTPUT_FORMAT"])
        if f is not None:
            return f
    if "TOON_DEFAULT_FORMAT" in env:
        return _parse_env_fmt(env["TOON_DEFAULT_FORMAT"])
    return None


def _resolve_format(cmd, cli_json, robot, quiet, explicit, from_env):
    if cli_json or robot:
        outer = "json"
    elif quiet:
        outer = "quiet"
    elif from_env == "json":
        outer = "json"
    elif from_env == "toon":
        outer = "toon"
    else:
        outer = None
    if outer == "json" or robot:
        resolved = "json"
    elif explicit is not None:
        resolved = explicit
    elif outer == "toon":
        resolved = "toon"
    elif outer == "quiet":
        resolved = "text"
    else:
        resolved = from_env or "text"
    if cmd in ("ready", "blocked") and resolved == "csv":
        return "text"
    return resolved


def _resolve_actor(actor, env):
    if actor is not None:
        layer = actor.strip(WHITE) or None
    elif "BD_ACTOR" in env:
        layer = env["BD_ACTOR"].strip(WHITE) or None
    else:
        layer = None
    if layer is not None:
        return layer
    return env.get("USER", "").strip(WHITE) or "unknown"


def _byte_amount(val):
    if val.startswith("-"):
        val = val[1:]
    elif val.startswith("+"):
        val = val[1:]
    return int(val)


def equation(name, arguments, text, case, is_agreed_refusal):
    # Shell-only cases: clap errors, bundles (policy/config/db/inferred prefix), TTY, COLUMNS, and large 55-issue fixtures.
    if (
        case["exit"] == 2
        or "@bundle" in arguments
        or "@tty" in arguments
        or len(text) > 3500
        or any(a.startswith("@COLUMNS=") for a in arguments)
    ):
        return None
    env, words = _parse_args(arguments)
    cmd = words[0]
    rest = words[1:]
    cli_json = False
    robot = False
    explicit = None
    quiet = False
    actor = None
    show_stats = False
    long_ = False
    pretty = False
    tree = False
    detailed = False
    wrap = False
    i = 0
    if cmd in ("list", "search"):
        states, kinds, ids, labels, label_any, exclude_labels, priorities = [], [], [], [], [], [], []
        assignee = None
        unassigned = False
        pmin = None
        pmax = None
        title_c = None
        desc_c = None
        notes_c = None
        all_flag = False
        limit = 0 if cmd == "list" else 50
        offset = 0
        sort = None
        reverse = False
        deferred = False
        overdue = False
        fields = None
        pos = []
        while i < len(rest):
            k, v = _split_opt(rest[i])
            i += 1
            if k == "--json":
                cli_json = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--stats":
                show_stats = True
            elif k == "--long":
                long_ = True
            elif k == "--pretty":
                pretty = True
            elif k == "--tree":
                tree = True
            elif k == "--wrap":
                wrap = True
            elif k == "--format":
                explicit = v if v is not None else rest[i]
                if v is None:
                    i += 1
            elif k in ("-s", "--status"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                states.append(val)
            elif k in ("-t", "--type"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                kinds.append(val)
            elif k == "--assignee":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                assignee = val
            elif k == "--unassigned":
                unassigned = True
            elif k == "--id":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                ids.append(val)
            elif k in ("-l", "--label"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                labels.append(val)
            elif k == "--label-any":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                label_any.append(val)
            elif k == "--exclude-label":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                exclude_labels.append(val)
            elif k in ("-p", "--priority"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                priorities.append(val)
            elif k == "--priority-min":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                pmin = _byte_amount(val)
            elif k == "--priority-max":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                pmax = _byte_amount(val)
            elif k == "--title-contains":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                title_c = val
            elif k == "--desc-contains":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                desc_c = val
            elif k == "--notes-contains":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                notes_c = val
            elif k in ("-a", "--all"):
                all_flag = True
            elif k == "--limit":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                limit = int(val)
            elif k == "--offset":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                offset = int(val)
            elif k == "--sort":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                sort = val
            elif k in ("-r", "--reverse"):
                reverse = True
            elif k == "--deferred":
                deferred = True
            elif k == "--overdue":
                overdue = True
            elif k == "--fields":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                fields = val
            else:
                pos.append(k)
        eff = _resolve_format(cmd, cli_json, robot, quiet, explicit, _env_format(env))
        is_struct = eff in ("json", "toon")
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        q = (
            f"(record {{ states = {texts(states)}; kinds = {texts(kinds)}; assignee = {_opt_bytes(assignee)}; "
            f"unassigned = {str(unassigned).lower()}; ids = {texts(ids)}; labels = {texts(labels)}; "
            f"label_any = {texts(label_any)}; exclude_labels = {texts(exclude_labels)}; "
            f"priorities = {texts(priorities)}; priority_min = {_opt_nat(pmin)}; priority_max = {_opt_nat(pmax)}; "
            f"title_contains = {_opt_bytes(title_c)}; desc_contains = {_opt_bytes(desc_c)}; "
            f"notes_contains = {_opt_bytes(notes_c)}; all = {str(all_flag).lower()}; limit = {limit}; "
            f"offset = {offset}; sort = {_opt_bytes(sort)}; reverse = {str(reverse).lower()}; "
            f"deferred = {str(deferred).lower()}; overdue = {str(overdue).lower()}; "
            f"fields = {_opt_bytes(fields)}; json = {str(is_struct).lower()} }})"
        )
        if cmd == "list":
            if eff == "json":
                asked = f"list {now} {q} {listed(text)}"
            elif eff == "toon":
                enc = "toon_list" if (fields is None and not show_stats) else "toon"
                asked = f"map_ok {enc} (list {now} {q} {listed(text)})"
            elif eff == "csv":
                asked = f"list_csv {now} {q} {listed(text)}"
            else:
                asked = f"list_text {now} {q} {str(long_).lower()} {str(pretty).lower()} {str(tree).lower()} {listed(text)}"
        else:
            if eff == "json":
                asked = f"search {now} {q} {listed(pos[0].encode())} {listed(text)}"
            elif eff == "toon":
                asked = f"map_ok toon (search {now} {q} {listed(pos[0].encode())} {listed(text)})"
            elif eff == "csv":
                asked = f"search_csv {now} {q} {listed(pos[0].encode())} {listed(text)}"
            else:
                asked = f"search_text {now} {q} {listed(pos[0].encode())} {listed(text)}"
    elif cmd == "ready":
        limit = 0
        order = "Hybrid"
        deferred_too = False
        assignee = None
        unassigned = False
        labels, label_any, exclude_labels, kinds, priorities = [], [], [], [], []
        parent = None
        recursive = False
        brief = False
        while i < len(rest):
            k, v = _split_opt(rest[i])
            i += 1
            if k == "--json":
                cli_json = True
            elif k == "--robot":
                robot = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--stats":
                show_stats = True
            elif k == "--format":
                explicit = v if v is not None else rest[i]
                if v is None:
                    i += 1
            elif k == "--actor":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                actor = val
            elif k == "--limit":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                limit = int(val)
            elif k == "--sort":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                order = val.capitalize()
            elif k == "--include-deferred":
                deferred_too = True
            elif k == "--assignee":
                if v is not None:
                    assignee = v
                elif i < len(rest) and (rest[i] == "-" or not rest[i].startswith("-")):
                    assignee = rest[i]
                    i += 1
                else:
                    assignee = ""
            elif k == "--unassigned":
                unassigned = True
            elif k in ("-l", "--label"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                labels.append(val)
            elif k == "--label-any":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                label_any.append(val)
            elif k == "--exclude-label":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                exclude_labels.append(val)
            elif k in ("-t", "--type"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                kinds.append(val)
            elif k in ("-p", "--priority"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                priorities.append(val)
            elif k == "--parent":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                parent = val
            elif k in ("-r", "--recursive"):
                recursive = True
            elif k == "--epic":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                parent = val
                recursive = True
            elif k == "--brief":
                brief = True
        eff = _resolve_format(cmd, cli_json, robot, quiet, explicit, _env_format(env))
        if assignee == "":
            assignee = _resolve_actor(actor, env)
        now = database_second(clock_in(arguments))
        q = (
            f"(record {{ limit = {limit}; order = Order.{order}; deferred_too = {str(deferred_too).lower()}; "
            f"assignee = {_opt_bytes(assignee)}; unassigned = {str(unassigned).lower()}; "
            f"labels = {texts(labels)}; label_any = {texts(label_any)}; "
            f"exclude_labels = {texts(exclude_labels)}; kinds = {texts(kinds)}; "
            f"priorities = {texts(priorities)}; parent = {_opt_bytes(parent)}; "
            f"recursive = {str(recursive).lower()}; brief = {str(brief).lower()} }})"
        )
        if eff == "json":
            asked = f"ready {now} {q} {listed(text)}"
        elif eff == "toon":
            asked = f"map_ok toon (ready {now} {q} {listed(text)})"
        else:
            asked = f"ready_text {now} {q} {listed(text)}"
    elif cmd == "blocked":
        limit = 50
        kinds, priorities, labels = [], [], []
        while i < len(rest):
            k, v = _split_opt(rest[i])
            i += 1
            if k == "--json":
                cli_json = True
            elif k == "--robot":
                robot = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--stats":
                show_stats = True
            elif k == "--detailed":
                detailed = True
            elif k == "--wrap":
                wrap = True
            elif k == "--format":
                explicit = v if v is not None else rest[i]
                if v is None:
                    i += 1
            elif k == "--limit":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                limit = int(val)
            elif k in ("-t", "--type"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                kinds.append(val)
            elif k in ("-p", "--priority"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                priorities.append(val)
            elif k in ("-l", "--label"):
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                labels.append(val)
        eff = _resolve_format(cmd, cli_json, robot, quiet, explicit, _env_format(env))
        is_struct = eff in ("json", "toon")
        q = (
            f"(record {{ limit = {limit}; kinds = {texts(kinds)}; priorities = {texts(priorities)}; "
            f"labels = {texts(labels)}; json = {str(is_struct).lower()} }})"
        )
        if eff == "json":
            asked = f"blocked {q} {listed(text)}"
        elif eff == "toon":
            asked = f"map_ok toon (blocked {q} {listed(text)})"
        else:
            width = 80 if wrap else 0  # a run without a terminal; 0: no title is cut
            asked = f"blocked_text {q} {str(detailed).lower()} {width} {listed(text)}"
    else:
        return None

    if is_agreed_refusal or case["exit"] != 0:
        return f"is_refused ({asked}) ≡ true"
    if quiet and eff in ("text", "csv"):
        return f"is_refused ({asked}) ≡ false"
    return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
