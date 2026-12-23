PREFIXES = ("labelled_",)
MODULE = "VectorsLabels"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Deleting use delete_issues, ids_from_lines
from Rattle.beads_rattle.specs.Labels use label_change, label_list, label_rename
from Rattle.beads_rattle.specs.Later use defer_issues, undefer_issues
from Rattle.beads_rattle.specs.Quickly use quick_create
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌++◌, ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_SHELL_SKIP = (
    "_tty", "_toon", "_env_json", "_no_flush", "_policy", "_route", "_db_",
    "_cfg_", "_from_missing", "_from_dash", "_from_badutf8", "_est_clap_neg",
)


def _strip_at(arguments):
    env = {}
    words = []
    bundle_flag = False
    inside = None
    for w in arguments:
        if w == "@bundle":
            bundle_flag = True
        elif w.startswith("@in="):
            inside = w[4:]
        elif w.startswith("@") and "=" in w:
            k, v = w[1:].split("=", 1)
            env[k] = v
        elif not w.startswith("@"):
            words.append(w)
    return env, bundle_flag, inside, words


def _bundle_files(bundle_flag, text):
    if not bundle_flag:
        return {".beads/issues.jsonl": text}
    return {p: bundled(v) for p, v in json.loads(text).items() if isinstance(v, str)}


def _actor_of(actor_arg, env, files):
    cfg = files.get(".beads/config.yaml", b"").decode()
    layer = layer_actor(actor_arg, env, cfg)
    return (layer or env.get("USER", "").strip(WHITE) or "unknown").encode()


def _now_expr(arguments):
    return f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"


def _touched_id(case):
    _, _, tail = unpack(case["out"]).partition(NEXT)
    left = {p: c for p, _, c in json.loads(tail)}
    lt = left.get(".beads/last-touched", "")
    return (lt.splitlines() or [""])[0].encode()


