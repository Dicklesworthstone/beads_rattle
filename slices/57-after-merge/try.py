import hashlib
import json
import sqlite3
import tempfile

TOMB_LINE = (
    '{"id":"a-1","title":"A-1","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"br","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)
OPEN_A1 = (
    '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
TOMB_A2 = (
    '{"id":"a-2","title":"A-2","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"br","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)


def post_merge_db(orders, text, hash_text=None):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        if hash_text is not None:
            h = hashlib.sha256(hash_text.encode()).hexdigest()
            db.execute("UPDATE metadata SET value = ? WHERE key = 'jsonl_content_hash'", (h,))
            db.execute("UPDATE metadata SET value = 'false' WHERE key = 'needs_flush'")
            db.execute("DELETE FROM dirty_issues")
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES["clean"].keys()):
            if name in ("beads.db-wal", "beads.db-shm", "beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    files["issues.jsonl"] = text
    files["beads.base.jsonl"] = text
    return bundle(**files)


POST_SINGLE_TOMB = post_merge_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    TOMB_LINE,
    TOMB_LINE,
)

POST_PARTIAL_TOMB = post_merge_db(
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
        "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
        "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
    ],
    OPEN_A1 + TOMB_A2,
    OPEN_A1 + TOMB_A2,
)

# Stale JSONL with tombstone + new open issue (triggers auto-import)
OPEN_A3 = (
    '{"id":"a-3","title":"A-3","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
POST_SINGLE_TOMB_STALE = post_merge_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    TOMB_LINE + OPEN_A3,
    TOMB_LINE,
)

case("p_list_single", POST_SINGLE_TOMB, ["@bundle", "list", "--json"])
case("p_list_tomb_db", POST_SINGLE_TOMB, ["@bundle", "list", "--json", "--status", "tombstone"])
case("p_list_tomb_nodb", POST_SINGLE_TOMB, ["@bundle", "list", "--json", "--status", "tombstone", "--no-db"])
case("p_list_fields_tomb_db", POST_SINGLE_TOMB, ["@bundle", "list", "--json", "--status", "tombstone", "--fields", "id,status,closed_at"])
case("p_list_csv_tomb_db", POST_SINGLE_TOMB, ["@bundle", "list", "--format", "csv", "--status", "tombstone", "--fields", "id,status,closed_at"])
case("p_show_tomb_db", POST_SINGLE_TOMB, ["@bundle", "show", "a-1", "--json"])
case("p_show_tomb_nodb", POST_SINGLE_TOMB, ["@bundle", "show", "a-1", "--json", "--no-db"])
case("p_show_tomb_text", POST_SINGLE_TOMB, ["@bundle", "show", "a-1"])
case("p_list_partial", POST_PARTIAL_TOMB, ["@bundle", "list", "--json"])
case("p_list_partial_all", POST_PARTIAL_TOMB, ["@bundle", "list", "--json", "--all"])
case("p_list_partial_tomb", POST_PARTIAL_TOMB, ["@bundle", "list", "--json", "--status", "tombstone"])
case("p_ready_partial", POST_PARTIAL_TOMB, ["@bundle", "ready", "--json"])
case("p_blocked_partial", POST_PARTIAL_TOMB, ["@bundle", "blocked", "--json"])
case("p_search_tomb_db", POST_SINGLE_TOMB, ["@bundle", "search", "A-1", "--json", "--status", "tombstone"])
case("p_stats_single", POST_SINGLE_TOMB, ["@bundle", "stats", "--json"])
case("p_count_tomb_db", POST_SINGLE_TOMB, ["@bundle", "count", "--json", "--status", "tombstone"])
case("p_list_stale_tomb", POST_SINGLE_TOMB_STALE, ["@bundle", "list", "--json", "--status", "tombstone"])
case("p_list_stale_open", POST_SINGLE_TOMB_STALE, ["@bundle", "list", "--json"])
case("p_update_partial", POST_PARTIAL_TOMB, ["@bundle", "update", "a-1", "--title", "Updated", "--json"])
