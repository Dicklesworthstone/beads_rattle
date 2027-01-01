# S78: Post-merge DB states with `closed_at = NULL` tombstones and canonical `jsonl_row_hashes`
# (`aftermerge_`, slice 57-after-merge, round 2).
import hashlib as _s57_hashlib
import json as _s57_json
import sqlite3 as _s57_sqlite3
import tempfile as _s57_tempfile
import zlib as _s57_zlib

_S57_OPEN_A1 = (
    '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
_S57_OPEN_A2 = (
    '{"id":"a-2","title":"A-2","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
_S57_OPEN_A3 = (
    '{"id":"a-3","title":"A-3","status":"open","priority":1,"issue_type":"bug",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
_S57_TOMB_A1 = (
    '{"id":"a-1","title":"A-1","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"br","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)
_S57_TOMB_A1_ALICE = (
    '{"id":"a-1","title":"A-1","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"alice","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)
_S57_TOMB_A1_CLOSED = (
    '{"id":"a-1","title":"A-1","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z",'
    '"closed_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"br","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)
_S57_TOMB_A2 = (
    '{"id":"a-2","title":"A-2","status":"tombstone","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-09-21T14:13:20Z","source_repo":".",'
    '"deleted_at":"2026-09-21T14:13:20Z","deleted_by":"br","delete_reason":"merge deletion",'
    '"original_type":"task","compaction_level":0,"original_size":0}\n'
)
_S57_RESURRECT_A1 = (
    '{"id":"a-1","title":"Resurrected","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-10-01T00:00:00Z","source_repo":".",'
    '"compaction_level":0,"original_size":0}\n'
)
_S57_A1_CTX = (
    '{"id":"a-1","title":"A-1","status":"open","priority":2,"issue_type":"task",'
    '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z","source_repo":".",'
    '"agent_context":"{\\"workflow\\":\\"strict\\"}","compaction_level":0,"original_size":0}\n'
)


def _s57_row_hashes_json(text):
    pairs = {}
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        obj = _s57_json.loads(s)
        pairs[obj["id"]] = _s57_hashlib.sha256(s.encode("utf-8")).hexdigest()
    return _s57_json.dumps(dict(sorted(pairs.items())), separators=(",", ":"))


def _s57_db(orders, text, hash_text=None, base_text=None, drop_jsonl=False):
    files = {}
    with _s57_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s57_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        if hash_text is not None:
            h = _s57_hashlib.sha256(hash_text.encode("utf-8")).hexdigest()
            rh = _s57_row_hashes_json(hash_text)
            for k, v in (
                ("jsonl_content_hash", h),
                ("jsonl_row_hashes", rh),
                ("jsonl_row_receipt_version", "1"),
                ("needs_flush", "false"),
                ("jsonl_unimported_source", "false"),
            ):
                db.execute("DELETE FROM metadata WHERE key = ?", (k,))
                db.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, v))
            db.execute("DELETE FROM dirty_issues")
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES["clean"].keys()):
            if name in ("beads.db-wal", "beads.db-shm", "beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s57_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if not drop_jsonl and text is not None:
        files["issues.jsonl"] = text
    if base_text is not None:
        files["beads.base.jsonl"] = base_text
    return bundle(**files)


_S57_POST_SINGLE = _s57_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    _S57_TOMB_A1,
    hash_text=_S57_TOMB_A1,
    base_text=_S57_TOMB_A1,
)

_S57_POST_ACTOR = _s57_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'alice', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    _S57_TOMB_A1_ALICE,
    hash_text=_S57_TOMB_A1_ALICE,
    base_text=_S57_TOMB_A1_ALICE,
)

_S57_POST_PARTIAL = _s57_db(
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
        "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
        "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
    ],
    _S57_OPEN_A1 + _S57_TOMB_A2,
    hash_text=_S57_OPEN_A1 + _S57_TOMB_A2,
    base_text=_S57_OPEN_A1 + _S57_TOMB_A2,
)

_S57_POST_STALE_ADD = _s57_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    _S57_TOMB_A1 + _S57_OPEN_A3,
    hash_text=_S57_TOMB_A1,
    base_text=_S57_TOMB_A1,
)

