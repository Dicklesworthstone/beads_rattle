"""errors_gate.py capture BR CLOCK [--into DIR] [JOBS [WHICH..]] | check PORT [JOBS [WHICH..]] | show NAME [PORT]: br's errors (DISC-001).

Run in the port's folder, with ORACLE_WS set as for the gates. Its cases are those of cases.tsv whose golden ends with status 7 or 2 (an error
of br's, which the oracle turns into a refusal, or wrong use) and that differences.tsv doesn't list. WHICH narrows them: a PREFIX takes the
cases whose names start with it, and @FILE the cases named in FILE, one a line.

br's errors are kept in errors-goldens.json beside cases.tsv and in each slices/*/errors-goldens.json, the cases whose runs varied in the
errors-varying.tsv beside each. These files are written by this script alone: never edit them.
capture: runs br (with CLOCK) three times on each case that none of those files has, through oracle_err.py, which keeps the program's own
  status, standard output and standard error. Three runs that agree go into DIR/errors-goldens.json (DIR is . unless --into names one,
  as a slice's own folder, slices/SLICE); runs that differ go into DIR/errors-varying.tsv with two of their answers, and are not compared.
check: runs the port on each case that has br's answer, and compares status, standard output and standard error. A case named in a
  slices/*/errors.txt is answered: it has to be the same in all three, or the gate fails. With WHICH, prints the first 30 cases of the
  selection that differ and aren't answered ("differs NAME"); then each answered case that differs ("FAIL NAME"), then one JSON line:
  the verdict, how many cases, how many the same, how many answered, how many of those differ. Exit 0 PASS, 1 FAIL, 2 wrong use.
show: br's answer for case NAME, and with PORT the port's too, each as JSON.
Both sides are compared with the tokens that a run makes of its own masked (MASKS): a hash of the run's folder, a process or thread id, the
random part of a temporary name, the run's temporary folder where the oracle didn't put <folder>. No program could print those twice.

--warnings (after the mode): the other cases instead, those whose golden ends with another status than 2 or 7, and of each run only its
  status and standard error, kept in warnings-goldens.json and warnings-varying.tsv (the same places). The goldens keep no standard
  error where br answers (legacy/oracle.py passes it on only with ORACLE_SAY), so this is the only check of br's warnings there: a
  sidecar open to the group (12-24) had br warn on 5 of 129 real trackers, and the port didn't. Its output is conform's. With
  --warnings every captured case has to be the same: check prints each that isn't ("differs NAME"), and fails.
"""
import concurrent.futures
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
MASKS = [(re.compile(p), r) for p, r in [
    (r"sha256=[0-9a-f]{64}", "sha256=<hash>"),                                   # of the run's folder
    (r"-[0-9a-f]{24}\.lock", "-<hash>.lock"),                                   # a lease file named by the folder's hash
    (r"thread ('[^']*') \(\d+\)", r"thread \1 (<thread>)"),                   # a panic's thread id
    (re.escape(os.environ.get("ORACLE_WS", "/var/tmp/beads-rattle")) + r"/tmp[A-Za-z0-9_]{8}", "<tmp>"),
    (r"(\.vacuum-source-)[A-Za-z0-9]{6}", r"\1<random>"),
    (r"(Z-|\.restore-staging\.|beads_mem_)\d+", r"\1<pid>"),
]]


def masked(run):
    out = {}
    for key, value in run.items():
        if isinstance(value, str):
            for pattern, put in MASKS:
                value = pattern.sub(put, value)
        out[key] = value
    return out


def wrong_use():
    print(__doc__, file=sys.stderr)
    sys.exit(2)


args = sys.argv[1:]
if not args or args[0] not in ("capture", "check", "show"):
    wrong_use()
mode = args.pop(0)
warnings = "--warnings" in args
args = [a for a in args if a != "--warnings"]
kind = "warnings" if warnings else "errors"
into = pathlib.Path(".")
if mode == "capture":
    if len(args) < 2:
        wrong_use()
    br, clock = os.path.abspath(args.pop(0)), os.path.abspath(args.pop(0))
    if args[:1] == ["--into"]:
        if len(args) < 2:
            wrong_use()
        into = pathlib.Path(args[1])
        args = args[2:]
elif mode == "check":
    if not args:
        wrong_use()
    port = os.path.abspath(args.pop(0))
else:
    if not args:
        wrong_use()
    shown_name = args.pop(0)
    port = os.path.abspath(args.pop(0)) if args else None
jobs = int(args.pop(0)) if args and args[0].isdigit() else 8
prefixes = tuple(a for a in args if not a.startswith("@"))
named = set()
for a in args:
    if a.startswith("@"):
        named |= {line.strip() for line in pathlib.Path(a[1:]).read_text(encoding="utf-8").splitlines() if line.strip()}


def chosen(name):
    if mode == "show":
        return name == shown_name
    if not prefixes and not named:
        return True
    return name in named or (bool(prefixes) and name.startswith(prefixes))


goldens = json.loads(pathlib.Path("goldens.json").read_text(encoding="utf-8"))["cases"]
refused = {line.split("\t")[0] for line in pathlib.Path("differences.tsv").read_text(encoding="utf-8").splitlines()
           if line.strip() and not line.startswith("#")}
