#!/usr/bin/env python3
"""The original as a filter, and the port in the same shell: issues.jsonl on standard input, the answer on standard output.

    python3 -I legacy/oracle.py BR CLOCK [@WORD..] ARGS...     for instance: ... ready --json --limit 3
    python3 -I legacy/oracle.py --port PORT [@WORD..] ARGS...

BR is the pinned binary. CLOCK is legacy/fixed_clock.so, which makes `br` believe that it is
always NOW, below. Both are arguments, so that golden-capture.sh stores their hashes. PORT gets `--now NOW` instead.

`ready` and `blocked` run `br` with --no-db. All others run as people run them, with a database: in a new folder for each
call, so that the database holds what the file says and nothing older. The port always gets a new folder.

Words before the command, for both:
    @NAME=VALUE   an environment variable that `br` reads: as ENVIRONMENT, below, says. The value may not begin with `/`
                  or hold `..`, since some name a place for `br`'s files. A value that begins with `hex:` is its bytes in
                  hex, so that it needn't be UTF-8
    @bundle       standard input is a JSON object of files in the folder (path to text), instead of issues.jsonl alone,
                  such as .beads/config.yaml, or a .git that makes the folder a git worktree. A text that begins with
                  `hex:` is the file's bytes in hex, as after a write: so a file needn't be UTF-8. One that begins with
                  `gz:` is the base64 of the file's gzip, for a database that `br` made (legacy/databases). A path
                  that begins with `~/` is in a home folder of the call's own, instead of the shared one
    @tty          standard output is a terminal, a new pseudo-terminal, which turns each `\n` into `\r\n`

After a command that writes, a byte 0x1e and one line of JSON follow the answer: every file in the folder, as
[path, mode, text], but those of the database (DATABASE, below, or the one that .beads/metadata.json names): the port has
none (DISC-018). A lock's name with the hash of the folder's path in it shows `<path-hash>` there, so that all runs agree,
and a name with a wrong hash stays.

It adds no behavior, with one exception, which is DISC-001: when `br` refuses its input, this
prints nothing but the files and exits with 7, whatever `br` printed and whichever status it chose. A panic of `br`, which
aborts with signal 6, is such a refusal; another signal is an error of the oracle.
A wrong command line stays status 2, also without its text. `br` has status 2 for a failing database, too, and then
it prints an error as JSON. That is a refusal. Status 5 of `dep cycles` is an answer in each format: there are cycles. It
is also the status of a file that is refused, and then `br` reports an error, as JSON or on standard error.

ORACLE_WS names the folder for all this. Calls of `ready` and `blocked` that share it wait for each other.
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
import subprocess
import sys
import tempfile

NOW = "1790000000"  # 2026-09-21T14:13:20Z
WITHOUT_DATABASE = ("ready", "blocked")
WRITES = (("comments", "add"), ("update",), ("close",), ("reopen",), ("create",), ("q",), ("dep", "add"), ("dep", "remove"),
          ("label", "add"), ("label", "remove"), ("sync",), ("delete",), ("defer",), ("undefer",))
ENVIRONMENT = re.compile(r"USER|LOGNAME|USERNAME|NO_COLOR|TERM|TOON_DEFAULT_FORMAT|(BD|BEADS|BR)_[A-Za-z0-9_.-]*")
DATABASE = re.compile(r"\.beads/(beads\.db.*|\.br_recovery(/.*)?|\.br-db-openers-[0-9a-f]{24}(\.transition)?\.lock|\.sync\.lock)")
LOCKS = {"jsonl": (b"beads-rust-jsonl-write-authority-v1\0", ".beads/issues.jsonl", ".br-jsonl-write-%s.lock"),
         "db": (b"beads-rust-database-write-authority-v1\0", ".beads/beads.db", ".br-db-write-%s.lock")}


@contextlib.contextmanager
def only_one(ws):
    with open(os.path.join(ws, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield ws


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


def named_database(place):
    """The database that .beads/metadata.json names, if it names one but beads.db: `br` uses it (Metadata::load)."""
    try:
        with open(os.path.join(place, ".beads", "metadata.json"), "rb") as f:
            name = json.loads(f.read()).get("database")
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(name, str) or not name.strip() or name == "beads.db" or "/" in name:
        return None
    return ".beads/" + name


def lock_names(place):
    """The names that `br` gives the locks of this folder, from src/sync/mod.rs, with the database that metadata.json
    names too."""
    real = os.path.realpath(place)
    names = {}
    locks = list(LOCKS.values())
    other = named_database(place)
    if other:
        locks.append((LOCKS["db"][0], other, LOCKS["db"][2]))
    for tag, path, form in locks:
        digest = hashlib.sha256(tag + os.path.join(real, path).encode()).hexdigest()[:24]
        names[".beads/" + form % digest] = ".beads/" + form % "<path-hash>"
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


def files_in(place):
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
            mode = "%o" % (os.lstat(full).st_mode & 0o7777)
            if name.endswith("/"):
                found.append([path, mode, None])
                continue
            with open(full, "rb") as f:
                data = f.read()
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                text = "hex:" + data.hex()
            found.append([names.get(path, path), mode, text])
    return sorted(found)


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
    """Whether `br` reports an error: a JSON object with `error` on standard output, or `Error:` on standard error."""
    try:
        answer = json.loads(run.stdout)
    except ValueError:
        answer = None
    return isinstance(answer, dict) and "error" in answer or run.stderr.startswith(b"Error:")


def main():
    if sys.argv[1:2] == ["--port"]:
        program, clock, rest = os.path.abspath(sys.argv[2]), None, sys.argv[3:]
    else:
        program, clock, rest = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
    words = []
    while rest and rest[0].startswith("@"):
        words.append(rest.pop(0))
    args = rest
    here = os.path.dirname(os.path.abspath(__file__))
    ws = os.path.abspath(os.environ.get("ORACLE_WS") or os.path.join(here, "..", ".oracle"))
    os.makedirs(os.path.join(ws, "home"), exist_ok=True)
    env = {"HOME": os.path.join(ws, "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    bundle = None
    tty = False
    for word in words:
        name, _, value = word[1:].partition("=")
        if ENVIRONMENT.fullmatch(name) and "=" in word:
            if value.startswith("hex:"):
                value = bytes.fromhex(value[4:])
            if value[:1] in ("/", b"/") or (".." if isinstance(value, str) else b"..") in value:
                sys.exit(f"oracle: {name} may not leave the folder")
            env[name] = value
        elif word == "@bundle":
            bundle = json.loads(sys.stdin.buffer.read())
        elif word == "@tty":
            tty = True
        else:
            sys.exit(f"oracle: unknown word {word}")
    if clock:
        env.update({"LD_PRELOAD": clock, "FIXED_CLOCK": NOW})
    fresh = clock is None or (bool(args) and args[0] not in WITHOUT_DATABASE)
    os.umask(0o022)
    if bundle is None:
        bundle = {".beads/issues.jsonl": sys.stdin.buffer.read(), ".beads/config.yaml": b"issue_prefix: zz\n"}
    homed = any(path.startswith("~/") for path in bundle)
    with tempfile.TemporaryDirectory(dir=ws) if fresh else only_one(ws) as place, \
            tempfile.TemporaryDirectory(dir=ws) if homed else contextlib.nullcontext(env["HOME"]) as home:
        env["HOME"] = home
        os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
        for path, data in bundle.items():
            if path.startswith("/") or ".." in path.split("/") or not path.strip("/~"):
                sys.exit(f"oracle: {path} isn't in the folder or in ~/")
            full = os.path.join(home, path[2:]) if path.startswith("~/") else os.path.join(place, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            if isinstance(data, str):
                if data.startswith("hex:"):
                    data = bytes.fromhex(data[4:])
                elif data.startswith("gz:"):
                    data = gzip.decompress(base64.b64decode(data[3:], validate=True))
                else:
                    data = data.encode("utf-8")
            with open(full, "wb") as f:
                f.write(data)
        command = [program, *([] if fresh else ["--no-db"]), *args] if clock else [program, "--now", NOW, *args]
        run = terminal(command, place, env) if tty else subprocess.run(
            command, cwd=place, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            check=False)
        after = b"\x1e" + json.dumps(files_in(place), ensure_ascii=False).encode() + b"\n" if writes(args) else b""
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
    if run.returncode:
        sys.stdout.buffer.write(after)
        sys.stdout.flush()
        sys.exit(2 if run.returncode == 2 and not run.stdout else 7)
    sys.stdout.buffer.write(run.stdout + after)


if __name__ == "__main__":
    main()
