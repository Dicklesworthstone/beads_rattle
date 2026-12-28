# S100: slice 81-transitions: `.beads/policy.yaml` `workflow.transitions`, `class_transitions` and `entry_routes`, which `br`
# checks where a status changes (`update`, `close`, `reopen`, `defer`, `undefer`, `epic close-eligible`) and where an issue is
# made (`create`, `q`), and `workflow.strict` with `statuses` at the same places. Before this slice the port refused `update` and
# `close` under any `transitions`, and let the others through unchecked (12-25: `reopen`, `undefer`, `defer` and `create` gave
# answers that `br` refuses).

_S81_ISSUES = jsonl(
    issue("a-1"),
    issue("a-2", status="closed", closed_at=T),
    issue("a-3", status="deferred"),
    issue("a-4", status="in_progress"),
    issue("a-5", issue_type="bug"),
)
_S81_EPIC = jsonl(
    issue("e-1", issue_type="epic"),
    issue("t-1", status="closed", closed_at=T, dependencies=[dep("t-1", "e-1", "parent-child")]),
)
_S81_UNI = jsonl(issue("a-1", status="r\u00ebview"), issue("a-2"))

# S100.1: the graph, with `any`, under `strict`
_S81_POL = "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    in_progress: [closed, open]\n    any: [deferred]\n"
# S100.2: `initial`
_S81_INIT = "workflow:\n  strict: true\n  transitions:\n    initial: [open]\n    open: [in_progress]\n"
_S81_INIT_IP = "workflow:\n  strict: true\n  transitions:\n    initial: [in_progress, in_progress]\n    in_progress: [closed]\n"
_S81_INIT_EMPTY = "workflow:\n  strict: true\n  transitions:\n    initial: []\n    open: [closed]\n"
# S100.3: no `strict`, and `strict` with only `statuses`
_S81_LOOSE = "workflow:\n  transitions:\n    open: [in_progress]\n"
_S81_LOOSE_FALSE = "workflow:\n  strict: false\n  transitions:\n    open: [in_progress]\n"
_S81_STAT = "workflow:\n  strict: true\n  statuses: [open, in_progress, closed]\n"
_S81_STAT_NOCLOSE = "workflow:\n  strict: true\n  statuses: [open, in_progress, deferred]\n"
_S81_BOTH = ("workflow:\n  strict: true\n  statuses: [open, in_progress, closed, deferred]\n  transitions:\n"
             "    open: [in_progress]\n    in_progress: [closed]\n")
# S100.4: case, an empty list, two keys alike but for case, and letters beyond ASCII
_S81_CASE = "workflow:\n  strict: true\n  transitions:\n    OPEN: [In_Progress, IN_PROGRESS, in_progress]\n"
_S81_EMPTY = "workflow:\n  strict: true\n  transitions:\n    open: []\n"
_S81_TWINKEYS = "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    Open: [blocked]\n"
_S81_UNIPOL = "workflow:\n  strict: true\n  transitions:\n    R\u00cbVIEW: [open]\n    open: [R\u00cbVIEW]\n"
_S81_EMPTYMAP = "workflow:\n  strict: true\n  transitions: {}\n"
# S100.5: `class_transitions`
_S81_CLASS = ("workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n  class_transitions:\n"
              "    - {issue_type: Bug, from: OPEN, to: blocked}\n    - {issue_type: bug, from: open, to: in_progress}\n")
_S81_CLASS_NOGRAPH = "workflow:\n  strict: true\n  class_transitions:\n    - {issue_type: bug, from: open, to: blocked}\n"
_S81_CLASS_RESERVED = ("workflow:\n  strict: true\n  transitions:\n    open: [closed]\n  class_transitions:\n"
                       "    - {issue_type: bug, from: Any, to: blocked}\n")
_S81_CLASS_WILD = ("workflow:\n  strict: true\n  transitions:\n    open: [closed]\n  class_transitions:\n"
                   "    - {issue_type: 'b*', from: open, to: blocked}\n")
