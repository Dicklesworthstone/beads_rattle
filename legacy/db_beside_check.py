"""db_beside_check.py BR PORT WORK [SECONDS [ROUNDS]]: does the port lose what another program writes into the same database?

    python3 -I legacy/db_beside_check.py "$BR" bazel-bin/tool/beads.o3 WORK

The cases run one program at a time, and the database that they begin with is nobody else's. But people open `beads.db` with plain SQLite,
which knows nothing of `br`'s locks. WORK is a new folder, in no tracker. Six parts:

- quiet: plain SQLite has the database open (and has only opened it, has read, reads just now, or has written what is in the WAL alone)
  while the port runs one of COMMANDS. Then both go on: each has to see what the other wrote, in the same file, and SQLite finds it whole.
- behind: the power went after a commit of plain SQLite. The WAL has it, and the WAL's index, which nobody syncs, is from before it. A
  write of the port keeps it, as SQLite's own next one would.
- torn: plain SQLite was killed in the middle of a write without a WAL, and half of it is in the file. The port may refuse, but it shows
  and keeps nothing of it, and what SQLite puts back is what was there before.
- held: plain SQLite has the lock of the one that writes and keeps it, while `br` and the port each run one of BESIDE_HELD. Both end with the
  same status: what has nothing to write answers, and what has waits no longer than `br` does and then changes nothing.
- after: plain SQLite reads, so that what the port writes stays in the log, and then `br` writes. It has to end well, and the database is
  whole. Each page that the port takes from the list of free ones is in the log, also if its bytes stay what they were: `br` takes one that
  isn't for a hole (01-01: after an hour of `mixed_check.py` two things named a page, and nobody could write any more).
- storm: in each of ROUNDS (3) the port, `br` and two programs with plain SQLite write at once for SECONDS (15), and readers read. Each
  write that ended well is there once, also in `issues.jsonl` if it isn't SQLite's own, and none that failed is. All of the port's
  commands have to end well: nothing is wrong with the tracker. What `br` fails at is only counted.

The storm is a matter of chance: on 12-31 a fault of the port lost 1 in 100 of SQLite's commits there, and the other parts, 282 kills and
a replay of power cuts saw nothing. So look at the number of rows that SQLite wrote: some hundreds a round say something.
Prints what is wrong, and a JSON line last. The status is 1 if something is.
"""
import concurrent.futures
import json
import os
import pathlib
import random
import sqlite3
import struct
import subprocess
import sys
import threading
import time

COMMANDS = (  # @1 and @2 stand for the ids of two issues
    ("create", "Mine"),
    ("update", "@1", "--title", "Mine"),
    ("comments", "add", "@1", "Mine"),
    ("label", "add", "@1", "mine"),
    ("close", "@1", "--reason", "Mine"),
    ("dep", "add", "@1", "@2"),
    ("delete", "@2", "--force"),
    ("sync", "--flush-only", "--force"),
)
# Two are known to differ, and aren't here. `sync --import-only --force` and `--rebuild`: `br` puts another file in the place of the one that is
# being written (DISC-306). `sync --merge`: both fail, but `br` says what is wrong with the merge, if something is, before it asks for the lock.
BESIDE_HELD = (
    ("list", "--json"),
    ("show", "@1"),
    ("ready", "--json"),
    ("config", "list"),
    ("sync", "--status"),
    ("sync", "--flush-only"),
    ("sync", "--import-only"),
    ("sync", "--import-only", "--skip-invalid-records"),
    ("sync", "--reconcile"),
    ("doctor",),
    ("create", "Mine"),
    ("update", "@1", "--title", "Mine"),
    ("comments", "add", "@1", "Mine"),
    ("close", "@1"),
)
STATES = ("only open", "has read", "reads now", "has written")
TORN = """
import os, sqlite3, sys
it = sqlite3.connect(sys.argv[1], isolation_level=None)
it.execute("pragma cache_size = 2")
it.execute("begin immediate")
it.execute("update issues set title = 'TORN' || substr(title, 5)")
os.kill(os.getpid(), 9)
"""


