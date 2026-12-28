# Slice 38-doctor-writes (`docw_`): `doctor --repair`, `doctor undo`, and
# `doctor migrate-schema` (`heal --discard-db-only` & all schemas, `apply`, `recover`, `undo`).
import hashlib
import json

NO_WS = json.dumps({".beads": "not-a-dir"})
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"


def db_bundle(kind, text=ONE, drop_ns=True, drop_wal=False, extra=None, drop_jsonl=False):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    if drop_wal:
        files.pop(".beads/beads.db-wal", None)
        files.pop(".beads/beads.db-shm", None)
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if extra:
        files.update(extra)
    return json.dumps(files)


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---- S58.1: `doctor --repair` (pre-session gates, --dry-run, --json, -q, --robot-triage, two errors)
FP_MISMATCH = {
    ".beads/.br_recovery/backup.bin": "actual bytes",
    ".beads/.br_recovery/backup.bin.fingerprint.json": json.dumps({
        "artifact": "backup.bin",
        "sha256": "deadbeef" * 8,
    }),
}
FP_VALID = {
    ".beads/.br_recovery/backup.bin": "actual bytes",
    ".beads/.br_recovery/backup.bin.fingerprint.json": json.dumps({
        "artifact": "backup.bin",
        "sha256": sha256_hex(b"actual bytes"),
    }),
}
FP_TRAVERSAL = {
    ".beads/.br_recovery/esc.fingerprint.json": json.dumps({
        "artifact": "../issues.jsonl",
        "sha256": "deadbeef" * 8,
    }),
}
FP_MISSING = {
    ".beads/.br_recovery/miss.fingerprint.json": json.dumps({
        "artifact": "gone.bin",
        "sha256": "deadbeef" * 8,
    }),
}
FP_SYMLINK = {
    ".beads/.br_recovery/sym.bin": "link:../issues.jsonl",
    ".beads/.br_recovery/sym.fingerprint.json": json.dumps({
        "artifact": "sym.bin",
        "sha256": "deadbeef" * 8,
    }),
}
PRESERV_MARKER = {
    ".beads/.br_recovery/beads.db.20260921T000000Z.verification-failed.json": json.dumps({
        "dirty_preservation_warnings": ["lost dirty a-1"],
        "history_preservation_warnings": [],
    }),
}

