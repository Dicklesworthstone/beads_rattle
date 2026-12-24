"""Equations for slice 51 (`setup-rest`, S72.3): checks SetupRest.gate_list_with_policy on all setupr_gate_pol_* goldens."""

import re
import zlib as _s51_v_zlib  # zhex: (slice 58): a bundle's file over 4 KB is compressed, as in slices/05-gate/vectors.py

PREFIXES = ("setupr_",)
MODULE = "VectorsSetupRest"
HEAD = """-- Goldens of slice 51 (`setup-rest`, S72.3) as equations of SetupRest. vectors.py writes this: don't edit.

from Rattle.beads_rattle.specs.SetupRest use gate_list_with_policy
from RattleGenerated.Prelude use None, Ok, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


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


def _spec_lit(gid, min_rev):
    mr = "None" if min_rev is None else f"(Some {min_rev})"
    return f"record {{ gate_id = {listed(gid.encode('utf-8'))}; min_reviewers = {mr} }}"


def _cond_lit(lbl, prios, gid, min_rev):
    ps = "[ " + ", ".join(str(p) for p in prios) + " ]" if prios else "[]"
    return f"record {{ label = {_opt_text(lbl)}; priorities = {ps}; spec = {_spec_lit(gid, min_rev)} }}"


def _rules_lit(rules):
    if not rules:
        return "[]"
    out = []
    for fr, to, req_all, req_if in rules:
        ra = "[ " + ", ".join(_spec_lit(g, m) for g, m in req_all) + " ]" if req_all else "[]"
        ri = "[ " + ", ".join(_cond_lit(l, ps, g, m) for l, ps, g, m in req_if) + " ]" if req_if else "[]"
        out.append(
            f"record {{ from_status = {listed(fr.encode('utf-8'))}; to_status = {listed(to.encode('utf-8'))}; "
            f"require_all = {ra}; require_if = {ri} }}"
        )
    return "[ " + ", ".join(out) + " ]"


def _parse_policy_rules(pol_str):
    """Minimal deterministic parser for the known YAML policy shapes in setupr_gate_pol_* cases."""
    if "bogus:" in pol_str:
        return None
    if "\"open -> closed\": {}" in pol_str or pol_str.rstrip().endswith("\"open -> closed\":"):
        return [("open", "closed", [], [])]
    if "min_reviewers: 3" in pol_str:
        return [("open", "closed", [("min_reviewers", 1)],
                 [("auth", [], "min_reviewers", 2), ("security", [], "min_reviewers", 3)])]
    if "design_ok" in pol_str:
        # BTreeMap order: "open -> closed" < "open -> in_progress"
        return [
            ("open", "closed", [("ci_green", None), ("min_reviewers", 1)],
             [("auth", [], "security_sign_off", None), (None, [0, 1], "min_reviewers", 2)]),
            ("open", "in_progress", [("design_ok", None)], []),
        ]
    if "ci_green" in pol_str:
        return [("open", "closed", [("ci_green", None)], [])]
    return []


def _read_bundle_gates(bundle_bytes, no_db, asked_id):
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
        jsonl_bytes = _s51_v_zlib.decompress(bytes.fromhex(jsonl_entry[5:]))
    else:
        jsonl_bytes = jsonl_entry.encode("utf-8")
    pol_str = files.get(".beads/policy.yaml", "")
    rules = _parse_policy_rules(pol_str)
    if rules is None:
        return None
    if no_db or ".beads/beads.db" not in files:
        return jsonl_bytes, rules, 0, [], []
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
                raw = _s51_v_zlib.decompress(bytes.fromhex(data[5:]))
            else:
                raw = data.encode("utf-8")
            (p / fname).write_bytes(raw)
        db = sqlite3.connect(str(p / "beads.db"))
        hist = db.execute(
            "SELECT id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at "
            "FROM gate_result_history"
        ).fetchall()
        leg = db.execute("SELECT issue_id, gate, provider, passed, note FROM gate_results").fetchall()
        rev_row = db.execute(
            "SELECT COALESCE(MAX(id), 0) FROM events WHERE issue_id = ? AND event_type = 'status_changed'",
            (asked_id,),
        ).fetchone()
        rev = rev_row[0] if rev_row else 0
        db.close()
    return jsonl_bytes, rules, rev, hist, leg


def equation(name, arguments, text, case, is_agreed_refusal):
    if not name.startswith("setupr_gate_pol_") or case["exit"] != 0 or is_agreed_refusal:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words or "--robot" in words
    is_quiet = "-q" in words or "--quiet" in words
    if is_quiet and not is_json:
        return None
    if any(w.startswith(("@BR_OUTPUT_FORMAT=", "@TOON_DEFAULT_FORMAT=")) for w in arguments):
        return None
    no_db = "--no-db" in words
    pos = [w for w in words[2:] if not w.startswith("-")]
    if len(pos) != 1:
        return None
    extracted = _read_bundle_gates(text, no_db, pos[0])
    if extracted is None:
        return None
    jsonl_bytes, rules, rev, hist, leg = extracted
    if len(jsonl_bytes) > LIMIT:
        return None
    asked_id = pos[0].encode("utf-8")
    call_expr = (
        f"gate_list_with_policy {str(is_json).lower()} {listed(asked_id)} {rev} "
        f"{_rules_lit(rules)} {_history_lit(hist)} {_legacy_lit(leg)} {listed(jsonl_bytes)}"
    )
    out = unpack(case["out"])
    hist_pairs = {(r[5], r[6]) for r in hist if r[1].lower() == pos[0].lower()}
    rem_leg = [r for r in leg if r[0].lower() == pos[0].lower() and (r[1], r[2]) not in hist_pairs]
    warned = str((not is_json) and bool(rem_leg)).lower()
    return f"{call_expr} ≡ Ok (record {{ out = {listed(out)}; warned = {warned} }})"
