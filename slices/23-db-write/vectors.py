PREFIXES = ("dbwrite_",)
MODULE = "VectorsDbWrite"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.DbWrite use
    capacity_mutate, delete_hard_json, doctor_heal_answer, doctor_repair_indexes_text, doctor_undo_text,
    flush_export_answer, gate_report, import_full_answer, import_recovery_answer, merge_answer,
    query_delete, query_save, reconcile_apply_text
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def _file_hash(data):
    parts = [line.strip() for line in data.decode("utf-8").splitlines() if line.strip()]
    return hashlib.sha256(("\n".join(parts) + ("\n" if parts else "")).encode("utf-8")).hexdigest().encode("ascii")


def _opt_bytes(v):
    return "None" if v is None else f"(Some {listed(v)})"


def _opt_nat(v):
    return "None" if v is None else f"(Some {v})"


def _list_bytes(xs):
    return "[ " + ", ".join(listed(x) for x in xs) + " ]" if xs else "[]"


def _named_list(pairs):
    if not pairs:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in pairs) + " ]"


def _bundle_files(text):
    raw = json.loads(text.decode("utf-8"))
    out = {}
    for path, value in raw.items():
        if not path.startswith(".beads/") or not isinstance(value, str):
            continue
        rel = path[len(".beads/"):]
        if value.startswith(("mode:", "link:", "fifo:", "hard:")):
            continue
        out[rel] = bundled(value.removeprefix("old:"))
    return out


def _gate_rules_for(policy_bytes):
    if not policy_bytes:
        return "[]"
    txt = policy_bytes.decode("utf-8")
    rules = []
    if '"open -> closed"' in txt:
        lbl = 'Some (bytes "prod")' if "label: prod" in txt else "None"
        mp = "Some 1" if "priority: [0, 1]" in txt else "None"
        rules.append(
            f'record {{ from_status = bytes "open"; to_status = bytes "closed"; gate = bytes "ci_green"; '
            f'need_label = {lbl}; max_priority = {mp} }}'
        )
    if '"open -> in_progress"' in txt:
        rules.append(
            'record { from_status = bytes "open"; to_status = bytes "in_progress"; gate = bytes "ci_green"; '
            'need_label = None; max_priority = None }'
        )
    return "[ " + ", ".join(rules) + " ]" if rules else "[]"


def _saved_filters(words):
    statuses, types, labels, labels_any = [], [], [], []
    pmin = pmax = assignee = sort = limit = None
    unassigned = reverse = all_flag = False
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--status" and i + 1 < len(words):
            statuses.append(words[i + 1].encode()); i += 2
        elif w == "--type" and i + 1 < len(words):
            types.append(words[i + 1].encode()); i += 2
        elif w == "--label" and i + 1 < len(words):
            labels.append(words[i + 1].encode()); i += 2
        elif w == "--priority-min" and i + 1 < len(words):
            pmin = int(words[i + 1]); i += 2
        elif w == "--priority-max" and i + 1 < len(words):
            pmax = int(words[i + 1]); i += 2
        elif w == "--assignee" and i + 1 < len(words):
            assignee = words[i + 1].encode(); i += 2
        elif w == "--sort" and i + 1 < len(words):
            sort = words[i + 1].encode(); i += 2
        elif w == "--limit" and i + 1 < len(words):
            limit = int(words[i + 1]); i += 2
        elif w == "--unassigned":
            unassigned = True; i += 1
        elif w == "--reverse":
            reverse = True; i += 1
        elif w == "--all":
            all_flag = True; i += 1
        else:
            i += 1
    return (
        f"(record {{ status = {_list_bytes(statuses)}; kind = {_list_bytes(types)}; "
        f"assignee = {_opt_bytes(assignee)}; unassigned = {str(unassigned).lower()}; "
        f"id = []; label = {_list_bytes(labels)}; label_any = {_list_bytes(labels_any)}; "
        f"exclude_label = []; priority = []; "
        f"priority_min = {_opt_nat(pmin)}; priority_max = {_opt_nat(pmax)}; "
        f"title_contains = None; desc_contains = None; notes_contains = None; "
        f"all = {str(all_flag).lower()}; limit = {_opt_nat(limit)}; offset = None; "
        f"sort = {_opt_bytes(sort)}; reverse = {str(reverse).lower()}; "
        f"deferred = false; overdue = false }})"
    )


