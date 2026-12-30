"""db_after_check.py BR CLOCK PORT [JOBS [PREFIX.. | @FILE..]]: what each program reads of the tracker after its own write, br against the port.

Run in the port's folder, with ORACLE_WS set as for the gates, for example
    python3 -I legacy/db_after_check.py "$BR" legacy/fixed_clock.so bazel-bin/tool/beads.o3 16
Each case of cases.tsv whose golden has a state after (a write), that differences.tsv doesn't list, and whose name starts with a PREFIX
or is named in a FILE, if any are given, runs twice through oracle_db.py: once with br and CLOCK, once with the port. The status and the answer have to be
equal, and so does each read after the write, unless the two programs' same read differed before it too. A read that fails counts as
refused whatever it prints (DISC-001). So do the rows of `events` and the indexes that somebody else made, as SQLite reads them, and
SQLite has to find the port's database whole. Prints each case that differs, with the first read that does, and a JSON line last.

With DB_AFTER_KEPT=FILE, what br did is taken from FILE where it has the case, and put there where not: br's part takes the most time
and doesn't change. FILE begins with the hashes of br and the clock, of both oracles and of sqlwrite.rt, and is of no use with others.
"""
import base64
import collections
import concurrent.futures
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import threading
import zlib

HERE = pathlib.Path(__file__).resolve().parent
br, clock, port = (os.path.abspath(a) for a in sys.argv[1:4])
jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 8
names = set()  # @FILE: the cases named in FILE's first column, one to a line
for word in (w for w in sys.argv[5:] if w.startswith("@")):
    names |= {line.split("\t")[0] for line in pathlib.Path(word[1:]).read_text(encoding="utf-8").splitlines() if line.strip()}
prefixes = tuple(w for w in sys.argv[5:] if not w.startswith("@"))
goldens = json.loads(pathlib.Path("goldens.json").read_text(encoding="utf-8"))["cases"]
refused = {line.split("\t")[0] for line in pathlib.Path("differences.tsv").read_text(encoding="utf-8").splitlines()
           if line.strip() and not line.startswith("#")}


def raw(text):
    return bytes.fromhex(text[4:]) if text.startswith("hex:") else text.encode("utf-8")


cases = []
for line in pathlib.Path("cases.tsv").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    cells = line.split("\t")
    name, args = cells[0], json.loads(cells[1])
    stdin = cells[2].strip() if len(cells) > 2 else ""
    given = json.loads(stdin).encode("utf-8") if stdin.startswith('"') else bytes.fromhex(stdin[4:]) if stdin.startswith("hex:") else (
        pathlib.Path(stdin).read_bytes() if stdin else b"")
    golden = goldens.get(name)
    if golden is None or name in refused or b"\x1e" not in raw(golden.get("out") or ""):
        continue
    if (prefixes or names) and not (name in names or (prefixes and name.startswith(prefixes))):
        continue
    cases.append((name, args, given))


