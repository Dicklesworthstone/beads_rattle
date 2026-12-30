# S115: slice 95-odd-states: trackers in states that somebody else leaves behind: a database of 0 bytes, one that lacks a part of its
# schema, a `.beads` that takes no new file or can't be listed, keys in `policy.yaml` that nobody knows, lines of `routes.jsonl` in
# every form that `serde` takes, redirects of other trackers, and other trackers whose settings are broken. The port followed `br` in
# all of them before this slice, as thousands of lines of comparison showed, but no case held it.

_S95_READS = {
    "list": ["list"], "ready": ["ready"], "blocked": ["blocked"], "show": ["show", "a-1"], "comments": ["comments", "list", "a-1"],
    "search": ["search", "A"], "count": ["count"], "stats": ["stats", "--no-activity"], "labels": ["label", "list", "a-1"],
    "deps": ["dep", "list", "a-1"], "epic": ["epic", "status"], "gates": ["gate", "list", "a-1"], "queries": ["query", "list"],
    "log": ["audit", "log", "a-1"], "status": ["sync", "--status"], "config": ["config", "list"], "where": ["where"], "history": ["history", "list"]}
_S95_WRITES = {
    "update": ["update", "a-1", "--title", "New"], "create": ["create", "New"], "close": ["close", "a-1"], "comment": ["comments", "add", "a-1", "hi"],
    "label": ["label", "add", "a-1", "x"], "flush": ["sync", "--flush-only"], "import": ["sync", "--import-only"], "save": ["query", "save", "mine", "--status", "open"]}

# S115.1: beside a database of 0 bytes a read answers as for an empty tracker, and a write takes the file in first
_S95_EMPTY = bundle(**{"issues.jsonl": ONE, "beads.db": ""})
for _name, _words in {**_S95_READS, **_S95_WRITES}.items():
    case(f"oddly_empty_{_name}", _S95_EMPTY, ["@bundle", "--json", *_words])
for _name, _words in {"list": ["list"], "update": _S95_WRITES["update"], "flush": ["sync", "--flush-only"], "status": ["sync", "--status"]}.items():
    case(f"oddly_empty_text_{_name}", _S95_EMPTY, ["@bundle", "--no-color", *_words])
    case(f"oddly_empty_declined_{_name}", _S95_EMPTY, ["@bundle", "--no-auto-import", "--json", *_words])
    case(f"oddly_empty_no_file_{_name}", bundle(**{"beads.db": ""}), ["@bundle", "--json", *_words])
    case(f"oddly_empty_wal_{_name}", bundle(**{"issues.jsonl": ONE, "beads.db": "", "beads.db-wal": ""}), ["@bundle", "--json", *_words])
    case(f"oddly_empty_bad_line_{_name}", bundle(**{"issues.jsonl": ONE + "{\n", "beads.db": ""}), ["@bundle", "--json", *_words])
    case(f"oddly_empty_no_db_{_name}", _S95_EMPTY, ["@bundle", "--no-db", "--json", *_words])
case("oddly_empty_init", _S95_EMPTY, ["@bundle", "init", "--json"])
case("oddly_empty_init_force", _S95_EMPTY, ["@bundle", "init", "--force", "--json"])

# S115.2: a database that lacks a table, a column or an index of the newest schema
for _part in ("comments", "labels", "metadata", "occupancy", "index", "column"):
    for _name in ("list", "ready", "show", "comments", "stats", "labels", "gates", "log", "status"):
        case(f"oddly_lacking_{_part}_{_name}", stored(f"lacking_{_part}", None), ["@bundle", "--json", *_S95_READS[_name]])
    for _name in ("update", "create", "comment", "label", "flush", "import"):
        case(f"oddly_lacking_{_part}_{_name}", stored(f"lacking_{_part}", None), ["@bundle", "--json", *_S95_WRITES[_name]])
    case(f"oddly_lacking_{_part}_declined", stored(f"lacking_{_part}", OTHER), ["@bundle", "--no-auto-import", "--json", "list"])
    case(f"oddly_lacking_{_part}_later", stored(f"lacking_{_part}", OTHER), ["@bundle", "--json", "list"])

