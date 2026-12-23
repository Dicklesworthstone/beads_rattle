# S54: doctor --selftest/--selftest-dir/--bundle/--include-jsonl/--bundle-events,
# status/stats --activity/--activity-hours, and scheduler --robot.
import zlib as _r_zlib


def _r_obj(kind, payload):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _r_zlib.compress(raw).hex()


def _r_tree(entries):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return _r_obj("tree", bytes(buf))


def _r_commit(tree_sha, parents, ts, msg):
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    return _r_obj("commit", ("\n".join(lines) + "\n\n" + msg).encode())


_R_NOW = 1790000000
_R_CFG = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
_R_NO_BEADS = json.dumps({".beads": "not-a-dir"})

_R_J1 = jsonl(
    issue("a-1", title="First", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z"),
    issue("a-2", title="Second", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T10:00:00Z"),
)
_R_J2 = jsonl(
    issue("a-1", title="First", status="closed", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T11:00:00Z", closed_at="2026-09-21T11:00:00Z"),
    issue("a-2", title="Second edited", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T11:00:00Z"),
)
_R_J3 = jsonl(
    issue("a-1", title="First", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T12:00:00Z"),
    issue("a-2", title="Second edited", status="open", created_at="2026-09-21T10:00:00Z", updated_at="2026-09-21T12:00:00Z"),
)
_R_B1S, _R_B1P, _R_B1D = _r_obj("blob", _R_J1.encode())
_R_B2S, _R_B2P, _R_B2D = _r_obj("blob", _R_J2.encode())
_R_B3S, _R_B3P, _R_B3D = _r_obj("blob", _R_J3.encode())
_R_TB1S, _R_TB1P, _R_TB1D = _r_tree([("100644", "issues.jsonl", _R_B1S)])
_R_TB2S, _R_TB2P, _R_TB2D = _r_tree([("100644", "issues.jsonl", _R_B2S)])
_R_TB3S, _R_TB3P, _R_TB3D = _r_tree([("100644", "issues.jsonl", _R_B3S)])
_R_TR1S, _R_TR1P, _R_TR1D = _r_tree([("40000", ".beads", _R_TB1S)])
_R_TR2S, _R_TR2P, _R_TR2D = _r_tree([("40000", ".beads", _R_TB2S)])
_R_TR3S, _R_TR3P, _R_TR3D = _r_tree([("40000", ".beads", _R_TB3S)])
_R_C1S, _R_C1P, _R_C1D = _r_commit(_R_TR1S, [], _R_NOW - 7200, "Init\n")
_R_C2S, _R_C2P, _R_C2D = _r_commit(_R_TR2S, [_R_C1S], _R_NOW - 3600, "Close a-1\n")
_R_C3S, _R_C3P, _R_C3D = _r_commit(_R_TR3S, [_R_C2S], _R_NOW - 60, "Reopen a-1\n")
_R_CNOWS, _R_CNOWP, _R_CNOWD = _r_commit(_R_TR3S, [_R_C2S], _R_NOW, "At now\n")
_R_C1971S, _R_C1971P, _R_C1971D = _r_commit(_R_TR1S, [], 50000000, "Year 1971\n")
_R_CSKEW1S, _R_CSKEW1P, _R_CSKEW1D = _r_commit(_R_TR2S, [_R_C1S], _R_NOW - 10, "Newer parent\n")
_R_CSKEW2S, _R_CSKEW2P, _R_CSKEW2D = _r_commit(_R_TR3S, [_R_CSKEW1S], _R_NOW - 7200, "Older HEAD\n")

_R_GIT_BASE = {
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _R_J3,
    _R_B1P: _R_B1D, _R_B2P: _R_B2D, _R_B3P: _R_B3D,
    _R_TB1P: _R_TB1D, _R_TB2P: _R_TB2D, _R_TB3P: _R_TB3D,
    _R_TR1P: _R_TR1D, _R_TR2P: _R_TR2D, _R_TR3P: _R_TR3D,
    _R_C1P: _R_C1D, _R_C2P: _R_C2D, _R_C3P: _R_C3D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _R_C3S + "\n",
    ".git/config": _R_CFG,
}
_R_GIT_REPO = json.dumps(_R_GIT_BASE)
_R_GIT_NOW = json.dumps({**_R_GIT_BASE, _R_CNOWP: _R_CNOWD, ".git/refs/heads/main": _R_CNOWS + "\n"})
_R_GIT_SKEW = json.dumps({**_R_GIT_BASE, _R_CSKEW1P: _R_CSKEW1D, _R_CSKEW2P: _R_CSKEW2D, ".git/refs/heads/main": _R_CSKEW2S + "\n"})
_R_GIT_1971 = json.dumps({
    ".beads/config.yaml": "issue_prefix: zz\n",
    ".beads/issues.jsonl": _R_J1,
    _R_B1P: _R_B1D, _R_TB1P: _R_TB1D, _R_TR1P: _R_TR1D, _R_C1971P: _R_C1971D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _R_C1971S + "\n",
    ".git/config": _R_CFG,
})

_R_TSUB_S, _R_TSUB_P, _R_TSUB_D = _r_tree([("40000", ".beads", _R_TB1S)])
_R_TROOT_S, _R_TROOT_P, _R_TROOT_D = _r_tree([("40000", "sub", _R_TSUB_S)])
_R_CSUB_S, _R_CSUB_P, _R_CSUB_D = _r_commit(_R_TROOT_S, [], _R_NOW - 60, "Sub\n")
_R_GIT_DB_SUB = json.dumps({
    "sub/.beads/config.yaml": "issue_prefix: zz\n",
    "sub/.beads/issues.jsonl": _R_J1,
    _R_B1P: _R_B1D, _R_TB1P: _R_TB1D, _R_TSUB_P: _R_TSUB_D, _R_TROOT_P: _R_TROOT_D, _R_CSUB_P: _R_CSUB_D,
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/refs/heads/main": _R_CSUB_S + "\n",
    ".git/config": _R_CFG,
})

_R_SCHED = jsonl(
    issue("a-1", priority=2, labels=["z", "a"], updated_at="2026-09-21T12:13:20Z", assignee="TopazFox", title='a"b\x07c'),
    issue("a-2", priority=1, issue_type="bug", updated_at="2026-09-21T13:00:00Z", title="Second"),
    issue("a-3", priority=2, labels=["a"], updated_at="2026-09-21T13:00:00Z", dependencies=[dep("a-3", "a-1")]),
    issue("a-4", priority=0, issue_type="feature", updated_at="2026-09-21T13:00:00Z", title="Urgent"),
    issue("a-5", status="in_progress", updated_at="2026-09-21T13:00:00Z", assignee="FreshBot"),
    issue("a-6", status="open", defer_until="2026-10-01T00:00:00Z", updated_at="2026-09-21T13:00:00Z"),
    issue("a-7", status="closed", closed_at="2026-09-21T13:00:00Z", updated_at="2026-09-21T13:00:00Z"),
    issue("a-8", status="tombstone", deleted_at="2026-09-21T13:00:00Z", closed_at="2026-09-21T13:00:00Z", updated_at="2026-09-21T13:00:00Z"),
    issue("a-9.1", priority=3, issue_type="chore", updated_at="2026-09-21T12:13:20Z", assignee="Bot"),
)

# ---- S54.1: doctor --selftest, --selftest-dir, --keep, --bundle, --include-jsonl, --bundle-events

# Required arguments, conflicts, value bounds, duplicates, two-error inputs (exit 2)
case("rare_doc_selftest_dir_alone", ONE, ["doctor", "--selftest-dir", "d"])
case("rare_doc_keep_alone", ONE, ["doctor", "--keep"])
case("rare_doc_include_jsonl_alone", ONE, ["doctor", "--include-jsonl"])
case("rare_doc_bundle_events_alone", ONE, ["doctor", "--bundle-events", "10"])
case("rare_doc_bundle_events_zero_alone", ONE, ["doctor", "--bundle-events", "0"])
case("rare_doc_selftest_bundle", ONE, ["doctor", "--selftest", "--bundle", "out.tar.gz"])
case("rare_doc_selftest_quick", ONE, ["doctor", "--selftest", "--quick"])
case("rare_doc_selftest_repair", ONE, ["doctor", "--selftest", "--repair"])
case("rare_doc_selftest_repair_idx", ONE, ["doctor", "--selftest", "--repair-indexes"])
case("rare_doc_selftest_triage", ONE, ["doctor", "--selftest", "--robot-triage"])
case("rare_doc_selftest_git_rt", ONE, ["doctor", "--selftest", "--git-runtime-files"])
case("rare_doc_bundle_quick", ONE, ["doctor", "--bundle", "out.tar.gz", "--quick"])
case("rare_doc_bundle_repair", ONE, ["doctor", "--bundle", "out.tar.gz", "--repair"])
case("rare_doc_bundle_repair_idx", ONE, ["doctor", "--bundle", "out.tar.gz", "--repair-indexes"])
case("rare_doc_bundle_triage", ONE, ["doctor", "--bundle", "out.tar.gz", "--robot-triage"])
case("rare_doc_bundle_git_rt", ONE, ["doctor", "--bundle", "out.tar.gz", "--git-runtime-files"])
case("rare_doc_selftest_dir_empty", ONE, ["doctor", "--selftest", "--selftest-dir="])
case("rare_doc_selftest_dir_dashx", ONE, ["doctor", "--selftest", "--selftest-dir", "-x"])
case("rare_doc_bundle_empty", ONE, ["doctor", "--bundle="])
case("rare_doc_bundle_dashx", ONE, ["doctor", "--bundle", "-x"])
case("rare_doc_bundle_events_neg", ONE, ["doctor", "--bundle", "out.tar.gz", "--bundle-events=-1"])
case("rare_doc_bundle_events_neg0", ONE, ["doctor", "--bundle", "out.tar.gz", "--bundle-events=-0"])
case("rare_doc_bundle_events_abc", ONE, ["doctor", "--bundle", "out.tar.gz", "--bundle-events", "abc"])
case("rare_doc_bundle_events_ovf", ONE, ["doctor", "--bundle", "out.tar.gz", "--bundle-events", "18446744073709551616"])
case("rare_doc_selftest_twice", ONE, ["doctor", "--selftest", "--selftest"])
case("rare_doc_selftest_dir_twice", ONE, ["doctor", "--selftest", "--selftest-dir", "a", "--selftest-dir", "b"])
case("rare_doc_bundle_twice", ONE, ["doctor", "--bundle", "a", "--bundle", "b"])
case("rare_doc_include_jsonl_twice", ONE, ["doctor", "--bundle", "a", "--include-jsonl", "--include-jsonl"])
case("rare_doc_bundle_events_twice", ONE, ["doctor", "--bundle", "a", "--bundle-events", "1", "--bundle-events", "2"])
case("rare_doc_two_err_selftest_bogus", ONE, ["doctor", "--selftest", "--bogus", "--bundle", "x"])
case("rare_doc_two_err_events_bogus", ONE, ["doctor", "--bundle-events", "abc", "--bogus"])
case("rare_doc_two_err_dir_empty_bogus", ONE, ["doctor", "--selftest-dir=", "--bogus"])

# Flat doctor conflicts/requires enforced before subcommands and rejected after subcommands (exit 2)
case("rare_doc_sub_selftest_dir_health", ONE, ["doctor", "--selftest-dir", "d", "health"])
case("rare_doc_sub_selftest_dir_ls", ONE, ["doctor", "--selftest-dir", "d", "ls"])
case("rare_doc_sub_selftest_dir_caps", ONE, ["doctor", "--selftest-dir", "d", "capabilities"])
case("rare_doc_sub_keep_rdocs", ONE, ["doctor", "--keep", "robot-docs"])
case("rare_doc_sub_incj_health", ONE, ["doctor", "--include-jsonl", "health"])
case("rare_doc_sub_incj_ls", ONE, ["doctor", "--include-jsonl", "ls"])
case("rare_doc_sub_incj_caps", ONE, ["doctor", "--include-jsonl", "capabilities"])
case("rare_doc_sub_bev_explain", ONE, ["doctor", "--bundle-events", "5", "explain", "--list"])
case("rare_doc_sub_sf_bundle_health", ONE, ["doctor", "--selftest", "--bundle", "x.tar.gz", "health"])
case("rare_doc_sub_sf_bundle_caps", ONE, ["doctor", "--selftest", "--bundle", "x.tar.gz", "capabilities"])
case("rare_doc_sub_health_after_sf", ONE, ["doctor", "health", "--selftest"])
case("rare_doc_sub_health_after_bundle", ONE, ["doctor", "health", "--bundle", "x.tar.gz"])

# Conflict cancels requires: flat doctor / triage / git-runtime-files proceed
case("rare_doc_quick_selftest_dir_nodb_json", ONE, ["doctor", "--no-db", "--quick", "--selftest-dir", "d", "--json"])
case("rare_doc_quick_selftest_dir_nodb_text", ONE, ["doctor", "--no-db", "--quick", "--selftest-dir", "d"])
case("rare_doc_quick_keep_nodb_json", ONE, ["doctor", "--no-db", "--quick", "--keep", "--json"])
case("rare_doc_quick_incj_nodb_json", ONE, ["doctor", "--no-db", "--quick", "--include-jsonl", "--json"])
case("rare_doc_quick_bev_nodb_json", ONE, ["doctor", "--no-db", "--quick", "--bundle-events", "5", "--json"])
case("rare_doc_triage_selftest_dir_nodb", ONE, ["doctor", "--no-db", "--robot-triage", "--selftest-dir", "d"])
case("rare_doc_triage_incj_nodb", ONE, ["doctor", "--no-db", "--robot-triage", "--include-jsonl"])
case("rare_doc_gitrt_selftest_dir_nodb", ONE, ["doctor", "--no-db", "--git-runtime-files", "--selftest-dir", "d", "--json"])
case("rare_doc_gitrt_incj_nodb", ONE, ["doctor", "--no-db", "--git-runtime-files", "--include-jsonl", "--json"])

# Help precedence
case("rare_doc_selftest_help", ONE, ["doctor", "--selftest", "--help"])
case("rare_doc_bundle_help", ONE, ["doctor", "--bundle", "out.tar.gz", "--help"])
case("rare_doc_bad_dir_then_help", ONE, ["doctor", "--selftest-dir", "d", "--help"])

# Pre-spawn failure paths for --selftest and --bundle (exit 7, untouched files)
case("rare_doc_selftest_dir_missing", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such_dir"])
case("rare_doc_selftest_dir_missing_json", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such_dir", "--json"])
case("rare_doc_selftest_dir_missing_q", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such_dir", "-q"])
case("rare_doc_selftest_dir_missing_keep", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such_dir", "--keep", "--no-db"])
case("rare_doc_selftest_dir_file", bundle(root={"f": "x"}, **{"issues.jsonl": ONE}), ["@bundle", "doctor", "--selftest", "--selftest-dir", "f"])
case("rare_doc_selftest_dir_ro", bundle(root={"ro/": "mode:555:"}, **{"issues.jsonl": ONE}), ["@bundle", "doctor", "--selftest", "--selftest-dir", "ro"])
case("rare_doc_selftest_dir_dash", ONE, ["doctor", "--selftest", "--selftest-dir", "-"])
case("rare_doc_selftest_before_health", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such", "health"])
case("rare_doc_selftest_before_ls", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such", "ls"])
case("rare_doc_selftest_before_caps", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such", "capabilities"])
case("rare_doc_selftest_before_rdocs", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such", "robot-docs"])
case("rare_doc_selftest_before_explain", ONE, ["doctor", "--selftest", "--selftest-dir", "no_such", "explain", "--list"])
case("rare_doc_bundle_exists", bundle(root={"out.tar.gz": "old"}, **{"issues.jsonl": ONE}), ["@bundle", "doctor", "--bundle", "out.tar.gz"])
case("rare_doc_bundle_exists_json", bundle(root={"out.tar.gz": "old"}, **{"issues.jsonl": ONE}), ["@bundle", "doctor", "--bundle", "out.tar.gz", "--json"])
case("rare_doc_bundle_dir", ONE, ["doctor", "--bundle", "."])
case("rare_doc_bundle_missing_parent", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz"])
case("rare_doc_bundle_all_flags_err", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "--include-jsonl", "--include-db", "--bundle-events", "0", "--json"])
case("rare_doc_bundle_events_plus_err", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "--bundle-events=+5"])
case("rare_doc_bundle_no_ws", _R_NO_BEADS, ["@bundle", "doctor", "--bundle", "out.tar.gz"])
case("rare_doc_bundle_no_ws_jsonl", _R_NO_BEADS, ["@bundle", "doctor", "--bundle", "out.tar.gz", "--include-jsonl", "--bundle-events", "0", "--json"])
case("rare_doc_bundle_before_health", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "health"])
case("rare_doc_bundle_before_ls", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "ls"])
case("rare_doc_bundle_before_caps", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "capabilities"])
case("rare_doc_bundle_before_explain", ONE, ["doctor", "--bundle", "no_dir/out.tar.gz", "explain", "--list"])

# ---- S54.2: status and stats --activity and --activity-hours N

# Outside .git
case("rare_status_act_nogit_text", ONE, ["status", "--activity"])
case("rare_status_act_nogit_json", ONE, ["status", "--activity", "--json"])
case("rare_status_act_nogit_toon", ONE, ["status", "--activity", "--format", "toon"])
case("rare_status_hrs_nogit_0", ONE, ["status", "--activity-hours", "0", "--json"])
case("rare_status_hrs_nogit_max", ONE, ["status", "--activity-hours", "4294967295", "--json"])
case("rare_stats_act_nogit_json", ONE, ["stats", "--activity", "--json"])

# Inside .git: status and stats with --activity, formats, quiet, TTY, --no-db, --db, @in=sub, --no-activity
case("rare_status_act_git_text", _R_GIT_REPO, ["@bundle", "status", "--activity"])
case("rare_status_act_git_json", _R_GIT_REPO, ["@bundle", "status", "--activity", "--json"])
case("rare_status_act_git_robot", _R_GIT_REPO, ["@bundle", "status", "--activity", "--robot"])
case("rare_status_act_git_toon", _R_GIT_REPO, ["@bundle", "status", "--activity", "--format", "toon"])
case("rare_status_act_git_toon_stats", _R_GIT_REPO, ["@bundle", "status", "--activity", "--format", "toon", "--stats"])
case("rare_status_act_git_q", _R_GIT_REPO, ["@bundle", "status", "--activity", "-q"])
case("rare_status_act_git_q_json", _R_GIT_REPO, ["@bundle", "status", "--activity", "-q", "--json"])
case("rare_status_act_git_tty_nocolor", _R_GIT_REPO, ["@bundle", "@tty", "status", "--activity", "--no-color"])
case("rare_status_act_git_nodb", _R_GIT_REPO, ["@bundle", "status", "--activity", "--no-db", "--json"])
case("rare_status_act_git_by_all", _R_GIT_REPO, ["@bundle", "status", "--activity", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--json"])
case("rare_status_act_git_sub", _R_GIT_REPO, ["@bundle", "@in=sub", "status", "--activity", "--activity-hours", "24", "--json"])
case("rare_status_act_git_db_sub", _R_GIT_DB_SUB, ["@bundle", "status", "--activity", "--db", "sub/.beads/beads.db", "--json"])
case("rare_status_act_noact_git", _R_GIT_REPO, ["@bundle", "status", "--activity", "--no-activity", "--json"])
case("rare_stats_act_git_text", _R_GIT_REPO, ["@bundle", "stats", "--activity"])
case("rare_stats_act_git_json", _R_GIT_REPO, ["@bundle", "stats", "--activity", "--json"])
case("rare_stats_act_git_toon", _R_GIT_REPO, ["@bundle", "stats", "--activity", "--format", "toon"])
case("rare_stats_noact_act_git", _R_GIT_REPO, ["@bundle", "stats", "--no-activity", "--activity", "--json"])

# Bounds and git approxidate edge points of --activity-hours N inside .git
case("rare_status_hrs_0_now", _R_GIT_NOW, ["@bundle", "status", "--activity", "--activity-hours", "0", "--json"])
case("rare_status_hrs_0_past", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "0", "--json"])
case("rare_status_hrs_neg0_git", _R_GIT_REPO, ["@bundle", "status", "--activity-hours=-0", "--json"])
case("rare_status_hrs_plus12", _R_GIT_REPO, ["@bundle", "status", "--activity-hours=+12", "--json"])
case("rare_status_hrs_00024", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "00024", "--json"])
case("rare_status_hrs_1_text", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1"])
case("rare_status_hrs_1_json", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1", "--json"])
case("rare_status_hrs_497222", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "497222", "--json"])
case("rare_status_hrs_497223", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "497223", "--json"])
case("rare_status_hrs_1193046", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1193046", "--json"])
case("rare_status_hrs_1193047", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1193047", "--json"])
case("rare_status_hrs_1193048", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1193048", "--json"])
case("rare_status_hrs_99999999", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "99999999", "--json"])
case("rare_status_hrs_100000000", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "100000000", "--json"])
case("rare_status_hrs_100000000_1971", _R_GIT_1971, ["@bundle", "status", "--activity-hours", "100000000", "--json"])
case("rare_status_hrs_exact_c3", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1789999940", "--json"])
case("rare_status_hrs_past_c3", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "1789999941", "--json"])
case("rare_status_hrs_u32max_json", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "4294967295", "--json"])
case("rare_status_hrs_u32max_text", _R_GIT_REPO, ["@bundle", "status", "--activity-hours", "4294967295"])
case("rare_status_hrs_skew", _R_GIT_SKEW, ["@bundle", "status", "--activity-hours", "1", "--json"])
case("rare_stats_hrs_u32max_json", _R_GIT_REPO, ["@bundle", "stats", "--activity-hours", "4294967295", "--json"])

# CLI errors & two-error inputs for status/stats (exit 2)
case("rare_status_hrs_ovf", ONE, ["status", "--activity-hours", "4294967296", "--json"])
case("rare_status_hrs_neg", ONE, ["status", "--activity-hours=-1", "--json"])
case("rare_status_hrs_abc", ONE, ["status", "--activity-hours", "abc", "--json"])
case("rare_status_hrs_empty", ONE, ["status", "--activity-hours="])
case("rare_status_act_twice", ONE, ["status", "--activity", "--activity"])
case("rare_status_hrs_twice", ONE, ["status", "--activity-hours", "1", "--activity-hours", "2"])
case("rare_stats_hrs_ovf", ONE, ["stats", "--activity-hours", "4294967296"])
case("rare_status_two_err_hrs_bogus", ONE, ["status", "--activity-hours=-1", "--bogus"])
case("rare_stats_two_err_act_badfmt", ONE, ["stats", "--activity", "--format", "csv", "--bogus"])

# ---- S54.3: scheduler --robot

case("rare_sched_robot", _R_SCHED, ["scheduler", "--robot"])
case("rare_sched_robot_empty", "", ["scheduler", "--robot"])
case("rare_sched_robot_one", ONE, ["scheduler", "--robot"])
case("rare_sched_robot_alias", _R_SCHED, ["schedule", "--robot"])
case("rare_sched_robot_json", _R_SCHED, ["scheduler", "--robot", "--json"])
case("rare_sched_robot_q", _R_SCHED, ["scheduler", "--robot", "-q"])
case("rare_sched_robot_ftext", _R_SCHED, ["scheduler", "--robot", "--format", "text"])
case("rare_sched_robot_fjson", _R_SCHED, ["scheduler", "--robot", "--format", "json"])
case("rare_sched_robot_ftoon", _R_SCHED, ["scheduler", "--robot", "--format", "toon"])
case("rare_sched_robot_ftoon_stats", _R_SCHED, ["scheduler", "--robot", "--format", "toon", "--stats"])
case("rare_sched_robot_env_toon", _R_SCHED, ["@BR_OUTPUT_FORMAT=toon", "scheduler", "--robot"])
case("rare_sched_robot_tdf_toon", _R_SCHED, ["@TOON_DEFAULT_FORMAT=toon", "scheduler", "--robot"])
case("rare_sched_robot_env_text", _R_SCHED, ["@BR_OUTPUT_FORMAT=text", "scheduler", "--robot"])
case("rare_sched_robot_tty", _R_SCHED, ["@tty", "scheduler", "--robot"])
case("rare_sched_robot_clock_frac", _R_SCHED, ["@clock=1790000000.5", "scheduler", "--robot"])
case("rare_sched_robot_limits", _R_SCHED, ["scheduler", "--robot", "--limit", "1", "--candidate-limit", "2"])
case("rare_sched_robot_cand_0", _R_SCHED, ["scheduler", "--robot", "--candidate-limit", "0"])
case("rare_sched_robot_stale_0", _R_SCHED, ["scheduler", "--robot", "--stale-claim-hours", "0"])
case("rare_sched_robot_stale_neg0", _R_SCHED, ["scheduler", "--robot", "--stale-claim-hours=-0"])
case("rare_sched_robot_stale_neg", _R_SCHED, ["scheduler", "--robot", "--stale-claim-hours=-1"])
case("rare_sched_robot_nodb", _R_SCHED, ["scheduler", "--robot", "--no-db"])
case("rare_sched_robot_db_clean", stored("clean", ONE), ["@bundle", "scheduler", "--robot"])
case("rare_sched_robot_db_dirty", stored("dirty", ONE), ["@bundle", "scheduler", "--robot"])
case("rare_sched_robot_bad_line", ONE + "{\n", ["scheduler", "--robot"])
case("rare_sched_robot_no_ws", _R_NO_BEADS, ["@bundle", "scheduler", "--robot"])
case("rare_sched_robot_twice", ONE, ["scheduler", "--robot", "--robot"])
case("rare_sched_robot_bad_fmt", ONE, ["scheduler", "--robot", "--format", "bogus"])
case("rare_sched_robot_extra_word", ONE, ["scheduler", "--robot", "extra"])
case("rare_sched_robot_two_err", ONE, ["scheduler", "--robot", "--limit=-1", "--bogus"])
case("rare_sched_robot_help", ONE, ["scheduler", "--robot", "--help"])
