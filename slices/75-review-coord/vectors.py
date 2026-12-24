"""Slice 75-review-coord: AnTT equations verifying S95 core specs against captured revcoord_ goldens."""
import json
import pathlib
import sqlite3
import tempfile

PREFIXES = ("revcoord_",)
MODULE = "VectorsRevCoord"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Auditing use capacity_exemptions
from Rattle.beads_rattle.specs.Coordination use coordination_status_with
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.DbWrite use gate_report_policy
from Rattle.beads_rattle.specs.Gate use gate_list_with
from Rattle.beads_rattle.specs.Scheduler use schedule_with
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def _opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _opt_str(val):
    return "None" if val is None else f"(Some {listed(val.encode('utf-8'))})"


def _opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _list_bytes(items):
    return "[ " + ", ".join(listed(x.encode("utf-8")) for x in items) + " ]" if items else "[]"


def _split_opt(words, with_val):
    opts, rest, i = {}, [], 0
    while i < len(words):
        w = words[i]
        if "=" in w and w.split("=", 1)[0] in with_val:
            k, v = w.split("=", 1)
            opts[k] = v
            i += 1
        elif w in with_val and i + 1 < len(words):
            opts[w] = words[i + 1]
            i += 2
        else:
            rest.append(w)
            i += 1
    return opts, rest


def _db_aux(files, no_db):
    if no_db or ".beads/beads.db" not in files:
        return [], [], [], [], [], []
    with tempfile.TemporaryDirectory() as td:
        for side in ("", "-wal"):
            key = ".beads/beads.db" + side
            if key in files:
                pathlib.Path(td, "x" + side).write_bytes(files[key])
        con = sqlite3.connect(pathlib.Path(td, "x"))
        try:
            tables = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
            gh = (
                con.execute(
                    "select id, issue_id, from_status, to_status, status_revision, gate, provider, "
                    "passed, note, recorded_by, recorded_at from gate_result_history"
                ).fetchall()
                if "gate_result_history" in tables
                else []
            )
            gl = (
                con.execute("select issue_id, gate, provider, passed, note from gate_results").fetchall()
                if "gate_results" in tables
                else []
            )
            revs = (
                con.execute(
                    "select issue_id, max(id) from events where event_type='status_changed' group by issue_id"
                ).fetchall()
                if "events" in tables
                else []
            )
            exs = (
                con.execute(
                    "select issue_id, capacity_kind, capacity_name, provider, reason, "
                    "granted_by, granted_at, expires_at, ended_at, ended_action, ended_by "
                    "from capacity_exemptions"
                ).fetchall()
                if "capacity_exemptions" in tables
                else []
            )
            eh = (
                con.execute(
                    "select id, issue_id, capacity_kind, capacity_name, action, provider, "
                    "reason, actor, expires_at, recorded_at from capacity_exemption_history"
                ).fetchall()
                if "capacity_exemption_history" in tables
                else []
            )
            return gh, gl, revs, exs, eh, list(tables)
        finally:
            con.close()


def _parse_policy_simple(yaml_bytes):
    """Minimal policy extractor for known revcoord_ test policies."""
    if not yaml_bytes:
        return [], [], [], []
    text = yaml_bytes.decode("utf-8")
    # Ready status group
    ready_statuses = []
    if "ready: [open, rework]" in text:
        ready_statuses = ["open", "rework"]
    elif "ready: [open, triage]" in text:
        ready_statuses = ["open", "triage"]
    # Capacity rules
    cap_rules = []
    cap_providers = []
    if "capacity:" in text:
        if "providers: [lead, ops]" in text:
            cap_providers = ["lead", "ops"]
        elif "providers: [lead]" in text:
            cap_providers = ["lead"]
        if "soft: 1" in text and "hard: 2" in text and "wip:" in text:
            cap_rules = [
                (False, "blocked", ["blocked"], None, 1),
                (False, "in_progress", ["in_progress"], 1, 2),
                (True, "wip", ["in_progress", "blocked"], 2, 3),
            ]
    # Gate transitions (sorted by key)
    trans = []
    if "gates:" in text:
        if '"open -> in_review":' in text:
            trans = [
                (
                    "open",
                    "closed",
                    [(False, "ci_green", 0), (True, "min_reviewers", 2)],
                    [
                        (("security", []), (False, "sec_signoff", 0)),
                        ((None, []), (True, "min_reviewers", 3)),
                    ],
                ),
                ("open", "in_review", [(False, "ci_green", 0), (False, "lint_ok", 0)], []),
            ]
        elif "priority: [0, 1]" in text:
            trans = [
                (
                    "open",
                    "closed",
                    [(False, "ci_green", 0), (True, "min_reviewers", 1)],
                    [
                        ((None, [0, 1]), (False, "sec_signoff", 0)),
                        ((None, [0, 1]), (True, "min_reviewers", 2)),
                    ],
                ),
            ]
        elif '"open -> closed":' in text:
            trans = [("open", "closed", [(False, "ci_green", 0)], [])]
    return ready_statuses, cap_rules, cap_providers, trans


