"""Random trackers for compare_random.py: good ones with many links, and ones with a thing or two wrong.

With WRITES=1 in the environment the commands are those that write, and with WRITES=link, or another name of WRITERS, that one alone.
Then both programs run in legacy/oracle.py, which prints the files after the command, and compare_random.py needs --state-after 1e.
"""
import json
import os

STATUSES = ["open"] * 8 + ["in_progress", "blocked", "deferred", "closed", "closed", "tombstone", "pinned", "review",
            "Open", "DONE", "inprogress", "", "x" * 50, "x" * 51, "a:b", "a b"]
KINDS = ["blocks"] * 6 + ["parent-child"] * 5 + ["conditional-blocks", "waits-for", "related", "discovered-from",
         "Blocks", "PARENT_CHILD", "waits_for", "", "caused-by"]
TYPES = ["task"] * 5 + ["epic"] * 3 + ["bug", "feature", "Epic", "", "docs", "x" * 51]
TEXTS = ["", "a", "two words", 'q"b\\s/', "line\nline\ttab", "\x01\x1f\x7f", "\u00e9", "\U0001f600", "\u2028", "  ", "\u00a0",
         "x" * 201, "</script>", "a\u0301"]
LABELS = ["a", "B", "b", "a-b", "a:b", "z_9", "a", "ab", "", "a b", "x" * 50, "x" * 51]
DATES = ["2026-01-0%dT03:04:05Z", "2026-01-0%dT03:04:05.120Z", "2026-01-0%dT23:04:05.123456789+05:30",
         "2026-01-0%dT00:04:05.000001-14:00", "2026-01-0%dT03:04:05+00:00", "2026-02-2%dT03:04:05Z",
         "2025-02-2%dT03:04:05Z", "2026-01-0%d 03:04:05z", "2026-01-0%dT03:04:60Z", "2026-01-0%dT24:00:00Z", "2026-01-0%d"]
# The clock of the goldens is 2026-09-21T14:13:20Z.
SOON = ["2026-09-21T14:13:20Z", "2026-09-21T14:13:20.5Z", "2026-09-21T14:13:21Z", "2099-01-01T00:00:00Z"]


TASKS = ["- [ ] a", "* [x] b ", "  + [X]c", "- [-] d", "-[ ]", "- [\u00a0] e\u2003", "```", "~~~ x", "````", "``` a`b", "text", "",
         "\t- [\t] f\r", "```\r", "- [x", "-", "\u3000- [ ] \u00e9"]


def date(rng, odd):
    return (DATES if odd else DATES[:6])[min(int(rng.expovariate(0.6)), len(DATES) - 1 if odd else 5)] % rng.randint(1, 9)


def dependency(rng, odd, name, names):
    one = {"issue_id": name, "depends_on_id": rng.choice(names + ["gone-1"]), "type": rng.choice(KINDS), "created_at": date(rng, odd)}
    return one | rng.choice([{}, {}, {"metadata": rng.choice(["", "{}", "[1,2.5]", " "] + ["nope"] * odd)},
                             {"thread_id": "x", "more": [1, {"a": []}]}])


