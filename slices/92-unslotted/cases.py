# S112: slice 92-unslotted: rows of `comments` and `events` that leave out their own number, so that each value stands one place before
# its column (the database `unslotted`). Trackers that older versions of `br` wrote hold such rows. Before this slice the port took the
# author for the issue, and lost the comments.


def _s92(name, *args, before=(), **more):
    case("unslotted_" + name, stored("unslotted", None, **more), ["@bundle", *before, *args])


for _name, _words in (("comments", ["comments", "list", "a-1"]), ("show", ["show", "a-1"]), ("audit_log", ["audit", "log", "a-1"]),
                      ("list", ["list"]), ("audit_summary", ["audit", "summary"]), ("count", ["count"]), ("search", ["search", "ho"])):
    _s92(_name, *_words, "--json")
    _s92(_name + "_text", *_words)
# A write reads all the rows and writes them again: the file afterwards has both comments, and so has a new one its number
_s92("comments_add", "comments", "add", "a-1", "third", "--json")
_s92("update", "update", "a-1", "--title", "New", "--json")
_s92("close", "close", "a-1", "--reason", "Finished", "--json")
_s92("flush_force", "sync", "--flush-only", "--force", "--json")
_s92("status", "sync", "--status", "--json")
_s92("merge", "sync", "--merge", "--json")
_s92("rebuild", "sync", "--import-only", "--rebuild", "--json")
_s92("delete", "delete", "a-1", "--force", "--json")
_s92("create", "create", "New one", "--id", "a-2", "--json")  # there is no --id: only the error of that, and nothing of the rows
_s92("create_new", "create", "New one", "--json")
