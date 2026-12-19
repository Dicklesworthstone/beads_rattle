#!/usr/bin/env python3
"""The original as a filter: issues.jsonl on standard input, `br`'s answer on standard output.

    python3 -I legacy/oracle.py BR CLOCK ARGS...      for instance: ... ready --json --limit 3

BR is the pinned binary. CLOCK is legacy/fixed_clock.so, which makes `br` believe that it is
always NOW, below. Both are arguments, so that golden-capture.sh stores their hashes.

`ready` and `blocked` run with --no-db. All others run as people run them, with a database: in a new folder for each
call, so that the database holds what the file says and nothing older.

It adds no behavior, with one exception, which is DISC-001: when `br` refuses its input, this
prints nothing and exits with 7, whatever `br` printed and whichever status it chose.
A wrong command line stays status 2, also without its text. `br` has status 2 for a failing database, too, and then
it prints an error as JSON. That is a refusal. Status 5 of `dep cycles` is an answer, if it prints the cycles: there are
some. It is also the status of a file that is refused, and then it prints an error.

ORACLE_WS names the folder for all this. Calls of `ready` and `blocked` that share it wait for each other.
"""
import contextlib
import fcntl
import os
import subprocess
import sys
import tempfile

NOW = "1790000000"  # 2026-09-21T14:13:20Z
WITHOUT_DATABASE = ("ready", "blocked")


@contextlib.contextmanager
def only_one(ws):
    with open(os.path.join(ws, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield ws


def main():
    br, clock, args = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
    here = os.path.dirname(os.path.abspath(__file__))
    ws = os.path.abspath(os.environ.get("ORACLE_WS") or os.path.join(here, "..", ".oracle"))
    os.makedirs(os.path.join(ws, "home"), exist_ok=True)
    fresh = bool(args) and args[0] not in WITHOUT_DATABASE
    with tempfile.TemporaryDirectory(dir=ws) if fresh else only_one(ws) as place:
        os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
        with open(os.path.join(place, ".beads", "issues.jsonl"), "wb") as f:
            f.write(sys.stdin.buffer.read())
        with open(os.path.join(place, ".beads", "config.yaml"), "w") as f:
            f.write("issue_prefix: zz\n")
        env = {
            "HOME": os.path.join(ws, "home"),
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C.UTF-8",
            "TZ": "UTC",
            "LD_PRELOAD": clock,
            "FIXED_CLOCK": NOW,
        }
        run = subprocess.run([br, *([] if fresh else ["--no-db"]), *args], cwd=place, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, check=False)
    if run.returncode < 0:
        sys.exit(f"oracle: br died of signal {-run.returncode}")
    if run.returncode == 5 and run.stdout.startswith(b'{"cycles":'):
        sys.stdout.buffer.write(run.stdout)
        sys.stdout.flush()
        sys.exit(5)
    if run.returncode:
        sys.exit(2 if run.returncode == 2 and not run.stdout else 7)
    sys.stdout.buffer.write(run.stdout)


if __name__ == "__main__":
    main()
