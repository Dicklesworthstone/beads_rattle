"""Equations for slice 18 (`toonr_`) composing existing core specs with `Toon.toon` / `Toon.toon_list`."""

PREFIXES = ("toonr_",)
MODULE = "VectorsToonReads"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Asking use query_list, query_run
from Rattle.beads_rattle.specs.Auditing use
    audit_coord_answer, audit_coord_seed, audit_log, audit_record, audit_summary, capacity_exemptions
from Rattle.beads_rattle.specs.Coordination use coordination_status, opt_then
from Rattle.beads_rattle.specs.Counting use count, stale
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Figures use stats
from Rattle.beads_rattle.specs.Issues use and_then
from Rattle.beads_rattle.specs.Links use dep_import, dep_list
from Rattle.beads_rattle.specs.Scheduler use schedule
from Rattle.beads_rattle.specs.Show use show
from Rattle.beads_rattle.specs.Sifting use blocked, list, ready, search
from Rattle.beads_rattle.specs.Text use is_same
from Rattle.beads_rattle.specs.Toon use toon, toon_list
from Rattle.beads_rattle.specs.Tree use dep_tree, graph_all, graph_single
from Rattle.beads_rattle.types use
    Order, Updated, Written, counting-GroupBy as GroupBy, links-Direction as Direction,
    tree-GraphMode as GraphMode, tree-TreeMode as TreeMode
from RattleGenerated.Prelude use Err, None, Ok, Option, Result, Some
from std.Bool use Bool, cond, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev toon_updated : Result Updated ℕ → Result Updated ℕ
toon_updated (Ok x) = Ok (record { out = toon x.out; file = x.file })
toon_updated (Err n) = Err n

abbrev toon_written : Result Written ℕ → Result Written ℕ
toon_written (Ok x) = Ok (record { out = toon x.out; file = x.file })
toon_written (Err n) = Err n

abbrev audit_coord_toon : (is_toon : Bool) (raw expected_seed hash : List ℕ) → Option (List ℕ)
audit_coord_toon is_toon raw expected_seed hash =
    opt_then (audit_coord_seed raw) λ seed.
      cond (is_same seed expected_seed)
        (Some (cond is_toon (toon (audit_coord_answer true hash)) (audit_coord_answer true hash)))
        None
