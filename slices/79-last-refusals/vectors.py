"""Equations for slice 79 (`lastref_`) testing `Panels` (`info_rich` with projections, `where_rich`, `config_set_rich`)
and `SetupRest` (`cap_session_key`, `cap_check_decision`, `cap_warning_display`, `cap_violation_display`,
`cap_evidence_json`, `wrap_updated_with_warnings`)."""

PREFIXES = ("lastref_",)
MODULE = "VectorsLastRefusals"
HEAD = """
from Rattle.beads_rattle.specs.Panels use config_set_rich, info_rich, where_rich
from Rattle.beads_rattle.specs.SetupRest use
    cap_check_decision, cap_evidence_json, cap_session_key, cap_violation_display,
    cap_warning_display, wrap_updated_with_warnings
from Rattle.beads_rattle.types use setup_rest-CapEvidence as CapEvidence
from RattleGenerated.Prelude use None, Some
from std.Bool use true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

-- Direct unit equations for proved `SetupRest` capacity helpers (S99.2)
abbrev cap_sess_trim :
    cap_session_key (bytes "  s1  ") ≡ Some (bytes "s1")
cap_sess_trim = refl

abbrev cap_sess_blank :
    cap_session_key (bytes "   \\t  ") ≡ None
cap_sess_blank = refl

abbrev cap_sess_empty :
    cap_session_key [] ≡ None
cap_sess_empty = refl

abbrev cap_dec_ok_eq :
    cap_check_decision 0 1 None (Some 1) ≡ 0
cap_dec_ok_eq = refl

abbrev cap_dec_hard_over :
    cap_check_decision 0 2 None (Some 1) ≡ 2
cap_dec_hard_over = refl

abbrev cap_dec_soft_hit :
    cap_check_decision 0 1 (Some 1) (Some 2) ≡ 1
cap_dec_soft_hit = refl

abbrev cap_dec_not_rising :
    cap_check_decision 2 2 (Some 1) (Some 1) ≡ 0
cap_dec_not_rising = refl

abbrev cap_ev_s1_hard : CapEvidence
cap_ev_s1_hard = record {
  issue_id = bytes "a-1";
  from_status = Some (bytes "open");
  to_status = bytes "in_progress";
  capacity_kind = bytes "status";
  capacity_name = bytes "in_progress";
  scope = bytes "session";
  scope_key = Some (bytes "s1");
  counting_mode = bytes "all";
  aggregate_parents_excluded = None;
  exempt = None;
  current = 0;
  prospective = 2;
  soft_limit = None;
  hard_limit = Some 1;
  policy_path = bytes "workflow.capacity.scopes.session.statuses.in_progress";
}

abbrev cap_viol_msg_s1 :
    cap_violation_display cap_ev_s1_hard
      ≡ bytes "cannot transition a-1 from open to in_progress: session status capacity 'in_progress' for 's1' would exceed its hard limit (current: 0, prospective: 2, hard: 1; policy: workflow.capacity.scopes.session.statuses.in_progress)"
cap_viol_msg_s1 = refl

abbrev cap_viol_json_s1 :
    cap_evidence_json cap_ev_s1_hard
      ≡ bytes "{\\"issue_id\\":\\"a-1\\",\\"from_status\\":\\"open\\",\\"to_status\\":\\"in_progress\\",\\"capacity_kind\\":\\"status\\",\\"capacity_name\\":\\"in_progress\\",\\"scope\\":\\"session\\",\\"scope_key\\":\\"s1\\",\\"counting_mode\\":\\"all\\",\\"current\\":0,\\"prospective\\":2,\\"soft_limit\\":null,\\"hard_limit\\":1,\\"policy_path\\":\\"workflow.capacity.scopes.session.statuses.in_progress\\"}"
cap_viol_json_s1 = refl

abbrev cap_ev_s1_soft : CapEvidence
cap_ev_s1_soft = record {
  issue_id = bytes "a-1";
  from_status = Some (bytes "open");
  to_status = bytes "in_progress";
  capacity_kind = bytes "status";
  capacity_name = bytes "in_progress";
  scope = bytes "session";
  scope_key = Some (bytes "s1");
  counting_mode = bytes "all";
  aggregate_parents_excluded = None;
  exempt = None;
  current = 0;
  prospective = 1;
  soft_limit = Some 1;
  hard_limit = Some 2;
  policy_path = bytes "workflow.capacity.scopes.session.statuses.in_progress";
}

abbrev cap_warn_msg_s1 :
    cap_warning_display cap_ev_s1_soft
      ≡ bytes "transitioned a-1 from open to in_progress; session status capacity 'in_progress' for 's1' has reached or exceeded its soft limit (current: 0, prospective: 1, soft: 1; policy: workflow.capacity.scopes.session.statuses.in_progress). Drain existing work before admitting more"
cap_warn_msg_s1 = refl

abbrev cap_ev_repo_soft : CapEvidence
cap_ev_repo_soft = record {
  issue_id = bytes "a-1";
  from_status = Some (bytes "open");
  to_status = bytes "in_progress";
  capacity_kind = bytes "status";
  capacity_name = bytes "in_progress";
  scope = bytes "repository";
  scope_key = None;
  counting_mode = bytes "all";
  aggregate_parents_excluded = None;
  exempt = None;
  current = 0;
  prospective = 1;
  soft_limit = Some 1;
  hard_limit = Some 2;
  policy_path = bytes "workflow.capacity.statuses.in_progress";
}

abbrev cap_ev_grp_soft : CapEvidence
cap_ev_grp_soft = record {
  issue_id = bytes "a-1";
  from_status = Some (bytes "open");
  to_status = bytes "in_progress";
  capacity_kind = bytes "group";
  capacity_name = bytes "active";
  scope = bytes "repository";
  scope_key = None;
  counting_mode = bytes "all";
  aggregate_parents_excluded = None;
  exempt = None;
  current = 0;
  prospective = 1;
  soft_limit = Some 1;
  hard_limit = Some 2;
  policy_path = bytes "workflow.capacity.groups.active";
}

abbrev cap_ev_adm : CapEvidence
cap_ev_adm = record {
  issue_id = bytes "a-1";
  from_status = Some (bytes "open");
  to_status = bytes "in_progress";
  capacity_kind = bytes "admission_status";
  capacity_name = bytes "review";
  scope = bytes "repository";
  scope_key = None;
  counting_mode = bytes "all";
  aggregate_parents_excluded = None;
  exempt = None;
  current = 2;
  prospective = 2;
  soft_limit = None;
  hard_limit = Some 2;
  policy_path = bytes "workflow.capacity.admission.drain.require_below.statuses.review";
}

abbrev cap_viol_adm :
    cap_violation_display cap_ev_adm
      ≡ bytes "cannot transition a-1 from open to in_progress: repository admission guard 'review' requires the observed queue to remain below 2 (current: 2, prospective: 2; policy: workflow.capacity.admission.drain.require_below.statuses.review)"
cap_viol_adm = refl
"""


