# S28: `lint`, `orphans`, `changelog`, and `vcs-status`.
import zlib as _linted_zlib


def _linted_git_obj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _linted_zlib.compress(raw).hex()


_L_TREE_SHA, _L_TREE_PATH, _L_TREE_DATA = _linted_git_obj("tree", b"")
_L_COMMIT_BODY = (
    f"tree {_L_TREE_SHA}\n"
    f"author Test <t@example.com> 1769904000 +0000\n"
    f"committer Test <t@example.com> 1769904000 +0000\n"
    f"\n"
    f"Fix a-1\n"
).encode()
_L_COMMIT_SHA, _L_COMMIT_PATH, _L_COMMIT_DATA = _linted_git_obj("commit", _L_COMMIT_BODY)

_L_MIX = jsonl(
    issue("a-1", title='Bug "q" \\ é', issue_type="bug", priority=1, created_at="2026-01-02T00:00:00Z"),
    issue("a-1.1", title="Bug ac only", issue_type="bug", priority=1, created_at="2026-01-03T00:00:00Z", acceptance_criteria="verified"),
    issue("a-2", title="Bug complete", issue_type="bug", priority=2, description="## Steps to Reproduce\n1. run\n", acceptance_criteria="ok"),
    issue("a-3", title="Task missing", issue_type="task", priority=0),
    issue("a-4", title="Task heading", issue_type="task", description="## Acceptance Criteria:\n- done\n"),
    issue("a-5", title="Feature missing", issue_type="feature", priority=2, created_at="2026-01-04T00:00:00Z"),
    issue("a-6", title="Feature ok", issue_type="feature", acceptance_criteria="works"),
    issue("a-7", title="Epic missing", issue_type="epic", priority=3),
    issue("a-8", title="Epic ok", issue_type="epic", description="### success criteria ###\nShip it\n"),
    issue("a-9", title="Chore ok", issue_type="chore"),
    issue("a-10", title="Docs ok", issue_type="docs"),
    issue("a-11", title="Question ok", issue_type="question"),
    issue("a-12", title="Custom type", issue_type="refactor"),
    issue("a-13", title="InProg task", issue_type="task", status="in_progress"),
    issue("a-14", title="Blocked task", issue_type="task", status="blocked"),
    issue("a-15", title="Closed task", issue_type="task", status="closed", closed_at="2026-02-01T00:00:00Z"),
    issue("a-16", title="Deferred task", issue_type="task", status="deferred"),
    issue("a-17", title="Tombstone task", issue_type="task", status="tombstone", closed_at="2026-02-01T00:00:00Z"),
    issue("a-18", title="Template task", issue_type="task", is_template=True),
    issue("a-19", title="Wisp task", issue_type="task", ephemeral=True),
    issue("a-20", title="Custom status", issue_type="task", status="review"),
    issue("a-21", title="Done alias", issue_type="task", status="done", closed_at="2026-02-02T00:00:00Z"),
)

_L_CLEAN = jsonl(issue("a-1", issue_type="chore"))
_L_CTRL = jsonl(issue("a-1", title="hi\x1b[31m\n\t\r\x7f\u0085", issue_type="task"))
_L_NO_BEADS = json.dumps({".beads": "not-a-dir"})
_L_GIT_COMMON = {
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _L_COMMIT_SHA + "\n",
    ".git/refs/tags/v1": _L_COMMIT_SHA + "\n",
    _L_TREE_PATH: _L_TREE_DATA,
    _L_COMMIT_PATH: _L_COMMIT_DATA,
}
_L_REAL_GIT = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": jsonl(
        issue("a-1", title="Open bug", issue_type="bug", status="open"),
        issue("a-2", title="Old closed", issue_type="bug", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-15T00:00:00Z", closed_at="2026-01-15T00:00:00Z"),
        issue("a-3", title="New closed", issue_type="feature", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-02-05T00:00:00Z", closed_at="2026-02-05T00:00:00Z"),
    ),
    **_L_GIT_COMMON,
})
_L_GIT_CLOSED_ONLY = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": jsonl(
        issue("a-1", title="Closed", status="closed", closed_at=T),
        issue("a-2", title="Template", status="open", is_template=True),
        issue("a-3", title="Tomb", status="tombstone", closed_at=T),
    ),
    **_L_GIT_COMMON,
})
_L_CLEAN_DB = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": ONE,
    ".beads/beads.db": "stored:clean/beads.db@9050fcbc",
    ".beads/beads.db-fsqlite-ns-gate": "stored:clean/beads.db-fsqlite-ns-gate@e3b0c442",
    ".beads/beads.db-fsqlite-ns-use": "stored:clean/beads.db-fsqlite-ns-use@8e7d06ac",
    ".beads/beads.db-shm": "stored:clean/beads.db-shm@dc0fa692",
    ".beads/beads.db-wal": "stored:clean/beads.db-wal@f762bc10",
    ".beads/beads.db-wal-cert": "stored:clean/beads.db-wal-cert@1d94f041",
    ".beads/beads.db.fsqlite-migration-state": "stored:clean/beads.db.fsqlite-migration-state@2cc30aa1",
})

