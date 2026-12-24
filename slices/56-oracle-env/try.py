# Probe round 2: pinpoint exact br 0.7.6 behavior across all 9 variables.
import hashlib, json, struct, zlib

T = "2026-09-20T12:00:00Z"
NOW_TS = 1790000000

def iss(id, title="Alpha", **kw):
    d = {"id": id, "title": title, "status": "open", "priority": 2, "issue_type": "task",
         "created_at": T, "updated_at": T}
    d.update(kw)
    return json.dumps(d, separators=(",", ":")) + "\n"

ONE = iss("a-1")
LONG = iss("a-1", title="Long title " + "word " * 25, description=("alpha beta gamma delta epsilon " * 6).strip())

def gobj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()

def gtree(entries):
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=lambda x: x[1].encode() + (b"/" if x[0] == "40000" else b"")):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return gobj("tree", bytes(buf))

def gcommit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents] + [
        f"author T <t@e> {ts} +0000", f"committer T <t@e> {ts} +0000"
    ]
    return gobj("commit", ("\n".join(lines) + "\n\n" + msg).encode())

def gindex(entries):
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
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()

B1_S, B1_P, B1_D = gobj("blob", ONE.encode())
TB1_S, TB1_P, TB1_D = gtree([("100644", "issues.jsonl", B1_S)])
TR1_S, TR1_P, TR1_D = gtree([("40000", ".beads", TB1_S)])
C1_S, C1_P, C1_D = gcommit(TR1_S, [], NOW_TS - 3600, "Fix a-1\n")
GCFG_NOFM = "[core]\n\trepositoryformatversion = 0\n\tbare = false\n"

VCS_755 = {
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": "mode:755:" + ONE,
    B1_P: B1_D, TB1_P: TB1_D, TR1_P: TR1_D, C1_P: C1_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": C1_S + "\n",
    ".git/config": GCFG_NOFM,
    ".git/index": gindex([(".beads/issues.jsonl", 0o100644, B1_S, 0)]),
    "scfg": "[core]\n\tfilemode = false\n",
    "gcfg_true": "[core]\n\tfilemode = true\n",
    "gcfg_false": "[core]\n\tfilemode = false\n",
    "crlfcfg": "[core]\n\tautocrlf = true\n",
    "attrcfg": "[core]\n\tattributesFile = myattrs\n",
}

# 1. COLUMNS on @tty and piped
case("col_list_tty_nc_40", LONG, ["@tty", "@COLUMNS=40", "list", "--no-color"])
case("col_list_tty_nc_120", LONG, ["@tty", "@COLUMNS=120", "list", "--no-color"])
case("col_list_tty_pretty_nc_40", LONG, ["@tty", "@COLUMNS=40", "list", "--pretty", "--no-color"])
case("col_list_tty_tree_nc_40", LONG, ["@tty", "@COLUMNS=40", "list", "--tree", "--no-color"])
case("col_ready_tty_nc_40", LONG, ["@tty", "@COLUMNS=40", "ready", "--no-color"])
case("col_search_tty_nc_40", LONG, ["@tty", "@COLUMNS=40", "search", "Long", "--no-color"])
case("col_show_tty_40", LONG, ["@tty", "@COLUMNS=40", "show", "a-1"])
case("col_show_tty_120", LONG, ["@tty", "@COLUMNS=120", "show", "a-1"])
case("col_show_tty_nc_40", LONG, ["@tty", "@COLUMNS=40", "show", "a-1", "--no-color"])
case("col_list_tty_wrap_40", LONG, ["@tty", "@COLUMNS=40", "list", "--wrap"])
case("col_list_tty_wrap_120", LONG, ["@tty", "@COLUMNS=120", "list", "--wrap"])
case("col_cfg_tty_40", ONE, ["@tty", "@COLUMNS=40", "config", "list"])
case("col_cfg_tty_120", ONE, ["@tty", "@COLUMNS=120", "config", "list"])

