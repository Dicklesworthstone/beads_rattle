"""Write beads_rattle/proofs/Vectors.antt: each golden that the spec can compute, as an equation.

The cases of differences.tsv are those where `br` answers and the port refuses, each with its DISC number.
"""
import base64
import datetime
import gzip
import hashlib
import json
import math
import pathlib
import re
import sqlite3
import tempfile
import zlib

HERE = pathlib.Path(__file__).parent
DATABASES = json.loads((HERE / "legacy" / "databases" / "databases.json").read_text())
NOW = 1790000000  # as in legacy/oracle.py
LIMIT = 9000  # bytes of input for one equation
OF_THE_SHELL = ("show_no_db", "comments_no_id", "add_no_auto_flush", "ready_clock_in_2013", "ready_clock_in_2107")  # no equation for these
# The port refused them once, without asking the core. It answers them now as `br` does, and conform tests them. And an equation
# named show_no_db would hide the spec's function show_no_db, a Scope error (12-26)
# S13, the folder around the file: the configuration, the terminal, `br`'s database. The spec has no clause about them, and the
# goldens test them on the program alone.
OF_THE_FOLDER = ("setup_", "add_setup_", "add_format_", "add_tty", "db_", "add_db_", "dmgw_", "update_policy", "update_inherited",
                 "update_env_", "update_tty", "update_db_", "update_below", "update_no_file", "update_attribution",
                 "update_label_add_db_", "update_label_set_none_db_", "update_tick_add_db_",
                 "close_env_", "close_tty", "close_policy", "close_inherited", "close_below", "close_no_file", "close_db_",
                 "create_env_", "create_tty", "create_policy", "create_inherited", "create_below", "create_no_file", "create_db_",
                 "create_prefix_env", "create_prefix_home", "create_priority_env", "create_priority_home",
                 # Slices 89 to 93 and 95 to 99: the policy's rules, a file outside, a database with other rows, what ends a command first, odd
                 # states of the folder, what the settings give, dates in other forms in the database, the rows that a write keeps, and a database of
                 # another schema. The closes with `--suggest-next` are the core's, but for the terminal's form, and so are the ids whose length the
                 # settings say (slices/96-defaults/vectors.py)
                 "closerx_", "closerule_epic_", "closerule_gate_", "closerule_over_", "closerule_next_far_tty", "outfile_", "unslotted_", "early_",
                 "oddly_", "olddate_", "keptrow_", "otherschema_", "defaulted_color_", "defaulted_priority", "defaulted_type", "defaulted_both", "defaulted_wrong_", "defaulted_page_", "defaulted_q_labels_",
                 *(f"{command}_{state}" for command in ("link", "unlink", "reopen") for state in (
                     "db_", "env_", "tty", "policy", "configured", "inherited", "below", "no_file", "before", "last_touched")))
# What the settings for `create` may be: a prefix as plain text. The shell refuses the others that count.
PREFIX = re.compile(r"^issue[_-]prefix: *(?:'([^'\n]*)'|\"([^\"\\\n]*)\"|([A-Za-z][^\"'\n]*?))? *(?: #.*)?$", re.M)
SETTING = re.compile(r"^(?:prefix|default_priority|default_type|min_hash_length|max_hash_length|max_collision_prob):", re.M)
# But for the order of comments, which depends on who made them (S6.4): here the database holds the same issues as the file.
OF_ROWS = ("db_comments_lived_own", "db_show_lived_own", "db_comments_lived_turned", "db_show_lived_turned")
NEXT = b"\x1e"  # legacy/oracle.py: between the answer and the files after it
# S1.1 and S1.9, the forms of the command line: the shell reads them (shell/src/line.rt), and the spec has no clause about
# them. What they ask of the core, other cases ask in the plain form; the goldens test the reading on the program alone.
OF_THE_LINE = ("cli_ready_", "cli_blocked_", "cli_show_", "cli_list_", "cli_search_", "cli_comment", "cli_dep_",
               "cli_before_", "cli_help", "cli_version", "cli_add_", "cli_json_", "cli_quiet_", "cli_upper_",
               "cli_nothing", "cli_lone_", "cli_command_", "cli_sync_", "update_cli_")
PENDING = ()  # captured, and the spec has no function for them yet: conform.sh --pending
WISP = re.compile(r"-wisp-", re.I)
ACTORS = ("BD_ACTOR", "BEADS_ACTOR", "USER", "LOGNAME", "USERNAME")
# The options of `update` that the core gets, and what of a Change each one is
CHANGES = {"--status": "status", "-s": "status", "--priority": "level", "-p": "level", "--transition-comment": "comment",
           "--if-unchanged": "unchanged", "--description-file": "file", "--actor": "actor",
           "--title": "title", "--description": "description", "-d": "description", "--body": "description", "--design": "design",
           "--acceptance-criteria": "acceptance_criteria", "--acceptance": "acceptance_criteria", "--prerequisites": "prerequisites",
           "--notes": "notes", "--assignee": "assignee", "--owner": "owner"}
