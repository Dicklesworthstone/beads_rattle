"""Random workspaces and commands for slice 76-review-doctor (`revdoc_`, round 2)."""
import base64
import gzip
import hashlib
import json
import pathlib
import sqlite3
import struct
import tempfile
import zlib

HERE = pathlib.Path(__file__).resolve().parents[2]
DATABASES, BYTES = {}, {}
for _kind, _files in json.loads((HERE / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"
        BYTES[DATABASES[_kind][_name]] = _raw

ONE = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
TWO = (
    ONE
    + '{"id":"a-2","title":"A-2","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
)
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
NO_WS = json.dumps({".beads": "not-a-dir", "sub/.keep": ""}).encode()

_CFG = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
_CFG_BARE = "[core]\n\trepositoryformatversion = 0\n\tbare = true\n"
_CFG_NO_FM = "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
_CFG_CRLF = "[core]\n\trepositoryformatversion = 0\n\tautocrlf = true\n\tbare = false\n"
_CFG_256 = "[core]\n\trepositoryformatversion = 1\n\tfilemode = true\n\tbare = false\n[extensions]\n\tobjectformat = sha256\n"


def _obj(kind, payload, use256=False):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha256(raw).hexdigest() if use256 else hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def _tree(entries, use256=False):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _obj("tree", bytes(buf), use256=use256)


def _commit(tree_sha, parents, ts, msg, use256=False):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    body = ("\n".join(lines) + "\n\n" + msg).encode()
    return _obj("commit", body, use256=use256)


def _ofs_encode(dist):
    parts = [dist & 0x7F]
    dist >>= 7
    while dist > 0:
        dist -= 1
        parts.append((dist & 0x7F) | 0x80)
        dist >>= 7
    return bytes(reversed(parts))


def _index_v2(entries, use256=False):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage in entries:
        pb = path.encode()
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += (hashlib.sha256(bytes(buf)).digest() if use256 else hashlib.sha1(bytes(buf)).digest())
    return "hex:" + bytes(buf).hex()


def _index_v4(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 4, len(entries))
    prev = b""
    for path, mode, sha, stage in entries:
        pb = path.encode()
        common = 0
        while common < len(prev) and common < len(pb) and prev[common] == pb[common]:
            common += 1
        strip = len(prev) - common
        suffix = pb[common:]
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12)
        buf += struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0)
        buf += bytes.fromhex(sha) + struct.pack(">H", flags)
        buf += _ofs_encode(strip) + suffix + b"\x00"
        prev = pb
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def _git_repo(head_jsonl=ONE, tracked_extra=None, use256=False, index_ver=2, cfg=_CFG,
              bare=False, unborn=False, detached=False, drop_jsonl_idx=False):
    files = {
        ".git/config": _CFG_BARE if bare else (_CFG_256 if use256 else cfg),
        ".git/objects/info/": "mode:755:",
        ".git/refs/heads/": "mode:755:",
    }
    b_sha, b_p, b_d = _obj("blob", head_jsonl.encode(), use256=use256)
    files[b_p] = b_d
    bt_sha, bt_p, bt_d = _tree([("100644", "issues.jsonl", b_sha)], use256=use256)
    files[bt_p] = bt_d
    rt_sha, rt_p, rt_d = _tree([("40000", ".beads", bt_sha)], use256=use256)
    files[rt_p] = rt_d
    c_sha, c_p, c_d = _commit(rt_sha, [], 1789990000, "init\n", use256=use256)
    files[c_p] = c_d
    if unborn:
        files[".git/HEAD"] = "ref: refs/heads/main\n"
    elif detached:
        files[".git/HEAD"] = c_sha + "\n"
    else:
        files[".git/HEAD"] = "ref: refs/heads/main\n"
        files[".git/refs/heads/main"] = c_sha + "\n"
    if not bare:
        entries = [] if drop_jsonl_idx else [(".beads/issues.jsonl", 0o100644, b_sha, 0)]
        for extra_p in (tracked_extra or []):
            entries.append((extra_p, 0o100644, b_sha, 0))
        files[".git/index"] = _index_v4(entries) if (index_ver == 4 and not use256) else _index_v2(entries, use256=use256)
    return files