def tracker(place, maker, env, count=12):
    """A tracker that MAKER makes at PLACE: its database, and the ids of its issues."""
    place.mkdir()
    for words in (["init", "--prefix", "zz"], *(["create", f"Title {i:02}", "--description", "d" * 700] for i in range(count))):
        subprocess.run([maker, *words], cwd=place, env=env, capture_output=True, check=True)
    db = place / ".beads/beads.db"
    it = sqlite3.connect(db)
    ids = [row[0] for row in it.execute("select id from issues order by title")]
    it.close()
    return db, ids


def quiet(job):
    """What is wrong after one command of the port beside an open connection."""
    place, maker, port, env, words, state = job
    db, ids = tracker(place, maker, env, 2)
    other = sqlite3.connect(db, isolation_level=None, timeout=20)
    if state == "reads now":
        other.execute("begin")
    if state in ("has read", "reads now"):
        other.execute("select count(*) from issues").fetchall()
    if state == "has written":
        other.execute("insert into config (key, value) values ('before', 'x')")
    inode = db.stat().st_ino
    line = [{"@1": ids[0], "@2": ids[1]}.get(word, word) for word in words]
    done = subprocess.run([port, *line], cwd=place, env=env, capture_output=True, text=True, timeout=120, check=False)
    if state == "reads now":
        other.execute("commit")
    wrong = [] if done.returncode == 0 else [f"status {done.returncode}: {done.stderr[:120]!r}"]
    if db.stat().st_ino != inode:
        wrong.append("another file has the database's place")
    query = ("select (select group_concat(title) from issues where status <> 'tombstone'), (select count(*) from comments), (select count(*) from labels), "
             "(select count(*) from dependencies), (select count(*) from issues where status = 'closed'), (select count(*) from dirty_issues)")
    try:
        seen = other.execute(query).fetchone()
        if line[0] != "sync" and seen == ("Title 00,Title 01", 0, 0, 0, 0, 0):
            wrong.append("the other program doesn't see what the port wrote")
        other.execute("insert into config (key, value) values ('after', 'x')")
        other.close()
    except sqlite3.Error as err:
        return [f"quiet, {state}, {' '.join(words)}: {one}" for one in (*wrong, f"the other program can't go on: {err}")]
    fresh = sqlite3.connect(db)
    if fresh.execute(query).fetchone() != seen:
        wrong.append("the port's write is gone after the other one's")
    wanted = {"after", "before"} if state == "has written" else {"after"}
    if {row[0] for row in fresh.execute("select key from config where key in ('before', 'after')")} != wanted:
        wrong.append("the other program's write is gone")
    said = fresh.execute("pragma integrity_check").fetchone()[0]
    if said != "ok":
        wrong.append(f"integrity_check: {said[:120]}")
    return [f"quiet, {state}, {' '.join(words)}: {one}" for one in wrong]


def behind(job):
    """What is wrong after a write of the port where the WAL has one more commit of plain SQLite than its index says."""
    place, maker, port, env, words = job
    db, ids = tracker(place, maker, env, 2)
    index = pathlib.Path(f"{db}-shm")
    it = sqlite3.connect(db, isolation_level=None)
    it.execute("pragma journal_mode = wal").fetchone()
    it.execute("insert into config (key, value) values ('first', 'x')")
    before = index.read_bytes()
    it.execute("insert into config (key, value) values ('last', 'x')")
    left = {end: pathlib.Path(f"{db}{end}").read_bytes() for end in ("", "-wal")}
    it.close()
    # What the power leaves of it: the program is gone, and never came to clean up. In the same files, whose numbers `br` notes
    for end, text in (*left.items(), ("-shm", before)):
        with open(f"{db}{end}", "r+b" if end == "" else "wb") as file:
            file.write(text)
            file.truncate()
    line = [{"@1": ids[0], "@2": ids[1]}.get(word, word) for word in words]
    done = subprocess.run([port, *line], cwd=place, env=env, capture_output=True, text=True, timeout=120, check=False)
    wrong = [] if done.returncode == 0 else [f"status {done.returncode}: {done.stderr[:120]!r}"]
    it = sqlite3.connect(db)
    kept = {row[0] for row in it.execute("select key from config where key in ('first', 'last')")}
    if kept != {"first", "last"}:
        wrong.append(f"a commit that the WAL had is gone: {', '.join(sorted({'first', 'last'} - kept))}")
    said = it.execute("pragma integrity_check").fetchone()[0]
    if said != "ok":
        wrong.append(f"integrity_check: {said[:120]}")
    return [f"behind, {' '.join(words)}: {one}" for one in wrong]


