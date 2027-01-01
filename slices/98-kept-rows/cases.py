# S118: slice 98-kept-rows: what a write leaves in the rows of the database where the file, or the command itself, says something that a row and a
# line read in two ways. No answer of these commands shows most of it: the next command does, and `legacy/db_after_check.py`, which reads after each
# write of these cases. All of it was found by `merge_check.py`, which compares the rows.

_S98_LINES = [json.loads(_line) for _line in BYTES[DATABASES["rich"]["issues.jsonl"]].decode().splitlines()]


def _s98_file(**changed):
    """The file of `rich`, with CHANGED (`a_2={..}`) put into the lines of these issues."""
    return "".join(json.dumps(_row | changed.get(_row["id"].replace("-", "_"), {}), separators=(",", ":"), ensure_ascii=False) + "\n" for _row in _S98_LINES)


def _s98_links(at, *more):
    """The links of the issue at AT, and MORE behind them."""
    return [*(_S98_LINES[at].get("dependencies") or []), *more]


_S98_READS = {
    "list": ["list", "--all"], "show": ["show", "a-1", "a-2"], "ready": ["ready"], "blocked": ["blocked"], "count": ["count", "--by", "status"],
    "log": ["audit", "log", "a-2"], "deps": ["dep", "list", "a-2"], "status": ["sync", "--status"], "stats": ["stats", "--no-activity"]}
_S98_WRITES = {
    "title": ["update", "a-1", "--title", "New"], "second": ["update", "a-2", "--title", "New"], "other": ["update", "a-3", "--title", "New"],
    "unflushed": ["update", "a-3", "--title", "New", "--no-auto-flush"], "nothing": ["update", "a-2"], "move": ["update", "a-1", "--status", "in_progress"],
    "comment": ["comments", "add", "a-2", "more"], "label": ["label", "add", "a-2", "x"], "close": ["close", "a-1", "--reason", "why"],
    "close_second": ["close", "a-2", "--force"], "reopen": ["reopen", "a-5"], "create": ["create", "New"], "link": ["dep", "add", "a-2", "a-8"],
    "unlink": ["dep", "remove", "a-2", "a-1"], "defer": ["defer", "a-2"], "delete": ["delete", "a-2", "--force"], "purge": ["delete", "a-4", "--hard", "--force"],
    "flush": ["sync", "--flush-only"], "flush_force": ["sync", "--flush-only", "--force"], "import": ["sync", "--import-only"],
    "import_force": ["sync", "--import-only", "--force"]}

# S118.1: a status that an import reads as `closed`, given to the command itself, which stores the word
for _word in ("done", "Complete", "completed", "finished", "RESOLVED"):
    _small = _word.lower()
    case(f"keptrow_word_{_small}_update", stored("rich", None), ["@bundle", "--json", "update", "a-1", "--status", _word])
    case(f"keptrow_word_{_small}_update_text", stored("rich", None), ["@bundle", "--no-color", "update", "a-1", "--status", _word])
    case(f"keptrow_word_{_small}_create", stored("rich", None), ["@bundle", "--json", "create", "New", "--status", _word])
    case(f"keptrow_word_{_small}_unflushed", stored("rich", None), ["@bundle", "--json", "update", "a-1", "--status", _word, "--no-auto-flush"])
    case(f"keptrow_word_{_small}_no_db", stored("rich", None), ["@bundle", "--json", "update", "a-1", "--status", _word, "--no-db"])
for _name, _words in {
        "two": ["update", "a-2", "a-3", "--status", "done"], "closed": ["update", "a-5", "--status", "done"], "with": ["update", "a-1", "--status", "done", "--title", "New"],
        "force": ["update", "a-2", "--status", "done", "--force"], "said": ["update", "a-1", "--status", "done", "--transition-comment", "why"],
        "parent": ["update", "a-3", "--status", "done"], "create_child": ["create", "New", "--status", "done", "--parent", "a-3"],
        "create_needing": ["create", "New", "--status", "done", "--deps", "blocks:a-1"]}.items():
    case(f"keptrow_word_{_name}", stored("rich", None), ["@bundle", "--json", *_words])
for _name, _words in {
        "again": ["update", "a-1", "--status", "done"], "open": ["update", "a-1", "--status", "open"], "to_closed": ["update", "a-1", "--status", "closed"],
        "comment": ["comments", "add", "a-1", "more"], "label": ["label", "add", "a-1", "x"], "link": ["dep", "add", "a-1", "a-2", "--type", "related"],
        "unlink": ["dep", "remove", "a-2", "a-1"], "close_other": ["close", "a-2"], "create": ["create", "New", "--deps", "blocks:a-1"], "defer": ["defer", "a-1"],
        "delete": ["delete", "a-1", "--force"], "claim_other": ["update", "a-2", "--claim"], "import_force": ["sync", "--import-only", "--force"],
        "log": ["audit", "log", "a-1"], "tree": ["dep", "tree", "a-2"], "epics": ["epic", "status"], "stale": ["stale", "--days", "1"]}.items():
    case(f"keptrow_worded_{_name}", stored("worded_done", None), ["@bundle", "--json", *_words])

# and where somebody else has changed the other line of the file since
_file = "".join(_line.replace('"title":"A-2"', '"title":"Later"').replace('"updated_at":"2026-01-02T03:04:05Z"', f'"updated_at":"{PAST}"') if '"id":"a-2"' in _line else _line
                for _line in BYTES[DATABASES["worded_done"]["issues.jsonl"]].decode().splitlines(True))
for _name, _words in {
        "claim": ["update", "a-1", "--claim"], "title": ["update", "a-1", "--title", "New"], "start": ["update", "a-1", "--status", "in_progress"], "both": ["update", "a-1", "a-2", "--title", "New"],
        "other": ["update", "a-2", "--title", "New"], "comment": ["comments", "add", "a-1", "more"], "list": ["list", "--all"], "import": ["sync", "--import-only"]}.items():
    case(f"keptrow_worded_later_{_name}", stored("worded_done", _file), ["@bundle", "--json", *_words])

