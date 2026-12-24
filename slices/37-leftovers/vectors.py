"""Equations for slice 37-leftovers (S57) in VectorsLeftovers.antt."""

PREFIXES = ("left_",)
MODULE = "VectorsLeftovers"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Leftovers use doctor_rich, pretty_json
from Rattle.beads_rattle.specs.Quickly use quick_create
from Rattle.beads_rattle.specs.Starting use init_answer_in, prefix_of
from Rattle.beads_rattle.specs.ToonStart use init_rich_in
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_LEFT_PRETTY_IN = b'{"a":[],"b":[1,{"k":"x\\"y"}],"c":{}}'
_LEFT_PRETTY_OUT = (
    b'{\n'
    b'  "a": [],\n'
    b'  "b": [\n'
    b'    1,\n'
    b'    {\n'
    b'      "k": "x\\"y"\n'
    b'    }\n'
    b'  ],\n'
    b'  "c": {}\n'
    b'}'
)

# Direct unit equations for `pretty_json` (empty/nested objects & arrays, escaped quotes) and `doctor_rich` (OK + WARN).
lines.extend([
    f"pub left_unit_pretty_empty_obj : pretty_json {listed(b'{}')} ≡ {listed(b'{}')}\n"
    "left_unit_pretty_empty_obj = refl\n",
    f"pub left_unit_pretty_nested : pretty_json {listed(_LEFT_PRETTY_IN)} ≡ {listed(_LEFT_PRETTY_OUT)}\n"
    "left_unit_pretty_nested = refl\n",
    "pub left_unit_doctor_rich_ok_status : (doctor_rich true 80 (record { is_json = false; is_quiet = false;"
    " is_quick = false; no_workspace = false; engine = None; file_anomalies = [];"
    " checks = [ record { name = bytes \"ok1\"; status = 0; message = Some (bytes \"good\"); details = None } ] })).status ≡ 0\n"
    "left_unit_doctor_rich_ok_status = refl\n",
    "pub left_unit_doctor_rich_warn_status : (doctor_rich false 80 (record { is_json = false; is_quiet = false;"
    " is_quick = false; no_workspace = false; engine = None; file_anomalies = [];"
    " checks = [ record { name = bytes \"rust_log\"; status = 1; message = Some (bytes \"noisy\");"
    " details = Some (bytes \"\\\"rust_log\\\":\\\"debug\\\"\") } ] })).status ≡ 1\n"
    "left_unit_doctor_rich_warn_status = refl\n",
])


def _left_split(arguments):
    env = {}
    inside = ""
    tty = False
    bundle_flag = False
    words = []
    for w in arguments:
        if w == "@bundle":
            bundle_flag = True
        elif w == "@tty":
            tty = True
        elif w.startswith("@") and "=" in w:
            k, v = w[1:].split("=", 1)
            if k == "in":
                inside = v.strip("/")
            else:
                env[k] = v
        elif not w.startswith("@"):
            words.append(w)
    return env, inside, tty, bundle_flag, words


def _left_colored(env):
    term = env.get("TERM")
    if isinstance(term, str) and term.strip().lower() in ("unknown", "dumb"):
        return False
    return True


def _left_tty_styled(words, env, tty):
    if "--no-color" in words or not tty:
        return False
    nc = env.get("NO_COLOR")
    if isinstance(nc, str) and len(nc) > 0:
        return False
    term = env.get("TERM")
    if isinstance(term, str) and term.lower() == "dumb":
        return False
    return True


def _left_q(arguments, text, case):
    env, _, _, bundle_flag, words = _left_split(arguments)
    files = {p: bundled(v) for p, v in json.loads(text).items() if isinstance(v, str)} if bundle_flag else {".beads/issues.jsonl": text}
    data = files[".beads/issues.jsonl"]
    rest = words[1:]
    is_json = no_db = quiet = False
    kind = level = desc = parent = actor_arg = None
    minutes = None
    labels = []
    title_words = []
    i = 0
    while i < len(rest):
        w = rest[i]
        if w == "--json":
            is_json = True
            i += 1
        elif w == "--no-db":
            no_db = True
            i += 1
        elif w == "--no-auto-flush":
            i += 1
        elif w == "-q":
            quiet = True
            i += 1
        elif w in ("-p", "--priority"):
            level = rest[i + 1].encode()
            i += 2
        elif w in ("-t", "--type"):
            kind = rest[i + 1].encode()
            i += 2
        elif w in ("-l", "--labels"):
            labels.append(rest[i + 1])
            i += 2
        else:
            title_words.append(w)
            i += 1
    if quiet and not is_json:
        return None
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
        f"labels = {texts(labels)}; parent = {maybe(parent)}; actor = {listed(b'unknown')}; prefix = {maybe(prefix)} }})"
    )
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    asked = f"quick_create {now} {str(no_db).lower()} {str(is_json).lower()} {quick} {listed(numbers)} {listed(data)}"
    if case["exit"] == 0:
        out, _, tail = unpack(case["out"]).partition(NEXT)
        left_files = {p: c for p, _, c in json.loads(tail)}
        file_b = left_files[".beads/issues.jsonl"].encode()
        touched_id = (left_files.get(".beads/last-touched", "").splitlines() or [""])[0].encode()
        return f"{asked} ≡ Ok (record {{ id = {listed(touched_id)}; out = {listed(out)}; file = {listed(file_b)} }})"
    return f"is_refused ({asked}) ≡ true"


