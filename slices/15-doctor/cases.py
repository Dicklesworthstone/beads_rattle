# S35: `doctor`, `doctor health`, `doctor ls`, `doctor migrate-schema plan`
NO_BEADS = json.dumps({".beads": "not-a-dir"})
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
CLEAN_DB_ONLY = {
    ".beads/beads.db": DATABASES["clean"]["beads.db"],
    ".beads/beads.db-wal": DATABASES["clean"]["beads.db-wal"],
    ".beads/beads.db-shm": DATABASES["clean"]["beads.db-shm"],
}
HEALTHY_NODB = json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/.gitignore": GOOD_INNER,
    **CLEAN_DB_ONLY,
})
BASE_NODB = bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER})

# ---- S35.1: `doctor health` (text and --json)
for how, flags in (("text", []), ("json", ["--json"])):
    case(f"examined_health_healthy_{how}", stored("clean", ONE), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_no_workspace_{how}", NO_BEADS, ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_missing_db_{how}", ONE, ["doctor", "health", *flags])
    case(f"examined_health_missing_jsonl_{how}", json.dumps(CLEAN_DB_ONLY), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_missing_both_{how}", json.dumps({"a.txt": "x"}), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_schema_v18_{how}", stored("version_18", ONE), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_schema_v20_{how}", stored("version_20", ONE), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_locks_only_{how}", stored("clean", ONE, **{".write.lock": "", ".sync.lock": ""}), ["@bundle", "doctor", "health", *flags])
    case(f"examined_health_all_flags_{how}", stored("version_18", ONE, **{"MERGE_1": "x", ".write.lock": "", ".sync.lock": ""}), ["@bundle", "doctor", "health", *flags])
