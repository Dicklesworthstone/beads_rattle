PREFIXES = ("linted_",)
MODULE = "VectorsLint"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Lint use changelog, lint, orphans, vcs_status
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

-- Direct equations for DISC-068 (changelog --since in non-UTC local time zones; oracle pins TZ=UTC).
pub changelog_non_utc_refuses_ymd :
    is_refused (changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) false true false (Some (bytes "2026-09-20")) []) ≡ true
changelog_non_utc_refuses_ymd = refl

pub changelog_non_utc_refuses_keyword :
    is_refused (changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) false true false (Some (bytes "today")) []) ≡ true
changelog_non_utc_refuses_keyword = refl

pub changelog_non_utc_answers_relative :
    changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) false true false (Some (bytes "+2h")) []
      ≡ changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) true true false (Some (bytes "+2h")) []
changelog_non_utc_answers_relative = refl

pub changelog_non_utc_answers_rfc3339 :
    changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) false true false (Some (bytes "2026-09-20T14:13:20Z")) []
      ≡ changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) true true false (Some (bytes "2026-09-20T14:13:20Z")) []
changelog_non_utc_answers_rfc3339 = refl

pub changelog_non_utc_refuses_invalid :
    is_refused (changelog (or_no_date (date (bytes "2026-09-21T14:13:20Z"))) false true false (Some (bytes "bogus")) []) ≡ true
changelog_non_utc_refuses_invalid = refl
"""


def _linted_bundle(arguments, text):
    if "@bundle" not in arguments:
        return {".beads/issues.jsonl": text}
    raw = json.loads(text)
    return {k: (bundled(v) if isinstance(v, str) else v) for k, v in raw.items()}


def _linted_has_git(files):
    return any(p == ".git" or p.startswith(".git/") for p in files)


def _linted_maybe(val):
    return "None" if val is None else f"(Some {listed(val.encode())})"


def equation(name, arguments, text, case, is_agreed_refusal):
    # Shell-only cases: wrong CLI usage, terminal / env format checks, @in subdirs, clean DB bundle.
    if case["exit"] == 2:
        return None
    if any(w.startswith(("@tty", "@BR_OUTPUT_FORMAT=", "@TOON_DEFAULT_FORMAT=", "@in=")) for w in arguments):
        return None
    if name in ("linted_changelog_clean_db_json", "linted_lint_no_beads", "linted_changelog_no_beads",
                "linted_orphans_no_beads_fix_json"):
        return None

    words = [w for w in arguments if not w.startswith("@")]
    cmd, rest = words[0], words[1:]
    files = _linted_bundle(arguments, text)
    has_git = _linted_has_git(files)
    is_json = "--json" in rest or "--robot" in rest
    is_quiet = "-q" in rest or "--quiet" in rest

    if cmd == "lint":
        kind, status, ids = None, None, []
        i = 0
        while i < len(rest):
            w = rest[i]
            if w in ("-t", "--type"):
                kind = rest[i + 1]
                i += 2
            elif w in ("-s", "--status"):
                status = rest[i + 1]
                i += 2
            elif w in ("--json", "--no-db", "-q", "--quiet"):
                i += 1
            else:
                ids.append(w)
                i += 1
        asked = f"lint {str(is_json).lower()} {str(is_quiet).lower()} {_linted_maybe(kind)} {_linted_maybe(status)} {texts(ids)} {listed(files['.beads/issues.jsonl'])}"
        if is_agreed_refusal or case["exit"] == 7:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok (record {{ text = {listed(unpack(case['out']))}; status = {case['exit']} }})"

    if cmd == "orphans":
        if "--fix" in rest and (is_json or is_quiet):
            return None  # shell validates --fix before workspace discovery
        if ".beads/issues.jsonl" not in files:
            data = "None"
        else:
            data = f"(Some {listed(files['.beads/issues.jsonl'])})"
        asked = f"orphans {str(is_json).lower()} {str(is_quiet).lower()} {str(has_git).lower()} {data}"
        if is_agreed_refusal or case["exit"] == 7:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "changelog":
        if any(w in ("--since-tag", "--since-commit") or w.startswith(("--since-tag=", "--since-commit=")) for w in rest):
            return None  # shell refuses tag/commit (no git or DISC-050)
        since = None
        i = 0
        while i < len(rest):
            w = rest[i]
            if w == "--since":
                since = rest[i + 1]
                i += 2
            elif w.startswith("--since="):
                since = w.split("=", 1)[1]
                i += 1
            else:
                i += 1
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        asked = f"changelog {now} true {str(is_json).lower()} {str(is_quiet).lower()} {_linted_maybe(since)} {listed(files['.beads/issues.jsonl'])}"
        if is_agreed_refusal or case["exit"] == 7:
            return f"is_refused ({asked}) ≡ true"
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"{asked} ≡ Ok {listed(out)}"

    if cmd == "vcs-status":
        # Shell-only path/leaf refusal cases
        if name in ("linted_vcs_no_beads", "linted_vcs_no_beads_robot", "linted_vcs_no_beads_runtime",
                    "linted_vcs_ext_denied", "linted_vcs_bad_ext", "linted_vcs_bad_ext_robot",
                    "linted_vcs_git_component", "linted_vcs_symlink_jsonl", "linted_vcs_dir_jsonl",
                    "linted_vcs_unreadable_jsonl", "linted_vcs_runtime_git_dir"):
            return None
        runtime = "--runtime-files" in rest
        timeout_ms = 2000
        jsonl_arg = None
        i = 0
        while i < len(rest):
            w = rest[i]
            if w == "--timeout-ms":
                timeout_ms = int(rest[i + 1])
                i += 2
            elif w == "--jsonl":
                jsonl_arg = rest[i + 1]
                i += 2
            else:
                i += 1
        external = False
        missing_parent = False
        if runtime:
            label = ".beads"
        elif jsonl_arg is None:
            label = ".beads/issues.jsonl"
        elif jsonl_arg.startswith("/"):
            external = True
            missing_parent = jsonl_arg.startswith("/nonexistent_")
            label = f"<external-jsonl sha256={hashlib.sha256(jsonl_arg.encode()).hexdigest()}>"
        else:
            label = jsonl_arg
            missing_parent = "/missing/" in jsonl_arg
        asked = (f"vcs_status {str(is_json).lower()} {str(is_quiet).lower()} {str(runtime).lower()}"
                 f" {str(external).lower()} {str(missing_parent).lower()} {str(has_git).lower()}"
                 f" {timeout_ms} {listed(label.encode())}")
        if is_agreed_refusal or case["exit"] == 7:
            return f"is_refused ({asked}) ≡ true"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    return None