def _db_files(kind, text=None, old_lock=True, inner_gi=True, extra=None):
    files = {".beads/config.yaml": "issue_prefix: zz\n"}
    for name, ref in DATABASES[kind].items():
        if name in ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
            continue
        files[f".beads/{name}"] = ref
    if text is not None:
        files[".beads/issues.jsonl"] = text
    elif kind in ("clean", "version_20"):
        files[".beads/issues.jsonl"] = ONE
    if inner_gi:
        files[".beads/.gitignore"] = GOOD_INNER
    if old_lock:
        files[".beads/.write.lock"] = "old:"
    if extra:
        files.update(extra)
    return files


def _build_empty_db():
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for tbl in ("issues", "export_hashes", "dirty_issues", "labels", "dependencies",
                    "comments", "blocked_issues_cache", "child_counters", "metadata"):
            db.execute(f"DELETE FROM {tbl}")
        for k, v in (
            ("blocked_cache_state", ""), ("needs_flush", "false"),
            ("jsonl_content_hash", ""), ("jsonl_mtime", ""), ("jsonl_size", ""),
            ("last_export_time", ""), ("last_import_time", ""),
        ):
            db.execute("INSERT INTO metadata (key, value) VALUES (?, ?)", (k, v))
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        files[".beads/beads.db"] = "zhex:" + zlib.compress((p / "beads.db").read_bytes()).hex()
    files[".beads/issues.jsonl"] = ""
    files[".beads/metadata.json"] = '{\n  "database": "beads.db",\n  "jsonl_export": "issues.jsonl"\n}'
    files[".beads/config.yaml"] = "# Beads Project Configuration\n# issue_prefix: zz\n"
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    return files


_EMPTY_DB_FILES = _build_empty_db()


