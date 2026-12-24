# Slice 72 (`72-review-labels`): adversarial review cases for
# `label` (`add`, `remove`, `list`, `list-all`, `rename`), `reopen`, `defer`, `undefer`, and `delete`.

def _i(id_, title=None, **kw):
    return issue(id_, title=(title if title is not None else id_.upper()), **kw)

def _tomb(id_, **kw):
    return _i(
        id_,
        status="tombstone",
        deleted_at="2026-01-03T00:00:00Z",
        deleted_by="tester",
        delete_reason="old",
        original_type="task",
        **kw,
    )

def _closed(id_, **kw):
    return _i(id_, status="closed", closed_at="2026-01-03T00:00:00Z", **kw)

# ---- Shared fixtures ----

TWO = jsonl(_i("a-1", "Alpha"), _i("a-2", "Beta"))
THREE = jsonl(_i("a-1", "Alpha"), _i("a-2", "Beta"), _i("a-3", "Gamma"))

MANY_LABELS_ONE = jsonl(_i(
    "a-1",
    "Tagged",
    labels=[
        "zeta", "Alpha", "team:backend", "high-priority", "needs_review",
        "v1:2-3_4", "a", "B", "bug", "p0", "provides:auth", "provides:",
    ],
))
SAME_ON_MANY = jsonl(
    _i("a-1", "One", labels=["bug", "shared", "Alpha"]),
    _i("a-2", "Two", labels=["bug", "shared", "feat"]),
    _i("a-3", "Three", status="closed", closed_at="2026-01-03T00:00:00Z", labels=["bug", "done:yes"]),
    _i("a-4", "Four", status="deferred", defer_until="2026-12-01T00:00:00Z", labels=["shared", "later"]),
    _tomb("a-5", labels=["bug", "tomb-only"]),
    _i("a-wisp-1", "Wisp", ephemeral=True, labels=["wisp-only", "bug"]),
)
SORT_EDGE = jsonl(
    _i("a-1", "Order", labels=["a_1", "a-1", "a:1", "A1", "a1", "01", "Z", "z"]),
)
LBL63 = [f"l{i:02d}" for i in range(63)]
LBL64 = [f"l{i:02d}" for i in range(64)]
FULL63 = jsonl(_i("a-1", "SixtyThree", labels=LBL63), _i("a-2", "Empty"))
FULL64 = jsonl(_i("a-1", "SixtyFour", labels=LBL64), _i("a-2", "Empty"))

PFX_A = bundle(**{
    "issues.jsonl": jsonl(
        _i("a-1", "One", labels=["bug"]),
        _i("a-10", "Ten", labels=["feat"]),
        _i("b-1", "OtherPrefix", labels=["ops"]),
    ),
    "config.yaml": "issue_prefix: a\n",
})
PFX_A_CLOSED = bundle(**{
    "issues.jsonl": jsonl(
        _closed("a-1", title="One"),
        _closed("a-10", title="Ten"),
        _closed("b-1", title="OtherPrefix"),
    ),
    "config.yaml": "issue_prefix: a\n",
})
PFX_A_DEFERRED = bundle(**{
    "issues.jsonl": jsonl(
        _i("a-1", "One", status="deferred", defer_until="2026-12-01T00:00:00Z"),
        _i("a-10", "Ten", status="deferred", defer_until="2026-12-01T00:00:00Z"),
    ),
    "config.yaml": "issue_prefix: a\n",
})
PFX_A_DEP = bundle(**{
    "issues.jsonl": jsonl(
        _i("a-1", "One"),
        _i("a-10", "Ten"),
        _i("a-2", "DepOnOne", dependencies=[dep("a-2", "a-1")]),
    ),
    "config.yaml": "issue_prefix: a\n",
})
CHILD_IDS = jsonl(
    _i("a-1", "Parent", labels=["parent"]),
    _i("a-1.1", "ChildOne", labels=["child"], dependencies=[dep("a-1.1", "a-1", "parent-child")]),
    _i("a-1.2", "ChildTwo"),
)
AMBIG_IDS = jsonl(_i("a-ab1", "First"), _i("a-ab2", "Second"))

# ============================================================================
# 1. `label list` and `label list-all`
# ============================================================================

case("revlab_ll_empty_json", "", ["label", "list", "--json"])
case("revlab_ll_empty_text", "", ["label", "list"])
case("revlab_lla_empty_json", "", ["label", "list-all", "--json"])
case("revlab_lla_empty_text", "", ["label", "list-all"])
case("revlab_ll_none_on_issues_text", TWO, ["label", "list"])
case("revlab_lla_none_on_issues_text", TWO, ["label", "list-all"])

case("revlab_ll_many_one_json", MANY_LABELS_ONE, ["label", "list", "--json"])
case("revlab_ll_many_one_text", MANY_LABELS_ONE, ["label", "list"])
case("revlab_lla_many_one_json", MANY_LABELS_ONE, ["label", "list-all", "--json"])
case("revlab_lla_many_one_text", MANY_LABELS_ONE, ["label", "list-all"])

case("revlab_ll_same_many_json", SAME_ON_MANY, ["label", "list", "--json"])
case("revlab_ll_same_many_text", SAME_ON_MANY, ["label", "list"])
case("revlab_lla_same_many_json", SAME_ON_MANY, ["label", "list-all", "--json"])
case("revlab_lla_same_many_text", SAME_ON_MANY, ["label", "list-all"])
case("revlab_lla_same_many_toon", SAME_ON_MANY, ["label", "list-all", "--format", "toon"])
case("revlab_lla_same_many_quiet", SAME_ON_MANY, ["label", "list-all", "-q"])
case("revlab_lla_same_many_json_quiet", SAME_ON_MANY, ["label", "list-all", "--json", "-q"])
case("revlab_lla_same_many_tty", SAME_ON_MANY, ["@tty", "label", "list-all"])

case("revlab_ll_sort_edge_json", SORT_EDGE, ["label", "list", "--json"])
case("revlab_lla_sort_edge_json", SORT_EDGE, ["label", "list-all", "--json"])
case("revlab_ll_dup65_jsonl", jsonl(_i("a-1", "Dup65", labels=["x"] * 65)), ["label", "list", "--json"])
case("revlab_lla_dup65_jsonl", jsonl(_i("a-1", "Dup65", labels=["x"] * 65)), ["label", "list-all", "--json"])