# S115.3: `.beads` takes no new file (555), can't be listed (311), or can't be entered (644): reads beside a database that is there
for _mode in ("555", "311", "644"):
    for _name, _words in _S95_READS.items():
        case(f"oddly_mode_{_mode}_{_name}", stored("clean", ONE, root={".beads/": f"mode:{_mode}"}), ["@bundle", "--json", *_words])
    for _name in ("list", "show"):
        _files = stored("clean", OTHER, root={".beads/": f"mode:{_mode}"})
        case(f"oddly_mode_{_mode}_later_{_name}", _files, ["@bundle", "--json", *_S95_READS[_name]])
        case(f"oddly_mode_{_mode}_later_declined_{_name}", _files, ["@bundle", "--no-auto-import", "--json", *_S95_READS[_name]])
        case(f"oddly_mode_{_mode}_no_db_{_name}", stored("clean", ONE, root={".beads/": f"mode:{_mode}"}), ["@bundle", "--no-db", "--json", *_S95_READS[_name]])

# S115.4: keys of the policy that `br` doesn't know: a warning, once for a command that opens its storage
_S95_POLICIES = {
    "one": "nothing: 1\n", "two": "zeta: 1\nalpha: [1, 2]\n", "nested": "close_policy:\n  nothing: true\n", "deep": "workflow:\n  capacity:\n    nothing: 1\n",
    "beside": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 3\nnothing: x\n", "number": "1: x\n", "blank": "\n# only this\n"}
for _kind, _text in _S95_POLICIES.items():
    for _name, _words in {"list": ["list"], "show": ["show", "a-1"], "update": _S95_WRITES["update"], "close": ["close", "a-1", "--reason", "done"]}.items():
        case(f"oddly_policy_{_kind}_{_name}", bundle(**{"issues.jsonl": ONE, "policy.yaml": _text}), ["@bundle", "--no-color", *_words])
for _name, _words in {**_S95_READS, **_S95_WRITES}.items():
    case(f"oddly_policy_json_{_name}", stored("clean", ONE, **{"policy.yaml": _S95_POLICIES["one"]}), ["@bundle", "--json", *_words])
for _name in ("list", "show", "count"):
    case(f"oddly_policy_no_db_{_name}", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S95_POLICIES["one"]}), ["@bundle", "--no-db", "--json", *_S95_READS[_name]])
    case(f"oddly_policy_quiet_{_name}", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S95_POLICIES["one"]}), ["@bundle", "--quiet", *_S95_READS[_name]])

# S115.5: a line of `routes.jsonl` is what `serde` reads as a prefix and a path: a map, or a list of the two
_S95_THERE = {"e1/.beads/issues.jsonl": jsonl(issue("ea-1", title="There")), "e1/.beads/config.yaml": "issue_prefix: ea\n"}
_S95_ROUTES = {
    "map": '{"prefix":"ea-","path":"e1"}', "list": '["ea-","e1"]', "list_short": '["ea-"]', "list_long": '["ea-","e1",3]', "list_number": '["ea-",3]',
    "list_null": '[null,"e1"]', "list_empty": "[]", "more": '{"more":[1,{"a":[]}],"prefix":"ea-","path":"e1"}', "no_path": '{"prefix":"ea-"}',
    "no_prefix": '{"path":"e1"}', "nothing": "{}", "path_null": '{"prefix":"ea-","path":null}', "path_list": '{"prefix":"ea-","path":["e1"]}',
    "prefix_number": '{"prefix":3,"path":"e1"}', "prefix_bool": '{"prefix":true,"path":"e1"}', "twice": '{"prefix":"ea-","path":"e1","path":"e2"}',
    "escaped": '{"pre\\u0066ix":"ea\\u002d","path":"e\\u0031"}', "half": '{"prefix":"ea-","path":"\\ud800"}', "spaces": '{"prefix":" ea- ","path":" e1 "}',
    "comma": '{"prefix":"ea-","path":"e1",}', "cut": '{"prefix":"ea-","path"', "tail": '{"prefix":"ea-","path":"e1"} x', "two": '{"prefix":"ea-","path":"e1"}{}',
    "word": "x", "true": "true", "null": "null", "number": "1.5", "large": "1e999", "text": '"x"', "leading_zero": '{"more":01,"prefix":"ea-","path":"e1"}',
    "return": '{"prefix":"ea-","path":"e1"}\r', "hash": "# comment", "slashes": "// comment", "no_hyphen": '{"prefix":"ea","path":"e1"}',
    "empty_prefix": '{"prefix":"","path":"e1"}', "second": '{"prefix":"eb-","path":"e2"}\n\n["ea-","e1"]', "second_bad": '{"prefix":"eb-","path":"e2"}\n["ea-",',
    "first_wins": '{"prefix":"ea-","path":"e1"}\n{"prefix":"ea-","path":"nowhere"}', "bad_behind": '{"prefix":"ea-","path":"e1"}\n{'}
