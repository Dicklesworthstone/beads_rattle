import json

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

NO_WS = json.dumps({".beads": "not-a-dir", "sub/.keep": ""})


def db_b(kind, text=ONE, drop_ns=True, extra=None, drop_lock=False):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = GOOD_INNER
    if not drop_lock:
        files[".beads/.write.lock"] = "old:"
    if extra:
        files.update(extra)
    return json.dumps(files)


# 1. doctor --fix / --dry-run / --repair-indexes on healthy tracker
case("p_doc_dry_only", db_b("clean", ONE), ["@bundle", "doctor", "--dry-run", "--json"])
case("p_doc_fix_healthy_dry", db_b("clean", ONE), ["@bundle", "doctor", "--fix", "--dry-run", "--json"])
case("p_doc_fix_healthy_live", db_b("clean", ONE), ["@bundle", "doctor", "--fix", "--json"])
case("p_doc_fix_repidx_dry", db_b("clean", ONE), ["@bundle", "doctor", "--fix", "--repair-indexes", "--dry-run"])
case("p_doc_fix_repidx_dry_json", db_b("clean", ONE), ["@bundle", "doctor", "--fix", "--repair-indexes", "--dry-run", "--json"])
case("p_doc_repidx_dry_json", db_b("clean", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"])
case("p_doc_repidx_dry_q", db_b("clean", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run", "-q"])
case("p_doc_repidx_nows", NO_WS, ["@bundle", "@in=sub", "doctor", "--repair-indexes", "--dry-run"])
case("p_doc_repidx_v20_json", db_b("version_20", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"])
case("p_doc_repidx_merge_live_json", db_b("merging", None), ["@bundle", "doctor", "--repair-indexes", "--json"])

# 2. doctor --git-runtime-files flag combinations
case("p_doc_grf_triage", db_b("clean", ONE), ["@bundle", "doctor", "--git-runtime-files", "--robot-triage"])
case("p_doc_grf_repidx", db_b("clean", ONE), ["@bundle", "doctor", "--git-runtime-files", "--repair-indexes", "--dry-run"])
case("p_doc_grf_selftest", db_b("clean", ONE), ["@bundle", "doctor", "--git-runtime-files", "--selftest"])

# 3. doctor with .write.lock edge cases & --no-db
case("p_doc_nodb_nolock", db_b("clean", ONE, drop_lock=True), ["@bundle", "doctor", "--no-db", "--json"])
case("p_doc_wlock_444", db_b("clean", ONE, extra={".beads/.write.lock": "mode:444:"}), ["@bundle", "doctor", "--json"])
case("p_doc_wlock_444_text", db_b("clean", ONE, extra={".beads/.write.lock": "mode:444:"}), ["@bundle", "doctor"])
case("p_doc_wlock_444_triage", db_b("clean", ONE, extra={".beads/.write.lock": "mode:444:"}), ["@bundle", "doctor", "--robot-triage"])
case("p_doc_wlock_dir", db_b("clean", ONE, extra={".beads/.write.lock/x": "1"}), ["@bundle", "doctor", "--json"])
case("p_doc_wlock_sym", db_b("clean", ONE, extra={".beads/.write.lock": "link:issues.jsonl"}), ["@bundle", "doctor", "--json"])
case("p_doc_fix_wlock_444_json", db_b("clean", ONE, extra={".beads/.write.lock": "mode:444:"}), ["@bundle", "doctor", "--fix", "--json"])
case("p_doc_fix_wlock_444_text", db_b("clean", ONE, extra={".beads/.write.lock": "mode:444:"}), ["@bundle", "doctor", "--fix"])
case("p_doc_fix_wlock_dir_json", db_b("clean", ONE, extra={".beads/.write.lock/x": "1"}), ["@bundle", "doctor", "--fix", "--json"])

# 4. doctor --fix on broken config.yaml / metadata.json
case("p_doc_fix_bad_cfg", db_b("clean", ONE, extra={".beads/config.yaml": "a: [\n"}), ["@bundle", "doctor", "--fix", "--json"])
case("p_doc_fix_bad_meta", db_b("clean", ONE, extra={".beads/metadata.json": "{bad"}), ["@bundle", "doctor", "--fix", "--json"])

# 5. doctor with .br_history non-dir/symlink and root .gitignore unreadable/non-utf8
case("p_doc_hist_file", db_b("clean", ONE, extra={".beads/.br_history": "notadir"}), ["@bundle", "doctor", "--json"])
case("p_doc_hist_sym", db_b("clean", ONE, extra={".beads/other/a.jsonl": "x", ".beads/.br_history": "link:other"}), ["@bundle", "doctor", "--json"])
case("p_doc_rootgi_000", db_b("clean", ONE, extra={".gitignore": "mode:000:*.log\n"}), ["@bundle", "doctor", "--json"])
case("p_doc_rootgi_bin", db_b("clean", ONE, extra={".gitignore": "hex:fffe0a"}), ["@bundle", "doctor", "--json"])

# 6. init edge cases
case("p_init_force_merging", db_b("merging", None), ["@bundle", "init", "--force", "--json"])
case("p_init_force_v20", db_b("version_20", ONE), ["@bundle", "init", "--force", "--json"])
case("p_init_force_v12", db_b("version_12", None), ["@bundle", "init", "--force", "--json"])
case("p_init_force_corrupt", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}), ["@bundle", "init", "--force", "--json"])
case("p_init_orphan_wal", bundle(**{"beads.db-wal": "stalewal", "beads.db-shm": "staleshm"}), ["@bundle", "init", "--json"])
case("p_init_db_flag", NO_WS, ["@bundle", "@in=sub", "init", "--db", "custom.db", "--json"])
case("p_init_nodb_fresh", NO_WS, ["@bundle", "@in=sub", "init", "--no-db", "--json"])

# 7. upgrade
case("p_upg_check", ONE, ["upgrade", "--check"])
case("p_upg_check_json", ONE, ["upgrade", "--check", "--json"])
case("p_upg_check_jsonl", ONE, ["upgrade", "--check", "--jsonl"])
case("p_upg_dry_run", ONE, ["upgrade", "--dry-run"])
case("p_upg_bad_opt", ONE, ["upgrade", "--bogus"])
case("p_upg_extra_arg", ONE, ["upgrade", "extra"])

# 8. vcs-status edge cases
case("p_vcs_beads_dir", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}), ["@bundle", "@BEADS_DIR=alt/.beads", "vcs-status", "--json"])
case("p_vcs_beads_jsonl", json.dumps({".beads/issues.jsonl": ONE, ".beads/other.jsonl": ONE}), ["@bundle", "@BEADS_JSONL=.beads/other.jsonl", "vcs-status", "--json"])
case("p_vcs_underscore", json.dumps({".beads": "x", "sub/_beads/issues.jsonl": ONE}), ["@bundle", "@in=sub", "vcs-status", "--json"])
case("p_vcs_upper_ext", json.dumps({".beads/issues.jsonl": ONE, ".beads/ALT.JSONL": ONE}), ["@bundle", "vcs-status", "--jsonl", ".beads/ALT.JSONL", "--json"])
