# S45: Unicode 17.0 case folding, regex simple case folding, full unicode-width 0.2.2 display width & truncation,
# partial ID resolution, full actor config for `ready --assignee`, NUL / lone surrogates, and external_ref trimming.

# ---- S45.1: Unicode 17.0 case folding & status/type/dep/checklist/lint (DISC-005, DISC-033, DISC-013)

ET_STAT = jsonl(
    issue("a-1", status="in review", title="Space status"),
    issue("a-2", status="a:b", title="Colon status"),
    issue("a-3", status="x\x01é", title="Ctrl status"),
    issue("a-4", status="\uA7CE\u16EA0", title="Unicode 17"),
    issue("a-5", status="ΟΣ", title="Final sigma"),
    issue("a-6", status="ΣΑ", title="Non-final sigma"),
    issue("a-7", status="\u00a0DONE\u00a0", title="NBSP done"),
    issue("a-8", status="\x1fdone", title="US done"),
    issue("a-9", status="CAFÉ", issue_type="CAFÉ", title="Accent both"),
)
case("edgetx_stat_space_list", ET_STAT, ["list", "--json", "--status", "IN REVIEW"])
case("edgetx_stat_colon_show", ET_STAT, ["show", "a-2"])
case("edgetx_stat_ctrl_show", ET_STAT, ["show", "a-3"])
case("edgetx_stat_unicode17", ET_STAT, ["list", "--json", "--all"])
case("edgetx_stat_sigma_list", ET_STAT, ["list", "--json", "--status", "ος"])
case("edgetx_stat_done_nbsp", ET_STAT, ["list", "--json", "--status", "closed"])
case("edgetx_stat_update_50_ok", ONE, ["update", "a-1", "--status", "é" * 50, "--json"])
case("edgetx_stat_update_51_err", ONE, ["update", "a-1", "--status", "é" * 51, "--json"])
case("edgetx_stat_update_idot_51_err", ONE, ["update", "a-1", "--status", "a" * 49 + "İ", "--json"])
case("edgetx_stat_update_ctrl_human", ONE, ["update", "a-1", "--status", "x\x07y"])
case("edgetx_stat_create_space", ONE, ["create", "New", "-s", "in review", "--json"])
case("edgetx_stat_create_wide_type", ONE, ["create", "New", "-t", "CAFÉ", "--json"])
case("edgetx_stat_create_dry_wide", ONE, ["create", "New", "-t", "CAFÉ", "--dry-run", "--json"])
case("edgetx_stat_q_wide_type", ONE, ["q", "Hi", "-t", "CAFÉ", "--json"])
case("edgetx_stat_reopen_ctrl_human", jsonl(issue("a-1", status="x\x01y")), ["reopen", "a-1"])
case("edgetx_stat_reopen_ctrl_json", jsonl(issue("a-1", status="x\x01y")), ["reopen", "a-1", "--json"])

ET_DEP = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2", "bloc\u212as")]),
    issue("a-2"),
)
case("edgetx_dep_type_kelvin", ET_DEP, ["blocked", "--json"])
ET_DEP_WIDE = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2", "É")]),
    issue("a-2"),
)
case("edgetx_dep_remove_wide", ET_DEP_WIDE, ["dep", "remove", "a-1", "a-2", "-t", "é", "--json"])
case("edgetx_dep_remove_wide_upper_err", ET_DEP_WIDE, ["dep", "remove", "a-1", "a-2", "-t", "É", "--json"])
case("edgetx_dep_remove_kelvin_known", ET_DEP, ["dep", "remove", "a-1", "a-2", "-t", "bloc\u212as", "--json"])

ET_TICKS = jsonl(issue(
    "a-1",
    acceptance_criteria="- [ ] café\n- [ ] ος\n- [ ] İ\n- [ ] \u212a\n- [x] über\n- [ ] ΣΑ",
))
case("edgetx_tick_accent", ET_TICKS, ["update", "a-1", "--check-acceptance", "CAFÉ", "--json"])
case("edgetx_tick_sigma", ET_TICKS, ["update", "a-1", "--check-acceptance", "ΟΣ", "--json"])
case("edgetx_tick_dotted_i", ET_TICKS, ["update", "a-1", "--check-acceptance", "i\u0307", "--json"])
case("edgetx_tick_kelvin", ET_TICKS, ["update", "a-1", "--check-acceptance", "k", "--json"])
case("edgetx_tick_uncheck_wide", ET_TICKS, ["update", "a-1", "--uncheck-acceptance", "ÜBER", "--json"])
case("edgetx_tick_ambig_wide", jsonl(issue("a-1", acceptance_criteria="- [ ] café\n- [ ] résumé")),
     ["update", "a-1", "--check-acceptance", "é", "--json"])

