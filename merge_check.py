#!/usr/bin/env python3
"""The import that `br` makes before a read (shell/src/store/merge.rt, S13.3.10), on random pairs of a database and a file.

    python3 -I merge_check.py BR CLOCK PORT WORK [COUNT [SEED [NUMBER..]]]

BR and CLOCK as for legacy/oracle.py. For each of COUNT pairs (200) `br` makes a database of a random file, and mostly works in
it, sometimes without writing to the file. Some get the number of an old schema. Then the file is changed line by line, as by
somebody else, or is gone; or, in some, `br` writes it first, and it stays as it wrote it (`pairs in step`). Each question goes to
the port and to `br`, on a copy for each, since their import changes the database. Where the port answers, `br` has to say the
same, and to leave the same rows in every table of the database, but for what `held` leaves out; and for a write (`comments add`,
and one of each of the WRITERS of random_cases.py) and for `sync --flush-only` also the same files, `issues.jsonl` and
`beads.base.jsonl`. Where only the port refuses, a pair is counted apart if by the rule of store_check.py the port could have
answered. NUMBERs run those pairs alone. WORK is a new empty folder, where the pairs that differ or are refused stay.

JOBS pairs at a time (16). The last line is JSON. Exit status 1 if an answer differs, or if too few were compared.
"""
import collections
import concurrent.futures
import importlib.util
import json
import os
import pathlib
import random
import shutil
import sqlite3
import sys

HERE = pathlib.Path(__file__).resolve().parent


def loaded(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


store_check, random_cases, corpus_check = (loaded(name) for name in ("store_check", "random_cases", "corpus_check"))
NOW = store_check.NOW
LATER = ["2026-03-01T00:00:00Z", "2026-09-21T14:13:20Z", "2026-09-21T14:13:20.5Z", "2026-09-22T00:00:00Z"]
absent_sorted = store_check.absent_sorted


def lines_of(rng, names):
    rows = [random_cases.issue(rng, False, name, names) for name in names]
    if len(rows) > 1 and rng.random() < 0.1:  # the same content twice, which `br` knows an issue by, too
        first, second = rng.sample(rows, 2)
        second.update({key: value for key, value in first.items() if key not in ("id", "dependencies", "comments", "external_ref")})
    return rows


def said_again(rng, row, names):
    """The comments of a line as another copy of the tracker may have them."""
    said = [dict(one) for one in row.get("comments") or []]
    for one in list(said):
        what = rng.random()
        if what < 0.15:
            said.remove(one)
        elif what < 0.3:
            one["id"] = rng.randint(0, 9)
        elif what < 0.4:
            one["text"] = rng.choice("xyz")
        elif what < 0.45:
            one["created_at"] = random_cases.date(rng, False)
    for _ in range(rng.choice([0, 0, 1, 2])):
        said.append({"id": rng.randint(1, 9), "issue_id": row["id"], "author": rng.choice("ab"), "text": rng.choice("xyz"),
                     "created_at": rng.choice([random_cases.date(rng, False), "2026-09-21T13:00:00Z"])})
    rng.shuffle(said)
    return said


def changed(rng, rows, names):
    """The file as somebody else would leave it: lines gone, new, older, later, or with something else in them."""
    out = []
    for row in rows:
        what = rng.random()
        if what < 0.1:
            continue
        row = dict(row)
        if what > 0.45:
            other = random_cases.issue(rng, False, row["id"], names)
            keep = ["created_at"] if rng.random() < 0.97 else []
            keep += rng.choice([["external_ref"], ["external_ref"], []])
            taken = {key: row[key] for key in keep if key in row}
            if rng.random() < 0.5:
                row = other | taken
            else:
                for key in rng.sample(sorted(other), rng.randint(0, 3)):
                    row[key] = other[key]
                row |= taken | {"updated_at": other["updated_at"]}
            if rng.random() < 0.5:
                row["updated_at"] = rng.choice(LATER)
            if rng.random() < 0.1:
                row["source_repo_path"] = rng.choice(["", "/somewhere"])
        if rng.random() < 0.3:
            row["comments"] = said_again(rng, row, names)
        out.append(row)
    more = [f"a-{len(names) + i}" for i in range(1, rng.choice([1, 1, 2, 3]))]
    for name in more:
        row = random_cases.issue(rng, False, name, names + more)
        if rng.random() < 0.15 and rows:
            row = {**rng.choice(rows), "id": name}
        out.append(row)
    if rng.random() < 0.05 and len(out) > 1:
        out[0]["external_ref"] = rng.choice(names) + "-x"
    if rng.random() < 0.3:
        rng.shuffle(out)
    return out


def only_later(rng, rows, names):
    """The file as somebody else's work mostly leaves it: issues changed later, some with one comment more, and new ones. Now and
    then a line is gone."""
    number = max((one["id"] for row in rows for one in row.get("comments") or []), default=0)
    out = []
    for row in rows:
        row = dict(row)
        if rng.random() < 0.4:
            row |= {"title": rng.choice("xyz"), "updated_at": "2026-09-22T00:00:00Z"}
            if rng.random() < 0.5:
                number += rng.choice([1, 1, 5])
                row["comments"] = [*(row.get("comments") or []), {
                    "id": number, "issue_id": row["id"], "author": "c", "text": "later", "created_at": "2026-09-21T23:00:00Z"}]
        out.append(row)
    out += [random_cases.issue(rng, False, f"a-{len(names) + i}", names) for i in range(1, rng.choice([1, 2, 3]))]
    if rng.random() < 0.1:
        out.pop(rng.randrange(len(out)))
    return out


def written(rows):
    return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)


