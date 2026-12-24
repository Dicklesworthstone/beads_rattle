# S77: Slice 56-oracle-env — coverage of the 9 environment variables previously blocked by legacy/oracle.py:
# TZ, COLUMNS, XDG_CACHE_HOME, HOME, PATH, TMPDIR, GIT_CONFIG_SYSTEM, GIT_CONFIG_GLOBAL, GIT_CONFIG_NOSYSTEM.

import hashlib as _oenv_hashlib
import struct as _oenv_struct
import zlib as _oenv_zlib

_OENV_T = "2026-09-20T12:00:00Z"
_OENV_NOW = 1790000000
_OENV_CLEAN_DB = DATABASES["clean"]["beads.db"]


def _oenv_iss(iid, title="Alpha", **kw):
    d = {
        "id": iid,
        "title": title,
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "created_at": _OENV_T,
        "updated_at": _OENV_T,
    }
    d.update(kw)
    return json.dumps(d, separators=(",", ":")) + "\n"


_OENV_ONE = _oenv_iss("a-1")
_OENV_LONG = _oenv_iss(
    "a-1",
    title="Long title " + "word " * 25,
    description=("alpha beta gamma delta epsilon " * 6).strip(),
)
_OENV_TREE = (
    _oenv_iss("a-1", title="Parent issue with a very long title " + "word " * 12)
    + _oenv_iss("a-1.1", title="Child issue with a very long title " + "word " * 12)
    + _oenv_iss("a-1.2", title="Second child issue with a very long title " + "word " * 12)
)
_OENV_CLOSED = (
    _oenv_iss("a-1", title="Closed one", status="closed", closed_at="2026-09-21T10:00:00Z")
    + _oenv_iss("a-2", title="Closed two", status="closed", closed_at="2026-09-21T13:30:00Z")
)
_OENV_SW_POLICY = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 1\n"
    "    exemptions:\n"
    "      providers:\n"
    "        - operator\n"
)


def _oenv_gobj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = _oenv_hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _oenv_zlib.compress(raw).hex()


def _oenv_gtree(entries):
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=lambda x: x[1].encode() + (b"/" if x[0] == "40000" else b"")):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _oenv_gobj("tree", bytes(buf))


def _oenv_gcommit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents] + [
        f"author T <t@e> {ts} +0000",
        f"committer T <t@e> {ts} +0000",
    ]
    return _oenv_gobj("commit", ("\n".join(lines) + "\n\n" + msg).encode())