_S57_POST_STALE_RESURRECT = _s57_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = NULL, updated_at = '2026-09-21T14:13:20+00:00', "
        "deleted_at = '2026-09-21T14:13:20+00:00', deleted_by = 'br', delete_reason = 'merge deletion', "
        "original_type = 'task' WHERE id = 'a-1'",
    ],
    _S57_RESURRECT_A1,
    hash_text=_S57_TOMB_A1,
    base_text=_S57_TOMB_A1,
)

_S57_POST_MIXED_TOMBS = _s57_db(
    [
        "UPDATE issues SET status = 'tombstone', closed_at = '2026-09-21T14:13:20+00:00', "
        "updated_at = '2026-09-21T14:13:20+00:00', deleted_at = '2026-09-21T14:13:20+00:00', "
        "deleted_by = 'br', delete_reason = 'merge deletion', original_type = 'task' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
        "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
        "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
    ],
    _S57_TOMB_A1_CLOSED + _S57_TOMB_A2,
    hash_text=_S57_TOMB_A1_CLOSED + _S57_TOMB_A2,
    base_text=_S57_TOMB_A1_CLOSED + _S57_TOMB_A2,
)

_S57_POST_WISP_AND_TOMB = _s57_db(
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, closed_at, "
        "source_repo, deleted_at, deleted_by, delete_reason, original_type, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'tombstone', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-09-21T14:13:20+00:00', "
        "NULL, '.', '2026-09-21T14:13:20+00:00', 'br', 'merge deletion', 'task', 0, 0)",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
        "source_repo, compaction_level, original_size, ephemeral) "
        "VALUES ('a-3', 'Wisp', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
        "'.', 0, 0, 1)",
    ],
    _S57_OPEN_A1 + _S57_TOMB_A2,
    hash_text=_S57_OPEN_A1 + _S57_TOMB_A2,
    base_text=_S57_OPEN_A1 + _S57_TOMB_A2,
)

# Pre-merge bundles for S78.4
_S57_PRE_DEL_TWO = _s57_db(
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
        "source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
        "'.', 0, 0)",
    ],
    "",
    base_text=_S57_OPEN_A1 + _S57_OPEN_A2,
)

_S57_PRE_DEL_AGENT_CTX = _s57_db(
    [
        "UPDATE issues SET agent_context = '{\"workflow\":\"strict\"}' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, "
        "source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00', "
        "'.', 0, 0)",
    ],
    _S57_A1_CTX,
    base_text=_S57_A1_CTX + _S57_OPEN_A2,
)

_S57_PRE_DEL_MISS = _s57_db(
    [],
    None,
    base_text=_S57_OPEN_A1,
    drop_jsonl=True,
)

_S57_PRE_DEL_ONE = _s57_db(
    [],
    "",
    base_text=_S57_OPEN_A1,
)