def act(rng, names):
    """A command that changes the database, and mostly the file."""
    name = rng.choice(names)
    words = rng.choice([["comments", "add", name, rng.choice(["x", "hi"])], ["comments", "add", name, "y"], ["update", name, "--title", "DB"],
                        ["update", name, "--priority", str(rng.randint(0, 4))], ["label", "add", name, "c"], ["close", name],
                        ["dep", "add", name, rng.choice(names)]])
    return words + ["--no-auto-flush"] * (rng.random() < 0.25)


def questions(rng, names):
    show = rng.sample(names, min(len(names), 3))
    asked = [["list", "--all", "--limit", "0"], ["ready", "--limit", "0"], ["blocked", "--limit", "0"], ["show", *show],
             ["dep", "cycles"], ["search", rng.choice(["a", "t", "x"]), "--all"]]
    return asked + [["comments", name] for name in rng.sample(names, min(len(names), 3))]


# What only `br` notes, to see without reading it that the file is the one that it knows. Where it isn't there or is another file's, `br`
# reads the file and compares its hash, `jsonl_content_hash`, which both write.
ONLY_BRS = {b"jsonl_fast_witness", b"jsonl_mtime", b"jsonl_size"}


def held(folder):
    """The rows of each table of the database, by SQLite: what the next command of either program starts from.

    `blocked_issues_cache` without its last column, `blocked_at`: when the row was filled last, which no command of `br` reads. The issues
    and their blockers, which commands do read, are compared."""
    path = os.path.join(folder, ".beads", "beads.db")
    if not os.path.exists(path):
        return {}
    db = sqlite3.connect(path)
    db.text_factory = bytes
    try:
        whole = db.execute("PRAGMA integrity_check(3)").fetchall()
        found = {"integrity_check": collections.Counter(whole)}
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
            name = name.decode()
            columns = "issue_id, blocked_by" if name == "blocked_issues_cache" else "*"
            found[name] = collections.Counter(
                tuple(store_check.anywhere(folder, value) if isinstance(value, bytes) else value for value in row)
                for row in db.execute(f'SELECT {columns} FROM "{name}"') if name != "metadata" or row[0] not in ONLY_BRS)
        return found
    except sqlite3.Error as wrong:
        return {"unreadable": collections.Counter([str(wrong)])}
    finally:
        db.close()


