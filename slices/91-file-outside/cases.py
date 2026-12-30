# S111: slice 91-file-outside: a tracker whose issues' file lies outside `.beads`, named by `BEADS_JSONL` or by `jsonl_export` of
# `.beads/metadata.json`. Only `sync --allow-external-jsonl` takes it, and all of sync's forms do. Before this slice the port refused
# these, too: no case gave the option beside such a file.

# The additive form says the file's date, so each has the same
_S91_FILE = {"out/x.jsonl": "old:" + ONE}
_S91_NAMED = {
    "env": (bundle(root=_S91_FILE), ["@BEADS_JSONL=out/x.jsonl"]),
    "meta": (bundle(root=_S91_FILE, **{"metadata.json": '{"database":"beads.db","jsonl_export":"../out/x.jsonl"}'}), []),
}
_S91_FORMS = {
    "import": ["--import-only"], "import_force": ["--import-only", "--force"], "flush": ["--flush-only"],
    "flush_force": ["--flush-only", "--force"], "status": ["--status"], "merge": ["--merge"],
    "additive": ["--reconcile-additive"], "manifest": ["--flush-only", "--force", "--manifest"], "plain": []}
# No golden can hold what the forms that lock a file outside do: their lock lies beside the file, under a name with the hash of the
# folder's path, which is another for each run, and the oracle shows such a name only for `.beads` as `<path-hash>`. NOTES.md says how
# these were compared. `metadata.json` has to say `..` for a place outside, and then `br` refuses each form.
_S91_LOCKS = ("import", "import_force", "flush", "flush_force", "status", "merge", "manifest")
for _how, (_text, _before) in _S91_NAMED.items():
    for _name, _words in _S91_FORMS.items():
        if _how == "meta" or _name not in _S91_LOCKS:
            case(f"outfile_{_how}_{_name}", _text, ["@bundle", *_before, "sync", *_words, "--allow-external-jsonl", "--json"])
    for _name in ("import", "flush_force", "status", "additive"):
        case(f"outfile_{_how}_{_name}_not_allowed", _text, ["@bundle", *_before, "sync", *_S91_FORMS[_name], "--json"])
    case(f"outfile_{_how}_list", _text, ["@bundle", *_before, "list", "--json"])
    case(f"outfile_{_how}_update", _text, ["@bundle", *_before, "update", "a-1", "--title", "New", "--json"])
    case(f"outfile_{_how}_where", _text, ["@bundle", *_before, "where", "--json"])

# The file isn't there, or is no file; the option where the file is inside, and beside a database that has the issues
_S91_NONE = bundle(root={"out/other.txt": "x"})
for _name in ("status", "additive"):
    case(f"outfile_missing_{_name}", _S91_NONE, ["@bundle", "@BEADS_JSONL=out/x.jsonl", "sync", *_S91_FORMS[_name], "--allow-external-jsonl", "--json"])
case("outfile_folder_import", bundle(root={"out/x.jsonl/a": "x"}), ["@bundle", "@BEADS_JSONL=out/x.jsonl", "sync", "--import-only", "--allow-external-jsonl", "--json"])
case("outfile_link_import", bundle(root={"out/x.jsonl": "link:y.jsonl", "out/y.jsonl": ONE}),
     ["@bundle", "@BEADS_JSONL=out/x.jsonl", "sync", "--import-only", "--allow-external-jsonl", "--json"])
case("outfile_other_name_import", bundle(root={"out/x.txt": ONE}), ["@bundle", "@BEADS_JSONL=out/x.txt", "sync", "--import-only", "--allow-external-jsonl", "--json"])
case("outfile_git_import", bundle(root={".git/x.jsonl": ONE}), ["@bundle", "@BEADS_JSONL=.git/x.jsonl", "sync", "--import-only", "--allow-external-jsonl", "--json"])
for _name in ("import", "flush_force", "status", "additive"):
    case(f"outfile_inside_{_name}", ONE, ["sync", *_S91_FORMS[_name], "--allow-external-jsonl", "--json"])
for _name in ("status", "additive", "plain"):
    case(f"outfile_stored_{_name}", stored("dirty", None, root=_S91_FILE),
         ["@bundle", "@BEADS_JSONL=out/x.jsonl", "sync", *_S91_FORMS[_name], "--allow-external-jsonl", "--json"])

