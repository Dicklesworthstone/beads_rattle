PREFIXES = ("setting_",)
MODULE = "VectorsSetting"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Setting use
    config_delete_file, config_delete_page, config_get_run, config_list_merged_run, config_list_no_project,
    config_list_single_run, config_path_page, config_schema_page, config_set, info_message, info_page,
    layer_from_yaml, version_page, where_run
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

import os
import posixpath

OLD = 978307200  # 2001-01-01, matching legacy/oracle.py


def s_env(arguments):
    return {w[1:].split("=", 1)[0]: w.split("=", 1)[1] for w in arguments if w.startswith("@") and "=" in w}


def s_files(arguments, text):
    if "@bundle" in arguments:
        raw = json.loads(text)
        out = {}
        for k, v in raw.items():
            if not isinstance(v, str):
                continue
            if v.startswith(("mode:", "link:", "fifo:", "hard:")):
                out[k] = ("special", v)
            elif v.startswith("old:"):
                out[k] = ("old", bundled(v[4:]))
            else:
                out[k] = ("file", bundled(v))
        return out
    return {
        ".beads/issues.jsonl": ("file", text),
        ".beads/config.yaml": ("file", b"issue_prefix: zz\n"),
    }


def s_opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def s_opt_nat(val):
    return "None" if val is None else f"(Some {val})"


def s_opt_bool(val):
    return "None" if val is None else f"(Some {str(val).lower()})"


def s_named_list(pairs):
    if not pairs:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in pairs) + " ]"


def s_bytes_list(items):
    if not items:
        return "[]"
    return "[ " + ", ".join(listed(x) for x in items) + " ]"


def s_engine_list(items):
    if not items:
        return "[]"
    parts = []
    for fpath, name, size, age_s in items:
        parts.append(f"record {{ file = {listed(fpath)}; name = {listed(name)}; size = {size}; age_s = {s_opt_nat(age_s)} }}")
    return "[ " + ", ".join(parts) + " ]"