case("edgetx_list_all_spaces", ET_STAT, ["list", "--json", "--status", " \u00a0ALL\t "])
case("edgetx_list_status_wide_ok", ET_STAT, ["list", "--json", "--status", "CAFÉ"])
case("edgetx_list_status_wide_err", ONE, ["list", "--json", "--status", "CAFÉ"])

ET_LINT = jsonl(
    issue("a-1", status="open", issue_type="task", title="Open task"),
    issue("a-2", status="blocked", issue_type="bug", title="Blocked bug"),
    issue("a-3", status="café", issue_type="task", title="Cafe task"),
)
case("edgetx_lint_type_kelvin", ET_LINT, ["lint", "-t", "tas\u212a", "--json"])
case("edgetx_lint_type_wide_err", ET_LINT, ["lint", "-t", "café", "--json"])
case("edgetx_lint_status_kelvin", ET_LINT, ["lint", "-s", " bloc\u212aed ", "--json"])
case("edgetx_lint_status_wide", ET_LINT, ["lint", "-s", "CAFÉ", "--json"])

# ---- S45.2: Non-ASCII search & sifting filters (DISC-016, DISC-039)

ET_SRCH = jsonl(
    issue("a-1", title="café latte", status="café", issue_type="café",
          description="has i\u0307 dot", notes="greek ος end", priority=1),
    issue("a-2", title="SAÉ brew", status="open", issue_type="task",
          description="SÉ match", notes="kévin note", priority=2),
    issue("a-3", title="ſa ascii", status="open", issue_type="task",
          description="İ upper dot", notes="plain", priority=2),
    issue("a-4", title="É upper", status="open", issue_type="task", priority=1),
    issue("a-5", title="ä umlaut", status="open", issue_type="task", priority=1),
    issue("a-6", title="e plain", status="open", issue_type="task", priority=1),
    issue("a-7", title="é lower", status="open", issue_type="task", priority=1),
)
case("edgetx_search_wide_json", ET_SRCH, ["search", "CAFÉ", "--json"])
case("edgetx_search_wide_text", ET_SRCH, ["search", "CAFÉ"])
case("edgetx_search_wide_csv", ET_SRCH, ["search", "CAFÉ", "--format", "csv"])
case("edgetx_search_long_s_wide", ET_SRCH, ["search", "ſaé", "--json"])
case("edgetx_search_ascii_no_long_s", ET_SRCH, ["search", "sa", "--json"])
case("edgetx_search_idot_no_fold", ET_SRCH, ["search", "İ", "--json"])
case("edgetx_search_status_wide", ET_SRCH, ["search", "a-", "--json", "--status", "CAFÉ"])
case("edgetx_search_type_wide", ET_SRCH, ["search", "a-", "--json", "--type", "CAFÉ"])
case("edgetx_search_desc_wide", ET_SRCH, ["search", "a-", "--json", "--desc-contains", "ſé"])
case("edgetx_search_notes_wide", ET_SRCH, ["search", "a-", "--json", "--notes-contains", "\u212aÉ"])
case("edgetx_list_type_wide", ET_SRCH, ["list", "--json", "--type", "CAFÉ"])
case("edgetx_list_desc_wide", ET_SRCH, ["list", "--json", "--desc-contains", "İ"])
case("edgetx_list_notes_wide", ET_SRCH, ["list", "--json", "--notes-contains", "ΟΣ"])
case("edgetx_search_sort_client_wide", ET_SRCH, ["search", "a-", "--json", "--sort", "title", "--priority-min", "0"])
case("edgetx_search_sort_client_rev", ET_SRCH, ["search", "a-", "--json", "--sort", "title", "--reverse", "--priority-min", "0"])
case("edgetx_search_sort_noclient_wide", ET_SRCH, ["search", "a-", "--json", "--sort", "title"])
case("edgetx_ready_type_wide", ET_SRCH, ["ready", "--json", "--type", "CAFÉ"])
case("edgetx_blocked_type_wide",
     jsonl(issue("a-1", issue_type="café", dependencies=[dep("a-1", "a-2")]), issue("a-2")),
     ["blocked", "--json", "--type", "CAFÉ"])

