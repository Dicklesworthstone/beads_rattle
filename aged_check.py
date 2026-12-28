#!/usr/bin/env python3
"""The reads of corpus_check.py on copies of real trackers WITH THEIR OWN DATABASES, as br left them.

    CORPUS=LIST [ASKS=json,text] [FIRST=N] python3 -I aged_check.py CORPUS_CHECK BR PORT [JOBS]

corpus_check.py gives each program a database that br has just made from the file, so the port never meets one that br has used
for months: an older schema, a loose sidecar, a torn WAL, a `.br_recovery` beside it. Here each program gets its own copy of the
tracker's `.beads` folder: each file at its top, with its mode and times, and an empty folder for each folder there (their
contents, br's backups, are gigabytes, and a read only looks at whether they are there). Both are asked the same questions in the
same order, each in its own copy, so that each meets the state that it left itself, as a person who runs one of them would.

Compared: status and standard output, with the folder's name masked; standard error too, but a difference there counts apart.
A `search` whose answers differ counts as DISC-017, and not as wrong, where the port's answer as JSON is what br's own query gives
by SQLite on br's copy (corpus_check.py's by_br_query): on its database, or, where br warns that it reads issues.jsonl directly
instead, on that file's records, with each issue that br's engine loses shown by br itself to hold the text in a comment alone.
LIST is private: this prints counts and the numbers of files only. The trackers are only read. Nothing is deleted outside the
temporary folders of the run, which go at its end. CORPUS_CHECK is the corpus_check.py whose questions are asked (ASKED).
"""
import importlib.util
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

TIMEOUT = 900


def load(path):
    spec = importlib.util.spec_from_file_location("corpus_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_beads(source, into):
    """The top of SOURCE (a .beads folder) into INTO: files with their modes and times, links as links, folders empty."""
    into.mkdir()
    for entry in sorted(source.iterdir()):
        target = into / entry.name
        if entry.is_symlink():
            os.symlink(os.readlink(entry), target)
        elif entry.is_dir():
            target.mkdir()
            shutil.copystat(entry, target)
        elif entry.is_file():
            shutil.copy2(entry, target)
    shutil.copystat(source, into)


def run(program, words, place):
    env = {"HOME": str(place), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    try:
        done = subprocess.run([program, *words], cwd=place, env=env, capture_output=True, check=False, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return (None, b"", b"")
    masked = lambda b: b.replace(str(place).encode(), b"<folder>")
    return (done.returncode, masked(done.stdout), masked(done.stderr))


def is_disc_017(cc, sides, words, br, port, ours, their_error):
    """A search whose answers differ, where the port's, as JSON, is what br's own query gives by SQLite on br's copy: on its
    database, or on its issues.jsonl where br says that it reads that file directly instead (by_br_query's from_file)."""
    if "--json" not in words:
        if "--format" in words:
            return False
        json_words = [*words, "--json"]
        theirs = run(br, json_words, sides["br"])
        mine = run(port, json_words, sides["port"])
        if mine[0] != 0 or mine[1] == theirs[1]:
            return False
        words, ours, their_error = json_words, mine[1], theirs[2]
    env = {"HOME": str(sides["br"]), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    from_file = b"This read-only command reads issues.jsonl directly instead" in their_error
    try:
        return cc.by_br_query(sides["br"], words, br, env, ours, from_file)
    except (ValueError, KeyError, TypeError, sqlite3.Error):
        return False


def check(job):
    number, path, cc, br, port = job
    found = Counter()
    asks = os.environ.get("ASKS", "json").split(",")
    beads = path.parent
    if not (beads / "beads.db").is_file():
        found["trackers without a database, left out"] += 1
        return found
    found["trackers"] += 1
    with tempfile.TemporaryDirectory() as folder:
        # One snapshot, since a live tracker can change between two copies; each side gets a copy of it
        snapshot = pathlib.Path(folder) / "snapshot"
        snapshot.mkdir()
        copy_beads(beads, snapshot / ".beads")
        sides = {}
        for side in ("br", "port"):
            place = pathlib.Path(folder) / side
            place.mkdir()
            copy_beads(snapshot / ".beads", place / ".beads")
            sides[side] = place
        asked_file = snapshot / ".beads" / "issues.jsonl"
        questions = [words for kind in asks for words in cc.ASKED[kind](asked_file, random.Random(number))]
        for words in questions:
            theirs = run(br, words, sides["br"])
            ours = run(port, words, sides["port"])
            name = words[0] + ("" if "--json" in words else " as text")
            if theirs[0] is None or ours[0] is None:
                found[f"{name}: a program took more than {TIMEOUT} s"] += 1
                found[f"file {number}, {name}: timeout br {theirs[0] is None}, the port {ours[0] is None}"] += 1
                continue
            answered = theirs[0] == 0
            if not answered and ours[0] == 7:
                found[name + ": both refuse"] += 1
            elif not answered and ours[0] == theirs[0] and ours[1] == theirs[1]:
                found[name + ": both fail alike"] += 1
            elif not answered:
                found[name + ": ONLY BR REFUSES"] += 1
                found[f"file {number}, {name}: br {theirs[0]}, the port {ours[0]}"] += 1
            elif ours[0] == 7:
                found[name + ": ONLY THE PORT REFUSES"] += 1
                found[f"file {number}, {name}: the port refuses"] += 1
            elif ours[0] == 0 and words[0] == "search" and is_disc_017(cc, sides, words, br, port, ours[1], theirs[2]):
                # br's engine misses what its own query finds, by SQLite on br's copy (DISC-017, corpus_check.py)
                found[name + ": br's engine misses what its own query finds by SQLite (DISC-017)"] += 1
            elif ours[0] != theirs[0] or ours[1] != theirs[1]:
                found[name + ": DIFFERS"] += 1
                where = cc.first_difference(theirs[1], ours[1]) if ours[0] == theirs[0] else f"status {theirs[0]}, {ours[0]}"
                found[f"file {number}, {name}: {where}"] += 1
            elif ours[2] != theirs[2]:
                found[name + ": equal, but standard error differs"] += 1
                found[f"file {number}, {name}: standard error differs"] += 1
            else:
                found[name + ": equal, standard error too"] += 1
    return found


def main():
    cc = load(sys.argv[1])
    br, port = map(os.path.abspath, sys.argv[2:4])
    paths = [pathlib.Path(line) for line in pathlib.Path(os.environ["CORPUS"]).read_text().splitlines() if line]
    first = int(os.environ.get("FIRST", "0")) or len(paths)
    jobs = [(number, path, cc, br, port) for number, path in enumerate(paths[:first])]
    total = Counter()
    with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
        for found in pool.map(check, jobs):
            total += found
    for name, count in sorted(total.items(), key=lambda item: (item[0].startswith("file"), item[0])):
        print(f"{count:6} {name}")
    wrong = sum(count for name, count in total.items() if not name.startswith("file") and ("DIFFERS" in name or "ONLY" in name))
    told = sum(count for name, count in total.items() if not name.startswith("file") and "standard error differs" in name)
    print(json.dumps({"trackers": total["trackers"], "questions": sum(c for n, c in total.items() if ":" in n and not n.startswith("file")),
                      "wrong": wrong, "stderr_differs": told}))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
