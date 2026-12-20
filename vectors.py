"""Write beads_rattle/proofs/Vectors.antt: each golden that the spec can compute, as an equation.

The cases of differences.tsv are those where `br` answers and the port refuses, each with its DISC number.
"""
import base64
import hashlib
import json
import pathlib

HERE = pathlib.Path(__file__).parent
NOW = 1790000000  # as in legacy/oracle.py
LIMIT = 9000  # bytes of input for one equation
OF_THE_SHELL = ("show_no_db", "comments_no_id", "add_no_auto_flush")  # it refuses these without asking the core
PENDING = ()  # captured, and the spec has no function for them yet: conform.sh --pending
SHOWN_NOW = b"2026-09-21T14:13:20Z"  # NOW, as br prints it
ACTORS = ("BD_ACTOR", "BEADS_ACTOR", "USER", "LOGNAME", "USERNAME")

HEAD = """-- Goldens of the original, as computations of the spec. vectors.py writes this: don't edit.

from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Search use search
from Rattle.beads_rattle.specs.Show use comments, show
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Write use comments_add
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
    """Each case's arguments and standard input. goldens.json has only a hash of the input, so this reads cases.tsv."""
    found = {}
    for line in (HERE / "cases.tsv").read_text().splitlines():
        if line.startswith("#"):
            continue
        name, arguments, text = line.split("\t")
        found[name] = (json.loads(arguments), bytes.fromhex(text[4:]) if text.startswith("hex:") else json.loads(text).encode())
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


def option(words, *names):
    """The value of the last of these options, and the words without them."""
    value, rest = None, []
    while words:
        word = words.pop(0)
        if word in names and words:
            value = words.pop(0)
        else:
            rest.append(word)
    return value, rest


def added(arguments, text):
    """`comments add`: the spec's call, and the issues.jsonl that it reads. S12.2 to S12.4 are the shell's: this applies
    them to the case's words, and the goldens check that, too. None if the text comes from a file that isn't there."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    files = json.loads(text) if "@bundle" in arguments else {".beads/issues.jsonl": text}
    config = dict(line.split(": ", 1) for line in files.get(".beads/config.yaml", "").splitlines() if ": " in line)
    words = [word for word in arguments if not word.startswith("@")][2:]
    after = words[words.index("--") + 1:] if "--" in words else []  # after `--` every word is text
    words = words[:words.index("--")] if "--" in words else words
    path, words = option(words, "-f", "--file")
    if path is not None and path != "-" and path not in files:
        return None  # the shell can't read it
    message, words = option(words, "-m", "--message")
    message = message if path is None else "" if path == "-" else files[path]  # `-` is standard input: empty here
    author, words = option(words, "--author")
    actor, words = option(words, "--actor")
    _, words = option(words, "--lock-timeout")
    flags = {word for word in words if word.startswith("-")}
    words = [word for word in words if not word.startswith("-")] + after
    target, said = words[0], message if message is not None else " ".join(words[1:])
    layer = next((one for one in (actor, env.get("BD_ACTOR"), config.get("actor")) if one and one.strip()), None)
    who = next((one for one in (author, layer, *map(env.get, ACTORS)) if one and one.strip()), "unknown")
    now = f"(or_no_date (date {listed(SHOWN_NOW)}))"
    call = (f"comments_add {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {listed(target.encode())}"
            f" {listed(who.encode())} {listed(said.encode())}")
    return call, files[".beads/issues.jsonl"].encode()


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
    text_of, lines, left, pending, stale = inputs(), [HEAD], [], 0, []
    for name, case in json.loads((HERE / "goldens.json").read_text())["cases"].items():
        arguments, text = text_of[name]
        if arguments != case["arguments"] or hashlib.sha256(text).hexdigest() != case["stdin_sha256"]:
            stale.append(name)  # the case changed after its capture: conform.sh calls it UNCLEAR
            continue
        if PENDING and name.startswith(PENDING):
            pending += 1
            continue
        if [word for word in case["arguments"] if not word.startswith("@")][:2] == ["comments", "add"]:
            made = added(case["arguments"], text.decode())
            if case["exit"] == 2 or made is None or len(made[1]) > LIMIT or name in OF_THE_SHELL:
                left.append(name)
                continue
            answer = f"{made[0]} {listed(made[1])}"
            out, _, files = unpack(case["out"]).partition(b"\x1e")
            if case["exit"] == 0 and name not in differences:
                file = next(content for path, mode, content in json.loads(files) if path == ".beads/issues.jsonl")
                lines.append(f"pub {name} : {answer} ≡ Ok (record {{ out = {listed(out)}; file = {listed(file.encode())} }})\n"
                             f"{name} = refl\n")
            else:
                lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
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
    print(len(lines) - 1, "vectors; pending:", pending, "; changed since they were captured:", " ".join(stale) or "none",
          "; left to the running program:", " ".join(left))


main()
