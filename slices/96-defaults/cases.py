# S116: slice 96-defaults: what the settings give where the line says nothing: colours, also off a terminal; and the priority, the type
# and the length of the id of a new issue, for `create`, `q` and `create --file`. A list of 2,846 lines with settings of every kind (both
# programs beside each other) showed that the port kept its lines plain off a terminal, that `create --file` passed over all of these
# settings, and that lengths of 0 and chances like `nan` were read in another way than `br` reads them.

_S96_LONG = "A title that goes on and on, further than any line of eighty columns can hold it, so that each list has to cut it or to wrap it at last"
_S96_ROWS = jsonl(issue("a-1", title="First", priority=0, issue_type="epic", labels=["core", "ui"], assignee="bob"),
                  issue("a-2", title=_S96_LONG, priority=1, issue_type="bug", status="in_progress"),
                  issue("a-3", title="Third", priority=3, issue_type="feature", dependencies=[dep("a-3", "a-1", "parent-child")]),
                  issue("a-4", title="Shut", status="closed", closed_at="2026-01-03T03:04:05Z", close_reason="done"))


def _s96(config, text=None, **files):
    return bundle(**{"issues.jsonl": text or _S96_ROWS, "config.yaml": "issue_prefix: zz\n" + config, **files})


# S116.1: `display.color` says it for the lines of each command that has colours, on a terminal and off it
_S96_SAID = {
    "list": ["list"], "list_all": ["list", "--all"], "list_long": ["list", "--long"], "list_pretty": ["list", "--pretty"], "list_wrap": ["list", "--wrap"],
    "list_csv": ["list", "--format", "csv"], "ready": ["ready"], "ready_plain": ["ready", "--format", "text"], "search": ["search", "i"], "blocked": ["blocked"],
    "show": ["show", "a-1"], "epic": ["epic", "status"], "stats": ["stats", "--no-activity"], "tree": ["dep", "tree", "a-3"], "deps": ["dep", "list", "a-3"],
    "count": ["count"], "stale": ["stale", "--days", "1"], "labels": ["label", "list", "a-1"]}
for _name, _words in _S96_SAID.items():
    case(f"defaulted_color_{_name}", _s96("display:\n  color: true\n"), ["@bundle", *_words])
    case(f"defaulted_color_{_name}_no", _s96("display:\n  color: false\n"), ["@bundle", "@tty", *_words])
for _name, _words in {"list": ["list"], "ready": ["ready"], "search": ["search", "i"], "epic": ["epic", "status"], "show": ["show", "a-1"]}.items():
    _files = _s96("display:\n  color: true\n")
    case(f"defaulted_color_{_name}_option", _files, ["@bundle", "--no-color", *_words])
    case(f"defaulted_color_{_name}_variable", _files, ["@bundle", "@NO_COLOR=1", *_words])
    case(f"defaulted_color_{_name}_variable_empty", _files, ["@bundle", "@NO_COLOR=", *_words])
    case(f"defaulted_color_{_name}_dumb", _files, ["@bundle", "@TERM=dumb", *_words])
    case(f"defaulted_color_{_name}_columns", _files, ["@bundle", "@COLUMNS=40", *_words])
    case(f"defaulted_color_{_name}_quiet", _files, ["@bundle", "-q", *_words])
    case(f"defaulted_color_{_name}_json", _files, ["@bundle", "--json", *_words])
    case(f"defaulted_color_{_name}_tty", _files, ["@bundle", "@tty", *_words])
for _name, _value in {"yes": '"yes"', "on": '"ON"', "one": "1", "blanks": '" true "', "word": "always", "empty": '""', "null": "null", "list": "[true]"}.items():
    case(f"defaulted_color_value_{_name}", _s96(f"display:\n  color: {_value}\n"), ["@bundle", "list"])
    case(f"defaulted_color_value_{_name}_tty", _s96(f"display:\n  color: {_value}\n"), ["@bundle", "@tty", "list"])
case("defaulted_color_from_variable", _s96(""), ["@bundle", "@BD_DISPLAY_COLOR=true", "list"])
case("defaulted_color_from_home", bundle(home={".config/beads/config.yaml": "display:\n  color: true\n"}, **{"issues.jsonl": _S96_ROWS}), ["@bundle", "list"])
case("defaulted_color_flat", _s96("display.color: true\n"), ["@bundle", "list"])