def tables_apart(theirs, ours):
    """The tables that differ, and of `metadata` the keys."""
    apart = []
    for name in sorted(theirs.keys() | ours.keys()):
        here, there = theirs.get(name, collections.Counter()), ours.get(name, collections.Counter())
        if here != there and name == "metadata":
            apart += sorted({row[0].decode() for row in [*(here - there), *(there - here)]})
        elif here != there:
            apart.append(name)
    return apart


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    br, clock, port, work = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4])
    count, seed = (int(word) for word in (*sys.argv[5:7], *("200", "1")[len(sys.argv[5:7]):]))
    if not os.path.isdir(work) or os.listdir(work):
        sys.exit("WORK has to be an empty folder")
    home = os.path.join(work, "home")
    os.mkdir(home)
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    preload = "DYLD_INSERT_LIBRARIES" if sys.platform == "darwin" else "LD_PRELOAD"  # macos/fixed_clock.c on macOS
    fixed = env | {preload: clock, "FIXED_CLOCK": NOW}

    def pair(number):
        """What to count for one pair, what differs in it, and whether the port could have answered more."""
        rng = random.Random(f"{seed}/{number}")
        place = os.path.join(work, str(number), "ours")
        folder = os.path.join(place, ".beads")
        os.makedirs(folder)
        file = os.path.join(folder, "issues.jsonl")
        names = [f"a-{i}" for i in range(1, rng.randint(2, 7))]
        with open(file, "w", encoding="utf-8") as f:
            f.write(written(lines_of(rng, names)))
        if store_check.run([br, "list", "--json"], place, fixed)[0] != 0:
            shutil.rmtree(os.path.join(work, str(number)))
            return collections.Counter({"br makes no database of the first file": 1}), [], False, []
        for _ in range(rng.choice([0, 0, 1, 1, 2, 3])):
            store_check.run([br, *act(rng, names)], place, fixed)
        is_aged = rng.random() < 0.15
        if is_aged:  # by its number, as the `br` of that schema had the same tables, but for what came later
            db = sqlite3.connect(os.path.join(folder, "beads.db"))
            db.execute("pragma user_version = 12")
            db.commit()
            db.execute("pragma wal_checkpoint(truncate)")
            db.close()
        with open(file, encoding="utf-8") as f:
            now = [json.loads(line) for line in f]
        # A share of the pairs starts from a tracker in step, the usual state: `br` has written the file, and nothing waits for an export.
        # Where the file changed, the import writes the database anyway, so a write that forgot the database showed in 2 of 2,000 pairs
        # (seed 31001: `update --add-label a --remove-label a`, which lost br's two events in every tracker in step). Chosen by a generator
        # of its own, so that a seed plays the other pairs as before. The others keep the file as it is, change it, or take it away
        is_in_step = not is_aged and random.Random(f"{seed}/{number}/in step").random() < 0.15
        how = rng.random()
        if is_in_step:
            store_check.run([br, "sync", "--flush-only"], place, fixed)
        elif how < 0.05:
            os.rename(file, os.path.join(work, str(number), "gone.jsonl"))
        elif how < 0.9:
            text = written((only_later if rng.random() < 0.35 else changed)(rng, now, names))
            with open(file, "w", encoding="utf-8") as f:
                f.write(text)
        option = rng.choice([[], [], [], [], [], [], ["--no-auto-import"], ["--allow-stale"]])
        counts, differing, refused, refusing = collections.Counter(), [], False, []
        counts["pairs in step"] += is_in_step
        for i, words in enumerate(questions(rng, names)):
            copy, own = (os.path.join(work, str(number), side, str(i)) for side in ("br", "port"))
            shutil.copytree(place, copy)
            shutil.copytree(place, own)
            words = [*words, *option, "--json"]
            mine = store_check.run([port, "--now", NOW, *words], own, env)
            theirs = store_check.run([br, *words], copy, fixed)
            name = "dep cycles" if words[0] == "dep" else words[0]
            if mine[0] == theirs[0] != 7:
                apart = tables_apart(held(copy), held(own))
                counts["tables after a read: " + ("DIFFERENT" if apart else "equal")] += 1
                differing += [f"{number}: {' '.join(words)}: tables {', '.join(apart)}"] * bool(apart)
            if mine[0] == 7:
                failed = theirs[0] not in (0, 5) or not theirs[1] or theirs[1].startswith(b'{"error"')
                counts[f"{name}: " + ("both refuse" if failed else "the port refuses")] += 1
                refused = refused or not failed
                refusing += [f"{number}: {' '.join(words)}"] * (not failed)
            elif mine[:2] == theirs[:2]:
                counts[f"{name}: equal"] += 1
            elif name == "search" and corpus_check.by_br_query(pathlib.Path(copy), words, br, env, mine[1]):
                counts["search: as br's own query by SQLite (DISC-017)"] += 1
            else:
                counts[f"{name}: DIFFERENT"] += 1
                differing.append(f"{number}: {' '.join(words)}")
        # And what may write, by each on a copy of its own.
        rows = [{"id": name, "updated_at": LATER[0]} for name in names]
        if os.path.exists(file):
            with open(file, encoding="utf-8") as f:
                rows = [{"id": row["id"], "status": str(row.get("status", "")), "updated_at": str(row.get("updated_at", "")),
                         "dependencies": row.get("dependencies") or []} for row in map(json.loads, f)] or rows
        writes = {name: [*first, *words_of(rng, rows)] for name, (first, words_of, _) in random_cases.WRITERS.items()}
        writes |= {"add": ["comments", "add", rng.choice(names), "one more", "--json"], "flush": ["sync", "--flush-only", "--json"],
                   "status": ["sync", "--status", "--json"]}

        def write(who, command, own, words, without=()):
            # One name for each program's folder, under a parent of each: br takes a prefix from the folder's name where no file
            # has one, so `create-br` and `create-port` made `cb-` and `cp-` (seed 61, pair 244)
            task, _, side = who.rpartition("-")
            copy = os.path.join(work, str(number), side, task)
            shutil.copytree(place, copy, ignore=shutil.ignore_patterns(*without))
            done, left = store_check.run([*command, *words, *option], copy, own), []
            for name in ("issues.jsonl", "beads.base.jsonl"):
                path = os.path.join(copy, ".beads", name)
                left.append(store_check.anywhere(copy, pathlib.Path(path).read_bytes()) if os.path.exists(path) else None)
            return ((done[0], store_check.anywhere(copy, done[1])), left), held(copy)

        for name, words in writes.items():
            mine, ours = write(f"{name}-port", [port, "--now", NOW], env, words)
            theirs, brs = write(f"{name}-br", [br], fixed, words)
            if mine[0][0] == theirs[0][0] != 7:
                apart = tables_apart(brs, ours)
                counts["tables after a write: " + ("DIFFERENT" if apart else "equal")] += 1
                differing += [f"{number}: {' '.join(words + option)}: tables {', '.join(apart)}"] * bool(apart)
            if mine[0][0] != 7:
                if mine != theirs and name == "flush" and mine[1] == theirs[1] and mine[0][0] == theirs[0][0] \
                        and absent_sorted(mine[0][1]) == absent_sorted(theirs[0][1]):
                    counts["flush: equal but for the order of br's HashSet (DISC-303)"] += 1
                    continue
                counts[f"{name}: " + ("equal" if mine == theirs else "DIFFERENT")] += 1
                differing += [f"{number}: {' '.join(words + option)}"] * (mine != theirs)
            elif os.path.exists(file) and mine[1][0] != pathlib.Path(file).read_bytes():
                counts[f"{name}: refused, and the file is ANOTHER"] += 1
                differing.append(f"{number}: {' '.join(words + option)}")
            elif name == "close" and theirs[0][0] == 3 and b'"code": "CLOSE_INCOMPLETE"' in theirs[0][1]:
                counts["close: br closes some (DISC-028)"] += 1
            elif theirs[0][0] != 0:
                counts[f"{name}: both refuse"] += 1
            elif name in ("flush", "status"):
                counts[f"{name}: the port refuses"] += 1
                refusing.append(f"{number}: {' '.join(words + option)}")
            else:
                alone, _ = write(f"{name}-alone", [port, "--now", NOW], env, words, ("beads.db*",))
                counts[f"{name}: the port refuses" + ", and br answers as with the file alone" * (alone == theirs)] += 1
                refusing.append(f"{number}: {' '.join(words + option)}")
        could = False
        # A line that the port never takes, such as one of DISC-009, is reason enough.
        is_read = store_check.run([port, "--jsonl", os.path.join(own, ".beads", "issues.jsonl"), "list", "--json"], own, env)[0] == 0
        if refused and not option and is_read:
            with open(file, "rb") as f:
                text = f.read()
            ours = os.path.join(folder, "beads.db")
            try:
                if is_aged:
                    db = sqlite3.connect(ours)
                    could = store_check.renewed(db, text) == "answer"
                    db.close()
                else:
                    could = store_check.met(ours, text, os.path.join(work, str(number), "br", "0", ".beads", "beads.db")) == "answer"
            except (sqlite3.Error, ValueError):
                pass
        if not differing and not refusing:
            shutil.rmtree(os.path.join(work, str(number)))
        return counts, differing, could, refusing

    counts, differing, could, refusing = collections.Counter(), [], [], []
    numbers = [int(word) for word in sys.argv[7:]] or range(count)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "16"))) as pool:
        for number, (some, bad, more, alone) in zip(numbers, pool.map(pair, numbers)):
            counts += some
            differing += bad
            could += [number] * more
            refusing += alone
    equal = sum(value for key, value in counts.items() if key.endswith("equal"))
    is_enough = equal > sum(counts.values()) / 2
    print(json.dumps({"verdict": "PASS" if is_enough and not differing else "FAIL", "pairs": len(numbers), "seed": seed, "differing": differing,
                      "could_answer": could, "only_the_port_refuses": refusing, **dict(sorted(counts.items()))}))
    return 0 if is_enough and not differing else 1


if __name__ == "__main__":
    sys.exit(main())