# S118.2: a line that says that its issue is ephemeral, which an import skips, beside the ordinary row of that issue
for _which in ("a_1", "a_2", "a_4"):
    for _late in ("same", "later"):
        _line = {"ephemeral": True} | ({"updated_at": PAST, "title": "Later"} if _late == "later" else {})
        for _name, _words in {**_S98_READS, **_S98_WRITES}.items():
            if _late == "later" or _name in ("list", "title", "second", "other", "close", "create", "flush", "import"):
                case(f"keptrow_passing_{_which}_{_late}_{_name}", stored("rich", _s98_file(**{_which: _line})), ["@bundle", "--json", *_words])
_file = _s98_file(a_1={"ephemeral": True}, a_2={"ephemeral": True}, a_3={"ephemeral": True, "updated_at": PAST})
for _name in ("list", "show", "ready", "status", "title", "other", "unlink", "create", "flush", "flush_force", "import", "import_force"):
    case(f"keptrow_passing_three_{_name}", stored("rich", _file), ["@bundle", "--json", *{**_S98_READS, **_S98_WRITES}[_name]])
for _name in ("list", "title", "other"):
    _file = _s98_file(a_2={"ephemeral": True, "updated_at": PAST})
    case(f"keptrow_passing_declined_{_name}", stored("rich", _file), ["@bundle", "--no-auto-import", "--json", *{**_S98_READS, **_S98_WRITES}[_name]])
    case(f"keptrow_passing_no_db_{_name}", stored("rich", _file), ["@bundle", "--no-db", "--json", *{**_S98_READS, **_S98_WRITES}[_name]])
# and an ephemeral issue that the command makes itself, which no file has, beside a line that isn't imported
_file = _s98_file(a_2={"updated_at": PAST, "title": "Later"})
for _name, _words in {
        "create": ["create", "New", "--ephemeral"], "create_declined": ["create", "New", "--ephemeral", "--no-auto-import"],
        "create_unflushed": ["create", "New", "--ephemeral", "--no-auto-import", "--no-auto-flush"], "create_as_flag": ["--no-auto-import", "create", "New", "--ephemeral", "--parent", "a-1"]}.items():
    case(f"keptrow_passing_own_{_name}", stored("rich", _file), ["@bundle", "--json", *_words])

# S118.3: a link or a label that the file has twice, one that it has no more, and one that only it has: which events a write tells
_S98_AGAIN = _s98_links(1, _S98_LINES[1]["dependencies"][0])
_S98_FRESH = _s98_links(1, dict(_S98_LINES[1]["dependencies"][1], depends_on_id="a-4"))
_S98_STATES = {
    "again": _s98_file(a_2={"dependencies": _S98_AGAIN}), "again_later": _s98_file(a_2={"dependencies": _S98_AGAIN, "updated_at": PAST}),
    "lost": _s98_file(a_2={"dependencies": _s98_links(1)[:1], "updated_at": PAST}), "fresh": _s98_file(a_2={"dependencies": _S98_FRESH, "updated_at": PAST}),
    "skipped": _s98_file(a_2={"updated_at": PAST}, a_3={"ephemeral": True}), "labels": _s98_file(a_1={"labels": ["m", "l", "m"], "updated_at": PAST})}
for _state, _file in _S98_STATES.items():
    for _name, _words in {
            "link": ["dep", "add", "a-2", "a-8"], "unlink": ["dep", "remove", "a-2", "a-1"], "unlink_second": ["dep", "remove", "a-2", "a-3"], "log": ["audit", "log", "a-2"],
            "deps": ["dep", "list", "a-2"], "parent": ["update", "a-2", "--parent", "a-3"], "second": ["update", "a-2", "--title", "New"], "import": ["sync", "--import-only"],
            "set": ["update", "a-1", "--set-labels", "l,x"], "set_same": ["update", "a-1", "--set-labels", "l,m"], "add": ["update", "a-1", "--add-label", "x"],
            "take": ["update", "a-1", "--remove-label", "m"], "label": ["label", "remove", "a-1", "m"]}.items():
        if _state == "labels" or _name not in ("set", "set_same", "add", "take", "label"):
            case(f"keptrow_twice_{_state}_{_name}", stored("rich", _file), ["@bundle", "--json", *_words])

# S118.4: a last change before the creation: the database gets the creation, and the file's line stays as it is
for _which in ("a_2", "a_4"):
    _file = _s98_file(**{_which: {"updated_at": "2025-06-01T00:00:00Z", "title": "Early"}})
    for _name, _words in {**_S98_READS, **_S98_WRITES}.items():
        case(f"keptrow_early_{_which}_{_name}", stored("rich", _file), ["@bundle", "--json", *_words])
    for _name in ("list", "second", "other", "link", "close"):
        case(f"keptrow_early_{_which}_new_{_name}", bundle(**{"issues.jsonl": _file}), ["@bundle", "--json", *{**_S98_READS, **_S98_WRITES}[_name]])

# S118.5: the path of another machine, and an empty one, in a line that the import takes
for _state, _path in (("path", "/somewhere"), ("no_path", "")):
    _file = _s98_file(a_2={"source_repo_path": _path, "updated_at": PAST}, a_1={"source_repo_path": _path, "updated_at": PAST})
    for _name in ("show", "title", "second", "other", "unflushed", "link", "close", "create", "flush", "flush_force", "import", "import_force"):
        case(f"keptrow_{_state}_{_name}", stored("rich", _file), ["@bundle", "--json", *{**_S98_READS, **_S98_WRITES}[_name]])

