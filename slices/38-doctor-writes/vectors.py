"""Equations checking beads_rattle/specs/DoctorWrites.antt against live br 0.7.6 goldens (S58)."""

PREFIXES = ("docw_",)
MODULE = "VectorsDoctorWrites"
HEAD = """
from Rattle.beads_rattle.specs.DoctorWrites use
    heal_dry_run_audit_err_render, heal_dry_run_render, heal_live_render, heal_not_needed,
    refuse_fp_integrity_json, refuse_merge_pending_json, refuse_schema_downgrade_json,
    undo_report_render, valid_migration_run_id, valid_run_id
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


def _b(v):
    return "true" if v else "false"


def _lst(items):
    if not items:
        return "[]"
    return "[ " + ", ".join(items) + " ]"


REASON_TAGS = {
    "absent_from_jsonl": 0,
    "unflushed_edit": 1,
    "newer_than_jsonl": 2,
    "unreadable": 3,
}


def _audit_rec(a):
    ds = [
        f"(record {{ id = {_bs(d['id'])}; reason_tag = {REASON_TAGS[d['reason']]}; restorable = {_b(d['restorable'])} }})"
        for d in a["db_only"]
    ]
    os_ = [
        f"(record {{ table = {_bs(o['table'])}; rows = {o['rows']} }})"
        for o in a["orphan_relations"]
    ]
    return (
        f"(record {{ from_version = {a['from_version']}; to_version = {a['to_version']}; "
        f"db_issue_count = {a['db_issue_count']}; jsonl_issue_count = {a['jsonl_issue_count']}; "
        f"db_only = {_lst(ds)}; orphan_relations = {_lst(os_)}; unprovable = {_opt_bs(a['unprovable'])} }})"
    )


def _outcome_rec(o):
    rest = [_bs(x) for x in o["restored_db_only"]]
    back = [_bs(x) for x in o["backup_only_db_only"]]
    orph = [
        f"(record {{ table = {_bs(x['table'])}; rows = {x['rows']} }})"
        for x in o.get("backup_only_orphan_relations", [])
    ]
    return (
        f"(record {{ from_version = {o['from_version']}; to_version = {o['to_version']}; "
        f"action = {_bs(o['action'])}; backup = {_bs(o['backup'])}; "
        f"restored_db_only = {_lst(rest)}; backup_only_db_only = {_lst(back)}; "
        f"backup_only_orphan_relations = {_lst(orph)}; "
        f"migration_fallback_reason = {_opt_bs(o.get('migration_fallback_reason'))} }})"
    )


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal:
        return None
    raw_out = unpack(case["out"]).partition(NEXT)[0]
    out_str = raw_out.decode("utf-8", "replace")

    if name in ("docw_rep_v20_live_json", "docw_rep_v20_dry_json", "docw_rep_v20_and_fp_json"):
        obj = json.loads(out_str)
        ev = obj["evidence"]
        return (
            f"refuse_schema_downgrade_json {_bs(ev['db_path'])} "
            f"{ev['db_schema_version']} {ev['binary_schema_version']} ≡ {listed(raw_out)}"
        )

    if name in (
        "docw_rep_fp_mismatch_json", "docw_rep_fp_mismatch_dry_json",
        "docw_rep_fp_traversal_json", "docw_rep_fp_missing_json",
        "docw_rep_fp_symlink_json", "docw_rep_v12_and_fp_json",
    ):
        obj = json.loads(out_str)
        ev = obj["evidence"]
        ms = [
            f"(record {{ artifact = {_bs(m['artifact'])}; fingerprint = {_bs(m['fingerprint'])}; reason = {_bs(m['reason'])} }})"
            for m in ev["mismatched_artifacts"]
        ]
        return f"refuse_fp_integrity_json {_bs(ev['recovery_dir'])} {_lst(ms)} ≡ {listed(raw_out)}"

    if name in (
        "docw_rep_merge_live_json", "docw_rep_v18_live_json",
        "docw_rep_v12_live_json", "docw_rep_v0_live_json",
        "docw_rep_fp_ok_v12_json", "docw_undo_live_merge_json",
        "docw_undo_live_v18_json", "docw_undo_live_v12_json", "docw_undo_live_v20_json",
    ):
        obj = json.loads(out_str)
        ev_inner = json.dumps(obj["evidence"], separators=(",", ":"), ensure_ascii=False)[1:-1]
        return f"refuse_merge_pending_json {_bs(obj['message'])} {_bs(ev_inner)} ≡ {listed(raw_out)}"

    if name in (
        "docw_undo_dry_empty_json", "docw_undo_dry_no_actions_json",
        "docw_undo_dry_write_would_json", "docw_undo_dry_write_idemp_json",
        "docw_undo_dry_append_nodb_json", "docw_undo_dry_chmod_diff_json",
        "docw_undo_dry_chmod_same_json", "docw_undo_dry_rename_quar_json",
        "docw_undo_dry_rename_badhash_json", "docw_undo_dry_rename_idemp_json",
        "docw_undo_dry_rename_fallback_json", "docw_undo_dry_rename_outside_json",
        "docw_undo_dry_rename_noto_json", "docw_undo_dry_dbexec_ok_json",
        "docw_undo_dry_dbexec_empty_json", "docw_undo_dry_dbexec_cntmis_json",
        "docw_undo_dry_dbexec_shamis_json", "docw_undo_dry_dbexec_nosnap_json",
        "docw_undo_dry_dbexec_badpath_json", "docw_undo_dry_nobackup_json",
        "docw_undo_dry_hashmis_json", "docw_undo_dry_badtarget_json",
        "docw_undo_dry_badbpath_json", "docw_undo_dry_multi_rev_json",
        "docw_undo_dry_latest_sym_json", "docw_undo_dry_envdir_json",
    ):
        obj = json.loads(out_str)
        steps = [
            f"(record {{ path = {_bs(s['path'])}; op = {_bs(s['op'])}; status = {_bs(s['status'])}; backup_used = {_opt_bs(s['backup_used'])} }})"
            for s in obj["steps"]
        ]
        return (
            f"undo_report_render true {_bs(obj['run_id'])} {_bs(obj['run_dir'])} "
            f"{_opt_bs(obj['undo_run_id'])} {_b(obj['dry_run'])} {_lst(steps)} ≡ {listed(raw_out)}"
        )

    if name == "docw_undo_dry_empty_text":
        return f'undo_report_render false (bytes "20260921T141320Z__r1") (bytes "") None true [] ≡ {listed(raw_out)}'

    if name == "docw_undo_dry_write_would_text":
        steps = '[(record { path = (bytes ".beads/.gitignore"); op = (bytes "write_file"); status = (bytes "would_restore"); backup_used = None })]'
        return f'undo_report_render false (bytes "20260921T141320Z__r1") (bytes "") None true {steps} ≡ {listed(raw_out)}'

    if name == "docw_undo_dry_nobackup_text":
        steps = '[(record { path = (bytes ".beads/.gitignore"); op = (bytes "write_file"); status = (bytes "failed_no_backup"); backup_used = None })]'
        return f'undo_report_render false (bytes "20260921T141320Z__r1") (bytes "") None true {steps} ≡ {listed(raw_out)}'

    if name == "docw_undo_dry_badid_json":
        return 'valid_run_id (bytes "../bad") ≡ false'

    if name == "docw_msu_badid_text":
        return 'valid_migration_run_id (bytes "../bad") ≡ false'

    if name in ("docw_heal_v19_dry_text", "docw_heal_v20_dry_text", "docw_heal_nodb_live_text"):
        return f"heal_not_needed false ≡ {listed(raw_out)}"

    if name in ("docw_heal_v19_dry_json", "docw_heal_v20_live_json", "docw_heal_nodb_dry_json"):
        return f"heal_not_needed true ≡ {listed(raw_out)}"

    if name in (
        "docw_heal_v0_dry_json", "docw_heal_v12_dry_json", "docw_heal_v12_disc_dry_json",
        "docw_heal_v12_dirty_dry_json", "docw_heal_v12_superseded_dry_json",
        "docw_heal_newer_dry_json", "docw_heal_orphan_lbl_dry_json",
        "docw_heal_orphan_lbl_disc_dry_json", "docw_heal_orphan_absent_dry_json",
        "docw_heal_orphan_absent_disc_dry_json", "docw_heal_unreadable_dry_json",
        "docw_heal_unreadable_disc_dry_json", "docw_heal_no_jsonl_dry_json",
        "docw_heal_dup_jsonl_dry_json", "docw_heal_empty_id_jsonl_dry_json",
        "docw_heal_v18_dry_json", "docw_heal_v18_dirty_dry_json",
    ):
        obj = json.loads(out_str)
        disc = "--discard-db-only" in arguments
        rest_ids = sorted(d["id"] for d in obj["audit"]["db_only"] if d["restorable"])
        return (
            f"heal_dry_run_render true {_audit_rec(obj['audit'])} {_b(disc)} "
            f"{_lst([_bs(x) for x in rest_ids])} ≡ {listed(raw_out)}"
        )

    if name == "docw_heal_v18_audit_err_dry_json":
        obj = json.loads(out_str)
        return (
            f"heal_dry_run_audit_err_render true {obj['from_version']} "
            f"{_bs(obj['audit_error'])} ≡ {listed(raw_out)}"
        )

    if name == "docw_heal_v18_audit_err_dry_text":
        err = "Configuration error: legacy issues.id must be nonempty text; refusing a lossy schema heal"
        return f"heal_dry_run_audit_err_render false 18 {_bs(err)} ≡ {listed(raw_out)}"

    if name in (
        "docw_heal_v0_live_json", "docw_heal_v12_live_json", "docw_heal_v12_dirty_live_json",
        "docw_heal_v12_superseded_live_json", "docw_heal_newer_live_json",
        "docw_heal_orphan_lbl_disc_live_json", "docw_heal_orphan_dep_disc_live_json",
        "docw_heal_orphan_cmt_disc_live_json", "docw_heal_orphan_absent_disc_live_json",
        "docw_heal_unreadable_disc_live_json", "docw_heal_v18_live_json",
        "docw_heal_v18_dirty_live_json",
    ):
        obj = json.loads(out_str)
        return f"heal_live_render true {_outcome_rec(obj)} ≡ {listed(raw_out)}"

    if name == "docw_heal_v12_dirty_live_text":
        rec = _outcome_rec({
            "from_version": 12, "to_version": 19, "action": "rebuilt",
            "backup": "<folder>/.beads/.br_recovery",
            "restored_db_only": ["a-1"], "backup_only_db_only": [],
        })
        return f"heal_live_render false {rec} ≡ {listed(raw_out)}"

    if name == "docw_heal_v12_superseded_live_text":
        rec = _outcome_rec({
            "from_version": 12, "to_version": 19, "action": "rebuilt",
            "backup": "<folder>/.beads/.br_recovery",
            "restored_db_only": [], "backup_only_db_only": ["a-1"],
        })
        return f"heal_live_render false {rec} ≡ {listed(raw_out)}"

    if name == "docw_heal_orphan_dep_disc_live_text":
        rec = _outcome_rec({
            "from_version": 12, "to_version": 19, "action": "rebuilt",
            "backup": "<folder>/.beads/.br_recovery",
            "restored_db_only": [], "backup_only_db_only": [],
            "backup_only_orphan_relations": [{"table": "dependencies", "rows": 1}],
        })
        return f"heal_live_render false {rec} ≡ {listed(raw_out)}"

    if name == "docw_heal_v18_dirty_live_text":
        fb = (
            "Configuration error: reviewed schema migration refused: unsupported historical shape "
            "for core table dependencies; its columns, constraints, or operator indexes require an "
            "explicit data/schema decision. Preserve the source database and resolve that table "
            "before planning again; no migration token was issued"
        )
        rec = _outcome_rec({
            "from_version": 18, "to_version": 19, "action": "rebuilt",
            "backup": "<folder>/.beads/.br_recovery",
            "restored_db_only": ["a-1"], "backup_only_db_only": [],
            "migration_fallback_reason": fb,
        })
        return f"heal_live_render false {rec} ≡ {listed(raw_out)}"

    if name == "docw_heal_orphan_lbl_dry_text":
        rec = _audit_rec({
            "from_version": 12, "to_version": 19, "db_issue_count": 2, "jsonl_issue_count": 2,
            "db_only": [], "orphan_relations": [{"table": "labels", "rows": 1}], "unprovable": None,
        })
        return f"heal_dry_run_render false {rec} false [] ≡ {listed(raw_out)}"

    if name == "docw_heal_v18_dry_text":
        rec = _audit_rec({
            "from_version": 18, "to_version": 19, "db_issue_count": 1, "jsonl_issue_count": 1,
            "db_only": [], "orphan_relations": [], "unprovable": None,
        })
        return f"heal_dry_run_render false {rec} false [] ≡ {listed(raw_out)}"

    return None