cases = []
for line in pathlib.Path("cases.tsv").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    cells = line.split("\t")
    name = cells[0]
    golden = goldens.get(name)
    if golden is None or (golden.get("exit") in (2, 7)) == warnings or name in refused or not chosen(name):
        continue
    stdin = cells[2].strip() if len(cells) > 2 else ""
    given = json.loads(stdin).encode("utf-8") if stdin.startswith('"') else bytes.fromhex(stdin[4:]) if stdin.startswith("hex:") else (
        pathlib.Path(stdin).read_bytes() if stdin else b"")
    cases.append((name, json.loads(cells[1]), given))

places = [pathlib.Path(".")] + sorted(p.parent for p in pathlib.Path("slices").glob("*/errors-goldens.json"))
if into not in places:
    places.append(into)
known, unstable = {}, set()
for place in places:
    g, v = place / f"{kind}-goldens.json", place / f"{kind}-varying.tsv"
    if g.exists():
        known.update(json.loads(g.read_text(encoding="utf-8")))
    if v.exists():
        unstable |= {line.split("\t")[0] for line in v.read_text(encoding="utf-8").splitlines() if line.strip()}


def play(command, run_args, given):
    try:
        run = subprocess.run([sys.executable, "-I", str(HERE / "oracle_err.py"), "legacy/oracle.py", *command, *run_args], input=given,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "out": "", "err": ""}
    tail = run.stdout.rsplit(b"\x1d", 1)
    if len(tail) != 2:
        return {"status": "no record", "out": "", "err": run.stderr.decode("utf-8", "replace")[-300:]}
    record = masked(json.loads(tail[1]))
    return {"status": record["status"], "err": record["err"]} if warnings else record


if mode == "show":
    print(json.dumps({"br": known.get(shown_name, "no answer of br's captured"), "varies": shown_name in unstable}, indent=1))
    if port and cases:
        print(json.dumps({"port": play(["--port", port], cases[0][1], cases[0][2])}, indent=1))
    sys.exit(0)

if mode == "capture":
    target = into / f"{kind}-goldens.json"
    own = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    todo = [c for c in cases if c[0] not in known and c[0] not in unstable]

    def save():
        text = json.dumps(dict(sorted(own.items())), indent=1, ensure_ascii=True) + "\n"
        target.with_suffix(".tmp").write_text(text, encoding="utf-8")
        os.replace(target.with_suffix(".tmp"), target)

    def thrice(case):
        name, run_args, given = case
        return name, [play([br, clock], run_args, given) for _ in range(3)]

    added = varied = 0
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool, open(into / f"{kind}-varying.tsv", "a", encoding="utf-8") as bad:
        for name, runs in pool.map(thrice, todo):
            if any(isinstance(r["status"], str) for r in runs):
                bad.write(f"{name}\tno answer\t{json.dumps(runs[0])}\n")
                varied += 1
            elif runs[0] == runs[1] == runs[2]:
                own[name] = runs[0]
                added += 1
            else:
                bad.write(f"{name}\t{json.dumps(runs[0])}\t{json.dumps(next(r for r in runs[1:] if r != runs[0]))}\n")
                varied += 1
            if (added + varied) % 250 == 0:
                save()
                bad.flush()
    save()
    print(json.dumps({"tool": f"errors_gate capture{' --warnings' if warnings else ''}", "into": str(into), "cases": len(cases),
                      "added": added, "varied": varied, "goldens_here": len(own)}))
    sys.exit(0)

answered = set()
for listed in sorted(pathlib.Path("slices").glob("*/errors.txt")):
    answered |= {line.strip() for line in listed.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")}
if warnings:
    answered = {c[0] for c in cases}  # with --warnings, every case
todo = [c for c in cases if c[0] in known]
missing = sorted(n for n in answered if n not in known and n not in unstable and chosen(n))


def compare(case):
    name, run_args, given = case
    return name, play(["--port", port], run_args, given) == known[name]


same = 0
answered_differ, open_differ = [], []
with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
    for name, ok in pool.map(compare, todo):
        same += ok
        if name in answered and not ok:
            answered_differ.append(name)
        elif not ok:
            open_differ.append(name)
if prefixes or named:
    # A slice's own selection: the cases still to do, the first 30 by name
    for name in sorted(open_differ)[:30]:
        print(f"differs {name}")
    if len(open_differ) > 30:
        print(f"... and {len(open_differ) - 30} more that differ")
for name in sorted(answered_differ):
    if warnings:
        print(f"differs {name}: the port's status or standard error differs from br's (show {name} PORT --warnings)")
    else:
        print(f"FAIL {name}: answered in an errors.txt, and the port's status, output or standard error differs from br's (show {name} PORT)")
if warnings:
    missing = []  # a case whose runs varied, or that has no capture yet, is counted in not_captured
for name in missing:
    print(f"FAIL {name}: answered in an errors.txt, and no answer of br's is captured for it (run capture first)")
listed_here = sum(1 for c in todo if c[0] in answered)
verdict = "PASS" if not answered_differ and not missing else "FAIL"
print(json.dumps({"verdict": verdict, "cases": len(todo), "same": same, "differ": len(todo) - same, "answered": listed_here,
                  "answered_differ": len(answered_differ),
                  "answered_not_captured": len(missing), "not_captured": len(cases) - len(todo)}))
sys.exit(0 if verdict == "PASS" else 1)