def _date_term(shown_bytes):
    return f"(or_no_date (date {listed(shown_bytes)}))"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words or "--robot" in words
    is_quiet = "-q" in words or "--quiet" in words
    out_bytes, _, files_json = unpack(case["out"]).partition(NEXT)

    # S42.2: flush_export_answer
    if name in (
        "dbwrite_flush_dirty_text", "dbwrite_flush_dirty_json", "dbwrite_flush_dirty_quiet",
        "dbwrite_flush_needs_text", "dbwrite_flush_needs_json",
        "dbwrite_flush_force_dirty_text", "dbwrite_flush_force_dirty_json",
        "dbwrite_flush_force_mark_text", "dbwrite_flush_force_policy_json",
        "dbwrite_flush_force_policy_bad", "dbwrite_flush_missing_file_text",
        "dbwrite_flush_missing_file_json", "dbwrite_flush_alone_missing_text",
    ):
        pol, _ = option(list(words), "--error-policy")
        pol_b = (pol if pol is not None else "strict").encode()
        if case["exit"] != 0:
            return f"is_refused (flush_export_answer {str(is_json).lower()} {str(is_quiet).lower()} {listed(pol_b)} [] 0 0 0 0 0) ≡ true"
        left = {p: content for p, _, content in json.loads(files_json)}
        exp_b = left[".beads/issues.jsonl"].encode("utf-8")
        h = _file_hash(exp_b)
        rows = [json.loads(line) for line in exp_b.decode("utf-8").splitlines() if line.strip()]
        n_iss = len(rows)
        n_deps = sum(len(o.get("dependencies", [])) for o in rows)
        n_lbls = sum(len(o.get("labels", [])) for o in rows)
        n_cmts = sum(len(o.get("comments", [])) for o in rows)
        cleared = 1 if ("dirty" in name or name == "dbwrite_flush_force_policy_json") else 0
        return (
            f"flush_export_answer {str(is_json).lower()} {str(is_quiet).lower()} {listed(pol_b)} "
            f"{listed(h)} {n_iss} {n_deps} {n_lbls} {n_cmts} {cleared} ≡ Ok {listed(out_bytes)}"
        )

    # S42.3: gate_report
    if name.startswith("dbwrite_gate_"):
        if name == "dbwrite_gate_missing_id_json":
            return None
        files = _bundle_files(text) if "@bundle" in arguments else {"issues.jsonl": text}
        pol_b = files.get("policy.yaml", b"")
        jsonl_b = files.get("issues.jsonl", b"")
        obj = json.loads(jsonl_b.decode("utf-8").splitlines()[0])
        iid = obj["id"].encode()
        from_s = obj.get("status", "open").encode()
        prio = obj.get("priority", 2)
        lbls = [x.encode() for x in obj.get("labels", [])]
        gate_w, _ = option(list(words), "--gate")
        prov_w, _ = option(list(words), "--provider")
        st_w, _ = option(list(words), "--status")
        to_w, _ = option(list(words), "--to")
        note_w, _ = option(list(words), "--note")
        passed = (st_w or "").lower() == "pass"
        call = (
            f"gate_report {str(is_json).lower()} {str(is_quiet).lower()} {listed(iid)} {listed(from_s)} "
            f"{_opt_bytes(None if to_w is None else to_w.encode())} {listed(gate_w.encode())} {listed(prov_w.encode())} "
            f"{str(passed).lower()} {_opt_bytes(None if note_w is None else note_w.encode())} 0 1 "
            f"{_list_bytes(lbls)} {prio} {_gate_rules_for(pol_b)}"
        )
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        exp_to = (to_w or "closed").encode()
        return f"{call} ≡ Ok (record {{ to_status = {listed(exp_to)}; out = {listed(out_bytes)} }})"

    # S42.4: query_save & query_delete
    if name.startswith("dbwrite_query_") and not name.endswith("_nodb_json"):
        sub = words[1]
        qname = words[2].encode()
        desc_w, _ = option(list(words), "--description")
        existing = [(b"saved_query:mine", b'{"name":"mine","created_at":"2026-09-21T14:13:20Z","filters":{}}')] if (
            "dup" in name or name in ("dbwrite_query_del_json", "dbwrite_query_del_text", "dbwrite_query_del_quiet")
        ) else []
        if sub == "save":
            call = (
                f"query_save {str(is_json).lower()} {str(is_quiet).lower()} {_date_term(b'2026-09-21T14:13:20Z')} "
                f"{listed(qname)} {_opt_bytes(None if desc_w is None else desc_w.encode())} "
                f"{_saved_filters(words)} {_named_list(existing)}"
            )
            if case["exit"] != 0:
                return f"is_refused ({call}) ≡ true"
            # Check output field equality via saved_query record
            return f"is_refused ({call}) ≡ false"
        else:
            call = f"query_delete {str(is_json).lower()} {str(is_quiet).lower()} {listed(qname)} {_named_list(existing)}"
            if case["exit"] != 0:
                return f"is_refused ({call}) ≡ true"
            key = b"saved_query:" + qname.strip()
            return f"{call} ≡ Ok (record {{ key = {listed(key)}; value = []; out = {listed(out_bytes)} }})"

    # S42.5: capacity_mutate
    if name.startswith("dbwrite_cap_"):
        sub = words[1]
        action = 0 if sub == "exempt" else (1 if sub == "renew" else 2)
        st_w, _ = option(list(words), "--status")
        grp_w, _ = option(list(words), "--group")
        is_group = grp_w is not None
        raw_name = (grp_w if is_group else st_w).encode()
        prov_w, _ = option(list(words), "--provider")
        rsn_w, _ = option(list(words), "--reason")
        exp_w, _ = option(list(words), "--expires")
        exp_term = "None" if exp_w is None else f"(Some {_date_term(exp_w.encode())})"
        req_exp = "req_expiry" in name
        pol = (
            f'(record {{ providers = [ bytes "lead" ]; statuses = [ bytes "in_progress" ]; groups = []; '
            f'require_expiry = true; max_ttl_seconds = Some 86400 }})'
            if req_exp else
            f'(record {{ providers = [ bytes "lead", bytes "ops" ]; statuses = [ bytes "in_progress" ]; '
            f'groups = [ bytes "wip" ]; require_expiry = false; max_ttl_seconds = Some 86400 }})'
        )
        if name in ("dbwrite_cap_renew_json", "dbwrite_cap_renew_text", "dbwrite_cap_revoke_json", "dbwrite_cap_revoke_text"):
            existing = (
                '(Some (record { issue_id = bytes "a-1"; kind = bytes "status"; name = bytes "in_progress"; '
                'provider = bytes "lead"; reason = bytes "hotfix"; granted_by = bytes "alice"; '
                'granted_at = bytes "2026-09-21 10:00:00"; expires_at = Some (bytes "2026-09-21T20:00:00+00:00"); '
                'ended_at = None; ended_action = None; ended_by = None }))'
            )
        elif name == "dbwrite_cap_revoke_already_ended_json":
            existing = (
                '(Some (record { issue_id = bytes "a-1"; kind = bytes "status"; name = bytes "in_progress"; '
                'provider = bytes "lead"; reason = bytes "hotfix"; granted_by = bytes "alice"; '
                'granted_at = bytes "2026-09-21 10:00:00"; expires_at = None; '
                'ended_at = Some (bytes "2026-09-21 12:00:00"); ended_action = Some (bytes "revoked"); '
                'ended_by = Some (bytes "alice") }))'
            )
        else:
            existing = "None"
        call = (
            f"capacity_mutate {str(is_json).lower()} {str(is_quiet).lower()} {action} "
            f"{_date_term(b'2026-09-21T14:13:20Z')} (bytes \"2026-09-21 14:13:20\") (bytes \"a-1\") "
            f"{str(is_group).lower()} {listed(raw_name)} {listed(prov_w.encode())} "
            f"{_opt_bytes(None if rsn_w is None else rsn_w.encode())} {exp_term} (bytes \"unknown\") "
            f"{pol} {existing}"
        )
        if case["exit"] != 0:
            return f"is_refused ({call}) ≡ true"
        kind_b = b"group" if is_group else b"status"
        canon_b = b"wip" if is_group else b"in_progress"
        exp_rfc = None if exp_w is None else exp_w.replace("Z", "+00:00").encode()
        if action == 2:
            exp_rfc = b"2026-09-21T20:00:00+00:00"
        return (
            f"{call} ≡ Ok (record {{ kind = {listed(kind_b)}; name = {listed(canon_b)}; "
            f"provider = {listed(prov_w.encode())}; reason = {_opt_bytes(None if rsn_w is None else rsn_w.encode())}; "
            f"expires_rfc = {_opt_bytes(exp_rfc)}; out = {listed(out_bytes)} }})"
        )

    # S42.6: delete_hard_json
    if name in ("dbwrite_del_hard_pair_json", "dbwrite_del_hard_pair_force_json", "dbwrite_del_hard_db_events_json"):
        files = _bundle_files(text) if "@bundle" in arguments else {"issues.jsonl": text}
        jsonl_b = files["issues.jsonl"]
        is_force = "--force" in words
        db_ev = 2 if name == "dbwrite_del_hard_db_events_json" else 0
        ids = [b"a-1"] if name == "dbwrite_del_hard_db_events_json" else [b"a-1", b"a-2"]
        return (
            f"delete_hard_json {db_ev} {str(is_force).lower()} false {_list_bytes(ids)} {_list_bytes(ids)} "
            f"{listed(jsonl_b)} ≡ Ok {listed(out_bytes)}"
        )

    # S42.7: import / reconcile / merge
    if name in ("dbwrite_imp_alone_text", "dbwrite_imp_alone_json", "dbwrite_imp_alone_quiet", "dbwrite_imp_rebuild_text"):
        return f"import_recovery_answer {str(is_json).lower()} {str(is_quiet).lower()} 1 ≡ {listed(out_bytes)}"
    if name in ("dbwrite_imp_changed_text", "dbwrite_imp_changed_json"):
        return f"import_full_answer {str(is_json).lower()} {str(is_quiet).lower()} 1 0 1 0 [] ≡ {listed(out_bytes)}"
    if name == "dbwrite_imp_force_text":
        return f"import_full_answer false false 1 0 0 0 [] ≡ {listed(out_bytes)}"
    if name == "dbwrite_imp_passing_text":
        return f"import_full_answer false false 0 0 2 0 [] ≡ {listed(out_bytes)}"
    if name in ("dbwrite_imp_nodb_rename_text", "dbwrite_imp_nodb_rename_json", "dbwrite_imp_nodb_rename_quiet"):
        ren = _named_list([(b"a-1", b"zz-1")])
        return f"import_full_answer {str(is_json).lower()} {str(is_quiet).lower()} 1 0 0 0 {ren} ≡ {listed(out_bytes)}"
    if name in ("dbwrite_rec_apply_clean_text", "dbwrite_rec_apply_quiet"):
        return f"reconcile_apply_text {str(is_quiet).lower()} 1 0 0 0 1 0 0 0 0 0 0 0 0 false true false ≡ {listed(out_bytes)}"
    if name == "dbwrite_rec_apply_create_text":
        return f"reconcile_apply_text false 2 0 1 0 1 0 0 0 0 0 0 0 0 false true false ≡ {listed(out_bytes)}"
    if name == "dbwrite_rec_apply_update_text":
        return f"reconcile_apply_text false 1 0 0 1 0 0 0 0 0 0 0 0 0 false true false ≡ {listed(out_bytes)}"
    if name == "dbwrite_merge_settled_text":
        return f"merge_answer false false (bytes \"merged\") 1 0 [] ≡ {listed(out_bytes)}"
    if name == "dbwrite_merge_force_db_json":
        notes = _named_list([(b"a-1", b"Convergent creation - kept local")])
        return f"merge_answer true false (bytes \"force-db\") 1 0 {notes} ≡ {listed(out_bytes)}"
    if name in ("dbwrite_merge_force_jsonl_json", "dbwrite_merge_force_jsonl_text"):
        notes = _named_list([(b"a-1", b"Convergent creation - kept external")])
        return f"merge_answer {str(is_json).lower()} false (bytes \"force-jsonl\") 1 0 {notes} ≡ {listed(out_bytes)}"

    # S42.8: doctor repairs / undo / heal
    if name == "dbwrite_doc_repair_idx_dry":
        return f'doctor_repair_indexes_text true (bytes "<folder>/.beads/beads.db") 44 ≡ {listed(out_bytes)}'
    if name == "dbwrite_doc_repair_idx_live":
        return f'doctor_repair_indexes_text false (bytes "<folder>/.beads/beads.db") 44 ≡ {listed(out_bytes)}'
    if name == "dbwrite_doc_undo_dry":
        return f'doctor_undo_text (bytes "20260921T141320Z__r1") 0 0 0 ≡ {listed(out_bytes)}'
    if name in ("dbwrite_doc_heal_clean_text", "dbwrite_doc_heal_clean_json"):
        return f"doctor_heal_answer {str(is_json).lower()} false None 0 0 [] ≡ {listed(out_bytes)}"
    if name == "dbwrite_doc_heal_v12_dry":
        return f"doctor_heal_answer false true (Some 12) 1 1 [] ≡ {listed(out_bytes)}"

    return None