case("revlab_ll_issue_json", MANY_LABELS_ONE, ["label", "list", "a-1", "--json"])
case("revlab_ll_issue_text", MANY_LABELS_ONE, ["label", "list", "a-1"])
case("revlab_ll_issue_empty_json", TWO, ["label", "list", "a-1", "--json"])
case("revlab_ll_issue_empty_text", TWO, ["label", "list", "a-1"])
case("revlab_ll_issue_tomb_json", SAME_ON_MANY, ["label", "list", "a-5", "--json"])
case("revlab_ll_issue_tomb_text", SAME_ON_MANY, ["label", "list", "a-5"])
case("revlab_ll_issue_upper_text", MANY_LABELS_ONE, ["label", "list", "A-1"])
case("revlab_ll_issue_upper_tty", MANY_LABELS_ONE, ["@tty", "label", "list", "A-1"])
case("revlab_ll_issue_part_child", CHILD_IDS, ["label", "list", "1.1", "--json"])
case("revlab_ll_issue_part_pfx_json", PFX_A, ["@bundle", "label", "list", "1", "--json"])
case("revlab_ll_issue_part_pfx_text", PFX_A, ["@bundle", "label", "list", "1"])
case("revlab_ll_issue_part_pfx_tty", PFX_A, ["@bundle", "@tty", "label", "list", "1"])
case("revlab_ll_issue_ambig", AMBIG_IDS, ["label", "list", "ab", "--json"])
case("revlab_ll_issue_miss", TWO, ["label", "list", "a-999", "--json"])
case("revlab_ll_issue_wisp", SAME_ON_MANY, ["label", "list", "a-wisp-1", "--json"])
case("revlab_ll_issue_quiet", MANY_LABELS_ONE, ["label", "list", "a-1", "-q"])
case("revlab_ll_issue_toon", MANY_LABELS_ONE, ["label", "list", "a-1", "--format", "toon"])
case("revlab_ll_nodb_json", SAME_ON_MANY, ["label", "list", "--no-db", "--json"])
case("revlab_lla_nodb_json", SAME_ON_MANY, ["label", "list-all", "--no-db", "--json"])

# Invalid labels already sitting in JSONL
case("revlab_ll_bad_jsonl_slash", jsonl(_i("a-1", labels=["a/b"])), ["label", "list", "--json"])
case("revlab_ll_bad_jsonl_space", jsonl(_i("a-1", labels=["a b"])), ["label", "list", "--json"])
case("revlab_ll_bad_jsonl_uni", jsonl(_i("a-1", labels=["café"])), ["label", "list", "--json"])
case("revlab_ll_bad_jsonl_empty", jsonl(_i("a-1", labels=[""])), ["label", "list", "--json"])
case("revlab_lla_bad_jsonl_slash", jsonl(_i("a-1", labels=["a/b"])), ["label", "list-all", "--json"])

# ============================================================================
# 2. `label add` and `label remove`
# ============================================================================

# Valid label forms: colon, hyphen, underscore, uppercase, digits, 50-char
case("revlab_la_colon_hyphen_upper_json", ONE, ["label", "add", "a-1", "Team:Back-End_V2", "--json"])
case("revlab_la_colon_hyphen_upper_text", ONE, ["label", "add", "a-1", "Team:Back-End_V2"])
case("revlab_la_provides_empty_suffix", ONE, ["label", "add", "a-1", "provides:", "--json"])
case("revlab_la_len50", ONE, ["label", "add", "a-1", "a" * 50, "--json"])
case("revlab_la_len51_err", ONE, ["label", "add", "a-1", "a" * 51, "--json"])

# Invalid label names: slash, unicode, space, empty, dot, comma-in-positional
case("revlab_la_slash_json", ONE, ["label", "add", "a-1", "feat/ui", "--json"])
case("revlab_la_slash_text", ONE, ["label", "add", "a-1", "feat/ui"])
case("revlab_la_uni_json", ONE, ["label", "add", "a-1", "café", "--json"])
case("revlab_la_emoji_json", ONE, ["label", "add", "a-1", "🔥", "--json"])
case("revlab_la_space_json", ONE, ["label", "add", "a-1", "has space", "--json"])
case("revlab_la_padded_pos_json", ONE, ["label", "add", "a-1", " bug ", "--json"])
case("revlab_la_empty_pos_json", ONE, ["label", "add", "a-1", "", "--json"])
case("revlab_la_empty_flag_json", ONE, ["label", "add", "a-1", "-l", " , ", "--json"])
case("revlab_la_dot_json", ONE, ["label", "add", "a-1", "v1.0", "--json"])
case("revlab_la_comma_pos_json", ONE, ["label", "add", "a-1", "a,b", "--json"])
case("revlab_lr_slash_json", ONE, ["label", "remove", "a-1", "feat/ui", "--json"])
case("revlab_lr_uni_json", ONE, ["label", "remove", "a-1", "café", "--json"])
case("revlab_lr_space_json", ONE, ["label", "remove", "a-1", "has space", "--json"])
case("revlab_lr_empty_pos_json", ONE, ["label", "remove", "a-1", "", "--json"])

# Adding twice / idempotence / removing missing
EXISTING_LBL = jsonl(_i("a-1", "One", labels=["bug", "p1"]), _i("a-2", "Two", labels=["feat"]))
case("revlab_la_exists_json", EXISTING_LBL, ["label", "add", "a-1", "bug", "--json"])
case("revlab_la_exists_text", EXISTING_LBL, ["label", "add", "a-1", "bug"])
case("revlab_la_same_twice_call_json", ONE, ["label", "add", "a-1", "urgent", "urgent", "--json"])
case("revlab_la_same_twice_call_text", ONE, ["label", "add", "a-1", "urgent", "urgent"])
case("revlab_la_same_issue_twice_json", ONE, ["label", "add", "a-1", "a-1", "urgent", "--json"])
case("revlab_lr_not_found_json", EXISTING_LBL, ["label", "remove", "a-1", "nope", "--json"])
case("revlab_lr_not_found_text", EXISTING_LBL, ["label", "remove", "a-1", "nope"])
case("revlab_lr_same_twice_call_json", EXISTING_LBL, ["label", "remove", "a-1", "bug", "bug", "--json"])
case("revlab_lr_same_issue_twice_json", EXISTING_LBL, ["label", "remove", "a-1", "a-1", "bug", "--json"])
case("revlab_lr_one_json", EXISTING_LBL, ["label", "remove", "a-1", "bug", "--json"])
case("revlab_lr_one_text", EXISTING_LBL, ["label", "remove", "a-1", "bug"])

