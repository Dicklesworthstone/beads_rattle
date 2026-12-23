# S33: `init`, `history`, `agents`, `upgrade`, `completions`.
S13_NO_TRACKER = json.dumps({".beads": "x", "sub/.keep": ""})
S13_INIT_FILES = {
    ".beads/metadata.json": '{\n  "database": "beads.db",\n  "jsonl_export": "issues.jsonl"\n}',
    ".beads/config.yaml": "# Beads Project Configuration\n# issue_prefix: myproj\n# default_priority: 2\n# default_type: task\n",
    ".beads/.gitignore": "# Database\n*.db\n*.db-journal\n*.db-shm\n",
    ".beads/issues.jsonl": "",
}


def s13_meta(path="issues.jsonl", kind="relative", protected=False, raw=None):
    obj = {"target": {"kind": kind, "path": path}, "protected": protected}
    if raw is not None:
        obj["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    return json.dumps(obj)


def s13_diff(cur, bak, name="issues.20260920_100000.jsonl", target="issues.jsonl"):
    files = {f".br_history__{name}": bak, f".br_history__{name}.meta.json": s13_meta(target)}
    if cur is not None:
        files[target] = cur
    return bundle(**files)


# ---- S33.1..S33.3: init
case("started_init_fresh_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "init"])
case("started_init_fresh_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--json"])
case("started_init_fresh_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "-q"])
case("started_init_fresh_quiet_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "-q", "--json"])
case("started_init_prefix_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix", "myp"])
case("started_init_prefix_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix", "My-Proj_1", "--json"])
case("started_init_prefix_eq", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix=AbC", "--json"])
case("started_init_prefix_empty", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix", "", "--json"])
case("started_init_prefix_nonascii", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix", "A\u00c9z", "--json"])
case("started_init_prefix_quotes", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--prefix", 'a"b\\c', "--json"])
case("started_init_dir_filter", json.dumps({".beads": "x", "My_Repo!2/.keep": ""}), ["@bundle", "@in=My_Repo!2", "init", "--json"])
case("started_init_dir_fallback", json.dumps({".beads": "x", "!!!/.keep": ""}), ["@bundle", "@in=!!!", "init", "--json"])
case("started_init_backend", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend", "sqlite", "--json"])
case("started_init_backend_other", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--backend", "custom", "--json"])
case("started_init_fmt_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=json", "init"])
case("started_init_fmt_toon_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init", "-q"])
case("started_init_fmt_toon_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init", "--json"])
case("started_init_fmt_toon", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init"])
case("started_init_toon_default", S13_NO_TRACKER, ["@bundle", "@in=sub", "@TOON_DEFAULT_FORMAT=toon", "init"])
case("started_init_tty", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init"])
case("started_init_tty_nocolor", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--no-color"])
case("started_init_tty_env_nocolor", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@NO_COLOR=1", "init"])
case("started_init_tty_dumb", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=dumb", "init"])
case("started_init_tty_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--json"])
case("started_init_tty_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "-q"])
case("started_init_existing_empty", json.dumps({}), ["@bundle", "init", "--json"])
case("started_init_existing_files", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}), ["@bundle", "init", "--json"])
case("started_init_existing_force", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}), ["@bundle", "init", "--force", "--json"])
case("started_init_existing_force_mode", json.dumps({".beads/metadata.json": "mode:600:{}\n"}), ["@bundle", "init", "--force", "--json"])
case("started_init_dangling_cfg", json.dumps({".beads/config.yaml": "link:nope"}), ["@bundle", "init", "--json"])
case("started_init_dangling_meta", json.dumps({".beads/metadata.json": "link:nope"}), ["@bundle", "init", "--json"])
case("started_init_dangling_meta_force", json.dumps({".beads/metadata.json": "link:nope"}), ["@bundle", "init", "--force", "--json"])
case("started_init_parent_beads", json.dumps({"sub/.keep": ""}), ["@bundle", "@in=sub", "init", "--json"])
case("started_init_bad_config", json.dumps({".beads/config.yaml": "a: [\n"}), ["@bundle", "init", "--json"])
case("started_init_bad_meta", json.dumps({".beads/metadata.json": "{bad"}), ["@bundle", "init", "--json"])
case("started_init_with_db", stored("clean", ONE), ["@bundle", "init", "--json"])
case("started_init_with_db_nodb", stored("clean", ONE), ["@bundle", "init", "--no-db", "--json"])
case("started_init_with_db_force", stored("clean", ONE), ["@bundle", "init", "--force", "--json"])
case("started_init_beads_file", json.dumps({".beads": "x"}), ["@bundle", "init", "--json"])
case("started_init_beads_dir_env", json.dumps({".beads": "x", "sub/other/.keep": ""}), ["@bundle", "@in=sub", "@BEADS_DIR=other/.beads", "init", "--json"])
case("started_init_beads_symlink", json.dumps({"real/.beads/.keep": "", ".beads": "link:real/.beads"}), ["@bundle", "init", "--json"])
case("started_init_bad_opt", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "--bogus"])
case("started_init_extra_word", S13_NO_TRACKER, ["@bundle", "@in=sub", "init", "extra"])
# Proof by case that br works in what the port's init writes (without beads.db)
case("started_init_br_list", json.dumps(S13_INIT_FILES), ["@bundle", "list", "--json"])
case("started_init_br_create", json.dumps({".beads": "x", **{f"myproj/{k}": v for k, v in S13_INIT_FILES.items()}}),
     ["@bundle", "@in=myproj", "create", "First issue", "--json"])

# ---- S33.4..S33.8: history
S13_HIST_MAIN = bundle(**{
    "issues.jsonl": "line1\nline2\nline3\n",
    "other.jsonl": "oth\n",
    ".br_history__issues.20260920_100000_123456789.jsonl": "old1\n",
    ".br_history__issues.20260920_100000_123456789.jsonl.meta.json": s13_meta("issues.jsonl", protected=False, raw=b"old1\n"),
    ".br_history__issues.20260919_080000.jsonl": "old2\n",
    ".br_history__issues.20260919_080000.jsonl.meta.json": s13_meta("issues.jsonl", protected=True, raw=b"old2\n"),
    ".br_history__issues.20260918_000000.jsonl": "legacy\n",
    ".br_history__other.20260921_000000.jsonl": "oth\n",
    ".br_history__other.20260921_000000.jsonl.meta.json": s13_meta("other.jsonl", protected=False, raw=b"oth\n"),
    ".br_history__issues.20260917_000000.jsonl": "badmeta\n",
    ".br_history__issues.20260917_000000.jsonl.meta.json": "{bad",
    ".br_history__notes.txt": "ignored\n",
    ".br_history__issues.20260916_000000.jsonl": "link:../issues.jsonl",
    ".br_history__issues.20260915_000000.jsonl__x": "dir",
})
case("started_hist_bare", S13_HIST_MAIN, ["@bundle", "history"])
case("started_hist_list_text", S13_HIST_MAIN, ["@bundle", "history", "list"])
case("started_hist_list_json", S13_HIST_MAIN, ["@bundle", "history", "list", "--json"])
case("started_hist_list_empty_text", ONE, ["history", "list"])
case("started_hist_list_empty_json", ONE, ["history", "list", "--json"])
case("started_hist_list_empty_dir", bundle(**{"issues.jsonl": ONE, ".br_history__notes.txt": "x"}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_quiet", S13_HIST_MAIN, ["@bundle", "history", "list", "-q"])
case("started_hist_list_quiet_json", S13_HIST_MAIN, ["@bundle", "history", "list", "-q", "--json"])
case("started_hist_list_fmt_json", S13_HIST_MAIN, ["@bundle", "@BR_OUTPUT_FORMAT=json", "history", "list"])
case("started_hist_list_toon", S13_HIST_MAIN, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "list"])
case("started_hist_list_tty", S13_HIST_MAIN, ["@bundle", "@tty", "history", "list"])
case("started_hist_list_tty_nocolor", S13_HIST_MAIN, ["@bundle", "@tty", "history", "list", "--no-color"])
case("started_hist_list_subsec", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_100007_123456000.jsonl": "x",
    ".br_history__issues.20260920_100006_123000000.jsonl": "x",
    ".br_history__issues.20260920_100005_123456.jsonl": "x",
    ".br_history__issues.20260920_100004_1234.jsonl": "x",
    ".br_history__issues.20260920_100003_123.jsonl": "x",
    ".br_history__issues.20260920_100002_05.jsonl": "x",
    ".br_history__issues.20260920_100001.2.jsonl": "x",
    ".br_history__issues.20260920_100000_000000000.jsonl": "x",
    ".br_history__issues.20260920_100000_1234567890.jsonl": "x",
    ".br_history__issues.20260230_000000.jsonl": "x",
    ".br_history__issues.20260920_100008.JSONL": "x",
}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_sizes", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_000001.jsonl": "",
    ".br_history__issues.20260920_000002.jsonl": "a" * 1023,
    ".br_history__issues.20260920_000003.jsonl": "a" * 1024,
    ".br_history__issues.20260920_000004.jsonl": "a" * 1075,
    ".br_history__issues.20260920_000005.jsonl": "a" * 1076,
    ".br_history__issues.20260920_000006.jsonl": "a" * 1280,
    ".br_history__issues.20260920_000007.jsonl": "a" * 1536,
    ".br_history__issues.20260920_000008.jsonl": "a" * 1792,
}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_mb", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_000001.jsonl": "a" * 1048575,
    ".br_history__issues.20260920_000002.jsonl": "a" * 1048576,
}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_meta_kinds", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_000003.jsonl": "ok\n",
    ".br_history__issues.20260920_000003.jsonl.meta.json": s13_meta("/tmp/ext.jsonl", kind="absolute"),
    ".br_history__issues.20260920_000002.jsonl": "badrel\n",
    ".br_history__issues.20260920_000002.jsonl.meta.json": s13_meta("../escape.jsonl", kind="relative"),
    ".br_history__issues.20260920_000001.jsonl": "ctrl\n",
    ".br_history__issues.20260920_000001.jsonl.meta.json": s13_meta("x\x07y.jsonl", kind="relative"),
}), ["@bundle", "history", "list"])
case("started_hist_list_meta_kinds_json", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_000003.jsonl": "ok\n",
    ".br_history__issues.20260920_000003.jsonl.meta.json": s13_meta("/tmp/ext.jsonl", kind="absolute"),
    ".br_history__issues.20260920_000002.jsonl": "badrel\n",
    ".br_history__issues.20260920_000002.jsonl.meta.json": s13_meta("../escape.jsonl", kind="relative"),
    ".br_history__issues.20260920_000001.jsonl": "ctrl\n",
    ".br_history__issues.20260920_000001.jsonl.meta.json": s13_meta("x\x07y.jsonl", kind="relative"),
}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_symlink_dir", json.dumps({".beads/other/x": "1", ".beads/.br_history": "link:other"}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_file_dir", json.dumps({".beads/.br_history": "notadir"}), ["@bundle", "history", "list", "--json"])
case("started_hist_list_no_beads", S13_NO_TRACKER, ["@bundle", "@in=sub", "history", "list"])
case("started_hist_list_below", bundle(root={"sub/.keep": ""}, **{"issues.jsonl": ONE, ".br_history__issues.20260920_000000.jsonl": "x\n"}),
     ["@bundle", "@in=sub", "history", "list", "--json"])