# S116.2: how many digits a new id has
_S96_LENGTHS = {
    "none": "min_hash_length: 0\n", "none_both": "min_hash_length: 0\nmax_hash_length: 0\n", "one": "min_hash_length: 1\n", "one_both": "min_hash_length: 1\nmax_hash_length: 1\n",
    "twelve": "min_hash_length: 12\nmax_hash_length: 12\n", "forty": "min_hash_length: 40\nmax_hash_length: 40\n", "over_forty": "min_hash_length: 41\nmax_hash_length: 41\n",
    "large": "min_hash_length: 64\nmax_hash_length: 64\n", "over_large": "min_hash_length: 110\nmax_hash_length: 110\n", "plus": 'min_hash_length: "+5"\n',
    "blanks": 'min_hash_length: " 5 "\n', "minus": 'min_hash_length: "-5"\n', "half": "min_hash_length: 5.5\n", "word": "min_hash_length: five\n",
    "too_big": 'min_hash_length: "99999999999999999999"\n', "turned": "min_hash_length: 6\nmax_hash_length: 4\n", "hyphens": "min-hash-length: 6\n",
    "surely": "max_collision_prob: 1\n", "never": "max_collision_prob: 0\n", "below": "max_collision_prob: -1\n", "no_number": 'max_collision_prob: "nan"\n',
    "endless": 'max_collision_prob: "inf"\n', "endless_below": 'max_collision_prob: "-inf"\n', "sharp": "max_collision_prob: 0.000001\n", "chance_word": "max_collision_prob: few\n",
    "chance_power": 'max_collision_prob: "1e-7"\n'}
_S96_MAKERS = {"create": ["create", "New", "--json"], "q": ["q", "New"], "page": ["create", "--file", "in.md", "--json"]}
_S96_PAGE = "## One\n\n### Description\nWords\n\n## Two\n\n### Priority\n1\n\n### Type\nbug\n"
for _name, _config in _S96_LENGTHS.items():
    for _maker, _words in _S96_MAKERS.items():
        case(f"defaulted_length_{_name}_{_maker}", bundle(root={"in.md": _S96_PAGE}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _config}), ["@bundle", *_words])
for _name in ("none", "one_both", "over_forty", "over_large", "no_number"):
    _files = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _S96_LENGTHS[_name]})
    case(f"defaulted_length_{_name}_dry", _files, ["@bundle", "create", "New", "--dry-run", "--json"])
    case(f"defaulted_length_{_name}_child", _files, ["@bundle", "create", "New", "--parent", "a-1", "--json"])
    case(f"defaulted_length_{_name}_slug", _files, ["@bundle", "create", "New", "--slug", "new-one", "--json"])
    case(f"defaulted_length_{_name}_no_db", _files, ["@bundle", "--no-db", "create", "New", "--json"])
    case(f"defaulted_length_{_name}_text", _files, ["@bundle", "create", "New"])
_S96_FULL = jsonl(*[issue(f"zz-{digit}", title=f"Row {digit}") for digit in "0123456789abcdefghijklmnopqrstuvwxyz"])
for _maker, _words in _S96_MAKERS.items():
    case(f"defaulted_length_taken_{_maker}", bundle(root={"in.md": _S96_PAGE}, **{
        "issues.jsonl": _S96_FULL, "config.yaml": "issue_prefix: zz\n" + _S96_LENGTHS["one_both"]}), ["@bundle", *_words])
case("defaulted_length_taken_slug", bundle(**{"issues.jsonl": _S96_FULL, "config.yaml": "issue_prefix: zz\n" + _S96_LENGTHS["one_both"]}),
     ["@bundle", "create", "New", "--slug", "new", "--json"])

# S116.3: the priority and the type
_S96_GIVEN = {
    "priority": "default_priority: 0\n", "priority_letter": "default_priority: P3\n", "priority_blanks": 'default_priority: " 1 "\n', "priority_zero_ahead": 'default_priority: "01"\n',
    "priority_plus": 'default_priority: "+1"\n', "priority_large": "default_priority: 9\n", "priority_word": "default_priority: high\n", "priority_empty": 'default_priority: ""\n',
    "type": "default_type: feature\n", "type_upper": "default_type: BUG\n", "type_own": "default_type: Spike\n", "type_blanks": 'default_type: " bug "\n',
    "type_empty": 'default_type: ""\n', "type_fifty": f"default_type: {'t' * 50}\n", "type_more": f"default_type: {'t' * 51}\n", "type_wide": f"default_type: {'é' * 50}\n",
    "both": "default_priority: 1\ndefault_type: chore\n", "both_bad": f"default_priority: 9\ndefault_type: {'t' * 51}\n"}
