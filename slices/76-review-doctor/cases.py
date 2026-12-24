# Slice 76-review-doctor (`revdoc_`): round 2 review of `doctor` on healthy trackers
# (with/without git, stale files, leftover locks, `--fix`/`--dry-run`/`--repair-indexes`),
# `init`, `vcs-status`, and `upgrade`.
import hashlib
import json
import pathlib
import sqlite3
import struct
import tempfile
import zlib

NO_WS = json.dumps({".beads": "not-a-dir", "sub/.keep": ""})
GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"
INIT_META = '{\n  "database": "beads.db",\n  "jsonl_export": "issues.jsonl"\n}'
INIT_CFG = "# Beads Project Configuration\n# issue_prefix: zz\n# default_priority: 2\n# default_type: task\n"


def _rd_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _rd_db(kind, text=None, drop_ns=True, old_lock=True, inner_gi=True, extra=None, drop_jsonl=False):
    default_text = ONE if kind in ("clean", "version_18", "version_20") and text is None else text
    files = json.loads(stored(kind, default_text))
    if drop_ns:
        files.pop(".beads/beads.db-fsqlite-ns-gate", None)
        files.pop(".beads/beads.db-fsqlite-ns-use", None)
    if inner_gi:
        files[".beads/.gitignore"] = GOOD_INNER
    if old_lock:
        files[".beads/.write.lock"] = "old:"
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if extra:
        files.update(extra)
    return json.dumps(files)


def _rd_with_sql(kind, orders, text=ONE, drop_ns=True, old_lock=True, inner_gi=True, extra=None, root=None):
    files = {}
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            if drop_ns and name in ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
                continue
            files[name] = "zhex:" + zlib.compress((p / name).read_bytes()).hex()
    if text is not None:
        files["issues.jsonl"] = text
    if inner_gi:
        files[".gitignore"] = GOOD_INNER
    if old_lock:
        files[".write.lock"] = "old:"
    if extra:
        files.update(extra)
    return bundle(root=root, **files)


# ---- Git helpers (SHA-1, SHA-256, index v2/v3/v4, commits, worktrees, bare)

def _rd_obj(kind, payload, use256=False):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha256(raw).hexdigest() if use256 else hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def _rd_tree(entries, use256=False):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _rd_obj("tree", bytes(buf), use256=use256)


def _rd_commit(tree_sha, parents, ts, msg, use256=False):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    body = ("\n".join(lines) + "\n\n" + msg).encode()
    return _rd_obj("commit", body, use256=use256)


def _rd_ofs_encode(dist):
    parts = [dist & 0x7F]
    dist >>= 7
    while dist > 0:
        dist -= 1
        parts.append((dist & 0x7F) | 0x80)
        dist >>= 7
    return bytes(reversed(parts))


def _rd_index_v2(entries, use256=False):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage, assume in entries:
        pb = path.encode()
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12) | (0x8000 if assume else 0)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += (hashlib.sha256(bytes(buf)).digest() if use256 else hashlib.sha1(bytes(buf)).digest())
    return "hex:" + bytes(buf).hex()


def _rd_index_v3(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 3, len(entries))
    for path, mode, sha, stage, skip in entries:
        pb = path.encode()
        flags = (min(len(pb), 0x0FFF)) | ((stage & 3) << 12) | (0x4000 if skip else 0)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags)
        if skip:
            entry += struct.pack(">H", 0x4000)
        entry += pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def _rd_index_v4(entries):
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
        buf += _rd_ofs_encode(strip) + suffix + b"\x00"
        prev = pb
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


_RD_CFG = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
_RD_CFG_BARE = "[core]\n\trepositoryformatversion = 0\n\tbare = true\n"
_RD_CFG_NO_FM = "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
_RD_CFG_CRLF = "[core]\n\trepositoryformatversion = 0\n\tautocrlf = true\n\tbare = false\n"
_RD_CFG_256 = "[core]\n\trepositoryformatversion = 1\n\tfilemode = true\n\tbare = false\n[extensions]\n\tobjectformat = sha256\n"


def _rd_git_repo(head_jsonl=ONE, index_entries=None, cfg=_RD_CFG, use256=False, index_ver=2,
                 unborn=False, detached=False, bare=False, extra_git=None):
    files = {
        ".git/config": _RD_CFG_BARE if bare else (_RD_CFG_256 if use256 else cfg),
        ".git/objects/info/": "mode:755:",
        ".git/refs/heads/": "mode:755:",
    }
    b_sha, b_p, b_d = _rd_obj("blob", head_jsonl.encode() if isinstance(head_jsonl, str) else head_jsonl, use256=use256)
    files[b_p] = b_d
    bt_sha, bt_p, bt_d = _rd_tree([("100644", "issues.jsonl", b_sha)], use256=use256)
    files[bt_p] = bt_d
    rt_sha, rt_p, rt_d = _rd_tree([("40000", ".beads", bt_sha)], use256=use256)
    files[rt_p] = rt_d
    c_sha, c_p, c_d = _rd_commit(rt_sha, [], 1789990000, "init\n", use256=use256)
    files[c_p] = c_d
    if unborn:
        files[".git/HEAD"] = "ref: refs/heads/main\n"
    elif detached:
        files[".git/HEAD"] = c_sha + "\n"
    else:
        files[".git/HEAD"] = "ref: refs/heads/main\n"
        files[".git/refs/heads/main"] = c_sha + "\n"
    if not bare:
        if index_entries is None:
            index_entries = [(".beads/issues.jsonl", 0o100644, b_sha, 0, False)]
        if index_ver == 4:
            files[".git/index"] = _rd_index_v4([(p, m, s, st) for p, m, s, st, _ in index_entries])
        elif index_ver == 3:
            files[".git/index"] = _rd_index_v3(index_entries)
        else:
            files[".git/index"] = _rd_index_v2(index_entries, use256=use256)
    if extra_git:
        files.update(extra_git)
    return files, b_sha


