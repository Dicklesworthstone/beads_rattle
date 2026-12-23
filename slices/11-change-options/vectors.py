"""Equations for slice 11 (update & create remaining options, S31) in VectorsChanging.antt."""

PREFIXES = ("altered_",)
MODULE = "VectorsChanging"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Changing use flexible_date
from Rattle.beads_rattle.specs.Create use import_create, issue_create, size_for
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Update use issues_update
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

S11_UPDATE_OPTS = {
    **CHANGES,
    "--type": "issue_type",
    "-t": "issue_type",
    "--due": "due_at",
    "--defer": "defer_until",
    "--estimate": "estimated_minutes",
    "--parent": "parent",
    "--external-ref": "external_ref",
    "--source-repo": "source_repo",
    "--source-repo-path": "source_repo_path",
    "--agent-context": "agent_context",
}

S11_CREATE_OPTS = {
    **CREATIONS,
    "--due": "due_at",
    "--defer": "defer_until",
    "--agent-context": "agent_context",
    "--file": "import_file",
    "-f": "import_file",
}

S11_CREATE_TEXTS = (
    *TEXTS,
    "due_at",
    "defer_until",
    "agent_context",
    "agent_context_file",
    "ephemeral",
    "dry_run",
    "non_utc",
)

# Direct DISC-068 equations: local-time forms refused when is_utc = false,
# zone-free forms (+2h, RFC 3339) still answered when is_utc = false,
# invalid words fail in any zone.
_NOW_TERM = f"(or_no_date (date {listed(shown_at(NOW * 10**9))}))"
lines.extend([
    f"pub altered_disc068_date_non_utc : flexible_date {_NOW_TERM} false {listed(b'2027-01-15')} ≡ None\n"
    "altered_disc068_date_non_utc = refl\n",
    f"pub altered_disc068_date_1digit_non_utc : flexible_date {_NOW_TERM} false {listed(b'2027-1-5')} ≡ None\n"
    "altered_disc068_date_1digit_non_utc = refl\n",
    f"pub altered_disc068_kw_non_utc : flexible_date {_NOW_TERM} false {listed(b'tomorrow')} ≡ None\n"
    "altered_disc068_kw_non_utc = refl\n",
    f"pub altered_disc068_rel_non_utc : flexible_date {_NOW_TERM} false {listed(b'+2h')} ≡ date {listed(b'2026-09-21T16:13:20Z')}\n"
    "altered_disc068_rel_non_utc = refl\n",
    f"pub altered_disc068_rfc_non_utc : flexible_date {_NOW_TERM} false {listed(b'2027-01-01T12:00:00Z')} ≡ date {listed(b'2027-01-01T12:00:00Z')}\n"
    "altered_disc068_rfc_non_utc = refl\n",
    f"pub altered_disc068_bad_non_utc : flexible_date {_NOW_TERM} false {listed(b'notadate')} ≡ None\n"
    "altered_disc068_bad_non_utc = refl\n",
    f"pub altered_disc068_bad_utc : flexible_date {_NOW_TERM} true {listed(b'notadate')} ≡ None\n"
    "altered_disc068_bad_utc = refl\n",
])


def _split_directives(arguments):
    """Split leading oracle @-directives from CLI words (so `--agent-context @file` stays intact)."""
    i = 0
    while i < len(arguments) and arguments[i].startswith("@"):
        i += 1
    return arguments[:i], arguments[i:]


def _resolve_path(path_str, env):
    base = env.get("in", "")
    return f"{base}/{path_str}" if base else path_str


def _load_files(directives, text):
    if "@bundle" not in directives:
        return {".beads/issues.jsonl": text}
    raw = json.loads(text)
    out = {}
    for path, value in raw.items():
        if isinstance(value, str) and not value.startswith(("mode:", "link:", "fifo:", "hard:")):
            out[path] = bundled(value)
    return out


def _env_of(directives):
    return {
        word[1:].split("=", 1)[0]: word.split("=", 1)[1]
        for word in directives
        if "=" in word
    }