# Multiple issues and multiple labels in one call (positional & -l)
case("revlab_la_multi_issues_pos_json", THREE, ["label", "add", "a-1", "a-2", "a-3", "urgent", "--json"])
case("revlab_la_multi_issues_pos_text", THREE, ["label", "add", "a-1", "a-2", "a-3", "urgent"])
case("revlab_la_multi_labels_pos_json", ONE, ["label", "add", "a-1", "backend", "urgent", "v2", "--json"])
case("revlab_la_multi_both_pos_json", EXISTING_LBL, ["label", "add", "a-1", "a-2", "bug", "newlbl", "--json"])
case("revlab_la_flag_comma_trim_json", TWO, ["label", "add", "a-1", "a-2", "-l", " alpha , , beta ", "-l", "gamma", "--json"])
case("revlab_la_flag_id_like_lbl", TWO, ["label", "add", "a-1", "-l", "a-2", "--json"])
case("revlab_la_pos_id_like_last", ONE, ["label", "add", "a-1", "needs-review", "--json"])
case("revlab_la_upper_second_as_lbl", TWO, ["label", "add", "A-1", "A-2", "urgent", "--json"])
case("revlab_la_reversed_args_hint", ONE, ["label", "add", "urgent", "a-1", "--json"])
case("revlab_lr_multi_both_json", EXISTING_LBL, ["label", "remove", "a-1", "a-2", "-l", "bug,feat,missing", "--json"])
case("revlab_lr_multi_both_text", EXISTING_LBL, ["label", "remove", "a-1", "a-2", "-l", "bug,feat,missing"])

# 64-label limit
case("revlab_la_63_to_64_ok", FULL63, ["label", "add", "a-1", "l63", "--json"])
case("revlab_la_64_exists_ok", FULL64, ["label", "add", "a-1", "l00", "--json"])
case("revlab_la_64_new_err", FULL64, ["label", "add", "a-1", "l64", "--json"])

# Partial IDs, prefix disambiguation, statuses, tombstones, output modes, --no-auto-flush
case("revlab_la_part_pfx_json", PFX_A, ["@bundle", "label", "add", "1", "urgent", "--json"])
case("revlab_lr_part_pfx_json", PFX_A, ["@bundle", "label", "remove", "1", "bug", "--json"])
case("revlab_la_part_child_json", CHILD_IDS, ["label", "add", "1.1", "nested", "--json"])
case("revlab_lr_part_child_json", CHILD_IDS, ["label", "remove", "1.1", "child", "--json"])
case("revlab_la_part_ambig", AMBIG_IDS, ["label", "add", "ab", "urgent", "--json"])
case("revlab_la_closed_ok", SAME_ON_MANY, ["label", "add", "a-3", "post:close", "--json"])
case("revlab_la_tomb_err", SAME_ON_MANY, ["label", "add", "a-5", "urgent", "--json"])
case("revlab_lr_tomb_err", SAME_ON_MANY, ["label", "remove", "a-5", "bug", "--json"])
case("revlab_la_toon", ONE, ["label", "add", "a-1", "urgent", "--format", "toon"])
case("revlab_la_quiet", ONE, ["label", "add", "a-1", "urgent", "-q"])
case("revlab_la_tty", EXISTING_LBL, ["@tty", "label", "add", "a-1", "bug", "newlbl"])
case("revlab_lr_tty", EXISTING_LBL, ["@tty", "label", "remove", "a-1", "bug", "nope"])
case("revlab_la_nodb", ONE, ["label", "add", "a-1", "urgent", "--no-db", "--json"])
case("revlab_la_no_flush", EXISTING_LBL, ["label", "add", "a-1", "a-2", "-l", "ops:new", "--no-auto-flush", "--json"])
case("revlab_lr_no_flush", EXISTING_LBL, ["label", "remove", "a-1", "bug", "--no-auto-flush", "--json"])

# ============================================================================
# 3. `label rename`
# ============================================================================

RENAME_MIX = jsonl(
    _i("a-1", "One", labels=["old", "keep"]),
    _i("a-2", "Two", labels=["old", "new"]),
    _closed("a-3", title="Three", labels=["old"]),
    _tomb("a-4", labels=["old"]),
)
case("revlab_lren_multi_conflict_json", RENAME_MIX, ["label", "rename", "old", "new", "--json"])
case("revlab_lren_multi_conflict_text", RENAME_MIX, ["label", "rename", "old", "new"])
case("revlab_lren_one_text", EXISTING_LBL, ["label", "rename", "bug", "defect"])
case("revlab_lren_zero_json", EXISTING_LBL, ["label", "rename", "absent", "new", "--json"])
case("revlab_lren_zero_text", EXISTING_LBL, ["label", "rename", "absent", "new"])
case("revlab_lren_same_json", EXISTING_LBL, ["label", "rename", "bug", "bug", "--json"])
case("revlab_lren_same_text", EXISTING_LBL, ["label", "rename", "bug", "bug"])
case("revlab_lren_bad_old", EXISTING_LBL, ["label", "rename", "a/b", "new", "--json"])
case("revlab_lren_bad_new", EXISTING_LBL, ["label", "rename", "bug", "has space", "--json"])
case("revlab_lren_toon", RENAME_MIX, ["label", "rename", "old", "new", "--format", "toon"])
case("revlab_lren_tty", RENAME_MIX, ["@tty", "label", "rename", "old", "new"])
case("revlab_lren_no_flush", RENAME_MIX, ["label", "rename", "old", "new", "--no-auto-flush", "--json"])

# ============================================================================
# 4. `reopen`
# ============================================================================

REOPEN_MIX = jsonl(
    _closed("a-1", title="ClosedOne", close_reason="done", closed_by_session="s1", defer_until="2026-12-01T00:00:00Z", bypassed_policy=True, bypass_reason="ok", policy_gates_fired=["g1"]),
    _i("a-2", "OpenOne", status="open"),
    _i("a-3", "InProg", status="in_progress"),
    _i("a-4", "DeferredOne", status="deferred", defer_until="2026-12-01T00:00:00Z"),
    _i("a-5", "BlockedOne", status="blocked"),
    _i("a-6", "CustomOne", status="review"),
    _tomb("a-7"),
    _closed("a-8", title="ClosedTwo"),
)
REOPEN_BLOCKER = jsonl(
    _closed("a-1", title="Blocker"),
    _i("a-2", "Waiting", dependencies=[dep("a-2", "a-1")]),
)