def torn(job):
    """What is wrong after one command of the port beside a hot journal."""
    place, maker, port, env, words = job
    db, ids = tracker(place, maker, env)
    it = sqlite3.connect(db, isolation_level=None)
    it.execute("pragma journal_mode = delete").fetchone()
    it.close()
    subprocess.run([sys.executable, "-I", "-c", TORN, str(db)], capture_output=True, check=False)
    if b"TORN" not in db.read_bytes() or not pathlib.Path(f"{db}-journal").stat().st_size:
        return [f"torn, {' '.join(words)}: the test made no torn database"]
    line = [{"@1": ids[0], "@2": ids[1]}.get(word, word) for word in words]
    done = subprocess.run([port, *line], cwd=place, env=env, capture_output=True, text=True, timeout=120, check=False)
    wrong = ["shows half a write"] if "TORN" in done.stdout else []
    if "TORN" in (place / ".beads/issues.jsonl").read_text(encoding="utf-8"):
        wrong.append("half a write is in issues.jsonl")
    it = sqlite3.connect(db)
    said = it.execute("pragma integrity_check").fetchone()[0]
    left = it.execute("select count(*), coalesce(sum(title like 'TORN%'), 0) from issues").fetchone()
    if said != "ok" or left[1] or left[0] < len(ids):
        wrong.append(f"afterwards {left[0]} issues, {left[1]} of them torn, integrity_check: {said[:120]}")
    return [f"torn, {' '.join(words)}: {one}" for one in wrong]


def held(job):
    """What is wrong after a command while plain SQLite has the lock of the one that writes, and doesn't let go of it."""
    place, br, port, env, words = job
    ended = []
    for name, program in (("br", br), ("port", port)):
        db, ids = tracker(pathlib.Path(f"{place}-{name}"), br, env, 2)
        # `tracker` has closed the database, and SQLite took the log away then. `br` begins a new one: without any it needs the lock even to
        # open the database, so it waits for nothing (DISC-317)
        subprocess.run([br, "comments", "add", ids[1], "Before"], cwd=db.parent.parent, env=env, capture_output=True, check=True)
        file = db.with_name("issues.jsonl")
        before = file.read_bytes()
        other = sqlite3.connect(db, isolation_level=None)
        other.execute("begin immediate")
        line = [{"@1": ids[0], "@2": ids[1]}.get(word, word) for word in words]
        began = time.monotonic()
        done = subprocess.run([program, *line, "--lock-timeout", "50"], cwd=db.parent.parent, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, timeout=120, check=False)
        ended.append((done.returncode, time.monotonic() - began, done.stderr[:120]))
        other.execute("rollback")
        titles = [row[0] for row in other.execute("select title from issues order by title")]
        other.close()
        is_changed = file.read_bytes() != before or titles != ["Title 00", "Title 01"]
    (br_status, br_time, _), (status, seconds, said) = ended
    wrong = [f"the port ends with {status} and br with {br_status}: {said!r}"] if status != br_status else []
    if status and is_changed:
        wrong.append("the port failed, and has changed something")
    if seconds > br_time + 10:
        wrong.append(f"the port takes {seconds:.0f} s and br {br_time:.0f}")
    return [f"held, {' '.join(words)}: {one}" for one in wrong]


def log_of(db):
    """The free pages as the last commit in the log leaves them, and the pages that the log has."""
    main, wal = db.read_bytes(), pathlib.Path(f"{db}-wal").read_bytes()
    pages, logged, some, at = {}, set(), {}, 32
    while at + 4120 <= len(wal) and wal[at + 8:at + 16] == wal[16:24]:
        number, count = struct.unpack(">II", wal[at:at + 8])
        some[number] = wal[at + 24:at + 4120]
        if count:
            pages.update(some)
            logged |= set(some)
            some = {}
        at += 4120

    def page(number):
        return pages.get(number) or main[(number - 1) * 4096:number * 4096]

    trunk, free = struct.unpack(">I", page(1)[32:36])[0], set()
    while trunk and trunk not in free:
        free.add(trunk)
        after, leaves = struct.unpack(">II", page(trunk)[:8])
        free |= set(struct.unpack(f">{leaves}I", page(trunk)[8:8 + 4 * leaves]))
        trunk = after
    return free, logged