# S118.6: `br` has read the whole file before a rule for a move of the status has a word
_S98_BAD = _s98_file(a_3={"status": "in_progress"}, a_8={"dependencies": [dict(_S98_LINES[1]["dependencies"][1], issue_id="a-8", created_at="2026-02-29T03:04:05Z")]})
for _name, _words in {
        "same": ["update", "a-3", "--status", "in_progress", "--transition-comment", "why"], "two": ["update", "a-1", "a-3", "--status", "in_progress", "--transition-comment", "why"],
        "gone": ["update", "a-9", "--status", "in_progress"], "plain": ["update", "a-1", "--title", "New"]}.items():
    case(f"keptrow_day_{_name}", bundle(**{"issues.jsonl": _S98_BAD}), ["@bundle", "--json", *_words, "--no-db"])
    case(f"keptrow_day_{_name}_db", stored("rich", _S98_BAD), ["@bundle", "--json", *_words])
for _name, _policy in {
        "statuses": "workflow:\n  statuses: [open, closed]\n", "moves": "workflow:\n  statuses: [open, in_progress, closed]\n  transitions:\n    open: [closed]\n"}.items():
    case(f"keptrow_day_policy_{_name}", bundle(**{"issues.jsonl": _S98_BAD, "policy.yaml": _policy}),
         ["@bundle", "--json", "update", "a-1", "--status", "in_progress", "--no-db"])

# S118.7: rows without the hash of their content. The merge without `beads.base.jsonl` is the one command whose answer shows it: `br` compares whole issues there, and a line has none
_S98_TWO = [json.loads(_line) for _line in BYTES[DATABASES["unhashed"]["issues.jsonl"]].decode().splitlines()]


def _s98_two(**changed):
    """The file of `unhashed`, with CHANGED put into the lines of these issues. A value None takes the field out."""
    rows = [{key: value for key, value in (_row | changed.get(_row["id"].replace("-", "_"), {})).items() if value is not None} for _row in _S98_TWO]
    return "".join(json.dumps(_row, separators=(",", ":"), ensure_ascii=False) + "\n" for _row in rows)


_S98_SIDES = {
    "same": None, "later": _s98_two(a_2={"title": "Later", "updated_at": PAST}), "blank": _s98_two(a_1={"description": ""}), "flag": _s98_two(a_1={"pinned": False}),
    "labels": _s98_two(a_1={"labels": []}), "label": _s98_two(a_1={"labels": ["l"]}), "unknown": _s98_two(a_1={"more": 1}), "zone": _s98_two(a_1={"updated_at": "2026-01-02T05:04:05+02:00"}),
    "path": _s98_two(a_1={"source_repo_path": "/somewhere"}), "repo": _s98_two(a_1={"source_repo": "other"}), "no_repo": _s98_two(a_1={"source_repo": None}),
    "level": _s98_two(a_1={"compaction_level": 0}), "size": _s98_two(a_1={"original_size": 0}), "both": _s98_two(a_1={"compaction_level": 0, "original_size": 0}, a_2={"compaction_level": 0, "original_size": 0}),
    "one": _s98_two().splitlines(True)[0], "more": _s98_two() + _s98_two().splitlines(True)[0].replace('"id":"a-1"', '"id":"a-3"'), "empty": "",
    "turned": "".join(reversed(_s98_two().splitlines(True)))}
for _kind in ("unhashed", "unhashed_one"):
    for _side, _file in _S98_SIDES.items():
        case(f"keptrow_{_kind}_{_side}_merge", stored(_kind, _file), ["@bundle", "sync", "--merge"])
    for _name, _words in {
            "merge_json": ["sync", "--merge", "--json"], "merge_dry": ["sync", "--merge", "--dry-run"], "merge_db": ["sync", "--merge", "--force-db"], "merge_jsonl": ["sync", "--merge", "--force-jsonl"],
            "list": ["list", "--json"], "title": ["update", "a-1", "--title", "New", "--json"], "label": ["label", "add", "a-1", "x", "--json"], "flush": ["sync", "--flush-only"],
            "flush_force": ["sync", "--flush-only", "--force"], "import": ["sync", "--import-only"], "import_force": ["sync", "--import-only", "--force"], "reconcile": ["sync", "--reconcile"],
            "status": ["sync", "--status", "--json"]}.items():
        case(f"keptrow_{_kind}_{_name}", stored(_kind, None), ["@bundle", *_words])

# S118.8: a database made anew takes over the deleted issues and those that wait for their export, and one of these has a date that `br` can't read
_S98_ANEW = {
    "rebuild": ["sync", "--import-only", "--rebuild"], "rebuild_force": ["sync", "--import-only", "--rebuild", "--force"], "import_force": ["sync", "--import-only", "--force"],
    "rebuild_rename": ["sync", "--import-only", "--rebuild", "--rename-prefix"], "force_rename": ["sync", "--import-only", "--force", "--rename-prefix"]}
_S98_DATED = [json.loads(_line) for _line in BYTES[DATABASES["odd_gone_word"]["issues.jsonl"]].decode().splitlines()]
_S98_LATER = "".join(json.dumps(_row | ({"title": "Later", "updated_at": PAST} if _row["id"] == "a-2" else {}), separators=(",", ":")) + "\n" for _row in _S98_DATED)
_S98_UNREAD = ("gone_word", "gone_end", "gone_related", "waiting_word", "waiting_related", "waiting_all")
for _kind in _S98_UNREAD:
    for _name, _words in _S98_ANEW.items():
        case(f"keptrow_odd_{_kind}_{_name}", stored(f"odd_{_kind}", None), ["@bundle", *_words])
        case(f"keptrow_odd_{_kind}_{_name}_later", stored(f"odd_{_kind}", _S98_LATER), ["@bundle", "--json", *_words])

