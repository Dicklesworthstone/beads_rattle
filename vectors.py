"""Write beads_rattle/proofs/Vectors.antt: each golden that the spec can compute, as an equation.

The cases of differences.tsv are those where `br` answers and the port refuses, each with its DISC number.
"""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3

HERE = pathlib.Path(__file__).parent
DATABASES = json.loads((HERE / "legacy" / "databases" / "databases.json").read_text())
NOW = 1790000000  # as in legacy/oracle.py
LIMIT = 9000  # bytes of input for one equation
OF_THE_SHELL = ("show_no_db", "comments_no_id", "add_no_auto_flush")  # it refuses these without asking the core
# S13, the folder around the file: the configuration, the terminal, `br`'s database. The spec has no clause about them, and the
# goldens test them on the program alone.
OF_THE_FOLDER = ("setup_", "add_setup_", "add_format_", "add_tty", "db_", "add_db_")
# But for the order of comments, which depends on who made them (S6.4): here the database holds the same issues as the file.
OF_ROWS = ("db_comments_lived_own", "db_show_lived_own", "db_comments_lived_turned", "db_show_lived_turned")
NEXT = b"\x1e"  # legacy/oracle.py: between the answer and the files after it
# S1.1 and S1.9, the forms of the command line: the shell reads them (shell/src/line.rt), and the spec has no clause about
# them. What they ask of the core, other cases ask in the plain form; the goldens test the reading on the program alone.
OF_THE_LINE = ("cli_ready_", "cli_blocked_", "cli_show_", "cli_list_", "cli_search_", "cli_comment", "cli_dep_",
               "cli_before_", "cli_help", "cli_version", "cli_add_", "cli_json_", "cli_quiet_", "cli_upper_",
               "cli_nothing", "cli_lone_", "cli_command_")
PENDING = ()  # captured, and the spec has no function for them yet: conform.sh --pending
SHOWN_NOW = b"2026-09-21T14:13:20Z"  # NOW, as br prints it
ACTORS = ("BD_ACTOR", "BEADS_ACTOR", "USER", "LOGNAME", "USERNAME")
# Unicode's White_Space, which Rust's `str::trim` takes off. Python's `str.strip()` takes off more, such as U+001C.
WHITE = "\t\n\x0b\x0c\r \x85\xa0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202f\u205f\u3000"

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


def bundled(value):
    """A file of a bundle, as legacy/oracle.py writes it."""
    if value.startswith("hex:"):
        return bytes.fromhex(value[4:])
    if value.startswith("stored:"):
        kind, name = value[7:].partition("@")[0].split("/")
        return gzip.decompress(base64.b64decode(DATABASES[kind][name].removeprefix("gz:"), validate=True))
    return value.encode()


def configured_actor(text):
    """`actor` of config.yaml, as the shell reads it (shell/src/write.rt, `actor_in`): the last line `actor: VALUE`,
    trimmed, without a comment after ` #`, and without the quotes around it. ValueError where the shell refuses it."""
    found = None
    for line in text.split("\n"):
        if not line.startswith(("actor", '"actor', "'actor")):
            continue
        if not line.startswith("actor: "):
            raise ValueError(line)
        value = line[6:].strip(WHITE)
        for at in range(len(value) - 1):
            if value[at] in " \t" and value[at + 1] == "#":
                value = value[:at].strip(WHITE)
                break
        if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
            value = value[1:-1]
            if any(one in value for one in "\\\"'"):
                raise ValueError(line)
        elif not value or value[0] in "0123456789+-.~|>&*!%@`[{\"'#" or value.lower() in ("null", "true", "false"):
            raise ValueError(line)
        found = value
    return found