def play(command, args, given):
    try:
        run = subprocess.run([sys.executable, "-I", str(HERE / "oracle_db.py"), "legacy/oracle.py", *command, *args], input=given,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return "timeout", b""
    return run.returncode, run.stdout


def has_state(out):
    """Whether OUT ends with the state after a write, as oracle_db.py gives it."""
    at = out.rfind(b"\x1e")
    try:
        return at >= 0 and isinstance(json.loads(out[at + 1:]), list)
    except ValueError:
        return False


kept, keeper, turn = {}, None, threading.Lock()
if os.environ.get("DB_AFTER_KEPT"):
    place = pathlib.Path(os.environ["DB_AFTER_KEPT"])
    own = re.findall(r'kind: "index", name: "([^"]+)"', (HERE.parent / "shell/src/sqlwrite.rt").read_text(encoding="utf-8"))
    head = json.dumps([hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() for p in (br, clock, HERE / "oracle.py", HERE / "oracle_db.py")]
                      + [hashlib.sha256(json.dumps(own).encode()).hexdigest()])
    lines = place.read_text(encoding="ascii").splitlines() if place.is_file() else []
    if lines and lines[0] != head:
        sys.exit(f"error: {place} was kept with another br, clock or oracle. Name another file.")
    for line in lines[1:]:
        try:
            name, status, out = json.loads(line)
        except ValueError:  # the last line of a run that was stopped
            continue
        kept[name] = status, zlib.decompress(base64.b64decode(out))
    keeper = place.open("a", encoding="ascii")
    if not lines:
        print(head, file=keeper, flush=True)


def play_br(name, args, given):
    """What br did. The key has the case's arguments and input, so that a changed case runs again."""
    key = name + " " + hashlib.sha256(json.dumps(args).encode() + b"\0" + given).hexdigest()
    if key in kept:
        return kept[key]
    status, out = play([br, clock], args, given)
    if keeper and has_state(out):
        with turn:
            print(json.dumps([key, status, base64.b64encode(zlib.compress(out)).decode()]), file=keeper, flush=True)
    return status, out


def norm(entry):
    """A read as it counts: refused (any status but 0, whatever its text: DISC-001), or answered with its output."""
    return ("refused",) if entry[2] != 0 else ("answered", entry[3])


def first_difference(a, b):
    """None if what each program reads after its own write is the same, or differs only where it already did before the write;
    else where the write made them differ."""
    def state(out):
        at = out.rfind(b"\x1e")
        try:
            return json.loads(out[at + 1:]) if at >= 0 else []
        except ValueError:
            return []
    sa, sb = state(a), state(b)
    before = lambda s: {json.dumps(e[1]): e for e in s if e and e[0] == "<reads before>"}

    def after(s):
        """The reads, behind what the database itself holds. A program that refused may have made none, which is as good as an empty one."""
        found = [e for e in s if e and e[0] == "<reads after>"]
        own = [next((e for e in found if e[1] == [word]), ["<reads after>", [word], 0, ""]) for word in ("<events>", "<added>")]
        return own + [e for e in found if e[1] == ["<whole>"] or not e[1][0].startswith("<")]

    ba, bb = before(sa), before(sb)
    if not any(e[1] == ["<whole>"] for e in after(sa)) or not any(e[1] == ["<whole>"] for e in after(sb)):
        sa, sb = ([e for e in s if e and e[1:2] != [["<whole>"]]] for s in (sa, sb))
    for x, y in zip(after(sa), after(sb)):
        if norm(x) == norm(y) or y[1:] == [["<whole>"], 0, '["ok"]']:
            continue
        key = json.dumps(x[1])
        if key in ba and key in bb and norm(ba[key]) != norm(bb[key]):
            continue  # it differed before the write too: not the write's doing
        if x[1][:1] == ["show"] and json.dumps(y[1]) != key:
            return "show: other ids"
        known = "before: same" if key in ba and key in bb else "before: not read"
        o, p = norm(x), norm(y)
        if o[0] != p[0]:
            return f"{' '.join(x[1][:2])}: {o[0]} after br, {p[0]} after the port ({known})"
        at = next((i for i, (c, d) in enumerate(zip(o[1], p[1])) if c != d), min(len(o[1]), len(p[1])))
        return (f"{' '.join(x[1][:2])}: at {at} ({known}): br {o[1][max(0, at - 60):at + 100]!r}, the port "
                f"{p[1][max(0, at - 60):at + 100]!r}")
    if len(after(sa)) != len(after(sb)):
        return f"reads after: {len(after(sa))} after br, {len(after(sb))} after the port"
    return None


def check(case):
    name, args, given = case
    a = play_br(name, args, given)
    b = play(["--port", port], args, given)
    # Each case here has a state after its write. Without one oracle_db.py itself failed, and two such failures look equal
    for who, (status, out) in (("br", a), ("the port", b)):
        if not has_state(out):
            return name, False, f"no state after {who}: status {status}"
    if a[0] != b[0]:
        return name, False, f"status {a[0]} and {b[0]}"
    at_a, at_b = a[1].rfind(b"\x1e"), b[1].rfind(b"\x1e")
    if a[1][:at_a] != b[1][:at_b]:
        return name, False, "the answer"
    why = first_difference(a[1], b[1])
    return name, why is None, why


equal, differ = 0, []
with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
    for name, same, why in pool.map(check, cases):
        if same:
            equal += 1
        else:
            differ.append((name, why))
            print(f"differs: {name}: {why}", flush=True)
by_table = collections.Counter((why or "").split(":")[0] for _, why in differ)
print(json.dumps({"cases": len(cases), "equal": equal, "differ": len(differ), "by_place": by_table.most_common(12)}))
