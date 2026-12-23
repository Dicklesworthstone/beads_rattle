# S29: slice 09 (`label list/add/remove/rename`, `q`, `defer`, `undefer`, `delete`).
# Every case name starts with `labelled_`.

# ---- Shared fixtures
L_SET = jsonl(
    issue("a-1", labels=["b", "a"]),
    issue("a-2", labels=["a"]),
    issue("a-3", labels=["Z", "a:b", "9_-"], status="closed", closed_at=T),
    issue("a-4", labels=["tomb"], status="tombstone", closed_at=T),
    issue("a-5", labels=["wisp"], ephemeral=True),
    issue("a-6"),
    issue("a-1.2", labels=["child"]),
)
L_UNSORT = jsonl(issue("a-2", labels=["x"]), issue("a-1"))
L_UNSORT_TOMB = jsonl(issue("a-2", labels=["x"]), issue("a-1"), issue("a-3", status="tombstone", closed_at=T))
L_WISP = jsonl(issue("a-1", labels=["x"]), issue("a-2", ephemeral=True))
L_FUTURE = jsonl(issue("a-1", created_at="2030-01-01T00:00:00Z", updated_at="2030-01-01T00:00:00Z", labels=["old"]))
L_63 = jsonl(issue("a-1", labels=[f"l{i}" for i in range(63)]))
L_64 = jsonl(issue("a-1", labels=[f"l{i}" for i in range(64)]))

# ---- 1. label list [ISSUE]
for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_ll_all_{how}", L_SET, ["label", "list", *fl])
    case(f"labelled_ll_all_{how}_nodb", L_SET, ["label", "list", *fl, "--no-db"])
    case(f"labelled_ll_all_{how}_empty", "", ["label", "list", *fl])
    case(f"labelled_ll_all_{how}_none", ONE, ["label", "list", *fl])
    case(f"labelled_ll_all_{how}_one", jsonl(issue("a-1", labels=["only"])), ["label", "list", *fl])
    case(f"labelled_ll_all_{how}_quiet", L_SET, ["label", "list", *fl, "-q"])
    case(f"labelled_ll_issue_{how}", L_SET, ["label", "list", "a-1", *fl])
    case(f"labelled_ll_issue_{how}_nodb", L_SET, ["label", "list", "a-1", *fl, "--no-db"])
    case(f"labelled_ll_issue_{how}_none", L_SET, ["label", "list", "a-6", *fl])
    case(f"labelled_ll_issue_{how}_tomb", L_SET, ["label", "list", "a-4", *fl])
    case(f"labelled_ll_issue_{how}_quiet", L_SET, ["label", "list", "a-1", *fl, "-q"])
case("labelled_ll_issue_upper", L_SET, ["label", "list", "A-1", "--json"])
case("labelled_ll_issue_dot", L_SET, ["label", "list", "a-1.2", "--json"])
case("labelled_ll_issue_closed", L_SET, ["label", "list", "a-3", "--json"])
case("labelled_ll_issue_miss", L_SET, ["label", "list", "a-9", "--json"])
case("labelled_ll_issue_wisp", L_SET, ["label", "list", "a-5", "--json"])
case("labelled_ll_part", jsonl(issue("a-xyz", labels=["x"])), ["label", "list", "xyz", "--json"])
case("labelled_ll_bad_line", ONE + "{\n", ["label", "list", "--json"])
case("labelled_ll_toon", L_SET, ["@BR_OUTPUT_FORMAT=toon", "label", "list"])
case("labelled_ll_env_json", L_SET, ["@BR_OUTPUT_FORMAT=json", "label", "list"])
case("labelled_ll_tty", L_SET, ["@tty", "label", "list"])
case("labelled_ll_tty_nocolor", L_SET, ["@tty", "@NO_COLOR=1", "label", "list"])
case("labelled_ll_tty_dumb", L_SET, ["@tty", "@TERM=dumb", "label", "list"])
case("labelled_ll_issue_tty", L_SET, ["@tty", "label", "list", "a-1"])
case("labelled_ll_issue_route", bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"b-","path":"other"}\n'}),
     ["@bundle", "label", "list", "a-1", "--json"])
case("labelled_ll_all_route", bundle(**{"issues.jsonl": L_SET, "routes.jsonl": '{"prefix":"b-","path":"other"}\n'}),
     ["@bundle", "label", "list", "--json"])
case("labelled_ll_robot", L_SET, ["label", "list", "--robot"])
case("labelled_ll_extra", L_SET, ["label", "list", "a-1", "a-2", "--json"])

# ---- 2. label add
for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_la_one_{how}", L_SET, ["label", "add", "a-1", "new1", *fl])
    case(f"labelled_la_exists_{how}", L_SET, ["label", "add", "a-1", "a", *fl])
    case(f"labelled_la_multi_{how}", L_SET, ["label", "add", "a-1", "a-2", "-l", "x,y", *fl])
    case(f"labelled_la_quiet_{how}", L_SET, ["label", "add", "a-1", "new1", *fl, "-q"])
