#!/usr/bin/env python3
"""The commands that read, on real trackers, against `br` with a database that has just read the file: on the file alone, and
again with the files that stand beside it in .beads/ and change what `br` does.

    CORPUS=LIST [ASKS=json,text] python3 -I corpus_check.py BR PORT [JOBS]

ASKS says which questions (ASKED, below): `json` alone if it isn't there.

CORPUS names a file that lists the trackers, one on a line. They are private, so this prints only counts, and the
numbers of the files where something differs, with the name of the first field that does. compare_random.py isn't used
since it would import a file anew for each question.

A `search` that differs counts as DISC-017 only if every byte of the port's answer has a source in br itself: the ids,
their order, `hidden_closed_count` and `has_more` from br's own query, run by real SQLite on br's own database, and
each row from br's `list --all` row of that issue, equal as JSON with its fields in the same order. Where br reads the file
instead (aged_check.py, beside a database that it refuses), the query runs on the file's records, and each issue that SQLite
finds there and br doesn't must hold the text, in br's own `show`, in a comment alone: the rows that the engine loses.
"""
import json
import os
import pathlib
import random
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

SHOWN = 40  # issues of each file
# What br reads in .beads/ besides the issues and its database, by a trace of the files that it opens.
BESIDE = ("config.yaml", "metadata.json", "policy.yaml", "routes.jsonl")


def rows_of(path):
    """The issues of a file that a question can name: its lines that are JSON objects with an id and a title. A line that isn't one
    (a real tracker can have it, or be read while it is written) is left to the programs, which both get the file as it is."""
    rows = []
    for line in path.read_bytes().split(b"\n"):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and isinstance(row.get("id"), str) and isinstance(row.get("title"), str):
            rows.append(row)
    return rows