case("revlab_reopen_closed_json", REOPEN_MIX, ["reopen", "a-1", "--json"])
case("revlab_reopen_closed_text", REOPEN_MIX, ["reopen", "a-1"])
case("revlab_reopen_closed_robot", REOPEN_MIX, ["reopen", "a-1", "--robot"])
case("revlab_reopen_closed_quiet", REOPEN_MIX, ["reopen", "a-1", "-q"])
case("revlab_reopen_closed_toon", REOPEN_MIX, ["reopen", "a-1", "--format", "toon"])
case("revlab_reopen_closed_tty", REOPEN_MIX, ["@tty", "reopen", "a-1"])
case("revlab_reopen_closed_nodb", REOPEN_MIX, ["reopen", "a-1", "--no-db", "--json"])
case("revlab_reopen_closed_no_flush", REOPEN_MIX, ["reopen", "a-1", "--no-auto-flush", "--json"])
case("revlab_reopen_blocker_read", REOPEN_BLOCKER, ["reopen", "a-1", "--json"])
case("revlab_reopen_blocker_no_flush", REOPEN_BLOCKER, ["reopen", "a-1", "--no-auto-flush", "--json"])

case("revlab_reopen_open_json", REOPEN_MIX, ["reopen", "a-2", "--json"])
case("revlab_reopen_open_text", REOPEN_MIX, ["reopen", "a-2"])
case("revlab_reopen_tomb_json", REOPEN_MIX, ["reopen", "a-7", "--json"])
case("revlab_reopen_tomb_text", REOPEN_MIX, ["reopen", "a-7"])
case("revlab_reopen_all_states_json", REOPEN_MIX, ["reopen", "a-1", "a-2", "a-3", "a-4", "a-5", "a-6", "a-7", "a-8", "--json"])
case("revlab_reopen_all_states_text", REOPEN_MIX, ["reopen", "a-1", "a-2", "a-3", "a-4", "a-5", "a-6", "a-7", "a-8"])
case("revlab_reopen_all_states_tty", REOPEN_MIX, ["@tty", "reopen", "a-1", "a-2", "a-7"])

case("revlab_reopen_reason_text", REOPEN_MIX, ["reopen", "a-1", "a-8", "--reason", "regression found"])
case("revlab_reopen_reason_json", REOPEN_MIX, ["reopen", "a-1", "a-8", "--reason", "regression found", "--json"])
case("revlab_reopen_reason_empty", REOPEN_MIX, ["reopen", "a-1", "--reason", "", "--json"])
case("revlab_reopen_reason_blank", REOPEN_MIX, ["reopen", "a-1", "--reason", "   ", "--json"])
case("revlab_reopen_reason_hyphen", REOPEN_MIX, ["reopen", "a-1", "-r", "-recheck", "--json"])
case("revlab_reopen_reason_ctrl_text", REOPEN_MIX, ["reopen", "a-1", "-r", "bad\tline\nnext"])
case("revlab_reopen_reason_skip_only", REOPEN_MIX, ["reopen", "a-2", "a-7", "--reason", "ignored", "--json"])

case("revlab_reopen_dup_closed_err", REOPEN_MIX, ["reopen", "a-1", "a-1", "--json"])
case("revlab_reopen_dup_open_ok", REOPEN_MIX, ["reopen", "a-2", "a-2", "--json"])
case("revlab_reopen_part_pfx_json", PFX_A_CLOSED, ["@bundle", "reopen", "1", "--json"])
case("revlab_reopen_part_upper", REOPEN_MIX, ["reopen", "A-1", "--json"])
case("revlab_reopen_miss", REOPEN_MIX, ["reopen", "a-999", "--json"])

case("revlab_reopen_no_ids_lt_text", bundle(**{"issues.jsonl": REOPEN_MIX, "last-touched": "a-1\n"}), ["@bundle", "reopen"])
case("revlab_reopen_no_ids_lt_json_err", bundle(**{"issues.jsonl": REOPEN_MIX, "last-touched": "a-1\n"}), ["@bundle", "reopen", "--json"])
case("revlab_reopen_no_ids_missing_lt", REOPEN_MIX, ["reopen", "--json"])

# ============================================================================
# 5. `defer` and `undefer`
# ============================================================================

DEFER_MIX = jsonl(
    _i("a-1", "OpenOne", status="open"),
    _i("a-2", "InProg", status="in_progress"),
    _i("a-3", "AlreadyDef", status="deferred", defer_until="2026-10-01T12:00:00Z"),
    _i("a-4", "OpenWithUntil", status="open", defer_until="2026-10-01T12:00:00Z"),
    _i("a-5", "InProgWithUntil", status="in_progress", defer_until="2026-10-01T12:00:00Z"),
    _closed("a-6", title="ClosedPlain"),
    _closed("a-7", title="ClosedWithUntil", defer_until="2026-10-01T12:00:00Z"),
    _tomb("a-8", defer_until="2026-10-01T12:00:00Z"),
)

