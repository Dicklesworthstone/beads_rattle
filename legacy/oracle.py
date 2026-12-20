#!/usr/bin/env python3
"""The original as a filter, and the port in the same shell: issues.jsonl on standard input, the answer on standard output.

    python3 -I legacy/oracle.py BR CLOCK [@WORD..] ARGS...     for instance: ... ready --json --limit 3
    python3 -I legacy/oracle.py --port PORT [@WORD..] ARGS...

BR is the pinned binary. CLOCK is legacy/fixed_clock.so, which makes `br` believe that it is
always NOW, below. Both are arguments, so that golden-capture.sh stores their hashes. PORT gets `--now NOW` instead.

`ready` and `blocked` run `br` with --no-db. All others run as people run them, with a database: in a new folder for each
call, so that the database holds what the file says and nothing older. The port always gets a new folder.

Words before the command, for both:
    @NAME=VALUE   an environment variable that `br` reads: one of ENVIRONMENT, below
    @bundle       standard input is a JSON object of files under .beads/ (path to text), instead of issues.jsonl alone. A
                  text that begins with `hex:` is the file's bytes in hex, as after a write: so a file needn't be UTF-8

After a command that writes, a byte 0x1e and one line of JSON follow the answer: every file in the folder, as
[path, mode, text], but those of the database (DATABASE, below): the port has none (DISC-018). A lock's name with the
hash of the folder's path in it shows `<path-hash>` there, so that all runs agree, and a name with a wrong hash stays.

It adds no behavior, with one exception, which is DISC-001: when `br` refuses its input, this
prints nothing but the files and exits with 7, whatever `br` printed and whichever status it chose.
A wrong command line stays status 2, also without its text. `br` has status 2 for a failing database, too, and then
it prints an error as JSON. That is a refusal. Status 5 of `dep cycles` is an answer, if it prints the cycles: there are
some. It is also the status of a file that is refused, and then it prints an error.

ORACLE_WS names the folder for all this. Calls of `ready` and `blocked` that share it wait for each other.
"""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

NOW = "1790000000"  # 2026-09-21T14:13:20Z
WITHOUT_DATABASE = ("ready", "blocked")
WRITES = (("comments", "add"), ("update",), ("close",), ("reopen",), ("create",), ("q",), ("dep", "add"), ("dep", "remove"),
          ("label", "add"), ("label", "remove"), ("sync",), ("delete",), ("defer",), ("undefer",))
ENVIRONMENT = ("USER", "LOGNAME", "USERNAME", "BD_ACTOR", "BEADS_ACTOR", "BR_HISTORY_MAX_BYTES")
DATABASE = re.compile(r"\.beads/(beads\.db.*|\.br_recovery(/.*)?|\.br-db-openers-[0-9a-f]{24}(\.transition)?\.lock|\.sync\.lock)")
LOCKS = {"jsonl": (b"beads-rust-jsonl-write-authority-v1\0", ".beads/issues.jsonl", ".br-jsonl-write-%s.lock"),
         "db": (b"beads-rust-database-write-authority-v1\0", ".beads/beads.db", ".br-db-write-%s.lock")}


@contextlib.contextmanager
def only_one(ws):
    with open(os.path.join(ws, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield ws


def writes(args):
    return any(tuple(args[:len(words)]) == words for words in WRITES)


def lock_names(place):
    """The names that `br` gives the locks of this folder, from src/sync/mod.rs."""
    real = os.path.realpath(place)
    names = {}
    for tag, path, form in LOCKS.values():
        digest = hashlib.sha256(tag + os.path.join(real, path).encode()).hexdigest()[:24]
        names[".beads/" + form % digest] = ".beads/" + form % "<path-hash>"
    return names


def files_in(place):
    names = lock_names(place)
    found = []
    for root, folders, files in os.walk(place):
        folders.sort()
        for name in sorted(files) + [folder + "/" for folder in folders]:
            full = os.path.join(root, name.rstrip("/"))
            path = os.path.relpath(full, place) + ("/" if name.endswith("/") else "")
            if DATABASE.fullmatch(path.rstrip("/")):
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
    for word in words:
        name, _, value = word[1:].partition("=")
        if name in ENVIRONMENT and "=" in word:
            env[name] = value
        elif word == "@bundle":
            bundle = json.loads(sys.stdin.buffer.read())
        else:
            sys.exit(f"oracle: unknown word {word}")
    if clock:
        env.update({"LD_PRELOAD": clock, "FIXED_CLOCK": NOW})
    fresh = clock is None or (bool(args) and args[0] not in WITHOUT_DATABASE)
    os.umask(0o022)
    with tempfile.TemporaryDirectory(dir=ws) if fresh else only_one(ws) as place:
        os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
        if bundle is None:
            bundle = {".beads/issues.jsonl": sys.stdin.buffer.read(), ".beads/config.yaml": b"issue_prefix: zz\n"}
        for path, data in bundle.items():
            if not path.startswith(".beads/") or ".." in path.split("/"):
                sys.exit(f"oracle: {path} isn't under .beads/")
            os.makedirs(os.path.dirname(os.path.join(place, path)), exist_ok=True)
            if isinstance(data, str):
                data = bytes.fromhex(data[4:]) if data.startswith("hex:") else data.encode("utf-8")
            with open(os.path.join(place, path), "wb") as f:
                f.write(data)
        command = [program, *([] if fresh else ["--no-db"]), *args] if clock else [program, "--now", NOW, *args]
        run = subprocess.run(command, cwd=place, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, check=False)
        after = b"\x1e" + json.dumps(files_in(place), ensure_ascii=False).encode() + b"\n" if writes(args) else b""
    if run.returncode < 0:
        sys.exit(f"oracle: {os.path.basename(program)} died of signal {-run.returncode}")
    if clock is None:
        sys.stdout.buffer.write(run.stdout + after)
        sys.stdout.flush()
        sys.exit(run.returncode)
    if run.returncode == 5 and run.stdout.startswith(b'{"cycles":'):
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
