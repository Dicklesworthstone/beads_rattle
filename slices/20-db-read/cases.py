"""Cases for slice 20-db-read (`dbread_`): reading, writing, and syncing beside diverged/lived/older SQLite databases."""


def _without(kind, *drop, text=None, **more):
    files = {p: d for p, d in DATABASES[kind].items() if p not in drop}
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


# S39.1: Verified unchecked schema witness, WAL/SHM variants, and 0-byte database.
case("dbread_unchecked_list", stored("unchecked", None), ["@bundle", *LIST])
case("dbread_unchecked_add", stored("unchecked", None), ["@bundle", "comments", "add", "a-1", "ok", "--json"])
case("dbread_unchecked_status", stored("unchecked", None), ["@bundle", "sync", "--status", "--json"])
case("dbread_empty_db_list", bundle(**{"issues.jsonl": ONE, "beads.db": ""}), ["@bundle", *LIST])
case("dbread_empty_db_status", bundle(**{"issues.jsonl": ONE, "beads.db": ""}), ["@bundle", "sync", "--status", "--json"])
case("dbread_wal_gone_add", _without("clean", "beads.db-wal", text=ONE), ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# S39.2: Pending sync merge (`sync_merge_pending_v1`) on reads, status, reconcile dry-run, and refused writes.
case("dbread_merging_list", stored("merging", None), ["@bundle", *LIST])
case("dbread_merging_status", stored("merging", None), ["@bundle", "sync", "--status", "--json"])
case("dbread_merging_reconcile", stored("merging", None), ["@bundle", "sync", "--reconcile", "--dry-run"])
case("dbread_merging_add_refused", stored("merging", None), ["@bundle", "comments", "add", "a-1", "no", "--json"])

# S39.3: Duplicate/unusable/single `config` prefix handling.
case("dbread_prefixed_again_list", stored("prefixed_again", None, **{"config.yaml": ""}), ["@bundle", *LIST, "--all"])
case("dbread_prefixed_again_add", stored("prefixed_again", None, **{"config.yaml": ""}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_prefixed_unusable_list", stored("prefixed_unusable", None, **{"config.yaml": ""}), ["@bundle", *LIST])
case("dbread_prefixed_unusable_show_refused", stored("prefixed_unusable", None, **{"config.yaml": ""}), ["@bundle", "show", "a-1", "--json"])
case("dbread_prefixed_short_create", stored("prefixed_short", None, **ALONE | {"config.yaml": "issue_prefix: row\n"}), ["@bundle", "create", "Fresh", "--json"])

# S39.4: 4-phase import collision resolution (external_ref, id, DisplacedId, content_hash) and alias comment union.
case("dbread_lived_displaced_list", stored("lived", BESIDE["displaced"]), ["@bundle", *LIST, "--all"])
case("dbread_lived_ref_handed_on_show", stored("lived", BESIDE["ref_handed_on"]), ["@bundle", "show", "a-2", "--json"])
case("dbread_lived_same_content_list", stored("lived", BESIDE["same_content"]), ["@bundle", *LIST, "--all"])
case("dbread_hashed_same_show", stored("hashed", jsonl(issue("a-9", title="A-1"))), ["@bundle", "show", "a-1", "--json"])

# S39.5: Ephemeral and `-wisp-` rows stored in SQLite (`list`, `show`, `ready`, `comments`, `sync`).
case("dbread_passing_list", stored("passing", jsonl(issue("a-1"), issue("a-2"), issue("a-3"))), ["@bundle", *LIST])
case("dbread_passing_ready", stored("passing", jsonl(issue("a-1"), issue("a-2"), issue("a-3"))), ["@bundle", "--json", "ready"])
case("dbread_passing_show", stored("passing", jsonl(issue("a-1"), issue("a-2"), issue("a-3"))), ["@bundle", "show", "a-2", "--json"])
case("dbread_passing_by_id_show", stored("passing_by_id", jsonl(issue("a-1"), issue("a-3"))), ["@bundle", "show", "a-wisp-2", "--json"])
case("dbread_lived_passing_comments", stored("lived_passing", BESIDE["new"]), ["@bundle", "comments", "a-9", "--json"])
case("dbread_lived_passing_status", stored("lived_passing", None), ["@bundle", "sync", "--status", "--json"])

# S39.6: Older schemas (v13-v18 with v19 PK dependencies, aged_unindexed full B-tree+index check, aged lock fallback).
case("dbread_v18_list", stored("version_18", None), ["@bundle", *LIST])
case("dbread_v18_show", stored("version_18", None), ["@bundle", "show", "a-1", "--json"])
case("dbread_v18_add", stored("version_18", None), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_v18_dirty_status", stored("version_18_dirty", None), ["@bundle", "sync", "--status", "--json"])
case("dbread_v18_dirty_list_text", stored("version_18_dirty", None), ["@bundle", "list"])
_AGED_UNINDEXED = bundle(**{k: v for k, v in (aged("settled", 12) | BARE | {"issues.jsonl": DATABASES["settled"]["issues.jsonl"]}).items() if v is not ...})
case("dbread_aged_unindexed_list", _AGED_UNINDEXED, ["@bundle", *LIST])
case("dbread_aged_unindexed_add", _AGED_UNINDEXED, ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# S39.7: `show` JSONL fallback (`build_issue_details_from_jsonl`) on unrebuildable older schemas.
case("dbread_old_show_fallback", stored("old_untracked", None), ["@bundle", "show", "a-1", "--json"])
case("dbread_old_show_date_below", stored("version_0_dirty", jsonl(issue("a-1", created_at="2026-02-02T03:04:05Z", updated_at=T))), ["@bundle", "show", "a-1", "--json"])
case("dbread_v0_dirty_show", stored("version_0_dirty", None), ["@bundle", "show", "a-1", "--json"])

# S39.8: `blocked_issues_cache` direct reads and incremental invalidation (`ready`, `blocked`, `update`, `close --suggest-next`).
case("dbread_waits_ready", stored("rich_waits", None), ["@bundle", "--json", "ready"])
case("dbread_waits_blocked", stored("rich_waits", None), ["@bundle", "--json", "blocked"])
case("dbread_waits_less_start", stored("rich_waits_less", None), ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])
case("dbread_waits_first_close_next", stored("rich_waits_first", None), ["@bundle", "close", "a-2", "--force", "--suggest-next", "--json"])
case("dbread_waits_more_close_next", stored("rich_waits_more", None), ["@bundle", "close", "a-3", "--force", "--suggest-next", "--json"])

# S39.9: DB-backed writes and exact 2-branch `auto_flush` (incremental in-place / ID-sorted / SyncConflict skip, full export, backup-only guard, missing JSONL, child_counters, sqlite_sequence, close_metadata).
case("dbread_dirty_update_json", stored("dirty", ONE), ["@bundle", "update", "a-1", "--title", "Done", "--json"])
case("dbread_dirty_update_text", stored("dirty", ONE), ["@bundle", "update", "a-1", "--title", "Done"])
case("dbread_dirty_delete_json", stored("dirty", ONE), ["@bundle", "delete", "a-1", "--json"])
case("dbread_newer_create_json", stored("newer", FILE), ["@bundle", "create", "Brand new", "--json"])
case("dbread_flush_needed_add", stored("flush_needed", None), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_no_file_add", _without("settled", "issues.jsonl"), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_numbered_child_create", stored("numbered", None), ["@bundle", "create", "Kid", "--parent", "a-3", "--json"])
case("dbread_sequence_add", stored("sequence", None), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_bypassed_odd_add", stored("bypassed_odd", None), ["@bundle", "comments", "add", "a-2", "hi", "--json"])
case("dbread_loose_older_backup_only", stored("loose_older", None), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dbread_lone_link_add", stored("lone", jsonl(issue("a-1"), issue("a-2"))), ["@bundle", "dep", "add", "a-1", "a-2", "--json"])
case("dbread_lived_dirty_reopen", stored("lived_dirty", None), ["@bundle", "reopen", "a-4", "--json"])