# S118.9 and S117.5: which of the commands reads such a date of a deleted issue, and that none looks at a changed file while an issue waits
_S98_LOOKS = {
    "list": ["list"], "all": ["list", "--all"], "tombs": ["list", "--status", "tombstone"], "show": ["show", "a-1"], "show_gone": ["show", "a-3"], "search": ["search", "A", "--all"],
    "search_tombs": ["search", "A", "--status", "tombstone"], "count": ["count", "--include-closed"], "count_by": ["count", "--by", "priority", "--include-closed"],
    "count_label": ["count", "--by", "label", "--include-closed"], "lint": ["lint", "--status", "all"], "lint_one": ["lint", "a-1"], "lint_gone": ["lint", "a-3"], "changelog": ["changelog"],
    "graph": ["graph"], "graph_all": ["graph", "--all"], "tree": ["dep", "tree", "a-1"], "tree_up": ["dep", "tree", "a-1", "--direction", "up"], "tree_both": ["dep", "tree", "a-2", "--direction", "both"],
    "tree_gone": ["dep", "tree", "a-3", "--direction", "both"], "labels": ["label", "list"], "labels_all": ["label", "list-all"],
    # Behind an option, as `legacy/oracle.py` asks `br` with `--no-db` where `ready` or `blocked` is the first word
    "own_ready": ["--no-color", "ready"], "own_ready_deferred": ["--no-color", "ready", "--include-deferred"], "own_blocked": ["--no-color", "blocked"],
    "stats": ["stats", "--no-activity"], "status": ["sync", "--status"], "plan": ["sync", "--reconcile", "--dry-run"], "import": ["sync", "--import-only"],
    "import_rename": ["sync", "--import-only", "--rename-prefix"], "flush": ["sync", "--flush-only"], "update": ["update", "a-2", "--title", "New"], "update_gone": ["update", "a-3", "--title", "New"],
    "create": ["create", "New"], "comment": ["comments", "add", "a-2", "more"], "delete": ["delete", "a-2", "--force"]}
for _kind in _S98_UNREAD:
    for _name, _words in _S98_LOOKS.items():
        # An export of every line that fails leaves a file whose name changes from run to run (DISC-315)
        if (_kind, _name) != ("waiting_related", "flush"):
            case(f"keptrow_odd_{_kind}_{_name}", stored(f"odd_{_kind}", None), ["@bundle", *_words])
    for _name in ("list", "all", "count", "count_by", "lint", "tree_both", "show", "import", "update"):
        case(f"keptrow_odd_{_kind}_{_name}_later", stored(f"odd_{_kind}", _S98_LATER), ["@bundle", "--json", *_S98_LOOKS[_name]])
    case(f"keptrow_odd_{_kind}_plan_later", stored(f"odd_{_kind}", _S98_LATER), ["@bundle", *_S98_LOOKS["plan"]])

# S117.5: most queries leave out templates, and `ready` also what is pinned, passes or waits, so that their dates end nothing
for _kind in ("template", "flagged", "passing", "waiting", "many"):
    for _name in ("list", "all", "search", "count", "count_by", "count_label", "count_templates", "lint", "changelog", "graph_all", "own_ready", "own_ready_deferred", "own_blocked", "stats", "plan", "show"):
        _words = ["count", "--by", "label", "--include-closed", "--include-templates"] if _name == "count_templates" else _S98_LOOKS[_name]
        case(f"keptrow_odd_shown_{_kind}_{_name}", stored(f"odd_shown_{_kind}", None), ["@bundle", *_words])
    for _name, _words in {"scheduler": ["scheduler"], "orphans": ["orphans"], "epics": ["epic", "status"], "claims": ["coordination", "status"], "count_open": ["count", "--status", "open"]}.items():
        case(f"keptrow_odd_shown_{_kind}_{_name}", stored(f"odd_shown_{_kind}", None), ["@bundle", *_words])

# S117.5: `sync --reconcile` reads the last change of every row, and else only the issues whose lines it leaves alone
_S98_RECONCILES = {"reconcile": ["sync", "--reconcile"], "reconcile_json": ["sync", "--reconcile", "--json"]}
_S98_ALL_LATER = "".join(json.dumps(_row | {"updated_at": PAST}, separators=(",", ":")) + "\n" for _row in _S98_DATED)


# The JSON of one that succeeds names the folder and the file's time, so it is asked as JSON only where it ends with an error
_S98_FIRST_TWO = ("", "_later")
_S98_REFUSED = {
    "odd_dates_word": _S98_FIRST_TWO, "odd_dates_blob": ("", "_later", "_all_later"), "odd_dates_no_day": _S98_FIRST_TWO, "odd_dates_link_word": ("",), "odd_dates_comment_word": _S98_FIRST_TWO,
    "odd_dates_defer_word": _S98_FIRST_TWO, "odd_gone_word": ("", "_later", "_all_later"), "odd_gone_end": ("", "_later", "_all_later"), "odd_gone_related": ("", "_later", "_all_later"),
    "odd_waiting_word": _S98_FIRST_TWO, "odd_waiting_related": _S98_FIRST_TWO, "odd_waiting_all": ("", "_later", "_all_later")}
for _kind in ("odd_dates_word", "odd_dates_blob", "odd_dates_no_day", "odd_dates_link_word", "odd_dates_comment_word", "odd_dates_defer_word", *(f"odd_{_name}" for _name in _S98_UNREAD),
              "odd_alone_word", "odd_alone_related", "odd_passing_word", "odd_passing_related", "odd_passing_waiting", "odd_passing_due"):
    for _name, _words in _S98_RECONCILES.items():
        for _late, _file in (("", None), ("_later", _S98_LATER), ("_all_later", _S98_ALL_LATER)):
            if _name == "reconcile" or _late in _S98_REFUSED.get(_kind, ()):
                case(f"keptrow_{_kind}_{_name}{_late}", stored(_kind, _file), ["@bundle", *_words])
