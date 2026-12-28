PREFIXES = ("edgetx_",)
MODULE = "VectorsEdgeText"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Coordination use coordination_status
from Rattle.beads_rattle.specs.Create use issue_create
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Dep use dep_add, dep_remove
from Rattle.beads_rattle.specs.Lint use lint
from Rattle.beads_rattle.specs.Quickly use quick_create
from Rattle.beads_rattle.specs.Reopen use issues_reopen
from Rattle.beads_rattle.specs.SaidList use blocked_text, search_csv, search_text
from Rattle.beads_rattle.specs.SaidShow use show_text
from Rattle.beads_rattle.specs.Sifting use blocked as sift_blocked, list as sift_list, ready as sift_ready, search as sift_search
from Rattle.beads_rattle.specs.Update use issues_update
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
    return "None" if value is None else f"(Some {listed(value.encode())})"


def _opt_nat(value):
    return "None" if value is None else f"(Some {value})"


def _now_date(arguments):
    return f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or "@bundle" in arguments or any(a.startswith("@BD_") for a in arguments):
        return None
    words = [w for w in arguments if not w.startswith("@")]
    cmd = words[0]
    rest = words[1:]
    now = _now_date(arguments)

    if cmd == "list":
        states, kinds = [], []
        desc_c = notes_c = None
        all_flag = False
        i = 0
        while i < len(rest):
            k = rest[i]; i += 1
            if k == "--json":
                pass
            elif k == "--all":
                all_flag = True
            elif k in ("-s", "--status"):
                states.append(rest[i]); i += 1
            elif k in ("-t", "--type"):
                kinds.append(rest[i]); i += 1
            elif k == "--desc-contains":
                desc_c = rest[i]; i += 1
            elif k == "--notes-contains":
                notes_c = rest[i]; i += 1
        q = (
            f"(record {{ states = {texts(states)}; kinds = {texts(kinds)}; assignee = None; unassigned = false; "
            f"ids = []; labels = []; label_any = []; exclude_labels = []; priorities = []; "
            f"priority_min = None; priority_max = None; title_contains = None; "
            f"desc_contains = {_opt_bytes(desc_c)}; notes_contains = {_opt_bytes(notes_c)}; "
            f"all = {str(all_flag).lower()}; limit = 0; offset = 0; sort = None; reverse = false; "
            f"deferred = false; overdue = false; fields = None; json = true }})"
        )
        asked = f"sift_list {now} {q} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "search":
        is_json = "--json" in rest
        fmt = "csv" if "--format" in rest and rest[rest.index("--format") + 1] == "csv" else ("json" if is_json else "text")
        states, kinds = [], []
        pmin = desc_c = notes_c = sort = None
        reverse = False
        pos = []
        i = 0
        while i < len(rest):
            k = rest[i]; i += 1
            if k in ("--json",):
                pass
            elif k == "--reverse":
                reverse = True
            elif k in ("--format",):
                i += 1
            elif k in ("-s", "--status"):
                states.append(rest[i]); i += 1
            elif k in ("-t", "--type"):
                kinds.append(rest[i]); i += 1
            elif k == "--priority-min":
                pmin = int(rest[i]); i += 1
            elif k == "--desc-contains":
                desc_c = rest[i]; i += 1
            elif k == "--notes-contains":
                notes_c = rest[i]; i += 1
            elif k == "--sort":
                sort = rest[i]; i += 1
            else:
                pos.append(k)
        query_word = pos[0].encode()
        if fmt == "text":
            asked = f"search_text 50 false {listed(query_word)} {listed(text)}"
        elif fmt == "csv":
            asked = f"search_csv 50 false {listed(query_word)} None {listed(text)}"
        else:
            q = (
                f"(record {{ states = {texts(states)}; kinds = {texts(kinds)}; assignee = None; unassigned = false; "
                f"ids = []; labels = []; label_any = []; exclude_labels = []; priorities = []; "
                f"priority_min = {_opt_nat(pmin)}; priority_max = None; title_contains = None; "
                f"desc_contains = {_opt_bytes(desc_c)}; notes_contains = {_opt_bytes(notes_c)}; "
                f"all = false; limit = 50; offset = 0; sort = {_opt_bytes(sort)}; reverse = {str(reverse).lower()}; "
                f"deferred = false; overdue = false; fields = None; json = true }})"
            )
            asked = f"sift_search {now} {q} {listed(query_word)} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "show":
        asked = f"show_text {now} 100 {listed(b'unknown')} [] {texts(rest)} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "blocked":
        if "--json" in rest:
            kinds = []
            i = 0
            while i < len(rest):
                k = rest[i]; i += 1
                if k in ("-t", "--type"):
                    kinds.append(rest[i]); i += 1
            q = f"(record {{ limit = 50; kinds = {texts(kinds)}; priorities = []; labels = []; json = true }})"
            asked = f"sift_blocked {q} {listed(text)}"
        else:
            detailed = "--detailed" in rest
            width = 80 if "--wrap" in rest else 0  # a run without a terminal; 0: no title is cut
            asked = f"blocked_text 50 {str(detailed).lower()} {width} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "ready":
        kinds = []
        parent = None
        recursive = False
        i = 0
        while i < len(rest):
            k = rest[i]; i += 1
            if k in ("-t", "--type"):
                kinds.append(rest[i]); i += 1
            elif k == "--parent":
                parent = rest[i]; i += 1
            elif k == "--epic":
                parent = rest[i]; recursive = True; i += 1
            elif k in ("-r", "--recursive"):
                recursive = True
        q = (
            f"(record {{ limit = 0; order = Order.Hybrid; deferred_too = false; assignee = None; "
            f"unassigned = false; labels = []; label_any = []; exclude_labels = []; kinds = {texts(kinds)}; "
            f"priorities = []; parent = {_opt_bytes(parent)}; recursive = {str(recursive).lower()}; brief = false }})"
        )
        asked = f"sift_ready {database_second(clock_in(arguments))} {q} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "lint":
        kind = status = None
        i = 0
        while i < len(rest):
            k = rest[i]; i += 1
            if k in ("-t", "--type"):
                kind = rest[i]; i += 1
            elif k in ("-s", "--status"):
                status = rest[i]; i += 1
        asked = f"lint true false {_opt_bytes(kind)} {_opt_bytes(status)} [] {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok (record {{ text = {listed(unpack(case['out']))}; status = 0 }})"

    if cmd == "coordination":
        asked = f"coordination_status {now} {database_second(clock_in(arguments))} false 0 2 None None [] {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "update":
        made = changed(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        out, file_bytes = after(case)
        return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file_bytes)} }})"

    if cmd == "reopen":
        made = reopened(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        out, file_bytes = after(case)
        touched = {p: c for p, _, c in json.loads(unpack(case["out"]).partition(NEXT)[2])}.get(".beads/last-touched", "")
        id_ = (touched.splitlines() or [""])[0].encode()
        return f"{asked} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)}; file = {maybe(file_bytes)} }})"

    if cmd == "dep":
        made = linked(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        out, file_bytes = after(case)
        return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file_bytes)} }})"

    if cmd == "create":
        if "--dry-run" in rest:
            title = rest[0].encode()
            kind = None
            i = 1
            while i < len(rest):
                if rest[i] in ("-t", "--type"):
                    kind = rest[i + 1]; i += 2
                else:
                    i += 1
            creation = (
                f"(record {{ title = {listed(title)}; kind = {_opt_bytes(kind)}; level = None; status = None; "
                f"texts = [ record {{ key = {listed(b'dry_run')}; text = [] }} ]; minutes = None; labels = []; "
                f"parent = None; needs = []; slug = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')}; "
                f"repo = {listed(b'<name>')}; place = {listed(b'<folder>')}; silent = false }})"
            )
            at = clock_in(arguments)
            fields = (title, b"", b"unknown", str(at).encode())
            hashed = [b"".join(b"%d:%s" % (len(f), f) for f in (*fields, b"%d" % n)) for n in range(10)]
            numbers = [int.from_bytes(hashlib.sha256(s).digest()[:8], "big") for s in hashed]
            asked = f"issue_create {now} false true {creation} {listed(numbers)} {listed(text)}"
            if case["exit"] != 0 or is_agreed_refusal:
                return f"is_refused ({asked}) ≡ true"
            out = unpack(case["out"]).partition(NEXT)[0]
            id_ = json.loads(out)["id"].encode()
            return f"{asked} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)}; file = [] }})"
        made = created(arguments, text)
        if made is None:
            return None
        asked = f"{made[0]} {listed(made[1])}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        left_there = {p: c for p, _, c in json.loads(unpack(case["out"]).partition(NEXT)[2])}
        id_ = left_there[".beads/last-touched"].splitlines()[0].encode()
        file_bytes = left_there[".beads/issues.jsonl"].encode()
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"{asked} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)}; file = {listed(file_bytes)} }})"

    if cmd == "q":
        title_words = []
        kind = None
        i = 0
        while i < len(rest):
            if rest[i] == "--json":
                i += 1
            elif rest[i] in ("-t", "--type"):
                kind = rest[i + 1]; i += 2
            else:
                title_words.append(rest[i]); i += 1
        title_str = " ".join(title_words).strip(WHITE).encode()
        at = clock_in(arguments)
        fields = (title_str, b"", b"", str(at).encode())
        hashed = [b"".join(b"%d:%s" % (len(f), f) for f in (*fields, b"%d" % n)) for n in range(10)]
        numbers = [int.from_bytes(hashlib.sha256(s).digest()[:8], "big") for s in hashed]
        qrec = (
            f"(record {{ words = {texts(title_words)}; kind = {_opt_bytes(kind)}; level = None; "
            f"description = None; minutes = None; labels = []; parent = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')} }})"
        )
        asked = f"quick_create {now} false true {qrec} {listed(numbers)} {listed(text)}"
        if case["exit"] != 0 or is_agreed_refusal:
            return f"is_refused ({asked}) ≡ true"
        left_there = {p: c for p, _, c in json.loads(unpack(case["out"]).partition(NEXT)[2])}
        id_ = left_there[".beads/last-touched"].splitlines()[0].encode()
        file_bytes = left_there[".beads/issues.jsonl"].encode()
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"{asked} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)}; file = {listed(file_bytes)} }})"

    return None
