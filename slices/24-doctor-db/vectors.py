"""Equations checking beads_rattle/specs/DoctorDb.antt against live br 0.7.6 goldens (S43)."""

PREFIXES = ("doctordb_",)
MODULE = "VectorsDoctorDb"
HEAD = """
from Rattle.beads_rattle.specs.DoctorDb use
    ddl_token_fingerprint, doctor_explain_observed, is_historical_cycle_label,
    is_runtime_git_path, plan_report, suspect_close_pattern, triage_report
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes
"""


def _bs(s):
    if isinstance(s, str):
        s = s.encode("utf-8")
    return listed(s)


def _opt_bs(v):
    return "None" if v is None else f"(Some {_bs(v)})"


def _opt_nat(v):
    return "None" if v is None else f"(Some {v})"


def _b(v):
    return "true" if v else "false"


def _lst(items):
    if not items:
        return "[]"
    return "[ " + ", ".join(items) + " ]"


def _check_rec(name, status, message=None, details=None):
    return f"(record {{ name = {_bs(name)}; status = {status}; message = {_opt_bs(message)}; details = {_opt_bs(details)} }})"


def _plan_rec(obj):
    comps = []
    for c in obj["raw_witness"]["components"]:
        comps.append(
            f"(record {{ suffix = {_bs(c['suffix'])}; present = {_b(c['present'])}; "
            f"length = {_opt_nat(c['length'])}; sha256 = {_opt_bs(c['sha256'])}; "
            f"unix_mode = {_opt_nat(c['unix_mode'])} }})"
        )
    lw = obj["logical_witness"]
    tables = []
    for t in lw["tables"]:
        tables.append(
            f"(record {{ name = {_bs(t['name'])}; row_count = {t['row_count']}; rows_sha256 = {_bs(t['rows_sha256'])} }})"
        )
    return (
        f"(record {{ database_path = {_bs(obj['database_path'])}; "
        f"from_version = {obj['from_version']}; to_version = {obj['to_version']}; "
        f"components = {_lst(comps)}; integrity_check = {_bs(lw['integrity_check'])}; "
        f"schema_sha256 = {_bs(lw['schema_sha256'])}; contents_sha256 = {_bs(lw['contents_sha256'])}; "
        f"tables = {_lst(tables)}; note = {_bs(obj['note'])} }})"
    )


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal:
        return None
    raw_out = unpack(case["out"]).partition(NEXT)[0]
    out_str = raw_out.decode("utf-8", "replace")
    now_z = shown_at(clock_in(arguments))

    if name in ("doctordb_triage_healthy", "doctordb_triage_warn_only", "doctordb_triage_nodb"):
        obj = json.loads(out_str)
        checks = [_check_rec(f"c{i}", 0) for i in range(obj["quick_ref"]["healthy"])]
        for f in obj["findings"]:
            checks.append(_check_rec(f["id"], 2 if f["severity"] == "P0" else 1, f["message"]))
        return f"triage_report {_lst(checks)} ≡ {listed(raw_out)}"

    if name in ("doctordb_plan_clean_json", "doctordb_plan_settled_json"):
        obj = json.loads(out_str)
        return f"plan_report true {_plan_rec(obj)} ≡ {listed(raw_out)}"

    if name == "doctordb_plan_clean_text":
        rec = (
            '(record { database_path = (bytes "<folder>/.beads/beads.db"); from_version = 19; to_version = 19; '
            'components = []; integrity_check = (bytes "ok"); schema_sha256 = (bytes ""); '
            'contents_sha256 = (bytes ""); tables = []; '
            f'note = {_bs(out_str.rstrip(chr(10)))} }})'
        )
        return f"plan_report false {rec} ≡ {listed(raw_out)}"

    if name == "doctordb_explain_notobs_json":
        fnds = _lst([
            '(record { finding_id = (bytes "fm-agent_coordination-workflow-status-out-of-set"); check_name = (bytes "policy.workflow_statuses") })'
        ])
        obj = json.loads(out_str)
        obs = (
            f'(record {{ status = {_bs(obj["observed_status"])}; '
            f'message = {_opt_bs(obj["message"])}; '
            f'details_compact = None; details_pretty = None }})'
        )
        return f'doctor_explain_observed true (bytes "policy.workflow_statuses") {listed(now_z)} [] [] {fnds} {obs} ≡ Some {listed(raw_out)}'

    if name == "doctordb_explain_notobs_text":
        fnds = _lst([
            '(record { finding_id = (bytes "fm-agent_coordination-workflow-status-out-of-set"); check_name = (bytes "policy.workflow_statuses") })'
        ])
        obs = (
            '(record { status = (bytes "not_observed"); '
            'message = (Some (bytes "The flat doctor run did not emit `policy.workflow_statuses` for this workspace (the check may only run in --repair or in a mode this workspace does not trigger)")); '
            'details_compact = None; details_pretty = None })'
        )
        return f'doctor_explain_observed false (bytes "policy.workflow_statuses") {listed(now_z)} [] [] {fnds} {obs} ≡ Some {listed(raw_out)}'

    if name == "doctordb_explain_merge_db_json":
        fnds = _lst([
            '(record { finding_id = (bytes "fm-state_files-sync-merge-pending"); check_name = (bytes "sync.merge_pending") })'
        ])
        obj = json.loads(out_str)
        det = obj.get("details")
        if det is None:
            det_c = "None"
            det_p = "None"
        else:
            det_c = _opt_bs(json.dumps(det, separators=(",", ":")))
            pretty_lines = json.dumps(det, indent=2).splitlines()
            indented = "\n".join([pretty_lines[0]] + ["  " + ln for ln in pretty_lines[1:]])
            det_p = _opt_bs(indented)
        obs = (
            f'(record {{ status = {_bs(obj["observed_status"])}; '
            f'message = {_opt_bs(obj["message"])}; '
            f'details_compact = {det_c}; details_pretty = {det_p} }})'
        )
        return f'doctor_explain_observed true (bytes "sync.merge_pending") {listed(now_z)} [] [] {fnds} {obs} ≡ Some {listed(raw_out)}'

    if name == "doctordb_explain_merge_db_text":
        fnds = _lst([
            '(record { finding_id = (bytes "fm-state_files-sync-merge-pending"); check_name = (bytes "sync.merge_pending") })'
        ])
        det_line = None
        for ln in out_str.splitlines():
            if ln.startswith("  details   : "):
                det_line = ln[len("  details   : "):]
        obs = (
            '(record { status = (bytes "ok"); '
            'message = (Some (bytes "No pending sync merge requires artifact reconciliation")); '
            f'details_compact = {_opt_bs(det_line)}; details_pretty = None }})'
        )
        return f'doctor_explain_observed false (bytes "sync.merge_pending") {listed(now_z)} [] [] {fnds} {obs} ≡ Some {listed(raw_out)}'

    # Pure spec equations for ddl_token_fingerprint, is_runtime_git_path, suspect_close_pattern, is_historical_cycle_label
    if name == "doctordb_git_tracked_text":
        return 'is_runtime_git_path (bytes "beads.db-wal") (Some (bytes "beads.db")) ≡ true'
    if name == "doctordb_git_clean_text":
        return 'is_runtime_git_path (bytes "issues.jsonl") (Some (bytes "beads.db")) ≡ false'
    if name == "doctordb_git_in_sub_json":
        return 'is_runtime_git_path (bytes ".br_recovery/a.bak") (Some (bytes "beads.db")) ≡ true'
    if name == "doctordb_git_nested_beads_json":
        return 'is_runtime_git_path (bytes "sub/beads.db") (Some (bytes "beads.db")) ≡ false'
    if name == "doctordb_git_with_db_json":
        return 'is_runtime_git_path (bytes ".write.lock") (Some (bytes "beads.db")) ≡ true'
    if name == "doctordb_git_nongit_json":
        return 'is_runtime_git_path (bytes "beads.db.stale_1") (Some (bytes "beads.db")) ≡ true'
    if name == "doctordb_db_clean_text":
        return 'ddl_token_fingerprint (bytes "CREATE TABLE \\"issues\\" (id TEXT NOT NULL -- pk\\n, s TEXT DEFAULT \'Open\');") ≡ bytes "create table issues id text not null , s text default \'Open\'"'
    if name == "doctordb_db_clean_json":
        return 'ddl_token_fingerprint (bytes "CREATE /* c */ INDEX idx ON t(a, b) WHERE s != \'A\'\'B\'") ≡ bytes "create index idx on t a , b where s ! = \'A\'\'B\'"'
    if name == "doctordb_db_closed_json":
        return 'suspect_close_pattern (bytes "Forced close due to cycle in deps") ≡ Some (bytes "forced close due to cycle")'
    if name == "doctordb_db_rich_json":
        return 'suspect_close_pattern (bytes "auto-closed by doctor (forced close due to cycle)") ≡ None'
    if name == "doctordb_db_settled_json":
        return 'is_historical_cycle_label (bytes "audit-historical-cycle-close-2026-09-21") ≡ true'
    if name == "doctordb_db_dirty_text":
        return 'is_historical_cycle_label (bytes "audit-historical-cycle-close-bad") ≡ false'
    return None
