"""Equations for slice 14 (`Told` and `Asking`) against the captured `br` goldens."""

PREFIXES = ("told_",)
MODULE = "VectorsTold"

_DCAP_FIXERS = [
    ("doctor.gitignore_repair", "configs", True, True, ["gitignore.beads_inner", "gitignore.root"], ["fm-configs-gitignore-leaking-beads"]),
    ("doctor.merge_artifact_quarantine", "state_files", True, True, ["jsonl.merge_artifacts"], ["fm-state_files-merge-artifact-stuck"]),
    ("doctor.startup_cache_quarantine", "configs", True, True, ["startup_cache.health"], ["fm-configs-startup-cache-poisoned"]),
    ("doctor.recovery_artifacts_aged_quarantine", "state_files", True, True, ["db.recovery_artifacts.aged"], ["fm-state_files-recovery-artifacts-orphaned"]),
    ("doctor.export_hash_cache_repair", "caches_indexes", True, True, ["db.export_hash_cache"], ["fm-caches_indexes-export-hash-cache-divergence"]),
    ("doctor.base_jsonl_symlink_quarantine", "state_files", True, True, ["base_jsonl"], ["fm-state_files-base-jsonl-missing-or-stale"]),
    ("doctor.base_jsonl_regen", "state_files", True, True, ["base_jsonl"], ["fm-state_files-base-jsonl-missing-or-stale"]),
    ("doctor.orphan_tmp_quarantine", "state_files", True, True, ["tmp_files_orphan"], ["fm-state_files-orphan-tmp-files"]),
    ("doctor.jsonl_trailing_newline_append", "state_files", True, True, ["jsonl_eof_newline"], ["fm-state_files-jsonl-missing-trailing-newline"]),
    ("doctor.jsonl_bom_strip", "state_files", True, True, ["jsonl_bom"], ["fm-state_files-jsonl-utf8-bom-prefix"]),
    ("doctor.jsonl_crlf_to_lf", "state_files", True, True, ["jsonl_crlf"], ["fm-state_files-jsonl-crlf-line-endings"]),
    ("doctor.jsonl_world_writable_chmod", "permissions", True, True, ["permissions.jsonl_world_writable"], ["fm-permissions-jsonl-world-writable"]),
    ("doctor.config_yaml_secret_chmod", "permissions", True, True, ["permissions.config_yaml_secrets"], ["fm-permissions-config-yaml-mode-leaks-secrets"]),
    ("doctor.db_sidecar_mode_chmod", "permissions", True, True, ["permissions.db_sidecars"], ["fm-permissions-db-sidecar-mode-too-open"]),
    ("doctor.inner_gitignore_append", "configs", True, True, ["gitignore.beads_inner_present"], ["fm-configs-gitignore-leaking-beads"]),
    ("doctor.inner_gitignore_create", "configs", True, True, ["gitignore.beads_inner_present"], ["fm-configs-gitignore-leaking-beads"]),
    ("doctor.dirty_bitmap_orphan_prune", "caches_indexes", True, True, ["dirty_bitmap"], ["fm-caches_indexes-dirty-bitmap-divergence"]),
    ("doctor.comments_orphan_prune", "caches_indexes", True, True, ["comments.orphans"], ["fm-caches_indexes-comments-orphans"]),
    ("doctor.labels_orphan_prune", "caches_indexes", True, True, ["labels.orphans"], ["fm-caches_indexes-labels-orphans"]),
    ("doctor.dependencies_orphan_prune", "caches_indexes", True, True, ["dependencies.orphans"], ["fm-caches_indexes-dependencies-orphans"]),
    ("doctor.wal_checkpoint_truncate", "state_files", True, True, ["wal_size"], ["fm-state_files-wal-oversized"]),
    ("doctor.null_defaults_backfill", "schemas", True, True, ["db.null_defaults"], ["fm-schemas-missing-required-column"]),
    ("doctor.repair_recoverable_db_state", "caches_indexes", True, False, ["db.recoverable_anomalies", "db.sidecars"], ["fm-caches_indexes-blocked-cache-stale", "fm-state_files-wal-shm-sidecar-orphan"]),
    ("doctor.repair_partial_indexes", "caches_indexes", True, False, ["sqlite.integrity_check", "sqlite3.integrity_check"], ["fm-caches_indexes-partial-index-stale"]),
    ("doctor.repair_via_vacuum", "state_files", True, False, ["sqlite.integrity_check", "sqlite3.integrity_check"], ["fm-state_files-sqlite-page-malformed"]),
    ("doctor.db_bloat_vacuum", "caches_indexes", False, False, ["db_bloat"], ["fm-caches_indexes-db-bloat-vs-jsonl"]),
    ("doctor.repair_database_from_jsonl", "state_files", True, True, ["db.open", "counts.db_vs_jsonl", "schema.tables", "schema.columns"], ["fm-state_files-jsonl-row-count-mismatch", "fm-state_files-empty-or-truncated-database", "fm-state_files-sqlite-page-malformed", "fm-schemas-missing-required-table", "fm-schemas-missing-required-column", "fm-caches_indexes-blocked-cache-stale"]),
    ("doctor.repair_database_sidecars", "state_files", True, True, ["db.sidecars"], ["fm-state_files-wal-shm-sidecar-orphan"]),
    ("refuse_gates.schema_version_downgrade", "schemas", False, False, ["schema.columns"], []),
    ("refuse_gates.recovery_fingerprint_integrity", "state_files", False, False, ["db.recovery_artifacts"], []),
]

