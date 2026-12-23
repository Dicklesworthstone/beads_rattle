PREFIXES = ("helped_", "sync_status_opt_help")
MODULE = "VectorsHelp"
HEAD = """
from Rattle.beads_rattle.specs.Help use direct_text, resolve, with_env
from Rattle.beads_rattle.types use help-Ask as Ask, help-Page as Page
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""

_HELP_COMMANDS = [
    [], ["agents"], ["audit"], ["blocked"], ["capabilities"], ["capacity"], ["changelog"], ["close"],
    ["comments"], ["completions"], ["config"], ["coordination"], ["count"], ["create"], ["defer"],
    ["delete"], ["dep"], ["doctor"], ["epic"], ["gate"], ["graph"], ["history"], ["info"], ["init"],
    ["label"], ["lint"], ["list"], ["orphans"], ["q"], ["query"], ["ready"], ["reopen"], ["robot-docs"],
    ["scheduler"], ["schema"], ["search"], ["show"], ["stale"], ["stats"], ["status"], ["sync"],
    ["undefer"], ["update"], ["vcs-status"], ["upgrade"], ["version"], ["where"],
    ["audit", "record"], ["audit", "coordination"], ["audit", "label"], ["audit", "log"], ["audit", "summary"],
    ["capacity", "exempt"], ["capacity", "renew"], ["capacity", "revoke"], ["capacity", "exemptions"],
    ["comments", "add"], ["comments", "list"],
    ["config", "list"], ["config", "get"], ["config", "schema"], ["config", "set"], ["config", "delete"],
    ["config", "edit"], ["config", "path"],
    ["coordination", "status"],
    ["dep", "add"], ["dep", "import"], ["dep", "remove"], ["dep", "list"], ["dep", "tree"], ["dep", "cycles"],
    ["doctor", "capabilities"], ["doctor", "robot-docs"], ["doctor", "health"], ["doctor", "ls"],
    ["doctor", "undo"], ["doctor", "migrate-schema"], ["doctor", "explain"],
    ["epic", "status"], ["epic", "close-eligible"],
    ["gate", "report"], ["gate", "list"],
    ["history", "list"], ["history", "diff"], ["history", "restore"], ["history", "prune"],
    ["label", "add"], ["label", "remove"], ["label", "list"], ["label", "list-all"], ["label", "rename"],
    ["query", "save"], ["query", "run"], ["query", "list"], ["query", "delete"],
    ["robot-docs", "guide"],
    ["doctor", "migrate-schema", "recover"], ["doctor", "migrate-schema", "plan"],
    ["doctor", "migrate-schema", "apply"], ["doctor", "migrate-schema", "undo"],
    ["doctor", "migrate-schema", "heal"],
]

_HELP_SHORTS_DIFF = {
    3, 4, 9, 13, 17, 26, 30, 33, 34, 35, 36, 38, 39, 40, 42, 43,
    60, 65, 69, 70, 72, 73, 81, 86, 92, 93, 96, 101,
}

_HELP_CACHE = {}


def _help_tag(words):
    return "_".join(words).replace("-", "_") or "root"


def _help_clean(case):
    return unpack(case["out"]).partition(NEXT)[0]


def _help_tables():
    if _HELP_CACHE:
        return _HELP_CACHE
    all_cases = json.loads((HERE / "goldens.json").read_bytes())["cases"]
    by_bytes = {}
    long_bytes = {}
    short_bytes = {}
    for idx, words in enumerate(_HELP_COMMANDS):
        tag = _help_tag(words)
        L = _help_clean(all_cases[f"helped_long_{tag}"])
        by_bytes[L] = (idx, False)
        long_bytes[tag] = L
        if idx in _HELP_SHORTS_DIFF:
            S = _help_clean(all_cases[f"helped_short_{tag}"])
            if S != L:
                by_bytes[S] = (idx, True)
            short_bytes[tag] = S
        else:
            short_bytes[tag] = L
    _HELP_CACHE["by_bytes"] = by_bytes
    _HELP_CACHE["long_bytes"] = long_bytes
    _HELP_CACHE["short_bytes"] = short_bytes
    return _HELP_CACHE


def _help_words_list(words):
    return "[ " + ", ".join(listed(w.encode("utf-8")) for w in words) + " ]" if words else "[]"


def _help_env_value(arguments, var):
    prefix = f"@{var}="
    val = b""
    for a in arguments:
        if a.startswith(prefix):
            raw = a[len(prefix):]
            if raw.startswith("hex:"):
                val = bytes.fromhex(raw[4:]).decode("utf-8", errors="replace").encode("utf-8")
            else:
                val = raw.encode("utf-8")
    return val


def _help_extract_call(arguments):
    """Extract (ask, words) as shell/src/line.rt passes them to the core, or None if shell/line handles it alone."""
    raw = [a for a in arguments if not a.startswith("@")]
    if any("\udc80" <= ch <= "\udcff" for w in raw for ch in w):
        return None
    # Strip known leading flags that don't affect command path in our cases (or leave complex flag precedence to shell/conform).
    # Left-to-right as line.rt reads it: `help` at a group takes every following word as a subcommand name.
    if "help" in raw and all(not w.startswith("-") for w in raw[:raw.index("help")]):
        at = raw.index("help")
        return "Ask.Long", raw[:at] + raw[at + 1:]
    if raw and raw[-1] in ("--help", "-h", "--version", "-V") and all(not w.startswith("-") for w in raw[:-1]):
        ask = {"--help": "Ask.Long", "-h": "Ask.Short", "--version": "Ask.Version", "-V": "Ask.Version"}[raw[-1]]
        return ask, raw[:-1]
    return None


def equation(name, arguments, text, case, is_agreed_refusal):
    tables = _help_tables()
    if is_agreed_refusal or name.startswith("sync_status_opt_help"):
        return None
    # 1. Env substitution equations (byte-for-byte against goldens.json on templates <= 2500 B).
    if name.startswith("helped_env_"):
        raw = [a for a in arguments if not a.startswith("@")]
        if raw[-1] in ("--help", "-h"):
            cmd_tag = _help_tag(raw[:-1])
            base = tables["short_bytes"][cmd_tag] if raw[-1] == "-h" else tables["long_bytes"][cmd_tag]
        elif raw[0] == "help":
            cmd_tag = _help_tag(raw[1:])
            base = tables["long_bytes"][cmd_tag]
        else:
            return None
        if len(base) > 3500:
            # Still test resolve on the huge templates; full byte-for-byte env output is tested by conform.
            call = _help_extract_call(arguments)
            if call is None:
                return None
            ask, words = call
            idx = next(i for i, w in enumerate(_HELP_COMMANDS) if _help_tag(w) == cmd_tag)
            want_short = raw[-1] == "-h" and idx in _HELP_SHORTS_DIFF
            return f"resolve {ask} {_help_words_list(words)} ≡ Some (Page.Command {idx} {str(want_short).lower()})"
        idx = next(i for i, w in enumerate(_HELP_COMMANDS) if _help_tag(w) == cmd_tag)
        agent = _help_env_value(arguments, "BR_AGENT_NAME")
        harness = _help_env_value(arguments, "BR_HARNESS")
        model = _help_env_value(arguments, "BR_MODEL")
        out = _help_clean(case)
        return (f"with_env {idx} {listed(agent)} {listed(harness)} {listed(model)} {listed(base)}"
                f" ≡ {listed(out)}")

    # 2. Skip cases whose arguments exercise shell-only line parsing (tty, flags/conflicts/clusters before help, odd UTF-8, comments [ID]).
    if any(a == "@tty" for a in arguments):
        return None
    call = _help_extract_call(arguments)
    if call is None:
        return None
    ask, words = call
    # `comments a-1 ...` has a positional ID that line.rt strips before calling resolve.
    if len(words) >= 2 and words[0] in ("comments", "comment") and words[1] == "a-1" and case["exit"] == 0:
        words = [words[0]] + words[2:]

    out = _help_clean(case)
    if case["exit"] == 2:
        return f"resolve {ask} {_help_words_list(words)} ≡ None"
    if case["exit"] != 0:
        return None
    # Version or `help`-of-`help`: check exact generated bytes via direct_text (resolve ...)!
    if out == b"br 0.7.6\n" or out.startswith(b"Print this message or the help of the given subcommand(s)\n"):
        return f"direct_text (resolve {ask} {_help_words_list(words)}) ≡ Some {listed(out)}"
    # Otherwise, check resolve maps to the exact (cmd_id, is_short) whose golden bytes match `out`!
    found = tables["by_bytes"].get(out)
    if found is None:
        return None
    idx, is_short = found
    return f"resolve {ask} {_help_words_list(words)} ≡ Some (Page.Command {idx} {str(is_short).lower()})"
