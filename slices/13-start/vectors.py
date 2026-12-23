PREFIXES = ("started_",)
MODULE = "VectorsStarting"
HEAD = """
from Prim.Native.Nat use suc, zero, ℕ
from Rattle.beads_rattle.specs.Agents use
    add_current_answer, add_done_answer, add_dry_answer, append_blurb, check_json, check_text,
    confirm_add_prompt, confirm_remove_prompt, confirm_update_prompt, dry_inferred_text,
    from_version_label, make_found, remove_all_blurbs, remove_done_answer, remove_dry_answer,
    remove_none_answer, update_blurb, update_done_answer, update_dry_answer, update_uptodate_answer
from Rattle.beads_rattle.specs.Completions use script
from Rattle.beads_rattle.specs.History use
    diff_fallback_text, diff_json, diff_text_answer, join_path, list_answer, meta_for_list,
    parse_backup_name, prune_plan, restore_answer, restore_next_step
from Rattle.beads_rattle.specs.Starting use
    config_yaml, gitignore, init_answer, metadata_json, prefix_of
from Rattle.beads_rattle.specs.Text use is_less, starts
from Rattle.beads_rattle.types use
    history-Backup as Backup, history-ParsedName as ParsedName, history-PruneOut as PruneOut
from RattleGenerated.Prelude use None, Option, Some, drop
from native.List use length
from std.Bool use cond, false, true
from std.List use List, [], ◌++◌, ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev subst_long_at : (fuel : ℕ) → List ℕ → List ℕ
subst_long_at zero text = text
subst_long_at (suc _) [] = []
subst_long_at (suc fuel) (a ∷ rest) =
    cond (starts (bytes "/oracle/placeholder/folder/path/0000") (a ∷ rest))
      (bytes "<folder>" ++ subst_long_at fuel (drop 35 rest))
      (a ∷ subst_long_at fuel rest)

abbrev subst_long_folder : List ℕ → List ℕ
subst_long_folder text = subst_long_at (length text) text

abbrev make_backup_entry :
    (beads_dir hist_dir name : List ℕ) (size meta_size : ℕ) → Option (List ℕ) → Option ParsedName → Option Backup
make_backup_entry _ _ _ _ _ _ None = None
make_backup_entry beads_dir hist_dir name size meta_size meta_text (Some p) =
    Some (record {
      name = name;
      full_path = join_path hist_dir name;
      target_path = (meta_for_list beads_dir name p.stem meta_text).target_path;
      target_key = (meta_for_list beads_dir name p.stem meta_text).target_key;
      size = size;
      meta_size = meta_size;
      at = p.at;
      nanos = p.nanos;
      date_rfc = p.date_rfc;
      date_txt = p.date_txt;
      protected = (meta_for_list beads_dir name p.stem meta_text).protected;
      verified = (meta_for_list beads_dir name p.stem meta_text).verified
    })

abbrev cons_opt_backup : Option Backup → List Backup → List Backup
cons_opt_backup None rest = rest
cons_opt_backup (Some b) rest = b ∷ rest

abbrev insert_word : List ℕ → List (List ℕ) → List (List ℕ)
insert_word w [] = [ w ]
insert_word w (one ∷ rest) = cond (is_less w one) (w ∷ one ∷ rest) (one ∷ insert_word w rest)

abbrev sort_words : List (List ℕ) → List (List ℕ)
sort_words [] = []
sort_words (w ∷ rest) = insert_word w (sort_words rest)

abbrev prune_summary : PruneOut → List (List ℕ)
prune_summary p = p.out ∷ sort_words p.to_delete
"""


def _s13_parse_bundle(arguments, text):
    env = {}
    inside = ""
    tty = False
    stdin_bytes = b""
    for word in arguments:
        if not word.startswith("@"):
            continue
        if word == "@bundle":
            continue
        if word == "@tty":
            tty = True
            continue
        k, _, v = word[1:].partition("=")
        if k == "in":
            inside = v.strip("/")
        elif k == "stdin":
            stdin_bytes = bytes.fromhex(v[4:]) if v.startswith("hex:") else v.encode("utf-8")
        else:
            env[k] = bytes.fromhex(v[4:]) if v.startswith("hex:") else v
    raw = json.loads(text) if "@bundle" in arguments else {
        ".beads/issues.jsonl": text.decode("utf-8", errors="surrogateescape"),
        ".beads/config.yaml": "issue_prefix: zz\n",
    }
    return env, inside, tty, stdin_bytes, raw