# ---- S28.1 - S28.4: `lint`
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"linted_lint_{how}", _L_MIX, ["lint"] + words)
    case(f"linted_lint_no_db_{how}", _L_MIX, ["lint", "--no-db"] + words)
    case(f"linted_lint_empty_{how}", "", ["lint"] + words)
    case(f"linted_lint_clean_{how}", _L_CLEAN, ["lint"] + words)
    case(f"linted_lint_one_warn_{how}", ONE, ["lint"] + words)
    case(f"linted_lint_ctrl_{how}", _L_CTRL, ["lint"] + words)
    case(f"linted_lint_bad_line_{how}", ONE + "{\n", ["lint"] + words)
    case(f"linted_lint_ids_{how}", _L_MIX, ["lint", "a-15", "a-1.1", "a-1", "a-1", "a-17", "a-18"] + words)

case("linted_lint_quiet_warn", _L_MIX, ["lint", "-q"])
case("linted_lint_quiet_clean", _L_CLEAN, ["lint", "-q"])
case("linted_lint_quiet_json", _L_MIX, ["lint", "-q", "--json"])
case("linted_lint_no_beads", _L_NO_BEADS, ["@bundle", "lint", "--json"])
case("linted_lint_robot", ONE, ["lint", "--robot"])

# Filters: --type / -t and --status / -s
for kind in ("bug", "task", "feature", "epic", "chore", "docs", "question"):
    case(f"linted_lint_type_{kind}", _L_MIX, ["lint", "-t", kind, "--json"])
case("linted_lint_type_upper", _L_MIX, ["lint", "--type", "BUG", "--json"])
case("linted_lint_type_bad", _L_MIX, ["lint", "-t", "refactor", "--json"])
case("linted_lint_type_spaces", _L_MIX, ["lint", "-t", " bug ", "--json"])
case("linted_lint_type_kelvin", ONE, ["lint", "-t", "tas\u212a", "--json"])

for name, st in (
    ("open", "open"), ("in_progress", "in_progress"), ("inprogress", "inprogress"),
    ("closed", "closed"), ("deferred", "deferred"), ("tombstone", "tombstone"),
    ("all", "all"), ("all_upper", " ALL "), ("open_spaces", " open "),
    ("empty", ""), ("spaces", "  "), ("custom", "review"),
    ("done", "done"), ("unknown", "bogus"),
):
    case(f"linted_lint_status_{name}", _L_MIX, ["lint", "-s", st, "--json"])
case("linted_lint_status_and_type", _L_MIX, ["lint", "-t", "task", "-s", "closed", "--json"])
case("linted_lint_status_kelvin", _L_MIX, ["lint", "-s", "bloc\u212aed", "--json"])

# Explicit IDs edge cases
case("linted_lint_ids_upper", _L_MIX, ["lint", "A-1", "--json"])
case("linted_lint_ids_ignores_filter", _L_MIX, ["lint", "a-1", "-t", "custom", "-s", "closed", "--json"])
case("linted_lint_ids_missing", _L_MIX, ["lint", "a-999", "--json"])
case("linted_lint_ids_wisp", _L_MIX, ["lint", "a-19", "--json"])
case("linted_lint_ids_no_db", _L_MIX, ["lint", "a-1", "--no-db", "--json"])
case("linted_lint_ids_partial", ONE, ["lint", "1", "--json"])