# and no export of all issues reads one that passes, but for the row of one that waits
for _kind in ("alone_word", "alone_related", "passing_word", "passing_related", "passing_waiting", "passing_due"):
    for _name, _words in {
            "flush": ["sync", "--flush-only"], "flush_force": ["sync", "--flush-only", "--force"], "purge": ["delete", "a-3", "--hard", "--force"], "update": ["update", "a-1", "--title", "New"],
            "update_own": ["update", "a-9", "--title", "New"], "comment_own": ["comments", "add", "a-9", "more"], "show_own": ["show", "a-9"], "create": ["create", "New"], "status": ["sync", "--status"]}.items():
        # An export of every line that fails leaves a file whose name changes from run to run (DISC-315)
        if not (_kind.startswith("alone") and _name in ("flush_force", "purge")):
            case(f"keptrow_odd_{_kind}_{_name}", stored(f"odd_{_kind}", None), ["@bundle", *_words])

# S118.10: a column with nothing in which `br` always writes something
for _kind in ("size", "texts"):
    for _name, _words in {
            "reconcile": ["sync", "--reconcile"], "reconcile_plan": ["sync", "--reconcile", "--dry-run"], "merge": ["sync", "--merge"], "merge_db": ["sync", "--merge", "--force-db"], "flush": ["sync", "--flush-only"],
            "flush_force": ["sync", "--flush-only", "--force"], "import": ["sync", "--import-only"], "import_force": ["sync", "--import-only", "--force"], "rebuild": ["sync", "--import-only", "--rebuild"],
            "list": ["list", "--json"], "show": ["show", "a-1", "--json"], "update": ["update", "a-1", "--title", "New", "--json"], "other": ["update", "a-2", "--title", "New", "--json"],
            "label": ["label", "add", "a-1", "x", "--json"], "close": ["close", "a-1", "--json"]}.items():
        case(f"keptrow_blank_{_kind}_{_name}", stored(f"blank_{_kind}", None), ["@bundle", *_words])
    for _name in ("reconcile", "import", "list"):
        case(f"keptrow_blank_{_kind}_{_name}_later", stored(f"blank_{_kind}", _S98_LATER), ["@bundle", *{**_S98_RECONCILES, "import": ["sync", "--import-only"], "list": ["list", "--json"]}[_name]])

# S118.11: `sync --reconcile` looks at the comments of a line only as it stores it, when they have the id that the line means
_S98_SAID = _S98_LINES[2]["comments"][0]
for _state, _line in {
        "renamed": {"id": "a-30"}, "renamed_both": {"id": "a-30", "comments": [_S98_SAID | {"issue_id": "a-30"}]}, "elsewhere": {"comments": [_S98_SAID | {"issue_id": "a-7"}]},
        "silent": {"comments": [_S98_SAID | {"text": " "}]}, "nobodys": {"comments": [_S98_SAID | {"author": ""}]}, "twice": {"comments": [_S98_SAID, _S98_SAID | {"text": "ho"}]}}.items():
    for _late, _more in (("", {}), ("_newer", {"updated_at": PAST})):
        for _name, _words in {**_S98_RECONCILES, "plan": ["sync", "--reconcile", "--dry-run"], "import": ["sync", "--import-only"]}.items():
            if _name != "reconcile_json" or _late and not _state.startswith("renamed"):
                case(f"keptrow_said_{_state}{_late}_{_name}", stored("rich", _s98_file(a_3={**_line, **_more})), ["@bundle", *_words])
# nor at the links of one that it leaves alone, and in the order in which it stores them: labels, links, comments
_S98_BOND = _S98_LINES[1]["dependencies"][0]
for _state, _line in {
        "elsewhere": {"dependencies": [_S98_BOND | {"issue_id": "a-7"}]}, "itself": {"dependencies": [_S98_BOND | {"depends_on_id": "a-2"}]}, "metadata": {"dependencies": [_S98_BOND | {"metadata": "{"}]},
        "no_metadata": {"dependencies": [_S98_BOND | {"metadata": ""}]}, "parent": {"dependencies": [_S98_BOND | {"depends_on_id": "external:x:y", "type": "parent-child"}]},
        "all": {"dependencies": [_S98_BOND | {"issue_id": "a-7"}], "comments": [_S98_SAID | {"issue_id": "a-7"}]}}.items():
    for _late, _more in (("", {}), ("_newer", {"updated_at": PAST})):
        for _name, _words in {**_S98_RECONCILES, "plan": ["sync", "--reconcile", "--dry-run"], "import": ["sync", "--import-only"], "merge": ["sync", "--merge"], "list": ["list", "--all"]}.items():
            if _name != "reconcile_json" or _late and _state != "no_metadata":
                case(f"keptrow_bond_{_state}{_late}_{_name}", stored("rich", _s98_file(a_2={**_line, **_more})), ["@bundle", *_words])
    # Without a database, and where it is made from the file, each line is stored
    for _name, _words in {"nodb_list": ["list", "--all", "--no-db"], "nodb_create": ["create", "New", "--no-db"], "nodb_import": ["sync", "--import-only", "--no-db"], "made_list": ["list", "--all"],
                          "made_import": ["sync", "--import-only"], "made_status": ["sync", "--status"]}.items():
        case(f"keptrow_bond_{_state}_{_name}", bundle(**{"issues.jsonl": _s98_file(a_2=_line)}), ["@bundle", *_words])
# and a plan says what is wrong with the file before it says what is wrong with a date
for _kind in ("word", "blob", "comment_word"):
    case(f"keptrow_odd_dates_{_kind}_plan_broken", stored(f"odd_dates_{_kind}", _S98_LATER.replace('"id":"a-3"', '"id":a-3')), ["@bundle", "sync", "--reconcile", "--dry-run"])

