# S32: the other modes of `sync` (`--import-only`, `--reconcile --dry-run`, `--flush-only --force`, and mode validation / refusals).
S32_IMPORT = ["sync", "--import-only"]
S32_RECON = ["sync", "--reconcile"]
S32_DRY = ["sync", "--reconcile", "--dry-run"]
S32_MERGE = ["sync", "--merge"]
S32_FLUSH = ["sync", "--flush-only"]
S32_STATUS = ["sync", "--status"]
S32_WITNESS = ["sync", "--witness"]
S32_ADDITIVE = ["sync", "--reconcile-additive"]
S32_MIGRATE = ["sync", "--migrate-source-repo-path"]

S32_SHA = "a" * 64
S32_NO_BEADS = json.dumps({".beads": "not-a-dir"})
S32_WISP = issue("a-wisp-3")
S32_EPH = issue("b-9", ephemeral=True)
S32_TOMB = issue("a-2", status="tombstone")
S32_WISP_FILE = ONE + jsonl(S32_WISP)
S32_EPH_FILE = ONE + jsonl(S32_EPH)
S32_TOMB_FILE = ONE + jsonl(S32_TOMB)
S32_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
S32_CANON_ONE = '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".","compaction_level":0,"original_size":0}\n'

# ---- S32.1: CLI syntax (exit 2) and mode/flag validation (exit 7, before .beads discovery, no locks)
for name, args in (
    ("val_no_mode", ["sync"]),
    ("val_two_modes", [*S32_IMPORT, "--status"]),
    ("val_skip_force", [*S32_IMPORT, "--skip-invalid-records", "--force"]),
    ("val_skip_rebuild", [*S32_IMPORT, "--skip-invalid-records", "--rebuild"]),
    ("val_skip_rename", [*S32_IMPORT, "--skip-invalid-records", "--rename-prefix"]),
    ("val_dry_import", [*S32_IMPORT, "--dry-run"]),
    ("val_dry_merge", [*S32_MERGE, "--dry-run"]),
    ("val_dry_flush", [*S32_FLUSH, "--dry-run"]),
    ("val_dry_status", [*S32_STATUS, "--dry-run"]),
    ("val_apply_import", [*S32_IMPORT, "--apply"]),
    ("val_apply_reconcile", [*S32_RECON, "--apply"]),
    ("val_apply_no_sha", [*S32_ADDITIVE, "--apply"]),
    ("val_apply_migrate_no_sha", [*S32_MIGRATE, "--apply"]),
    ("val_sha_upper", [*S32_ADDITIVE, "--apply", "--expect-plan-sha256", "A" * 64]),
    ("val_sha_short", [*S32_ADDITIVE, "--apply", "--expect-plan-sha256", "a" * 63]),
    ("val_sha_long", [*S32_ADDITIVE, "--apply", "--expect-plan-sha256", "a" * 65]),
    ("val_sha_nonhex", [*S32_ADDITIVE, "--apply", "--expect-plan-sha256", "g" * 64]),
    ("val_add_manifest", [*S32_ADDITIVE, "--manifest"]),
    ("val_add_force", [*S32_ADDITIVE, "--force"]),
    ("val_add_policy", [*S32_ADDITIVE, "--error-policy", "strict"]),
    ("val_add_orphans", [*S32_ADDITIVE, "--orphans", "strict"]),
    ("val_add_rename", [*S32_ADDITIVE, "--rename-prefix"]),
    ("val_add_rebuild", [*S32_ADDITIVE, "--rebuild"]),
    ("val_add_exp_par", [*S32_ADDITIVE, "--export-parallelism", "2"]),
    ("val_add_res_dup", [*S32_ADDITIVE, "--resolve-source-id", "a-1", "--resolve-source-id", "a-1"]),
    ("val_add_res_space", [*S32_ADDITIVE, "--resolve-source-id", " a-1 "]),
    ("val_add_res_blank", [*S32_ADDITIVE, "--resolve-source-id", ""]),
    ("val_mig_force", [*S32_MIGRATE, "--force"]),
    ("val_mig_manifest", [*S32_MIGRATE, "--manifest"]),
    ("val_mig_policy", [*S32_MIGRATE, "--error-policy", "strict"]),
    ("val_mig_orphans", [*S32_MIGRATE, "--orphans", "strict"]),
    ("val_mig_rename", [*S32_MIGRATE, "--rename-prefix"]),
    ("val_mig_rebuild", [*S32_MIGRATE, "--rebuild"]),
    ("val_rec_force", [*S32_RECON, "--force"]),
    ("val_rec_rename", [*S32_RECON, "--rename-prefix"]),
    ("val_rec_orphans", [*S32_RECON, "--orphans", "strict"]),
    ("val_rec_rebuild", [*S32_RECON, "--rebuild"]),
    ("val_merge_rebuild", [*S32_MERGE, "--rebuild"]),
    ("val_wit_chunk_0", [*S32_WITNESS, "--witness-chunk-lines", "0"]),
    ("val_wit_par_0", [*S32_WITNESS, "--witness-parallelism", "0"]),
    ("val_exp_par_0", [*S32_IMPORT, "--export-parallelism", "0"]),
    ("val_dry_exp_par_0", [*S32_DRY, "--export-parallelism", "0"]),
    ("cli_skip_no_import", [*S32_MERGE, "--skip-invalid-records"]),
    ("cli_force_db_no_merge", [*S32_IMPORT, "--force-db"]),
    ("cli_force_jsonl_no_merge", [*S32_IMPORT, "--force-jsonl"]),
    ("cli_force_and_db", [*S32_MERGE, "--force", "--force-db"]),
    ("cli_force_and_jsonl", [*S32_MERGE, "--force", "--force-jsonl"]),
    ("cli_db_and_jsonl", [*S32_MERGE, "--force-db", "--force-jsonl"]),
    ("cli_dry_and_apply", [*S32_ADDITIVE, "--dry-run", "--apply"]),
    ("cli_resolve_no_add", [*S32_IMPORT, "--resolve-source-id", "a-1"]),
    ("cli_chunk_no_wit", [*S32_IMPORT, "--witness-chunk-lines", "4"]),
    ("cli_wit_par_no_wit", [*S32_IMPORT, "--witness-parallelism", "2"]),
    ("cli_sha_no_apply", [*S32_ADDITIVE, "--expect-plan-sha256", S32_SHA]),
    ("cli_word", [*S32_IMPORT, "extra"]),
):
    case(f"fetched_{name}", S32_NO_BEADS, ["@bundle", *args])
