#!/usr/bin/env python3
"""The original as a filter, and the port in the same shell: issues.jsonl on standard input, the answer on standard output.

    python3 -I legacy/oracle.py BR CLOCK [@WORD..] ARGS...     for instance: ... ready --json --limit 3
    python3 -I legacy/oracle.py --port PORT [@WORD..] ARGS...

BR is the pinned binary. CLOCK is legacy/fixed_clock.so, which makes `br` believe that it is
always NOW, below. Both are arguments, so that golden-capture.sh stores their hashes. PORT gets `--now NOW` instead.

`ready` and `blocked` run `br` with --no-db. All others run as people run them, with a database: in a new folder for each
call, so that the database holds what the file says and nothing older. The port always gets a new folder, and so does a
call with @bundle or @in, whose files another call may not find.

Words before the command, for both:
    @NAME=VALUE   an environment variable that `br` reads: as ENVIRONMENT, below, says. The value may not begin with `/`
                  or hold `..`, since some name a place for `br`'s files. A value that begins with `hex:` is its bytes in
                  hex, so that it needn't be UTF-8. A path in one (HOME, PATH, TMPDIR, XDG_CACHE_HOME, GIT_CONFIG_GLOBAL…)
                  counts from the folder that `br` starts in, so it stays in the case's. `@HOME=REL` gives the case a home
                  of its own there, and a path of the bundle that begins with `~/` is in it. Without it, HOME, PATH and TZ
                  are as below
    @bundle       standard input is a JSON object of files in the folder (path to text), instead of issues.jsonl alone,
                  such as .beads/config.yaml, or a .git that makes the folder a git worktree. A text that begins with
                  `hex:` is the file's bytes in hex, as after a write: so a file needn't be UTF-8, and `zhex:` the hex of
                  its bytes compressed by zlib, for a large file such as a database. One that begins with
                  `stored:` is a file of a database that `br` made (`stored`, below), and `|AT=HEX` behind it
                  puts other bytes at that place, or, with none, ends the file there. A path that begins
                  with `~/` is in a home folder of the call's own, instead of the shared one. `link:PATH` makes
                  a symbolic link to a path that counts from the link's folder, and stays in the case's. `hard:NAME` makes
                  the path a second name of the file NAME of the bundle, in the same folder. `fifo:` makes a named pipe
                  that nothing writes to, which a program that reads it waits on. `mode:444:` before
                  a text gives the file that mode, and as the text of a path that ends with `/`, the folder. `old:` before
                  a text gives the file the date 2001-01-01, as of a lock that somebody left. `group:` before one of these gives
                  it to another group of the user's, which has to be in two
    @tty          standard output is a terminal, a new pseudo-terminal, which turns each `\n` into `\r\n`
    @stdin=TEXT   what the program reads from standard input, which is empty otherwise; `hex:` as above. Not with @tty
    @in=FOLDER    the program runs in this folder below the one with .beads. It is made if no file of the bundle did
    @clock=TIME   seconds since 1970 instead of NOW, and perhaps a dot and up to nine digits: NOW has no fraction, a real clock has

After a command that writes, a byte 0x1e and one line of JSON follow the answer: every file in the folder, as
[path, mode, text], or [path, "link", where to], but those of the database (DATABASE, below, or the one that
.beads/metadata.json names): the port has none (DISC-018). A lock's name with the hash of the folder's path in it shows
`<path-hash>` there, so that all runs agree, and a name with a wrong hash stays. A path of a @bundle may have it too, and
then it becomes this folder's hash.

It adds no behavior, with one exception, which is DISC-001: when `br` refuses its input, this
prints nothing but the files and exits with 7, whatever `br` printed and whichever status it chose. A panic of `br`, which
aborts with signal 6, is such a refusal; another signal is an error of the oracle.
A wrong command line stays status 2, also without its text. `br` has status 2 for a failing database, too, and then
it reports an error, as JSON or on standard error. That is a refusal. Status 5 of `dep cycles` is an answer in each
format: there are cycles. It is also the status of a file that is refused, and then `br` reports an error, too.
Status 3 of `close` is an answer where it closed some of the issues and skipped the others. Where it closed none, it is a refusal.
Of the commands that aren't in SETTLED each status from 1 to 99 but 2 is an answer, if `br` reports no error: `lint` has one for
findings. In their answers the folder's path shows as `<folder>`, its name as `<name>`, and the home folder as `<home>`.

With ORACLE_SAY in the environment this prints what the program says on standard error, for a person who looks at one case.

ORACLE_WS names the folder for all this, /var/tmp/beads-rattle if it isn't set: the folder of the goldens' capture, which some of them
show. Calls of `ready` and `blocked` share its folder `shared`, and wait for each other.
Both programs look for `.beads` upwards from where they run, so a tracker above the call's folder could answer for a case that
has none. The oracle refuses to run where there is one.
"""
import base64
import contextlib
import fcntl
import gzip
import hashlib
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import zlib