# ---- S45.3: Full unicode-width 0.2.2 display width & truncate_title (DISC-036, DISC-038, DISC-110)

case("edgetx_show_wrap_zwj",
     jsonl(issue("a-1", description=("👨‍👩‍👧‍👦 " * 12) + "tail word")),
     ["show", "a-1"])
case("edgetx_show_wrap_flag",
     jsonl(issue("a-1", description=("🇺🇸🇯🇵 " * 14) + "end")),
     ["show", "a-1"])
case("edgetx_show_wrap_arabic",
     jsonl(issue("a-1", description=("لا " * 40) + "end")),
     ["show", "a-1"])
case("edgetx_show_wrap_skin_tone",
     jsonl(issue("a-1", description=("👋🏽 " * 25) + "end")),
     ["show", "a-1"])
case("edgetx_show_wrap_vs15_vs16",
     jsonl(issue("a-1", description=("❤\uFE0F ☀\uFE0E 1\uFE0F\u20E3 " * 12) + "end")),
     ["show", "a-1"])
case("edgetx_show_wrap_khmer_tifinagh",
     jsonl(issue("a-1", description=("ក្ក ⵏ⵿ⴾ " * 20) + "end")),
     ["show", "a-1"])
case("edgetx_blocked_wrap_wide",
     jsonl(issue("a-1", title="👨‍👩‍👧‍👦" * 40, dependencies=[dep("a-1", "a-2")]), issue("a-2")),
     ["blocked", "--wrap"])
case("edgetx_blocked_wrap_fit",
     jsonl(issue("a-1", title="👨‍👩‍👧‍👦" * 10, dependencies=[dep("a-1", "a-2")]), issue("a-2")),
     ["blocked", "--wrap"])
case("edgetx_blocked_detailed_wrap",
     jsonl(issue("a-1", title="Main", dependencies=[dep("a-1", "a-2")]),
           issue("a-2", title="漢e\u0301" * 20)),
     ["blocked", "--detailed", "--wrap"])
case("edgetx_coord_trunc_combining",
     jsonl(issue("a-1", status="in_progress", assignee="alice",
                 title="e\u0301" * 40,
                 comments=[comment("a-1", text="a\u0300" * 55)])),
     ["coordination", "status"])
case("edgetx_coord_trunc_zwj",
     jsonl(issue("a-1", status="in_progress", assignee="alice",
                 title="👨‍👩‍👧‍👦" * 40)),
     ["coordination", "status"])

# ---- S45.4: Partial ID resolution & full actor config (DISC-040)

ET_RDY = jsonl(
    issue("a-1", title="Root epic", assignee="bob"),
    issue("a-1.2", title="Child", assignee="carol",
          dependencies=[dep("a-1.2", "a-1", "parent-child")]),
    issue("a-1.2.1", title="Grandchild", assignee="dave",
          dependencies=[dep("a-1.2.1", "a-1.2", "parent-child")]),
    issue("a-2a", title="Ambig 1", assignee="true"),
    issue("a-3a", title="Ambig 2", assignee="42"),
)
case("edgetx_ready_parent_part", ET_RDY, ["ready", "--json", "--parent", "1"])
case("edgetx_ready_parent_space", ET_RDY, ["ready", "--json", "--parent", "  A-1  "])
case("edgetx_ready_parent_ambig", ET_RDY, ["ready", "--json", "--parent", "a"])
case("edgetx_ready_parent_child", ET_RDY, ["ready", "--json", "--parent", "1.2"])
case("edgetx_ready_epic_part", ET_RDY, ["ready", "--json", "--epic", "1"])
case("edgetx_ready_parent_wide_err", ET_RDY, ["ready", "--json", "--parent", "é"])
ET_PFX = jsonl(
    issue("proj-1", title="Proj root"),
    issue("proj-2", title="Proj child", dependencies=[dep("proj-2", "proj-1", "parent-child")]),
    issue("other-1", title="Other root"),
    issue("other-2", title="Other child", dependencies=[dep("other-2", "other-1", "parent-child")]),
)
case("edgetx_ready_parent_cfg_pfx",
     bundle(**{"issues.jsonl": ET_PFX, "config.yaml": "issue_prefix: proj\n"}),
     ["@bundle", "ready", "--json", "--parent", "1"])