case("docw_rep_nowsp_text", NO_WS, ["@bundle", "doctor", "--repair"])
case("docw_rep_nowsp_json", NO_WS, ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_nowsp_dry_json", NO_WS, ["@bundle", "doctor", "--repair", "--dry-run", "--json"])
case("docw_rep_nowsp_quiet", NO_WS, ["@bundle", "doctor", "--repair", "-q"])

case("docw_rep_v20_live_text", db_bundle("version_20", ONE), ["@bundle", "doctor", "--repair"])
case("docw_rep_v20_live_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_v20_dry_text", db_bundle("version_20", ONE), ["@bundle", "doctor", "--repair", "--dry-run"])
case("docw_rep_v20_dry_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "--repair", "--dry-run", "--json"])

case("docw_rep_fp_mismatch_text", db_bundle("clean", ONE, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair"])
case("docw_rep_fp_mismatch_json", db_bundle("clean", ONE, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_fp_mismatch_dry_json", db_bundle("clean", ONE, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair", "--dry-run", "--json"])
case("docw_rep_fp_traversal_json", db_bundle("clean", ONE, extra=FP_TRAVERSAL), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_fp_missing_json", db_bundle("clean", ONE, extra=FP_MISSING), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_fp_symlink_json", db_bundle("clean", ONE, extra=FP_SYMLINK), ["@bundle", "doctor", "--repair", "--json"])

# Two errors in one input: gate precedence
case("docw_rep_v20_and_fp_json", db_bundle("version_20", ONE, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_v12_and_fp_json", db_bundle("version_12", None, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_fp_ok_v12_json", db_bundle("version_12", None, extra=FP_VALID), ["@bundle", "doctor", "--repair", "--json"])

case("docw_rep_merge_live_text", db_bundle("merging", None), ["@bundle", "doctor", "--repair"])
case("docw_rep_merge_live_json", db_bundle("merging", None), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_v18_live_text", db_bundle("version_18", ONE), ["@bundle", "doctor", "--repair"])
case("docw_rep_v18_live_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_v12_live_json", db_bundle("version_12", None), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_v0_live_json", db_bundle("version_0", None), ["@bundle", "doctor", "--repair", "--json"])

case("docw_rep_unwritable_doc_text", db_bundle("clean", ONE, extra={".doctor": "not-a-dir"}), ["@bundle", "doctor", "--repair"])
case("docw_rep_unwritable_doc_json", db_bundle("clean", ONE, extra={".doctor": "not-a-dir"}), ["@bundle", "doctor", "--repair", "--json"])
case("docw_rep_triage_clean_json", db_bundle("clean", ONE), ["@bundle", "doctor", "--repair", "--robot-triage"])
case("docw_rep_triage_v20_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "--repair", "--robot-triage"])
case("docw_rep_preserv_refuse_text", db_bundle("clean", ONE, extra=PRESERV_MARKER), ["@bundle", "doctor", "--repair"])
case("docw_rep_preserv_allow_text", db_bundle("clean", ONE, extra=PRESERV_MARKER), ["@bundle", "doctor", "--repair", "--allow-repeated-repair"])


# ---- S58.2: `doctor undo RUN_ID|latest` (--dry-run text & --json full plan_one/plan_db_exec; live pre-session gates)
RUN1 = "20260921T141320Z__r1"
ORIG = b"hello\n"
ORIG_SHA = "sha256:" + sha256_hex(ORIG)
SNAP_BODY = json.dumps({"schema_version": "br.doctor.db_snapshot.v1", "table": "labels", "columns": ["issue_id", "label"], "rows": []}).encode()
SNAP_SHA = "sha256:" + sha256_hex(SNAP_BODY)


def undo_bundle(actions, extra_root=None, db_kind="clean"):
    root = {f".doctor/runs/{RUN1}/actions.jsonl": "\n".join(actions) + ("\n" if actions else "")}
    if extra_root:
        root.update(extra_root)
    if db_kind is None:
        return bundle(root=root, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER})
    return db_bundle(db_kind, ONE if db_kind == "clean" else None, extra=root)


A_WRITE = json.dumps({"op": "write_file", "path": ".beads/.gitignore", "before_hash": ORIG_SHA, "backup_path": ".beads/.gitignore"})
A_WRITE_SAME = json.dumps({"op": "write_file", "path": ".beads/.gitignore", "before_hash": "sha256:" + sha256_hex(GOOD_INNER.encode()), "backup_path": ".beads/.gitignore"})
A_APPEND = json.dumps({"op": "append_file", "path": ".beads/.gitignore", "before_hash": ORIG_SHA, "backup_path": ".beads/.gitignore"})
A_CHMOD = json.dumps({"op": "chmod", "path": ".beads/config.yaml", "before_hash": "sha256:" + sha256_hex(b"issue_prefix: zz\n"), "backup_path": ".beads/config.yaml"})
A_RENAME = json.dumps({
    "op": "rename", "path": ".beads/stuck.left.jsonl", "before_hash": ORIG_SHA,
    "backup_path": ".beads/stuck.left.jsonl",
    "rename_to": f".doctor/runs/{RUN1}/quarantine/.beads/stuck.left.jsonl",
})
A_RENAME_OUTSIDE = json.dumps({
    "op": "rename", "path": ".beads/stuck.left.jsonl", "before_hash": ORIG_SHA,
    "backup_path": ".beads/stuck.left.jsonl",
    "rename_to": ".beads/other.txt",
})
A_RENAME_NO_TO = json.dumps({
    "op": "rename", "path": ".beads/stuck.left.jsonl", "before_hash": ORIG_SHA,
    "backup_path": ".beads/stuck.left.jsonl",
})
A_DBEXEC_OK = json.dumps({
    "op": "db_exec", "path": ".beads/beads.db", "before_hash": "",
    "db_snapshots": [f".doctor/runs/{RUN1}/snapshots/s1.json"],
    "db_snapshot_sha256": [SNAP_SHA],
})
A_DBEXEC_EMPTY = json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": ""})
A_DBEXEC_CNTMIS = json.dumps({
    "op": "db_exec", "path": ".beads/beads.db", "before_hash": "",
    "db_snapshots": [f".doctor/runs/{RUN1}/snapshots/s1.json"],
    "db_snapshot_sha256": [SNAP_SHA, SNAP_SHA],
})
A_DBEXEC_SHAMIS = json.dumps({
    "op": "db_exec", "path": ".beads/beads.db", "before_hash": "",
    "db_snapshots": [f".doctor/runs/{RUN1}/snapshots/s1.json"],
    "db_snapshot_sha256": ["sha256:" + "0" * 64],
})
A_DBEXEC_NOSNAP = json.dumps({
    "op": "db_exec", "path": ".beads/beads.db", "before_hash": "",
    "db_snapshots": [f".doctor/runs/{RUN1}/snapshots/missing.json"],
})
A_DBEXEC_BADPATH = json.dumps({
    "op": "db_exec", "path": ".beads/beads.db", "before_hash": "",
    "db_snapshots": ["../escape.json"],
})

case("docw_undo_dry_empty_text", undo_bundle([]), ["@bundle", "doctor", "undo", RUN1, "--dry-run"])
case("docw_undo_dry_empty_json", undo_bundle([]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_no_actions_json", db_bundle("clean", ONE, extra={f".doctor/runs/{RUN1}/": "mode:755:"}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_write_would_text", undo_bundle([A_WRITE], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run"])
case("docw_undo_dry_write_would_json", undo_bundle([A_WRITE], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_write_idemp_json", undo_bundle([A_WRITE_SAME], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": GOOD_INNER}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_append_nodb_json", undo_bundle([A_APPEND], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": ORIG.decode()}, db_kind=None), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_chmod_diff_json", undo_bundle([A_CHMOD], {f".doctor/runs/{RUN1}/backups/.beads/config.yaml": "mode:600:issue_prefix: zz\n"}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_chmod_same_json", undo_bundle([A_CHMOD], {f".doctor/runs/{RUN1}/backups/.beads/config.yaml": "mode:644:issue_prefix: zz\n"}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_quar_json", undo_bundle([A_RENAME], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode(), f".doctor/runs/{RUN1}/quarantine/.beads/stuck.left.jsonl": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_badhash_json", undo_bundle([A_RENAME], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode(), f".doctor/runs/{RUN1}/quarantine/.beads/stuck.left.jsonl": "tampered\n"}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_idemp_json", undo_bundle([A_RENAME], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode(), ".beads/stuck.left.jsonl": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_fallback_json", undo_bundle([A_RENAME], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_outside_json", undo_bundle([A_RENAME_OUTSIDE], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_rename_noto_json", undo_bundle([A_RENAME_NO_TO], {f".doctor/runs/{RUN1}/backups/.beads/stuck.left.jsonl": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_ok_json", undo_bundle([A_DBEXEC_OK], {f".doctor/runs/{RUN1}/snapshots/s1.json": SNAP_BODY.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_empty_json", undo_bundle([A_DBEXEC_EMPTY]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_cntmis_json", undo_bundle([A_DBEXEC_CNTMIS], {f".doctor/runs/{RUN1}/snapshots/s1.json": SNAP_BODY.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_shamis_json", undo_bundle([A_DBEXEC_SHAMIS], {f".doctor/runs/{RUN1}/snapshots/s1.json": SNAP_BODY.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_nosnap_json", undo_bundle([A_DBEXEC_NOSNAP]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_dbexec_badpath_json", undo_bundle([A_DBEXEC_BADPATH]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_nobackup_text", undo_bundle([A_WRITE]), ["@bundle", "doctor", "undo", RUN1, "--dry-run"])
case("docw_undo_dry_nobackup_json", undo_bundle([A_WRITE]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_hashmis_json", undo_bundle([A_WRITE], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": "wrong\n"}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_badtarget_json", undo_bundle([json.dumps({"op": "write_file", "path": "../escape", "before_hash": ""})]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_badbpath_json", undo_bundle([json.dumps({"op": "write_file", "path": ".beads/.gitignore", "before_hash": "", "backup_path": "../escape"})]), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_multi_rev_json", undo_bundle([A_WRITE, A_DBEXEC_EMPTY], {f".doctor/runs/{RUN1}/backups/.beads/.gitignore": ORIG.decode()}), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("docw_undo_dry_latest_sym_json", db_bundle("clean", ONE, extra={
    ".doctor/runs/20260921T100000Z__aa/actions.jsonl": "",
    ".doctor/runs/20260921T120000Z__bb/actions.jsonl": "",
    ".doctor/latest": "link:runs/20260921T100000Z__aa",
}), ["@bundle", "doctor", "undo", "latest", "--dry-run", "--json"])
case("docw_undo_dry_envdir_json", db_bundle("clean", ONE, extra={
    "myruns/runs/20260921T100000Z__env/actions.jsonl": "",
}), ["@bundle", "@BR_DOCTOR_RUNS_DIR=myruns", "doctor", "undo", "latest", "--dry-run", "--json"])
case("docw_undo_dry_no_ws_json", NO_WS, ["@bundle", "doctor", "undo", "latest", "--dry-run", "--json"])
case("docw_undo_dry_badid_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "../bad", "--dry-run", "--json"])
case("docw_undo_dry_missingrun_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "missing_run", "--dry-run", "--json"])
case("docw_undo_dry_noruns_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "latest", "--dry-run", "--json"])

case("docw_undo_live_merge_text", undo_bundle([], db_kind="merging"), ["@bundle", "doctor", "undo", RUN1])
case("docw_undo_live_merge_json", undo_bundle([], db_kind="merging"), ["@bundle", "doctor", "undo", RUN1, "--json"])
case("docw_undo_live_v18_json", undo_bundle([], db_kind="version_18"), ["@bundle", "doctor", "undo", RUN1, "--json"])
case("docw_undo_live_v12_json", undo_bundle([], db_kind="version_12"), ["@bundle", "doctor", "undo", RUN1, "--json"])
case("docw_undo_live_v20_json", undo_bundle([], db_kind="version_20"), ["@bundle", "doctor", "undo", RUN1, "--json"])
case("docw_undo_live_badid_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "../bad", "--json"])
case("docw_undo_live_missingrun_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "missing_run", "--json"])
case("docw_undo_live_noruns_json", db_bundle("clean", ONE), ["@bundle", "doctor", "undo", "latest", "--json"])
case("docw_undo_live_no_ws_json", NO_WS, ["@bundle", "doctor", "undo", RUN1, "--json"])


# ---- S58.3: `doctor migrate-schema heal` (--dry-run, live, --json, --discard-db-only, all schema versions)
NEWER_ONE = jsonl(issue("a-1", title="Newer", updated_at="2027-01-01T00:00:00Z"))
OLDER_A2 = jsonl(issue("a-1", title="A-1"), issue("a-2", title="Old", updated_at="2026-01-01T00:00:00Z"))
V18_IDBLANK = json.loads(stored("old_id_blank", None))
V18_IDBLANK[".beads/beads.db"] = V18_IDBLANK[".beads/beads.db"] + "|63=12"
V18_IDBLANK[".beads/.gitignore"] = GOOD_INNER
V18_IDBLANK[".beads/.write.lock"] = "old:"

case("docw_heal_no_ws", NO_WS, ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v19_dry_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v19_dry_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v20_dry_text", db_bundle("version_20", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v20_live_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("docw_heal_nodb_dry_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_nodb_live_text", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "migrate-schema", "heal"])

case("docw_heal_v0_dry_text", db_bundle("version_0", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v0_dry_json", db_bundle("version_0", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v0_live_text", db_bundle("version_0", None), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v0_live_json", db_bundle("version_0", None), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])

case("docw_heal_v12_dry_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v12_live_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("docw_heal_v12_disc_dry_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--discard-db-only", "--json"])

case("docw_heal_v12_dirty_dry_text", db_bundle("version_12_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v12_dirty_dry_json", db_bundle("version_12_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v12_dirty_live_text", db_bundle("version_12_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v12_dirty_live_json", db_bundle("version_12_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])

case("docw_heal_v12_superseded_dry_text", db_bundle("version_12_dirty", NEWER_ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v12_superseded_dry_json", db_bundle("version_12_dirty", NEWER_ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v12_superseded_live_text", db_bundle("version_12_dirty", NEWER_ONE), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v12_superseded_live_json", db_bundle("version_12_dirty", NEWER_ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])

case("docw_heal_newer_dry_text", db_bundle("old_changed", OLDER_A2), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_newer_dry_json", db_bundle("old_changed", OLDER_A2), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_newer_live_text", db_bundle("old_changed", OLDER_A2), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_newer_live_json", db_bundle("old_changed", OLDER_A2), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])

case("docw_heal_orphan_lbl_dry_text", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_orphan_lbl_dry_json", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_orphan_lbl_live_refuse", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_orphan_lbl_disc_dry_json", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--discard-db-only", "--json"])
case("docw_heal_orphan_lbl_disc_live_text", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only"])
case("docw_heal_orphan_lbl_disc_live_json", db_bundle("old_label_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])
case("docw_heal_orphan_dep_disc_live_text", db_bundle("old_link_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only"])
case("docw_heal_orphan_dep_disc_live_json", db_bundle("old_link_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])
case("docw_heal_orphan_cmt_disc_live_json", db_bundle("old_said_nobody", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])
case("docw_heal_orphan_absent_dry_json", db_bundle("old_label_nobody", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_orphan_absent_disc_dry_json", db_bundle("old_label_nobody", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--discard-db-only", "--json"])
case("docw_heal_orphan_absent_disc_live_json", db_bundle("old_label_nobody", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])

case("docw_heal_unreadable_dry_text", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_unreadable_dry_json", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_unreadable_live_refuse", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("docw_heal_unreadable_disc_dry_json", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--discard-db-only", "--json"])
case("docw_heal_unreadable_disc_live_text", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only"])
case("docw_heal_unreadable_disc_live_json", db_bundle("old_date_broken", None), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])

case("docw_heal_no_jsonl_dry_text", db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_no_jsonl_dry_json", db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_no_jsonl_disc_live_refuse", db_bundle("version_12", None, drop_jsonl=True), ["@bundle", "doctor", "migrate-schema", "heal", "--discard-db-only", "--json"])
case("docw_heal_dup_jsonl_dry_json", db_bundle("version_12", ONE + ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_empty_id_jsonl_dry_json", db_bundle("version_12", '{"id":" ","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_no_issues_tbl_dry_json", db_bundle("version_0_schema_table_gone", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v12_id_blank_refuse", db_bundle("old_id_blank", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])

case("docw_heal_v18_dry_text", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v18_dry_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v18_live_text", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v18_live_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("docw_heal_v18_dirty_dry_json", db_bundle("version_18_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("docw_heal_v18_dirty_live_text", db_bundle("version_18_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal"])
case("docw_heal_v18_dirty_live_json", db_bundle("version_18_dirty", None), ["@bundle", "doctor", "migrate-schema", "heal", "--json"])
case("docw_heal_v18_audit_err_dry_text", json.dumps(V18_IDBLANK), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run"])
case("docw_heal_v18_audit_err_dry_json", json.dumps(V18_IDBLANK), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])


# ---- S58.4: `doctor migrate-schema apply`
case("docw_apply_no_ws", NO_WS, ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok"])
case("docw_apply_empty_tok_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", ""])
case("docw_apply_empty_tok_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "", "--json"])
case("docw_apply_ws_tok_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "   "])
case("docw_apply_v19_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok"])
case("docw_apply_v19_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok", "--json"])
case("docw_apply_v18_text", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok"])
case("docw_apply_v18_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok", "--json"])
case("docw_apply_v12_text", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok"])
case("docw_apply_v12_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok", "--json"])
case("docw_apply_v0_json", db_bundle("version_0", None), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok", "--json"])
case("docw_apply_v20_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token", "tok", "--json"])


# ---- S58.5: `doctor migrate-schema recover`
case("docw_recover_no_ws", NO_WS, ["@bundle", "doctor", "migrate-schema", "recover"])
case("docw_recover_nodb_text", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "migrate-schema", "recover"])
case("docw_recover_nodb_json", bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("docw_recover_wal_frames_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "recover"])
case("docw_recover_wal_frames_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("docw_recover_wal_v18_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("docw_recover_wal_v12_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("docw_recover_wal_v20_json", db_bundle("version_20", ONE), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("docw_recover_missing_wal_text", db_bundle("clean", ONE, drop_wal=True), ["@bundle", "doctor", "migrate-schema", "recover"])
case("docw_recover_missing_wal_json", db_bundle("clean", ONE, drop_wal=True), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])


# ---- S58.6: `doctor migrate-schema undo`
case("docw_msu_no_ws", NO_WS, ["@bundle", "doctor", "migrate-schema", "undo", "r1"])
case("docw_msu_badid_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "../bad"])
case("docw_msu_badid_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "../bad", "--json"])
case("docw_msu_badid_dry_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "../bad", "--dry-run", "--json"])
case("docw_msu_missing_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "no_run"])
case("docw_msu_missing_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "no_run", "--json"])
case("docw_msu_missing_dry_text", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "no_run", "--dry-run"])
case("docw_msu_missing_dry_json", db_bundle("clean", ONE), ["@bundle", "doctor", "migrate-schema", "undo", "no_run", "--dry-run", "--json"])
case("docw_msu_bad_receipt_json", db_bundle("clean", ONE, extra={
    ".beads/.br_recovery/schema-migrations/r1/applied.json": "{not valid json",
}), ["@bundle", "doctor", "migrate-schema", "undo", "r1", "--json"])
case("docw_msu_wrong_db_path_json", db_bundle("clean", ONE, extra={
    ".beads/.br_recovery/schema-migrations/r1/applied.json": json.dumps({
        "schema_version": "br.doctor.schema_migration.applied.v1",
        "run_id": "r1",
        "database_path": "/other/.beads/beads.db",
    }),
}), ["@bundle", "doctor", "migrate-schema", "undo", "r1", "--dry-run", "--json"])
# 12-26 (merge_check seed 63 pair 438): the audit reads each line as br's `Issue`, and 2026 has no 29 February
case("docw_heal_v12_bad_day_dry_json", db_bundle("version_12", '{"id":"a-1","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-02-29T03:04:05Z"}\n'), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
