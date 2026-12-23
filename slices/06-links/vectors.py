PREFIXES = ("treed_",)
MODULE = "VectorsLinks"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Links use dep_import, dep_list
from Rattle.beads_rattle.specs.Tree use dep_tree, graph_all, graph_single
from Rattle.beads_rattle.types use links-Direction as Direction, tree-GraphMode as GraphMode, tree-TreeMode as TreeMode
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

DIRECTIONS = {"down": "Direction.Down", "up": "Direction.Up", "both": "Direction.Both"}


def _clean_out(out):
    # On @tty, the PTY turns \n into \r\n; normalize only when @tty is present.
    return out.replace(b"\r\n", b"\n")


def _parse_dep_list(name, arguments, text, case):
    words = [w for w in arguments if not w.startswith("@")][2:]
    is_tty = "@tty" in arguments
    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    is_json_flag = "--json" in words
    is_quiet = "-q" in words or "--quiet" in words
    fmt = None
    direction = "down"
    dep_type = None
    pos = []
    i = 0
    while i < len(words):
        w = words[i]
        if w in ("--json", "-q", "--quiet", "--no-db", "--stats", "--no-color"):
            i += 1
        elif w in ("--direction", "-d"):
            direction = words[i + 1]
            i += 2
        elif w in ("--type", "-t"):
            dep_type = words[i + 1]
            i += 2
        elif w == "--format":
            fmt = words[i + 1]
            i += 2
        else:
            pos.append(w)
            i += 1
    if len(pos) != 1:
        return None
    is_json = is_json_flag or fmt == "json"
    if not is_json and is_quiet:
        return None  # shell drops output
    if env and not is_json and fmt != "text":
        return None
    call = f"dep_list {str(is_json).lower()} {DIRECTIONS[direction]} ({maybe(dep_type.encode() if dep_type is not None else None)}) {listed(pos[0].encode())} {listed(text)}"
    out = _clean_out(unpack(case["out"])) if is_tty else unpack(case["out"])
    return f"{call} ≡ Ok {listed(out)}" if case["exit"] == 0 else f"is_refused ({call}) ≡ true"


def _parse_dep_tree(name, arguments, text, case):
    words = [w for w in arguments if not w.startswith("@")][2:]
    is_tty = "@tty" in arguments
    is_json = "--json" in words
    is_quiet = "-q" in words or "--quiet" in words
    fmt = "text"
    direction = "down"
    max_depth = 10
    pos = []
    i = 0
    while i < len(words):
        w = words[i]
        if w in ("--json", "-q", "--quiet", "--no-db", "--no-color"):
            i += 1
        elif w in ("--direction", "-d"):
            direction = words[i + 1]
            i += 2
        elif w == "--max-depth":
            max_depth = int(words[i + 1])
            i += 2
        elif w == "--format":
            fmt = words[i + 1]
            i += 2
        else:
            pos.append(w)
            i += 1
    if len(pos) != 1:
        return None
    if not is_json and is_quiet:
        return None
    mode = "TreeMode.Json" if is_json else ("TreeMode.Mermaid" if fmt.lower() == "mermaid" else "TreeMode.Text")
    call = f"dep_tree {mode} {DIRECTIONS[direction]} {max_depth} {listed(pos[0].encode())} {listed(text)}"
    out = _clean_out(unpack(case["out"])) if is_tty else unpack(case["out"])
    return f"{call} ≡ Ok {listed(out)}" if case["exit"] == 0 else f"is_refused ({call}) ≡ true"


def _parse_graph(name, arguments, text, case):
    words = [w for w in arguments if not w.startswith("@")][1:]
    is_tty = "@tty" in arguments
    is_all = "--all" in words
    is_deps = "--dependencies" in words
    is_json = "--json" in words
    is_quiet = "-q" in words or "--quiet" in words
    is_dot = "--dot" in words
    is_compact = "--compact" in words
    pos = [w for w in words if not w.startswith("-")]
    if is_quiet and not is_json:
        return None
    if not is_all and len(pos) != 1:
        return None
    if is_dot:
        mode = "GraphMode.Dot"
    elif is_json:
        mode = "GraphMode.Json"
    elif is_compact:
        mode = "GraphMode.Compact"
    else:
        mode = "GraphMode.Text"
    if is_all:
        call = f"graph_all {mode} {listed(text)}"
    else:
        call = f"graph_single {mode} {str(is_deps).lower()} {listed(pos[0].encode())} {listed(text)}"
    out = _clean_out(unpack(case["out"])) if is_tty else unpack(case["out"])
    return f"{call} ≡ Ok {listed(out)}" if case["exit"] == 0 else f"is_refused ({call}) ≡ true"


def _parse_dep_import(name, arguments, text, case):
    if "_db_" in name:
        return None  # stored DB bundle; tested on the running program
    if any(w.startswith(("@BR_OUTPUT_FORMAT=", "@TOON_DEFAULT_FORMAT=")) for w in arguments):
        return None  # the format that a variable chooses is the shell's (slice 16): tested on the running program (join-7)
    is_tty = "@tty" in arguments
    files = {path: bundled(value) for path, value in json.loads(text).items() if isinstance(value, str)}
    words = [w for w in arguments if not w.startswith("@")][2:]
    is_json = "--json" in words or "--robot" in words
    is_no_db = "--no-db" in words
    is_quiet = "-q" in words or "--quiet" in words
    actor = None
    pos = []
    i = 0
    while i < len(words):
        w = words[i]
        if w in ("--json", "--robot", "--no-db", "-q", "--quiet", "--no-color"):
            i += 1
        elif w == "--actor":
            actor = words[i + 1]
            i += 2
        else:
            pos.append(w)
            i += 1
    if len(pos) != 1 or (is_quiet and not is_json):
        return None
    path_str = pos[0]
    lookup = "edges.jsonl" if path_str == "../edges.jsonl" else path_str
    if lookup not in files:
        return None  # missing file is handled by shell
    edges_bytes = files[lookup]
    issues_bytes = files[".beads/issues.jsonl"]
    env = {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}
    config = files.get(".beads/config.yaml", b"").decode()
    who = layer_actor(actor, env, config) or env.get("USER", "").strip(WHITE) or "unknown"
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    call = (
        f"dep_import {now} {str(is_no_db).lower()} {str(is_json).lower()}"
        f" {listed(who.encode())} {listed(path_str.encode())} {listed(edges_bytes)} {listed(issues_bytes)}"
    )
    if case["exit"] == 0:
        out, file = after(case)
        if is_tty:
            out = _clean_out(out)
        return f"{call} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({call}) ≡ true"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal:
        return None
    if "_db_" in name or "_routes" in name and not name.startswith("treed_import_"):
        return None
    words = [w for w in arguments if not w.startswith("@")]
    if words[:2] == ["dep", "list"]:
        return _parse_dep_list(name, arguments, text, case)
    if words[:2] == ["dep", "tree"]:
        return _parse_dep_tree(name, arguments, text, case)
    if words[:1] == ["graph"]:
        return _parse_graph(name, arguments, text, case)
    if words[:2] == ["dep", "import"]:
        return _parse_dep_import(name, arguments, text, case)
    return None
