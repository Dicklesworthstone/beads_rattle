# Slice 61-review-thin (`revthin_`): comprehensive branch coverage for the 69 thin options
# listed in slices/61-review-thin/thin-options.tsv (>= 4 new cases per option, small bundles).
import hashlib as _rt_hashlib
import json as _rt_json
import pathlib as _rt_pathlib
import sqlite3 as _rt_sqlite3
import tempfile as _rt_tempfile
import zlib as _rt_zlib

_RT_T1 = "2026-01-02T03:04:05Z"
_RT_T2 = "2026-01-03T04:05:06Z"
_RT_T3 = "2026-01-04T05:06:07Z"
_RT_NOW = 1790000000

# ---- Compact fixtures (zero DBs unless strictly needed)

_RT_OPEN = jsonl(
    issue("a-1", title="First open bug", status="open", priority=1, issue_type="bug",
          assignee="alice", labels=["fe", "urgent"], description="Needs fix soon",
          notes="Investigated stack trace", created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="Second open task", status="open", priority=2, issue_type="task",
          labels=["be"], description="Follow up", created_at=_RT_T2, updated_at=_RT_T2),
)

_RT_CLOSED = jsonl(
    issue("a-1", title="Closed bug", status="closed", priority=1, issue_type="bug",
          closed_at=_RT_T2, close_reason="done", created_at=_RT_T1, updated_at=_RT_T2),
    issue("a-2", title="Open task", status="open", priority=2, issue_type="task",
          created_at=_RT_T1, updated_at=_RT_T1),
)

_RT_DEFERRED = jsonl(
    issue("a-1", title="Deferred task", status="deferred", priority=2, issue_type="task",
          defer_until="2027-01-01T00:00:00Z", created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="Open task", status="open", priority=2, issue_type="task",
          created_at=_RT_T1, updated_at=_RT_T1),
)

_RT_LONG = jsonl(
    issue("a-1",
          title="Long issue title with many descriptive words designed to exceed eighty columns on a terminal for wrapping checks",
          status="open", priority=0, issue_type="bug", assignee="alice", labels=["fe", "urgent"],
          description="Long description line that spans well beyond eighty columns to test wrapping behavior carefully.",
          notes="Long notes text for search and display checks",
          created_at=_RT_T1, updated_at=_RT_T1,
          comments=[
              comment("a-1", id=1, author="alice",
                      text="First long comment with enough words to wrap across multiple lines when rendering inside a terminal panel border at eighty or fifty columns.",
                      created_at=_RT_T1),
              comment("a-1", id=2, author="bob",
                      text="Second comment with accented café text and extra words so wrapping breaks cleanly across terminal rows.",
                      created_at=_RT_T2),
          ]),
    issue("a-1.1",
          title="Child task with a long descriptive title that also exceeds narrow terminal columns when shown in tree mode",
          status="open", priority=1, issue_type="task", labels=["fe"],
          created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-2",
          title="Unassigned long search candidate with plenty of words for plain and rich terminal wrap verification",
          status="open", priority=2, issue_type="feature", labels=["be"],
          created_at=_RT_T3, updated_at=_RT_T3),
)

_RT_STATS = jsonl(
    issue("a-1", title="Critical bug", status="open", priority=0, issue_type="bug",
          assignee="alice", labels=["fe", "urgent"], created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="High feat", status="in_progress", priority=1, issue_type="feature",
          assignee="bob", labels=["be"], created_at=_RT_T1, updated_at=_RT_T2),
    issue("a-3", title="Unassigned med task", status="open", priority=2, issue_type="task",
          labels=["fe"], created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-4", title="Empty assignee low chore", status="open", priority=3, issue_type="chore",
          assignee="", labels=[], created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-5", title="Closed backlog epic", status="closed", priority=4, issue_type="epic",
          closed_at=_RT_T3, close_reason="done", created_at=_RT_T1, updated_at=_RT_T3),
    issue("a-6", title="Deleted item", status="tombstone", priority=2, issue_type="task",
          deleted_at=_RT_T3, created_at=_RT_T1, updated_at=_RT_T3),
)

_RT_SEARCH = jsonl(
    issue("a-1", title="Alpha parent bug", status="open", priority=0, issue_type="bug",
          assignee="alice", labels=["fe"], description="Alpha desc", notes="Alpha note",
          created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-1.1", title="Alpha child task", status="open", priority=1, issue_type="task",
          labels=["fe"], description="Alpha child desc", created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-2", title="Alpha unassigned feat", status="open", priority=2, issue_type="feature",
          labels=["be"], description="Alpha unassigned desc", created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-3", title="Alpha empty assignee", status="open", priority=3, issue_type="chore",
          assignee="", created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-4", title="Alpha closed item", status="closed", priority=4, issue_type="task",
          closed_at=_RT_T3, created_at=_RT_T1, updated_at=_RT_T3),
)

_RT_COORD = jsonl(
    issue("a-1", title="Active claim", status="in_progress", priority=1, issue_type="bug",
          assignee="TopazFox", created_at="2026-09-21T13:30:00Z", updated_at="2026-09-21T13:30:00Z"),
    issue("a-2", title="Stale claim", status="in_progress", priority=2, issue_type="task",
          assignee="SilverOwl", created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-3", title="Open ready", status="open", priority=0, issue_type="feature",
          created_at=_RT_T2, updated_at=_RT_T2),
)

_RT_GATE_POLICY = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_RT_GATE_BUNDLE = bundle(**{"issues.jsonl": _RT_OPEN, "policy.yaml": _RT_GATE_POLICY})