def _oenv_gindex(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + _oenv_struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage in entries:
        pb = path.encode()
        flags = min(len(pb), 0x0FFF) | ((stage & 3) << 12)
        entry = bytearray(_oenv_struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + _oenv_struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += _oenv_hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


_OENV_B1_S, _OENV_B1_P, _OENV_B1_D = _oenv_gobj("blob", _OENV_ONE.encode())
_OENV_TB1_S, _OENV_TB1_P, _OENV_TB1_D = _oenv_gtree([("100644", "issues.jsonl", _OENV_B1_S)])
_OENV_TR1_S, _OENV_TR1_P, _OENV_TR1_D = _oenv_gtree([("40000", ".beads", _OENV_TB1_S)])
_OENV_C1_S, _OENV_C1_P, _OENV_C1_D = _oenv_gcommit(_OENV_TR1_S, [], _OENV_NOW - 3600, "Fix a-1\n")
_OENV_GCFG = "[core]\n\trepositoryformatversion = 0\n\tbare = false\n"

_OENV_VCS_BASE = {
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _OENV_ONE,
    _OENV_B1_P: _OENV_B1_D,
    _OENV_TB1_P: _OENV_TB1_D,
    _OENV_TR1_P: _OENV_TR1_D,
    _OENV_C1_P: _OENV_C1_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _OENV_C1_S + "\n",
    ".git/refs/tags/v1": _OENV_C1_S + "\n",
    ".git/config": _OENV_GCFG,
    ".git/index": _oenv_gindex([(".beads/issues.jsonl", 0o100644, _OENV_B1_S, 0)]),
}

_OENV_VCS_755 = {
    **_OENV_VCS_BASE,
    ".beads/issues.jsonl": "mode:755:" + _OENV_ONE,
    "scfg": "[core]\n\tfilemode = false\n",
    "gcfg_true": "[core]\n\tfilemode = true\n",
    "gcfg_false": "[core]\n\tfilemode = false\n",
    "crlfcfg": "[core]\n\tautocrlf = true\n",
    "attrcfg": "[core]\n\tattributesFile = myattrs\n",
}

_OENV_TSUB_S, _OENV_TSUB_P, _OENV_TSUB_D = _oenv_gtree([("40000", ".beads", _OENV_TB1_S)])
_OENV_TROOT_S, _OENV_TROOT_P, _OENV_TROOT_D = _oenv_gtree([("40000", "sub", _OENV_TSUB_S)])
_OENV_CSUB_S, _OENV_CSUB_P, _OENV_CSUB_D = _oenv_gcommit(_OENV_TROOT_S, [], _OENV_NOW - 3600, "Sub\n")
_OENV_VCS_SUB = {
    "sub/.beads/config.yaml": "issue_prefix: zz\n",
    "sub/.beads/issues.jsonl": "mode:755:" + _OENV_ONE,
    _OENV_B1_P: _OENV_B1_D,
    _OENV_TB1_P: _OENV_TB1_D,
    _OENV_TSUB_P: _OENV_TSUB_D,
    _OENV_TROOT_P: _OENV_TROOT_D,
    _OENV_CSUB_P: _OENV_CSUB_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _OENV_CSUB_S + "\n",
    ".git/config": _OENV_GCFG,
    ".git/index": _oenv_gindex([("sub/.beads/issues.jsonl", 0o100644, _OENV_B1_S, 0)]),
    "rootcfg": "[core]\n\tfilemode = false\n",
    "sub/subcfg": "[core]\n\tfilemode = false\n",
}


# ---- S77.1: TZ (IANA TZif + POSIX TZ on local dates and keywords)
case("oenv_tz_create_due_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_due_ny_text", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "2026-10-01"])
case("oenv_tz_create_due_ny_winter_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "2026-01-15", "--json"])
case("oenv_tz_create_due_tokyo_json", _OENV_ONE, ["@TZ=Asia/Tokyo", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_due_kolkata_json", _OENV_ONE, ["@TZ=Asia/Kolkata", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_due_auckland_json", _OENV_ONE, ["@TZ=Pacific/Auckland", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_due_today_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "today", "--json"])
case("oenv_tz_create_due_tomorrow_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "tomorrow", "--json"])
case("oenv_tz_create_due_nextweek_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "next-week", "--json"])
case("oenv_tz_create_due_ny_midnight_json", _OENV_ONE, ["@clock=1789956000", "@TZ=America/New_York", "create", "hi", "--due", "today", "--json"])
case("oenv_tz_create_defer_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--defer", "2026-10-01", "--json"])
case("oenv_tz_create_file_ny_json", bundle(**{"issues.jsonl": _OENV_ONE, "f.md": "## From file\n"}), ["@bundle", "@TZ=America/New_York", "create", "-f", ".beads/f.md", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_posix_est5edt_json", _OENV_ONE, ["@TZ=EST5EDT", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_posix_utcplus5_json", _OENV_ONE, ["@TZ=UTC+5", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_posix_ist_json", _OENV_ONE, ["@TZ=IST-5:30", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_posix_sec_json", _OENV_ONE, ["@TZ=FOO+03:30:15", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_posix_quoted_json", _OENV_ONE, ["@TZ=<+04>-4", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_dst_gap_json", _OENV_ONE, ["@TZ=EST5EDT,M3.2.0/9,M11.1.0/9", "create", "hi", "--due", "2026-03-08", "--json"])
case("oenv_tz_create_dst_ambig_json", _OENV_ONE, ["@TZ=EST5EDT,M3.2.0/9,M11.1.0/10", "create", "hi", "--due", "2026-11-01", "--json"])
case("oenv_tz_create_dst_after_fall_json", _OENV_ONE, ["@TZ=EST5EDT,M3.2.0/9,M11.1.0/9", "create", "hi", "--due", "2026-11-01", "--json"])
case("oenv_tz_create_empty_json", _OENV_ONE, ["@TZ=", "create", "hi", "--due", "2026-10-01", "--json"])
case("oenv_tz_create_rfc3339_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "2026-10-01T12:00:00Z", "--json"])
case("oenv_tz_create_rel_ny_json", _OENV_ONE, ["@TZ=America/New_York", "create", "hi", "--due", "+2h", "--json"])
case("oenv_tz_update_due_ny_json", _OENV_ONE, ["@TZ=America/New_York", "update", "a-1", "--due", "2026-10-01", "--json"])
case("oenv_tz_update_defer_tokyo_json", _OENV_ONE, ["@TZ=Asia/Tokyo", "update", "a-1", "--defer", "2026-10-01", "--json"])
case("oenv_tz_defer_text_ny", _OENV_ONE, ["@TZ=America/New_York", "defer", "a-1", "--until", "tomorrow"])
case("oenv_tz_defer_date_text_ny", _OENV_ONE, ["@TZ=America/New_York", "defer", "a-1", "--until", "2026-10-01"])
case("oenv_tz_defer_json_ny", _OENV_ONE, ["@TZ=America/New_York", "defer", "a-1", "--until", "tomorrow", "--json"])
case("oenv_tz_changelog_since_ny_json", _OENV_CLOSED, ["@TZ=America/New_York", "changelog", "--since", "2026-09-21", "--no-db", "--json"])
case("oenv_tz_changelog_since_ny_text", _OENV_CLOSED, ["@TZ=America/New_York", "changelog", "--since", "2026-09-21", "--no-db"])
case("oenv_tz_changelog_since_tokyo_json", _OENV_CLOSED, ["@TZ=Asia/Tokyo", "changelog", "--since", "2026-09-21", "--no-db", "--json"])
case("oenv_tz_cap_exempt_ny_json", bundle(**{"issues.jsonl": _OENV_ONE, "policy.yaml": _OENV_SW_POLICY}),
     ["@bundle", "@TZ=America/New_York", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "2026-10-01", "--json"])
case("oenv_tz_cap_exempt_ny_text", bundle(**{"issues.jsonl": _OENV_ONE, "policy.yaml": _OENV_SW_POLICY}),
     ["@bundle", "@TZ=America/New_York", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "tomorrow"])
case("oenv_tz_show_invariant", _OENV_ONE, ["@TZ=America/New_York", "show", "a-1"])


# ---- S77.2: COLUMNS (show wrapping, plain @tty list/ready/search truncation, Rich 80-col PTY invariance)
case("oenv_col_show_pipe_40", _OENV_LONG, ["@COLUMNS=40", "show", "a-1"])
case("oenv_col_show_pipe_60", _OENV_LONG, ["@COLUMNS=60", "show", "a-1"])
case("oenv_col_show_pipe_19", _OENV_LONG, ["@COLUMNS=19", "show", "a-1"])
case("oenv_col_show_pipe_plus40", _OENV_LONG, ["@COLUMNS=+40", "show", "a-1"])
case("oenv_col_show_pipe_bad", _OENV_LONG, ["@COLUMNS=abc", "show", "a-1"])
case("oenv_col_show_tty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "show", "a-1", "--no-color"])
case("oenv_col_list_tty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list", "--no-color"])
case("oenv_col_list_tty_nc_120", _OENV_LONG, ["@tty", "@COLUMNS=120", "list", "--no-color"])
case("oenv_col_list_tty_nc_wrap_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list", "--no-color", "--wrap"])
case("oenv_col_list_tty_nocolor_env_40", _OENV_LONG, ["@tty", "@NO_COLOR=1", "@COLUMNS=40", "list"])
case("oenv_col_list_tty_dumb_40", _OENV_LONG, ["@tty", "@TERM=dumb", "@COLUMNS=40", "list"])
case("oenv_col_list_tty_cfg_nocolor_40", bundle(**{"issues.jsonl": _OENV_LONG, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: false\n"}),
     ["@bundle", "@tty", "@COLUMNS=40", "list"])
case("oenv_col_list_tty_nc_0", _OENV_LONG, ["@tty", "@COLUMNS=0", "list", "--no-color"])
case("oenv_col_list_tty_nc_plus40", _OENV_LONG, ["@tty", "@COLUMNS=+40", "list", "--no-color"])
case("oenv_col_list_tty_long_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list", "--long", "--no-color"])
case("oenv_col_list_tty_pretty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list", "--pretty", "--no-color"])
case("oenv_col_list_tty_tree_nc_40", _OENV_TREE, ["@tty", "@COLUMNS=40", "list", "--tree", "--no-color"])
case("oenv_col_list_tty_rich_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list"])
case("oenv_col_list_tty_tree_rich_40", _OENV_TREE, ["@tty", "@COLUMNS=40", "list", "--tree"])
case("oenv_col_ready_tty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "ready", "--no-color"])
case("oenv_col_search_tty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "search", "Long", "--no-color"])
case("oenv_col_list_filt_tty_nc_40", _OENV_LONG, ["@tty", "@COLUMNS=40", "list", "--sort", "priority", "--no-color"])
case("oenv_col_list_pipe_40", _OENV_LONG, ["@COLUMNS=40", "list"])

_OENV_HIST_META = json.dumps({
    "target": {"kind": "relative", "path": "issues.jsonl"},
    "protected": False,
    "raw_sha256": _oenv_hashlib.sha256(b"old1\n").hexdigest(),
}, separators=(",", ":"))
_OENV_HIST_BUNDLE = bundle(**{
    "issues.jsonl": "line1\n",
    ".br_history__issues.20260920_100000.jsonl": "old1\n",
    ".br_history__issues.20260920_100000.jsonl.meta.json": _OENV_HIST_META,
})
_OENV_NO_TRACKER = json.dumps({".beads": "x", "sub/.keep": ""})
case("oenv_col_init_tty_panel_40", _OENV_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@COLUMNS=40", "init"])
case("oenv_col_init_tty_panel_120", _OENV_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@COLUMNS=120", "init"])
case("oenv_col_hist_tty_table_40", _OENV_HIST_BUNDLE, ["@bundle", "@tty", "@COLUMNS=40", "history", "list"])
case("oenv_col_hist_tty_table_120", _OENV_HIST_BUNDLE, ["@bundle", "@tty", "@COLUMNS=120", "history", "list"])


# ---- S77.3: XDG_CACHE_HOME (startup cache directory precedence and doctor health)
case("oenv_xdg_doc_file_text", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "xdg/beads/startup": "not-a-dir"}),
     ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor"])
case("oenv_xdg_doc_dir000_text", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "xdg/beads/startup/": "mode:000:"}),
     ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor"])
case("oenv_xdg_doc_ok_text", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "xdg/beads/startup/.keep": ""}),
     ["@bundle", "@XDG_CACHE_HOME=xdg", "doctor"])
case("oenv_xdg_doc_empty_fallback", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "myhome/.cache/beads/startup": "not-a-dir", "xdg/beads/startup": "not-a-dir"}),
     ["@bundle", "@HOME=myhome", "@XDG_CACHE_HOME=", "doctor"])
case("oenv_xdg_doc_override_br", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "xdg/beads/startup": "not-a-dir", "ov/.keep": ""}),
     ["@bundle", "@XDG_CACHE_HOME=xdg", "@BR_STARTUP_CACHE_DIR=ov", "doctor"])
case("oenv_xdg_list_cache_on", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, "xdg/.keep": ""}),
     ["@bundle", "@BR_STARTUP_CACHE=1", "@XDG_CACHE_HOME=xdg", "list", "--json"])