NOW = "1790000000"  # 2026-09-21T14:13:20Z
# Where cases run without ORACLE_WS: the folder of the goldens' capture. br lays its panels out with the case folder's real path and
# wraps some, so a golden can hold this folder's name (started_hist_list_tty does). /var/tmp has no tracker above it.
WORKSPACE = "/var/tmp/beads-rattle"
WITHOUT_DATABASE = ("ready", "blocked")
WRITES = (("comments", "add"), ("update",), ("close",), ("reopen",), ("create",), ("q",), ("dep", "add"), ("dep", "remove"),
          ("label", "add"), ("label", "remove"), ("sync",), ("delete",), ("defer",), ("undefer",), ("label", "rename"), ("dep", "import"),
          ("epic", "close-eligible"), ("gate", "report"), ("init",), ("agents",), ("history", "restore"), ("history", "prune"),
          ("audit", "record"), ("audit", "label"), ("capacity", "exempt"), ("capacity", "renew"), ("capacity", "revoke"),
          ("config", "set"), ("config", "delete"), ("config", "edit"), ("query", "save"), ("query", "delete"), ("doctor",), ("completions",),
          ("upgrade",), ("changelog",))
OLD = 978307200  # 2001-01-01
# The commands whose nonzero status was looked at one by one, below. Of the others each status without an error is an answer.
SETTLED = ("ready", "blocked", "show", "list", "comments", "search", "sync", "update", "close", "reopen", "create")
SETTLED_DEP = ("cycles", "add", "remove")
ENVIRONMENT = re.compile(r"USER|LOGNAME|USERNAME|NO_COLOR|TERM|TOON_DEFAULT_FORMAT|FSQLITE_TRUSTED_UNIX_(DATABASE|GID)|"
                         r"TZ|COLUMNS|HOME|PATH|TMPDIR|XDG_CACHE_HOME|GIT_CONFIG_(SYSTEM|GLOBAL|NOSYSTEM)|"
                         r"(BD|BEADS|BR)_[A-Za-z0-9_.-]*")
DATABASE = re.compile(r"\.beads/(beads\.db.*|\.br_recovery(/.*)?|\.br-db-openers-[0-9a-f]{24}(\.transition)?\.lock|\.sync\.lock)")
LOCKS = {"jsonl": (b"beads-rust-jsonl-write-authority-v1\0", ".beads/issues.jsonl", ".br-jsonl-write-%s.lock"),
         "db": (b"beads-rust-database-write-authority-v1\0", ".beads/beads.db", ".br-db-write-%s.lock"),
         "openers": (b"beads-rust-database-openers-v1\0", ".beads/beads.db", ".br-db-openers-%s.lock"),
         "transition": (b"beads-rust-database-openers-v1\0", ".beads/beads.db", ".br-db-openers-%s.transition.lock"),
         "base": (b"beads-rust-jsonl-write-authority-v1\0", ".beads/beads.base.jsonl", ".br-jsonl-write-%s.lock")}