_DCAP_DETECTORS = [
    ("beads_dir", "configs", "error", True),
    ("metadata", "configs", "error", True),
    ("gitignore.beads_inner", "configs", "warn", True),
    ("gitignore.root", "configs", "warn", True),
    ("routes_jsonl", "routes_external", "warn", True),
    ("routes.targets", "routes_external", "warn", True),
    ("rust_log", "observability", "warn", True),
    ("permissions.beads_dir", "permissions", "warn", True),
    ("config.yaml", "configs", "warn", True),
    ("config.unknown_keys", "configs", "warn", True),
    ("policy.unknown_keys", "configs", "warn", True),
    ("metadata.json", "configs", "warn", True),
    ("binary_version", "external_artifacts", "warn", True),
    ("write_lock", "concurrency_primitives", "warn", True),
    ("jsonl.parse", "state_files", "error", True),
    ("jsonl.merge_artifacts", "state_files", "warn", True),
    ("base_jsonl", "state_files", "warn", True),
    ("base_jsonl.missing_post_flush", "state_files", "warn", False),
    ("dirty_bitmap", "caches_indexes", "warn", False),
    ("doctor.runs_dir", "observability", "warn", True),
    ("doctor.runs_creatable", "permissions", "warn", True),
    ("permissions.recovery_dir", "permissions", "warn", True),
    ("permissions.write_lock", "permissions", "warn", True),
    ("permissions.root_gitignore", "permissions", "warn", True),
    ("permissions.db_sidecars", "permissions", "warn", True),
    ("jsonl.duplicate_ids", "state_files", "warn", False),
    ("comments.orphans", "caches_indexes", "warn", False),
    ("labels.orphans", "caches_indexes", "warn", False),
    ("dependencies.orphans", "caches_indexes", "warn", False),
    ("permissions.config_yaml_secrets", "permissions", "warn", True),
    ("br_path_dupes", "external_artifacts", "warn", True),
    ("gitignore.beads_inner_present", "configs", "warn", True),
    ("git.tracked_runtime_files", "configs", "info", True),
    ("permissions.jsonl_world_writable", "permissions", "warn", True),
    ("tmp_files_orphan", "state_files", "warn", True),
    ("jsonl_size", "state_files", "warn", True),
    ("br_history.size", "state_files", "warn", True),
    ("jsonl_eof_newline", "state_files", "warn", True),
    ("jsonl_crlf", "state_files", "warn", True),
    ("jsonl_bom", "state_files", "warn", True),
    ("db_bloat", "caches_indexes", "warn", True),
    ("wal_size", "state_files", "warn", True),
    ("startup_cache.health", "configs", "warn", True),
    ("sync_jsonl_path", "state_files", "warn", True),
    ("sync_conflict_markers", "state_files", "error", True),
    ("db.exists", "state_files", "error", True),
    ("db.open", "state_files", "error", True),
    ("db.sidecars", "state_files", "error", True),
    ("db.namespace_identity", "state_files", "error", True),
    ("db.read_only_open_observational", "state_files", "warn", True),
    ("db.recovery_artifacts", "state_files", "info", True),
    ("db.recovery_preservation", "state_files", "error", True),
    ("db.recovery_artifacts.aged", "state_files", "warn", True),
    ("db.foreign_recovery_debris", "state_files", "info", True),
    ("db.export_hash_cache", "caches_indexes", "warn", True),
    ("schema.tables", "schemas", "error", True),
    ("schema.columns", "schemas", "error", True),
    ("schema.inspect", "schemas", "error", True),
    ("db.null_defaults", "schemas", "warn", True),
    ("sqlite.integrity_check", "state_files", "error", True),
    ("db.recoverable_anomalies", "caches_indexes", "warn", False),
    ("counts.db_vs_jsonl", "state_files", "warn", False),
    ("sync.metadata", "state_files", "warn", False),
    ("sqlite3.integrity_check", "state_files", "error", False),
    ("db.write_probe", "state_files", "warn", False),
    ("audit.suspect_close_reasons", "agent_coordination", "warn", True),
]