def _doctor_healthy_case(rng):
    size = rng.choice(["empty", "clean", "settled", "closed", "rich", "wide"])
    files = dict(_EMPTY_DB_FILES) if size == "empty" else _db_files(size)
    extra_args = []
    # Optionally add git repo + root .gitignore + stale files + lock edge cases
    flavor = rng.choice([
        "plain", "plain", "git_clean", "git_tracked", "git_v4", "git_sha256", "git_bare",
        "rootgi_offend", "rootgi_000", "rootgi_bin", "innergi_missing", "innergi_partial",
        "stale_base", "stale_tmp", "stale_hist_few", "stale_hist_file", "stale_hist_sym",
        "stale_rec", "stale_meta_drift", "jsonl_nonl", "jsonl_crlf", "cfg_unknown",
        "lock_444", "lock_sym", "lock_dir", "lock_waiters_bad", "lock_waiters_ok",
        "beads_dir_env", "sub_dir",
    ])
    if flavor == "git_clean":
        files.update(_git_repo(ONE))
        files[".gitignore"] = "*.log\n.doctor/\n"
    elif flavor == "git_tracked":
        tracked = rng.sample([".beads/beads.db", ".beads/beads.db-wal", ".beads/.write.lock", ".beads/.br_history/x.jsonl"], rng.randint(1, 3))
        files.update(_git_repo(ONE, tracked_extra=tracked))
    elif flavor == "git_v4":
        files.update(_git_repo(ONE, tracked_extra=[".beads/beads.db"], index_ver=4))
    elif flavor == "git_sha256":
        files.update(_git_repo(ONE, tracked_extra=[".beads/beads.db"], use256=True))
    elif flavor == "git_bare":
        files.update(_git_repo(ONE, bare=True))
    elif flavor == "rootgi_offend":
        files[".gitignore"] = rng.choice([".beads/\n", ".beads/*\n", ".beads/.gitignore\n"])
    elif flavor == "rootgi_000":
        files[".gitignore"] = "mode:000:*.log\n"
    elif flavor == "rootgi_bin":
        files[".gitignore"] = "hex:fffe0a"
    elif flavor == "innergi_missing":
        files.pop(".beads/.gitignore", None)
    elif flavor == "innergi_partial":
        files[".beads/.gitignore"] = "*.db\n"
    elif flavor == "stale_base":
        files[".beads/beads.base.jsonl"] = "old:" + ONE
    elif flavor == "stale_tmp":
        files[".beads/orphan.tmp"] = "old:x"
    elif flavor == "stale_hist_few":
        files[".beads/.br_history/issues.20260901_000000.jsonl"] = ONE
    elif flavor == "stale_hist_file":
        files[".beads/.br_history"] = "notadir"
    elif flavor == "stale_hist_sym":
        files[".beads/other/a.jsonl"] = "x"
        files[".beads/.br_history"] = "link:other"
    elif flavor == "stale_rec":
        files[".beads/.br_recovery/beads.db.aged"] = "old:x"
    elif flavor == "stale_meta_drift":
        files[".beads/metadata.json"] = '{"database":"beads.db","jsonl_export":"missing.jsonl"}'
    elif flavor == "jsonl_nonl" and size == "clean":
        files[".beads/issues.jsonl"] = ONE.rstrip("\n")
    elif flavor == "jsonl_crlf" and size == "clean":
        files[".beads/issues.jsonl"] = ONE.replace("\n", "\r\n")
    elif flavor == "cfg_unknown":
        files[".beads/config.yaml"] = "issue_prefix: zz\nbogus_key: 1\n"
    elif flavor == "lock_444":
        files[".beads/.write.lock"] = "mode:444:"
    elif flavor == "lock_sym":
        files[".beads/.write.lock"] = "link:issues.jsonl"
    elif flavor == "lock_dir":
        files.pop(".beads/.write.lock", None)
        files[".beads/.write.lock/x"] = "1"
    elif flavor == "lock_waiters_bad":
        files[".beads/.write-waiters.lock/.keep"] = ""
    elif flavor == "lock_waiters_ok":
        files[".beads/.write-waiters.lock/00000000000000000001-0123456789abcdef.waiter"] = ""
    elif flavor == "beads_dir_env":
        files = {".beads": "not-a-dir", **{f"alt/{k}": v for k, v in files.items()}}
        extra_args.append("@BEADS_DIR=alt/.beads")
    elif flavor == "sub_dir":
        files["sub/.keep"] = ""
        extra_args.append("@in=sub")

    sub = rng.choice(["flat", "flat", "flat", "flat", "health", "ls", "explain", "plan"])
    if sub == "health" and flavor not in ("lock_444", "lock_sym", "lock_dir", "lock_waiters_bad"):
        # Plain text only: `doctor health --json` includes wall-clock `elapsed_ms`.
        return ["@bundle", *extra_args, "doctor", "health"], json.dumps(files).encode()
    if sub == "ls" and flavor not in ("lock_444", "lock_sym", "lock_dir", "lock_waiters_bad"):
        fmt = rng.choice([[], ["--json"]])
        return ["@bundle", *extra_args, "doctor", "ls", *fmt], json.dumps(files).encode()
    if sub == "explain" and flavor not in ("lock_444", "lock_sym", "lock_dir", "lock_waiters_bad", "beads_dir_env"):
        tgt = rng.choice(["--list", "write_lock", "base_jsonl"])
        return ["@bundle", *extra_args, "doctor", "explain", tgt, "--json"], json.dumps(files).encode()
    if sub == "plan" and size in ("clean", "settled", "rich") and flavor in ("plain", "git_clean"):
        fmt = rng.choice([[], ["--json"]])
        return ["@bundle", *extra_args, "doctor", "migrate-schema", "plan", *fmt], json.dumps(files).encode()

    mode = rng.choice(["text", "json", "quiet", "quick_json", "dry_json", "triage", "nodb_json", "grf_json"])
    if mode == "text":
        cmd = ["doctor"]
    elif mode == "json":
        cmd = ["doctor", "--json"]
    elif mode == "quiet":
        cmd = ["doctor", "-q"]
    elif mode == "quick_json":
        cmd = ["doctor", "--quick", "--json"]
    elif mode == "dry_json":
        cmd = ["doctor", "--dry-run", "--json"]
    elif mode == "triage":
        cmd = ["doctor", "--robot-triage"]
    elif mode == "nodb_json":
        cmd = ["doctor", "--no-db", "--json"]
    else:
        cmd = ["doctor", "--git-runtime-files", "--json"]
    if rng.random() < 0.1 and mode == "json":
        extra_args.append("@RUST_LOG=debug")
    return ["@bundle", *extra_args, *cmd], json.dumps(files).encode()


