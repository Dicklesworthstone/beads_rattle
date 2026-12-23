PREFIXES = ("swarmed_",)
MODULE = "VectorsSwarm"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Auditing use
    audit_coord_answer, audit_coord_seed, audit_label_exists, audit_log, audit_record, audit_summary,
    capacity_exemptions, expires_class
from Rattle.beads_rattle.specs.Coordination use coordination_status, is_none_opt, opt_then
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Scheduler use schedule
from Rattle.beads_rattle.specs.Text use is_same
from RattleGenerated.Prelude use Err, None, Ok, Option, Result, Some
from std.Bool use Bool, cond, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev audit_coord_check : (is_json : Bool) (raw expected_seed hash : List ℕ) → Option (List ℕ)
audit_coord_check is_json raw expected_seed hash =
    opt_then (audit_coord_seed raw) λ seed.
      cond (is_same seed expected_seed) (Some (audit_coord_answer is_json hash)) None
"""


def _opt_bytes(val):
    return "None" if val is None else f"Some {listed(val)}"


def _opt_str(val):
    return "None" if val is None else f"Some {listed(val.encode())}"


def _db_tables(files, no_db):
    """Read auxiliary SQLite tables (capacity_exemptions, capacity_exemption_history, events) from bundle DB."""
    if no_db or ".beads/beads.db" not in files:
        return [], [], []
    with tempfile.TemporaryDirectory() as folder:
        for side in ("", "-wal"):
            key = ".beads/beads.db" + side
            if key in files:
                pathlib.Path(folder, "x" + side).write_bytes(files[key])
        con = sqlite3.connect(pathlib.Path(folder, "x"))
        try:
            tables = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
            exs = (
                con.execute(
                    "select issue_id, capacity_kind, capacity_name, provider, reason, "
                    "granted_by, granted_at, expires_at, ended_at, ended_action, ended_by "
                    "from capacity_exemptions"
                ).fetchall()
                if "capacity_exemptions" in tables
                else []
            )
            hist = (
                con.execute(
                    "select id, issue_id, capacity_kind, capacity_name, action, provider, "
                    "reason, actor, expires_at, recorded_at from capacity_exemption_history"
                ).fetchall()
                if "capacity_exemption_history" in tables
                else []
            )
            evs = (
                con.execute(
                    "select id, issue_id, event_type, actor, old_value, new_value, comment, "
                    "created_at, agent_name, harness, model from events"
                ).fetchall()
                if "events" in tables
                else []
            )
            return exs, hist, evs
        finally:
            con.close()


def _ex_term(rows):
    parts = []
    for r in rows:
        parts.append(
            f"record {{ issue_id = {listed(r[0].encode())}; kind = {listed(r[1].encode())}; "
            f"name = {listed(r[2].encode())}; provider = {listed(r[3].encode())}; "
            f"reason = {listed((r[4] or '').encode())}; granted_by = {listed((r[5] or '').encode())}; "
            f"granted_at = {listed((r[6] or '').encode())}; expires_at = {_opt_str(r[7])}; "
            f"ended_at = {_opt_str(r[8])}; ended_action = {_opt_str(r[9])}; ended_by = {_opt_str(r[10])} }}"
        )
    return "[ " + ", ".join(parts) + " ]" if parts else "[]"


def _hist_term(rows):
    parts = []
    for r in rows:
        parts.append(
            f"record {{ id = {r[0]}; issue_id = {listed(r[1].encode())}; kind = {listed(r[2].encode())}; "
            f"name = {listed(r[3].encode())}; action = {listed(r[4].encode())}; "
            f"provider = {listed((r[5] or '').encode())}; reason = {_opt_str(r[6])}; "
            f"actor = {listed((r[7] or '').encode())}; expires_at = {_opt_str(r[8])}; "
            f"recorded_at = {listed((r[9] or '').encode())} }}"
        )
    return "[ " + ", ".join(parts) + " ]" if parts else "[]"


def _ev_term(rows):
    parts = []
    for r in rows:
        parts.append(
            f"record {{ id = {r[0]}; issue_id = {listed(r[1].encode())}; kind = {listed(r[2].encode())}; "
            f"actor = {listed(r[3].encode())}; old_val = {_opt_str(r[4])}; new_val = {_opt_str(r[5])}; "
            f"comment = {_opt_str(r[6])}; created_raw = {listed(r[7].encode())}; "
            f"agent_name = {_opt_str(r[8])}; harness = {_opt_str(r[9])}; model = {_opt_str(r[10])} }}"
        )
    return "[ " + ", ".join(parts) + " ]" if parts else "[]"


def _norm_json(v):
    if isinstance(v, list):
        return [_norm_json(x) for x in v]
    if isinstance(v, dict):
        return {k: _norm_json(v[k]) for k in sorted(v.keys())}
    return v


def _coord_seed_bytes(raw_bytes):
    s = raw_bytes.decode("utf-8").strip()
    try:
        vals = [json.loads(s)]
    except ValueError:
        vals = [json.loads(line.strip()) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]
    return json.dumps([_norm_json(v) for v in vals], ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _split_opt(words, names):
    """Consume options with values (both `--opt val` and `--opt=val`), returning (found_dict, rest_words)."""
    found, rest = {}, []
    i = 0
    while i < len(words):
        w = words[i]
        k, eq, v = w.partition("=")
        if eq and k in names:
            found[k] = v
            i += 1
        elif w in names and i + 1 < len(words):
            found[w] = words[i + 1]
            i += 2
        else:
            rest.append(w)
            i += 1
    return found, rest


def _is_json_mode(words, env, opts):
    if "--json" in words or "--robot" in words:
        return True
    fmt = opts.get("--format")
    if fmt is not None:
        return fmt.lower() == "json"
    if "-q" in words or "--quiet" in words:
        return False
    env_fmt = env.get("BR_OUTPUT_FORMAT") or env.get("TOON_DEFAULT_FORMAT") or ""
    return env_fmt.lower() == "json"


def _is_quiet_silent(words, opts):
    if "-q" not in words and "--quiet" not in words:
        return False
    if "--json" in words or "--robot" in words:
        return False
    if opts.get("--format", "").lower() == "json":
        return False
    return True


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or "@tty" in arguments:
        return None
    if is_agreed_refusal and name != "swarmed_coord_text_trunc_unclassified":
        return None

    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    words = [w for w in arguments if not w.startswith("@")]
    files = (
        {path: bundled(val) for path, val in json.loads(text).items() if isinstance(val, str)}
        if "@bundle" in arguments
        else {".beads/issues.jsonl": text}
    )
    at = clock_in(arguments)
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    ready_now = database_second(at)
    out_raw = unpack(case["out"])
    out_main, _, files_part = out_raw.partition(NEXT)

    # ---- coordination status
    if words[:2] in (["coordination", "status"], ["coord", "status"]):
        if ".beads/issues.jsonl" not in files or name.endswith("_dirty_db"):
            return None
        opts, rest = _split_opt(words[2:], {"--reservations", "--agents", "--owner-kind", "--comments", "--format"})
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        owner_map = {"swarm-agent": 0, "human": 1, "unknown": 2}
        owner = owner_map[opts.get("--owner-kind", "swarm-agent")]
        comments = int(opts.get("--comments", "2"))
        in_dir = env.get("in", "")
        res_opt, agents_opt = None, None
        if "--reservations" in opts:
            p = (f"{in_dir}/{opts['--reservations']}" if in_dir else opts["--reservations"])
            if p not in files:
                return None
            res_opt = files[p]
        if "--agents" in opts:
            p = (f"{in_dir}/{opts['--agents']}" if in_dir else opts["--agents"])
            if p not in files:
                return None
            agents_opt = files[p]
        call = (
            f"coordination_status {now} {ready_now} {str(is_json).lower()} {owner} {comments} "
            f"({_opt_bytes(res_opt)}) ({_opt_bytes(agents_opt)}) [] {listed(files['.beads/issues.jsonl'])}"
        )
        if case["exit"] == 0 and not is_agreed_refusal:
            return f"{call} ≡ Ok {listed(out_main)}"
        return f"is_refused ({call}) ≡ true"

    # ---- scheduler
    if words[:1] in (["scheduler"], ["schedule"]):
        if ".beads/issues.jsonl" not in files or name.endswith("_dirty_db"):
            return None
        opts, rest = _split_opt(words[1:], {"--limit", "--candidate-limit", "--stale-claim-hours", "--format"})
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        limit = int(opts.get("--limit", "0"))
        cand_limit = int(opts.get("--candidate-limit", "512"))
        hours_raw = int(opts.get("--stale-claim-hours", "2"))
        neg_hours = hours_raw < 0
        stale_hours = 0 if neg_hours else hours_raw
        call = (
            f"schedule {now} {ready_now} {str(is_json).lower()} {limit} {cand_limit} "
            f"{str(neg_hours).lower()} {stale_hours} {listed(files['.beads/issues.jsonl'])}"
        )
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out_main)}"
        return f"is_refused ({call}) ≡ true"

    # ---- capacity exemptions
    if words[:2] == ["capacity", "exemptions"]:
        if ".beads/issues.jsonl" not in files:
            return None
        opts, rest = _split_opt(words[2:], {"--format"})
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        with_hist = "--history" in rest
        no_db = "--no-db" in rest
        pos = [w for w in rest if not w.startswith("-")]
        asked_id = pos[0].encode() if pos else None
        exs, hist, _ = _db_tables(files, no_db)
        call = (
            f"capacity_exemptions {now} {str(is_json).lower()} {str(with_hist).lower()} "
            f"({_opt_bytes(asked_id)}) ({_ex_term(exs)}) ({_hist_term(hist)}) {listed(files['.beads/issues.jsonl'])}"
        )
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out_main)}"
        return f"is_refused ({call}) ≡ true"

    # ---- capacity exempt / renew `--expires` classification (DISC-068)
    if words[:2] in (["capacity", "exempt"], ["capacity", "renew"]):
        opts, _ = _split_opt(words[2:], {"--status", "--group", "--provider", "--reason", "--expires"})
        if "--expires" not in opts:
            return None
        exp = opts["--expires"]
        expected = 0 if exp == "bogus" else (1 if exp.startswith(("+", "-")) or "T" in exp else 2)
        return f"expires_class {now} (Some {listed(exp.encode())}) ≡ {expected}"

    # ---- audit log
    if words[:2] == ["audit", "log"]:
        if ".beads/issues.jsonl" not in files:
            return None
        opts, rest = _split_opt(words[2:], {"--format"})
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        no_db = "--no-db" in rest
        pos = [w for w in rest if not w.startswith("-")]
        if not pos:
            return None
        _, _, evs = _db_tables(files, no_db)
        call = f"audit_log {str(is_json).lower()} {listed(pos[0].encode())} ({_ev_term(evs)}) {listed(files['.beads/issues.jsonl'])}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out_main)}"
        return f"is_refused ({call}) ≡ true"

    # ---- audit summary
    if words[:2] == ["audit", "summary"]:
        opts, rest = _split_opt(words[2:], {"--days", "--format"})
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        no_db = "--no-db" in rest
        days = int(opts.get("--days", "30"))
        _, _, evs = _db_tables(files, no_db)
        call = f"audit_summary {now} {str(is_json).lower()} {days} ({_ev_term(evs)})"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out_main)}"
        return f"is_refused ({call}) ≡ true"

    # ---- audit record --stdin
    if words[:2] == ["audit", "record"]:
        opts, rest = _split_opt(words[2:], {"--kind", "--actor", "--issue-id", "--model", "--prompt", "--response", "--error", "--tool-name", "--exit-code", "--format"})
        if "--stdin" not in rest:
            return None
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        raw_stdin = env.get("stdin", "").encode()
        who = opts.get("--actor") or env.get("BD_ACTOR") or env.get("USER") or "unknown"
        existing = files.get(".beads/interactions.jsonl", b"")
        call = f"audit_record {now} {str(is_json).lower()} {listed(who.encode())} {listed(raw_stdin)} {listed(existing)}"
        if case["exit"] == 0:
            written = next(content for path, _, content in json.loads(files_part) if path == ".beads/interactions.jsonl").encode()
            return f"{call} ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"
        return f"is_refused ({call}) ≡ true"

    # ---- audit coordination --stdin
    if words[:2] == ["audit", "coordination"]:
        opts, rest = _split_opt(words[2:], {"--command", "--format"})
        if "--stdin" not in rest:
            return None
        if case["exit"] == 0 and _is_quiet_silent(rest, opts):
            return None
        is_json = _is_json_mode(rest, env, opts)
        raw_stdin = env.get("stdin", "").encode()
        if case["exit"] != 0:
            return f"is_none_opt (audit_coord_seed {listed(raw_stdin)}) ≡ true"
        seed = _coord_seed_bytes(raw_stdin)
        digest = hashlib.sha256(seed).hexdigest().encode()
        return f"audit_coord_check {str(is_json).lower()} {listed(raw_stdin)} {listed(seed)} {listed(digest)} ≡ Some {listed(out_main)}"

    # ---- audit label
    if words[:2] == ["audit", "label"]:
        opts, rest = _split_opt(words[2:], {"--label", "--reason", "--format"})
        pos = [w for w in rest if not w.startswith("-")]
        if not pos or "--label" not in opts or not opts["--label"].strip():
            return None
        existing = files.get(".beads/interactions.jsonl", b"")
        return f"audit_label_exists {listed(pos[0].encode())} {listed(existing)} ≡ false"

    return None
