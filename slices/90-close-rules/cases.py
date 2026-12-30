# S110: slice 90-close-rules: moves that a gate guards under `strict`, weighed against the results that `br gate report` recorded
# (the database `gated`); what `close --bypass-policy` warns of and writes, also where it closes only some of the issues; and
# `close --suggest-next` beside links to other projects. Before this slice the port refused each move that a gate guards beside a
# recorded result, warned of nothing, and left out what still waits for another project.

# As GATES in legacy/databases/make.py, under which the results were recorded
_S90_GATES = ("workflow:\n  strict: true\n  statuses: [open, in_progress, deferred, closed]\n  gates:\n"
              "    \"open -> closed\":\n      require_all: [ci]\n    \"in_progress -> closed\":\n      require_all: [{min_reviewers: 2}]\n"
              "    \"closed -> open\":\n      require_all: [ci]\n    \"open -> deferred\":\n      require_all: [ci]\n")
_S90_BYPASS = ("--bypass-policy", "--bypass-reason", "because")


def _s90(name, *args, before=(), policy=_S90_GATES):
    case("closerule_" + name, stored("gated", None, **{"policy.yaml": policy}), ["@bundle", *before, *args])


def _s90_close(name, *ids, policy=_S90_GATES, more=()):
    _s90(name, "close", *ids, "--reason", "Finished", *more, "--json", policy=policy)
    _s90(name + "_text", "close", *ids, "--reason", "Finished", *more, policy=policy)


# Each standing of a gate before its move, by `close`
_s90_close("gate_passed", "a-1")
_s90_close("gate_failed", "a-2")
_s90_close("gate_stale", "a-3")
_s90_close("gate_none", "a-4")
_s90_close("gate_one_reviewer", "a-5")
_s90_close("gate_two_reviewers", "a-6")
_s90_close("gate_failed_last", "a-7")
_s90_close("gate_one_of_two", "a-8")
_s90_close("gate_two_ids", "a-1", "a-8")
_s90_close("gate_second_fails", "a-1", "a-2")
_s90_close("gate_closed_beside", "a-9", "a-1")
_s90("gate_passed_tty", "close", "a-1", "--reason", "Finished", before=["@tty"])
_s90("gate_failed_tty", "close", "a-2", "--reason", "Finished", before=["@tty"])
_s90("gate_passed_toon", "close", "a-1", "--reason", "Finished", "--format", "toon")
_s90("gate_failed_force", "close", "a-2", "--reason", "Finished", "--force", "--json")
_s90("gate_passed_no_db", "close", "a-1", "--reason", "Finished", "--no-db", "--json")
_s90("gate_failed_loose", "close", "a-2", "--reason", "Finished", "--json", policy=_S90_GATES.replace("strict: true", "strict: false"))
_s90("gate_other_named", "close", "a-1", "--reason", "Finished", "--json", policy=_S90_GATES.replace("[ci]", "[ci, lint]"))
_s90("gate_other_case", "close", "a-1", "--reason", "Finished", "--json", policy=_S90_GATES.replace("[ci]", "[CI]"))
# By the other commands that move an issue
_s90("gate_reopen_passed", "reopen", "a-9", "--json")
_s90("gate_reopen_none", "reopen", "a-10", "--json")
_s90("gate_reopen_none_text", "reopen", "a-10")
_s90("gate_defer_passed", "defer", "a-11", "--json")
_s90("gate_defer_none", "defer", "a-4", "--json")
_s90("gate_defer_other_way", "defer", "a-1", "--json")
_s90("gate_update_defer_passed", "update", "a-11", "--status", "deferred", "--json")
_s90("gate_update_closed", "update", "a-1", "--status", "closed", "--json")
_s90("gate_update_closed_none", "update", "a-4", "--status", "closed", "--json")
_s90("gate_update_unguarded", "update", "a-2", "--status", "in_progress", "--json")
_s90("gate_update_title", "update", "a-2", "--title", "New", "--json")
_s90("gate_epics", "epic", "close-eligible", "--json")
_s90("gate_epics_text", "epic", "close-eligible")
_s90("gate_epics_dry", "epic", "close-eligible", "--dry-run", "--json")
# The results themselves
for _id in ("a-1", "a-2", "a-3", "a-5", "a-7", "a-9", "a-4"):
    _s90("gate_list_" + _id.replace("-", ""), "gate", "list", _id, "--json")
