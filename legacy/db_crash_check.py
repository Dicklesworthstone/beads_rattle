"""db_crash_check.py BR PORT WORK [STOPPER]: what is left of a tracker when the port is killed in the middle of a write.

    python3 -I legacy/db_crash_check.py "$BR" bazel-bin/tool/beads.o3 WORK

WORK is a new folder. br makes trackers there whose newest issues are in the WAL alone, as they are while another program has the
database open. In each the port runs one of COMMANDS and is killed before its Nth step, for N = 1, 2, .. until it comes to its end. On
Linux the steps are CALLS, and a step that was never hit is a failure. On macOS they are the renames and unlinks alone. Then br goes
on in one tracker, and the port in another that was treated the same. SQLite has to find the database whole, its issues have to be the
old ones or the new ones, the first list has to have every issue, a `create` has to work, the list after it has to have the new issue
too, and the program's `doctor` has to find nothing wrong. Without a kill both doctors have to find nothing wrong right after the
command. Prints each step that fails, and a JSON line last. The status is 1 if a step failed.

Each tracker is made in its place: br's engine knows a database by its device and inode, so doctor calls every copy a foreign one.
On Linux strace kills. On macOS STOPPER does, the library of macos/stop_at.c. This shows a killed program, not a power cut: what a
disk forgets, no kill shows.
"""
import collections
import concurrent.futures
import fcntl
import json
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys

COMMANDS = (  # a number stands for the id of the issue with that number
    ("update", 1, "--title", "Changed"),
    ("create", "One more"),
    ("close", 2),
    ("delete", 3, "--force"),
)
CALLS = "rename,renameat,renameat2,unlink,unlinkat,write,pwrite64,writev,ftruncate,fsync,fdatasync"
MOST = 200  # steps of one command
JOBS = 8

br, port, work = (os.path.abspath(word) for word in sys.argv[1:4])
stopper = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else None
work = pathlib.Path(work)
work.mkdir()
(work / "home").mkdir()
ENV = {"PATH": os.environ["PATH"], "HOME": str(work / "home"), "NO_COLOR": "1", "USER": "somebody"}
PROGRAMS = (("br", br), ("port", port))


def run(program, folder, *words, before=(), more=None):
    done = subprocess.run([*before, program, *words], cwd=folder, env={**ENV, **(more or {})}, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=120, check=False)
    return done.returncode, done.stdout, done.stderr


def rows(folder, end):
    """SQLite's own opinion of a copy of the database, and its issues"""
    look = folder.with_name(folder.name + end)
    shutil.copytree(folder / ".beads", look)
    con = sqlite3.connect(look / "beads.db")
    try:
        whole = [line for (line,) in con.execute("pragma integrity_check")]
        found = con.execute("select title, status from issues order by title").fetchall()
    except sqlite3.DatabaseError as error:
        return [str(error)], []
    finally:
        con.close()
    return whole, found


def listed(program, folder):
    status, out, err = run(program, folder, "list", "--all", "--limit", "0", "--json")
    if status != 0:
        return None, f"list ends with {status}: {(out + err).strip()[:200]}"
    said = json.loads(out)
    return {one["title"] for one in (said["issues"] if isinstance(said, dict) else said)}, ""


def create(folder, title):
    status, out, err = run(br, folder, "create", title, "--json")
    if status != 0:
        sys.exit(f"br create ends with {status}: {(out + err).strip()[:300]}")
    made = json.loads(out)
    return (made[0] if isinstance(made, list) else made)["id"]


def make(folder, command):
    """Makes a tracker with 33 issues in the database's file and three in its WAL alone. The command, with the ids of the first three.
    The other 30 are long, so that a table has many pages, and most of them aren't in the WAL. In a small tracker the WAL has every page
    with something in it: laid over the wrong file it still gives the old database, whole, and a wrong order of the steps shows
    nowhere."""
    folder.mkdir()
    run(br, folder, "init", "--prefix", "a")
    ids = {n: create(folder, f"Issue {n}") for n in range(1, 4)}
    page = folder / "long.md"
    page.write_text("\n".join(f"## Long {n}\n\n{f'Word {n}. ' * (900 if n % 10 == 0 else 90)}\n" for n in range(30)), encoding="utf-8")
    status, out, err = run(br, folder, "create", "--file", str(page))
    if status != 0:
        sys.exit(f"br create --file ends with {status}: {(out + err).strip()[:300]}")
    lease = next(one for one in (folder / ".beads").glob(".br-db-openers-*.lock") if "transition" not in one.name)
    with lease.open("r+") as peer:
        fcntl.flock(peer, fcntl.LOCK_SH)
        for n in range(3):
            create(folder, f"In the WAL {n}")
    wal = folder / ".beads/beads.db-wal"
    if not wal.exists() or wal.stat().st_size == 0:
        sys.exit("br left no WAL, so this would test nothing")
    return [ids.get(word, word) for word in command]


def traced(command, folder, *rule):
    """strace's lines beside what `run` gives"""
    log = folder.with_name(folder.name + ".calls")
    done = run(port, folder, *command, before=("strace", "-f", "-qq", "-o", str(log), "-e", f"trace={CALLS}", *rule))
    return done, log.read_text(encoding="utf-8", errors="replace").splitlines()