@contextlib.contextmanager
def only_one(ws):
    place = os.path.join(ws, "shared")
    os.makedirs(place, exist_ok=True)
    with open(os.path.join(ws, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield place


def tracker_above(ws):
    """A tracker in the workspace or in a folder above it, as `br` looks for one (discover_beads_dir), or None."""
    here = os.path.realpath(ws)
    while True:
        for name in (".beads", "_beads"):
            if os.path.isdir(os.path.join(here, name)):
                return os.path.join(here, name)
        if os.path.dirname(here) == here:
            return None
        here = os.path.dirname(here)


def command_words(args):
    """The command and its subcommand, as clap finds them: past options, such as a global option before the command,
    and past the values of br's three global options that take one in the next word. With the aliases of cli/mod.rs."""
    words, i = [], 0
    while i < len(args) and len(words) < 2:
        word = args[i]
        if word == "--":
            break
        if word.startswith("-") and word != "-":
            i += 2 if word in ("--db", "--actor", "--lock-timeout") else 1
            continue
        words.append({"comment": "comments"}.get(word, word) if not words
                     else {"rm": "remove"}.get(word, word) if words == ["dep"] else word)
        i += 1
    return tuple(words)


def writes(args):
    found = command_words(args)
    return any(found[:len(words)] == words for words in WRITES)


def is_settled(args):
    found = command_words(args)
    return found[:1] == ("dep",) and found[1:2] and found[1] in SETTLED_DEP or found[:1] and found[0] in SETTLED


def named(place, key, usual):
    """The file in `.beads` that metadata.json names under this key, if it isn't the usual one: `br` uses it (Metadata::load)."""
    try:
        with open(os.path.join(place, ".beads", "metadata.json"), "rb") as f:
            name = json.loads(f.read()).get(key)
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(name, str) or not name.strip() or name == usual or "/" in name:
        return None
    return ".beads/" + name


def named_database(place):
    return named(place, "database", "beads.db")


def lock_names(place):
    """The names that `br` gives the locks of this folder, from src/sync/mod.rs, with the database and the file that
    metadata.json names too."""
    real = os.path.realpath(place)
    names = {}
    locks = list(LOCKS.values())
    for usual, other in ((".beads/beads.db", named_database(place)),
                         (".beads/issues.jsonl", named(place, "jsonl_export", "issues.jsonl"))):
        if other:
            locks += [(tag, other, form) for tag, path, form in LOCKS.values() if path == usual]
    for tag, path, form in locks:
        digest = hashlib.sha256(tag + os.path.join(real, path).encode()).hexdigest()[:24]
        names[".beads/" + form % digest] = ".beads/" + form % ("<base-hash>" if path == ".beads/beads.base.jsonl" else "<path-hash>")
    return names


def is_database_file(place, path):
    """Whether a path is a file of a database, in any `.beads` folder: `br` writes the main checkout's in a git worktree."""
    parts = path.rstrip("/").split("/")
    if ".beads" not in parts:
        return False
    at = len(parts) - 1 - parts[::-1].index(".beads")
    inner = "/".join(parts[at:])
    other = named_database(os.path.join(place, *parts[:at]))
    return bool(DATABASE.fullmatch(inner)) or bool(other and inner.startswith(other))


def modes_in(place):
    """The mode of each file and folder. Then makes all of them readable, for files_in."""
    modes = {}
    for root, folders, files in os.walk(place):
        for name in folders + files:
            full = os.path.join(root, name)
            found = os.lstat(full).st_mode
            if stat.S_ISLNK(found):
                continue
            modes[full] = found & 0o7777
            needed = 0o700 if stat.S_ISDIR(found) else 0o400
            if found & needed != needed:
                os.chmod(full, modes[full] | needed)
    return modes


def files_in(place):
    modes = modes_in(place)
    names = {}
    for root, folders, _ in os.walk(place):
        if ".beads" in folders:
            prefix = os.path.relpath(root, place)
            prefix = "" if prefix == "." else prefix + "/"
            names.update({prefix + mine: prefix + shown for mine, shown in lock_names(root).items()})
    found = []
    for root, folders, files in os.walk(place):
        folders.sort()
        for name in sorted(files) + [folder + "/" for folder in folders]:
            full = os.path.join(root, name.rstrip("/"))
            path = os.path.relpath(full, place) + ("/" if name.endswith("/") else "")
            if is_database_file(place, path):
                continue
            if os.path.islink(full):
                found.append([names.get(path.rstrip("/"), path.rstrip("/")), "link", os.readlink(full)])
                continue
            mode = "%o" % modes[full]
            if name.endswith("/"):
                found.append([names.get(path[:-1], path[:-1]) + "/", mode, None])
                continue
            if stat.S_ISFIFO(os.lstat(full).st_mode):  # reading it would wait for a writer
                found.append([names.get(path, path), mode, "fifo:"])
                continue
            with open(full, "rb") as f:
                data = f.read()
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                text = "hex:" + data.hex()
            found.append([names.get(path, path), mode, text])
    return sorted(found)


def stored(name):
    """The file `KIND/NAME@SUM` of databases/databases.json. SUM begins the SHA-256 of its bytes in hex, so that a case, and
    with it its golden, is another one as soon as the file is."""
    name, _, expected = name.partition("@")
    kind, _, file = name.partition("/")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "databases", "databases.json"), encoding="utf-8") as f:
        data = gzip.decompress(base64.b64decode(json.load(f)[kind][file].removeprefix("gz:"), validate=True))
    if len(expected) < 8 or not hashlib.sha256(data).hexdigest().startswith(expected):
        sys.exit(f"oracle: the database file {name} isn't the one of the case")
    return data