# ---- S78.1: `list` and `show` on post-merge DB states with `closed_at = NULL` tombstones
case("aftermerge_list_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "list", "--json"])
case("aftermerge_list_single_tomb_all_json", _S57_POST_SINGLE, ["@bundle", "list", "--json", "--all"])
case("aftermerge_list_single_tomb_status_json", _S57_POST_SINGLE, ["@bundle", "list", "--json", "--status", "tombstone"])
case("aftermerge_list_single_tomb_nodb_json", _S57_POST_SINGLE, ["@bundle", "list", "--json", "--status", "tombstone", "--no-db"])
case("aftermerge_list_single_tomb_text", _S57_POST_SINGLE, ["@bundle", "list"])
case("aftermerge_show_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "show", "a-1", "--json"])
case("aftermerge_show_single_tomb_nodb_json", _S57_POST_SINGLE, ["@bundle", "show", "a-1", "--json", "--no-db"])
case("aftermerge_list_actor_tomb_json", _S57_POST_ACTOR, ["@bundle", "list", "--json"])
case("aftermerge_list_actor_tomb_status_json", _S57_POST_ACTOR, ["@bundle", "list", "--json", "--status", "tombstone"])
case("aftermerge_show_actor_tomb_json", _S57_POST_ACTOR, ["@bundle", "show", "a-1", "--json"])
case("aftermerge_list_partial_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json"])
case("aftermerge_list_partial_all_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json", "--all"])
case("aftermerge_list_partial_open_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json", "--status", "open"])
case("aftermerge_list_partial_tomb_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json", "--status", "tombstone"])
case("aftermerge_list_partial_text", _S57_POST_PARTIAL, ["@bundle", "list"])
case("aftermerge_list_partial_csv", _S57_POST_PARTIAL, ["@bundle", "list", "--format", "csv"])
case("aftermerge_list_partial_limit_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json", "--limit", "5"])
case("aftermerge_list_partial_sort_json", _S57_POST_PARTIAL, ["@bundle", "list", "--json", "--sort", "priority"])
case("aftermerge_show_partial_open_json", _S57_POST_PARTIAL, ["@bundle", "show", "a-1", "--json"])
case("aftermerge_show_partial_tomb_json", _S57_POST_PARTIAL, ["@bundle", "show", "a-2", "--json"])
case("aftermerge_show_partial_both_json", _S57_POST_PARTIAL, ["@bundle", "show", "a-1", "a-2", "--json"])

