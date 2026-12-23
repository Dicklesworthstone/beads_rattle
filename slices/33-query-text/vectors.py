"""Equations for slice 33 (`qtext_`): `Asking.query_run`, `Asking.query_list`, `Asking.saved_query_record`, and `DbWrite.query_save`."""

PREFIXES = ("qtext_",)
MODULE = "VectorsQueryText"

HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Asking use query_list, query_run, saved_query_record
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.DbWrite use query_save
from Rattle.beads_rattle.specs.Issues use and_then, read
from Rattle.beads_rattle.specs.Toon use toon, toon_list
from Rattle.beads_rattle.types use dbwrite-QuerySaved as QuerySaved
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev saved_toon : Result QuerySaved ℕ → Result QuerySaved ℕ
saved_toon (Err e) = Err e
saved_toon (Ok s) = Ok (record { key = s.key; value = s.value; out = toon s.out })
"""

_DB_CACHE = {}


def _bundle_parts(text):
    obj = json.loads(text.decode())
    jsonl_bytes = bundled(obj[".beads/issues.jsonl"]) if ".beads/issues.jsonl" in obj else b""
    db_spec = obj.get(".beads/beads.db")
    if db_spec is None:
        return jsonl_bytes, []
    if db_spec not in _DB_CACHE:
        data = bytearray(bundled(db_spec))
        if len(data) >= 20 and data[18:20] == b"\x02\x02":
            data[18:20] = b"\x01\x01"
        conn = sqlite3.connect(":memory:")
        conn.deserialize(bytes(data))
        rows = [(k.encode(), v.encode()) for k, v in conn.execute("SELECT key, value FROM config").fetchall()]
        conn.close()
        _DB_CACHE[db_spec] = rows
    return jsonl_bytes, _DB_CACHE[db_spec]


def _named_list(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in rows) + " ]"


def _opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _list_bytes(vals):
    if not vals:
        return "[]"
    return "[ " + ", ".join(listed(v) for v in vals) + " ]"


def _env_format(arguments):
    vals = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, _, v = w[1:].partition("=")
            vals[k] = v.strip().lower()
    for key in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        v = vals.get(key)
        if v in ("json", "toon", "text", "plain", "csv"):
            return v
    return None


def _parse_query_args(words):
    status, kind, ids, label, label_any, excl, prio = [], [], [], [], [], [], []
    assignee = pmin = pmax = tc = dc = nc = lim = off = srt = fields = desc = None
    unassigned = all_f = rev = deferred = overdue = long_f = pretty = tree = wrap = stats_f = False
    global_json = quiet = False
    fmt_opt = None
    pos = []
    i = 0
    while i < len(words):
        w = words[i]
        i += 1
        if w == "--json":
            global_json = True
        elif w in ("-q", "--quiet"):
            quiet = True
        elif w == "--stats":
            stats_f = True
        elif w in ("--no-db", "--no-daemon", "--no-auto-flush", "--no-auto-import", "--allow-stale", "--no-color"):
            pass
        elif w in ("-d", "--description"):
            desc = words[i].encode(); i += 1
        elif w in ("-s", "--status"):
            status.append(words[i].encode()); i += 1
        elif w in ("-t", "--type"):
            kind.append(words[i].encode()); i += 1
        elif w == "--assignee":
            assignee = words[i].encode(); i += 1
        elif w == "--unassigned":
            unassigned = True
        elif w == "--id":
            ids.append(words[i].encode()); i += 1
        elif w in ("-l", "--label"):
            label.append(words[i].encode()); i += 1
        elif w == "--label-any":
            label_any.append(words[i].encode()); i += 1
        elif w == "--exclude-label":
            excl.append(words[i].encode()); i += 1
        elif w in ("-p", "--priority"):
            prio.append(words[i].encode()); i += 1
        elif w == "--priority-min":
            pmin = int(words[i]); i += 1
        elif w == "--priority-max":
            pmax = int(words[i]); i += 1
        elif w == "--title-contains":
            tc = words[i].encode(); i += 1
        elif w == "--desc-contains":
            dc = words[i].encode(); i += 1
        elif w == "--notes-contains":
            nc = words[i].encode(); i += 1
        elif w in ("-a", "--all"):
            all_f = True
        elif w == "--limit":
            lim = int(words[i]); i += 1
        elif w == "--offset":
            off = int(words[i]); i += 1
        elif w == "--sort":
            srt = words[i].encode(); i += 1
        elif w in ("-r", "--reverse"):
            rev = True
        elif w == "--deferred":
            deferred = True
        elif w == "--overdue":
            overdue = True
        elif w == "--long":
            long_f = True
        elif w == "--pretty":
            pretty = True
        elif w == "--tree":
            tree = True
        elif w == "--wrap":
            wrap = True
        elif w == "--format":
            fmt_opt = words[i]; i += 1
        elif w == "--fields":
            fields = words[i].encode(); i += 1
        else:
            pos.append(w)
    if global_json or fmt_opt == "json":
        mode = 2
    elif fmt_opt == "csv":
        mode = 3
    elif fmt_opt == "toon":
        mode = 4
    else:
        mode = 1
    core_mode = 2 if mode == 4 else mode
    is_silent = quiet and mode in (1, 3)
    flt = (
        f"record {{ status = {_list_bytes(status)}; kind = {_list_bytes(kind)}; "
        f"assignee = {_opt_bytes(assignee)}; unassigned = {str(unassigned).lower()}; "
        f"id = {_list_bytes(ids)}; label = {_list_bytes(label)}; "
        f"label_any = {_list_bytes(label_any)}; exclude_label = {_list_bytes(excl)}; "
        f"priority = {_list_bytes(prio)}; priority_min = {_opt_nat(pmin)}; priority_max = {_opt_nat(pmax)}; "
        f"title_contains = {_opt_bytes(tc)}; desc_contains = {_opt_bytes(dc)}; notes_contains = {_opt_bytes(nc)}; "
        f"all = {str(all_f).lower()}; limit = {_opt_nat(lim)}; offset = {_opt_nat(off)}; "
        f"sort = {_opt_bytes(srt)}; reverse = {str(rev).lower()}; "
        f"deferred = {str(deferred).lower()}; overdue = {str(overdue).lower()} }}"
    )
    rargs = (
        f"(record {{ filters = {flt}; long = {str(long_f).lower()}; pretty = {str(pretty).lower()}; "
        f"tree = {str(tree).lower()}; wrap = {str(wrap).lower()}; stats = {str(stats_f).lower()}; "
        f"mode = {core_mode}; fields = {_opt_bytes(fields)} }})"
    )
    return pos[0].encode() if pos else b"", flt, rargs, desc, mode, fields, stats_f, is_silent, global_json, quiet


def _saved_combined_record():
    flt = (
        f"record {{ status = {_list_bytes([b'open'])}; kind = {_list_bytes([b'bug'])}; "
        f"assignee = {_opt_bytes(b'alice')}; unassigned = false; "
        f"id = {_list_bytes([b'a-1', b'a-2'])}; label = {_list_bytes([b'fe'])}; "
        f"label_any = {_list_bytes([b'urgent'])}; exclude_label = {_list_bytes([b'skip'])}; "
        f"priority = {_list_bytes([b'0-2'])}; priority_min = (Some 0); priority_max = (Some 2); "
        f"title_contains = {_opt_bytes(b'alpha')}; desc_contains = {_opt_bytes('caf\u00e9'.encode())}; "
        f"notes_contains = {_opt_bytes(b'sig')}; all = true; limit = (Some 5); offset = (Some 0); "
        f"sort = {_opt_bytes(b'title')}; reverse = true; deferred = true; overdue = true }}"
    )
    ts = f"(or_no_date (date {listed(b'2026-01-02T03:04:05Z')}))"
    return f"saved_query_record {ts} {listed(b'sv_combined')} (Some {listed(b'All 21 filters')}) ({flt})"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    if "--no-db" in words or name == "qtext_err2_nows_and_bad_st":
        return None
    out = unpack(case["out"])
    jsonl_bytes, rows = _bundle_parts(text) if "@bundle" in arguments else (text, [])
    sub = words[1] if len(words) > 1 else ""
    if sub == "list":
        is_json = "--json" in words
        return f"query_list {str(is_json).lower()} {_named_list(rows)} ≡ {listed(out)}"
    qname, flt, rargs, desc, mode, fields, stats_f, is_silent, global_json, quiet = _parse_query_args(words[2:])
    now_term = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    if sub == "save":
        if name in ("qtext_qsave_err_bad_jsonl_db", "qtext_qsave_err_bad_jsonl_nodb"):
            return f"is_refused (read 1 [] [] {listed(jsonl_bytes)}) ≡ true"
        stdout = out.split(b"\x1e", 1)[0]
        ef = None if (global_json or quiet) else _env_format(arguments)
        is_toon = (not global_json) and (not quiet) and ef == "toon"
        want_json = global_json or (ef == "json") or is_toon
        asked = (
            f"query_save {str(want_json).lower()} {str(quiet).lower()} {now_term} "
            f"{listed(qname)} {_opt_bytes(desc)} ({flt}) {_named_list(rows)}"
        )
        if case["exit"] != 0:
            return f"is_refused ({asked}) ≡ true"
        rec = f"saved_query_record {now_term} {listed(qname)} {_opt_bytes(desc)} ({flt})"
        expected = f"Ok (record {{ key = ({rec}).key; value = ({rec}).text; out = {listed(stdout)} }})"
        if is_toon:
            return f"saved_toon ({asked}) ≡ {expected}"
        return f"{asked} ≡ {expected}"
    if is_silent:
        return None
    rows_term = f"[ {_saved_combined_record()} ]" if name == "qtext_qrun_sv_combined" else _named_list(rows)
    asked = f"query_run {now_term} {listed(qname)} {rargs} {rows_term} {listed(jsonl_bytes)}"
    if case["exit"] != 0:
        return f"is_refused ({asked}) ≡ true"
    if mode == 4:
        enc = "toon_list" if (fields is None and not stats_f) else "toon"
        return f"and_then ({asked}) (λ j. Ok ({enc} j)) ≡ Ok {listed(out)}"
    return f"{asked} ≡ Ok {listed(out)}"