def _rd_git_worktree(main_prefix="mainrepo", wt_prefix="wt", tracked_paths=None):
    b_sha, b_p, b_d = _rd_obj("blob", ONE.encode())
    bt_sha, bt_p, bt_d = _rd_tree([("100644", "issues.jsonl", b_sha)])
    rt_sha, rt_p, rt_d = _rd_tree([("40000", ".beads", bt_sha)])
    c_sha, c_p, c_d = _rd_commit(rt_sha, [], 1789990000, "init\n")
    idx_entries = [(".beads/issues.jsonl", 0o100644, b_sha, 0, False)]
    if tracked_paths:
        for tp in tracked_paths:
            idx_entries.append((tp, 0o100644, b_sha, 0, False))
    wt_gitdir = f"{main_prefix}/.git/worktrees/wt1"
    files = {
        ".beads": "not-a-dir",
        f"{main_prefix}/.git/HEAD": "ref: refs/heads/main\n",
        f"{main_prefix}/.git/config": _RD_CFG,
        f"{main_prefix}/.git/refs/heads/main": c_sha + "\n",
        f"{main_prefix}/{b_p}": b_d,
        f"{main_prefix}/{bt_p}": bt_d,
        f"{main_prefix}/{rt_p}": rt_d,
        f"{main_prefix}/{c_p}": c_d,
        f"{wt_gitdir}/HEAD": "ref: refs/heads/wtbranch\n",
        f"{wt_gitdir}/commondir": "../..\n",
        f"{wt_gitdir}/gitdir": f"../../../{wt_prefix}/.git\n",
        f"{wt_gitdir}/index": _rd_index_v2(idx_entries),
        f"{main_prefix}/.git/refs/heads/wtbranch": c_sha + "\n",
        f"{wt_prefix}/.git": f"gitdir: ../{wt_gitdir}\n",
    }
    return files


# ---- Prebuilt healthy tracker bundles of several sizes (0, 1, 2, 8, 130 issues)

EMPTY_HEALTHY = _rd_with_sql(
    "clean",
    [
        "DELETE FROM issues",
        "DELETE FROM export_hashes",
        "DELETE FROM dirty_issues",
        "DELETE FROM labels",
        "DELETE FROM dependencies",
        "DELETE FROM comments",
        "DELETE FROM blocked_issues_cache",
        "DELETE FROM child_counters",
        "DELETE FROM metadata",
        "INSERT INTO metadata (key, value) VALUES ('blocked_cache_state', '')",
        "INSERT INTO metadata (key, value) VALUES ('needs_flush', 'false')",
        "INSERT INTO metadata (key, value) VALUES ('jsonl_content_hash', '')",
        "INSERT INTO metadata (key, value) VALUES ('jsonl_mtime', '')",
        "INSERT INTO metadata (key, value) VALUES ('jsonl_size', '')",
        "INSERT INTO metadata (key, value) VALUES ('last_export_time', '')",
        "INSERT INTO metadata (key, value) VALUES ('last_import_time', '')",
    ],
    text="",
    extra={"metadata.json": INIT_META, "config.yaml": INIT_CFG},
)
CLEAN_OK = _rd_db("clean", ONE)
SETTLED_OK = _rd_db("settled")
CLOSED_OK = _rd_db("closed")
RICH_OK = _rd_db("rich")
WIDE_OK = _rd_db("wide")