# And those that may stand there several times. `--set-labels` says one list, whatever their number.
LISTED = {"--append-notes": "added", "--check-acceptance": "ticked", "--uncheck-acceptance": "unticked", "--add-acceptance": "more",
          "--add-label": "labels_in", "--remove-label": "labels_out", "--set-labels": "set", "--labels": "set"}
# And of `close`: what of a Closing each one is. None is an option that says nothing to the core.
CLOSINGS = {"--reason": "reason", "-r": "reason", "--session": "session", "--transition-comment": "comment", "--actor": "actor",
            "--agent-name": None, "--harness": None, "--model": None, "--bypass-reason": "bypass"}
# And of `create`: what of a Creation each one is, and which of them are texts of the issue.
CREATIONS = {"--title": "title", "--type": "kind", "-t": "kind", "--priority": "level", "-p": "level", "--status": "status",
             "-s": "status", "--slug": "slug", "--parent": "parent", "--deps": "needs", "--labels": "labels", "-l": "labels",
             "--description": "description", "-d": "description", "--body": "description", "--description-file": "file",
             "--acceptance-criteria": "acceptance_criteria", "--acceptance": "acceptance_criteria", "--assignee": "assignee",
             "-a": "assignee", "--prerequisites": "prerequisites", "--owner": "owner", "--external-ref": "external_ref",
             "--estimate": "minutes", "-e": "minutes", "--actor": "actor", "--agent-name": None, "--harness": None, "--model": None}
# And of `dep add`, `dep remove` and `reopen`.
LINKINGS = {"--type": "kind", "-t": "kind", "--metadata": "metadata", "--actor": "actor"}
REOPENINGS = {"--reason": "reason", "-r": "reason", "--actor": "actor", "--agent-name": None, "--harness": None, "--model": None}
TEXTS = ("description", "acceptance_criteria", "prerequisites", "assignee", "owner", "external_ref")
# Unicode's White_Space, which Rust's `str::trim` takes off. Python's `str.strip()` takes off more, such as U+001C.
WHITE = "\t\n\x0b\x0c\r \x85\xa0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202f\u205f\u3000"

