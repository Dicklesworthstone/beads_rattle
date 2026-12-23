"""oracle_db.py ORACLE ARGS..: legacy/oracle.py as it is, and for a write also what the program that wrote reads of the tracker before
and after it.

The oracle leaves the database out of the state after a write (DISC-018: the port had no writer then). Where the next call imports the
changed file again that is no loss; where a write goes only into the database (saved queries, gate results, capacity), nothing else
carries it, and no check sees it lost. This loads ORACLE as a module and changes nothing of it but two names: its `subprocess`, so that
just before the command runs the same reads run on a copy of the folder, and `files_in`, so that after it they run in the folder itself.
The reads are `list --json --all`, `show --json` of every id listed, `query list --json` and `config list --json`, by the same program
(br under its clock, or the port with --now, at the case's time). Each is an entry ["<reads before>" or "<reads after>", ARGUMENTS,
STATUS, OUTPUT] after the oracle's list of files. With DB_AFTER_DUMP=1 each .beads/*.db's rows, read by SQLite, follow too.
Only for checks that run br and the port side by side (db_after_check.py): its output is no golden.
"""
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

BEFORE = []
HOME = [""]


def dump(path):
    try:
        con = sqlite3.connect(path, timeout=5)
    except sqlite3.Error as e:
        return {"<error>": str(e)}
    try:
        out = {"<schema>": sorted(row[0] or "" for row in con.execute("SELECT sql FROM sqlite_master"))}
        for (table,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall():
            quoted = '"' + table.replace('"', '""') + '"'  # an identifier as SQLite quotes it: a name from sqlite_master, never text
            rows = con.execute("SELECT * FROM " + quoted).fetchall()
            out[table] = sorted(json.dumps(["hex:" + x.hex() if isinstance(x, bytes) else x for x in row]) for row in rows)
        return out
    except sqlite3.Error as e:
        return {"<error>": str(e)}
    finally:
        con.close()


def program_and_env(now):
    """sys.argv holds the oracle's own words by now: BR CLOCK .. or --port PORT .."""
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    if sys.argv[1:2] == ["--port"]:
        return [os.path.abspath(sys.argv[2]), "--now", now], env
    env.update({"LD_PRELOAD": os.path.abspath(sys.argv[2]), "FIXED_CLOCK": now})
    return [os.path.abspath(sys.argv[1])], env


def reads(folder, home, now, label, shown):
    program, env = program_and_env(now)
    env["HOME"] = home
    trackers = sorted(root for root, folders, _ in os.walk(folder) if ".beads" in folders)
    found = []
    for root in trackers[:1]:
        def run(*args):
            try:
                done = subprocess.run([*program, *args], cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                      stdin=subprocess.DEVNULL, timeout=60, check=False)
                status, out = done.returncode, done.stdout.decode("utf-8", "replace")
            except subprocess.TimeoutExpired:
                status, out = "timeout", ""
            for real in (os.path.realpath(folder), folder):
                out = out.replace(real, "<folder>")
            out = re.sub(r"sha256=[0-9a-f]{8,}", "sha256=<hash>", out.replace(os.path.basename(shown), "<name>"))
            found.append([label, list(args), status, out])
            return out
        listed = run("list", "--json", "--all", "--limit", "0")
        try:
            loaded = json.loads(listed)
            ids = sorted({issue["id"] for issue in (loaded["issues"] if isinstance(loaded, dict) else loaded)})
        except (ValueError, TypeError, KeyError):
            ids = []
        for at in range(0, len(ids), 50):
            run("show", *ids[at:at + 50], "--json")
        run("query", "list", "--json")
        run("config", "list", "--json")
    return found


def place_of(start):
    """The oracle's folder for the case: the one below its ORACLE_WS that holds `start`."""
    ws = os.path.realpath(os.environ.get("ORACLE_WS", ""))
    here = os.path.realpath(start)
    while os.path.dirname(here) != ws and os.path.dirname(here) != here:
        here = os.path.dirname(here)
    return here


class Before:
    """Stands for the oracle's `subprocess`: runs the reads on a copy of the folder once, just before the command."""

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, command, **kw):
        # The oracle's own call, passed on as it is: no timeout is added, so that the oracle runs as it does alone. Its caller
        # (db_after_check.py) bounds each case.
        HOME[0] = kw.get("env", {}).get("HOME", "")
        if NOW and kw.get("cwd") and not BEFORE:
            place = place_of(kw["cwd"])
            with tempfile.TemporaryDirectory(dir=os.path.dirname(place)) as copy:
                folder = os.path.join(copy, "p")
                try:
                    shutil.copytree(place, folder, symlinks=True)
                    BEFORE.extend(reads(folder, HOME[0], NOW, "<reads before>", place))
                except (OSError, shutil.Error) as e:
                    BEFORE.append(["<reads before>", [], "copy failed", str(e)[:200]])
                for root, folders, files in os.walk(copy):
                    for name in folders + files:
                        try:
                            os.chmod(os.path.join(root, name), 0o700, follow_symlinks=False)
                        except (OSError, NotImplementedError):
                            pass
        return subprocess.run(command, **kw)


NOW = None


def main():
    global NOW
    path = os.path.abspath(sys.argv[1])
    spec = importlib.util.spec_from_file_location("oracle", path)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    files_in = oracle.files_in
    NOW = oracle.NOW
    for word in sys.argv[2:]:
        if word.startswith("@clock="):
            NOW = word.split("=", 1)[1]

    def with_reads(place):
        found = files_in(place)
        if os.environ.get("DB_AFTER_DUMP"):
            for root, folders, files in os.walk(place):
                folders.sort()
                if os.path.basename(root) == ".beads":
                    for name in sorted(files):
                        if name.endswith(".db"):
                            full = os.path.join(root, name)
                            found.append(["<database>", os.path.relpath(full, place), dump(full)])
        return found + BEFORE + reads(place, HOME[0], NOW, "<reads after>", place)

    oracle.files_in = with_reads
    oracle.subprocess = Before()
    sys.argv = [path, *sys.argv[2:]]  # the oracle's own words: program_and_env() takes the program from them
    oracle.main()


if __name__ == "__main__":
    main()