# Indefinite, past, present, and future --until
case("revlab_def_indef_json", ONE, ["defer", "a-1", "--json"])
case("revlab_def_indef_text", ONE, ["defer", "a-1"])
case("revlab_def_past_rfc_json", ONE, ["defer", "a-1", "--until", "2020-01-01T00:00:00Z", "--json"])
case("revlab_def_past_rfc_text", ONE, ["defer", "a-1", "--until", "2020-01-01T00:00:00Z"])
case("revlab_def_past_ymd_json", ONE, ["defer", "a-1", "--until", "2020-01-15", "--json"])
case("revlab_def_past_rel_eq_json", ONE, ["defer", "a-1", "--until=-2d", "--json"])
case("revlab_def_past_rel_space_err", ONE, ["defer", "a-1", "--until", "-2d", "--json"])
case("revlab_def_past_yesterday_json", ONE, ["defer", "a-1", "--until", "yesterday", "--json"])
case("revlab_def_now_zero_plus_json", ONE, ["defer", "a-1", "--until=+0d", "--json"])
case("revlab_def_fut_rfc_json", ONE, ["defer", "a-1", "--until", "2027-06-15T10:30:00Z", "--json"])
case("revlab_def_fut_rfc_offset_json", ONE, ["defer", "a-1", "--until", "2026-10-01T14:00:00+02:00", "--json"])
case("revlab_def_fut_rfc_offset_sec", ONE, ["defer", "a-1", "--until", "2026-10-01T14:00:00+02:00:00", "--json"])
case("revlab_def_fut_rfc_space_json", ONE, ["defer", "a-1", "--until", "2026-10-01 12:00:00Z", "--json"])
case("revlab_def_fut_rfc_lower_json", ONE, ["defer", "a-1", "--until", "2026-10-01t12:00:00z", "--json"])
case("revlab_def_fut_rfc_frac_json", ONE, ["defer", "a-1", "--until", "2026-10-01T12:00:00.123456Z", "--json"])
case("revlab_def_fut_short_ymd_json", ONE, ["defer", "a-1", "--until", "2027-1-5", "--json"])
case("revlab_def_fut_rel_m_json", ONE, ["defer", "a-1", "--until", "+30m", "--json"])
case("revlab_def_fut_rel_h_json", ONE, ["defer", "a-1", "--until", "+3h", "--json"])
case("revlab_def_fut_rel_d_json", ONE, ["defer", "a-1", "--until", "+5d", "--json"])
case("revlab_def_fut_rel_w_json", ONE, ["defer", "a-1", "--until", "+2w", "--json"])
case("revlab_def_fut_today_json", ONE, ["defer", "a-1", "--until", "today", "--json"])
case("revlab_def_fut_tomorrow_json", ONE, ["defer", "a-1", "--until", "tomorrow", "--json"])
case("revlab_def_fut_nextweek_json", ONE, ["defer", "a-1", "--until", "next-week", "--json"])
case("revlab_def_bad_until_unit", ONE, ["defer", "a-1", "--until", "+1y", "--json"])
case("revlab_def_bad_until_upper", ONE, ["defer", "a-1", "--until", "+1D", "--json"])
case("revlab_def_bad_until_text", ONE, ["defer", "a-1", "--until", "someday", "--json"])

# Defer state matrix, transition comments, partial IDs, modes, no-auto-flush
case("revlab_def_mix_same_until_json", DEFER_MIX, ["defer", "a-1", "a-2", "a-3", "a-4", "a-6", "a-8", "--until", "2026-10-01T14:00:00+02:00", "--json"])
case("revlab_def_mix_same_until_text", DEFER_MIX, ["defer", "a-1", "a-2", "a-3", "a-6", "a-8", "--until", "2026-10-01T12:00:00Z"])
case("revlab_def_change_until_json", DEFER_MIX, ["defer", "a-3", "--until", "+7d", "--json"])
case("revlab_def_clear_until_json", DEFER_MIX, ["defer", "a-3", "--json"])
case("revlab_def_tc_open_json", DEFER_MIX, ["defer", "a-1", "--until", "+1d", "--transition-comment", "waiting on review", "--json"])
case("revlab_def_tc_same_status_err", DEFER_MIX, ["defer", "a-3", "--until", "+7d", "--transition-comment", "nope", "--json"])
case("revlab_def_part_pfx_json", PFX_A, ["@bundle", "defer", "1", "--until", "+1d", "--json"])
case("revlab_def_robot", ONE, ["defer", "a-1", "--until", "+1d", "--robot"])
case("revlab_def_quiet", ONE, ["defer", "a-1", "--until", "+1d", "-q"])
case("revlab_def_toon", ONE, ["defer", "a-1", "--until", "+1d", "--format", "toon"])
case("revlab_def_tty", DEFER_MIX, ["@tty", "defer", "a-1", "a-6", "--until", "+1d"])
case("revlab_def_no_flush_fut", ONE, ["defer", "a-1", "--until", "+1d", "--no-auto-flush", "--json"])
case("revlab_def_no_flush_past", ONE, ["defer", "a-1", "--until", "2020-01-01T00:00:00Z", "--no-auto-flush", "--json"])

# Undefer state matrix
case("revlab_undef_mix_json", DEFER_MIX, ["undefer", "a-1", "a-3", "a-4", "a-5", "a-6", "a-7", "a-8", "--json"])
case("revlab_undef_mix_text", DEFER_MIX, ["undefer", "a-1", "a-3", "a-4", "a-5", "a-6", "a-7", "a-8"])
case("revlab_undef_tc_mix_json", DEFER_MIX, ["undefer", "a-3", "a-5", "--transition-comment", "ready now", "--json"])
case("revlab_undef_part_pfx_json", PFX_A_DEFERRED, ["@bundle", "undefer", "1", "--json"])
case("revlab_undef_robot", DEFER_MIX, ["undefer", "a-3", "--robot"])
case("revlab_undef_quiet", DEFER_MIX, ["undefer", "a-3", "-q"])
case("revlab_undef_toon", DEFER_MIX, ["undefer", "a-3", "--format", "toon"])
case("revlab_undef_tty", DEFER_MIX, ["@tty", "undefer", "a-3", "a-1"])
case("revlab_undef_no_flush", DEFER_MIX, ["undefer", "a-3", "a-4", "--no-auto-flush", "--json"])

# ============================================================================
# 6. `delete`
# ============================================================================

DEL_CHAIN = jsonl(
    _i("a-1", "Root", labels=["bug", "core"], comments=[
        comment("a-1", id=1, author="alice", text="first note"),
        comment("a-1", id=2, author="bob", text="second \"quoted\" café", created_at="2026-01-02T05:00:00Z"),
    ]),
    _i("a-2", "DirectDep", dependencies=[dep("a-2", "a-1", "blocks")]),
    _i("a-3", "TransitiveDep", dependencies=[dep("a-3", "a-2", "blocks")]),
    _i("a-4", "RelatedOnly", dependencies=[dep("a-4", "a-1", "related")]),
)
DEL_COMM = jsonl(
    _i("a-1", "WithComments", labels=["bug", "p1"], comments=[
        comment("a-1", id=1, author="alice", text="note one"),
        comment("a-1", id=2, author="bob", text="note two", created_at="2026-01-02T06:00:00Z"),
    ]),
    _i("a-2", "Survivor"),
)
DEL_EXT = jsonl(
    _i("a-1", "WithExternal", dependencies=[dep("a-1", "external:other:cap", "blocks")]),
    _i("a-2", "Other"),
)
DEL_CYCLE = jsonl(
    _i("a-1", "CycA", dependencies=[dep("a-1", "a-2")]),
    _i("a-2", "CycB", dependencies=[dep("a-2", "a-1")]),
    _i("a-3", "Standalone"),
)
DEL_TOMBS = jsonl(
    _i("a-1", "KeepMe"),
    _tomb("a-2", labels=["old"]),
    _tomb("a-3", comments=[comment("a-3", id=1, author="alice", text="bye")]),
)
DEL_CLOSED = jsonl(
    _closed("a-1", title="ClosedDel", close_reason="done", bypassed_policy=True, bypass_reason="ok", policy_gates_fired=["g1"]),
    _i("a-2", "Other"),
)