HEAD = """-- Goldens of the original, as computations of the spec. vectors.py writes this: don't edit.

from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Close use issues_close
from Rattle.beads_rattle.specs.Create use issue_create, seeds, size_for
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Dep use dep_add, dep_remove
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Reopen use issues_reopen
from Rattle.beads_rattle.specs.Search use search
from Rattle.beads_rattle.specs.Show use comments, show
from Rattle.beads_rattle.specs.SetupMore use show_no_db
from Rattle.beads_rattle.specs.Sync use flushed, status
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Update use issues_update
from Rattle.beads_rattle.specs.Write use comments_add
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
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
    if value.startswith("zhex:"):
        return zlib.decompress(bytes.fromhex(value[5:]))
    if value.startswith("stored:"):
        stored, *changes = value[7:].split("|")
        kind, name = stored.partition("@")[0].split("/")
        data = bytearray(gzip.decompress(base64.b64decode(DATABASES[kind][name].removeprefix("gz:"), validate=True)))
        for change in changes:
            at, _, new = change.partition("=")
            data[int(at):int(at) + len(new) // 2 if new else None] = bytes.fromhex(new)
        return bytes(data)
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


def layer_actor(actor, env, config):
    """The actor of `--actor`, BD_ACTOR or config.yaml, trimmed, or None. The first of the three that is there decides, also
    if it is blank (write.rt, `layer_actor`). ValueError where the shell refuses the configuration."""
    if actor is None:
        actor = env["BD_ACTOR"] if "BD_ACTOR" in env else configured_actor(config)
    return (actor or "").strip(WHITE) or None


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
    message, words = option(words, "-m", "--message", "--content")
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
    try:
        layer = layer_actor(actor, env, config)
    except ValueError:
        return None
    who = next((one for one in (author, layer, *map(env.get, ACTORS)) if one and one.strip(WHITE)), "unknown")
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    call = (f"comments_add {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {listed(target.encode())}"
            f" {listed(who.encode())} {listed(said.encode())}")
    return call, files[".beads/issues.jsonl"]


def maybe(value):
    return "None" if value is None else f"Some {listed(value)}"


def changed(arguments, text):
    """`update`: the spec's call, and the issues.jsonl that it reads. As `added`, this does the shell's part: the options, the
    description's file, the actor. None where the shell decides without the core: no id, an option that the port refuses, a
    description that isn't text, a configuration that it refuses, and `-q` without `--json`."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    files = ({path: bundled(value) for path, value in json.loads(text).items() if isinstance(value, str)}
             if "@bundle" in arguments else {".beads/issues.jsonl": text})
    words = [word for word in arguments if not word.startswith("@")][1:]
    ids, given, several, flags = [], {}, {name: [] for name in LISTED.values()}, set()
    while words:
        word = words.pop(0)
        name, equals, value = word.partition("=")
        if not word.startswith("-"):
            ids.append(word)
        elif word in ("--json", "--no-db", "--claim", "--force", "-q"):
            flags.add(word)
        elif name in LISTED:
            several[LISTED[name]].append((value if equals else words.pop(0)).encode())
        elif name in CHANGES:
            given[CHANGES[name]] = (value if equals else words.pop(0)).encode()
        else:
            return None
    if not ids or ("-q" in flags and "--json" not in flags) or ".beads/issues.jsonl" not in files:
        return None
    path = given.pop("file", None)
    try:
        if path is not None:
            stdin = env.get("stdin", "")
            data = bundled(stdin) if path == b"-" else files.get(path.decode())
            if data is None:
                return None  # the shell can't read it
            data.decode()
            given["description"] = data
        config = files.get(".beads/config.yaml", b"").decode()
        layer = layer_actor(given.pop("actor").decode() if "actor" in given else None, env, config)
    except ValueError:  # also UnicodeDecodeError
        return None
    who = layer or env.get("USER", "").strip(WHITE) or "unknown"
    status, level, comment, unchanged = (maybe(given.pop(key, None)) for key in ("status", "level", "comment", "unchanged"))
    named = ", ".join(f"record {{ key = {listed(key.encode())}; text = {listed(value)} }}" for key, value in given.items())
    labels = several.pop("set")
    lists = " ".join(f"{name} = {'[ ' + ', '.join(map(listed, values)) + ' ]' if values else '[]'};" for name, values in several.items())
    change = (f"(record {{ texts = {'[ ' + named + ' ]' if named else '[]'}; status = {status}; level = {level}; comment = {comment};"
              f" unchanged = {unchanged}; {lists} labels_set = {maybe(b','.join(labels) if labels else None)};"
              f" claim = {str('--claim' in flags).lower()};"
              f" force = {str('--force' in flags).lower()}; actor = {listed(who.encode())} }})")
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    call = (f"issues_update {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {change} {texts(ids)}")
    return call, files[".beads/issues.jsonl"]


def closed(arguments, text):
    """`close`: as `changed` for `update`."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    words = [word for word in arguments if not word.startswith("@")][1:]
    ids, given, flags = [], {}, set()
    while words:
        word = words.pop(0)
        name, equals, value = word.partition("=")
        if not word.startswith("-"):
            ids.append(word)
        elif word in ("--json", "--robot", "--no-db", "--force", "-f", "-q", "--suggest-next", "--bypass-policy"):
            flags.add({"-f": "--force", "--robot": "--json"}.get(word, word))
        elif name in CLOSINGS:
            given[CLOSINGS[name]] = (value if equals else words.pop(0)).encode()
        elif word.startswith("-r"):
            given["reason"] = word[2:].encode()
        else:
            return None
    if not ids or "@bundle" in arguments or ("-q" in flags and "--json" not in flags):
        return None
    if bool(given.get("bypass", b"").strip()) != ("--bypass-policy" in flags):
        return None
    who = layer_actor(given["actor"].decode() if "actor" in given else None, env, "") or env.get("USER", "").strip(WHITE) or "unknown"
    reason, session, comment = (maybe(given.get(key)) for key in ("reason", "session", "comment"))
    closing = (f"(record {{ reason = {reason}; session = {session}; comment = {comment}; next = {str('--suggest-next' in flags).lower()};"
               f" force = {str('--force' in flags).lower()}; actor = {listed(who.encode())} }})")
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    return f"issues_close {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {closing} {texts(ids)}", text


def sorted_out(arguments, options):
    """The command line of a write in three: words, values of `options`, and flags. None where the shell decides without the core: beside
    a folder, with another option, and with `-q` alone."""
    words, given, flags = [], {}, set()
    left = [word for word in arguments if not word.startswith("@")]
    if "@bundle" in arguments:
        return None
    while left:
        word = left.pop(0)
        name, equals, value = word.partition("=")
        if not word.startswith("-"):
            words.append(word)
        elif word in ("--json", "--robot", "--no-db", "-q"):
            flags.add({"--robot": "--json"}.get(word, word))
        elif name in options:
            given[options[name]] = value if equals else left.pop(0)
        elif word[:2] in options:
            given[options[word[:2]]] = word[2:]
        else:
            return None
    return None if "-q" in flags and "--json" not in flags else (words, given, flags)


def acting(arguments, given):
    """Who writes, as `write::actor_of` in the shell has it, without a folder."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    return (layer_actor(given.get("actor"), env, "") or env.get("USER", "").strip(WHITE) or "unknown").encode()


