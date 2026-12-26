"""Equations for slice 19 (`BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` on remaining commands, S38) in VectorsEnvFormat.antt."""

PREFIXES = ("envfmt_",)
MODULE = "VectorsEnvFormat"
HEAD = """
from Rattle.beads_rattle.specs.Create use import_create
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Deleting use delete_issues
from Rattle.beads_rattle.specs.Epic use epic_close_eligible, epic_status
from Rattle.beads_rattle.specs.Gate use gate_list
from Rattle.beads_rattle.specs.Issues use and_then
from Rattle.beads_rattle.specs.Labels use label_change, label_list, label_rename
from Rattle.beads_rattle.specs.Later use defer_issues, undefer_issues
from Rattle.beads_rattle.specs.Lint use changelog, lint, orphans, vcs_status
from Rattle.beads_rattle.specs.Quickly use quick_create
from Rattle.beads_rattle.specs.Setting use config_schema_page, info_message, version_page
from Rattle.beads_rattle.specs.Toon use toon
from RattleGenerated.Prelude use None, Ok, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


def _ef_env_format(arguments):
    env = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, v = w[1:].split("=", 1)
            env[k] = v
    for var in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        if var in env:
            val = env[var].strip(WHITE).lower()
            if val in ("text", "plain", "csv"):
                return "text"
            if val in ("json", "toon"):
                return val
    return None


def _ef_now(arguments):
    return f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"


def _ef_parse_md(md_bytes):
    md = md_bytes.decode("utf-8")
    issues = []
    cur = None
    sec = 0
    sec_lines = []
    got_imp = False

    def flush():
        if cur is None:
            return
        body = "\n".join(sec_lines).strip()
        if body:
            if sec == 0 and cur[1] is None:
                cur[1] = body
            elif sec == 5:
                cur[1] = body

    for line in md.splitlines():
        if line.startswith("## "):
            flush()
            if cur is not None:
                issues.append((cur[0], cur[1] or ""))
            cur = [line[3:].strip(), None]
            sec = 0
            sec_lines = []
            got_imp = False
        elif line.startswith("### "):
            if cur is not None:
                flush()
                hdr = line[4:].strip().lower()
                sec = 5 if hdr == "description" else 12
                sec_lines = []
        elif cur is not None:
            if sec == 0:
                if not got_imp and line.strip():
                    sec_lines.append(line)
                    got_imp = True
            else:
                sec_lines.append(line)
    if cur is not None:
        flush()
        issues.append((cur[0], cur[1] or ""))
    return issues


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal or "@tty" in arguments:
        return None
    env_fmt = _ef_env_format(arguments)
    words = [w for w in arguments if not w.startswith("@")]
    if not words:
        return None
    cmd = words[0]
    has_json = "--json" in words
    has_robot = "--robot" in words
    has_quiet = "-q" in words or "--quiet" in words
    no_db = "--no-db" in words
    outer_json = has_json or has_robot or (not has_quiet and env_fmt == "json")
    outer_toon = not has_json and not has_robot and not has_quiet and env_fmt == "toon"
    out = unpack(case["out"]).partition(NEXT)[0]

    def wrap(expr, extract="x", mode="toon"):
        if mode == "toon":
            return f"and_then ({expr}) (λ x. Ok (toon {extract}))"
        return f"and_then ({expr}) (λ x. Ok {extract})"

    # ---- S38.1: `create -f FILE`
    if cmd == "create" and "-f" in words:
        if has_quiet:
            return None
        files = {p: bundled(v) for p, v in json.loads(text).items() if isinstance(v, str)}
        rel_path = words[words.index("-f") + 1]
        md_bytes = files[rel_path]
        issues_bytes = files[".beads/issues.jsonl"]
        is_dry = "--dry-run" in words
        is_silent = "--silent" in words
        at = clock_in(arguments)
        stamp_bytes = str(at if at < 2**63 else 0).encode()
        numbers = []
        for t_str, d_str in _ef_parse_md(md_bytes):
            fields = (t_str.encode(), d_str.encode(), b"", stamp_bytes)
            for nonce in range(10):
                s = b"".join(b"%d:%s" % (len(f), f) for f in (*fields, b"%d" % nonce))
                numbers.append(int.from_bytes(hashlib.sha256(s).digest()[:8], "big"))
        named = f"[ record {{ key = {listed(b'dry_run')}; text = [] }} ]" if is_dry else "[]"
        creation = (
            f"(record {{ title = []; kind = None; level = None; status = None; texts = {named}; minutes = None;"
            f" labels = []; parent = None; needs = []; slug = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')};"
            f" repo = {listed(b'<name>')}; place = {listed(b'<folder>')}; silent = {str(is_silent).lower()} }})"
        )
        as_json = outer_json or outer_toon
        expr = (
            f"import_create {_ef_now(arguments)} {str(no_db).lower()} {str(as_json).lower()}"
            f" {creation} {listed(rel_path.encode())} {listed(md_bytes)} {listed(numbers)} {listed(issues_bytes)}"
        )
        if outer_toon and not is_silent:
            return f"{wrap(expr, 'x.out', 'toon')} ≡ Ok {listed(out)}"
        return f"{wrap(expr, 'x.out', 'json')} ≡ Ok {listed(out)}"

    if "@bundle" in arguments:
        return None

    # ---- S38.2: `version`, `info --whats-new/--thanks`, `config schema`
    if cmd == "version":
        target = listed(b"x86_64-unknown-linux-gnu")  # The goldens are of `br` for Linux
        if "--short" in words:
            return f"version_page true false {str(has_quiet).lower()} {target} ≡ {listed(out)}"
        if has_quiet and not has_json:
            return None
        if outer_toon:
            return f"toon (version_page false true false {target}) ≡ {listed(out)}"
        if outer_json:
            return f"version_page false true false {target} ≡ {listed(out)}"
        return None

    if cmd == "info" and ("--whats-new" in words or "--thanks" in words):
        if has_quiet and not has_json:
            return None
        wn = str("--whats-new" in words).lower()
        if outer_toon:
            return f"toon (info_message {wn} true false) ≡ {listed(out)}"
        if outer_json:
            return f"info_message {wn} true false ≡ {listed(out)}"
        return None

    if words[:2] == ["config", "schema"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else "text"
        if outer_json or fmt == "json":
            return f"config_schema_page true ≡ {listed(out)}"
        if fmt == "toon":
            return f"toon (config_schema_page true) ≡ {listed(out)}"
        return f"config_schema_page false ≡ {listed(out)}"

    # Remaining commands require JSON or TOON mode (quiet/text/where/info-ws/config-crud tested by program)
    if not (outer_json or outer_toon):
        return None
    mode = "toon" if outer_toon else "json"

    # ---- S38.3: `gate list`, `epic status`, `epic close-eligible`
    if words[:2] == ["gate", "list"]:
        pos = [w for w in words[2:] if not w.startswith("-")]
        expr = f"gate_list true {listed(pos[0].encode())} [] [] {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if words[:2] == ["epic", "status"]:
        elig = str("--eligible-only" in words).lower()
        expr = f"epic_status true {elig} {listed(text)}"
        return f"{wrap(expr, 'x', mode)} ≡ Ok {listed(out)}"

    if words[:2] == ["epic", "close-eligible"]:
        dry = str("--dry-run" in words).lower()
        expr = f"epic_close_eligible {_ef_now(arguments)} {str(no_db).lower()} true {dry} {listed(b'unknown')} None {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    # ---- S38.4: `lint`, `orphans`, `changelog`, `vcs-status`
    if cmd == "lint":
        expr = f"lint true false None None [] {listed(text)}"
        return f"{wrap(expr, 'x.text', mode)} ≡ Ok {listed(out)}"

    if cmd == "orphans":
        if "--fix" in words:
            return None
        expr = f"orphans true false false (Some {listed(text)})"
        return f"{wrap(expr, 'x', mode)} ≡ Ok {listed(out)}"

    if cmd == "changelog":
        expr = f"changelog {_ef_now(arguments)} true true false None {listed(text)}"
        return f"{wrap(expr, 'x', mode)} ≡ Ok {listed(out)}"

    if cmd == "vcs-status":
        runtime = "--runtime-files" in words
        jsonl_arg = words[words.index("--jsonl") + 1] if "--jsonl" in words else None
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
        expr = (
            f"vcs_status true false {str(runtime).lower()} {str(external).lower()} {str(missing_parent).lower()}"
            f" false 2000 {listed(label.encode())}"
        )
        return f"{wrap(expr, 'x', mode)} ≡ Ok {listed(out)}"

    # ---- S38.5: `label`, `q`, `defer`, `undefer`, `delete`
    if words[:2] == ["label", "list"]:
        pos = [w for w in words[2:] if not w.startswith("-")]
        iss = f"(Some {listed(pos[0].encode())})" if pos else "None"
        expr = f"label_list true {iss} {listed(text)}"
        return f"{wrap(expr, 'x', mode)} ≡ Ok {listed(out)}"

    if words[:2] in (["label", "add"], ["label", "remove"]):
        pos = [w for w in words[2:] if not w.startswith("-")]
        is_add = str(words[1] == "add").lower()
        expr = f"label_change {_ef_now(arguments)} {str(no_db).lower()} true {is_add} {texts(pos)} [] {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if words[:2] == ["label", "rename"]:
        pos = [w for w in words[2:] if not w.startswith("-")]
        expr = f"label_rename {_ef_now(arguments)} {str(no_db).lower()} true {listed(pos[0].encode())} {listed(pos[1].encode())} {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if cmd == "q":
        title_words = [w for w in words[1:] if not w.startswith("-")]
        title_joined = " ".join(title_words).strip(WHITE).encode()
        at = clock_in(arguments)
        stamp_b = str(at if at < 2**63 else 0).encode()
        hashed = [b"%d:%s0:0:%d:%s1:%d" % (len(title_joined), title_joined, len(stamp_b), stamp_b, n) for n in range(10)]
        numbers = [int.from_bytes(hashlib.sha256(s).digest()[:8], "big") for s in hashed]
        quick = (
            f"(record {{ words = {texts(title_words)}; kind = None; level = None; description = None; minutes = None;"
            f" labels = []; parent = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')} }})"
        )
        expr = f"quick_create {_ef_now(arguments)} {str(no_db).lower()} true {quick} {listed(numbers)} {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if cmd == "defer":
        pos = [w for w in words[1:] if not w.startswith("-")]
        expr = f"defer_issues {_ef_now(arguments)} {str(no_db).lower()} true true {listed(b'unknown')} None None {texts(pos)} {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if cmd == "undefer":
        pos = [w for w in words[1:] if not w.startswith("-")]
        expr = f"undefer_issues {_ef_now(arguments)} {str(no_db).lower()} true {listed(b'unknown')} None {texts(pos)} {listed(text)}"
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    if cmd == "delete":
        pos = [w for w in words[1:] if not w.startswith("-")]
        dry = str("--dry-run" in words).lower()
        expr = (
            f"delete_issues {_ef_now(arguments)} {str(no_db).lower()} true false false false {dry}"
            f" {listed(b'unknown')} {listed(b'delete')} {texts(pos)} {listed(text)}"
        )
        return f"{wrap(expr, 'x.out', mode)} ≡ Ok {listed(out)}"

    return None
