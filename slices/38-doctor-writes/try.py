import hashlib
import json
import struct

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"


def db_bundle(kind, text=ONE, drop_ns=True, extra=None):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if extra:
        files.update(extra)
    return json.dumps(files)


def wal_header_32():
    # SQLite WAL header (32 bytes, little-endian magic 0x377f0682, format 3007000, page_size 4096, ckpt 0, salts 1,2)
    hdr = bytearray(struct.pack(">IIIIIIII", 0x377f0682, 3007000, 4096, 0, 1, 2, 0, 0))
    s0 = s1 = 0
    for i in range(0, 24, 8):
        x0, x1 = struct.unpack_from("<II", hdr, i)
        s0 = (s0 + x0 + s1) & 0xFFFFFFFF
        s1 = (s1 + x1 + s0) & 0xFFFFFFFF
    struct.pack_into(">II", hdr, 24, s0, s1)
    return "hex:" + hdr.hex()


# 1. recover on bare 32-byte WAL + zero-page SHM (does it succeed and print PID?)
rec_bare = json.loads(stored("clean", ONE))
rec_bare.pop(".beads/beads.db-fsqlite-ns-gate", None)
rec_bare.pop(".beads/beads.db-fsqlite-ns-use", None)
rec_bare[".beads/beads.db-wal"] = wal_header_32()
rec_bare[".beads/beads.db-shm"] = "hex:" + ("00" * 32768)
rec_bare[".beads/.gitignore"] = GOOD_INNER
case("p4_rec_bare_wal_json", json.dumps(rec_bare), ["@bundle", "doctor", "migrate-schema", "recover", "--json"])
case("p4_rec_bare_wal_text", json.dumps(rec_bare), ["@bundle", "doctor", "migrate-schema", "recover"])

# 2. two errors: v12 + tampered fingerprint
FP_MISMATCH = {
    ".beads/.br_recovery/backup.bin": "actual bytes",
    ".beads/.br_recovery/backup.bin.fingerprint.json": json.dumps({"artifact": "backup.bin", "sha256": "deadbeef" * 8}),
}
case("p4_rep_v12_and_fp_json", db_bundle("version_12", None, extra=FP_MISMATCH), ["@bundle", "doctor", "--repair", "--json"])
# 3. v18 + --dry-run (does it skip merge-pending gate and enter session?)
case("p4_rep_v18_dry_json", db_bundle("version_18", ONE), ["@bundle", "doctor", "--repair", "--dry-run", "--json"])
# 4. undo --dry-run with append_file and no DB (check locks!)
RUN1 = "20260921T141320Z__r1"
ORIG = b"hello\n"
ORIG_SHA = "sha256:" + hashlib.sha256(ORIG).hexdigest()
case("p4_u_dry_nodb_append_json", bundle(
    root={
        f".doctor/runs/{RUN1}/actions.jsonl": json.dumps({"op": "append_file", "path": ".beads/.gitignore", "before_hash": ORIG_SHA, "backup_path": ".beads/.gitignore"}) + "\n",
        f".doctor/runs/{RUN1}/backups/.beads/.gitignore": ORIG.decode(),
    },
    **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER},
), ["@bundle", "doctor", "undo", RUN1, "--dry-run", "--json"])
case("p4_u_dry_no_ws", json.dumps({".beads": "not-a-dir"}), ["@bundle", "doctor", "undo", "latest", "--dry-run", "--json"])
# 5. heal with empty-id and duplicate-id JSONL
case("p4_h_dup_jsonl_dry_json", db_bundle("version_12", ONE + ONE), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("p4_h_empty_id_jsonl_dry_json", db_bundle("version_12", '{"id":" ","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
# 6. heal on old_id_blank v12 (audit error on < 13 -> exit 7!)
case("p4_h_v12_id_blank_dry_json", db_bundle("old_id_blank", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--json"])
case("p4_h_v12_empty_db_no_jsonl_json", db_bundle("version_12", None), ["@bundle", "doctor", "migrate-schema", "heal", "--dry-run", "--discard-db-only", "--json"])
