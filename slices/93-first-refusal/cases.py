# S113: slice 93-first-refusal: which of several faults ends a command. `br`'s start opens the storage, and the policy with it, and
# imports a changed file, for which it loads the merged configuration; only then the command looks at its own words. Where the import is
# declined, the command does all this itself, in an order of its own. Before this slice the port took the words first in some commands,
# stored a file that `br` doesn't take, and let `query save` write beside a policy that `br` refuses.

_S93_MORE = jsonl(issue("a-1"), issue("a-2"))
_S93_PREFIX = {"config.yaml": 'issue_prefix: "!!!"\n'}
_S93_CAPACITY = (
    "workflow:\n  statuses: [open, in_progress, blocked, closed]\n  capacity:\n    statuses:\n      in_progress: {soft: 1, hard: 2}\n"
    "    exemptions:\n      providers: [p]\n")
_S93_REFUSED = "workflow:\n  capacity:\n    statuses:\n      in_progress: {soft: 1, hard: 2}\n"
_S93_BROKEN = ONE + "{not json\n"
_S93_STATES = {
    "later": stored("clean", _S93_MORE, **_S93_PREFIX),
    "broken": stored("clean", _S93_BROKEN, **_S93_PREFIX),
    "policy": stored("clean", ONE, **{"policy.yaml": _S93_REFUSED}),
    "policy_later": stored("clean", _S93_MORE, **{"policy.yaml": _S93_REFUSED}),
    "policy_prefix": stored("clean", ONE, **_S93_PREFIX, **{"policy.yaml": _S93_REFUSED}),
    "policy_broken": stored("clean", _S93_BROKEN, **{"policy.yaml": _S93_REFUSED})}
_S93_REPORT = ["gate", "report", "a-1", "--gate", "ci", "--provider", "gh", "--status", "pass", "--to", "closed"]
_S93_WORDS = {
    "list": ["list"], "count": ["count"], "show_none": ["show", "a-9"], "labels": ["label", "list", "a-1"], "stats": ["stats", "--no-activity"],
    "log": ["audit", "log", "a-1"], "query_save": ["query", "save", "q1", "--status", "open"], "query_save_blank": ["query", "save", " ", "--status", "open"],
    "query_delete": ["query", "delete", "q1"], "gate_report": _S93_REPORT, "update": ["update", "a-1", "--title", "New"],
    "update_priority": ["update", "a-1", "--priority", "9"], "epic_close": ["epic", "close-eligible"]}
for _state, _text in _S93_STATES.items():
    for _name, _words in _S93_WORDS.items():
        case(f"early_{_state}_{_name}", _text, ["@bundle", "--json", *_words])
        case(f"early_{_state}_{_name}_declined", _text, ["@bundle", "--no-auto-import", "--json", *_words])

# The capacity writes look at their words first where they open the storage themselves
_S93_EXEMPT = {
    "right": ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "p", "--reason", "r"],
    "no_name": ["capacity", "exempt", "a-1", "--provider", "p", "--reason", "r"],
    "date": ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "p", "--reason", "r", "--expires", "bogus"],
    "no_issue": ["capacity", "exempt", "a-9", "--status", "in_progress", "--provider", "p", "--reason", "r"],
    "renew_no_name": ["capacity", "renew", "a-1", "--provider", "p"],
    "revoke_no_name": ["capacity", "revoke", "a-1", "--provider", "p"]}
_S93_CAPACITIES = {
    "plain": stored("clean", ONE, **{"policy.yaml": _S93_CAPACITY}),
    "broken": stored("clean", _S93_BROKEN, **{"policy.yaml": _S93_CAPACITY}),
    "prefix": stored("clean", ONE, **_S93_PREFIX, **{"policy.yaml": _S93_CAPACITY}),
    "refused": stored("clean", ONE, **{"policy.yaml": _S93_REFUSED})}
for _state, _text in _S93_CAPACITIES.items():
    for _name, _words in _S93_EXEMPT.items():
        for _way, _how in {"json": [], "declined": ["--no-auto-import"], "no_db": ["--no-db"]}.items():
            case(f"early_capacity_{_state}_{_name}_{_way}", _text, ["@bundle", *_how, "--json", *_words])

# Without a database: the prefix, the file, the policy, and then what a command says of `--no-db` itself
for _state in ("broken", "policy", "policy_prefix", "policy_broken"):
    for _name in ("query_save", "gate_report", "update"):
        case(f"early_{_state}_{_name}_no_db", _S93_STATES[_state], ["@bundle", "--no-db", "--json", *_S93_WORDS[_name]])
# A file that is no database, beside an unusable prefix: a read opens it first, `audit` loads the configuration first
_S93_NO_DATABASE = bundle(**{"issues.jsonl": ONE, "beads.db": "not a database\n"}, **_S93_PREFIX)
for _name in ("show_none", "stats", "list", "log", "update"):
    case(f"early_no_database_{_name}", _S93_NO_DATABASE, ["@bundle", "--no-color", *_S93_WORDS[_name]])