def after_it(job):
    """Writes of `br` and the port that empty the log, chosen by SEED, and between them ones of the port that can't, since SQLite reads. Behind
    each of these `br` writes. Gives what is wrong, and how many there were."""
    place, br, port, env, seed = job
    place.mkdir()
    subprocess.run([br, "init", "--prefix", "zz"], cwd=place, env=env, capture_output=True, check=True)
    # So many that what `br` keeps of each line of the file (`jsonl_row_hashes`) fills some thirty pages, which move about
    ids, day = [f"zz-{number:04}" for number in range(1500)], "2026-09-01T00:00:00Z"
    lines = [{"id": one, "title": one, "status": "open", "priority": 2, "issue_type": "task", "created_at": day, "updated_at": day} for one in ids]
    (place / ".beads/issues.jsonl").write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    subprocess.run([br, "sync", "--import-only"], cwd=place, env=env, capture_output=True, check=True)
    db, rng, wrong = place / ".beads/beads.db", random.Random(seed), []

    def write(path):
        at, word = rng.choice(ids), f"w{rng.randrange(10 ** 9)}"
        words = rng.choice((["create", word], ["comments", "add", at, word], ["label", "add", at, word], ["update", at, "--title", word]))
        ran = subprocess.run([path, *words], cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
        if ran.returncode:
            wrong.append(f"{' '.join(words)} of {'br' if path == br else 'the port'} ended with {ran.returncode}: {ran.stderr[:160]!r}")
        return " ".join(words)

    for turn in range(20):
        for _ in range(rng.randrange(1, 4)):
            write(rng.choice((br, port)))
        reads = sqlite3.connect(db, isolation_level=None)
        reads.execute("begin")
        reads.execute("select count(*) from issues").fetchone()
        before, _ = log_of(db)
        words = write(port)
        after, logged = log_of(db)
        if bare := before - after - logged:
            wrong.append(f"{words} of the port takes {len(bare)} free pages that aren't in the log")
        write(br)
        reads.close()
        it = sqlite3.connect(db)
        said = it.execute("pragma integrity_check").fetchone()[0]
        it.close()  # beside one that stays open and a log of no bytes `br` says for 35 seconds that the database is busy
        if said != "ok":
            return [f"{place.name}, {turn}: {one}" for one in (*wrong, f"integrity_check: {said[:160]}")], turn + 1
    return [f"{place.name}: {one}" for one in wrong], 20


def storm(place, br, port, env, seconds):
    """What is wrong after all have written at once, and the counts."""
    db, ids = tracker(place, br, env, 1)
    end = time.monotonic() + seconds
    good, failed, rows, reads, lock = [], [], [], [], threading.Lock()

    def program(name, path, number):
        turn = 0
        while time.monotonic() < end:
            turn += 1
            word = f"{name}-{number}-{turn}-x"
            # A comment from standard input: a command that has to begin anew finds nothing more there
            line, given = (["create", word], None) if number % 2 else (["comments", "add", ids[0], "--file", "-"], word)
            ran = subprocess.run([path, *line], cwd=place, env=env, input=given, capture_output=True, text=True, check=False)
            with lock:
                (failed if ran.returncode else good).append((name, line[0], word, ran.returncode, ran.stderr[:120]))

    def plain(number):
        it = sqlite3.connect(db, isolation_level=None, timeout=60)
        turn = 0
        while time.monotonic() < end:
            turn += 1
            key = f"row-{number}-{turn}"
            if number:
                it.execute("insert into comments (issue_id, author, text, created_at) values (?, 'x', ?, '2026-12-31T00:00:00Z')", (ids[0], key))
            else:
                it.execute("insert into config (key, value) values (?, 'x')", (key,))
            rows.append(key)
            time.sleep(0.004)

    def reader(name, path):
        turn = 0
        lines = (["list", "--json"], ["show", ids[0]], ["ready", "--json"], ["sync", "--status"], ["comments", "list", ids[0], "--json"])
        while time.monotonic() < end:
            line = lines[turn % len(lines)]
            turn += 1
            ran = subprocess.run([path, *line], cwd=place, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
            with lock:
                reads.append((name, line[0], ran.returncode, ran.stderr[:120]))

    threads = [threading.Thread(target=program, args=("port", port, number)) for number in range(4)]
    threads += [threading.Thread(target=program, args=("br", br, 1))] + [threading.Thread(target=plain, args=(number,)) for number in range(2)]
    threads += [threading.Thread(target=reader, args=one) for one in (("port", port), ("br", br))]
    for one in threads:
        one.start()
    for one in threads:
        one.join()
    it = sqlite3.connect(db)
    titles = [row[0] for row in it.execute("select title from issues")]
    comments = [row[0] for row in it.execute("select text from comments")]
    keys = {row[0] for row in it.execute("select key from config union all select text from comments")}
    lines = [json.loads(line) for line in (place / ".beads/issues.jsonl").read_text(encoding="utf-8").splitlines()]
    texts = [line["title"] for line in lines] + [one["text"] for line in lines for one in line.get("comments", [])]
    lost = [key for key in rows if key not in keys]
    wrong = [f"{len(lost)} of {len(rows)} commits of plain SQLite are gone, such as {lost[0]}"] if lost else []
    for name, kind, word, _, _ in good:
        stored = (titles if kind == "create" else comments).count(word)
        if (stored, texts.count(word)) != (1, 1):
            wrong.append(f"{kind} {word} of {name} ended well, and is {stored} times in the database and {texts.count(word)} times in the file")
    wrong += [f"{kind} {word} of {name} failed, and is there" for name, kind, word, _, _ in failed if word in titles + comments + texts]
    wrong += [f"{kind} of the port ended with {status}: {said!r}" for name, kind, _, status, said in failed if name == "port"]
    wrong += [f"{kind} of the port ended with {status}: {said!r}" for name, kind, status, said in reads if name == "port" and status]
    said = it.execute("pragma integrity_check").fetchone()[0]
    if said != "ok":
        wrong.append(f"integrity_check: {said[:120]}")
    counts = {"sqlite": len(rows), "lost": len(lost), "port_reads": sum(one[0] == "port" for one in reads)}
    counts |= {f"{name}_writes": sum(one[0] == name for one in good) for name in ("port", "br")}
    counts["br_failed"] = sum(one[0] == "br" for one in failed) + sum(one[0] == "br" and one[2] != 0 for one in reads)
    return [f"{place.name}: {one}" for one in wrong], counts


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    br, port, work = (os.path.abspath(word) for word in sys.argv[1:4])
    seconds, rounds = (int(word) for word in (*sys.argv[4:6], *("15", "3")[len(sys.argv[4:6]):]))
    work = pathlib.Path(work)
    # `init` takes the lock of the nearest tracker above its folder, and leaves its waiters' folder there
    if above := [str(up) for up in work.resolve().parents if (up / ".beads").exists() or (up / "_beads").exists()]:
        sys.exit(f"error: WORK must not be below a folder with a tracker, and this one is below {above[0]}")
    (work / "home").mkdir(parents=True)
    env = {"HOME": str(work / "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    makers = {"br": br, "port": port}
    still = [(work / f"quiet-{name}-{i}-{k}", maker, port, env, words, state)
             for name, maker in makers.items() for i, words in enumerate(COMMANDS) for k, state in enumerate(STATES)]
    halves = [(work / f"torn-{name}-{i}", maker, port, env, words)
              for name, maker in makers.items() for i, words in enumerate((("list", "--json"), ("show", "@1"), *COMMANDS))]
    after = [(work / f"behind-{name}-{i}", maker, port, env, words) for name, maker in makers.items() for i, words in enumerate(COMMANDS)]
    shut = [(work / f"held-{i}", br, port, env, words) for i, words in enumerate(BESIDE_HELD)]
    wrong, total = [], {}
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for part, jobs in ((quiet, still), (behind, after), (torn, halves), (held, shut)):
            for found in pool.map(part, jobs):
                wrong += found
        behind_it = 0
        for found, count in pool.map(after_it, [(work / f"after-{seed}", br, port, env, seed) for seed in range(8)]):
            wrong += found
            behind_it += count
    for number in range(rounds):
        found, counts = storm(work / f"storm-{number}", br, port, env, seconds)
        wrong += found
        total = {name: total.get(name, 0) + count for name, count in counts.items()}
    for one in wrong:
        print(one)
    print(json.dumps({"verdict": "FAIL" if wrong else "PASS", "quiet": len(still), "behind": len(after), "torn": len(halves), "held": len(shut), "after": behind_it, "storms": rounds, **total, "wrong": len(wrong)}))
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