def _equation_label(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, _, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    sub = words[1]
    rest = words[2:]
    is_json = "--json" in rest
    no_db = "--no-db" in rest
    quiet = "-q" in rest
    if quiet and not is_json:
        return None
    flags_l = []
    pos = []
    i = 0
    while i < len(rest):
        w = rest[i]
        if w in ("--json", "--no-db", "-q"):
            i += 1
        elif w in ("-l", "--label"):
            flags_l.append(rest[i + 1])
            i += 2
        elif w.startswith("--label="):
            flags_l.append(w.split("=", 1)[1])
            i += 1
        else:
            pos.append(w)
            i += 1
    data = files[".beads/issues.jsonl"]
    if len(data) > LIMIT:
        return None
    if sub == "list":
        iss = f"(Some {listed(pos[0].encode())})" if pos else "None"
        asked = f"label_list {str(is_json).lower()} {iss} {listed(data)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    now = _now_expr(arguments)
    if sub in ("add", "remove"):
        is_add = sub == "add"
        asked = f"label_change {now} {str(no_db).lower()} {str(is_json).lower()} {str(is_add).lower()} {texts(pos)} {texts(flags_l)} {listed(data)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            out, file = after(case)
            return f"{asked} ≡ Ok (record {{ id = {listed(_touched_id(case))}; out = {listed(out)}; file = {maybe(file)} }})"
        return f"is_refused ({asked}) ≡ true"
    if sub == "rename":
        asked = f"label_rename {now} {str(no_db).lower()} {str(is_json).lower()} {listed(pos[0].encode())} {listed(pos[1].encode())} {listed(data)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            out, file = after(case)
            return f"{asked} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
        return f"is_refused ({asked}) ≡ true"
    return None


def _equation_q(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, _, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    rest = words[1:]
    is_json = False
    no_db = False
    quiet = False
    kind = level = desc = parent = actor_arg = None
    minutes = None
    labels = []
    title_words = []
    i = 0
    while i < len(rest):
        w = rest[i]
        k, eq, v = w.partition("=")
        if w == "--json":
            is_json = True
            i += 1
        elif w == "--no-db":
            no_db = True
            i += 1
        elif w == "-q":
            quiet = True
            i += 1
        elif k in ("-p", "--priority"):
            level = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k in ("-t", "--type"):
            kind = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k in ("-d", "--description", "--body"):
            desc = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k == "--parent":
            parent = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k in ("-e", "--estimate"):
            val = v if eq else rest[i + 1]
            iv = int(val)
            if iv < 0:
                return None  # shell refuses negative estimate
            minutes = iv
            i += 1 if eq else 2
        elif k in ("-l", "--labels"):
            labels.append(v if eq else rest[i + 1])
            i += 1 if eq else 2
        elif k == "--actor":
            actor_arg = v if eq else rest[i + 1]
            i += 1 if eq else 2
        else:
            title_words.append(w)
            i += 1
    if quiet and not is_json:
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > LIMIT:
        return None
    actor = _actor_of(actor_arg, env, files)
    prefix = b"zz"
    if bundle_flag:
        cfg = files.get(".beads/config.yaml", b"").decode().replace("\r\n", "\n")
        m = PREFIX.search(cfg)
        prefix = None if not m else next((g for g in m.groups() if g is not None), None)
        prefix = None if prefix is None else prefix.encode()
    title_joined = " ".join(title_words).strip(WHITE).encode()
    at = clock_in(arguments)
    stamp_b = str(at if at < 2**63 else 0).encode()
    hashed = [b"%d:%s0:0:%d:%s1:%d" % (len(title_joined), title_joined, len(stamp_b), stamp_b, n) for n in range(10)]
    numbers = [int.from_bytes(hashlib.sha256(s).digest()[:8], "big") for s in hashed]
    quick = (
        f"(record {{ words = {texts(title_words)}; kind = {maybe(kind)}; level = {maybe(level)}; "
        f"description = {maybe(desc)}; minutes = {'None' if minutes is None else f'Some {minutes}'}; "
        f"labels = {texts(labels)}; parent = {maybe(parent)}; actor = {listed(actor)}; prefix = {maybe(prefix)} }})"
    )
    now = _now_expr(arguments)
    asked = f"quick_create {now} {str(no_db).lower()} {str(is_json).lower()} {quick} {listed(numbers)} {listed(data)}"
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        return f"{asked} ≡ Ok (record {{ id = {listed(_touched_id(case))}; out = {listed(out)}; file = {listed(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _equation_later(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, _, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    cmd = words[0]
    rest = words[1:]
    is_json = no_db = quiet = False
    until = comment = actor_arg = None
    ids = []
    i = 0
    while i < len(rest):
        w = rest[i]
        k, eq, v = w.partition("=")
        if w in ("--json", "--robot"):
            is_json = True
            i += 1
        elif w == "--no-db":
            no_db = True
            i += 1
        elif w == "-q":
            quiet = True
            i += 1
        elif k == "--until":
            until = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k == "--transition-comment":
            comment = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k == "--actor":
            actor_arg = v if eq else rest[i + 1]
            i += 1 if eq else 2
        elif k in ("--agent-name", "--harness", "--model"):
            i += 1 if eq else 2
        else:
            ids.append(w)
            i += 1
    if quiet and not is_json:
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > LIMIT:
        return None
    actor = _actor_of(actor_arg, env, files)
    now = _now_expr(arguments)
    if cmd == "defer":
        asked = f"defer_issues {now} {str(no_db).lower()} {str(is_json).lower()} true {listed(actor)} ({maybe(until)}) ({maybe(comment)}) {texts(ids)} {listed(data)}"
    else:
        asked = f"undefer_issues {now} {str(no_db).lower()} {str(is_json).lower()} {listed(actor)} ({maybe(comment)}) {texts(ids)} {listed(data)}"
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        tid = _touched_id(case)
        # When nothing changed (file is None), core returns id = [] (shell does not touch last-touched).
        if file is None:
            tid = b""
        return f"{asked} ≡ Ok (record {{ id = {listed(tid)}; out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _equation_delete(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, inside, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    rest = words[1:]
    is_json = no_db = quiet = is_force = is_cascade = is_hard = is_dry = False
    reason = b"delete"
    actor_arg = None
    from_file = None
    ids = []
    i = 0
    while i < len(rest):
        w = rest[i]
        k, eq, v = w.partition("=")
        if w == "--json":
            is_json = True
            i += 1
        elif w == "--no-db":
            no_db = True
            i += 1
        elif w == "-q":
            quiet = True
            i += 1
        elif w == "--force":
            is_force = True
            i += 1
        elif w == "--cascade":
            is_cascade = True
            i += 1
        elif w == "--hard":
            is_hard = True
            i += 1
        elif w == "--dry-run":
            is_dry = True
            i += 1
        elif k == "--reason":
            reason = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k == "--actor":
            actor_arg = v if eq else rest[i + 1]
            i += 1 if eq else 2
        elif k == "--from-file":
            from_file = v if eq else rest[i + 1]
            i += 1 if eq else 2
        else:
            ids.append(w)
            i += 1
    if quiet and not is_json:
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > LIMIT:
        return None
    if from_file is not None:
        key = f"{inside}/{from_file}" if inside else from_file
        if key not in files:
            return None
        fbytes = files[key]
        raw_expr = f"({texts(ids)} ++ ids_from_lines [] {listed(fbytes)})"
    else:
        raw_expr = texts(ids)
    actor = _actor_of(actor_arg, env, files)
    now = _now_expr(arguments)
    asked = (
        f"delete_issues {now} {str(no_db).lower()} {str(is_json).lower()} {str(is_force).lower()} "
        f"{str(is_cascade).lower()} {str(is_hard).lower()} {str(is_dry).lower()} {listed(actor)} "
        f"{listed(reason)} {raw_expr} {listed(data)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        deleted_list = []
        if is_json:
            obj = json.loads(out)
            deleted_list = obj.get("deleted", [])
        else:
            # Reconstruct deleted list from text or skip non-JSON actual deletes? Wait: we know exact deleted ids!
            lines_t = out.decode().splitlines()
            if lines_t and (lines_t[0].startswith("Deleted ") or lines_t[0].startswith("✓ Purged ")):
                for ln in lines_t[1:]:
                    if ln.startswith("  - "):
                        deleted_list.append(ln[4:])
                    else:
                        break
        return f"{asked} ≡ Ok (record {{ deleted = {texts(deleted_list)}; out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2:
        return None
    if any(k in name for k in _SHELL_SKIP):
        return None
    _, _, _, words = _strip_at(arguments)
    if not words:
        return None
    cmd = words[0]
    if cmd == "label":
        return _equation_label(name, arguments, text, case, is_agreed_refusal)
    if cmd == "q":
        return _equation_q(name, arguments, text, case, is_agreed_refusal)
    if cmd in ("defer", "undefer"):
        return _equation_later(name, arguments, text, case, is_agreed_refusal)
    if cmd == "delete":
        return _equation_delete(name, arguments, text, case, is_agreed_refusal)
    return None