for _name, _config in _S96_GIVEN.items():
    _files = bundle(root={"in.md": _S96_PAGE}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _config})
    for _maker, _words in _S96_MAKERS.items():
        case(f"defaulted_{_name}_{_maker}", _files, ["@bundle", *_words])
    case(f"defaulted_{_name}_given", _files, ["@bundle", "create", "New", "--priority", "4", "--type", "docs", "--json"])
    case(f"defaulted_{_name}_page_text", _files, ["@bundle", "create", "--file", "in.md"])
    case(f"defaulted_{_name}_page_dry", _files, ["@bundle", "create", "--file", "in.md", "--dry-run"])
case("defaulted_type_from_variable", ONE, ["@BD_DEFAULT_TYPE=", "create", "New", "--json"])
case("defaulted_priority_from_variable", ONE, ["@BD_DEFAULT_PRIORITY=0", "create", "New", "--json"])
case("defaulted_priority_none_to_make", bundle(root={"in.md": "words only\n"}, **{"issues.jsonl": ONE, "config.yaml": "default_priority: 9\n"}),
     ["@bundle", "create", "--file", "in.md", "--json"])

# S116.4: what is wrong with a new issue: the id, then the fields in their order, all of them in one message
_S96_WRONG = {
    "id": ["New"], "id_and_title": ["x" * 501], "id_and_type": ["New", "--type", "t" * 51], "id_and_all": ["x" * 501, "--type", "t" * 51, "--assignee", "a" * 201, "--estimate", "0"]}
for _name, _words in _S96_WRONG.items():
    for _state, _config in {"long": _S96_LENGTHS["over_forty"], "usual": ""}.items():
        _files = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _config})
        case(f"defaulted_wrong_{_name}_{_state}", _files, ["@bundle", "create", *_words, "--json"])
        case(f"defaulted_wrong_{_name}_{_state}_dry", _files, ["@bundle", "create", *_words, "--dry-run"])
_S96_ILL = {
    "nul": "## One\n\n### Description\nWo\x00rds\n\n## Two\n", "long_title": f"## {'x' * 501}\n\n## Two\n", "long_type": f"## One\n\n### Type\n{'t' * 51}\n\n## Two\n",
    "long_assignee": f"## One\n\n### Assignee\n{'a' * 201}\n\n## Two\n", "two": f"## {'x' * 501}\n\n### Type\n{'t' * 51}\n\n## Two\n",
    "all": f"## {'x' * 501}\n\n## {'y' * 501}\n", "priority": "## One\n\n### Priority\n9\n\n### Type\n" + "t" * 51 + "\n\n## Two\n"}
for _name, _page in _S96_ILL.items():
    for _state, _config in {"long": _S96_LENGTHS["over_forty"], "usual": ""}.items():
        _files = bundle(root={"in.md": _page}, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _config})
        case(f"defaulted_page_{_name}_{_state}", _files, ["@bundle", "create", "--file", "in.md", "--json"])
        case(f"defaulted_page_{_name}_{_state}_dry", _files, ["@bundle", "create", "--file", "in.md", "--dry-run"])
_S96_LABELS = ["-l", "good", "-l", "bad label", "-l", "l" * 65]
for _state, _config in {"long": _S96_LENGTHS["over_forty"], "usual": "", "priority": "default_priority: 9\n"}.items():
    _files = bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + _config})
    case(f"defaulted_q_labels_{_state}", _files, ["@bundle", "q", "New", *_S96_LABELS])
    case(f"defaulted_q_labels_{_state}_title", _files, ["@bundle", "q", "x" * 501, *_S96_LABELS, "--json"])
    case(f"defaulted_q_labels_{_state}_parent", _files, ["@bundle", "q", "New", *_S96_LABELS, "--parent", "a-9"])