def _s13_raw_bytes(val):
    if isinstance(val, bytes):
        return val
    if val.startswith("mode:"):
        _, _, val = val[5:].partition(":")
    if val.startswith("old:"):
        val = val[4:]
    return bundled(val)


def _s13_opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _s13_opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _s13_output_mode(words, env):
    if "--json" in words or "--robot" in words:
        return "json"
    if "-q" in words or "--quiet" in words:
        return "quiet"
    fmt = env.get("BR_OUTPUT_FORMAT") or env.get("TOON_DEFAULT_FORMAT") or ""
    if isinstance(fmt, str):
        lo = fmt.strip().lower()
        if lo == "json":
            return "json"
        if lo == "toon":
            return "toon"
    return "plain"


def _s13_has_dir(raw, dpath, has_root_beads):
    if dpath == ".beads" and has_root_beads:
        return True
    prefix = dpath + "/"
    return any(p.startswith(prefix) for p in raw)


def _s13_discover_beads(raw, inside):
    has_root_beads = ".beads" not in raw
    parts = inside.split("/") if inside else []
    while True:
        cur = "/".join(parts)
        for name in (".beads", "_beads"):
            cand = f"{cur}/{name}" if cur else name
            if _s13_has_dir(raw, cand, has_root_beads):
                return cand
        if not parts:
            return None
        parts.pop()


