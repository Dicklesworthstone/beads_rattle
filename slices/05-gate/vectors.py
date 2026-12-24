PREFIXES = ("gated_",)
MODULE = "VectorsGate"
import zlib as _s05_v_zlib
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Epic use epic_close_eligible, epic_status
from Rattle.beads_rattle.specs.Gate use gate_list
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

# Cases decided by the shell/database-merge/environment alone, not the core spec on issues.jsonl directly.
_SHELL_ONLY = (
    "gated_report_",
    "gated_list_dirty_",
    "gated_list_newer_",
    "gated_list_no_file_",
    "gated_list_old_schema_",
    "gated_list_import_keeps_",
    "gated_list_no_tracker",
    "gated_list_routes_",
    "gated_epic_status_db_",
    "gated_epic_status_routes_",
    "gated_epic_close_db_",
    "gated_epic_close_routes_",
    "gated_epic_close_no_file_",
)


def _opt_text(val):
    return "None" if val is None else f"(Some {listed(val.encode('utf-8'))})"


def _history_lit(rows):
    if not rows:
        return "[]"
    items = []
    for row in rows:
        rid, iid, fr, to, rev, gate, prov, passed, note, rec_by, rec_at = row
        items.append(
            f"record {{ id = {rid}; issue_id = {listed(iid.encode('utf-8'))}; "
            f"from_status = {listed(fr.encode('utf-8'))}; to_status = {listed(to.encode('utf-8'))}; "
            f"status_revision = {rev}; gate = {listed(gate.encode('utf-8'))}; "
            f"provider = {listed(prov.encode('utf-8'))}; passed = {'true' if passed else 'false'}; "
            f"note = {_opt_text(note)}; recorded_by = {_opt_text(rec_by)}; "
            f"recorded_at = {listed(rec_at.encode('utf-8'))} }}"
        )
    return "[ " + ", ".join(items) + " ]"


def _legacy_lit(rows):
    if not rows:
        return "[]"
    items = []
    for row in rows:
        iid, gate, prov, passed, note = row
        items.append(
            f"record {{ issue_id = {listed(iid.encode('utf-8'))}; gate = {listed(gate.encode('utf-8'))}; "
            f"provider = {listed(prov.encode('utf-8'))}; passed = {'true' if passed else 'false'}; "
            f"note = {_opt_text(note)} }}"
        )
    return "[ " + ", ".join(items) + " ]"


def _read_bundle_gates(bundle_bytes, no_db):
    """Extract issues.jsonl bytes, gate_result_history rows, and gate_results rows from a @bundle."""
    files = json.loads(bundle_bytes.decode("utf-8"))
    if ".beads/issues.jsonl" not in files:
        return None
    jsonl_entry = files[".beads/issues.jsonl"]
    if jsonl_entry.startswith("stored:"):
        kind, _, rest = jsonl_entry[7:].partition("/")
        fname = rest.partition("@")[0]
        jsonl_bytes = gzip.decompress(base64.b64decode(DATABASES[kind][fname].removeprefix("gz:")))
    elif jsonl_entry.startswith("hex:"):
        jsonl_bytes = bytes.fromhex(jsonl_entry[4:])
    elif jsonl_entry.startswith("zhex:"):
        jsonl_bytes = _s05_v_zlib.decompress(bytes.fromhex(jsonl_entry[5:]))
    else:
        jsonl_bytes = jsonl_entry.encode("utf-8")
    if no_db or ".beads/beads.db" not in files:
        return jsonl_bytes, [], []
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for path, data in files.items():
            if not path.startswith(".beads/beads.db"):
                continue
            fname = path.removeprefix(".beads/")
            if data.startswith("stored:"):
                kind, _, rest = data[7:].partition("/")
                src = rest.partition("@")[0]
                raw = gzip.decompress(base64.b64decode(DATABASES[kind][src].removeprefix("gz:")))
            elif data.startswith("hex:"):
                raw = bytes.fromhex(data[4:])
            elif data.startswith("zhex:"):
                raw = _s05_v_zlib.decompress(bytes.fromhex(data[5:]))
            else:
                raw = data.encode("utf-8")
            (p / fname).write_bytes(raw)
        db = sqlite3.connect(str(p / "beads.db"))
        hist = db.execute(
            "SELECT id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at "
            "FROM gate_result_history"
        ).fetchall()
        leg = db.execute("SELECT issue_id, gate, provider, passed, note FROM gate_results").fetchall()
        db.close()
    return jsonl_bytes, hist, leg


def _clock_expr(arguments):
    at = NOW
    nanos = 0
    for word in arguments:
        if word.startswith("@clock="):
            raw = word[7:]
            sec, _, frac = raw.partition(".")
            at = int(sec)
            nanos = int((frac + "000000000")[:9]) if frac else 0
    dt = datetime.datetime.fromtimestamp(at, datetime.timezone.utc)
    if nanos:
        frac = f".{nanos:09d}".rstrip("0")
    else:
        frac = ""
    shown = dt.strftime("%Y-%m-%dT%H:%M:%S") + frac + "Z"
    return f"(or_no_date (date {listed(shown.encode('utf-8'))}))"