# ---- S77.4: HOME (user/legacy config, ~/ bundle placement, config set/delete, startup cache, .gitconfig)
case("oenv_home_tilde_cfg_list", json.dumps({".beads/issues.jsonl": _OENV_ONE, "~/.config/beads/config.yaml": "issue_prefix: hm\nactor: alice\n"}),
     ["@bundle", "@HOME=myhome", "config", "list", "--json"])
case("oenv_home_rel_cfg_path", json.dumps({".beads/issues.jsonl": _OENV_ONE, "myhome/.config/beads/config.yaml": "issue_prefix: hm\n"}),
     ["@bundle", "@HOME=myhome", "config", "path"])
case("oenv_home_bd_fallback_path", json.dumps({".beads/issues.jsonl": _OENV_ONE, "myhome/.config/bd/config.yaml": "issue_prefix: bd1\n"}),
     ["@bundle", "@HOME=myhome", "config", "path"])
case("oenv_home_legacy_cfg_list", json.dumps({".beads/issues.jsonl": _OENV_ONE, "myhome/.beads/config.yaml": "issue_prefix: leg\n"}),
     ["@bundle", "@HOME=myhome", "config", "list", "--json"])
case("oenv_home_create_prefix_json", json.dumps({".beads/issues.jsonl": _OENV_ONE, "~/.config/beads/config.yaml": "issue_prefix: hm\nactor: homebot\n"}),
     ["@bundle", "@HOME=myhome", "create", "hi", "--json"])