_S81_CLASS_DUP = ("workflow:\n  strict: true\n  transitions:\n    open: [closed]\n  class_transitions:\n"
                  "    - {issue_type: bug, from: open, to: blocked}\n    - {issue_type: BUG, from: Open, to: Blocked}\n")
_S81_CLASS_UNDECL = ("workflow:\n  strict: true\n  statuses: [open, closed]\n  transitions:\n    open: [closed]\n"
                     "  class_transitions:\n    - {issue_type: bug, from: open, to: blocked}\n")
_S81_CLASS_SPACE = ("workflow:\n  strict: true\n  transitions:\n    open: [closed]\n  class_transitions:\n"
                    "    - {issue_type: bug, from: ' open', to: blocked}\n")
# S100.6: `entry_routes`
_S81_ROUTE = ("workflow:\n  strict: true\n  transitions:\n    initial: [open]\n    open: [in_progress]\n  entry_routes:\n"
              "    - {label: Triage, to: in_progress}\n")
_S81_ROUTE_NOINIT = ("workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n  entry_routes:\n"
                     "    - {label: triage, to: in_progress}\n")
_S81_ROUTE_DUP = ("workflow:\n  strict: true\n  transitions:\n    initial: [open]\n  entry_routes:\n"
                  "    - {label: triage, to: in_progress}\n    - {label: TRIAGE, to: IN_PROGRESS}\n")
# S100.7: gates and required fields guard a real move only
_S81_REQ = "workflow:\n  required_fields:\n    \"in_progress -> closed\": [acceptance_criteria]\n    deferred: [transition_comment]\n"
_S81_REQ_CASE = "workflow:\n  required_fields:\n    \"IN_PROGRESS -> Closed\": [acceptance_criteria_present]\n"
_S81_REQ_BLOCK = "workflow:\n  required_fields:\n    closed:\n      - transition_comment\n"
_S81_REQ_STRICT = ("workflow:\n  strict: true\n  statuses: [open, in_progress, closed, deferred]\n  required_fields:\n"
                   "    \"open -> in_progress\": [acceptance_criteria_present]\n")
_S81_REQ_EMPTY = "workflow:\n  required_fields:\n    closed: []\n"
_S81_REQ_FIELD = "workflow:\n  required_fields:\n    closed: [signoff]\n"
_S81_REQ_ARROWS = "workflow:\n  required_fields:\n    \"open -> in_progress -> closed\": [transition_comment]\n"
_S81_REQ_UNDECL = ("workflow:\n  strict: true\n  statuses: [open, in_progress, closed, deferred]\n  required_fields:\n"
                   "    review: [transition_comment]\n")
_S81_GATE = "workflow:\n  gates:\n    \"in_progress -> closed\":\n      require_all:\n        - ci_green\n"
_S81_GATE_DEFER = "workflow:\n  gates:\n    \"Open -> Deferred\":\n      require_all:\n        - ci_green\n"
_S81_GATE_STRICT = "workflow:\n  strict: true\n  gates:\n    \"in_progress -> closed\":\n      require_all:\n        - ci_green\n"
_S81_GATE_STRICT_DEFER = "workflow:\n  strict: true\n  gates:\n    \"Open -> Deferred\":\n      require_all:\n        - ci_green\n"


def _s81(name, policy, args, issues=_S81_ISSUES):
    case("trans_" + name, bundle(**{"issues.jsonl": issues, "policy.yaml": policy}), ["@bundle", *args])


