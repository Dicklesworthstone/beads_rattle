"""oracle_err.py ORACLE ARGS..: legacy/oracle.py as it is, and then the program's own run: its status, standard output and standard
error, which the oracle turns into a refusal (status 7, no output) when br reports an error (DISC-001).

This loads ORACLE as a module and changes nothing of it but two names, `subprocess` and `terminal`, so that the run of the program is
kept. After the oracle's output it prints one line: \\x1d and JSON {"status", "out", "err"} of that run, with the folder of the case as
<folder> and its home as <home>, as the oracle shows them. Only for checks that run br and the port side by side
(errors_check.py): its output is no golden.
"""
import importlib.util
import json
import os
import subprocess
import sys

RUNS = []


def shown(data, cwd, home):
    if not cwd:
        return data.decode("utf-8", "replace")
    pairs = []
    for path in {cwd, os.path.realpath(cwd)}:
        pairs.append((path, "<folder>"))
    if home and os.path.isabs(home):  # a case's own home (`@HOME=REL`) counts from its folder, and is shown as it is
        pairs += [(home, "<home>"), (os.path.realpath(home), "<home>")]
    for real, name in sorted(pairs, key=lambda p: -len(p[0])):
        if real and real != "/":
            data = data.replace(real.encode(), name.encode())
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return "hex:" + data.hex()  # bytes that aren't UTF-8, as the goldens keep them


class Keep:
    """Stands for the oracle's `subprocess`: each run of a command is kept as it ends."""

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, command, **kw):
        run = subprocess.run(command, **kw)
        RUNS.append((run, kw.get("cwd"), (kw.get("env") or {}).get("HOME", "")))
        return run


def main():
    spec = importlib.util.spec_from_file_location("oracle", sys.argv[1])
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    oracle.subprocess = Keep()
    terminal = oracle.terminal

    def kept_terminal(command, start, env, *rest, **kw):
        run = terminal(command, start, env, *rest, **kw)
        RUNS.append((run, start, (env or {}).get("HOME", "")))
        return run

    oracle.terminal = kept_terminal
    sys.argv = [sys.argv[1], *sys.argv[2:]]
    status = 0
    try:
        oracle.main()
    except SystemExit as e:
        status = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if isinstance(e.code, str):
            sys.stderr.write(e.code + "\n")
    # The program's run is the last one that the oracle made with the case's folder as its place.
    mine = [r for r in RUNS if r[1]]
    if mine:
        run, cwd, home = mine[-1]
        out = run.stdout if isinstance(run.stdout, bytes) else (run.stdout or "").encode()
        err = run.stderr if isinstance(run.stderr, bytes) else (run.stderr or "").encode()
        record = {"status": run.returncode, "out": shown(out or b"", cwd, home), "err": shown(err or b"", cwd, home)}
    else:
        record = {"status": None, "out": "", "err": ""}
    sys.stdout.flush()
    sys.stdout.buffer.write(b"\x1d" + json.dumps(record, ensure_ascii=False).encode() + b"\n")
    sys.stdout.flush()
    sys.exit(status)


if __name__ == "__main__":
    main()
