# S101: slice 82-violations: `workflow.required_fields` and `workflow.gates` of `.beads/policy.yaml`, which `br`'s store evaluates
# for each real move of a status (`update`, also `--claim`, `close`, `reopen`, `defer`, `undefer`, `epic close-eligible`) on the
# issue as the change leaves it, and its POLICY_VIOLATION where they aren't met. Before this slice the port refused every move that
# they guard (DISC-025; 12-25: 38 of 4,000 random policies of policy_diff.py).

_S82_ISSUES = jsonl(
    issue("a-1"),
    issue("a-2", status="closed", closed_at=T),
    issue("a-3", status="deferred"),
    issue("a-4", status="in_progress"),
    issue("a-5", status="in_progress", acceptance_criteria="- [x] done\n- [ ] left one\n* [\t] also left  \n```\n- [ ] fenced\n```\n"),
    issue("a-6", status="in_progress", acceptance_criteria="- [x] done\n"),
    issue("a-7", prerequisites="- [x] one\n- [ ] two\n"),
    issue("a-8", prerequisites="- [x] one\n", labels=["hot"], priority=1),
    issue("a-9", acceptance_criteria="  \n"),
    issue("a-10", acceptance_criteria="- [ ] one\n- [x] two\n"),
)


def _s82(name, policy, args, issues=_S82_ISSUES):
    case("viol_" + name, bundle(**{"issues.jsonl": issues, "policy.yaml": policy}), ["@bundle", *args])


_S82_AC = "workflow:\n  required_fields:\n    \"in_progress -> closed\": [acceptance_criteria]\n"
_S82_ACP = "workflow:\n  required_fields:\n    closed: [acceptance_criteria_present]\n"
_S82_PRE = "workflow:\n  required_fields:\n    in_progress: [prerequisites_complete]\n"
_S82_COMMENT = "workflow:\n  required_fields:\n    deferred: [transition_comment]\n    \"closed -> open\": [transition_comment]\n"
_S82_TWO = ("workflow:\n  required_fields:\n    closed: [transition_comment, acceptance_criteria]\n"
            "    \"in_progress -> closed\": [acceptance_criteria_present, acceptance_criteria]\n")
_S82_OPEN = "workflow:\n  required_fields:\n    \"Open -> In_Progress\": [prerequisites_complete]\n"
_S82_GATE = ("workflow:\n  strict: true\n  gates:\n    \"open -> in_progress\":\n      require_all: [ci_green, {min_reviewers: 2}]\n"
             "      require_if:\n        - {label: HOT, priority: [0, 1], gate: security_review}\n        - {priority: [3], gate: ci_green}\n")
_S82_GATE_ZERO = "workflow:\n  strict: true\n  gates:\n    \"open -> in_progress\":\n      require_all: [{min_reviewers: 0}]\n"
_S82_GATE_LOOSE = "workflow:\n  gates:\n    \"open -> in_progress\":\n      require_all: [ci_green]\n"
_S82_BOTH = ("workflow:\n  strict: true\n  required_fields:\n    in_progress: [transition_comment]\n  gates:\n"
             "    \"open -> in_progress\":\n      require_all: [ci_green]\n")