# Soft delete: plain, with comments, closed, reason, related-only, external dep
case("revlab_del_one_json", TWO, ["delete", "a-1", "--json"])
case("revlab_del_one_text", TWO, ["delete", "a-1"])
case("revlab_del_comm_soft_json", DEL_COMM, ["delete", "a-1", "--json"])
case("revlab_del_comm_soft_text", DEL_COMM, ["delete", "a-1"])
case("revlab_del_comm_hard_json", DEL_COMM, ["delete", "a-1", "--hard", "--json"])
case("revlab_del_comm_hard_text", DEL_COMM, ["delete", "a-1", "--hard"])
case("revlab_del_closed_soft_json", DEL_CLOSED, ["delete", "a-1", "--json"])
case("revlab_del_reason_custom", TWO, ["delete", "a-1", "--reason", "duplicate of a-2", "--json"])
case("revlab_del_reason_empty", TWO, ["delete", "a-1", "--reason", "", "--json"])
case("revlab_del_related_only_json", jsonl(_i("a-1", "Target"), _i("a-2", "Rel", dependencies=[dep("a-2", "a-1", "related")])), ["delete", "a-1", "--json"])
case("revlab_del_ext_soft_json", DEL_EXT, ["delete", "a-1", "--json"])
case("revlab_del_ext_hard_json", DEL_EXT, ["delete", "a-1", "--hard", "--json"])

# Dependents: preview (no --force), --force, --cascade, --dry-run, parent-child, cycle
case("revlab_del_dep_preview_json", DEL_CHAIN, ["delete", "a-1", "--json"])
case("revlab_del_dep_preview_text", DEL_CHAIN, ["delete", "a-1"])
case("revlab_del_dep_preview_over_dry", DEL_CHAIN, ["delete", "a-1", "--dry-run", "--json"])
case("revlab_del_dep_preview_tty", DEL_CHAIN, ["@tty", "delete", "a-1"])
case("revlab_del_dep_force_json", DEL_CHAIN, ["delete", "a-1", "--force", "--json"])
case("revlab_del_dep_force_text", DEL_CHAIN, ["delete", "a-1", "--force"])
case("revlab_del_dep_force_dry_json", DEL_CHAIN, ["delete", "a-1", "--force", "--dry-run", "--json"])
case("revlab_del_dep_force_dry_text", DEL_CHAIN, ["delete", "a-1", "--force", "--dry-run"])
case("revlab_del_dep_force_hard_json", DEL_CHAIN, ["delete", "a-1", "--force", "--hard", "--json"])
case("revlab_del_dep_cascade_json", DEL_CHAIN, ["delete", "a-1", "--cascade", "--json"])
case("revlab_del_dep_cascade_text", DEL_CHAIN, ["delete", "a-1", "--cascade"])
case("revlab_del_dep_cascade_dry_json", DEL_CHAIN, ["delete", "a-1", "--cascade", "--dry-run", "--json"])
case("revlab_del_dep_cascade_dry_text", DEL_CHAIN, ["delete", "a-1", "--cascade", "--dry-run"])
case("revlab_del_force_cascade_err", DEL_CHAIN, ["delete", "a-1", "--force", "--cascade", "--json"])

case("revlab_del_child_blocks_parent", CHILD_IDS, ["delete", "a-1.1", "--json"])
case("revlab_del_parent_ok", CHILD_IDS, ["delete", "a-1", "--json"])
case("revlab_del_cycle_preview", DEL_CYCLE, ["delete", "a-1", "--json"])
case("revlab_del_cycle_force", DEL_CYCLE, ["delete", "a-1", "--force", "--json"])
case("revlab_del_cycle_cascade", DEL_CYCLE, ["delete", "a-1", "--cascade", "--json"])

# Partial IDs, prefix disambiguation, --force --hard partial ID bug check, --from-file
case("revlab_del_part_pfx_json", PFX_A, ["@bundle", "delete", "1", "--json"])
case("revlab_del_part_pfx_force_hard", PFX_A_DEP, ["@bundle", "delete", "1", "--force", "--hard", "--json"])
case("revlab_del_part_force_hard_text", PFX_A_DEP, ["@bundle", "delete", "1", "--force", "--hard"])
case("revlab_del_part_force_hard_tty", PFX_A_DEP, ["@bundle", "@tty", "delete", "1", "--force", "--hard"])
case("revlab_del_dup_sorted", THREE, ["delete", "a-3", "A-1", "a-3", "--json"])
case("revlab_del_from_file_json", bundle(root={"ids.txt": "# header\n\n a-2 \na-1\na-2\n"}, **{"issues.jsonl": THREE}), ["@bundle", "delete", "--from-file", "ids.txt", "--json"])
case("revlab_del_from_file_miss", bundle(**{"issues.jsonl": THREE}), ["@bundle", "delete", "--from-file", "nope.txt", "--json"])