_s90("gate_list_text", "gate", "list", "a-2")
_s90("gate_report_again", "gate", "report", "a-1", "--gate", "ci", "--provider", "gh", "--status", "fail", "--to", "closed", "--json")
_s90("gate_report_more", "gate", "report", "a-2", "--gate", "ci", "--provider", "c", "--status", "pass", "--to", "closed", "--json")

# Passed over: a warning for each issue whose closing breaks a rule, and what the file keeps of it
_S90_OVER = "allow_bypass: true\n" + _S90_GATES
_s90_close("gate_bypass_failed", "a-2", policy=_S90_OVER, more=_S90_BYPASS)
_s90_close("gate_bypass_stale", "a-3", policy=_S90_OVER, more=_S90_BYPASS)
_s90_close("gate_bypass_none", "a-4", policy=_S90_OVER, more=_S90_BYPASS)
_s90_close("gate_bypass_passed", "a-1", policy=_S90_OVER, more=_S90_BYPASS)
_s90_close("gate_bypass_two", "a-7", "a-2", policy=_S90_OVER, more=_S90_BYPASS)
_s90_close("gate_bypass_closed_beside", "a-9", "a-2", policy=_S90_OVER, more=_S90_BYPASS)

_S90_LONG = "allow_bypass: true\nclose_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 30\n"
_S90_ALSO = "  require_typed_references:\n    enabled: true\n"
_S90_ISSUES = jsonl(issue("a-1"), issue("a-2", status="in_progress"), issue("a-3", status="closed", closed_at=T),
                    issue("a-4", dependencies=[dep("a-4", "a-2")]))


def _s90_over(name, *ids, more=(), before=(), policy=_S90_LONG):
    case("closerule_over_" + name, bundle(**{"issues.jsonl": _S90_ISSUES, "policy.yaml": policy}),
         ["@bundle", *before, "close", *ids, "--reason", "short", *_S90_BYPASS, *more])


_s90_over("one", "a-1")
_s90_over("one_json", "a-1", more=["--json"])
_s90_over("one_toon", "a-1", more=["--format", "toon"])
_s90_over("one_quiet", "a-1", more=["--quiet"])
_s90_over("one_tty", "a-1", before=["@tty"])
_s90_over("one_tty_plain", "a-1", before=["@tty"], more=["--no-color"])
_s90_over("one_no_db", "a-1", more=["--no-db"])
_s90_over("two_rules", "a-1", policy=_S90_LONG + _S90_ALSO)
_s90_over("two_rules_tty", "a-1", before=["@tty"], policy=_S90_LONG + _S90_ALSO)
_s90_over("two", "a-2", "a-1")
_s90_over("nobody", "a-9")
_s90_over("not_needed", "a-1", policy="allow_bypass: true\n")
_s90_over("not_allowed", "a-1", policy=_S90_LONG.replace("true", "false", 1))
# ... where only some of the issues can be closed (status 3)
_s90_over("some", "a-1", "a-3")
_s90_over("some_json", "a-1", "a-3", more=["--json"])
_s90_over("some_blocked", "a-4", "a-1", more=["--json"])
_s90_over("some_no_db", "a-3", "a-1", more=["--no-db"])
_s90_over("some_no_db_json", "a-3", "a-1", "a-2", more=["--no-db", "--json"])
_s90_over("some_no_flush", "a-3", "a-1", more=["--no-auto-flush", "--json"])
_s90_over("none", "a-3", more=["--json"])

# `epic close-eligible` closes under the same rules, by its own reason, all epics or none, and nothing passes the rules over. The dry
# run says what they have against each
_S90_EPICS = jsonl(
    issue("a-1", issue_type="epic", acceptance_criteria="- [x] one\n- [ ] two\n"),
    issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "a-1", "parent-child")]),
    issue("a-3", issue_type="epic", priority=1, acceptance_criteria="- [x] one\n"),
    issue("a-4", status="closed", closed_at=T, dependencies=[dep("a-4", "a-3", "parent-child")]),
    issue("a-5", status="deferred", dependencies=[dep("a-5", "a-3")]), issue("a-6", dependencies=[dep("a-6", "a-1")]))