def _doctor_fix_and_repidx_case(rng):
    which = rng.choice([
        "fix_nows", "fix_triage", "fix_wlock444", "fix_wlockdir", "fix_dotdoc",
        "fix_v20", "fix_fp", "fix_merge", "fix_conflict",
        "repidx_dry", "repidx_live", "repidx_nows", "repidx_v20", "repidx_merge_live", "repidx_merge_dry",
        "repidx_wlock444",
    ])
    fmt = rng.choice([[], ["--json"], ["-q"]])
    dry = ["--dry-run"] if rng.random() < 0.5 else []
    if which == "fix_nows":
        return ["@bundle", "@in=sub", "doctor", "--fix", *dry, *fmt], NO_WS
    if which == "fix_triage":
        files = _db_files(rng.choice(["clean", "settled", "rich"]))
        return ["@bundle", "doctor", "--fix", *dry, "--robot-triage"], json.dumps(files).encode()
    if which == "fix_wlock444":
        files = _db_files("clean", old_lock=False, extra={".beads/.write.lock": "mode:444:"})
        return ["@bundle", "doctor", "--fix", *dry, *rng.choice([[], ["--json"]])], json.dumps(files).encode()
    if which == "fix_wlockdir":
        files = _db_files("clean", old_lock=False, extra={".beads/.write.lock/x": "1"})
        return ["@bundle", "doctor", "--fix", *dry, "--json"], json.dumps(files).encode()
    if which == "fix_dotdoc":
        files = _db_files("clean", extra={".doctor": "not-a-dir"})
        return ["@bundle", "doctor", "--fix", *dry, *rng.choice([[], ["--json"]])], json.dumps(files).encode()
    if which == "fix_v20":
        files = _db_files("version_20")
        return ["@bundle", "doctor", "--fix", *dry, *rng.choice([[], ["--json"]])], json.dumps(files).encode()
    if which == "fix_fp":
        files = _db_files("clean", extra={
            ".beads/.br_recovery/a.bin": "data",
            ".beads/.br_recovery/a.bin.fingerprint.json": json.dumps({"artifact": "a.bin", "sha256": "0" * 64}),
        })
        return ["@bundle", "doctor", "--fix", *dry, "--json"], json.dumps(files).encode()
    if which == "fix_merge":
        files = _db_files("merging")
        return ["@bundle", "doctor", "--fix", "--json"], json.dumps(files).encode()
    if which == "fix_conflict":
        files = _db_files("clean")
        other = rng.choice(["--repair-indexes", "--selftest"])
        return ["@bundle", "doctor", "--fix", other], json.dumps(files).encode()
    if which == "repidx_dry":
        files = _db_files(rng.choice(["clean", "settled"]))
        return ["@bundle", "doctor", "--repair-indexes", "--dry-run", *fmt], json.dumps(files).encode()
    if which == "repidx_live":
        files = _db_files("clean")
        return ["@bundle", "doctor", "--repair-indexes", *fmt], json.dumps(files).encode()
    if which == "repidx_nows":
        return ["@bundle", "@in=sub", "doctor", "--repair-indexes", "--dry-run", *fmt], NO_WS
    if which == "repidx_v20":
        files = _db_files("version_20")
        return ["@bundle", "doctor", "--repair-indexes", *dry, "--json"], json.dumps(files).encode()
    if which == "repidx_merge_live":
        files = _db_files("merging")
        return ["@bundle", "doctor", "--repair-indexes", "--json"], json.dumps(files).encode()
    if which == "repidx_merge_dry":
        files = _db_files("merging")
        return ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"], json.dumps(files).encode()
    files = _db_files("clean", old_lock=False, extra={".beads/.write.lock": "mode:444:"})
    return ["@bundle", "doctor", "--repair-indexes", "--dry-run", *rng.choice([[], ["--json"]])], json.dumps(files).encode()