_DCAP_FINDINGS = [
    ("jsonl.parse", "fm-state_files-jsonl-malformed-utf8"),
    ("sync.merge_pending", "fm-state_files-sync-merge-pending"),
    ("jsonl.merge_artifacts", "fm-state_files-merge-artifact-stuck"),
    ("base_jsonl", "fm-state_files-base-jsonl-missing-or-stale"),
    ("base_jsonl.missing_post_flush", "fm-state_files-base-jsonl-missing-or-stale"),
    ("dirty_bitmap", "fm-caches_indexes-dirty-bitmap-divergence"),
    ("doctor.runs_dir", "fm-observability-doctor-runs-dir-grows-unbounded"),
    ("doctor.runs_creatable", "fm-permissions-doctor-runs-not-creatable"),
    ("permissions.recovery_dir", "fm-permissions-recovery-dir-not-writable"),
    ("permissions.write_lock", "fm-state_files-orphaned-write-lock"),
    ("permissions.root_gitignore", "fm-permissions-gitignore-not-writable-blocks-repair"),
    ("permissions.db_sidecars", "fm-permissions-db-sidecar-mode-too-open"),
    ("jsonl.duplicate_ids", "fm-state_files-jsonl-duplicate-ids"),
    ("comments.orphans", "fm-caches_indexes-comments-orphans"),
    ("labels.orphans", "fm-caches_indexes-labels-orphans"),
    ("dependencies.orphans", "fm-caches_indexes-dependencies-orphans"),
    ("permissions.config_yaml_secrets", "fm-permissions-config-yaml-mode-leaks-secrets"),
    ("br_path_dupes", "fm-external_artifacts-multiple-br-in-path"),
    ("gitignore.beads_inner_present", "fm-configs-gitignore-leaking-beads"),
    ("permissions.jsonl_world_writable", "fm-permissions-jsonl-world-writable"),
    ("tmp_files_orphan", "fm-state_files-orphan-tmp-files"),
    ("jsonl_size", "fm-state_files-jsonl-oversized"),
    ("br_history.size", "fm-state_files-br-history-grows-unbounded"),
    ("jsonl_eof_newline", "fm-state_files-jsonl-missing-trailing-newline"),
    ("jsonl_crlf", "fm-state_files-jsonl-crlf-line-endings"),
    ("jsonl_bom", "fm-state_files-jsonl-utf8-bom-prefix"),
    ("db_bloat", "fm-caches_indexes-db-bloat-vs-jsonl"),
    ("wal_size", "fm-state_files-wal-oversized"),
    ("startup_cache.health", "fm-configs-startup-cache-poisoned"),
    ("sync_jsonl_path", "fm-state_files-jsonl-row-count-mismatch"),
    ("sync_conflict_markers", "fm-state_files-jsonl-conflict-markers"),
    ("db.exists", "fm-state_files-empty-or-truncated-database"),
    ("db.open", "fm-state_files-sqlite-page-malformed"),
    ("db.sidecars", "fm-state_files-wal-shm-sidecar-orphan"),
    ("db.read_only_open_observational", "fm-state_files-read-only-open-not-observational"),
    ("db.recovery_artifacts", "fm-state_files-recovery-artifacts-orphaned"),
    ("db.recovery_artifacts.aged", "fm-state_files-recovery-artifacts-orphaned"),
    ("db.foreign_recovery_debris", "fm-state_files-recovery-artifacts-orphaned"),
    ("db.export_hash_cache", "fm-caches_indexes-export-hash-cache-divergence"),
    ("db.recoverable_anomalies", "fm-caches_indexes-blocked-cache-stale"),
    ("counts.db_vs_jsonl", "fm-state_files-jsonl-row-count-mismatch"),
    ("sync.metadata", "fm-state_files-dirty-flag-divergence"),
    ("sqlite.integrity_check", "fm-state_files-sqlite-page-malformed"),
    ("sqlite3.integrity_check", "fm-state_files-sqlite-page-malformed"),
    ("db.write_probe", "fm-state_files-sqlite-page-malformed"),
    ("db.null_defaults", "fm-schemas-missing-required-column"),
    ("schema.tables", "fm-schemas-missing-required-table"),
    ("schema.columns", "fm-schemas-missing-required-column"),
    ("schema.inspect", "fm-schemas-issue-column-order-divergence"),
    ("beads_dir", "fm-configs-metadata-json-stale"),
    ("metadata", "fm-configs-metadata-json-stale"),
    ("metadata.json", "fm-configs-metadata-json-stale"),
    ("gitignore.beads_inner", "fm-configs-gitignore-leaking-beads"),
    ("gitignore.root", "fm-configs-gitignore-leaking-beads"),
    ("config.yaml", "fm-configs-yaml-malformed"),
    ("config.unknown_keys", "fm-configs-unknown-keys"),
    ("policy.unknown_keys", "fm-configs-policy-unknown-keys"),
    ("git.tracked_runtime_files", "fm-configs-vcs-tracked-runtime-files"),
    ("audit.suspect_close_reasons", "fm-agent_coordination-suspect-close-reason"),
    ("policy.workflow_statuses", "fm-agent_coordination-workflow-status-out-of-set"),
    ("routes_jsonl", "fm-routes_external-routes-jsonl-corrupt"),
    ("routes.targets", "fm-routes_external-route-target-missing"),
    ("rust_log", "fm-observability-rust-log-noisy-breaks-json"),
    ("permissions.beads_dir", "fm-permissions-beads-dir-readonly"),
    ("binary_version", "fm-external_artifacts-binary-version-mismatch"),
    ("write_lock", "fm-concurrency_primitives-orphaned-write-lock"),
    ("db.no_db_mode", "fm-state_files-no-db-mode-db-checks-skipped"),
    ("dep.dead_closed_blocking_edges", "fm-dependencies-dead-closed-blocking-edges"),
    ("dep.fully_unblocked_open", "fm-dependencies-fully-unblocked-open-issues"),
]