_S90_LENGTH = "  require_close_reason:\n    enabled: true\n    min_length: 30\n"
_S90_EPIC_RULES = {
    "length": _S90_LENGTH, "length_met": "  require_close_reason:\n    enabled: true\n",
    "criteria": "  require_acceptance_criteria_satisfied:\n    enabled: true\n",
    "self": "  forbid_self_close_after_in_progress:\n    enabled: true\n", "typed": _S90_ALSO,
    "deferred": "  forbid_close_with_deferred_dependents:\n    enabled: true\n", "two": _S90_LENGTH + _S90_ALSO}


def _s90_epics(name, rule, *words, before=(), more="", text=_S90_EPICS):
    case("closerule_epic_" + name, bundle(**{"issues.jsonl": text, "policy.yaml": more + "close_policy:\n" + _S90_EPIC_RULES[rule]}),
         ["@bundle", *before, "epic", "close-eligible", *words])


for _rule in _S90_EPIC_RULES:
    _s90_epics(_rule, _rule, "--json")
    _s90_epics(_rule + "_dry", _rule, "--dry-run", "--json")
    _s90_epics(_rule + "_dry_text", _rule, "--dry-run")
for _rule in ("criteria", "two"):
    _s90_epics(_rule + "_text", _rule)
    _s90_epics(_rule + "_toon", _rule, "--format", "toon")
    _s90_epics(_rule + "_no_db", _rule, "--no-db", "--json")
    _s90_epics(_rule + "_dry_toon", _rule, "--dry-run", "--format", "toon")
    _s90_epics(_rule + "_dry_quiet", _rule, "--dry-run", "--quiet")
    _s90_epics(_rule + "_dry_no_db", _rule, "--dry-run", "--no-db")
    _s90_epics(_rule + "_dry_tty", _rule, "--dry-run", before=["@tty"])
    _s90_epics(_rule + "_dry_tty_plain", _rule, "--dry-run", "--no-color", before=["@tty"])
_s90_epics("bypass_allowed", "two", "--json", more="allow_bypass: true\n")
_s90_epics("none_eligible", "two", "--json", text=ONE)
_s90_epics("none_eligible_dry", "two", "--dry-run", text=ONE)
_s90_epics("before_fields", "criteria", "--json", more="workflow:\n  required_fields:\n    closed: [transition_comment]\n")
_s90_epics("then_fields", "length_met", "--json", more="workflow:\n  required_fields:\n    closed: [transition_comment]\n")
_s90_epics("then_fields_dry", "length_met", "--dry-run", "--json", more="workflow:\n  required_fields:\n    closed: [transition_comment]\n")

# `--suggest-next` names what waited for this one here, though it waits for another project still
_S90_FAR = jsonl(
    issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]), issue("a-3", dependencies=[dep("a-3", "a-1"), dep("a-3", "external:other:thing")]),
    issue("a-4", dependencies=[dep("a-4", "a-1"), dep("a-4", "a-6")]), issue("a-5", dependencies=[dep("a-5", "external:other:thing")]), issue("a-6"),
    issue("a-7", priority=0, status="in_progress", dependencies=[dep("a-7", "external:other:one"), dep("a-7", "a-1"), dep("a-7", "external:other:two", "waits-for")]),
    issue("a-8", dependencies=[dep("a-8", "a-1"), dep("a-8", "external:other:thing", "related")]))
_S90_EPIC = jsonl(
    issue("a-1"), issue("a-2", issue_type="epic", dependencies=[dep("a-2", "a-1"), dep("a-2", "external:other:thing")]),
    issue("a-3", dependencies=[dep("a-3", "a-2", "parent-child")]), issue("a-4", dependencies=[dep("a-4", "a-1", "conditional-blocks"), dep("a-4", "external:x:y")]))
for _name, _text in (("far", _S90_FAR), ("far_epic", _S90_EPIC)):
    for _way, _words in (("json", ["--json"]), ("text", []), ("no_db", ["--no-db", "--json"]), ("toon", ["--format", "toon"])):
        case(f"closerule_next_{_name}_{_way}", _text, ["close", "a-1", "--suggest-next", *_words])
case("closerule_next_far_tty", _S90_FAR, ["@tty", "close", "a-1", "--suggest-next"])
case("closerule_next_far_other", _S90_FAR, ["close", "a-6", "--suggest-next", "--json"])
