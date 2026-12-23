PREFIXES = ("tooned_", "sync_status_br_output_format_json")
MODULE = "VectorsToon"
HEAD = """
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Close use issues_close
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Dep use dep_add, dep_remove
from Rattle.beads_rattle.specs.Issues use and_then
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Reopen use issues_reopen
from Rattle.beads_rattle.specs.Search use search
from Rattle.beads_rattle.specs.Show use comments, show
from Rattle.beads_rattle.specs.Tally use list_all
from Rattle.beads_rattle.specs.Toon use toon, toon_list
from Rattle.beads_rattle.specs.Update use issues_update
from Rattle.beads_rattle.specs.Write use comments_add
from Rattle.beads_rattle.types use Order
from RattleGenerated.Prelude use None, Ok
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


def _env_format(arguments):
    env = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, v = w[1:].split("=", 1)
            env[k] = v
    for var in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        if var in env:
            val = env[var].strip(WHITE).lower()
            if val in ("text", "plain"):
                return "text"
            if val in ("json", "csv", "toon"):
                return val
    return None


def _strip_format_flags(words):
    out, fmt, stats, has_json, has_robot, has_quiet = [], None, False, False, False, False
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--format" and i + 1 < len(words):
            fmt = words[i + 1]
            i += 2
        elif w.startswith("--format="):
            fmt = w.split("=", 1)[1]
            i += 1
        elif w == "--stats":
            stats = True
            i += 1
        elif w == "--json":
            has_json = True
            i += 1
        elif w == "--robot":
            has_robot = True
            i += 1
        elif w in ("-q", "--quiet"):
            has_quiet = True
            i += 1
        else:
            out.append(w)
            i += 1
    return out, fmt, stats, has_json, has_robot, has_quiet


def equation(name, arguments, text, case, is_agreed_refusal):
    # Top-level vectors.py `synced()` checks only --json/--robot and misses @BR_OUTPUT_FORMAT=json; left to run-all like other *_env_json cases.
    if name == "sync_status_br_output_format_json":
        return None
    # Skip clap errors, shell-only refusals, tty/bundle/sync/create, and giant 40-issue edge sets (checked by conform & random).
    if case["exit"] == 2 or is_agreed_refusal or case["exit"] == 7:
        return None
    if any(w in ("@tty", "@bundle") for w in arguments):
        return None
    if name.startswith(("tooned_sync_", "tooned_create_")):
        return None
    if len(text) > 5000:
        return None

    env_fmt = _env_format(arguments)
    raw_words = [w for w in arguments if not w.startswith("@")]
    words, fmt, stats, has_json, has_robot, has_quiet = _strip_format_flags(raw_words)
    cmd = words[0] if words else ""
    outer_json = has_json or has_robot or (not has_quiet and env_fmt == "json")
    outer_toon = not has_json and not has_robot and not has_quiet and env_fmt == "toon"

    # Effective mode
    if cmd in ("ready", "blocked", "show", "list", "search"):
        if outer_json or fmt == "json":
            mode = "json"
        elif fmt == "toon":
            mode = "toon"
        elif fmt in ("text", "csv"):
            mode = "other"
        elif outer_toon:
            mode = "toon"
        else:
            mode = "other"
    else:
        mode = "json" if outer_json else ("toon" if outer_toon else "other")

    if mode == "other":
        return None  # quiet/text handled by shell & program tests

    out = unpack(case["out"]).partition(NEXT)[0]
    conv = "toon_list" if (mode == "toon" and cmd == "list" and not stats) else ("toon" if mode == "toon" else None)

    def wrap(expr, extract="x"):
        if conv is None:
            return f"and_then ({expr}) (λ x. Ok {extract})"
        return f"and_then ({expr}) (λ x. Ok ({conv} {extract}))"

    if words[:2] == ["label", "list-all"]:
        expr = f"list_all true {listed(text)}"
        return f"{wrap(expr)} ≡ Ok {listed(out)}"
    if words[:2] == ["comments", "add"]:
        made = added([w for w in arguments if w != "--json"] + ["--json"], text)
        if made is None:
            return None
        return f"{wrap(f'{made[0]} {listed(made[1])}', 'x.out')} ≡ Ok {listed(out)}"
    if cmd == "update":
        made = changed([w for w in arguments if w != "--json"] + ["--json"], text)
        if made is None:
            return None
        return f"{wrap(f'{made[0]} {listed(made[1])}', 'x.out')} ≡ Ok {listed(out)}"
    if cmd == "close":
        made = closed([w for w in arguments if w != "--json"] + ["--json"], text)
        if made is None:
            return None
        return f"{wrap(f'{made[0]} {listed(made[1])}', 'x.out')} ≡ Ok {listed(out)}"
    if cmd == "reopen":
        made = reopened([w for w in arguments if w != "--json"] + ["--json"], text)
        if made is None:
            return None
        return f"{wrap(f'{made[0]} {listed(made[1])}', 'x.out')} ≡ Ok {listed(out)}"
    if words[:2] in (["dep", "add"], ["dep", "remove"], ["dep", "rm"]):
        made = linked([w for w in arguments if w != "--json"] + ["--json"], text)
        if made is None:
            return None
        return f"{wrap(f'{made[0]} {listed(made[1])}', 'x.out')} ≡ Ok {listed(out)}"
    if words[:2] == ["dep", "cycles"]:
        expr = f"{call(words + ['--json'], at=clock_in(arguments))} {listed(text)}"
        return f"{wrap(expr, 'x.text')} ≡ Ok {listed(out)}"
    if cmd in ("ready", "blocked", "show", "list", "search", "comments", "comment"):
        expr = f"{call(words + ['--json'], at=clock_in(arguments))} {listed(text)}"
        return f"{wrap(expr)} ≡ Ok {listed(out)}"
    return None