def terminal(command, place, env):
    """Runs the command with a new pseudo-terminal of 24 rows and 80 columns as standard output: what it printed there,
    and its status."""
    import struct
    import termios
    master, slave = os.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(command, cwd=place, env=env, stdin=subprocess.DEVNULL, stdout=slave, stderr=errors)
        os.close(slave)
        chunks = []
        while True:
            try:
                data = os.read(master, 65536)
            except OSError:  # EIO: nobody holds the terminal any longer
                break
            if not data:
                break
            chunks.append(data)
        os.close(master)
        status = process.wait()
        errors.seek(0)
        return subprocess.CompletedProcess(command, status, b"".join(chunks), errors.read())


def reports_error(run):
    """Whether `br` reports an error: a JSON object with `error` on standard output, or a line `Error:` on standard error."""
    try:
        answer = json.loads(run.stdout)
    except ValueError:
        answer = None
    return isinstance(answer, dict) and "error" in answer or any(
        line.startswith(b"Error:") for line in run.stderr.splitlines())


def is_partly_closed(run):
    """Whether `br close` closed some of the issues, and says so in its error: as JSON on standard output, where a title has its
    quotes escaped, or as a line on standard error."""
    return b'"code": "CLOSE_INCOMPLETE"' in run.stdout or any(
        line.startswith(b"Error: Partially applied: ") for line in run.stderr.splitlines())


