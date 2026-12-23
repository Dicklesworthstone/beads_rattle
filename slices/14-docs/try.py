# Step 2 probe part 4: valid RICH db for query list/run/save/delete!
import sqlite3, tempfile, os

def make_db(config_rows, text):
    db_bytes = BYTES[DATABASES["clean"]["beads.db"]]
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        f.write(db_bytes)
        p = f.name
    try:
        con = sqlite3.connect(p)
        con.execute("DELETE FROM issues")
        con.execute("DELETE FROM labels")
        con.execute("DELETE FROM dependencies")
        con.execute("DELETE FROM comments")
        con.execute("DELETE FROM dirty_issues")
        con.execute("DELETE FROM blocked_issues_cache")
        con.execute("DELETE FROM metadata WHERE key = 'jsonl_content_hash'")
        for k, v in config_rows.items():
            con.execute("INSERT OR REPLACE INTO config(key, value) VALUES (?, ?)", (k, v))
        con.commit()
        con.close()
        out = open(p, "rb").read()
    finally:
        os.unlink(p)
    return bundle(**{"issues.jsonl": text, "beads.db": "hex:" + out.hex()})

RICH = jsonl(
    issue("a-1", title="Bug alpha", issue_type="bug", priority=1, assignee="alice", labels=["fe", "urgent"], description="Desc Alpha", notes="Note 1", due_at="2026-09-01T00:00:00Z", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
    issue("a-1.1", title="Child ten-1", issue_type="task", priority=2, labels=["fe"], created_at="2026-01-02T00:00:00Z", updated_at="2026-01-02T00:00:00Z"),
    issue("a-1.10", title="Child ten-10", issue_type="task", priority=2, created_at="2026-01-02T00:00:01Z", updated_at="2026-01-02T00:00:01Z"),
    issue("a-2", title="Beta feat", issue_type="feature", priority=0, status="deferred", defer_until="2027-01-01T00:00:00Z", labels=["be"], description="Desc Beta", created_at="2026-01-03T00:00:00Z", updated_at="2026-01-03T00:00:00Z"),
    issue("a-3", title="Closed item", issue_type="chore", priority=3, status="closed", closed_at="2026-01-05T00:00:00Z", created_at="2026-01-04T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
)
SQ_EMPTY_DESC = json.dumps({"name": "other_name", "description": "", "created_at": "2026-01-02T03:04:05Z", "filters": {"extra_ignored": 1, "limit": None}})
SQ_BUGS = json.dumps({"name": "bugs", "description": "Open bugs", "created_at": "2026-01-02T03:04:05Z", "filters": {"status": ["open"], "type_": ["bug"]}})
SQ_ALL = json.dumps({"name": "all", "created_at": "2026-01-02T03:04:05Z", "filters": {"all": True}})
SQ_OVERDUE = json.dumps({"name": "od", "created_at": "2026-01-02T03:04:05Z", "filters": {"overdue": True}})
DB = make_db({
    "saved_query:empty_desc": SQ_EMPTY_DESC,
    "saved_query:bugs": SQ_BUGS,
    "saved_query:all": SQ_ALL,
    "saved_query:od": SQ_OVERDUE,
    "saved_query:": json.dumps({"name": "", "created_at": "2026-01-02T03:04:05Z", "filters": {}}),
    "saved_query:bad_prio": json.dumps({"name": "bp", "created_at": "2026-01-02T03:04:05Z", "filters": {"priority_min": 300}}),
}, RICH)

# 1. query save/delete lock files
case("p4_qsave_ok", DB, ["@bundle", "query", "save", "newq", "--status", "open", "--json"])
case("p4_qsave_exists", DB, ["@bundle", "query", "save", "bugs", "--json"])
case("p4_qsave_badname", DB, ["@bundle", "query", "save", "a:b", "--json"])
case("p4_qsave_nodb", DB, ["@bundle", "query", "save", "newq", "--no-db", "--json"])
case("p4_qdel_ok", DB, ["@bundle", "query", "delete", "bugs", "--json"])
case("p4_qdel_missing", DB, ["@bundle", "query", "delete", "nope", "--json"])
case("p4_qdel_nodb", DB, ["@bundle", "query", "delete", "bugs", "--no-db", "--json"])
case("p4_qsave_nodb_clean", ONE, ["query", "save", "newq", "--no-db", "--json"])
case("p4_qdel_nodb_clean", ONE, ["query", "delete", "bugs", "--no-db", "--json"])

# 2. query list edge cases
case("p4_qlist_text", DB, ["@bundle", "query", "list"])
case("p4_qlist_json", DB, ["@bundle", "query", "list", "--json"])

# 3. query run edge cases
case("p4_qrun_bugs_json", DB, ["@bundle", "query", "run", "bugs", "--json"])
case("p4_qrun_bugs_text", DB, ["@bundle", "query", "run", "bugs"])
case("p4_qrun_bugs_long", DB, ["@bundle", "query", "run", "bugs", "--long"])
case("p4_qrun_bugs_pretty", DB, ["@bundle", "query", "run", "bugs", "--pretty"])
case("p4_qrun_bugs_pretty_long", DB, ["@bundle", "query", "run", "bugs", "--pretty", "--long"])
case("p4_qrun_all_tree", DB, ["@bundle", "query", "run", "all", "--tree"])
case("p4_qrun_all_csv", DB, ["@bundle", "query", "run", "all", "--format", "csv"])
case("p4_qrun_all_csv_fields", DB, ["@bundle", "query", "run", "all", "--format", "csv", "--fields", "id,title,bogus,priority"])
case("p4_qrun_all_json_fields", DB, ["@bundle", "query", "run", "all", "--json", "--fields", "id,title,dependency_count"])
case("p4_qrun_all_toon", DB, ["@bundle", "query", "run", "all", "--format", "toon"])
case("p4_qrun_od_json", DB, ["@bundle", "query", "run", "od", "--json"])
case("p4_qrun_sort_title", DB, ["@bundle", "query", "run", "all", "--sort", "title", "--json"])
case("p4_qrun_sort_title_rev", DB, ["@bundle", "query", "run", "all", "--sort", "title", "--reverse", "--json"])
case("p4_qrun_offset", DB, ["@bundle", "query", "run", "all", "--offset", "1", "--limit", "2", "--json"])
case("p4_qrun_prio_range", DB, ["@bundle", "query", "run", "all", "--priority", "P0-P1", "--json"])
case("p4_qrun_prio_minmax", DB, ["@bundle", "query", "run", "all", "--priority-min", "1", "--priority-max", "2", "--json"])
case("p4_qrun_contains", DB, ["@bundle", "query", "run", "all", "--title-contains", "bug", "--desc-contains", "ALPHA", "--notes-contains", "note", "--json"])
case("p4_qrun_unassigned", DB, ["@bundle", "query", "run", "all", "--unassigned", "--json"])
case("p4_qrun_assignee", DB, ["@bundle", "query", "run", "all", "--assignee", "alice", "--json"])
case("p4_qrun_exclude", DB, ["@bundle", "query", "run", "all", "--exclude-label", "fe", "--json"])
case("p4_qrun_label_any", DB, ["@bundle", "query", "run", "all", "--label-any", "be", "--label-any", "urgent", "--json"])
case("p4_qrun_id", DB, ["@bundle", "query", "run", "all", "--id", "a-1", "--id", "a-3", "--json"])
case("p4_qrun_deferred", DB, ["@bundle", "query", "run", "empty_desc", "--deferred", "--json"])
case("p4_qrun_non_deferred", DB, ["@bundle", "query", "run", "empty_desc", "--json"])
case("p4_qrun_both_assign", DB, ["@bundle", "query", "run", "all", "--assignee", "alice", "--unassigned", "--json"])
case("p4_qrun_empty_q", DB, ["@bundle", "query", "run", "", "--json"])
case("p4_qrun_bad_prio", DB, ["@bundle", "query", "run", "bad_prio", "--json"])