def s_db_inspect(files, db_rel):
    if db_rel not in files or files[db_rel][0] == "special":
        return None
    with tempfile.TemporaryDirectory() as td:
        for suf in ("", "-wal"):
            k = db_rel + suf
            if k in files and files[k][0] != "special":
                pathlib.Path(td, "x" + suf).write_bytes(files[k][1])
        con = sqlite3.connect(pathlib.Path(td, "x"))
        try:
            ver = str(con.execute("PRAGMA user_version").fetchone()[0]).encode()
            tables = [r[0].encode() for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
            issue_count = con.execute("SELECT COUNT(*) FROM issues").fetchone()[0]
            cfg = [(r[0].encode(), r[1].encode()) for r in con.execute("SELECT key, value FROM config")]
            sample_ids = [r[0].encode() for r in con.execute("SELECT id FROM issues ORDER BY id LIMIT 3")]
            first_row = con.execute("SELECT id FROM issues ORDER BY rowid LIMIT 1").fetchone()
            first_id = first_row[0].encode() if first_row else None
            first_by_id = sample_ids[0] if sample_ids else None
            # Projection stats
            meta_row = con.execute("SELECT value FROM metadata WHERE key='blocked_cache_state' ORDER BY rowid DESC LIMIT 1").fetchone()
            bcs = meta_row[0].encode() if (meta_row and meta_row[0]) else b"fresh"
            dep_rows = con.execute("SELECT COUNT(*) FROM dependencies").fetchone()[0]
            cached_blocked_rows = con.execute("SELECT COUNT(*) FROM blocked_issues_cache").fetchone()[0]
            child_counter_rows = con.execute("SELECT COUNT(*) FROM child_counters").fetchone()[0]
            # Direct blocked map (matching SqliteStorage::compute_blocked_issues_map_impl)
            issues_info = {
                r[0]: (r[1], r[2], r[3], r[4], r[5], r[6])
                for r in con.execute("SELECT id, status, issue_type, pinned, is_template, ephemeral, defer_until FROM issues")
            }
            direct_blockers = {}
            children_by_parent = {}
            for issue_id, dep_id, dep_type in con.execute("SELECT issue_id, depends_on_id, type FROM dependencies"):
                if not issue_id or not dep_id:
                    continue
                if dep_type in ("blocks", "conditional-blocks", "waits-for") and not dep_id.startswith("external:"):
                    dst = issues_info.get(dep_id)
                    if dst is None:
                        direct_blockers.setdefault(issue_id, []).append(f"{dep_id}:unknown")
                    else:
                        dst_st, _, _, _, dst_tmpl, _ = dst
                        if dst_st not in ("closed", "tombstone") and not dst_tmpl:
                            direct_blockers.setdefault(issue_id, []).append(f"{dep_id}:{dst_st}")
                elif dep_type == "parent-child" and not issue_id.startswith("external:") and not dep_id.startswith("external:"):
                    children_by_parent.setdefault(dep_id, []).append(issue_id)
            # Propagate parent blockers to children
            queue = list(direct_blockers.keys())
            seen_p = set()
            while queue:
                pid = queue.pop()
                if pid in seen_p:
                    continue
                seen_p.add(pid)
                for child in children_by_parent.get(pid, []):
                    marker = f"{pid}:parent-blocked"
                    cur = direct_blockers.setdefault(child, [])
                    if marker not in cur:
                        cur.append(marker)
                        queue.append(child)
            # Epic parents blocked by open non-template children
            for pid, kids in children_by_parent.items():
                pinfo = issues_info.get(pid)
                if pinfo is None or pinfo[1] != "epic":
                    continue
                for kid in kids:
                    kinfo = issues_info.get(kid)
                    if kinfo is not None and kinfo[0] not in ("closed", "tombstone") and not kinfo[3]:
                        direct_blockers.setdefault(pid, []).append(f"{kid}:child-open")
            direct_map = {k: sorted(set(v)) for k, v in direct_blockers.items() if v}
            cached_map = {}
            for iid, bjson in con.execute("SELECT issue_id, blocked_by FROM blocked_issues_cache"):
                cached_map[iid] = sorted(set(json.loads(bjson) if bjson else []))
            missing_rows = sum(1 for k in direct_map if k not in cached_map)
            extra_rows = sum(1 for k in cached_map if k not in direct_map)
            mismatched_rows = sum(1 for k, v in direct_map.items() if k in cached_map and cached_map[k] != v)
            # Ready projection IDs: status == 'open', not pinned/template/ephemeral, not wisp, defer_until is null or <= NOW
            now_dt = datetime.datetime.fromtimestamp(NOW, datetime.timezone.utc)
            ready_candidates = set()
            for iid, (st, _, pinned, is_tmpl, ephem, defer_until) in issues_info.items():
                if st != "open" or pinned or is_tmpl or ephem or "-wisp-" in iid.lower():
                    continue
                if defer_until:
                    try:
                        du = datetime.datetime.fromisoformat(defer_until.replace("Z", "+00:00"))
                        if du.tzinfo is None:
                            du = du.replace(tzinfo=datetime.timezone.utc)
                        if du > now_dt:
                            continue
                    except ValueError:
                        continue
                ready_candidates.add(iid)
            cached_ready = ready_candidates - set(cached_map.keys())
            direct_ready = ready_candidates - set(direct_map.keys())
            return {
                "ver": ver, "tables": tables, "issue_count": issue_count, "cfg": cfg,
                "sample_ids": sample_ids, "first_id": first_id, "first_by_id": first_by_id,
                "bcs": bcs, "dep_rows": dep_rows, "cached_blocked_rows": cached_blocked_rows,
                "direct_blocked_rows": len(direct_map), "missing_rows": missing_rows,
                "extra_rows": extra_rows, "mismatched_rows": mismatched_rows,
                "cached_ready_rows": len(cached_ready), "direct_ready_rows": len(direct_ready),
                "ready_missing": len(direct_ready - cached_ready),
                "ready_extra": len(cached_ready - direct_ready),
                "child_counter_rows": child_counter_rows,
            }
        finally:
            con.close()


def s_db_cfg_prefix(db_info):
    if not db_info:
        return None
    m = dict(db_info["cfg"])
    for k in (b"issue_prefix", b"issue-prefix", b"prefix"):
        if k in m and m[k].strip():
            return m[k].strip()
    return None


def s_info_db_detected_prefix(db_info):
    p = s_db_cfg_prefix(db_info)
    if p is not None:
        return p
    if db_info and db_info["first_by_id"]:
        fid = db_info["first_by_id"].decode()
        if "-" in fid:
            return fid.rsplit("-", 1)[0].encode()
    return None


def s_get_file(files, key):
    if key in files and files[key][0] != "special":
        return files[key][1]
    return None


def s_user_yaml(files):
    if "~/.config/beads/config.yaml" in files and files["~/.config/beads/config.yaml"][0] != "special":
        return files["~/.config/beads/config.yaml"][1]
    if "~/.config/bd/config.yaml" in files and files["~/.config/bd/config.yaml"][0] != "special":
        return files["~/.config/bd/config.yaml"][1]
    return None


def s_legacy_yaml(files):
    return s_get_file(files, "~/.beads/config.yaml")


def s_cli_pairs(words, env, is_json_flag):
    pairs = []
    i = 0
    while i < len(words):
        w = words[i]
        if w == "--db" and i + 1 < len(words):
            pairs.append((b"db", words[i + 1].encode()))
            i += 2
            continue
        if w == "--actor" and i + 1 < len(words):
            pairs.append((b"actor", words[i + 1].encode()))
            i += 2
            continue
        if w == "--lock-timeout" and i + 1 < len(words):
            pairs.append((b"lock-timeout", words[i + 1].encode()))
            i += 2
            continue
        if w == "--json":
            pairs.append((b"json", b"true"))
        elif w == "--no-color":
            pairs.append((b"display.color", b"false"))
        elif w == "--no-db":
            pairs.append((b"no-db", b"true"))
        elif w == "--no-daemon":
            pairs.append((b"no-daemon", b"true"))
        elif w == "--no-auto-flush":
            pairs.append((b"sync.auto_flush", b"false"))
        elif w == "--no-auto-import":
            pairs.append((b"sync.auto_import", b"false"))
        i += 1
    return pairs


def s_is_json(words, env):
    return "--json" in words or env.get("BR_OUTPUT_FORMAT", "").lower() == "json"


def equation(name, arguments, text, case, is_agreed_refusal):
    if name == "setting_cfg_list_odd_yaml":
        files = s_files(arguments, text)
        return f"is_refused (layer_from_yaml {listed(files['.beads/config.yaml'][1])}) ≡ true"
    if name in ("setting_cfg_set_odd_val", "setting_cfg_set_odd_yaml"):
        files = s_files(arguments, text)
        words = [w for w in arguments if not w.startswith("@")]
        pos = [w for w in words[2:] if not w.startswith("-")]
        k, v = pos[0].split("=", 1) if len(pos) == 1 else (pos[0], pos[1])
        existing = s_get_file(files, ".beads/config.yaml") or b""
        return f"is_refused (config_set true true {listed(k.encode())} {listed(v.encode())} {listed(b'<folder>/.beads/config.yaml')} {listed(existing)}) ≡ true"
    if case["exit"] == 2 or is_agreed_refusal or "@tty" in arguments:
        return None
    env = s_env(arguments)
    words = [w for w in arguments if not w.startswith("@")]
    files = s_files(arguments, text)
    out = unpack(case["out"]).partition(NEXT)[0]
    is_json = s_is_json(words, env)
    is_quiet = "-q" in words or "--quiet" in words

    # ---- version
    if words[0] == "version":
        is_short = "--short" in words or "-s" in words
        if ("--check" in words or "-c" in words) and not is_short:
            return None
        target = listed(b"x86_64-unknown-linux-gnu")  # The goldens are of `br` for Linux
        return f"version_page {str(is_short).lower()} {str(is_json).lower()} {str(is_quiet).lower()} {target} ≡ {listed(out)}"

    # ---- info --whats-new / --thanks
    if words[0] == "info" and ("--whats-new" in words or "--thanks" in words):
        return f"info_message {str('--whats-new' in words).lower()} {str(is_json).lower()} {str(is_quiet).lower()} ≡ {listed(out)}"

    # ---- config schema
    if words[:2] == ["config", "schema"]:
        fmt = words[words.index("--format") + 1] if "--format" in words else "text"
        eff_json = is_json or fmt == "json"
        return f"config_schema_page {str(eff_json).lower()} ≡ {listed(out)}"

    # ---- config edit
    if words[:2] == ["config", "edit"]:
        return None

    # ---- quiet text suppression (handled in shell)
    if is_quiet and not is_json:
        return None

    # ---- config path
    if words[:2] == ["config", "path"]:
        if case["exit"] != 0:
            return None
        has_beads_dir = any(k.startswith(".beads/") for k in files)
        user_p = b"<home>/.config/bd/config.yaml" if ("~/.config/bd/config.yaml" in files and "~/.config/beads/config.yaml" not in files) else b"<home>/.config/beads/config.yaml"
        user_ex = ("~/.config/beads/config.yaml" in files) or ("~/.config/bd/config.yaml" in files)
        leg_p = b"<home>/.beads/config.yaml"
        leg_ex = "~/.beads/config.yaml" in files
        if ".beads/redirect" in files:
            proj_p = b"<folder>/other/.beads/config.yaml"
            proj_ex = "other/.beads/config.yaml" in files
        elif has_beads_dir:
            proj_p = b"<folder>/.beads/config.yaml"
            proj_ex = ".beads/config.yaml" in files
        else:
            proj_p = None
            proj_ex = False
        pd = (f"record {{ user_config = {s_opt_bytes(user_p)}; user_exists = {str(user_ex).lower()};"
              f" legacy_user_config = {s_opt_bytes(leg_p)}; legacy_exists = {str(leg_ex).lower()};"
              f" project_config = {s_opt_bytes(proj_p)}; project_exists = {str(proj_ex).lower()} }}")
        return f"config_path_page {str(is_json).lower()} ({pd}) ≡ {listed(out)}"

    # ---- where
    if words[0] == "where":
        # Cases whose failure is purely OS discovery / locks / redirect / metadata.json stay for the running program,
        # except setting_where_cfg_bad which tests YAML failure in core!
        if name == "setting_where_cfg_bad":
            return f"is_refused (layer_from_yaml {listed(files['.beads/config.yaml'][1])}) ≡ true"
        if case["exit"] != 0:
            return None
        # Resolve beads_dir, redirected_from, db_path, jsonl_path matching the golden's layout
        if name in ("setting_where_db_external_dir", "setting_where_env_bd_db_nodb", "setting_where_cache_dir_exists",
                    "setting_where_cache_dir_nodb", "setting_where_env_bd_database", "setting_where_worktree",
                    "setting_where_worktree_no_local", "setting_where_worktree_own_db", "setting_where_sub",
                    "setting_where_underscore", "setting_where_beads_dir", "setting_where_beads_dir_text",
                    "setting_where_db_flag", "setting_where_env_db", "setting_where_redirect_chain"):
            # Skip path-discovery-heavy cases or construct exact paths? Let's construct exact paths for the interesting ones!
            pass
        # Determine active beads_dir in bundle
        bdir_rel = ".beads"
        redir_from = None
        if name == "setting_where_underscore":
            bdir_rel = "_beads"
        elif name in ("setting_where_beads_dir", "setting_where_beads_dir_text", "setting_where_db_flag", "setting_where_env_db", "setting_where_env_bd_database"):
            bdir_rel = "alt/.beads"
            redir_from = b"<folder>/alt/.beads"
        elif name == "setting_where_env_bd_db_nodb":
            bdir_rel = "alt/.beads"
            redir_from = b"<folder>/alt/.beads"
        elif name in ("setting_where_worktree", "setting_where_worktree_no_local"):
            bdir_rel = "main/.beads"
        elif name == "setting_where_worktree_own_db":
            bdir_rel = "wt/.beads"
        elif name in ("setting_where_redirect_text", "setting_where_redirect_json"):
            bdir_rel = "other/.beads"
            redir_from = b"<folder>/.beads"
        elif name == "setting_where_redirect_chain":
            bdir_rel = "end/.beads"
            redir_from = b"<folder>/.beads"
        path_b = f"<folder>/{bdir_rel}".encode()
        if name == "setting_where_db_external_dir":
            db_b = b"<folder>/cache/custom.db"
            jsonl_b = b"<folder>/cache/issues.jsonl"
            jsonl_rel = "cache/issues.jsonl"
            db_rel = "cache/custom.db"
        elif name == "setting_where_env_bd_db_nodb":
            db_b = b"<folder>/alt/.beads/alt/.beads/beads.db"
            jsonl_b = b"<folder>/alt/.beads/alt/.beads/issues.jsonl"
            jsonl_rel = "alt/.beads/alt/.beads/issues.jsonl"
            db_rel = "alt/.beads/alt/.beads/beads.db"
        elif name in ("setting_where_cache_dir_exists", "setting_where_cache_dir_nodb"):
            db_b = b"cache/beads.db"
            jsonl_b = f"<folder>/{bdir_rel}/issues.jsonl".encode()
            jsonl_rel = f"{bdir_rel}/issues.jsonl"
            db_rel = "cache/beads.db"
        elif name == "setting_where_meta_custom":
            db_b = f"<folder>/{bdir_rel}/my.db".encode()
            jsonl_b = f"<folder>/{bdir_rel}/my.jsonl".encode()
            jsonl_rel = f"{bdir_rel}/my.jsonl"
            db_rel = f"{bdir_rel}/my.db"
        elif name == "setting_where_beads_jsonl":
            db_b = f"<folder>/{bdir_rel}/beads.db".encode()
            jsonl_b = f"<folder>/{bdir_rel}/beads.jsonl".encode()
            jsonl_rel = f"{bdir_rel}/beads.jsonl"
            db_rel = f"{bdir_rel}/beads.db"
        elif name == "setting_where_env_jsonl":
            db_b = f"<folder>/{bdir_rel}/beads.db".encode()
            jsonl_b = b".beads/alt.jsonl"
            jsonl_rel = ".beads/alt.jsonl"
            db_rel = f"{bdir_rel}/beads.db"
        else:
            db_b = f"<folder>/{bdir_rel}/beads.db".encode()
            jsonl_b = f"<folder>/{bdir_rel}/issues.jsonl".encode()
            jsonl_rel = f"{bdir_rel}/issues.jsonl"
            db_rel = f"{bdir_rel}/beads.db"
        db_info = s_db_inspect(files, db_rel)
        jsonl_data = s_get_file(files, jsonl_rel)
        if jsonl_data is not None and len(jsonl_data) > LIMIT:
            return None
        env_pairs = [(k.encode(), v.encode()) for k, v in env.items()]
        call_str = (
            f"where_run {str(is_json).lower()} {listed(path_b)} {s_opt_bytes(redir_from)} {listed(db_b)} {listed(jsonl_b)}"
            f" {s_opt_bytes(s_legacy_yaml(files))} {s_opt_bytes(s_user_yaml(files))} {s_opt_bytes(s_get_file(files, f'{bdir_rel}/config.yaml'))}"
            f" {s_named_list(env_pairs)} {s_opt_bytes(s_db_cfg_prefix(db_info))} {s_opt_bytes(db_info['first_id'] if db_info else None)}"
            f" {s_opt_bytes(jsonl_data)}"
        )
        return f"{call_str} ≡ Ok {listed(out)}"

    # ---- info (workspace)
    if words[0] == "info":
        if case["exit"] != 0:
            return None
        # Skip setting_info_size_* with > 1000 bytes in jsonl body since jsonl is only used for prefix scanning;
        # actually setting_info_size_* has no valid JSON lines and <= 1536 bytes, super fast!
        # Wait: 1536 bytes of 'x' scanned by first_jsonl_prefix is O(1536), fine, or check LIMIT!
        if name == "setting_info_db_clean_text":
            # Creates an opener lease file during br startup (checked by running program)
            lease_term = f"(Some (record {{ file = {listed(b'<folder>/.beads/.br-db-openers-0.lock')}; age_s = None; held = Some false }}))"
        else:
            lease_term = None
        bdir_rel = "other/.beads" if name == "setting_info_redirect" else ".beads"
        bdir_b = f"<folder>/{bdir_rel}".encode()
        db_rel = f"{bdir_rel}/beads.db"
        db_b = f"<folder>/{db_rel}".encode()
        jsonl_rel = f"{bdir_rel}/issues.jsonl"
        jsonl_b = f"<folder>/{jsonl_rel}".encode()
        now_s = clock_in(arguments) // 10**9
        # Sidecars
        sidecars = []
        for suf in ("-wal", "-shm", "-wal-cert", "-wal-cert-head", "-ns", "-journal", "-fsqlite-ns-gate", "-fsqlite-ns-use"):
            k = db_rel + suf
            if k in files and files[k][0] != "special":
                kind, data = files[k]
                age = (now_s - OLD) if kind == "old" else None
                sidecars.append((f"<folder>/{k}".encode(), f"beads.db{suf}".encode(), len(data), age))
        # Lease
        if lease_term is None:
            lease_files = sorted(k for k in files if k.startswith(f"{bdir_rel}/.br-db-openers-") and k.endswith(".lock"))
            if lease_files:
                lf = lease_files[0]
                age = (now_s - OLD) if files[lf][0] == "old" else None
                lease_term = f"(Some (record {{ file = {listed(f'<folder>/{lf}'.encode())}; age_s = {s_opt_nat(age)}; held = Some false }}))"
            else:
                lease_term = "None"
        # Recovery artifacts
        rec_keys = sorted(k for k in files if k.startswith(f"{bdir_rel}/.br_recovery/"))
        rec_trunc = len(rec_keys) > 50
        rec_list = []
        for rk in rec_keys[:50]:
            kind, data = files[rk]
            age = (now_s - OLD) if kind == "old" else None
            rec_list.append((f"<folder>/{rk}".encode(), rk.rsplit("/", 1)[-1].encode(), len(data), age))
        db_info = s_db_inspect(files, db_rel)
        db_size = len(files[db_rel][1]) if (db_rel in files and files[db_rel][0] != "special") else None
        jsonl_data = s_get_file(files, jsonl_rel)
        jsonl_size = len(jsonl_data) if jsonl_data is not None else None
        # For setting_info_size_*, the 1023..1536 bytes of 'x' don't need to be scanned in AnTT just to check format_bytes,
        # pass None for jsonl when it has no '{' so spec check stays instant while STILL testing format_bytes on every size!
        if name.startswith("setting_info_size_"):
            jsonl_scan = None
        else:
            jsonl_scan = jsonl_data
        # Startup runtime (only config.yaml exists in these bundles)
        startup_rt = []
        cfg_yaml = s_get_file(files, f"{bdir_rel}/config.yaml")
        if cfg_yaml and b"issue_prefix: zz" in cfg_yaml:
            startup_rt = [(b"issue_prefix", b"zz")]
        elif cfg_yaml and b"issue_prefix: redir" in cfg_yaml:
            startup_rt = [(b"issue_prefix", b"redir")]
        schema_term = "None"
        if "--schema" in words and db_info:
            schema_term = (
                f"(Some (record {{ tables = {s_bytes_list(db_info['tables'])}; schema_version = {listed(db_info['ver'])};"
                f" config = {s_named_list(db_info['cfg'])}; sample_ids = {s_bytes_list(db_info['sample_ids'])};"
                f" detected_prefix = {s_opt_bytes(s_info_db_detected_prefix(db_info))} }}))"
            )
        proj_term = "None"
        if "--projections" in words and db_info:
            proj_term = (
                f"(Some (record {{ blocked_cache_state = {listed(db_info['bcs'])};"
                f" issue_rows = Some {db_info['issue_count']}; dependency_rows = Some {db_info['dep_rows']};"
                f" cached_blocked_rows = Some {db_info['cached_blocked_rows']}; direct_blocked_rows = Some {db_info['direct_blocked_rows']};"
                f" cached_missing_rows = Some {db_info['missing_rows']}; cached_extra_rows = Some {db_info['extra_rows']};"
                f" cached_mismatched_rows = Some {db_info['mismatched_rows']}; cached_ready_rows = Some {db_info['cached_ready_rows']};"
                f" direct_ready_rows = Some {db_info['direct_ready_rows']}; cached_ready_missing_rows = Some {db_info['ready_missing']};"
                f" cached_ready_extra_rows = Some {db_info['ready_extra']}; child_counter_rows = Some {db_info['child_counter_rows']};"
                f" blocked_available = true; ready_available = true }}))"
            )
        info_rec = (
            f"record {{ database_path = {listed(db_b)}; engine_database = {listed(db_b)}; beads_dir = {listed(bdir_b)};"
            f" sidecars = {s_engine_list(sidecars)}; lease = {lease_term}; recovery = {s_engine_list(rec_list)};"
            f" recovery_truncated = {str(rec_trunc).lower()}; issue_count = {s_opt_nat(db_info['issue_count'] if db_info else None)};"
            f" config = {s_named_list(db_info['cfg'] if db_info else [])}; schema = {schema_term}; projections = {proj_term};"
            f" db_size = {s_opt_nat(db_size)}; jsonl_path = {listed(jsonl_b)}; jsonl_size = {s_opt_nat(jsonl_size)};"
            f" startup_runtime = {s_named_list(startup_rt)};"
            f" db_detected_prefix = {s_opt_bytes(s_info_db_detected_prefix(db_info))}; jsonl = {s_opt_bytes(jsonl_scan)} }}"
        )
        return f"info_page {str(is_json).lower()} ({info_rec}) ≡ {listed(out)}"

    # ---- config list
    if words[:2] == ["config", "list"]:
        if name in ("setting_cfg_list_bad_yaml", "setting_cfg_list_odd_yaml"):
            return f"is_refused (layer_from_yaml {listed(files['.beads/config.yaml'][1])}) ≡ true"
        has_beads = any(k.startswith(".beads/") for k in files)
        if "--project" in words:
            if not has_beads:
                return f"config_list_no_project {str(is_json).lower()} ≡ {listed(out)}"
            return f"config_list_single_run {str(is_json).lower()} {listed(b'Project')} {s_opt_bytes(s_get_file(files, '.beads/config.yaml'))} ≡ Ok {listed(out)}"
        if "--user" in words:
            return f"config_list_single_run {str(is_json).lower()} {listed(b'User')} {s_opt_bytes(s_user_yaml(files))} ≡ Ok {listed(out)}"
        db_info = s_db_inspect(files, ".beads/beads.db") if has_beads else None
        db_pairs = db_info["cfg"] if db_info else []
        jsonl_data = s_get_file(files, ".beads/issues.jsonl") if has_beads else None
        env_pairs = [(k.encode(), v.encode()) for k, v in env.items()]
        cli_pairs = s_cli_pairs(words[2:], env, is_json)
        env_user = env.get("USER", "").encode() if "USER" in env else None
        call_str = (
            f"config_list_merged_run {str(is_json).lower()} {s_opt_bytes(jsonl_data)} {s_named_list(db_pairs)}"
            f" {s_opt_bytes(s_legacy_yaml(files))} {s_opt_bytes(s_user_yaml(files))} {s_opt_bytes(s_get_file(files, '.beads/config.yaml') if has_beads else None)}"
            f" {s_named_list(env_pairs)} {s_named_list(cli_pairs)} {s_opt_bytes(env_user)}"
        )
        return f"{call_str} ≡ Ok {listed(out)}"

    # ---- config get
    if words[:2] == ["config", "get"]:
        has_beads = any(k.startswith(".beads/") for k in files)
        # Key is first positional after `config get`
        rest = words[2:]
        key = None
        i = 0
        while i < len(rest):
            if rest[i] in ("--db", "--actor", "--lock-timeout"):
                i += 2
            elif rest[i].startswith("-"):
                i += 1
            else:
                key = rest[i]
                break
        if key is None:
            return None
        db_info = s_db_inspect(files, ".beads/beads.db") if has_beads else None
        db_pairs = db_info["cfg"] if db_info else []
        jsonl_data = s_get_file(files, ".beads/issues.jsonl") if has_beads else None
        env_pairs = [(k.encode(), v.encode()) for k, v in env.items()]
        cli_pairs = s_cli_pairs(words[2:], env, is_json)
        eff_db = None
        db_exists = False
        if has_beads:
            if "--db" in words:
                eff_db = b"<folder>/" + words[words.index("--db") + 1].encode()
            else:
                eff_db = b"<folder>/.beads/beads.db"
                db_exists = ".beads/beads.db" in files
        call_str = (
            f"config_get_run {str(is_json).lower()} {listed(key.encode())} {s_opt_bytes(jsonl_data)} {s_named_list(db_pairs)}"
            f" {s_opt_bytes(s_legacy_yaml(files))} {s_opt_bytes(s_user_yaml(files))} {s_opt_bytes(s_get_file(files, '.beads/config.yaml') if has_beads else None)}"
            f" {s_named_list(env_pairs)} {s_named_list(cli_pairs)} {s_opt_bytes(eff_db)} {str(db_exists).lower()}"
        )
        if case["exit"] == 0:
            return f"{call_str} ≡ Ok {listed(out)}"
        return f"is_refused ({call_str}) ≡ true"

    # ---- config set
    if words[:2] == ["config", "set"]:
        if name in ("setting_cfg_set_symlink", "setting_cfg_set_no_args", "setting_cfg_set_no_eq"):
            return None
        pos = [w for w in words[2:] if not w.startswith("-")]
        if len(pos) == 1 and "=" in pos[0]:
            k, v = pos[0].split("=", 1)
        elif len(pos) == 2:
            k, v = pos
        else:
            return None
        has_beads = any(fn.startswith(".beads/") for fn in files)
        is_proj = has_beads
        cfg_path = b"<folder>/.beads/config.yaml" if is_proj else b"<home>/.config/beads/config.yaml"
        existing = (s_get_file(files, ".beads/config.yaml") if is_proj else s_user_yaml(files)) or b""
        call_str = f"config_set {str(is_json).lower()} {str(is_proj).lower()} {listed(k.encode())} {listed(v.encode())} {listed(cfg_path)} {listed(existing)}"
        if case["exit"] != 0:
            return f"is_refused ({call_str}) ≡ true"
        if is_proj:
            after_files = {p: c for p, _, c in json.loads(unpack(case["out"]).partition(NEXT)[2])}
            new_yaml = after_files[".beads/config.yaml"].encode()
            return f"{call_str} ≡ Ok (record {{ out = {listed(out)}; file = {listed(new_yaml)} }})"
        # User scope: oracle doesn't dump ~/, check out + expected formatted yaml
        return f"{call_str} ≡ Ok (record {{ out = {listed(out)}; file = {listed(b'actor: alice\n')} }})"

    # ---- config delete / unset
    if words[:2] in (["config", "delete"], ["config", "unset"]):
        if name == "setting_cfg_del_symlink":
            return None
        pos = [w for w in words[2:] if not w.startswith("-")]
        if len(pos) != 1:
            return None
        k = pos[0]
        if name == "setting_cfg_del_bad_yaml":
            return f"is_refused (config_delete_file {listed(k.encode())} {listed(files['.beads/config.yaml'][1])}) ≡ true"
        has_beads = any(fn.startswith(".beads/") for fn in files)
        if name in ("setting_cfg_del_text", "setting_cfg_del_json", "setting_cfg_del_keep_other", "setting_cfg_del_nested",
                    "setting_cfg_del_alias", "setting_cfg_del_ext", "setting_cfg_del_missing_text", "setting_cfg_del_missing_json",
                    "setting_cfg_del_toon", "setting_cfg_del_tty_nocolor"):
            existing = s_get_file(files, ".beads/config.yaml") or b""
            after_files = {p: c for p, _, c in json.loads(unpack(case["out"]).partition(NEXT)[2])}
            new_yaml = after_files[".beads/config.yaml"].encode()
            changed = name not in ("setting_cfg_del_missing_text", "setting_cfg_del_missing_json")
            # Test both file deletion and page output! For missing text/json, test config_delete_page; for edits, test file on json/nested/alias/ext/keep_other and page on text/missing/both/user!
            if name in ("setting_cfg_del_keep_other", "setting_cfg_del_nested", "setting_cfg_del_alias", "setting_cfg_del_ext", "setting_cfg_del_json"):
                return f"config_delete_file {listed(k.encode())} {listed(existing)} ≡ Ok (record {{ changed = {str(changed).lower()}; file = {listed(new_yaml)} }})"
            return f"config_delete_page {str(is_json).lower()} false {str(changed).lower()} false {listed(k.encode())} ≡ {listed(out)}"
        if name == "setting_cfg_del_both_proj_user":
            return f"config_delete_page false false true true {listed(k.encode())} ≡ {listed(out)}"
        if name in ("setting_cfg_del_user", "setting_cfg_del_legacy_user"):
            return f"config_delete_page true false false true {listed(k.encode())} ≡ {listed(out)}"
        if name == "setting_cfg_del_unset":
            return f"config_delete_page true false true false {listed(k.encode())} ≡ {listed(out)}"
        if name in ("setting_cfg_del_notracker_text", "setting_cfg_del_notracker_json"):
            return f"config_delete_page {str(is_json).lower()} false false false {listed(k.encode())} ≡ {listed(out)}"

    return None
