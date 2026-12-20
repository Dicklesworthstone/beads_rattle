"""Write beads_rattle/proofs/Vectors.antt: each golden that the spec can compute, as an equation.

The cases of differences.tsv are those where `br` answers and the port refuses, each with its DISC number.
"""
import base64
import json
import pathlib

HERE = pathlib.Path(__file__).parent
NOW = 1790000000  # as in legacy/oracle.py
LIMIT = 9000  # bytes of input for one equation
OF_THE_SHELL = ("show_no_db", "comments_no_id")  # it refuses these without asking the core
PENDING = ("add_",)  # captured, and the spec has no function for them yet: conform.sh --pending add_

HEAD = """-- Goldens of the original, as computations of the spec. vectors.py writes this: don't edit.

from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Search use search
from Rattle.beads_rattle.specs.Show use comments, show
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, Ok, Result
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

-- `br` names no line when it fails.
abbrev pub is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def unpack(value):
    """A golden's bytes."""
    return value.encode() if isinstance(value, str) else base64.b64decode(value["base64"])


def listed(data):
    return "[ " + ", ".join(map(str, data)) + " ]" if data else "[]"


def inputs():
    """Each case's standard input. goldens.json has only its hash, so this reads the third field of cases.tsv."""
    found = {}
    for line in (HERE / "cases.tsv").read_text().splitlines():
        if line.startswith("#"):
            continue
        name, _, text = line.split("\t")
        found[name] = bytes.fromhex(text[4:]) if text.startswith("hex:") else json.loads(text).encode()
    return found


def texts(words):
    return "[ " + ", ".join(listed(word.encode()) for word in words) + " ]" if words else "[]"


def filtered(words):
    """The spec's function for `list`."""
    asked, limit, every = {"--status": [], "--type": [], "--label": []}, "0", "false"
    short = {"-s": "--status", "-t": "--type", "-l": "--label", "-a": "--all"}
    while words:
        word = words.pop(0)
        word = short.get(word, word)
        if word == "--all":
            every = "true"
        elif word == "--limit":
            limit = words.pop(0)
        else:
            asked[word].append(words.pop(0))
    states, kinds, labels = map(texts, asked.values())
    return f"list {limit} (record {{ states = {states}; kinds = {kinds}; labels = {labels}; all = {every} }})"


def call(words):
    """The spec's function for a command line that `br` accepts."""
    command, words = words[0], [word for word in words[1:] if word != "--json"]
    words = [word for word in words if word not in ("--no-db", "--no-auto-flush", "--no-daemon")]
    if command == "show":
        return f"show {texts(words)}"
    if command == "list":
        return filtered(words)
    if command == "search":
        limit = words.pop(words.index("--limit") + 1) if "--limit" in words else "50"
        asked = next(word for word in words if word not in ("--limit", "--all", "-a"))
        return f"search {limit} {str('--all' in words or '-a' in words).lower()} {listed(asked.encode())}"
    if command == "comments":
        return f"comments {listed(words[-1].encode())}"
    if command == "dep":
        return f"cycles {str('--blocking-only' in words).lower()} {str('--include-closed' in words).lower()}"
    options = {"--limit": "0" if command == "ready" else "50", "--sort": "hybrid"}
    deferred = "false"
    while words:
        word = words.pop(0)
        if word == "--include-deferred":
            deferred = "true"
        else:
            options[word] = words.pop(0)
    if command == "blocked":
        return f"blocked {options['--limit']}"
    return f"ready {NOW} {options['--limit']} Order.{options['--sort'].capitalize()} {deferred}"


def main():
    differences = {
        line.split("\t")[0] for line in (HERE / "differences.tsv").read_text().splitlines() if line and line[0] != "#"
    }
    text_of, lines, left, pending = inputs(), [HEAD], [], 0
    for name, case in json.loads((HERE / "goldens.json").read_text())["cases"].items():
        text = text_of[name]
        if name.startswith(PENDING):
            pending += 1
            continue
        if case["exit"] == 2 or len(text) > LIMIT or name in OF_THE_SHELL:
            left.append(name)
            continue
        answer = f"{call(case['arguments'])} {listed(text)}"
        out = listed(unpack(case["out"]))
        if case["arguments"][0] == "dep" and case["exit"] in (0, 5) and name not in differences:
            lines.append(f"pub {name} : {answer} ≡ Ok (record {{ text = {out}; status = {case['exit']} }})\n{name} = refl\n")
        elif case["exit"] == 0 and name not in differences:
            lines.append(f"pub {name} : {answer} ≡ Ok {out}\n{name} = refl\n")
        else:
            lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
    (HERE / "beads_rattle/proofs/Vectors.antt").write_text("\n".join(lines))
    print(len(lines) - 1, "vectors; pending:", pending, "; left to the running program:", " ".join(left))


main()
