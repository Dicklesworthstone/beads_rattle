"""oracle_db.py ORACLE ARGS..: legacy/oracle.py as it is, and for a write also what the program that wrote reads of the tracker before
and after it.

The oracle leaves the database out of the state after a write (DISC-018: the port had no writer then). Where the next call imports the
changed file again that is no loss; where a write goes only into the database (saved queries, gate results, capacity), nothing else
carries it, and no check sees it lost. This loads ORACLE as a module and changes nothing of it on `br`'s side but two names: its `subprocess`, so that just before the command
runs the same reads run on a copy of the folder (its locks named for the copy's path: relock), and `files_in`, so that after it they run
in the folder itself. On `--port` it also wraps
`terminal` and captures standard output so the port's status and output are taken by the oracle's own rules for `br` (matching
legacy/oracle_port.py), while keeping the files after and all reads intact.
The reads are `list --json --all`, `show --json` of every id listed, `query list --json` and `config list --json`, by the same program
(br under its clock, or the port with --now, at the case's time). Each is an entry ["<reads before>" or "<reads after>", ARGUMENTS,
STATUS, OUTPUT] after the oracle's list of files. No command shows all of a database, so before those SQLite reads each .beads/*.db, and
three more entries say what it finds, in place of ARGUMENTS "<events>" (the rows of the audit history), "<added>" (the indexes, triggers
and views that aren't `br`'s) and "<whole>" (its `integrity_check`). With DB_AFTER_DUMP=1 each one's rows of all tables follow too.
Only for checks that run br and the port side by side (db_after_check.py): its output is no golden.
"""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

BEFORE = []
HOME = [""]
RUNS = []
ORACLE = [None]  # the oracle, as main() loads it


class Out:
    """Stands for the standard output that the oracle writes to on the `--port` path."""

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


def looked_at(folder, label):
    """What SQLite finds in each database, in a copy of it: it would take the WAL away behind it, which the program reads next."""
    writer = pathlib.Path(__file__).resolve().parent.parent / "shell" / "src" / "sqlwrite.rt"
    own = set(re.findall(r'kind: "index", name: "([^"]+)"', writer.read_text(encoding="utf-8")))
    found = []
    for root, folders, files in os.walk(folder):
        folders.sort()
        for name in sorted(files) if os.path.basename(root) == ".beads" else []:
            if not name.endswith(".db"):
                continue
            with tempfile.TemporaryDirectory() as place:
                try:
                    for end in ("", "-wal"):
                        if os.path.exists(os.path.join(root, name + end)):
                            shutil.copyfile(os.path.join(root, name + end), os.path.join(place, "one.db" + end))
                except OSError as e:
                    found.append([label, ["<events>"], 1, type(e).__name__])
                    continue
                for what, sql in (("<events>", "SELECT * FROM events ORDER BY id"),
                                  ("<added>", "SELECT name, type, tbl_name, sql FROM sqlite_master ORDER BY name"),
                                  ("<whole>", "PRAGMA integrity_check")):
                    try:
                        with contextlib.closing(sqlite3.connect(os.path.join(place, "one.db"), timeout=5)) as con:
                            rows = con.execute(sql).fetchall()
                    except sqlite3.Error as e:
                        found.append([label, [what], 1, type(e).__name__])
                        continue
                    if what == "<added>":
                        rows = [row for row in rows if row[1] != "table" and row[0] not in own]
                    found.append([label, [what], 0, "\n".join(json.dumps([str(x) if isinstance(x, bytes) else x for x in row]) for row in rows)])
    return found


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
    found = looked_at(folder, label)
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


def relock(place, folder):
    """Renames the locks in FOLDER, a copy of PLACE, for FOLDER's path: a lock's name holds the hash of its folder's path (the oracle's
    lock_names), so in a copy at another path each program would take it for somebody else's lock, or none, and the reads before
    would see another state than the command does. A name that has no hash of PLACE in it stays as it is."""
    if ORACLE[0] is None:
        return
    there, here = ORACLE[0].lock_names(place), ORACLE[0].lock_names(folder)
    if len(there) != len(here):
        return
    for (old, form), (new, same) in zip(there.items(), here.items()):
        if form == same and old != new and os.path.lexists(os.path.join(folder, old)) and not os.path.lexists(os.path.join(folder, new)):
            os.rename(os.path.join(folder, old), os.path.join(folder, new))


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
                    relock(place, folder)
                    BEFORE.extend(reads(folder, HOME[0], NOW, "<reads before>", place))
                except (OSError, shutil.Error) as e:
                    BEFORE.append(["<reads before>", [], "copy failed", str(e)[:200]])
                for root, folders, files in os.walk(copy):
                    for name in folders + files:
                        try:
                            os.chmod(os.path.join(root, name), 0o700, follow_symlinks=False)
                        except (OSError, NotImplementedError):
                            pass
        run = subprocess.run(command, **kw)
        RUNS.append((command, run, kw.get("cwd")))
        return run


NOW = None


def main():
    global NOW
    path = os.path.abspath(sys.argv[1])
    spec = importlib.util.spec_from_file_location("oracle", path)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    ORACLE[0] = oracle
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
    if sys.argv[1:2] != ["--port"]:
        oracle.main()
        return

    # On the `--port` path, take the port's status and output by the oracle's own rules for br (matching legacy/oracle_port.py),
    # while preserving `after` (files after + `<reads before>` + `<reads after>`) unchanged.
    terminal = oracle.terminal

    def kept_terminal(command, place, env):
        run = terminal(command, place, env)
        RUNS.append((command, run, place))
        return run

    oracle.terminal = kept_terminal
    real, out = sys.stdout, Out()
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
    shown = run.stdout if isinstance(run.stdout, bytes) else b""
    if not data.startswith(shown) or status != run.returncode:
        emit(data, status)
    after = data[len(shown):]
    args = list(command[3:])  # [PORT, "--now", NOW, *ARGS]
    words = oracle.command_words(args)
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