# Markdown heading, fence, and acceptance_criteria rules (each rule on both sides)
_L_MD = jsonl(
    issue("a-1", issue_type="bug", acceptance_criteria="fix works"),
    issue("a-2", issue_type="epic", acceptance_criteria="epic done"),
    issue("a-3", issue_type="task", acceptance_criteria="\u2003 \t\r\n"),
    issue("a-4", issue_type="task", description="# acceptance criteria\n- ok"),
    issue("a-5", issue_type="task", description="###### Acceptance Criteria\n- ok"),
    issue("a-6", issue_type="task", description="####### Acceptance Criteria\n- nope"),
    issue("a-7", issue_type="task", description="   ## Acceptance Criteria\n- ok"),
    issue("a-8", issue_type="task", description="    ## Acceptance Criteria\n- nope"),
    issue("a-9", issue_type="task", description="##\tAcceptance Criteria\t###\n- ok"),
    issue("a-10", issue_type="task", description="##Acceptance Criteria\n- nope"),
    issue("a-11", issue_type="task", description="## Acceptance Criteria###\n- nope"),
    issue("a-12", issue_type="task", description="## Acceptance Criteria : ###\n- ok"),
    issue("a-13", issue_type="task", description="## Acceptance Criteria::\n- nope"),
    issue("a-14", issue_type="task", description="## Acceptance Criteria:\r\n- ok\r\n"),
    issue("a-15", issue_type="task", description="## Acceptance Criteria\r- nope"),
    issue("a-16", issue_type="task", description="## Acceptance Criteria\n\u2003 \t\n"),
    issue("a-17", issue_type="task", description="## Acceptance Criteria\n### Sub\nbody"),
    issue("a-18", issue_type="task", description="## Acceptance Criteria\n### Sub\n"),
    issue("a-19", issue_type="task", description="## Acceptance Criteria\n## Next\nbody"),
    issue("a-20", issue_type="task", description="### Acceptance Criteria\n## Next\nbody"),
    issue("a-21", issue_type="task", description="## Acceptance Criteria\n## Other\n## Acceptance Criteria\nbody"),
    issue("a-22", issue_type="task", description="## Acceptance Criteria\n    indented body"),
    issue("a-23", issue_type="task", description="```md\n## Acceptance Criteria\nbody\n```"),
    issue("a-24", issue_type="task", description="~~~md\n## Acceptance Criteria\nbody\n~~~"),
    issue("a-25", issue_type="task", description="``` a`b\n## Acceptance Criteria\nbody\n```"),
    issue("a-26", issue_type="task", description="```\n~~~\n## Acceptance Criteria\nbody\n```"),
    issue("a-27", issue_type="task", description="````\n```\n## Acceptance Criteria\nbody\n````"),
    issue("a-28", issue_type="task", description="```\n````\n## Acceptance Criteria\nbody"),
    issue("a-29", issue_type="task", description="```\n    ```\n## Acceptance Criteria\nbody"),
    issue("a-30", issue_type="task", description="## Acceptance Criteria\n```\ncode\n```"),
    issue("a-31", issue_type="task", description="## Acceptance Criteria\n```\n```"),
    issue("a-32", issue_type="task", description="## Acceptance Criteria\n```\n```info\n```"),
    issue("a-33", issue_type="task", description="We need acceptance criteria.\n> ## Acceptance Criteria\n> body"),
    issue("a-34", issue_type="task", description="## ##\nbody"),
    issue("a-35", issue_type="bug", description="## Steps to Reproduce\n1. go\n## Acceptance Criteria\n- ok"),
    issue("a-36", issue_type="epic", description="## Success Criteria\n- ship"),
)
case("linted_lint_md_rules", _L_MD, ["lint", "--json"])
case("linted_lint_md_rules_text", _L_MD, ["lint"])