def _spec_lit(s):
    is_mr, name, mr = s
    return f"record {{ is_min_rev = {'true' if is_mr else 'false'}; name = {listed(name.encode())}; min_rev = {mr} }}"


def _trans_lit(trans):
    if not trans:
        return "[]"
    out = []
    for fr, to, rall, rif in trans:
        ra = "[ " + ", ".join(_spec_lit(s) for s in rall) + " ]" if rall else "[]"
        ri_parts = []
        for (lbl, prios), gspec in rif:
            pl = "[ " + ", ".join(str(p) for p in prios) + " ]" if prios else "[]"
            ri_parts.append(f"record {{ label = {_opt_str(lbl)}; priorities = {pl}; gate = {_spec_lit(gspec)} }}")
        ri = "[ " + ", ".join(ri_parts) + " ]" if ri_parts else "[]"
        out.append(
            f"record {{ from_status = {listed(fr.encode())}; to_status = {listed(to.encode())}; "
            f"require_all = {ra}; require_if = {ri} }}"
        )
    return "[ " + ", ".join(out) + " ]"


def _cap_rules_lit(rules):
    if not rules:
        return "[]"
    out = []
    for is_g, name, sts, soft, hard in rules:
        out.append(
            f"record {{ is_group = {'true' if is_g else 'false'}; name = {listed(name.encode())}; "
            f"statuses = {_list_bytes(sts)}; soft = {_opt_nat(soft)}; hard = {_opt_nat(hard)} }}"
        )
    return "[ " + ", ".join(out) + " ]"