case("labelled_la_pos_two_ids", L_SET, ["label", "add", "a-1", "a-2", "--json"])
case("labelled_la_pos_two_ids_lbl", L_SET, ["label", "add", "a-1", "a-2", "tag1", "--json"])
case("labelled_la_pos_upper_lbl", L_SET, ["label", "add", "a-1", "A-2", "tag1", "--json"])
case("labelled_la_pos_two_lbls", L_SET, ["label", "add", "a-1", "foo", "bar", "--json"])
case("labelled_la_flag_trim", L_SET, ["label", "add", "a-1", "-l", "  p:1 , , q_2  ", "-l", "r-3", "--json"])
case("labelled_la_upper_id", L_SET, ["label", "add", "A-1", "new1", "--json"])
case("labelled_la_dot_id", L_SET, ["label", "add", "a-1.2", "new1", "--json"])
case("labelled_la_dup_id", L_SET, ["label", "add", "a-1", "a-1", "new1", "--json"])
case("labelled_la_dup_lbl", L_SET, ["label", "add", "a-1", "-l", "new1,new1", "--json"])
case("labelled_la_closed", L_SET, ["label", "add", "a-3", "new1", "--json"])
case("labelled_la_unsort", L_UNSORT, ["label", "add", "a-1", "new1", "--json"])
case("labelled_la_unsort_tomb", L_UNSORT_TOMB, ["label", "add", "a-1", "new1", "--json"])
case("labelled_la_nodb", L_UNSORT, ["label", "add", "a-1", "new1", "--no-db", "--json"])
case("labelled_la_noop_wisp_nodb", L_WISP, ["label", "add", "a-1", "x", "--no-db", "--json"])
case("labelled_la_mut_wisp_nodb", L_WISP, ["label", "add", "a-1", "y", "--no-db", "--json"])
case("labelled_la_clock", ONE, ["@clock=1790000000.123456789", "label", "add", "a-1", "x", "--json"])
case("labelled_la_future", L_FUTURE, ["label", "add", "a-1", "new1", "--json"])
case("labelled_la_63_plus_1", L_63, ["label", "add", "a-1", "x", "--json"])
case("labelled_la_64_exists", L_64, ["label", "add", "a-1", "l0", "--json"])
case("labelled_la_64_new", L_64, ["label", "add", "a-1", "extra", "--json"])
case("labelled_la_len50", ONE, ["label", "add", "a-1", "a" * 50, "--json"])
case("labelled_la_len51", ONE, ["label", "add", "a-1", "a" * 51, "--json"])
case("labelled_la_bad_char", ONE, ["label", "add", "a-1", "bad!", "--json"])
case("labelled_la_bad_space", ONE, ["label", "add", "a-1", "a b", "--json"])
case("labelled_la_empty_flag", ONE, ["label", "add", "a-1", "-l", " , ", "--json"])
case("labelled_la_no_args", ONE, ["label", "add", "--json"])
case("labelled_la_no_args_nodb", ONE, ["label", "add", "--no-db", "--json"])
case("labelled_la_one_arg", ONE, ["label", "add", "a-1", "--json"])
case("labelled_la_flag_no_id", ONE, ["label", "add", "-l", "x", "--json"])
case("labelled_la_miss", ONE, ["label", "add", "a-9", "x", "--json"])
case("labelled_la_tomb", L_SET, ["label", "add", "a-4", "x", "--json"])
case("labelled_la_wisp", L_SET, ["label", "add", "a-5", "x", "--json"])
case("labelled_la_part", jsonl(issue("a-xyz")), ["label", "add", "xyz", "x", "--json"])
case("labelled_la_no_flush", ONE, ["label", "add", "a-1", "x", "--no-auto-flush", "--json"])
case("labelled_la_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "label", "add", "a-1", "x"])
case("labelled_la_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "label", "add", "a-1", "x"])
case("labelled_la_tty", ONE, ["@tty", "label", "add", "a-1", "x"])
case("labelled_la_tty_nocolor", ONE, ["@tty", "@NO_COLOR=1", "label", "add", "a-1", "x"])
case("labelled_la_policy", bundle(**{"issues.jsonl": ONE, "policy.yaml": "a: 1\n"}), ["@bundle", "label", "add", "a-1", "x", "--json"])
case("labelled_la_db_clean", stored("clean", ONE), ["@bundle", "label", "add", "a-1", "x", "--json"])
case("labelled_la_db_dirty", stored("dirty", ONE), ["@bundle", "label", "add", "a-1", "x", "--json"])
case("labelled_la_bad_line", ONE + "{\n", ["label", "add", "a-1", "x", "--json"])

# ---- 3. label remove
for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_lr_one_{how}", L_SET, ["label", "remove", "a-1", "a", *fl])
    case(f"labelled_lr_miss_lbl_{how}", L_SET, ["label", "remove", "a-1", "nope", *fl])
    case(f"labelled_lr_multi_{how}", L_SET, ["label", "remove", "a-1", "a-2", "-l", "a,b", *fl])
    case(f"labelled_lr_quiet_{how}", L_SET, ["label", "remove", "a-1", "a", *fl, "-q"])
case("labelled_lr_pos_two_ids", L_SET, ["label", "remove", "a-1", "a-2", "--json"])
case("labelled_lr_pos_two_ids_lbl", L_SET, ["label", "remove", "a-1", "a-2", "a", "--json"])
case("labelled_lr_upper_id", L_SET, ["label", "remove", "A-1", "a", "--json"])
case("labelled_lr_dup_id", L_SET, ["label", "remove", "a-1", "a-1", "a", "--json"])
case("labelled_lr_nodb", L_UNSORT, ["label", "remove", "a-2", "x", "--no-db", "--json"])
case("labelled_lr_noop_wisp_nodb", L_WISP, ["label", "remove", "a-1", "nope", "--no-db", "--json"])
case("labelled_lr_mut_wisp_nodb", L_WISP, ["label", "remove", "a-1", "x", "--no-db", "--json"])
case("labelled_lr_future", L_FUTURE, ["label", "remove", "a-1", "old", "--json"])
case("labelled_lr_bad_lbl", L_SET, ["label", "remove", "a-1", "bad!", "--json"])
case("labelled_lr_no_args", L_SET, ["label", "remove", "--json"])
case("labelled_lr_miss_id", L_SET, ["label", "remove", "a-9", "a", "--json"])
case("labelled_lr_tomb", L_SET, ["label", "remove", "a-4", "tomb", "--json"])
case("labelled_lr_wisp", L_SET, ["label", "remove", "a-5", "wisp", "--json"])
case("labelled_lr_part", jsonl(issue("a-xyz", labels=["x"])), ["label", "remove", "xyz", "x", "--json"])
case("labelled_lr_tty", L_SET, ["@tty", "label", "remove", "a-1", "a"])
case("labelled_lr_bad_line", ONE + "{\n", ["label", "remove", "a-1", "a", "--json"])

# ---- 4. label rename
for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_lren_one_{how}", L_SET, ["label", "rename", "b", "beta", *fl])
    case(f"labelled_lren_two_{how}", L_SET, ["label", "rename", "a", "alpha", *fl])
    case(f"labelled_lren_zero_{how}", L_SET, ["label", "rename", "nope", "alpha", *fl])
    case(f"labelled_lren_same_{how}", L_SET, ["label", "rename", "a", "a", *fl])
    case(f"labelled_lren_quiet_{how}", L_SET, ["label", "rename", "a", "alpha", *fl, "-q"])
case("labelled_lren_overlap", L_SET, ["label", "rename", "a", "b", "--json"])
case("labelled_lren_tomb_skip", L_SET, ["label", "rename", "tomb", "newtomb", "--json"])
case("labelled_lren_wisp_skip", L_SET, ["label", "rename", "wisp", "newwisp", "--json"])
case("labelled_lren_keeps_lt", bundle(**{"issues.jsonl": L_SET, "last-touched": "a-6\nunknown\n"}),
     ["@bundle", "label", "rename", "b", "beta", "--json"])
case("labelled_lren_nodb", L_UNSORT, ["label", "rename", "x", "y", "--no-db", "--json"])
case("labelled_lren_noop_wisp_nodb", L_WISP, ["label", "rename", "nope", "y", "--no-db", "--json"])
case("labelled_lren_mut_wisp_nodb", L_WISP, ["label", "rename", "x", "y", "--no-db", "--json"])
case("labelled_lren_future", L_FUTURE, ["label", "rename", "old", "new", "--json"])
case("labelled_lren_bad_old", L_SET, ["label", "rename", "bad!", "ok", "--json"])
case("labelled_lren_bad_new", L_SET, ["label", "rename", "a", "bad!", "--json"])
case("labelled_lren_no_flush", L_SET, ["label", "rename", "a", "b", "--no-auto-flush", "--json"])
case("labelled_lren_toon", L_SET, ["@BR_OUTPUT_FORMAT=toon", "label", "rename", "a", "alpha"])
case("labelled_lren_tty", L_SET, ["@tty", "label", "rename", "a", "alpha"])
case("labelled_lren_tty_nocolor", L_SET, ["@tty", "@NO_COLOR=1", "label", "rename", "a", "alpha"])
case("labelled_lren_one_arg", L_SET, ["label", "rename", "a", "--json"])
case("labelled_lren_bad_line", ONE + "{\n", ["label", "rename", "a", "b", "--json"])

# ---- 5. q (quick capture)
def q_id(title, nonce=0, size=3, prefix="zz", at=NOW * 10**9):
    fields = (title.encode(), b"", b"", str(at).encode(), str(nonce).encode())
    seed = b"".join(b"%d:%s" % (len(f), f) for f in fields)
    n = int.from_bytes(hashlib.sha256(seed).digest()[:8], "big")
    out = []
    for _ in range(size):
        d = n % 36
        out.append(chr(48 + d if d < 10 else 87 + d))
        n //= 36
    return f"{prefix}-{''.join(reversed(out))}"

Q_TEN = jsonl(*(issue(q_id("Hi", n)) for n in range(10)))
for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_q_plain_{how}", ONE, ["q", "Quick", "task", *fl])
    case(f"labelled_q_quiet_{how}", ONE, ["q", "Quick", *fl, "-q"])
    case(f"labelled_q_nodb_{how}", L_UNSORT, ["q", "Quick", *fl, "--no-db"])
case("labelled_q_empty_file", "", ["q", "First", "--json"])
case("labelled_q_trim_title", ONE, ["q", "  spaced  ", "  words  ", "--json"])
case("labelled_q_all_opts", ONE, ["q", "Full", "-p", "P1", "-t", "BUG", "-l", "b,a, b", "-d", "body text", "-e", "45", "--actor", "zoe", "--json"])
case("labelled_q_body_alias", ONE, ["q", "Hi", "--body", "-dash desc", "--json"])
case("labelled_q_desc_empty", ONE, ["q", "Hi", "-d", "", "--json"])
case("labelled_q_prio_0", ONE, ["q", "Hi", "-p", "0", "--json"])
case("labelled_q_prio_p4", ONE, ["q", "Hi", "-p", "p4", "--json"])
case("labelled_q_prio_bad", ONE, ["q", "Hi", "-p", "9", "--json"])
case("labelled_q_type_custom", ONE, ["q", "Hi", "-t", "Spike", "--json"])
case("labelled_q_type_51", ONE, ["q", "Hi", "-t", "t" * 51, "--json"])
case("labelled_q_type_wide", ONE, ["q", "Hi", "-t", "\u00e9", "--json"])
case("labelled_q_est_0", ONE, ["q", "Hi", "-e", "0", "--json"])
case("labelled_q_est_max", ONE, ["q", "Hi", "-e", "525960", "--json"])
case("labelled_q_est_over", ONE, ["q", "Hi", "-e", "525961", "--json"])
case("labelled_q_est_neg", ONE, ["q", "Hi", "-e=-5", "--json"])
case("labelled_q_est_clap_neg", ONE, ["q", "Hi", "-e", "-5", "--json"])
case("labelled_q_lbl_skip_bad", ONE, ["q", "Hi", "-l", "ok,bad!,bad space", "-l", "ok,two", "--json"])
case("labelled_q_lbl_all_bad", ONE, ["q", "Hi", "-l", "bad!,also bad", "--json"])
case("labelled_q_lbl_65", ONE, ["q", "Hi", "-l", ",".join(f"l{i}" for i in range(65)), "--json"])
case("labelled_q_title_esc", ONE, ["q", 'a"b\\c \t\x01\x7f \u00e9', "--json"])
case("labelled_q_title_500", ONE, ["q", "t" * 500, "--json"])
case("labelled_q_title_501", ONE, ["q", "t" * 501, "--json"])
case("labelled_q_no_title", ONE, ["q", "--json"])
case("labelled_q_no_title_nodb", ONE, ["q", "--no-db", "--json"])
case("labelled_q_blank_title", ONE, ["q", "   ", "--json"])
case("labelled_q_clock", ONE, ["@clock=1790000000.123456789", "q", "Hi", "--json"])
case("labelled_q_env_user", ONE, ["@USER=u1", "q", "Hi", "--json"])
case("labelled_q_env_actor", ONE, ["@BD_ACTOR=u0", "@USER=u1", "q", "Hi", "--json"])
case("labelled_q_nocfg_tomb", bundle(**{"issues.jsonl": jsonl(issue("a-1", status="tombstone", closed_at=T), issue("b-1")), "config.yaml": ""}),
     ["@bundle", "q", "Hi", "--json"])
case("labelled_q_taken_ten", Q_TEN, ["q", "Hi", "--json"])
case("labelled_q_parent", ONE, ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_parent_upper", jsonl(issue("a-1"), issue("a-1.3")), ["q", "Sub", "--parent", " A-1 ", "--json"])
case("labelled_q_parent_closed", jsonl(issue("a-1", status="closed", closed_at=T)), ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_parent_tomb_child", jsonl(issue("a-1"), issue("a-1.4", status="tombstone", closed_at=T)), ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_parent_grand", jsonl(issue("a-1"), issue("a-1.4.2")), ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_parent_miss", ONE, ["q", "Sub", "--parent", "a-9", "--json"])
case("labelled_q_parent_tomb", jsonl(issue("a-1", status="tombstone", closed_at=T)), ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_parent_wisp", L_WISP, ["q", "Sub", "--parent", "a-2", "--json"])
case("labelled_q_parent_part", jsonl(issue("a-xyz")), ["q", "Sub", "--parent", "xyz", "--json"])
case("labelled_q_child_max", jsonl(issue("a-1"), issue("a-1.4294967295")), ["q", "Sub", "--parent", "a-1", "--json"])
case("labelled_q_prefix_wisp", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: b-wisp\n"}), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_wisp_nodb", L_WISP, ["q", "Hi", "--no-db", "--json"])
case("labelled_q_cfg_priority", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 1\n"}), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_cfg_type", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_type: bug\n"}), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_cfg_hash", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nmin_hash_length: 5\n"}), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_no_flush", ONE, ["q", "Hi", "--no-auto-flush", "--json"])
case("labelled_q_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "q", "Hi"])
case("labelled_q_toon_def", ONE, ["@TOON_DEFAULT_FORMAT=toon", "q", "Hi"])
case("labelled_q_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "q", "Hi"])
case("labelled_q_tty", ONE, ["@tty", "q", "Hi"])
case("labelled_q_tty_nocolor", ONE, ["@tty", "@NO_COLOR=1", "q", "Hi"])
case("labelled_q_tty_dumb", ONE, ["@tty", "@TERM=dumb", "q", "Hi"])
case("labelled_q_db_clean", stored("clean", ONE), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_db_dirty", stored("dirty", ONE), ["@bundle", "q", "Hi", "--json"])
case("labelled_q_bad_line", ONE + "{\n", ["q", "Hi", "--json"])

# ---- 6. defer and undefer
D_SET = jsonl(
    issue("a-1"),
    issue("a-2", status="deferred"),
    issue("a-3", status="deferred", defer_until="2027-01-01T00:00:00Z"),
    issue("a-4", status="closed", closed_at=T),
    issue("a-5", status="tombstone", closed_at=T),
    issue("a-6", defer_until="2027-01-01T00:00:00Z"),
    issue("a-7", status="in_progress", defer_until="2027-01-01T00:00:00Z"),
    issue("a-8", status="closed", closed_at=T, defer_until="2027-01-01T00:00:00Z"),
    issue("a-9", status="tombstone", closed_at=T, defer_until="2027-01-01T00:00:00Z"),
)
D_WISP = jsonl(issue("a-1"), issue("a-2", status="deferred"), issue("a-3", ephemeral=True))
for how, fl in (("json", ["--json"]), ("robot", ["--robot"]), ("text", [])):
    case(f"labelled_def_indef_{how}", D_SET, ["defer", "a-1", *fl])
    case(f"labelled_def_until_{how}", D_SET, ["defer", "a-1", "--until", "2027-05-01", *fl])
    case(f"labelled_def_mix_{how}", D_SET, ["defer", "a-1", "a-2", "a-4", "a-5", *fl])
    case(f"labelled_def_quiet_{how}", D_SET, ["defer", "a-1", *fl, "-q"])
for name, until in (
    ("rfc_z", "2027-01-02T03:04:05Z"),
    ("rfc_off", "2027-01-02T05:04:05+02:00"),
    ("rfc_off00", "2027-01-02T05:04:05+02:00:00"),
    ("rfc_off01", "2027-01-02T05:04:05+02:00:01"),
    ("rfc_frac", "2027-01-02T03:04:05.5Z"),
    ("rfc_neg_off", "2027-01-01T22:00:00-03:00"),
    ("y0000", "0000-01-01"),
    ("y9999", "9999-12-31T23:59:59Z"),
    ("rel_m", "+30m"),
    ("rel_h", "+2h"),
    ("rel_d", "+3d"),
    ("rel_w", "+1w"),
    ("rel_neg", "-2h"),
    ("rel_zero", "+0m"),
    ("today", "today"),
    ("yesterday", "yesterday"),
    ("tomorrow", "tomorrow"),
    ("next_week", "next-week"),
    ("nextweek", "  NextWeek  "),
    ("bad", "bogus"),
    ("bad_unit", "+2x"),
    ("over_w", "+100000000w"),
    ("over_y", "+3000000d"),
    ("under_y", "-1000000d"),
    ("short_date", "2027-1-5"),
):
    case(f"labelled_def_u_{name}", ONE, ["defer", "a-1", f"--until={until}", "--json"])
case("labelled_def_clock_today", ONE, ["@clock=1790000000.123456789", "defer", "a-1", "--until", "today", "--json"])
case("labelled_def_clock_rel", ONE, ["@clock=1790000000.123456789", "defer", "a-1", "--until", "+2h", "--json"])
case("labelled_def_same_until_skip", D_SET, ["defer", "a-3", "--until", "2027-01-01T02:00:00+02:00", "--json"])
case("labelled_def_change_until", D_SET, ["defer", "a-3", "--until", "2027-06-01", "--json"])
case("labelled_def_clear_until", D_SET, ["defer", "a-3", "--json"])
case("labelled_def_open_same_until", D_SET, ["defer", "a-6", "--until", "2027-01-01T00:00:00Z", "--json"])
case("labelled_def_all_skip", bundle(**{"issues.jsonl": D_SET, "last-touched": "a-1\nunknown\n"}),
     ["@bundle", "defer", "a-2", "a-4", "--json"])
case("labelled_def_tc", D_SET, ["defer", "a-1", "a-6", "--transition-comment", "  hold on  ", "--actor", "ann", "--json"])
case("labelled_def_tc_dash", ONE, ["defer", "a-1", "--transition-comment", "-hold", "--json"])
case("labelled_def_tc_blank", ONE, ["defer", "a-1", "--transition-comment", "   ", "--json"])
case("labelled_def_tc_blank_skip", D_SET, ["defer", "a-4", "--transition-comment", "   ", "--json"])
case("labelled_def_tc_same_status", D_SET, ["defer", "a-3", "--until", "2027-06-01", "--transition-comment", "later", "--json"])
case("labelled_def_attr", ONE, ["defer", "a-1", "--agent-name", "a", "--harness", "h", "--model", "m", "--json"])
case("labelled_def_upper", ONE, ["defer", "A-1", "--json"])
case("labelled_def_dup_mut", ONE, ["defer", "a-1", "a-1", "--json"])
case("labelled_def_dup_skip", D_SET, ["defer", "a-4", "a-4", "--json"])
case("labelled_def_future", L_FUTURE, ["defer", "a-1", "--json"])
case("labelled_def_miss", ONE, ["defer", "a-9", "--json"])
case("labelled_def_wisp", D_WISP, ["defer", "a-3", "--json"])
case("labelled_def_part", jsonl(issue("a-xyz")), ["defer", "xyz", "--json"])
case("labelled_def_no_ids", ONE, ["defer", "--json"])
case("labelled_def_no_ids_nodb", ONE, ["defer", "--no-db", "--json"])
case("labelled_def_bad_until_nodb", ONE, ["defer", "a-1", "--until", "bogus", "--no-db", "--json"])
case("labelled_def_nodb", L_UNSORT, ["defer", "a-2", "--no-db", "--json"])
case("labelled_def_wisp_nodb", D_WISP, ["defer", "a-1", "--no-db", "--json"])
case("labelled_def_skip_wisp_nodb", D_WISP, ["defer", "a-2", "--no-db", "--json"])
case("labelled_def_no_flush", ONE, ["defer", "a-1", "--no-auto-flush", "--json"])
case("labelled_def_robot_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1", "--robot"])
case("labelled_def_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "defer", "a-1"])
case("labelled_def_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "defer", "a-1"])
case("labelled_def_tty", ONE, ["@tty", "defer", "a-1"])
case("labelled_def_tty_nocolor", ONE, ["@tty", "@NO_COLOR=1", "defer", "a-1"])
case("labelled_def_title_esc", jsonl(issue("a-1", title="a\tb\nc\x1b[1m\x7f\u00e9")), ["defer", "a-1"])
case("labelled_def_policy", bundle(**{"issues.jsonl": ONE, "policy.yaml": "a: 1\n"}), ["@bundle", "defer", "a-1", "--json"])
case("labelled_def_db_clean", stored("clean", ONE), ["@bundle", "defer", "a-1", "--json"])
case("labelled_def_db_dirty", stored("dirty", ONE), ["@bundle", "defer", "a-1", "--json"])
case("labelled_def_bad_line", ONE + "{\n", ["defer", "a-1", "--json"])

# undefer
for how, fl in (("json", ["--json"]), ("robot", ["--robot"]), ("text", [])):
    case(f"labelled_undef_one_{how}", D_SET, ["undefer", "a-3", *fl])
    case(f"labelled_undef_mix_{how}", D_SET, ["undefer", "a-2", "a-6", "a-7", "a-1", "a-4", "a-8", "a-9", *fl])
    case(f"labelled_undef_quiet_{how}", D_SET, ["undefer", "a-2", *fl, "-q"])
case("labelled_undef_tc_def", D_SET, ["undefer", "a-2", "--transition-comment", "back", "--actor", "ann", "--json"])
case("labelled_undef_tc_open", D_SET, ["undefer", "a-6", "--transition-comment", "   ", "--json"])
case("labelled_undef_tc_mix", D_SET, ["undefer", "a-6", "a-2", "--transition-comment", "back", "--json"])
case("labelled_undef_tc_blank_def", D_SET, ["undefer", "a-2", "--transition-comment", "   ", "--json"])
case("labelled_undef_attr", D_SET, ["undefer", "a-2", "--agent-name", "a", "--harness", "h", "--model", "m", "--json"])
case("labelled_undef_all_skip", bundle(**{"issues.jsonl": D_SET, "last-touched": "a-2\nunknown\n"}),
     ["@bundle", "undefer", "a-1", "a-8", "--json"])
case("labelled_undef_dup_mut", D_SET, ["undefer", "a-2", "a-2", "--json"])
case("labelled_undef_dup_skip", D_SET, ["undefer", "a-1", "a-1", "--json"])
case("labelled_undef_future", jsonl(issue("a-1", status="deferred", created_at="2030-01-01T00:00:00Z", updated_at="2030-01-01T00:00:00Z")),
     ["undefer", "a-1", "--json"])
case("labelled_undef_miss", D_SET, ["undefer", "a-99", "--json"])
case("labelled_undef_wisp", D_WISP, ["undefer", "a-3", "--json"])
case("labelled_undef_part", jsonl(issue("a-xyz", status="deferred")), ["undefer", "xyz", "--json"])
case("labelled_undef_no_ids", D_SET, ["undefer", "--json"])
case("labelled_undef_no_ids_nodb", D_SET, ["undefer", "--no-db", "--json"])
case("labelled_undef_nodb", jsonl(issue("a-2", status="deferred"), issue("a-1")), ["undefer", "a-2", "--no-db", "--json"])
case("labelled_undef_wisp_nodb", D_WISP, ["undefer", "a-2", "--no-db", "--json"])
case("labelled_undef_skip_wisp_nodb", D_WISP, ["undefer", "a-1", "--no-db", "--json"])
case("labelled_undef_no_flush", D_SET, ["undefer", "a-2", "--no-auto-flush", "--json"])
case("labelled_undef_toon", D_SET, ["@BR_OUTPUT_FORMAT=toon", "undefer", "a-2"])
case("labelled_undef_tty", D_SET, ["@tty", "undefer", "a-2"])
case("labelled_undef_tty_nocolor", D_SET, ["@tty", "@NO_COLOR=1", "undefer", "a-2"])
case("labelled_undef_title_esc", jsonl(issue("a-1", status="deferred", title="a\tb\x1b[1m")), ["undefer", "a-1"])
case("labelled_undef_bad_line", ONE + "{\n", ["undefer", "a-1", "--json"])

# ---- 7. delete
DEL_CHAIN = jsonl(
    issue("a-1", labels=["x", "y"]),
    issue("a-2", dependencies=[dep("a-2", "a-1")]),
    issue("a-3", dependencies=[dep("a-3", "a-2")]),
    issue("a-4", dependencies=[dep("a-4", "a-1", kind="related")]),
)
DEL_PC = jsonl(
    issue("a-1"),
    issue("a-2", dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", dependencies=[dep("a-3", "a-2", kind="blocks")]),
    issue("a-4", dependencies=[dep("a-4", "a-1", kind="conditional-blocks")]),
    issue("a-5", dependencies=[dep("a-5", "a-1", kind="waits-for")]),
)
DEL_LINK2 = jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]))
DEL_CYC = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", dependencies=[dep("a-2", "a-1")]))
DEL_CLOSED = jsonl(issue("a-1", status="closed", closed_at=T, close_reason="done", closed_by_session="s1",
                         bypassed_policy=True, bypass_reason="ok", policy_gates_fired=["g1"]))
DEL_TOMBS = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2")]),
    issue("a-2", status="tombstone", closed_at=T, labels=["t1"]),
    issue("a-3", status="tombstone", closed_at=T),
)

for how, fl in (("json", ["--json"]), ("text", [])):
    case(f"labelled_del_one_{how}", ONE, ["delete", "a-1", *fl])
    case(f"labelled_del_prev_direct_{how}", DEL_LINK2, ["delete", "a-1", *fl])
    case(f"labelled_del_prev_trans_{how}", DEL_CHAIN, ["delete", "a-1", *fl])
    case(f"labelled_del_dry_{how}", DEL_CHAIN, ["delete", "a-3", "--dry-run", *fl])
    case(f"labelled_del_dry_casc_{how}", DEL_CHAIN, ["delete", "a-1", "--cascade", "--dry-run", *fl])
    case(f"labelled_del_dry_force_{how}", DEL_CHAIN, ["delete", "a-1", "--force", "--dry-run", *fl])
    case(f"labelled_del_force_{how}", DEL_CHAIN, ["delete", "a-1", "--force", *fl])
    case(f"labelled_del_casc_{how}", DEL_CHAIN, ["delete", "a-1", "--cascade", *fl])
    case(f"labelled_del_hard_one_{how}", jsonl(issue("a-1", labels=["x", "y"]), issue("a-2", dependencies=[dep("a-2", "a-1")])),
         ["delete", "a-1", "--force", "--hard", *fl])
    case(f"labelled_del_purge_none_{how}", ONE, ["delete", "--hard", *fl])
    case(f"labelled_del_purge_dry_none_{how}", ONE, ["delete", "--hard", "--dry-run", *fl])
    case(f"labelled_del_purge_two_{how}", DEL_TOMBS, ["delete", "--hard", *fl])
    case(f"labelled_del_purge_dry_two_{how}", DEL_TOMBS, ["delete", "--hard", "--dry-run", *fl])
    case(f"labelled_del_quiet_{how}", ONE, ["delete", "a-1", *fl, "-q"])

case("labelled_del_reason", ONE, ["delete", "a-1", "--reason", "obsolete", "--actor", "ann", "--json"])
case("labelled_del_reason_empty", ONE, ["delete", "a-1", "--reason", "", "--json"])
case("labelled_del_closed_bypass", DEL_CLOSED, ["delete", "a-1", "--json"])
case("labelled_del_unsort", jsonl(issue("a-2"), issue("a-1")), ["delete", "a-2", "--json"])
case("labelled_del_related_only", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1", kind="related")])),
     ["delete", "a-1", "--json"])
case("labelled_del_pc_parent", DEL_PC, ["delete", "a-1", "--json"])
case("labelled_del_pc_child", DEL_PC, ["delete", "a-2", "--json"])
case("labelled_del_prev_wins_dry", DEL_CHAIN, ["delete", "a-1", "--dry-run", "--json"])
case("labelled_del_cyc_prev", DEL_CYC, ["delete", "a-1", "--json"])
case("labelled_del_cyc_casc", DEL_CYC, ["delete", "a-1", "--cascade", "--json"])
case("labelled_del_tomb_dep_prev", jsonl(issue("a-1"), issue("a-2", status="tombstone", closed_at=T, dependencies=[dep("a-2", "a-1")])),
     ["delete", "a-1", "--json"])
case("labelled_del_tomb_noop_lt", bundle(**{"issues.jsonl": jsonl(issue("a-2", status="tombstone", closed_at=T)), "last-touched": "a-2\nunknown\n"}),
     ["@bundle", "delete", "a-2", "--json"])
case("labelled_del_tomb_with_dep", bundle(**{"issues.jsonl": jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind="related")]),
                                                                   issue("a-2", status="tombstone", closed_at=T)), "last-touched": "a-2\nunknown\n"}),
     ["@bundle", "delete", "a-2", "--json"])
case("labelled_del_keeps_other_lt", bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2")), "last-touched": "a-2\nunknown\n"}),
     ["@bundle", "delete", "a-1", "--json"])
case("labelled_del_purge_clears_lt", bundle(**{"issues.jsonl": DEL_TOMBS, "last-touched": "a-2\nunknown\n"}),
     ["@bundle", "delete", "--hard", "--json"])
case("labelled_del_multi_upper_dup", jsonl(issue("a-1"), issue("a-2")), ["delete", "A-2", "a-1", "a-2", "--json"])
case("labelled_del_future", L_FUTURE, ["delete", "a-1", "--json"])
case("labelled_del_clock", ONE, ["@clock=1790000000.123456789", "delete", "a-1", "--json"])
case("labelled_del_hard_all_gone", ONE, ["delete", "a-1", "--hard", "--json"])
case("labelled_del_hard_two_unlinked", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]),
                                             issue("a-3", dependencies=[dep("a-3", "a-1")])),
     ["delete", "a-2", "a-3", "--hard", "--json"])
