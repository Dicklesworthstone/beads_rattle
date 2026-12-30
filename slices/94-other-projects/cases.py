# S114: slice 94-other-projects: links to other projects. An issue may wait for `external:PROJECT:CAPABILITY`, and the setting
# `external_projects.PROJECT` names that project's folder. Before this slice the port took each such link for one that is never met.
#
# `br` imports the other tracker's file first, and leaves a lock there whose name holds the digest of a folder that the oracle makes at
# random. So these cases decline the import, or have no tracker there that it could lock: NOTES.md says how the import was compared.

_S94_THERE = {f"other/.beads/{path}": data for path, data in DATABASES["provider"].items()}
_S94_NAMED = "external_projects:\n  x: other\n"
_S94_DECLINED = "--no-auto-import"


def _s94(kind="waiting", config=_S94_NAMED, there=None, text=None, **files):
    return stored(kind, text, root=_S94_THERE if there is None else there, **{"config.yaml": config}, **files)


_S94_COMMANDS = {
    "ready": ["ready"], "blocked": ["blocked"], "stats": ["stats", "--no-activity"], "scheduler": ["scheduler"],
    "show": ["show", "a-1"], "deps": ["dep", "list", "a-2"], "tree": ["dep", "tree", "a-2"], "coordination": ["coordination", "status"],
    "list": ["list"], "count": ["count"], "graph": ["graph", "a-1"], "epic": ["epic", "status"], "stale": ["stale", "--days", "0"], "lint": ["lint"]}
_S94_WAITING = _s94()
for _name, _words in _S94_COMMANDS.items():
    for _way, _how in {"json": ["--json"], "text": ["--no-color"], "quiet": ["--quiet"]}.items():
        case(f"extproj_{_name}_{_way}", _S94_WAITING, ["@bundle", _S94_DECLINED, *_how, *_words])

# Forms, filters and limits: an issue that is ready only through the other project is found, sorted and counted as any other
for _name, _words in {
        "ready_csv": ["ready", "--format", "csv"], "ready_toon": ["ready", "--format", "toon"], "ready_limit": ["--json", "ready", "--limit", "2"],
        "ready_label": ["--json", "ready", "--label", "l"], "ready_type": ["--json", "ready", "--type", "epic"],
        "ready_priority": ["--json", "ready", "--priority", "0"], "ready_parent": ["--json", "ready", "--parent", "a-10"],
        "ready_sort": ["--json", "ready", "--sort", "oldest"], "blocked_detailed": ["--no-color", "blocked", "--detailed"],
        "blocked_limit": ["--json", "blocked", "--limit", "1"], "blocked_toon": ["blocked", "--format", "toon"],
        "scheduler_limit": ["--json", "scheduler", "--limit", "1"], "scheduler_candidates": ["--json", "scheduler", "--candidate-limit", "2"],
        "status": ["--json", "status", "--no-activity"], "stats_toon": ["stats", "--no-activity", "--format", "toon"],
        "show_toon": ["show", "a-1", "--format", "toon"], "show_not_met": ["--json", "show", "a-4"], "show_other_case": ["--json", "show", "a-8"],
        "show_related": ["--json", "show", "a-7"], "show_no_db": ["--no-db", "--json", "show", "a-1"], "show_no_db_text": ["--no-db", "--no-color", "show", "a-1"],
        "show_no_db_related": ["--no-db", "--json", "show", "a-7"],
        "deps_toon": ["dep", "list", "a-2", "--format", "toon"], "deps_type": ["--json", "dep", "list", "a-1", "--type", "blocks"],
        "deps_related": ["--no-color", "dep", "list", "a-7"], "deps_not_met": ["--no-color", "dep", "list", "a-4"],
        "tree_mermaid": ["dep", "tree", "a-2", "--format", "mermaid"], "tree_both": ["--no-color", "dep", "tree", "a-10", "--direction", "both"],
        "tree_not_met": ["--json", "dep", "tree", "a-4"], "ready_no_db": ["--no-db", "--json", "ready"]}.items():
    case(f"extproj_{_name}", _S94_WAITING, ["@bundle", _S94_DECLINED, *_words])

