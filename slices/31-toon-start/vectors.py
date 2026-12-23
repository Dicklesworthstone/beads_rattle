PREFIXES = ("toons_",)
MODULE = "VectorsToonStart"
HEAD = """
from Prim.Native.Nat use suc, zero, ℕ
from Rattle.beads_rattle.specs.Agents use
    check_text, confirm_add_prompt, from_version_label, make_found
from Rattle.beads_rattle.specs.History use
    diff_json, join_path, list_answer, meta_for_list, parse_backup_name, prune_plan, restore_answer,
    restore_next_step
from Rattle.beads_rattle.specs.Starting use
    init_answer, prefix_of
from Rattle.beads_rattle.specs.Text use starts
from Rattle.beads_rattle.specs.Toon use toon
from Rattle.beads_rattle.specs.ToonStart use
    agents_add_current_rich, agents_add_done_rich, agents_add_dry_rich, agents_check_rich,
    agents_dry_inferred_rich, agents_remove_done_rich, agents_remove_dry_rich, agents_remove_none_rich,
    agents_update_done_rich, agents_update_dry_rich, agents_update_uptodate_rich,
    history_diff_fallback_rich, history_diff_text_rich, history_list_rich, history_prune_rich,
    history_restore_rich, init_rich
from Rattle.beads_rattle.types use
    history-Backup as Backup, history-ParsedName as ParsedName
from RattleGenerated.Prelude use None, Option, Some, drop
from native.List use length
from std.Bool use cond, false, true
from std.List use List, [], ◌++◌, ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev subst_33_at : (fuel : ℕ) → List ℕ → List ℕ
subst_33_at zero text = text
subst_33_at (suc _) [] = []
subst_33_at (suc fuel) (a ∷ rest) =
    cond (starts (bytes "/oracle/placeholder/folder/path/0") (a ∷ rest))
      (bytes "<folder>" ++ subst_33_at fuel (drop 32 rest))
      (a ∷ subst_33_at fuel rest)

abbrev subst_33_folder : List ℕ → List ℕ
subst_33_folder text = subst_33_at (length text) text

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
"""


_S31_PLACE = "/oracle/placeholder/folder/path/0"  # 33 bytes (matches oracle.py place length)


def _s31_parse(arguments, text):
    env = {}
    inside = ""
    tty = False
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
        elif k != "stdin":
            env[k] = bytes.fromhex(v[4:]) if v.startswith("hex:") else v
    raw = json.loads(text) if "@bundle" in arguments else {
        ".beads/issues.jsonl": text.decode("utf-8", errors="surrogateescape"),
        ".beads/config.yaml": "issue_prefix: zz\n",
    }
    return env, inside, tty, raw


def _s31_raw_bytes(val):
    if isinstance(val, bytes):
        return val
    if val.startswith("mode:"):
        _, _, val = val[5:].partition(":")
    if val.startswith("old:"):
        val = val[4:]
    return bundled(val)


def _s31_opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _s31_opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def _s31_env_fmt(env):
    for key in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        v = env.get(key)
        if isinstance(v, str):
            lo = v.strip().lower()
            if lo in ("json", "toon", "text", "plain", "csv"):
                return lo
    return None


def _s31_mode(words, env, tty, is_agents=False):
    if "--json" in words or "--robot" in words:
        return "json"
    if "-q" in words or "--quiet" in words:
        return "plain" if is_agents else "quiet"
    fmt = _s31_env_fmt(env)
    if fmt == "json":
        return "json"
    if fmt == "toon":
        return "plain" if is_agents else "toon"
    no_color = "--no-color" in words
    nc_env = env.get("NO_COLOR")
    term = env.get("TERM")
    plain_env = (
        not tty
        or (isinstance(nc_env, str) and len(nc_env) > 0)
        or (isinstance(term, str) and term.lower() == "dumb")
    )
    if no_color or plain_env:
        return "plain"
    return "rich"


def _s31_colored(env):
    term = env.get("TERM")
    if isinstance(term, str) and term.strip().lower() in ("unknown", "dumb"):
        return False
    return True


def _s31_has_dir(raw, dpath, has_root_beads):
    if dpath == ".beads" and has_root_beads:
        return True
    prefix = dpath + "/"
    return any(p.startswith(prefix) for p in raw)


def _s31_discover_beads(raw, inside):
    has_root_beads = ".beads" not in raw
    parts = inside.split("/") if inside else []
    while True:
        cur = "/".join(parts)
        for name in (".beads", "_beads"):
            cand = f"{cur}/{name}" if cur else name
            if _s31_has_dir(raw, cand, has_root_beads):
                return cand
        if not parts:
            return None
        parts.pop()