_RT_DEL_DEPS = jsonl(
    issue("a-1", title="Base issue", status="open", priority=1, created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="Dependent issue", status="open", priority=2,
          dependencies=[dep("a-2", "a-1")], created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-3", title="Standalone issue", status="open", priority=2, created_at=_RT_T2, updated_at=_RT_T2),
)

_RT_LABELS = jsonl(
    issue("a-1", title="Labeled one", status="open", priority=1, labels=["fe", "be", "urgent"],
          created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="Labeled two", status="open", priority=2, labels=["fe", "ops"],
          created_at=_RT_T2, updated_at=_RT_T2),
)

_RT_NO_TRACKER = _rt_json.dumps({".beads": "x", "sub/.keep": ""})
_RT_NO_BEADS = _rt_json.dumps({".beads": "not-a-dir"})
_RT_GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
_RT_HEALTHY_NODB = bundle(**{"issues.jsonl": ONE, ".gitignore": _RT_GOOD_INNER, ".write.lock": "old:"})

# Tiny .git repository bundle for `status --no-activity` inside git (4 objects, ~1.5 KB)
def _rt_git_obj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = _rt_hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _rt_zlib.compress(raw).hex()


def _rt_git_tree(entries):
    def _k(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=_k):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _rt_git_obj("tree", bytes(buf))


def _rt_git_commit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    return _rt_git_obj("commit", ("\n".join(lines) + "\n\n" + msg).encode())


_RT_GJ1 = jsonl(issue("a-1", title="First", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z"))
_RT_GJ2 = jsonl(issue("a-1", title="First", status="closed", closed_at="2026-09-21T12:00:00Z",
                      created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T12:00:00Z"))
_RT_B1S, _RT_B1P, _RT_B1D = _rt_git_obj("blob", _RT_GJ1.encode())
_RT_B2S, _RT_B2P, _RT_B2D = _rt_git_obj("blob", _RT_GJ2.encode())
_RT_TB1S, _RT_TB1P, _RT_TB1D = _rt_git_tree([("100644", "issues.jsonl", _RT_B1S)])
_RT_TB2S, _RT_TB2P, _RT_TB2D = _rt_git_tree([("100644", "issues.jsonl", _RT_B2S)])
_RT_TR1S, _RT_TR1P, _RT_TR1D = _rt_git_tree([("40000", ".beads", _RT_TB1S)])
_RT_TR2S, _RT_TR2P, _RT_TR2D = _rt_git_tree([("40000", ".beads", _RT_TB2S)])
_RT_C1S, _RT_C1P, _RT_C1D = _rt_git_commit(_RT_TR1S, [], _RT_NOW - 3600, "Init\n")
_RT_C2S, _RT_C2P, _RT_C2D = _rt_git_commit(_RT_TR2S, [_RT_C1S], _RT_NOW - 60, "Close\n")
_RT_GIT_REPO = _rt_json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _RT_GJ2,
    _RT_B1P: _RT_B1D, _RT_B2P: _RT_B2D,
    _RT_TB1P: _RT_TB1D, _RT_TB2P: _RT_TB2D,
    _RT_TR1P: _RT_TR1D, _RT_TR2P: _RT_TR2D,
    _RT_C1P: _RT_C1D, _RT_C2P: _RT_C2D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _RT_C2S + "\n",
    ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
})


# Helper: compact byte-diff patch against stored clean/beads.db (~1.5 KB in cases.tsv)
def _rt_patched_clean(sql_orders):
    base_ref = DATABASES["clean"]["beads.db"]
    orig = BYTES[base_ref]
    with _rt_tempfile.TemporaryDirectory() as td:
        p = _rt_pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = _rt_sqlite3.connect(str(p / "beads.db"))
        for stmt in sql_orders:
            db.execute(stmt)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        mod = (p / "beads.db").read_bytes()
    if len(mod) != len(orig):
        return "zhex:" + _rt_zlib.compress(mod, 9).hex()
    diffs = []
    i = 0
    n = len(orig)
    while i < n:
        if mod[i] != orig[i]:
            start = i
            while i < n and mod[i] != orig[i]:
                i += 1
            diffs.append(f"{start}={mod[start:i].hex()}")
        else:
            i += 1
    return base_ref + ("|" + "|".join(diffs) if diffs else "")


def _rt_sq(name, filters):
    return _rt_json.dumps({"name": name, "created_at": _RT_T1, "filters": filters}, separators=(",", ":"))


_RT_QDB_REF = _rt_patched_clean([
    "DELETE FROM issues",
    "DELETE FROM labels",
    "DELETE FROM dependencies",
    "DELETE FROM comments",
    "DELETE FROM dirty_issues",
    "DELETE FROM metadata WHERE key = 'jsonl_content_hash'",
    f"INSERT INTO config (key, value) VALUES ('saved_query:all', '{_rt_sq('all', {'all': True})}')",
    f"INSERT INTO config (key, value) VALUES ('saved_query:assigned', '{_rt_sq('assigned', {'all': True, 'assignee': 'alice'})}')",
    f"INSERT INTO config (key, value) VALUES ('saved_query:excl_be', '{_rt_sq('excl_be', {'all': True, 'exclude_label': ['be']})}')",
    f"INSERT INTO config (key, value) VALUES ('saved_query:only_a1', '{_rt_sq('only_a1', {'all': True, 'id': ['a-1']})}')",
    f"INSERT INTO config (key, value) VALUES ('saved_query:any_fe', '{_rt_sq('any_fe', {'all': True, 'label_any': ['fe']})}')",
    f"INSERT INTO config (key, value) VALUES ('saved_query:pmax1', '{_rt_sq('pmax1', {'all': True, 'priority_max': 1})}')",
])

_RT_QRUN_JSONL = jsonl(
    issue("a-1", title="P0 bug with fe and urgent labels", status="open", priority=0, issue_type="bug",
          assignee="alice", labels=["fe", "urgent"], created_at=_RT_T1, updated_at=_RT_T1),
    issue("a-2", title="P1 feat unassigned with be label", status="open", priority=1, issue_type="feature",
          labels=["be"], created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-3", title="P2 task unassigned with fe label", status="open", priority=2, issue_type="task",
          labels=["fe"], created_at=_RT_T2, updated_at=_RT_T2),
    issue("a-4", title="P3 chore empty assignee no labels", status="open", priority=3, issue_type="chore",
          assignee="", created_at=_RT_T3, updated_at=_RT_T3),
    issue("a-5", title="P4 closed epic with ops label", status="closed", priority=4, issue_type="epic",
          labels=["ops"], closed_at=_RT_T3, created_at=_RT_T1, updated_at=_RT_T3),
)
_RT_QRUN_BUNDLE = bundle(**{"issues.jsonl": _RT_QRUN_JSONL, "beads.db": _RT_QDB_REF})
_RT_QRUN_LONG_BUNDLE = bundle(**{"issues.jsonl": _RT_LONG, "beads.db": _RT_QDB_REF})


def _rt_doc_db(kind, text=ONE, extra=None):
    files = _rt_json.loads(stored(kind, text))
    files.pop(".beads/beads.db-fsqlite-ns-gate", None)
    files.pop(".beads/beads.db-fsqlite-ns-use", None)
    files[".beads/.gitignore"] = _RT_GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if extra:
        files.update(extra)
    return _rt_json.dumps(files)


_RT_PRESERV_MARKER = {
    ".beads/.br_recovery/beads.db.20260921T000000Z.verification-failed.json": _rt_json.dumps({
        "dirty_preservation_warnings": ["lost dirty a-1"],
        "history_preservation_warnings": [],
    }),
}

# ============================================================================
# GROUP 1: Write Attribution (13 options, 5 cases each = 65 cases)
# ============================================================================
# close --harness, close --model
for _opt, _env, _val in (
    ("--harness", "BR_HARNESS", "claude-code"),
    ("--model", "BR_MODEL", "opus-4"),
):
    _tag = _opt.lstrip("-").replace("-", "_")
    case(f"revthin_close_{_tag}_text", _RT_OPEN, ["close", "a-1", _opt, _val])
    case(f"revthin_close_{_tag}_json", _RT_OPEN, ["close", "a-1", f"{_opt}={_val}", "--json"])
    case(f"revthin_close_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", _opt, _val])
    case(f"revthin_close_{_tag}_env_q", _RT_OPEN, [f"@{_env}=env-val", "close", "a-1", _opt, "", "-q", "--no-db"])
    case(f"revthin_close_{_tag}_missing", _RT_OPEN, ["close", "a-1", _opt])

# reopen --agent-name, reopen --harness, reopen --model
for _opt, _env, _val in (
    ("--agent-name", "BR_AGENT_NAME", "TopazFox"),
    ("--harness", "BR_HARNESS", "codex"),
    ("--model", "BR_MODEL", "sonnet-4"),
):
    _tag = _opt.lstrip("-").replace("-", "_")
    case(f"revthin_reopen_{_tag}_text", _RT_CLOSED, ["reopen", "a-1", _opt, _val])
    case(f"revthin_reopen_{_tag}_json", _RT_CLOSED, ["reopen", "a-1", f"{_opt}={_val}", "--json"])
    case(f"revthin_reopen_{_tag}_toon", _RT_CLOSED, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", _opt, _val])
    case(f"revthin_reopen_{_tag}_env_q", _RT_CLOSED, [f"@{_env}=env-val", "reopen", "a-1", _opt, "  ", "-q", "--no-db"])
    case(f"revthin_reopen_{_tag}_missing", _RT_CLOSED, ["reopen", "a-1", _opt])

# defer --agent-name, defer --harness, defer --model
for _opt, _env, _val in (
    ("--agent-name", "BR_AGENT_NAME", "SilverOwl"),
    ("--harness", "BR_HARNESS", "gemini-cli"),
    ("--model", "BR_MODEL", "gemini-2.5"),
):
    _tag = _opt.lstrip("-").replace("-", "_")
    case(f"revthin_defer_{_tag}_text", _RT_OPEN, ["defer", "a-1", "--until", "2027-06-01", _opt, _val])
    case(f"revthin_defer_{_tag}_json", _RT_OPEN, ["defer", "a-1", "--until", "2027-06-01", f"{_opt}={_val}", "--json"])
    case(f"revthin_defer_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--until", "2027-06-01", _opt, _val])
    case(f"revthin_defer_{_tag}_env_q", _RT_OPEN, [f"@{_env}=env-val", "defer", "a-1", "--until", "2027-06-01", _opt, "", "-q", "--no-db"])
    case(f"revthin_defer_{_tag}_missing", _RT_OPEN, ["defer", "a-1", _opt])

# undefer --agent-name, undefer --harness, undefer --model
for _opt, _env, _val in (
    ("--agent-name", "BR_AGENT_NAME", "RedHawk"),
    ("--harness", "BR_HARNESS", "claude-code"),
    ("--model", "BR_MODEL", "opus-4"),
):
    _tag = _opt.lstrip("-").replace("-", "_")
    case(f"revthin_undefer_{_tag}_text", _RT_DEFERRED, ["undefer", "a-1", _opt, _val])
    case(f"revthin_undefer_{_tag}_json", _RT_DEFERRED, ["undefer", "a-1", f"{_opt}={_val}", "--json"])
    case(f"revthin_undefer_{_tag}_toon", _RT_DEFERRED, ["@BR_OUTPUT_FORMAT=toon", "undefer", "a-1", _opt, _val])
    case(f"revthin_undefer_{_tag}_env_q", _RT_DEFERRED, [f"@{_env}=env-val", "undefer", "a-1", _opt, "  ", "-q", "--no-db"])
    case(f"revthin_undefer_{_tag}_missing", _RT_DEFERRED, ["undefer", "a-1", _opt])

# update --harness, update --model
for _opt, _env, _val in (
    ("--harness", "BR_HARNESS", "codex"),
    ("--model", "BR_MODEL", "gpt-5"),
):
    _tag = _opt.lstrip("-").replace("-", "_")
    case(f"revthin_update_{_tag}_text", _RT_OPEN, ["update", "a-1", "--title", "Renamed", _opt, _val])
    case(f"revthin_update_{_tag}_json", _RT_OPEN, ["update", "a-1", "--priority", "0", f"{_opt}={_val}", "--json"])
    case(f"revthin_update_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "update", "a-1", "--title", "Toon", _opt, _val])
    case(f"revthin_update_{_tag}_env_q", _RT_OPEN, [f"@{_env}=env-val", "update", "a-1", "--title", "Quiet", _opt, "", "-q", "--no-db"])
    case(f"revthin_update_{_tag}_missing", _RT_OPEN, ["update", "a-1", "--title", "Bad", _opt])

# ============================================================================
# GROUP 2: --wrap (5 options: comments list, list, ready, search, query run)
# ============================================================================
# comments list --wrap (8 cases)
case("revthin_cmts_list_wrap_tty", _RT_LONG, ["@tty", "comments", "list", "a-1", "--wrap"])
case("revthin_cmts_list_wrap_cols50", _RT_LONG, ["@tty", "@COLUMNS=50", "comments", "list", "a-1", "--wrap"])
case("revthin_cmts_list_wrap_tty_nocolor", _RT_LONG, ["@tty", "comments", "list", "a-1", "--wrap", "--no-color"])
case("revthin_cmts_list_wrap_empty_tty", _RT_LONG, ["@tty", "comments", "list", "a-2", "--wrap"])
case("revthin_cmts_list_wrap_text", _RT_LONG, ["comments", "list", "a-1", "--wrap"])
case("revthin_cmts_list_wrap_json", _RT_LONG, ["comments", "list", "a-1", "--wrap", "--json"])
case("revthin_cmts_list_wrap_toon", _RT_LONG, ["comments", "list", "a-1", "--wrap", "--format", "toon"])
case("revthin_cmts_list_wrap_q", _RT_LONG, ["comments", "list", "a-1", "--wrap", "-q"])

# list --wrap (8 cases)
case("revthin_list_wrap_tty", _RT_LONG, ["@tty", "list", "--wrap"])
case("revthin_list_wrap_cols50", _RT_LONG, ["@tty", "@COLUMNS=50", "list", "--wrap"])
case("revthin_list_wrap_tty_nocolor", _RT_LONG, ["@tty", "list", "--wrap", "--no-color"])
case("revthin_list_wrap_long_tty", _RT_LONG, ["@tty", "list", "--long", "--wrap"])
case("revthin_list_wrap_tree_tty", _RT_LONG, ["@tty", "list", "--tree", "--wrap"])
case("revthin_list_wrap_pretty_tty", _RT_LONG, ["@tty", "list", "--pretty", "--wrap"])
case("revthin_list_wrap_text", _RT_LONG, ["list", "--wrap"])
case("revthin_list_wrap_toon", _RT_LONG, ["list", "--wrap", "--format", "toon"])

# ready --wrap (6 cases)
case("revthin_ready_wrap_tty", _RT_LONG, ["@tty", "ready", "--wrap"])
case("revthin_ready_wrap_cols50", _RT_LONG, ["@tty", "@COLUMNS=50", "ready", "--wrap"])
case("revthin_ready_wrap_tty_nocolor", _RT_LONG, ["@tty", "ready", "--wrap", "--no-color"])
case("revthin_ready_wrap_text", _RT_LONG, ["ready", "--wrap"])
case("revthin_ready_wrap_toon", _RT_LONG, ["ready", "--wrap", "--format", "toon"])
case("revthin_ready_wrap_q", _RT_LONG, ["ready", "--wrap", "-q"])

# search --wrap (6 cases)
case("revthin_search_wrap_tty", _RT_LONG, ["@tty", "search", "long", "--wrap"])
case("revthin_search_wrap_cols50", _RT_LONG, ["@tty", "@COLUMNS=50", "search", "long", "--wrap"])
case("revthin_search_wrap_tty_nocolor", _RT_LONG, ["@tty", "search", "long", "--wrap", "--no-color"])
case("revthin_search_wrap_text", _RT_LONG, ["search", "long", "--wrap"])
case("revthin_search_wrap_toon", _RT_LONG, ["search", "long", "--wrap", "--format", "toon"])
case("revthin_search_wrap_q", _RT_LONG, ["search", "long", "--wrap", "-q"])

# query run --wrap (7 cases)
case("revthin_qrun_wrap_tty", _RT_QRUN_LONG_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--wrap"])
case("revthin_qrun_wrap_cols50", _RT_QRUN_LONG_BUNDLE, ["@bundle", "@tty", "@COLUMNS=50", "query", "run", "all", "--wrap"])
case("revthin_qrun_wrap_tty_nocolor", _RT_QRUN_LONG_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--wrap", "--no-color"])
case("revthin_qrun_wrap_long_tty", _RT_QRUN_LONG_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--long", "--wrap"])
case("revthin_qrun_wrap_tree_tty", _RT_QRUN_LONG_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--tree", "--wrap"])
case("revthin_qrun_wrap_text", _RT_QRUN_LONG_BUNDLE, ["@bundle", "query", "run", "all", "--wrap"])
case("revthin_qrun_wrap_toon", _RT_QRUN_LONG_BUNDLE, ["@bundle", "query", "run", "all", "--wrap", "--format", "toon"])

# ============================================================================
# GROUP 3: --robot (6 options)
# ============================================================================
# close --robot (6 cases)
case("revthin_close_robot_basic", _RT_OPEN, ["close", "a-1", "--robot"])
case("revthin_close_robot_reason_next", _RT_DEL_DEPS, ["close", "a-1", "--robot", "--reason", "fixed", "--suggest-next"])
case("revthin_close_robot_beats_q", _RT_OPEN, ["close", "a-1", "--robot", "-q"])
case("revthin_close_robot_beats_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "close", "a-1", "--robot"])
case("revthin_close_robot_tty", _RT_OPEN, ["@tty", "close", "a-1", "--robot"])
case("revthin_close_robot_nodb", _RT_OPEN, ["close", "a-1", "--robot", "--no-db"])

# reopen --robot (5 cases)
case("revthin_reopen_robot_basic", _RT_CLOSED, ["reopen", "a-1", "--robot"])
case("revthin_reopen_robot_reason", _RT_CLOSED, ["reopen", "a-1", "--robot", "--reason", "regression"])
case("revthin_reopen_robot_beats_q", _RT_CLOSED, ["reopen", "a-1", "--robot", "-q"])
case("revthin_reopen_robot_beats_toon", _RT_CLOSED, ["@BR_OUTPUT_FORMAT=toon", "reopen", "a-1", "--robot"])
case("revthin_reopen_robot_tty_nodb", _RT_CLOSED, ["@tty", "reopen", "a-1", "--robot", "--no-db"])

# gate report --robot (6 cases)
case("revthin_gate_robot_pass", _RT_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "ok", "--robot"])
case("revthin_gate_robot_fail", _RT_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "fail", "--to", "closed", "--robot"])
case("revthin_gate_robot_beats_q", _RT_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--robot", "-q"])
case("revthin_gate_robot_beats_toon", _RT_GATE_BUNDLE,
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--robot"])
case("revthin_gate_robot_tty", _RT_GATE_BUNDLE,
     ["@bundle", "@tty", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--robot"])
case("revthin_gate_robot_missing_id", _RT_GATE_BUNDLE,
     ["@bundle", "gate", "report", "a-9", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--robot"])

# capacity exemptions --robot (6 cases)
case("revthin_cap_robot_empty", ONE, ["capacity", "exemptions", "--robot"])
case("revthin_cap_robot_rich", stored("rich_elsewhere", None), ["@bundle", "capacity", "exemptions", "--robot"])
case("revthin_cap_robot_rich_hist", stored("rich_elsewhere", None), ["@bundle", "capacity", "exemptions", "a-1", "--history", "--robot"])
case("revthin_cap_robot_beats_q", ONE, ["capacity", "exemptions", "--robot", "-q"])
case("revthin_cap_robot_beats_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions", "--robot"])
case("revthin_cap_robot_tty", ONE, ["@tty", "capacity", "exemptions", "--robot"])

# coordination status --robot (5 cases)
case("revthin_coord_robot_populated", _RT_COORD, ["coordination", "status", "--robot"])
case("revthin_coord_robot_empty", "", ["coordination", "status", "--robot"])
case("revthin_coord_robot_beats_ftoon", _RT_COORD, ["coordination", "status", "--robot", "--format", "toon"])
case("revthin_coord_robot_beats_ftext_q", _RT_COORD, ["coordination", "status", "--robot", "--format", "text", "-q"])
case("revthin_coord_robot_tty_envtoon", _RT_COORD, ["@tty", "@BR_OUTPUT_FORMAT=toon", "coordination", "status", "--robot"])

# status --robot (6 cases)
case("revthin_status_robot_populated", _RT_STATS, ["status", "--robot"])
case("revthin_status_robot_empty", "", ["status", "--robot"])
case("revthin_status_robot_beats_ftoon", _RT_STATS, ["status", "--robot", "--format", "toon"])
case("revthin_status_robot_beats_ftext_q", _RT_STATS, ["status", "--robot", "--format", "text", "-q"])
case("revthin_status_robot_by_prio_type", _RT_STATS, ["status", "--robot", "--by-priority", "--by-type"])
case("revthin_status_robot_tty_envtoon", _RT_STATS, ["@tty", "@BR_OUTPUT_FORMAT=toon", "status", "--robot"])

# ============================================================================
# GROUP 4: --stats (5 options, 5 cases each = 25 cases)
# ============================================================================
# capabilities --stats
case("revthin_caps_stats_ftoon", ONE, ["capabilities", "--format", "toon", "--stats"])
case("revthin_caps_stats_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "capabilities", "--stats"])
case("revthin_caps_stats_fjson", ONE, ["capabilities", "--format", "json", "--stats"])
case("revthin_caps_stats_ftext_cmd", ONE, ["capabilities", "--command", "list", "--format", "text", "--stats"])
case("revthin_caps_stats_q_ftoon", ONE, ["capabilities", "--format", "toon", "--stats", "-q"])

# robot-docs guide --stats
case("revthin_rdocs_stats_ftoon", ONE, ["robot-docs", "guide", "--format", "toon", "--stats"])
case("revthin_rdocs_stats_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "robot-docs", "guide", "--stats"])
case("revthin_rdocs_stats_fjson", ONE, ["robot-docs", "guide", "--format", "json", "--stats"])
case("revthin_rdocs_stats_ftext", ONE, ["robot-docs", "guide", "--format", "text", "--stats"])
case("revthin_rdocs_stats_q_ftoon", ONE, ["robot-docs", "guide", "--format", "toon", "--stats", "-q"])

# scheduler --stats
case("revthin_sched_stats_ftoon", _RT_COORD, ["scheduler", "--format", "toon", "--stats"])
case("revthin_sched_stats_envtoon", _RT_COORD, ["@BR_OUTPUT_FORMAT=toon", "scheduler", "--stats"])
case("revthin_sched_stats_fjson", _RT_COORD, ["scheduler", "--format", "json", "--stats"])
case("revthin_sched_stats_ftext", _RT_COORD, ["scheduler", "--format", "text", "--stats"])
case("revthin_sched_stats_q_ftoon", _RT_COORD, ["scheduler", "--format", "toon", "--stats", "-q"])

# schema --stats
case("revthin_schema_stats_issue_ftoon", ONE, ["schema", "issue", "--format", "toon", "--stats"])
case("revthin_schema_stats_cmds_ftoon", ONE, ["schema", "commands", "--format", "toon", "--stats"])
case("revthin_schema_stats_envtoon", ONE, ["@BR_OUTPUT_FORMAT=toon", "schema", "issue", "--stats"])
case("revthin_schema_stats_fjson", ONE, ["schema", "issue", "--format", "json", "--stats"])
case("revthin_schema_stats_ftext_q", ONE, ["schema", "issue", "--format", "text", "--stats", "-q"])

# status --stats
case("revthin_status_stats_ftoon", _RT_STATS, ["status", "--format", "toon", "--stats"])
case("revthin_status_stats_envtoon_prio", _RT_STATS, ["@BR_OUTPUT_FORMAT=toon", "status", "--stats", "--by-priority"])
case("revthin_status_stats_fjson", _RT_STATS, ["status", "--format", "json", "--stats"])
case("revthin_status_stats_ftext", _RT_STATS, ["status", "--format", "text", "--stats"])
case("revthin_status_stats_q_ftoon", _RT_STATS, ["status", "--format", "toon", "--stats", "-q"])

# ============================================================================
# GROUP 5: count & status (7 options)
# ============================================================================
# count --by-priority (6 cases)
case("revthin_count_byprio_text", _RT_STATS, ["count", "--by-priority"])
case("revthin_count_byprio_json", _RT_STATS, ["count", "--by-priority", "--json"])
case("revthin_count_byprio_toon", _RT_STATS, ["@BR_OUTPUT_FORMAT=toon", "count", "--by-priority"])
case("revthin_count_byprio_closed_tty", _RT_STATS, ["@tty", "count", "--by-priority", "--include-closed"])
case("revthin_count_byprio_empty_json", "", ["count", "--by-priority", "--json"])
case("revthin_count_byprio_conflict", _RT_STATS, ["count", "--by-priority", "--by-status", "--json"])

# count --unassigned (6 cases)
case("revthin_count_unassigned_text", _RT_STATS, ["count", "--unassigned"])
case("revthin_count_unassigned_json", _RT_STATS, ["count", "--unassigned", "--json"])
case("revthin_count_unassigned_toon", _RT_STATS, ["@BR_OUTPUT_FORMAT=toon", "count", "--unassigned"])
case("revthin_count_unassigned_byprio", _RT_STATS, ["count", "--unassigned", "--by-priority", "--json"])
case("revthin_count_unassigned_contradict", _RT_STATS, ["count", "--unassigned", "--assignee", "alice", "--json"])
case("revthin_count_unassigned_nodb", _RT_STATS, ["count", "--unassigned", "--no-db", "--json"])
case("revthin_count_unassigned_tty_q", _RT_STATS, ["@tty", "count", "--unassigned", "-q"])

# status --by-assignee (6 cases)
case("revthin_status_byassign_text", _RT_STATS, ["status", "--by-assignee"])
case("revthin_status_byassign_json", _RT_STATS, ["status", "--by-assignee", "--json"])
case("revthin_status_byassign_toon", _RT_STATS, ["status", "--by-assignee", "--format", "toon"])
case("revthin_status_byassign_tty", _RT_STATS, ["@tty", "status", "--by-assignee"])
case("revthin_status_byassign_empty", "", ["status", "--by-assignee", "--json"])
case("revthin_status_byassign_nodb", _RT_STATS, ["status", "--by-assignee", "--no-db", "--json"])
case("revthin_status_byassign_q", _RT_STATS, ["status", "--by-assignee", "-q"])

# status --by-label (5 cases)
case("revthin_status_bylabel_text", _RT_STATS, ["status", "--by-label"])
case("revthin_status_bylabel_json", _RT_STATS, ["status", "--by-label", "--json"])
case("revthin_status_bylabel_toon", _RT_STATS, ["status", "--by-label", "--format", "toon"])
case("revthin_status_bylabel_tty", _RT_STATS, ["@tty", "status", "--by-label"])
case("revthin_status_bylabel_empty", "", ["status", "--by-label", "--json"])

# status --by-priority (5 cases)
case("revthin_status_byprio_text", _RT_STATS, ["status", "--by-priority"])
case("revthin_status_byprio_json", _RT_STATS, ["status", "--by-priority", "--json"])
case("revthin_status_byprio_toon", _RT_STATS, ["status", "--by-priority", "--format", "toon"])
case("revthin_status_byprio_tty", _RT_STATS, ["@tty", "status", "--by-priority"])
case("revthin_status_byprio_empty", "", ["status", "--by-priority", "--json"])

# status --by-type (5 cases)
case("revthin_status_bytype_text", _RT_STATS, ["status", "--by-type"])
case("revthin_status_bytype_json", _RT_STATS, ["status", "--by-type", "--json"])
case("revthin_status_bytype_toon", _RT_STATS, ["status", "--by-type", "--format", "toon"])
case("revthin_status_bytype_tty", _RT_STATS, ["@tty", "status", "--by-type"])
case("revthin_status_bytype_all_by", _RT_STATS, ["status", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--json"])

# status --no-activity (6 cases)
case("revthin_status_noact_text", _RT_STATS, ["status", "--no-activity"])
case("revthin_status_noact_json", _RT_STATS, ["status", "--no-activity", "--json"])
case("revthin_status_noact_git_text", _RT_GIT_REPO, ["@bundle", "status", "--no-activity"])
case("revthin_status_noact_git_beats_act", _RT_GIT_REPO, ["@bundle", "status", "--activity", "--no-activity", "--json"])
case("revthin_status_noact_git_hrs_toon", _RT_GIT_REPO, ["@bundle", "status", "--activity-hours", "48", "--no-activity", "--format", "toon"])
case("revthin_status_noact_git_tty", _RT_GIT_REPO, ["@bundle", "@tty", "status", "--no-activity"])

# ============================================================================
# GROUP 6: search (4 options, 5-6 cases each)
# ============================================================================
# search --long
case("revthin_search_long_text", _RT_SEARCH, ["search", "alpha", "--long"])
case("revthin_search_long_json", _RT_SEARCH, ["search", "alpha", "--long", "--json"])
case("revthin_search_long_toon", _RT_SEARCH, ["search", "alpha", "--long", "--format", "toon"])
case("revthin_search_long_tty", _RT_SEARCH, ["@tty", "search", "alpha", "--long"])
case("revthin_search_long_csv_sift", _RT_SEARCH, ["search", "alpha", "--long", "--unassigned", "--format", "csv"])

# search --pretty
case("revthin_search_pretty_text", _RT_SEARCH, ["search", "alpha", "--pretty"])
case("revthin_search_pretty_json", _RT_SEARCH, ["search", "alpha", "--pretty", "--json"])
case("revthin_search_pretty_toon", _RT_SEARCH, ["search", "alpha", "--pretty", "--format", "toon"])
case("revthin_search_pretty_tty", _RT_SEARCH, ["@tty", "search", "alpha", "--pretty"])
case("revthin_search_pretty_q", _RT_SEARCH, ["search", "alpha", "--pretty", "-q"])

# search --tree
case("revthin_search_tree_text", _RT_SEARCH, ["search", "alpha", "--tree"])
case("revthin_search_tree_json", _RT_SEARCH, ["search", "alpha", "--tree", "--json"])
case("revthin_search_tree_toon", _RT_SEARCH, ["search", "alpha", "--tree", "--format", "toon"])
case("revthin_search_tree_tty", _RT_SEARCH, ["@tty", "search", "alpha", "--tree"])
case("revthin_search_tree_csv", _RT_SEARCH, ["search", "alpha", "--tree", "--format", "csv"])

# search --unassigned
case("revthin_search_unassigned_text", _RT_SEARCH, ["search", "alpha", "--unassigned"])
case("revthin_search_unassigned_json", _RT_SEARCH, ["search", "alpha", "--unassigned", "--json"])
case("revthin_search_unassigned_toon", _RT_SEARCH, ["search", "alpha", "--unassigned", "--format", "toon"])
case("revthin_search_unassigned_contradict", _RT_SEARCH, ["search", "alpha", "--unassigned", "--assignee", "alice", "--json"])
case("revthin_search_unassigned_all_tty", _RT_SEARCH, ["@tty", "search", "alpha", "--unassigned", "--all"])

# ============================================================================
# GROUP 7: query run (5 options, 5-6 cases each)
# ============================================================================
# query run --exclude-label
case("revthin_qrun_excl_text", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--exclude-label", "fe"])
case("revthin_qrun_excl_multi_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--exclude-label", "fe", "--exclude-label", "be", "--json"])
case("revthin_qrun_excl_override_toon", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "excl_be", "--exclude-label", "fe", "--format", "toon"])
case("revthin_qrun_excl_tty", _RT_QRUN_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--exclude-label", "fe"])
case("revthin_qrun_excl_nomatch_q", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--exclude-label", "none", "-q"])

# query run --id
case("revthin_qrun_id_text", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--id", "a-1"])
case("revthin_qrun_id_multi_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--id", "a-1", "--id", "a-3", "--json"])
case("revthin_qrun_id_override_toon", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "only_a1", "--id", "a-2", "--format", "toon"])
case("revthin_qrun_id_missing_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--id", "z-99", "--json"])
case("revthin_qrun_id_tty", _RT_QRUN_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--id", "a-1"])

# query run --label-any
case("revthin_qrun_lany_text", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--label-any", "fe"])
case("revthin_qrun_lany_multi_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--label-any", "be", "--label-any", "ops", "--json"])
case("revthin_qrun_lany_override_toon", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "any_fe", "--label-any", "be", "--format", "toon"])
case("revthin_qrun_lany_empty_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--label-any", "nope", "--json"])
case("revthin_qrun_lany_tty", _RT_QRUN_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--label-any", "fe"])

# query run --priority-max
case("revthin_qrun_pmax_text", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--priority-max", "1"])
case("revthin_qrun_pmax_zero_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--priority-max", "0", "--json"])
case("revthin_qrun_pmax_override_toon", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "pmax1", "--priority-max", "4", "--format", "toon"])
case("revthin_qrun_pmax_gt_min_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--priority-min", "3", "--priority-max", "1", "--json"])
case("revthin_qrun_pmax_invalid_5", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--priority-max", "5", "--json"])
case("revthin_qrun_pmax_overflow_256", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--priority-max", "256"])

# query run --unassigned
case("revthin_qrun_unassigned_text", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--unassigned"])
case("revthin_qrun_unassigned_override_json", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "assigned", "--unassigned", "--json"])
case("revthin_qrun_unassigned_toon", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--unassigned", "--format", "toon"])
case("revthin_qrun_unassigned_contradict", _RT_QRUN_BUNDLE, ["@bundle", "query", "run", "all", "--assignee", "alice", "--unassigned", "--json"])
case("revthin_qrun_unassigned_tty", _RT_QRUN_BUNDLE, ["@bundle", "@tty", "query", "run", "all", "--unassigned"])

# ============================================================================
# GROUP 8: query save (13 options, 4-5 cases each, zero DBs!)
# ============================================================================
# Filter-persisted value options (5 options)
for _opt, _tag, _val1, _val2 in (
    ("--desc-contains", "desc", "stack", "quote\"it"),
    ("--notes-contains", "notes", "trace", "line2"),
    ("--title-contains", "title", "bug", "%_\\"),
):
    case(f"revthin_qsave_{_tag}_text", _RT_OPEN, ["query", "save", f"q_{_tag}_t", _opt, _val1])
    case(f"revthin_qsave_{_tag}_json", _RT_OPEN, ["query", "save", f"q_{_tag}_j", _opt, _val2, "--description", "saved", "--json"])
    case(f"revthin_qsave_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "query", "save", f"q_{_tag}_n", _opt, _val1])
    case(f"revthin_qsave_{_tag}_q", _RT_OPEN, ["query", "save", f"q_{_tag}_q", _opt, _val1, "-q"])
    case(f"revthin_qsave_{_tag}_nodb", _RT_OPEN, ["query", "save", f"q_{_tag}_e", _opt, _val1, "--no-db", "--json"])

# Repeatable filter-persisted options (3 options)
for _opt, _tag, _val1, _val2 in (
    ("--exclude-label", "excl", "fe", "be"),
    ("--id", "id", "a-1", "a-2"),
    ("--label-any", "lany", "fe", "urgent"),
):
    case(f"revthin_qsave_{_tag}_text", _RT_OPEN, ["query", "save", f"q_{_tag}_t", _opt, _val1])
    case(f"revthin_qsave_{_tag}_multi_json", _RT_OPEN, ["query", "save", f"q_{_tag}_m", _opt, _val1, _opt, _val2, "--json"])
    case(f"revthin_qsave_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "query", "save", f"q_{_tag}_n", _opt, _val1])
    case(f"revthin_qsave_{_tag}_tty", _RT_OPEN, ["@tty", "query", "save", f"q_{_tag}_y", _opt, _val1])
    case(f"revthin_qsave_{_tag}_q", _RT_OPEN, ["query", "save", f"q_{_tag}_q", _opt, _val1, "-q"])

# Boolean filter-persisted option: --deferred
case("revthin_qsave_deferred_text", _RT_OPEN, ["query", "save", "q_def_t", "--deferred"])
case("revthin_qsave_deferred_json", _RT_OPEN, ["query", "save", "q_def_j", "--deferred", "--description", "incl deferred", "--json"])
case("revthin_qsave_deferred_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "query", "save", "q_def_n", "--deferred"])
case("revthin_qsave_deferred_tty", _RT_OPEN, ["@tty", "query", "save", "q_def_y", "--deferred"])
case("revthin_qsave_deferred_q", _RT_OPEN, ["query", "save", "q_def_q", "--deferred", "-q"])

# Output-only (non-persisted) options on query save: --fields, --long, --pretty, --stats, --tree, --wrap
case("revthin_qsave_fields_text", _RT_OPEN, ["query", "save", "q_fld_t", "--fields", "id,title"])
case("revthin_qsave_fields_bogus_json", _RT_OPEN, ["query", "save", "q_fld_j", "--fields", "bogus_not_checked", "--json"])
case("revthin_qsave_fields_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "query", "save", "q_fld_n", "--fields", "id"])
case("revthin_qsave_fields_q", _RT_OPEN, ["query", "save", "q_fld_q", "--fields", "id", "-q"])
case("revthin_qsave_fields_missing", _RT_OPEN, ["query", "save", "q_fld_e", "--fields"])

for _opt, _tag in (
    ("--long", "long"),
    ("--pretty", "pretty"),
    ("--stats", "stats"),
    ("--tree", "tree"),
    ("--wrap", "wrap"),
):
    case(f"revthin_qsave_{_tag}_text", _RT_OPEN, ["query", "save", f"q_{_tag}_t", _opt])
    case(f"revthin_qsave_{_tag}_json", _RT_OPEN, ["query", "save", f"q_{_tag}_j", _opt, "--json"])
    case(f"revthin_qsave_{_tag}_toon", _RT_OPEN, ["@BR_OUTPUT_FORMAT=toon", "query", "save", f"q_{_tag}_n", _opt])
    case(f"revthin_qsave_{_tag}_fjson", _RT_OPEN, ["query", "save", f"q_{_tag}_f", _opt, "--format", "json"])
    case(f"revthin_qsave_{_tag}_q", _RT_OPEN, ["query", "save", f"q_{_tag}_q", _opt, "-q"])

# ============================================================================
# GROUP 9: Misc Commands (6 options)
# ============================================================================
# delete --reason (8 cases)
case("revthin_del_reason_text", _RT_DEL_DEPS, ["delete", "a-3", "--reason", "duplicate of a-1"])
case("revthin_del_reason_json", _RT_DEL_DEPS, ["delete", "a-3", "--reason", "obsolete", "--json"])
case("revthin_del_reason_toon", _RT_DEL_DEPS, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-3", "--reason", "cleanup"])
case("revthin_del_reason_empty", _RT_DEL_DEPS, ["delete", "a-3", "--reason", "", "--json"])
case("revthin_del_reason_dry", _RT_DEL_DEPS, ["delete", "a-3", "--reason", "preview only", "--dry-run", "--json"])
case("revthin_del_reason_hard", _RT_DEL_DEPS, ["delete", "a-3", "--reason", "purge", "--hard", "--json"])
case("revthin_del_reason_force_q", _RT_DEL_DEPS, ["delete", "a-1", "--reason", "force remove", "--force", "-q"])
case("revthin_del_reason_cascade_tty", _RT_DEL_DEPS, ["@tty", "delete", "a-1", "--reason", "cascade why", "--cascade"])

# label remove --label (8 cases)
case("revthin_lrm_label_text", _RT_LABELS, ["label", "remove", "a-1", "--label", "fe"])
case("revthin_lrm_label_comma_json", _RT_LABELS, ["label", "remove", "a-1", "--label", "fe,be", "--json"])
case("revthin_lrm_label_multi_json", _RT_LABELS, ["label", "remove", "a-1", "a-2", "--label", "fe", "--label", "ops", "--json"])
case("revthin_lrm_label_notfound_toon", _RT_LABELS, ["@BR_OUTPUT_FORMAT=toon", "label", "remove", "a-1", "--label", "missing"])
case("revthin_lrm_label_dup_json", _RT_LABELS, ["label", "remove", "a-1", "--label", "fe", "--label", "fe", "--json"])
case("revthin_lrm_label_tty", _RT_LABELS, ["@tty", "label", "remove", "a-1", "--label", "fe"])
case("revthin_lrm_label_q", _RT_LABELS, ["label", "remove", "a-1", "--label", "fe", "-q"])
case("revthin_lrm_label_empty_err", _RT_LABELS, ["label", "remove", "a-1", "--label", "", "--json"])

# audit record --exit-code (7 cases; never non-stdin + valid kind which mints PID-hashed ID)
_RT_AREC_IN = _rt_json.dumps({"id": "int-rt-1", "kind": "tool_call", "exit_code": 7}, separators=(",", ":"))
case("revthin_arec_exit_zero_text", ONE, [f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code", "0"])
case("revthin_arec_exit_neg_eq_json", ONE, [f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code=-1", "--json"])
case("revthin_arec_exit_max_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code", "2147483647"])
case("revthin_arec_exit_min_q", ONE, [f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code=-2147483648", "-q"])
case("revthin_arec_exit_nokind_err", ONE, ["audit", "record", "--exit-code", "0", "--json"])
case("revthin_arec_exit_space_neg_err", ONE, [f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code", "-1"])
case("revthin_arec_exit_overflow_err", ONE, [f"@stdin={_RT_AREC_IN}", "audit", "record", "--stdin", "--exit-code", "2147483648"])

# init --backend (7 cases)
case("revthin_init_backend_text", _RT_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend", "sqlite"])
case("revthin_init_backend_prefix_json", _RT_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend", "postgres", "--prefix", "myp", "--json"])
case("revthin_init_backend_toon", _RT_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init", "--backend", "custom"])
case("revthin_init_backend_q", _RT_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend", "sqlite", "-q"])
case("revthin_init_backend_tty", _RT_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@COLUMNS=60", "init", "--backend", "sqlite"])
case("revthin_init_backend_force_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", "init", "--backend", "sqlite", "--force", "--json"])
case("revthin_init_backend_missing", _RT_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend"])

# upgrade --check (5 cases)
case("revthin_upg_check_text", ONE, ["upgrade", "--check"])
case("revthin_upg_check_json", ONE, ["upgrade", "--check", "--json"])
case("revthin_upg_check_q", ONE, ["upgrade", "--check", "-q"])
case("revthin_upg_check_dry_json", ONE, ["upgrade", "--check", "--dry-run", "--json"])
case("revthin_upg_check_dup_err", ONE, ["upgrade", "--check", "--check"])

# upgrade --force (5 cases)
case("revthin_upg_force_text", ONE, ["upgrade", "--force"])
case("revthin_upg_force_json", ONE, ["upgrade", "--force", "--json"])
case("revthin_upg_force_q", ONE, ["upgrade", "--force", "-q"])
case("revthin_upg_force_ver_json", ONE, ["upgrade", "--force", "--version", "0.7.6", "--json"])
case("revthin_upg_force_dup_err", ONE, ["upgrade", "--force", "--force"])

# ============================================================================
# GROUP 10: doctor (5 options, 6-7 cases each)
# ============================================================================
# doctor --allow-repeated-repair (7 cases)
case("revthin_doc_allowrep_nodb_text", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--allow-repeated-repair"])
case("revthin_doc_allowrep_nodb_json", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--allow-repeated-repair", "--json"])
case("revthin_doc_allowrep_nodb_q", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--allow-repeated-repair", "-q"])
case("revthin_doc_allowrep_nowsp_json", _RT_NO_BEADS, ["@bundle", "doctor", "--repair", "--allow-repeated-repair", "--json"])
case("revthin_doc_allowrep_v20_json", _rt_doc_db("version_20", ONE), ["@bundle", "doctor", "--repair", "--allow-repeated-repair", "--json"])
case("revthin_doc_allowrep_preserv_json", _rt_doc_db("clean", ONE, extra=_RT_PRESERV_MARKER),
     ["@bundle", "doctor", "--repair", "--allow-repeated-repair", "--json"])
case("revthin_doc_allowrep_preserv_nodb_json", _rt_doc_db("clean", ONE, extra=_RT_PRESERV_MARKER),
     ["@bundle", "doctor", "--repair", "--allow-repeated-repair", "--no-db", "--json"])

# doctor --include-db (6 cases)
case("revthin_doc_incdb_nobundle_json", ONE, ["doctor", "--include-db", "--json"])
case("revthin_doc_incdb_conflict_repair", ONE, ["doctor", "--bundle", "out.tar.gz", "--include-db", "--repair"])
case("revthin_doc_incdb_conflict_quick", ONE, ["doctor", "--bundle", "out.tar.gz", "--include-db", "--quick"])
case("revthin_doc_incdb_nowsp_json", _RT_NO_BEADS, ["@bundle", "doctor", "--bundle", "out.tar.gz", "--include-db", "--json"])
case("revthin_doc_incdb_exists_text", bundle(root={"out.tar.gz": "old"}, **{"issues.jsonl": ONE}),
     ["@bundle", "doctor", "--bundle", "out.tar.gz", "--include-db"])
case("revthin_doc_incdb_noparent_q", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "--include-db", "-q"])

# doctor --only (6 cases)
case("revthin_doc_only_text", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--only", "fm-configs-gitignore-leaking-beads"])
case("revthin_doc_only_comma_json", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--only", "fm-a,fm-b", "--json"])
case("revthin_doc_only_multi_quick", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--only", "fm-a", "fm-b", "--quick", "--json"])
case("revthin_doc_only_repeat_q", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--only", "fm-a", "--only", "fm-b", "-q"])
case("revthin_doc_only_rep_v20_dry", _rt_doc_db("version_20", ONE), ["@bundle", "doctor", "--repair", "--dry-run", "--only", "fm-a", "--json"])
case("revthin_doc_only_missing_err", ONE, ["doctor", "--only"])

# doctor --skip (6 cases)
case("revthin_doc_skip_text", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--skip", "fm-configs-gitignore-leaking-beads"])
case("revthin_doc_skip_comma_json", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--skip", "fm-a,fm-b", "--json"])
case("revthin_doc_skip_multi_quick", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--skip", "fm-a", "fm-b", "--quick", "--json"])
case("revthin_doc_skip_repeat_q", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--skip", "fm-a", "--skip", "fm-b", "-q"])
case("revthin_doc_skip_rep_v20_dry", _rt_doc_db("version_20", ONE), ["@bundle", "doctor", "--repair", "--dry-run", "--skip", "fm-a", "--json"])
case("revthin_doc_skip_missing_err", ONE, ["doctor", "--skip"])

# doctor --unsafe-auto-fix (6 cases)
case("revthin_doc_unsafe_text", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--unsafe-auto-fix"])
case("revthin_doc_unsafe_json", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--unsafe-auto-fix", "--json"])
case("revthin_doc_unsafe_quick_json", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--unsafe-auto-fix", "--quick", "--json"])
case("revthin_doc_unsafe_q", _RT_HEALTHY_NODB, ["@bundle", "doctor", "--no-db", "--unsafe-auto-fix", "-q"])
case("revthin_doc_unsafe_rep_v20_dry", _rt_doc_db("version_20", ONE), ["@bundle", "doctor", "--repair", "--dry-run", "--unsafe-auto-fix", "--json"])
case("revthin_doc_unsafe_dup_err", ONE, ["doctor", "--unsafe-auto-fix", "--unsafe-auto-fix"])
