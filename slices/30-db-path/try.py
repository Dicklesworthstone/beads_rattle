# Probe 3: relative --file with --db alt/.beads/beads.db, sync/doctor/vcs/audit with --db, metadata override

OTHER = jsonl(issue("b-1", title="Other issue"), issue("b-2", title="Other two"))
ALT_CFG = "issue_prefix: alt\n"
ZZ_CFG = "issue_prefix: zz\n"
TWO_WS = {
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": ZZ_CFG,
    "alt/.beads/issues.jsonl": OTHER,
    "alt/.beads/config.yaml": ALT_CFG,
    "msg.txt": "from cwd\n",
}

case("p3_add_file_cwd", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/beads.db", "comments", "add", "b-1", "--file", "msg.txt", "--json"])
case("p3_create_desc_cwd", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/beads.db", "create", "T", "--description-file", "msg.txt", "--json"])
case("p3_sync_status_ext", ONE, ["--db", "nowhere.db", "sync", "--status", "--json"])
case("p3_sync_status_custom", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/custom.db", "sync", "--status", "--json"])
case("p3_sync_flush_ext", ONE, ["--db", "nowhere.db", "sync", "--flush-only", "--json"])
case("p3_sync_flush_custom", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/custom.db", "sync", "--flush-only", "--json"])
case("p3_doctor_custom", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/custom.db", "doctor", "--json"])
case("p3_doctor_alt_nodb", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/beads.db", "doctor", "--no-db", "--json"])
case("p3_vcs_ext", ONE, ["--db", "nowhere.db", "vcs-status", "--json"])
case("p3_audit_record_alt", json.dumps(TWO_WS), ["@bundle", "--db", "alt/.beads/beads.db", "audit", "record", "--kind", "llm_call", "--json"])
case("p3_meta_other_db_ignored_by_cli", json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": ZZ_CFG,
    ".beads/metadata.json": '{"database":"other.db"}',
    **{".beads/" + k.replace("beads.db", "other.db", 1): v for k, v in DATABASES["dirty"].items()},
}), ["@bundle", "--db", ".beads/beads.db", "list", "--json"])
case("p3_symlink_beads_dir", json.dumps({
    ".beads": "x",
    "real/.beads/issues.jsonl": OTHER,
    "real/.beads/config.yaml": ALT_CFG,
    "alt/.beads": "link:../real/.beads",
}), ["@bundle", "--db", "alt/.beads/beads.db", "list", "--json"])