# Beside a database `br` looks at the file only where it imports it, or where the command loads the merged configuration, which reads the
# first ID of the file; there it refuses an unusable prefix, too. So a read whose import is declined answers beside a file outside, but
# for the commands and the forms of output that load it. Options stand before `ready` and `blocked`, else the oracle asks br for them
# with `--no-db`.
_S91_READS = {
    "list": ["list"], "search": ["search", "A"], "ready": ["ready"], "ready_parent": ["ready", "--parent", "a-1"], "blocked": ["blocked"],
    "stats": ["stats", "--no-activity"], "status": ["status", "--no-activity"], "scheduler": ["scheduler"], "lint": ["lint"], "lint_id": ["lint", "a-1"],
    "count": ["count"], "stale": ["stale"], "changelog": ["changelog"], "coordination": ["coordination", "status"], "labels": ["label", "list"],
    "labels_id": ["label", "list", "a-1"], "labels_all": ["label", "list-all"], "queries": ["query", "list"], "query": ["query", "run", "nope"],
    "show": ["show", "a-1"], "comments": ["comments", "list", "a-1"], "deps": ["dep", "list", "a-1"], "tree": ["dep", "tree", "a-1"],
    "cycles": ["dep", "cycles"], "graph": ["graph", "a-1"], "epic": ["epic", "status"], "gates": ["gate", "list", "a-1"],
    "exemptions": ["capacity", "exemptions"], "exemptions_id": ["capacity", "exemptions", "a-1"], "log": ["audit", "log", "a-1"],
    "summary": ["audit", "summary"], "orphans": ["orphans"]}
_S91_WRITES = {
    "update": ["update", "a-1", "--title", "New"], "create": ["create", "New"], "q": ["q", "New"], "close": ["close", "a-1"],
    "reopen": ["reopen", "a-1"], "defer": ["defer", "a-1"], "undefer": ["undefer", "a-1"], "delete": ["delete", "a-1"],
    "comment": ["comments", "add", "a-1", "hi"], "dep_add": ["dep", "add", "a-1", "a-2"], "label_add": ["label", "add", "a-1", "x"],
    "epic_close": ["epic", "close-eligible"], "epic_close_dry": ["epic", "close-eligible", "--dry-run"],
    "query_save": ["query", "save", "q1", "--status", "open"], "query_delete": ["query", "delete", "q1"],
    "gate": ["gate", "report", "a-1", "--gate", "ci", "--provider", "gh", "--status", "pass", "--to", "closed"],
    "record": ["audit", "record", "--kind", "llm_call", "--model", "m"], "audit_label": ["audit", "label", "int-1", "--label", "good"],
    "orphans_fix": ["orphans", "--fix"]}
_S91_UNUSABLE = {"config.yaml": 'issue_prefix: "!!!"\n'}
_S91_STATES = {
    "out": (stored("clean", None, root=_S91_FILE), ["@bundle", "@BEADS_JSONL=out/x.jsonl"]),
    "prefix": (stored("clean", ONE, **_S91_UNUSABLE), ["@bundle"])}
_S91_OUTPUTS = {"json": ["--json"], "text": ["--no-color"], "quiet": ["--quiet"]}
for _state, (_text, _before) in _S91_STATES.items():
    for _name, _words in _S91_READS.items():
        for _way, _how in _S91_OUTPUTS.items():
            case(f"outfile_{_state}_declined_{_name}_{_way}", _text, [*_before, "--no-auto-import", *_how, *_words])
        case(f"outfile_{_state}_{_name}", _text, [*_before, "--json", *_words])
    for _name, _words in _S91_WRITES.items():
        case(f"outfile_{_state}_{_name}", _text, [*_before, "--json", *_words])
        case(f"outfile_{_state}_declined_{_name}", _text, [*_before, "--no-auto-import", "--json", *_words])

# Links to other projects beside an unusable prefix. The database is older than the file, so an import is due, and it ends all of these
# before a link is looked at. What the links themselves do, `extproj_prefix_*` of slice 94 show
for _name, _kind in (("blocks", "blocks"), ("related", "related")):
    _text = stored("clean", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "external:other:thing", _kind)])), **_S91_UNUSABLE)
    for _command in ("ready", "blocked", "stats", "scheduler", "count", "list"):
        case(f"outfile_far_{_name}_{_command}", _text, ["@bundle", "--json", *_S91_READS[_command]])

# What is wrong with the filters comes before the configuration, and an error's form follows only the `--format` that `br` asks for it
_S91_PREFIX = _S91_STATES["prefix"][0]
for _name, _words in {
        "status": ["list", "--status", "bogus"], "status_sorted": ["list", "--status", "bogus", "--sort", "title"], "type": ["list", "--type", "bogus"],
        "limit": ["list", "--limit", "1"], "csv": ["list", "--format", "csv"], "search_none": ["search", "nothing-like-it"],
        "search_status": ["search", "A", "--status", "bogus"]}.items():
    case(f"outfile_order_{_name}", _S91_PREFIX, ["@bundle", *_words])
for _name, _words in {"tree": ["dep", "tree", "a-9"], "deps": ["dep", "list", "a-9"], "show": ["show", "a-9"]}.items():
    for _format in ("json", "toon", "text"):
        case(f"outfile_form_{_name}_{_format}", ONE, [*_words, "--format", _format])
for _name in ("stats", "status"):
    case(f"outfile_form_{_name}_text_env", _S91_PREFIX, ["@bundle", "@BR_OUTPUT_FORMAT=json", _name, "--no-activity", "--format", "text"])
