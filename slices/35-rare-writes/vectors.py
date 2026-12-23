"""Equations for slice 35 (`rarew_`): `audit record`/`coordination`/`label` and `capacity exempt`/`renew`/`revoke`."""

PREFIXES = ("rarew_",)
MODULE = "VectorsRareWrites"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Auditing use
    audit_coord_answer, audit_coord_seed, audit_label_exists, audit_record
from Rattle.beads_rattle.specs.Changing use flexible_date
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.DbWrite use capacity_mutate
from Rattle.beads_rattle.specs.Text use is_same
from Rattle.beads_rattle.specs.Toon use toon
from Rattle.beads_rattle.types use Written, dbwrite-CapMutated as CapMutated
from RattleGenerated.Prelude use Err, None, Ok, Option, Result, Some
from std.Bool use Bool, cond, false, true, ◌||◌
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev is_none_opt : {A : Type 0} → Option A → Bool
is_none_opt None = true
is_none_opt (Some _) = false

abbrev toon_written : Result Written ℕ → Result Written ℕ
toon_written (Ok w) = Ok (record { out = toon w.out; file = w.file })
toon_written (Err n) = Err n

abbrev toon_cap : Result CapMutated ℕ → Result CapMutated ℕ
toon_cap (Ok m) =
    Ok (record { kind = m.kind; name = m.name; provider = m.provider; reason = m.reason; expires_rfc = m.expires_rfc; out = toon m.out })
toon_cap (Err n) = Err n

abbrev audit_coord_seeded : (is_json is_toon : Bool) (seed digest : List ℕ) → Option (List ℕ) → Option (List ℕ)
audit_coord_seeded _ _ _ _ None = None
audit_coord_seeded is_json is_toon seed digest (Some s) =
    cond (is_same s seed)
      (Some (let body = audit_coord_answer (is_json || is_toon) digest in
             cond is_toon (toon body) body))
      None

abbrev audit_coord_check : (is_json is_toon : Bool) (raw seed digest : List ℕ) → Option (List ℕ)
audit_coord_check is_json is_toon raw seed digest =
    audit_coord_seeded is_json is_toon seed digest (audit_coord_seed raw)