# Format / TTY for lint
case("linted_lint_text_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint"])
case("linted_lint_text_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "lint"])
case("linted_lint_text_tty", ONE, ["@tty", "lint"])
case("linted_lint_json_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint", "--json"])
case("linted_lint_json_tty", ONE, ["@tty", "lint", "--json"])
case("linted_lint_quiet_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "lint", "-q"])
case("linted_lint_quiet_tty", ONE, ["@tty", "lint", "-q"])

# ---- S28.5: `orphans`
case("linted_orphans_text", ONE, ["orphans"])
case("linted_orphans_json", ONE, ["orphans", "--json"])
case("linted_orphans_robot", ONE, ["orphans", "--robot"])
case("linted_orphans_empty_text", "", ["orphans"])
case("linted_orphans_empty_json", "", ["orphans", "--json"])
case("linted_orphans_no_db", ONE, ["orphans", "--no-db", "--json"])
case("linted_orphans_quiet", ONE, ["orphans", "-q"])
case("linted_orphans_quiet_json", ONE, ["orphans", "-q", "--json"])
case("linted_orphans_quiet_robot", ONE, ["orphans", "-q", "--robot"])
case("linted_orphans_details", ONE, ["orphans", "--details"])
case("linted_orphans_fix", ONE, ["orphans", "--fix"])
case("linted_orphans_fix_json", ONE, ["orphans", "--fix", "--json"])
case("linted_orphans_fix_robot", ONE, ["orphans", "--fix", "--robot"])
case("linted_orphans_fix_quiet", ONE, ["orphans", "--fix", "-q"])
case("linted_orphans_fix_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--fix"])
case("linted_orphans_fix_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "orphans", "--fix"])
case("linted_orphans_no_beads_text", _L_NO_BEADS, ["@bundle", "orphans"])
case("linted_orphans_no_beads_json", _L_NO_BEADS, ["@bundle", "orphans", "--json"])
case("linted_orphans_no_beads_fix_json", _L_NO_BEADS, ["@bundle", "orphans", "--fix", "--json"])
case("linted_orphans_bad_line", ONE + "{\n", ["orphans", "--json"])
case("linted_orphans_word", ONE, ["orphans", "extra"])
case("linted_orphans_text_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans"])
case("linted_orphans_text_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "orphans"])
case("linted_orphans_text_tty", ONE, ["@tty", "orphans"])
case("linted_orphans_json_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "--json"])
case("linted_orphans_robot_tty", ONE, ["@tty", "orphans", "--robot"])
case("linted_orphans_quiet_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "orphans", "-q"])
case("linted_orphans_quiet_tty", ONE, ["@tty", "orphans", "-q"])
case("linted_orphans_git_closed_text", _L_GIT_CLOSED_ONLY, ["@bundle", "orphans"])
case("linted_orphans_git_closed_json", _L_GIT_CLOSED_ONLY, ["@bundle", "orphans", "--json"])
case("linted_orphans_git_text", _L_REAL_GIT, ["@bundle", "orphans"])
case("linted_orphans_git_json", _L_REAL_GIT, ["@bundle", "orphans", "--json"])
case("linted_orphans_git_details", _L_REAL_GIT, ["@bundle", "orphans", "--details"])

# ---- S28.6 - S28.7: `changelog`
_L_CL = jsonl(
    issue("a-1", title='Fix "q" \\ crash', issue_type="bug", priority=2, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-10T00:00:00Z", closed_at="2026-01-10T00:00:00+05:30"),
    issue("a-1.1", title="Newer bug", issue_type="bug", priority=2, status="closed", created_at="2026-01-02T00:00:00Z", updated_at="2026-01-10T00:00:00.1234Z", closed_at="2026-01-10T00:00:00.1234Z"),
    issue("a-2", title="Top feature", issue_type="feature", priority=0, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:20.499999999Z", closed_at="2026-09-20T14:13:20.499999999Z"),
    issue("a-3", title="Exact feature", issue_type="feature", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:20.500Z", closed_at="2026-09-20T14:13:20.500Z"),
    issue("a-4", title="Done no closed_at", issue_type="refactor", priority=3, status="done", created_at="2026-01-01T00:00:00Z", updated_at="2026-03-01T05:30:00.12+05:30"),
    issue("a-5", title="Chore today", issue_type="chore", priority=4, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-21T17:00:00Z", closed_at="2026-09-21T17:00:00Z"),
    issue("a-6", title="Docs now", issue_type="docs", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-21T14:13:20Z", closed_at="2026-09-21T14:13:20Z"),
    issue("a-7", title="Question tmrw", issue_type="question", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-22T09:00:00Z", closed_at="2026-09-22T09:00:00Z"),
    issue("a-8", title="Epic nextwk", issue_type="epic", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-28T09:00:00Z", closed_at="2026-09-28T09:00:00Z"),
    issue("a-9", title="Task yest", issue_type="task", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T09:00:00Z", closed_at="2026-09-20T09:00:00Z"),
    issue("a-10", title="Task before yest", issue_type="task", priority=1, status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T08:59:59Z", closed_at="2026-09-20T08:59:59Z"),
    issue("a-11", title="Ctrl\x1b[31m\n\t", issue_type="\x1bcustom", priority=2, status="closed", created_at="2024-01-01T00:00:00Z", updated_at="2024-02-29T09:00:00Z", closed_at="2024-02-29T09:00:00Z"),
    issue("a-12", title="Open ignored", issue_type="task", status="open"),
    issue("a-13", title="Template ignored", issue_type="task", status="closed", is_template=True, closed_at="2026-01-05T00:00:00Z"),
    issue("a-14", title="Tomb ignored", issue_type="task", status="tombstone", closed_at="2026-01-05T00:00:00Z"),
    issue("a-15", title="Wisp ignored", issue_type="task", status="closed", ephemeral=True, closed_at="2026-01-05T00:00:00Z"),
)

case("linted_changelog_json", _L_CL, ["changelog", "--json"])
case("linted_changelog_text", _L_CL, ["changelog"])
case("linted_changelog_robot", _L_CL, ["changelog", "--robot"])
case("linted_changelog_empty_json", "", ["changelog", "--json"])
case("linted_changelog_empty_text", "", ["changelog"])
case("linted_changelog_only_open", ONE, ["changelog", "--json"])
case("linted_changelog_no_db_json", _L_CL, ["changelog", "--no-db", "--json"])
case("linted_changelog_no_db_text", _L_CL, ["changelog", "--no-db"])
case("linted_changelog_clean_db_json", _L_CLEAN_DB, ["@bundle", "changelog", "--json"])
case("linted_changelog_quiet", _L_CL, ["changelog", "-q"])
case("linted_changelog_quiet_json", _L_CL, ["changelog", "-q", "--json"])
case("linted_changelog_quiet_robot", _L_CL, ["changelog", "-q", "--robot"])
case("linted_changelog_clock_frac", _L_CL, ["@clock=1790000000.123456789", "changelog", "--json"])
case("linted_changelog_bad_line", ONE + "{\n", ["changelog", "--json"])
case("linted_changelog_no_beads", _L_NO_BEADS, ["@bundle", "changelog", "--json"])
case("linted_changelog_word", ONE, ["changelog", "extra"])

# --since forms
case("linted_changelog_since_rfc_json", _L_CL, ["changelog", "--since", "2026-09-20T14:13:20.500Z", "--json"])
case("linted_changelog_since_rfc_text", _L_CL, ["changelog", "--since", "2026-09-20T14:13:20.500Z"])
case("linted_changelog_since_offset", _L_CL, ["changelog", "--since", "2026-03-01T00:00:00-05:00:00", "--json"])
case("linted_changelog_since_space_z", _L_CL, ["changelog", "--since", "2026-03-01 00:00:00z", "--json"])
case("linted_changelog_since_date", _L_CL, ["changelog", "--since", "2026-09-20", "--json"])
case("linted_changelog_since_leap_ok", _L_CL, ["changelog", "--since", "2024-02-29", "--json"])
case("linted_changelog_since_leap_bad", _L_CL, ["changelog", "--since", "2026-02-29", "--json"])
case("linted_changelog_since_rel_days", _L_CL, ["@clock=1790000000.5", "changelog", "--since=-1d", "--json"])
case("linted_changelog_since_rel_hours", _L_CL, ["changelog", "--since", "+1h", "--json"])
case("linted_changelog_since_rel_mins", _L_CL, ["changelog", "--since=-60m", "--json"])
case("linted_changelog_since_rel_weeks", _L_CL, ["changelog", "--since=-1w", "--json"])
case("linted_changelog_since_rel_zero_plus", _L_CL, ["changelog", "--since", "+0d", "--json"])
case("linted_changelog_since_rel_zero_minus", _L_CL, ["changelog", "--since=-0d", "--json"])
case("linted_changelog_since_pre_1970", _L_CL, ["changelog", "--since", "1969-12-31T23:59:59Z", "--json"])
case("linted_changelog_since_rel_pre_1970", _L_CL, ["changelog", "--since=-30000d", "--json"])
case("linted_changelog_since_today", _L_CL, ["changelog", "--since", "today", "--json"])
case("linted_changelog_since_yesterday", _L_CL, ["changelog", "--since", "yesterday", "--json"])
case("linted_changelog_since_tomorrow", _L_CL, ["changelog", "--since", "tomorrow", "--json"])
case("linted_changelog_since_next_week", _L_CL, ["changelog", "--since", "next-week", "--json"])
case("linted_changelog_since_nextweek_upper", _L_CL, ["changelog", "--since", "NEXTWEEK", "--json"])
case("linted_changelog_since_trim_ctrl_text", _L_CL, ["changelog", "--since", " 2026-09-20\n"])
case("linted_changelog_since_trim_ctrl_json", _L_CL, ["changelog", "--since", " 2026-09-20\n", "--json"])
case("linted_changelog_since_bad", _L_CL, ["changelog", "--since", "bogus", "--json"])
case("linted_changelog_since_empty", _L_CL, ["changelog", "--since", "", "--json"])
case("linted_changelog_since_bad_unit", _L_CL, ["changelog", "--since=-1y", "--json"])
case("linted_changelog_since_nosign", _L_CL, ["changelog", "--since", "1d", "--json"])
case("linted_changelog_since_nonzero_sec", _L_CL, ["changelog", "--since", "2026-03-01T00:00:00+00:00:01", "--json"])
case("linted_changelog_since_overflow", _L_CL, ["changelog", "--since=+9999999999999999999d", "--json"])
case("linted_changelog_since_underflow", _L_CL, ["changelog", "--since=-99999999999d", "--json"])
case("linted_changelog_since_dash_arg", _L_CL, ["changelog", "--since", "-1d", "--json"])

# --since-tag / --since-commit, conflicts, and .git
case("linted_changelog_since_tag_no_git", _L_CL, ["changelog", "--since-tag", "v1", "--json"])
case("linted_changelog_since_commit_no_git", _L_CL, ["changelog", "--since-commit", "abc1234", "--json"])
case("linted_changelog_since_tag_dash", _L_CL, ["changelog", "--since-tag=-v1", "--json"])
case("linted_changelog_since_commit_dash", _L_CL, ["changelog", "--since-commit=-HEAD", "--json"])
case("linted_changelog_since_tag_nodb", _L_CL, ["changelog", "--since-tag", "v1", "--no-db", "--json"])
case("linted_changelog_conflict_tag", _L_CL, ["changelog", "--since", "today", "--since-tag", "v1"])
case("linted_changelog_conflict_commit", _L_CL, ["changelog", "--since", "today", "--since-commit", "abc"])
case("linted_changelog_conflict_tag_commit", _L_CL, ["changelog", "--since-tag", "v1", "--since-commit", "abc"])
case("linted_changelog_git_plain", _L_REAL_GIT, ["@bundle", "changelog", "--json"])
case("linted_changelog_git_tag", _L_REAL_GIT, ["@bundle", "changelog", "--since-tag", "v1", "--json"])
case("linted_changelog_git_commit", _L_REAL_GIT, ["@bundle", "changelog", "--since-commit", _L_COMMIT_SHA, "--json"])

# Format / TTY for changelog
case("linted_changelog_text_toon", _L_CL, ["@BR_OUTPUT_FORMAT=toon", "changelog"])
case("linted_changelog_text_env_json", _L_CL, ["@BR_OUTPUT_FORMAT=json", "changelog"])
case("linted_changelog_text_tty", _L_CL, ["@tty", "changelog"])
case("linted_changelog_json_toon", _L_CL, ["@BR_OUTPUT_FORMAT=toon", "changelog", "--json"])
case("linted_changelog_robot_tty", _L_CL, ["@tty", "changelog", "--robot"])
case("linted_changelog_quiet_toon", _L_CL, ["@BR_OUTPUT_FORMAT=toon", "changelog", "-q"])
case("linted_changelog_quiet_tty", _L_CL, ["@tty", "changelog", "-q"])

# ---- S28.8: `vcs-status`
case("linted_vcs_text", ONE, ["vcs-status"])
case("linted_vcs_text_tty", ONE, ["@tty", "vcs-status"])
case("linted_vcs_quiet", ONE, ["vcs-status", "-q"])
case("linted_vcs_bad_jsonl_content", ONE + "{\n", ["vcs-status"])
case("linted_vcs_no_jsonl_file", json.dumps({".beads/config.yaml": "issue_prefix: zz\n"}), ["@bundle", "vcs-status"])
case("linted_vcs_ws_other", ONE, ["vcs-status", "--jsonl", ".beads/other.jsonl"])
case("linted_vcs_ws_nested", json.dumps({".beads/issues.jsonl": ONE, ".beads/nested/extra.jsonl": ONE}), ["@bundle", "vcs-status", "--jsonl", ".beads/nested/extra.jsonl"])
case("linted_vcs_ws_in_sub", json.dumps({".beads/issues.jsonl": ONE, "sub/x": ""}), ["@bundle", "@in=sub", "vcs-status"])
case("linted_vcs_ws_sub_rel", json.dumps({".beads/issues.jsonl": ONE, ".beads/extra.jsonl": ONE, "sub/x": ""}), ["@bundle", "@in=sub", "vcs-status", "--jsonl", "../.beads/extra.jsonl"])
case("linted_vcs_ws_missing_text", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("linted_vcs_ws_missing_json", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--json"])
case("linted_vcs_ws_missing_robot", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--robot"])
case("linted_vcs_ws_missing_quiet_json", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "-q", "--json"])
case("linted_vcs_ws_missing_quiet_robot", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "-q", "--robot"])
case("linted_vcs_ext_abs_missing_text", ONE, ["vcs-status", "--jsonl", "/nonexistent_beads_dir_08/a.jsonl", "--allow-external-jsonl"])
case("linted_vcs_ext_abs_missing_json", ONE, ["vcs-status", "--jsonl", "/nonexistent_beads_dir_08/a.jsonl", "--allow-external-jsonl", "--json"])
case("linted_vcs_ext_abs_root_text", ONE, ["vcs-status", "--jsonl", "/a.jsonl", "--allow-external-jsonl"])
case("linted_vcs_ext_denied", ONE, ["vcs-status", "--jsonl", "/a.jsonl", "--json"])
case("linted_vcs_bad_ext", ONE, ["vcs-status", "--jsonl", ".beads/other.txt", "--json"])
case("linted_vcs_bad_ext_robot", ONE, ["vcs-status", "--jsonl", ".beads/other.txt", "--robot"])
case("linted_vcs_git_component", ONE, ["vcs-status", "--jsonl", ".git/a.jsonl", "--allow-external-jsonl", "--json"])
case("linted_vcs_symlink_jsonl", json.dumps({".beads/real.jsonl": ONE, ".beads/issues.jsonl": "link:real.jsonl"}), ["@bundle", "vcs-status"])
case("linted_vcs_dir_jsonl", json.dumps({".beads/issues.jsonl/x": ""}), ["@bundle", "vcs-status"])
case("linted_vcs_unreadable_jsonl", json.dumps({".beads/issues.jsonl": "mode:000:" + ONE}), ["@bundle", "vcs-status"])

# --timeout-ms
case("linted_vcs_timeout_min_text", ONE, ["vcs-status", "--timeout-ms", "25"])
case("linted_vcs_timeout_min_json", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--timeout-ms", "25", "--json"])
case("linted_vcs_timeout_max_text", ONE, ["vcs-status", "--timeout-ms", "30000"])
case("linted_vcs_timeout_max_json", ONE, ["vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--timeout-ms", "30000", "--json"])
case("linted_vcs_timeout_low", ONE, ["vcs-status", "--timeout-ms", "24", "--json"])
case("linted_vcs_timeout_low_robot", ONE, ["vcs-status", "--timeout-ms", "24", "--robot"])
case("linted_vcs_timeout_high", ONE, ["vcs-status", "--timeout-ms", "30001", "--json"])
case("linted_vcs_timeout_low_no_beads", _L_NO_BEADS, ["@bundle", "vcs-status", "--timeout-ms", "1"])
case("linted_vcs_timeout_bad", ONE, ["vcs-status", "--timeout-ms", "abc"])

# --runtime-files
case("linted_vcs_runtime_text", ONE, ["vcs-status", "--runtime-files"])
case("linted_vcs_runtime_tty", ONE, ["@tty", "vcs-status", "--runtime-files"])
case("linted_vcs_runtime_quiet", ONE, ["vcs-status", "--runtime-files", "-q"])
case("linted_vcs_runtime_in_sub", json.dumps({".beads/issues.jsonl": ONE, "sub/x": ""}), ["@bundle", "@in=sub", "vcs-status", "--runtime-files"])
case("linted_vcs_runtime_timeout_min_text", ONE, ["vcs-status", "--runtime-files", "--timeout-ms", "25"])
case("linted_vcs_runtime_timeout_max_text", ONE, ["vcs-status", "--runtime-files", "--timeout-ms", "30000"])
case("linted_vcs_runtime_timeout_low", ONE, ["vcs-status", "--runtime-files", "--timeout-ms", "24"])
case("linted_vcs_runtime_timeout_high", ONE, ["vcs-status", "--runtime-files", "--timeout-ms", "30001"])
case("linted_vcs_runtime_git_dir", json.dumps({".git/.beads/issues.jsonl": ONE}), ["@bundle", "@in=.git", "vcs-status", "--runtime-files"])
case("linted_vcs_runtime_conflict_jsonl", ONE, ["vcs-status", "--runtime-files", "--jsonl", ".beads/issues.jsonl"])
case("linted_vcs_runtime_conflict_ext", ONE, ["vcs-status", "--runtime-files", "--allow-external-jsonl"])

# Missing .beads, CLI, formats, and .git for vcs-status
case("linted_vcs_no_beads", _L_NO_BEADS, ["@bundle", "vcs-status"])
case("linted_vcs_no_beads_robot", _L_NO_BEADS, ["@bundle", "vcs-status", "--robot"])
case("linted_vcs_no_beads_runtime", _L_NO_BEADS, ["@bundle", "vcs-status", "--runtime-files"])
case("linted_vcs_word", ONE, ["vcs-status", "extra"])
case("linted_vcs_text_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("linted_vcs_text_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("linted_vcs_json_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--json"])
case("linted_vcs_quiet_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "vcs-status", "-q"])
case("linted_vcs_quiet_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "vcs-status", "-q"])
case("linted_vcs_git_text", _L_REAL_GIT, ["@bundle", "vcs-status"])
case("linted_vcs_git_runtime", _L_REAL_GIT, ["@bundle", "vcs-status", "--runtime-files"])
case("linted_vcs_git_missing_dir_text", _L_REAL_GIT, ["@bundle", "vcs-status", "--jsonl", ".beads/missing/a.jsonl"])
case("linted_vcs_git_missing_dir_json", _L_REAL_GIT, ["@bundle", "vcs-status", "--jsonl", ".beads/missing/a.jsonl", "--json"])
