#!/usr/bin/env python3
"""All but `ready` and `blocked`, of real trackers, against `br` with a database that has just read the file.

    CORPUS=LIST python3 -I corpus_check.py BR PORT [JOBS]

CORPUS names a file that lists the trackers, one on a line. They are private, so this prints only counts, and the
numbers of the files where something differs, with the name of the first field that does. compare_random.py isn't used
since it would import a file anew for each question.

A `search` that differs counts as DISC-017 only if every byte of the port's answer has a source in br itself: the ids,
their order, `hidden_closed_count` and `has_more` from br's own query, run by real SQLite on br's own database, and
each row from br's `list --all` row of that issue, equal as JSON with its fields in the same order.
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


def questions(path, rng):
    """Lists that people ask for, and then issues: some at random, and some of each kind that is worth a look."""
    rows = [json.loads(line) for line in path.read_bytes().split(b"\n") if line.strip()]
    labels = sorted({label for row in rows for label in row.get("labels") or []})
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


def by_br_query(place, words, br, env, ours):
    """Is the port's search answer what br's own query gives, by real SQLite? See the docstring."""
    text, over_too = words[1].strip(), "--all" in words
    limit = int(words[words.index("--limit") + 1]) if "--limit" in words else 50
    needle = text.translate({c: c + 32 for c in range(65, 91)})
    db = sqlite3.connect(f"file:{place / '.beads/beads.db'}?mode=ro", uri=True)
    try:
        status = "status != 'tombstone'" if over_too else "status NOT IN ('closed', 'tombstone')"
        ids = [row[0] for row in db.execute(
            f"SELECT id FROM issues WHERE {status} AND {TEMPLATES} AND {NEEDLE} ORDER BY priority ASC, created_at DESC, id ASC",
            (needle,) * 4)]
        hidden = 0 if over_too else db.execute(
            f"SELECT COUNT(*) FROM issues WHERE status = 'closed' AND {TEMPLATES} AND {NEEDLE}", (needle,) * 4).fetchone()[0]
    finally:
        db.close()
    page = json.loads(ours)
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


def check(job):
    number, path, br, port = job
    found, rng = Counter(), random.Random(number)
    with tempfile.TemporaryDirectory() as folder:
        place = pathlib.Path(folder)
        (place / ".beads").mkdir()
        shutil.copyfile(path, place / ".beads/issues.jsonl")
        env = {"HOME": folder, "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
        for words in questions(path, rng):
            theirs = subprocess.run([br, *words], cwd=place, env=env, capture_output=True, check=False)
            ours = subprocess.run([port, *words], cwd=place, env=env, capture_output=True, check=False)
            name = words[0]
            answered = theirs.returncode == 0 or (theirs.returncode == 5 and theirs.stdout.startswith(b'{"cycles":'))
            if not answered:
                found[name + ": both refuse" if ours.returncode == 7 else name + ": ONLY BR REFUSES"] += 1
            elif ours.returncode == 7 and name == "search" and not words[1].isascii():
                found["search: only the port refuses, a text beyond ASCII (DISC-016)"] += 1
            elif ours.returncode == 7:
                found[name + ": ONLY THE PORT REFUSES, without a number"] += 1
            elif ours.returncode == theirs.returncode and ours.stdout == theirs.stdout:
                found[name + ": equal"] += 1
            elif name == "search" and ours.returncode == 0 and by_br_query(place, words, br, env, ours.stdout):
                found["search: br's engine misses what its own query finds by SQLite (DISC-017)"] += 1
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