def linked(arguments, text):
    """`dep add` and `dep remove`: as `changed` for `update`."""
    found = sorted_out(arguments, LINKINGS)
    if found is None or len(found[0]) != 4:
        return None
    (_, command, id_, target), given, flags = found
    kind, metadata = (given[name].encode() if name in given else None for name in ("kind", "metadata"))
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    asked = f"{now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()}"
    ids = f"{listed(id_.encode())} {listed(target.encode())}"
    if command == "add":
        return f"dep_add {asked} {listed(acting(arguments, given))} {ids} {listed(b'blocks' if kind is None else kind)} ({maybe(metadata)})", text
    return f"dep_remove {asked} {ids} ({maybe(kind)})", text


def reopened(arguments, text):
    """`reopen`: as `changed` for `update`."""
    found = sorted_out(arguments, REOPENINGS)
    if found is None or len(found[0]) < 2:
        return None
    words, given, flags = found
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    reason = maybe(given["reason"].encode() if "reason" in given else None)
    return (f"issues_reopen {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {listed(acting(arguments, given))}"
            f" ({reason}) {texts(words[1:])}"), text


def created(arguments, text):
    """`create`: as `changed` for `update`, and the ten texts that are hashed, with their hashes as numbers. The oracle shows
    the folder as `<folder>`, and its name as `<name>`."""
    env = {word[1:].split("=", 1)[0]: word.split("=", 1)[1] for word in arguments if word.startswith("@") and "=" in word}
    files = ({path: bundled(value) for path, value in json.loads(text).items() if isinstance(value, str)}
             if "@bundle" in arguments else {".beads/issues.jsonl": text})
    words = [word for word in arguments if not word.startswith("@")][1:]
    given, lists, flags = {}, {"labels": [], "needs": []}, set()
    while words:
        word = words.pop(0)
        name, equals, value = word.partition("=")
        if not word.startswith("-"):
            given["title"] = word.encode()
        elif word in ("--json", "--no-db", "--silent", "-q"):
            flags.add(word)
        elif name in CREATIONS:
            value = value if equals else words.pop(0)
            if CREATIONS[name] in lists:
                lists[CREATIONS[name]] += value.split(",")
            else:
                given[CREATIONS[name]] = value.encode()
        else:
            return None
    if not given.get("title") or ("-q" in flags and not flags & {"--json", "--silent"}) or ".beads/issues.jsonl" not in files:
        return None
    path = given.pop("file", None)
    try:
        if path is not None:
            data = bundled(env.get("stdin", "")) if path == b"-" else files.get(path.decode())
            if data is None:
                return None  # the shell can't read it
            data.decode()
            given["description"] = data
        config = files.get(".beads/config.yaml", b"").decode()
        layer = layer_actor(given.pop("actor").decode() if "actor" in given else None, env, config)
    except ValueError:  # also UnicodeDecodeError
        return None
    if any(len(value) > 3000 for value in given.values()):
        return None  # left to the program
    who = layer or env.get("USER", "").strip(WHITE) or "unknown"
    title, minutes = given.pop("title"), given.pop("minutes", None)
    if minutes is not None and not 0 <= int(minutes) < 2**31:
        return None
    prefix = b"zz"  # the oracle's own config.yaml
    if "@bundle" in arguments:  # else the database's, if there is one, which the shell reads
        # A key in quotes or below another one, and a value on the next line: the shell alone reads those.
        config = config.replace("\r\n", "\n")
        found, asked = PREFIX.search(config), re.search(r"^[^#\n]*issue[_-]prefix", config, re.M | re.I)
        if SETTING.search(config) or bool(found) != bool(asked) or re.search(r"^issue[_-]prefix: *\n ", config, re.M):
            return None
        value = next((one for one in found.groups() if one is not None), None) if found else None
        if found and found[3] and found[3].lower() in ("true", "false", "null"):
            return None
        prefix = None if value is None else value.encode()
        if prefix is None and any(name.startswith(".beads/beads.db") for name in files):
            return None
    kind, level, status, parent, slug = (maybe(given.pop(key, None)) for key in ("kind", "level", "status", "parent", "slug"))
    named = ", ".join(f"record {{ key = {listed(key.encode())}; text = {listed(value)} }}" for key, value in given.items() if key in TEXTS)
    creation = (f"(record {{ title = {listed(title)}; kind = {kind}; level = {level}; status = {status};"
                f" texts = {'[ ' + named + ' ]' if named else '[]'}; minutes = {'None' if minutes is None else f'Some {int(minutes)}'};"
                f" labels = {texts(lists['labels'])}; parent = {parent}; needs = {texts(lists['needs'])}; slug = {slug};"
                f" actor = {listed(who.encode())}; prefix = {maybe(prefix)}; repo = {listed(b'<name>')}; place = {listed(b'<folder>')};"
                f" silent = {str('--silent' in flags).lower()} }})")
    at = clock_in(arguments)
    fields = (title, given.get("description", b""), who.encode(), str(at if at < 2**63 else 0).encode())
    hashed = [b"".join(b"%d:%s" % (len(field), field) for field in (*fields, b"%d" % nonce)) for nonce in range(10)]
    numbers = [int.from_bytes(hashlib.sha256(seed).digest()[:8], "big") for seed in hashed]
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    call = f"issue_create {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()} {creation} {listed(numbers)}"
    return call, files[".beads/issues.jsonl"], f"seeds {now} {creation} ≡ [ {', '.join(map(listed, hashed))} ]", fields


