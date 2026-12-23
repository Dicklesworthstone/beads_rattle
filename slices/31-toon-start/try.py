import hashlib, json

NO_TRACKER = json.dumps({".beads": "x", "sub/.keep": ""})


def bundle(root=None, **files):
    items = {".beads/" + k.replace("__", "/"): v for k, v in files.items()}
    if root:
        items.update(root)
    return json.dumps(items)


def meta(path="issues.jsonl", kind="relative", protected=False):
    return json.dumps({"target": {"kind": kind, "path": path}, "protected": protected})


# 1. TERM=unknown (Rich layout, NO ANSI colors!)
case("init_tty_unknown", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=unknown", "init"])
case("init_tty_unknown_upper", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=UNKNOWN", "init"])
case("hist_list_tty_unknown", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": meta("/tmp/x.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "@TERM=unknown", "history", "list"])
case("agents_tty_unknown", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "@TERM=unknown", "agents"])

# 2. history list short target (shrinkable = [0, 0, 0, 3], excess = 8!)
case("hist_list_tty_short", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": meta("/tmp/x.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])

# 3. history list with spaces + tabs + wide chars + invalid metadata
case("hist_list_tty_spaces", bundle(**{
    "issues.jsonl": "a\n",
    ".br_history__a.20260920_100000.jsonl": "x\n",
    ".br_history__a.20260920_100000.jsonl.meta.json": "{bad",
    ".br_history__b.20260919_100000.jsonl": "x\n",
    ".br_history__b.20260919_100000.jsonl.meta.json": meta("/tmp/hello   world  wide\u4e2d\u6587\u65e5\u672c\u8a9e.jsonl", kind="absolute"),
}), ["@bundle", "@tty", "history", "list"])

# 4. Panel wide char right at cell 75->77 boundary (init prefix)
# Line is "[*] Issue prefix set to '" (25 cells) + prefix + "'" -> 76 - 25 = 51 cells left -> 50 'a' + '中' crosses 76!
case("init_tty_wide_cut", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 50 + "\u4e2d" + "b"])
case("init_tty_wide_exact", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a" * 49 + "\u4e2d" + "b"])
case("init_tty_ctrl_prefix", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a\tb\nc"])

# 5. agents --check --dry-run on tty & --add --dry-run on legacy
case("agents_tty_check_dry", NO_TRACKER, ["@bundle", "@in=sub", "@tty", "agents", "--check", "--dry-run"])
case("agents_tty_add_dry_legacy", json.dumps({
    ".beads": "x",
    "sub/AGENTS.md": "<!-- bv-agent-instructions-v1 -->\nold\n<!-- end-bv-agent-instructions -->\n"
}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--dry-run"])
case("agents_tty_add_force_legacy", json.dumps({
    ".beads": "x",
    "sub/AGENTS.md": "<!-- bv-agent-instructions-v1 -->\nold\n<!-- end-bv-agent-instructions -->\n"
}), ["@bundle", "@in=sub", "@tty", "agents", "--add", "--force"])
