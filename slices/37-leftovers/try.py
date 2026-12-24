# Probes for slice 37-leftovers against br 0.7.6

# 1. db_ready_link: br ready WITHOUT --no-db (args[0] = "--json" bypasses oracle's WITHOUT_DATABASE)
LINK_DB = stored("clean", ONE, name="real.db", **{"beads.db": "link:real.db"})
case("p1_ready_nodb_off", LINK_DB, ["@bundle", "--json", "ready"])
case("p1_blocked_nodb_off", LINK_DB, ["@bundle", "--json", "blocked"])
case("p1_list_link", LINK_DB, ["@bundle", "list", "--json"])

# 2. add_db_version_18_lock_sync_read_write and lock_sync cousins
V18_SYNC_RO = bundle(**DATABASES["version_18"] | {".sync.lock": "mode:444:"})
case("p2_v18_sync_ro_add", V18_SYNC_RO, ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("p2_v18_sync_ro_nodb", V18_SYNC_RO, ["@bundle", "comments", "add", "a-1", "hi", "--json", "--no-db"])
CLEAN_SYNC_RO = stored("clean", ONE, **{".sync.lock": "mode:444:"})
case("p2_clean_sync_ro_add", CLEAN_SYNC_RO, ["@bundle", "comments", "add", "a-1", "hi", "--json"])
FRESH_SYNC_RO = bundle(**{"issues.jsonl": ONE, ".sync.lock": "mode:444:"})
case("p2_fresh_sync_ro_add", FRESH_SYNC_RO, ["@bundle", "comments", "add", "a-1", "hi", "--json"])
FRESH_SYNC_DIR = bundle(**{"issues.jsonl": ONE, ".sync.lock/": ""})
case("p2_fresh_sync_dir_add", FRESH_SYNC_DIR, ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# 3. tally_text_in_colors: rich Panel with unset TERM, xterm-256color, empty, long label
TAG = jsonl(issue("a-1", labels=["b", "a"]), issue("a-2", labels=["a"]), issue("a-3", labels=["Z", "a:b", "9_-"], status="closed"))
case("p3_tally_tty", TAG, ["@tty", "label", "list-all"])
case("p3_tally_tty_xterm", TAG, ["@tty", "@TERM=xterm-256color", "label", "list-all"])
case("p3_tally_tty_empty", ONE, ["@tty", "@TERM=xterm-256color", "label", "list-all"])
case("p3_tally_tty_long", jsonl(issue("a-1", labels=["a" * 30, "b" * 78])), ["@tty", "@TERM=xterm-256color", "label", "list-all"])

# 4. labelled_q_prefix_wisp: text, --no-db, -q, toon
WISP_CFG = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: b-wisp\n"})
case("p4_q_wisp_txt", WISP_CFG, ["@bundle", "q", "Hi"])
case("p4_q_wisp_nodb", WISP_CFG, ["@bundle", "q", "Hi", "--no-db", "--json"])
case("p4_q_wisp_noflush", WISP_CFG, ["@bundle", "q", "Hi", "--no-auto-flush", "--json"])

# 5 & 6. init BEADS_DIR, BEADS_CACHE_DIR, .beads symlink
case("p5_init_env_txt", json.dumps({".beads": "x", "sub/other/.keep": ""}), ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init"])
case("p5_init_env_miss_parent", json.dumps({"sub/.keep": ""}), ["@bundle", "@in=sub", "@BEADS_DIR=nope/.beads", "init", "--json"])
case("p5_init_cache_json", json.dumps({"sub/.keep": ""}), ["@bundle", "@in=sub", "@BEADS_CACHE_DIR=cache", "init", "--json"])
case("p6_init_sym_txt", json.dumps({"real/.beads/.keep": "", ".beads": "link:real/.beads"}), ["@bundle", "init"])
case("p6_init_sym_dangle", json.dumps({".beads": "link:real/.beads"}), ["@bundle", "init", "--json"])
case("p6_init_sym_file", json.dumps({"f": "x", ".beads": "link:f"}), ["@bundle", "init", "--json"])

# 7. examined_refuse_tty: doctor rich panel (TERM unset vs xterm-256color, healthy, no-workspace)
GOOD_GI = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".write.lock", ".write-waiters.lock/", "*.lock", "last-touched", "*.tmp", ".br_history/",
    ".sync.lock", "sync_base.jsonl", "beads.base.jsonl", "beads.base.meta.json",
    "beads.left.jsonl", "beads.left.meta.json", "beads.right.jsonl", "beads.right.meta.json",
    "daemon.lock", "daemon.log", "daemon.pid", "bd.sock", "sync-state.json", "redirect", ".bv.lock",
]) + "\n"
DOC_BASE = bundle(**{"issues.jsonl": ONE, ".gitignore": GOOD_GI})
case("p7_doc_tty_xterm", DOC_BASE, ["@bundle", "@tty", "@TERM=xterm-256color", "doctor", "--no-db"])
case("p7_doc_tty_nowork", json.dumps({".beads": "not-a-dir"}), ["@bundle", "@tty", "@TERM=xterm-256color", "doctor"])

# 8. edgenm_ctx_yaml_multiline: plain, blank line, comment, double/single quoted, seq
for nm, yml in (
    ("plain2", "a: hello\n  world\n"),
    ("plain_blank", "a: hello\n\n  world\n"),
    ("plain_blank2", "a: hello\n\n\n  world\n"),
    ("plain_cmt", "a: hello # c1\n  world\n"),
    ("plain_cmt2", "a: hello\n  world # c2\n"),
    ("plain_next", "a:\n  hello\n  world\n"),
    ("dquote", 'a: "hello\n  world"\n'),
    ("dquote_esc", 'a: "hello\\\n  world"\n'),
    ("squote", "a: 'hello\n  world'\n"),
    ("seq_plain", "- hello\n  world\n"),
):
    case("p8_yml_" + nm, bundle(**{"issues.jsonl": ONE, "a.yaml": yml}),
         ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--json"])