def _s31_hist_backups_expr(raw, beads_rel, folder_tag="<folder>"):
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
            continue
        val = raw[path]
        if isinstance(val, str) and val.startswith("link:"):
            continue
        if rest.endswith(".meta.json"):
            continue
        size = len(_s31_raw_bytes(val))
        meta_path = path + ".meta.json"
        meta_text = None
        meta_size = 0
        if meta_path in raw and not any(k.startswith(meta_path + "/") for k in raw):
            mval = raw[meta_path]
            if not (isinstance(mval, str) and mval.startswith("link:")):
                meta_text = _s31_raw_bytes(mval)
                meta_size = len(meta_text)
        entries.append((rest.encode("utf-8"), size, meta_size, meta_text))
    expr = "[]"
    for fname, size, meta_size, meta_text in reversed(entries):
        item = (
            f"(make_backup_entry {listed(beads_shown)} {listed(hist_shown)} {listed(fname)}"
            f" {size} {meta_size} {_s31_opt_bytes(meta_text)} (parse_backup_name {listed(fname)}))"
        )
        expr = f"(cons_opt_backup {item} {expr})"
    return beads_shown, hist_shown, expr


def _s31_init_eq(arguments, case, env, inside, tty, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s31_mode(words, env, tty, is_agents=False)
    colored = _s31_colored(env)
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
    out, _, _ = unpack(case["out"]).partition(NEXT)
    if tty:
        out = out.replace(b"\r\n", b"\n")
    has_root_beads = ".beads" not in raw
    beads_rel = f"{inside}/.beads" if inside else ".beads"
    beads_shown = f"<folder>/{beads_rel}".encode("utf-8")
    db_shown = f"<folder>/{beads_rel}/beads.db".encode("utf-8")
    dir_existed = _s31_has_dir(raw, beads_rel, has_root_beads)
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
        prefix_expr = listed(b"<name>")
    if mode == "toon":
        return f"toon (init_answer true {listed(beads_shown)} {listed(db_shown)} {prefix_expr} {files_rec}) ≡ {listed(out)}"
    if mode == "rich":
        return f"init_rich {str(colored).lower()} 80 {prefix_expr} {files_rec} ≡ {listed(out)}"
    if mode == "plain":
        return f"init_answer false {listed(beads_shown)} {listed(db_shown)} {prefix_expr} {files_rec} ≡ {listed(out)}"
    return None


def _s31_hist_eq(arguments, case, env, inside, tty, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s31_mode(words, env, tty, is_agents=False)
    colored = _s31_colored(env)
    beads_rel = _s31_discover_beads(raw, inside)
    if beads_rel is None:
        return None
    sub = next((w for w in words if not w.startswith("-")), "list")
    if sub not in ("list", "diff", "restore", "prune"):
        return None

    if sub == "list":
        out = unpack(case["out"])
        if tty:
            out = out.replace(b"\r\n", b"\n")
        if mode == "toon":
            _, hist_shown, backups_expr = _s31_hist_backups_expr(raw, beads_rel)
            return f"toon (list_answer true {listed(hist_shown)} {backups_expr}) ≡ {listed(out)}"
        if mode == "rich":
            _, _, backups_expr = _s31_hist_backups_expr(raw, beads_rel, _S31_PLACE)
            return f"history_list_rich {str(colored).lower()} 80 {backups_expr} ≡ {listed(out)}"
        return None

    if sub == "diff":
        out = unpack(case["out"])
        if tty:
            out = out.replace(b"\r\n", b"\n")
        pos = [w for w in words if not w.startswith("-")]
        bak_name = pos[1]
        bak_rel = f"{beads_rel}/.br_history/{bak_name}"
        meta = json.loads(_s31_raw_bytes(raw[bak_rel + ".meta.json"]))
        t_kind = meta["target"]["kind"]
        t_path = meta["target"]["path"]
        cur_rel = f"{beads_rel}/{t_path}" if t_kind == "relative" else t_path
        cur_bytes = _s31_raw_bytes(raw[cur_rel])
        bak_bytes = _s31_raw_bytes(raw[bak_rel])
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
        if mode == "toon":
            return (
                f"toon (diff_json {listed(bak_name_b)} {listed(cur_shown)} {str(identical).lower()}"
                f" {str(diff_avail).lower()} {len(cur_bytes)} {len(bak_bytes)}) ≡ {listed(out)}"
            )
        if mode == "rich":
            if not diff_avail:
                return (
                    f"history_diff_fallback_rich {str(colored).lower()} 80 {listed(cur_base)} {listed(bak_name_b)}"
                    f" {str(identical).lower()} {str(too_big).lower()} {len(cur_bytes)} {len(bak_bytes)} ≡ {listed(out)}"
                )
            return (
                f"history_diff_text_rich {str(colored).lower()} 80 {listed(cur_base)} {listed(bak_name_b)}"
                f" {listed(cur_shown)} {listed(bak_shown)} {listed(cur_bytes)} {listed(bak_bytes)} ≡ {listed(out)}"
            )
        return None

    if sub == "restore":
        out, _, _ = unpack(case["out"]).partition(NEXT)
        if tty:
            out = out.replace(b"\r\n", b"\n")
        pos = [w for w in words if not w.startswith("-")]
        bak_name = pos[1]
        bak_rel = f"{beads_rel}/.br_history/{bak_name}"
        meta = json.loads(_s31_raw_bytes(raw[bak_rel + ".meta.json"]))
        t_kind = meta["target"]["kind"]
        t_path = meta["target"]["path"]
        is_default = t_kind == "relative" and t_path == "issues.jsonl"
        is_external = t_kind == "absolute"
        target_name = t_path.rsplit("/", 1)[-1].encode("utf-8")
        if mode == "toon":
            target_shown = f"<folder>/{beads_rel}/{t_path}".encode("utf-8") if t_kind == "relative" else t_path.encode("utf-8")
            next_expr = f"(restore_next_step {str(is_default).lower()} {str(is_external).lower()} {listed(target_shown)})"
            return (
                f"toon (restore_answer true {listed(bak_name.encode('utf-8'))}"
                f" {listed(target_shown)} {listed(target_name)} {next_expr}) ≡ {listed(out)}"
            )
        if mode == "rich":
            target_ph = f"{_S31_PLACE}/{beads_rel}/{t_path}".encode("utf-8") if t_kind == "relative" else t_path.encode("utf-8")
            next_expr = f"(restore_next_step {str(is_default).lower()} {str(is_external).lower()} {listed(target_ph)})"
            return (
                f"subst_33_folder (history_restore_rich {str(colored).lower()} 80 {listed(bak_name.encode('utf-8'))}"
                f" {listed(target_name)} {next_expr}) ≡ {listed(out)}"
            )
        return None

    if sub == "prune":
        out, _, _ = unpack(case["out"]).partition(NEXT)
        if tty:
            out = out.replace(b"\r\n", b"\n")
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
        _, _, backups_expr = _s31_hist_backups_expr(raw, beads_rel)
        plan_expr = (
            f"(prune_plan true {now_at} {now_nanos} {keep}"
            f" {_s31_opt_nat(older_than)} {_s31_opt_nat(max_bytes)} {backups_expr})"
        )
        if mode == "toon":
            return f"toon {plan_expr}.out ≡ {listed(out)}"
        if mode == "rich":
            return (
                f"history_prune_rich {str(colored).lower()} 80 {plan_expr}.deleted {keep}"
                f" {_s31_opt_nat(older_than)} {_s31_opt_nat(max_bytes)} ≡ {listed(out)}"
            )
        return None
    return None


def _s31_agents_find_root(raw, inside):
    has_root_beads = ".beads" not in raw
    parts = inside.split("/") if inside else []
    while True:
        cur = "/".join(parts)
        p = (cur + "/") if cur else ""
        has_git = (p + ".git") in raw or any(k.startswith(p + ".git/") for k in raw)
        has_beads = _s31_has_dir(raw, p + ".beads", has_root_beads)
        has_ub = _s31_has_dir(raw, p + "_beads", has_root_beads)
        if has_git or has_beads or has_ub:
            return cur
        if not parts:
            return inside
        parts.pop()


def _s31_agents_detect(raw, inside, folder_tag):
    root = _s31_agents_find_root(raw, inside)
    parts = inside.split("/") if inside else []
    root_parts = root.split("/") if root else []
    while True:
        cur = "/".join(parts)
        for fname in ("AGENTS.md", "CLAUDE.md", "agents.md", "claude.md"):
            rel = f"{cur}/{fname}" if cur else fname
            if any(k.startswith(rel + "/") for k in raw):
                continue
            if rel in raw:
                val = raw[rel]
                full = f"{folder_tag}/{rel}".encode("utf-8")
                if isinstance(val, str) and val.startswith("link:"):
                    return root, True, rel, full, fname.encode("utf-8"), b"symbolic links are not supported for agent instruction files", b""
                data = _s31_raw_bytes(val)
                try:
                    data.decode("utf-8")
                except UnicodeDecodeError:
                    return root, True, rel, full, fname.encode("utf-8"), b"stream did not contain valid UTF-8", b""
                return root, True, rel, full, fname.encode("utf-8"), None, data
        if parts == root_parts:
            break
        parts.pop()
    return root, False, "", b"", b"", None, b""


def _s31_agents_eq(arguments, case, env, inside, tty, raw):
    words = [w for w in arguments if not w.startswith("@")][1:]
    mode = _s31_mode(words, env, tty, is_agents=True)
    colored = _s31_colored(env)
    add = "--add" in words
    remove = "--remove" in words
    update = "--update" in words
    check = "--check" in words
    dry_run = "--dry-run" in words
    force = "--force" in words or "-f" in words
    out, _, _ = unpack(case["out"]).partition(NEXT)
    if tty:
        out = out.replace(b"\r\n", b"\n")

    tag = _S31_PLACE if mode == "rich" else "<folder>"
    root, found, rel, full, ftype, read_err, content = _s31_agents_detect(raw, inside, tag)
    work_shown = (f"{tag}/{inside}" if inside else tag).encode("utf-8")
    root_shown = (f"{tag}/{root}" if root else tag).encode("utf-8")
    pref_shown = (f"{tag}/{inside}/AGENTS.md" if inside else f"{tag}/AGENTS.md").encode("utf-8")
    found_expr = (
        f"(make_found {str(found).lower()} {listed(full)} {listed(ftype)}"
        f" {_s31_opt_bytes(read_err)} {listed(content)})"
    )
    wrap = (lambda e: f"subst_33_folder ({e})") if mode == "rich" else (lambda e: e)

    if mode == "plain":
        if check or (not add and not remove and not update):
            return f"check_text {listed(work_shown)} {listed(root_shown)} {found_expr} ≡ {listed(out)}"
        return None

    if mode != "rich":
        return None

    if check or (not add and not remove and not update):
        if dry_run:
            return f"{wrap(f'agents_dry_inferred_rich {str(colored).lower()} 80 {listed(pref_shown)} {found_expr}')} ≡ {listed(out)}"
        return f"{wrap(f'agents_check_rich {str(colored).lower()} 80 {listed(work_shown)} {listed(root_shown)} {found_expr}')} ≡ {listed(out)}"

    has_br = b"<!-- br-agent-instructions-v" in content and b"<!-- end-br-agent-instructions -->" in content
    has_legacy = b"<!-- bv-agent-instructions-v" in content and b"<!-- end-bv-agent-instructions -->" in content
    m_ver = re.search(rb"<!-- br-agent-instructions-v(\d+) -->", content) if has_br else None
    ver = int(m_ver.group(1)) if m_ver and int(m_ver.group(1)) <= 255 else 0
    has_blurb = found and read_err is None and (has_br or has_legacy)
    needs_upgrade = found and read_err is None and (has_legacy or (has_blurb and ver < 1))
    target_shown = full if found else pref_shown

    if add:
        if needs_upgrade:
            update = True
            add = False
        elif has_blurb:
            return f"agents_add_current_rich {str(colored).lower()} ≡ {listed(out)}"
        elif dry_run:
            return f"{wrap(f'agents_add_dry_rich {str(colored).lower()} 80 {listed(target_shown)}')} ≡ {listed(out)}"
        elif not force:
            # tty stdin is /dev/null -> prints confirm prompt + Aborted.
            prompt = f"confirm_add_prompt {str(found).lower()} {listed(target_shown)}"
            aborted = listed(b"Aborted.\n")
            return f"{wrap(f'{prompt} ++ {aborted}')} ≡ {listed(out)}"
        else:
            return f"{wrap(f'agents_add_done_rich {str(colored).lower()} {listed(target_shown)}')} ≡ {listed(out)}"

    if remove:
        if not has_blurb:
            return f"agents_remove_none_rich {str(colored).lower()} ≡ {listed(out)}"
        if dry_run:
            return f"{wrap(f'agents_remove_dry_rich {str(colored).lower()} 80 {listed(target_shown)}')} ≡ {listed(out)}"
        return f"{wrap(f'agents_remove_done_rich {str(colored).lower()} {listed(target_shown)}')} ≡ {listed(out)}"

    if update:
        if not needs_upgrade:
            return f"agents_update_uptodate_rich {str(colored).lower()} ≡ {listed(out)}"
        from_ver_expr = f"(from_version_label {found_expr})"
        if dry_run:
            return f"{wrap(f'agents_update_dry_rich {str(colored).lower()} 80 {listed(target_shown)} {from_ver_expr}')} ≡ {listed(out)}"
        return f"{wrap(f'agents_update_done_rich {str(colored).lower()} {listed(target_shown)} {from_ver_expr}')} ≡ {listed(out)}"
    return None


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] != 0 or is_agreed_refusal:
        return None
    env, inside, tty, raw = _s31_parse(arguments, text)
    if name.startswith("toons_init_"):
        return _s31_init_eq(arguments, case, env, inside, tty, raw)
    if name.startswith("toons_hist_"):
        return _s31_hist_eq(arguments, case, env, inside, tty, raw)
    if name.startswith("toons_agents_"):
        return _s31_agents_eq(arguments, case, env, inside, tty, raw)
    return None
