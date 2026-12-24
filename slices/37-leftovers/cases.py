# S57: slice 37-leftovers (round 2) cases beside each answered leftover case:
# same input with --json, with --no-db, and with one thing changed.

LEFT_TWO = jsonl(issue("a-1"), issue("a-2"))

LEFT_GOOD_GI = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*",
    "*-fsqlite-ns-gate", "*-fsqlite-ns-use", "*.vacuum-wal-cert*",
    "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".write.lock", ".write-waiters.lock/", "*.lock", "last-touched",
    "*.tmp", ".br_history/", ".sync.lock", "sync_base.jsonl",
    "beads.base.jsonl", "beads.base.meta.json", "beads.left.jsonl",
    "beads.left.meta.json", "beads.right.jsonl", "beads.right.meta.json",
    "daemon.lock", "daemon.log", "daemon.pid", "bd.sock",
    "sync-state.json", "redirect", ".bv.lock",
]) + "\n"

LEFT_DOC_BASE = bundle(**{"issues.jsonl": ONE, ".gitignore": LEFT_GOOD_GI})
LEFT_DOC_CLEAN = stored("clean", ONE, **{
    ".gitignore": LEFT_GOOD_GI,
    "metadata.json": '{\n  "database": "beads.db",\n  "jsonl_export": "issues.jsonl"\n}\n',
})

# ---- 1. db_ready_link parity checks (DISC-022: real br rejects symlinked DB without --no-db)
case("left_db_ready_link_nodb", DATABASE_LINK, ["@bundle", "ready", "--no-db", "--json"])
case("left_db_ready_link_direct", DATABASE_LINK, ["@bundle", "--json", "ready"])