case("oenv_home_precedence_project", json.dumps({".beads/issues.jsonl": _OENV_ONE, ".beads/config.yaml": "issue_prefix: proj\n", "~/.config/beads/config.yaml": "issue_prefix: hm\nactor: homebot\n"}),
     ["@bundle", "@HOME=myhome", "config", "list", "--json"])
case("oenv_home_cfg_set_outside", json.dumps({".beads": "x", "sub/.keep": "", "~/.config/beads/config.yaml": "actor: old\n"}),
     ["@bundle", "@in=sub", "@HOME=myhome", "config", "set", "actor=new"])
case("oenv_home_cfg_del_outside", json.dumps({".beads": "x", "sub/.keep": "", "~/.config/beads/config.yaml": "actor: old\ndefault_priority: 1\n"}),
     ["@bundle", "@in=sub", "@HOME=myhome", "config", "delete", "actor"])
case("oenv_home_doc_cache_file", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "myhome/.cache/beads/startup": "not-a-dir"}),
     ["@bundle", "@HOME=myhome", "doctor"])
case("oenv_home_gitconfig_vcs", json.dumps({**_OENV_VCS_755, "myhome/.gitconfig": "[core]\n\tfilemode = false\n"}),
     ["@bundle", "@HOME=myhome", "vcs-status"])
