# Slice 24-doctor-db (`doctordb_`): DB-backed `doctor`, `doctor --quick`,
# `doctor migrate-schema plan`, `doctor --git-runtime-files`,
# `doctor --robot-triage`, and `doctor explain` inside a `.beads` workspace.
import hashlib
import json
import struct

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

TWO = jsonl(issue("a-1"), issue("a-2"))
OTHER_ONE = jsonl(issue("b-1"))


def db_bundle(kind, text=ONE, drop_ns=True, old_lock=True, inner_gi=True, extra=None, drop_jsonl=False):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    if inner_gi:
        files[".beads/.gitignore"] = GOOD_INNER
    if old_lock:
        files[".beads/.write.lock"] = "old:"
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if extra:
        files.update(extra)
    return json.dumps(files)


def git_index(paths):
    entries = bytearray()
    for p in sorted(paths):
        pb = p.encode("utf-8")
        hdr = struct.pack(">IIIIIIIIII20sH", 0, 0, 0, 0, 0, 0, 0o100644, 0, 0, 0, b"\x00" * 20, min(len(pb), 0xFFF))
        entry = hdr + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        entries += entry
    body = b"DIRC" + struct.pack(">II", 2, len(paths)) + bytes(entries)
    return "hex:" + (body + hashlib.sha1(body).digest()).hex()


def git_root(paths):
    return {
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
        ".git/objects/info/": "mode:755:",
        ".git/refs/heads/": "mode:755:",
        ".git/index": git_index(paths),
    }


CLEAN_OK = db_bundle("clean", ONE)
DIRTY_OK = db_bundle("dirty", ONE)

# ---- S43.1: doctor --robot-triage
case("doctordb_triage_healthy", CLEAN_OK, ["@bundle", "doctor", "--robot-triage"])
case("doctordb_triage_warn_only", db_bundle("clean", ONE, inner_gi=False), ["@bundle", "doctor", "--robot-triage"])
case("doctordb_triage_error_ns", db_bundle("clean", ONE, drop_ns=False), ["@bundle", "doctor", "--robot-triage"])
case("doctordb_triage_nodb", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--robot-triage"])
case("doctordb_triage_quiet", CLEAN_OK, ["@bundle", "doctor", "-q", "--robot-triage"])
case("doctordb_triage_with_json", CLEAN_OK, ["@bundle", "doctor", "--json", "--robot-triage"])
case("doctordb_triage_no_ws", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "--robot-triage"])

