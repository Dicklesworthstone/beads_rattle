PREFIXES = ("revhelp_",)
MODULE = "VectorsRevHelp"
HEAD = """
from Rattle.beads_rattle.specs.Help use direct_text, resolve, with_env
from Rattle.beads_rattle.specs.Panels use version_rich
from Rattle.beads_rattle.specs.Setting use version_page
from Rattle.beads_rattle.types use help-Ask as Ask, help-Page as Page
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""

_RH_COMMANDS = [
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

_RH_SHORTS_DIFF = {
    3, 4, 9, 13, 17, 26, 30, 33, 34, 35, 36, 38, 39, 40, 42, 43,
    60, 65, 69, 70, 72, 73, 81, 86, 92, 93, 96, 101,
}

_RH_CACHE = {}


def _rh_tag(words):
    return "_".join(words).replace("-", "_") or "root"


def _rh_clean(case):
    return unpack(case["out"]).partition(NEXT)[0]


def _rh_tables():
    if _RH_CACHE:
        return _RH_CACHE
    all_cases = json.loads((HERE / "goldens.json").read_bytes())["cases"]
    by_bytes = {}
    long_bytes = {}
    short_bytes = {}
    for idx, words in enumerate(_RH_COMMANDS):
        tag = _rh_tag(words)
        L = _rh_clean(all_cases[f"helped_long_{tag}"])
        by_bytes[L] = (idx, False)
        long_bytes[tag] = L
        if idx in _RH_SHORTS_DIFF:
            S = _rh_clean(all_cases[f"helped_short_{tag}"])
            if S != L:
                by_bytes[S] = (idx, True)
            short_bytes[tag] = S
        else:
            short_bytes[tag] = L
    _RH_CACHE["by_bytes"] = by_bytes
    _RH_CACHE["long_bytes"] = long_bytes
    _RH_CACHE["short_bytes"] = short_bytes
    return _RH_CACHE


def _rh_words_list(words):
    return "[ " + ", ".join(listed(w.encode("utf-8")) for w in words) + " ]" if words else "[]"


def _rh_env_value(arguments, var):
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


def _rh_extract_call(arguments):
    raw = [a for a in arguments if not a.startswith("@")]
    if any("\udc80" <= ch <= "\udcff" for w in raw for ch in w):
        return None
    if "help" in raw and all(not w.startswith("-") for w in raw[:raw.index("help")]):
        at = raw.index("help")
        return "Ask.Long", raw[:at] + raw[at + 1:]
    if raw and raw[-1] in ("--help", "-h", "--version", "-V") and all(not w.startswith("-") for w in raw[:-1]):
        ask = {"--help": "Ask.Long", "-h": "Ask.Short", "--version": "Ask.Version", "-V": "Ask.Version"}[raw[-1]]
        return ask, raw[:-1]
    return None


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal:
        return None
    tables = _rh_tables()

    # 1. `br version` command equations (Setting.version_page and Panels.version_rich).
    raw = [a for a in arguments if not a.startswith("@")]
    if "version" in raw and raw[-1] not in ("--help", "-h") and "help" not in raw:
        if case["exit"] != 0:
            return None
        out = _rh_clean(case)
        is_tty = "@tty" in arguments
        if is_tty:
            out_lf = out.replace(b"\r\n", b"\n")
        else:
            out_lf = out
        env_map = {}
        for a in arguments:
            if a.startswith("@") and "=" in a:
                k, v = a[1:].split("=", 1)
                env_map[k] = v
        br_fmt = env_map.get("BR_OUTPUT_FORMAT", "").strip().lower()
        tdf_fmt = env_map.get("TOON_DEFAULT_FORMAT", "").strip().lower()
        env_fmt = br_fmt if br_fmt in ("json", "toon", "text", "plain", "csv") else (
            tdf_fmt if tdf_fmt in ("json", "toon", "text", "plain", "csv") else ""
        )
        is_short = "--short" in raw or "-s" in raw
        is_json_flag = "--json" in raw
        is_quiet_flag = "-q" in raw or "--quiet" in raw
        no_color = "--no-color" in raw or bool(env_map.get("NO_COLOR", "")) or env_map.get("TERM", "").lower() == "dumb"
        # Effective mode matching OutputContext::detect_mode_with_env:
        if is_json_flag:
            mode = "json"
        elif is_quiet_flag:
            mode = "quiet"
        elif env_fmt == "json":
            mode = "json"
        elif env_fmt == "toon":
            mode = "toon"
        elif is_tty and not no_color:
            mode = "rich"
        else:
            mode = "plain"
        target = listed(b"x86_64-unknown-linux-gnu")  # The goldens are of `br` for Linux
        if is_short:
            return f"version_page true false {str(mode == 'quiet').lower()} {target} ≡ {listed(out_lf)}"
        if mode == "toon":
            return None  # TOON encoding checked by conform
        if mode == "rich":
            color_on = env_map.get("TERM", "").lower() != "unknown"
            return (
                f"version_rich {str(color_on).lower()} 80 {listed(b'0.7.6')} {listed(b'release')} "
                f"(Some {listed(b'ad4212f562ca59864946b8620c1361f0933ee4a8')}) (Some {listed(b'HEAD')}) "
                f"(Some {listed(b'1.100.0-nightly')}) (Some {target}) "
                f"[ {listed(b'self_update')} ] ≡ {listed(out_lf)}"
            )
        return f"version_page false {str(mode == 'json').lower()} {str(mode == 'quiet').lower()} {target} ≡ {listed(out_lf)}"

    # 2. Env substitution equations (exact byte-for-byte on templates <= 3500 B; resolve on larger templates).
    if name.startswith("revhelp_env_"):
        if raw[-1] in ("--help", "-h"):
            cmd_tag = _rh_tag(raw[:-1])
            base = tables["short_bytes"][cmd_tag] if raw[-1] == "-h" else tables["long_bytes"][cmd_tag]
        elif raw[0] == "help":
            cmd_tag = _rh_tag(raw[1:])
            base = tables["long_bytes"][cmd_tag]
        else:
            return None
        idx = next(i for i, w in enumerate(_RH_COMMANDS) if _rh_tag(w) == cmd_tag)
        if len(base) > 3500:
            call = _rh_extract_call(arguments)
            if call is None:
                return None
            ask, words = call
            want_short = raw[-1] == "-h" and idx in _RH_SHORTS_DIFF
            return f"resolve {ask} {_rh_words_list(words)} ≡ Some (Page.Command {idx} {str(want_short).lower()})"
        agent = _rh_env_value(arguments, "BR_AGENT_NAME")
        harness = _rh_env_value(arguments, "BR_HARNESS")
        model = _rh_env_value(arguments, "BR_MODEL")
        out = _rh_clean(case)
        return (
            f"with_env {idx} {listed(agent)} {listed(harness)} {listed(model)} {listed(base)}"
            f" ≡ {listed(out)}"
        )

    # 3. Skip shell-only `@tty` and flag/option precedence cases (tested by conform).
    if any(a == "@tty" for a in arguments) or name.startswith("revhelp_opt_"):
        return None
    call = _rh_extract_call(arguments)
    if call is None:
        return None
    ask, words = call
    out = _rh_clean(case)
    if case["exit"] == 2:
        return f"resolve {ask} {_rh_words_list(words)} ≡ None"
    if case["exit"] != 0:
        return None
    if out == b"br 0.7.6\n" or out.startswith(b"Print this message or the help of the given subcommand(s)\n"):
        return f"direct_text (resolve {ask} {_rh_words_list(words)}) ≡ Some {listed(out)}"
    found = tables["by_bytes"].get(out)
    if found is None:
        return None
    idx, is_short = found
    return f"resolve {ask} {_rh_words_list(words)} ≡ Some (Page.Command {idx} {str(is_short).lower()})"
