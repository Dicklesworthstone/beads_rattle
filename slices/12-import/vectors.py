PREFIXES = ("fetched_",)
MODULE = "VectorsImporting"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Importing use export_answer, export_file, import_current, import_nodb, reconcile_dry_run, reconcile_seeds
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.SetupMore use show_no_db
from Rattle.beads_rattle.specs.Show use show
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

record Both (A B : Type 0) : Type 0 where
  pub first : A
  pub second : B

abbrev both : {A B : Type 0} → A → B → Both A B
both x y = record { first = x; second = y }
"""


def _file_hash(data):
    parts = [line.strip() for line in data.decode("utf-8").splitlines() if line.strip()]
    return hashlib.sha256(("\n".join(parts) + ("\n" if parts else "")).encode("utf-8")).hexdigest().encode("ascii")


def _sized(b):
    return len(b).to_bytes(8, "little") + b


def _content_hash_key(obj):
    st = (obj.get("status") or "open").lower()
    if st == "inprogress":
        st = "in_progress"
    elif st in ("done", "complete", "completed", "finished", "resolved"):
        st = "closed"
    kind = (obj.get("issue_type") or "task").lower()
    prio = str(obj.get("priority", 2))
    out = b"".join(_sized((obj.get(k) or "").encode("utf-8")) for k in ("title", "description", "design", "acceptance_criteria", "notes"))
    out += _sized(st.encode("utf-8")) + _sized(prio.encode("utf-8")) + _sized(kind.encode("utf-8"))
    out += b"".join(_sized((obj.get(k) or "").encode("utf-8")) for k in ("assignee", "owner", "created_by", "external_ref", "source_system"))
    out += _sized(b"pinned" if obj.get("pinned") else b"")
    out += _sized(b"template" if obj.get("is_template") else b"")
    for u in ("", "", "", "", "0", "", "", "", "", "", "", "", "", "", "", "", ""):
        out += _sized(u.encode("ascii"))
    prereq = (obj.get("prerequisites") or "").encode("utf-8")
    if prereq:
        out += _sized(b"prerequisites") + _sized(prereq)
    return out


def _seeds_and_hashes(jsonl_bytes):
    seeds = []
    for raw in jsonl_bytes.splitlines():
        if not raw.strip():
            continue
        obj = json.loads(raw.decode("utf-8"))
        seeds.append(_content_hash_key(obj))
    hashes = [hashlib.sha256(s).hexdigest().encode("ascii") for s in seeds]
    return seeds, hashes


def _db_reconcile_info(files, jsonl_bytes):
    with tempfile.TemporaryDirectory() as td:
        for path, data in files.items():
            if path.startswith("beads.db"):
                (pathlib.Path(td) / path).write_bytes(data)
        con = sqlite3.connect(str(pathlib.Path(td) / "beads.db"))
        try:
            if con.execute("PRAGMA user_version").fetchone()[0] != 19:
                return None
            rows = []
            for id_, ref, h, upd, status, eph in con.execute(
                "SELECT id, external_ref, content_hash, updated_at, status, ephemeral FROM issues"
            ).fetchall():
                shown_upd = upd[:-6] + "Z" if upd.endswith("+00:00") else upd
                exp = (eph in (None, 0)) and ("-wisp-" not in id_.lower())
                rows.append((id_.encode(), (ref or "").encode(), (h or "").encode(), shown_upd.encode(), status == "tombstone", exp))
            events = con.execute("SELECT count(*) FROM events").fetchone()[0]
            meta = dict(con.execute("SELECT key, value FROM metadata").fetchall())
            stored_hash = (meta.get("jsonl_content_hash") or "").encode()
            hash_matches = bool(stored_hash) and stored_hash == _file_hash(jsonl_bytes)
            return rows, events, hash_matches
        finally:
            con.close()


def _known_rows_antt(rows):
    items = []
    for id_, ref, h, upd, tomb, exp in rows:
        items.append(
            f"record {{ id = {listed(id_)}; reference = {listed(ref)}; hash = {listed(h)}; "
            f"updated = or_no_date (date {listed(upd)}); tombstone = {str(tomb).lower()}; exportable = {str(exp).lower()} }}"
        )
    return "[ " + ", ".join(items) + " ]" if items else "[]"


def _bundle_files(text):
    raw = json.loads(text.decode("utf-8"))
    out = {}
    for path, value in raw.items():
        if not path.startswith(".beads/") or not isinstance(value, str):
            continue
        rel = path[len(".beads/"):]
        if value.startswith(("mode:", "link:", "fifo:", "hard:")):
            continue
        out[rel] = bundled(value.removeprefix("old:"))
    return out


def _is_json_call(arguments):
    words = [w for w in arguments if not w.startswith("@")]
    if "--json" in words or "--robot" in words:
        return True
    env_fmt = None
    toon_fmt = None
    for w in arguments:
        if w.startswith("@BR_OUTPUT_FORMAT="):
            env_fmt = w.split("=", 1)[1].strip().lower()
        elif w.startswith("@TOON_DEFAULT_FORMAT="):
            toon_fmt = w.split("=", 1)[1].strip().lower()
    if env_fmt is not None:
        return env_fmt == "json"
    return toon_fmt == "json"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    is_json = _is_json_call(arguments)
    is_quiet = "-q" in words or "--quiet" in words
    out_bytes, _, files_json = unpack(case["out"]).partition(NEXT)

    # 0. S32.10: `list` and `show` beside a line with an empty source_repo or agent_context, as the base's reads are (vectors.py
    # `call`): a wisp's isn't checked, another's fails the import
    if name.startswith("fetched_wisp_empty_") and words[0] in ("list", "show"):
        if len(text) > LIMIT:
            return None
        answer = f"{call(words, at=clock_in(arguments))} {listed(text)}"
        if case["exit"] == 0:
            return f"{answer} ≡ Ok {listed(unpack(case['out']))}"
        return f"is_refused ({answer}) ≡ true"

    # 1. --import-only current shortcut & missing JSONL
    if name.startswith(("fetched_imp_current", "fetched_imp_missing_", "fetched_imp_nodb_missing_")):
        return f"import_current {str(is_json).lower()} {str(is_quiet).lower()} ≡ {listed(out_bytes)}"

    # 2. --import-only --no-db
    if name.startswith("fetched_imp_nodb_"):
        if name in ("fetched_imp_nodb_prefix_empty", "fetched_imp_nodb_merging", "fetched_imp_nodb_aged_12"):
            return None
        files = _bundle_files(text)
        jsonl_bytes = files.get("issues.jsonl", b"")
        if len(jsonl_bytes) > LIMIT:
            return None
        is_force = "--force" in words or "-f" in words
        is_rebuild = "--rebuild" in words
        orph, _ = option(words, "--orphans")
        orph_term = "None" if orph is None else f"(Some {listed(orph.encode())})"
        made = f"import_nodb {str(is_json).lower()} {str(is_quiet).lower()} {str(is_force).lower()} {str(is_rebuild).lower()} {listed(b'zz')} {orph_term} {listed(jsonl_bytes)}"
        return f"{made} ≡ Ok {listed(out_bytes)}" if case["exit"] == 0 else f"is_refused ({made}) ≡ true"

    # 3. --reconcile --dry-run
    if name.startswith("fetched_rec_"):
        skip = ("fetched_rec_missing", "fetched_rec_nodb_missing", "fetched_rec_alone_missing",
                "fetched_rec_file_link", "fetched_rec_policy_bad", "fetched_rec_nodb_prefix_empty",
                "fetched_rec_shared", "fetched_rec_db_ro")
        if name in skip:
            return None
        files = _bundle_files(text)
        if "issues.jsonl" not in files:
            return None
        jsonl_bytes = files["issues.jsonl"]
        if len(jsonl_bytes) > LIMIT:
            return None
        no_db = "--no-db" in words or "beads.db" not in files or name in ("fetched_rec_aged_12", "fetched_rec_aged_18")
        if no_db:
            rows, events, hash_matches, from_file = [], 0, True, True
        else:
            info = _db_reconcile_info(files, jsonl_bytes)
            if info is None:
                return None
            rows, events, hash_matches = info
            from_file = False
        if case["exit"] != 0:
            made = f"reconcile_dry_run {str(is_quiet).lower()} {events} {str(hash_matches).lower()} {str(from_file).lower()} {_known_rows_antt(rows)} [] {listed(jsonl_bytes)}"
            return f"is_refused ({made}) ≡ true"
        seeds, hashes = _seeds_and_hashes(jsonl_bytes)
        seeds_antt = "[ " + ", ".join(listed(s) for s in seeds) + " ]" if seeds else "[]"
        hashes_antt = "[ " + ", ".join(listed(h) for h in hashes) + " ]" if hashes else "[]"
        rec_call = f"reconcile_dry_run {str(is_quiet).lower()} {events} {str(hash_matches).lower()} {str(from_file).lower()} {_known_rows_antt(rows)} {hashes_antt} {listed(jsonl_bytes)}"
        return f"both (reconcile_seeds {listed(jsonl_bytes)}) ({rec_call}) ≡ both (Ok {seeds_antt}) (Ok {listed(out_bytes)})"

    # 4. --flush-only --force
    if name.startswith("fetched_ff_"):
        files = _bundle_files(text)
        jsonl_bytes = files.get("issues.jsonl", b"")
        if len(jsonl_bytes) > LIMIT:
            return None
        pol, _ = option(words, "--error-policy")
        pol_bytes = (pol if pol is not None else "strict").encode()
        if case["exit"] != 0:
            if name == "fetched_ff_nodb_policy_bad":
                return f"is_refused (export_answer {str(is_json).lower()} {str(is_quiet).lower()} {listed(pol_bytes)} [] 0 0 0 0) ≡ true"
            return f"is_refused (export_file {listed(jsonl_bytes)}) ≡ true"
        left_files = {p: content for p, _, content in json.loads(files_json)}
        exported_bytes = left_files[".beads/issues.jsonl"].encode("utf-8")
        exp_hash = _file_hash(exported_bytes)
        # Parse exported counts from exported JSONL
        exp_lines = [json.loads(line) for line in exported_bytes.decode("utf-8").splitlines() if line.strip()]
        n_issues = len(exp_lines)
        n_deps = sum(len(o.get("dependencies", [])) for o in exp_lines)
        n_labels = sum(len(o.get("labels", [])) for o in exp_lines)
        n_comments = sum(len(o.get("comments", [])) for o in exp_lines)
        ans_call = f"export_answer {str(is_json).lower()} {str(is_quiet).lower()} {listed(pol_bytes)} {listed(exp_hash)} {n_issues} {n_deps} {n_labels} {n_comments}"
        exp_rec = f"record {{ file = {listed(exported_bytes)}; issues = {n_issues}; dependencies = {n_deps}; labels = {n_labels}; comments = {n_comments} }}"
        return f"both (export_file {listed(jsonl_bytes)}) ({ans_call}) ≡ both (Ok ({exp_rec})) (Ok {listed(out_bytes)})"

    return None
