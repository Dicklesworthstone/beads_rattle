"""db_crash_check.py BR PORT WORK [STOPPER]: what is left of a tracker when the port is killed in the middle of a write.

    python3 -I legacy/db_crash_check.py "$BR" bazel-bin/tool/beads.o3 WORK

WORK is a new folder. br makes trackers there whose newest issues are in the WAL alone, as they are while another program has the
database open. In each the port runs one of COMMANDS and is killed before its Nth step, for N = 1, 2, .. until it comes to its end. On
Linux the steps are CALLS, each call counted by itself, and one that was never hit is a failure. On macOS they are the renames and unlinks alone. Then br goes
on in one tracker, and the port in another that was treated the same. SQLite has to find the database whole, its issues have to be the
old ones or the new ones, the first list has to have every issue, a `create` has to work, the list after it has to have the new issue
too, and the program's `doctor` has to find nothing wrong. Without a kill both doctors have to find nothing wrong right after the
command. A merge or a reconcile runs once more right after the kill, and has to end with the change that was made here and with the peer's:
a merge that writes the file before the database takes the old rows for changes then, and undoes the peer's. Where `br` refuses it once for
a commit that the WAL's index didn't tell it of (ONCE), it is asked again, and the JSON line says how often. Prints each step that fails, and
that line last. The status is 1 if a step failed.

Each tracker is made in its place: br's engine knows a database by its device and inode, so doctor calls every copy a foreign one.
On Linux strace kills. On macOS STOPPER does, the library of macos/stop_at.c. This shows a killed program, not a power cut: what a
disk forgets, no kill shows.
"""
import concurrent.futures
import datetime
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
    ("sync", "--merge"),
    ("sync", "--reconcile"),
    ("sync", "--import-only", "--force"),  # which puts a new file in the database's place
)
OURS, THEIRS = "Changed here", "Changed by a peer"  # what a `sync` finds: the first in the database alone, the second in the file alone
CALLS = "rename,renameat,renameat2,unlink,unlinkat,write,pwrite64,writev,ftruncate,fsync,fdatasync"
MOST = 200  # steps of one call in one command
AT_ONCE = 4
JOBS = max(4, min(24, (os.cpu_count() or 8) // 3))

br, port, work = (os.path.abspath(word) for word in sys.argv[1:4])
stopper = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else None
work = pathlib.Path(work)
# `init` takes the lock of the nearest tracker above its folder, and leaves its waiters' folder there
if above := [str(up) for up in work.resolve().parents if (up / ".beads").exists() or (up / "_beads").exists()]:
    sys.exit(f"error: WORK must not be below a folder with a tracker, and this one is below {above[0]}")
work.mkdir()
(work / "home").mkdir()
ENV = {"PATH": os.environ["PATH"], "HOME": str(work / "home"), "NO_COLOR": "1", "USER": "somebody"}
PROGRAMS = (("br", br), ("port", port))


# What `br` says where the kill came after the frames of a commit were in the WAL, and before the WAL's index said so, a moment that
# SQLite's own writes have, too: it plans by the index, then its engine finds the frames, and it changes nothing. The next run has them
# from the beginning. Only this is asked twice, and counted.
ONCE = ("Database changed after sync merge planning", "database or JSONL changed between plan and apply")
TWICE = []


def is_joining(command):
    """Whether the command has to bring together what changed here and what a peer changed"""
    return command[0] == "sync" and "--import-only" not in command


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


def done_by_br(folder, *words):
    status, out, err = run(br, folder, *words)
    if status != 0:
        sys.exit(f"br {' '.join(words)} ends with {status}: {(out + err).strip()[:300]}")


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
    is_sync = is_joining(command)
    if is_sync:
        done_by_br(folder, "sync", "--merge", "--force-db")  # which makes the base that a merge compares with
    lease = next(one for one in (folder / ".beads").glob(".br-db-openers-*.lock") if "transition" not in one.name)
    with lease.open("r+") as peer:
        fcntl.flock(peer, fcntl.LOCK_SH)
        for n in range(3):
            create(folder, f"In the WAL {n}")
        if is_sync:
            done_by_br(folder, "update", ids[1], "--title", OURS, "--no-auto-flush")
    wal = folder / ".beads/beads.db-wal"
    if not wal.exists() or wal.stat().st_size == 0:
        sys.exit("br left no WAL, so this would test nothing")
    if is_sync:
        file = folder / ".beads/issues.jsonl"
        said = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
        for issue in said:
            if issue["id"] == ids[2]:
                issue.update(title=THEIRS, updated_at=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ"))
        file.write_text("".join(json.dumps(issue, ensure_ascii=False, separators=(",", ":")) + "\n" for issue in said), encoding="utf-8")
    return [ids.get(word, word) for word in command]


def traced(command, folder, *rule):
    """strace's lines beside what `run` gives"""
    log = folder.with_name(folder.name + ".calls")
    done = run(port, folder, *command, before=("strace", "-f", "-qq", "-o", str(log), "-e", f"trace={CALLS}", *rule))
    return done, log.read_text(encoding="utf-8", errors="replace").splitlines()


def undisturbed(command, folder):
    """What `run` gives, and the system calls that are its steps. On macOS the stopper counts them all as one"""
    if stopper:
        return run(port, folder, *command), {"step"}
    done, lines = traced(command, folder)
    return done, {call[1] for line in lines if (call := re.match(r"(?:\d+ +)?(\w+)\(", line))}


def killed(command, folder, call, count):
    """The status, and the step before which the port was stopped, the count-th of this call"""
    if stopper:
        status, _, err = run(port, folder, *command, more={"DYLD_INSERT_LIBRARIES": stopper, "STOP_AT": str(count)})
        said = re.findall(r"^stop_at: (.*)$", err, re.M)
    else:
        # One call at a time, since strace counts each by itself: `when=3` for several at once is the third rename or the third unlink,
        # and passes over the steps before whichever comes first.
        (status, _, _), lines = traced(command, folder, "-e", f"inject={call}:error=EIO:signal=SIGKILL:when={count}")
        # strace has no result for the call in which it killed the program
        said = [line for line in lines if line.endswith(" = ?")]
    return status, (said[-1].replace(str(folder), "") if said else "")


def health(name, folder, command):
    program, wrong = dict(PROGRAMS)[name], []
    if (folder / ".beads/beads.base.jsonl").exists():  # doctor warns of one that is older than the file, as it is after each later write
        status, out, err = run(program, folder, "sync", "--merge")
        wrong += [f"{name} sync --merge at last ends with {status}: {(out + err).strip()[:300]}"] if status != 0 else []
    status, out, err = run(program, folder, "doctor")
    lines = [line for line in (out + err).splitlines() if not line.startswith("OK")]
    if "--force" in command and command[0] == "sync":  # it keeps the old database, and doctor warns of that, also after `br`'s own
        lines = [line for line in lines if line.strip() and not line.startswith(("br doctor", "HEALTH", "ENGINE", "WARN db.recovery_artifacts:"))]
        status = status if lines or status > 1 else 0
    said = " ".join(lines)
    return wrong + ([f"{name} doctor ends with {status}: {said[-300:]}"] if status != 0 else [])


def again(program, folder, command):
    """What the same `sync` leaves out when it runs once more: it has to end with both changes, whatever the kill left it"""
    status, out, err = run(program, folder, *command)
    if status != 0 and program == br and any(said in out + err for said in ONCE):
        TWICE.append(folder.name)
        status, out, err = run(program, folder, *command)
    if status != 0:
        return [f"{' '.join(command)} again ends with {status}: {(out + err).strip()[:300]}"]
    places = {"the database": {title for title, _ in rows(folder, ".again")[1]}}
    if "--merge" in command:
        places["the file"] = {json.loads(line)["title"] for line in (folder / ".beads/issues.jsonl").read_text(encoding="utf-8").splitlines()}
    return [f"{' '.join(command)} again: {place} lost what was {title.lower()}"
            for place, titles in places.items() for title in (OURS, THEIRS) if title not in titles]


def after(name, folder, command, old, new):
    """What is wrong with the tracker for this program"""
    program, wrong = dict(PROGRAMS)[name], []
    whole, found = rows(folder, ".look")
    if whole != ["ok"]:
        wrong.append(f"SQLite: {whole[:2]}")
    if found not in (old, new):
        wrong.append(f"the database has neither the old issues nor the new ones: {found}")
    if is_joining(command):
        wrong += again(program, folder, command)
    titles, why = listed(program, folder)
    # What the command itself doesn't rename or delete
    if titles is None or not {title for title, _ in old} & {title for title, state in new if state != "tombstone"} <= titles:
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
    return wrong + health(name, folder, command)


def play_whole(at_command):
    """The issues before and after the command, what is wrong without a kill, and the calls that are its steps"""
    place, command = at_command
    wrong, calls = [], set()
    for name, _ in PROGRAMS:
        folder = work / f"whole-{place}-{name}"
        words = make(folder, command)
        _, old = rows(folder, ".before")
        (status, out, err), found = undisturbed(words, folder)
        calls |= found
        if status != 0:
            wrong.append(f"without a kill it ends with {status}: {(out + err).strip()[:300]}")
        _, new = rows(folder, ".after")
        if is_joining(command):
            wrong += [f"without a kill, {one}" for one in again(dict(PROGRAMS)[name], folder, command)]
        wrong += [f"without a kill, {one}" for one in health(name, folder, command)]
    return old, new, wrong, sorted(calls)


def play_stop(job):
    place, call, count, name, old, new = job
    folder = work / f"stop-{place}-{call}-{count}-{name}"
    status, step = killed(make(folder, COMMANDS[place]), folder, call, count)
    if not step:
        return "", ([] if status == 0 else [f"{call} {count}: no kill, and the status is {status}"])
    return step, [f"{call} {count}, before {step}, then {name}: {one}" for one in after(name, folder, COMMANDS[place], old, new)]


def play_command(at_command):
    """How often the port was killed in this command, for each call, and what was wrong"""
    before_it, after_it, problems, calls = play_whole(at_command)
    # The steps of a call may be one more or less from run to run, as a backup of the file is due or not. So each call goes on until a
    # count that no run comes to: then every step before it was hit, whichever there were.
    stops, going, first = dict.fromkeys(calls, 0), calls, 1
    while going and first < MOST:
        last = first + AT_ONCE - 1
        jobs = [(at_command[0], call, count, name, before_it, after_it)
                for call in going for count in range(first, last + 1) for name, _ in PROGRAMS]
        beyond = set()
        for (_, call, count, *_), (stopped, found_wrong) in zip(jobs, STOPS.map(play_stop, jobs)):
            stops[call] += bool(stopped)
            problems += found_wrong
            if stopped and count == last:
                beyond.add(call)
        going, first = sorted(beyond), last + 1
    problems += [f"{call}: it never came to its end" for call in going]
    problems += [f"{call}: nothing was killed" for call, kills in stops.items() if not kills]
    return stops, problems if stops else problems + ["it has no steps"]


failed, killings = 0, 0
with concurrent.futures.ThreadPoolExecutor(JOBS) as STOPS, concurrent.futures.ThreadPoolExecutor(len(COMMANDS)) as whole_ones:
    for command_, (kills_of, wrong_ones) in zip(COMMANDS, whole_ones.map(play_command, enumerate(COMMANDS))):
        killings += sum(kills_of.values())
        failed += len(wrong_ones)
        each = ", ".join(f"{call} {kills}" for call, kills in kills_of.items())
        print(f"{' '.join(str(word) for word in command_)}: killed {sum(kills_of.values())} times ({each}), {len(wrong_ones)} wrong")
        for problem in wrong_ones:
            print("  " + problem)
print(json.dumps({"commands": len(COMMANDS), "kills": killings, "wrong": failed, "br_asked_twice": len(TWICE)}))
sys.exit(1 if failed else 0)
