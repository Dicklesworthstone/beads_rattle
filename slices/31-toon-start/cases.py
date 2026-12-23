# S50: TOON and Rich terminal output for `init`, `history`, and `agents` (DISC-063).
S31_NO_TRACKER = json.dumps({".beads": "x", "sub/.keep": ""})


def s31_meta(path="issues.jsonl", kind="relative", protected=False, raw=None):
    obj = {"target": {"kind": kind, "path": path}, "protected": protected}
    if raw is not None:
        obj["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    return json.dumps(obj)


def s31_diff(cur, bak, name="issues.20260920_100000.jsonl", target="issues.jsonl"):
    files = {f".br_history__{name}": bak, f".br_history__{name}.meta.json": s31_meta(target)}
    if cur is not None:
        files[target] = cur
    return bundle(**files)


S31_HIST_MAIN = bundle(**{
    "issues.jsonl": "line1\nline2\nline3\n",
    "other.jsonl": "oth\n",
    ".br_history__issues.20260920_100000_123456789.jsonl": "old1\n",
    ".br_history__issues.20260920_100000_123456789.jsonl.meta.json": s31_meta("issues.jsonl", protected=False, raw=b"old1\n"),
    ".br_history__issues.20260919_080000.jsonl": "old2\n",
    ".br_history__issues.20260919_080000.jsonl.meta.json": s31_meta("issues.jsonl", protected=True, raw=b"old2\n"),
    ".br_history__issues.20260918_000000.jsonl": "legacy\n",
    ".br_history__other.20260921_000000.jsonl": "oth\n",
    ".br_history__other.20260921_000000.jsonl.meta.json": s31_meta("other.jsonl", protected=False, raw=b"oth\n"),
    ".br_history__issues.20260917_000000.jsonl": "badmeta\n",
    ".br_history__issues.20260917_000000.jsonl.meta.json": "{bad",
})

S31_V1 = "# Top\n\n<!-- br-agent-instructions-v1 -->\nb\n<!-- end-br-agent-instructions -->\n"
S31_V0 = "<!-- br-agent-instructions-v0 -->\nb\n<!-- end-br-agent-instructions -->\n"
S31_V2 = "<!-- br-agent-instructions-v2 -->\nb\n<!-- end-br-agent-instructions -->\n"
S31_LEGACY = "# Top\n\n<!-- bv-agent-instructions-v1 -->\nold\n<!-- end-bv-agent-instructions -->\n\n# Bot\n"

# ---- S50.1: Mode resolution & TOON output for init, history, agents
case("toons_init_toon_prefix", S31_NO_TRACKER, ["@bundle", "@in=sub", "@BR_OUTPUT_FORMAT=toon", "init", "--prefix", "My-Proj"])
case("toons_init_toon_existing_force", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "init", "--force"])
case("toons_init_tty_fmt_toon", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@BR_OUTPUT_FORMAT=toon", "init"])
case("toons_init_tty_toon_def", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TOON_DEFAULT_FORMAT=toon", "init"])
case("toons_init_tty_fmt_plain", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@BR_OUTPUT_FORMAT=plain", "init"])
case("toons_init_tty_fmt_text", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@BR_OUTPUT_FORMAT=text", "init"])
case("toons_init_tty_nocolor_empty", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@NO_COLOR=", "init"])
case("toons_init_tty_dumb_upper", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=DUMB", "init"])
case("toons_init_tty_unknown", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=unknown", "init"])
case("toons_init_tty_unknown_upper", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=UNKNOWN", "init"])
case("toons_init_tty_xterm256", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=xterm-256color", "init"])

case("toons_hist_list_toon_empty", ONE, ["@BR_OUTPUT_FORMAT=toon", "history", "list"])
case("toons_hist_list_toon_def", S31_HIST_MAIN, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "history", "list"])
case("toons_hist_list_tty_toon", S31_HIST_MAIN, ["@bundle", "@tty", "@BR_OUTPUT_FORMAT=toon", "history", "list"])
case("toons_hist_diff_toon_same", s31_diff("a\n", "a\n"), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_diff_toon_nonutf8", s31_diff("hex:ff00", "hex:fe"), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_restore_toon_custom", S31_HIST_MAIN, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "restore", "other.20260921_000000.jsonl", "--force"])
case("toons_hist_prune_toon_combo", S31_HIST_MAIN, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "history", "prune", "--keep", "2", "--older-than", "2", "--max-bytes", "10"])

case("toons_agents_tty_fmt_toon", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@BR_OUTPUT_FORMAT=toon", "agents"])
case("toons_agents_tty_toon_def", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TOON_DEFAULT_FORMAT=toon", "agents"])
case("toons_agents_tty_fmt_plain", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@BR_OUTPUT_FORMAT=plain", "agents"])
case("toons_agents_tty_unknown", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=unknown", "agents"])

# ---- S50.2: init Rich panel rendering
case("toons_init_tty_existing", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}),
     ["@bundle", "@tty", "init", "--prefix", "myp"])
case("toons_init_tty_existing_force", bundle(**{"issues.jsonl": ONE, "metadata.json": "{}\n", ".gitignore": "# mine\n"}),
     ["@bundle", "@tty", "init", "--force", "--prefix", "myp"])
case("toons_init_tty_long_prefix", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 80])
case("toons_init_tty_pad_77", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 51])
case("toons_init_tty_pad_78", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 52])
case("toons_init_tty_wide_cut", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 50 + "\u4e2d" + "b"])
case("toons_init_tty_wide_exact", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 49 + "\u4e2d" + "b"])
case("toons_init_tty_ctrl_prefix", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a\tb\nc"])

# ---- S50.3: history Rich rendering (list empty/table, diff, restore, prune)
case("toons_hist_list_tty_empty", ONE, ["@tty", "history", "list"])
case("toons_hist_bare_tty_empty", ONE, ["@tty", "history"])
case("toons_hist_list_tty_short", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": s31_meta("/tmp/x.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])
case("toons_hist_list_tty_unknown", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": s31_meta("/tmp/x.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "@TERM=unknown", "history", "list"])
case("toons_hist_list_tty_spaces", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": "{bad",
    ".br_history__b.20260919_100000.jsonl": "x\n",
    ".br_history__b.20260919_100000.jsonl.meta.json": s31_meta("/tmp/hello   world  wide\u4e2d\u6587\u65e5\u672c\u8a9e.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])
case("toons_hist_list_tty_long_ext", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__very_long_backup_stem_name_exceeding_forty_chars.20260920_100000_123456789.jsonl": "x" * 2048,
    ".br_history__very_long_backup_stem_name_exceeding_forty_chars.20260920_100000_123456789.jsonl.meta.json": s31_meta("/tmp/deep/nested/directory/path/with/many/segments/for/testing/target.jsonl", kind="absolute"),
    ".br_history__cjk_\u4e2d\u6587.20260919_080000.jsonl": "y",
    ".br_history__cjk_\u4e2d\u6587.20260919_080000.jsonl.meta.json": s31_meta("/tmp/ctrl\x07_\u4e2d\u6587.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])
case("toons_hist_list_tty_multi_wrap", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__issues.20260920_100000_123456789.jsonl": "a" * 1024,
    ".br_history__issues.20260920_100000_123456789.jsonl.meta.json": s31_meta("/tmp/alpha/beta/gamma/delta/epsilon/zeta/eta/issues.jsonl", kind="absolute"),
    ".br_history__short.20260919_080000.jsonl": "b",
    ".br_history__short.20260919_080000.jsonl.meta.json": s31_meta("/tmp/s.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])

case("toons_hist_diff_tty_same", s31_diff("a\n", "a\n"), ["@bundle", "@tty", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_diff_tty_nonutf8_diff", s31_diff("hex:ff00", "hex:fe"), ["@bundle", "@tty", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_diff_tty_nonutf8_same", s31_diff("hex:ff00", "hex:ff00"), ["@bundle", "@tty", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_diff_tty_unknown", s31_diff("a\n", "a\n"), ["@bundle", "@tty", "@TERM=unknown", "history", "diff", "issues.20260920_100000.jsonl"])
case("toons_hist_diff_tty_long_name", s31_diff("a\n", "b\n", name="x" * 70 + ".20260920_100000.jsonl"),
     ["@bundle", "@tty", "history", "diff", "x" * 70 + ".20260920_100000.jsonl"])

case("toons_hist_restore_tty_custom", S31_HIST_MAIN, ["@bundle", "@tty", "history", "restore", "other.20260921_000000.jsonl", "--force"])
case("toons_hist_restore_tty_unknown", s31_diff("cur\n", "bak\n"), ["@bundle", "@tty", "@TERM=unknown", "history", "restore", "issues.20260920_100000.jsonl", "--force"])

case("toons_hist_prune_tty_older", S31_HIST_MAIN, ["@bundle", "@tty", "history", "prune", "--keep", "2", "--older-than", "2"])
case("toons_hist_prune_tty_bytes", S31_HIST_MAIN, ["@bundle", "@tty", "history", "prune", "--keep", "2", "--max-bytes", "10"])
case("toons_hist_prune_tty_both", S31_HIST_MAIN, ["@bundle", "@tty", "history", "prune", "--keep", "2", "--older-than", "2", "--max-bytes", "10"])
case("toons_hist_prune_tty_unknown", S31_HIST_MAIN, ["@bundle", "@tty", "@TERM=unknown", "history", "prune", "--keep", "1"])

# ---- S50.4: agents Rich rendering
case("toons_agents_tty_v1", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_v0", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V0}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_v2", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V2}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_legacy", json.dumps({".beads": "x", "sub/AGENTS.md": S31_LEGACY}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_need", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_unreadable", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_symlink", json.dumps({".beads": "x", "sub/real.md": "hi\n", "sub/AGENTS.md": "link:real.md"}), ["@bundle", "@in=sub", "@tty", "agents"])
case("toons_agents_tty_dry_none", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_check_dry", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--check", "--dry-run"])
case("toons_agents_tty_dry_unreadable", json.dumps({".beads": "x", "sub/AGENTS.md": "hex:ff"}), ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_dry_legacy", json.dumps({".beads": "x", "sub/AGENTS.md": S31_LEGACY}), ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_dry_v0", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V0}), ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_dry_need", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_dry_v1", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents", "--dry-run"])
case("toons_agents_tty_add_dry_new", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--add", "--dry-run"])
case("toons_agents_tty_add_dry_exist", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--dry-run"])
case("toons_agents_tty_add_dry_legacy", json.dumps({".beads": "x", "sub/AGENTS.md": S31_LEGACY}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--dry-run"])
case("toons_agents_tty_add_force_new", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--add", "--force"])
case("toons_agents_tty_add_force_exist", json.dumps({".beads": "x", "sub/CLAUDE.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--force"])
case("toons_agents_tty_add_force_legacy", json.dumps({".beads": "x", "sub/AGENTS.md": S31_LEGACY}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--force"])
case("toons_agents_tty_add_current", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents", "--add"])
case("toons_agents_tty_add_abort", S31_NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--add"])
case("toons_agents_tty_remove_dry", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents", "--remove", "--dry-run"])
case("toons_agents_tty_remove_force", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents", "--remove", "--force"])
case("toons_agents_tty_remove_none", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents", "--remove"])
case("toons_agents_tty_update_dry", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V0}), ["@bundle", "@in=sub", "@tty", "agents", "--update", "--dry-run"])
case("toons_agents_tty_update_force_v0", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V0}), ["@bundle", "@in=sub", "@tty", "agents", "--update", "--force"])
case("toons_agents_tty_update_force_legacy", json.dumps({".beads": "x", "sub/AGENTS.md": S31_LEGACY}), ["@bundle", "@in=sub", "@tty", "agents", "--update", "--force"])
case("toons_agents_tty_update_uptodate", json.dumps({".beads": "x", "sub/AGENTS.md": S31_V1}), ["@bundle", "@in=sub", "@tty", "agents", "--update"])
case("toons_agents_tty_update_noblurb", json.dumps({".beads": "x", "sub/AGENTS.md": "# Hi\n"}), ["@bundle", "@in=sub", "@tty", "agents", "--update"])