case("oenv_home_empty_cfg_path", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@HOME=", "config", "path"])
case("oenv_home_empty_create", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@HOME=", "create", "hi", "--json"])


# ---- S77.5: PATH (missing git for stats/status/orphans/changelog/vcs-status, br_path_dupes, sqlite3)
case("oenv_path_stats_nogit_json", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "stats", "--json"])
case("oenv_path_stats_nogit_text", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "stats"])
case("oenv_path_status_nogit_json", json.dumps({**_OENV_VCS_BASE, "emptybin/.keep": ""}), ["@bundle", "@PATH=emptybin", "status", "--json"])
case("oenv_path_orphans_nogit_json", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "orphans", "--json"])
case("oenv_path_changelog_tag_nogit", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "changelog", "--since-tag", "v1", "--no-db", "--json"])
case("oenv_path_changelog_commit_nogit", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "changelog", "--since-commit", "HEAD", "--no-db", "--json"])
case("oenv_path_vcs_nogit_text", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "vcs-status"])
case("oenv_path_vcs_emptybin_text", json.dumps({**_OENV_VCS_BASE, "emptybin/.keep": ""}), ["@bundle", "@PATH=emptybin", "vcs-status"])
case("oenv_path_vcs_nonexec_git", json.dumps({**_OENV_VCS_BASE, "b1/git": "mode:644:#!/bin/sh\n"}), ["@bundle", "@PATH=b1", "vcs-status"])
case("oenv_path_vcs_nogit_norepo", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@PATH=", "vcs-status"])
case("oenv_path_vcs_rt_nogit", json.dumps(_OENV_VCS_BASE), ["@bundle", "@PATH=", "vcs-status", "--runtime-files"])
case("oenv_path_doc_br_dupes_text", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "mode:755:#!/bin/sh\n"}),
     ["@bundle", "@PATH=b1:b2", "doctor"])
case("oenv_path_doc_br_dupes_json", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "mode:755:#!/bin/sh\n"}),
     ["@bundle", "@PATH=b1:b2", "doctor", "--json"])
case("oenv_path_doc_br_symlink", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "link:../b1/br"}),
     ["@bundle", "@PATH=b1:b2", "doctor", "--json"])
case("oenv_path_doc_br_nonexec", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "b1/br": "mode:755:#!/bin/sh\n", "b2/br": "mode:644:#!/bin/sh\n"}),
     ["@bundle", "@PATH=b1:b2", "doctor", "--json"])
case("oenv_path_doc_sqlite3_empty", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/beads.db": _OENV_CLEAN_DB, ".beads/.write.lock": "old:"}),
     ["@bundle", "@PATH=", "doctor", "--json"])


# ---- S77.6: TMPDIR (--no-db open_memory scratch DB, vcs-status anonymous capture, startup cache fallback)
case("oenv_tmp_nodb_list_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "list", "--no-db", "--json"])
case("oenv_tmp_nodb_list_file", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, "tmpf": "not-a-dir"}),
     ["@bundle", "@TMPDIR=tmpf", "list", "--no-db", "--json"])
