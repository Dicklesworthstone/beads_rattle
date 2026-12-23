PREFIXES = ("examined_",)
MODULE = "VectorsExamining"
HEAD = """
from Rattle.beads_rattle.specs.Examining use doctor_report, health, inner_gitignore_missing, root_gitignore_offending, runs_list, rust_log_check
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes
"""


def _read_db_user_version(data):
    if data is None or len(data) < 100 or data[:16] != b"SQLite format 3\x00":
        return "None"
    val = int.from_bytes(data[60:64], "big")
    return f"Some {val}"


def _bundle_files(arguments, text):
    if "@bundle" in arguments:
        raw = json.loads(text)
        out = {}
        for k, v in raw.items():
            if isinstance(v, str):
                if v.startswith("link:") or v.startswith("hard:") or v == "fifo:":
                    out[k] = ("special", v)
                else:
                    s = v
                    if s.startswith("group:"):
                        s = s[6:]
                    if s.startswith("mode:"):
                        _, _, s = s[5:].partition(":")
                    if s.startswith("old:"):
                        s = s[4:]
                    if k.endswith("/"):
                        out[k] = ("dir", b"")
                    else:
                        out[k] = ("file", bundled(s))
        return out
    return {
        ".beads/issues.jsonl": ("file", text),
        ".beads/config.yaml": ("file", b"issue_prefix: zz\n"),
    }


def _health_eq(arguments, text, case):
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words
    files = _bundle_files(arguments, text)
    beads_dir_present = ".beads" not in files  # bundle creates .beads/ unless overridden by a file
    if beads_dir_present:
        db_entry = files.get(".beads/beads.db")
        db_present = db_entry is not None and db_entry[0] == "file"
        jsonl_present = (
            (files.get(".beads/issues.jsonl") is not None and files[".beads/issues.jsonl"][0] == "file")
            or (files.get(".beads/beads.jsonl") is not None and files[".beads/beads.jsonl"][0] == "file")
        )
        merge_present = False
        for k in files:
            if k.startswith(".beads/") and "/" not in k[7:]:
                name = k[7:]
                if name.startswith("MERGE_") or ".bad_" in name or ".rej" in name:
                    merge_present = True
        write_lock = ".beads/.write.lock" in files
        sync_lock = ".beads/.sync.lock" in files
        ver = _read_db_user_version(db_entry[1]) if db_present else "None"
    else:
        db_present = jsonl_present = merge_present = write_lock = sync_lock = False
        ver = "None"
    rec = (
        f"(record {{ is_json = {str(is_json).lower()}; "
        f"beads_dir_present = {str(beads_dir_present).lower()}; "
        f"db_present = {str(db_present).lower()}; "
        f"jsonl_present = {str(jsonl_present).lower()}; "
        f"merge_artifacts_present = {str(merge_present).lower()}; "
        f"orphan_write_lock = {str(write_lock).lower()}; "
        f"orphan_sync_lock = {str(sync_lock).lower()}; "
        f"schema_user_version = {ver} }})"
    )
    out = unpack(case["out"]).partition(NEXT)[0]
    return f"health {rec} ≡ record {{ text = {listed(out)}; status = {case['exit']} }}"


def _ls_eq(arguments, text, case):
    words = [w for w in arguments if not w.startswith("@")]
    is_json = "--json" in words
    files = _bundle_files(arguments, text)
    env_dir = None
    for w in arguments:
        if w.startswith("@BR_DOCTOR_RUNS_DIR="):
            env_dir = w.split("=", 1)[1]
    runs_prefix = f"{env_dir}/runs/" if env_dir else ".doctor/runs/"
    runs_dir_display = f"{env_dir}/runs" if env_dir else "<folder>/.doctor/runs"
    run_ids = sorted({
        k[len(runs_prefix):].split("/", 1)[0]
        for k in files
        if k.startswith(runs_prefix) and "/" in k[len(runs_prefix):]
    })
    entries = []
    for rid in run_ids:
        act = files.get(f"{runs_prefix}{rid}/actions.jsonl")
        action_count = len(act[1].splitlines()) if act and act[0] == "file" else 0
        rep = files.get(f"{runs_prefix}{rid}/report.json")
        has_exit, exit_neg, exit_abs = "false", "false", 0
        if rep and rep[0] == "file" and rep[1]:
            try:
                v = json.loads(rep[1]).get("exit_code")
                if isinstance(v, int) and not isinstance(v, bool) and -2147483648 <= v <= 2147483647:
                    has_exit = "true"
                    exit_neg = "true" if v < 0 else "false"
                    exit_abs = abs(v)
            except Exception:
                pass
        entries.append(
            f"record {{ run_id = {listed(rid.encode())}; has_exit = {has_exit}; exit_neg = {exit_neg}; exit_abs = {exit_abs}; action_count = {action_count} }}"
        )
    elist = "[ " + ", ".join(entries) + " ]" if entries else "[]"
    out = unpack(case["out"]).partition(NEXT)[0]
    return f"runs_list {str(is_json).lower()} {listed(runs_dir_display.encode())} {elist} ≡ {listed(out)}"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    if len(words) >= 2 and words[0] == "doctor" and words[1] == "health":
        return _health_eq(arguments, text, case)
    if len(words) >= 2 and words[0] == "doctor" and words[1] == "ls":
        return _ls_eq(arguments, text, case)
    if name in ("examined_doc_no_workspace_text", "examined_doc_no_workspace_json", "examined_doc_no_workspace_quiet"):
        is_json = "--json" in words
        is_quiet = "-q" in words
        rec = (
            f"(record {{ is_json = {str(is_json).lower()}; is_quiet = {str(is_quiet).lower()}; "
            f"is_quick = false; no_workspace = true; engine = None; file_anomalies = []; checks = [] }})"
        )
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"doctor_report {rec} ≡ record {{ text = {listed(out)}; status = {case['exit']} }}"
    # For flat doctor cases with full filesystem context, also test inner_gitignore_missing & root_gitignore_offending directly
    if name == "examined_check_inner_gitignore_incomplete_json":
        return (
            'inner_gitignore_missing (bytes "*.db\\n") ≡ [ '
            'bytes "*.db-journal", bytes "*.db-shm", bytes "*.db-wal*", bytes "*-fsqlite-ns-gate", '
            'bytes "*-fsqlite-ns-use", bytes "*.vacuum-wal-cert*", bytes "*.fsqlite-migration-state", '
            'bytes ".br-wal-index-*/", bytes ".br_recovery/", bytes ".br_history/", bytes ".write.lock", '
            'bytes ".write-waiters.lock/", bytes "*.lock", bytes "*.tmp" ]'
        )
    if name == "examined_check_root_gitignore_offending_json":
        return 'root_gitignore_offending (bytes ".beads/\\n") ≡ [ bytes ".beads/" ]'
    if name == "examined_doc_healthy_nodb_json":
        out = unpack(case["out"]).partition(NEXT)[0]
        doc = json.loads(out)
        chk = next((c for c in doc.get("checks", []) if c.get("name") == "rust_log"), None)
        if chk is not None:
            msg = f"Some {listed(chk['message'].encode())}"
            return (
                f'rust_log_check None ≡ record {{ name = bytes "rust_log"; status = 0; '
                f'message = {msg}; details = Some (bytes "\\"rust_log\\":null") }}'
            )
    return None
