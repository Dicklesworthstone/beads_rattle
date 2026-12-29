"""oracle_port.py PORT ARGS..: `legacy/oracle.py --port PORT ARGS..`, and then the port's error taken as the oracle takes br's.

The oracle runs br under its clock and turns each error that br reports into a refusal: status 7 (2 for wrong use, as clap says it) and no
output, only the files after (DISC-001). The port it runs as it is. So a port that says what br says where br fails (its JSON error, its
status) would differ from every such golden. This file runs the oracle's own `--port` path unchanged, keeps the port's run, and then takes
its status and output by the oracle's own rules for br, with the oracle's own functions: a refusal stays a refusal, an answer an answer.
What the error says, and with what status, legacy/errors_gate.py compares, br against the port. The oracle is loaded as a module and
nothing of it is changed but `subprocess`, `terminal` and the standard streams.

The oracle asks br of `ready` and `blocked` with `--no-db`, and the port without. For most cases that is the same question. For the cases
in legacy/without_database.tsv it isn't: br can't make its database there, and fails where `br --no-db` answers, or the other way round.
There the port is asked as br was, with `--no-db`. The cases `setupr_made_*` ask both of the same files without it.
"""
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# The oracle beside this file, or else the port folder's, from which the gates run.
ORACLE = os.path.join(HERE, "oracle.py") if os.path.isfile(os.path.join(HERE, "oracle.py")) else os.path.abspath("legacy/oracle.py")
RUNS = []


def digest(words, given):
    """What a line of without_database.tsv has beside a case's name: a case that changes isn't in the list any more."""
    return hashlib.sha256(json.dumps(words).encode() + b"\n" + given).hexdigest()


def listed():
    """The digests of the cases whose golden is an answer of `br --no-db` that br with its database doesn't give."""
    path = os.path.join(os.path.dirname(ORACLE), "without_database.tsv")
    with open(path, encoding="utf-8") as f:
        return {line.rstrip("\n").split("\t")[1] for line in f if line.strip() and not line.startswith("#")}


class In:
    """Stands for the standard input, which this file has read."""

    def __init__(self, given):
        self.buffer = io.BytesIO(given)


class Keep:
    """Stands for the oracle's `subprocess`: each run of a command is kept as it ends. With WITHOUT the port gets `--no-db`."""

    def __init__(self, without):
        self.without = without

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, command, **kw):
        # [PORT, "--now", NOW, *ARGS]
        run = subprocess.run([*command[:3], "--no-db", *command[3:]] if self.without else command, **kw)
        RUNS.append((command, run, kw.get("cwd")))
        return run


class Out:
    """Stands for the standard output that the oracle writes to."""

    def __init__(self):
        self.buffer = io.BytesIO()

    def write(self, text):
        self.buffer.write(text.encode("utf-8"))

    def flush(self):
        pass


def emit(data, status):
    sys.stdout.buffer.write(data)
    sys.stdout.flush()
    sys.exit(status)


def main():
    spec = importlib.util.spec_from_file_location("oracle", ORACLE)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    without, words = False, sys.argv[2:]
    if next((word for word in words if not word.startswith("@")), None) in oracle.WITHOUT_DATABASE:
        given = sys.stdin.buffer.read()
        sys.stdin = In(given)
        without = digest(words, given) in listed()
    oracle.subprocess = Keep(without)
    terminal = oracle.terminal

    def kept_terminal(command, place, env):
        run = terminal(command, place, env)
        RUNS.append((command, run, place))
        return run

    oracle.terminal = kept_terminal
    real, out = sys.stdout, Out()
    sys.argv = [ORACLE, "--port", *sys.argv[1:]]
    sys.stdout = out
    status = 0
    try:
        oracle.main()
    except SystemExit as e:
        status = e.code
    finally:
        sys.stdout = real
    data = out.buffer.getvalue()
    if not isinstance(status, int):  # the oracle's own failure, such as a signal: passed on as it is
        sys.stdout.buffer.write(data)
        sys.exit(status)
    mine = [r for r in RUNS if r[2]]
    if not mine:
        emit(data, status)
    command, run, _ = mine[-1]
    # The oracle wrote the port's output (its paths shown as the oracle shows them) and then the files after.
    shown = run.stdout if isinstance(run.stdout, bytes) else b""
    if not data.startswith(shown) or status != run.returncode:
        emit(data, status)
    after = data[len(shown):]
    args = list(command[3:])  # [PORT, "--now", NOW, *ARGS]
    words = oracle.command_words(args)
    # The oracle's rules for br, in its order.
    if status == 5 and words == ("dep", "cycles") and not oracle.reports_error(run):
        emit(shown, 5)
    if status == 3 and words[:1] == ("close",) and oracle.is_partly_closed(run):
        emit(shown + after, 3)
    if 0 < status < 100 and status != 2 and not oracle.is_settled(args) and not oracle.reports_error(run):
        emit(shown + after, status)
    if status:
        emit(after, 2 if status == 2 and not shown and not oracle.reports_error(run) else 7)
    emit(shown + after, 0)


if __name__ == "__main__":
    main()