# 2. GIT_CONFIG_* at repo root
case("gc_sys_fm", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "vcs-status"])
case("gc_sys_nosys_1", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=1", "vcs-status"])
case("gc_sys_nosys_true", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=true", "vcs-status"])
case("gc_sys_nosys_0", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=0", "vcs-status"])
case("gc_sys_nosys_false", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=false", "vcs-status"])
case("gc_sys_nosys_empty", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=", "vcs-status"])
case("gc_sys_nosys_bogus", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=bogus", "vcs-status"])
case("gc_sys_then_glob", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_GLOBAL=gcfg_true", "vcs-status"])
case("gc_glob_crlf", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=crlfcfg", "vcs-status"])
case("gc_glob_attr", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=attrcfg", "vcs-status"])
case("gc_glob_missing", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=nope", "vcs-status"])
case("gc_sys_missing", json.dumps(VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=nope", "vcs-status"])

# Subdir @in=sub with GIT_CONFIG_GLOBAL
TSUB_S, TSUB_P, TSUB_D = gtree([("40000", ".beads", TB1_S)])
TROOT_S, TROOT_P, TROOT_D = gtree([("40000", "sub", TSUB_S)])
CSUB_S, CSUB_P, CSUB_D = gcommit(TROOT_S, [], NOW_TS - 3600, "Sub\n")
VCS_SUB = {
    "sub/.beads/config.yaml": "issue_prefix: zz\n",
    "sub/.beads/issues.jsonl": "mode:755:" + ONE,
    B1_P: B1_D, TB1_P: TB1_D, TSUB_P: TSUB_D, TROOT_P: TROOT_D, CSUB_P: CSUB_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": CSUB_S + "\n",
    ".git/config": GCFG_NOFM,
    ".git/index": gindex([("sub/.beads/issues.jsonl", 0o100644, B1_S, 0)]),
    "rootcfg": "[core]\n\tfilemode = false\n",
    "sub/subcfg": "[core]\n\tfilemode = false\n",
    "sub/.beads/bcfg": "[core]\n\tfilemode = false\n",
}
case("gc_sub_rootcfg", json.dumps(VCS_SUB), ["@bundle", "@in=sub", "@GIT_CONFIG_GLOBAL=rootcfg", "vcs-status"])
case("gc_sub_subcfg", json.dumps(VCS_SUB), ["@bundle", "@in=sub", "@GIT_CONFIG_GLOBAL=subcfg", "vcs-status"])
case("gc_sub_bcfg", json.dumps(VCS_SUB), ["@bundle", "@in=sub", "@GIT_CONFIG_GLOBAL=bcfg", "vcs-status"])

# 3. TZ edge cases
case("tz_defer_text_ny", ONE, ["@TZ=America/New_York", "defer", "a-1", "--until", "tomorrow"])
case("tz_defer_date_text_ny", ONE, ["@TZ=America/New_York", "defer", "a-1", "--until", "2026-10-01"])
case("tz_dst_gap_posix", ONE, ["@TZ=EST5EDT,M3.2.0/9,M11.1.0/9", "create", "hi", "--due", "2026-03-08", "--json"])
case("tz_dst_fall_posix", ONE, ["@TZ=EST5EDT,M3.2.0/9,M11.1.0/9", "create", "hi", "--due", "2026-11-01", "--json"])
case("tz_half_hour", ONE, ["@TZ=IST-5:30", "create", "hi", "--due", "2026-10-01", "--json"])
case("tz_sec_offset", ONE, ["@TZ=FOO+03:30:15", "create", "hi", "--due", "2026-10-01", "--json"])
case("tz_empty", ONE, ["@TZ=", "create", "hi", "--due", "2026-10-01", "--json"])
case("tz_bogus", ONE, ["@TZ=Bogus/NoSuchZone", "create", "hi", "--due", "2026-10-01", "--json"])
case("tz_audit_since", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/interactions.jsonl": '{"id":"int-1","kind":"llm_call","created_at":"2026-09-21T10:00:00Z","actor":"a"}\n{"id":"int-2","kind":"llm_call","created_at":"2026-09-21T13:30:00Z","actor":"a"}\n'}), ["@bundle", "@TZ=America/New_York", "audit", "log", "--since", "2026-09-21", "--json"])

# 4. HOME & config set/delete
case("home_bd_fallback", json.dumps({".beads/issues.jsonl": ONE, "myhome/.config/bd/config.yaml": "issue_prefix: bd1\n"}), ["@bundle", "@HOME=myhome", "config", "path"])
case("home_legacy_only", json.dumps({".beads/issues.jsonl": ONE, "myhome/.beads/config.yaml": "issue_prefix: leg\n"}), ["@bundle", "@HOME=myhome", "config", "list", "--json"])
case("home_doc_cache_file", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "myhome/.cache/beads/startup": "not-a-dir"}), ["@bundle", "@HOME=myhome", "doctor"])
case("home_cfg_set_outside", json.dumps({".beads": "x", "sub/.keep": "", "myhome/.config/beads/config.yaml": "actor: old\n"}), ["@bundle", "@in=sub", "@HOME=myhome", "config", "set", "actor=new"])

# 5. XDG_CACHE_HOME & TMPDIR deterministic JSON & --no-db checks
case("xdg_doc_bad_json", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "xdg/beads/startup/startup-bad.json": "{bad"}), ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor", "--json"])
case("tmp_doc_bad_json", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "tmp/beads-startup-cache/startup-bad.json": "{bad"}), ["@bundle", "@HOME=", "@TMPDIR=tmp", "doctor", "--json"])
case("tmp_nodb_show", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE}), ["@bundle", "@TMPDIR=missing", "show", "a-1", "--no-db", "--json"])
case("tmp_nodb_create", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE}), ["@bundle", "@TMPDIR=missing", "create", "hi", "--no-db", "--json"])
case("tmp_nodb_doc", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:"}), ["@bundle", "@TMPDIR=missing", "doctor", "--no-db"])
case("tmp_withdb_list", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE}), ["@bundle", "@TMPDIR=missing", "list", "--json"])
case("tmp_ok_nodb_create", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, "tmp/.keep": ""}), ["@bundle", "@TMPDIR=tmp", "create", "hi", "--no-db", "--json"])
case("tmp_vcs_rt_missing", json.dumps(VCS_755), ["@bundle", "@TMPDIR=missing", "vcs-status", "--runtime-files"])

# 6. PATH extra checks
case("path_doc_sqlite3_db", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/beads.db": DATABASES["clean"]["beads.db"], ".beads/.write.lock": "old:"}), ["@bundle", "@PATH=", "doctor", "--json"])
case("path_dupes_symlink", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "link:../b1/br"}), ["@bundle", "@PATH=b1:b2", "doctor", "--json"])
case("path_dupes_nonexec", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "mode:644:#!/bin/sh\n"}), ["@bundle", "@PATH=b1:b2", "doctor", "--json"])
case("path_nonexec_git_vcs", json.dumps({**VCS_755, "b1/git": "mode:644:#!/bin/sh\n"}), ["@bundle", "@PATH=b1", "vcs-status"])