def _clean_out(case):
    raw = unpack(case["out"]).partition(NEXT)[0]
    return raw.replace(b"\r\n", b"\n")


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    out = _clean_out(case)
    # Test wrap_updated_with_warnings directly against live br soft-warning JSON goldens!
    if name == "lastref_cap_sess_soft_json":
        obj = json.loads(out.decode("utf-8"))
        upd = (json.dumps(obj["updated"], separators=(",", ":")) + "\n").encode("utf-8")
        return f"wrap_updated_with_warnings {listed(upd)} [ cap_ev_s1_soft ] ≡ {listed(out)}"
    if name == "lastref_cap_repo_soft_json":
        obj = json.loads(out.decode("utf-8"))
        upd = (json.dumps(obj["updated"], separators=(",", ":")) + "\n").encode("utf-8")
        return f"wrap_updated_with_warnings {listed(upd)} [ cap_ev_repo_soft ] ≡ {listed(out)}"
    if name == "lastref_cap_group_soft_json":
        obj = json.loads(out.decode("utf-8"))
        upd = (json.dumps(obj["updated"], separators=(",", ":")) + "\n").encode("utf-8")
        return f"wrap_updated_with_warnings {listed(upd)} [ cap_ev_grp_soft ] ≡ {listed(out)}"
    # Test Panels.info_rich with projections JSON against live br golden (path padded identically to ORACLE_WS)
    if name == "lastref_info_tty_proj":
        folder_p = b"012345678901234567890123456789012"
        beads_p = folder_p + b"/.beads"
        db_p = beads_p + b"/beads.db"
        jl_p = beads_p + b"/issues.jsonl"
        ij = (
            b'{"beads_dir":"' + beads_p
            + b'","database_path":"' + db_p
            + b'","db_size":323584,"issue_count":1,"jsonl_path":"' + jl_p
            + b'","jsonl_size":99,"mode":"direct","daemon_connected":false,"projections":'
            + b'{"blocked_cache_state":"fresh","rebuild_needed":false,"parity_status":"matches",'
            + b'"ready_parity_status":"matches","cached_blocked_rows":0,"direct_blocked_rows":0,'
            + b'"cached_ready_rows":1,"direct_ready_rows":1,"child_counter_rows":0}}'
        )
        expected = out.replace(b"<folder>", folder_p)
        return f"info_rich true 80 (Some {listed(b'zz')}) {listed(ij)} ≡ {listed(expected)}"
    if name == "lastref_where_tty_default":
        folder_p = b"012345678901234567890123456789012"
        beads_p = folder_p + b"/.beads"
        db_p = beads_p + b"/beads.db"
        jl_p = beads_p + b"/issues.jsonl"
        expected = out.replace(b"<folder>", folder_p)
        return (
            f"where_rich true 80 {listed(beads_p)} None (Some {listed(b'zz')}) "
            f"(Some {listed(db_p)}) (Some {listed(jl_p)}) ≡ {listed(expected)}"
        )
    if name == "lastref_cfgset_tty_xterm_upd":
        folder_p = b"012345678901234567890123456789012"
        cfg_p = folder_p + b"/.beads/config.yaml"
        expected = out.replace(b"<folder>", folder_p)
        return (
            f"config_set_rich true 80 {listed(b'issue_prefix')} {listed(b'newp')} "
            f"(Some {listed(b'zz')}) true {listed(cfg_p)} ≡ {listed(expected)}"
        )
    return None