# Purge all tombstones, already-tombstone, last-touched, output modes, --no-auto-flush
case("revlab_del_purge_all_json", DEL_TOMBS, ["delete", "--hard", "--json"])
case("revlab_del_purge_all_text", DEL_TOMBS, ["delete", "--hard"])
case("revlab_del_purge_dry_json", DEL_TOMBS, ["delete", "--hard", "--dry-run", "--json"])
case("revlab_del_purge_dry_text", DEL_TOMBS, ["delete", "--hard", "--dry-run"])
case("revlab_del_purge_none_json", TWO, ["delete", "--hard", "--json"])
case("revlab_del_purge_none_text", TWO, ["delete", "--hard"])
case("revlab_del_already_tomb_json", DEL_TOMBS, ["delete", "a-2", "--reason", "ignored", "--json"])
case("revlab_del_clears_lt", bundle(**{"issues.jsonl": TWO, "last-touched": "a-1\nunknown\n"}), ["@bundle", "delete", "a-1", "--json"])
case("revlab_del_keeps_other_lt", bundle(**{"issues.jsonl": TWO, "last-touched": "a-2\nunknown\n"}), ["@bundle", "delete", "a-1", "--json"])
case("revlab_del_preview_keeps_lt", bundle(**{"issues.jsonl": DEL_CHAIN, "last-touched": "a-1\nunknown\n"}), ["@bundle", "delete", "a-1", "--json"])
case("revlab_del_no_ids_err", TWO, ["delete", "--json"])
case("revlab_del_miss_err", TWO, ["delete", "a-999", "--json"])
case("revlab_del_quiet", TWO, ["delete", "a-1", "-q"])
case("revlab_del_toon", TWO, ["delete", "a-1", "--format", "toon"])
case("revlab_del_tty", DEL_COMM, ["@tty", "delete", "a-1"])
case("revlab_del_nodb", DEL_COMM, ["delete", "a-1", "--no-db", "--json"])
case("revlab_del_soft_no_flush", DEL_COMM, ["delete", "a-1", "--no-auto-flush", "--json"])
case("revlab_del_force_no_flush", DEL_CHAIN, ["delete", "a-1", "--force", "--no-auto-flush", "--json"])
case("revlab_del_hard_no_flush", DEL_COMM, ["delete", "a-1", "--hard", "--no-auto-flush", "--json"])
case("revlab_del_purge_no_flush", DEL_TOMBS, ["delete", "--hard", "--no-auto-flush", "--json"])

# ============================================================================
# 7. Extended adversarial cases (env TOON/JSON, default/env prefix, partial --force --hard,
#    multi-failure partial DB state, conditional-blocks/waits-for, CRLF --from-file, etc.)
# ============================================================================

SUBSTR_DEP = jsonl(
    _i("a-xyz", "Target", labels=["bug"]),
    _i("a-2", "DepOnXyz", dependencies=[dep("a-2", "a-xyz", "blocks")]),
)
NO_CFG_BR = bundle(**{
    "issues.jsonl": jsonl(_i("br-1", "One", labels=["bug"]), _i("br-10", "Ten", labels=["feat"])),
    "config.yaml": "",
})
CFG_DASH_PFX = bundle(**{
    "issues.jsonl": jsonl(_i("xy-1", "One", labels=["bug"]), _i("xy-10", "Ten", labels=["feat"])),
    "config.yaml": "issue-prefix: XY\n",
})
ENV_PFX_A = bundle(**{
    "issues.jsonl": jsonl(_i("a-1", "One", labels=["bug"]), _i("a-10", "Ten", labels=["feat"])),
    "config.yaml": "",
})
COND_WAITS = jsonl(
    _i("a-1", "Core"),
    _i("a-2", "Cond", dependencies=[dep("a-2", "a-1", "conditional-blocks")]),
    _i("a-3", "Waits", dependencies=[dep("a-3", "a-1", "waits-for")]),
)
TOMB_WITH_DEP = jsonl(
    _tomb("a-1", dependencies=[dep("a-1", "a-2", "related")]),
    _i("a-2", "Open"),
)
DEL_EXT_AND_LOCAL = jsonl(
    _i("a-1", "Both", dependencies=[dep("a-1", "external:other:cap", "blocks"), dep("a-1", "a-2", "related")]),
    _i("a-2", "Local"),
)
DEL_SURV_EXT = jsonl(
    _i("a-1", "Gone"),
    _i("a-2", "SurvExt", dependencies=[dep("a-2", "external:other:cap", "blocks")]),
)