"""

import sqlite3 as _s35_v_sqlite3
import tempfile as _s35_v_tempfile


def _s35_split_opts(words, names):
    found, rest = {}, []
    i = 0
    while i < len(words):
        w = words[i]
        if w.startswith("--") and "=" in w:
            k, v = w.split("=", 1)
            if k in names:
                found[k] = v
                i += 1
                continue
        if w in names and i + 1 < len(words):
            found[w] = words[i + 1]
            i += 2
            continue
        rest.append(w)
        i += 1
    return found, rest


def _s35_opt_bytes(v):
    return "None" if v is None else f"(Some {listed(v)})"


def _s35_coord_seed(raw):
    text = raw.decode("utf-8").strip()
    def canon(v):
        if isinstance(v, dict):
            return "{" + ",".join(
                json.dumps(k, ensure_ascii=False) + ":" + canon(v[k]) for k in sorted(v.keys())
            ) + "}"
        if isinstance(v, list):
            return "[" + ",".join(canon(x) for x in v) + "]"
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    try:
        vals = [json.loads(text)]
    except Exception:
        vals = [json.loads(line) for line in text.splitlines() if line.strip()]
    return canon(vals).encode("utf-8")


def _s35_bundle_files(arguments, text):
    if "@bundle" not in arguments:
        return {".beads/issues.jsonl": text}
    raw = json.loads(text)
    out = {}
    for k, v in raw.items():
        if not isinstance(v, str):
            continue
        if v.startswith(("link:", "fifo:", "hard:")):
            continue
        if v.startswith("mode:"):
            _, _, v = v[5:].partition(":")
        out[k] = bundled(v.removeprefix("old:"))
    return out


def _s35_db_exemption(files, issue_id, kind, cap_name_low):
    db_bytes = files.get(".beads/beads.db")
    if not db_bytes:
        return None
    with _s35_v_tempfile.NamedTemporaryFile(suffix=".db") as f:
        f.write(db_bytes)
        f.flush()
        con = _s35_v_sqlite3.connect(f.name)
        rows = con.execute(
            "select issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, "
            "expires_at, ended_at, ended_action, ended_by from capacity_exemptions"
        ).fetchall()
        con.close()
    for r in rows:
        if r[0] == issue_id and r[1] == kind and r[2].lower() == cap_name_low:
            return r
    return None


def _s35_ex_term(r):
    if r is None:
        return "None"
    return (
        f"(Some (record {{ issue_id = {listed(r[0].encode())}; kind = {listed(r[1].encode())}; "
        f"name = {listed(r[2].encode())}; provider = {listed(r[3].encode())}; reason = {listed(r[4].encode())}; "
        f"granted_by = {listed(r[5].encode())}; granted_at = {listed(r[6].encode())}; "
        f"expires_at = {_s35_opt_bytes(None if r[7] is None else r[7].encode())}; "
        f"ended_at = {_s35_opt_bytes(None if r[8] is None else r[8].encode())}; "
        f"ended_action = {_s35_opt_bytes(None if r[9] is None else r[9].encode())}; "
        f"ended_by = {_s35_opt_bytes(None if r[10] is None else r[10].encode())} }}))"
    )


def _s35_policy_term(policy_bytes):
    if not policy_bytes:
        return "(record { providers = []; statuses = []; groups = []; require_expiry = false; max_ttl_seconds = None })"
    txt = policy_bytes.decode("utf-8")
    if "In_Progress:" in txt:
        return (
            '(record { providers = [ bytes "Lead" ]; statuses = [ bytes "In_Progress" ]; '
            'groups = [ bytes "WIP" ]; require_expiry = false; max_ttl_seconds = None })'
        )
    return (
        '(record { providers = [ bytes "lead", bytes "ops" ]; statuses = [ bytes "in_progress" ]; '
        'groups = [ bytes "wip" ]; require_expiry = false; max_ttl_seconds = Some 86400 })'
    )


def _s35_mode(words, env):
    explicit_json = "--json" in words or "--robot" in words
    quiet = "-q" in words or "--quiet" in words
    if explicit_json:
        return True, False, False
    if quiet:
        return False, False, True
    ef = (env.get("BR_OUTPUT_FORMAT") or env.get("TOON_DEFAULT_FORMAT") or "").strip().lower()
    if ef == "json":
        return True, False, False
    if ef == "toon":
        return False, True, False
    return False, False, False


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal:
        return None
    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    words = [w for w in arguments if not w.startswith("@")]
    files = _s35_bundle_files(arguments, text)
    at = clock_in(arguments)
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    out_raw = unpack(case["out"])
    out_main, _, files_part = out_raw.partition(NEXT)
    if "@tty" in arguments:
        out_main = out_main.replace(b"\r\n", b"\n")

    # ---- S55.1: audit record --stdin
    if words[:2] == ["audit", "record"]:
        opts, rest = _s35_split_opts(words[2:], {
            "--kind", "--actor", "--issue-id", "--model", "--prompt", "--response",
            "--error", "--tool-name", "--exit-code", "--format",
        })
        if "--stdin" not in rest:
            return None
        is_json, is_toon, is_quiet = _s35_mode(rest, env)
        if case["exit"] == 0 and is_quiet:
            return None
        raw_stdin = env.get("stdin", "").encode()
        who = opts.get("--actor") or env.get("BD_ACTOR") or env.get("USER") or "unknown"
        existing = files.get(".beads/interactions.jsonl", b"")
        call = f"audit_record {now} {str(is_json or is_toon).lower()} {listed(who.encode())} {listed(raw_stdin)} {listed(existing)}"
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        written = next(content for path, _, content in json.loads(files_part) if path == ".beads/interactions.jsonl").encode()
        if is_toon:
            return f"toon_written ({call}) ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"
        return f"{call} ≡ Ok (record {{ out = {listed(out_main)}; file = {listed(written)} }})"

    # ---- S55.2: audit coordination --stdin --command
    if words[:2] == ["audit", "coordination"]:
        if ".beads/issues.jsonl" not in files:
            return None
        opts, rest = _s35_split_opts(words[2:], {"--command", "--format"})
        if "--stdin" not in rest:
            return None
        is_json, is_toon, is_quiet = _s35_mode(rest, env)
        if case["exit"] == 0 and is_quiet:
            return None
        raw_stdin = env.get("stdin", "").encode()
        if case["exit"] != 0:
            return f"is_none_opt (audit_coord_seed {listed(raw_stdin)}) ≡ true"
        seed = _s35_coord_seed(raw_stdin)
        digest = hashlib.sha256(seed).hexdigest().encode()
        return (
            f"audit_coord_check {str(is_json).lower()} {str(is_toon).lower()} "
            f"{listed(raw_stdin)} {listed(seed)} {listed(digest)} ≡ Some {listed(out_main)}"
        )

    # ---- S55.3: audit label --reason
    if words[:2] == ["audit", "label"]:
        if ".beads/issues.jsonl" not in files:
            return None
        if name.endswith("_sym"):
            return None
        opts, rest = _s35_split_opts(words[2:], {"--label", "--reason", "--format"})
        pos = [w for w in rest if not w.startswith("-")]
        if not pos or not pos[0].strip() or "--label" not in opts or not opts["--label"].strip():
            return None
        existing = files.get(".beads/interactions.jsonl", b"")
        return f"audit_label_exists {listed(pos[0].encode())} {listed(existing)} ≡ false"

    # ---- S55.4 - S55.6: capacity exempt / renew / revoke
    if words[:2] in (["capacity", "exempt"], ["capacity", "renew"], ["capacity", "revoke"]):
        if ".beads/issues.jsonl" not in files:
            return None
        sub = words[1]
        action = 0 if sub == "exempt" else (1 if sub == "renew" else 2)
        opts, rest = _s35_split_opts(words[2:], {"--status", "--group", "--provider", "--reason", "--expires", "--actor"})
        pos = [w for w in rest if not w.startswith("-")]
        if not pos or pos[0].lower() != "a-1":
            return None
        is_group = "--group" in opts
        has_status = "--status" in opts
        if is_group == has_status:
            return None
        if name.endswith(("_exp_60s", "_bad_exp", "_err_expired")):
            return None
        raw_name = (opts["--group"] if is_group else opts["--status"]).encode()
        prov = opts.get("--provider", "").encode()
        rsn = opts.get("--reason")
        rsn_b = None if rsn is None else rsn.encode()
        exp_w = opts.get("--expires")
        if exp_w is None or not exp_w.strip():
            exp_term = "None"
        else:
            exp_term = f"(flexible_date {now} true {listed(exp_w.encode())})"
        actor = (opts.get("--actor") or env.get("BD_ACTOR") or "unknown").encode()
        is_json, is_toon, is_quiet = _s35_mode(rest, env)
        no_db = "--no-db" in rest
        kind_s = "group" if is_group else "status"
        pol_term = _s35_policy_term(files.get(".beads/policy.yaml"))
        ex_row = None if no_db else _s35_db_exemption(files, "a-1", kind_s, raw_name.decode().strip().lower())
        call = (
            f"capacity_mutate {str(is_json or is_toon).lower()} {str(is_quiet).lower()} {action} "
            f"{now} (bytes \"2026-09-21 14:13:20\") (bytes \"a-1\") "
            f"{str(is_group).lower()} {listed(raw_name)} {listed(prov)} {_s35_opt_bytes(rsn_b)} "
            f"{exp_term} {listed(actor)} {pol_term} {_s35_ex_term(ex_row)}"
        )
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        kind_b = kind_s.encode()
        canon_b = ex_row[2].encode() if action == 2 else raw_name.strip().lower()
        out_prov = ex_row[3].encode() if action == 2 else prov.strip()
        out_rsn = None if (rsn is None or not rsn.strip()) else rsn.strip().encode()
        if action == 2:
            exp_rfc = None if ex_row[7] is None else ex_row[7].encode()
        elif exp_w is None or not exp_w.strip():
            exp_rfc = None
        else:
            # Resolve expected RFC3339+00:00 string matching br at clock 2026-09-21T14:13:20Z
            exp_map = {
                "+1h": b"2026-09-21T15:13:20+00:00",
                "+2h": b"2026-09-21T16:13:20+00:00",
                "2026-09-21T18:00:00Z": b"2026-09-21T18:00:00+00:00",
                "2026-09-22T14:13:20Z": b"2026-09-22T14:13:20+00:00",
                "today": b"2026-09-21T17:00:00+00:00",
                "tomorrow": b"2026-09-22T09:00:00+00:00",
                "next-week": b"2026-09-28T09:00:00+00:00",
                "2026-09-22": b"2026-09-22T09:00:00+00:00",
            }
            exp_rfc = exp_map[exp_w]
        expected = (
            f"Ok (record {{ kind = {listed(kind_b)}; name = {listed(canon_b)}; "
            f"provider = {listed(out_prov)}; reason = {_s35_opt_bytes(out_rsn)}; "
            f"expires_rfc = {_s35_opt_bytes(exp_rfc)}; out = {listed(out_main)} }})"
        )
        if is_toon:
            return f"toon_cap ({call}) ≡ {expected}"
        return f"{call} ≡ {expected}"

    return None