# S118.15: a command that begins with an import of a changed file reads only some of the dates, and those that a newer line replaces are gone.
# The issue with the date has a newer line, only the others have one, a line was added, or it has none any more
_S98_WHOSE = {"word": "a-1", "blob": "a-1", "no_day": "a-3", "link_word": "a-2", "comment_word": "a-1", "defer_word": "a-1"}
for _kind, _own in _S98_WHOSE.items():
    for _side, _rows in {
            "own": [_row | ({"updated_at": PAST} if _row["id"] == _own else {}) for _row in _S98_DATED],
            "other": [_row | ({} if _row["id"] == _own else {"updated_at": PAST}) for _row in _S98_DATED],
            "more": [*_S98_DATED, issue("a-9")], "less": [_row for _row in _S98_DATED if _row["id"] != _own]}.items():
        _file = "".join(json.dumps(_row, separators=(",", ":")) + "\n" for _row in _rows)
        for _name, _words in {
                "list": ["list"], "show": ["show", _own], "count": ["count"], "create": ["create", "New"], "update": ["update", "a-2", "--title", "New"], "comment": ["comments", "add", "a-1", "more"],
                "import": ["sync", "--import-only"], "import_rename": ["sync", "--import-only", "--rename-prefix"], "flush": ["sync", "--flush-only"]}.items():
            case(f"keptrow_taken_{_kind}_{_side}_{_name}", stored(f"odd_dates_{_kind}", _file), ["@bundle", "--json", *_words])
# and in the end the row to which a stored line's link leads, where no line replaces it: a-1 has none, and a-2, which it blocks, a newer one
for _kind in (_kind for _kind, _own in _S98_WHOSE.items() if _own == "a-1"):
    _file = "".join(json.dumps(_row | {"updated_at": PAST}, separators=(",", ":")) + "\n" for _row in _S98_DATED if _row["id"] != "a-1")
    for _name, _words in {
            "list": ["list"], "show": ["show", "a-2"], "create": ["create", "New"], "import": ["sync", "--import-only"], "import_rename": ["sync", "--import-only", "--rename-prefix"],
            "flush": ["sync", "--flush-only"]}.items():
        case(f"keptrow_taken_{_kind}_linked_{_name}", stored(f"odd_dates_{_kind}", _file), ["@bundle", "--json", *_words])
    # A reconcile looks for links that lead nowhere without reading an issue. With `--json` it names a folder of its own in each run
    case(f"keptrow_taken_{_kind}_linked_reconcile", stored(f"odd_dates_{_kind}", _file), ["@bundle", "sync", "--reconcile"])
# S118.5: the paths of the file are taken over, also beside a line whose links `br` would refuse and which it leaves alone
for _state, _link in {"elsewhere": {"issue_id": "a-7"}, "metadata": {"metadata": "{"}}.items():
    for _name, _words in {"update": ["update", "a-1", "--title", "New"], "create": ["create", "New"], "import": ["sync", "--import-only"], "label": ["label", "add", "a-3", "x"]}.items():
        _file = _s98_file(a_1={"source_repo_path": "/one"}, a_2={"dependencies": [_S98_BOND | _link], "source_repo_path": "/two"}, a_3={"source_repo_path": "/three"})
        case(f"keptrow_bond_{_state}_path_{_name}", stored("rich", _file), ["@bundle", *_words])

# `doctor migrate-schema heal` where `br` can't read the schema, and a rebuild beside a date that stays behind
for _kind in ("version_0_index_none", "version_0_index_open", "version_0_index_number", "version_0_schema_comment", "version_0_schema_table_gone"):
    case(f"keptrow_heal_{_kind}", stored(_kind, None), ["@bundle", "doctor", "migrate-schema", "heal"])
    case(f"keptrow_heal_{_kind}_json", stored(_kind, None), ["@bundle", "--json", "doctor", "migrate-schema", "heal"])
for _kind in ("word", "blob", "no_day", "link_word", "comment_word", "event_word", "defer_word"):
    case(f"keptrow_odd_dates_{_kind}_rebuild", stored(f"odd_dates_{_kind}", None), ["@bundle", *_S98_ANEW["rebuild"]])
    case(f"keptrow_odd_dates_{_kind}_import_force", stored(f"odd_dates_{_kind}", None), ["@bundle", *_S98_ANEW["import_force"]])

# S118.16: a row of an issue that isn't there, in each table of what belongs to issues: what an import says of it once it is stored, and what it leaves
_S98_LOST = BYTES[DATABASES["lost_gate"]["issues.jsonl"]].decode()
_S98_LOST_LATER = "".join(json.dumps(_row | ({"title": "Later", "updated_at": PAST} if _row["id"] == "a-2" else {}), separators=(",", ":")) + "\n" for _row in map(json.loads, _S98_LOST.splitlines()))
_S98_LOST_FEW = {"list": ["list"], "update": ["update", "a-2", "--priority", "1"], "import": ["sync", "--import-only"], "reconcile": ["sync", "--reconcile"]}
_S98_LOST_MORE = {
    "list_json": ["list", "--json"], "show": ["show", "a-1"], "ready": ["--no-color", "ready"], "count": ["count", "--json"], "stats": ["stats", "--json", "--no-activity"], "gates": ["gate", "status", "a-1"],
    "query": ["query", "list"], "log": ["audit", "log", "a-1"], "create": ["create", "New", "--json"], "comment": ["comments", "add", "a-1", "more"], "label": ["label", "add", "a-1", "x", "--json"],
    "close": ["close", "a-1"], "delete": ["delete", "a-2", "--force"], "link": ["dep", "remove", "a-2", "a-1"], "epics": ["epic", "close-eligible"], "import_json": ["sync", "--import-only", "--json"],
    "import_rename": ["sync", "--import-only", "--rename-prefix"], "import_force": ["sync", "--import-only", "--force"], "rebuild": ["sync", "--import-only", "--rebuild"], "merge": ["sync", "--merge"],
    "flush": ["sync", "--flush-only"], "status": ["sync", "--status"], "config_set": ["config", "set", "x=y"], "unimported": ["list", "--no-auto-import"], "no_db": ["list", "--no-db"]}
for _kind in ("links", "labels", "comments", "events", "marks", "hashes", "blocked", "children", "close", "history", "gate", "many"):
    for _name, _words in _S98_LOST_FEW.items():
        case(f"keptrow_lost_{_kind}_{_name}", stored(f"lost_{_kind}", None), ["@bundle", *_words])
        case(f"keptrow_lost_{_kind}_later_{_name}", stored(f"lost_{_kind}", _S98_LOST_LATER), ["@bundle", *_words])
    if _kind in ("close", "history", "gate", "many"):
        for _name, _words in _S98_LOST_MORE.items():
            case(f"keptrow_lost_{_kind}_later_{_name}", stored(f"lost_{_kind}", _S98_LOST_LATER), ["@bundle", *_words])