def issue(rng, odd, name, names):
    """`odd` allows what `br` refuses."""
    texts = TEXTS if odd else TEXTS[1:8]  # U+2028 is white space, and so no title
    it = {"id": name, "title": rng.choice(["T", "T", "T", rng.choice(texts)]), "created_at": date(rng, odd), "updated_at": date(rng, odd)}
    if rng.random() < 0.8:
        it["status"] = rng.choice(STATUSES if odd and rng.random() < 0.05 else STATUSES[:17])
    if rng.random() < 0.8:
        it["priority"] = rng.choice([0, 1, 1, 2, 2, 2, 3, 4] + ([5, -1, 2.0] if odd and rng.random() < 0.03 else []))
    if rng.random() < 0.6:
        it["issue_type"] = rng.choice(TYPES if odd and rng.random() < 0.03 else TYPES[:11])
    for key in ("description", "notes", "assignee", "owner", "created_by", "acceptance_criteria", "prerequisites",
                "design", "close_reason", "agent_context"):
        if rng.random() < 0.12:
            it[key] = rng.choice(texts)
    if rng.random() < 0.15:
        it["acceptance_criteria"] = "\n".join(rng.choice(TASKS) for _ in range(rng.randint(1, 8)))
    if rng.random() < 0.1:
        it["external_ref"] = rng.choice(texts) if odd else name + "-x"
    for key in ("defer_until", "due_at") + ("closed_at",) * odd:
        if rng.random() < 0.12:
            it[key] = rng.choice([date(rng, odd)] + SOON)
    if not odd and it.get("status", "").lower() in ("closed", "done", "tombstone"):
        it["closed_at"] = "2026-03-01T00:00:00Z"
    for key in ("pinned", "is_template", "ephemeral"):
        if rng.random() < 0.04:
            it[key] = rng.random() < 0.7
    if rng.random() < 0.15:
        it["estimated_minutes"] = rng.choice([0, 5, 525960, None] + [525961] * odd)
    if rng.random() < 0.3:
        it["labels"] = [rng.choice(LABELS if odd and rng.random() < 0.02 else LABELS[:8]) for _ in range(rng.randint(0, 4))]
    if rng.random() < 0.6:
        it["dependencies"] = [dependency(rng, odd, name, names) for _ in range(rng.randint(1, 4))]
        if not odd or rng.random() < 0.97:
            it["dependencies"] = [one for one in it["dependencies"] if one["depends_on_id"] != name]
    if rng.random() < 0.1:
        low = rng.choice([0, 0, 0, rng.randint(-2, 9)])
        it["comments"] = [{"id": rng.randint(1, 3) if odd else low + i, "issue_id": name, "author": "a", "text": rng.choice(["x", "y", " z"]),
                           "created_at": date(rng, odd)} for i in range(1, rng.randint(2, 5))]
    if rng.random() < 0.1:
        it["whatever"] = {"deep": [[], {}, {"a": [None, True, -1.5e3]}]}
    if os.environ.get("WRITES") and rng.random() < 0.15:  # no read prints these, and cases.py has goldens by the numbers drawn so far
        it["bypassed_policy"] = rng.random() < 0.8
        for key, values in (("bypass_reason", [None, *texts]), ("policy_gates_fired", [None, [], [""], ["g"], ["z", "a", "z"]])):
            if rng.random() < 0.6:
                it[key] = rng.choice(values)
    if os.environ.get("WRITES"):  # each of them alone, too: `br` drops the other two only beside the first
        for key, value in (("deleted_at", date(rng, False)), ("deleted_by", "d"), ("delete_reason", "r"), ("close_reason", "c"), ("closed_by_session", "s")):
            if rng.random() < 0.05:
                it[key] = value
    return it


def some_of(rng, rows, left_out):
    """The ids of one of these issues, or of a few, mostly of those that aren't in one of these states."""
    living = [row["id"] for row in rows if row.get("status", "").lower() not in left_out and not row.get("ephemeral")]
    return rng.sample(living or [row["id"] for row in rows], min(len(living) or 1, rng.choice([1, 1, 1, 2, 3])))


def change(rng, rows):
    """The words of an `update` of one of these issues, or of a few, that `br` mostly takes."""
    ids = some_of(rng, rows, ("tombstone",))
    people, words = ["", "bob", "ann", " bob", "\u00e9"], []
    for option, values, chance in (("--title", ["new", "two words", "\u00e9", "x" * 201, "\x01\x7f"], 0.2), ("--description", TEXTS[:9], 0.2),
                                   ("--design", TEXTS[:9], 0.1), ("--acceptance-criteria", TASKS, 0.1), ("--prerequisites", TEXTS[:9], 0.1),
                                   ("--assignee", people, 0.25), ("--owner", people, 0.15), ("--priority", ["0", "1", "P2", "+3", "4"], 0.3)):
        if rng.random() < chance:
            words += [option, rng.choice(values)]
    kind = rng.random()
    if kind < 0.5:
        words += ["--status", rng.choice(["open", "in_progress", "In_Progress", "inprogress", "blocked", "deferred", "review", "Done"])]
    elif kind < 0.7:
        words += ["--claim", "--actor", rng.choice(["bob", "ann", " \u00e9"])]
    if kind < 0.7 and rng.random() < 0.3:
        words += ["--transition-comment", rng.choice(["why", " two\nlines ", "\u00e9"])]
    if rng.random() < 0.4:
        words += [word for _ in range(rng.choice([1, 1, 2])) for word in ("--append-notes", rng.choice(["a", "two words", "- x\n", "\u00e9"]))]
    elif rng.random() < 0.2:
        words += ["--notes", rng.choice(TEXTS[:9])]
    if len(ids) == 1 and rng.random() < 0.15:
        words += ["--if-unchanged", next(row["updated_at"] for row in rows if row["id"] == ids[0])]
    flags = ["--force"] * (rng.random() < 0.6) + ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.25)
    return [*ids, *words, *flags]