# history diff
case("started_hist_diff_text", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260920_100000_123456789.jsonl"])
case("started_hist_diff_json", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260920_100000_123456789.jsonl", "--json"])
case("started_hist_diff_same_text", S13_HIST_MAIN, ["@bundle", "history", "diff", "other.20260921_000000.jsonl"])
case("started_hist_diff_same_json", S13_HIST_MAIN, ["@bundle", "history", "diff", "other.20260921_000000.jsonl", "--json"])
case("started_hist_diff_quiet", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260920_100000_123456789.jsonl", "-q"])
case("started_hist_diff_empty_cur", s13_diff("", "a\nb\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_empty_bak", s13_diff("a\nb\n", ""), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_both_empty", s13_diff("", ""), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_no_nl_cur", s13_diff("a\nb", "a\nb\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_no_nl_bak", s13_diff("a\nb\n", "a\nb"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_no_nl_both", s13_diff("a\nb", "a\nc"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_no_nl_eq_tail", s13_diff("x\na", "y\na"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_6_sep", s13_diff("x1\n2\n3\n4\n5\n6\n7\nx8\n", "y1\n2\n3\n4\n5\n6\n7\ny8\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_7_sep", s13_diff("x1\n2\n3\n4\n5\n6\n7\n8\nx9\n", "y1\n2\n3\n4\n5\n6\n7\n8\ny9\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_abc_cba", s13_diff("a\nb\nc\n", "c\nb\na\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_aba_a", s13_diff("a\nb\na\n", "a\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_a_aba", s13_diff("a\n", "a\nb\na\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_xabay_xay", s13_diff("x\na\nb\na\ny\n", "x\na\ny\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_xay_xabay", s13_diff("x\na\ny\n", "x\na\nb\na\ny\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_repeat_shift", s13_diff("1\na\nb\na\nb\n2\n", "1\na\nb\n2\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_tie_order", s13_diff("d\nd\nd\nd\na\nd\nd\na\n", "b\na\nb\nd\nb\na\nc\na\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_compact_shift", s13_diff("c\nc\nc\nd\nd\na\na\nc\n", "d\na\na\nc\nd\nc\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_crlf", s13_diff("a\r\nb\r\n", "a\r\nc\r\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_cr_only", s13_diff("a\rb\rc\n", "a\rb\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_ctrl", s13_diff("a\x1b[31m\x07\r\t\n", "b\x08\u0085\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_nonutf8_text", s13_diff("hex:ff7b7d", "{}"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_nonutf8_json", s13_diff("hex:ff7b7d", "{}"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl", "--json"])
case("started_hist_diff_nonutf8_same", s13_diff("hex:ff00fe", "hex:ff00fe"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_toon", s13_diff("a\n", "b\n"), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_tty", s13_diff("a\n", "b\n"), ["@bundle", "@tty", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_legacy", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260918_000000.jsonl"])
case("started_hist_diff_bad_meta", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260917_000000.jsonl"])
case("started_hist_diff_missing_bak", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260101_000000.jsonl"])
case("started_hist_diff_missing_cur", s13_diff(None, "bak\n"), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_traversal", S13_HIST_MAIN, ["@bundle", "history", "diff", "../issues.jsonl"])
case("started_hist_diff_bad_name", S13_HIST_MAIN, ["@bundle", "history", "diff", "notes.txt"])
case("started_hist_diff_symlink_bak", S13_HIST_MAIN, ["@bundle", "history", "diff", "issues.20260916_000000.jsonl"])
case("started_hist_diff_ext_mismatch", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_100000.jsonl": "b\n",
    ".br_history__issues.20260920_100000.jsonl.meta.json": s13_meta("/tmp/other.jsonl", kind="absolute"),
}), ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"])
case("started_hist_diff_no_file", ONE, ["history", "diff"])

# history restore
case("started_hist_restore_noforce", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260920_100000_123456789.jsonl"])
case("started_hist_restore_force_text", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260920_100000_123456789.jsonl", "--force"])
case("started_hist_restore_force_json", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260920_100000_123456789.jsonl", "-f", "--json"])
case("started_hist_restore_quiet", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260920_100000_123456789.jsonl", "-f", "-q"])
case("started_hist_restore_missing_target", s13_diff(None, "restored\n"), ["@bundle", "history", "restore", "issues.20260920_100000.jsonl", "--json"])
case("started_hist_restore_custom", S13_HIST_MAIN, ["@bundle", "history", "restore", "other.20260921_000000.jsonl", "--force", "--json"])
case("started_hist_restore_nested", bundle(**{
    ".br_history__x.20260920_100000.jsonl": "hi\n",
    ".br_history__x.20260920_100000.jsonl.meta.json": s13_meta("sub/x.jsonl"),
}), ["@bundle", "history", "restore", "x.20260920_100000.jsonl", "--json"])
case("started_hist_restore_quote", bundle(**{
    ".br_history__it's.20260920_100000.jsonl": "hi\n",
    ".br_history__it's.20260920_100000.jsonl.meta.json": s13_meta("it's.jsonl"),
}), ["@bundle", "history", "restore", "it's.20260920_100000.jsonl", "--json"])
case("started_hist_restore_nodb", s13_diff("cur\n", "bak\n"), ["@bundle", "history", "restore", "issues.20260920_100000.jsonl", "--force", "--no-db", "--json"])
case("started_hist_restore_toon", s13_diff("cur\n", "bak\n"), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "restore", "issues.20260920_100000.jsonl", "--force"])
case("started_hist_restore_tty", s13_diff("cur\n", "bak\n"), ["@bundle", "@tty", "history", "restore", "issues.20260920_100000.jsonl", "--force"])
case("started_hist_restore_legacy", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260918_000000.jsonl", "--force"])
case("started_hist_restore_missing_bak", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260101_000000.jsonl", "--force"])
case("started_hist_restore_symlink_target", bundle(**{
    "real.jsonl": "real\n",
    "issues.jsonl": "link:real.jsonl",
    ".br_history__issues.20260920_100000.jsonl": "bak\n",
    ".br_history__issues.20260920_100000.jsonl.meta.json": s13_meta("issues.jsonl"),
}), ["@bundle", "history", "restore", "issues.20260920_100000.jsonl", "--force"])
case("started_hist_restore_dir_target", bundle(**{
    "issues.jsonl__occupied": "x",
    ".br_history__issues.20260920_100000.jsonl": "bak\n",
    ".br_history__issues.20260920_100000.jsonl.meta.json": s13_meta("issues.jsonl"),
}), ["@bundle", "history", "restore", "issues.20260920_100000.jsonl", "--force"])
case("started_hist_restore_traversal", S13_HIST_MAIN, ["@bundle", "history", "restore", "../issues.jsonl", "--force"])
case("started_hist_restore_symlink_bak", S13_HIST_MAIN, ["@bundle", "history", "restore", "issues.20260916_000000.jsonl", "--force"])
case("started_hist_restore_no_file", ONE, ["history", "restore"])

# history prune
case("started_hist_prune_default", S13_HIST_MAIN, ["@bundle", "history", "prune", "--json"])
case("started_hist_prune_keep1_text", S13_HIST_MAIN, ["@bundle", "history", "prune", "--keep", "1"])
case("started_hist_prune_keep1_json", S13_HIST_MAIN, ["@bundle", "history", "prune", "--keep", "1", "--json"])
case("started_hist_prune_keep0", S13_HIST_MAIN, ["@bundle", "history", "prune", "--keep", "0", "--json"])
case("started_hist_prune_older2", S13_HIST_MAIN, ["@bundle", "history", "prune", "--older-than", "2", "--json"])
case("started_hist_prune_older0_clock", bundle(**{
    ".br_history__issues.20260921_141320_500000000.jsonl": "eq\n",
    ".br_history__issues.20260921_141320_499999999.jsonl": "lt\n",
}), ["@bundle", "@clock=1790000000.5", "history", "prune", "--older-than", "0", "--json"])
case("started_hist_prune_older_huge", bundle(**{".br_history__issues.20260920_000000.jsonl": "a\n"}),
     ["@bundle", "history", "prune", "--older-than", "400000", "--json"])
case("started_hist_prune_maxbytes", S13_HIST_MAIN, ["@bundle", "history", "prune", "--max-bytes", "10", "--json"])
case("started_hist_prune_maxbytes_tie", bundle(**{
    ".br_history__a.20260920_000000.jsonl": "aaaa\n",
    ".br_history__a.20260920_000000.jsonl.meta.json": s13_meta("a.jsonl"),
    ".br_history__b.20260920_000000.jsonl": "bbbb\n",
    ".br_history__b.20260920_000000.jsonl.meta.json": s13_meta("b.jsonl"),
}), ["@bundle", "history", "prune", "--max-bytes", "0", "--json"])
S13_PRUNE_PAIR_META = s13_meta("a.jsonl")
S13_PRUNE_TWO_SIZE = 2 * (5 + len(S13_PRUNE_PAIR_META))
S13_PRUNE_TWO = bundle(**{
    ".br_history__a.20260920_000000.jsonl": "aaaa\n",
    ".br_history__a.20260920_000000.jsonl.meta.json": S13_PRUNE_PAIR_META,
    ".br_history__a.20260921_000000.jsonl": "bbbb\n",
    ".br_history__a.20260921_000000.jsonl.meta.json": S13_PRUNE_PAIR_META,
})
case("started_hist_prune_maxbytes_exact", S13_PRUNE_TWO, ["@bundle", "history", "prune", "--max-bytes", str(S13_PRUNE_TWO_SIZE), "--json"])
case("started_hist_prune_maxbytes_under", S13_PRUNE_TWO, ["@bundle", "history", "prune", "--max-bytes", str(S13_PRUNE_TWO_SIZE - 1), "--json"])
case("started_hist_prune_combo", S13_HIST_MAIN, ["@bundle", "history", "prune", "--keep", "2", "--older-than", "3", "--max-bytes", "200", "--json"])
case("started_hist_prune_quiet", S13_HIST_MAIN, ["@bundle", "history", "prune", "--keep", "1", "-q"])
case("started_hist_prune_nodb", bundle(**{".br_history__a.20260920_000000.jsonl": "a\n"}), ["@bundle", "history", "prune", "--keep", "0", "--no-db", "--json"])
case("started_hist_prune_no_dir", ONE, ["history", "prune", "--keep", "0", "--json"])
case("started_hist_prune_toon", S13_HIST_MAIN, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "prune", "--keep", "1"])
case("started_hist_prune_tty", S13_HIST_MAIN, ["@bundle", "@tty", "history", "prune", "--keep", "1"])
case("started_hist_prune_symlink_dir", json.dumps({".beads/other/x": "1", ".beads/.br_history": "link:other"}), ["@bundle", "history", "prune", "--keep", "0"])
case("started_hist_prune_bad_meta_dir", bundle(**{
    ".br_history__a.20260920_000000.jsonl": "a\n",
    ".br_history__a.20260920_000000.jsonl.meta.json__x": "dir",
}), ["@bundle", "history", "prune", "--keep", "0"])
case("started_hist_prune_bad_keep", ONE, ["history", "prune", "--keep", "abc"])

# ---- S33.9..S33.12: agents
S13_V1 = "# Top\n\n<!-- br-agent-instructions-v1 -->\nb\n<!-- end-br-agent-instructions -->\n"
S13_V0 = "<!-- br-agent-instructions-v0 -->\nb\n<!-- end-br-agent-instructions -->\n"
S13_V2 = "<!-- br-agent-instructions-v2 -->\nb\n<!-- end-br-agent-instructions -->\n"
S13_V999 = "<!-- br-agent-instructions-v999 -->\nb\n<!-- end-br-agent-instructions -->\n"
S13_LEGACY = "# Top\n\n<!-- bv-agent-instructions-v1 -->\nold\n<!-- end-bv-agent-instructions -->\n\n# Bot\n"
S13_BOTH = "<!-- bv-agent-instructions-v1 -->\na\n<!-- end-bv-agent-instructions -->\n\n# Mid\n\n<!-- br-agent-instructions-v1 -->\nb\n<!-- end-br-agent-instructions -->\n"
S13_NESTED = "<!-- br-agent-instructions-v1 -->\nfake\n<!-- br-agent-instructions-v1 -->\nreal\n<!-- end-br-agent-instructions -->\n"
S13_CRLF = "# Top\r\n\r\n<!-- br-agent-instructions-v1 -->\r\nold\r\n<!-- end-br-agent-instructions -->\r\n\r\n# Bot\r\n"

case("started_agents_none_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents"])
case("started_agents_none_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_none_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "-q"])
case("started_agents_none_toon", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "agents"])
case("started_agents_none_fmt_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=json", "agents"])
case("started_agents_tty", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents"])
case("started_agents_tty_nocolor", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--no-color"])
case("started_agents_tty_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "-q"])
case("started_agents_check_flag", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--check"])
case("started_agents_check_in_beads", bundle(**{"issues.jsonl": ONE}), ["@bundle", "agents", "--check", "--json"])
case("started_agents_pref_upper", json.dumps({".beads": "x", "sub/AGENTS.md": "a\n", "sub/CLAUDE.md": "c\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_pref_case", json.dumps({".beads": "x", "sub/agents.md": "a\n", "sub/CLAUDE.md": "c\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_pref_lower", json.dumps({".beads": "x", "sub/agents.md": "a\n", "sub/claude.md": "c\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_claude_lower", json.dumps({".beads": "x", "sub/claude.md": "c\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_dir_skip", json.dumps({".beads": "x", "sub/AGENTS.md/x": "1", "sub/CLAUDE.md": "hi\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_symlink_json", json.dumps({".beads": "x", "sub/real.md": "hi\n", "sub/AGENTS.md": "link:real.md"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_symlink_text", json.dumps({".beads": "x", "sub/real.md": "hi\n", "sub/AGENTS.md": "link:real.md"}), ["@bundle", "@in=sub", "agents"])
case("started_agents_nonutf8_json", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_nonutf8_text", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents"])
case("started_agents_parent_git", json.dumps({".beads": "x", "p/.git": "gitdir: x", "p/AGENTS.md": "# root\n", "p/a/b/.keep": ""}), ["@bundle", "@in=p/a/b", "agents", "--json"])
case("started_agents_parent_beads", bundle(root={"a/AGENTS.md": "# mid\n", "a/b/.keep": ""}, **{"issues.jsonl": ONE}), ["@bundle", "@in=a/b", "agents", "--json"])
case("started_agents_parent_none", json.dumps({".beads": "x", "p/AGENTS.md": "# root\n", "p/a/b/.keep": ""}), ["@bundle", "@in=p/a/b", "agents", "--json"])
case("started_agents_parent_scope_txt", json.dumps({".beads": "x", "p/.git": "x", "p/a/.keep": ""}), ["@bundle", "@in=p/a", "agents"])
case("started_agents_check_v1_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents"])
case("started_agents_check_v1_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_v0_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents"])
case("started_agents_check_v0_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_v2_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V2}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_v999_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V999}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_legacy_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents"])
case("started_agents_check_legacy_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_both_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_BOTH}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_check_unclosed", json.dumps({".beads": "x", "sub/AGENTS.md": "<!-- br-agent-instructions-v1 -->\nno end\n"}), ["@bundle", "@in=sub", "agents", "--json"])
case("started_agents_dry_none_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_none_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--dry-run", "--json"])
case("started_agents_dry_need_text", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_need_json", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--dry-run", "--json"])
case("started_agents_dry_v0_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_v0_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--dry-run", "--json"])
case("started_agents_dry_legacy_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_v1_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_v1_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--dry-run", "--json"])
case("started_agents_dry_unreadable_text", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--dry-run"])
case("started_agents_dry_unreadable_json", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--dry-run", "--json"])
case("started_agents_check_dry_text", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--check", "--dry-run"])
case("started_agents_check_dry_json", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--check", "--dry-run", "--json"])
case("started_agents_add_dry_new_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--dry-run"])
case("started_agents_add_dry_new_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--dry-run", "--json"])
case("started_agents_add_dry_existing_json", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--add", "--dry-run", "--json"])
case("started_agents_add_dry_legacy_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--add", "--dry-run", "--json"])
case("started_agents_remove_dry_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--remove", "--dry-run"])
case("started_agents_remove_dry_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--remove", "--dry-run", "--json"])
case("started_agents_update_dry_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--update", "--dry-run"])
case("started_agents_update_dry_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--update", "--dry-run", "--json"])
case("started_agents_add_new_text", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--force"])
case("started_agents_add_new_json", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--force", "--json"])
case("started_agents_add_existing_text", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--add", "--force"])
case("started_agents_add_existing_json", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--add", "-f", "--json"])
case("started_agents_add_empty", json.dumps({".beads": "x", "sub/AGENTS.md": ""}), ["@bundle", "@in=sub", "agents", "--add", "--force", "--json"])
case("started_agents_add_nonl", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi"}), ["@bundle", "@in=sub", "agents", "--add", "--force", "--json"])
case("started_agents_add_current_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--add"])
case("started_agents_add_current_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--add", "--json"])
case("started_agents_add_v2_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V2}), ["@bundle", "@in=sub", "agents", "--add", "--json"])
case("started_agents_add_legacy_force", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--add", "--force", "--json"])
case("started_agents_add_confirm_y", S13_NO_TRACKER, ["@bundle", "@in=sub", "@stdin=y\n", "agents", "--add"])
case("started_agents_add_confirm_n", S13_NO_TRACKER, ["@bundle", "@in=sub", "@stdin=n\n", "agents", "--add"])
case("started_agents_add_existing_n", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "@stdin=no\n", "agents", "--add"])
case("started_agents_add_json_noforce", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--json"])
case("started_agents_add_in_beads", bundle(**{"issues.jsonl": ONE}), ["@bundle", "agents", "--add", "--force", "--json"])
case("started_agents_abort_in_beads", bundle(**{"issues.jsonl": ONE}), ["@bundle", "@stdin=n\n", "agents", "--add"])
case("started_agents_remove_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--remove", "--force"])
case("started_agents_remove_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--remove", "--force", "--json"])
case("started_agents_remove_only_blurb", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--remove", "--force", "--json"])
case("started_agents_remove_crlf", json.dumps({".beads": "x", "sub/AGENTS.md": S13_CRLF}), ["@bundle", "@in=sub", "agents", "--remove", "--force"])
case("started_agents_remove_nested_start", json.dumps({".beads": "x", "sub/AGENTS.md": S13_NESTED}), ["@bundle", "@in=sub", "agents", "--remove", "--force"])
case("started_agents_remove_both_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_BOTH}), ["@bundle", "@in=sub", "agents", "--remove", "--force", "--json"])
case("started_agents_remove_noblurb_text", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--remove"])
case("started_agents_remove_noblurb_json", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--remove", "--json"])
case("started_agents_remove_confirm_y", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "@stdin=Y\n", "agents", "--remove"])
case("started_agents_remove_confirm_n", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "@stdin=n\n", "agents", "--remove"])
case("started_agents_remove_missing", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--remove", "--force"])
case("started_agents_remove_json_noforce", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--remove", "--json"])
case("started_agents_update_legacy_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--update", "--force"])
case("started_agents_update_legacy_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_LEGACY}), ["@bundle", "@in=sub", "agents", "--update", "--force", "--json"])
case("started_agents_update_v0_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--update", "--force"])
case("started_agents_update_v0_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--update", "--force", "--json"])
case("started_agents_update_both_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_BOTH}), ["@bundle", "@in=sub", "agents", "--update", "--force", "--json"])
case("started_agents_update_uptodate_text", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--update"])
case("started_agents_update_uptodate_json", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V1}), ["@bundle", "@in=sub", "agents", "--update", "--json"])
case("started_agents_update_noblurb_json", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "agents", "--update", "--json"])
case("started_agents_update_confirm_y", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "@stdin=y\n", "agents", "--update"])
case("started_agents_update_confirm_n", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "@stdin=\n", "agents", "--update"])
case("started_agents_update_missing", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--update", "--force"])
case("started_agents_update_json_noforce", json.dumps({".beads": "x", "sub/AGENTS.md": S13_V0}), ["@bundle", "@in=sub", "agents", "--update", "--json"])
case("started_agents_add_unreadable", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--add", "--force"])
case("started_agents_remove_unreadable", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--remove", "--force"])
case("started_agents_update_unreadable", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "agents", "--update", "--force"])
case("started_agents_conflict", S13_NO_TRACKER, ["@bundle", "@in=sub", "agents", "--add", "--remove"])

# ---- S33.13: upgrade
case("started_upgrade_default", ONE, ["upgrade"])
case("started_upgrade_check", ONE, ["upgrade", "--check"])
case("started_upgrade_check_json", ONE, ["upgrade", "--check", "--json"])
case("started_upgrade_dry", ONE, ["upgrade", "--dry-run"])
case("started_upgrade_dry_json", ONE, ["upgrade", "--dry-run", "--json"])
case("started_upgrade_version", ONE, ["upgrade", "--version", "0.7.6", "--dry-run"])
case("started_upgrade_force", ONE, ["upgrade", "--force", "--dry-run"])
case("started_upgrade_bad_opt", ONE, ["upgrade", "--bogus"])

# ---- S33.14: completions
for sh in ("bash", "zsh", "fish", "powershell", "pwsh", "elvish"):
    case(f"started_comp_{sh}", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", sh])
case("started_comp_alias", S13_NO_TRACKER, ["@bundle", "@in=sub", "completion", "zsh"])
case("started_comp_out_short", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", "bash", "-o", "comp.bash"])
case("started_comp_out_long", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", "zsh", "--output", "comp.zsh"])
case("started_comp_out_overwrite", json.dumps({".beads": "x", "sub/comp.fish": "old\n"}), ["@bundle", "@in=sub", "completions", "fish", "-o", "comp.fish"])
case("started_comp_out_missing_dir", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", "bash", "-o", "nope/comp.bash"])
case("started_comp_out_is_dir", json.dumps({".beads": "x", "sub/dir/.keep": ""}), ["@bundle", "@in=sub", "completions", "bash", "-o", "dir"])
case("started_comp_json_quiet", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", "bash", "--json", "-q"])
case("started_comp_tty", S13_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "completions", "fish"])
case("started_comp_toon", S13_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "completions", "fish"])
case("started_comp_missing_shell", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions"])
case("started_comp_bad_shell", S13_NO_TRACKER, ["@bundle", "@in=sub", "completions", "tcsh"])