case("oenv_tmp_nodb_list_ro", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, "tmpro/": "mode:555:"}),
     ["@bundle", "@TMPDIR=tmpro", "list", "--no-db", "--json"])
case("oenv_tmp_nodb_ready_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "ready", "--no-db", "--json"])
case("oenv_tmp_nodb_blocked_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "blocked", "--no-db", "--json"])
case("oenv_tmp_nodb_search_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "search", "Alpha", "--no-db", "--json"])
case("oenv_tmp_nodb_create_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "create", "hi", "--no-db", "--json"])
case("oenv_tmp_nodb_create_ok", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, "tmp/.keep": ""}),
     ["@bundle", "@TMPDIR=tmp", "create", "hi", "--no-db", "--json"])
case("oenv_tmp_nodb_show_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "show", "a-1", "--no-db", "--json"])
case("oenv_tmp_withdb_list_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE}),
     ["@bundle", "@TMPDIR=missing", "list", "--json"])
case("oenv_tmp_nodb_doc_missing", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:"}),
     ["@bundle", "@TMPDIR=missing", "doctor", "--no-db"])
case("oenv_tmp_vcs_missing", json.dumps(_OENV_VCS_BASE), ["@bundle", "@TMPDIR=missing", "vcs-status"])
case("oenv_tmp_vcs_ro", json.dumps({**_OENV_VCS_BASE, "tmpro/": "mode:555:"}), ["@bundle", "@TMPDIR=tmpro", "vcs-status"])
case("oenv_tmp_vcs_rt_missing", json.dumps(_OENV_VCS_BASE), ["@bundle", "@TMPDIR=missing", "vcs-status", "--runtime-files"])
case("oenv_tmp_vcs_beats_nogit", json.dumps(_OENV_VCS_BASE), ["@bundle", "@TMPDIR=missing", "@PATH=", "vcs-status"])
case("oenv_tmp_doc_cache_file", json.dumps({".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": _OENV_ONE, ".beads/.write.lock": "old:", "tmp/beads-startup-cache": "not-a-dir"}),
     ["@bundle", "@HOME=", "@TMPDIR=tmp", "doctor"])


# ---- S77.7 - S77.9: GIT_CONFIG_SYSTEM, GIT_CONFIG_GLOBAL, GIT_CONFIG_NOSYSTEM
case("oenv_gcfg_sys_filemode_text", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "vcs-status"])
case("oenv_gcfg_sys_missing", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=nope", "vcs-status"])
case("oenv_gcfg_glob_filemode_text", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=gcfg_false", "vcs-status"])
case("oenv_gcfg_glob_autocrlf", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=crlfcfg", "vcs-status"])
case("oenv_gcfg_glob_attrfile_text", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_GLOBAL=attrcfg", "vcs-status"])
case("oenv_gcfg_glob_overrides_sys", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_GLOBAL=gcfg_true", "vcs-status"])
case("oenv_gcfg_glob_empty_disables_home", json.dumps({**_OENV_VCS_755, "myhome/.gitconfig": "[core]\n\tfilemode = false\n"}),
     ["@bundle", "@HOME=myhome", "@GIT_CONFIG_GLOBAL=", "vcs-status"])
case("oenv_gcfg_glob_sub_root_rel", json.dumps(_OENV_VCS_SUB), ["@bundle", "@in=sub", "@GIT_CONFIG_GLOBAL=rootcfg", "vcs-status"])
case("oenv_gcfg_glob_sub_cwd_ignored", json.dumps(_OENV_VCS_SUB), ["@bundle", "@in=sub", "@GIT_CONFIG_GLOBAL=subcfg", "vcs-status"])
case("oenv_gcfg_nosys_1", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=1", "vcs-status"])
case("oenv_gcfg_nosys_true", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=true", "vcs-status"])
case("oenv_gcfg_nosys_yes", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=yes", "vcs-status"])
case("oenv_gcfg_nosys_0", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=0", "vcs-status"])
case("oenv_gcfg_nosys_false", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=false", "vcs-status"])
case("oenv_gcfg_nosys_empty", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=", "vcs-status"])
case("oenv_gcfg_nosys_bogus", json.dumps(_OENV_VCS_755), ["@bundle", "@GIT_CONFIG_SYSTEM=scfg", "@GIT_CONFIG_NOSYSTEM=bogus", "vcs-status"])