case("labelled_del_hard_linked_json", DEL_LINK2, ["delete", "a-1", "--cascade", "--hard", "--json"])
case("labelled_del_hard_linked_text", DEL_CHAIN, ["delete", "a-1", "--cascade", "--hard"])
case("labelled_del_from_sub", bundle(root={"sub/ids.txt": "# comment\n\n  A-1  \r\n"}, **{"issues.jsonl": ONE}),
     ["@bundle", "@in=sub", "delete", "--from-file", "ids.txt", "--json"])
case("labelled_del_from_and_pos", bundle(root={"ids.txt": "a-2\na-1\n"}, **{"issues.jsonl": jsonl(issue("a-1"), issue("a-2"))}),
     ["@bundle", "delete", "a-1", "--from-file", "ids.txt", "--json"])
case("labelled_del_from_missing", ONE, ["delete", "--from-file", "nope.txt", "--json"])
case("labelled_del_from_missing_nodb", ONE, ["delete", "--from-file", "nope.txt", "--no-db", "--json"])
case("labelled_del_from_dash", ONE, ["@stdin=a-1\n", "delete", "--from-file", "-", "--json"])
case("labelled_del_from_badutf8", bundle(root={"ids.txt": "hex:ff"}, **{"issues.jsonl": ONE}),
     ["@bundle", "delete", "--from-file", "ids.txt", "--json"])