# =============================================================================
# Section 1: `doctor` on healthy trackers of several sizes, modes & subcommands
# =============================================================================
case("revdoc_size_empty_text", EMPTY_HEALTHY, ["@bundle", "doctor"])
case("revdoc_size_empty_json", EMPTY_HEALTHY, ["@bundle", "doctor", "--json"])
case("revdoc_size_empty_quick_json", EMPTY_HEALTHY, ["@bundle", "doctor", "--quick", "--json"])
case("revdoc_size_empty_triage", EMPTY_HEALTHY, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_size_clean_text", CLEAN_OK, ["@bundle", "doctor"])
case("revdoc_size_clean_json", CLEAN_OK, ["@bundle", "doctor", "--json"])
case("revdoc_size_clean_quiet", CLEAN_OK, ["@bundle", "doctor", "-q"])
case("revdoc_size_clean_quick_text", CLEAN_OK, ["@bundle", "doctor", "--quick"])
case("revdoc_size_clean_quick_json", CLEAN_OK, ["@bundle", "doctor", "--quick", "--json"])
case("revdoc_size_clean_dry_text", CLEAN_OK, ["@bundle", "doctor", "--dry-run"])
case("revdoc_size_clean_dry_json", CLEAN_OK, ["@bundle", "doctor", "--dry-run", "--json"])
case("revdoc_size_clean_triage", CLEAN_OK, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_size_settled_text", SETTLED_OK, ["@bundle", "doctor"])
case("revdoc_size_settled_json", SETTLED_OK, ["@bundle", "doctor", "--json"])
case("revdoc_size_settled_quick_json", SETTLED_OK, ["@bundle", "doctor", "--quick", "--json"])
case("revdoc_size_settled_triage", SETTLED_OK, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_size_closed_text", CLOSED_OK, ["@bundle", "doctor"])
case("revdoc_size_closed_json", CLOSED_OK, ["@bundle", "doctor", "--json"])
case("revdoc_size_closed_triage", CLOSED_OK, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_size_rich_text", RICH_OK, ["@bundle", "doctor"])
case("revdoc_size_rich_json", RICH_OK, ["@bundle", "doctor", "--json"])
case("revdoc_size_rich_quick_json", RICH_OK, ["@bundle", "doctor", "--quick", "--json"])
case("revdoc_size_rich_dry_json", RICH_OK, ["@bundle", "doctor", "--dry-run", "--json"])
case("revdoc_size_rich_triage", RICH_OK, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_size_wide_text", WIDE_OK, ["@bundle", "doctor"])
case("revdoc_size_wide_json", WIDE_OK, ["@bundle", "doctor", "--json"])
case("revdoc_size_wide_quick_json", WIDE_OK, ["@bundle", "doctor", "--quick", "--json"])
case("revdoc_size_wide_triage", WIDE_OK, ["@bundle", "doctor", "--robot-triage"])

case("revdoc_mode_env_json", CLEAN_OK, ["@bundle", "@BR_OUTPUT_FORMAT=json", "doctor"])
case("revdoc_mode_env_toon", CLEAN_OK, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "doctor"])
case("revdoc_mode_tty_rich", CLEAN_OK, ["@bundle", "@tty", "doctor"])
case("revdoc_mode_tty_nocolor", CLEAN_OK, ["@bundle", "@tty", "doctor", "--no-color"])
case("revdoc_mode_tty_unknown", CLEAN_OK, ["@bundle", "@tty", "@TERM=unknown", "doctor"])
case("revdoc_mode_nodb_json", CLEAN_OK, ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_mode_in_sub_json", _rd_db("clean", ONE, extra={"sub/.keep": ""}), ["@bundle", "@in=sub", "doctor", "--json"])
case("revdoc_mode_beads_dir_json", json.dumps({
    ".beads": "not-a-dir",
    **{f"alt/{k}": v for k, v in json.loads(CLEAN_OK).items()},
}), ["@bundle", "@BEADS_DIR=alt/.beads", "doctor", "--json"])
case("revdoc_mode_db_flag_json", CLEAN_OK, ["@bundle", "doctor", "--db", ".beads/beads.db", "--json"])

case("revdoc_sub_health_wide_text", WIDE_OK, ["@bundle", "doctor", "health"])
case("revdoc_sub_health_wide_json", WIDE_OK, ["@bundle", "doctor", "health", "--json"])
case("revdoc_sub_health_rich_json", RICH_OK, ["@bundle", "doctor", "health", "--json"])
case("revdoc_sub_ls_healthy_text", CLEAN_OK, ["@bundle", "doctor", "ls"])
case("revdoc_sub_ls_healthy_json", CLEAN_OK, ["@bundle", "doctor", "ls", "--json"])
case("revdoc_sub_ls_envdir_json", _rd_db("clean", ONE, extra={
    "runsdir/runs/20260921T120000Z__abc123/actions.jsonl": "{}\n",
    "runsdir/runs/20260921T120000Z__abc123/report.json": '{"exit_code":0}\n',
}), ["@bundle", "@BR_DOCTOR_RUNS_DIR=runsdir", "doctor", "ls", "--json"])
case("revdoc_sub_explain_list_json", CLEAN_OK, ["@bundle", "doctor", "explain", "--list", "--json"])
case("revdoc_sub_explain_healthy_json", CLEAN_OK, ["@bundle", "doctor", "explain", "write_lock", "--json"])
case("revdoc_sub_explain_stale_base_json", _rd_db("clean", ONE, extra={".beads/beads.base.jsonl": "old:" + ONE}),
     ["@bundle", "doctor", "explain", "base_jsonl", "--json"])
case("revdoc_sub_plan_settled_text", SETTLED_OK, ["@bundle", "doctor", "migrate-schema", "plan"])
case("revdoc_sub_plan_settled_json", SETTLED_OK, ["@bundle", "doctor", "migrate-schema", "plan", "--json"])


# =============================================================================
# Section 2: `doctor` with and without git, `.gitignore`, `--git-runtime-files`
# =============================================================================
_GIT_CLEAN_FILES, _GIT_CLEAN_SHA = _rd_git_repo(ONE)
_GIT_CLEAN_DB = _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": "*.log\n.doctor/\n"})

case("revdoc_git_nongit_plain", CLEAN_OK, ["@bundle", "doctor", "--json"])
case("revdoc_git_nongit_grf_json", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_clean_text", _GIT_CLEAN_DB, ["@bundle", "doctor"])
case("revdoc_git_clean_json", _GIT_CLEAN_DB, ["@bundle", "doctor", "--json"])
case("revdoc_git_clean_grf_text", _GIT_CLEAN_DB, ["@bundle", "doctor", "--git-runtime-files"])
case("revdoc_git_clean_grf_json", _GIT_CLEAN_DB, ["@bundle", "doctor", "--git-runtime-files", "--json"])

case("revdoc_git_rootgi_offend_slash_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": ".beads/\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_rootgi_offend_star_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": ".beads/*\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_rootgi_offend_inner_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": ".beads/.gitignore\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_rootgi_ro444_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": "mode:444:*.log\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_rootgi_mode000_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": "mode:000:*.log\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_rootgi_nonutf8_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".gitignore": "hex:fffe0a"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_innergi_missing_json", _rd_db("clean", ONE, inner_gi=False, extra=_GIT_CLEAN_FILES),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_innergi_partial_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".beads/.gitignore": "*.db\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_git_innergi_symlink_json", _rd_db("clean", ONE, extra={**_GIT_CLEAN_FILES, ".beads/gi_real": GOOD_INNER, ".beads/.gitignore": "link:gi_real"}),
     ["@bundle", "doctor", "--json"])

_GIT_TRACKED_IDX = [
    (".beads/issues.jsonl", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/beads.db", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/beads.db-wal", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/.write.lock", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/.br_recovery/old.bak", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/.br_history/snap.jsonl", 0o100644, _GIT_CLEAN_SHA, 0, False),
]
_GIT_TRK_V2, _ = _rd_git_repo(ONE, index_entries=_GIT_TRACKED_IDX, index_ver=2)
_GIT_TRK_V3, _ = _rd_git_repo(ONE, index_entries=_GIT_TRACKED_IDX, index_ver=3)
_GIT_TRK_V4, _ = _rd_git_repo(ONE, index_entries=_GIT_TRACKED_IDX, index_ver=4)
_GIT_256_B, _GIT_256_SHA = _rd_git_repo(ONE, use256=True)
_GIT_256_TRK, _ = _rd_git_repo(ONE, index_entries=[
    (".beads/issues.jsonl", 0o100644, _GIT_256_SHA, 0, False),
    (".beads/beads.db", 0o100644, _GIT_256_SHA, 0, False),
], use256=True)
_GIT_BARE, _ = _rd_git_repo(ONE, bare=True)
_GIT_UNBORN, _ = _rd_git_repo(ONE, index_entries=_GIT_TRACKED_IDX[:2], unborn=True)
_GIT_DETACHED, _ = _rd_git_repo(ONE, index_entries=_GIT_TRACKED_IDX[:2], detached=True)

case("revdoc_git_grf_tracked_text", _rd_db("clean", ONE, extra=_GIT_TRK_V2), ["@bundle", "doctor", "--git-runtime-files"])
case("revdoc_git_grf_tracked_json", _rd_db("clean", ONE, extra=_GIT_TRK_V2), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_index_v3_json", _rd_db("clean", ONE, extra=_GIT_TRK_V3), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_index_v4_json", _rd_db("clean", ONE, extra=_GIT_TRK_V4), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_sha256_json", _rd_db("clean", ONE, extra=_GIT_256_TRK), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_bare_json", _rd_db("clean", ONE, extra=_GIT_BARE), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_unborn_json", _rd_db("clean", ONE, extra=_GIT_UNBORN), ["@bundle", "doctor", "--git-runtime-files", "--json"])
case("revdoc_git_grf_detached_json", _rd_db("clean", ONE, extra=_GIT_DETACHED), ["@bundle", "doctor", "--git-runtime-files", "--json"])

_WT_DOCTOR = _rd_git_worktree(tracked_paths=[".beads/beads.db"])
for _k, _v in json.loads(CLEAN_OK).items():
    _WT_DOCTOR[f"wt/{_k}"] = _v
case("revdoc_git_grf_worktree_json", json.dumps(_WT_DOCTOR), ["@bundle", "@in=wt", "doctor", "--git-runtime-files", "--json"])

_GIT_CUSTOM_IDX, _ = _rd_git_repo(ONE, index_entries=[
    (".beads/issues.jsonl", 0o100644, _GIT_CLEAN_SHA, 0, False),
    (".beads/custom.db", 0o100644, _GIT_CLEAN_SHA, 0, False),
])
case("revdoc_git_grf_custom_meta_json", _rd_db("clean", ONE, extra={
    **_GIT_CUSTOM_IDX,
    ".beads/metadata.json": '{"database":"custom.db","jsonl_export":"issues.jsonl"}',
    ".beads/custom.db": DATABASES["clean"]["beads.db"],
}), ["@bundle", "doctor", "--no-db", "--git-runtime-files", "--json"])
case("revdoc_git_grf_err_triage", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "--robot-triage"])
case("revdoc_git_grf_err_repidx", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "--repair-indexes", "--dry-run"])
case("revdoc_git_grf_err_selftest", CLEAN_OK, ["@bundle", "doctor", "--git-runtime-files", "--selftest"])


# =============================================================================
# Section 3: `doctor` with old exports & stale files
# =============================================================================
case("revdoc_stale_base_fresh_json", _rd_db("clean", ONE, extra={".beads/issues.jsonl": "old:" + ONE, ".beads/beads.base.jsonl": ONE}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_base_old_text", _rd_db("clean", ONE, extra={".beads/beads.base.jsonl": "old:" + ONE}),
     ["@bundle", "doctor"])
case("revdoc_stale_base_old_json", _rd_db("clean", ONE, extra={".beads/beads.base.jsonl": "old:" + ONE}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_base_sym_json", _rd_db("clean", ONE, extra={".beads/beads.base.jsonl": "link:issues.jsonl"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_base_postflush_sync_json", SETTLED_OK, ["@bundle", "doctor", "--json"])
case("revdoc_stale_base_postflush_drift_json", _rd_db("settled", ONE + jsonl(issue("a-2"))), ["@bundle", "doctor", "--json"])

case("revdoc_stale_merge_left_json", _rd_db("clean", ONE, extra={".beads/issues.left.jsonl": ONE}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_merge_conflict_json", _rd_db("clean", ONE, extra={
    ".beads/issues.right.jsonl": "<<<<<<< ours\n" + ONE + "=======\n>>>>>>> theirs\n",
    ".beads/issues.base.jsonl": ONE,
}), ["@bundle", "doctor", "--json"])

case("revdoc_stale_tmp_fresh_json", _rd_db("clean", ONE, extra={".beads/scratch.tmp": "x"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_tmp_old_json", _rd_db("clean", ONE, extra={".beads/orphan.tmp": "old:x", ".beads/issues.jsonl.tmp.42": "old:y"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_tmp_nontmp_json", _rd_db("clean", ONE, extra={".beads/foo.tmp.abc": "old:x"}),
     ["@bundle", "doctor", "--json"])

_HIST_FEW = {f".beads/.br_history/issues.2026090{i}_000000.jsonl": ONE for i in range(1, 4)}
_HIST_MANY = {f".beads/.br_history/issues.202609{i:02d}_000000.jsonl": "" for i in range(1, 102)}
_HIST_MANY_VALID = {f".beads/.br_history/issues.20260901_00{i // 60:02d}{i % 60:02d}.jsonl": "" for i in range(101)}
case("revdoc_stale_hist_few_json", _rd_db("clean", ONE, extra=_HIST_FEW), ["@bundle", "doctor", "--json"])
case("revdoc_stale_hist_many_json", _rd_db("clean", ONE, extra=_HIST_MANY), ["@bundle", "doctor", "--json"])
case("revdoc_stale_hist_many_valid_json", _rd_db("clean", ONE, extra=_HIST_MANY_VALID), ["@bundle", "doctor", "--json"])
case("revdoc_stale_hist_file_json", _rd_db("clean", ONE, extra={".beads/.br_history": "notadir"}), ["@bundle", "doctor", "--json"])
case("revdoc_stale_hist_sym_json", _rd_db("clean", ONE, extra={".beads/other/a.jsonl": "x", ".beads/.br_history": "link:other"}),
     ["@bundle", "doctor", "--json"])

case("revdoc_stale_rec_recent_json", _rd_db("clean", ONE, extra={".beads/.br_recovery/beads.db.recent": "x"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_rec_aged_json", _rd_db("clean", ONE, extra={".beads/.br_recovery/beads.db.aged": "old:x"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_rec_foreign_json", _rd_db("clean", ONE, extra={".beads/.br_recovery/other.db.bad_1": "x"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_rec_ro_json", _rd_db("clean", ONE, extra={".beads/.br_recovery/": "mode:555:"}),
     ["@bundle", "doctor", "--json"])

_RUNS_MANY = {f".doctor/runs/20260921T0000{i:02d}Z__000000/actions.jsonl": "" for i in range(1, 52)}
case("revdoc_stale_runs_many_json", _rd_db("clean", ONE, extra=_RUNS_MANY), ["@bundle", "doctor", "--json"])
case("revdoc_stale_runs_ro_json", _rd_db("clean", ONE, extra={".doctor/": "mode:555:"}), ["@bundle", "doctor", "--json"])

case("revdoc_stale_legacy_beads_jsonl_json", _rd_db("clean", ONE, drop_jsonl=True, extra={".beads/beads.jsonl": ONE}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_jsonl_nonl_json", _rd_db("clean", ONE.rstrip("\n")), ["@bundle", "doctor", "--json"])
case("revdoc_stale_jsonl_crlf_json", _rd_db("clean", ONE.replace("\n", "\r\n")), ["@bundle", "doctor", "--json"])
case("revdoc_stale_jsonl_bom_json", _rd_db("clean", "hex:efbbbf" + ONE.encode().hex()), ["@bundle", "doctor", "--json"])
case("revdoc_stale_jsonl_ww_json", _rd_db("clean", ONE, extra={".beads/issues.jsonl": "mode:666:" + ONE}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_jsonl_dup_json", _rd_db("clean", ONE + ONE), ["@bundle", "doctor", "--json"])

case("revdoc_stale_cfg_unknown_json", _rd_db("clean", ONE, extra={".beads/config.yaml": "issue_prefix: zz\nbogus_key: 1\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_cfg_secret_644_json", _rd_db("clean", ONE, extra={".beads/config.yaml": "issue_prefix: zz\n# api_key: xyz\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_cfg_secret_600_json", _rd_db("clean", ONE, extra={".beads/config.yaml": "mode:600:issue_prefix: zz\n# api_key: xyz\n"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_meta_drift_json", _rd_db("clean", ONE, extra={".beads/metadata.json": '{"database":"beads.db","jsonl_export":"missing.jsonl"}'}),
     ["@bundle", "doctor", "--json"])
case("revdoc_stale_rust_log_debug_json", CLEAN_OK, ["@bundle", "@RUST_LOG=debug", "doctor", "--json"])
case("revdoc_stale_cargo_newer_json", _rd_db("clean", ONE, extra={"Cargo.toml": '[package]\nname = "beads_rust"\nversion = "0.8.0"\n'}),
     ["@bundle", "doctor", "--json"])


# =============================================================================
# Section 4: `doctor` with leftover lock files, `--fix`, `--dry-run`, `--repair-indexes`
# =============================================================================
case("revdoc_lock_none_nodb_json", _rd_db("clean", ONE, old_lock=False), ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_old_db_json", CLEAN_OK, ["@bundle", "doctor", "--json"])
case("revdoc_lock_old_nodb_json", CLEAN_OK, ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_future_nodb_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": ""}),
     ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_thresh_nodb_json", CLEAN_OK,
     ["@bundle", "@BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS=60", "doctor", "--no-db", "--json"])
case("revdoc_lock_wlock444_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_lock_wlock444_text", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor"])
case("revdoc_lock_wlock444_triage", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor", "--robot-triage"])
case("revdoc_lock_wlock444_nodb_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:old:"}),
     ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_wlock_sym_db_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "link:issues.jsonl"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_lock_wlock_sym_nodb_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "link:issues.jsonl"}),
     ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_wlock_dir_db_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock/x": "1"}),
     ["@bundle", "doctor", "--json"])
case("revdoc_lock_wlock_dir_nodb_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock/x": "1"}),
     ["@bundle", "doctor", "--no-db", "--json"])
case("revdoc_lock_other_locks_json", _rd_db("clean", ONE, extra={
    ".beads/.sync.lock": "",
    ".beads/daemon.lock": "",
    ".beads/.bv.lock": "",
    ".beads/.write-waiters.lock/.keep": "",
}), ["@bundle", "doctor", "--json"])
case("revdoc_lock_waiters_valid_json", _rd_db("clean", ONE, extra={
    ".beads/.sync.lock": "",
    ".beads/daemon.lock": "",
    ".beads/.bv.lock": "",
    ".beads/.write-waiters.lock/00000000000000000001-0123456789abcdef.waiter": "",
}), ["@bundle", "doctor", "--json"])
case("revdoc_lock_other_locks_health_json", _rd_db("clean", ONE, extra={
    ".beads/.sync.lock": "",
    ".beads/daemon.lock": "",
}), ["@bundle", "doctor", "health", "--json"])

# --fix (= --repair) deterministic gates & --dry-run
case("revdoc_fix_nows_text", NO_WS, ["@bundle", "@in=sub", "doctor", "--fix"])
case("revdoc_fix_nows_json", NO_WS, ["@bundle", "@in=sub", "doctor", "--fix", "--json"])
case("revdoc_fix_nows_dry_json", NO_WS, ["@bundle", "@in=sub", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_nows_quiet", NO_WS, ["@bundle", "@in=sub", "doctor", "--fix", "-q"])
case("revdoc_fix_triage_clean", CLEAN_OK, ["@bundle", "doctor", "--fix", "--robot-triage"])
case("revdoc_fix_dry_triage_clean", CLEAN_OK, ["@bundle", "doctor", "--fix", "--dry-run", "--robot-triage"])
case("revdoc_fix_triage_rich", RICH_OK, ["@bundle", "doctor", "--fix", "--robot-triage"])
case("revdoc_fix_wlock444_text", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor", "--fix"])
case("revdoc_fix_wlock444_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_wlock444_dry_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock": "mode:444:"}),
     ["@bundle", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_wlockdir_json", _rd_db("clean", ONE, old_lock=False, extra={".beads/.write.lock/x": "1"}),
     ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_dotdoc_file_text", _rd_db("clean", ONE, extra={".doctor": "not-a-dir"}), ["@bundle", "doctor", "--fix"])
case("revdoc_fix_dotdoc_file_json", _rd_db("clean", ONE, extra={".doctor": "not-a-dir"}), ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_dotdoc_file_dry_json", _rd_db("clean", ONE, extra={".doctor": "not-a-dir"}),
     ["@bundle", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_envruns_file_dry_json", _rd_db("clean", ONE, extra={"runsfile": "not-a-dir"}),
     ["@bundle", "@BR_DOCTOR_RUNS_DIR=runsfile", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_bad_cfg_json", _rd_db("clean", ONE, extra={".beads/config.yaml": "a: [\n"}),
     ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_bad_meta_json", _rd_db("clean", ONE, extra={".beads/metadata.json": "{bad"}),
     ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_v20_text", _rd_db("version_20", ONE), ["@bundle", "doctor", "--fix"])
case("revdoc_fix_v20_dry_json", _rd_db("version_20", ONE), ["@bundle", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_fp_dry_json", _rd_db("clean", ONE, extra={
    ".beads/.br_recovery/a.bin": "data",
    ".beads/.br_recovery/a.bin.fingerprint.json": json.dumps({"artifact": "a.bin", "sha256": "0" * 64}),
}), ["@bundle", "doctor", "--fix", "--dry-run", "--json"])
case("revdoc_fix_merge_live_json", _rd_db("merging"), ["@bundle", "doctor", "--fix", "--json"])
case("revdoc_fix_conflict_repidx", CLEAN_OK, ["@bundle", "doctor", "--fix", "--repair-indexes", "--dry-run"])
case("revdoc_fix_conflict_selftest", CLEAN_OK, ["@bundle", "doctor", "--fix", "--selftest"])

# --repair-indexes (dry-run & live + dbafter)
case("revdoc_repidx_dry_text", CLEAN_OK, ["@bundle", "doctor", "--repair-indexes", "--dry-run"])
case("revdoc_repidx_dry_json", CLEAN_OK, ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"])
case("revdoc_repidx_dry_quiet", CLEAN_OK, ["@bundle", "doctor", "--repair-indexes", "--dry-run", "-q"])
case("revdoc_repidx_live_text", CLEAN_OK, ["@bundle", "doctor", "--repair-indexes"])
case("revdoc_repidx_live_json", CLEAN_OK, ["@bundle", "doctor", "--repair-indexes", "--json"])
case("revdoc_repidx_nows_text", NO_WS, ["@bundle", "@in=sub", "doctor", "--repair-indexes", "--dry-run"])
case("revdoc_repidx_v20_dry_json", _rd_db("version_20", ONE), ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"])
case("revdoc_repidx_merge_live_json", _rd_db("merging"), ["@bundle", "doctor", "--repair-indexes", "--json"])
case("revdoc_repidx_merge_dry_json", _rd_db("merging"), ["@bundle", "doctor", "--repair-indexes", "--dry-run", "--json"])


# =============================================================================
# Section 5: `init` across empty folders, git repos, existing trackers, options
# =============================================================================
case("revdoc_init_empty_text", NO_WS, ["@bundle", "@in=sub", "init"])
case("revdoc_init_empty_json", NO_WS, ["@bundle", "@in=sub", "init", "--json"])
case("revdoc_init_empty_quiet", NO_WS, ["@bundle", "@in=sub", "init", "-q"])
case("revdoc_init_empty_quiet_json", NO_WS, ["@bundle", "@in=sub", "init", "-q", "--json"])
case("revdoc_init_prefix_text", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "myp"])
case("revdoc_init_prefix_json", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "My-Proj_1", "--json"])
case("revdoc_init_prefix_eq", NO_WS, ["@bundle", "@in=sub", "init", "--prefix=AbC", "--json"])
case("revdoc_init_prefix_trailing_dash", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "Foo---", "--json"])
case("revdoc_init_prefix_empty", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "", "--json"])
case("revdoc_init_prefix_punct", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "A.B:C#D", "--json"])
case("revdoc_init_prefix_long", NO_WS, ["@bundle", "@in=sub", "init", "--prefix", "a" * 70, "--json"])
case("revdoc_init_force_empty_json", NO_WS, ["@bundle", "@in=sub", "init", "--force", "--json"])
case("revdoc_init_backend_sqlite", NO_WS, ["@bundle", "@in=sub", "init", "--backend", "sqlite", "--json"])
case("revdoc_init_backend_other", NO_WS, ["@bundle", "@in=sub", "init", "--backend", "custom", "--json"])
case("revdoc_init_nodb_json", NO_WS, ["@bundle", "@in=sub", "init", "--no-db", "--json"])
case("revdoc_init_db_flag_json", NO_WS, ["@bundle", "@in=sub", "init", "--db", "custom.db", "--json"])
case("revdoc_init_fmt_json", NO_WS, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=json", "init"])
case("revdoc_init_fmt_toon", NO_WS, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init"])
case("revdoc_init_tty_rich", NO_WS, ["@bundle", "@in=sub", "@tty", "init"])
case("revdoc_init_tty_nocolor", NO_WS, ["@bundle", "@in=sub", "@tty", "init", "--no-color"])
case("revdoc_init_tty_unknown", NO_WS, ["@bundle", "@in=sub", "@tty", "@TERM=unknown", "init"])
case("revdoc_init_dir_odd", json.dumps({".beads": "x", "My_App!2/.keep": ""}), ["@bundle", "@in=My_App!2", "init", "--json"])
case("revdoc_init_dir_symbols", json.dumps({".beads": "x", "!!!/.keep": ""}), ["@bundle", "@in=!!!", "init", "--json"])

# Inside a git repository
_GIT_NO_BEADS = {
    ".beads": "not-a-dir",
    "repo/.git/HEAD": "ref: refs/heads/main\n",
    "repo/.git/config": _RD_CFG,
    "repo/.git/objects/info/": "mode:755:",
    "repo/.git/refs/heads/": "mode:755:",
    "repo/README.md": "# demo\n",
}
case("revdoc_init_git_text", json.dumps(_GIT_NO_BEADS), ["@bundle", "@in=repo", "init"])
case("revdoc_init_git_json", json.dumps(_GIT_NO_BEADS), ["@bundle", "@in=repo", "init", "--json"])
case("revdoc_init_git_quiet", json.dumps(_GIT_NO_BEADS), ["@bundle", "@in=repo", "init", "-q"])
case("revdoc_init_git_prefix_json", json.dumps(_GIT_NO_BEADS), ["@bundle", "@in=repo", "init", "--prefix", "gitp", "--json"])
case("revdoc_init_git_force_json", json.dumps(_GIT_NO_BEADS), ["@bundle", "@in=repo", "init", "--force", "--json"])
case("revdoc_init_git_rootgi_json", json.dumps({**_GIT_NO_BEADS, "repo/.gitignore": "*.log\n"}),
     ["@bundle", "@in=repo", "init", "--json"])
case("revdoc_init_git_subdir_json", json.dumps({**_GIT_NO_BEADS, "repo/packages/app/.keep": ""}),
     ["@bundle", "@in=repo/packages/app", "init", "--json"])
case("revdoc_init_git_worktree_json", json.dumps({**_rd_git_worktree(), "wt/README.md": "hi\n"}),
     ["@bundle", "@in=wt", "init", "--json"])

# Beside an existing tracker
case("revdoc_init_existing_empty_beads", json.dumps({}), ["@bundle", "init", "--json"])
case("revdoc_init_existing_files_nodb", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}),
     ["@bundle", "init", "--json"])
case("revdoc_init_existing_files_force", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}),
     ["@bundle", "init", "--force", "--json"])
case("revdoc_init_orphan_sidecars", bundle(**{"beads.db-wal": "stalewal", "beads.db-shm": "staleshm"}),
     ["@bundle", "init", "--json"])
case("revdoc_init_existing_db_refuse", CLEAN_OK, ["@bundle", "init", "--json"])
case("revdoc_init_existing_db_force", CLEAN_OK, ["@bundle", "init", "--force", "--json"])
case("revdoc_init_existing_db_force_prefix", SETTLED_OK, ["@bundle", "init", "--force", "--prefix", "newp", "--json"])
case("revdoc_init_existing_db_force_rich", RICH_OK, ["@bundle", "init", "--force", "--prefix", "rich2", "--json"])
case("revdoc_init_existing_db_force_dash", CLEAN_OK, ["@bundle", "init", "--force", "--prefix", "Dash---", "--json"])
case("revdoc_init_existing_db_force_mode600", _rd_db("clean", ONE, extra={".beads/metadata.json": "mode:600:{}\n"}),
     ["@bundle", "init", "--force", "--json"])
case("revdoc_init_force_merging", _rd_db("merging"), ["@bundle", "init", "--force", "--json"])
case("revdoc_init_force_v20", _rd_db("version_20", ONE), ["@bundle", "init", "--force", "--json"])
case("revdoc_init_force_v12", _rd_db("version_12"), ["@bundle", "init", "--force", "--json"])
case("revdoc_init_force_corrupt", bundle(**{"beads.db": "SQLite format 3\0" + "x" * 100, "issues.jsonl": ONE}),
     ["@bundle", "init", "--force", "--json"])
case("revdoc_init_parent_beads", json.dumps({"sub/.keep": ""}), ["@bundle", "@in=sub", "init", "--json"])
case("revdoc_init_beads_dir_new", json.dumps({".beads": "x", "sub/other/.keep": ""}),
     ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--json"])
case("revdoc_init_beads_dir_existing", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}),
     ["@bundle", "@BEADS_DIR=alt/.beads", "init", "--prefix", "altp", "--json"])
case("revdoc_init_symlink_beads", json.dumps({"real/.beads/.keep": "", ".beads": "link:real/.beads"}),
     ["@bundle", "init", "--json"])
case("revdoc_init_beads_is_file", json.dumps({".beads": "x"}), ["@bundle", "init", "--json"])
case("revdoc_init_bad_opt", NO_WS, ["@bundle", "@in=sub", "init", "--bogus"])
case("revdoc_init_bad_extra", NO_WS, ["@bundle", "@in=sub", "init", "extra"])
case("revdoc_init_bad_jsonl", NO_WS, ["@bundle", "@in=sub", "init", "--jsonl"])


# =============================================================================
# Section 6: `vcs-status` (plain text, `-q`, and deterministic error paths;
# `--json`/`--robot`/TOON embed monotonic `duration_ms`, and external paths hash
# the random tempdir path, so non-error JSON/external cases cannot be 3-run goldens)
# =============================================================================
_VCS_CLEAN_GIT, _VCS_B1_SHA = _rd_git_repo(ONE)
_VCS_B2_SHA, _VCS_B2_P, _VCS_B2_D = _rd_obj("blob", (ONE + jsonl(issue("a-2"))).encode())
_VCS_CLEAN_B = bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": ONE})

case("revdoc_vcs_clean_text", _VCS_CLEAN_B, ["@bundle", "vcs-status"])
case("revdoc_vcs_clean_quiet", _VCS_CLEAN_B, ["@bundle", "vcs-status", "-q"])
case("revdoc_vcs_clean_tty", _VCS_CLEAN_B, ["@bundle", "@tty", "vcs-status"])
# Left out at join-42: revdoc_vcs_timeout_min (`vcs-status --timeout-ms 25` outside a git repository). br's own answer changes from run to
# run with the host's load: its git probe ends within 25 ms or not ("probe_timed_out" or "not_git_repository"), so no golden can hold it.
# The bounds stay covered by revdoc_vcs_timeout_low_err (24, refused) and revdoc_vcs_timeout_git_1000.
case("revdoc_vcs_timeout_git_1000", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--timeout-ms", "1000"])
case("revdoc_vcs_timeout_max", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--timeout-ms", "30000"])
case("revdoc_vcs_timeout_low_err", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--timeout-ms", "24", "--json"])
case("revdoc_vcs_timeout_high_err", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--timeout-ms", "30001", "--json"])

case("revdoc_vcs_nongit_text", ONE, ["vcs-status"])
case("revdoc_vcs_nongit_quiet", ONE, ["vcs-status", "-q"])
case("revdoc_vcs_bare_text", bundle(root=_GIT_BARE, **{"issues.jsonl": ONE}), ["@bundle", "vcs-status"])
case("revdoc_vcs_unborn_text", bundle(root=_rd_git_repo(ONE, unborn=True)[0], **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_detached_text", bundle(root=_rd_git_repo(ONE, detached=True)[0], **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_modified_text", bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": ONE + jsonl(issue("a-2"))}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_staged_text", bundle(root={
    **_rd_git_repo(ONE, index_entries=[(".beads/issues.jsonl", 0o100644, _VCS_B2_SHA, 0, False)])[0],
    _VCS_B2_P: _VCS_B2_D,
}, **{"issues.jsonl": ONE + jsonl(issue("a-2"))}), ["@bundle", "vcs-status"])
case("revdoc_vcs_deleted_text", bundle(root=_VCS_CLEAN_GIT, **{"config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_untracked_text", bundle(root=_rd_git_repo(ONE, index_entries=[])[0], **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_ignored_text", bundle(root={**_rd_git_repo(ONE, index_entries=[])[0], ".gitignore": ".beads/issues.jsonl\n"},
     **{"issues.jsonl": ONE}), ["@bundle", "vcs-status"])
case("revdoc_vcs_unmerged_text", bundle(root=_rd_git_repo(ONE, index_entries=[
    (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 1, False),
    (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 2, False),
    (".beads/issues.jsonl", 0o100644, _VCS_B2_SHA, 3, False),
])[0], **{"issues.jsonl": ONE}), ["@bundle", "vcs-status"])
case("revdoc_vcs_exec_fm_true_text", bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": "mode:755:" + ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_exec_fm_false_text", bundle(root=_rd_git_repo(ONE, cfg=_RD_CFG_NO_FM)[0], **{"issues.jsonl": "mode:755:" + ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_autocrlf_text", bundle(root=_rd_git_repo(ONE, cfg=_RD_CFG_CRLF)[0], **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_gitattrs_text", bundle(root={**_VCS_CLEAN_GIT, ".gitattributes": "*.jsonl text\n"}, **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_sha256_text", bundle(root=_GIT_256_B, **{"issues.jsonl": ONE}), ["@bundle", "vcs-status"])
case("revdoc_vcs_index_v4_text", bundle(root=_rd_git_repo(ONE, index_ver=4)[0], **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status"])

_WT_VCS = _rd_git_worktree()
_WT_VCS["wt/.beads/issues.jsonl"] = ONE
case("revdoc_vcs_worktree_text", json.dumps(_WT_VCS), ["@bundle", "@in=wt", "vcs-status"])

# --jsonl & external
case("revdoc_vcs_jsonl_custom_text", bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": ONE, "alt.jsonl": ONE}),
     ["@bundle", "vcs-status", "--jsonl", ".beads/alt.jsonl"])
case("revdoc_vcs_jsonl_ext_deny", bundle(root={**_VCS_CLEAN_GIT, "ext.jsonl": ONE}, **{"issues.jsonl": ONE}),
     ["@bundle", "vcs-status", "--jsonl", "ext.jsonl", "--json"])
case("revdoc_vcs_jsonl_bad_ext", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--jsonl", ".beads/notes.txt", "--json"])
case("revdoc_vcs_jsonl_upper_ext", bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": ONE, "ALT.JSONL": ONE}),
     ["@bundle", "vcs-status", "--jsonl", ".beads/ALT.JSONL", "--json"])
case("revdoc_vcs_jsonl_symlink_err", bundle(root=_VCS_CLEAN_GIT, **{"issues.jsonl": ONE, "sym.jsonl": "link:issues.jsonl"}),
     ["@bundle", "vcs-status", "--jsonl", ".beads/sym.jsonl", "--json"])
case("revdoc_vcs_jsonl_in_git_err", _VCS_CLEAN_B,
     ["@bundle", "vcs-status", "--jsonl", ".git/bad.jsonl", "--allow-external-jsonl", "--json"])

# --runtime-files
_VCS_RT_IDX = [
    (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db-wal", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db-shm", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db-journal", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db-wal-cert", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db-fsqlite-ns-gate", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/beads.db.fsqlite-migration-state", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/.write.lock", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/.br_recovery/a.bak", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/.br_history/h.jsonl", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/.write-waiters.lock/w", 0o100644, _VCS_B1_SHA, 0, False),
    (".beads/X.LOCK", 0o100644, _VCS_B1_SHA, 0, False),
]
_VCS_RT_B = bundle(root=_rd_git_repo(ONE, index_entries=_VCS_RT_IDX)[0], **{"issues.jsonl": ONE})
case("revdoc_vcs_rt_clean_text", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_tracked_text", _VCS_RT_B, ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_tracked_quiet", _VCS_RT_B, ["@bundle", "vcs-status", "--runtime-files", "-q"])
case("revdoc_vcs_rt_nongit_text", ONE, ["vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_bare_text", bundle(root=_GIT_BARE, **{"issues.jsonl": ONE}), ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_cfg_db_text", bundle(
    root=_rd_git_repo(ONE, index_entries=[
        (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 0, False),
        (".beads/sub/custom.sqlite", 0o100644, _VCS_B1_SHA, 0, False),
    ])[0],
    **{"issues.jsonl": ONE, "config.yaml": "db: .beads/sub/custom.sqlite\n", "sub/.keep": ""},
), ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_cfg_db_valid_text", bundle(
    root=_rd_git_repo(ONE, index_entries=[
        (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 0, False),
        (".beads/sub/custom.sqlite", 0o100644, _VCS_B1_SHA, 0, False),
    ])[0],
    **{"issues.jsonl": ONE, "config.yaml": "db: sub/custom.sqlite\n", "sub/.keep": ""},
), ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_cfg_db_conflict_text", bundle(
    root=_VCS_CLEAN_GIT,
    **{"issues.jsonl": ONE, "config.yaml": "db: a.db\ndatabase: b.db\n"},
), ["@bundle", "vcs-status", "--runtime-files"])
case("revdoc_vcs_rt_flag_db_text", bundle(
    root=_rd_git_repo(ONE, index_entries=[
        (".beads/issues.jsonl", 0o100644, _VCS_B1_SHA, 0, False),
        (".beads/sub/custom.sqlite", 0o100644, _VCS_B1_SHA, 0, False),
    ])[0],
    **{"issues.jsonl": ONE, "sub/.keep": ""},
), ["@bundle", "vcs-status", "--runtime-files", "--db", ".beads/sub/custom.sqlite"])
case("revdoc_vcs_rt_conflict_jsonl", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--runtime-files", "--jsonl", ".beads/issues.jsonl"])
case("revdoc_vcs_rt_conflict_ext", _VCS_CLEAN_B, ["@bundle", "vcs-status", "--runtime-files", "--allow-external-jsonl"])

# Workspace discovery for vcs-status
case("revdoc_vcs_beads_dir_text", json.dumps({".beads": "x", "alt/.beads/issues.jsonl": ONE}),
     ["@bundle", "@BEADS_DIR=alt/.beads", "vcs-status"])
case("revdoc_vcs_beads_jsonl_text", json.dumps({".beads/issues.jsonl": ONE, ".beads/other.jsonl": ONE}),
     ["@bundle", "@BEADS_JSONL=.beads/other.jsonl", "vcs-status"])
case("revdoc_vcs_underscore_text", json.dumps({".beads": "x", "sub/_beads/issues.jsonl": ONE}),
     ["@bundle", "@in=sub", "vcs-status"])
case("revdoc_vcs_symlink_beads_text", json.dumps({"real/.beads/issues.jsonl": ONE, ".beads": "link:real/.beads"}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_redirect_text", json.dumps({"real/.beads/issues.jsonl": ONE, ".beads/redirect": "../real/.beads\n"}),
     ["@bundle", "vcs-status"])
case("revdoc_vcs_no_ws", NO_WS, ["@bundle", "@in=sub", "vcs-status", "--json"])


# =============================================================================
# Section 7: `upgrade`
# =============================================================================
case("revdoc_upg_check", ONE, ["upgrade", "--check"])
case("revdoc_upg_check_json", ONE, ["upgrade", "--check", "--json"])
case("revdoc_upg_check_quiet", ONE, ["upgrade", "--check", "-q"])
case("revdoc_upg_dry_run", ONE, ["upgrade", "--dry-run"])
case("revdoc_upg_dry_run_json", ONE, ["upgrade", "--dry-run", "--json"])
case("revdoc_upg_force", ONE, ["upgrade", "--force"])
case("revdoc_upg_version", ONE, ["upgrade", "--version", "0.7.6"])
case("revdoc_upg_bad_opt", ONE, ["upgrade", "--bogus"])
case("revdoc_upg_extra_arg", ONE, ["upgrade", "extra"])
case("revdoc_upg_jsonl_err", ONE, ["upgrade", "--check", "--jsonl"])
