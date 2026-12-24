# S85: Round 2 adversarial review of slices 03 (`list-options`), 29 (`filters`), and 34 (`rare-options`):
# every option and option pair deciding which issues come and in what order for `list`, `ready`, `search`, and `blocked`,
# across `--json`, text, CSV, TOON, TTY, `COLUMNS`, `TZ`, `.beads/policy.yaml`, and DB-backed workspaces.
# Every case name starts with `revfilt_`.

_RF_T1 = "2026-01-01T00:00:00Z"
_RF_T2 = "2026-01-02T03:04:05Z"
_RF_T3 = "2026-01-03T00:00:00Z"
_RF_T4 = "2026-01-04T00:00:00Z"
_RF_NOW = "2026-09-21T14:13:20Z"
_RF_BEFORE = "2026-09-21T14:13:19.999999999Z"
_RF_AFTER = "2026-09-21T14:13:20.000000001Z"
_RF_SAME_SEC = "2026-09-21T14:13:20.500Z"
_RF_NEXT_SEC = "2026-09-21T14:13:21Z"
_RF_PAST_TZ = "2026-09-21T19:43:19+05:30"    # 14:13:19Z (< NOW)
_RF_FUT_TZ = "2026-09-21T10:13:21-04:00"     # 14:13:21Z (> NOW)
_RF_EQ_TZ = "2026-09-21T16:13:20+02:00"      # 14:13:20Z (== NOW)

# ---- Shared compact fixtures

