PREFIXES = ("revlab_",)
MODULE = "VectorsRevLabels"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Deleting use delete_issues_with_prefix, ids_from_lines
from Rattle.beads_rattle.specs.Labels use label_change_with_prefix, label_list_with_prefix, label_rename
from Rattle.beads_rattle.specs.Later use defer_issues_with_prefix, undefer_issues_with_prefix
from Rattle.beads_rattle.specs.Reopen use issues_reopen_with_prefix
from Rattle.beads_rattle.specs.Tally use list_all
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌++◌, ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_SHELL_SKIP = (
    "_tty", "_toon", "_env_toon", "_env_json", "_no_flush",
    "_no_ids_lt_", "_from_file_miss", "_63_", "_64_", "_65", "_wisp_db",
)

_PFX_KEY = re.compile(
    r"^(issue[_-]prefix|prefix): *(?:'([^'\n]*)'|\"([^\"\\\n]*)\"|([^#\"'\n]*?))? *(?:#.*)?$",
    re.M | re.I,
)


def _strip_at(arguments):
    env = {}
    words = []
    bundle_flag = False
    inside = None
    has_tty = False
    for w in arguments:
        if w == "@bundle":
            bundle_flag = True
        elif w == "@tty":
            has_tty = True
        elif w.startswith("@in="):
            inside = w[4:]
        elif w.startswith("@") and "=" in w:
            k, v = w[1:].split("=", 1)
            env[k] = v
        elif not w.startswith("@"):
            words.append(w)
    return env, bundle_flag, inside, has_tty, words


def _bundle_files(bundle_flag, text):
    if not bundle_flag:
        return {".beads/issues.jsonl": text}
    return {p: bundled(v) for p, v in json.loads(text).items() if isinstance(v, str)}


def _normalize_prefix(raw):
    t = raw.strip(WHITE)
    usable = []
    for ch in t:
        low = ch.lower() if "A" <= ch <= "Z" else ch
        if ("a" <= low <= "z") or ("0" <= low <= "9") or low in ("_", "-", ".", ":", "#"):
            usable.append(low)
            if len(usable) == 64:
                break
    while usable and usable[-1] in ("_", "-", ".", ":", "#"):
        usable.pop()
    return ("".join(usable) or "br").encode()


def _first_jsonl_prefix(data):
    for line in data.splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        if str(obj.get("status", "")) == "tombstone":
            continue
        iid = obj.get("id")
        if isinstance(iid, str) and "-" in iid:
            pfx = iid.rsplit("-", 1)[0]
            if pfx:
                return _normalize_prefix(pfx)
    return None


def _resolve_prefix(env, files):
    cfg = files.get(".beads/config.yaml", b"").decode("utf-8", "replace").replace("\r\n", "\n")
    ip = None
    sp = None
    for m in _PFX_KEY.finditer(cfg):
        k = m.group(1).lower().replace("-", "_")
        v = next((g for g in m.groups()[1:] if g is not None), "")
        if k == "issue_prefix":
            ip = v
        elif k == "prefix":
            sp = v
    for k, v in env.items():
        if k.upper() == "BD_ISSUE_PREFIX":
            ip = v
        elif k.upper() == "BD_PREFIX":
            sp = v
    chosen = ip if ip is not None else sp
    if chosen is not None and chosen.strip(WHITE):
        return _normalize_prefix(chosen)
    inferred = _first_jsonl_prefix(files.get(".beads/issues.jsonl", b""))
    if inferred is not None:
        return inferred
    return b"br"


def _actor_of(actor_arg, env, files):
    cfg = files.get(".beads/config.yaml", b"").decode("utf-8", "replace")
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
    env, bundle_flag, _, _, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    sub = words[1]
    rest = words[2:]
    is_json = "--json" in rest
    no_db = "--no-db" in rest
    quiet = "-q" in rest
    if "--format" in rest or (quiet and not is_json):
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > 3500:
        return None
    if sub == "list-all":
        asked = f"list_all {str(is_json).lower()} {listed(data)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    pfx_expr = f"(Some {listed(_resolve_prefix(env, files))})"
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
    if sub == "list":
        iss = f"(Some {listed(pos[0].encode())})" if pos else "None"
        asked = f"label_list_with_prefix {pfx_expr} {str(is_json).lower()} {iss} {listed(data)}"
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({asked}) ≡ true"
    now = _now_expr(arguments)
    if sub in ("add", "remove"):
        is_add = sub == "add"
        asked = (
            f"label_change_with_prefix {pfx_expr} {now} {str(no_db).lower()} {str(is_json).lower()} "
            f"{str(is_add).lower()} {texts(pos)} {texts(flags_l)} {listed(data)}"
        )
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