# Env TOON & JSON + quiet/robot combos
case("revlab_lla_env_toon", SAME_ON_MANY, ["@TOON_DEFAULT_FORMAT=toon", "label", "list-all"])
case("revlab_ll_env_toon", SAME_ON_MANY, ["@TOON_DEFAULT_FORMAT=toon", "label", "list"])
case("revlab_ll_issue_env_toon", MANY_LABELS_ONE, ["@TOON_DEFAULT_FORMAT=toon", "label", "list", "a-1"])
case("revlab_la_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "label", "add", "a-1", "urgent"])
case("revlab_lr_env_toon", EXISTING_LBL, ["@TOON_DEFAULT_FORMAT=toon", "label", "remove", "a-1", "bug"])
case("revlab_lren_env_toon", RENAME_MIX, ["@TOON_DEFAULT_FORMAT=toon", "label", "rename", "old", "new"])
case("revlab_reopen_env_toon", REOPEN_MIX, ["@TOON_DEFAULT_FORMAT=toon", "reopen", "a-1"])
case("revlab_def_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "defer", "a-1", "--until", "+1d"])
case("revlab_undef_env_toon", DEFER_MIX, ["@TOON_DEFAULT_FORMAT=toon", "undefer", "a-3"])
case("revlab_del_env_toon", TWO, ["@TOON_DEFAULT_FORMAT=toon", "delete", "a-1"])
case("revlab_del_preview_env_toon", DEL_CHAIN, ["@TOON_DEFAULT_FORMAT=toon", "delete", "a-1"])
case("revlab_reopen_env_json_quiet", REOPEN_MIX, ["@BR_OUTPUT_FORMAT=json", "reopen", "a-1", "-q"])
case("revlab_def_robot_quiet", ONE, ["defer", "a-1", "--until", "+1d", "--robot", "-q"])
case("revlab_def_robot_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "defer", "a-1", "--until", "+1d", "--robot"])
case("revlab_reopen_robot_env_toon", REOPEN_MIX, ["@TOON_DEFAULT_FORMAT=toon", "reopen", "a-1", "--robot"])
case("revlab_la_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "label", "add", "a-1", "urgent", "-q"])
case("revlab_del_env_json_quiet", TWO, ["@BR_OUTPUT_FORMAT=json", "delete", "a-1", "-q"])

# Default "br", hyphenated config key, and BD_PREFIX env prefix resolution
case("revlab_ll_part_default_br", NO_CFG_BR, ["@bundle", "label", "list", "1", "--json"])
case("revlab_la_part_default_br", NO_CFG_BR, ["@bundle", "label", "add", "1", "urgent", "--json"])
case("revlab_del_part_default_br", NO_CFG_BR, ["@bundle", "delete", "1", "--json"])
case("revlab_ll_part_cfg_dash_pfx", CFG_DASH_PFX, ["@bundle", "label", "list", "1", "--json"])
case("revlab_ll_part_env_pfx", ENV_PFX_A, ["@bundle", "@BD_PREFIX=a", "label", "list", "1", "--json"])

# Partial ID in delete --force --hard (non-ambiguous substring & padded) + label list TTY
case("revlab_del_part_substr_force_hard", SUBSTR_DEP, ["delete", "xyz", "--force", "--hard", "--json"])
case("revlab_del_part_substr_force_hard_tty", SUBSTR_DEP, ["@tty", "delete", "xyz", "--force", "--hard"])
case("revlab_del_padded_force_hard", SUBSTR_DEP, ["delete", " a-xyz ", "--force", "--hard", "--json"])
case("revlab_ll_issue_padded_tty", MANY_LABELS_ONE, ["@tty", "label", "list", "  a-1  "])
case("revlab_ll_issue_part_substr_tty", SUBSTR_DEP, ["@tty", "label", "list", "xyz"])

# Positional partial IDs vs -l, partial multi-issue failure, rename last-touched
case("revlab_la_part_two_pos", TWO, ["label", "add", "1", "2", "urgent", "--json"])
case("revlab_la_part_two_flag", TWO, ["label", "add", "1", "2", "-l", "urgent", "--json"])
case("revlab_la_open_then_tomb_err", SAME_ON_MANY, ["label", "add", "a-1", "a-5", "urgent", "--json"])
case("revlab_la_63_two_labels_err", FULL63, ["label", "add", "a-1", "a-2", "-l", "l63,l64", "--json"])
case("revlab_lren_keeps_lt", bundle(**{"issues.jsonl": RENAME_MIX, "last-touched": "a-1\nunknown\n"}), ["@bundle", "label", "rename", "old", "new", "--json"])

# Reopen id-less edge cases
case("revlab_reopen_no_ids_lt_wrong_actor", bundle(**{"issues.jsonl": REOPEN_MIX, "last-touched": "a-1\nsomeone_else\n"}), ["@bundle", "reopen"])
case("revlab_reopen_no_ids_lt_open", bundle(**{"issues.jsonl": REOPEN_MIX, "last-touched": "a-2\nunknown\n"}), ["@bundle", "reopen"])
case("revlab_reopen_no_ids_lt_env_toon", bundle(**{"issues.jsonl": REOPEN_MIX, "last-touched": "a-1\nunknown\n"}), ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "reopen"])

# Defer --until extra edge cases
case("revlab_def_until_padded_spaces", ONE, ["defer", "a-1", "--until", "  +2d  ", "--json"])
case("revlab_def_until_upper_kw", ONE, ["defer", "a-1", "--until", "TOMORROW", "--json"])
case("revlab_def_until_leap_ok", ONE, ["defer", "a-1", "--until", "2028-02-29", "--json"])
case("revlab_def_until_nonleap_err", ONE, ["defer", "a-1", "--until", "2026-02-29", "--json"])
case("revlab_def_until_past_rel_h", ONE, ["defer", "a-1", "--until=-2h", "--json"])
case("revlab_def_until_past_rel_m", ONE, ["defer", "a-1", "--until=-30m", "--json"])
case("revlab_def_until_past_rel_w", ONE, ["defer", "a-1", "--until=-1w", "--json"])

# Delete extra dep/file/external edge cases
case("revlab_del_cond_and_waits_preview", COND_WAITS, ["delete", "a-1", "--json"])
case("revlab_del_parent_and_child_together", CHILD_IDS, ["delete", "a-1", "a-1.1", "--json"])
case("revlab_del_from_file_part_and_pos", bundle(root={"ids.txt": "1\r\n# skip\r\nA-2\r\n"}, **{"issues.jsonl": THREE}), ["@bundle", "delete", "a-3", "--from-file", "ids.txt", "--json"])
case("revlab_del_tomb_with_dep_json", TOMB_WITH_DEP, ["delete", "a-1", "--json"])
case("revlab_del_ext_and_local_hard", DEL_EXT_AND_LOCAL, ["delete", "a-1", "--hard", "--json"])
case("revlab_del_surv_ext_hard", DEL_SURV_EXT, ["delete", "a-1", "--hard", "--json"])

# ============================================================================
# 8. Regression cases discovered by adversarial `random 1000` (seeds 7 & 42)
# ============================================================================

DEL_WISP_TWO = jsonl(
    _i("a-2", "Target"),
    _i("a-wisp-1", "Wisp"),
)
DEL_WISP_TOMB = jsonl(
    _tomb("a-2"),
    _i("a-wisp-1", "Wisp"),
)
DEL_OPEN_CLOSED_AT = jsonl(
    _i("a-1", "OpenWithClosedAt", status="open", closed_at="2026-01-02T03:04:05.120Z"),
)
DEL_CLOSED_NO_DATE = jsonl(
    _i("a-1", "ClosedNoClosedAt", status="closed"),
)

# Bug 5: TTY delete --dry-run with blocked dependents must show Blocked by Dependents, not Dry Run Preview
case("revlab_del_dry_blocked_tty", DEL_CHAIN, ["@tty", "delete", "a-1", "--dry-run"])
case("revlab_del_hard_dry_blocked_tty", DEL_CHAIN, ["@tty", "delete", "a-1", "--hard", "--dry-run"])

# Bug 6: delete --hard (without --no-db) beside wisps triggers AUTO_FLUSH_FAILED (backup + DB purge, JSONL unchanged)
case("revlab_del_hard_wisp_db_json", DEL_WISP_TWO, ["delete", "a-2", "--hard", "--json"])
case("revlab_del_hard_wisp_db_lt", bundle(**{"issues.jsonl": DEL_WISP_TWO, "last-touched": "a-2\nunknown\n"}), ["@bundle", "delete", "a-2", "--hard", "--json"])
case("revlab_del_hard_wisp_db_toon", DEL_WISP_TWO, ["@TOON_DEFAULT_FORMAT=toon", "delete", "A-2", "--hard"])
case("revlab_del_purge_wisp_db_json", DEL_WISP_TOMB, ["delete", "--hard", "--json"])

# Bug 7: soft delete normalizes closed_at via original status (drops stray closed_at on open, repairs missing closed_at on closed)
case("revlab_del_soft_open_closed_at", DEL_OPEN_CLOSED_AT, ["delete", "a-1", "--json"])
case("revlab_del_soft_closed_no_closed_at", DEL_CLOSED_NO_DATE, ["delete", "a-1", "--json"])