case("edgetx_ready_asn_actor_cap",
     bundle(**{"issues.jsonl": ET_RDY, "config.yaml": "Actor: bob\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("edgetx_ready_asn_actor_bool",
     bundle(**{"issues.jsonl": ET_RDY, "config.yaml": "actor: true\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("edgetx_ready_asn_actor_num",
     bundle(**{"issues.jsonl": ET_RDY, "config.yaml": "actor: 42\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("edgetx_ready_asn_actor_env_case", ET_RDY, ["@BD_actor=carol", "ready", "--json", "--assignee"])
case("edgetx_ready_asn_actor_home",
     bundle(home={".config/beads/config.yaml": "actor: dave\n"}, **{"issues.jsonl": ET_RDY}),
     ["@bundle", "ready", "--json", "--assignee"])

# ---- S45.5: NUL, lone surrogates, and external_ref trimming (DISC-003, DISC-008)

case("edgetx_nul_unvalidated_ok",
     raw(r'"sender":"a\u0000b","close_reason":"c\u0000d","extra_unknown":"e\u0000f",'
         r'"dependencies":[{"issue_id":"a-1","depends_on_id":"a-2","type":"k\u0000v",'
         r'"metadata":"{\"m\":\"\\u0000\"}","created_at":"2026-01-02T03:04:05Z"}],'
         r'"comments":[{"id":1,"issue_id":"a-1","author":"u\u0000v","text":"ok","created_at":"2026-01-02T03:04:05Z"}]')
     + jsonl(issue("a-2")),
     ["list", "--json", "--all"])
case("edgetx_nul_title_err", jsonl(issue("a-1", title="a\x00b")), ["list", "--json"])
case("edgetx_nul_desc_err", jsonl(issue("a-1", description="a\x00b")), ["list", "--json"])
case("edgetx_nul_design_err", jsonl(issue("a-1", design="a\x00b")), ["list", "--json"])
case("edgetx_nul_notes_err", jsonl(issue("a-1", notes="a\x00b")), ["list", "--json"])
case("edgetx_nul_comment_text_err", jsonl(issue("a-1", comments=[comment("a-1", text="a\x00b")])), ["list", "--json"])
case("edgetx_nul_status_err", jsonl(issue("a-1", status="a\x00b")), ["list", "--json"])
case("edgetx_nul_type_err", jsonl(issue("a-1", issue_type="a\x00b")), ["list", "--json"])
case("edgetx_nul_extref_err", jsonl(issue("a-1", external_ref="a\x00b")), ["list", "--json"])
case("edgetx_nul_dep_add_meta", PAIR, ["dep", "add", "a-1", "a-2", "--metadata", r'{"k":"\u0000"}', "--json"])
case("edgetx_lone_unknown_ok",
     raw(r'"extra":"\ud800","nested":{"k":"\udc00","arr":["\ud801"]}'),
     ["list", "--json"])
case("edgetx_lone_outer_key_err",
     raw(r'"bad\ud800key":1'),
     ["list", "--json"])
case("edgetx_lone_known_field_err",
     raw(r'"sender":"\ud800"'),
     ["list", "--json"])
case("edgetx_lone_dep_meta_err",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=r'"\ud800"')]), issue("a-2")),
     ["list", "--json"])

case("edgetx_extref_trim_ascii", jsonl(issue("a-1", external_ref="  gh-1  ")), ["list", "--json"])
case("edgetx_extref_trim_nbsp", jsonl(issue("a-1", external_ref="\u00a0gh-2\u3000")), ["list", "--json"])
case("edgetx_extref_inner_ws_err", jsonl(issue("a-1", external_ref=" gh 1 ")), ["list", "--json"])
case("edgetx_extref_dup_after_trim",
     jsonl(issue("a-1", external_ref=" gh-1 "), issue("a-2", external_ref="gh-1")),
     ["list", "--json"])
case("edgetx_extref_200_trimmed_ok",
     jsonl(issue("a-1", external_ref="  " + "x" * 200 + "  ")),
     ["list", "--json"])
case("edgetx_extref_create_ws_err", ONE, ["create", "New", "--external-ref", " r ", "--json"])