def marking(rng, rows):
    """The words of an `update` of labels, of a checklist, or of both, on issues that mostly have some."""
    living = [row for row in rows if row.get("status", "").lower() != "tombstone" and not row.get("ephemeral")] or rows
    holders = [row for row in living if "[" in row.get("acceptance_criteria", "")]
    ticks, words = holders and rng.random() < 0.6, []
    ids = [rng.choice(holders)["id"]] if ticks else some_of(rng, rows, ("tombstone",))
    if ticks:
        which = ["1", "1", "2", "1,2", " 2 ,\t3", "3,1,1", "a", "B", "c", "d", "0", "9", "", "\u00e9", "[ ]"]
        for option, values, chance in (("--check-acceptance", which, 0.6), ("--uncheck-acceptance", which, 0.4),
                                       ("--add-acceptance", ["new", " two words ", "- [ ] x", "\u00e9", "\x01", "", "a\nb"], 0.3)):
            while rng.random() < chance:
                words += [option, rng.choice(values if rng.random() < 0.3 else values[:5])]
                chance /= 3
    if not words or rng.random() < 0.3:
        there = [label for row in rows for label in row.get("labels") or []] or ["a"]
        for option, chance in ((rng.choice(["--add-label", "--add-label", "--set-labels", "--labels"]), 0.7), ("--remove-label", 0.5), ("--add-label", 0.2)):
            while rng.random() < chance:
                words += [option, rng.choice(LABELS[:8] + there + ["b,a", " a , B,", "a,a"] + ["", " ", "a b", "x" * 51, "\u00e9"] * (rng.random() < 0.2))]
                chance /= 3
    if rng.random() < 0.2:
        words += rng.choice([["--status", "in_progress"], ["--title", "new"], ["--priority", "1"], ["--append-notes", "a"]])
    return [*ids, *words, *["--force"] * (rng.random() < 0.3), *["--json"] * (rng.random() < 0.6), *["--no-db"] * (rng.random() < 0.3)]


def closing(rng, rows):
    """The words of a `close` of one of these issues, or of a few."""
    ids = some_of(rng, rows, ("tombstone", "closed", "done") if rng.random() < 0.95 else ())
    words = [word for option, values, chance in (("--reason", ["why", *TEXTS[:9]], 0.5), ("--session", ["s", "", "\u00e9"], 0.15),
                                                 ("--transition-comment", ["why", " two\nlines ", "\u00e9"], 0.2))
             if rng.random() < chance for word in (option, rng.choice(values))]
    flags = ["--force"] * (rng.random() < 0.5) + ["--suggest-next"] * (rng.random() < (0.4 if len(ids) == 1 else 0.03))
    flags += ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.25)
    return [*ids, *words, *flags]


def creation(rng, rows):
    """The words of a `create` beside these issues, that `br` mostly takes."""
    names = some_of(rng, rows, ("tombstone",) if rng.random() < 0.95 else ())
    title, words = rng.choice(["New", "two words", "\u00e9", "x" * 200, "\x01\x7f", " a", *["  ", "x" * 501] * (rng.random() < 0.05)]), []
    for option, values, chance in (
            ("--type", ["bug", "feature", "Epic", "docs", "own", ""], 0.4), ("--status", ["open", "in_progress", "Closed", "done", "deferred", "review"], 0.3),
            ("--priority", ["0", "1", "P2", "+3", "4"], 0.4), ("--description", TEXTS[:12], 0.3), ("--acceptance-criteria", TASKS, 0.15),
            ("--prerequisites", TEXTS[:9], 0.1), ("--assignee", ["", "bob", " bob", "\u00e9"], 0.2), ("--owner", ["", "bob", " bob", "\u00e9"], 0.1),
            ("--labels", ["a", "b,a", "B,b,B", "a, b", "a:b", "z_9,", "", "a b"], 0.3), ("--slug", ["thing", "My Thing!", "a--b", "", "\u00e9t\u00e9", "w" * 60, "7"], 0.2),
            ("--external-ref", ["gh-1", " x ", "\u00e9", rows[0]["id"] + "-x"], 0.1), ("--estimate", ["0", "5", "525960"], 0.1),
            ("--actor", ["bob", " \u00e9", ""], 0.1)):
        if rng.random() < chance:
            words += [option, rng.choice(values)]
    if rng.random() < 0.35:
        words += ["--parent", names[0].upper() if rng.random() < 0.1 else names[0]]
    for name in (names[1:] if "--parent" in words and rng.random() < 0.9 else names) if rng.random() < 0.7 else []:
        words += ["--deps", rng.choice(["", "", "", "blocks:", "Blocks:", "blocked-by:", "related:", "parent-child:", "discovered-from:", "waits-for:", "own:"]) + name]
    words += ["--deps", "a-999"] * (rng.random() < 0.03)
    flags = ["--silent"] * (rng.random() < 0.15) + ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.35)
    return [*rng.choice([[title], [title], ["--title", title]]), *words, *flags]