# Where the project is, and how the settings name it: its name stays as it is written, its path starts above the tracker here
_S94_ASKED = {"ready": ["--json", "ready"], "deps": ["--json", "dep", "list", "a-1"], "stats": ["--json", "stats", "--no-activity"]}
_S94_UNDER = {path.replace("/.beads/", "/_beads/"): data for path, data in _S94_THERE.items()}
_S94_PLACES = {
    "none": _s94(config="issue_prefix: a\n"), "nowhere": _s94(config="external_projects:\n  x: nowhere\n"), "no_tracker": _s94(there={"other/x": "y"}),
    "no_database": _s94(there={"other/.beads/issues.jsonl": DATABASES["provider"]["issues.jsonl"]}), "under": _s94(there=_S94_UNDER),
    "tracker": _s94(config="external_projects:\n  x: other/.beads\n"), "blank": _s94(config="external_projects:\n  x: ' '\n"),
    "spaces": _s94(config="external_projects:\n  x: ' other '\n"), "hyphen": _s94(config="external-projects:\n  x: other\n"),
    "capitals": _s94(config="EXTERNAL_PROJECTS:\n  x: other\n"), "dotted": _s94(config="external_projects.x: other\n"),
    "capital": _s94(config="external_projects:\n  X: other\n"), "both": _s94(config="external_projects:\n  x: nowhere\n  X: other\n"),
    "parent": _s94(config="external_projects:\n  x: ./other/../other\n"), "home": stored(
        "waiting", None, home={".config/beads/config.yaml": _S94_NAMED}, root=_S94_THERE, **{"config.yaml": "issue_prefix: a\n"}),
    "itself": _s94(config="external_projects:\n  x: .\n"), "broken": _s94(there=_S94_THERE | {"other/.beads/config.yaml": "[broken\n"}),
    "prefix": _s94(there=_S94_THERE | {"other/.beads/config.yaml": 'issue_prefix: "!!!"\n'}),
    "policy": _s94(there=_S94_THERE | {"other/.beads/policy.yaml": "a: [\n"}),
    "damaged": _s94(there=_S94_THERE | {"other/.beads/beads.db": "no database\n"})}
for _state, _text in _S94_PLACES.items():
    for _name, _words in _S94_ASKED.items():
        case(f"extproj_place_{_state}_{_name}", _text, ["@bundle", _S94_DECLINED, *_words])
# Names with a hyphen, an underscore, a dot, a capital, beyond ASCII
_S94_ROW = "external_projects:\n  %s: other\n"
for _name, (_said, _asked) in {
        "hyphen": ("my-app", "my-app"), "hyphen_as_other": ("my-app", "my_app"), "underscore": ("my_app", "my_app"), "capital": ("My-App", "My-App"),
        "capital_as_other": ("My-App", "my-app"), "dot": ("my.app", "my.app"), "wide": ("\u00fcber", "\u00fcber"), "number": ("7", "7")}.items():
    _text = jsonl(issue("a-1", dependencies=[dep("a-1", f"external:{_asked}:y")]), issue("a-2"))
    _files = bundle(root=_S94_THERE, **{"issues.jsonl": _text, "config.yaml": _S94_ROW % _said})
    case(f"extproj_name_{_name}_show", _files, ["@bundle", "--no-db", "--json", "show", "a-1"])
    case(f"extproj_name_{_name}_ready", _files, ["@bundle", _S94_DECLINED, "--json", "ready"])
# What makes the import be declined, and links that ask for nothing
for _name, _words in _S94_ASKED.items():
    case(f"extproj_stale_{_name}", _S94_WAITING, ["@bundle", "--allow-stale", *_words])
    case(f"extproj_setting_{_name}", _s94(config=_S94_NAMED + "no-auto-import: true\n"), ["@bundle", *_words])
    case(f"extproj_no_db_setting_{_name}", _s94(config=_S94_NAMED + "no-db: true\n"), ["@bundle", *_words])
    case(f"extproj_related_{_name}", _s94("related"), ["@bundle", *_words])
    case(f"extproj_unnamed_{_name}", _s94(config="issue_prefix: a\n"), ["@bundle", *_words])
case("extproj_related_tree", _s94("related"), ["@bundle", "--no-color", "dep", "tree", "a-1"])
case("extproj_related_show", _s94("related"), ["@bundle", "--json", "show", "a-1"])

# An unusable prefix: `blocked` and `show` meet it at once, `ready`, `scheduler` and `stats` once an issue is found without the other
# projects, and where no link blocks nobody looks at it
_S94_BAD = 'issue_prefix: "!!!"\n'
for _kind in ("waiting", "related"):
    for _name, _words in {**_S94_COMMANDS, "ready_none": ["ready", "--label", "nothing"], "ready_wrong": ["ready", "--type", "bogus"]}.items():
        case(f"extproj_prefix_{_kind}_{_name}", _s94(_kind, _S94_NAMED + _S94_BAD), ["@bundle", "--json", *_words])
        case(f"extproj_prefix_{_kind}_{_name}_text", _s94(_kind, _S94_NAMED + _S94_BAD), ["@bundle", "--no-color", *_words])

# Writes ask nobody: an issue that waits for a project can be claimed or closed by the rules of its links here
for _name, _words in {
        "close": ["close", "a-1", "--reason", "done"], "close_next": ["close", "a-3", "--reason", "done", "--suggest-next"],
        "claim": ["update", "a-1", "--claim"], "remove": ["dep", "remove", "a-1", "external:x:y"], "add": ["dep", "add", "a-3", "external:x:y"]}.items():
    case(f"extproj_write_{_name}", _S94_WAITING, ["@bundle", "--json", *_words])
