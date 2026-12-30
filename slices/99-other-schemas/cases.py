# S119: slice 99-other-schemas: every command beside a database of an older or a newer schema that `br` neither converts nor makes anew: one without
# any issue and without a file, one whose rows can't be proved to stand in the file, and one of a schema that this `br` doesn't know yet. Found by
# one pair of `merge_check.py` (an empty database of schema 12 without `issues.jsonl`, which the port made anew and `br` doesn't), and then by asking
# every command beside each of these states.


def _s99_alone(kind):
    """The folder with the database of KIND and no `issues.jsonl`."""
    return bundle(**{name: data for name, data in DATABASES[kind].items() if name != "issues.jsonl"})


# The oracle asks `br` with `--no-db` where `ready` is the first word (legacy/oracle.py, WITHOUT_DATABASE), so it isn't here
_S99_READS = {
    "list": ["list", "--json"], "list_text": ["list", "--no-color"], "show": ["show", "a-1", "--json"], "ready": ["--json", "ready", "--limit", "5"], "count": ["count", "--json"],
    "stats": ["stats", "--json"], "search": ["search", "A", "--json"], "comments": ["comments", "list", "a-1", "--json"], "epics": ["epic", "status", "--json"],
    "config": ["config", "list", "--json"], "config_get": ["config", "get", "issue_prefix"], "where": ["where", "--json"], "log": ["audit", "log", "a-1", "--json"],
    "queries": ["query", "list", "--json"], "status": ["sync", "--status", "--json"], "status_text": ["sync", "--status"], "history": ["history", "list", "--json"],
    "no_db": ["list", "--json", "--no-db"], "as_is": ["list", "--json", "--no-auto-import", "--no-auto-flush"]}
_S99_WRITES = {
    "create": ["create", "New", "--json"], "create_text": ["create", "New", "--no-color"], "quick": ["q", "New"], "update": ["update", "a-1", "--title", "New", "--json"],
    "close": ["close", "a-1", "--json"], "close_two": ["close", "a-1", "a-2", "--force", "--json"], "delete": ["delete", "a-1", "--force", "--json"],
    "comment": ["comments", "add", "a-1", "hi", "--json"], "label": ["label", "add", "a-1", "x", "--json"], "link": ["dep", "add", "a-1", "a-2", "--json"],
    "flush": ["sync", "--flush-only", "--json"], "import": ["sync", "--import-only", "--json"], "import_force": ["sync", "--import-only", "--force", "--json"],
    "rebuild": ["sync", "--import-only", "--rebuild", "--json"], "merge": ["sync", "--merge", "--json"], "merge_text": ["sync", "--merge"],
    "config_set": ["config", "set", "issue_prefix=qq", "--json"], "config_delete": ["config", "delete", "issue_prefix"], "query_save": ["query", "save", "mine", "--status", "open", "--json"],
    "init": ["init"], "init_json": ["init", "--json"], "init_force": ["init", "--force"], "init_prefix": ["init", "--prefix", "qq"], "agents": ["agents", "--add", "--force", "--json"],
    "agents_check": ["agents", "--check", "--json"], "prune": ["history", "prune", "--keep", "1", "--json"], "heal": ["doctor", "migrate-schema", "heal", "--json"],
    "heal_dry": ["doctor", "migrate-schema", "heal", "--dry-run", "--json"], "create_no_db": ["create", "New", "--json", "--no-db"],
    "create_as_is": ["create", "New", "--json", "--no-auto-import", "--no-auto-flush"]}
_S99_FEW = ("list", "config", "where", "status", "create", "update", "import", "import_force", "merge", "config_set", "init", "init_force", "agents", "prune", "heal")

# S119.1: no issue in the database, and no file to make it anew from
for _kind in ("12", "0", "13", "18"):
    for _name, _words in {**_S99_READS, **_S99_WRITES}.items():
        if _kind == "12" or _name in _S99_FEW:
            case(f"otherschema_emptied_{_kind}_{_name}", _s99_alone(f"emptied_{_kind}"), ["@bundle", *_words])

# S119.2: the same beside an empty file, and beside one with an issue
for _name in ("list", "show", "create", "flush", "import", "import_force", "rebuild", "merge", "init", "agents", "prune", "status", "heal"):
    _words = {**_S99_READS, **_S99_WRITES}[_name]
    case(f"otherschema_emptied_12_blank_{_name}", stored("emptied_12", ""), ["@bundle", *_words])
    case(f"otherschema_emptied_12_file_{_name}", stored("emptied_12", ONE), ["@bundle", *_words])
    case(f"otherschema_emptied_18_file_{_name}", stored("emptied_18", ONE), ["@bundle", *_words])

# S119.3: a row in another table, or no table for issues: what the refusal names
for _kind in ("links", "labels", "marks", "events", "tables"):
    for _name in ("list", "where", "create", "import", "import_force", "merge", "init", "agents", "prune", "heal"):
        case(f"otherschema_emptied_{_kind}_{_name}", _s99_alone(f"emptied_{_kind}"), ["@bundle", *{**_S99_READS, **_S99_WRITES}[_name]])

# S119.4: issues in the database, and no file
for _kind in ("version_0", "version_12", "version_18", "version_12_dirty"):
    for _name in _S99_FEW:
        case(f"otherschema_{_kind}_{_name}", _s99_alone(_kind), ["@bundle", *{**_S99_READS, **_S99_WRITES}[_name]])

# S119.5: a schema that this `br` doesn't know yet, with and without issues
for _name, _words in {**_S99_READS, **_S99_WRITES}.items():
    case(f"otherschema_version_20_{_name}", stored("version_20", ONE), ["@bundle", *_words])
    if _name in _S99_FEW:
        case(f"otherschema_version_20_alone_{_name}", _s99_alone("version_20"), ["@bundle", *_words])
        case(f"otherschema_emptied_20_{_name}", _s99_alone("emptied_20"), ["@bundle", *_words])