def _init_case(rng):
    place = rng.choice([
        "empty", "empty_git", "git_subdir", "existing_empty_beads", "existing_files_nodb",
        "orphan_sidecars", "existing_clean", "existing_settled", "existing_merging",
        "existing_v20", "existing_v12", "existing_corrupt", "beads_dir_env", "symlink_beads", "beads_file",
    ])
    prefix_opt = rng.choice([
        [], ["--prefix", "myp"], ["--prefix", "My-Proj_1"], ["--prefix", "Foo---"],
        ["--prefix", ""], ["--prefix", "A.B:C#D"], ["--prefix", "a" * 70],
    ])
    force = ["--force"] if rng.random() < 0.5 else []
    fmt = rng.choice([[], ["--json"], ["-q"], ["-q", "--json"]])
    extra_opt = rng.choice([[], [], ["--backend", "sqlite"], ["--no-db"], ["--db", "custom.db"]])
    env_tok = []
    if fmt == [] and rng.random() < 0.15:
        env_tok = [rng.choice(["@BR_OUTPUT_FORMAT=json", "@BR_OUTPUT_FORMAT=toon"])]

    if place == "empty":
        dname = rng.choice(["sub", "My_App!2", "!!!"])
        files = {".beads": "not-a-dir", f"{dname}/.keep": ""}
        return ["@bundle", f"@in={dname}", *env_tok, "init", *prefix_opt, *force, *extra_opt, *fmt], json.dumps(files).encode()
    if place == "empty_git":
        files = {".beads": "not-a-dir", "repo/.git/HEAD": "ref: refs/heads/main\n", "repo/.git/config": _CFG, "repo/README.md": "hi\n"}
        return ["@bundle", "@in=repo", *env_tok, "init", *prefix_opt, *force, *fmt], json.dumps(files).encode()
    if place == "git_subdir":
        files = {".beads": "not-a-dir", "repo/.git/HEAD": "ref: refs/heads/main\n", "repo/.git/config": _CFG, "repo/pkg/app/.keep": ""}
        return ["@bundle", "@in=repo/pkg/app", "init", *prefix_opt, *fmt], json.dumps(files).encode()
    if place == "existing_empty_beads":
        return ["@bundle", "init", *prefix_opt, *force, *fmt], json.dumps({}).encode()
    if place == "existing_files_nodb":
        files = {".beads/issues.jsonl": ONE, ".beads/metadata.json": "{}\n", ".beads/.gitignore": "# mine\n"}
        return ["@bundle", "init", *prefix_opt, *force, *fmt], json.dumps(files).encode()
    if place == "orphan_sidecars":
        files = {".beads/beads.db-wal": "stalewal", ".beads/beads.db-shm": "staleshm"}
        return ["@bundle", "init", *prefix_opt, *fmt], json.dumps(files).encode()
    if place == "existing_clean":
        return ["@bundle", "init", *prefix_opt, *force, *fmt], json.dumps(_db_files("clean")).encode()
    if place == "existing_settled":
        return ["@bundle", "init", *prefix_opt, *force, *fmt], json.dumps(_db_files("settled")).encode()
    if place == "existing_merging":
        return ["@bundle", "init", "--force", *prefix_opt, "--json"], json.dumps(_db_files("merging")).encode()
    if place == "existing_v20":
        return ["@bundle", "init", "--force", *prefix_opt, "--json"], json.dumps(_db_files("version_20")).encode()
    if place == "existing_v12":
        return ["@bundle", "init", "--force", *prefix_opt, "--json"], json.dumps(_db_files("version_12")).encode()
    if place == "existing_corrupt":
        files = {".beads/beads.db": "SQLite format 3\0" + "x" * 100, ".beads/issues.jsonl": ONE}
        return ["@bundle", "init", "--force", "--json"], json.dumps(files).encode()
    if place == "beads_dir_env":
        files = {".beads": "x", "alt/.beads/issues.jsonl": ONE}
        return ["@bundle", "@BEADS_DIR=alt/.beads", "init", *prefix_opt, *fmt], json.dumps(files).encode()
    if place == "symlink_beads":
        files = {"real/.beads/.keep": "", ".beads": "link:real/.beads"}
        return ["@bundle", "init", *prefix_opt, *fmt], json.dumps(files).encode()
    files = {".beads": "x"}
    return ["@bundle", "init", *fmt], json.dumps(files).encode()


