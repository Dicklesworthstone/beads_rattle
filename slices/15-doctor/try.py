# Third exploratory probe: exact finding outputs in text and JSON
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

# Completely healthy --no-db with clean db (no ns sidecars) and complete .beads/.gitignore
HEALTHY_DB_NODB = json.dumps({
    ".beads/issues.jsonl": ONE,
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/.gitignore": GOOD_INNER,
    ".beads/beads.db": DATABASES["clean"]["beads.db"],
    ".beads/beads.db-wal": DATABASES["clean"]["beads.db-wal"],
    ".beads/beads.db-shm": DATABASES["clean"]["beads.db-shm"],
})
case("t3_healthy_nodb", HEALTHY_DB_NODB, ["@bundle", "doctor", "--no-db"])
case("t3_healthy_nodb_json", HEALTHY_DB_NODB, ["@bundle", "doctor", "--no-db", "--json"])

# Findings bundle 1: file & permission findings
FIND1 = bundle(
    root={
        ".gitignore": ".beads/\n",
        ".doctor/": "mode:555:",
        "Cargo.toml": '[package]\nname = "beads_rust"\nversion = "0.8.0"\n',
    },
    **{
        "issues.jsonl": "mode:666:" + ONE.replace("\n", "\r\n").rstrip("\r\n"),
        ".gitignore": "*.db\n",
        "config.yaml": "mode:644:issue_prefix: zz\napi_key: secret123\nid.prefix: foo\n",
        "metadata.json": '{"database":"missing.db","jsonl_export":"issues.jsonl"}',
        "beads.base.jsonl": "old:{\"id\":\"a-1\"}\n",
        "foo.left.jsonl": "<<<<<<< HEAD\n",
        "stale.tmp": "old:x",
        ".write.lock": "link:issues.jsonl",
        "routes.jsonl": '{"prefix":"x-","path":"other"}\n{"prefix":"","path":1}\n',
    }
)
case("t3_find1_text", FIND1, ["@bundle", "doctor", "--no-db"])
case("t3_find1_json", FIND1, ["@bundle", "doctor", "--no-db", "--json"])

# Findings bundle 2: BOM, duplicate IDs, dep graph (satisfied, dangling, stale_blocked, excluded), conflict markers
DEP_JSONL = jsonl(
    issue("a-1", status="closed", closed_at=T),
    issue("a-2", status="open", dependencies=[dep("a-2", "a-1")]),
    issue("a-3", status="blocked", dependencies=[dep("a-3", "a-1")]),
    issue("a-4", status="open", dependencies=[dep("a-4", "missing-9")]),
    issue("a-5", status="in_progress", dependencies=[dep("a-5", "a-1")]),
)
case("t3_dep_text", bundle(**{"issues.jsonl": DEP_JSONL, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db"])
case("t3_dep_json", bundle(**{"issues.jsonl": DEP_JSONL, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db", "--json"])

DUP_JSONL = jsonl(issue("a-1"), issue("a-1", title="DUP"))
case("t3_dup_text", bundle(**{"issues.jsonl": DUP_JSONL, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db"])
case("t3_bom_text", bundle(**{"issues.jsonl": "\ufeff" + ONE, ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db"])
case("t3_conflict_text", bundle(**{"issues.jsonl": "<<<<<<< HEAD\n" + ONE + "=======\n>>>>>>> main\n", ".gitignore": GOOD_INNER}), ["@bundle", "doctor", "--no-db"])

# Findings bundle 3: missing db with recovery artifacts, foreign debris, dangling sidecar, policy.yaml
FIND3 = bundle(
    **{
        "issues.jsonl": ONE,
        ".gitignore": GOOD_INNER,
        "policy.yaml": "bogus_key: true\n",
        "beads.db-shm": "x",
        ".br_recovery__beads.db.bak": "old:abc",
        "recovery_manual__x.txt": "hello",
        "beads.db.rebuild_1": "hi",
    }
)
case("t3_find3_text", FIND3, ["@bundle", "doctor"])
case("t3_find3_json", FIND3, ["@bundle", "doctor", "--json"])