def after(case):
    """What the golden of a command that writes says: the answer, and the file, or None for the file if it wasn't written. `br`
    makes a copy in the history before each write."""
    out, _, files = unpack(case["out"]).partition(b"\x1e")
    left = {path: content for path, _, content in json.loads(files)}
    written = any(path.startswith(".beads/.br_history/issues.") for path in left)
    return out, left[".beads/issues.jsonl"].encode() if written else None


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


def rust_lines(text):
    """The lines that br's hash of the file has: without the blanks around them, and none that is empty."""
    return [line.strip(b" \t\n\r\x0b\x0c") for line in text.split(b"\n") if line.strip(b" \t\n\r\x0b\x0c")]


def file_hash(text):
    return hashlib.sha256(b"".join(line + b"\n" for line in rust_lines(text))).hexdigest()


def standing(files, no_db, at):
    """S15.4 to S15.6, and S15.9: what SQLite reads in the case's database, and what lies beside it. The shell reads the same from
    the pages (shell/src/store/standing.rt, write.rt), so the goldens check that, too. None where SQLite can't read it."""
    text, sides = files.get("issues.jsonl"), {side: files.get("beads.db" + side) for side in ("", "-wal", "-shm", "-journal")}
    it = {"dirty": 0, "owes": False, "rows": 0, "outgoing": 0, "exported": None, "imported": None, "hash": None, "newer": False,
          "missing": False, "foreign": False, "lone": False, "torn": False, "journal": False, "held": ".beads.lock" in files}
    if no_db or sides[""] is None:
        if text is not None:
            kept = [one for one in map(json.loads, rust_lines(text)) if not one.get("ephemeral") and not WISP.search(one["id"])]
            it |= {"outgoing": len(kept), "hash": file_hash(text).encode(), "imported": shown_at(at)[:-1] + b"+00:00"}
    else:
        with tempfile.TemporaryDirectory() as folder:
            for side in ("", "-wal"):
                if sides[side] is not None:
                    pathlib.Path(folder, "x" + side).write_bytes(sides[side])
            rows = sqlite3.connect(pathlib.Path(folder, "x"))
            rows.text_factory = bytes
            try:
                known = {key: value for key, value in rows.execute("select key, value from metadata") if value}
                ids = [(id_.decode(), short) for id_, short in rows.execute("select id, ephemeral from issues")]
                it["dirty"] = rows.execute("select count(*) from dirty_issues").fetchone()[0]
            except sqlite3.Error:
                return None
            finally:
                rows.close()
        if text is not None and not ids and int.from_bytes(sides[""][60:64], "big") != 19:
            return standing(files, True, at)  # S119.2: beside a database of another schema without any issue, br reads the file alone
        it |= {"owes": known.get(b"needs_flush") == b"true", "rows": len(ids), "exported": known.get(b"last_export_time"),
               "outgoing": sum(short == 0 and not WISP.search(id_) for id_, short in ids), "imported": known.get(b"last_import_time"),
               "hash": known.get(b"jsonl_content_hash")}
        it["newer"] = text is not None and (known.get(b"jsonl_unimported_source") == b"true" or it["hash"] != file_hash(text).encode())
    if no_db or sides[""] is not None:
        it |= {"missing": sides[""] is None and text is not None,
               "foreign": sides[""] is not None and not sides[""].startswith(b"SQLite format 3\0"),
               "lone": sides["-shm"] is not None and sides["-wal"] is None, "torn": 0 < len(sides["-wal"] or b"") < 32,
               "journal": sides["-journal"] is not None}
    return it