def _actor_of(arguments, bundle_bytes):
    actor = None
    i = 0
    while i < len(arguments):
        if arguments[i] == "--actor" and i + 1 < len(arguments):
            actor = arguments[i + 1]
            i += 2
            continue
        i += 1
    if actor is not None:
        return actor.encode("utf-8")
    if "@bundle" in arguments:
        files = json.loads(bundle_bytes.decode("utf-8"))
        cfg = files.get(".beads/config.yaml", "")
        for line in cfg.splitlines():
            if line.startswith("actor: "):
                return line[7:].strip().encode("utf-8")
    return b"unknown"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or name.startswith(_SHELL_ONLY):
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words or "--robot" in words
    is_quiet = "-q" in words or "--quiet" in words
    # Plain-text -q drops stdout; @tty turns \n into \r\n (shell alone).
    if ("@tty" in arguments) or (is_quiet and not is_json):
        return None
    # The format that a variable chooses is the shell's (slice 16): tested on the running program (join-7)
    if any(w.startswith(("@BR_OUTPUT_FORMAT=", "@TOON_DEFAULT_FORMAT=")) for w in arguments):
        return None
    no_db = "--no-db" in words

    if words[:2] == ["gate", "list"]:
        if "@bundle" in arguments:
            extracted = _read_bundle_gates(text, no_db)
            if extracted is None:
                return None
            jsonl_bytes, hist, leg = extracted
        else:
            jsonl_bytes, hist, leg = text, [], []
        if len(jsonl_bytes) > LIMIT:
            return None
        # Positional ID is the first non-option word after "gate", "list"
        pos = [w for w in words[2:] if not w.startswith("-")]
        if len(pos) != 1:
            return None
        asked_id = pos[0].encode("utf-8")
        call_expr = f"gate_list {str(is_json).lower()} {listed(asked_id)} {_history_lit(hist)} {_legacy_lit(leg)} {listed(jsonl_bytes)}"
        if case["exit"] == 0:
            out = unpack(case["out"])
            # Check whether legacy warning should fire in text mode
            hist_pairs = {(r[5], r[6]) for r in hist if r[1].lower() == pos[0].lower()}
            rem_leg = [r for r in leg if r[0].lower() == pos[0].lower() and (r[1], r[2]) not in hist_pairs]
            warned = str((not is_json) and bool(rem_leg)).lower()
            return f"{call_expr} ≡ Ok (record {{ out = {listed(out)}; warned = {warned} }})"
        return f"is_refused ({call_expr}) ≡ true"

    if words[:2] == ["epic", "status"]:
        if "@bundle" in arguments or len(text) > LIMIT:
            return None
        elig_only = "--eligible-only" in words
        call_expr = f"epic_status {str(is_json).lower()} {str(elig_only).lower()} {listed(text)}"
        if case["exit"] == 0:
            return f"{call_expr} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({call_expr}) ≡ true"

    if words[:2] == ["epic", "close-eligible"]:
        if "@bundle" in arguments:
            files = json.loads(text.decode("utf-8"))
            if ".beads/issues.jsonl" not in files:
                return None
            jsonl_bytes = files[".beads/issues.jsonl"].encode("utf-8")
        else:
            jsonl_bytes = text
        if len(jsonl_bytes) > LIMIT:
            return None
        dry_run = "--dry-run" in words
        comment = None
        i = 2
        while i < len(words):
            if words[i] == "--transition-comment" and i + 1 < len(words):
                comment = words[i + 1]
                i += 2
                continue
            i += 1
        actor = _actor_of(arguments, text)
        clk = _clock_expr(arguments)
        call_expr = (
            f"epic_close_eligible {clk} {str(no_db).lower()} {str(is_json).lower()} {str(dry_run).lower()} "
            f"{listed(actor)} {_opt_text(comment)} {listed(jsonl_bytes)}"
        )
        if case["exit"] == 0:
            out, file_after_bytes = after(case)
            # When nothing was written, issues.jsonl is unchanged in the oracle bundle: after(case) returns None if mode != "600" or unchanged!
            # Check directly against input jsonl_bytes and mode to match `file : Option (List ℕ)`
            _, _, files_json = unpack(case["out"]).partition(NEXT)
            entry = next(item for item in json.loads(files_json) if item[0] == ".beads/issues.jsonl")
            written_file = None if (entry[1] != "600" and entry[2].encode("utf-8") == jsonl_bytes) else entry[2].encode("utf-8")
            return f"{call_expr} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(written_file)} }})"
        return f"is_refused ({call_expr}) ≡ true"

    return None
