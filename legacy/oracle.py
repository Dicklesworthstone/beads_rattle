#!/usr/bin/env python3
"""The original as a filter: issues.jsonl on standard input, `br`'s answer on standard output.

    python3 -I legacy/oracle.py BR CLOCK ARGS...      for instance: ... ready --json --limit 3

BR is the pinned binary. CLOCK is legacy/fixed_clock.so, which makes `br` believe that it is
always NOW, below. Both are arguments, so that golden-capture.sh stores their hashes.

It adds no behavior, with one exception, which is DISC-001: when `br` refuses its input, this
prints nothing and exits with 7, whatever `br` printed and whichever status it chose.
A wrong command line stays status 2, also without its text.

`br` needs a folder, so this keeps one workspace and overwrites its one file for each call.
ORACLE_WS names the folder. Calls that share it wait for each other.
"""
import fcntl
import os
import subprocess
import sys

NOW = "1790000000"  # 2026-09-21T14:13:20Z


def main():
    br, clock, args = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3:]
    here = os.path.dirname(os.path.abspath(__file__))
    ws = os.environ.get("ORACLE_WS") or os.path.join(here, "..", ".oracle")
    os.makedirs(os.path.join(ws, ".beads"), exist_ok=True)
    os.makedirs(os.path.join(ws, "home"), exist_ok=True)
    with open(os.path.join(ws, "lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with open(os.path.join(ws, ".beads", "issues.jsonl"), "wb") as f:
            f.write(sys.stdin.buffer.read())
        with open(os.path.join(ws, ".beads", "config.yaml"), "w") as f:
            f.write("issue_prefix: zz\n")
        env = {
            "HOME": os.path.join(os.path.abspath(ws), "home"),
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C.UTF-8",
            "TZ": "UTC",
            "LD_PRELOAD": clock,
            "FIXED_CLOCK": NOW,
        }
        run = subprocess.run([br, "--no-db", *args], cwd=ws, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, check=False)
    if run.returncode < 0:
        sys.exit(f"oracle: br died of signal {-run.returncode}")
    if run.returncode:
        sys.exit(2 if run.returncode == 2 else 7)
    sys.stdout.buffer.write(run.stdout)


if __name__ == "__main__":
    main()