def undisturbed(command, folder):
    """What `run` gives, and on Linux each step, in order: the call, and which one of that call it is"""
    if stopper:
        return run(port, folder, *command), []
    done, lines = traced(command, folder)
    seen, steps = collections.Counter(), []
    for line in lines:
        if call := re.match(r"(?:\d+ +)?(\w+)\(", line):
            seen[call[1]] += 1
            steps.append((call[1], seen[call[1]]))
    return done, steps


def killed(command, folder, count, steps):
    """The status, and the call before which the port was stopped"""
    if stopper:
        status, _, err = run(port, folder, *command, more={"DYLD_INSERT_LIBRARIES": stopper, "STOP_AT": str(count)})
        said = re.findall(r"^stop_at: (.*)$", err, re.M)
    else:
        # strace counts each call by itself: `when=3` for all calls at once is the third rename or the third unlink, and passes over
        # the steps before whichever comes first.
        call, which = steps[count - 1] if count <= len(steps) else ("", 0)
        (status, _, _), lines = traced(command, folder, *(("-e", f"inject={call}:error=EIO:signal=SIGKILL:when={which}") if call else ()))
        # strace has no result for the call in which it killed the program
        said = [line for line in lines if line.endswith(" = ?")]
    return status, (said[-1].replace(str(folder), "") if said else "")


def health(name, folder):
    status, out, err = run(dict(PROGRAMS)[name], folder, "doctor")
    return [] if status == 0 else [f"{name} doctor ends with {status}: {(out + err).strip()[-300:]}"]


def after(name, folder, old, new):
    """What is wrong with the tracker for this program"""
    program, wrong = dict(PROGRAMS)[name], []
    whole, found = rows(folder, ".look")
    if whole != ["ok"]:
        wrong.append(f"SQLite: {whole[:2]}")
    if found not in (old, new):
        wrong.append(f"the database has neither the old issues nor the new ones: {found}")
    titles, why = listed(program, folder)
    # The command itself may rename the first issue, and delete the third
    if titles is None or not {title for title, _ in old} <= titles | {"Issue 1", "Issue 3"}:
        wrong.append(why or f"the list lacks issues: {sorted(titles)}")
    status, out, err = run(program, folder, "create", "After the kill", "--json")
    if status != 0:
        wrong.append(f"create ends with {status}: {(out + err).strip()[:200]}")
    titles, why = listed(program, folder)
    if titles is None or "After the kill" not in titles:
        wrong.append(why or "the list lacks the issue made after the kill")
    whole, _ = rows(folder, ".later")
    if whole != ["ok"]:
        wrong.append(f"SQLite after the create: {whole[:2]}")
    return wrong + health(name, folder)


def play_whole(at_command):
    """The issues before and after the command, what is wrong without a kill, and its steps"""
    place, command = at_command
    wrong, steps = [], []
    for name, _ in PROGRAMS:
        folder = work / f"whole-{place}-{name}"
        words = make(folder, command)
        _, old = rows(folder, ".before")
        (status, out, err), steps = undisturbed(words, folder)
        if status != 0:
            wrong.append(f"without a kill it ends with {status}: {(out + err).strip()[:300]}")
        _, new = rows(folder, ".after")
        wrong += [f"without a kill, {one}" for one in health(name, folder)]
    return old, new, wrong, steps


def play_stop(job):
    place, name, count, old, new, known = job
    folder = work / f"stop-{place}-{count}-{name}"
    status, step = killed(make(folder, COMMANDS[place]), folder, count, known)
    if not step:
        return "", ([] if status == 0 else [f"stop {count}: no kill, and the status is {status}"])
    return step, [f"stop {count}, before {step}, then {name}: {one}" for one in after(name, folder, old, new)]


failed, killings = 0, 0
with concurrent.futures.ThreadPoolExecutor(JOBS) as pool:
    wholes = list(pool.map(play_whole, enumerate(COMMANDS)))
    for at, (before_it, after_it, problems, known) in enumerate(wholes):
        steps, first = [], 1
        while first < MOST and "" not in steps:
            counts = range(first, first + JOBS // 2)
            jobs = [(at, name, count, before_it, after_it, known) for count in counts for name, _ in PROGRAMS]
            for stopped, found_wrong in pool.map(play_stop, jobs):
                steps.append(stopped)
                problems += found_wrong
            first += JOBS // 2
        stops = sum(1 for one in steps if one)
        if stops == 0 or "" not in steps:
            problems.append(f"killed {stops} times, and it never came to its end" if stops else "nothing was killed")
        if known and stops != len(known) * len(PROGRAMS):
            problems.append(f"killed {stops} times, for {len(known)} steps and {len(PROGRAMS)} programs")
        killings += stops
        failed += len(problems)
        print(f"{' '.join(str(word) for word in COMMANDS[at])}: killed {stops} times, {len(problems)} wrong")
        for problem in problems:
            print("  " + problem)
print(json.dumps({"commands": len(COMMANDS), "kills": killings, "wrong": failed}))
sys.exit(1 if failed else 0)