def synced(name, arguments, text):
    """The spec's call for a case of `sync`, and whether it can be refused: for a line of the file, or for the policy's name. Then a
    refusal is an equation, too, and else the shell's (S13). None where the shell decides alone: the command line, the locks, the set-up, a terminal,
    and `-q` without JSON; and where a flush finds something to write."""
    if not name.startswith(("sync_status_", "sync_flush_opt_policy", "sync_flush_opt_json", "sync_flush_opt_quiet")) or "_lock_" in name or "@tty" in arguments:
        return None
    special = ("mode:", "link:", "fifo:", "hard:")
    said = {path.removeprefix(".beads/"): value for path, value in json.loads(text).items()
            if path.startswith(".beads/") and isinstance(value, str)}
    if any(path.startswith(("issues", "beads.db")) and value.startswith(special) for path, value in said.items()):
        return None
    files = {path: bundled(value.removeprefix("old:")) for path, value in said.items()
             if not value.startswith(special) and (path != ".beads.lock" or value.startswith("old:"))}
    if len(files.get("issues.jsonl", b"")) > LIMIT:
        return None
    words = [word for word in arguments if not word.startswith("@")]
    if {"--help", "-h", "--version", "-V"} & set(words):
        return None  # the shell prints the help or the version, and asks the core nothing (DISC-023 until slice 17)
    is_json, is_quiet = bool({"--json", "--robot"} & set(words)), "-q" in words
    if "--flush-only" in words:
        word, _ = option(words, "--error-policy")
        return f"flushed {str(is_json).lower()} {str(is_quiet).lower()} {listed((word if word is not None else 'strict').encode())}", word is not None
    if is_quiet and not is_json:
        return None
    lines, no_db = rust_lines(files.get("issues.jsonl", b"")), "--no-db" in words
    is_marked = any(line.startswith((b"<<<<<<<", b"=======", b">>>>>>>", b"|||||||")) for line in files.get("issues.jsonl", b"").split(b"\n"))
    is_alone = no_db or "beads.db" not in files
    if is_marked and is_alone:
        return None  # the shell counts the file's issues first, and can't
    try:
        for line in () if is_marked else lines:
            json.loads(line)["id"].encode()
        is_broken = False
    except (ValueError, KeyError, TypeError, AttributeError):
        is_broken = True
    it = standing({} if is_broken and is_alone else files, no_db, clock_in(arguments))
    if it is None:
        return None
    shown = "; ".join(f"{key} = {term(value)}" for key, value in it.items())
    file = "None" if "issues.jsonl" not in files else f"(Some {listed(files['issues.jsonl'])})"
    return f"status {str(is_json).lower()} {file} (record {{ {shown} }})", is_broken


def term(value):
    if value is None:
        return "None"
    if isinstance(value, bytes):
        return f"Some {listed(value)}"
    return str(value).lower()


def call(words, own=(), at=NOW * 10**9):
    """The spec's function for a command line that `br` accepts."""
    command, words = words[0], [word for word in words[1:] if word != "--json"]
    no_db = "--no-db" in words
    words = [word for word in words if word not in ("--no-db", "--no-auto-flush", "--no-daemon")]
    if command == "show":
        # with --no-db, the file alone (SetupMore's show_no_db): no column that the database fills, such as source_repo
        # (12-26: show_upper_no_db had been written as a show of the database, and was refused)
        return f"show_no_db {texts(words)}" if no_db else f"show {listed(own)} {texts(words)}"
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
    return f"ready {database_second(at)} {options['--limit']} Order.{options['--sort'].capitalize()} {deferred}"


def clock_in(arguments):
    """The case's clock, in nanoseconds since 1970: `@clock`, or NOW."""
    whole, _, part = next((word.partition("=")[2] for word in arguments if word.startswith("@clock=")), str(NOW)).partition(".")
    return int(whole) * 10**9 + int(part.ljust(9, "0"))