def _equation_reopen(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, _, _, words = _strip_at(arguments)
    files = _bundle_files(bundle_flag, text)
    if ".beads/issues.jsonl" not in files:
        return None
    rest = words[1:]
    is_json = no_db = False
    reason = actor_arg = None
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
            i += 1
        elif k in ("-r", "--reason"):
            reason = (v if eq else rest[i + 1]).encode()
            i += 1 if eq else 2
        elif k == "--actor":
            actor_arg = v if eq else rest[i + 1]
            i += 1 if eq else 2
        elif k in ("--agent-name", "--harness", "--model"):
            i += 1 if eq else 2
        elif k == "--format":
            return None
        else:
            ids.append(w)
            i += 1
    data = files[".beads/issues.jsonl"]
    if len(data) > 3500:
        return None
    pfx_expr = f"(Some {listed(_resolve_prefix(env, files))})"
    actor = _actor_of(actor_arg, env, files)
    now = _now_expr(arguments)
    asked = (
        f"issues_reopen_with_prefix {pfx_expr} {now} {str(no_db).lower()} {str(is_json).lower()} "
        f"{listed(actor)} ({maybe(reason)}) {texts(ids)} {listed(data)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        tid = b"" if file is None else _touched_id(case)
        return f"{asked} ≡ Ok (record {{ id = {listed(tid)}; out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _equation_later(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, _, _, words = _strip_at(arguments)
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
        elif k == "--format":
            return None
        else:
            ids.append(w)
            i += 1
    if quiet and not is_json:
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > 3500:
        return None
    pfx_expr = f"(Some {listed(_resolve_prefix(env, files))})"
    actor = _actor_of(actor_arg, env, files)
    now = _now_expr(arguments)
    if cmd == "defer":
        asked = (
            f"defer_issues_with_prefix {pfx_expr} {now} {str(no_db).lower()} {str(is_json).lower()} "
            f"true {listed(actor)} ({maybe(until)}) ({maybe(comment)}) {texts(ids)} {listed(data)}"
        )
    else:
        asked = (
            f"undefer_issues_with_prefix {pfx_expr} {now} {str(no_db).lower()} {str(is_json).lower()} "
            f"{listed(actor)} ({maybe(comment)}) {texts(ids)} {listed(data)}"
        )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        tid = b"" if file is None else _touched_id(case)
        return f"{asked} ≡ Ok (record {{ id = {listed(tid)}; out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({asked}) ≡ true"


def _equation_delete(name, arguments, text, case, is_agreed_refusal):
    env, bundle_flag, inside, _, words = _strip_at(arguments)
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
        elif k == "--format":
            return None
        else:
            ids.append(w)
            i += 1
    if quiet and not is_json:
        return None
    data = files[".beads/issues.jsonl"]
    if len(data) > 3500:
        return None
    if from_file is not None:
        key = f"{inside}/{from_file}" if inside else from_file
        if key not in files:
            return None
        raw_expr = f"({texts(ids)} ++ ids_from_lines [] {listed(files[key])})"
    else:
        raw_expr = texts(ids)
    pfx_expr = f"(Some {listed(_resolve_prefix(env, files))})"
    actor = _actor_of(actor_arg, env, files)
    now = _now_expr(arguments)
    asked = (
        f"delete_issues_with_prefix {pfx_expr} {now} {str(no_db).lower()} {str(is_json).lower()} "
        f"{str(is_force).lower()} {str(is_cascade).lower()} {str(is_hard).lower()} {str(is_dry).lower()} "
        f"{listed(actor)} {listed(reason)} {raw_expr} {listed(data)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        deleted_list = []
        if is_json:
            obj = json.loads(out)
            deleted_list = obj.get("deleted", [])
        else:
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
    env, _, _, has_tty, words = _strip_at(arguments)
    if has_tty or not words:
        return None
    if any(k in env for k in ("TOON_DEFAULT_FORMAT", "BR_OUTPUT_FORMAT", "TZ")):
        return None
    cmd = words[0]
    if cmd == "label":
        return _equation_label(name, arguments, text, case, is_agreed_refusal)
    if cmd == "reopen":
        return _equation_reopen(name, arguments, text, case, is_agreed_refusal)
    if cmd in ("defer", "undefer"):
        return _equation_later(name, arguments, text, case, is_agreed_refusal)
    if cmd == "delete":
        return _equation_delete(name, arguments, text, case, is_agreed_refusal)
    return None
