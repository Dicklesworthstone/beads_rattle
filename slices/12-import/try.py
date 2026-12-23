import json
def issue(id_, **extra):
    it = {"id": id_, "title": "T", "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z"}
    it.update(extra)
    return it
def j(*rows):
    return json.dumps({".beads/issues.jsonl": "".join(json.dumps(r) + "\n" for r in rows)})

# a-1 blocked by open a-2 + wisp -> triggers 2nd rebuild_blocked_cache in memory DB!
case("t_blocked_wisp", j(issue("a-1", dependencies=[{"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": "2026-01-02T03:04:05Z"}]), issue("a-2"), issue("a-wisp-3")), ["@bundle", "sync", "--import-only", "--no-db", "--json"])
# a-1 related to open a-2 + wisp -> NOT blocked!
case("t_related_wisp", j(issue("a-1", dependencies=[{"issue_id": "a-1", "depends_on_id": "a-2", "type": "related", "created_at": "2026-01-02T03:04:05Z"}]), issue("a-2"), issue("a-wisp-3")), ["@bundle", "sync", "--import-only", "--no-db", "--json"])
# a-1 blocked by closed a-2 + wisp -> NOT blocked!
case("t_closed_wisp", j(issue("a-1", dependencies=[{"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": "2026-01-02T03:04:05Z"}]), issue("a-2", status="closed", closed_at="2026-01-02T03:04:05Z"), issue("a-wisp-3")), ["@bundle", "sync", "--import-only", "--no-db", "--json"])
# a-1 blocked by open a-2 + wisp + --force -> replaces DB so fresh!
case("t_blocked_wisp_force", j(issue("a-1", dependencies=[{"issue_id": "a-1", "depends_on_id": "a-2", "type": "blocks", "created_at": "2026-01-02T03:04:05Z"}]), issue("a-2"), issue("a-wisp-3")), ["@bundle", "sync", "--import-only", "--no-db", "--force", "--json"])
