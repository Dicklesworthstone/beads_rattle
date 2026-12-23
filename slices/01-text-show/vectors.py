PREFIXES = ("astext_",)
MODULE = "VectorsSaidShow"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.SaidShow use comments_plain, cycles_plain, show_text
from Rattle.beads_rattle.specs.Show use comments, show
from RattleGenerated.Prelude use Err, Ok, Result
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""


def _env_format(env):
    for key in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        if key in env:
            val = env[key].strip().lower()
            if val in ("text", "plain"):
                return "text"
            if val in ("json", "csv", "toon"):
                return val
    return None


def _columns_width(env):
    raw = env.get("COLUMNS")
    if raw is None:
        return 100
    s = raw.strip()
    if s.startswith("+"):
        s = s[1:]
    if not s or not s.isascii() or not s.isdigit():
        return 100
    n = int(s)
    return n if 20 <= n < (1 << 64) else 100


def equation(name, arguments, text, case, is_agreed_refusal):
    # What the line reader or shell decides alone: wrong use, bundles, tty, display.color, quiet, TOON, show --no-db
    if case["exit"] == 2 or len(text) > LIMIT:
        return None
    env = {}
    words = []
    for word in arguments:
        if word == "@bundle" or word == "@tty":
            return None
        if word.startswith("@"):
            k, _, v = word[1:].partition("=")
            if k in ("BD_DISPLAY_COLOR", "NO_COLOR", "TERM"):
                return None
            env[k] = v
        else:
            words.append(word)
    if not words:
        return None
    cli_json = "--json" in words
    cli_quiet = "-q" in words or "--quiet" in words
    no_wrap = "--no-wrap" in words
    no_db = "--no-db" in words
    cli_format = None
    rest = []
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--format" and i + 1 < len(words):
            cli_format = words[i + 1]
            i += 2
        elif w.startswith("--format="):
            cli_format = w.partition("=")[2]
            i += 1
        elif w in ("--json", "-q", "--quiet", "--wrap", "--no-wrap", "--stats", "-v", "--verbose", "--no-color", "--no-db", "--blocking-only", "--include-closed"):
            i += 1
        else:
            rest.append(w)
            i += 1
    env_fmt = _env_format(env)
    if cli_json:
        outer = "json"
    elif cli_quiet:
        outer = "quiet"
    elif env_fmt in ("json", "toon"):
        outer = env_fmt
    else:
        outer = "text"

    cmd = rest[0]
    if cmd == "show":
        if no_db:
            return None
        if outer == "json":
            eff = "json"
        elif cli_format is not None:
            eff = "quiet" if (cli_format == "text" and cli_quiet) else cli_format
        else:
            eff = outer
        if eff in ("toon", "quiet"):
            return None
        ids = rest[1:]
        if eff == "json":
            asked = f"show [] {texts(ids)} {listed(text)}"
        else:
            now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
            width = 0 if no_wrap else _columns_width(env)
            user = env.get("USER", "unknown").encode("utf-8")
            asked = f"show_text {now} {width} {listed(user)} [] {texts(ids)} {listed(text)}"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}" if (case["exit"] == 0 and not is_agreed_refusal) else f"is_refused ({asked}) ≡ true"

    if cmd in ("comments", "comment"):
        eff = outer
        if eff in ("toon", "quiet"):
            return None
        ids = rest[2:] if len(rest) >= 2 and rest[1] == "list" else rest[1:]
        if not ids:
            return None
        if eff == "json":
            asked = f"comments [] {listed(ids[0].encode())} {listed(text)}"
        else:
            asked = f"comments_plain [] {listed(ids[0].encode())} {listed(text)}"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}" if (case["exit"] == 0 and not is_agreed_refusal) else f"is_refused ({asked}) ≡ true"

    if cmd == "dep" and len(rest) >= 2 and rest[1] == "cycles":
        eff = outer
        if eff in ("toon", "quiet"):
            return None
        blocking = str("--blocking-only" in words).lower()
        over_too = str("--include-closed" in words).lower()
        fn = "cycles" if eff == "json" else "cycles_plain"
        asked = f"{fn} {blocking} {over_too} {listed(text)}"
        if case["exit"] in (0, 5) and not is_agreed_refusal:
            return f"{asked} ≡ Ok (record {{ text = {listed(unpack(case['out']))}; status = {case['exit']} }})"
        return f"is_refused ({asked}) ≡ true"

    return None
