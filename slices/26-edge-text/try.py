# Batch 2 probes for slice 26-edge-text

# 1. Exact Unicode version in br's str::to_lowercase()
case("t2_uni151", jsonl(issue("a-1", status="\uA7C7")), ["show", "a-1", "--json"])
case("t2_uni160", jsonl(issue("a-1", status="\u1C89\uA7CB\U00010D50")), ["show", "a-1", "--json"])
case("t2_uni170", jsonl(issue("a-1", status="\uA7CE\U00016EA0")), ["show", "a-1", "--json"])
case("t2_uni180", jsonl(issue("a-1", status="\uA7DD\U0001DF40")), ["show", "a-1", "--json"])

# 2. Greek final sigma in str::to_lowercase()
case("t2_sigma", jsonl(issue("a-1", status="\u039F\u03A3|\u03A3|\u039F\u03A3'|\u039F\u03A3'\u0391|\u0391-\u03A3|\u0391.\u03A3|\u0391.\u03A3.\u0392")), ["show", "a-1", "--json"])

# 3. DISC-003: NUL and lone surrogates in other fields
case("t2_nul_unknown_key", raw('"k\\u0000k":1'), ["show", "a-1", "--json"])
case("t2_lone_nested_key", raw('"zz":{"\\ud800":1}'), ["show", "a-1", "--json"])
case("t2_lone_nested_arr", raw('"zz":["\\ud800",{"a":"\\udfff"}]'), ["show", "a-1", "--json"])
case("t2_nul_comment_text", jsonl(issue("a-1", comments=[comment("a-1", text="a\x00b")])), ["show", "a-1", "--json"])
case("t2_nul_comment_auth", jsonl(issue("a-1", comments=[comment("a-1", author="u\x00v")])), ["show", "a-1", "--json"])
case("t2_nul_dep_type_show", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind="a\x00b", created_by="u\x00v", metadata='{"k":"a\\u0000b"}', thread_id="t\x001")]), issue("a-2")), ["show", "a-1"])
case("t2_nul_dep_type_json", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind="a\x00b", created_by="u\x00v", metadata='{"k":"a\\u0000b"}', thread_id="t\x001")]), issue("a-2")), ["show", "a-1", "--json"])
case("t2_nul_closed_sess", jsonl(issue("a-1", closed_by_session="s\x001", deleted_by="d\x001", delete_reason="r\x001", original_type="t\x001")), ["show", "a-1", "--json"])
case("t2_nul_label", jsonl(issue("a-1", labels=["a\x00b"])), ["show", "a-1", "--json"])
case("t2_nul_meta_add", jsonl(issue("a-1"), issue("a-2")), ["dep", "add", "a-1", "a-2", "--metadata", '{"k":"a\\u0000b"}', "--json"])

# 4. DISC-005: 50-char limit after lowercase (49*'a' + 'İ' = 51 chars after lower)
case("t2_stat_50_idot", jsonl(issue("a-1", status="a"*49 + "\u0130")), ["show", "a-1", "--json"])
case("t2_stat_49_idot", jsonl(issue("a-1", status="a"*48 + "\u0130")), ["show", "a-1", "--json"])
case("t2_dep_type_unders", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind="Waits_For"), dep("a-1", "a-3", kind="parent_child"), dep("a-1", "a-4", kind="Custom_Foo")]), issue("a-2"), issue("a-3"), issue("a-4")), ["show", "a-1", "--json"])
case("t2_upd_stat_done", ONE, ["update", "a-1", "--status", " Done ", "--json"])
case("t2_cre_stat_done", ONE, ["create", "two", "--status", " Done ", "--json"])
case("t2_cre_stat_blank", ONE, ["create", "two", "--status", "   ", "--json"])
case("t2_upd_type_wide", ONE, ["update", "a-1", "-t", "CAF\u00C9", "--json"])
case("t2_q_type_wide", ONE, ["q", "two", "-t", "CAF\u00C9"])
case("t2_reopen_wide", jsonl(issue("a-1", status="caf\u00e9")), ["reopen", "a-1"])
case("t2_reopen_ctrl", jsonl(issue("a-1", status="a\x01b")), ["reopen", "a-1"])