for _name, _line in _S95_ROUTES.items():
    _files = bundle(root=_S95_THERE, **{"issues.jsonl": ONE, "routes.jsonl": _line + "\n"})
    case(f"oddly_route_{_name}", _files, ["@bundle", "--no-db", "--json", "show", "ea-1"])
    case(f"oddly_route_{_name}_here", _files, ["@bundle", "--no-db", "--json", "show", "a-1"])
    case(f"oddly_route_{_name}_text", _files, ["@bundle", "--no-db", "--no-color", "show", "ea-1"])

# S115.6: the other tracker's `redirect`, and its broken settings, metadata and policy
_S95_NAMED = {"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ea-","path":"e1"}\n'}
_S95_AWAY = {"e4/.beads/issues.jsonl": jsonl(issue("ea-1", title="Away")), "e4/.beads/config.yaml": "issue_prefix: ea\n"}
_S95_FAR = {
    "redirect": {"redirect": "../../e4/.beads\n"}, "redirect_more": {"redirect": "../../e4/.beads\nmore\n"}, "redirect_empty": {"redirect": ""},
    "redirect_nowhere": {"redirect": "../nowhere\n"}, "redirect_absolute": {"redirect": "/nowhere\n"}, "redirect_itself": {"redirect": ".\n"},
    "redirect_file": {"redirect": "issues.jsonl\n"}, "redirect_shut": {"redirect": "mode:0:x\n"}, "redirect_folder": {"redirect/x": "x"},
    "redirect_link": {"redirect": "link:nowhere"}, "config_broken": {"config.yaml": "[broken\n"}, "config_list": {"config.yaml": "- 1\n"},
    "config_shut": {"config.yaml": "mode:0:x: 1\n"}, "prefix_unusable": {"config.yaml": 'issue_prefix: "!!!"\n'}, "metadata_broken": {"metadata.json": "{\n"},
    "metadata_number": {"metadata.json": '{"database":3}\n'}, "metadata_name": {"metadata.json": '{"jsonl_export":"y.jsonl"}\n'},
    "metadata_above": {"metadata.json": '{"jsonl_export":"sub/../issues.jsonl"}\n'}, "policy_broken": {"policy.yaml": "a: [\n"},
    "policy_unknown": {"policy.yaml": "nothing: 1\n"}, "no_file": {"issues.jsonl": None}, "bad_line": {"issues.jsonl": "{\n"}}
for _name, _own in _S95_FAR.items():
    _there = {**_S95_THERE, **_S95_AWAY, **{f"e1/.beads/{path}": data for path, data in _own.items() if data is not None}}
    _there = {path: data for path, data in _there.items() if _own.get(path.removeprefix("e1/.beads/"), "") is not None}
    _files = bundle(root=_there, **_S95_NAMED)
    case(f"oddly_far_{_name}", _files, ["@bundle", "--no-db", "--json", "show", "ea-1"])
    case(f"oddly_far_{_name}_text", _files, ["@bundle", "--no-db", "--no-color", "show", "ea-1"])
    case(f"oddly_far_{_name}_both", _files, ["@bundle", "--no-db", "--json", "show", "a-1", "ea-1"])

# S115.7: `jsonl_export` of `metadata.json` that leads out of `.beads`, or says `..` on the way to a place inside
_S95_EXPORTS = {
    "inside": "y.jsonl", "below": "sub/y.jsonl", "back": "sub/../y.jsonl", "above": "../out/y.jsonl", "nowhere": "/nonexistent/y.jsonl", "dot": "./y.jsonl",
    "empty": "", "blank": " ", "folder": "sub", "text": "y.txt"}
for _name, _path in _S95_EXPORTS.items():
    _files = bundle(root={"out/y.jsonl": OTHER}, **{"issues.jsonl": ONE, "y.jsonl": OTHER, "sub__y.jsonl": OTHER, "y.txt": OTHER,
                                                    "metadata.json": json.dumps({"database": "beads.db", "jsonl_export": _path}) + "\n"})
    for _word, _words in {"list": ["list"], "no_db": ["--no-db", "list"], "status": ["sync", "--status"], "flush": ["sync", "--flush-only", "--force"],
                          "import": ["sync", "--import-only"], "allowed": ["sync", "--import-only", "--allow-external-jsonl"], "update": ["update", "a-9", "--title", "New"],
                          "where": ["where"]}.items():
        if _name in ("dot", "back", "below") and _word not in ("list", "no_db", "where"):
            continue  # the lock's name has the hash of the path as written, new for each run, and the oracle knows only that of `.beads/NAME`
        case(f"oddly_export_{_name}_{_word}", _files, ["@bundle", "--json", *_words])