def questions(path, rng):
    """Lists that people ask for, and then issues: some at random, and some of each kind that is worth a look."""
    rows = rows_of(path)
    labels = sorted({label for row in rows for label in row.get("labels") or []})
    yield ["ready", "--json"]
    yield ["blocked", "--json"]
    yield ["list", "--json"]
    yield ["list", "--json", "--all"]
    yield ["list", "--json", "--all", "--limit", "20"]
    yield ["list", "--json", "--status", "open", "--status", "closed", "--type", "bug"]
    yield ["list", "--json", "--status", "in_progress"]
    if labels:
        yield ["list", "--json", "--label", rng.choice(labels), "--all"]
    yield ["dep", "cycles", "--json"]
    yield ["dep", "cycles", "--json", "--include-closed"]
    parents = {d.get("depends_on_id") for row in rows for d in row.get("dependencies") or [] if d.get("type") == "parent-child"}
    numbers = Counter(c.get("id") for row in rows for c in row.get("comments") or [])
    kinds = [rows, [row for row in rows if row["id"] in parents], [row for row in rows if len(row.get("dependencies") or []) > 2],
             [row for row in rows if "[ ]" in (row.get("acceptance_criteria") or "")],
             [row for row in rows if len(row.get("comments") or []) > 1],
             [row for row in rows if any(numbers[c.get("id")] > 1 for c in row.get("comments") or [])],
             [row for row in rows if row.get("status") == "tombstone"]]
    for kind in kinds:
        ids = [row["id"] for row in rng.sample(kind, min(len(kind), SHOWN // 5))]
        for id_ in ids[:2]:
            yield ["show", id_, "--json"]
        if len(ids) > 2:
            yield ["show", *ids[2:], "--json"]
    said = [row["id"] for row in rows if row.get("comments")]
    for id_ in rng.sample(said, min(len(said), SHOWN // 5)):
        yield ["comments", id_, "--json"]
    for row in rng.sample(rows, min(len(rows), SHOWN // 5)):
        # A word, or a part of one, or two words, from anywhere in the issue.
        texts = [row["title"], row.get("description") or row["id"], row["id"]] + [one["text"] for one in row.get("comments") or []]
        words = rng.choice(texts).split() or ["a"]
        at = rng.randrange(len(words))
        text = rng.choice([words[at], words[at].upper(), words[at][1:5], " ".join(words[at:at + 2])]).lstrip("-")
        yield ["search", text or "a", "--json", *rng.choice([[], ["--all"], ["--limit", "0"], ["--all", "--limit", "3"]])]


def text_questions(path, rng):
    """The same as people read them. Long lines, other scripts and old dates show here, which the printing decides."""
    rows = rows_of(path)
    for words in ([], ["--all", "--limit", "0"], ["--long", "--limit", "20"], ["--pretty", "--all"], ["--tree", "--all", "--limit", "0"], ["--status", "closed", "--limit", "5"],
                  ["--format", "csv", "--all", "--limit", "0"], ["--format", "csv", "--fields", "id,notes,closed_at,description"]):
        yield ["list", *words]
    for words in ([], ["--limit", "5"], ["--limit", "0", "--sort", "oldest"]):
        yield ["ready", *words]
    for words in ([], ["--detailed", "--limit", "0"], ["--detailed", "--wrap", "--limit", "0"]):
        yield ["blocked", *words]
    yield ["dep", "cycles"]
    yield ["dep", "cycles", "--include-closed", "--blocking-only"]
    said = [row for row in rows if row.get("comments")]
    for kind, count in ((rows, 5), (said, 2), ([row for row in rows if row.get("defer_until") or row.get("due_at") or row.get("estimated_minutes")], 1),
                        ([row for row in rows if not json.dumps(row, ensure_ascii=False).isascii()], 3)):
        for _ in range(count if kind else 0):
            yield ["show", *(row["id"] for row in rng.sample(kind, min(len(kind), SHOWN // 4))), *rng.choice([[], [], ["--no-wrap"]])]
    for row in rng.sample(said, min(len(said), SHOWN // 5)):
        yield ["comments", *rng.choice([[], ["list"]]), row["id"]]
    for row in rng.sample(rows, min(len(rows), SHOWN // 10)):
        words = [word for word in row["title"].split() if word.isascii() and not word.startswith("-")] or ["a"]
        yield ["search", rng.choice(words), *rng.choice([[], ["--all"], ["--limit", "3"], ["--all", "--format", "csv"]])]


ASKED = {"json": questions, "text": text_questions}


def few_questions(path, rng):
    """One of each command, for a folder with the files beside the issues."""
    ids = [row["id"] for row in rows_of(path)]
    yield ["ready", "--json"]
    yield ["blocked", "--json"]
    yield ["list", "--json"]
    yield ["dep", "cycles", "--json"]
    if ids:
        yield ["show", rng.choice(ids), "--json"]
        yield ["comments", rng.choice(ids), "--json"]
    yield ["search", "a", "--json"]


def first_difference(a, b):
    """The name of the first field that differs. Nothing of what is in it."""
    try:
        a, b = json.loads(a), json.loads(b)
    except ValueError:
        return "no JSON"
    if isinstance(a, dict) and "cycles" in a:
        return "cycles"
    if isinstance(a, dict):
        if {k: v for k, v in a.items() if k != "issues"} != {k: v for k, v in b.items() if k != "issues"}:
            return "the page"
        a, b = a["issues"], b["issues"]
    if len(a) != len(b):
        return "how many"
    for one, other in zip(a, b):
        if list(one) != list(other):
            return "which fields: " + " ".join(sorted(set(one) ^ set(other)))
        for key in one:
            if one[key] != other[key]:
                return key
    return "only the bytes"


# br 0.7.6, src/storage/sqlite.rs: SEARCH_NEEDLE_PREDICATE, the visible statuses and the order of a search.
NEEDLE = ("(instr(lower(title), ?) > 0 OR instr(lower(description), ?) > 0 OR instr(lower(id), ?) > 0 "
          "OR issues.id IN (SELECT comments.issue_id FROM comments WHERE instr(lower(comments.text), ?) > 0))")
TEMPLATES = "(is_template = 0 OR is_template IS NULL)"


def file_database(path):
    """The records of an issues.jsonl in a database of real SQLite in memory, with what br's search statement reads: None where
    an id is there twice, or a line isn't JSON, since which one br keeps is then not known here."""
    try:
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (ValueError, OSError):
        return None
    if not all(isinstance(one, dict) for one in records) or len({one.get("id") for one in records}) != len(records):
        return None
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE issues (id TEXT PRIMARY KEY, title TEXT, description TEXT, status TEXT, priority INTEGER, "
               "created_at TEXT, is_template INTEGER)")
    db.execute("CREATE TABLE comments (id INTEGER, issue_id TEXT, text TEXT)")
    db.executemany("INSERT INTO issues VALUES (?, ?, ?, ?, ?, ?, ?)", [
        (one.get("id"), one.get("title"), one.get("description"), one.get("status"), one.get("priority"), one.get("created_at"),
         1 if one.get("is_template") else 0) for one in records])
    db.executemany("INSERT INTO comments VALUES (?, ?, ?)", [
        (c.get("id"), one.get("id"), c.get("text")) for one in records for c in one.get("comments") or [] if isinstance(c, dict)])
    return db


def engine_loses_only(place, text, over_too, needle, ids, closed, br, env):
    """Where br reads the file, the records loaded here could hold what br's import doesn't. So each issue that SQLite finds
    and br doesn't must hold the needle, in br's own `show`, in a comment and nowhere else: the rows that DISC-017's engine
    loses. And br finds none that SQLite doesn't."""
    def found(extra):
        done = subprocess.run([br, "search", text, *extra, "--json", "--limit", "0"], cwd=place, env=env, capture_output=True,
                              check=False)
        return {one["id"] for one in json.loads(done.stdout)["issues"]} if done.returncode == 0 else None
    theirs, theirs_closed = found(["--all"] if over_too else []), set() if over_too else found(["--status", "closed"])
    if theirs is None or theirs_closed is None or not theirs <= set(ids) or not theirs_closed <= closed:
        return False
    low = lambda t: t.translate({c: c + 32 for c in range(65, 91)}) if isinstance(t, str) else ""
    for one in (set(ids) - theirs) | (closed - theirs_closed):
        done = subprocess.run([br, "show", one, "--json"], cwd=place, env=env, capture_output=True, check=False)
        shown = json.loads(done.stdout) if done.returncode == 0 else None
        shown = shown[0] if isinstance(shown, list) and shown else shown
        if not isinstance(shown, dict) or any(needle in low(shown.get(key)) for key in ("title", "description", "id")):
            return False
        if not any(needle in low(c.get("text")) for c in shown.get("comments") or [] if isinstance(c, dict)):
            return False
    return True


def by_br_query(place, words, br, env, ours, from_file=False):
    """Is the port's search answer what br's own query gives, by real SQLite? See the docstring. With from_file, br has read
    issues.jsonl directly (its warning "reads issues.jsonl directly instead", or --no-db), and the query runs on that file's
    records instead of the database, with engine_loses_only besides."""
    text, over_too = words[1].strip(), "--all" in words
    limit = int(words[words.index("--limit") + 1]) if "--limit" in words else 50
    needle = text.translate({c: c + 32 for c in range(65, 91)})
    db = file_database(place / ".beads/issues.jsonl") if from_file else sqlite3.connect(
        f"file:{place / '.beads/beads.db'}?mode=ro", uri=True)
    if db is None:
        return False
    try:
        status = "status != 'tombstone'" if over_too else "status NOT IN ('closed', 'tombstone')"
        ids = [row[0] for row in db.execute(
            f"SELECT id FROM issues WHERE {status} AND {TEMPLATES} AND {NEEDLE} ORDER BY priority ASC, created_at DESC, id ASC",
            (needle,) * 4)]
        closed = set() if over_too else {row[0] for row in db.execute(
            f"SELECT id FROM issues WHERE status = 'closed' AND {TEMPLATES} AND {NEEDLE}", (needle,) * 4)}
        hidden = len(closed)
    finally:
        db.close()
    if from_file and not engine_loses_only(place, text, over_too, needle, ids, closed, br, env):
        return False
    page = json.loads(ours)
    if "issues" not in page:  # an error, where br answers
        return False
    shown = ids[:limit] if limit > 0 else ids
    if [one["id"] for one in page["issues"]] != shown or page["hidden_closed_count"] != hidden:
        return False
    if page["has_more"] != (0 < limit < len(ids)) or page["limit"] != limit or page["offset"] != 0:
        return False
    rows = subprocess.run([br, "list", "--json", "--all", "--limit", "0"], cwd=place, env=env, capture_output=True, check=False)
    listed = {one["id"]: one for one in json.loads(rows.stdout)["issues"]}
    same = lambda one: json.dumps(listed.get(one["id"]), ensure_ascii=False) == json.dumps(one, ensure_ascii=False)
    return all(same(one) for one in page["issues"]) and list(page) == [
        "issues", "hidden_closed_count", "limit", "offset", "has_more"]


def is_known_search(place, words, br, port, env):
    """Whether a search differs as JSON too, and is one of DISC-017 there."""
    theirs, ours = (subprocess.run([program, *words], cwd=place, env=env, capture_output=True, check=False) for program in (br, port))
    return ours.returncode == 0 and ours.stdout != theirs.stdout and by_br_query(place, words, br, env, ours.stdout)


def check(job):
    """The questions on the file alone, which test the core on every tracker, and a few with the files beside it."""
    number, path, br, port = job
    if not path.is_file():
        # A tracker of the list that is gone by its turn, such as a checkout that only lived for a while (12-26: one ended the run)
        return Counter({"trackers gone before their turn, left out": 1})
    asks = os.environ.get("ASKS", "json").split(",")
    found = asked(number, path, br, port, (words for kind in asks for words in ASKED[kind](path, random.Random(number))), ())
    beside = [name for name in BESIDE if (path.parent / name).is_file()]
    if beside and "json" in asks:
        found["files beside the issues: trackers"] += 1
        found += asked(number, path, br, port, few_questions(path, random.Random(number)), beside)
    return found


def asked(number, path, br, port, words_of_each, beside):
    found = Counter()
    with tempfile.TemporaryDirectory() as folder:
        place = pathlib.Path(folder)
        (place / ".beads").mkdir()
        shutil.copyfile(path, place / ".beads/issues.jsonl")
        for name in beside:
            shutil.copyfile(path.parent / name, place / ".beads" / name)
        env = {"HOME": folder, "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
        for words in words_of_each:
            theirs = subprocess.run([br, *words], cwd=place, env=env, capture_output=True, check=False)
            ours = subprocess.run([port, *words], cwd=place, env=env, capture_output=True, check=False)
            is_text = "--json" not in words
            name = words[0] + (" as text" if is_text else "") + (", beside" if beside else "")
            answered = theirs.returncode == 0 or (theirs.returncode == 5 and theirs.stdout.startswith((b'{"cycles":', b"  1. ")))
            if answered and ours.returncode == 7 and ours.stderr.startswith(b"error: br follows rules here") and (
                    "policy.yaml" in beside or "routes.jsonl" in beside):
                found[name + ": only the port refuses, the project's rules (DISC-025)"] += 1
            elif answered and ours.returncode == 7 and ours.stderr.startswith(b"error: br would read something here") and (
                    "config.yaml" in beside or "metadata.json" in beside):
                found[name + ": only the port refuses, the folder's setup (DISC-015, DISC-020)"] += 1
            elif answered and ours.returncode == 7 and is_text and ours.stderr.startswith(b"error: br prints text, TOON or CSV here"):
                found[name + ": only the port refuses, not as JSON (DISC-024)"] += 1
            elif answered and ours.returncode == 7 and ours.stderr.startswith(b"error: the port doesn't take "):
                found[name + ": only the port refuses, an option that it doesn't take (DISC-024)"] += 1
            elif not answered and ours.returncode == theirs.returncode and ours.stdout == theirs.stdout:
                found[name + ": both fail alike (status and output)"] += 1
            elif not answered and ours.returncode == 7:
                found[name + ": both refuse"] += 1
            elif not answered:
                found[name + ": ONLY BR REFUSES"] += 1
                found[f"file {number}, {name}: br {theirs.returncode}, the port {ours.returncode}"] += 1
            elif ours.returncode == 7 and words[0] == "search" and not words[1].isascii():
                found["search: only the port refuses, a text beyond ASCII (DISC-016)"] += 1
            elif ours.returncode == 7:
                found[name + ": ONLY THE PORT REFUSES, without a number"] += 1
            elif ours.returncode == theirs.returncode and ours.stdout == theirs.stdout:
                found[name + ": equal"] += 1
            elif not is_text and words[0] == "search" and ours.returncode == 0 and by_br_query(place, words, br, env, ours.stdout):
                found["search: br's engine misses what its own query finds by SQLite (DISC-017)"] += 1
            elif is_text and words[0] == "search" and ours.returncode == 0 and is_known_search(place, [*words, "--json"], br, port, env):
                found["search as text: the same search as JSON is one that br's engine gets wrong (DISC-017)"] += 1
            else:
                found[name + ": DIFFERS"] += 1
                found[f"file {number}, {name}: {first_difference(theirs.stdout, ours.stdout) if ours.returncode == 0 else ours.returncode}"] += 1
    return found


def main():
    br, port = map(os.path.abspath, sys.argv[1:3])
    paths = [pathlib.Path(line) for line in pathlib.Path(os.environ["CORPUS"]).read_text().splitlines()]
    jobs = [(number, path, br, port) for number, path in enumerate(paths)]
    total = Counter()
    with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as pool:
        for found in pool.map(check, jobs):
            total += found
    for name, count in sorted(total.items(), key=lambda item: (item[0].startswith("file"), item[0])):
        print(f"{count:6} {name}")
    wrong = sum(count for name, count in total.items() if "DIFFERS" in name or "ONLY BR" in name)
    unnamed = sum(count for name, count in total.items() if "without a number" in name)
    print(json.dumps({"files": len(paths), "questions": sum(c for n, c in total.items() if not n.startswith("file")), "wrong": wrong, "refused_without_a_number": unnamed}))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
