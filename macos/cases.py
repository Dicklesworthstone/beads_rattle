#!/usr/bin/env python3
"""The cases of cases.tsv on macOS: what `br`'s own macOS program answers, and whether the port built by macos/build.sh answers the same.

    python3 -I macos/cases.py capture BR CLOCK [--jobs N] [--only PREFIX].. [--goldens FILE] [--runs N] [--kept FILE]
    python3 -I macos/cases.py conform PORT     [--jobs N] [--only PREFIX].. [--goldens FILE] [--say FILE]

Run in the port's folder, with ORACLE_WS=/private/tmp/beads-rt. Tables show that folder and wrap its name, so it has to be as long as the one of
the goldens for Linux, no link, below no tracker, and the same for both. BR is `br` 0.7.6 for macOS, CLOCK is
macos/fixed_clock.c compiled, and PORT the program `beads`.

`capture` runs BR on each case and holds it against goldens.json, which has the answers of `br` for Linux, each given three times. Most are
the same. The others it runs again, --runs times in all (3). Those that stay the same it writes into macos/goldens.json, and beside them
the names of those that vary and of the cases that this system can't play, each with the reason: so a case that isn't in that file has one
answer on both systems. Nobody edits it, and nothing else writes it. --goldens names another file in its place, for a trial.
`conform` runs PORT on each case, and wants macos/goldens.json's answer where it has one, and goldens.json's otherwise. The cases of
differences.tsv it wants refused. The last line is JSON. exit status: 0 if every case passed, 1 if not, 2 wrong use

legacy/oracle.py plays each case, as on Linux, and legacy/oracle_port.py for the port. This file changes nothing in them. It loads them
once in each worker, since a start of Python for each of 26,000 cases took most of the time, and stands in for what macOS does otherwise:
its loader reads another variable for CLOCK, its terminals forget what nobody read when the program ends, and no namespace takes the
network away, so that a sandbox does.
"""
import argparse
import base64
import collections
import ctypes
import fcntl
import hashlib
import importlib.util
import io
import json
import multiprocessing
import os
import pathlib
import platform
import select
import signal
import struct
import subprocess
import sys
import tempfile
import termios

LEGACY = pathlib.Path(__file__).resolve().parent.parent / "legacy"
OURS = pathlib.Path(__file__).resolve().parent / "goldens.json"
SECONDS = 90


class Popen(subprocess.Popen):
    """The loader of macOS reads another variable than LD_PRELOAD, which the oracle sets."""

    def __init__(self, *args, env=None, **kw):
        if env and "LD_PRELOAD" in env:
            env = {("DYLD_INSERT_LIBRARIES" if name == "LD_PRELOAD" else name): value for name, value in env.items()}
        super().__init__(*args, env=env, **kw)


class Stream:
    """Stands for a standard stream: what the oracle reads, or what it writes."""

    def __init__(self, data=b""):
        self.buffer = io.BytesIO(data)

    def write(self, text):
        self.buffer.write(text.encode("utf-8"))

    def flush(self):
        pass


def terminal(command, place, env):
    """The oracle's `terminal`, 24 rows of 80 columns, with three things more. This process holds the terminal open until it has read all.
    It puts the carriage return before each newline itself: where a write fills the driver's buffer, the driver of macOS puts two there,
    whoever writes. So the driver gets every byte as the program wrote it, and a return of the program's own still shows. And the program
    gets a session of its own: it asks `/dev/tty` for the width first, which would be the terminal that this check was started in."""
    master, slave = os.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
    modes = termios.tcgetattr(slave)
    modes[1] &= ~termios.ONLCR
    termios.tcsetattr(slave, termios.TCSANOW, modes)
    chunks = []
    try:
        with tempfile.TemporaryFile() as errors:
            process = subprocess.Popen(command, cwd=place, env=env, stdin=subprocess.DEVNULL, stdout=slave, stderr=errors, start_new_session=True)
            try:
                while True:
                    ended = process.poll() is not None
                    if select.select([master], [], [], 0 if ended else 0.01)[0]:
                        chunks.append(os.read(master, 65536))
                    elif ended:
                        break
            finally:
                process.kill()
                process.wait()
            errors.seek(0)
            return subprocess.CompletedProcess(command, process.returncode, b"".join(chunks).replace(b"\n", b"\r\n"), errors.read())
    finally:
        os.close(slave)
        os.close(master)


def shut_the_network():
    """For this process and all that it starts, as `bwrap --unshare-net` does on Linux: `br version --check` asks for a release."""
    says = ctypes.c_char_p()
    if ctypes.CDLL("/usr/lib/libsandbox.1.dylib").sandbox_init(b"(version 1)(allow default)(deny network*)", 0, ctypes.byref(says)):
        raise OSError(f"no sandbox: {says.value}")