# S118.17: the mark of a change of an issue that isn't there, which an export of all issues leaves, and one of the changed issues takes away
_S98_MARKED = {"no_file": bundle(**{_path: _data for _path, _data in DATABASES["lost_marks"].items() if _path != "issues.jsonl"}), "own": stored("lost_marks", None), "later": stored("lost_marks", _S98_LOST_LATER)}
for _name, _words in {"update": ["update", "a-1", "--priority", "1"], "delete_hard": ["delete", "a-2", "--hard", "--force"], "unexported": ["label", "add", "a-1", "x", "--no-auto-flush"], "flush": ["sync", "--flush-only"],
                      "flush_json": ["sync", "--flush-only", "--json"], "flush_force": ["sync", "--flush-only", "--force"], "flush_manifest": ["sync", "--flush-only", "--manifest", "--json"]}.items():
    for _beside, _files in _S98_MARKED.items():
        case(f"keptrow_marked_{_beside}_{_name}", _files, ["@bundle", *_words])
# S118.18: a date that `br` can't read: a merge and an export say it, the export also where it would refuse the file. An import with
# `--skip-invalid-records` can't be a case, nor can an export that ends at a link: `br` leaves a file there that has the number of its process in
# its name
for _kind in ("odd_dates_word", "odd_dates_comment_word", "odd_waiting_word", "odd_waiting_related", "odd_waiting_all", "odd_passing_waiting", "odd_gone_end"):
    for _name, _words in {"merge": ["sync", "--merge"], "flush": ["sync", "--flush-only"]}.items():
        if (_kind, _name) != ("odd_waiting_related", "flush"):
            case(f"keptrow_undated_{_kind[4:]}_{_name}", stored(_kind, None), ["@bundle", *_words])
        case(f"keptrow_undated_{_kind[4:]}_new_{_name}", stored(_kind, BYTES[DATABASES[_kind]["issues.jsonl"]].decode() + jsonl(issue("b-7"))), ["@bundle", *_words])

# S118.19: a newer line, or one more, whose link leads to an issue that the database alone has and no export writes, to none, or to another project
_S98_TO = {"passing": "a-9", "passing_closed": "a-8", "wisp": "a-wisp-1", "gone": "a-404", "outside": "external:p:x", "capital": "External:p:x"}
_S98_AFTER_LINK = {
    "list": ["list", "--json"], "import": ["sync", "--import-only", "--json"], "reconcile": ["sync", "--reconcile"], "other": ["update", "a-1", "--title", "New", "--json"],
    "own": ["label", "add", "a-2", "x", "--json"], "blocked": ["--json", "blocked"], "show": ["show", "a-2", "--json"]}
for _to, _target in _S98_TO.items():
    for _type in ("blocks", "related", "parent-child"):
        _file = jsonl(issue("a-1", title="A-1"), issue("a-2", title="A-2", updated_at=PAST, dependencies=[dep("a-2", _target, _type)]))
        for _name, _words in _S98_AFTER_LINK.items():
            case(f"keptrow_toward_{_to}_{_type.replace('-', '_')}_{_name}", stored("passers", _file), ["@bundle", *_words])
    _file = jsonl(issue("a-1", title="A-1"), issue("a-2", title="A-2"), issue("a-3", title="A-3", dependencies=[dep("a-3", _target)]))
    for _name, _words in {"list": ["list", "--json"], "import": ["sync", "--import-only", "--json"], "reconcile": ["sync", "--reconcile"], "import_force": ["sync", "--import-only", "--force"]}.items():
        case(f"keptrow_toward_{_to}_new_{_name}", stored("passers", _file), ["@bundle", *_words])
    for _name, _words in {"add": ["dep", "add", "a-2", _target], "add_json": ["dep", "add", "a-2", _target, "--json"], "remove": ["dep", "remove", "a-2", _target]}.items():
        case(f"keptrow_toward_{_to}_{_name}", stored("passers", None), ["@bundle", *_words])
# S118.20: what waits for other projects, read from rows where a change isn't exported yet, and where nothing waits
for _name, _words in {
        "blocked": ["blocked", "--json"], "blocked_text": ["--no-color", "blocked"], "ready": ["--no-color", "--json", "ready"], "list": ["list", "--json"], "show": ["show", "a-2", "--json"], "deps": ["dep", "list", "a-2", "--json"],
        "close": ["close", "a-2"], "start": ["update", "a-2", "--status", "in_progress"], "flush": ["sync", "--flush-only", "--json"], "other": ["update", "a-1", "--priority", "1", "--json"]}.items():
    case(f"keptrow_outside_{_name}", stored("outside", None), ["@bundle", "--no-color", *_words] if _words[0] == "blocked" else ["@bundle", *_words])
# and the order of the blockers that a refusal names, where one id begins as another does
_S98_MANY = ("a-1.1", "a-1.10", "a-1.2", "a-1", "a-1-b")
_file = jsonl(*(issue(_id) for _id in _S98_MANY), issue("a-9", dependencies=[dep("a-9", _id) for _id in _S98_MANY]),
              issue("a-8", dependencies=[dep("a-8", "a-1.1", "waits-for"), dep("a-8", "a-1.10", "conditional-blocks"), dep("a-8", "a-1.1", "related")]))
for _name, _words in {
        "start": ["update", "a-9", "--status", "in_progress"], "claim": ["update", "a-9", "--claim"], "close": ["close", "a-9"], "start_eight": ["update", "a-8", "--status", "in_progress"], "close_eight": ["close", "a-8"],
        "both": ["update", "a-9", "a-8", "--status", "in_progress"]}.items():
    for _form, _more in (("", []), ("_json", ["--json"]), ("_no_db", ["--no-db"])):
        case(f"keptrow_many_{_name}{_form}", bundle(**{"issues.jsonl": _file}), ["@bundle", *_words, *_more])