"""

_DIRS = {"down": "Direction.Down", "up": "Direction.Up", "both": "Direction.Both"}
_BY = {
    "status": "GroupBy.Status",
    "priority": "GroupBy.Priority",
    "type": "GroupBy.Kind",
    "assignee": "GroupBy.Assignee",
    "label": "GroupBy.Label",
}
_QDB_CACHE = {}


def _env_of(arguments):
    env = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, _, v = w[1:].partition("=")
            env[k] = v
    return env


def _env_format(env):
    for var in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        if var in env:
            val = env[var].strip(WHITE).lower()
            if val in ("text", "plain"):
                return "text"
            if val in ("json", "csv", "toon"):
                return val
    return None


def _opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _list_bytes(vals):
    if not vals:
        return "[]"
    return "[ " + ", ".join(listed(v) for v in vals) + " ]"


def _bundle_files(text):
    return {p: bundled(v) for p, v in json.loads(text.decode()).items() if isinstance(v, str)}


def _bundle_qrows(text):
    obj = json.loads(text.decode())
    jsonl_bytes = bundled(obj[".beads/issues.jsonl"]) if ".beads/issues.jsonl" in obj else b""
    db_spec = obj.get(".beads/beads.db")
    if db_spec is None:
        return jsonl_bytes, []
    if db_spec not in _QDB_CACHE:
        data = bytearray(bundled(db_spec))
        if len(data) >= 20 and data[18:20] == b"\x02\x02":
            data[18:20] = b"\x01\x01"
        conn = sqlite3.connect(":memory:")
        conn.deserialize(bytes(data))
        rows = [(k.encode(), v.encode()) for k, v in conn.execute("SELECT key, value FROM config").fetchall()]
        conn.close()
        _QDB_CACHE[db_spec] = rows
    return jsonl_bytes, _QDB_CACHE[db_spec]


def _named_list(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in rows) + " ]"


def _norm_json(v):
    if isinstance(v, list):
        return [_norm_json(x) for x in v]
    if isinstance(v, dict):
        return {k: _norm_json(v[k]) for k in sorted(v.keys())}
    return v


def _coord_seed(raw):
    s = raw.decode("utf-8").strip()
    vals = [json.loads(s)]
    return json.dumps([_norm_json(v) for v in vals], ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _wrap(expr, conv):
    if conv is None:
        return expr
    return f"and_then ({expr}) (λ x. Ok ({conv} x))"


def _resolve_with_format(has_json, has_robot, quiet, fmt, env_fmt):
    outer_json = has_json or has_robot or (not quiet and env_fmt == "json")
    outer_toon = not outer_json and not quiet and env_fmt == "toon"
    if outer_json:
        return "json"
    if fmt == "json":
        return "json"
    if fmt == "toon":
        return "toon"
    if fmt in ("text", "csv"):
        return "quiet" if quiet else fmt
    if outer_toon:
        return "toon"
    if quiet:
        return "quiet"
    return "text"


def _resolve_no_format(has_json, has_robot, quiet, env_fmt):
    if has_json or has_robot:
        return "json"
    if quiet:
        return "quiet"
    if env_fmt == "json":
        return "json"
    if env_fmt == "toon":
        return "toon"
    return "text"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    env = _env_of(arguments)
    env_fmt = _env_format(env)
    words = [w for w in arguments if not w.startswith("@")]
    at = clock_in(arguments)
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    ready_now = database_second(at)
    out_raw = unpack(case["out"])
    out_main, _, files_part = out_raw.partition(NEXT)

    # ---- dep list
    if words[:2] == ["dep", "list"]:
        has_json = "--json" in words
        quiet = "-q" in words or "--quiet" in words
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        direction = words[words.index("--direction") + 1] if "--direction" in words else "down"
        pos = [w for i, w in enumerate(words[2:]) if not w.startswith("-") and (i == 0 or words[2 + i - 1] not in ("--format", "--direction", "--type", "-t"))]
        mode = _resolve_with_format(has_json, False, quiet, fmt, env_fmt)
        if mode == "quiet" and case["exit"] == 0:
            return None
        as_json = mode in ("json", "toon")
        call = f"dep_list {str(as_json).lower()} {_DIRS[direction]} None {listed(pos[0].encode())} {listed(text)}"
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- dep tree
    if words[:2] == ["dep", "tree"]:
        has_json = "--json" in words
        quiet = "-q" in words or "--quiet" in words
        fmt = words[words.index("--format") + 1] if "--format" in words else "text"
        direction = words[words.index("--direction") + 1] if "--direction" in words else "down"
        pos = [w for i, w in enumerate(words[2:]) if not w.startswith("-") and (i == 0 or words[2 + i - 1] not in ("--format", "--direction", "--max-depth"))]
        mode = _resolve_no_format(has_json, False, quiet, env_fmt)
        if mode == "quiet" and case["exit"] == 0:
            return None
        tmode = "TreeMode.Json" if mode in ("json", "toon") else ("TreeMode.Mermaid" if fmt.lower() == "mermaid" else "TreeMode.Text")
        call = f"dep_tree {tmode} {_DIRS[direction]} 10 {listed(pos[0].encode())} {listed(text)}"
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- graph
    if words[:1] == ["graph"]:
        has_json = "--json" in words
        quiet = "-q" in words or "--quiet" in words
        is_all = "--all" in words
        is_dot = "--dot" in words
        is_compact = "--compact" in words
        pos = [w for w in words[1:] if not w.startswith("-")]
        mode = _resolve_no_format(has_json, False, quiet, env_fmt)
        if mode == "quiet" and case["exit"] == 0:
            return None
        if is_dot:
            gmode = "GraphMode.Dot"
            conv = None
        elif mode in ("json", "toon"):
            gmode = "GraphMode.Json"
            conv = "toon" if mode == "toon" else None
        elif is_compact:
            gmode = "GraphMode.Compact"
            conv = None
        else:
            gmode = "GraphMode.Text"
            conv = None
        call = f"graph_all {gmode} {listed(text)}" if is_all else f"graph_single {gmode} false {listed(pos[0].encode())} {listed(text)}"
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        return f"{_wrap(call, conv)} ≡ Ok {listed(out_main)}"

    # ---- dep import
    if words[:2] == ["dep", "import"]:
        files = _bundle_files(text)
        has_json = "--json" in words or "--robot" in words
        quiet = "-q" in words or "--quiet" in words
        no_db = "--no-db" in words
        pos = [w for w in words[2:] if not w.startswith("-")]
        mode = _resolve_no_format(has_json, False, quiet, env_fmt)
        if mode == "quiet" and case["exit"] == 0:
            return None
        as_json = mode in ("json", "toon")
        who = env.get("USER", "").strip(WHITE) or "unknown"
        edges_bytes = files[pos[0]]
        issues_bytes = files[".beads/issues.jsonl"]
        call = (
            f"dep_import {now} {str(no_db).lower()} {str(as_json).lower()} "
            f"{listed(who.encode())} {listed(pos[0].encode())} {listed(edges_bytes)} {listed(issues_bytes)}"
        )
        out, file_after = after(case)
        if mode == "toon":
            return f"toon_updated ({call}) ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file_after)} }})"
        return f"{call} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file_after)} }})"

    # ---- stats / status
    if words[:1] in (["stats"], ["status"]):
        has_json = "--json" in words
        has_robot = "--robot" in words
        quiet = "-q" in words or "--quiet" in words
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        mode = _resolve_with_format(has_json, has_robot, quiet, fmt, env_fmt)
        if mode == "quiet" and case["exit"] == 0:
            return None
        as_json = mode in ("json", "toon")
        by_t = str("--by-type" in words).lower()
        by_p = str("--by-priority" in words).lower()
        by_a = str("--by-assignee" in words).lower()
        by_l = str("--by-label" in words).lower()
        call = f"stats {now} {str(as_json).lower()} {by_t} {by_p} {by_a} {by_l} {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- count
    if words[:1] == ["count"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        if mode == "quiet":
            return None
        by = _BY[words[words.index("--by") + 1]] if "--by" in words else ("GroupBy.Kind" if "--by-type" in words else "GroupBy.Plain")
        inc_closed = str("--include-closed" in words).lower()
        as_json = mode in ("json", "toon")
        ask = (
            f"(record {{ json = {str(as_json).lower()}; by = {by}; states = []; kinds = []; levels = []; "
            f"assignee = None; unassigned = false; include_closed = {inc_closed}; include_templates = false; "
            f"title_contains = None; exclude_labels = [] }})"
        )
        call = f"count {ask} {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- stale
    if words[:1] == ["stale"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        if mode == "quiet":
            return None
        days = int(words[words.index("--days") + 1]) if "--days" in words else 30
        as_json = mode in ("json", "toon")
        call = f"stale {now} {str(as_json).lower()} {days} false [] {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- coordination status
    if words[:2] == ["coordination", "status"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        mode = _resolve_with_format("--json" in words, "--robot" in words, "-q" in words, fmt, env_fmt)
        if mode == "quiet":
            return None
        as_json = mode in ("json", "toon")
        call = f"coordination_status {now} {ready_now} {str(as_json).lower()} 0 2 None None [] {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- scheduler
    if words[:1] == ["scheduler"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        mode = _resolve_with_format("--json" in words, "--robot" in words, "-q" in words, fmt, env_fmt)
        if mode == "quiet":
            return None
        limit = int(words[words.index("--limit") + 1]) if "--limit" in words else 0
        as_json = mode in ("json", "toon")
        call = f"schedule {now} {ready_now} {str(as_json).lower()} {limit} 512 false 2 {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- capacity exemptions
    if words[:2] == ["capacity", "exemptions"]:
        mode = _resolve_no_format("--json" in words, "--robot" in words, "-q" in words, env_fmt)
        if mode == "quiet":
            return None
        with_hist = str("--history" in words).lower()
        as_json = mode in ("json", "toon")
        call = f"capacity_exemptions {now} {str(as_json).lower()} {with_hist} None [] [] {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    # ---- audit log / summary / record / coordination
    if words[:2] == ["audit", "log"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        pos = [w for w in words[2:] if not w.startswith("-")]
        call = f"audit_log {str(mode in ('json', 'toon')).lower()} {listed(pos[0].encode())} [] {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    if words[:2] == ["audit", "summary"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        days = int(words[words.index("--days") + 1]) if "--days" in words else 30
        call = f"audit_summary {now} {str(mode in ('json', 'toon')).lower()} {days} []"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    if words[:2] == ["audit", "record"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        raw_stdin = env.get("stdin", "").encode()
        who = env.get("USER", "").strip(WHITE) or "unknown"
        call = f"audit_record {now} {str(mode in ('json', 'toon')).lower()} {listed(who.encode())} {listed(raw_stdin)} []"
        written = next(c for p, _, c in json.loads(files_part) if p == ".beads/interactions.jsonl").encode()
        return f"toon_written ({call}) ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"

    if words[:2] == ["audit", "coordination"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        raw_stdin = env.get("stdin", "").encode()
        seed = _coord_seed(raw_stdin)
        digest = hashlib.sha256(seed).hexdigest().encode()
        return f"audit_coord_toon {str(mode == 'toon').lower()} {listed(raw_stdin)} {listed(seed)} {listed(digest)} ≡ Some {listed(out_main)}"

    # ---- query list
    if words[:2] == ["query", "list"]:
        mode = _resolve_no_format("--json" in words, False, "-q" in words, env_fmt)
        if mode == "quiet":
            return None
        _, rows = _bundle_qrows(text) if "@bundle" in arguments else (text, [])
        call = f"query_list true {_named_list(rows)}"
        return f"toon ({call}) ≡ {listed(out_main)}" if mode == "toon" else f"{call} ≡ {listed(out_main)}"

    # ---- query run
    if words[:2] == ["query", "run"]:
        jsonl_bytes, rows = _bundle_qrows(text)
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        has_stats = "--stats" in words
        fields = words[words.index("--fields") + 1].encode() if "--fields" in words else None
        qname = words[2].encode()
        mode = _resolve_with_format("--json" in words, False, "-q" in words, fmt, env_fmt)
        flt = (
            "record { status = []; kind = []; assignee = None; unassigned = false; id = []; label = []; "
            "label_any = []; exclude_label = []; priority = []; priority_min = None; priority_max = None; "
            "title_contains = None; desc_contains = None; notes_contains = None; all = false; limit = None; "
            "offset = None; sort = None; reverse = false; deferred = false; overdue = false }"
        )
        rargs = (
            f"(record {{ filters = {flt}; long = false; pretty = false; tree = false; wrap = false; "
            f"stats = {str(has_stats).lower()}; mode = 2; fields = {_opt_bytes(fields)} }})"
        )
        call = f"query_run {now} {listed(qname)} {rargs} {_named_list(rows)} {listed(jsonl_bytes)}"
        conv = "toon_list" if (mode == "toon" and fields is None and not has_stats) else ("toon" if mode == "toon" else None)
        return f"{_wrap(call, conv)} ≡ Ok {listed(out_main)}"

    # ---- show (no-ID last-touched)
    if words[:1] == ["show"]:
        files = _bundle_files(text)
        lt = files[".beads/last-touched"].splitlines()[0].strip()
        call = f"show [] [ {listed(lt)} ] {listed(files['.beads/issues.jsonl'])}"
        return f"{_wrap(call, 'toon')} ≡ Ok {listed(out_main)}"

    # ---- slice-03 list / search / ready / blocked
    if words[:1] in (["list"], ["search"]):
        cmd = words[0]
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        has_stats = "--stats" in words
        quiet = "-q" in words
        mode = _resolve_with_format("--json" in words, False, quiet, fmt, env_fmt)
        if mode == "quiet":
            return None
        prios = [words[words.index("--priority") + 1]] if "--priority" in words else []
        fields = words[words.index("--fields") + 1].encode() if "--fields" in words else None
        limit = 0 if cmd == "list" else 50
        q = (
            f"(record {{ states = []; kinds = []; assignee = None; unassigned = false; ids = []; labels = []; "
            f"label_any = []; exclude_labels = []; priorities = {texts(prios)}; priority_min = None; priority_max = None; "
            f"title_contains = None; desc_contains = None; notes_contains = None; all = false; limit = {limit}; "
            f"offset = 0; sort = None; reverse = false; deferred = false; overdue = false; "
            f"fields = {_opt_bytes(fields)}; json = true }})"
        )
        call = f"list {now} {q} {listed(text)}" if cmd == "list" else f"search {now} {q} {listed(words[1].encode())} {listed(text)}"
        conv = "toon_list" if (mode == "toon" and cmd == "list" and fields is None and not has_stats) else ("toon" if mode == "toon" else None)
        return f"{_wrap(call, conv)} ≡ Ok {listed(out_main)}"

    if words[:1] == ["ready"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        mode = _resolve_with_format("--json" in words, "--robot" in words, "-q" in words, fmt, env_fmt)
        prios = [words[words.index("--priority") + 1]] if "--priority" in words else []
        brief = str("--brief" in words).lower()
        q = (
            f"(record {{ limit = 0; order = Order.Hybrid; deferred_too = false; assignee = None; unassigned = false; "
            f"labels = []; label_any = []; exclude_labels = []; kinds = []; priorities = {texts(prios)}; "
            f"parent = None; recursive = false; brief = {brief} }})"
        )
        call = f"ready {ready_now} {q} {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    if words[:1] == ["blocked"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else None
        mode = _resolve_with_format("--json" in words, "--robot" in words, "-q" in words, fmt, env_fmt)
        prios = [words[words.index("--priority") + 1]] if "--priority" in words else []
        q = f"(record {{ limit = 50; kinds = []; priorities = {texts(prios)}; labels = []; json = true }})"
        call = f"blocked {q} {listed(text)}"
        return f"{_wrap(call, 'toon' if mode == 'toon' else None)} ≡ Ok {listed(out_main)}"

    return None