def linking(rng, rows):
    """The words of a `dep add` between two of these issues. A third of them ask for the way back over a link that is there, which makes a ring."""
    living = [row["id"] for row in rows if row.get("status", "").lower() != "tombstone" and not row.get("ephemeral")] or [rows[0]["id"]]
    links = [(row["id"], link) for row in rows for link in row.get("dependencies") or [] if row["id"] in living and link["depends_on_id"] in living]
    one, other = rng.choice(living), rng.choice(living)
    kinds, asked = ["", "", "blocks", "Blocks", "parent-child", "parent-child", "related", "waits-for", "conditional-blocks", "discovered-from"], rng.random()
    if links and asked < 0.6:
        holder, link = rng.choice(links)
        one, other = (link["depends_on_id"], holder) if asked < 0.35 else (holder, link["depends_on_id"])
        kinds += [link["type"]] * 8
    words = [word for option, value, chance in (("--type", rng.choice(kinds + ["own"] * (rng.random() < 0.1)), 0.7),
                                                ("--metadata", rng.choice(["{}", '{"a":1}', " ", "", "[1,true]", "nope"]), 0.15),
                                                ("--actor", rng.choice(["bob", " \u00e9", ""]), 0.1)) if value or option != "--type"
             if rng.random() < chance for word in (option, value)]
    flags = ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.35)
    return [one.upper() if rng.random() < 0.05 else one, other, *words, *flags]


def unlinking(rng, rows):
    """The words of a `dep remove`, mostly of a link that is there."""
    links = [(row["id"], link["depends_on_id"], link["type"]) for row in rows for link in row.get("dependencies") or []]
    one, other, kind = rng.choice(links) if links and rng.random() < 0.85 else (rng.choice(rows)["id"], rng.choice(rows)["id"], "blocks")
    asked = rng.random()
    words = ["--type", kind.upper() if asked < 0.1 else kind if asked < 0.35 else rng.choice(KINDS)] if asked < 0.45 else []
    return [one, other, *words, *["--json"] * (rng.random() < 0.7), *["--no-db"] * (rng.random() < 0.35)]


def reopening(rng, rows):
    """The words of a `reopen` of one of these issues, or of a few, mostly of closed ones."""
    ids = some_of(rng, rows, {status.lower() for status in STATUSES} - {"closed", "done"} if rng.random() < 0.8 else ("tombstone",))
    words = ["--reason", rng.choice(["why", *TEXTS[:9]])] if rng.random() < 0.5 else []
    return [*ids, *words, *["--json"] * (rng.random() < 0.6), *["--robot"] * (rng.random() < 0.1), *["--no-db"] * (rng.random() < 0.35)]


def spoil(rng, data):
    """One byte more, less or other, or an end that comes too early."""
    at = rng.randrange(len(data) + 1)
    byte = bytes([rng.choice(b'"\\{}[],:0-.eEu \n\r\t\x00\x80\xff')])
    return rng.choice([data[:at] + byte + data[at + rng.randint(0, 1):], data[:at] + data[at + 1:], data[:at]])


def case(rng, _folder):
    """What compare_random.py asks. Half of the time the clock has a fraction, as a real one always has."""
    words, data = question(rng)
    if rng.random() < 0.5:
        words = ["@clock=1790000000." + rng.choice(["5", "000001", "123456789", "9994", "9996", f"{rng.randrange(10**9):09}"]), *words]
    return words, data


# The commands that write, besides `comments add` with its 4: their words, and how many of 23 questions ask them. `mark` is asked for alone.
WRITERS = {"mark": (["update"], marking, 0), "update": (["update"], change, 4), "close": (["close"], closing, 3), "create": (["create"], creation, 5),
           "link": (["dep", "add"], linking, 4), "unlink": (["dep", "remove"], unlinking, 2), "reopen": (["reopen"], reopening, 1)}


