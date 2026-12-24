"""Slice 74-review-counts (`revcnt_`): spec equations verifying all reviewed and fixed core specs."""
import sqlite3
import tempfile

PREFIXES = ("revcnt_",)
MODULE = "VectorsReviewCounts"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Auditing use audit_log_with, audit_summary
from Rattle.beads_rattle.specs.Counting use count, stale
from Rattle.beads_rattle.specs.Figures use stats, stats_db
from Rattle.beads_rattle.specs.GitRead use stats_full
from Rattle.beads_rattle.specs.Lint use changelog, lint
from Rattle.beads_rattle.specs.Panels use audit_log_rich, stats_rich
from Rattle.beads_rattle.types use counting-GroupBy as GroupBy
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev map_ok : {A B : Type 0} → (A → B) → Result A ℕ → Result B ℕ
map_ok f (Ok x) = Ok (f x)
map_ok _ (Err n) = Err n
"""

_DAYS_TO_1970 = 865565


def _date_term(at_ns, with_shown=False):
    secs, nanos = divmod(at_ns, 10**9)
    shown = listed(shown_at(at_ns)) if with_shown else "[]"
    return f"(record {{ at = {_DAYS_TO_1970 * 86400 + secs}; nanos = {nanos}; shown = {shown} }})"


def _opt_str(val):
    return "None" if val is None else f"Some {listed(val.encode())}"


def _opt_bytes(val):
    return "None" if val is None else f"Some {listed(val)}"


def _opt_nat(val):
    return "None" if val is None else f"Some {val}"


def _split_eq(args):
    out = []
    for word in args:
        if word.startswith("--") and "=" in word:
            k, _, v = word.partition("=")
            out.extend([k, v])
        else:
            out.append(word)
    return out


def _cap_term(c):
    return (
        f"record {{ name = {listed(c['name'].encode())}; kind = {listed(c['kind'].encode())}; "
        f"scope = {listed(c['scope'].encode())}; scope_key = {_opt_str(c.get('scope_key'))}; "
        f"counted = {c['counted']}; agg_excluded = {_opt_nat(c.get('agg_excluded'))}; "
        f"exempt = {_opt_nat(c.get('exempt'))}; soft = {_opt_nat(c.get('soft'))}; "
        f"hard = {_opt_nat(c.get('hard'))}; counting_mode = {listed(c['counting_mode'].encode())}; "
        f"policy_path = {listed(c['policy_path'].encode())} }}"
    )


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


def _bundle_files(text):
    return {k: bundled(v) for k, v in json.loads(text).items() if isinstance(v, str)}


def _db_events_from_bundle(files):
    if ".beads/beads.db" not in files:
        return []
    with tempfile.TemporaryDirectory() as folder:
        for side in ("", "-wal"):
            key = ".beads/beads.db" + side
            if key in files:
                pathlib.Path(folder, "x" + side).write_bytes(files[key])
        con = sqlite3.connect(pathlib.Path(folder, "x"))
        try:
            tables = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
            if "events" not in tables:
                return []
            return con.execute(
                "select id, issue_id, event_type, actor, old_value, new_value, comment, "
                "created_at, agent_name, harness, model from events"
            ).fetchall()
        finally:
            con.close()


def _db_issues_jsonl(files):
    """Extract DB issues as minimal JSONL for `stats_db` vector checks on DB-only negative lead times."""
    if ".beads/beads.db" not in files:
        return b""
    with tempfile.TemporaryDirectory() as folder:
        for side in ("", "-wal"):
            key = ".beads/beads.db" + side
            if key in files:
                pathlib.Path(folder, "x" + side).write_bytes(files[key])
        con = sqlite3.connect(pathlib.Path(folder, "x"))
        try:
            rows = con.execute(
                "select id, title, status, priority, issue_type, created_at, updated_at, closed_at from issues"
            ).fetchall()
        finally:
            con.close()
    lines = []
    for r in rows:
        obj = {
            "id": r[0], "title": r[1], "status": r[2], "priority": r[3],
            "issue_type": r[4], "created_at": r[5], "updated_at": r[6],
        }
        if r[7] is not None:
            obj["closed_at"] = r[7]
        lines.append(json.dumps(obj, separators=(",", ":")))
    return ("\n".join(lines) + ("\n" if lines else "")).encode()


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal:
        return None
    out = unpack(case["out"])
    if NEXT in out:
        out = out.partition(NEXT)[0]
    now_ns = clock_in(arguments)
    now_plain = _date_term(now_ns, with_shown=False)
    now_shown = _date_term(now_ns, with_shown=True)

    # 1. Fixed DB-sourced negative lead time cases (S27.2)
    if name in ("revcnt_stats_db_neg_lead_json", "revcnt_stats_db_neg_lead_text", "revcnt_stats_db_neg36_json", "revcnt_stats_db_neg36_text"):
        files = _bundle_files(text)
        db_text = _db_issues_jsonl(files)
        is_json = "--json" in arguments
        return f"stats_db {now_plain} {str(is_json).lower()} false false false false {listed(db_text)} ≡ Ok {listed(out)}"

    # 2. Fixed capacity occupancy stats cases (S27.4 / S52.8)
    if name in ("revcnt_stats_cap_json", "revcnt_stats_cap_text"):
        files = _bundle_files(text)
        jtext = files[".beads/issues.jsonl"]
        caps = [_cap_term({
            "name": "in_progress", "kind": "status", "scope": "repository", "counted": 1,
            "hard": 2, "counting_mode": "all", "policy_path": "workflow.capacity.statuses.in_progress",
        })]
        is_json = "--json" in arguments
        return f"stats_full {now_plain} {str(is_json).lower()} false false false false None [ {', '.join(caps)} ] false {listed(jtext)} ≡ Ok {listed(out)}"

    if name in ("revcnt_stats_cap_full_json", "revcnt_stats_cap_full_text", "revcnt_stats_cap_full_tty"):
        files = _bundle_files(text)
        jtext = files[".beads/issues.jsonl"]
        caps = [
            _cap_term({
                "name": "in_progress", "kind": "status", "scope": "repository", "counted": 1,
                "soft": 1, "hard": 2, "counting_mode": "all", "policy_path": "workflow.capacity.statuses.in_progress",
            }),
            _cap_term({
                "name": "active", "kind": "group", "scope": "repository", "counted": 2,
                "hard": 1, "counting_mode": "all", "policy_path": "workflow.capacity.groups.active",
            }),
        ]
        if name == "revcnt_stats_cap_full_tty":
            base = f"(stats_full {now_plain} true false false false false None [ {', '.join(caps)} ] false {listed(jtext)})"
            return f"map_ok (stats_rich true 80) {base} ≡ Ok {listed(out.replace(b'\r\n', b'\n'))}"
        is_json = "--json" in arguments
        return f"stats_full {now_plain} {str(is_json).lower()} false false false false None [ {', '.join(caps)} ] false {listed(jtext)} ≡ Ok {listed(out)}"

    # 3. Fixed audit log partial ID & TTY timestamp cases (S30.9 / S52.8)
    if name in ("revcnt_audit_log_partial_id", "revcnt_audit_log_upper_id", "revcnt_audit_log_tty", "revcnt_audit_log_partial_tty", "revcnt_audit_log_small_json", "revcnt_audit_log_small_text"):
        files = _bundle_files(text)
        jtext = files[".beads/issues.jsonl"]
        evs = _db_events_from_bundle(files)
        raw_id = [w for w in arguments if not w.startswith("@") and w not in ("audit", "log", "--json")][0]
        if "@tty" in arguments:
            aj = f"(audit_log_with {listed(b'zz')} true {listed(raw_id.encode())} ({_ev_term(evs)}) {listed(jtext)})"
            return f"map_ok (audit_log_rich true 80 {listed(raw_id.encode())}) {aj} ≡ Ok {listed(out.replace(b'\r\n', b'\n'))}"
        is_json = "--json" in arguments
        return f"audit_log_with {listed(b'zz')} {str(is_json).lower()} {listed(raw_id.encode())} ({_ev_term(evs)}) {listed(jtext)} ≡ Ok {listed(out)}"

    if name in ("revcnt_audit_log_prefix_prio", "revcnt_audit_log_ambig_err", "revcnt_audit_log_ws", "revcnt_audit_log_nodb"):
        raw_id = [w for w in arguments if not w.startswith("@") and w not in ("audit", "log", "--json", "--no-db")][0]
        call = f"audit_log_with {listed(b'zz')} true {listed(raw_id.encode())} [] {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # 4. Fixed audit summary chrono overflow & date window cases (S30.10)
    if name in ("revcnt_audit_sum_d0_json", "revcnt_audit_sum_d1_json", "revcnt_audit_sum_d30_text", "revcnt_audit_sum_d365_json", "revcnt_audit_sum_days_max_ok", "revcnt_audit_sum_days_ovf_err", "revcnt_audit_sum_huge_days_err"):
        files = _bundle_files(text)
        evs = _db_events_from_bundle(files)
        words = _split_eq([w for w in arguments if not w.startswith("@")])
        days = int(words[words.index("--days") + 1]) if "--days" in words else 30
        is_json = "--json" in words
        call = f"audit_summary {now_plain} {str(is_json).lower()} {days} ({_ev_term(evs)})"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # Skip bundles / tty / large texts for remaining non-bundle core checks
    if "@bundle" in arguments or "@tty" in arguments or len(text) > LIMIT:
        return None
    if any(a.startswith("@BR_OUTPUT_FORMAT=") or a.startswith("@TOON_DEFAULT_FORMAT=") for a in arguments):
        return None
    words = _split_eq([w for w in arguments if not w.startswith("@")])
    cmd, rest = words[0], words[1:]
    if "-q" in rest or "--quiet" in rest:
        return None

    # 5. Fixed changelog Unicode custom type capitalization & --since cases (S28.7 / S94.5)
    if cmd == "changelog" and "--since-tag" not in rest and "--since-commit" not in rest:
        is_json = "--json" in rest or "--robot" in rest
        since = rest[rest.index("--since") + 1].encode() if "--since" in rest else None
        call = f"changelog {now_shown} true {str(is_json).lower()} false ({_opt_bytes(since)}) {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # 6. Small count cases (S94.1)
    if cmd == "count":
        is_json = "--json" in rest
        by = "GroupBy.Plain"
        if "--by" in rest and "--by-priority" in rest:
            by = "GroupBy.Conflict"
        elif "--by" in rest:
            m = {"status": "Status", "priority": "Priority", "type": "Kind", "assignee": "Assignee", "label": "Label"}
            by = "GroupBy." + m[rest[rest.index("--by") + 1]]
        levels = []
        title = None
        i = 0
        while i < len(rest):
            if rest[i] == "--priority":
                levels.append(rest[i + 1].encode())
                i += 2
            elif rest[i] == "--title-contains":
                title = rest[i + 1].encode()
                i += 2
            else:
                i += 1
        ask = (
            f"(record {{ json = {str(is_json).lower()}; by = {by}; states = []; kinds = []; "
            f"levels = {texts([x.decode() for x in levels])}; assignee = None; unassigned = false; "
            f"include_closed = {str('--include-closed' in rest).lower()}; include_templates = false; "
            f"title_contains = {_opt_bytes(title)}; exclude_labels = [] }})"
        )
        call = f"count {ask} {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # 7. Small stats cases (S94.2)
    if cmd in ("stats", "status") and "--format" not in rest:
        is_json = "--json" in rest or "--robot" in rest
        call = f"stats {now_plain} {str(is_json).lower()} false false false false {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # 8. Small stale cases (S94.3)
    if cmd == "stale":
        is_json = "--json" in rest
        days, neg = 30, False
        states = []
        i = 0
        while i < len(rest):
            if rest[i] == "--days":
                raw_d = rest[i + 1]
                neg = raw_d.startswith("-") and int(raw_d) != 0
                days = abs(int(raw_d))
                i += 2
            elif rest[i] == "--status":
                states.append(rest[i + 1])
                i += 2
            else:
                i += 1
        call = f"stale {now_plain} {str(is_json).lower()} {days} {str(neg).lower()} {texts(states)} {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    # 9. Small lint cases (S94.6)
    if cmd == "lint":
        is_json = "--json" in rest
        kind = None
        status = None
        ids = []
        i = 0
        while i < len(rest):
            if rest[i] in ("--type", "-t"):
                kind = rest[i + 1].encode()
                i += 2
            elif rest[i] in ("--status", "-s"):
                status = rest[i + 1].encode()
                i += 2
            elif rest[i] in ("--json", "--no-db"):
                i += 1
            else:
                ids.append(rest[i])
                i += 1
        call = f"lint {str(is_json).lower()} false ({_opt_bytes(kind)}) ({_opt_bytes(status)}) {texts(ids)} {listed(text)}"
        if case["exit"] in (0, 1):
            return f"{call} ≡ Ok (record {{ text = {listed(out)}; status = {case['exit']} }})"
        return f"is_refused ({call}) ≡ true"

    return None
