# S100: Adversarial review of TOON and output formats across every command (slices 16, 18, 19, 31).
import sqlite3 as _rt_sqlite3
import tempfile as _rt_tempfile
import zlib as _rt_zlib


def _rt_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle starting from stored database `base_kind`, running SQL `orders` on beads.db."""
    files = {}
    with _rt_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _rt_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _rt_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


def _rt_hist_meta(path="issues.jsonl", kind="relative", protected=False, raw=None):
    obj = {"target": {"kind": kind, "path": path}, "protected": protected}
    if raw is not None:
        obj["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    return json.dumps(obj)


# ---- Fixtures

# Hard-string edge cases: colons, commas, leading/trailing ASCII + Unicode whitespace, numeric-like,
# leading-zero prefixes (007abc, -007abc), booleans/null, empty strings, brackets/braces, quotes/backslashes,
# control chars (\n, \r, \t, \x07, \x1b, \x7f, \u0085, \u009b), Unicode/CJK/emoji.
_RT_STRINGS = jsonl(
    issue("a-1", title="a:b", description="a,b", notes="", design=" lead", acceptance_criteria="trail ",
          labels=["true", "false", "null", "007abc", "-007abc", "00", "0", "-0", "1e5", "-dash", "a:b", "0x10"]),
    issue("a-2", title="007abc", description="-007abc", notes="true", design="null", acceptance_criteria="false",
          assignee="\u00a0nbsp", owner="wide\u3000", external_ref="1E-5"),
    issue("a-3", title="line1\nline2\ttab", description="cr\rhere\x07bell\x1b[31m\x7f\u0085\u009b",
          notes='say "hi" \\ there', design="-", acceptance_criteria="-1",
          comments=[comment("a-3", author="007abc", text="c:1,2\nc\r\t\x1b\u0085\u009b")]),
    issue("a-4", title="[x]{y}", description='q"u b\\s é日本語😀', notes="1.5", design="1.",
          acceptance_criteria=".5", assignee="+1", owner="0x10"),
)

# Uniform objects (same fields, no labels) vs non-uniform objects (optional fields only on some rows)
_RT_UNIFORM = jsonl(
    issue("a-1", title="007abc"),
    issue("a-2", title="plain"),
)
_RT_NONUNIFORM = jsonl(
    issue("a-1", title="Alpha: one", description="has desc", assignee="alice", labels=["l1", "007abc"],
          estimated_minutes=15, external_ref="EXT-1"),
    issue("a-2", title="Beta"),
    issue("a-3", title="Gamma, three", notes="only notes", pinned=True, due_at="2026-09-01T00:00:00Z",
          dependencies=[dep("a-3", "a-1")], comments=[comment("a-3", text="note: ok")]),
)

# Rich relational fixture: deps, parent-child rollups with odd custom statuses (key folding & key quoting), comments, labels
_RT_RELATIONAL = jsonl(
    issue("a-0", title="Root: epic", issue_type="epic", labels=["epic", "a:b"]),
    issue("a-1", title="Child: 007abc", description="d1\nd2", labels=["007abc", "true"],
          dependencies=[dep("a-1", "a-0", kind="parent-child"), dep("a-1", "a-2", kind="blocks")],
          comments=[comment("a-1", id=1, author="a:b", text="hello, world\nsecond")]),
    issue("a-2", title="Blocker", status="open", priority=1, assignee="bob",
          dependencies=[dep("a-2", "a-0", kind="parent-child")]),
    issue("a-3", title="Custom dot", status="a.b", dependencies=[dep("a-3", "a-0", kind="parent-child")]),
    issue("a-4", title="Custom dash", status="in-review", dependencies=[dep("a-4", "a-0", kind="parent-child")]),
    issue("a-5", title="Custom digit", status="1st", dependencies=[dep("a-5", "a-0", kind="parent-child")]),
    issue("a-6", title="Closed: item", status="closed", issue_type="bug", closed_at=T, close_reason="done: 007abc",
          dependencies=[dep("a-6", "a-0", kind="parent-child")]),
)

_RT_CYCLES = jsonl(
    issue("a-1", title="Cyc: 1", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="007abc", dependencies=[dep("a-2", "a-1")]),
)

_RT_EMPTY = ""
_RT_CLOSED_ONLY = jsonl(issue("a-1", title="Done: 007abc", issue_type="bug", status="closed", closed_at=T))
_RT_DEFERRED = jsonl(issue("a-1", title="Later: 007abc", status="deferred", defer_until="2026-10-01T00:00:00Z"))
_RT_EPIC_ELIG = jsonl(
    issue("e-1", title="Epic: 007abc", issue_type="epic"),
    issue("c-1", title="Done child", status="closed", closed_at=T, dependencies=[dep("c-1", "e-1", "parent-child")]),
)
_RT_EPIC_NONE = jsonl(
    issue("e-1", title="Open epic", issue_type="epic"),
    issue("c-1", title="Open child", dependencies=[dep("c-1", "e-1", "parent-child")]),
)
_RT_GATE_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_RT_CAP_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)
_RT_CAP_SOFT_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        soft: 1\n"
)
_RT_CAP_ACTIVE_DB = _rt_with_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'reason: 007abc', 'alice', '2026-09-21 10:00:00', '2026-09-21T20:00:00+00:00')",
], text=ONE, **{"policy.yaml": _RT_CAP_POLICY})

_RT_QUERY_DB = _rt_with_sql("clean", [
    "insert into config (key, value) values ('saved_query:bugs', "
    "'{\"name\":\"bugs\",\"description\":\"desc: 007abc\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{\"all\":true}}')",
    "insert into config (key, value) values ('saved_query:plain', "
    "'{\"name\":\"plain\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{}}')",
], text=_RT_NONUNIFORM)

_RT_QUERY_SINGLE_DB = _rt_with_sql("clean", [
    "insert into config (key, value) values ('saved_query:mine', "
    "'{\"name\":\"mine\",\"created_at\":\"2026-09-21T14:13:20Z\",\"filters\":{}}')",
], text=ONE)

_RT_HIST_BUNDLE = bundle(**{
    "issues.jsonl": "line1\nline2\n",
    ".br_history__issues.20260920_100000.jsonl": "old1\n",
    ".br_history__issues.20260920_100000.jsonl.meta.json": _rt_hist_meta("issues.jsonl", protected=False, raw=b"old1\n"),
    ".br_history__issues.20260919_080000.jsonl": "old2\n",
    ".br_history__issues.20260919_080000.jsonl.meta.json": _rt_hist_meta("issues.jsonl", protected=True, raw=b"old2\n"),
})
_RT_NO_TRACKER = json.dumps({".beads": "x", "sub/.keep": ""})
_RT_MD_BUNDLE = bundle(**{
    "issues.jsonl": ONE,
    "tasks.md": "## Task: 007abc\n\nBody with, comma\n\n### Labels\n- 007abc\n- true\n\n## Second\n",
})
_RT_DEP_IMP_BUNDLE = stored("imported_two", None, **{"edges.jsonl": '{"issue_id":"a-1","depends_on_id":"a-2","type":"blocks"}\n'})
_RT_COORD_AGENTS = '[{"name":"007abc","task_description":"work: a,b","last_active_ts":"2026-09-21T14:10:00Z","contact_policy":"auto"}]'
_RT_COORD_RES = '[{"holder":"007abc","path_pattern":"src/*.rs","exclusive":true,"expires_ts":"2026-09-21T15:00:00Z"}]'
_RT_MERGE_BASE = jsonl(issue(
    "a-1", title="A-1", status="open", priority=2, issue_type="task",
    source_repo=".", compaction_level=0, original_size=0, updated_at=T,
))
_RT_MERGE_BUNDLE = stored(
    "clean",
    jsonl(issue(
        "a-1", title="ExtOnly", status="open", priority=2, issue_type="task",
        source_repo=".", compaction_level=0, original_size=0, updated_at="2026-03-01T00:00:00Z",
    )),
    **{"beads.base.jsonl": _RT_MERGE_BASE},
)
_RT_AUDIT_EVENT_STDIN = '{"id":"int-rev-1","kind":"llm_call","actor":"007abc","model":"m:1","prompt":"hi, there\\nline2"}'
_RT_AUDIT_COORD_STDIN = '{"claims":[]}'


# =====================================================================
# 1. TOON ENCODING: QUOTING, ESCAPING, SANITIZATION, NON-UNIFORM, NESTING, STREAMED vs TRU
# =====================================================================
case("revtoon_enc_strings_list", _RT_STRINGS, ["list", "--format", "toon"])
case("revtoon_enc_strings_list_stats", _RT_STRINGS, ["list", "--format", "toon", "--stats"])
case("revtoon_enc_strings_list_nodb", _RT_STRINGS, ["list", "--no-db", "--format", "toon"])
case("revtoon_enc_strings_list_fields", _RT_STRINGS, ["list", "--format", "toon", "--fields", "id,title,labels"])
case("revtoon_enc_strings_ready", _RT_STRINGS, ["ready", "--format", "toon"])
case("revtoon_enc_strings_show", _RT_STRINGS, ["show", "a-1", "a-2", "a-3", "a-4", "--format", "toon"])
case("revtoon_enc_strings_search", _RT_STRINGS, ["search", "a", "--format", "toon"])
case("revtoon_enc_strings_comments", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-3"])
case("revtoon_enc_strings_label_all", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "label", "list-all"])
case("revtoon_enc_strings_label_list", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "a-1"])

# Uniform vs non-uniform arrays of objects + streamed list vs tru (--stats forces tru!)
case("revtoon_enc_uniform_list", _RT_UNIFORM, ["list", "--format", "toon"])
case("revtoon_enc_uniform_list_stats", _RT_UNIFORM, ["list", "--format", "toon", "--stats"])
case("revtoon_enc_uniform_ready", _RT_UNIFORM, ["ready", "--format", "toon"])
case("revtoon_enc_uniform_show", _RT_UNIFORM, ["show", "a-1", "a-2", "--format", "toon"])
case("revtoon_enc_uniform_search", _RT_UNIFORM, ["search", "a", "--format", "toon"])
case("revtoon_enc_nonuniform_list", _RT_NONUNIFORM, ["list", "--format", "toon"])
case("revtoon_enc_nonuniform_list_stats", _RT_NONUNIFORM, ["list", "--format", "toon", "--stats"])
case("revtoon_enc_nonuniform_list_nodb", _RT_NONUNIFORM, ["list", "--no-db", "--format", "toon"])
case("revtoon_enc_nonuniform_ready", _RT_NONUNIFORM, ["ready", "--format", "toon"])
case("revtoon_enc_nonuniform_show", _RT_NONUNIFORM, ["show", "a-1", "a-2", "a-3", "--format", "toon"])
case("revtoon_enc_nonuniform_search", _RT_NONUNIFORM, ["search", "a", "--format", "toon"])

# Relational nested objects, key folding, custom rollup status keys, deps/comments/labels
case("revtoon_enc_rel_show_root", _RT_RELATIONAL, ["show", "a-0", "--format", "toon"])
case("revtoon_enc_rel_show_child", _RT_RELATIONAL, ["show", "a-1", "--format", "toon"])
case("revtoon_enc_rel_list_all", _RT_RELATIONAL, ["list", "--all", "--format", "toon"])
case("revtoon_enc_rel_list_nodb_all", _RT_RELATIONAL, ["list", "--no-db", "--all", "--format", "toon"])
case("revtoon_enc_rel_blocked", _RT_RELATIONAL, ["blocked", "--detailed", "--format", "toon"])
case("revtoon_enc_rel_dep_list", _RT_RELATIONAL, ["dep", "list", "a-1", "--direction", "both", "--format", "toon"])
case("revtoon_enc_rel_dep_tree", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-0", "--direction", "both"])
case("revtoon_enc_rel_graph_one", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-0"])
case("revtoon_enc_rel_graph_all", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all"])
case("revtoon_enc_rel_stats_full", _RT_RELATIONAL, ["stats", "--no-activity", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--format", "toon"])

# Empty results in TOON across commands
case("revtoon_empty_list", _RT_EMPTY, ["list", "--format", "toon"])
case("revtoon_empty_list_stats", _RT_EMPTY, ["list", "--format", "toon", "--stats"])
case("revtoon_empty_ready", _RT_EMPTY, ["ready", "--format", "toon"])
case("revtoon_empty_blocked", _RT_EMPTY, ["blocked", "--format", "toon"])
case("revtoon_empty_search", _RT_EMPTY, ["search", "nope", "--format", "toon"])
case("revtoon_empty_comments", ONE, ["@BR_OUTPUT_FORMAT=toon", "comments", "a-1"])
case("revtoon_empty_dep_list", ONE, ["dep", "list", "a-1", "--format", "toon"])
case("revtoon_empty_dep_cycles", ONE, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles"])
case("revtoon_empty_graph_all", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all"])
case("revtoon_empty_stats", _RT_EMPTY, ["stats", "--no-activity", "--format", "toon"])
case("revtoon_empty_count", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "count"])
case("revtoon_empty_count_by", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "count", "--by", "status"])
case("revtoon_empty_stale", ONE, ["@BR_OUTPUT_FORMAT=toon", "stale"])
case("revtoon_empty_lint", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "lint"])
case("revtoon_empty_orphans", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "orphans"])
case("revtoon_empty_changelog", ONE, ["@BR_OUTPUT_FORMAT=toon", "changelog"])
case("revtoon_empty_label_list", ONE, ["@BR_OUTPUT_FORMAT=toon", "label", "list", "a-1"])
case("revtoon_empty_label_all", _RT_EMPTY, ["@BR_OUTPUT_FORMAT=toon", "label", "list-all"])
case("revtoon_empty_epic_status", ONE, ["@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("revtoon_empty_scheduler", _RT_EMPTY, ["scheduler", "--format", "toon"])
case("revtoon_empty_query_list", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "list"])
case("revtoon_empty_cap_ex", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions"])
case("revtoon_empty_hist_list", ONE, ["@BR_OUTPUT_FORMAT=toon", "history", "list"])


# =====================================================================
# 2. FORMAT PRECEDENCE, THE 4 SELECTORS (--format toon, --toon, BR_OUTPUT_FORMAT, TOON_DEFAULT_FORMAT),
#    BOGUS VALUES, -q, --json, --robot, UNICODE WHITESPACE IN ENV, @tty
# =====================================================================
# `--toon` is NOT a real br CLI flag (clap exit 2)
case("revtoon_flag_toon_list", ONE, ["list", "--toon"])
case("revtoon_flag_toon_ready", ONE, ["ready", "--toon"])
case("revtoon_flag_toon_show", ONE, ["show", "a-1", "--toon"])
case("revtoon_flag_toon_global", ONE, ["--toon", "list"])
case("revtoon_flag_toon_create", ONE, ["create", "Hi", "--toon"])

# `--format` with wrong values (clap exit 2 on commands with ValueEnum)
case("revtoon_fmt_bad_list", ONE, ["list", "--format", "yaml"])
case("revtoon_fmt_bad_ready", ONE, ["ready", "--format", "csv"])
case("revtoon_fmt_bad_blocked", ONE, ["blocked", "--format", "xml"])
case("revtoon_fmt_bad_show", ONE, ["show", "a-1", "--format", "csv"])
case("revtoon_fmt_bad_search", ONE, ["search", "a", "--format", "bogus"])
case("revtoon_fmt_bad_stats", ONE, ["stats", "--no-activity", "--format", "csv"])
case("revtoon_fmt_bad_dep_list", ONE, ["dep", "list", "a-1", "--format", "bogus"])
case("revtoon_fmt_bad_caps", ONE, ["capabilities", "--format", "bogus"])
case("revtoon_fmt_bad_schema", ONE, ["schema", "--format", "csv"])
case("revtoon_fmt_bad_rdoc", ONE, ["robot-docs", "guide", "--format", "bogus"])
case("revtoon_fmt_bad_coord", ONE, ["coordination", "status", "--format", "bogus"])
case("revtoon_fmt_bad_sched", ONE, ["scheduler", "--format", "bogus"])
case("revtoon_fmt_bad_cfg_schema", ONE, ["config", "schema", "--format", "bogus"])
case("revtoon_fmt_bad_qrun", _RT_QUERY_DB, ["@bundle", "query", "run", "bugs", "--format", "bogus"])
# Commands whose `--format` is NOT OutputFormat (or absent)
case("revtoon_fmt_toon_deptree", _RT_RELATIONAL, ["dep", "tree", "a-0", "--format", "toon"])
case("revtoon_fmt_toon_comments", ONE, ["comments", "a-1", "--format", "toon"])
case("revtoon_fmt_toon_cycles", ONE, ["dep", "cycles", "--format", "toon"])

# Precedence: --json / --robot over --format toon & env; --format over env; BR_OUTPUT_FORMAT over TOON_DEFAULT_FORMAT; bogus BR falls back
case("revtoon_prec_list_json_over_fmt", ONE, ["list", "--json", "--format", "toon"])
case("revtoon_prec_ready_robot_over_fmt", ONE, ["ready", "--robot", "--format", "toon"])
case("revtoon_prec_blocked_envjson_over_fmt", ONE, ["@BR_OUTPUT_FORMAT=json", "blocked", "--format", "toon"])
case("revtoon_prec_list_envjson_q_fmt_toon", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "-q", "--format", "toon"])
case("revtoon_prec_list_envtoon_fmt_text", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "text"])
case("revtoon_prec_list_envtoon_fmt_csv", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "csv"])
case("revtoon_prec_list_envtoon_fmt_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "json"])
case("revtoon_prec_br_over_toondef", ONE, ["@BR_OUTPUT_FORMAT=json", "@TOON_DEFAULT_FORMAT=toon", "list"])
case("revtoon_prec_br_text_over_toondef", ONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "list"])
case("revtoon_prec_br_bogus_fallback_toondef", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon", "list"])
case("revtoon_prec_br_empty_fallback_toondef", ONE, ["@BR_OUTPUT_FORMAT=", "@TOON_DEFAULT_FORMAT=toon", "list"])
case("revtoon_prec_both_bogus", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=nope", "list"])
case("revtoon_prec_env_csv_on_basic_ready", ONE, ["@BR_OUTPUT_FORMAT=csv", "ready"])
case("revtoon_prec_env_csv_on_list", ONE, ["@BR_OUTPUT_FORMAT=csv", "list"])
case("revtoon_prec_env_plain_on_list", ONE, ["@BR_OUTPUT_FORMAT=plain", "list"])

# `-q` interactions: `-q` beats env toon/json, while explicit `--format toon` beats `-q`
case("revtoon_q_list_fmt_toon", ONE, ["list", "-q", "--format", "toon"])
case("revtoon_q_list_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "-q"])
case("revtoon_q_ready_fmt_toon", ONE, ["ready", "-q", "--format", "toon"])
case("revtoon_q_ready_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "ready", "-q"])
case("revtoon_q_show_fmt_toon", ONE, ["show", "a-1", "-q", "--format", "toon"])
case("revtoon_q_show_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "show", "a-1", "-q"])
case("revtoon_q_search_fmt_toon", ONE, ["search", "a", "-q", "--format", "toon"])
case("revtoon_q_stats_fmt_toon", ONE, ["stats", "--no-activity", "-q", "--format", "toon"])
case("revtoon_q_stats_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats", "--no-activity", "-q"])
case("revtoon_q_deplist_fmt_toon", _RT_RELATIONAL, ["dep", "list", "a-1", "-q", "--format", "toon"])
case("revtoon_q_deplist_env_toon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "dep", "list", "a-1", "-q"])
case("revtoon_q_caps_fmt_toon", ONE, ["capabilities", "--command", "list", "-q", "--format", "toon"])
case("revtoon_q_caps_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "capabilities", "--command", "list", "-q"])
case("revtoon_q_schema_fmt_toon", ONE, ["schema", "issue", "-q", "--format", "toon"])
case("revtoon_q_rdoc_fmt_toon", ONE, ["robot-docs", "guide", "-q", "--format", "toon"])
case("revtoon_q_sched_fmt_toon", ONE, ["scheduler", "-q", "--format", "toon"])
case("revtoon_q_coord_fmt_toon", ONE, ["coordination", "status", "-q", "--format", "toon"])
case("revtoon_q_qrun_fmt_toon", _RT_QUERY_DB, ["@bundle", "query", "run", "bugs", "-q", "--format", "toon"])
case("revtoon_q_qrun_env_toon", _RT_QUERY_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "run", "bugs", "-q"])

# Unicode-padded env vars (NBSP `\u00a0` trimmed by Rust str::trim, NOT ASCII-only trimmed!)
case("revtoon_uenv_list_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0toon\u00a0", "list"])
case("revtoon_uenv_where_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0toon", "where"])
case("revtoon_uenv_version_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0TOON\u00a0", "version"])
case("revtoon_uenv_caps_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0toon", "capabilities", "--command", "list"])
case("revtoon_uenv_schema_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0toon", "schema", "issue"])
case("revtoon_uenv_rdoc_nbsp_toon", ONE, ["@BR_OUTPUT_FORMAT=\u00a0toon", "robot-docs", "guide"])
case("revtoon_uenv_doctor_nbsp_json", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=\u00a0json", "doctor"])
case("revtoon_uenv_sync_nbsp_json", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=\u00a0json", "sync", "--status"])

# `@tty` with env `text` / `plain` / `csv` / `toon` across commands that check TTY rich mode
case("revtoon_tty_where_text", ONE, ["@tty", "@BR_OUTPUT_FORMAT=text", "where"])
case("revtoon_tty_where_plain", ONE, ["@tty", "@BR_OUTPUT_FORMAT=plain", "where"])
case("revtoon_tty_where_csv", ONE, ["@tty", "@BR_OUTPUT_FORMAT=csv", "where"])
case("revtoon_tty_ver_text", ONE, ["@tty", "@BR_OUTPUT_FORMAT=text", "version"])
case("revtoon_tty_info_thanks_text", ONE, ["@tty", "@BR_OUTPUT_FORMAT=text", "info", "--thanks"])
case("revtoon_tty_cfg_list_text", ONE, ["@tty", "@BR_OUTPUT_FORMAT=text", "config", "list"])
case("revtoon_tty_sync_status_toon", stored("clean", ONE), ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "sync", "--status"])
case("revtoon_tty_sync_flush_toon", stored("dirty", ONE), ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "sync", "--flush-only"])
case("revtoon_tty_sync_import_toon", stored("clean", _RT_UNIFORM), ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "sync", "--import-only"])
case("revtoon_tty_doctor_toon", stored("clean", ONE), ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "doctor"])
case("revtoon_tty_doctor_text", stored("clean", ONE), ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=text", "doctor"])


# =====================================================================
# 3. EVERY READ COMMAND IN TOON (ALL 4 WAYS / ENV + STATS + SPECIAL MODES)
# =====================================================================
case("revtoon_cmd_ready_toondef", _RT_NONUNIFORM, ["@TOON_DEFAULT_FORMAT=toon", "ready"])
case("revtoon_cmd_ready_brief_toon", _RT_NONUNIFORM, ["ready", "--brief", "--format", "toon", "--stats"])
case("revtoon_cmd_blocked_toondef", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "blocked", "--stats"])
case("revtoon_cmd_show_toondef", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "show", "a-1", "--stats"])
case("revtoon_cmd_show_last_touched_toon", bundle(**{"issues.jsonl": ONE, "last-touched": "a-1\n"}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "show"])
case("revtoon_cmd_search_toondef", _RT_NONUNIFORM, ["@TOON_DEFAULT_FORMAT=toon", "search", "Alpha", "--stats"])
case("revtoon_cmd_search_fields_toon", _RT_NONUNIFORM, ["search", "a", "--format", "toon", "--fields", "id,title", "--stats"])
case("revtoon_cmd_comments_toondef", _RT_STRINGS, ["@TOON_DEFAULT_FORMAT=toon", "comments", "a-3"])
case("revtoon_cmd_deplist_toondef", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "dep", "list", "a-1", "--stats"])
case("revtoon_cmd_deptree_mermaid_envtoon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "dep", "tree", "a-0", "--format", "mermaid"])
case("revtoon_cmd_deptree_toondef", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "dep", "tree", "a-0"])
case("revtoon_cmd_depcycles_found_toon", _RT_CYCLES, ["@BR_OUTPUT_FORMAT=toon", "dep", "cycles"])
case("revtoon_cmd_depcycles_found_toondef", _RT_CYCLES, ["@TOON_DEFAULT_FORMAT=toon", "dep", "cycles"])
case("revtoon_cmd_graph_dot_envtoon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-0", "--dot"])
case("revtoon_cmd_graph_all_dot_envtoon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "graph", "--all", "--dot"])
case("revtoon_cmd_graph_compact_envtoon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "graph", "a-0", "--compact"])
case("revtoon_cmd_stats_toondef", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "stats", "--no-activity", "--stats"])
case("revtoon_cmd_status_alias_toon", _RT_RELATIONAL, ["status", "--no-activity", "--format", "toon"])
case("revtoon_cmd_count_plain_toon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "count"])
case("revtoon_cmd_count_by_label_toon", _RT_STRINGS, ["@TOON_DEFAULT_FORMAT=toon", "count", "--by", "label"])
case("revtoon_cmd_count_by_assignee_toon", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "count", "--by", "assignee"])
case("revtoon_cmd_stale_toon", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "stale", "--days", "1"])
case("revtoon_cmd_lint_findings_toon", _RT_STRINGS, ["@BR_OUTPUT_FORMAT=toon", "lint"])
case("revtoon_cmd_changelog_toon", _RT_CLOSED_ONLY, ["@BR_OUTPUT_FORMAT=toon", "changelog"])
case("revtoon_cmd_changelog_robot_envtoon", _RT_CLOSED_ONLY, ["@BR_OUTPUT_FORMAT=toon", "changelog", "--robot"])
case("revtoon_cmd_orphans_robot_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--robot"])
case("revtoon_cmd_vcs_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("revtoon_cmd_vcs_robot_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--robot"])
case("revtoon_cmd_epic_status_toon", _RT_EPIC_ELIG, ["@BR_OUTPUT_FORMAT=toon", "epic", "status"])
case("revtoon_cmd_gate_list_toon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1"])
case("revtoon_cmd_gate_list_robot_envtoon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "list", "a-1", "--robot"])
case("revtoon_cmd_coord_fmt_toon", bundle(root={"a.json": _RT_COORD_AGENTS, "r.json": _RT_COORD_RES}, **{"issues.jsonl": _RT_STRINGS}),
     ["@bundle", "coordination", "status", "--agents", "a.json", "--reservations", "r.json", "--format", "toon", "--stats"])
case("revtoon_cmd_coord_env_toon", bundle(root={"a.json": _RT_COORD_AGENTS, "r.json": _RT_COORD_RES}, **{"issues.jsonl": _RT_STRINGS}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "coordination", "status", "--agents", "a.json", "--reservations", "r.json"])
case("revtoon_cmd_coord_robot_over_fmt", ONE, ["coordination", "status", "--robot", "--format", "toon"])
case("revtoon_cmd_cap_ex_toon", _RT_CAP_ACTIVE_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions"])
case("revtoon_cmd_cap_ex_robot_envtoon", _RT_CAP_ACTIVE_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions", "--robot"])
case("revtoon_cmd_sched_fmt_toon", _RT_RELATIONAL, ["scheduler", "--format", "toon", "--stats"])
case("revtoon_cmd_sched_env_toon", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "scheduler"])
case("revtoon_cmd_sched_robot_over_fmt", _RT_RELATIONAL, ["scheduler", "--robot", "--format", "toon"])
case("revtoon_cmd_audit_log_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "audit", "log", "a-1"])
case("revtoon_cmd_audit_summary_toon", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "audit", "summary"])
case("revtoon_cmd_audit_coord_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "@stdin=" + _RT_AUDIT_COORD_STDIN, "audit", "coordination", "--stdin"])
case("revtoon_cmd_query_list_toon", _RT_QUERY_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "list"])
case("revtoon_cmd_query_run_fmt_toon", _RT_QUERY_DB, ["@bundle", "query", "run", "bugs", "--format", "toon"])
case("revtoon_cmd_query_run_fmt_toon_stats", _RT_QUERY_DB, ["@bundle", "query", "run", "bugs", "--format", "toon", "--stats"])
case("revtoon_cmd_query_run_env_toon", _RT_QUERY_DB, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "run", "bugs"])
case("revtoon_cmd_query_run_toondef", _RT_QUERY_DB, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "query", "run", "bugs"])
case("revtoon_cmd_query_run_fields_toon", _RT_QUERY_DB, ["@bundle", "query", "run", "bugs", "--format", "toon", "--fields", "id,title"])

# Introspection, config, doctor, sync --status, completions, history, agents
case("revtoon_cmd_where_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "where"])
case("revtoon_cmd_info_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "info"])
case("revtoon_cmd_info_thanks_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "info", "--thanks"])
case("revtoon_cmd_ver_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "version"])
case("revtoon_cmd_ver_short_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "version", "--short"])
case("revtoon_cmd_caps_fmt_toon", ONE, ["capabilities", "--command", "list", "--format", "toon"])
case("revtoon_cmd_caps_fmt_toon_stats", ONE, ["capabilities", "--command", "list", "--format", "toon", "--stats"])
case("revtoon_cmd_caps_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "capabilities", "--command", "ready"])
case("revtoon_cmd_caps_toondef", ONE, ["@TOON_DEFAULT_FORMAT=toon", "capabilities", "--command", "show"])
case("revtoon_cmd_schema_fmt_toon", ONE, ["schema", "issue", "--format", "toon"])
case("revtoon_cmd_schema_fmt_toon_stats", ONE, ["schema", "issue", "--format", "toon", "--stats"])
case("revtoon_cmd_schema_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "schema", "error"])
case("revtoon_cmd_rdoc_fmt_toon", ONE, ["robot-docs", "guide", "--format", "toon"])
case("revtoon_cmd_rdoc_fmt_toon_stats", ONE, ["robot-docs", "guide", "--format", "toon", "--stats"])
case("revtoon_cmd_rdoc_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "robot-docs", "guide"])
case("revtoon_cmd_cfg_schema_fmt_toon", ONE, ["config", "schema", "--format", "toon"])
case("revtoon_cmd_cfg_schema_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "schema"])
case("revtoon_cmd_cfg_list_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "list"])
case("revtoon_cmd_cfg_get_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "get", "issue_prefix"])
case("revtoon_cmd_cfg_path_env_toon", bundle(home={".keep": ""}, **{"issues.jsonl": ONE}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "config", "path"])
case("revtoon_cmd_doc_env_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor"])
case("revtoon_cmd_doc_env_json_q", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=json", "doctor", "-q"])
case("revtoon_cmd_doc_caps_fmt_toon", ONE, ["doctor", "capabilities", "--command", "jsonl", "--format", "toon"])
case("revtoon_cmd_doc_rdoc_fmt_toon", ONE, ["doctor", "robot-docs", "--format", "toon"])
case("revtoon_cmd_doc_explain_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "doctor", "explain", "--list"])
case("revtoon_cmd_doc_health_env_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor", "health"])
case("revtoon_cmd_doc_health_env_json_q", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=json", "doctor", "health", "-q"])
case("revtoon_cmd_doc_ls_env_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor", "ls"])
case("revtoon_cmd_hist_list_toon", _RT_HIST_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "list"])
case("revtoon_cmd_hist_diff_toon", _RT_HIST_BUNDLE, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "history", "diff", "issues.20260920_100000.jsonl"])
case("revtoon_cmd_sync_status_env_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "sync", "--status"])
case("revtoon_cmd_sync_status_toondef", stored("clean", ONE), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "sync", "--status"])
case("revtoon_cmd_sync_status_bad_label_toon", jsonl(issue("a-1", labels=["a,b"])), ["@BR_OUTPUT_FORMAT=toon", "sync", "--status"])
case("revtoon_cmd_completions_env_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "completions", "bash"])


# =====================================================================
# 4. EVERY WRITE COMMAND IN TOON (CHECKED BY `dbafter revtoon_`!)
# =====================================================================
case("revtoon_wr_create_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "007abc", "-d", "a:b, c\nd", "-l", "true,a:b,007abc"])
case("revtoon_wr_create_toondef", ONE, ["@TOON_DEFAULT_FORMAT=toon", "create", "true", "--design", 'say "hi" \\ x'])
case("revtoon_wr_create_dry_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "Dry: 007abc", "--dry-run"])
case("revtoon_wr_create_silent_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "Silent", "--silent"])
case("revtoon_wr_create_file_toon", _RT_MD_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "create", "-f", ".beads/tasks.md"])
case("revtoon_wr_create_q_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "create", "Quiet write", "-q"])
case("revtoon_wr_q_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Quick: 007abc, true"])
case("revtoon_wr_q_toondef", ONE, ["@TOON_DEFAULT_FORMAT=toon", "q", "Quick two"])
case("revtoon_wr_update_toon", _RT_NONUNIFORM, ["@BR_OUTPUT_FORMAT=toon", "update", "a-1", "a-2", "--title", "007abc", "--notes", "k:v,x"])
case("revtoon_wr_update_toondef", ONE, ["@TOON_DEFAULT_FORMAT=toon", "update", "a-1", "--status", "in_progress", "--assignee", "a:b"])
case("revtoon_wr_update_capwarn_toon",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", title="007abc")), "policy.yaml": _RT_CAP_SOFT_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "update", "a-2", "--status", "in_progress"])
case("revtoon_wr_close_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", "--reason", "done: 007abc, ok"])
case("revtoon_wr_close_suggest_toon", _RT_RELATIONAL, ["@BR_OUTPUT_FORMAT=toon", "close", "a-2", "--suggest-next"])
case("revtoon_wr_close_robot_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", "--robot"])
case("revtoon_wr_close_partial_toon", jsonl(issue("a-1", title="007abc"), issue("a-2", status="closed", closed_at=T)),
     ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", "a-2"])
case("revtoon_wr_reopen_toon", _RT_CLOSED_ONLY, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", "--reason", "again: 007abc"])
case("revtoon_wr_reopen_empty_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "reopen", "a-1"])
case("revtoon_wr_reopen_robot_envtoon", _RT_CLOSED_ONLY, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", "--robot"])
case("revtoon_wr_defer_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--until", "2026-10-01T00:00:00Z"])
case("revtoon_wr_defer_robot_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--robot"])
case("revtoon_wr_undefer_toon", _RT_DEFERRED, ["@TOON_DEFAULT_FORMAT=toon", "undefer", "a-1"])
case("revtoon_wr_delete_soft_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "--reason", "drop: 007abc"])
case("revtoon_wr_delete_dry_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1", "--dry-run"])
case("revtoon_wr_delete_hard_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "delete", "a-1", "--hard", "--force"])
case("revtoon_wr_comments_add_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "comments", "add", "a-1", "msg: 007abc, true\nline2"])
case("revtoon_wr_comments_add_toondef", ONE, ["@TOON_DEFAULT_FORMAT=toon", "comments", "add", "a-1", "plain"])
case("revtoon_wr_dep_add_toon", jsonl(issue("a-1"), issue("a-2")), ["@BR_OUTPUT_FORMAT=toon", "dep", "add", "a-1", "a-2"])
case("revtoon_wr_dep_rm_toon", _RT_RELATIONAL, ["@TOON_DEFAULT_FORMAT=toon", "dep", "remove", "a-1", "a-2"])
case("revtoon_wr_dep_imp_toon", _RT_DEP_IMP_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl"])
case("revtoon_wr_dep_imp_robot_envtoon", _RT_DEP_IMP_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "dep", "import", ".beads/edges.jsonl", "--robot"])
case("revtoon_wr_label_add_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "label", "add", "a-1", "007abc"])
case("revtoon_wr_label_rm_toon", jsonl(issue("a-1", labels=["007abc", "keep"])), ["@TOON_DEFAULT_FORMAT=toon", "label", "remove", "a-1", "007abc"])
case("revtoon_wr_label_ren_toon", jsonl(issue("a-1", labels=["old:1"])), ["@BR_OUTPUT_FORMAT=toon", "label", "rename", "old:1", "007abc"])
case("revtoon_wr_epic_close_toon", _RT_EPIC_ELIG, ["@BR_OUTPUT_FORMAT=toon", "epic", "close-eligible"])
case("revtoon_wr_epic_close_none_toon", _RT_EPIC_NONE, ["@TOON_DEFAULT_FORMAT=toon", "epic", "close-eligible"])
case("revtoon_wr_gate_report_toon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "ok: 007abc"])
case("revtoon_wr_gate_report_toondef", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed"])
case("revtoon_wr_gate_report_robot_envtoon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--robot"])
case("revtoon_wr_gate_report_q_envtoon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_GATE_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "-q"])
case("revtoon_wr_cap_exempt_toon", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RT_CAP_POLICY}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "why: 007abc"])
case("revtoon_wr_cap_renew_toon", _RT_CAP_ACTIVE_DB,
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "2026-09-22T00:00:00Z"])
case("revtoon_wr_cap_revoke_toon", _RT_CAP_ACTIVE_DB,
     ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "end: 007abc"])
case("revtoon_wr_audit_record_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "@stdin=" + _RT_AUDIT_EVENT_STDIN, "audit", "record", "--stdin"])
case("revtoon_wr_query_save_toon", stored("clean", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "save", "open-bugs", "--description", "d: 007abc", "--status", "open"])
case("revtoon_wr_query_del_toon", _RT_QUERY_SINGLE_DB, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "query", "delete", "mine"])
case("revtoon_wr_cfg_set_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "set", "issue_prefix", "xy", "--no-db"])
case("revtoon_wr_cfg_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "config", "delete", "issue_prefix", "--no-db"])
case("revtoon_wr_init_toon", _RT_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init", "--prefix", "007abc"])
case("revtoon_wr_hist_restore_toon", _RT_HIST_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "restore", "issues.20260920_100000.jsonl", "--force"])
case("revtoon_wr_hist_prune_toon", _RT_HIST_BUNDLE, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "history", "prune", "--keep", "1"])
case("revtoon_wr_agents_env_toon", _RT_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "agents"])
case("revtoon_wr_sync_flush_env_toon", stored("dirty", ONE), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "sync", "--flush-only"])
case("revtoon_wr_sync_import_env_toon", stored("clean", _RT_UNIFORM), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "sync", "--import-only"])
case("revtoon_wr_sync_merge_env_toon", _RT_MERGE_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "sync", "--merge"])
case("revtoon_tty_sync_merge_toon", _RT_MERGE_BUNDLE, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "sync", "--merge"])