def question(rng):
    count = min(int(rng.expovariate(0.12)) + 1, 40)
    odd = rng.random() < (0.1 if os.environ.get("WRITES") else 0.3)
    forms = ["a-%d", "a-%d", "b-c-%d", "a-%d.1", "a-wisp-%d"] if rng.random() < 0.1 else ["a-%d"]
    names = [rng.choice(forms) % i for i in range(1, count + 1)]
    if odd and rng.random() < 0.05:
        names[-1] = names[0]
    rows = [issue(rng, odd, name, names) for name in names]
    rng.shuffle(rows)
    lines = [json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=rng.choice([(",", ":"), (", ", ": ")])) for row in rows]
    data = ("\n".join(lines) + rng.choice(["\n", "", "\n\n", "\r\n"])).encode("utf-8", "surrogatepass")
    if odd and rng.random() < 0.4:
        data = spoil(rng, data)
    if os.environ.get("WRITES"):
        command = rng.choice(["add"] * 4 + [name for name, (_, _, share) in WRITERS.items() for _ in range(share)])
        if os.environ["WRITES"] in WRITERS:
            command = os.environ["WRITES"]
        if command != "add":
            first, words_of, _ = WRITERS[command]
            return [*first, *words_of(rng, rows)], data
        said = rng.choice(["hi", " two\nlines ", "\u00e9 \u2003", "\x01\x7f"])
        asked = rng.choice(names + ["c-1"] * (rng.random() < 0.1))
        flags = ["--json"] * (rng.random() < 0.7) + ["--no-db"] * (rng.random() < 0.4)
        # A wisp isn't there for `br`, so it takes the 2 of `a-2` for a part of `a-12`, and makes its history copy before it refuses
        # (DISC-012).
        is_wisp = "-wisp-" in asked or any(row["id"] == asked and row.get("ephemeral") for row in rows)
        if is_wisp and any(asked.rsplit("-", 1)[1] in name for name in names if name != asked):
            flags = [flag for flag in flags if flag != "--no-db"]
        return ["comments", "add", asked, said, *flags], data
    command = rng.choice(["ready", "ready", "blocked", "show", "show", "show", "list", "list", "comments", "cycles", "cycles", "search", "search"])
    if command == "show":
        ids = [rng.choice(names) for _ in range(rng.choice([1, 1, 2, 5]))]
        ids = [name.upper() if rng.random() < 0.05 else name for name in ids] + ["c-1"] * (rng.random() < 0.03)
        return ["show", *ids, "--json"], data
    if command == "comments":
        told = [row["id"] for row in rows if "comments" in row] or names
        return ["comments", *rng.choice([[], ["list"]]), rng.choice(told), "--json"] + ["--no-db"] * (rng.random() < 0.3), data
    if command == "search":
        texts = [row["id"] for row in rows] + [row[key] for row in rows for key in ("title", "description") if row.get(key)]
        texts += [one["text"] for row in rows for one in row.get("comments") or []]
        text = rng.choice(texts)
        at = rng.randrange(len(text))
        word = rng.choice(["a-", "t", "x", " two words\n", "e", "line\nline", text[at:at + rng.randint(1, 9)]])
        word = rng.choice([word, word.upper(), word + "!" * (rng.random() < 0.1)])
        if word.startswith("-") or "\x00" in word:
            word = "t"
        return ["search", word, "--json", *["--all"] * (rng.random() < 0.4), *["--no-db"] * (rng.random() < 0.2),
                *rng.choice([[], [], ["--limit", str(rng.randint(0, 6))]])], data
    if command == "cycles":
        flags = ["--include-closed"] * (rng.random() < 0.7) + ["--blocking-only"] * (rng.random() < 0.1) + ["--no-db"] * (rng.random() < 0.3)
        return ["dep", "cycles", "--json", *flags], data
    if command == "list":
        words = []
        for option, values, chance in (("--status", STATUSES[8:17] + ["open", "all", "IN_PROGRESS", "nothing"], 0.3),
                                       ("--type", TYPES[4:11], 0.2), ("--label", LABELS[:7], 0.2)):
            while rng.random() < chance:
                words += [option, rng.choice(values)]
        arguments = ["list", "--json", *words] + ["--all"] * (rng.random() < 0.5)
    elif command == "blocked":
        arguments = ["blocked", "--json"]
    else:
        arguments = ["ready", "--json"]
        arguments += rng.choice([[], [], ["--sort", "priority"], ["--sort", "oldest"], ["--sort", "hybrid"]])
        arguments += rng.choice([[], [], ["--include-deferred"]])
    return arguments + rng.choice([[], [], ["--limit", str(rng.randint(0, 6))]]), data
