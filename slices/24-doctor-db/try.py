import json, struct, hashlib

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

def db_bundle(kind, text=ONE, drop_ns=False, extra=None):
    files = json.loads(stored(kind, text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if extra:
        files.update(extra)
    return json.dumps(files)

def git_index(paths):
    # Minimal valid Git index v2 with given paths (sorted)
    entries = bytearray()
    for p in sorted(paths):
        pb = p.encode("utf-8")
        # 62-byte fixed header + path + 1..8 NUL padding to multiple of 8
        hdr = struct.pack(">IIIIIIIIII20sH", 0, 0, 0, 0, 0, 0, 0o100644, 0, 0, 0, b"\x00" * 20, min(len(pb), 0xfff))
        entry = hdr + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        entries += entry
    body = b"DIRC" + struct.pack(">II", 2, len(paths)) + bytes(entries)
    return "hex:" + (body + hashlib.sha1(body).digest()).hex()

TWO = jsonl(issue("a-1"), issue("a-2"))

case("ask_clean_text", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor"])
case("ask_dirty_text", db_bundle("dirty", ONE, drop_ns=True), ["@bundle", "doctor"])
case("ask_merging_text", db_bundle("merging", ONE, drop_ns=True), ["@bundle", "doctor"])
case("ask_drift_text", db_bundle("clean", TWO, drop_ns=True), ["@bundle", "doctor"])
case("ask_v18_text", db_bundle("version_18", ONE, drop_ns=True), ["@bundle", "doctor"])
case("ask_triage_healthy", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor", "--robot-triage"])
case("ask_explain_notobs_json", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor", "explain", "policy.workflow_statuses", "--json"])
case("ask_explain_notobs_text", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor", "explain", "policy.workflow_statuses"])
case("ask_explain_db_merge", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor", "explain", "sync.merge_pending", "--json"])
case("ask_git_clean_text", bundle(root={".git/HEAD": "ref: refs/heads/main\n", ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n", ".git/objects/info/": "mode:755:", ".git/refs/heads/": "mode:755:", ".git/index": git_index([".beads/issues.jsonl"])}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files"])
case("ask_git_tracked_text", bundle(root={".git/HEAD": "ref: refs/heads/main\n", ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n", ".git/objects/info/": "mode:755:", ".git/refs/heads/": "mode:755:", ".git/index": git_index([".beads/beads.db", ".beads/beads.db-wal", ".beads/issues.jsonl"])}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--git-runtime-files"])
case("ask_explain_git_tracked", bundle(root={".git/HEAD": "ref: refs/heads/main\n", ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n", ".git/objects/info/": "mode:755:", ".git/refs/heads/": "mode:755:", ".git/index": git_index([".beads/beads.db"])}, **{"issues.jsonl": ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "explain", "git.tracked_runtime_files", "--json"])
case("ask_plan_clean_nons_json", db_bundle("clean", ONE, drop_ns=True), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
case("ask_plan_v18_nons_json", db_bundle("version_18", ONE, drop_ns=True), ["@bundle", "doctor", "migrate-schema", "plan", "--json"])