# ---- 2. Unwritable .beads/.sync.lock on mutating writes (DISC-022 / DISC-020)
case("left_lock_sync_v18_json", stored("version_18", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("left_lock_sync_v18_text", stored("version_18", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi"])
case("left_lock_sync_v18_nodb", stored("version_18", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("left_lock_sync_v18_update", stored("version_18", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "update", "a-1", "--title", "Updated", "--json"])
case("left_lock_sync_fresh_json", bundle(**{"issues.jsonl": ONE, ".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("left_lock_sync_fresh_nodb", bundle(**{"issues.jsonl": ONE, ".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("left_lock_sync_fresh_none", bundle(**{"issues.jsonl": ONE, ".sync.lock": "mode:000:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("left_lock_sync_fresh_dead", bundle(**{"issues.jsonl": ONE, ".sync.lock": "link:nope"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("left_lock_sync_clean_json", stored("clean", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("left_lock_sync_clean_close", stored("clean", ONE, **{".sync.lock": "mode:444:"}),
     ["@bundle", "close", "a-1", "--json"])
case("left_lock_sync_stale_refused", stored("clean", LEFT_TWO, **{".sync.lock": "mode:444:"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- 4. `br q` with wisp prefix (DISC-029)
LEFT_WISP_CFG = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: b-wisp\n"})
LEFT_WISP_EXISTING = bundle(**{
    "issues.jsonl": jsonl(issue("a-1"), issue("b-wisp-1")),
    "config.yaml": "issue_prefix: b-wisp\n",
})
case("left_q_wisp_json", LEFT_WISP_CFG, ["@bundle", "q", "Hi", "--json"])
case("left_q_wisp_text", LEFT_WISP_CFG, ["@bundle", "q", "Hi"])
case("left_q_wisp_nodb_json", LEFT_WISP_CFG, ["@bundle", "q", "Hi", "--no-db", "--json"])
case("left_q_wisp_nodb_text", LEFT_WISP_CFG, ["@bundle", "q", "Hi", "--no-db"])
case("left_q_wisp_noflush", LEFT_WISP_CFG, ["@bundle", "q", "Hi", "--no-auto-flush", "--json"])
case("left_q_wisp_quiet", LEFT_WISP_CFG, ["@bundle", "q", "Hi", "-q"])
case("left_q_wisp_labels", LEFT_WISP_CFG, ["@bundle", "q", "Quick", "note", "-l", "bug,p1", "-p", "1", "--json"])
case("left_q_wisp_existing_nodb", LEFT_WISP_EXISTING, ["@bundle", "q", "Hi", "--no-db", "--json"])

# ---- 5 & 6. `br init` with BEADS_DIR and symlinked .beads (DISC-061)
LEFT_INIT_ENV = json.dumps({".beads": "x", "sub/other/.keep": ""})
LEFT_INIT_ENV_EXIST = json.dumps({".beads": "x", "sub/other/.beads/.keep": ""})
LEFT_INIT_SYM = json.dumps({"real/.beads/.keep": "", ".beads": "link:real/.beads"})
LEFT_INIT_SYM_META = json.dumps({
    "real/.beads/metadata.json": "{}\n",
    "real/.beads/.gitignore": "# mine\n",
    ".beads": "link:real/.beads",
})
case("left_init_env_json", LEFT_INIT_ENV, ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--json"])
case("left_init_env_text", LEFT_INIT_ENV, ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init"])
case("left_init_env_nodb", LEFT_INIT_ENV, ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--no-db", "--json"])
case("left_init_env_tty", LEFT_INIT_ENV, ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "@tty", "init"])
case("left_init_env_tty_unknown", LEFT_INIT_ENV,
     ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "@tty", "@TERM=unknown", "init"])
case("left_init_env_toon", LEFT_INIT_ENV,
     ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "@BR_OUTPUT_FORMAT=toon", "init"])
case("left_init_env_prefix", LEFT_INIT_ENV,
     ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--prefix", "MyP", "--json"])
case("left_init_env_existing", LEFT_INIT_ENV_EXIST,
     ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--json"])
case("left_init_env_blank", json.dumps({".beads": "x", "sub/.keep": ""}),
     ["@bundle", "@in=sub", "@BEADS_DIR=   ", "init", "--json"])
case("left_init_env_missing_parent", json.dumps({"sub/.keep": ""}),
     ["@bundle", "@in=sub", "@BEADS_DIR=nope/.beads", "init", "--json"])
case("left_init_sym_json", LEFT_INIT_SYM, ["@bundle", "init", "--json"])
case("left_init_sym_text", LEFT_INIT_SYM, ["@bundle", "init"])
case("left_init_sym_nodb", LEFT_INIT_SYM, ["@bundle", "init", "--no-db", "--json"])
case("left_init_sym_tty", LEFT_INIT_SYM, ["@bundle", "@tty", "init"])
case("left_init_sym_force", LEFT_INIT_SYM_META, ["@bundle", "init", "--force", "--json"])
case("left_init_sym_dangle", json.dumps({".beads": "link:real/.beads"}), ["@bundle", "init", "--json"])
case("left_init_sym_file", json.dumps({"f": "x", ".beads": "link:f"}), ["@bundle", "init", "--json"])

# ---- 7. `br doctor` Rich terminal output (DISC-069)
case("left_doc_tty_default", LEFT_DOC_BASE, ["@bundle", "@tty", "doctor", "--no-db"])
case("left_doc_tty_xterm", LEFT_DOC_BASE, ["@bundle", "@tty", "@TERM=xterm-256color", "doctor", "--no-db"])
case("left_doc_tty_unknown", LEFT_DOC_BASE, ["@bundle", "@tty", "@TERM=unknown", "doctor", "--no-db"])
case("left_doc_tty_dumb", LEFT_DOC_BASE, ["@bundle", "@tty", "@TERM=dumb", "doctor", "--no-db"])
case("left_doc_tty_nocolor", LEFT_DOC_BASE, ["@bundle", "@tty", "doctor", "--no-db", "--no-color"])
case("left_doc_tty_json", LEFT_DOC_BASE, ["@bundle", "@tty", "doctor", "--no-db", "--json"])
case("left_doc_tty_quiet", LEFT_DOC_BASE, ["@bundle", "@tty", "doctor", "--no-db", "-q"])
case("left_doc_tty_quick", LEFT_DOC_BASE, ["@bundle", "@tty", "doctor", "--no-db", "--quick"])
case("left_doc_tty_nowork", json.dumps({".beads": "not-a-dir"}), ["@bundle", "@tty", "doctor"])
case("left_doc_tty_nowork_unknown", json.dumps({".beads": "not-a-dir"}),
     ["@bundle", "@tty", "@TERM=unknown", "doctor"])
case("left_doc_tty_clean", LEFT_DOC_CLEAN, ["@bundle", "@tty", "doctor"])
case("left_doc_tty_warn", bundle(**{"issues.jsonl": ONE}),
     ["@bundle", "@tty", "@RUST_LOG=debug", "doctor", "--no-db"])

# ---- 8. YAML 1.2 multiline scalars in `--agent-context @file.yaml` (DISC-057)
for _nm, _yml in (
    ("plain_json", "a: hello\n  world\n"),
    ("plain_blank", "a: hello\n\n  world\n"),
    ("plain_blank2", "a: hello\n\n\n  world\n"),
    ("plain_next", "a:\n  hello\n  world\nb: 2\n"),
    ("plain_cmt_end", "a: hello\n  world # trailing\n"),
    ("plain_cmt_mid", "a: hello # stops here\n  world\n"),
    ("plain_seq", "- hello\n  world\n- second\n"),
    ("dquote", 'a: "hello\n  world"\n'),
    ("dquote_esc", 'a: "hello\\\n  world"\n'),
    ("dquote_blank", 'a: "hello\n\n  world"\n'),
    ("squote", "a: 'hello\n  world'\n"),
    ("squote_esc", "a: 'it''s\n  fine'\n"),
    ("dquote_unclosed", 'a: "hello\n  world\n'),
):
    case("left_yaml_ml_" + _nm, bundle(**{"issues.jsonl": ONE, "a.yaml": _yml}),
         ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--json"])

case("left_yaml_ml_plain_text", bundle(**{"issues.jsonl": ONE, "a.yaml": "a: hello\n  world\n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml"])
case("left_yaml_ml_plain_nodb", bundle(**{"issues.jsonl": ONE, "a.yaml": "a: hello\n  world\n"}),
     ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--no-db", "--json"])
case("left_yaml_ml_create", bundle(**{"issues.jsonl": ONE, "a.yaml": "a: hello\n  world\n"}),
     ["@bundle", "create", "New", "--agent-context", "@.beads/a.yaml", "--json"])