# 5. DISC-038 / DISC-110: blocked --wrap with ZWJ & combining marks
case("t2_blocked_wrap_zwj", jsonl(issue("a-1", title="x"*60 + "\U0001F468\u200D\U0001F469\u200D\U0001F467\u200D\U0001F466", dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["@COLUMNS=76", "blocked", "--wrap"])
case("t2_blocked_wrap_zwj_cut", jsonl(issue("a-1", title="x"*60 + "\U0001F468\u200D\U0001F469\u200D\U0001F467\u200D\U0001F466", dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["@COLUMNS=75", "blocked", "--wrap"])
case("t2_blocked_wrap_small", jsonl(issue("a-1", title="\u4E2D\u6587abc", dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["@COLUMNS=16", "blocked", "--wrap"])
case("t2_blocked_wrap_default", jsonl(issue("a-1", title="x"*60 + "\U0001F468\u200D\U0001F469\u200D\U0001F467\u200D\U0001F466" + "y"*10, dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["blocked", "--wrap"])

# 6. DISC-039 / DISC-016 / DISC-013: sort title & desc-contains & lint
SORT_TRACKER = jsonl(
    issue("a-1", title="\u00C9 x", description="d"),
    issue("a-2", title="a x", description="d"),
    issue("a-3", title="\u00E9 x", description="d"),
    issue("a-4", title="B x", description="d"),
    issue("a-5", title="\u212A x", description="d"),
)
case("t2_list_sort_title", SORT_TRACKER, ["list", "--sort", "title", "--json"])
case("t2_search_sort_noclient", SORT_TRACKER, ["search", "x", "--sort", "title", "--json"])
case("t2_search_sort_client", SORT_TRACKER, ["search", "x", "--sort", "title", "--desc-contains", "d", "--json"])
case("t2_search_sort_client_rev", SORT_TRACKER, ["search", "x", "--sort", "title", "--reverse", "--desc-contains", "d", "--json"])
case("t2_search_desc_ascii_k", jsonl(issue("a-1", title="x", description="\u212A"), issue("a-2", title="x", description="k")), ["search", "x", "--desc-contains", "k", "--json"])
case("t2_list_desc_ascii_k", jsonl(issue("a-1", title="x", description="\u212A"), issue("a-2", title="x", description="k")), ["list", "--desc-contains", "k", "--json"])
case("t2_lint_kelvin", jsonl(issue("a-1", issue_type="k", status="k"), issue("a-2", issue_type="bug", status="open")), ["lint", "-t", "\u212A", "-s", "\u212A", "--json"])
case("t2_lint_status_wide", jsonl(issue("a-1", status="caf\u00e9"), issue("a-2", status="open")), ["lint", "-s", "CAF\u00C9", "--json"])
case("t2_lint_type_wide", jsonl(issue("a-1", issue_type="caf\u00e9")), ["lint", "-t", "CAF\u00C9", "--json"])

# 7. DISC-040: ready --parent prefix resolution & actor config
case("t2_rdy_parent_cfg_pfx", bundle(**{"issues.jsonl": jsonl(issue("my-99", issue_type="epic"), issue("my-2", dependencies=[dep("my-2", "my-99", kind="parent-child")])), "config.yaml": "issue_prefix: my\n"}), ["@bundle", "ready", "--parent", "99", "--json"])
case("t2_rdy_parent_inferred", jsonl(issue("zz-99", issue_type="epic"), issue("zz-2", dependencies=[dep("zz-2", "zz-99", kind="parent-child")])), ["ready", "--parent", "99", "--json"])
case("t2_rdy_parent_ambig", jsonl(issue("a-ab1", issue_type="epic"), issue("a-ab2", issue_type="epic")), ["ready", "--parent", "ab", "--json"])
case("t2_rdy_actor_num", bundle(**{"issues.jsonl": jsonl(issue("a-1", assignee="42")), "config.yaml": "actor: 42\n"}), ["@bundle", "ready", "--assignee", "--json"])
case("t2_rdy_actor_null", bundle(**{"issues.jsonl": jsonl(issue("a-1", assignee="u")), "config.yaml": "actor: null\n"}), ["@bundle", "@USER=u", "ready", "--assignee", "--json"])
case("t2_rdy_actor_quoted", bundle(**{"issues.jsonl": jsonl(issue("a-1", assignee="bob")), "config.yaml": 'Actor: " bob "\n'}), ["@bundle", "ready", "--assignee", "--json"])
case("t2_rdy_actor_home", bundle(home={".config/beads/config.yaml": "actor: alice\n"}, **{"issues.jsonl": jsonl(issue("a-1", assignee="alice")), "config.yaml": ""}), ["@bundle", "ready", "--assignee", "--json"])
case("t2_rdy_actor_bd_mix", jsonl(issue("a-1", assignee="carol")), ["@BD_AcToR=carol", "@USER=u", "ready", "--assignee", "--json"])