def shown_at(at):
    """As `br` prints a moment: with no fraction, or three, six or nine digits of one."""
    part = f"{at % 10**9:09}"
    while part.endswith("000"):
        part = part[:-3]
    second = datetime.datetime.fromtimestamp(at // 10**9, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    return f"{second}{'.' * bool(part)}{part}Z".encode()


def database_second(at):
    """The second of `datetime('now')` in `br`'s database (S7.3), with its floats. The shell has it in whole numbers."""
    day = 2440587.5 + (float(at // 10**9) + at % 10**9 / 1e9) / 86400.0 + 0.5
    of_day = (day - math.floor(day)) * 86400000.0
    thousandths = math.floor(of_day) + (of_day - math.floor(of_day) >= 0.5)
    return (math.floor(day) - 2440588) * 86400 + min(thousandths // 1000, 86399)


def slices():
    """The generators of the later commands, slices/NAME/vectors.py. Each has all names from here, and says which cases are its own (PREFIXES),
    its module in proofs/ (MODULE, such as VectorsGate), the lines before the equations (HEAD), and
    equation(name, arguments, text, case, is_agreed_refusal): the statement, or None where the core isn't asked or the text is too long."""
    found = []
    for path in sorted((HERE / "slices").glob("*/vectors.py")):
        space = {**globals(), "__name__": path.parent.name, "__file__": str(path), "lines": []}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), space)
        found.append(space)
    return found


def main():
    differences = {
        line.split("\t")[0] for line in (HERE / "differences.tsv").read_text().splitlines() if line and line[0] != "#"
    }
    # port-doctor.sh compares this with goldens.json: after each capture, run this again, and check-spec.sh.
    goldens = (HERE / "goldens.json").read_bytes()
    head = HEAD + f"-- from goldens.json sha256 {hashlib.sha256(goldens).hexdigest()}\n"
    text_of, lines, left, pending, stale = inputs(), [head], [], 0, []
    asked, same = {}, 0
    more = slices()
    # An older refusal that ANOTHER slice answers (its answered.txt): the owner's generator never saw the case answered, and builds its
    # equation from the owner's model of the input. That model may lack what decides the answer now: the format that a variable or TOON
    # chooses (29 equations refused, 12-23), a .git beside the tracker (slice 25: five, two with one left side and two right sides). Such a
    # case is left to the running program, where conform compares it with br; the answering slice's own cases and equations test its spec.
    answered_by = {}
    for path in sorted((HERE / "slices").glob("*/answered.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                answered_by[line.strip()] = path.parent.name

    for name, case in json.loads(goldens)["cases"].items():
        if name not in text_of:
            stale.append(name)
            continue
        arguments, text = text_of[name]
        if arguments != case["arguments"] or hashlib.sha256(text).hexdigest() != case["stdin_sha256"]:
            stale.append(name)  # the case changed after its capture: conform.sh calls it UNCLEAR
            continue
        own = next((one for one in more if name.startswith(tuple(one["PREFIXES"]))), None)
        if own and name in answered_by and answered_by[name] != own["__name__"]:
            left.append(name)
            continue
        if own:
            made = own["equation"](name, arguments, text, case, name in differences)
            if made is None:
                left.append(name)
            else:
                own["lines"].append(f"pub {name} : {made}\n{name} = refl\n")
            continue
        # The same for the base's own generators below (sync_, the rows beside, the folder's): their model of the folder lacks what a
        # slice answers now (slice 20: 12 `sync --status` cases of databases of an older schema, which br builds again from the file).
        if name in answered_by:
            left.append(name)
            continue
        if PENDING and name.startswith(PENDING):
            pending += 1
            continue
        if name in OF_ROWS:
            own, rows = beside(text)
            lines.append(f"pub {name} : {call(arguments[1:], own)} {listed(rows)} ≡ Ok {listed(unpack(case['out']).partition(NEXT)[0])}\n"
                         f"{name} = refl\n")
            continue
        if name.startswith("sync_"):
            made, is_answered = synced(name, arguments, text), case["exit"] == 0 and name not in differences
            if made is None or case["exit"] == 2 or not is_answered and not made[1]:
                left.append(name)
                continue
            equation = f"{made[0]} ≡ Ok {listed(unpack(case['out']).partition(NEXT)[0])}" if is_answered else f"is_refused ({made[0]}) ≡ true"
            # Many states of the folder ask the core the same question: one equation is enough for them.
            if equation in asked:
                lines[asked[equation]] = f"-- and {name}\n" + lines[asked[equation]]
                same += 1
                continue
            asked[equation] = len(lines)
            lines.append(f"pub {name} : {equation}\n{name} = refl\n")
            continue
        if name.startswith(OF_THE_FOLDER) or name.startswith(OF_THE_LINE):
            left.append(name)
            continue
        if any("\udc80" <= letter <= "\udcff" for word in arguments for letter in word):
            left.append(name)  # the shell alone sees a word that isn't UTF-8 (S1.10)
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
        command = [word for word in case["arguments"] if not word.startswith("@")][0]
        if command in ("update", "close"):
            made = {"update": changed, "close": closed}[command](case["arguments"], text) if case["exit"] != 2 else None
            if made is None or len(made[1]) > LIMIT:
                left.append(name)
                continue
            answer = f"{made[0]} {listed(made[1])}"
            if case["exit"] == 0 and name not in differences:
                out, file = after(case)
                lines.append(f"pub {name} : {answer} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})\n{name} = refl\n")
            else:
                lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
            continue
        if command == "reopen" or case["arguments"][:1] != ["@bundle"] and [word for word in case["arguments"] if not word.startswith("@")][:2] in (
                ["dep", "add"], ["dep", "remove"], ["dep", "rm"]):
            made = (reopened if command == "reopen" else linked)(case["arguments"], text) if case["exit"] != 2 else None
            if made is None or len(made[1]) > LIMIT:
                left.append(name)
                continue
            answer = f"{made[0]} {listed(made[1])}"
            if case["exit"] == 0 and name not in differences:
                out, file = after(case)
                touched = {path: content for path, _, content in json.loads(unpack(case["out"]).partition(NEXT)[2])}.get(".beads/last-touched", "")
                id_ = f"id = {listed((touched.splitlines() or [''])[0].encode())}; " if command == "reopen" else ""
                lines.append(f"pub {name} : {answer} ≡ Ok (record {{ {id_}out = {listed(out)}; file = {maybe(file)} }})\n{name} = refl\n")
            else:
                lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
            continue
        if command == "create":
            made = created(case["arguments"], text) if case["exit"] != 2 else None
            if made is None or len(made[1]) > 3 * LIMIT:
                left.append(name)
                if re.fullmatch(r"create_count_\d+", name):
                    # Too many issues to compute with. How long the id is for so many is an equation of its own.
                    id_ = json.loads(unpack(case["out"]).partition(NEXT)[0])["id"]
                    lines.append(f"pub {name}_size : size_for {len(text.splitlines())} ≡ {len(id_.partition('-')[2])}\n{name}_size = refl\n")
                continue
            answer = f"{made[0]} {listed(made[1])}"
            if case["exit"] == 0 and name not in differences:
                left_there = {path: content for path, _, content in json.loads(unpack(case["out"]).partition(NEXT)[2])}
                id_, file = left_there[".beads/last-touched"].splitlines()[0].encode(), left_there[".beads/issues.jsonl"].encode()
                out = listed(unpack(case["out"]).partition(NEXT)[0])
                lines.append(f"pub {name} : {answer} ≡ Ok (record {{ id = {listed(id_)}; out = {out}; file = {listed(file)} }})\n{name} = refl\n")
                # What is hashed depends on three texts and the clock: one equation for each three.
                if made[3] not in asked:
                    asked[made[3]] = len(lines)
                    lines.append(f"pub {name}_seeds : {made[2]}\n{name}_seeds = refl\n")
            else:
                lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
            continue
        if case["exit"] == 2 or len(text) > LIMIT or name in OF_THE_SHELL:
            left.append(name)
            continue
        words = [word for word in case["arguments"] if not word.startswith("@clock=")]
        answer = f"{call(words, at=clock_in(case['arguments']))} {listed(text)}"
        out = listed(unpack(case["out"]))
        if words[0] == "dep" and case["exit"] in (0, 5) and name not in differences:
            lines.append(f"pub {name} : {answer} ≡ Ok (record {{ text = {out}; status = {case['exit']} }})\n{name} = refl\n")
        elif case["exit"] == 0 and name not in differences:
            lines.append(f"pub {name} : {answer} ≡ Ok {out}\n{name} = refl\n")
        else:
            lines.append(f"pub {name} : is_refused ({answer}) ≡ true\n{name} = refl\n")
    (HERE / "beads_rattle/proofs/Vectors.antt").write_text("\n".join(lines))
    for own in more:
        begin = "-- Goldens of the original, as computations of the spec. vectors.py writes this: don't edit.\n\n" + own["HEAD"].strip("\n") + "\n"
        (HERE / f"beads_rattle/proofs/{own['MODULE']}.antt").write_text("\n".join([begin, *own["lines"]]))
        print(len(own["lines"]), "equations in", own["MODULE"])
    print(len(lines) - 1, "vectors; of `sync` the same as another:", same, "; pending:", pending, "; changed since they were captured:", " ".join(stale) or "none",
          "; left to the running program:", " ".join(left))


main()