def _vcs_case(rng):
    # Plain text / -q for non-error paths (JSON embeds wall-clock duration_ms); error paths may use --json.
    kind = rng.choice([
        "clean", "modified", "deleted", "untracked", "ignored", "exec_fm", "exec_nofm",
        "autocrlf", "gitattrs", "sha256", "index_v4", "bare", "unborn", "detached", "nongit",
        "rt_clean", "rt_tracked", "rt_bare", "rt_nongit", "rt_cfg_db_bad", "rt_cfg_db_ok", "rt_flag_db",
        "beads_dir", "beads_jsonl", "underscore", "symlink", "redirect",
        "err_timeout", "err_ext", "err_bad_ext", "err_symlink", "err_in_git", "err_nows", "err_rt_conflict",
    ])
    q = ["-q"] if rng.random() < 0.25 else []
    if kind == "clean":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "modified":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": TWO}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "deleted":
        files = {**_git_repo(ONE), ".beads/config.yaml": "issue_prefix: zz\n"}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "untracked":
        files = {**_git_repo(ONE, drop_jsonl_idx=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "ignored":
        files = {**_git_repo(ONE, drop_jsonl_idx=True), ".gitignore": ".beads/issues.jsonl\n", ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "exec_fm":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": "mode:755:" + ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "exec_nofm":
        files = {**_git_repo(ONE, cfg=_CFG_NO_FM), ".beads/issues.jsonl": "mode:755:" + ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "autocrlf":
        files = {**_git_repo(ONE, cfg=_CFG_CRLF), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "gitattrs":
        files = {**_git_repo(ONE), ".gitattributes": "*.jsonl text\n", ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "sha256":
        files = {**_git_repo(ONE, use256=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "index_v4":
        files = {**_git_repo(ONE, index_ver=4), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "bare":
        files = {**_git_repo(ONE, bare=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "unborn":
        files = {**_git_repo(ONE, unborn=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "detached":
        files = {**_git_repo(ONE, detached=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "nongit":
        return ["vcs-status", "--timeout-ms", rng.choice(["25", "2000", "30000"]), *q], ONE.encode()
    if kind == "rt_clean":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", "--runtime-files", *q], json.dumps(files).encode()
    if kind == "rt_tracked":
        tracked = rng.sample([".beads/beads.db", ".beads/beads.db-wal", ".beads/.write.lock", ".beads/.br_recovery/a.bak", ".beads/X.LOCK"], rng.randint(1, 4))
        files = {**_git_repo(ONE, tracked_extra=tracked), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", "--runtime-files", *q], json.dumps(files).encode()
    if kind == "rt_bare":
        files = {**_git_repo(ONE, bare=True), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", "--runtime-files", *q], json.dumps(files).encode()
    if kind == "rt_nongit":
        return ["vcs-status", "--runtime-files", *q], ONE.encode()
    if kind == "rt_cfg_db_bad":
        files = {**_git_repo(ONE, tracked_extra=[".beads/sub/custom.sqlite"]), ".beads/issues.jsonl": ONE, ".beads/config.yaml": "db: .beads/sub/custom.sqlite\n", ".beads/sub/.keep": ""}
        return ["@bundle", "vcs-status", "--runtime-files"], json.dumps(files).encode()
    if kind == "rt_cfg_db_ok":
        files = {**_git_repo(ONE, tracked_extra=[".beads/sub/custom.sqlite"]), ".beads/issues.jsonl": ONE, ".beads/config.yaml": "db: sub/custom.sqlite\n", ".beads/sub/.keep": ""}
        return ["@bundle", "vcs-status", "--runtime-files"], json.dumps(files).encode()
    if kind == "rt_flag_db":
        files = {**_git_repo(ONE, tracked_extra=[".beads/sub/custom.sqlite"]), ".beads/issues.jsonl": ONE, ".beads/sub/.keep": ""}
        return ["@bundle", "vcs-status", "--runtime-files", "--db", ".beads/sub/custom.sqlite"], json.dumps(files).encode()
    if kind == "beads_dir":
        files = {".beads": "x", "alt/.beads/issues.jsonl": ONE}
        return ["@bundle", "@BEADS_DIR=alt/.beads", "vcs-status", *q], json.dumps(files).encode()
    if kind == "beads_jsonl":
        files = {".beads/issues.jsonl": ONE, ".beads/other.jsonl": ONE}
        return ["@bundle", "@BEADS_JSONL=.beads/other.jsonl", "vcs-status", *q], json.dumps(files).encode()
    if kind == "underscore":
        files = {".beads": "x", "sub/_beads/issues.jsonl": ONE}
        return ["@bundle", "@in=sub", "vcs-status", *q], json.dumps(files).encode()
    if kind == "symlink":
        files = {"real/.beads/issues.jsonl": ONE, ".beads": "link:real/.beads"}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "redirect":
        files = {"real/.beads/issues.jsonl": ONE, ".beads/redirect": "../real/.beads\n"}
        return ["@bundle", "vcs-status", *q], json.dumps(files).encode()
    if kind == "err_timeout":
        return ["vcs-status", "--timeout-ms", rng.choice(["24", "30001"]), "--json"], ONE.encode()
    if kind == "err_ext":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE, "ext.jsonl": ONE}
        return ["@bundle", "vcs-status", "--jsonl", "ext.jsonl", "--json"], json.dumps(files).encode()
    if kind == "err_bad_ext":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", "--jsonl", rng.choice([".beads/a.txt", ".beads/A.JSONL"]), "--json"], json.dumps(files).encode()
    if kind == "err_symlink":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE, ".beads/sym.jsonl": "link:issues.jsonl"}
        return ["@bundle", "vcs-status", "--jsonl", ".beads/sym.jsonl", "--json"], json.dumps(files).encode()
    if kind == "err_in_git":
        files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE}
        return ["@bundle", "vcs-status", "--jsonl", ".git/bad.jsonl", "--allow-external-jsonl", "--json"], json.dumps(files).encode()
    if kind == "err_nows":
        return ["@bundle", "@in=sub", "vcs-status", "--json"], NO_WS
    files = {**_git_repo(ONE), ".beads/issues.jsonl": ONE}
    flag = rng.choice([["--jsonl", ".beads/issues.jsonl"], ["--allow-external-jsonl"]])
    return ["@bundle", "vcs-status", "--runtime-files", *flag], json.dumps(files).encode()


def _upgrade_case(rng):
    cmd = rng.choice([
        ["upgrade", "--check"],
        ["upgrade", "--check", "--json"],
        ["upgrade", "--check", "-q"],
        ["upgrade", "--dry-run"],
        ["upgrade", "--dry-run", "--json"],
        ["upgrade", "--force"],
        ["upgrade", "--version", "0.7.6"],
        ["upgrade", "--bogus"],
        ["upgrade", "extra"],
        ["upgrade", "--check", "--jsonl"],
    ])
    return cmd, ONE.encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.35:
        return _doctor_healthy_case(rng)
    if r < 0.55:
        return _doctor_fix_and_repidx_case(rng)
    if r < 0.78:
        return _init_case(rng)
    if r < 0.94:
        return _vcs_case(rng)
    return _upgrade_case(rng)