for _form, _more in (("", []), ("_json", ["--json"])):
    case(f"keptrow_many_blocked{_form}", bundle(**{"issues.jsonl": _file}), ["@bundle", "--no-color", "blocked", *_more])
# S118.21: a command of several steps that is refused at a later one: what it stored before stays. a-3 is deleted
for _name, _words in {
        "remove": ["label", "remove", "a-1", "a-3", "l"], "remove_last": ["label", "remove", "a-3", "a-1", "l"], "remove_two": ["label", "remove", "a-1", "a-2", "a-3", "l"], "add": ["label", "add", "a-1", "a-3", "y"],
        "add_two": ["label", "add", "a-1", "a-2", "a-3", "y"]}.items():
    for _form, _more in (("", []), ("_json", ["--json"]), ("_unflushed", ["--no-auto-flush"]), ("_no_db", ["--no-db"])):
        case(f"keptrow_partly_{_name}{_form}", stored("outside", None), ["@bundle", *_words, *_more])
# and one that is refused has made the database that wasn't there; a title is an event also where it is the same, at the same moment
for _form, _more in (("", []), ("_json", ["--json"]), ("_unimported", ["--no-auto-import"])):
    case(f"keptrow_unmade_query_delete{_form}", bundle(**{"issues.jsonl": ONE}), ["@bundle", "query", "delete", "nope", *_more])
for _form, _more in (("", []), ("_json", ["--json"]), ("_unflushed", ["--no-auto-flush"])):
    case(f"keptrow_same_title{_form}", bundle(**{"issues.jsonl": jsonl(issue("a-1", updated_at="2026-09-21T14:13:20Z"))}), ["@bundle", "update", "a-1", "--title", "A-1", *_more])
# S118.22: `br`'s own table of who waits says something else than the links. `--no-color` is first, or the oracle asks `br` without its database
for _kind in ("none", "done", "more", "other", "odd"):
    for _name, _words in {
            "ready": ["ready"], "ready_one": ["ready", "--limit", "1"], "ready_json": ["ready", "--json"], "ready_priority": ["ready", "--priority", "2", "--json"],
            "blocked": ["blocked"], "blocked_detailed": ["blocked", "--detailed"], "blocked_json": ["blocked", "--json"], "blocked_priority": ["blocked", "--priority", "1", "--json"],
            "stats": ["stats", "--no-activity"], "stats_json": ["stats", "--no-activity", "--json"], "scheduler": ["scheduler"], "scheduler_json": ["scheduler", "--json"],
            "claims": ["coordination", "status"], "claims_json": ["coordination", "status", "--json"],
            "close": ["close", "a-2"], "start": ["update", "a-2", "--status", "in_progress"], "claim": ["update", "a-5", "--claim"], "other": ["update", "a-1", "--priority", "1", "--json"]}.items():
        case(f"keptrow_waits_{_kind}_{_name}", stored(f"waits_{_kind}", None), ["@bundle", "--no-color", *_words])
# S118.23: b-1 says the same as the database's a-1, and c-1 and c-2 the same as its a-2, so the import takes each pair for one issue. A line
# that names both of a pair has the same link twice by then
_S98_SAME = [issue("a-1", title="A-1"), issue("a-2", title="A-2"), issue("b-1", title="A-1")]
_S98_BOTH = [dep("a-3", "a-1", created_at="2026-01-05T00:00:00Z"), dep("a-3", "b-1", created_at="2026-01-04T00:00:00Z")]
_S98_ONE_OF = {"id": "c-1", "title": "A-2", "updated_at": PAST, "dependencies": [dep("c-1", "a-1"), dep("c-1", "b-1")]}
_S98_JOINED = {
    "new": [issue("a-3", dependencies=_S98_BOTH)], "parents": [issue("a-3", dependencies=[dep("a-3", "a-1", "parent-child"), dep("a-3", "b-1", "parent-child")])],
    "kinds": [issue("a-3", dependencies=[dep("a-3", "a-1", "related"), dep("a-3", "b-1")])], "doubled": [issue("a-3", dependencies=[dep("a-3", "b-1"), dep("a-3", "b-1", created_at=PAST)])],
    "old": [issue("c-1", title="A-2", dependencies=[dep("c-1", "a-1"), dep("c-1", "b-1")])], "newer": [issue("c-1", **{k: v for k, v in _S98_ONE_OF.items() if k != "id"})],
    "last": [issue("c-2", title="A-2", updated_at=PAST), issue("c-1", **{k: v for k, v in _S98_ONE_OF.items() if k != "id"})],
    "first": [issue("c-1", **{k: v for k, v in _S98_ONE_OF.items() if k != "id"}), issue("c-2", title="A-2", updated_at=PAST)],
    "itself": [issue("c-1", title="A-2", updated_at=PAST, dependencies=[dep("c-1", "a-2")])], "two": [issue("a-4", dependencies=[dep("a-4", "a-1")]), issue("a-3", dependencies=_S98_BOTH)]}
for _state, _lines in _S98_JOINED.items():
    for _name, _words in {
            "list": ["list", "--json"], "deps": ["dep", "list", "a-3" if _state in ("new", "parents", "kinds", "doubled", "two") else "a-2", "--json"], "other": ["update", "a-1", "--title", "New", "--json"],
            "create": ["create", "New"], "import": ["sync", "--import-only", "--json"], "import_force": ["sync", "--import-only", "--force"], "reconcile": ["sync", "--reconcile"], "merge": ["sync", "--merge"],
            "status": ["sync", "--status", "--json"]}.items():
        case(f"keptrow_joined_{_state}_{_name}", stored("passers", jsonl(*_S98_SAME, *_lines)), ["@bundle", *_words])