# update under the graph
_s81("upd_ok_json", _S81_POL, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("upd_ok_text", _S81_POL, ["update", "a-1", "--status", "in_progress"])
_s81("upd_bad_json", _S81_POL, ["update", "a-1", "--status", "blocked", "--json"])
_s81("upd_bad_text", _S81_POL, ["update", "a-1", "--status", "blocked"])
_s81("upd_bad_quiet", _S81_POL, ["update", "a-1", "--status", "blocked", "-q"])
_s81("upd_any_json", _S81_POL, ["update", "a-1", "--status", "deferred", "--json"])
_s81("upd_same_json", _S81_POL, ["update", "a-1", "--status", "OPEN", "--json"])
_s81("upd_inprogress_word", _S81_POL, ["update", "a-1", "--status", "InProgress", "--json"])
_s81("upd_two_second_bad", _S81_POL, ["update", "a-1", "a-2", "--status", "in_progress", "--json"])
_s81("upd_two_first_bad", _S81_POL, ["update", "a-2", "a-1", "--status", "in_progress", "--json"])
_s81("upd_title_only", _S81_POL, ["update", "a-1", "--title", "new", "--json"])
_s81("upd_unknown_id", _S81_POL, ["update", "a-1", "zz-404", "--status", "blocked", "--json"])
_s81("upd_claim_ok", _S81_POL, ["update", "a-1", "--claim", "--json"])
_s81("upd_claim_bad", _S81_EMPTY, ["update", "a-1", "--claim", "--json"])
_s81("upd_from_closed", _S81_POL, ["update", "a-2", "--status", "open", "--json"])
_s81("upd_from_closed_text", _S81_POL, ["update", "a-2", "--status", "open"])
# close, reopen, defer, undefer, epic close-eligible, at the same check
_s81("close_bad_json", _S81_POL, ["close", "a-1", "--json"])
_s81("close_bad_text", _S81_POL, ["close", "a-1"])
_s81("close_ok_json", _S81_POL, ["close", "a-4", "--json"])
_s81("close_two_json", _S81_POL, ["close", "a-4", "a-1", "--json"])
_s81("close_bypass_json", _S81_POL, ["close", "a-1", "--bypass-policy", "--bypass-reason", "ok", "--json"])
_s81("close_reason_json", _S81_POL, ["close", "a-1", "--reason", "done now", "--json"])
_s81("reopen_bad_json", _S81_POL, ["reopen", "a-2", "--json"])
_s81("reopen_bad_text", _S81_POL, ["reopen", "a-2"])
_s81("defer_any_json", _S81_POL, ["defer", "a-1", "--json"])
_s81("undefer_bad_json", _S81_POL, ["undefer", "a-3", "--json"])
_s81("undefer_bad_text", _S81_POL, ["undefer", "a-3"])
_s81("epic_close_json", _S81_POL, ["epic", "close-eligible", "--json"], _S81_EPIC)
_s81("epic_close_dry", _S81_POL, ["epic", "close-eligible", "--dry-run", "--json"], _S81_EPIC)
# initial: create and q
_s81("create_default_ok", _S81_INIT, ["create", "New", "--json"])
_s81("create_bad_json", _S81_INIT, ["create", "New", "--status", "in_progress", "--json"])
_s81("create_bad_text", _S81_INIT, ["create", "New", "--status", "in_progress"])
_s81("create_noinit_ok", _S81_POL, ["create", "New", "--status", "blocked", "--json"])
_s81("create_default_bad", _S81_INIT_IP, ["create", "New", "--json"])
_s81("create_ip_ok", _S81_INIT_IP, ["create", "New", "--status", "in_progress", "--json"])
_s81("create_init_empty", _S81_INIT_EMPTY, ["create", "New", "--json"])
_s81("q_bad", _S81_INIT_IP, ["q", "New"])
_s81("q_ok", _S81_INIT, ["q", "New"])
_s81("q_bad_json", _S81_INIT_IP, ["q", "New", "--json"])
# no strict, and strict with only statuses
_s81("loose_upd", _S81_LOOSE, ["update", "a-1", "--status", "blocked", "--json"])
_s81("loose_false_upd", _S81_LOOSE_FALSE, ["update", "a-1", "--status", "blocked", "--json"])
_s81("loose_close", _S81_LOOSE, ["close", "a-1", "--json"])
_s81("loose_reopen", _S81_LOOSE, ["reopen", "a-2", "--json"])
_s81("stat_defer_bad", _S81_STAT, ["defer", "a-1", "--json"])
_s81("stat_defer_bad_text", _S81_STAT, ["defer", "a-1"])
_s81("stat_reopen_ok", _S81_STAT, ["reopen", "a-2", "--json"])
_s81("stat_close_ok", _S81_STAT, ["close", "a-1", "--json"])
_s81("stat_close_bad", _S81_STAT_NOCLOSE, ["close", "a-1", "--json"])
_s81("stat_close_bypass", _S81_STAT_NOCLOSE, ["close", "a-1", "--bypass-policy", "--bypass-reason", "ok", "--json"])
_s81("stat_undefer_ok", _S81_STAT_NOCLOSE, ["undefer", "a-3", "--json"])
_s81("stat_q_bad", _S81_STAT_NOCLOSE.replace("open, ", ""), ["q", "New"])
_s81("both_status_first", _S81_BOTH, ["update", "a-1", "--status", "blocked", "--json"])
_s81("both_transition", _S81_BOTH, ["update", "a-1", "--status", "deferred", "--json"])
_s81("both_closed_word", _S81_BOTH, ["update", "a-4", "--status", "closed", "--json"])
_s81("both_ok", _S81_BOTH, ["update", "a-4", "--status", "closed", "--json"])
# case, empty lists, keys alike, letters beyond ASCII
_s81("case_ok", _S81_CASE, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("case_bad", _S81_CASE, ["update", "a-1", "--status", "blocked", "--json"])
_s81("empty_none", _S81_EMPTY, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("empty_other_from", _S81_EMPTY, ["update", "a-4", "--status", "blocked", "--json"])
_s81("twinkeys_bad", _S81_TWINKEYS, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("twinkeys_ok", _S81_TWINKEYS, ["update", "a-1", "--status", "blocked", "--json"])
_s81("uni_from_ok", _S81_UNIPOL, ["update", "a-1", "--status", "open", "--json"], _S81_UNI)
_s81("uni_to_bad", _S81_UNIPOL, ["update", "a-2", "--status", "r\u00ebview", "--json"], _S81_UNI)
_s81("uni_to_upper", _S81_UNIPOL, ["update", "a-2", "--status", "R\u00cbVIEW", "--json"], _S81_UNI)
_s81("emptymap_upd", _S81_EMPTYMAP, ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_upd", "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    open: [blocked]\n",
     ["update", "a-1", "--status", "blocked", "--json"])
# 12-26: a key twice in a map of br's (a BTreeMap, which keeps the later value), against one in a struct of br's (serde's
# `duplicate field`); and keys that aren't text in a map, which br's serde reads as the text they are written in
_S81_DUP = "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    open: [blocked]\n"
_s81("dupkey_first", _S81_DUP, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("dupkey_three", _S81_DUP + "    open: [deferred]\n", ["update", "a-1", "--status", "deferred", "--json"])
_s81("dupkey_three_mid", _S81_DUP + "    open: [deferred]\n", ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_quoted", "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    \"open\": [blocked]\n",
     ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_other_between", "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    in_progress: [open]\n"
     "    open: [blocked]\n", ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_strict", "workflow:\n  strict: true\n  strict: true\n  transitions:\n    open: [in_progress]\n",
     ["update", "a-1", "--status", "in_progress", "--json"])
_s81("dupkey_workflow", "workflow:\n  strict: true\nworkflow:\n  strict: false\n", ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_list", _S81_DUP, ["list", "--json"])
for _n, _k in (("int", "1"), ("true", "true"), ("null", "~"), ("float", "1.5"), ("hex", "0x1")):
    _s81("textkey_" + _n, "workflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n    %s: [open]\n" % _k,
         ["update", "a-1", "--status", "in_progress", "--json"])
# where the key decides: alone, it makes the graph one that isn't empty, so that `open` has no move; and beside a key that br
# doesn't know, of which br warns only where its second reading of the file into serde's own tree doesn't fail on a key twice
_s81("textkey_only", "workflow:\n  strict: true\n  transitions:\n    1: [open]\n", ["update", "a-1", "--status", "in_progress", "--json"])
_s81("dupkey_unknown", "workflow:\n  strict: true\n  bogus: 1\n" + _S81_DUP[len("workflow:\n  strict: true\n"):],
     ["update", "a-1", "--status", "blocked", "--json"])
_s81("textkey_unknown", "workflow:\n  strict: true\n  bogus: 1\n  transitions:\n    open: [in_progress]\n    1: [open]\n",
     ["update", "a-1", "--status", "in_progress", "--json"])
_s81("class_loose", _S81_CLASS.replace("strict: true", "strict: false"), ["update", "a-1", "--status", "blocked", "--json"])
_s81("route_loose", _S81_ROUTE.replace("strict: true", "strict: false"), ["create", "New", "--json"])
# class_transitions
_s81("class_bug_ok", _S81_CLASS, ["update", "a-5", "--status", "blocked", "--json"])
_s81("class_task_bad", _S81_CLASS, ["update", "a-1", "--status", "blocked", "--json"])
_s81("class_bug_list", _S81_CLASS, ["update", "a-5", "--status", "draft", "--json"])
_s81("class_retype_ok", _S81_CLASS, ["update", "a-1", "--type", "bug", "--status", "blocked", "--json"])
_s81("class_retype_bad", _S81_CLASS, ["update", "a-5", "--type", "task", "--status", "blocked", "--json"])
_s81("class_close_list", _S81_CLASS, ["close", "a-5", "--json"])
_s81("class_create_bug", _S81_CLASS, ["create", "New", "--type", "bug", "--status", "blocked", "--json"])
_s81("class_nograph_list", _S81_CLASS_NOGRAPH, ["list", "--json"])
_s81("class_nograph_upd", _S81_CLASS_NOGRAPH, ["update", "a-1", "--status", "blocked", "--json"])
_s81("class_reserved", _S81_CLASS_RESERVED, ["update", "a-1", "--status", "closed", "--json"])
_s81("class_wild", _S81_CLASS_WILD, ["update", "a-1", "--status", "closed", "--json"])
_s81("class_dup", _S81_CLASS_DUP, ["update", "a-1", "--status", "closed", "--json"])
_s81("class_undecl", _S81_CLASS_UNDECL, ["update", "a-1", "--status", "closed", "--json"])
_s81("class_space", _S81_CLASS_SPACE, ["update", "a-1", "--status", "closed", "--json"])
_s81("class_bad_text", _S81_CLASS_NOGRAPH, ["update", "a-1", "--status", "blocked"])
# entry_routes
_s81("route_ok", _S81_ROUTE, ["create", "New", "--status", "in_progress", "--labels", "triage", "--parent", "a-1", "--json"])
_s81("route_dep_ok", _S81_ROUTE, ["create", "New", "--status", "in_progress", "--labels", "TRIAGE", "--deps", "a-1", "--json"])
_s81("route_no_relation", _S81_ROUTE, ["create", "New", "--status", "in_progress", "--labels", "triage", "--json"])
_s81("route_no_label", _S81_ROUTE, ["create", "New", "--status", "in_progress", "--parent", "a-1", "--json"])
_s81("route_missing_parent", _S81_ROUTE, ["create", "New", "--status", "in_progress", "--labels", "triage", "--parent",
                                          "a-404", "--json"])
_s81("route_q", _S81_ROUTE, ["q", "New", "--labels", "triage"])
_s81("route_noinit", _S81_ROUTE_NOINIT, ["create", "New", "--json"])
_s81("route_dup", _S81_ROUTE_DUP, ["create", "New", "--json"])
# required_fields: what no rule guards is written; what one guards, br evaluates (the port refuses it, DISC-025)
_s81("req_upd_title", _S81_REQ, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_upd_title_text", _S81_REQ, ["update", "a-1", "--title", "New title"])
_s81("req_upd_free", _S81_REQ, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("req_upd_same", _S81_REQ, ["update", "a-3", "--status", "deferred", "--json"])
_s81("req_upd_guarded", _S81_REQ, ["update", "a-1", "--status", "deferred", "--json"])
_s81("req_upd_guarded_comment", _S81_REQ, ["update", "a-1", "--status", "deferred", "--transition-comment", "Parking it",
                                           "--json"])
_s81("req_claim_free", _S81_REQ, ["update", "a-1", "--claim", "--json"])
_s81("req_close_free", _S81_REQ, ["close", "a-1", "--reason", "Finished the work", "--json"])
_s81("req_close_guarded", _S81_REQ, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s81("req_close_bypass", _S81_REQ, ["close", "a-4", "--reason", "Finished the work", "--bypass-policy", "--bypass-reason",
                                    "Urgent fix", "--json"])
_s81("req_reopen_free", _S81_REQ, ["reopen", "a-2", "--json"])
_s81("req_defer_guarded", _S81_REQ, ["defer", "a-1", "--json"])
_s81("req_undefer_free", _S81_REQ, ["undefer", "a-3", "--json"])
_s81("req_case_key", _S81_REQ_CASE, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s81("req_block_guarded", _S81_REQ_BLOCK, ["close", "a-1", "--reason", "Finished the work", "--json"])
_s81("req_block_title", _S81_REQ_BLOCK, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_strict_title", _S81_REQ_STRICT, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_strict_guarded", _S81_REQ_STRICT, ["update", "a-1", "--status", "in_progress", "--json"])
# required_fields that br refuses as it loads the policy: every write fails
_s81("req_bad_empty", _S81_REQ_EMPTY, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_bad_field", _S81_REQ_FIELD, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_bad_arrows", _S81_REQ_ARROWS, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_bad_undecl", _S81_REQ_UNDECL, ["update", "a-1", "--title", "New title", "--json"])
_s81("req_bad_create", _S81_REQ_EMPTY, ["create", "New", "--json"])
_s81("req_bad_list", _S81_REQ_EMPTY, ["list", "--json"])
# gates: the same, by the gate's `from -> to`
_s81("gate_upd_title", _S81_GATE, ["update", "a-4", "--title", "New title", "--json"])
_s81("gate_upd_free", _S81_GATE, ["update", "a-1", "--status", "in_progress", "--json"])
_s81("gate_close_free", _S81_GATE, ["close", "a-1", "--reason", "Finished the work", "--json"])
_s81("gate_close_guarded", _S81_GATE, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s81("gate_defer_guarded", _S81_GATE_DEFER, ["defer", "a-1", "--json"])
_s81("gate_undefer_free", _S81_GATE_DEFER, ["undefer", "a-3", "--json"])
# under `strict` alone gates bind (`gates_enforced`)
_s81("gate_strict_title", _S81_GATE_STRICT, ["update", "a-4", "--title", "New title", "--json"])
_s81("gate_strict_close_free", _S81_GATE_STRICT, ["close", "a-1", "--reason", "Finished the work", "--json"])
_s81("gate_strict_close_guarded", _S81_GATE_STRICT, ["close", "a-4", "--reason", "Finished the work", "--json"])
_s81("gate_strict_close_bypass", _S81_GATE_STRICT, ["close", "a-4", "--reason", "Finished the work", "--bypass-policy",
                                                    "--bypass-reason", "Urgent fix", "--json"])
_s81("gate_strict_defer_guarded", _S81_GATE_STRICT_DEFER, ["defer", "a-1", "--json"])
_s81("gate_strict_upd_guarded", _S81_GATE_STRICT_DEFER, ["update", "a-1", "--status", "deferred", "--json"])
_s81("gate_strict_upd_free", _S81_GATE_STRICT_DEFER, ["update", "a-1", "--status", "in_progress", "--json"])
# only the issues whose status a command changes are checked: reopen passes over one that isn't closed, undefer over one that isn't
# deferred, defer over a closed one (12-25: policy_diff.py found the port refusing these with the graph's message)
_S81_ANY_DEFER = "workflow:\n  strict: true\n  transitions:\n    any: [deferred]\n"
_s81("skip_reopen_deferred", _S81_ANY_DEFER, ["reopen", "a-3", "--json"])
_s81("skip_reopen_deferred_text", _S81_ANY_DEFER, ["reopen", "a-3"])
_s81("skip_reopen_then_bad", _S81_ANY_DEFER, ["reopen", "a-1", "a-2", "--json"])
_s81("skip_undefer_in_progress", _S81_ANY_DEFER, ["undefer", "a-4", "--json"])
_s81("skip_undefer_text", _S81_ANY_DEFER, ["undefer", "a-4"])
_s81("skip_defer_closed", _S81_INIT, ["defer", "a-2", "--json"])
_s81("skip_defer_closed_then_bad", _S81_INIT, ["defer", "a-2", "a-1", "--json"])
_s81("skip_reopen_guarded", _S81_GATE_STRICT.replace("in_progress -> closed", "deferred -> open"), ["reopen", "a-3", "--json"])
# defer passes over an issue deferred already to the same time; to another time its status is checked again
_s81("skip_defer_already", _S81_STAT, ["defer", "a-3", "--json"])
_s81("skip_defer_other_time", _S81_STAT, ["defer", "a-3", "--until", "2030-01-02T03:04:05Z", "--json"])
# the status that `br` refuses is said as it parsed it: lowercase, blanks kept
_s81("stat_upd_upper", _S81_STAT, ["update", "a-1", "--status", "Triage", "--json"])
_s81("stat_upd_upper_text", _S81_STAT, ["update", "a-1", "--status", "TRIAGE"])
_s81("stat_upd_upper_ok", _S81_STAT, ["update", "a-1", "--status", "IN_PROGRESS", "--json"])
_s81("stat_upd_space", _S81_STAT, ["update", "a-1", "--status", " in_progress", "--json"])
_s81("stat_upd_space_after", _S81_STAT, ["update", "a-1", "--status", "in_progress ", "--json"])
_s81("stat_upd_uni", "workflow:\n  strict: true\n  statuses: [open, R\u00cbVIEW]\n", ["update", "a-1", "--status", "r\u00ebview", "--json"])
# 12-26 (S81): br reads policy.yaml as its struct, where a key it doesn't know is skipped, twice or not, and one of its own fields
# twice is "duplicate field" with the place where the mapping begins (none at the start of the text)
_s81("dupkey_unknown_top", "x: 1\nx: 2\nworkflow:\n  strict: true\n  transitions:\n    open: [in_progress]\n",
     ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_unknown_inner", "workflow:\n  strict: true\n  y: 1\n  y: 2\n  transitions:\n    open: [in_progress]\n",
     ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_top_after_comment", "# rules\nallow_bypass: true\nallow_bypass: false\n", ["update", "a-1", "--status", "blocked", "--json"])
_s81("dupkey_top_after_start", "---\nworkflow:\n  strict: true\nworkflow:\n  strict: true\n", ["list", "--json"])
_s81("dupkey_close_policy", "close_policy:\n  attribution:\n    tier: none\n  attribution:\n    tier: none\n", ["list", "--json"])
_s81("dupkey_strict_after_bad", "workflow:\n  strict: maybe\n  strict: true\n", ["list", "--json"])
_s81("dupkey_quoted_field", "workflow:\n  strict: true\n  'strict': true\n", ["list", "--json"])
_s81("dupkey_then_doc", "workflow:\n  strict: true\n...\nworkflow:\n  strict: true\n", ["list", "--json"])
# 12-26 (S81): a key twice that br's struct skips, at the top, in `close_policy`, and beside one it warns of where the file
# has no key twice; a field twice whose second value is wrong (the duplicate comes before the value)
_s81("dupkey_unknown_top_list", "x: 1\nx: 2\n", ["list", "--json"])
_s81("dupkey_unknown_close", "close_policy:\n  zz: 1\n  zz: 2\n", ["list", "--json"])
_s81("dupkey_unknown_warn", "x: 1\nx: 2\nworkflow:\n  zz: 3\n", ["list", "--json"])
_s81("dupkey_unknown_warn_one", "x: 1\nworkflow:\n  zz: 3\n", ["list", "--json"])
_s81("dupkey_strict_then_bad", "workflow:\n  strict: true\n  strict: maybe\n", ["list", "--json"])
_s81("dupkey_close_good_then_dup", "close_policy:\n  attribution:\n    tier: off\n  attribution:\n    tier: capture\n", ["list", "--json"])
# 12-26 (S100.8): `close_policy.attribution`, br's `Attribution`: a tier of `off` or `capture`, and `fields` a list of text; br
# refuses to load another tier, and the port refuses the policy where br may
_s81("attr_tier_capture", "close_policy:\n  attribution:\n    tier: capture\n", ["list", "--json"])
_s81("attr_tier_off_fields", "close_policy:\n  attribution:\n    tier: off\n    fields: [agent_name, model]\n", ["list", "--json"])
_s81("attr_tier_none", "close_policy:\n  attribution:\n    tier: none\n", ["list", "--json"])
_s81("attr_tier_upper", "close_policy:\n  attribution:\n    tier: Capture\n", ["list", "--json"])
_s81("attr_tier_require", "close_policy:\n  attribution:\n    tier: require\n", ["close", "a-1", "--json"])
_s81("attr_tier_null", "close_policy:\n  attribution:\n    tier: ~\n", ["list", "--json"])
_s81("attr_fields_null", "close_policy:\n  attribution:\n    fields: ~\n", ["list", "--json"])
_s81("attr_fields_text", "close_policy:\n  attribution:\n    fields: agent_name\n", ["list", "--json"])
_s81("attr_empty", "close_policy:\n  attribution:\n", ["list", "--json"])
# 12-26 (S100.8, S100.4): br's words where its serde stops at `attribution.tier`, `attribution.fields` or `workflow.strict` written as
# a plain word or `~` (the port names the fault there); a comment after it, a document's start; and forms the port still refuses
_s81("attr_tier_comment", "close_policy:\n  attribution:\n    tier: none # not a tier\n", ["list", "--json"])
_s81("attr_tier_doc_start", "---\nclose_policy:\n  attribution:\n    tier: none\n", ["list", "--json"])
_s81("attr_tier_quoted", "close_policy:\n  attribution:\n    tier: \"none\"\n", ["list", "--json"])
_s81("attr_tier_text", "close_policy:\n  attribution:\n    tier: none\n", ["list"])
_s81("attr_fields_null_word", "close_policy:\n  attribution:\n    fields: null\n", ["list", "--json"])
_s81("attr_after_workflow", "workflow:\n  strict: false\nclose_policy:\n  attribution:\n    tier: none\n", ["list", "--json"])
_s81("strict_word", "workflow:\n  strict: maybe\n", ["list", "--json"])
_s81("strict_yes", "workflow:\n  strict: yes\n", ["list", "--json"])
_s81("strict_word_close", "workflow:\n  strict: maybe\n", ["close", "a-1", "--json"])
_s81("attr_tier_null_word", "close_policy:\n  attribution:\n    tier: null\n", ["list", "--json"])
_s81("attr_tier_single_quoted", "close_policy:\n  attribution:\n    tier: 'none'\n", ["list", "--json"])
_s81("attr_tier_good_then_bad", "close_policy:\n  attribution:\n    tier: off\n    tier: none\n", ["list", "--json"])
_s81("attr_fields_quoted", "close_policy:\n  attribution:\n    fields: \"agent_name\"\n", ["list", "--json"])
_s81("strict_quoted", "workflow:\n  strict: \"maybe\"\n", ["list", "--json"])
_s81("strict_quoted_true", "workflow:\n  strict: \"true\"\n", ["list", "--json"])
_s81("strict_good_then_bad", "workflow:\n  strict: true\n  strict: maybe\n", ["list", "--json"])
# a key serde skips, written twice before the fault: the text's walk keeps both (12-26)
_s81("strict_after_unknown_twice", "bogus: 1\nbogus: 2\nworkflow:\n  strict: maybe\n", ["list", "--json"])
_s81("strict_after_inner_unknown_twice", "workflow:\n  bogus: 1\n  bogus: 2\n  strict: maybe\n", ["list", "--json"])
# a key twice inside `attribution`: br's field, and one that serde may skip (12-26)
_s81("attr_fields_twice", "close_policy:\n  attribution:\n    fields: [agent_name]\n    fields: [harness]\n", ["list", "--json"])
_s81("attr_unknown_twice", "close_policy:\n  attribution:\n    bogus: 1\n    bogus: 2\n    tier: capture\n", ["list", "--json"])
