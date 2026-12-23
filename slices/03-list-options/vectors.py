PREFIXES = ("sifted_",)
MODULE = "VectorsSifting"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Sifting use blocked, list, ready, search
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def _opt_bytes(value):
    return "None" if value is None else f"Some {listed(value.encode())}"


def _opt_nat(value):
    return "None" if value is None else f"Some {value}"


def _parse_args(raw):
    """Split a case's arguments into env overrides, command, options list, and positional words."""
    env = {}
    words = []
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


def _resolve_actor(actor, env):
    # Matches shell/src/write.rt: layer_actor then actor_of (for non-@bundle cases).
    if actor is not None:
        layer = actor.strip(WHITE) or None
    elif "BD_ACTOR" in env:
        layer = env["BD_ACTOR"].strip(WHITE) or None
    else:
        layer = None
    if layer is not None:
        return layer
    user = env.get("USER", "").strip(WHITE)
    return user or "unknown"


def equation(name, arguments, text, case, is_agreed_refusal):
    # Shell-only cases: @bundle (config.yaml / database) and clap wrong use (exit 2).
    if case["exit"] == 2 or "@bundle" in arguments:
        return None
    env, words = _parse_args(arguments)
    cmd = words[0]
    rest = words[1:]
    # Format and quiet flags
    is_json = False
    robot = False
    fmt = "text"
    quiet = False
    actor = None
    i = 0
    # Parse command-specific options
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
                is_json = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--format":
                fmt = v if v is not None else rest[i]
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
                pmin = int(val)
            elif k == "--priority-max":
                val = v if v is not None else rest[i]
                if v is None:
                    i += 1
                pmax = int(val)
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
        is_json = is_json or fmt == "json"
        is_silent = (not is_json) and quiet and fmt in ("text", "csv")
        if not is_json and not is_silent:
            return None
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
            f"fields = {_opt_bytes(fields)}; json = {str(is_json).lower()} }})"
        )
        if cmd == "list":
            asked = f"list {now} {q} {listed(text)}"
        else:
            asked = f"search {now} {q} {listed(pos[0].encode())} {listed(text)}"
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
                is_json = True
            elif k == "--robot":
                robot = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--format":
                fmt = v if v is not None else rest[i]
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
        is_json = is_json or robot or fmt == "json"
        is_silent = (not is_json) and quiet and fmt == "text"
        if not is_json and not is_silent:
            return None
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
        asked = f"ready {now} {q} {listed(text)}"
    elif cmd == "blocked":
        limit = 50
        kinds, priorities, labels = [], [], []
        while i < len(rest):
            k, v = _split_opt(rest[i])
            i += 1
            if k == "--json":
                is_json = True
            elif k == "--robot":
                robot = True
            elif k == "--no-db":
                pass
            elif k in ("-q", "--quiet"):
                quiet = True
            elif k == "--format":
                fmt = v if v is not None else rest[i]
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
        is_json = is_json or robot or fmt == "json"
        is_silent = (not is_json) and quiet and fmt == "text"
        if not is_json and not is_silent:
            return None
        q = (
            f"(record {{ limit = {limit}; kinds = {texts(kinds)}; priorities = {texts(priorities)}; "
            f"labels = {texts(labels)}; json = {str(is_json).lower()} }})"
        )
        asked = f"blocked {q} {listed(text)}"
    else:
        return None
    if is_agreed_refusal or case["exit"] != 0:
        return f"is_refused ({asked}) ≡ true"
    if not is_json:
        return f"is_refused ({asked}) ≡ false"
    return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