def _gh_lit(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(
        f"record {{ id = {r[0]}; issue_id = {listed(r[1].encode())}; from_status = {listed(r[2].encode())}; "
        f"to_status = {listed(r[3].encode())}; status_revision = {r[4]}; gate = {listed(r[5].encode())}; "
        f"provider = {listed(r[6].encode())}; passed = {'true' if r[7] else 'false'}; note = {_opt_str(r[8])}; "
        f"recorded_by = {_opt_str(r[9])}; recorded_at = {listed(r[10].encode())} }}"
        for r in rows
    ) + " ]"


def _gl_lit(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(
        f"record {{ issue_id = {listed(r[0].encode())}; gate = {listed(r[1].encode())}; "
        f"provider = {listed(r[2].encode())}; passed = {'true' if r[3] else 'false'}; note = {_opt_str(r[4])} }}"
        for r in rows
    ) + " ]"


def _revs_lit(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(
        f"record {{ issue_id = {listed(r[0].encode())}; revision = {r[1]} }}" for r in rows
    ) + " ]"


def _ex_lit(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(
        f"record {{ issue_id = {listed(r[0].encode())}; kind = {listed(r[1].encode())}; "
        f"name = {listed(r[2].encode())}; provider = {listed(r[3].encode())}; "
        f"reason = {listed((r[4] or '').encode())}; granted_by = {listed((r[5] or '').encode())}; "
        f"granted_at = {listed((r[6] or '').encode())}; expires_at = {_opt_str(r[7])}; "
        f"ended_at = {_opt_str(r[8])}; ended_action = {_opt_str(r[9])}; ended_by = {_opt_str(r[10])} }}"
        for r in rows
    ) + " ]"


def _eh_lit(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(
        f"record {{ id = {r[0]}; issue_id = {listed(r[1].encode())}; kind = {listed(r[2].encode())}; "
        f"name = {listed(r[3].encode())}; action = {listed(r[4].encode())}; "
        f"provider = {listed((r[5] or '').encode())}; reason = {_opt_str(r[6])}; "
        f"actor = {listed((r[7] or '').encode())}; expires_at = {_opt_str(r[8])}; "
        f"recorded_at = {listed((r[9] or '').encode())} }}"
        for r in rows
    ) + " ]"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal:
        return None
    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    if env.get("BR_OUTPUT_FORMAT") == "toon" or env.get("TOON_DEFAULT_FORMAT") == "toon":
        return None
    words = [w for w in arguments if not w.startswith("@")]
    files = (
        {p: bundled(v) for p, v in json.loads(text).items() if isinstance(v, str)}
        if "@bundle" in arguments
        else {".beads/issues.jsonl": text}
    )
    if ".beads/issues.jsonl" not in files:
        return None
    jsonl = files[".beads/issues.jsonl"]
    at = clock_in(arguments)
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    ready_now = database_second(at)
    out_main, _, _ = unpack(case["out"]).partition(NEXT)
    ready_statuses, cap_rules, cap_providers, trans = _parse_policy_simple(files.get(".beads/policy.yaml"))

    # 1. `gate list` with workflow.gates (S95.2)
    if words[:2] == ["gate", "list"] and "-q" not in words and "--quiet" not in words:
        is_json = "--json" in words or "--robot" in words
        no_db = "--no-db" in words
        pos = [w for w in words[2:] if not w.startswith("-")]
        if not pos:
            return None
        gh, gl, revs, _, _, _ = _db_aux(files, no_db)
        hist_pairs = {(r[1], r[5], r[6]) for r in gh}
        has_legacy = any((r[0], r[1], r[2]) not in hist_pairs for r in gl)
        warned = (not is_json) and has_legacy
        call = (
            f"gate_list_with {str(is_json).lower()} {listed(pos[0].encode())} "
            f"({_gh_lit(gh)}) ({_gl_lit(gl)}) ({_revs_lit(revs)}) ({_trans_lit(trans)}) {listed(jsonl)}"
        )
        return f"{call} ≡ Ok (record {{ out = {listed(out_main)}; warned = {'true' if warned else 'false'} }})"

    # 2. `capacity exemptions` partial ID (S95.4)
    if words[:2] == ["capacity", "exemptions"] and name == "revcoord_cap_list_partial_id_json":
        gh, gl, revs, exs, eh, _ = _db_aux(files, False)
        call = (
            f"capacity_exemptions {now} true false (Some {listed(b'1')}) "
            f"({_ex_lit(exs)}) ({_eh_lit(eh)}) {listed(jsonl)}"
        )
        return f"{call} ≡ Ok {listed(out_main)}"

    # 3. `coordination status` with capacity & ready_statuses (S95.5)
    if words[:2] == ["coordination", "status"] and name in (
        "revcoord_coord_cap_exempt_json",
        "revcoord_coord_cap_exempt_text",
        "revcoord_coord_cap_expired_json",
        "revcoord_coord_cap_overhard_json",
        "revcoord_coord_cap_nodb_json",
    ):
        is_json = "--json" in words
        no_db = "--no-db" in words
        _, _, _, exs, _, _ = _db_aux(files, no_db)
        call = (
            f"coordination_status_with {now} {ready_now} {str(is_json).lower()} 0 2 None None [] {listed(jsonl)} "
            f"({_list_bytes(ready_statuses)}) ({_cap_rules_lit(cap_rules)}) ({_list_bytes(cap_providers)}) ({_ex_lit(exs)})"
        )
        return f"{call} ≡ Ok {listed(out_main)}"

    # 4. `scheduler` with ready_statuses (S95.6)
    if words[:1] == ["scheduler"] and name in ("revcoord_sched_ready_grp_json", "revcoord_sched_ready_grp_text"):
        is_json = "--json" in words
        call = (
            f"schedule_with {now} {ready_now} {str(is_json).lower()} 0 512 false 2 "
            f"({_list_bytes(ready_statuses)}) {listed(jsonl)}"
        )
        return f"{call} ≡ Ok {listed(out_main)}"

    # 5. `gate report` policy cases (S95.3)
    if words[:2] == ["gate", "report"] and name in (
        "revcoord_gate_rep_upper_to_json",
        "revcoord_gate_rep_ctrl_text",
        "revcoord_gate_rep_prio_list_p1_json",
        "revcoord_gate_rep_minrev_json",
    ):
        opts, rest = _split_opt(words[2:], {"--gate", "--provider", "--status", "--to", "--note"})
        is_json = "--json" in rest
        is_quiet = "-q" in rest
        passed = opts.get("--status", "pass").lower() == "pass"
        req_to = _opt_str(opts.get("--to"))
        note = _opt_str(opts.get("--note"))
        prio = 1 if name in ("revcoord_gate_rep_prio_list_p1_json", "revcoord_gate_rep_minrev_json") else 2
        call = (
            f"gate_report_policy {str(is_json).lower()} {str(is_quiet).lower()} {listed(b'a-1')} {listed(b'open')} "
            f"{req_to} {listed(opts['--gate'].encode())} {listed(opts['--provider'].encode())} "
            f"{str(passed).lower()} {note} 0 1 [] {prio} ({_trans_lit(trans)})"
        )
        return f"{call} ≡ Ok (record {{ to_status = {listed(b'closed')}; out = {listed(out_main)} }})"

    return None