def _s13_init_eq(name, arguments, text, case, env, inside, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s13_output_mode(words, env)
    if mode in ("quiet", "toon"):
        return None
    is_json = mode == "json"
    force = "--force" in words or "-f" in words
    prefix_arg = None
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--prefix" and i + 1 < len(words):
            prefix_arg = words[i + 1].encode("utf-8")
            i += 2
        elif w.startswith("--prefix="):
            prefix_arg = w.split("=", 1)[1].encode("utf-8")
            i += 1
        elif w == "--backend" and i + 1 < len(words):
            i += 2
        else:
            i += 1
    out, _, files_raw = unpack(case["out"]).partition(NEXT)
    after = {p: c for p, _, c in json.loads(files_raw)}
    has_root_beads = ".beads" not in raw
    beads_rel = f"{inside}/.beads" if inside else ".beads"
    beads_shown = f"<folder>/{beads_rel}".encode("utf-8")
    db_shown = f"<folder>/{beads_rel}/beads.db".encode("utf-8")
    dir_existed = _s13_has_dir(raw, beads_rel, has_root_beads)
    db_existed = any(p == f"{beads_rel}/beads.db" for p in raw)
    meta_existed = f"{beads_rel}/metadata.json" in raw
    cfg_existed = f"{beads_rel}/config.yaml" in raw
    git_existed = f"{beads_rel}/.gitignore" in raw
    jsonl_existed = f"{beads_rel}/issues.jsonl" in raw
    meta_status = 1 if not meta_existed else (2 if force else 0)
    files_rec = (
        f"(record {{ dir_created = {str(not dir_existed).lower()}; db_created = {str(not db_existed).lower()};"
        f" meta_status = {meta_status}; cfg_created = {str(not cfg_existed).lower()};"
        f" git_created = {str(not git_existed).lower()}; jsonl_created = {str(not jsonl_existed).lower()} }})"
    )
    if prefix_arg is not None:
        prefix_expr = f"(prefix_of (Some {listed(prefix_arg)}) [])"
    elif inside:
        dir_base = inside.rsplit("/", 1)[-1].encode("utf-8")
        prefix_expr = f"(prefix_of None {listed(dir_base)})"
    else:
        # Top-level temp dir basename is substituted with `<name>` by oracle.py.
        prefix_expr = listed(b"<name>")
    lhs = [f"init_answer {str(is_json).lower()} {listed(beads_shown)} {listed(db_shown)} {prefix_expr} {files_rec}"]
    rhs = [listed(out)]
    if meta_status in (1, 2):
        lhs.append("metadata_json")
        rhs.append(listed(after[f"{beads_rel}/metadata.json"].encode("utf-8")))
    if not cfg_existed:
        lhs.append(f"config_yaml {prefix_expr}")
        rhs.append(listed(after[f"{beads_rel}/config.yaml"].encode("utf-8")))
    if not git_existed:
        lhs.append("gitignore")
        rhs.append(listed(after[f"{beads_rel}/.gitignore"].encode("utf-8")))
    return f"[ {', '.join(lhs)} ] ≡ [ {', '.join(rhs)} ]"


def _s13_comp_eq(arguments, case, inside):
    words = [w for w in arguments if not w.startswith("@")]
    shell_name = None
    out_path = None
    i = 1
    while i < len(words):
        w = words[i]
        if w in ("-o", "--output") and i + 1 < len(words):
            out_path = words[i + 1]
            i += 2
        elif w.startswith("--output="):
            out_path = w.split("=", 1)[1]
            i += 1
        elif w.startswith("-"):
            i += 1
        else:
            shell_name = w
            i += 1
    raw_out = unpack(case["out"])
    out, sep, files_raw = raw_out.partition(NEXT)
    if out_path is not None:
        after = {p: c for p, _, c in json.loads(files_raw)}
        rel = f"{inside}/{out_path}" if inside else out_path
        expected = after[rel].encode("utf-8")
    else:
        expected = out
    return f"script {listed(shell_name.encode('utf-8'))} ≡ Some {listed(expected)}"


def _s13_agents_find_root(raw, inside):
    has_root_beads = ".beads" not in raw
    parts = inside.split("/") if inside else []
    while True:
        cur = "/".join(parts)
        p = (cur + "/") if cur else ""
        has_git = (p + ".git") in raw or any(k.startswith(p + ".git/") for k in raw)
        has_beads = _s13_has_dir(raw, p + ".beads", has_root_beads)
        has_ub = _s13_has_dir(raw, p + "_beads", has_root_beads)
        if has_git or has_beads or has_ub:
            return cur
        if not parts:
            return inside
        parts.pop()


def _s13_agents_detect(raw, inside):
    root = _s13_agents_find_root(raw, inside)
    parts = inside.split("/") if inside else []
    root_parts = root.split("/") if root else []
    while True:
        cur = "/".join(parts)
        for fname in ("AGENTS.md", "CLAUDE.md", "agents.md", "claude.md"):
            rel = f"{cur}/{fname}" if cur else fname
            if any(k.startswith(rel + "/") for k in raw):
                continue  # directory
            if rel in raw:
                val = raw[rel]
                full = f"<folder>/{rel}".encode("utf-8")
                if isinstance(val, str) and val.startswith("link:"):
                    return root, True, rel, full, fname.encode("utf-8"), b"symbolic links are not supported for agent instruction files", b""
                data = _s13_raw_bytes(val)
                try:
                    data.decode("utf-8")
                except UnicodeDecodeError:
                    return root, True, rel, full, fname.encode("utf-8"), b"stream did not contain valid UTF-8", b""
                return root, True, rel, full, fname.encode("utf-8"), None, data
        if parts == root_parts:
            break
        parts.pop()
    return root, False, "", b"", b"", None, b""


def _s13_agents_eq(arguments, case, env, inside, stdin_bytes, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s13_output_mode(words, env)
    is_json = mode == "json"
    add = "--add" in words
    remove = "--remove" in words
    update = "--update" in words
    check = "--check" in words
    dry_run = "--dry-run" in words
    force = "--force" in words or "-f" in words
    root, found, rel, full, ftype, read_err, content = _s13_agents_detect(raw, inside)
    work_shown = (f"<folder>/{inside}" if inside else "<folder>").encode("utf-8")
    root_shown = (f"<folder>/{root}" if root else "<folder>").encode("utf-8")
    pref_shown = (f"<folder>/{inside}/AGENTS.md" if inside else "<folder>/AGENTS.md").encode("utf-8")
    pref_rel = f"{inside}/AGENTS.md" if inside else "AGENTS.md"
    found_expr = (
        f"(make_found {str(found).lower()} {listed(full)} {listed(ftype)}"
        f" {_s13_opt_bytes(read_err)} {listed(content)})"
    )
    out, _, files_raw = unpack(case["out"]).partition(NEXT)
    after = {p: c for p, _, c in json.loads(files_raw)}

    # Check mode (or bare / --check / --dry-run without explicit action)
    if check or (not add and not remove and not update):
        if is_json:
            return f"check_json {str(dry_run).lower()} {listed(pref_shown)} {found_expr} ≡ {listed(out)}"
        if dry_run:
            return f"dry_inferred_text {listed(pref_shown)} {found_expr} ≡ {listed(out)}"
        return f"check_text {listed(work_shown)} {listed(root_shown)} {found_expr} ≡ {listed(out)}"

    # Determine effective detected blurb status in Python to pick which branch ran
    has_br = b"<!-- br-agent-instructions-v" in content and b"<!-- end-br-agent-instructions -->" in content
    has_legacy = b"<!-- bv-agent-instructions-v" in content and b"<!-- end-bv-agent-instructions -->" in content
    m_ver = re.search(rb"<!-- br-agent-instructions-v(\d+) -->", content) if has_br else None
    ver = int(m_ver.group(1)) if m_ver and int(m_ver.group(1)) <= 255 else 0
    has_blurb = found and read_err is None and (has_br or has_legacy)
    needs_upgrade = found and read_err is None and (has_legacy or (has_blurb and ver < 1))

    target_rel = rel if found else pref_rel
    target_shown = full if found else pref_shown
    backup_shown = (target_shown[:-3] + b".md.bak") if found else None

    if add:
        if needs_upgrade:
            # Delegates to update!
            update = True
            add = False
        elif has_blurb:
            return f"add_current_answer {str(is_json).lower()} {found_expr} ≡ {listed(out)}"
        elif dry_run:
            return f"add_dry_answer {str(is_json).lower()} {str(not found).lower()} {listed(target_shown)} ≡ {listed(out)}"
        else:
            if not is_json and not force:
                confirmed = stdin_bytes.decode("utf-8", errors="ignore").strip().lower() == "y"
                prompt = f"confirm_add_prompt {str(found).lower()} {listed(target_shown)}"
                if not confirmed:
                    return f"{prompt} ++ {listed(b'Aborted.\n')} ≡ {listed(out)}"
                written = after[target_rel].encode("utf-8")
                ans = f"{prompt} ++ add_done_answer false {str(not found).lower()} {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {len(written)}"
                return f"[ {ans}, append_blurb {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"
            written = after[target_rel].encode("utf-8")
            ans = f"add_done_answer {str(is_json).lower()} {str(not found).lower()} {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {len(written)}"
            return f"[ {ans}, append_blurb {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"

    if remove:
        if not has_blurb:
            return f"remove_none_answer {str(is_json).lower()} {found_expr} ≡ {listed(out)}"
        if dry_run:
            return f"remove_dry_answer {str(is_json).lower()} {listed(target_shown)} ≡ {listed(out)}"
        if not is_json and not force:
            confirmed = stdin_bytes.decode("utf-8", errors="ignore").strip().lower() == "y"
            prompt = f"confirm_remove_prompt {listed(target_shown)}"
            if not confirmed:
                return f"{prompt} ++ {listed(b'Aborted.\n')} ≡ {listed(out)}"
            written = after[target_rel].encode("utf-8")
            ans = f"{prompt} ++ remove_done_answer false {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {len(written)}"
            return f"[ {ans}, remove_all_blurbs {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"
        written = after[target_rel].encode("utf-8")
        ans = f"remove_done_answer {str(is_json).lower()} {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {len(written)}"
        return f"[ {ans}, remove_all_blurbs {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"

    if update:
        if not needs_upgrade:
            return f"update_uptodate_answer {str(is_json).lower()} {found_expr} ≡ {listed(out)}"
        from_ver_expr = f"(from_version_label {found_expr})"
        if dry_run:
            return f"update_dry_answer {str(is_json).lower()} {listed(target_shown)} {from_ver_expr} ≡ {listed(out)}"
        if not is_json and not force:
            confirmed = stdin_bytes.decode("utf-8", errors="ignore").strip().lower() == "y"
            prompt = f"confirm_update_prompt {listed(target_shown)} {from_ver_expr}"
            if not confirmed:
                return f"{prompt} ++ {listed(b'Aborted.\n')} ≡ {listed(out)}"
            written = after[target_rel].encode("utf-8")
            ans = f"{prompt} ++ update_done_answer false {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {from_ver_expr} {len(written)}"
            return f"[ {ans}, update_blurb {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"
        written = after[target_rel].encode("utf-8")
        ans = f"update_done_answer {str(is_json).lower()} {listed(target_shown)} {_s13_opt_bytes(backup_shown)} {from_ver_expr} {len(written)}"
        return f"[ {ans}, update_blurb {listed(content)} ] ≡ [ {listed(out)}, {listed(written)} ]"
    return None


def _s13_hist_backups_expr(raw, beads_rel, folder_tag="<folder>"):
    beads_shown = f"{folder_tag}/{beads_rel}".encode("utf-8")
    hist_rel = f"{beads_rel}/.br_history"
    hist_shown = f"{folder_tag}/{hist_rel}".encode("utf-8")
    prefix = hist_rel + "/"
    entries = []
    for path in sorted(raw):
        if not path.startswith(prefix):
            continue
        rest = path[len(prefix):]
        if "/" in rest:
            continue  # directory inside .br_history
        val = raw[path]
        if isinstance(val, str) and val.startswith("link:"):
            continue  # symlink
        if rest.endswith(".meta.json"):
            continue
        size = len(_s13_raw_bytes(val))
        meta_path = path + ".meta.json"
        meta_text = None
        meta_size = 0
        if meta_path in raw and not any(k.startswith(meta_path + "/") for k in raw):
            mval = raw[meta_path]
            if not (isinstance(mval, str) and mval.startswith("link:")):
                meta_text = _s13_raw_bytes(mval)
                meta_size = len(meta_text)
        entries.append((rest.encode("utf-8"), size, meta_size, meta_text))
    expr = "[]"
    for fname, size, meta_size, meta_text in reversed(entries):
        item = (
            f"(make_backup_entry {listed(beads_shown)} {listed(hist_shown)} {listed(fname)}"
            f" {size} {meta_size} {_s13_opt_bytes(meta_text)} (parse_backup_name {listed(fname)}))"
        )
        expr = f"(cons_opt_backup {item} {expr})"
    return beads_shown, hist_shown, expr


def _s13_hist_eq(arguments, case, env, inside, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s13_output_mode(words, env)
    if mode in ("quiet", "toon"):
        return None
    is_json = mode == "json"
    beads_rel = _s13_discover_beads(raw, inside)
    if beads_rel is None:
        return None
    sub = next((w for w in words if not w.startswith("-")), "list")
    if sub not in ("list", "diff", "restore", "prune"):
        return None

    if sub == "list":
        out = unpack(case["out"])
        if is_json:
            _, hist_shown, backups_expr = _s13_hist_backups_expr(raw, beads_rel)
            return f"list_answer true {listed(hist_shown)} {backups_expr} ≡ {listed(out)}"
        _, hist_shown, backups_expr = _s13_hist_backups_expr(raw, beads_rel, "/oracle/placeholder/folder/path/0000")
        return f"subst_long_folder (list_answer false {listed(hist_shown)} {backups_expr}) ≡ {listed(out)}"

    if sub == "diff":
        out = unpack(case["out"])
        pos = [w for w in words if not w.startswith("-")]
        bak_name = pos[1]
        bak_rel = f"{beads_rel}/.br_history/{bak_name}"
        meta = json.loads(_s13_raw_bytes(raw[bak_rel + ".meta.json"]))
        t_kind = meta["target"]["kind"]
        t_path = meta["target"]["path"]
        cur_rel = f"{beads_rel}/{t_path}" if t_kind == "relative" else t_path
        cur_bytes = _s13_raw_bytes(raw[cur_rel])
        bak_bytes = _s13_raw_bytes(raw[bak_rel])
        if len(cur_bytes) > LIMIT or len(bak_bytes) > LIMIT:
            return None
        cur_shown = f"<folder>/{cur_rel}".encode("utf-8") if t_kind == "relative" else t_path.encode("utf-8")
        bak_shown = f"<folder>/{bak_rel}".encode("utf-8")
        cur_base = t_path.rsplit("/", 1)[-1].encode("utf-8")
        bak_name_b = bak_name.encode("utf-8")
        identical = cur_bytes == bak_bytes
        try:
            cur_bytes.decode("utf-8")
            bak_bytes.decode("utf-8")
            is_utf8 = True
        except UnicodeDecodeError:
            is_utf8 = False
        too_big = len(cur_bytes) > 8 * 1024 * 1024 or len(bak_bytes) > 8 * 1024 * 1024
        diff_avail = is_utf8 and not too_big
        if is_json:
            return (
                f"diff_json {listed(bak_name_b)} {listed(cur_shown)} {str(identical).lower()}"
                f" {str(diff_avail).lower()} {len(cur_bytes)} {len(bak_bytes)} ≡ {listed(out)}"
            )
        if not diff_avail:
            return (
                f"diff_fallback_text {listed(cur_base)} {listed(bak_name_b)} {str(identical).lower()}"
                f" {str(too_big).lower()} {len(cur_bytes)} {len(bak_bytes)} ≡ {listed(out)}"
            )
        return (
            f"diff_text_answer {listed(cur_base)} {listed(bak_name_b)} {listed(cur_shown)}"
            f" {listed(bak_shown)} {listed(cur_bytes)} {listed(bak_bytes)} ≡ {listed(out)}"
        )

    if sub == "restore":
        out, _, _ = unpack(case["out"]).partition(NEXT)
        pos = [w for w in words if not w.startswith("-")]
        bak_name = pos[1]
        bak_rel = f"{beads_rel}/.br_history/{bak_name}"
        meta = json.loads(_s13_raw_bytes(raw[bak_rel + ".meta.json"]))
        t_kind = meta["target"]["kind"]
        t_path = meta["target"]["path"]
        is_default = t_kind == "relative" and t_path == "issues.jsonl"
        is_external = t_kind == "absolute"
        target_shown = f"<folder>/{beads_rel}/{t_path}".encode("utf-8") if t_kind == "relative" else t_path.encode("utf-8")
        target_name = t_path.rsplit("/", 1)[-1].encode("utf-8")
        next_expr = f"(restore_next_step {str(is_default).lower()} {str(is_external).lower()} {listed(target_shown)})"
        return (
            f"restore_answer {str(is_json).lower()} {listed(bak_name.encode('utf-8'))}"
            f" {listed(target_shown)} {listed(target_name)} {next_expr} ≡ {listed(out)}"
        )

    if sub == "prune":
        out, _, files_raw = unpack(case["out"]).partition(NEXT)
        after_paths = {p for p, _, _ in json.loads(files_raw)}
        keep = 100
        older_than = None
        max_bytes = None
        i = 0
        while i < len(words):
            w = words[i]
            if w == "--keep" and i + 1 < len(words):
                keep = int(words[i + 1])
                i += 2
            elif w == "--older-than" and i + 1 < len(words):
                older_than = int(words[i + 1])
                i += 2
            elif w == "--max-bytes" and i + 1 < len(words):
                max_bytes = int(words[i + 1])
                i += 2
            else:
                i += 1
        clock_ns = clock_in(arguments)
        now_at = 865565 * 86400 + clock_ns // 10**9
        now_nanos = clock_ns % 10**9
        _, _, backups_expr = _s13_hist_backups_expr(raw, beads_rel)
        hist_prefix = f"{beads_rel}/.br_history/"
        deleted_names = sorted(
            p[len(hist_prefix):].encode("utf-8")
            for p in raw
            if p.startswith(hist_prefix) and "/" not in p[len(hist_prefix):]
            and not p.endswith(".meta.json")
            and not (isinstance(raw[p], str) and raw[p].startswith("link:"))
            and p not in after_paths
        )
        expected = "[ " + ", ".join([listed(out), *(listed(d) for d in deleted_names)]) + " ]"
        return (
            f"prune_summary (prune_plan {str(is_json).lower()} {now_at} {now_nanos} {keep}"
            f" {_s13_opt_nat(older_than)} {_s13_opt_nat(max_bytes)} {backups_expr}) ≡ {expected}"
        )
    return None


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal:
        return None
    if name.startswith(("started_init_br_", "started_upgrade_")):
        return None
    env, inside, tty, stdin_bytes, raw = _s13_parse_bundle(arguments, text)
    if tty:
        return None
    if name.startswith("started_init_"):
        return _s13_init_eq(name, arguments, text, case, env, inside, raw)
    if name.startswith("started_comp_"):
        return _s13_comp_eq(arguments, case, inside)
    if name.startswith("started_agents_"):
        return _s13_agents_eq(arguments, case, env, inside, stdin_bytes, raw)
    if name.startswith("started_hist_"):
        return _s13_hist_eq(arguments, case, env, inside, raw)
    return None