# 1. All statuses + custom statuses (ASCII & non-ASCII) + template + wisp + dates + labels + assignees
_RF_ALL = jsonl(
    issue("a-1", title="Alpha open hit", status="open", priority=1, issue_type="bug", assignee="alice",
          labels=["x", "y"], description="desc open \u0130 \u212a \u017f", notes="note open \u212a",
          due_at=_RF_BEFORE, created_at=_RF_T1, updated_at=_RF_T3),
    issue("a-2", title="Beta inprog hit", status="in_progress", priority=0, issue_type="feature", assignee="Alice",
          labels=["x", "z"], description="desc inprog", notes="note inprog",
          due_at=_RF_PAST_TZ, created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-3", title="Gamma deferred hit", status="deferred", priority=2, issue_type="task", assignee="",
          labels=["y"], description="desc deferred", notes="note deferred",
          due_at=_RF_BEFORE, defer_until=_RF_NEXT_SEC, created_at=_RF_T2, updated_at=_RF_T4),
    issue("a-4", title="Delta closed hit", status="closed", closed_at=_RF_T3, priority=1, issue_type="bug",
          assignee="alice", labels=["x"], description="desc closed", notes="note closed",
          due_at=_RF_BEFORE, created_at=_RF_T3, updated_at=_RF_T3),
    issue("a-5", title="Epsilon tomb hit", status="tombstone", deleted_at=_RF_T3, priority=0, issue_type="bug",
          assignee="alice", labels=["x"], description="desc tomb", notes="note tomb",
          due_at=_RF_BEFORE, created_at=_RF_T4, updated_at=_RF_T4),
    issue("a-6", title="Zeta blocked hit", status="blocked", priority=3, issue_type="chore",
          labels=["z"], description="desc blocked", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-7", title="Eta review hit", status="review", priority=2, issue_type="caf\u00e9", assignee="bob",
          labels=["x", "a:b"], description="desc review", created_at=_RF_T3, updated_at=_RF_T4),
    issue("a-8", title="Theta caf\u00e9 hit", status="caf\u00e9", priority=4, issue_type="docs", assignee="\u00e9",
          labels=["a-b"], created_at=_RF_T1, updated_at=_RF_T2),
    issue("a-9", title="Iota pinned hit", status="pinned", priority=2, issue_type="question", pinned=True,
          assignee="   ", created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-10", title="Kappa template hit", status="open", priority=0, issue_type="bug", is_template=True,
          assignee="alice", labels=["x"], due_at=_RF_BEFORE, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-wisp-1", title="Lambda wisp hit", status="open", priority=0, ephemeral=True, assignee="alice"),
)

# 2. Priority + type + label + blocked graph fixture (with external blocker, epic child-open, template, ties)
_RF_BLK = jsonl(
    issue("a-1", title="P0 bug x y", priority=0, issue_type="bug", labels=["x", "y"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-1", "a-9")]),
    issue("a-2", title="P1 task two blockers", priority=1, issue_type="task", labels=["x"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-2", "a-9"), dep("a-2", "a-8")]),
    issue("a-3", title="P1 bug one newer", priority=1, issue_type="bug", labels=["x", "z"],
          created_at=_RF_T3, updated_at=_RF_T3, dependencies=[dep("a-3", "a-9")]),
    issue("a-4", title="P1 bug one older b", priority=1, issue_type="bug", labels=["x"],
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-4", "a-9")]),
    issue("a-3b", title="P1 bug one older a", priority=1, issue_type="bug", labels=["x"],
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-3b", "a-9")]),
    issue("a-5", title="P2 epic with open child", priority=2, issue_type="epic", labels=["x", "y"],
          created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-6", title="Child of epic", priority=3, issue_type="task", labels=["y"],
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-6", "a-5", kind="parent-child")]),
    issue("a-7", title="Deferred blocked by open", status="deferred", priority=2, issue_type="caf\u00e9", labels=["y"],
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-7", "a-9")]),
    issue("a-8", title="Open blocker 8", priority=2, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-9", title="Open blocker 9", priority=2, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-10", title="Template blocked", priority=0, issue_type="bug", is_template=True, labels=["x"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-10", "a-9")]),
    issue("a-11", title="Depends on template only", priority=0, issue_type="bug", labels=["x"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-11", "a-10")]),
    issue("a-12", title="External blocked long " + "w" * 55, priority=2, issue_type="bug", labels=["x"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-12", "external:proj:cap")]),
)

# 3. Sort + tree + Unicode title fixture
_RF_SRT = jsonl(
    issue("a-1", priority=1, title="_under caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-2", priority=1, title="ab caf\u00e9", created_at="2026-01-01T00:00:00.5Z", updated_at="2026-01-01T00:00:00.5Z"),
    issue("a-3", priority=1, title="a caf\u00e9", created_at="2026-01-01T00:00:00.500001Z", updated_at="2026-01-04T00:00:00Z"),
    issue("a-4", priority=2, title="A caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-5", priority=2, title="\u00e9clair caf\u00e9", created_at=_RF_T3, updated_at=_RF_T1),
    issue("a-6", priority=0, title="\u00c9clair caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-02T00:00:00+02:00"),
    issue("a-7", priority=1, title="Zebra caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-8", priority=1, title="\u00c4pfel caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-9", priority=1, title="\u00e4pfel caf\u00e9", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
)

# 4. Tree + dotted hierarchy fixture (including .10 after .9 and orphan grandchild promotion)
_RF_TREE = jsonl(
    issue("a-1", priority=1, title="Root A", issue_type="epic", assignee="alice", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.10", priority=2, title="Child 10", assignee="alice", created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-1.2", priority=0, title="Child 2 bob", assignee="bob", created_at=_RF_T3, updated_at=_RF_T3),
    issue("a-1.2.1", priority=3, title="Grandchild 2.1", assignee="alice", created_at=_RF_T4, updated_at=_RF_T4),
    issue("a-1.9", priority=2, title="Child 9", assignee="alice", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-2", priority=0, title="Root B " + "x" * 60, assignee="alice", created_at=_RF_T4, updated_at=_RF_T4),
)

# 5. Ready hierarchy, defer_until boundaries, sort policies, and policy.yaml ready status groups
_RF_RDY = jsonl(
    issue("a-1", priority=0, issue_type="epic", title="Epic root", assignee="alice", labels=["x", "y"],
          description="long epic body", created_at=_RF_T3, updated_at=_RF_T3),
    issue("a-2", priority=1, issue_type="bug", title="Direct child P1", assignee="bob", labels=["x", "z"],
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", priority=2, issue_type="feature", title="Grandchild P2", assignee="bob", labels=["y"],
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-3", "a-2", kind="PARENT_CHILD")]),
    issue("a-4", priority=0, issue_type="task", title="Great-grand P0", assignee="", labels=["x"],
          created_at=_RF_T4, updated_at=_RF_T4, dependencies=[dep("a-4", "a-3", kind="parent-child")]),
    issue("a-5", priority=2, issue_type="task", title="Same-sec defer", defer_until=_RF_SAME_SEC,
          created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-6", priority=1, issue_type="bug", title="Future defer open", defer_until=_RF_NEXT_SEC,
          assignee="bob", labels=["x"], created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-7", priority=0, issue_type="bug", title="Past tz defer", defer_until=_RF_PAST_TZ,
          created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-8", priority=1, issue_type="task", title="Future tz defer", defer_until=_RF_FUT_TZ,
          created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-9", status="deferred", priority=1, issue_type="bug", title="Deferred status past",
          defer_until=_RF_PAST_TZ, assignee="bob", labels=["x"], created_at=_RF_T1, updated_at=_RF_T1,
          dependencies=[dep("a-9", "a-1", kind="parent-child")]),
    issue("a-10", status="review", priority=1, issue_type="bug", title="Review status",
          assignee="bob", labels=["x"], created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-11", priority=0, issue_type="bug", title="Pinned open", pinned=True,
          created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.1", priority=2, issue_type="task", title="Dotted without edge",
          created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-12", priority=3, issue_type="task", title="Blocker for parent",
          created_at=_RF_T3, updated_at=_RF_T3),
    issue("a-13", priority=2, issue_type="task", title="Blocked parent",
          created_at=_RF_T2, updated_at=_RF_T2, dependencies=[dep("a-13", "a-12")]),
    issue("a-14", priority=1, issue_type="task", title="Child of blocked parent",
          created_at=_RF_T1, updated_at=_RF_T1, dependencies=[dep("a-14", "a-13", kind="parent-child")]),
)

# 6. Partial-ID inference fixture (a-1 and a-10, with a-2 as child of a-1; no config.yaml)
_RF_INF = jsonl(
    issue("a-1", issue_type="task", title="Parent one"),
    issue("a-10", issue_type="task", title="Parent ten"),
    issue("a-2", issue_type="bug", title="Child of a-1", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", issue_type="task", title="Child of a-10", dependencies=[dep("a-3", "a-10", kind="parent-child")]),
)

# 7. Unicode & multi-surface search fixture (title, desc, id, comments, notes, Greek/Cyrillic/German/Turkish/CJK/emoji)
_RF_UNI = jsonl(
    issue("a-1", title="CAF\u00c9 title .[x]%_ (foo)+", priority=1, labels=["x"],
          description="desc \u03a4\u0395\u039b\u039f\u03a3 \u00df \u0130 \u212a \u017f",
          notes="note-only-token \u03c3 \u00df \u042f", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-2", title="Plain desc match", priority=2, labels=["x"],
          description="Visit the CAF\u00c9 and \u042f\u0431\u043b\u043e\u043a\u043e \u1e9e \u65e5\u672c \U0001f680",
          notes="notes \u03c2 \u1e9e", created_at=_RF_T2, updated_at=_RF_T2),
    issue("a-3", title="Comment-only open", priority=2, labels=["y"],
          description="ordinary body",
          comments=[
              comment("a-3", id=1, text="Old handoff CAF\u00c9 \u044f\u0431\u043b\u043e\u043a\u043e \u03c2 \u65e5\u672c \U0001f680"),
              comment("a-3", id=2, text="Latest comment has no match"),
          ], created_at=_RF_T3, updated_at=_RF_T3),
    issue("a-4", title="Closed comment hit", status="closed", closed_at=_RF_T3, priority=1, labels=["x"],
          description="archived body",
          comments=[comment("a-4", id=3, text="Archived CAF\u00c9 evidence token")],
          created_at=_RF_T1, updated_at=_RF_T3),
    issue("a-5", title="Closed title CAF\u00c9 hit", status="closed", closed_at=_RF_T3, priority=3, labels=["y"],
          description="archived CAF\u00c9", created_at=_RF_T2, updated_at=_RF_T3),
    issue("a-6", title="Notes only \u03ba\u03cc\u03c3\u03bc\u03bf\u03c2", priority=2,
          description="no match here", notes="only-in-notes CAF\u00c9",
          created_at=_RF_T4, updated_at=_RF_T4),
    issue("a-7", title="ASCII fold boundary \u212a \u017f", priority=2,
          description="\u00c9 \u212a and \u00c9 \u017f and \u03c4\u03ad\u03bb\u03bf\u03c2",
          created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-xyz9", title="Unrelated title", priority=0, description="unrelated",
          created_at=_RF_T1, updated_at=_RF_T1),
)

# 8. 55-issue fixture for testing default 50 cap vs `--limit 0` on `search` and `blocked`
_RF_55_LIST = [issue("a-blk", title="common blocker", priority=4, created_at=_RF_T1, updated_at=_RF_T1)] + [
    issue(f"a-{i:02d}", title=f"needle item {i:02d}", priority=i % 5,
          created_at=f"2026-01-{(i % 28) + 1:02d}T00:00:00Z", updated_at=f"2026-01-{(i % 28) + 1:02d}T00:00:00Z",
          dependencies=[dep(f"a-{i:02d}", "a-blk")])
    for i in range(1, 55)
]
_RF_55 = jsonl(*_RF_55_LIST)

# 9. Policy fixtures
_RF_POL_STATUSES = "workflow:\n  statuses:\n    - review\n    - staging\n    - CAF\u00c9\n"
_RF_POL_READY = "workflow:\n  statuses:\n    - open\n    - review\n  status_groups:\n    ready:\n      - open\n      - review\n"
_RF_POL_STRICT_BAD = "workflow:\n  strict: true\n  statuses:\n    - open\n  status_groups:\n    ready:\n      - ghost\n"

# ============================================================================
# GROUP 1: Status, --all, closed, tombstones, deferred, custom statuses, policy.yaml
# ============================================================================

case("revfilt_st_all_flag_json", _RF_ALL, ["list", "--json", "--all"])
case("revfilt_st_all_flag_txt", _RF_ALL, ["list", "--all"])
case("revfilt_st_all_status_json", _RF_ALL, ["list", "--json", "--status", "all"])
case("revfilt_st_all_status_txt", _RF_ALL, ["list", "--status", "all"])
case("revfilt_st_tomb_json", _RF_ALL, ["list", "--json", "--status", "tombstone"])
case("revfilt_st_tomb_txt", _RF_ALL, ["list", "--status", "tombstone"])
case("revfilt_st_all_and_tomb_json", _RF_ALL, ["list", "--json", "--all", "--status", "tombstone"])
case("revfilt_st_all_and_tomb_txt", _RF_ALL, ["list", "--all", "--status", "tombstone"])
case("revfilt_st_all_and_open_json", _RF_ALL, ["list", "--json", "--all", "--status", "open"])
case("revfilt_st_open_and_tomb_json", _RF_ALL, ["list", "--json", "-s", "open", "-s", "tombstone"])
case("revfilt_st_open_and_closed_txt", _RF_ALL, ["list", "-s", "open", "-s", "closed"])
case("revfilt_st_def_and_closed_json", _RF_ALL, ["list", "--json", "-s", "deferred", "-s", "closed"])
case("revfilt_st_inprogress_alias_json", _RF_ALL, ["list", "--json", "-s", "INPROGRESS"])
case("revfilt_st_inprogress_alias_txt", _RF_ALL, ["list", "-s", "INPROGRESS", "--sort", "title"])
case("revfilt_st_all_wide_ws_json", _RF_ALL, ["list", "--json", "-s", "\u00a0all\u00a0", "--sort", "priority"])
case("revfilt_st_all_wide_ws_txt", _RF_ALL, ["list", "-s", "\u00a0all\u00a0", "--sort", "priority"])
case("revfilt_st_all_def_pmin_json", _RF_ALL, ["list", "--json", "-s", "all", "-s", "deferred", "--priority-min", "0"])
case("revfilt_st_all_pmin_txt", _RF_ALL, ["list", "-s", "all", "--priority-min", "0"])
case("revfilt_st_custom_upper_json", _RF_ALL, ["list", "--json", "-s", "REVIEW"])
case("revfilt_st_custom_uni_json", _RF_ALL, ["list", "--json", "-s", "CAF\u00c9"])
case("revfilt_st_custom_uni_txt", _RF_ALL, ["list", "-s", "CAF\u00c9", "--sort", "title"])
case("revfilt_st_empty_list_err", _RF_ALL, ["list", "--json", "-s", ""])
case("revfilt_st_done_list_err", _RF_ALL, ["list", "--json", "-s", "done"])
case("revfilt_st_empty_search_json", _RF_ALL, ["search", "hit", "--json", "-s", ""])
case("revfilt_st_search_all_open_json", _RF_ALL, ["search", "hit", "--json", "--all", "-s", "open"])
case("revfilt_st_search_tomb_txt", _RF_ALL, ["search", "hit", "-s", "tombstone"])
case("revfilt_st_pol_txt", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--status", "staging"])
case("revfilt_st_pol_tty", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "@tty", "list", "--status", "staging"])
case("revfilt_st_pol_csv", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--status", "staging", "--format", "csv"])
case("revfilt_st_pol_sift_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--json", "--status", "staging", "--sort", "title"])
case("revfilt_st_pol_sift_txt", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--status", "staging", "--sort", "title"])
case("revfilt_st_pol_uni_status_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--json", "--status", "caf\u00e9"])
case("revfilt_st_pol_uni_type_json", bundle(**{"issues.jsonl": _RF_ALL, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--json", "--type", "CAF\u00c9"])
case("revfilt_st_pol_bogus_sift", bundle(**{"issues.jsonl": ONE, "policy.yaml": _RF_POL_STATUSES}),
     ["@bundle", "list", "--json", "--status", "bogus", "--sort", "title"])

# ============================================================================
# GROUP 2: Priority ranges, lists, min/max bounds, & pairwise combinations
# ============================================================================

case("revfilt_prio_list_range_min_max_json", _RF_ALL, ["list", "--json", "-p", "0-3", "--priority-min", "1", "--priority-max", "2"])
case("revfilt_prio_list_range_min_max_txt", _RF_ALL, ["list", "-p", "0-3", "--priority-min", "1", "--priority-max", "2"])
case("revfilt_prio_list_disjoint_json", _RF_ALL, ["list", "--json", "-p", "0-1", "--priority-min", "3"])
case("revfilt_prio_list_inv_bounds_txt", _RF_ALL, ["list", "--priority-min", "3", "--priority-max", "1"])
case("revfilt_prio_list_plus_neg0_json", _RF_ALL, ["list", "--json", "--priority-min=-0", "--priority-max=+2"])
case("revfilt_prio_list_dup_range_json", _RF_ALL, ["list", "--json", "-p", "1", "-p", "P1-P2", "-p", "0001"])
case("revfilt_prio_list_ovf_err", _RF_ALL, ["list", "--json", "-p", "18446744073709551616"])
case("revfilt_prio_list_empty_txt", _RF_ALL, ["list", "-p", " , "])
case("revfilt_prio_search_range_min_json", _RF_ALL, ["search", "hit", "--json", "-p", "P0-P2", "--priority-min", "1"])
case("revfilt_prio_search_range_min_txt", _RF_ALL, ["search", "hit", "-p", "P0-P2", "--priority-min", "1"])
case("revfilt_prio_search_back_err_txt", _RF_ALL, ["search", "hit", "-p", "3-1"])
case("revfilt_prio_search_empty_json", _RF_ALL, ["search", "hit", "--json", "-p", " , "])
case("revfilt_prio_ready_range_json", _RF_RDY, ["ready", "--json", "-p", "P0 - p1"])
case("revfilt_prio_ready_range_txt", _RF_RDY, ["ready", "-p", "P0 - p1"])
case("revfilt_prio_ready_comma_json", _RF_RDY, ["ready", "--json", "-p", "0,2-3"])
case("revfilt_prio_ready_empty_txt", _RF_RDY, ["ready", "-p", " , "])
case("revfilt_prio_ready_back_err_json", _RF_RDY, ["ready", "--json", "-p", "4-0"])
case("revfilt_prio_blocked_range_json", _RF_BLK, ["blocked", "--json", "-p", "0-1"])
case("revfilt_prio_blocked_range_txt", _RF_BLK, ["blocked", "-p", "0-1"])
case("revfilt_prio_blocked_empty_commas_json", _RF_BLK, ["blocked", "--json", "-p", " , "])
case("revfilt_prio_blocked_empty_commas_txt", _RF_BLK, ["blocked", "-p", " , "])
case("revfilt_prio_blocked_type_combo_json", _RF_BLK, ["blocked", "--json", "-p", "P0-P1", "-t", "bug"])
case("revfilt_prio_blocked_type_combo_txt", _RF_BLK, ["blocked", "-p", "P0-P1", "-t", "bug"])
case("revfilt_prio_blocked_back_err_txt", _RF_BLK, ["blocked", "-p", "2-0"])

# ============================================================================
# GROUP 3: Issue types & pairwise combinations
# ============================================================================

case("revfilt_type_list_multi_json", _RF_ALL, ["list", "--json", "-t", "BUG", "-t", "feature"])
case("revfilt_type_list_multi_txt", _RF_ALL, ["list", "-t", "BUG", "-t", "feature"])
case("revfilt_type_list_uni_json", _RF_ALL, ["list", "--json", "-t", "CAF\u00c9"])
case("revfilt_type_list_uni_txt", _RF_ALL, ["list", "-t", "CAF\u00c9"])
case("revfilt_type_list_empty_json", _RF_ALL, ["list", "--json", "-t", ""])
case("revfilt_type_list_closed_json", _RF_ALL, ["list", "--json", "-t", "bug", "-s", "closed"])
case("revfilt_type_list_closed_txt", _RF_ALL, ["list", "-t", "bug", "-s", "closed"])
case("revfilt_type_search_uni_json", _RF_ALL, ["search", "hit", "--json", "-t", "CAF\u00c9"])
case("revfilt_type_search_uni_txt", _RF_ALL, ["search", "hit", "-t", "CAF\u00c9"])
case("revfilt_type_ready_multi_json", _RF_RDY, ["ready", "--json", "-t", "BUG", "-t", "FEATURE"])
case("revfilt_type_ready_multi_txt", _RF_RDY, ["ready", "-t", "BUG", "-t", "FEATURE"])
case("revfilt_type_blocked_uni_json", _RF_BLK, ["blocked", "--json", "-t", "CAF\u00c9"])
case("revfilt_type_blocked_uni_txt", _RF_BLK, ["blocked", "-t", "CAF\u00c9"])
case("revfilt_type_blocked_empty_json", _RF_BLK, ["blocked", "--json", "-t", ""])

# ============================================================================
# GROUP 4: Labels (--label, --label-any, --exclude-label) & pairs
# ============================================================================

case("revfilt_lbl_list_dup_and_json", _RF_ALL, ["list", "--json", "-l", "x", "-l", "x"])
case("revfilt_lbl_list_dup_and_txt", _RF_ALL, ["list", "-l", "x", "-l", "x"])
case("revfilt_lbl_list_case_json", _RF_ALL, ["list", "--json", "-l", "X"])
case("revfilt_lbl_list_contradict_json", _RF_ALL, ["list", "--json", "-l", "x", "--exclude-label", "x"])
case("revfilt_lbl_list_contradict_txt", _RF_ALL, ["list", "-l", "x", "--exclude-label", "x"])
case("revfilt_lbl_list_any_excl_json", _RF_ALL, ["list", "--json", "--label-any", "x", "--label-any", "y", "--exclude-label", "z"])
case("revfilt_lbl_list_any_excl_txt", _RF_ALL, ["list", "--label-any", "x", "--label-any", "y", "--exclude-label", "z"])
case("revfilt_lbl_list_all3_json", _RF_ALL, ["list", "--json", "-l", "x", "--label-any", "y", "--label-any", "a:b", "--exclude-label", "y"])
case("revfilt_lbl_list_all3_txt", _RF_ALL, ["list", "-l", "x", "--label-any", "y", "--label-any", "a:b", "--exclude-label", "y"])
case("revfilt_lbl_search_all3_json", _RF_ALL, ["search", "hit", "--json", "-l", "x", "--label-any", "y", "--label-any", "z", "--exclude-label", "z"])
case("revfilt_lbl_search_all3_txt", _RF_ALL, ["search", "hit", "-l", "x", "--label-any", "y", "--label-any", "z", "--exclude-label", "z"])
case("revfilt_lbl_search_dup_and_json", _RF_ALL, ["search", "hit", "--json", "-l", "x", "-l", "x"])
case("revfilt_lbl_ready_dup_and_json", _RF_RDY, ["ready", "--json", "-l", "x", "-l", "x"])
case("revfilt_lbl_ready_all3_json", _RF_RDY, ["ready", "--json", "-l", "x", "--label-any", "y", "--label-any", "z", "--exclude-label", "y"])
case("revfilt_lbl_ready_all3_txt", _RF_RDY, ["ready", "-l", "x", "--label-any", "y", "--label-any", "z", "--exclude-label", "y"])
case("revfilt_lbl_ready_excl_lim_json", _RF_RDY, ["ready", "--json", "--exclude-label", "x", "--sort", "priority", "--limit", "2"])
case("revfilt_lbl_ready_excl_lim_txt", _RF_RDY, ["ready", "--exclude-label", "x", "--sort", "priority", "--limit", "2"])
case("revfilt_lbl_blocked_dup_and_json", _RF_BLK, ["blocked", "--json", "-l", "x", "-l", "x"])
case("revfilt_lbl_blocked_combo_json", _RF_BLK, ["blocked", "--json", "-l", "x", "-p", "0-1", "-t", "bug"])
case("revfilt_lbl_blocked_combo_txt", _RF_BLK, ["blocked", "-l", "x", "-p", "0-1", "-t", "bug"])

# ============================================================================
# GROUP 5: Assignee, --unassigned, & actor resolution
# ============================================================================

case("revfilt_asn_list_case_txt", _RF_ALL, ["list", "--assignee", "Alice"])
case("revfilt_asn_list_empty_un_json", _RF_ALL, ["list", "--json", "--assignee", "", "--unassigned"])
case("revfilt_asn_list_empty_un_txt", _RF_ALL, ["list", "--assignee", "", "--unassigned"])
case("revfilt_asn_list_named_un_txt", _RF_ALL, ["list", "--assignee", "alice", "--unassigned"])
case("revfilt_asn_list_uni_json", _RF_ALL, ["list", "--json", "--assignee", "\u00e9"])
case("revfilt_asn_list_closed_json", _RF_ALL, ["list", "--json", "--assignee", "alice", "-s", "closed"])
case("revfilt_asn_list_un_prio_json", _RF_ALL, ["list", "--json", "--unassigned", "-p", "2-3"])
case("revfilt_asn_list_un_prio_txt", _RF_ALL, ["list", "--unassigned", "-p", "2-3"])
case("revfilt_asn_search_empty_un_json", _RF_ALL, ["search", "hit", "--json", "--assignee", "", "--unassigned"])
case("revfilt_asn_search_named_un_txt", _RF_ALL, ["search", "hit", "--assignee", "alice", "--unassigned"])
case("revfilt_asn_search_uni_json", _RF_ALL, ["search", "hit", "--json", "--assignee", "\u00e9"])
case("revfilt_asn_ready_conflict_err", _RF_RDY, ["ready", "--json", "--assignee", "bob", "--unassigned"])
case("revfilt_asn_ready_bare_home_json",
     bundle(home={".config/beads/config.yaml": "actor: bob\n"}, **{"issues.jsonl": _RF_RDY}),
     ["@bundle", "@HOME=h", "ready", "--json", "--assignee"])
case("revfilt_asn_ready_bare_home_txt",
     bundle(home={".config/beads/config.yaml": "actor: bob\n"}, **{"issues.jsonl": _RF_RDY}),
     ["@bundle", "@HOME=h", "ready", "--assignee"])
case("revfilt_asn_ready_bare_env_beats_cfg",
     bundle(**{"issues.jsonl": _RF_RDY, "config.yaml": "actor: alice\n"}),
     ["@bundle", "@BD_ACTOR=bob", "ready", "--json", "--assignee"])
case("revfilt_asn_ready_un_prio_json", _RF_RDY, ["ready", "--json", "--unassigned", "-p", "0-1"])
case("revfilt_asn_ready_un_prio_txt", _RF_RDY, ["ready", "--unassigned", "-p", "0-1"])
case("revfilt_asn_ready_dash_val_json", jsonl(issue("a-1", assignee="-")), ["ready", "--json", "--assignee", "-"])

# ============================================================================
# GROUP 6: Dates before & after, --overdue, --deferred, --include-deferred, TZ, clock
# ============================================================================

_RF_DATES = jsonl(
    issue("a-1", title="due before", due_at=_RF_BEFORE, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-2", title="due exact now", due_at=_RF_NOW, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-3", title="due after", due_at=_RF_AFTER, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-4", title="due past tz", due_at=_RF_PAST_TZ, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-5", title="due eq tz", due_at=_RF_EQ_TZ, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-6", title="due fut tz", due_at=_RF_FUT_TZ, created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-7", title="due def before", status="deferred", due_at=_RF_BEFORE, defer_until=_RF_NEXT_SEC,
          created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-8", title="due closed before", status="closed", closed_at=_RF_T2, due_at=_RF_BEFORE,
          created_at=_RF_T1, updated_at=_RF_T2),
    issue("a-9", title="due tomb before", status="tombstone", deleted_at=_RF_T2, due_at=_RF_BEFORE,
          created_at=_RF_T1, updated_at=_RF_T2),
)
case("revfilt_date_list_over_json", _RF_DATES, ["list", "--json", "--overdue"])
case("revfilt_date_list_over_txt", _RF_DATES, ["list", "--overdue"])
case("revfilt_date_list_over_frac1_json", _RF_DATES, ["@clock=1790000000.000000001", "list", "--json", "--overdue"])
case("revfilt_date_list_over_frac2_txt", _RF_DATES, ["@clock=1790000000.000000002", "list", "--overdue"])
case("revfilt_date_list_over_def_json", _RF_DATES, ["list", "--json", "--overdue", "--deferred"])
case("revfilt_date_list_over_def_txt", _RF_DATES, ["list", "--overdue", "--deferred"])
case("revfilt_date_list_over_all_txt", _RF_DATES, ["list", "--overdue", "--all"])
case("revfilt_date_list_over_st_all_json", _RF_DATES, ["list", "--json", "--overdue", "-s", "all"])
case("revfilt_date_list_over_st_all_def_json", _RF_DATES, ["list", "--json", "--overdue", "-s", "all", "--deferred"])
case("revfilt_date_list_over_st_tomb_json", _RF_DATES, ["list", "--json", "--overdue", "-s", "tombstone"])
case("revfilt_date_list_over_st_def_txt", _RF_DATES, ["list", "--overdue", "-s", "DEFERRED"])
case("revfilt_date_list_over_st_space_def_json", _RF_DATES, ["list", "--json", "--overdue", "-s", " deferred "])
case("revfilt_date_search_over_json", _RF_DATES, ["search", "due", "--json", "--overdue"])
case("revfilt_date_search_over_txt", _RF_DATES, ["search", "due", "--overdue"])
case("revfilt_date_search_over_def_txt", _RF_DATES, ["search", "due", "--overdue", "--deferred"])
case("revfilt_date_search_over_all_json", _RF_DATES, ["search", "due", "--json", "--overdue", "--all"])
case("revfilt_date_ready_defer_bounds_json", _RF_RDY, ["ready", "--json"])
case("revfilt_date_ready_defer_bounds_txt", _RF_RDY, ["ready"])
case("revfilt_date_ready_inc_def_json", _RF_RDY, ["ready", "--json", "--include-deferred"])
case("revfilt_date_ready_inc_def_txt", _RF_RDY, ["ready", "--include-deferred"])
case("revfilt_date_ready_inc_def_prio_json", _RF_RDY, ["ready", "--json", "--include-deferred", "-p", "1", "-l", "x"])
case("revfilt_date_ready_inc_def_prio_txt", _RF_RDY, ["ready", "--include-deferred", "-p", "1", "-l", "x"])
case("revfilt_date_tz_list_long", _RF_DATES, ["@TZ=America/New_York", "list", "--long", "--all"])
case("revfilt_date_tz_list_over_json", _RF_DATES, ["@TZ=Asia/Tokyo", "list", "--json", "--overdue"])
case("revfilt_date_tz_ready_json", _RF_RDY, ["@TZ=Asia/Tokyo", "ready", "--json", "--sort", "oldest"])

# ============================================================================
# GROUP 7: --limit 0, default 50 caps, --offset, and large limit/offset bounds
# ============================================================================

case("revfilt_lim_search_def50_json", _RF_55, ["search", "needle", "--json"])
case("revfilt_lim_search_def50_txt", _RF_55, ["search", "needle"])
case("revfilt_lim_search_zero_json", _RF_55, ["search", "needle", "--json", "--limit", "0"])
case("revfilt_lim_search_zero_txt", _RF_55, ["search", "needle", "--limit", "0"])
case("revfilt_lim_blocked_def50_json", _RF_55, ["blocked", "--json"])
case("revfilt_lim_blocked_def50_txt", _RF_55, ["blocked"])
case("revfilt_lim_blocked_zero_json", _RF_55, ["blocked", "--json", "--limit", "0"])
case("revfilt_lim_blocked_zero_txt", _RF_55, ["blocked", "--limit", "0"])
case("revfilt_lim_list_zero_json", _RF_55, ["list", "--json", "--limit", "0"])
case("revfilt_lim_ready_zero_json", _RF_55, ["ready", "--json", "--limit", "0"])
case("revfilt_lim_list_off_lim0_txt", _RF_SRT, ["list", "--sort", "title", "--offset", "5", "--limit", "0"])
case("revfilt_lim_search_off_exact_txt", _RF_ALL, ["search", "hit", "--all", "--offset", "6", "--limit", "2"])
case("revfilt_lim_search_off_lim0_txt", _RF_ALL, ["search", "hit", "--all", "--offset", "4", "--limit", "0"])
case("revfilt_lim_list_st_huge_json", ONE, ["list", "--json", "--status", "open", "--limit", "9223372036854775808"])
case("revfilt_lim_list_st_max_txt", ONE, ["list", "--status", "open", "--limit", "9223372036854775807"])
case("revfilt_lim_list_def_huge_off0_json", ONE, ["list", "--json", "--limit", "9223372036854775808", "--offset", "0"])
case("revfilt_lim_search_uni_max_json", _RF_SRT, ["search", "caf\u00e9", "--json", "--limit", "9223372036854775807"])
case("revfilt_lim_search_uni_huge_off_json", _RF_SRT, ["search", "caf\u00e9", "--json", "--offset", "9223372036854775808"])
case("revfilt_lim_search_uni_huge_off_txt", _RF_SRT, ["search", "caf\u00e9", "--offset", "9223372036854775808"])
case("revfilt_lim_ready_huge_json", ONE, ["ready", "--json", "--limit", "9223372036854775808"])
case("revfilt_lim_ready_huge_txt", ONE, ["ready", "--limit", "9223372036854775808"])
case("revfilt_lim_blocked_huge_json", _RF_BLK, ["blocked", "--json", "--limit", "9223372036854775808"])

# ============================================================================
# GROUP 8: --sort every key, --reverse, tie-breakers, Unicode title sort, --tree
# ============================================================================

case("revfilt_sort_list_prio_txt", _RF_SRT, ["list", "--sort", "priority"])
case("revfilt_sort_list_prio_rev_txt", _RF_SRT, ["list", "--sort", "priority", "-r"])
case("revfilt_sort_list_created_txt", _RF_SRT, ["list", "--sort", "created_at"])
case("revfilt_sort_list_created_rev_json", _RF_SRT, ["list", "--json", "--sort", "created", "-r"])
case("revfilt_sort_list_updated_txt", _RF_SRT, ["list", "--sort", "updated_at"])
case("revfilt_sort_list_updated_rev_json", _RF_SRT, ["list", "--json", "--sort", "updated", "-r"])
case("revfilt_sort_list_title_txt", _RF_SRT, ["list", "--sort", "title"])
case("revfilt_sort_list_title_rev_txt", _RF_SRT, ["list", "--sort", "title", "-r"])
case("revfilt_sort_list_title_cli_json", _RF_SRT, ["list", "--json", "--sort", "title", "--priority-min", "0"])
case("revfilt_sort_list_title_cli_rev_txt", _RF_SRT, ["list", "--sort", "title", "-r", "--priority-min", "0"])
case("revfilt_sort_list_rev_only_txt", _RF_SRT, ["list", "-r"])
case("revfilt_sort_search_prio_rev_txt", _RF_SRT, ["search", "a-", "--sort", "priority", "-r"])
case("revfilt_sort_search_created_rev_json", _RF_SRT, ["search", "a-", "--json", "--sort", "created_at", "-r"])
case("revfilt_sort_search_updated_txt", _RF_SRT, ["search", "a-", "--sort", "updated_at"])
case("revfilt_sort_search_title_ascii_txt", _RF_SRT, ["search", "a-", "--sort", "title"])
case("revfilt_sort_search_title_cli_txt", _RF_SRT, ["search", "a-", "--sort", "title", "--priority-min", "0"])
case("revfilt_sort_search_uni_title_json", _RF_SRT, ["search", "caf\u00e9", "--json", "--sort", "title"])
case("revfilt_sort_search_uni_title_txt", _RF_SRT, ["search", "caf\u00e9", "--sort", "title"])
case("revfilt_sort_search_uni_title_rev_json", _RF_SRT, ["search", "caf\u00e9", "--json", "--sort", "title", "-r"])
case("revfilt_sort_search_uni_title_rev_txt", _RF_SRT, ["search", "caf\u00e9", "--sort", "title", "-r"])
case("revfilt_sort_search_uni_prio_rev_json", _RF_SRT, ["search", "caf\u00e9", "--json", "--sort", "priority", "-r"])
case("revfilt_sort_ready_hybrid_txt", _RF_RDY, ["ready", "--sort", "hybrid", "--include-deferred"])
case("revfilt_sort_ready_prio_json", _RF_RDY, ["ready", "--json", "--sort", "priority", "--include-deferred"])
case("revfilt_sort_ready_prio_txt", _RF_RDY, ["ready", "--sort", "priority", "--include-deferred"])
case("revfilt_sort_ready_oldest_json", _RF_RDY, ["ready", "--json", "--sort", "oldest", "--include-deferred"])
case("revfilt_sort_ready_oldest_txt", _RF_RDY, ["ready", "--sort", "oldest", "--include-deferred"])
case("revfilt_sort_blocked_ties_json", _RF_BLK, ["blocked", "--json"])
case("revfilt_sort_blocked_ties_txt", _RF_BLK, ["blocked"])
case("revfilt_sort_list_tree_orphan_txt", _RF_TREE, ["list", "--tree", "--assignee", "alice"])
case("revfilt_sort_list_tree_rev_txt", _RF_TREE, ["list", "--tree", "--sort", "title", "-r"])
case("revfilt_sort_list_tree_off_lim_txt", _RF_TREE, ["list", "--tree", "--sort", "title", "--offset", "1", "--limit", "4"])
_RF_TREE_NN = jsonl(
    issue("a-1", priority=1, title="Root", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.foo", priority=1, title="Alpha foo", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.bar", priority=1, title="Zeta bar", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.2", priority=1, title="Mid two", created_at=_RF_T1, updated_at=_RF_T1),
    issue("a-1.10", priority=1, title="Ten", created_at=_RF_T1, updated_at=_RF_T1),
)
case("revfilt_sort_list_tree_nonnum_txt", _RF_TREE_NN, ["list", "--tree", "--sort", "title"])

# ============================================================================
# GROUP 9: Parent / Epic / Recursive, partial ID inference, & policy.yaml ready groups
# ============================================================================

case("revfilt_par_direct_json", _RF_RDY, ["ready", "--json", "--parent", "a-1"])
case("revfilt_par_direct_txt", _RF_RDY, ["ready", "--parent", "a-1"])
case("revfilt_par_rec_json", _RF_RDY, ["ready", "--json", "--parent", "a-1", "--recursive"])
case("revfilt_par_rec_txt", _RF_RDY, ["ready", "--parent", "a-1", "-r"])
case("revfilt_par_epic_json", _RF_RDY, ["ready", "--json", "--epic", "a-1"])
case("revfilt_par_epic_txt", _RF_RDY, ["ready", "--epic", "a-1"])
case("revfilt_par_epic_inc_def_json", _RF_RDY, ["ready", "--json", "--epic", "a-1", "--include-deferred"])
case("revfilt_par_epic_inc_def_txt", _RF_RDY, ["ready", "--epic", "a-1", "--include-deferred"])
case("revfilt_par_epic_filters_json", _RF_RDY, ["ready", "--json", "--epic", "a-1", "--assignee", "bob", "-l", "x", "-p", "1"])
case("revfilt_par_epic_filters_txt", _RF_RDY, ["ready", "--epic", "a-1", "--assignee", "bob", "-l", "x", "-p", "1"])
case("revfilt_par_epic_brief_json", _RF_RDY, ["ready", "--json", "--epic", "a-1", "--brief", "--sort", "priority"])
case("revfilt_par_blocked_parent_txt", _RF_RDY, ["ready", "--parent", "a-13"])
case("revfilt_par_conflict_err", _RF_RDY, ["ready", "--json", "--parent", "a-1", "--epic", "a-1"])
case("revfilt_par_infer_pfx_json", json.dumps({".beads/issues.jsonl": _RF_INF}, ensure_ascii=False),
     ["@bundle", "ready", "--json", "--parent", "1"])
case("revfilt_par_infer_pfx_txt", json.dumps({".beads/issues.jsonl": _RF_INF}, ensure_ascii=False),
     ["@bundle", "ready", "--parent", "1"])
case("revfilt_par_ambig_err", jsonl(issue("a-10"), issue("a-11")), ["ready", "--json", "--parent", "1"])
case("revfilt_par_cfg_pfx_json",
     bundle(**{"issues.jsonl": jsonl(issue("zz-1"), issue("zz-10"), issue("zz-2", dependencies=[dep("zz-2", "zz-1", kind="parent-child")])),
               "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "ready", "--json", "--parent", "1"])
case("revfilt_par_pol_ready_prio_json", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_READY}),
     ["@bundle", "ready", "--json", "-p", "1"])
case("revfilt_par_pol_ready_prio_txt", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_READY}),
     ["@bundle", "ready", "-p", "1"])
case("revfilt_par_pol_ready_tty", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_READY}),
     ["@bundle", "@tty", "ready", "-p", "1"])
case("revfilt_par_pol_ready_brief_json", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_READY}),
     ["@bundle", "ready", "--json", "--brief", "-l", "x"])
case("revfilt_par_pol_ready_empty_txt", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_READY}),
     ["@bundle", "ready", "--assignee", "nobody"])
case("revfilt_par_pol_strict_bad_sift", bundle(**{"issues.jsonl": _RF_RDY, "policy.yaml": _RF_POL_STRICT_BAD}),
     ["@bundle", "ready", "--json", "-p", "1"])

# ============================================================================
# GROUP 10: Search text in titles, descriptions, IDs, comments, case folding, beyond ASCII
# ============================================================================

case("revfilt_sch_title_desc_cmt_uni_json", _RF_UNI, ["search", "caf\u00e9", "--json"])
case("revfilt_sch_title_desc_cmt_uni_txt", _RF_UNI, ["search", "caf\u00e9"])
case("revfilt_sch_upper_uni_json", _RF_UNI, ["search", "CAF\u00c9", "--json"])
case("revfilt_sch_upper_uni_all_txt", _RF_UNI, ["search", "CAF\u00c9", "--all"])
case("revfilt_sch_id_only_json", _RF_UNI, ["search", "XYZ9", "--json"])
case("revfilt_sch_id_only_txt", _RF_UNI, ["search", "XYZ9"])
case("revfilt_sch_notes_not_main_json", _RF_UNI, ["search", "only-in-notes", "--json"])
case("revfilt_sch_notes_filter_json", _RF_UNI, ["search", "notes", "--json", "--notes-contains", "ONLY-IN-NOTES"])
case("revfilt_sch_literal_regex_json", _RF_UNI, ["search", "caf\u00e9 title .[x]%_ (foo)+", "--json"])
case("revfilt_sch_literal_regex_txt", _RF_UNI, ["search", "caf\u00e9 title .[x]%_ (foo)+"])
case("revfilt_sch_cyrillic_json", _RF_UNI, ["search", "\u044f\u0431\u043b\u043e\u043a\u043e", "--json"])
case("revfilt_sch_cyrillic_txt", _RF_UNI, ["search", "\u042f\u0411\u041b\u041e\u041a\u041e"])
case("revfilt_sch_greek_sigma_json", _RF_UNI, ["search", "\u03a3", "--json"])
case("revfilt_sch_greek_final_txt", _RF_UNI, ["search", "\u03c2"])
case("revfilt_sch_sharp_s_json", _RF_UNI, ["search", "\u1e9e", "--json"])
case("revfilt_sch_sharp_s_txt", _RF_UNI, ["search", "\u00df"])
case("revfilt_sch_cjk_json", _RF_UNI, ["search", "\u65e5\u672c", "--json"])
case("revfilt_sch_emoji_txt", _RF_UNI, ["search", "\U0001f680"])
case("revfilt_sch_ascii_kelvin_miss_json", _RF_UNI, ["search", "k", "--json"])
case("revfilt_sch_uni_kelvin_hit_json", _RF_UNI, ["search", "\u00e9 k", "--json"])
case("revfilt_sch_uni_longs_hit_txt", _RF_UNI, ["search", "\u00e9 s"])
case("revfilt_sch_list_desc_sigma_json", _RF_UNI, ["list", "--json", "--desc-contains", "\u03c3"])
case("revfilt_sch_list_desc_final_sigma_json", _RF_UNI, ["list", "--json", "--desc-contains", "\u03c2"])
case("revfilt_sch_search_desc_sigma_json", _RF_UNI, ["search", "a-", "--json", "--desc-contains", "\u03c3"])
case("revfilt_sch_list_title_uni_miss_json", _RF_UNI, ["list", "--json", "--title-contains", "caf\u00e9"])
case("revfilt_sch_hidden_cmt_filt_json", _RF_UNI, ["search", "caf\u00e9", "--json", "-l", "x"])
case("revfilt_sch_hidden_cmt_filt_txt", _RF_UNI, ["search", "caf\u00e9", "-l", "x"])

# ============================================================================
# GROUP 11: TTY, COLUMNS, --wrap, --detailed, external blockers, CSV, TOON
# ============================================================================

case("revfilt_tty_search_trunc_rich", _RF_ALL, ["@tty", "search", "hit", "--limit", "2"])
case("revfilt_tty_search_trunc_sift_rich", _RF_ALL, ["@tty", "search", "hit", "-s", "open", "--limit", "1"])
case("revfilt_tty_search_trunc_plain", _RF_ALL, ["@tty", "search", "hit", "--no-color", "--limit", "2"])
case("revfilt_tty_search_trim_rich", _RF_ALL, ["@tty", "search", "  hit  "])
case("revfilt_tty_search_trim_plain", _RF_ALL, ["@tty", "search", "  hit  ", "--no-color"])
case("revfilt_tty_search_uni_ctx_rich", _RF_UNI, ["@tty", "search", "caf\u00e9"])
case("revfilt_tty_search_uni_hl_rich", _RF_UNI, ["@tty", "search", "caf\u00e9", "--sort", "title"])
case("revfilt_tty_blocked_lim_rich", _RF_BLK, ["@tty", "blocked", "--limit", "1"])
case("revfilt_tty_blocked_filt_lim_rich", _RF_BLK, ["@tty", "blocked", "-t", "bug", "--limit", "1"])
case("revfilt_tty_blocked_noblock_badp_rich", ONE, ["@tty", "blocked", "-p", "bogus"])
case("revfilt_tty_blocked_ext_det_txt", _RF_BLK, ["blocked", "--detailed"])
case("revfilt_tty_blocked_ext_det_sift_txt", _RF_BLK, ["blocked", "--detailed", "-t", "bug"])
case("revfilt_tty_blocked_ext_det_rich", _RF_BLK, ["@tty", "blocked", "--detailed", "-t", "bug"])
case("revfilt_tty_blocked_cols_wrap_txt", _RF_BLK, ["@COLUMNS=45", "blocked", "--wrap"])
case("revfilt_tty_blocked_cols_det_wrap_txt", _RF_BLK, ["@COLUMNS=45", "blocked", "--detailed", "--wrap"])
case("revfilt_tty_blocked_cols_sift_wrap_txt", _RF_BLK, ["@COLUMNS=45", "blocked", "-t", "bug", "--wrap"])
case("revfilt_tty_list_st_max_rich", ONE, ["@tty", "list", "--status", "open", "--limit", "9223372036854775807"])
case("revfilt_tty_list_def_max_rich", ONE, ["@tty", "list", "--limit", "9223372036854775807"])
case("revfilt_tty_list_tree_cols_rich", _RF_TREE, ["@tty", "@COLUMNS=48", "list", "--tree", "--sort", "title"])
case("revfilt_tty_list_pretty_long_rich", _RF_DATES, ["@tty", "list", "--pretty", "--long", "--overdue"])
case("revfilt_tty_cols_list_long_rich", _RF_ALL, ["@tty", "@COLUMNS=100", "list", "--long", "-t", "bug", "-p", "4"])
case("revfilt_tty_cols_list_long_plain", _RF_ALL, ["@tty", "@COLUMNS=45", "list", "--no-color", "--sort", "title"])
case("revfilt_tty_cols_search_rich", _RF_UNI, ["@tty", "@COLUMNS=100", "search", "caf\u00e9", "--wrap"])
case("revfilt_tty_cols_ready_rich", _RF_RDY, ["@tty", "@COLUMNS=100", "ready", "--epic", "a-1", "--wrap"])
case("revfilt_tty_cols_blocked_rich", _RF_BLK, ["@tty", "@COLUMNS=45", "blocked", "-t", "bug", "--wrap"])
case("revfilt_tty_ready_brief_rich", _RF_RDY, ["@tty", "ready", "--brief", "--epic", "a-1"])
case("revfilt_tty_csv_search_fields", _RF_ALL, ["search", "hit", "--all", "--sort", "title", "-r", "--format", "csv", "--fields", "id,id,status,title,bogus"])

# ============================================================================
# GROUP 12: DB-backed, --no-db, --fields, TOON, and template/blocker edges
# ============================================================================

case("revfilt_db_list_nodb_combo_json", _RF_ALL, ["list", "--json", "--no-db", "-s", "all", "--assignee", "", "--sort", "title"])
case("revfilt_db_search_nodb_uni_json", _RF_UNI, ["search", "caf\u00e9", "--json", "--no-db", "--fields", "id,title,labels,dependency_count"])
case("revfilt_db_ready_nodb_epic_txt", _RF_RDY, ["ready", "--no-db", "--epic", "a-1", "--include-deferred"])
case("revfilt_db_blocked_nodb_det_txt", _RF_BLK, ["blocked", "--no-db", "--detailed", "-l", "x"])
case("revfilt_db_list_fields_toon", _RF_ALL, ["list", "--format", "toon", "--all", "--sort", "priority", "-r", "--fields", "id,status,priority,assignee,labels"])
case("revfilt_db_search_fields_toon", _RF_UNI, ["search", "caf\u00e9", "--format", "toon", "--sort", "title", "--fields", "id,title,status"])
case("revfilt_db_ready_toon_epic_brief", _RF_RDY, ["ready", "--format", "toon", "--epic", "a-1", "--brief"])
case("revfilt_db_blocked_toon_combo", _RF_BLK, ["blocked", "--format", "toon", "-t", "bug", "-p", "0-1", "--limit", "2"])
case("revfilt_db_list_fields_empty_repo", jsonl(issue("a-1", source_repo="")), ["list", "--json", "--fields", "id,source_repo"])
case("revfilt_db_list_clean_sift_json", stored("clean", _RF_SRT), ["@bundle", "list", "--json", "--sort", "title", "-r"])
case("revfilt_db_list_clean_one_sift_json", stored("clean", ONE), ["@bundle", "list", "--json", "--sort", "title"])
case("revfilt_db_list_dirty_nodb_sift_txt", stored("dirty", ONE), ["@bundle", "list", "--no-db", "--sort", "title"])
case("revfilt_db_search_clean_uni_txt", stored("clean", _RF_SRT), ["@bundle", "search", "caf\u00e9", "--sort", "title"])
case("revfilt_db_blocked_template_json", _RF_BLK, ["blocked", "--json", "-t", "bug", "-p", "0"])