def main():
    if sys.argv[1:2] == ["--port"]:
        program, clock, rest = os.path.abspath(sys.argv[2]), None, sys.argv[3:]
    else:
        program, clock, rest = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
    words = []
    while rest and rest[0].startswith("@"):
        words.append(rest.pop(0))
    args = rest
    ws = os.path.abspath(os.environ.get("ORACLE_WS") or WORKSPACE)
    os.makedirs(os.path.join(ws, "home"), exist_ok=True)
    above = tracker_above(ws)
    if above:
        sys.exit(f"oracle: {above} would answer for a case without a tracker. Set ORACLE_WS to a folder below none.")
    env = {"HOME": os.path.join(ws, "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    bundle = None
    tty = False
    given = None
    inside = "."
    now = NOW
    set_here = set()
    for word in words:
        name, _, value = word[1:].partition("=")
        if ENVIRONMENT.fullmatch(name) and "=" in word:
            if value.startswith("hex:"):
                value = bytes.fromhex(value[4:])
            if value[:1] in ("/", b"/") or (".." if isinstance(value, str) else b"..") in value:
                sys.exit(f"oracle: {name} may not leave the folder")
            env[name] = value
            set_here.add(name)
        elif word == "@bundle":
            bundle = json.loads(sys.stdin.buffer.read())
        elif word == "@tty":
            tty = True
        elif name == "stdin" and "=" in word:
            given = bytes.fromhex(value[4:]) if value.startswith("hex:") else value.encode("utf-8")
        elif name == "in" and value and not value.startswith("/") and ".." not in value.split("/"):
            inside = value
        elif name == "clock" and re.fullmatch(r"[0-9]+(\.[0-9]{1,9})?", value):
            now = value
        else:
            sys.exit(f"oracle: unknown word {word}")
    if tty and given is not None:
        sys.exit("oracle: @stdin doesn't go with @tty")
    if clock:
        if not os.path.isfile(clock):
            sys.exit(f"oracle: no {clock}. Build it from fixed_clock.c: the loader skips a missing one, and `br` has today's clock.")
        env.update({"LD_PRELOAD": clock, "FIXED_CLOCK": now})
    no_db = clock is not None and not (args and args[0] not in WITHOUT_DATABASE)
    fresh = not no_db or bundle is not None or inside != "."
    os.umask(0o022)
    if bundle is None:
        bundle = {".beads/issues.jsonl": sys.stdin.buffer.read(), ".beads/config.yaml": b"issue_prefix: zz\n"}
    homed = any(path.startswith("~/") for path in bundle) and "HOME" not in set_here
    with tempfile.TemporaryDirectory(dir=ws) if fresh else only_one(ws) as place, \
            tempfile.TemporaryDirectory(dir=ws) if homed else contextlib.nullcontext(env["HOME"]) as home:
        if "HOME" in set_here:
            home = os.path.join(place, inside, os.fsdecode(env["HOME"]))
        else:
            env["HOME"] = home
        if ".beads" not in bundle:
            os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
        modes, hard, old, others = [], [], [], [group for group in os.getgroups() if group != os.getgid()]
        shared = []
        locks = {shown: mine for mine, shown in lock_names(place).items()}
        for path, data in bundle.items():
            path = locks.get(path.rstrip("/"), path.rstrip("/")) + "/" * path.endswith("/")
            if path.startswith("/") or ".." in path.split("/") or not path.strip("/~"):
                sys.exit(f"oracle: {path} isn't in the folder or in ~/")
            full = os.path.join(home, path[2:]) if path.startswith("~/") else os.path.join(place, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            if isinstance(data, str) and data.startswith("link:"):
                target = os.path.normpath(os.path.join(os.path.dirname(full), data[5:]))
                if data[5:6] == "/" or not target.startswith(place + "/"):
                    sys.exit(f"oracle: the link {path} may not leave the folder")
                os.symlink(data[5:], full)
                continue
            if isinstance(data, str) and data.startswith("hard:"):
                name = os.path.basename(data[5:])
                hard.append((os.path.join(os.path.dirname(full), name), full))
                continue
            if data == "fifo:":
                os.mkfifo(full)
                continue
            if isinstance(data, str) and data.startswith("group:"):
                if not others:
                    sys.exit("oracle: the user is in one group alone")
                data = data[6:]
                shared.append(full)
            if isinstance(data, str) and data.startswith("mode:"):
                mode, _, data = data[5:].partition(":")
                modes.append((full, int(mode, 8)))
                if path.endswith("/"):
                    continue
            if isinstance(data, str) and data.startswith("old:"):
                data = data[4:]
                old.append(full)
            if isinstance(data, str):
                if data.startswith("hex:"):
                    data = bytes.fromhex(data[4:])
                elif data.startswith("zhex:"):
                    data = zlib.decompress(bytes.fromhex(data[5:]))
                elif data.startswith("stored:"):
                    name, *changes = data[7:].split("|")
                    data = bytearray(stored(name))
                    for change in changes:
                        at, _, new = change.partition("=")
                        data[int(at):int(at) + len(new) // 2 if new else None] = bytes.fromhex(new)
                else:
                    data = data.encode("utf-8")
            with open(full, "wb") as f:
                f.write(data)
        for source, full in hard:
            os.link(source, full)
        command = [program, *(["--no-db"] if no_db else []), *args] if clock else [program, "--now", now, *args]
        start = os.path.join(place, inside)
        os.makedirs(start, exist_ok=True)
        for full in shared:
            os.chown(full, -1, others[0])
        for full in old:
            os.utime(full, (OLD, OLD))
        for full, mode in modes:
            os.chmod(full, mode)
        run = terminal(command, start, env) if tty else subprocess.run(
            command, cwd=start, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
            **({"stdin": subprocess.DEVNULL} if given is None else {"input": given}))
        if os.environ.get("ORACLE_SAY"):
            sys.stderr.buffer.write(run.stderr)
        after = b"\x1e" + json.dumps(files_in(place), ensure_ascii=False).encode() + b"\n" if writes(args) else b""
        # A new issue has the folder's name, and the answers to `create`, `where`, `info` and others its path. Each run has another one.
        if command_words(args)[:1] == ("create",) or not is_settled(args):
            for real, shown in ((os.path.realpath(place), b"<folder>"), (place, b"<folder>"), (os.path.basename(place), b"<name>")):
                run.stdout, after = run.stdout.replace(real.encode(), shown), after.replace(real.encode(), shown)
            if not is_settled(args):
                run.stdout, after = run.stdout.replace(home.encode(), b"<home>"), after.replace(home.encode(), b"<home>")
    if run.returncode < 0 and not (clock and run.returncode == -signal.SIGABRT):
        sys.exit(f"oracle: {os.path.basename(program)} died of signal {-run.returncode}")
    if clock is None:
        sys.stdout.buffer.write(run.stdout + after)
        sys.stdout.flush()
        sys.exit(run.returncode)
    # `dep cycles` ends with 5 when it found a cycle, in each format: in JSON, in text, and with -q, which prints nothing. A
    # file that `br` refuses can end with 5 too, such as one with an issue that depends on itself, and then it says so.
    if run.returncode == 5 and command_words(args) == ("dep", "cycles") and not reports_error(run):
        sys.stdout.buffer.write(run.stdout)
        sys.stdout.flush()
        sys.exit(5)
    if run.returncode == 3 and command_words(args)[:1] == ("close",) and is_partly_closed(run):
        sys.stdout.buffer.write(run.stdout + after)
        sys.stdout.flush()
        sys.exit(3)
    # The commands that came later: a status such as that of `lint` with findings is an answer, if `br` reports no error. 2 is clap's, and
    # one from 100 on a panic's.
    if 0 < run.returncode < 100 and run.returncode != 2 and not is_settled(args) and not reports_error(run):
        sys.stdout.buffer.write(run.stdout + after)
        sys.stdout.flush()
        sys.exit(run.returncode)
    if run.returncode:
        sys.stdout.buffer.write(after)
        sys.stdout.flush()
        sys.exit(2 if run.returncode == 2 and not run.stdout and not reports_error(run) else 7)
    sys.stdout.buffer.write(run.stdout + after)


if __name__ == "__main__":
    main()
