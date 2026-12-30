# S117: slice 97-odd-dates: dates that stand in `br`'s database in another form than `br` writes: numbers since 1970 of every size, REALs,
# nothing at all, offsets, `Z`, and SQLite's own form. `br` reads them all. The port refused every command beside one of them (or, beside a
# few, wrote them anew), and no case showed it: each database here was made by `br` itself.

_S97_READS = {
    "list": ["list"], "all": ["list", "--all"], "show": ["show", "a-1"], "show_more": ["show", "a-2", "a-3"], "ready": ["ready"], "blocked": ["blocked"],
    "search": ["search", "A"], "count": ["count", "--by", "status"], "stats": ["stats", "--no-activity"], "stale": ["stale", "--days", "1"],
    "comments": ["comments", "list", "a-1"], "deps": ["dep", "list", "a-2"], "tree": ["dep", "tree", "a-2"], "log": ["audit", "log", "a-1"],
    "changelog": ["changelog"], "status": ["sync", "--status"], "overdue": ["list", "--overdue"], "defer": ["list", "--deferred"]}
_S97_WRITES = {
    "update": ["update", "a-1", "--title", "New"], "other": ["update", "a-3", "--title", "New"], "due": ["update", "a-1", "--due", "2026-12-01"],
    "comment": ["comments", "add", "a-1", "more"], "label": ["label", "add", "a-2", "x"], "close": ["close", "a-1", "--reason", "done"],
    "reopen": ["reopen", "a-3"], "create": ["create", "New"], "link": ["dep", "add", "a-3", "a-1"], "unlink": ["dep", "remove", "a-2", "a-1"],
    "delete": ["delete", "a-1", "--force"], "undefer": ["undefer", "a-1"], "flush": ["sync", "--flush-only", "--force"]}
_S97_READ = ("seconds", "millis", "micros", "nanos", "real", "offset", "zulu", "sqlite", "empty", "early")

# S117.1, S117.2: each form that `br` can read, in every column at once
for _form in _S97_READ:
    for _name, _words in _S97_READS.items():
        case(f"olddate_{_form}_{_name}", stored(f"odd_dates_{_form}", None), ["@bundle", "--json", *_words])
    for _name in ("list", "show", "comments", "log", "tree"):
        case(f"olddate_{_form}_{_name}_text", stored(f"odd_dates_{_form}", None), ["@bundle", "--no-color", *_S97_READS[_name]])
    # S117.3: a write leaves each date that it doesn't change as it stands
    for _name, _words in _S97_WRITES.items():
        case(f"olddate_{_form}_{_name}", stored(f"odd_dates_{_form}", None), ["@bundle", "--json", *_words])

# S117.4: the file is newer: the import writes the issues that it takes anew, and leaves the others
_S97_LINES = [json.loads(_line) for _line in BYTES[DATABASES["odd_dates_seconds"]["issues.jsonl"]].decode().splitlines()]


def _s97_later(number):
    """The file with a later change of the issue at NUMBER."""
    return "".join(json.dumps(row | ({"title": "Later", "updated_at": PAST} if at == number else {}), separators=(",", ":")) + "\n"
                   for at, row in enumerate(_S97_LINES))


for _form in _S97_READ:
    for _at in (0, 1):
        _files = stored(f"odd_dates_{_form}", _s97_later(_at))
        case(f"olddate_{_form}_later_{_at}", _files, ["@bundle", "--json", "list", "--all"])
        case(f"olddate_{_form}_later_{_at}_update", _files, ["@bundle", "--json", "update", "a-3", "--title", "New"])
        case(f"olddate_{_form}_later_{_at}_declined", _files, ["@bundle", "--no-auto-import", "--json", "list", "--all"])
    _files = bundle(**{_path: _data for _path, _data in DATABASES[f"odd_dates_{_form}"].items() if _path != "issues.jsonl"})
    case(f"olddate_{_form}_no_file", _files, ["@bundle", "--json", "list", "--all"])

# S117.5: a date that `br` can't read ends each command that reads it, and no other one. So each command stands beside each such date
_S97_MORE = {
    "closed": ["list", "--status", "closed"], "whose": ["list", "--assignee", "x"], "level": ["list", "--all", "--priority", "1"], "part": ["show", "3"],
    "ready_whose": ["ready", "--assignee", "x"], "counted": ["count"], "cycles": ["dep", "cycles"], "labels": ["label", "list-all"],
    "labels_of": ["label", "list", "a-1"], "summary": ["audit", "summary"], "log_other": ["audit", "log", "a-2"], "epics": ["epic", "status"], "lint": ["lint"],
    "graph": ["graph", "--all"], "graph_one": ["graph", "a-1"], "tree_one": ["dep", "tree", "a-1"], "scheduler": ["scheduler"],
    "coordination": ["coordination", "status"], "show_other": ["show", "a-2"], "comments_other": ["comments", "list", "a-2"],
    "flush_only": ["sync", "--flush-only"], "import_only": ["sync", "--import-only"], "import_force": ["sync", "--import-only", "--force"],
    "update_other": ["update", "a-2", "--title", "New"], "comment_other": ["comments", "add", "a-2", "more"], "close_other": ["close", "a-2", "--force"],
    "close_held": ["close", "a-2"], "child": ["create", "New", "--parent", "a-2"], "needing": ["create", "New", "--deps", "a-1"], "q": ["q", "New"],
    "rename": ["label", "rename", "l", "k"], "purge": ["delete", "a-2", "--hard", "--force"], "gone": ["delete", "a-2", "--force"],
    "hint": ["close", "a-1", "--suggest-next"], "eligible": ["epic", "close-eligible"]}
_S97_EACH = {**_S97_READS, **{_name: _words for _name, _words in _S97_WRITES.items() if _name != "flush"}, **_S97_MORE}
for _form in ("word", "blob", "no_day", "link_word", "comment_word", "event_word", "defer_word"):
    for _name, _words in _S97_EACH.items():
        # An export of every line that fails leaves a file of `br`'s own, `issues.jsonl.PID.tmp`, whose name changes from run to run
        # (NOTES.md). Without a-2 the link is gone, and an event isn't exported
        if _name != "purge" or _form in ("link_word", "event_word"):
            case(f"olddate_{_form}_{_name}", stored(f"odd_dates_{_form}", None), ["@bundle", "--json", *_words])
    for _name in ("list", "all", "show", "ready", "search", "count", "stats", "stale", "deps", "update", "update_other", "changelog", "log"):
        case(f"olddate_{_form}_{_name}_text", stored(f"odd_dates_{_form}", None), ["@bundle", "--no-color", *_S97_EACH[_name]])
case("olddate_event_word_flush", stored("odd_dates_event_word", None), ["@bundle", "--json", *_S97_WRITES["flush"]])
case("olddate_event_word_flush_text", stored("odd_dates_event_word", None), ["@bundle", *_S97_WRITES["flush"]])

# S117.8: what is ready by a day that only SQLite can read
for _form in ("defer_day", "defer_days"):
    for _name in ("ready", "scheduler", "coordination", "ready_whose", "list", "defer", "undefer"):
        case(f"olddate_{_form}_{_name}", stored(f"odd_dates_{_form}", None), ["@bundle", "--json", *_S97_EACH[_name]])
    case(f"olddate_{_form}_ready_text", stored(f"odd_dates_{_form}", None), ["@bundle", "--no-color", "ready"])