# ---- S78.2: Other read commands on post-merge DB states with `closed_at = NULL` tombstones
case("aftermerge_ready_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "--json", "ready"])
case("aftermerge_ready_partial_json", _S57_POST_PARTIAL, ["@bundle", "--json", "ready"])
case("aftermerge_blocked_partial_json", _S57_POST_PARTIAL, ["@bundle", "--json", "blocked"])
case("aftermerge_search_partial_json", _S57_POST_PARTIAL, ["@bundle", "search", "A-1", "--json"])
case("aftermerge_stats_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "stats", "--json"])
case("aftermerge_stats_partial_json", _S57_POST_PARTIAL, ["@bundle", "stats", "--json"])
case("aftermerge_count_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "count", "--json"])
case("aftermerge_count_single_tomb_status_json", _S57_POST_SINGLE, ["@bundle", "count", "--json", "--status", "tombstone"])
case("aftermerge_count_partial_json", _S57_POST_PARTIAL, ["@bundle", "count", "--json"])
case("aftermerge_stale_partial_json", _S57_POST_PARTIAL, ["@bundle", "stale", "--json"])
case("aftermerge_cycles_partial_json", _S57_POST_PARTIAL, ["@bundle", "dep", "cycles", "--json"])
case("aftermerge_comments_partial_json", _S57_POST_PARTIAL, ["@bundle", "comments", "a-1", "--json"])
case("aftermerge_query_list_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "query", "list", "--json"])
case("aftermerge_query_list_partial_json", _S57_POST_PARTIAL, ["@bundle", "query", "list", "--json"])
case("aftermerge_sync_status_single_tomb_json", _S57_POST_SINGLE, ["@bundle", "sync", "--status", "--json"])

# ---- S78.3: Edge interactions (stale JSONL auto-import, tombstone protection, mixed closed_at/NULL, wisps, post-merge update)
case("aftermerge_stale_import_open_json", _S57_POST_STALE_ADD, ["@bundle", "list", "--json"])
case("aftermerge_stale_import_tomb_json", _S57_POST_STALE_ADD, ["@bundle", "list", "--json", "--status", "tombstone"])
case("aftermerge_stale_resurrect_prot_json", _S57_POST_STALE_RESURRECT, ["@bundle", "list", "--json"])
case("aftermerge_no_import_single_tomb_json", _S57_POST_STALE_ADD, ["@bundle", "list", "--json", "--no-auto-import"])
case("aftermerge_mixed_tomb_closed_and_null_json", _S57_POST_MIXED_TOMBS, ["@bundle", "list", "--json", "--status", "tombstone"])
case("aftermerge_mixed_wisp_and_tomb_list_json", _S57_POST_WISP_AND_TOMB, ["@bundle", "list", "--json"])
case("aftermerge_mixed_wisp_and_tomb_show_json", _S57_POST_WISP_AND_TOMB, ["@bundle", "show", "a-2", "--json"])
case("aftermerge_update_after_partial_merge_json", _S57_POST_PARTIAL, ["@bundle", "update", "a-1", "--title", "Updated", "--json"])

# ---- S78.4: `sync --merge --force-jsonl` write cases producing `closed_at = NULL` tombstones and canonical `jsonl_row_hashes`
case("aftermerge_merge_del_ext_two_fj", _S57_PRE_DEL_TWO, ["@bundle", "sync", "--merge", "--force-jsonl", "--json"])
case("aftermerge_merge_del_ext_agent_ctx_fj", _S57_PRE_DEL_AGENT_CTX, ["@bundle", "sync", "--merge", "--force-jsonl", "--json"])
case("aftermerge_merge_del_ext_miss_actor_fj", _S57_PRE_DEL_MISS, ["@bundle", "sync", "--merge", "--force-jsonl", "--actor", "bob", "--json"])
case("aftermerge_merge_del_ext_text", _S57_PRE_DEL_ONE, ["@bundle", "sync", "--merge", "--force-jsonl"])
case("aftermerge_merge_del_ext_q", _S57_PRE_DEL_ONE, ["@bundle", "sync", "--merge", "--force-jsonl", "-q"])

# ---- S78.5: what prints the deleted issues themselves, from rows without a `closed_at`: saved queries, CSV, `search`, and beside a policy's own statuses
_S57_RULED = {"policy.yaml": "workflow:\n  statuses: [open, in_progress, blocked, deferred, closed]\n"}
_S57_FORMS = {"json": ["--json"], "text": [], "csv": ["--format", "csv"], "toon": ["--format", "toon"], "long": ["--long"], "tree": ["--tree"], "limit": ["--json", "--limit", "1"],
              "asked_gone": ["--json", "--status", "tombstone"], "unimported": ["--json", "--no-auto-import"], "q": ["-q"]}
for _beside, _more in (("", {}), ("_ruled", _S57_RULED)):
    _files = stored("asked", None, **_more)
    for _query in ("open", "gone", "both", "all", "any", "none"):
        for _form, _words in _S57_FORMS.items():
            if not _beside and (_query in ("gone", "all") or _form in ("json", "csv")) or _beside and _form in ("json", "csv") and _query in ("gone", "all", "open"):
                case(f"aftermerge_asked{_beside}_{_query}_{_form}", _files, ["@bundle", "query", "run", _query, *_words])
    for _name, _words in {
            "list_csv": ["list", "--format", "csv", "--status", "tombstone"], "list_csv_all": ["list", "--all", "--format", "csv"],
            "list_csv_fields": ["list", "--format", "csv", "--status", "tombstone", "--fields", "id,status,closed_at,updated_at"], "list_json": ["list", "--status", "tombstone", "--json"],
            "list_text": ["list", "--status", "tombstone"], "list_toon": ["list", "--status", "tombstone", "--format", "toon"], "search_json": ["search", "A-", "--status", "tombstone", "--json"],
            "search_text": ["search", "A-", "--status", "tombstone"], "search_csv": ["search", "A-", "--status", "tombstone", "--format", "csv"],
            "search_toon": ["search", "A-", "--status", "tombstone", "--format", "toon"], "show": ["show", "a-2", "a-3", "--json"]}.items():
        case(f"aftermerge_asked{_beside}_{_name}", _files, ["@bundle", *_words])
# and the same of the file alone, whose lines have the date of their last change there
for _name, _words in {"list_csv": ["list", "--format", "csv", "--status", "tombstone"], "list_json": ["list", "--status", "tombstone", "--json"], "search_json": ["search", "A-", "--status", "tombstone", "--json"],
                      "query": ["query", "run", "gone", "--json"]}.items():
    case(f"aftermerge_asked_no_db_{_name}", stored("asked", None), ["@bundle", *_words, "--no-db"])