# ---- S43.2: doctor --git-runtime-files
case("doctordb_git_nongit_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("doctordb_git_clean_text", bundle(root=git_root([".beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files"])
case("doctordb_git_clean_json", bundle(root=git_root([".beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("doctordb_git_tracked_text", bundle(root=git_root([".beads/beads.db", ".beads/beads.db-wal", ".beads/.write.lock", ".beads/.br_recovery/a.bak", ".beads/.br_history/h.jsonl", ".beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files"])
case("doctordb_git_tracked_json", bundle(root=git_root([".beads/beads.db", ".beads/beads.db-wal", ".beads/.write.lock", ".beads/.br_recovery/a.bak", ".beads/.br_history/h.jsonl", ".beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("doctordb_git_with_db_json", db_bundle("clean", ONE, extra=git_root([".beads/beads.db", ".beads/issues.jsonl"])), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("doctordb_git_in_sub_json", bundle(root=git_root([".beads/beads.db-shm", ".beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "@in=sub", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("doctordb_git_nested_beads_json", bundle(root=git_root(["proj/.beads/beads.db", "proj/.beads/issues.jsonl"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("doctordb_git_err_triage", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "--robot-triage"])
case("doctordb_git_err_sub", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "health"])

# ---- S43.3: doctor explain inside a workspace
case("doctordb_explain_base_db_text", CLEAN_OK, ["@bundle", "doctor", "explain", "base_jsonl"])
case("doctordb_explain_base_db_json", CLEAN_OK, ["@bundle", "doctor", "explain", "base_jsonl", "--json"])
case("doctordb_explain_merge_db_text", CLEAN_OK, ["@bundle", "doctor", "explain", "sync.merge_pending"])
case("doctordb_explain_merge_db_json", CLEAN_OK, ["@bundle", "doctor", "explain", "sync.merge_pending", "--json"])
case("doctordb_explain_counts_json", CLEAN_OK, ["@bundle", "doctor", "explain", "counts.db_vs_jsonl", "--json"])
case("doctordb_explain_notobs_text", CLEAN_OK, ["@bundle", "doctor", "explain", "policy.workflow_statuses"])
case("doctordb_explain_notobs_json", CLEAN_OK, ["@bundle", "doctor", "explain", "policy.workflow_statuses", "--json"])
case("doctordb_explain_warn_gi_text", db_bundle("clean", ONE, inner_gi=False), ["@bundle", "doctor", "explain", "gitignore.beads_inner_present"])
case("doctordb_explain_warn_gi_json", db_bundle("clean", ONE, inner_gi=False), ["@bundle", "doctor", "explain", "gitignore.beads_inner_present", "--json"])
case("doctordb_explain_by_fmid_json", db_bundle("clean", ONE, inner_gi=False), ["@bundle", "doctor", "explain", "fm-configs-gitignore-leaking-beads", "--json"])
case("doctordb_explain_db_missing_text", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "explain", "db.exists"])
case("doctordb_explain_db_missing_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "explain", "db.exists", "--json"])
case("doctordb_explain_drift_json", db_bundle("clean", TWO), ["@bundle", "doctor", "explain", "db.export_hash_cache", "--json"])
case("doctordb_explain_dirty_json", DIRTY_OK, ["@bundle", "doctor", "explain", "sync.metadata", "--json"])
case("doctordb_explain_nodb_mode_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "explain", "db.no_db_mode", "--json"])
case("doctordb_explain_git_notobs_json", bundle(root=git_root([".beads/beads.db"]), **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "explain", "git.tracked_runtime_files", "--json"])

# ---- S43.4: doctor and doctor --quick beside an existing beads.db
case("doctordb_db_clean_text", CLEAN_OK, ["@bundle", "doctor"])
case("doctordb_db_clean_json", CLEAN_OK, ["@bundle", "doctor", "--json"])
case("doctordb_db_clean_quick_text", CLEAN_OK, ["@bundle", "doctor", "--quick"])
case("doctordb_db_clean_quick_json", CLEAN_OK, ["@bundle", "doctor", "--quick", "--json"])
case("doctordb_db_clean_quiet", CLEAN_OK, ["@bundle", "doctor", "-q"])
case("doctordb_db_ns_mismatch_quick_text", db_bundle("clean", ONE, drop_ns=False), ["@bundle", "doctor", "--quick"])
case("doctordb_db_ns_incomplete_json", db_bundle("clean", ONE, extra={".beads/beads.db-fsqlite-ns-gate": ""}), ["@bundle", "doctor", "--json"])
case("doctordb_db_dirty_text", DIRTY_OK, ["@bundle", "doctor"])
case("doctordb_db_dirty_json", DIRTY_OK, ["@bundle", "doctor", "--json"])
case("doctordb_db_dirty_quick_json", DIRTY_OK, ["@bundle", "doctor", "--quick", "--json"])
case("doctordb_db_flush_needed_json", db_bundle("flush_needed", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_drift_text", db_bundle("clean", TWO), ["@bundle", "doctor"])
case("doctordb_db_drift_json", db_bundle("clean", TWO), ["@bundle", "doctor", "--json"])
case("doctordb_db_id_diverge_json", db_bundle("clean", OTHER_ONE), ["@bundle", "doctor", "--json"])
case("doctordb_db_unimported_json", db_bundle("unimported", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_empty_jsonl_json", db_bundle("clean", ""), ["@bundle", "doctor", "--json"])
case("doctordb_db_missing_jsonl_json", db_bundle("clean", ONE, drop_jsonl=True), ["@bundle", "doctor", "--json"])
case("doctordb_db_stale_cache_text", db_bundle("rich_waits_stale", None), ["@bundle", "doctor"])
case("doctordb_db_stale_cache_json", db_bundle("rich_waits_stale", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_stale_cache_quick_json", db_bundle("rich_waits_stale", None), ["@bundle", "doctor", "--quick", "--json"])
case("doctordb_db_rich_json", db_bundle("rich", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_settled_json", db_bundle("settled", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_closed_json", db_bundle("closed", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_merging_text", db_bundle("merging", None), ["@bundle", "doctor"])
case("doctordb_db_merging_json", db_bundle("merging", None), ["@bundle", "doctor", "--json"])
case("doctordb_db_v18_text", db_bundle("version_18", ONE), ["@bundle", "doctor"])
case("doctordb_db_v18_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "--json"])
case("doctordb_db_policy_ok_json", db_bundle("clean", ONE, extra={".beads/policy.yaml": "workflow:\n  strict: true\n  statuses:\n    - open\n    - closed\n"}), ["@bundle", "doctor", "--json"])
case("doctordb_db_policy_warn_json", db_bundle("clean", ONE, extra={".beads/policy.yaml": "workflow:\n  strict: true\n  statuses:\n    - closed\n"}), ["@bundle", "doctor", "--json"])
case("doctordb_db_custom_path_json", json.dumps({**json.loads(stored("clean", ONE, name="other.db")), ".beads/metadata.json": '{"database":"other.db","jsonl_export":"issues.jsonl"}', ".beads/.gitignore": GOOD_INNER, ".beads/.write.lock": "old:"}), ["@bundle", "doctor", "--json"])
case("doctordb_db_clock_frac_text", CLEAN_OK, ["@bundle", "@clock=1790000000.25", "doctor"])

# ---- S43.5: doctor migrate-schema plan
case("doctordb_plan_clean_text", CLEAN_OK, ["@bundle", "doctor", "migrate-schema", "plan"])
case("doctordb_plan_clean_json", CLEAN_OK, ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_dirty_json", DIRTY_OK, ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_rich_json", db_bundle("rich", None), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_settled_json", db_bundle("settled", None), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_v18_refuse", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_v12_refuse", db_bundle("version_12", ONE), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_v0_refuse", db_bundle("version_0", ONE), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_v20_refuse", db_bundle("version_20", ONE), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_missing_db", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("doctordb_plan_no_ws", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "migrate-schema", "plan"])