def _q(s):
    return f'bytes "{s}"'


def _blist(items):
    if not items:
        return "[]"
    return "[ " + ", ".join(_q(x) for x in items) + " ]"


def _dcap_tables():
    fixers = ",\n    ".join(
        f'record {{ id = {_q(i)}; subsystem = {_q(sub)}; auto_fixable = {str(af).lower()}; '
        f'mutates = {str(m).lower()}; addressed = {_blist(addr)}; filters = {_blist(flts)} }}'
        for i, sub, af, m, addr, flts in _DCAP_FIXERS
    )
    detectors = ",\n    ".join(
        f'record {{ id = {_q(i)}; subsystem = {_q(sub)}; severity = {_q(sev)}; fast_path = {str(fp).lower()} }}'
        for i, sub, sev, fp in _DCAP_DETECTORS
    )
    findings = ",\n    ".join(
        f'record {{ check_name = {_q(cn)}; finding_id = {_q(fi)} }}'
        for cn, fi in _DCAP_FINDINGS
    )
    return (
        f"abbrev dcap_fixers : List DocFixer\ndcap_fixers = [\n    {fixers}\n  ]\n\n"
        f"abbrev dcap_detectors : List DocDetector\ndcap_detectors = [\n    {detectors}\n  ]\n\n"
        f"abbrev dcap_findings : List DocFinding\ndcap_findings = [\n    {findings}\n  ]\n"
    )


HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Asking use query_list, query_run
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Told use
    capabilities_text_with_detail, command_path, doctor_capabilities_page, doctor_explain_list,
    doctor_explain_lookup, doctor_explain_no_ws, output_mode, schema_page
from Rattle.beads_rattle.types use
    told-DocDetector as DocDetector, told-DocFinding as DocFinding, told-DocFixer as DocFixer