# acceptance criteria: missing, unchecked (outside a fence, any bullet, a blank in the box), checked, after the change
_s82("ac_missing", _S82_AC, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s82("ac_missing_text", _S82_AC, ["close", "a-4", "--reason", "Finished the work"])
_s82("ac_unchecked", _S82_AC, ["close", "a-5", "--reason", "Finished the work", "--json"])
_s82("ac_unchecked_text", _S82_AC, ["close", "a-5", "--reason", "Finished the work"])
_s82("ac_checked", _S82_AC, ["close", "a-6", "--reason", "Finished the work", "--json"])
_s82("ac_upd_given", _S82_AC, ["update", "a-4", "--status", "closed", "--acceptance-criteria", "- [x] all\n", "--json"])
_s82("ac_upd_cleared", _S82_AC, ["update", "a-6", "--status", "closed", "--acceptance-criteria", "", "--json"])
_s82("acp_unchecked_ok", _S82_ACP, ["close", "a-5", "--reason", "Finished the work", "--json"])
_s82("acp_blank", _S82_ACP, ["close", "a-9", "--reason", "Finished the work", "--json"])
_s82("acp_from_open", _S82_ACP, ["close", "a-1", "--reason", "Finished the work", "--json"])
# prerequisites: unchecked, checked, none at all; the key's case
_s82("pre_unchecked", _S82_PRE, ["update", "a-7", "--status", "in_progress", "--json"])
_s82("pre_checked", _S82_PRE, ["update", "a-8", "--status", "in_progress", "--json"])
_s82("pre_none", _S82_PRE, ["update", "a-1", "--claim", "--json"])
_s82("pre_none_text", _S82_PRE, ["update", "a-1", "--claim"])
_s82("pre_upd_given", _S82_PRE, ["update", "a-1", "--status", "in_progress", "--prerequisites", "- [x] ready\n", "--json"])
_s82("pre_key_case", _S82_OPEN, ["update", "a-7", "--status", "IN_PROGRESS", "--json"])
# transition comment: missing, given, blank; defer, reopen, undefer
_s82("comment_defer_missing", _S82_COMMENT, ["defer", "a-1", "--json"])
_s82("comment_defer_given", _S82_COMMENT, ["defer", "a-1", "--transition-comment", "Waiting on the vendor", "--json"])
_s82("comment_upd_given", _S82_COMMENT, ["update", "a-1", "--status", "deferred", "--transition-comment", "Later", "--json"])
_s82("comment_reopen_missing", _S82_COMMENT, ["reopen", "a-2", "--json"])
_s82("comment_reopen_reason", _S82_COMMENT, ["reopen", "a-2", "--reason", "It came back", "--json"])
_s82("comment_undefer_free", _S82_COMMENT, ["undefer", "a-3", "--json"])
_s82("comment_same_status", _S82_COMMENT, ["update", "a-3", "--status", "deferred", "--json"])
# a comment on an issue that the update doesn't move is refused in its turn: after the issues before it, before those after
_s82("comment_same_then", _S82_COMMENT, ["update", "a-1", "a-3", "--status", "deferred", "--transition-comment", "Why", "--json"])
_s82("comment_same_first", _S82_COMMENT, ["update", "a-3", "a-1", "--status", "deferred", "--transition-comment", "Why", "--json"])
_s82("comment_blank_then_same", _S82_COMMENT, ["update", "a-1", "a-3", "--status", "deferred", "--transition-comment", " ", "--json"])
# ... and before what a later issue's own move fails (a gate), or after it: only these tell its turn from storage's later check
_s82("comment_same_then_gate", _S82_BOTH, ["update", "a-4", "a-1", "--status", "in_progress", "--transition-comment", "Go", "--json"])
_s82("comment_gate_then_same", _S82_BOTH, ["update", "a-1", "a-4", "--status", "in_progress", "--transition-comment", "Go", "--json"])
# several requirements, and several issues (the first that fails is said)
_s82("two_fail", _S82_TWO, ["close", "a-5", "--reason", "Finished the work", "--json"])
_s82("two_fail_text", _S82_TWO, ["close", "a-5", "--reason", "Finished the work"])
_s82("two_ids_second", _S82_AC, ["close", "a-6", "a-4", "--reason", "Finished the work", "--json"])
_s82("two_ids_skip_closed", _S82_AC, ["close", "a-2", "a-6", "--reason", "Finished the work", "--json"])
# gates under strict, with no result reported: named, min_reviewers, require_if by label and priority; not under strict
_s82("gate_claim", _S82_GATE, ["update", "a-1", "--claim", "--json"])
_s82("gate_claim_text", _S82_GATE, ["update", "a-1", "--claim"])
_s82("gate_hot", _S82_GATE, ["update", "a-8", "--status", "in_progress", "--json"])
_s82("gate_zero", _S82_GATE_ZERO, ["update", "a-1", "--status", "in_progress", "--json"])
_s82("gate_loose", _S82_GATE_LOOSE, ["update", "a-1", "--status", "in_progress", "--json"])
_s82("gate_other_move", _S82_GATE, ["update", "a-4", "--status", "open", "--json"])
_s82("both_fail", _S82_BOTH, ["update", "a-1", "--status", "in_progress", "--json"])
_s82("both_comment", _S82_BOTH, ["update", "a-1", "--status", "in_progress", "--transition-comment", "Starting", "--json"])
# update leaves the issue as it changes it: criteria given or ticked, labels and priority that pick gates (`update --status closed`
# above is refused before, for `br close`)
_S82_AC_IP = "workflow:\n  required_fields:\n    in_progress: [acceptance_criteria]\n"
_s82("ac_ip_given", _S82_AC_IP, ["update", "a-1", "--status", "in_progress", "--acceptance-criteria", "- [x] all\n", "--json"])
_s82("ac_ip_given_open", _S82_AC_IP, ["update", "a-1", "--status", "in_progress", "--acceptance-criteria", "- [ ] one\n- [ ] two", "--json"])
_s82("ac_ip_untouched", _S82_AC_IP, ["update", "a-10", "--status", "in_progress", "--json"])
_s82("ac_ip_ticked", _S82_AC_IP, ["update", "a-10", "--status", "in_progress", "--check-acceptance", "1", "--json"])
_s82("gate_label_prio", _S82_GATE, ["update", "a-1", "--status", "in_progress", "--add-label", "hot", "-p", "1", "--json"])
_s82("gate_label_gone", _S82_GATE, ["update", "a-8", "--status", "in_progress", "--remove-label", "hot", "--json"])
_s82("gate_prio_three", _S82_GATE, ["update", "a-1", "--status", "in_progress", "-p", "3", "--json"])
# without the database (the others have the one that br makes from the file)
_s82("ac_checked_nodb", _S82_AC, ["close", "a-6", "--reason", "Finished the work", "--json", "--no-db"])
_s82("gate_claim_nodb", _S82_GATE, ["update", "a-1", "--claim", "--json", "--no-db"])
# found by planted wrong specs: a comment of blanks; a fence that only its own mark closes; boxes without a blank after the bullet
# or with no text (an issues list of its own, so that the bundle of the others stays as it was captured)
_s82("comment_defer_blank", _S82_COMMENT, ["defer", "a-1", "--transition-comment", " \t ", "--json"])
_S82_FENCES = jsonl(
    issue("b-1", status="in_progress", acceptance_criteria="- [x] a\n```\n~~~\n- [ ] inside\n```\n"),
    issue("b-2", status="in_progress", acceptance_criteria="-[ ]tight\n- [ ]\n+ [x] done\n"),
)
_s82("ac_fence_marks", _S82_AC, ["close", "b-1", "--reason", "Finished the work", "--json"], _S82_FENCES)
_s82("ac_tight", _S82_AC, ["close", "b-2", "--reason", "Finished the work", "--json"], _S82_FENCES)
# storage's check comes before the capacity of the session (sqlite.rs 7716): both fail, and br says the violation
_S82_SESS = ("workflow:\n  statuses: [open, in_progress, closed, deferred]\n  required_fields:\n    in_progress: [transition_comment]\n"
             "  capacity:\n    scopes:\n      session:\n        statuses:\n          in_progress:\n            hard: 1\n")
_s82("order_capacity", _S82_SESS, ["@BR_SESSION=s1", "update", "a-1", "a-7", "--status", "in_progress", "--json"])
# `close` passes over a blocked issue and a parent with an open child, unless --force, before any rule of the policy: close_policy's
# gates, the graph, required_fields (close.rs 913-1028; 12-25: the port checked them, and refused for a rule what br passes over)
_S82_SKIPS = jsonl(
    issue("c-1", dependencies=[dep("c-1", "c-2")]),
    issue("c-2"),
    issue("c-3", issue_type="epic"),
    issue("c-4", dependencies=[dep("c-4", "c-3", "parent-child")]),
    issue("c-5"),
)
_S82_CLOSE_GATE = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 10\n"
_S82_CLOSED_COMMENT = "workflow:\n  required_fields:\n    closed: [transition_comment]\n"
_S82_NO_CLOSE = "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n"
_s82("skip_blocked_gate", _S82_CLOSE_GATE, ["close", "c-1", "--json"], _S82_SKIPS)
_s82("skip_blocked_req", _S82_CLOSED_COMMENT, ["close", "c-1", "--reason", "Finished the work", "--json"], _S82_SKIPS)
_s82("skip_blocked_graph", _S82_NO_CLOSE, ["close", "c-1", "--json"], _S82_SKIPS)
_s82("skip_parent_req", _S82_CLOSED_COMMENT, ["close", "c-3", "--json"], _S82_SKIPS)
_s82("skip_parent_gate", _S82_CLOSE_GATE, ["close", "c-3", "--json"], _S82_SKIPS)
_s82("skip_blocked_then_free", _S82_CLOSED_COMMENT, ["close", "c-1", "c-5", "--json"], _S82_SKIPS)
_s82("skip_blocked_forced", _S82_CLOSED_COMMENT, ["close", "c-1", "--force", "--json"], _S82_SKIPS)
# `close --bypass-policy` closes past the fields and gates, and names them in the close's record after close_policy's gates
# (close.rs 171-200, 1119-1130; before 12-25 the port refused such a close)
_BYPASS = ["--bypass-policy", "--bypass-reason", "Ship it", "--json"]
_S82_GATE_CLOSE = "workflow:\n  strict: true\n  gates:\n    \"in_progress -> closed\":\n      require_all: [ci_green, {min_reviewers: 1}]\n"
_s82("bypass_req", _S82_AC, ["close", "a-4", *_BYPASS])
_s82("bypass_req_nodb", _S82_AC, ["close", "a-4", "--no-db", *_BYPASS])
_s82("bypass_gate", _S82_GATE_CLOSE, ["close", "a-4", *_BYPASS])
_s82("bypass_gate_and_reason", _S82_CLOSE_GATE + _S82_CLOSED_COMMENT, ["close", "a-1", *_BYPASS])
_s82("bypass_two_one_met", _S82_AC, ["close", "a-4", "a-6", *_BYPASS])
_s82("bypass_none_unmet", _S82_AC, ["close", "a-6", *_BYPASS])
_s82("bypass_skip_blocked", _S82_CLOSED_COMMENT, ["close", "c-1", "c-5", *_BYPASS], _S82_SKIPS)
# Beside a database (gate results for a-1) whose file says a-1 is in_progress and blocked, br reads the database, where a-1 is open
# and blocked by nothing, and closes both (12-26). It was meant to show a skipped issue with gate results unweighed, which it
# doesn't; viol_bypass_skip_held does, beside a database of its own
_S82_SKIP_HELD = jsonl(issue("a-1", status="in_progress", dependencies=[dep("a-1", "a-9")]), issue("a-2"), issue("a-9"))
case("viol_bypass_skip_held_results", stored("rich_elsewhere", _S82_SKIP_HELD, **{"policy.yaml": _S82_GATE_CLOSE}),
     ["@bundle", "close", "a-2", "a-1", *_BYPASS])
# The skipped issue's gates aren't weighed at all, even where the port couldn't weigh them: a-1 blocks a-2, whose result the
# database holds; a-8, neither blocked nor a parent, closes with its gate named
_S82_GATE_OPEN_CLOSE = "workflow:\n  strict: true\n  gates:\n    \"open -> closed\":\n      require_all: [x]\n"
case("viol_bypass_skip_held", stored("rich_held", None, **{"policy.yaml": _S82_GATE_OPEN_CLOSE}), ["@bundle", "close", "a-8", "a-2", *_BYPASS])
_s82("bypass_with_comment", _S82_CLOSED_COMMENT, ["close", "a-1", "--transition-comment", "Why", *_BYPASS])
# White space beyond ASCII, which br's `trim_start`, `trim` and `char::is_whitespace` take as white: in close_policy's
# require_acceptance_criteria_satisfied (close_policy.rs 2749-2905; before 12-25 the port's scan took ASCII alone) and in the
# fields of S101
_S82_WS = jsonl(
    issue("w-1", acceptance_criteria="-\u00a0[ ] nbsp after the bullet\n"),
    issue("w-2", acceptance_criteria="- [\u00a0] nbsp in the box\n"),
    issue("w-3", acceptance_criteria="\u3000- [ ] ideographic indent\n"),
    issue("w-4", description="\u00a0# Notes\n- [ ] not criteria\n"),
    issue("w-5", acceptance_criteria="\u00a0```\n- [ ] fenced\n\u00a0```\n"),
    issue("w-6", acceptance_criteria="- [x] done\u2003\n"),
    issue("w-7", description="#\u00a0Acceptance Criteria\n- [x] a\n# Notes\n- [ ] b\n"),
    issue("w-8", status="in_progress", acceptance_criteria="-\u2009[ ] thin space\n"),
    # the same on a later line, where br's trim of the whole text doesn't reach
    issue("w-9", acceptance_criteria="- [x] a\n\u3000- [ ] ideographic indent\n"),
    issue("w-10", description="intro\n\u00a0# Notes\n- [ ] not criteria\n"),
    issue("w-11", acceptance_criteria="- [x] a\n\u00a0```\n- [ ] fenced\n```\n"),
    issue("w-12", description="# Notes\n- [x] n\n#\u00a0Acceptance Criteria\n- [ ] a\n"),
)
_S82_CPOL_AC = "close_policy:\n  require_acceptance_criteria_satisfied:\n    enabled: true\n"
for _n in [*range(1, 8), *range(9, 13)]:
    _s82(f"ws_cpol_{_n}", _S82_CPOL_AC, ["close", f"w-{_n}", "--json"], _S82_WS)
_s82("ws_cpol_text", _S82_CPOL_AC, ["close", "w-1"], _S82_WS)
_s82("ws_req_bullet", _S82_AC, ["close", "w-8", "--json"], _S82_WS)
_s82("ws_req_inner", _S82_AC_IP, ["update", "w-2", "--status", "in_progress", "--json"], _S82_WS)
_s82("ws_req_fence", _S82_AC_IP, ["update", "w-5", "--status", "in_progress", "--json"], _S82_WS)
# S101.9: a rule's list that br's serde can't read, where it stops in the order of the text, in its words, with the line and the
# column (in characters) of the node; before 12-25 the port refused each with its own words (trans_req_bad_field). The 12-25 probes
# of 70 shapes against br chose these.
_S82_RF = "workflow:\n  required_fields:\n"
_S82_FIELD = {
    "flow_second": _S82_RF + "    closed: [transition_comment, signoff]\n",
    "block_same_indent": _S82_RF + "    closed:\n    - transition_comment\n    - signoff\n",
    "block_comment": _S82_RF + "    closed:\n      - signoff # why\n",
    "quoted_escape": _S82_RF + "    closed: [\"sign\\toff\"]\n",
    "single_quoted": _S82_RF + "    closed: ['it''s']\n",
    "plain_number": _S82_RF + "    closed: [1.5]\n",
    "plain_null": _S82_RF + "    closed: [~]\n",
    "plain_bool": _S82_RF + "    closed: [true]\n",
    "plain_words": _S82_RF + "    closed: [sign off]\n",
    "wide_key": _S82_RF + "    \u00e9: [transition_comment, signoff]\n",
    "item_list": _S82_RF + "    closed: [[a]]\n",
    "item_map": _S82_RF + "    closed: [{a: b}]\n",
    "value_word": _S82_RF + "    closed: signoff\n",
    "value_null": _S82_RF + "    closed: ~\n",
    "value_int": _S82_RF + "    closed: 5\n",
    "value_bool": _S82_RF + "    closed: true\n",
    "value_quoted": _S82_RF + "    closed: \"x\"\n",
    "value_map": _S82_RF + "    closed: {a: b}\n",
    "value_map_below": _S82_RF + "    closed:\n      a: b\n",
    "value_word_below": _S82_RF + "    closed:\n      signoff\n",
    "text_order": _S82_RF + "    open: [bad1]\n    closed: [bad2]\n",
    "quoted_key": _S82_RF + "    \"in_progress -> closed\": [signoff]\n",
    "empty_key": _S82_RF + "    \"\": [signoff]\n",
    "spaced": "# a comment\nworkflow:\n  required_fields:\n    closed: [  signoff ]\n",
    "indent_four": "workflow:\n    required_fields:\n        closed: [signoff]\n",
    "doc_start": "---\nworkflow:\n  required_fields:\n    closed: [signoff]\n",
    "crlf": "workflow:\r\n  required_fields:\r\n    closed: [signoff]\r\n",
    "before_top": _S82_RF + "    closed: [signoff]\nallow_bypass: maybe\n",
    "before_strict": _S82_RF + "    closed: [signoff]\n  strict: maybe\n",
    "before_gates": _S82_RF + "    closed: [signoff]\n  gates:\n    closed:\n      require_all: [{}]\n",
    "after_gates": "workflow:\n  gates:\n    closed:\n      require_all: [{}]\n" + "  required_fields:\n    closed: [signoff]\n",
    "after_good": _S82_RF + "    open: [transition_comment]\n    closed: [acceptance_criteria, x]\n",
    # a key that isn't text: br's serde keeps it in the map as "1", the port's reader leaves it out (before 12-25 the port wrote)
    "int_key": _S82_RF + "    1: [signoff]\n",
    "int_key_good": _S82_RF + "    1: [transition_comment]\n",
    # 12-26: other keys that aren't text, and a key twice (br's map keeps the later value: which of the two is checked?)
    "true_key_good": _S82_RF + "    true: [transition_comment]\n",
    "null_key_good": _S82_RF + "    ~: [transition_comment]\n",
    "float_key_good": _S82_RF + "    1.5: [transition_comment]\n",
    "int_key_after": _S82_RF + "    closed: [transition_comment]\n    7: [transition_comment]\n",
    "dup_bad_first": _S82_RF + "    closed: [signoff]\n    closed: [transition_comment]\n",
    "dup_bad_later": _S82_RF + "    closed: [transition_comment]\n    closed: [signoff]\n",
}
for _n, _p in _S82_FIELD.items():
    _s82("field_" + _n, _p, ["update", "a-1", "--title", "New title", "--json"])
_s82("field_text", _S82_FIELD["flow_second"], ["update", "a-1", "--title", "New title"])
_s82("field_close", _S82_FIELD["flow_second"], ["close", "a-1", "--json"])
_s82("field_list", _S82_FIELD["flow_second"], ["list", "--json"])
# 12-26: a key twice where the close checks it: which of the two lists, and which of two gates, does br require?
_s82("field_dup_close", _S82_RF + "    closed: [acceptance_criteria]\n    closed: [transition_comment]\n", ["close", "a-1", "--json"])
_s82("gate_dup_close", "workflow:\n  gates:\n    closed:\n      require_all: [ci_green]\n    closed:\n      require_all: [security_review]\n",
     ["close", "a-1", "--json"])
# each with one list that lets the close through and one that doesn't, in both orders (a-4 has no acceptance criteria)
_S82_DUP_AC, _S82_DUP_NONE = "    closed: [acceptance_criteria]\n", "    closed: []\n"
_s82("field_dup_close_ac_later", _S82_RF + _S82_DUP_NONE + _S82_DUP_AC, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s82("field_dup_close_ac_first", _S82_RF + _S82_DUP_AC + _S82_DUP_NONE, ["close", "a-4", "--reason", "Finished the work", "--json"])
_S82_DUP_CI, _S82_DUP_FREE = "    closed:\n      require_all: [ci_green]\n", "    closed:\n      require_all: []\n"
_s82("gate_dup_strict_ci_later", "workflow:\n  strict: true\n  gates:\n" + _S82_DUP_FREE + _S82_DUP_CI, ["close", "a-1", "--json"])
_s82("gate_dup_strict_ci_first", "workflow:\n  strict: true\n  gates:\n" + _S82_DUP_CI + _S82_DUP_FREE, ["close", "a-1", "--json"])
_s82("gate_strict_ci", "workflow:\n  strict: true\n  gates:\n" + _S82_DUP_CI, ["close", "a-1", "--json"])
_s82("gate_strict_free", "workflow:\n  strict: true\n  gates:\n" + _S82_DUP_FREE, ["close", "a-1", "--json"])
# An empty list there is an error of br's (`validate_required_fields`), so the pair above decides nothing, and a bare `closed` isn't
# a move under `gates`, so neither does the pair of gates. Two lists that aren't empty, on a-6, whose criteria are checked; and two
# rules of the move a-4 makes
_S82_DUP_TC = "    closed: [transition_comment]\n"
_s82("field_dup_close_tc_then_ac", _S82_RF + _S82_DUP_TC + _S82_DUP_AC, ["close", "a-6", "--json"])
_s82("field_dup_close_ac_then_tc", _S82_RF + _S82_DUP_AC + _S82_DUP_TC, ["close", "a-6", "--json"])
_S82_ARROW_CI = "    \"in_progress -> closed\":\n      require_all: [ci_green]\n"
_S82_ARROW_FREE = "    \"in_progress -> closed\":\n      require_all: []\n"
_S82_GS = "workflow:\n  strict: true\n  gates:\n"
_s82("gate_arrow_ci", _S82_GS + _S82_ARROW_CI, ["close", "a-4", "--json"])
_s82("gate_arrow_free", _S82_GS + _S82_ARROW_FREE, ["close", "a-4", "--json"])
_s82("gate_dup_arrow_ci_later", _S82_GS + _S82_ARROW_FREE + _S82_ARROW_CI, ["close", "a-4", "--json"])
_s82("gate_dup_arrow_ci_first", _S82_GS + _S82_ARROW_CI + _S82_ARROW_FREE, ["close", "a-4", "--json"])
_s82("field_show", _S82_FIELD["flow_second"], ["show", "a-1", "--json"])

# S101.10: what br's serde makes of a gate spec of `workflow.gates` as written (probes of 12-25): a quoted value against a plain
# one, a number where a gate's name is, the words of its untagged `GateSpec`, and their place
_S82_G = "workflow:\n  gates:\n    closed:\n"
_S82_GA = _S82_G + "      require_all: "
_S82_GI = _S82_G + "      require_if:\n"
_S82_SPEC = {
    "flow_empty": _S82_GA + "[{}]\n",
    "flow_second_empty": _S82_GA + "[ci_green, {}]\n",
    "flow_spaced": _S82_GA + "[ {} ]\n",
    "flow_unknown": _S82_GA + "[{foo: 1}]\n",
    "flow_second_unknown": _S82_GA + "[ci_green, {foo: 1}]\n",
    "block_second_empty": _S82_G + "      require_all:\n        - ci_green\n        - {}\n",
    "block_flow_unknown": _S82_G + "      require_all:\n        - {foo: 1}\n",
    "block_same_indent": _S82_G + "      require_all:\n      - {}\n",
    "min_and_unknown": _S82_GA + "[{min_reviewers: 2, foo: 1}]\n",
    "wide_space": _S82_G + "      require_all:   [{}]\n",
    "quoted_trans": "workflow:\n  gates:\n    \"open -> closed\":\n      require_all: [{}]\n",
    "quoted_spec_key": _S82_GA + "[{\"foo\": 1}]\n",
    "block_empty": _S82_G + "      require_all:\n        - {}\n",
    "block_map_unknown": _S82_G + "      require_all:\n        - foo: 1\n",
    "block_second_map": _S82_G + "      require_all:\n        - ci_green\n        - foo: 1\n",
    "unknown_then_min": _S82_GA + "[{foo: 1, min_reviewers: 2}]\n",
    "min_zero": _S82_GA + "[{min_reviewers: 0}]\n",
    "min_word": _S82_GA + "[{min_reviewers: x}]\n",
    "if_after_all": _S82_GA + "[ci_green]\n      require_if:\n        - {gate: x}\n",
    "num_item": _S82_GA + "[5]\n",
    "block_num_item": _S82_G + "      require_all:\n        - 5\n",
    "bool_item": _S82_GA + "[true]\n",
    "float_item": _S82_GA + "[1.5]\n",
    "null_item": _S82_GA + "[~]\n",
    "empty_item": _S82_G + "      require_all:\n        - ci_green\n        -\n",
    "quoted_num_item": _S82_GA + "[\"5\"]\n",
    "second_num_item": _S82_GA + "[ci_green, 5]\n",
    "min_negative": _S82_GA + "[{min_reviewers: -1}]\n",
    "min_too_large": _S82_GA + "[{min_reviewers: 4294967296}]\n",
    "min_quoted": _S82_GA + "[{min_reviewers: \"2\"}]\n",
    "min_float": _S82_GA + "[{min_reviewers: 2.0}]\n",
    "min_null": _S82_GA + "[{min_reviewers: ~}]\n",
    "min_plus": _S82_GA + "[{min_reviewers: +2}]\n",
    "min_hex": _S82_GA + "[{min_reviewers: 0x2}]\n",
    "min_bool": _S82_GA + "[{min_reviewers: true}]\n",
    "sorted_keys": _S82_GA + "[{zeta: 1, alpha: 2}]\n",
    "first_item_first": _S82_GA + "[{foo: 1}, {}]\n",
    "block_sorted_keys": _S82_G + "      require_all:\n        - zeta: 1\n          alpha: 2\n",
    "block_min_and_unknown": _S82_G + "      require_all:\n        - foo: 1\n          min_reviewers: 2\n",
    "min_then_empty": _S82_GA + "[{min_reviewers: 2}, {}]\n",
    "empty_list": _S82_GA + "[]\n",
    "comment": _S82_G + "      require_all: [{}]  # c\n",
    "wide_spec_key": _S82_GA + "[{é: 1}]\n",
    "wide_trans": "workflow:\n  gates:\n    é:\n      require_all: [{}]\n",
    "two_trans": "workflow:\n  gates:\n    a:\n      require_all: [{}]\n    b:\n      require_all: [{foo: 1}]\n",
    "if_flow_empty": _S82_GI + "        - {gate: {}}\n",
    "if_block_unknown": _S82_GI + "        - gate: {foo: 1}\n",
    "if_num_gate": _S82_GI + "        - {gate: 5}\n",
    "if_label_num": _S82_GI + "        - {label: 5, gate: x}\n",
    "if_quoted_priority": _S82_GI + "        - {priority: [\"2\"], gate: x}\n",
    "if_word_priority": _S82_GI + "        - {priority: [x], gate: y}\n",
    "if_list_label": _S82_GI + "        - {label: [a], gate: x}\n",
    "if_empty": _S82_GI + "        - {}\n",
    "if_quoted_label": _S82_GI + "        - {label: \"5\", gate: x}\n",
    "if_priority_int": _S82_GI + "        - {priority: 1, gate: x}\n",
    "if_quoted_min": _S82_GI + "        - {gate: {min_reviewers: \"2\"}}\n",
    "if_second_empty": _S82_GI + "        - {gate: x}\n        - {gate: {}}\n",
    "if_block_empty": _S82_GI + "        - label: a\n          gate: {}\n",
    "if_priority_large": _S82_GI + "        - {priority: [2147483648], gate: x}\n",
    "if_list_gate": _S82_GI + "        - {gate: [a]}\n",
    "if_null_gate": _S82_GI + "        - {gate: ~}\n",
    "if_word_item": _S82_GI + "        - x\n",
    "if_flow_list": _S82_GA + "[ci_green]\n      require_if: [{gate: {}}]\n",
    "if_then_all": _S82_G + "      require_if: [{gate: x}]\n      require_all: [{}]\n",
    "if_block_min": _S82_GI + "        - label: a\n          gate:\n            min_reviewers: \"2\"\n",
    # a transition in flow form, which the port's walk of the text doesn't read: it refuses where the tree could be wrong
    "flow_trans_num": "workflow:\n  gates:\n    closed: {require_all: [5]}\n",
    "flow_trans_min_quoted": "workflow:\n  gates:\n    closed: {require_all: [{min_reviewers: \"2\"}]}\n",
    "flow_trans_priority_quoted": "workflow:\n  gates:\n    closed: {require_if: [{priority: [\"2\"], gate: x}]}\n",
    # and where the text says that each value is plain, the port's tree answers
    "flow_trans_min_plain": "workflow:\n  gates:\n    closed: {require_all: [{min_reviewers: 1}]}\n",
    "flow_trans_priority_plain": "workflow:\n  gates:\n    closed: {require_if: [{priority: [2], gate: x}]}\n",
    # a flow map on the line below its key, which br reads, and the port's line check took for a key `{require_all` (probe of 12-25)
    "flow_below_min": _S82_G + "      {require_all: [{min_reviewers: 2}]}\n",
    "flow_below_name": _S82_G + "      {require_all: [ci_green]}\n",
    "flow_below_num": _S82_G + "      {require_all: [5]}\n",
    "flow_below_comment": _S82_G + "      {require_all: [ci_green]}  # c\n",
    # and a fault after it, whose words the port's check of the lines finds only if it passes over the flow line, inner `: ` and all
    # (shell_s101_flow_line_as_block_key survived the four above: `br` reads them, and the check is asked only where a reader refuses)
    "flow_below_then_top": _S82_G + "      {require_all: [{min_reviewers: 2}]}\n" + "allow_bypass: maybe\n",
    "flow_top_line": "{workflow: {gates: {closed: {require_all: [ci_green]}}}}\n",
}
for _n, _p in _S82_SPEC.items():
    _s82("spec_" + _n, _p, ["update", "a-1", "--title", "New title", "--json"])
_s82("spec_text", _S82_SPEC["min_quoted"], ["update", "a-1", "--title", "New title"])
_s82("spec_close", _S82_SPEC["num_item"], ["close", "a-1", "--json"])
_s82("spec_gate_list", _S82_SPEC["min_quoted"], ["gate", "list", "a-1", "--json"])
_s82("spec_gate_list_flow", _S82_SPEC["flow_second_unknown"], ["gate", "list", "a-1", "--json"])
# what a flow map below its key requires, where a move or a list asks it (`update --title` moves no status)
_s82("spec_close_flow_below", _S82_SPEC["flow_below_name"], ["close", "a-1", "--json"])
# (a gate under a bare status doesn't stop `close`, even where strict: `br` closed a-1 there; under a move it does)
_s82("spec_close_flow_below_strict", "workflow:\n  strict: true\n  gates:\n    \"open -> closed\":\n      {require_all: [ci_green]}\n",
     ["close", "a-1", "--json"])
_s82("spec_gate_list_flow_below", "workflow:\n  gates:\n    \"open -> closed\":\n      {require_all: [{min_reviewers: 2}]}\n",
     ["gate", "list", "a-1", "--json"])
# 12-26: a flow map below its move with a plain value, which `br` keeps (`note`) or refuses
for _n, _body in (("unknown", "{note: x}"), ("if_text", "{require_if: x}"), ("all_text", "{require_all: ci_green}")):
    _s82("spec_close_flow_below_" + _n, "workflow:\n  gates:\n    \"open -> closed\":\n      " + _body + "\n", ["close", "a-1", "--json"])
# 12-26: shell_s101_flow_indicator_key survived all of the above, on join-93 and join-95: the first line below a key, and a document's
# first line, are read whole as a flow collection where they begin with `{` or `[`, and never come to the key's reader. A later line
# of a map does: a key that is a flow collection, `[a]: x` or `{a}: x`, which a reader that took `[a]` for text would skip as a key
# it doesn't know
for _n, _body in (("top_seq", "workflow:\n  strict: false\n[a]: x\n"), ("seq", "workflow:\n  strict: false\n  [a]: x\n"),
                  ("map", "workflow:\n  strict: false\n  {a}: x\n")):
    _s82("spec_close_flow_key_" + _n, _body, ["close", "a-1", "--json"])

# S101.11: the checks of `update.rs` come before storage's rules (its steps 1-3 before the policy's statuses and transitions, 4-11
# before storage): a blocked issue to start, a parent that isn't there, a priority it can't read, before a violation, a comment of
# a same-status update, or a status that `workflow.statuses` doesn't have (random policies of 12-25, policy_diff.py seed 861)
_S82_ORDER_ISSUES = jsonl(
    issue("a-1"),
    issue("a-2"),
    issue("a-3", status="in_progress"),
    issue("a-7", prerequisites="- [x] one\n- [ ] two\n", dependencies=[dep("a-7", "a-2")]),
)
_S82_ORDER = "workflow:\n  required_fields:\n    in_progress: [transition_comment, prerequisites_complete]\n"
_S82_ORDER_STATUSES = "workflow:\n  strict: true\n  statuses: [open, closed]\n"
for _n, _p, _a in [
    ("blocked_then_same", _S82_ORDER, ["update", "a-3", "a-7", "--status", "in_progress", "--transition-comment", "Why", "--json"]),
    ("blocked_then_rule", _S82_ORDER, ["update", "a-7", "--status", "in_progress", "--json"]),
    ("blocked_then_rule_text", _S82_ORDER, ["update", "a-7", "--status", "in_progress"]),
    ("claim_blocked_then_rule", _S82_ORDER, ["update", "a-7", "--claim", "--json"]),
    ("parent_then_rule", _S82_ORDER, ["update", "a-1", "--status", "in_progress", "--parent", "a-404", "--json"]),
    ("priority_then_rule", _S82_ORDER, ["update", "a-1", "--status", "in_progress", "--priority", "9", "--json"]),
    ("missing_then_rule", _S82_ORDER, ["update", "a-1", "a-404", "--status", "in_progress", "--json"]),
    ("priority_then_status", _S82_ORDER_STATUSES, ["update", "a-1", "--status", "review", "--priority", "9", "--json"]),
    ("rule_alone", _S82_ORDER, ["update", "a-1", "--status", "in_progress", "--json"]),
    ("status_then_label", _S82_ORDER_STATUSES, ["update", "a-1", "--status", "review", "--add-label", "a b", "--json"]),
    ("label_then_rule", _S82_ORDER, ["update", "a-1", "--status", "in_progress", "--add-label", "a b", "--json"]),
    ("due_then_rule", _S82_ORDER, ["update", "a-1", "--status", "in_progress", "--due", "someday", "--json"]),
    ("dup_then_rule", _S82_ORDER, ["update", "a-1", "a-1", "--status", "in_progress", "--json"]),
    ("rule_then_dup", _S82_ORDER, ["update", "a-1", "a-2", "a-1", "--status", "in_progress", "--json"]),
    ("rule_then_same", _S82_ORDER, ["update", "a-1", "a-3", "--status", "in_progress", "--transition-comment", "Why", "--json"]),
    ("priority_then_transition", "workflow:\n  strict: true\n  transitions:\n    open: [closed]\n",
     ["update", "a-1", "--status", "in_progress", "--priority", "9", "--json"]),
]:
    _s82("order_" + _n, _p, _a, _S82_ORDER_ISSUES)