case("labelled_del_no_ids", ONE, ["delete", "--json"])
case("labelled_del_no_ids_nodb", ONE, ["delete", "--no-db", "--json"])
case("labelled_del_force_casc", ONE, ["delete", "a-1", "--force", "--cascade", "--json"])
case("labelled_del_miss", ONE, ["delete", "a-9", "--json"])
case("labelled_del_wisp", L_WISP, ["delete", "a-2", "--json"])
case("labelled_del_part", jsonl(issue("a-xyz")), ["delete", "xyz", "--json"])
case("labelled_del_nodb_soft", L_UNSORT, ["delete", "a-2", "--no-db", "--json"])
case("labelled_del_nodb_hard", L_UNSORT, ["delete", "a-2", "--hard", "--no-db", "--json"])
case("labelled_del_soft_wisp_nodb", L_WISP, ["delete", "a-1", "--no-db", "--json"])
case("labelled_del_hard_wisp_nodb", L_WISP, ["delete", "a-1", "--hard", "--no-db", "--json"])
case("labelled_del_prev_wisp_nodb", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1")]), issue("a-3", ephemeral=True)),
     ["delete", "a-1", "--no-db", "--json"])
case("labelled_del_title_esc_dry", jsonl(issue("a-1", title="x\ty\x1b[1m\nz")), ["delete", "a-1", "--dry-run"])
case("labelled_del_no_flush", ONE, ["delete", "a-1", "--no-auto-flush", "--json"])
case("labelled_del_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "delete", "a-1"])
case("labelled_del_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "delete", "a-1"])
case("labelled_del_tty", ONE, ["@tty", "delete", "a-1"])
case("labelled_del_tty_nocolor", ONE, ["@tty", "@NO_COLOR=1", "delete", "a-1"])
case("labelled_del_policy", bundle(**{"issues.jsonl": ONE, "policy.yaml": "a: 1\n"}), ["@bundle", "delete", "a-1", "--json"])
case("labelled_del_db_clean", stored("clean", ONE), ["@bundle", "delete", "a-1", "--json"])
case("labelled_del_db_dirty", stored("dirty", ONE), ["@bundle", "delete", "a-1", "--json"])
case("labelled_del_bad_line", ONE + "{\n", ["delete", "a-1", "--json"])