def load(name):
    spec = importlib.util.spec_from_file_location(name, LEGACY / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def start(command):
    global COMMAND, MODULE
    subprocess.Popen = Popen
    COMMAND = command
    shut_the_network()
    if len(command) == 1:
        MODULE = load("oracle_port")  # It loads the oracle itself, anew for each case, through importlib
        made = importlib.util.module_from_spec

        def with_terminal(spec):
            module = made(spec)
            run = spec.loader.exec_module
            if spec.name == "oracle":
                def exec_module(it):
                    run(it)
                    it.terminal = terminal
                spec.loader.exec_module = exec_module
            return module

        importlib.util.module_from_spec = with_terminal
    else:
        MODULE = load("oracle")
        MODULE.terminal = terminal

    def late(*_):
        raise TimeoutError(f"no answer in {SECONDS} seconds")

    signal.signal(signal.SIGALRM, late)


def play(case):
    """The name, the status and the output. The status is a text if the case can't be played."""
    name, args, given = case
    streams = sys.argv, sys.stdin, sys.stdout, sys.stderr
    out = Stream()
    sys.argv = [MODULE.__file__, *COMMAND, *args]
    sys.stdin, sys.stdout, sys.stderr = Stream(given), out, Stream()
    if hasattr(MODULE, "RUNS"):
        MODULE.RUNS.clear()
    signal.alarm(SECONDS)
    try:
        MODULE.main()
        status = 0
    except SystemExit as end:  # A text is what Python prints as it ends with 1: the oracle knows no such word, on Linux neither
        status = 0 if end.code is None else 1 if isinstance(end.code, str) else end.code
    except Exception as error:  # such as a name of a file that this file system doesn't take
        status = f"{type(error).__name__}: {error}"
    finally:
        signal.alarm(0)
        sys.argv, sys.stdin, sys.stdout, sys.stderr = streams
    return name, status, out.buffer.getvalue()


def pack(data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return {"base64": base64.b64encode(data).decode()}


def unpack(value):
    return value.encode("utf-8") if isinstance(value, str) else base64.b64decode(value["base64"])


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def read_cases(only):
    cases = []
    for line in pathlib.Path("cases.tsv").read_text(encoding="utf-8").split("\n"):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        name, args = cells[0].strip(), json.loads(cells[1])
        if only and not name.startswith(tuple(only)):
            continue
        text = cells[2].strip() if len(cells) > 2 else ""
        given = json.loads(text).encode("utf-8") if text.startswith('"') else bytes.fromhex(text[4:]) if text.startswith("hex:") else (
            pathlib.Path(text).read_bytes() if text else b"")
        cases.append((name, args, given))
    return cases


def play_all(command, cases, jobs):
    with multiprocessing.get_context("spawn").Pool(jobs, start, (command,)) as pool:
        yield from pool.imap_unordered(play, cases, chunksize=8)


class Kept:
    """The answers of a capture's first run in the file of --kept, one a line: a capture that was stopped goes on from there. Only with the
    same `br`, clock, oracle and folder, and only for a case with the same arguments and input."""

    def __init__(self, path, command, cases):
        self.answers, self.file = {}, None
        self.keys = {name: hashlib.sha256(json.dumps(args).encode("ascii") + b"\0" + given).hexdigest() for name, args, given in cases}
        if path is None:
            return
        head = json.dumps([sha(command[0]), sha(command[1]), sha(LEGACY / "oracle.py"), os.path.abspath(os.environ["ORACLE_WS"])])
        lines = path.read_text(encoding="ascii").split("\n") if path.is_file() else []
        if lines and lines[0] != head:
            sys.exit(f"error: {path} has the answers of another br, clock, oracle or folder")
        for line in lines[1:]:
            try:
                name, key, status, out = json.loads(line)
            except ValueError:  # the last line of a run that was stopped
                continue
            if self.keys.get(name) == key:
                self.answers[name] = status, unpack(out)
        self.file = path.open("a", encoding="ascii")
        print(head if not lines else "", file=self.file, flush=True)

    def add(self, name, status, out):
        if self.file:
            print(json.dumps([name, self.keys[name], status, pack(out)]), file=self.file, flush=True)


def capture(options, cases):
    linux = json.loads(pathlib.Path("goldens.json").read_text(encoding="utf-8"))["cases"]
    command = [os.path.abspath(options.program), os.path.abspath(options.clock)]
    others, cannot, unstable, first = {}, {}, [], {}
    kept = Kept(options.kept, command, cases)
    first.update(kept.answers)
    for name, status, out in play_all(command, [case for case in cases if case[0] not in first], options.jobs):
        first[name] = status, out
        kept.add(name, status, out)
        if len(first) % 1000 == 0:
            print(f"{len(first)} of {len(cases)}", file=sys.stderr, flush=True)

    def is_as_on_linux(name):
        status, out = first[name]
        return status == linux[name]["exit"] and out == unpack(linux[name]["out"])

    again = [case for case in cases if not is_as_on_linux(case[0])]
    for turn in range(1, options.runs):
        # Another order each time, so that a case which reads what another left behind shows.
        for name, status, out in play_all(command, again[::-1] if turn % 2 else again, options.jobs):
            if first[name] != (status, out):
                unstable.append(name)
    given = {name: (args, text) for name, args, text in cases}
    for name, (status, out) in sorted(first.items()):
        if not isinstance(status, int):
            cannot[name] = status
        elif name not in unstable and not is_as_on_linux(name):
            args, text = given[name]
            others[name] = {"arguments": args, "stdin_sha256": hashlib.sha256(text).hexdigest(), "exit": status, "out": pack(out)}
    head = {"original": ["br", "macos/fixed_clock.dylib"], "identity": {"br": sha(command[0]), "legacy/oracle.py": sha(LEGACY / "oracle.py")},
            "system": platform.platform(), "workspace": os.path.abspath(os.environ["ORACLE_WS"]), "runs_of_others": options.runs, "played": len(cases), "same_as_linux": len(cases) - len(others) - len(cannot) - len(set(unstable)),
            "cannot": cannot, "unstable": sorted(set(unstable))}
    # In ASCII with escapes: some arguments aren't UTF-8, and have no other form in a JSON file
    lines = [json.dumps(name) + ": " + json.dumps(entry) for name, entry in others.items()]
    text = json.dumps(head, indent=1)[:-2] + ',\n "cases": {\n' + ",\n".join(lines) + "\n}}\n"
    json.loads(text)
    options.goldens.write_text(text, encoding="ascii")
    print(json.dumps({key: len(value) if isinstance(value, (dict, list)) else value for key, value in head.items()} | {"other": len(others)}))
    return 0


def conform(options, cases):
    linux = json.loads(pathlib.Path("goldens.json").read_text(encoding="utf-8"))["cases"]
    ours = json.loads(options.goldens.read_text(encoding="utf-8")) if options.goldens.is_file() else {"cases": {}, "cannot": {}, "unstable": []}
    place = os.path.abspath(os.environ["ORACLE_WS"])
    if ours.get("workspace", place) != place:
        print(f"error: some answers show the folder where they were made. Set ORACLE_WS to {ours['workspace']}, as for the capture.", file=sys.stderr)
        return 2
    agreed = {line.split("\t")[0] for line in pathlib.Path("differences.tsv").read_text(encoding="utf-8").splitlines()
              if line.strip() and not line.startswith("#")}
    skipped = [case[0] for case in cases if case[0] in ours["cannot"] or case[0] in ours["unstable"]]
    cases = [case for case in cases if case[0] not in set(skipped)]
    count, failed = collections.Counter(), []
    for name, status, out in play_all([os.path.abspath(options.program)], cases, options.jobs):
        golden = ours["cases"].get(name) or linux[name]
        wanted = golden["exit"], unpack(golden["out"])
        if name in agreed:
            kind = "refused" if status == 7 and out.partition(b"\x1e")[0] == b"" else "fail"
        else:
            kind = "pass" if (status, out) == wanted else "fail"
        count[kind] += 1
        if kind == "fail":
            failed.append({"name": name, "wanted": [wanted[0], pack(wanted[1])], "got": [status, pack(out)]})
    failed.sort(key=lambda one: one["name"])
    for one in failed:
        print("fail", one["name"])
    if options.say:
        pathlib.Path(options.say).write_text(json.dumps(failed, ensure_ascii=False, indent=1), encoding="utf-8")
    verdict = "FAIL" if failed else "PART" if options.only else "PASS"
    print(json.dumps({"verdict": verdict, "cases": len(cases), "pass": count["pass"], "fail": count["fail"], "refused_as_agreed": count["refused"],
                      "of_macos": sum(case[0] in ours["cases"] for case in cases), "not_played": len(skipped),
                      "port": sha(options.program), "system": platform.platform()}))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description="The cases of cases.tsv on macOS.")
    parser.add_argument("what", choices=("capture", "conform"))
    parser.add_argument("program", help="br for capture, the port for conform")
    parser.add_argument("clock", nargs="?", help="macos/fixed_clock.c compiled, for capture")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--only", action="append", default=[], metavar="PREFIX")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--goldens", type=pathlib.Path, default=OURS, help="capture writes it, and conform reads it")
    parser.add_argument("--kept", type=pathlib.Path, help="capture puts each answer there as it comes, and goes on from there after a stop")
    parser.add_argument("--say", help="conform writes there what was wanted, and what came, of each case that failed")
    options = parser.parse_args()
    if (options.what == "capture") != bool(options.clock) or not os.environ.get("ORACLE_WS"):
        parser.error("capture takes BR and CLOCK, conform takes PORT, and both need ORACLE_WS")
    return (capture if options.what == "capture" else conform)(options, read_cases(options.only))


if __name__ == "__main__":
    sys.exit(main())