case("fetched_val_two_modes_rec", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--reconcile"])

# ---- S32.2: `sync --import-only` when the database already holds the file (current shortcut)
case("fetched_imp_current", stored("clean", ONE), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_json", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--json"])
case("fetched_imp_current_robot", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--robot"])
case("fetched_imp_current_quiet", stored("clean", ONE), ["@bundle", *S32_IMPORT, "-q"])
case("fetched_imp_current_quiet_json", stored("clean", ONE), ["@bundle", *S32_IMPORT, "-q", "--json"])
case("fetched_imp_current_tty", stored("clean", ONE), ["@bundle", "@tty", *S32_IMPORT])
case("fetched_imp_current_fmt_json", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=json", *S32_IMPORT])
case("fetched_imp_current_fmt_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", *S32_IMPORT])
case("fetched_imp_current_toon_default", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", *S32_IMPORT])
case("fetched_imp_current_toon_default_json", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=json", *S32_IMPORT])
case("fetched_imp_current_crlf", stored("clean", ONE.replace("\n", "\r\n")), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_blank", stored("clean", ONE + "\n\n"), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_spaces", stored("clean", "  " + ONE[:-1] + "  \n"), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_settled", stored("settled", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_rich", stored("rich", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_lived", stored("lived", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_lived_dirty", stored("lived_dirty", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_dirty", stored("dirty", ONE), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_flush_needed", stored("flush_needed", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_unimported", stored("unimported", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_tomb_hidden", stored("tomb_hidden", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_older_tomb", stored("older_tomb", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_receipt_2", stored("receipt_2", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_ignored_flags", stored("clean", ONE), [
    "@bundle", *S32_IMPORT, "--manifest", "--error-policy", "bogus", "--orphans", "bogus",
    "--no-auto-import", "--no-auto-flush", "--allow-stale", "--no-daemon", "--allow-external-jsonl", "--export-parallelism", "2",
])
case("fetched_imp_current_rename", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--rename-prefix"])
case("fetched_imp_current_routes_bad", stored("clean", ONE, **{"routes.jsonl": "{\n"}), ["@bundle", *S32_IMPORT])
case("fetched_imp_current_prefix_empty", stored("clean", ONE, **{"config.yaml": 'issue_prefix: ""\n'}), ["@bundle", *S32_IMPORT])

# ---- S32.3: `sync --import-only` with missing JSONL (deterministic forms: --json, --robot, -q)
case("fetched_imp_missing_json", bundle(**S32_CLEAN_NO_FILE), ["@bundle", *S32_IMPORT, "--json"])
case("fetched_imp_missing_robot", bundle(**S32_CLEAN_NO_FILE), ["@bundle", *S32_IMPORT, "--robot"])
case("fetched_imp_missing_quiet", bundle(**S32_CLEAN_NO_FILE), ["@bundle", *S32_IMPORT, "-q"])
case("fetched_imp_missing_force_json", bundle(**S32_CLEAN_NO_FILE), ["@bundle", *S32_IMPORT, "--force", "--json"])
case("fetched_imp_nodb_missing_json", bundle(), ["@bundle", *S32_IMPORT, "--no-db", "--json"])
case("fetched_imp_nodb_missing_quiet", bundle(), ["@bundle", *S32_IMPORT, "--no-db", "-q"])
case("fetched_imp_nodb_missing_force_json", bundle(), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--json"])

# ---- S32.4: `sync --import-only --no-db` (pure in-memory, never writes beads.db on disk)
case("fetched_imp_nodb_clean", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_clean_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--json"])
case("fetched_imp_nodb_empty", bundle(**{"issues.jsonl": ""}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_tomb", bundle(**{"issues.jsonl": S32_TOMB_FILE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_wisp", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_wisp_json", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_IMPORT, "--no-db", "--json"])
case("fetched_imp_nodb_eph", bundle(**{"issues.jsonl": S32_EPH_FILE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_wisp_tomb", bundle(**{"issues.jsonl": jsonl(issue("a-1"), S32_TOMB, S32_WISP)}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_wisp_tomb_json", bundle(**{"issues.jsonl": jsonl(issue("a-1"), S32_TOMB, S32_WISP)}), ["@bundle", *S32_IMPORT, "--no-db", "--json"])
case("fetched_imp_nodb_dup_ref_eph", bundle(**{"issues.jsonl": jsonl(issue("a-1", external_ref="r-1"), issue("a-2", external_ref="r-1", ephemeral=True))}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_force", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_short", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "-f"])
case("fetched_imp_nodb_force_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--json"])
case("fetched_imp_nodb_force_quiet", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "-q"])
case("fetched_imp_nodb_force_toon", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_OUTPUT_FORMAT=toon", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_fmt_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@BR_OUTPUT_FORMAT=json", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_wisp", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_tomb", bundle(**{"issues.jsonl": S32_TOMB_FILE}), ["@bundle", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_empty", bundle(**{"issues.jsonl": ""}), ["@bundle", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_force_orphans_allow", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--orphans", "allow"])
case("fetched_imp_nodb_force_orphans_bad", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--orphans", "bogus"])
case("fetched_imp_nodb_force_orphans_upper", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--orphans", "STRICT"])
case("fetched_imp_nodb_rebuild_match", bundle(**{"issues.jsonl": jsonl(issue("zz-1"), issue("zz-2"))}), ["@bundle", *S32_IMPORT, "--no-db", "--rebuild"])
case("fetched_imp_nodb_rebuild_match_json", bundle(**{"issues.jsonl": jsonl(issue("zz-1"), issue("zz-2"))}), ["@bundle", *S32_IMPORT, "--no-db", "--rebuild", "--json"])
case("fetched_imp_nodb_rebuild_mismatch", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--rebuild"])
case("fetched_imp_nodb_force_rebuild_mismatch", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--force", "--rebuild"])
case("fetched_imp_nodb_bad_json", bundle(**{"issues.jsonl": ONE + "{\n"}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_dup_id", bundle(**{"issues.jsonl": ONE + ONE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_dup_ref", bundle(**{"issues.jsonl": jsonl(issue("a-1", external_ref="r-1"), issue("a-2", external_ref="r-1"))}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_mark", bundle(**{"issues.jsonl": ONE + "=======\n"}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_bom", bundle(**{"issues.jsonl": "\ufeff" + ONE}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_prefix_empty", bundle(**{"issues.jsonl": ONE, "config.yaml": 'issue_prefix: ""\n'}), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_merging", stored("merging", None), ["@bundle", *S32_IMPORT, "--no-db"])
case("fetched_imp_nodb_aged_12", stored("version_12", None), ["@bundle", *S32_IMPORT, "--no-db"])

# ---- S32.5: `sync --import-only` setup/DB errors and DISC-059/DISC-021/DISC-060 refusals
case("fetched_imp_no_folder", S32_NO_BEADS, ["@bundle", *S32_IMPORT])
case("fetched_imp_merging", stored("merging", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_policy_bad", stored("clean", ONE, **{"policy.yaml": "a: [\n"}), ["@bundle", *S32_IMPORT])
case("fetched_imp_cfg_bad", stored("clean", ONE, **{"config.yaml": "a: [\n"}), ["@bundle", *S32_IMPORT])
case("fetched_imp_rename_prefix_empty", stored("clean", ONE, **{"config.yaml": 'issue_prefix: ""\n'}), ["@bundle", *S32_IMPORT, "--rename-prefix"])
case("fetched_imp_file_link", stored("clean", "link:other", **{"other": ONE}), ["@bundle", *S32_IMPORT])
case("fetched_imp_file_folder", bundle(**(S32_CLEAN_NO_FILE | {"issues.jsonl/x": ""})), ["@bundle", *S32_IMPORT])
case("fetched_imp_shared", stored("clean", ONE), ["@bundle", "@FSQLITE_TRUSTED_UNIX_DATABASE=1", *S32_IMPORT])
case("fetched_imp_db_ro", stored("clean", ONE, **{"beads.db": "mode:444:" + DATABASES["clean"]["beads.db"]}), ["@bundle", *S32_IMPORT])
# Agreed refusals for --import-only
case("fetched_imp_alone", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT])
case("fetched_imp_changed", stored("clean", ONE + jsonl(issue("b-9"))), ["@bundle", *S32_IMPORT])
case("fetched_imp_force", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--force"])
case("fetched_imp_rebuild", stored("clean", ONE), ["@bundle", *S32_IMPORT, "--rebuild"])
case("fetched_imp_drift_tomb", stored("tomb", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_drift_ephemeral", stored("older_ephemeral", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_passing", stored("passing", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_unchecked", stored("unchecked", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_version_12", stored("version_12", None), ["@bundle", *S32_IMPORT])
case("fetched_imp_nodb_force_tty", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@tty", *S32_IMPORT, "--no-db", "--force"])
case("fetched_imp_nodb_rebuild_rename", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_IMPORT, "--no-db", "--rebuild", "--rename-prefix"])

# ---- S32.6: `sync --reconcile --dry-run` (read-only reconciliation plan)
case("fetched_rec_clean", stored("clean", ONE), ["@bundle", *S32_DRY])
case("fetched_rec_quiet", stored("clean", ONE), ["@bundle", *S32_DRY, "-q"])
case("fetched_rec_tty", stored("clean", ONE), ["@bundle", "@tty", *S32_DRY])
case("fetched_rec_fmt_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", *S32_DRY])
case("fetched_rec_toon_default", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", *S32_DRY])
case("fetched_rec_extra_flags", stored("clean", ONE), [
    "@bundle", *S32_DRY, "--no-auto-import", "--allow-stale", "--no-auto-flush",
    "--manifest", "--error-policy", "bogus", "--allow-external-jsonl", "--export-parallelism", "2",
])
case("fetched_rec_create", stored("clean", ONE + jsonl(issue("b-9"))), ["@bundle", *S32_DRY])
case("fetched_rec_update", stored("clean", jsonl(issue("a-1", title="Later", updated_at="2026-02-02T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_older", stored("dirty", ONE), ["@bundle", *S32_DRY])
case("fetched_rec_clamp", stored("clean", jsonl(issue("a-1", created_at="2026-03-01T00:00:00Z", updated_at="2025-01-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_subsec_newer", stored("clean", jsonl(issue("a-1", updated_at="2026-01-02T03:04:05.001Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_subsec_tz", stored("clean", jsonl(issue("a-1", updated_at="2026-01-02T04:04:05+01:00"))), ["@bundle", *S32_DRY])
case("fetched_rec_tomb_newer", stored("tomb", jsonl(issue("a-1", title="New", updated_at="2026-10-01T00:00:00Z"), issue("a-2", title="Resurrect", updated_at="2026-10-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_tomb_older", stored("tomb", jsonl(issue("a-2", created_at="2025-01-01T00:00:00Z", updated_at="2025-01-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_jsonl_tomb_vs_open", stored("clean", jsonl(issue("a-1", status="tombstone", updated_at="2026-03-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_jsonl_tomb_vs_tomb", stored("tomb", jsonl(issue("a-2", status="tombstone", updated_at="2026-10-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_ref_equal", stored("rich", jsonl(issue("b-9", external_ref="r-1"))), ["@bundle", *S32_DRY])
case("fetched_rec_ref_newer", stored("rich", jsonl(issue("b-9", external_ref="r-1", updated_at="2026-03-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_ref_older", stored("rich", jsonl(issue("b-9", external_ref="r-1", created_at="2025-01-01T00:00:00Z", updated_at="2025-01-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_ref_beats_id", stored("rich", jsonl(issue("a-2", external_ref="r-1", updated_at="2026-03-01T00:00:00Z"), issue("a-1"))), ["@bundle", *S32_DRY])
case("fetched_rec_hash_equal", stored("clean", jsonl(issue("b-9", title="A-1"))), ["@bundle", *S32_DRY])
case("fetched_rec_hash_newer", stored("clean", jsonl(issue("b-9", title="A-1", updated_at="2026-03-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_hash_older", stored("clean", jsonl(issue("b-9", title="A-1", created_at="2025-01-01T00:00:00Z", updated_at="2025-01-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_hash_vs_tomb", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("b-9", title="A-2", status="tombstone"))), ["@bundle", *S32_DRY])
case("fetched_rec_hash_vs_tomb_exact", stored("tomb", jsonl(issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"), issue("b-9", title="T", status="tombstone"))), ["@bundle", *S32_DRY])
case("fetched_rec_two_hit_one", stored("rich", jsonl(issue("a-1"), issue("b-9", external_ref="r-1", updated_at="2026-03-01T00:00:00Z"))), ["@bundle", *S32_DRY])
case("fetched_rec_wisp", stored("clean", S32_WISP_FILE), ["@bundle", *S32_DRY])
case("fetched_rec_ephemeral", stored("clean", S32_EPH_FILE), ["@bundle", *S32_DRY])
case("fetched_rec_dup_ref_eph", stored("clean", jsonl(issue("a-1", external_ref="r-1"), issue("a-2", external_ref="r-1", ephemeral=True))), ["@bundle", *S32_DRY])
case("fetched_rec_empty", stored("clean", ""), ["@bundle", *S32_DRY])
case("fetched_rec_db_only", stored("rich", ONE), ["@bundle", *S32_DRY])
case("fetched_rec_mixed", stored("rich", jsonl(
    issue("a-1"),
    issue("a-2", updated_at="2026-03-01T00:00:00Z"),
    issue("a-3", created_at="2025-01-01T00:00:00Z", updated_at="2025-01-01T00:00:00Z"),
    issue("z-new.1", title='Quote "hi" café'),
    S32_WISP,
)), ["@bundle", *S32_DRY])
case("fetched_rec_custom_status_done", stored("clean", jsonl(issue("b-9", status="done"))), ["@bundle", *S32_DRY])
# False-equal state: settled DB whose stored hash matches issues.jsonl while row updated_at is patched earlier (2025 vs 2026)
case("fetched_rec_false_equal", stored("settled", None, **{"beads.db": DATABASES["settled"]["beads.db"] + "|8169=35|36842=35"}), ["@bundle", *S32_DRY])
case("fetched_rec_settled", stored("settled", None), ["@bundle", *S32_DRY])
case("fetched_rec_rich", stored("rich", None), ["@bundle", *S32_DRY])
case("fetched_rec_lived", stored("lived", None), ["@bundle", *S32_DRY])
case("fetched_rec_lived_dirty", stored("lived_dirty", None), ["@bundle", *S32_DRY])
case("fetched_rec_tomb_hidden", stored("tomb_hidden", None), ["@bundle", *S32_DRY])
case("fetched_rec_collided", stored("collided", None), ["@bundle", *S32_DRY])
case("fetched_rec_flush_needed", stored("flush_needed", None), ["@bundle", *S32_DRY])
case("fetched_rec_unimported", stored("unimported", None), ["@bundle", *S32_DRY])
case("fetched_rec_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_nodb_wisp", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_nodb_tomb", bundle(**{"issues.jsonl": S32_TOMB_FILE}), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_nodb_empty", bundle(**{"issues.jsonl": ""}), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_alone", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_DRY])
case("fetched_rec_alone_tomb", bundle(**{"issues.jsonl": S32_TOMB_FILE}), ["@bundle", *S32_DRY])
case("fetched_rec_alone_wisp", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_DRY])
case("fetched_rec_alone_empty", bundle(**{"issues.jsonl": ""}), ["@bundle", *S32_DRY])
case("fetched_rec_aged_12", stored("version_12", None), ["@bundle", *S32_DRY])
case("fetched_rec_aged_18", stored("version_18", None), ["@bundle", *S32_DRY])
case("fetched_rec_db_ro", stored("clean", ONE, **{"beads.db": "mode:444:" + DATABASES["clean"]["beads.db"]}), ["@bundle", *S32_DRY])
case("fetched_rec_prefix_empty", stored("clean", ONE, **{"config.yaml": 'issue_prefix: ""\n'}), ["@bundle", *S32_DRY])
case("fetched_rec_routes_bad", stored("clean", ONE, **{"routes.jsonl": "{\n"}), ["@bundle", *S32_DRY])
# Reconcile errors & refusals
case("fetched_rec_missing", bundle(**S32_CLEAN_NO_FILE), ["@bundle", *S32_DRY])
case("fetched_rec_nodb_missing", bundle(), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_alone_missing", bundle(), ["@bundle", *S32_DRY])
case("fetched_rec_mark", stored("clean", ONE + "=======\n"), ["@bundle", *S32_DRY])
case("fetched_rec_bad_json", stored("clean", ONE + "{\n"), ["@bundle", *S32_DRY])
case("fetched_rec_dup_id", stored("clean", ONE + ONE), ["@bundle", *S32_DRY])
case("fetched_rec_dup_ref", stored("clean", jsonl(issue("a-1", external_ref="r-1"), issue("a-2", external_ref="r-1"))), ["@bundle", *S32_DRY])
case("fetched_rec_bom", stored("clean", "\ufeff" + ONE), ["@bundle", *S32_DRY])
case("fetched_rec_file_link", stored("clean", "link:other", **{"other": ONE}), ["@bundle", *S32_DRY])
case("fetched_rec_policy_bad", stored("clean", ONE, **{"policy.yaml": "a: [\n"}), ["@bundle", *S32_DRY])
case("fetched_rec_nodb_prefix_empty", bundle(**{"issues.jsonl": ONE, "config.yaml": 'issue_prefix: ""\n'}), ["@bundle", *S32_DRY, "--no-db"])
case("fetched_rec_shared", stored("clean", ONE), ["@bundle", "@FSQLITE_TRUSTED_UNIX_DATABASE=1", *S32_DRY])
case("fetched_rec_merging", stored("merging", None), ["@bundle", *S32_DRY])
case("fetched_rec_unchecked", stored("unchecked", None), ["@bundle", *S32_DRY])
case("fetched_rec_apply", stored("clean", ONE), ["@bundle", *S32_RECON])

# ---- S32.7: `sync --flush-only --force` (canonical export when DB is settled, absent, or --no-db)
S32_UNSORTED = jsonl(
    issue("b-2", labels=["z", "a", "z"], dependencies=[dep("b-2", "a-1"), dep("b-2", "missing-9")], comments=[comment("b-2", id=2, text="two"), comment("b-2", id=1, text="one")]),
    issue("a-1", labels=["m"]),
)
S32_ONE_EACH = jsonl(issue("a-1", labels=["x"], dependencies=[dep("a-1", "a-2")], comments=[comment("a-1")]), issue("a-2"))
case("fetched_ff_clean", stored("clean", ONE), ["@bundle", *S32_FLUSH, "--force"])
case("fetched_ff_clean_short", stored("clean", ONE), ["@bundle", *S32_FLUSH, "-f"])
case("fetched_ff_clean_json", stored("clean", ONE), ["@bundle", *S32_FLUSH, "--force", "--json"])
case("fetched_ff_clean_robot", stored("clean", ONE), ["@bundle", *S32_FLUSH, "--force", "--robot"])
case("fetched_ff_clean_quiet", stored("clean", ONE), ["@bundle", *S32_FLUSH, "--force", "-q"])
case("fetched_ff_clean_quiet_json", stored("clean", ONE), ["@bundle", *S32_FLUSH, "--force", "-q", "--json"])
case("fetched_ff_clean_fmt_json", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=json", *S32_FLUSH, "--force"])
case("fetched_ff_clean_fmt_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", *S32_FLUSH, "--force"])
case("fetched_ff_clean_toon_default", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", *S32_FLUSH, "--force"])
case("fetched_ff_clean_toon_default_json", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=json", *S32_FLUSH, "--force"])
case("fetched_ff_settled", stored("settled", None), ["@bundle", *S32_FLUSH, "--force"])
case("fetched_ff_settled_json", stored("settled", None), ["@bundle", *S32_FLUSH, "--force", "--json"])
case("fetched_ff_rich_json", stored("rich", None), ["@bundle", *S32_FLUSH, "--force", "--json"])
case("fetched_ff_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db", "--json"])
case("fetched_ff_alone", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force"])
case("fetched_ff_nodb_wisp", bundle(**{"issues.jsonl": S32_WISP_FILE}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_empty", bundle(**{"issues.jsonl": ""}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_missing", bundle(), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_unsorted", bundle(**{"issues.jsonl": S32_UNSORTED}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_unsorted_json", bundle(**{"issues.jsonl": S32_UNSORTED}), ["@bundle", *S32_FLUSH, "--force", "--no-db", "--json"])
case("fetched_ff_nodb_one_each", bundle(**{"issues.jsonl": S32_ONE_EACH}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_same_base", bundle(**{"issues.jsonl": S32_CANON_ONE, "beads.base.jsonl": S32_CANON_ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_nodb_policy", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db", "--error-policy", "best-effort", "--json"])
case("fetched_ff_nodb_policy_text", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db", "--error-policy", "partial"])
case("fetched_ff_nodb_policy_bad", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_FLUSH, "--force", "--no-db", "--error-policy", "bogus"])
case("fetched_ff_nodb_mark", bundle(**{"issues.jsonl": ONE + "=======\n"}), ["@bundle", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_clock_frac", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@clock=1790000000.123456789", *S32_FLUSH, "--force", "--no-db"])
case("fetched_ff_clean_tty", stored("clean", ONE), ["@bundle", "@tty", *S32_FLUSH, "--force"])
case("fetched_ff_dirty", stored("dirty", ONE), ["@bundle", *S32_FLUSH, "--force"])
case("fetched_ff_clean_mark", stored("clean", ONE + "=======\n"), ["@bundle", *S32_FLUSH, "--force"])

# ---- S32.8: Other modes refused under DISC-060 (`--merge`, `--witness`, `--migrate-source-repo-path`, `--reconcile-additive`)
case("fetched_merge_settled", stored("settled", None, **{"beads.base.jsonl": DATABASES["settled"]["issues.jsonl"]}), ["@bundle", *S32_MERGE])
case("fetched_merge_force_db", stored("clean", ONE), ["@bundle", *S32_MERGE, "--force-db", "--json"])
case("fetched_merge_force_jsonl", stored("clean", ONE), ["@bundle", *S32_MERGE, "--force-jsonl", "--json"])
case("fetched_merge_force", stored("clean", ONE), ["@bundle", *S32_MERGE, "--force", "--json"])
case("fetched_witness_quiet", stored("clean", ONE), ["@bundle", *S32_WITNESS, "-q"])
case("fetched_witness_missing", bundle(), ["@bundle", *S32_WITNESS])
case("fetched_witness_mark", stored("clean", ONE + "=======\n"), ["@bundle", *S32_WITNESS])
case("fetched_migrate_quiet", stored("settled", None), ["@bundle", *S32_MIGRATE, "-q"])
case("fetched_additive_alone", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_ADDITIVE])
case("fetched_additive_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_ADDITIVE, "--no-db"])
case("fetched_additive_apply_no_db", bundle(**{"issues.jsonl": ONE}), ["@bundle", *S32_ADDITIVE, "--apply", "--expect-plan-sha256", S32_SHA])

# ---- S32.10: a wisp's empty source_repo or agent_context, which br's import never checks (12-26: compare_random, writes, seed
# 602, case 1064, where the port refused a line that br read)
S32_WISP_CTX = ONE + jsonl(issue("b-9", ephemeral=True, agent_context=""))
S32_WISP_REPO = ONE + jsonl(issue("b-9", ephemeral=True, source_repo=""))
S32_NAMED_WISP_CTX = ONE + jsonl(issue("a-wisp-3", agent_context=""))
S32_PLAIN_CTX = ONE + jsonl(issue("b-9", agent_context=""))
S32_PLAIN_REPO = ONE + jsonl(issue("b-9", source_repo=""))
for name, text, args in (
    ("ctx_list", S32_WISP_CTX, ["list", "--json"]),
    ("ctx_close", S32_WISP_CTX, ["close", "a-1", "--json"]),
    ("ctx_nodb", S32_WISP_CTX, ["list", "--json", "--no-db"]),
    ("ctx_show", S32_WISP_CTX, ["show", "b-9", "--json"]),
    ("ctx_import", S32_WISP_CTX, [*S32_IMPORT, "--json"]),
    ("repo_list", S32_WISP_REPO, ["list", "--json"]),
    ("repo_update", S32_WISP_REPO, ["update", "a-1", "--priority", "1", "--json"]),
    ("named_ctx_list", S32_NAMED_WISP_CTX, ["list", "--json"]),
    ("plain_ctx_list", S32_PLAIN_CTX, ["list", "--json"]),
    ("plain_ctx_import", S32_PLAIN_CTX, [*S32_IMPORT, "--json"]),
    ("plain_repo_list", S32_PLAIN_REPO, ["list", "--json"]),
):
    case(f"fetched_wisp_empty_{name}", text, args)