def _s11_update(name, arguments, text, case, is_agreed_refusal):
    directives, cli_words = _split_directives(arguments)
    env = _env_of(directives)
    files = _load_files(directives, text)
    words = cli_words[1:]
    ids, given, several, flags = [], {}, {k: [] for k in LISTED.values()}, set()
    while words:
        word = words.pop(0)
        opt_name, equals, value = word.partition("=")
        if not word.startswith("-"):
            ids.append(word)
        elif word in ("--json", "--no-db", "--claim", "--force", "-q"):
            flags.add(word)
        elif opt_name in LISTED:
            several[LISTED[opt_name]].append((value if equals else words.pop(0)).encode())
        elif opt_name in S11_UPDATE_OPTS:
            given[S11_UPDATE_OPTS[opt_name]] = (value if equals else words.pop(0)).encode()
        else:
            return None
    if not ids or ("-q" in flags and "--json" not in flags) or ".beads/issues.jsonl" not in files:
        return None
    if "agent_context" in given and given["agent_context"].startswith(b"@"):
        rel = given.pop("agent_context")[1:].decode()
        if rel.lower().endswith((".yaml", ".yml")):
            return None  # YAML conversion is in the shell
        full = _resolve_path(rel, env)
        if full not in files:
            return None  # missing file handled by shell
        given["agent_context_file"] = files[full]
    try:
        config = files.get(".beads/config.yaml", b"").decode()
        layer = layer_actor(given.pop("actor").decode() if "actor" in given else None, env, config)
    except ValueError:
        return None
    who = layer or env.get("USER", "").strip(WHITE) or "unknown"
    status, level, comment, unchanged = (maybe(given.pop(k, None)) for k in ("status", "level", "comment", "unchanged"))
    named = ", ".join(
        f"record {{ key = {listed(k.encode())}; text = {listed(v)} }}" for k, v in given.items()
    )
    labels = several.pop("set")
    lists_str = " ".join(
        f"{k} = {'[ ' + ', '.join(map(listed, vs)) + ' ]' if vs else '[]'};"
        for k, vs in several.items()
    )
    change = (
        f"(record {{ texts = {'[ ' + named + ' ]' if named else '[]'}; status = {status}; level = {level};"
        f" comment = {comment}; unchanged = {unchanged}; {lists_str}"
        f" labels_set = {maybe(b','.join(labels) if labels else None)};"
        f" claim = {str('--claim' in flags).lower()}; force = {str('--force' in flags).lower()};"
        f" actor = {listed(who.encode())} }})"
    )
    now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
    issues_bytes = files[".beads/issues.jsonl"]
    if len(issues_bytes) > LIMIT:
        return None
    call_str = (
        f"issues_update {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()}"
        f" {change} {texts(ids)} {listed(issues_bytes)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, file = after(case)
        return f"{call_str} ≡ Ok (record {{ out = {listed(out)}; file = {maybe(file)} }})"
    return f"is_refused ({call_str}) ≡ true"


def _s11_parse_create_args(arguments, text):
    directives, cli_words = _split_directives(arguments)
    env = _env_of(directives)
    files = _load_files(directives, text)
    words = cli_words[1:]
    given, lists_map, flags = {}, {"labels": [], "needs": []}, set()
    while words:
        word = words.pop(0)
        opt_name, equals, value = word.partition("=")
        if not word.startswith("-"):
            given["title"] = word.encode()
        elif word in ("--json", "--no-db", "--silent", "-q", "--ephemeral", "--dry-run", "--no-auto-flush"):
            flags.add(word)
        elif opt_name in S11_CREATE_OPTS:
            val = value if equals else words.pop(0)
            key = S11_CREATE_OPTS[opt_name]
            if key in lists_map:
                lists_map[key] += val.split(",")
            else:
                given[key] = val.encode()
        else:
            return None
    return env, files, given, lists_map, flags


def _s11_creation_record(arguments, env, files, given, lists_map, flags, title_bytes):
    config = files.get(".beads/config.yaml", b"").decode()
    layer = layer_actor(given.pop("actor").decode() if "actor" in given else None, env, config)
    who = layer or env.get("USER", "").strip(WHITE) or "unknown"
    minutes = given.pop("minutes", None)
    if minutes is not None:
        m_int = int(minutes)
        if not 0 <= m_int < 2**31:
            return None
    prefix = b"zz"
    if "@bundle" in arguments:
        cfg = config.replace("\r\n", "\n")
        found = PREFIX.search(cfg)
        value = next((one for one in found.groups() if one is not None), None) if found else None
        prefix = None if value is None else value.encode()
    if "--ephemeral" in flags:
        given["ephemeral"] = b""
    if "--dry-run" in flags:
        given["dry_run"] = b""
    kind, level, status, parent, slug = (maybe(given.pop(k, None)) for k in ("kind", "level", "status", "parent", "slug"))
    named = ", ".join(
        f"record {{ key = {listed(k.encode())}; text = {listed(v)} }}"
        for k, v in given.items()
        if k in S11_CREATE_TEXTS
    )
    creation = (
        f"(record {{ title = {listed(title_bytes)}; kind = {kind}; level = {level}; status = {status};"
        f" texts = {'[ ' + named + ' ]' if named else '[]'};"
        f" minutes = {'None' if minutes is None else f'Some {int(minutes)}'};"
        f" labels = {texts(lists_map['labels'])}; parent = {parent}; needs = {texts(lists_map['needs'])};"
        f" slug = {slug}; actor = {listed(who.encode())}; prefix = {maybe(prefix)};"
        f" repo = {listed(b'<name>')}; place = {listed(b'<folder>')}; silent = {str('--silent' in flags).lower()} }})"
    )
    return creation, who


def _s11_create_single(name, arguments, env, files, given, lists_map, flags, case, is_agreed_refusal):
    if "--no-auto-flush" in flags and "--dry-run" not in flags:
        return None  # refused by shell (DISC-019)
    if "-q" in flags and not (flags & {"--json", "--silent"}):
        return None  # shell suppresses stdout
    if ".beads/issues.jsonl" not in files or not given.get("title"):
        return None
    if "agent_context" in given and given["agent_context"].startswith(b"@"):
        rel = given.pop("agent_context")[1:].decode()
        if rel.lower().endswith((".yaml", ".yml")):
            return None  # YAML conversion in shell
        full = _resolve_path(rel, env)
        if full not in files:
            return None
        given["agent_context_file"] = files[full]
    title = given.pop("title")
    built = _s11_creation_record(arguments, env, files, given, lists_map, flags, title)
    if built is None:
        return None
    creation, who = built
    issues_bytes = files[".beads/issues.jsonl"]
    if len(issues_bytes) > LIMIT:
        return None
    at = clock_in(arguments)
    fields = (title, given.get("description", b""), who.encode(), str(at if at < 2**63 else 0).encode())
    hashed = [b"".join(b"%d:%s" % (len(field), field) for field in (*fields, b"%d" % nonce)) for nonce in range(10)]
    numbers = [int.from_bytes(hashlib.sha256(s).digest()[:8], "big") for s in hashed]
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    call_str = (
        f"issue_create {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()}"
        f" {creation} {listed(numbers)} {listed(issues_bytes)}"
    )
    if case["exit"] == 0 and not is_agreed_refusal:
        out, _, files_part = unpack(case["out"]).partition(NEXT)
        left_there = {p: c for p, _, c in json.loads(files_part)}
        if "--dry-run" in flags:
            if "--json" in flags:
                id_ = json.loads(out)["id"].encode()
            elif "--silent" in flags:
                id_ = out.strip()
            else:
                id_ = out.splitlines()[0].split()[-1]
            file_bytes = b""
        elif "--ephemeral" in flags:
            id_ = left_there[".beads/last-touched"].splitlines()[0].encode()
            file_bytes = left_there[".beads/issues.jsonl"].encode() if "--no-db" in flags else b""
        else:
            id_ = left_there[".beads/last-touched"].splitlines()[0].encode()
            file_bytes = left_there[".beads/issues.jsonl"].encode()
        return f"{call_str} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)}; file = {listed(file_bytes)} }})"
    return f"is_refused ({call_str}) ≡ true"


def _parse_md_titles_descs(md_bytes):
    """Extract (trimmed_title, description_or_empty) for each H2 in markdown, matching markdown_import.rs."""
    md = md_bytes.decode("utf-8")
    issues = []
    cur = None
    sec = 0  # 0=BeforeH3, 5=Description, 12=Other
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


def _s11_create_file(name, arguments, env, files, given, lists_map, flags, case, is_agreed_refusal):
    if "--no-auto-flush" in flags and "--dry-run" not in flags:
        return None  # refused by shell (DISC-019)
    if "-q" in flags and not (flags & {"--json", "--silent"}):
        return None
    if given.get("title") is not None or given.get("external_ref") is not None:
        return None  # CLI conflict checked by shell
    rel_path = given.pop("import_file").decode()
    if not rel_path.lower().endswith((".md", ".markdown")) or ".." in pathlib.PurePosixPath(rel_path).parts:
        return None  # path validation in shell
    full_path = _resolve_path(rel_path, env)
    if full_path not in files or ".beads/issues.jsonl" not in files:
        return None  # missing / symlink / dir handled by shell
    md_bytes = files[full_path]
    try:
        md_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None  # bad UTF-8 handled by shell
    issues_bytes = files[".beads/issues.jsonl"]
    if len(issues_bytes) > LIMIT:
        if name == "altered_create_file_count_164":
            return "size_for 163 ≡ 3"
        return None
    built = _s11_creation_record(arguments, env, files, given, lists_map, flags, b"")
    if built is None:
        return None
    creation, _ = built
    at = clock_in(arguments)
    stamp_bytes = str(at if at < 2**63 else 0).encode()
    parsed_td = _parse_md_titles_descs(md_bytes)
    numbers = []
    for t_str, d_str in parsed_td:
        fields = (t_str.encode(), d_str.encode(), b"", stamp_bytes)
        for nonce in range(10):
            s = b"".join(b"%d:%s" % (len(f), f) for f in (*fields, b"%d" % nonce))
            numbers.append(int.from_bytes(hashlib.sha256(s).digest()[:8], "big"))
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    call_str = (
        f"import_create {now} {str('--no-db' in flags).lower()} {str('--json' in flags).lower()}"
        f" {creation} {listed(rel_path.encode())} {listed(md_bytes)} {listed(numbers)} {listed(issues_bytes)}"
    )
    out, _, files_part = unpack(case["out"]).partition(NEXT)
    left_there = {p: c for p, _, c in json.loads(files_part)} if files_part else {}
    written = any(p.startswith(".beads/.br_history/issues.") for p in left_there)
    has_touched = ".beads/last-touched" in left_there
    if not is_agreed_refusal and (case["exit"] == 0 or has_touched):
        id_ = left_there[".beads/last-touched"].splitlines()[0].encode() if has_touched else b""
        file_bytes = left_there[".beads/issues.jsonl"].encode() if written else None
        failed_str = str(case["exit"] != 0).lower()
        return (
            f"{call_str} ≡ Ok (record {{ id = {listed(id_)}; out = {listed(out)};"
            f" file = {maybe(file_bytes)}; failed = {failed_str} }})"
        )
    return f"is_refused ({call_str}) ≡ true"


def equation(name, arguments, text, case, is_agreed_refusal):
    directives, words = _split_directives(arguments)
    if case["exit"] == 2 or "@tty" in directives or "@BR_OUTPUT_FORMAT=toon" in directives:
        return None
    if not words:
        return None
    cmd = words[0]
    if cmd == "update":
        return _s11_update(name, arguments, text, case, is_agreed_refusal)
    if cmd == "create":
        parsed = _s11_parse_create_args(arguments, text)
        if parsed is None:
            return None
        env, files, given, lists_map, flags = parsed
        if "import_file" in given:
            return _s11_create_file(name, arguments, env, files, given, lists_map, flags, case, is_agreed_refusal)
        return _s11_create_single(name, arguments, env, files, given, lists_map, flags, case, is_agreed_refusal)
    return None