from RattleGenerated.Prelude use Err, None, Ok, Option, Result, Some
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev is_none_opt : {A : Type 0} → Option A → Bool
is_none_opt None = true
is_none_opt (Some _) = false
""" + "\n" + _dcap_tables()

_DB_CACHE = {}


def _bundle_parts(text):
    obj = json.loads(text.decode())
    jsonl_bytes = bundled(obj[".beads/issues.jsonl"]) if ".beads/issues.jsonl" in obj else b""
    db_spec = obj.get(".beads/beads.db")
    if db_spec is None:
        return jsonl_bytes, []
    if db_spec not in _DB_CACHE:
        data = bytearray(bundled(db_spec))
        if len(data) >= 20 and data[18:20] == b"\x02\x02":
            data[18:20] = b"\x01\x01"
        conn = sqlite3.connect(":memory:")
        conn.deserialize(bytes(data))
        rows = [(k.encode(), v.encode()) for k, v in conn.execute("SELECT key, value FROM config").fetchall()]
        conn.close()
        _DB_CACHE[db_spec] = rows
    return jsonl_bytes, _DB_CACHE[db_spec]


def _named_list(rows):
    if not rows:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in rows) + " ]"


def _opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _list_bytes(vals):
    if not vals:
        return "[]"
    return "[ " + ", ".join(listed(v) for v in vals) + " ]"


def _basic_fmt_code(val):
    return {"text": 1, "json": 2, "toon": 3}.get(val, 0)


def _env_basic_fmt(arguments):
    env = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, _, v = w[1:].partition("=")
            env[k] = v
    raw = env.get("BR_OUTPUT_FORMAT") or env.get("TOON_DEFAULT_FORMAT") or ""
    return _basic_fmt_code(raw.strip().lower())


def _parse_run_args(words, env_fmt):
    # Parse CLI args for `query run <NAME> [OPTIONS]` matching shell/src/asking.rt.
    status, kind, ids, label, label_any, excl, prio = [], [], [], [], [], [], []
    assignee = pmin = pmax = tc = dc = nc = lim = off = srt = fields = None
    unassigned = all_f = rev = deferred = overdue = long_f = pretty = tree = wrap = stats_f = False
    global_json = quiet = False
    fmt_opt = None
    pos = []
    i = 0
    while i < len(words):
        w = words[i]
        i += 1
        if w == "--json":
            global_json = True
        elif w in ("-q", "--quiet"):
            quiet = True
        elif w == "--stats":
            stats_f = True
        elif w in ("--no-db", "--no-daemon", "--no-auto-flush", "--no-auto-import", "--allow-stale", "--no-color"):
            pass
        elif w in ("-s", "--status"):
            status.append(words[i].encode()); i += 1
        elif w in ("-t", "--type"):
            kind.append(words[i].encode()); i += 1
        elif w == "--assignee":
            assignee = words[i].encode(); i += 1
        elif w == "--unassigned":
            unassigned = True
        elif w == "--id":
            ids.append(words[i].encode()); i += 1
        elif w in ("-l", "--label"):
            label.append(words[i].encode()); i += 1
        elif w == "--label-any":
            label_any.append(words[i].encode()); i += 1
        elif w == "--exclude-label":
            excl.append(words[i].encode()); i += 1
        elif w in ("-p", "--priority"):
            prio.append(words[i].encode()); i += 1
        elif w == "--priority-min":
            pmin = int(words[i]); i += 1
        elif w == "--priority-max":
            pmax = int(words[i]); i += 1
        elif w == "--title-contains":
            tc = words[i].encode(); i += 1
        elif w == "--desc-contains":
            dc = words[i].encode(); i += 1
        elif w == "--notes-contains":
            nc = words[i].encode(); i += 1
        elif w in ("-a", "--all"):
            all_f = True
        elif w == "--limit":
            lim = int(words[i]); i += 1
        elif w == "--offset":
            off = int(words[i]); i += 1
        elif w == "--sort":
            srt = words[i].encode(); i += 1
        elif w in ("-r", "--reverse"):
            rev = True
        elif w == "--deferred":
            deferred = True
        elif w == "--overdue":
            overdue = True
        elif w == "--long":
            long_f = True
        elif w == "--pretty":
            pretty = True
        elif w == "--tree":
            tree = True
        elif w == "--wrap":
            wrap = True
        elif w == "--format":
            fmt_opt = words[i]; i += 1
        elif w == "--fields":
            fields = words[i].encode(); i += 1
        else:
            pos.append(w)
    # Effective output mode (1=Text, 2=Json, 3=Csv, 4=Toon) matching list.rs
    if global_json:
        mode = 2
    elif fmt_opt == "json":
        mode = 2
    elif fmt_opt == "csv":
        mode = 3
    elif fmt_opt == "toon":
        mode = 4
    elif fmt_opt == "text":
        mode = 1
    elif env_fmt == 2:
        mode = 2
    elif env_fmt == 3:
        mode = 4
    else:
        mode = 1
    is_silent = quiet and mode in (1, 3)
    flt = (
        f"record {{ status = {_list_bytes(status)}; kind = {_list_bytes(kind)}; "
        f"assignee = {_opt_bytes(assignee)}; unassigned = {str(unassigned).lower()}; "
        f"id = {_list_bytes(ids)}; label = {_list_bytes(label)}; "
        f"label_any = {_list_bytes(label_any)}; exclude_label = {_list_bytes(excl)}; "
        f"priority = {_list_bytes(prio)}; priority_min = {_opt_nat(pmin)}; priority_max = {_opt_nat(pmax)}; "
        f"title_contains = {_opt_bytes(tc)}; desc_contains = {_opt_bytes(dc)}; notes_contains = {_opt_bytes(nc)}; "
        f"all = {str(all_f).lower()}; limit = {_opt_nat(lim)}; offset = {_opt_nat(off)}; "
        f"sort = {_opt_bytes(srt)}; reverse = {str(rev).lower()}; "
        f"deferred = {str(deferred).lower()}; overdue = {str(overdue).lower()} }}"
    )
    rargs = (
        f"(record {{ filters = {flt}; long = {str(long_f).lower()}; pretty = {str(pretty).lower()}; "
        f"tree = {str(tree).lower()}; wrap = {str(wrap).lower()}; stats = {str(stats_f).lower()}; "
        f"mode = {mode}; fields = {_opt_bytes(fields)} }})"
    )
    return pos[0].encode(), rargs, is_silent


def equation(name, arguments, text, case, is_agreed_refusal):
    # Wrong CLI use, tty, agreed refusals, or shell-only help/version/env/save/delete cases are tested on the running program.
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    if name.startswith(("told_q_save_", "told_q_del_")):
        return None

    out = unpack(case["out"])
    words = [w for w in arguments if not w.startswith("@")]
    env_fmt = _env_basic_fmt(arguments)

    # S34.2 / S34.4 / S34.5: output_mode + schema_page
    if name.startswith("told_cap_base_") or name.startswith("told_rdocs_"):
        gjson = "--json" in words
        quiet = "-q" in words or "--quiet" in words
        fmt = _basic_fmt_code(words[words.index("--format") + 1]) if "--format" in words else 0
        if out == b"":
            want = 0
        elif out.startswith(b"{"):
            want = 2
        elif out.startswith(b"tool: br"):
            want = 3
        else:
            want = 1
        return f"output_mode {str(gjson).lower()} {str(quiet).lower()} {fmt} {env_fmt} ≡ {want}"

    if name.startswith("told_schema_"):
        if name in ("told_schema_clock_3", "told_schema_clock_4", "told_schema_clock_9", "told_schema_clock_0"):
            stamp = shown_at(clock_in(arguments))
            idx = out.index(stamp)
            pre, suf = out[:idx], out[idx + len(stamp):]
            return f"schema_page {listed(pre)} {listed(stamp)} {listed(suf)} ≡ {listed(out)}"
        gjson = "--json" in words
        quiet = "-q" in words or "--quiet" in words
        fmt = _basic_fmt_code(words[words.index("--format") + 1]) if "--format" in words else 0
        if out == b"":
            want = 0
        elif out.startswith(b'{"tool"'):
            want = 2
        elif out.startswith(b"tool: br"):
            want = 3
        else:
            want = 1
        return f"output_mode {str(gjson).lower()} {str(quiet).lower()} {fmt} {env_fmt} ≡ {want}"

    # S34.3: capabilities --command path normalization & alias resolution
    if name.startswith("told_cap_cmd_"):
        if "-q" in words and "--json" not in words and "--format" not in words:
            return None  # quiet short-circuits before command_path
        opt = "--command" if "--command" in words else "--for"
        raw = words[words.index(opt) + 1].encode()
        if case["exit"] != 0:
            return f"command_path {listed(raw)} ≡ None"
        if out.startswith(b"{"):
            canonical = json.loads(out.decode())["command_detail"]["path"].encode()
            return f"command_path {listed(raw)} ≡ Some {listed(canonical)}"
        if out.startswith(b"br 0.7.6"):
            if name == "told_cap_cmd_raw_spaces_text":
                marker = b"Command detail: " + raw + b"\n"
                i = out.index(marker)
                j = out.index(b"\nSafety:\n")
                return (
                    f"capabilities_text_with_detail {listed(out[:i])} {listed(out[j + 1:])} "
                    f"{listed(raw)} {listed(out[i + len(marker):j])} ≡ {listed(out)}"
                )
            for line in out.decode().splitlines():
                if line.startswith("  canonical: "):
                    canonical = line.split("  canonical: ", 1)[1].split("  operation: ", 1)[0].encode()
                    return f"command_path {listed(raw)} ≡ Some {listed(canonical)}"
        return None  # TOON detail checked via JSON twin & running program

    # S34.6: doctor capabilities (oracle appends \x1e + files for doctor)
    if name.startswith("told_dcap_"):
        if case["exit"] != 0 or name in ("told_dcap_fjson", "told_dcap_ftoon"):
            # Unfiltered full JSON (~20KB) is checked on the running program; all filtered JSON & text cases are checked here.
            return None
        body = out.partition(NEXT)[0]
        is_json = "--format" in words and words[words.index("--format") + 1] in ("json", "toon")
        flt = words[words.index("--command") + 1].encode() if "--command" in words else None
        return (
            f"doctor_capabilities_page {str(is_json).lower()} {_opt_bytes(flt)} "
            f"dcap_fixers dcap_detectors dcap_findings ≡ {listed(body)}"
        )

    if name.startswith("told_drdocs_"):
        return None  # fixed text constant in shell

    # S34.7: doctor explain
    if name.startswith("told_dexp_"):
        if name in ("told_dexp_git_rf", "told_dexp_bad_env"):
            return None  # shell env / flat-doctor prefix check
        if name in ("told_dexp_ws_text", "told_dexp_ws_json"):
            return None  # inside a workspace: answered by slice 24 (doctordb), whose own equations cover it; tested on the running program
        body = out.partition(NEXT)[0]
        is_json = "--json" in words
        if "--list" in words:
            if is_json and name != "told_dexp_list_json":
                return None  # identical to told_dexp_list_json
            if not is_json and name != "told_dexp_list_text":
                return None  # identical to told_dexp_list_text
            return f"doctor_explain_list {str(is_json).lower()} dcap_findings ≡ {listed(body)}"
        target = words[words.index("explain") + 1].encode()
        if case["exit"] != 0:
            return f"is_none_opt (doctor_explain_lookup {listed(target)} dcap_findings) ≡ true"
        stamp = shown_at(clock_in(arguments))
        return (
            f"doctor_explain_no_ws {str(is_json).lower()} {listed(target)} {listed(stamp)} "
            f"dcap_fixers dcap_detectors dcap_findings ≡ Some {listed(body)}"
        )

    # S34.8: query list
    if name.startswith("told_q_list_"):
        if case["exit"] != 0:
            return None  # shell checks workspace / --no-db / auto-import JSONL
        quiet = "-q" in words or "--quiet" in words
        is_json = "--json" in words or (not quiet and env_fmt == 2)
        if quiet and not is_json:
            return None  # shell suppresses stdout
        _, rows = _bundle_parts(text) if "@bundle" in arguments else (text, [])
        return f"query_list {str(is_json).lower()} {_named_list(rows)} ≡ {listed(out)}"

    # S34.9: query run
    if name.startswith("told_q_run_"):
        if "--no-db" in words or name == "told_q_run_no_ws":
            return None  # shell checks workspace / --no-db
        jsonl_bytes, rows = _bundle_parts(text) if "@bundle" in arguments else (text, [])
        qname, rargs, is_silent = _parse_run_args(words[2:], env_fmt)
        if is_silent:
            return None  # shell suppresses text/csv output on -q
        now_term = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        asked = f"query_run {now_term} {listed(qname)} {rargs} {_named_list(rows)} {listed(jsonl_bytes)}"
        if case["exit"] == 0:
            return f"{asked} ≡ Ok {listed(out)}"
        return f"is_refused ({asked}) ≡ true"

    return None