case("examined_health_beads_jsonl_text", json.dumps({".beads/beads.jsonl": ONE, ".beads/beads.db": DATABASES["clean"]["beads.db"]}), ["@bundle", "doctor", "health"])
case("examined_health_schema_v0_json", stored("version_0_schema_rebuilt", ONE), ["@bundle", "doctor", "health", "--json"])
case("examined_health_not_sqlite_json", bundle(**{"issues.jsonl": ONE, "beads.db": "not sqlite"}), ["@bundle", "doctor", "health", "--json"])
case("examined_health_short_db_json", bundle(**{"issues.jsonl": ONE, "beads.db": "SQLite format 3\0short"}), ["@bundle", "doctor", "health", "--json"])
case("examined_health_bad_artifact_text", stored("clean", ONE, **{"foo.bad_1": "x"}), ["@bundle", "doctor", "health"])
case("examined_health_rej_artifact_text", stored("clean", ONE, **{"foo.rej": "x"}), ["@bundle", "doctor", "health"])
case("examined_health_in_sub_text", stored("clean", ONE), ["@bundle", "@in=sub", "doctor", "health"])
case("examined_health_quiet_text", stored("clean", ONE), ["@bundle", "doctor", "health", "-q"])
case("examined_health_tty_text", stored("clean", ONE), ["@bundle", "@tty", "doctor", "health"])
case("examined_health_toon_text", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor", "health"])
case("examined_health_word", ONE, ["doctor", "health", "extra"])

# ---- S35.2: `doctor ls` (text and --json)
RUNS_TWO = bundle(
    root={
        ".doctor/runs/20260921T140000Z__abc123/actions.jsonl": "{}\n{}\n",
        ".doctor/runs/20260921T140000Z__abc123/report.json": '{"exit_code":0}\n',
        ".doctor/runs/20260921T150000Z__def456/actions.jsonl": "",
        ".doctor/runs/20260921T150000Z__def456/report.json": "",
    },
    **{"issues.jsonl": ONE},
)
RUNS_EDGE = bundle(
    root={
        ".doctor/runs/runA__1/report.json": '{"exit_code":-5}',
        ".doctor/runs/runB/actions.jsonl": "a\nb\nc",
        ".doctor/runs/runC__2/report.json": "not-json",
        ".doctor/runs/not_a_dir": "x",
    },
    **{"issues.jsonl": ONE},
)
RUNS_ENV = bundle(
    root={"myruns/runs/20260921T100000Z__aaa111/report.json": '{"exit_code":1}'},
    **{"issues.jsonl": ONE},
)
for how, flags in (("text", []), ("json", ["--json"])):
    case(f"examined_ls_empty_{how}", ONE, ["doctor", "ls", *flags])
    case(f"examined_ls_no_workspace_{how}", NO_BEADS, ["@bundle", "doctor", "ls", *flags])
    case(f"examined_ls_runs_{how}", RUNS_TWO, ["@bundle", "doctor", "ls", *flags])
    case(f"examined_ls_edge_{how}", RUNS_EDGE, ["@bundle", "doctor", "ls", *flags])
    case(f"examined_ls_env_{how}", RUNS_ENV, ["@bundle", "@BR_DOCTOR_RUNS_DIR=myruns", "doctor", "ls", *flags])
case("examined_ls_in_sub_text", RUNS_TWO, ["@bundle", "@in=sub", "doctor", "ls"])
case("examined_ls_quiet_text", RUNS_TWO, ["@bundle", "doctor", "ls", "-q"])
case("examined_ls_tty_text", ONE, ["@tty", "doctor", "ls"])
case("examined_ls_toon_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "doctor", "ls"])
case("examined_ls_word", ONE, ["doctor", "ls", "extra"])

# ---- S35.3: flat `doctor` frame, modes, flags, quiet, no workspace
for how, flags in (("text", []), ("json", ["--json"])):
    case(f"examined_doc_no_workspace_{how}", NO_BEADS, ["@bundle", "doctor", *flags])
    case(f"examined_doc_healthy_nodb_{how}", HEALTHY_NODB, ["@bundle", "doctor", "--no-db", *flags])
    case(f"examined_doc_missing_db_nodb_{how}", BASE_NODB, ["@bundle", "doctor", "--no-db", *flags])
    case(f"examined_doc_missing_db_{how}", BASE_NODB, ["@bundle", "doctor", *flags])
    case(f"examined_doc_missing_db_quick_{how}", BASE_NODB, ["@bundle", "doctor", "--quick", *flags])
case("examined_doc_no_workspace_quiet", NO_BEADS, ["@bundle", "doctor", "-q"])
case("examined_doc_healthy_nodb_quiet", HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "-q"])
case("examined_doc_healthy_nodb_quiet_json", HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "-q", "--json"])
case("examined_doc_nodb_quick_json", BASE_NODB, ["@bundle", "doctor", "--no-db", "--quick", "--json"])
case("examined_doc_config_nodb_text", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "config.yaml": "issue_prefix: zz\nno_db: true\n"}), ["@bundle", "doctor"])
case("examined_doc_only_skip_json", BASE_NODB, ["@bundle", "doctor", "--no-db", "--only", "x", "--skip", "y", "--json"])
case("examined_doc_dry_run_alone_text", BASE_NODB, ["@bundle", "doctor", "--no-db", "--dry-run"])
case("examined_doc_allow_repeated_alone_text", BASE_NODB, ["@bundle", "doctor", "--no-db", "--allow-repeated-repair"])
case("examined_doc_unsafe_alone_text", BASE_NODB, ["@bundle", "doctor", "--no-db", "--unsafe-auto-fix"])
case("examined_doc_toon_text", BASE_NODB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor", "--no-db"])
case("examined_doc_env_json", BASE_NODB, ["@bundle", "@BR_OUTPUT_FORMAT=json", "doctor", "--no-db"])
case("examined_doc_tty_nocolor_text", BASE_NODB, ["@bundle", "@tty", "doctor", "--no-db", "--no-color"])
case("examined_doc_in_sub_text", HEALTHY_NODB, ["@bundle", "@in=sub", "doctor", "--no-db"])
case("examined_doc_clock_fraction_text", HEALTHY_NODB, ["@bundle", "@clock=1790000000.25", "doctor", "--no-db"])

# ---- S35.4: file, permission, gitignore, config, metadata, routes, version, lock checks
case("examined_check_merge_artifact_text", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "foo.left.jsonl": "<<<<<<< HEAD\n"}), ["@bundle", "doctor", "--no-db"])
case("examined_check_merge_artifact_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "foo.left.jsonl": "<<<<<<< HEAD\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_base_symlink_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "beads.base.jsonl": "link:issues.jsonl"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_base_stale_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "beads.base.jsonl": "old:{\"id\":\"a-1\"}\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_doctor_runs_ro_json", bundle(root={".doctor/": "mode:555:"}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_recovery_dir_ro_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, ".br_recovery/": "mode:555:"}), ["@bundle", "doctor", "--json"])
case("examined_check_write_lock_ro_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, ".write.lock": "mode:444:old:"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_write_lock_symlink_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, ".write.lock": "link:issues.jsonl"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_write_lock_old_free_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, ".write.lock": "old:"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_write_lock_old_held_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, ".write.lock": "old:"}), ["@bundle", "doctor", "--json"])
case("examined_check_root_gitignore_ro_json", bundle(root={".gitignore": "mode:444:target/\n"}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_root_gitignore_offending_json", bundle(root={".gitignore": ".beads/\n"}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_inner_gitignore_missing_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_inner_gitignore_incomplete_json", bundle(**{"issues.jsonl": ONE, ".gitignore": "*.db\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_inner_gitignore_symlink_json", bundle(**{"issues.jsonl": ONE, ".gitignore": "link:config.yaml"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_config_secrets_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "config.yaml": "mode:644:issue_prefix: zz\napi_key: secret123\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_config_secrets_private_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "config.yaml": "mode:600:issue_prefix: zz\napi_key: secret123\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_config_empty_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "config.yaml": ""}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_config_missing_json", json.dumps({".beads/issues.jsonl": ONE, ".beads/.gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_config_unknown_keys_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "config.yaml": "issue_prefix: zz\nid.prefix: foo\ndefaults.priority: 1\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_policy_unknown_keys_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "policy.yaml": "bogus_key: true\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_policy_valid_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "policy.yaml": "allow_bypass: false\n"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_metadata_ok_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "metadata.json": '{"jsonl_export":"issues.jsonl"}'}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_metadata_drift_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "metadata.json": '{"database":"missing.db","jsonl_export":"issues.jsonl"}'}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_orphan_tmp_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "stale.tmp": "old:x", "part.tmp.42": "old:y"}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_routes_ok_json", bundle(root={"other/.beads/issues.jsonl": ONE}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "routes.jsonl": '{"prefix":"ot-","path":"other"}\n'}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_routes_unresolved_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "routes.jsonl": '{"prefix":"ot-","path":"missing_proj"}\n'}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_beads_dir_ro_json", bundle(**{"issues.jsonl": "mode:444:" + ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_binary_version_warn_json", bundle(root={"Cargo.toml": '[package]\nname = "beads_rust"\nversion = "0.8.0"\n'}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_binary_version_ok_json", bundle(root={"Cargo.toml": '[package]\nname = "beads_rust"\nversion = "0.7.6"\n'}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])

# ---- S35.5: JSONL checks, dependency graph checks, recovery & sidecar checks (no DB)
TWO_LINES = jsonl(issue("a-1"), issue("a-2"))
DEP_SATISFIED = jsonl(
    issue("a-1", status="closed", closed_at=T),
    issue("a-2", status="open", dependencies=[dep("a-2", "a-1")]),
    issue("a-5", status="in_progress", dependencies=[dep("a-5", "a-1")]),
)
DEP_WARN = jsonl(
    issue("a-1", status="closed", closed_at=T),
    issue("a-2", status="open", dependencies=[dep("a-2", "a-1")]),
    issue("a-3", status="blocked", dependencies=[dep("a-3", "a-1")]),
    issue("a-4", status="open", dependencies=[dep("a-4", "missing-9")]),
)
case("examined_check_jsonl_world_writable_json", bundle(**{"issues.jsonl": "mode:666:" + ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_jsonl_crlf_json", bundle(**{"issues.jsonl": TWO_LINES.replace("\n", "\r\n"), ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_jsonl_bom_json", bundle(**{"issues.jsonl": "\ufeff" + ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_jsonl_eof_newline_json", bundle(**{"issues.jsonl": ONE.rstrip("\n"), ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_jsonl_dup_ids_json", bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-1", title="DUP")), ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_jsonl_missing_json", bundle(**{".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_conflict_markers_json", bundle(**{"issues.jsonl": "<<<<<<< HEAD\n" + ONE + "=======\n>>>>>>> main\n", ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_dep_satisfied_json", bundle(**{"issues.jsonl": DEP_SATISFIED, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_dep_warn_json", bundle(**{"issues.jsonl": DEP_WARN, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])
case("examined_check_recovery_sidecars_json", bundle(**{
    "issues.jsonl": ONE,
    ".gitignore": GOOD_INNER,
    "beads.db-shm": "x",
    ".br_recovery__beads.db.bak": "old:abc",
    "recovery_manual__x.txt": "hello",
    "beads.db.rebuild_1": "hi",
}), ["@bundle", "doctor", "--json"])
case("examined_check_wal_dangling_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER, "beads.db-wal": "short"}), ["@bundle", "doctor", "--json"])

# ---- S35.6: agreed refusals (DISC-069, DISC-070) and clap usage errors (exit 2)
case("examined_refuse_db_full_text", stored("clean", ONE), ["@bundle", "doctor"])
case("examined_refuse_db_full_json", stored("clean", ONE), ["@bundle", "doctor", "--json"])
case("examined_refuse_db_quick_json", stored("clean", ONE), ["@bundle", "doctor", "--quick", "--json"])
case("examined_refuse_migrate_plan_text", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "plan"])
case("examined_refuse_migrate_plan_json", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("examined_refuse_git_runtime_files", BASE_NODB, ["@bundle", "doctor", "--no-db", "--git-runtime-files"])
case("examined_refuse_robot_triage", BASE_NODB, ["@bundle", "doctor", "--no-db", "--robot-triage"])
case("examined_refuse_tty", BASE_NODB, ["@bundle", "@tty", "doctor", "--no-db"])
case("examined_refuse_repair_indexes_dry", stored("clean", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run"])
case("examined_refuse_undo_run", bundle(root={".doctor/runs/20260921T141320Z__r1/actions.jsonl": ""}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "undo", "latest", "--dry-run"])
case("examined_refuse_undo_missing", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "undo", "latest", "--dry-run"])
case("examined_refuse_migrate_apply_bad", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "bogus"])
case("examined_refuse_migrate_recover", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "migrate-schema", "recover"])
case("examined_refuse_migrate_heal_dry", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("examined_refuse_migrate_heal_live", stored("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal"])
case("examined_refuse_migrate_undo_bad", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "migrate-schema", "undo", "missing"])
case("examined_cli_repair_clash", ONE, ["doctor", "--repair", "--repair-indexes"])
case("examined_cli_keep_no_selftest", ONE, ["doctor", "--keep"])
case("examined_cli_include_db_no_bundle", ONE, ["doctor", "--include-db"])
case("examined_cli_migrate_alone", ONE, ["doctor", "migrate-schema"])
case("examined_cli_apply_no_token", ONE, ["doctor", "migrate-schema", "apply"])
case("examined_cli_undo_no_id", ONE, ["doctor", "undo"])