def added(arguments, text):
    """`comments add`: the spec's call, and the issues.jsonl that it reads. S12.2 to S12.4 are the shell's: this applies
    them to the case's words as the shell does, and the goldens check that, too. None where the shell decides without
    the core: a file that it can't read as text, a configuration that it refuses, and `-q` without `--json` (S12.6),
    where it prints nothing of the core's answer."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    files = ({path: bundled(value) for path, value in json.loads(text).items() if isinstance(value, str)}
             if "@bundle" in arguments else {".beads/issues.jsonl": text})
    words = [word for word in arguments if not word.startswith("@")][2:]
    after = words[words.index("--") + 1:] if "--" in words else []  # after `--` every word is text
    words = words[:words.index("--")] if "--" in words else words
    path, words = option(words, "-f", "--file")
    if path is not None and path != "-" and path not in files:
        return None  # the shell can't read it
    message, words = option(words, "-m", "--message")
    try:
        if path is not None:
            message = (bundled(env.get("stdin", "")) if path == "-" else files[path]).decode()  # `-`: standard input
        config = files.get(".beads/config.yaml", b"").decode()
    except UnicodeDecodeError:
        return None
    author, words = option(words, "--author")
    actor, words = option(words, "--actor")
    _, words = option(words, "--lock-timeout")
    flags = {word for word in words if word.startswith("-")}
    if flags & {"-q", "--quiet"} and "--json" not in flags:
        return None
    words = [word for word in words if not word.startswith("-")] + after
    target, said = words[0], message if message is not None else " ".join(words[1:])
    # The first of the three that is there decides, also if it is blank (write.rt, `layer_actor`).
    if actor is None and "BD_ACTOR" not in env:
        try:
            actor = configured_actor(config)
        except ValueError:
            return None
    elif actor is None:
        actor = env["BD_ACTOR"]
    layer = actor.strip(WHITE) if actor is not None and actor.strip(WHITE) else None
    who = next((one for one in (author, layer, *map(env.get, ACTORS)) if one and one.strip(WHITE)), "unknown")
    now = f"(or_no_date (date {listed(SHOWN_NOW)}))"
    call = (f"comments_add {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {listed(target.encode())}"
            f" {listed(who.encode())} {listed(said.encode())}")
    return call, files[".beads/issues.jsonl"]


def beside(text):
    """What a database adds that holds the same issues as the file beside it (S6.4, S13.3): the numbers of the comments whose
    dates have the form that `br` gives its own, and the file with the paths that only the database has. The shell reads both
    from the database's pages (shell/src/merge.rt), and the goldens check that, too."""
    files = {path: bundled(value) for path, value in json.loads(text).items()}
    main = bytearray(files[".beads/beads.db"])
    main[18:20] = b"\1\1"  # without its WAL, which is empty
    rows = sqlite3.connect(":memory:")
    rows.deserialize(bytes(main))
    own = [number for number, date in rows.execute("select id, created_at from comments order by id") if date[10] == " "]
    paths = dict(rows.execute("select id, source_repo_path from issues where source_repo_path is not null"))
    lines = [json.loads(line) for line in files[".beads/issues.jsonl"].splitlines()]
    lines = [line | ({"source_repo_path": paths[line["id"]]} if line["id"] in paths else {}) for line in lines]
    return own, "".join(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n" for line in lines).encode()


def call(words, own=()):
    """The spec's function for a command line that `br` accepts."""
    command, words = words[0], [word for word in words[1:] if word != "--json"]
    words = [word for word in words if word not in ("--no-db", "--no-auto-flush", "--no-daemon")]
    if command == "show":
        return f"show {listed(own)} {texts(words)}"
    if command == "list":
        return filtered(words)
    if command == "search":
        limit = words.pop(words.index("--limit") + 1) if "--limit" in words else "50"
        asked = next(word for word in words if word not in ("--limit", "--all", "-a"))
        return f"search {limit} {str('--all' in words or '-a' in words).lower()} {listed(asked.encode())}"
    if command == "comments":
        return f"comments {listed(own)} {listed(words[-1].encode())}"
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
    # port-doctor.sh compares this with goldens.json: after each capture, run this again, and check-spec.sh.
    goldens = (HERE / "goldens.json").read_bytes()
    head = HEAD + f"-- from goldens.json sha256 {hashlib.sha256(goldens).hexdigest()}\n"
    text_of, lines, left, pending, stale = inputs(), [head], [], 0, []
    for name, case in json.loads(goldens)["cases"].items():
        arguments, text = text_of[name]
        if arguments != case["arguments"] or hashlib.sha256(text).hexdigest() != case["stdin_sha256"]:
            stale.append(name)  # the case changed after its capture: conform.sh calls it UNCLEAR
            continue
        if PENDING and name.startswith(PENDING):
            pending += 1
            continue
        if name in OF_ROWS:
            own, rows = beside(text)
            lines.append(f"pub {name} : {call(arguments[1:], own)} {listed(rows)} ≡ Ok {listed(unpack(case['out']).partition(NEXT)[0])}\n"
                         f"{name} = refl\n")
            continue
        if name.startswith(OF_THE_FOLDER) or name.startswith(OF_THE_LINE):
            left.append(name)
            continue
        if [word for word in case["arguments"] if not word.startswith("@")][:2] == ["comments", "add"]:
            made = added(case["arguments"], text)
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