def _left_init(arguments, text, case):
    if case["exit"] != 0:
        return None
    env, inside, tty, _, words = _left_split(arguments)
    rest = words[1:]
    if env.get("BR_OUTPUT_FORMAT") == "toon" or "-q" in rest:
        return None
    is_json = "--json" in rest
    force = "--force" in rest or "-f" in rest
    prefix_arg = None
    i = 0
    while i < len(rest):
        if rest[i] == "--prefix" and i + 1 < len(rest):
            prefix_arg = rest[i + 1].encode()
            i += 2
        else:
            i += 1
    raw = json.loads(text)
    env_bd = (env.get("BEADS_DIR") or "").strip()
    display_bd = env_bd.encode() if env_bd else b"./.beads"
    if env_bd:
        beads_rel = f"{inside}/{env_bd}" if inside else env_bd
    elif isinstance(raw.get(".beads"), str) and raw[".beads"].startswith("link:"):
        beads_rel = raw[".beads"][5:]
    else:
        beads_rel = f"{inside}/.beads" if inside else ".beads"
    beads_shown = f"<folder>/{beads_rel}".encode()
    db_shown = f"<folder>/{beads_rel}/beads.db".encode()
    dir_existed = any(k.startswith(beads_rel + "/") for k in raw)
    db_existed = f"{beads_rel}/beads.db" in raw
    meta_existed = f"{beads_rel}/metadata.json" in raw
    cfg_existed = f"{beads_rel}/config.yaml" in raw
    git_existed = f"{beads_rel}/.gitignore" in raw
    jsonl_existed = f"{beads_rel}/issues.jsonl" in raw
    meta_status = 1 if not meta_existed else (2 if force else 0)
    files_rec = (
        f"(record {{ dir_created = {str(not dir_existed).lower()}; db_created = {str(not db_existed).lower()};"
        f" meta_status = {meta_status}; cfg_created = {str(not cfg_existed).lower()};"
        f" git_created = {str(not git_existed).lower()}; jsonl_created = {str(not jsonl_existed).lower()} }})"
    )
    if prefix_arg is not None:
        prefix_expr = f"(prefix_of (Some {listed(prefix_arg)}) [])"
    elif inside:
        prefix_expr = f"(prefix_of None {listed(inside.rsplit('/', 1)[-1].encode())})"
    else:
        prefix_expr = listed(b"<name>")
    out, _, _ = unpack(case["out"]).partition(NEXT)
    if tty:
        out = out.replace(b"\r\n", b"\n")
    if not is_json and _left_tty_styled(rest, env, tty):
        if prefix_arg is None and not inside:
            return None  # oracle replaces temp dir basename with `<name>`, shifting panel padding width
        colored = str(_left_colored(env)).lower()
        return f"init_rich_in {colored} 80 {listed(display_bd)} {prefix_expr} {files_rec} ≡ {listed(out)}"
    return (
        f"init_answer_in {str(is_json).lower()} {listed(display_bd)} {listed(beads_shown)}"
        f" {listed(db_shown)} {prefix_expr} {files_rec} ≡ {listed(out)}"
    )


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] == 2:
        return None
    if name.startswith("left_q_wisp_"):
        return _left_q(arguments, text, case)
    if name.startswith("left_init_"):
        return _left_init(arguments, text, case)
    if name in ("left_doc_tty_nowork", "left_doc_tty_nowork_unknown"):
        env, _, tty, _, _ = _left_split(arguments)
        colored = str(_left_colored(env)).lower()
        out = unpack(case["out"]).partition(NEXT)[0]
        if tty:
            out = out.replace(b"\r\n", b"\n")
        rec = (
            "(record { is_json = false; is_quiet = false; is_quick = false; no_workspace = true;"
            " engine = None; file_anomalies = []; checks = [] })"
        )
        return f"doctor_rich {colored} 80 {rec} ≡ record {{ text = {listed(out)}; status = {case['exit']} }}"
    return None
