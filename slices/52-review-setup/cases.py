# S73: slice 52-review-setup (round 2 review of slices 22-setup & 35-rare-writes)
# Comprehensive branch-coverage cases on both sides of every uncovered decision in:
# - YAML 1.2 scalars/ints/floats/escapes/blocks/tags & 4-layer config precedence & defaults
# - Workspace discovery (redirects, linked worktrees, metadata.json, env overrides, routes.jsonl)
# - show --no-db, inherited_context, sync external deps
# - policy.yaml workflow/status_groups & all 5 close_policy gates + --bypass-policy
# - audit (record/coordination/label) & capacity (exempt/renew/revoke/policy/lazy-expire)
import sqlite3 as _s52_sq
import tempfile as _s52_tf


def _s52_sql(base_kind, orders, text=None, **more):
    files = {}
    with _s52_tf.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s52_sq.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            files[name] = "hex:" + (p / name).read_bytes().hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


def _s52_raw_bundle(**entries):
    return json.dumps(entries, ensure_ascii=False)


_R52_MANY_31 = jsonl(*(issue(f"a-{i}", title=f"Item {i}") for i in range(1, 32)))
_R52_EXT1 = jsonl(issue("ext1-1", title="Ext One"))
_R52_EXT2 = jsonl(issue("ext2-1", title="Ext Two"))
_R52_TWN1 = jsonl(issue("twn-1", title="Town One"))

# ============================================================================
# Group 1 (S73.1): YAML 1.2 scalars, integer widths, floats, escapes, blocks, tags
# ============================================================================
case("review_yaml_neg_int64_min_ok", configured("x: -9223372036854775808\n"), ["@bundle", *LIST])
case("review_yaml_neg_int65_fail", configured("x: -9223372036854775809\n"), ["@bundle", *LIST])
case("review_yaml_neg_int128_min_fail", configured("x: -170141183460469231731687303715884105728\n"), ["@bundle", *LIST])
case("review_yaml_neg_int129_ok", configured("x: -170141183460469231731687303715884105729\n"), ["@bundle", *LIST])
case("review_yaml_hex_int64_max_ok", configured("x: 0xffffffffffffffff\n"), ["@bundle", *LIST])
case("review_yaml_hex_int65_fail", configured("x: 0x10000000000000000\n"), ["@bundle", *LIST])
case("review_yaml_oct_int65_fail", configured("x: 0o2000000000000000000000\n"), ["@bundle", *LIST])
case("review_yaml_bin_int65_fail",
     configured("x: 0b10000000000000000000000000000000000000000000000000000000000000000\n"), ["@bundle", *LIST])
case("review_yaml_leading_zero_str", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: 010\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_yaml_sci_pos", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: 1e2\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_sci_neg_actor", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: 1e-2\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_sci_neg_prob", bundle(**{"issues.jsonl": _R52_MANY_31, "config.yaml": "issue_prefix: zz\nmax_collision_prob: 1e-2\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_yaml_float_trailing_zero", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: 1.00\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_double_esc_big_u", bundle(**{"issues.jsonl": ONE, "config.yaml": 'actor: "a\\U00000042c"\n'}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_block_literal_strip", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: |-\n  alice\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_block_folded", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: >-\n  alice\n  bob\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_tag_str", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: !!str 0x10\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_yaml_bool_yaml11_yes", bundle(**{"issues.jsonl": ONE, "config.yaml": "actor: yes\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_yaml_dup_key_fail", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: aa\nissue_prefix: bb\n"}),
     ["@bundle", *LIST])

# ============================================================================
# Group 2 (S73.2): 4-layer config precedence, key aliases, creation defaults, hash sizing
# ============================================================================
case("review_cfg_layer_legacy_vs_user",
     _s52_raw_bundle(**{
         ".beads/issues.jsonl": ONE,
         "~/.beads/config.yaml": "issue_prefix: leg\n",
         "~/.config/beads/config.yaml": "issue_prefix: usr\n",
     }),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_layer_user_bd_fallback",
     _s52_raw_bundle(**{
         ".beads/issues.jsonl": ONE,
         "~/.beads/config.yaml": "issue_prefix: leg\n",
         "~/.config/bd/config.yaml": "issue_prefix: bdusr\n",
     }),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_layer_user_shadows_bd",
     bundle(home={
         ".config/beads/config.yaml": "default_priority: 1\n",
         ".config/bd/config.yaml": "default_type: bug\n",
     }, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_layer_proj_beats_user",
     bundle(home={".config/beads/config.yaml": "default_priority: 1\n"},
            **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 3\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_prefix_proj_overrides_user_alias",
     bundle(home={".config/beads/config.yaml": "prefix: usr\n"},
            **{"issues.jsonl": ONE, "config.yaml": "prefix: prj\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_layer_env_beats_proj",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: 3\n"}),
     ["@bundle", "@BD_DEFAULT_PRIORITY=0", "create", "New", "--json"])
case("review_cfg_layer_db_below_yaml",
     _s52_sql("clean", [
         "insert or replace into config (key, value) values ('default_priority', '4')",
     ], text=ONE, **{"config.yaml": "issue_prefix: zz\ndefault_priority: 1\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_layer_db_used_when_unset",
     _s52_sql("clean", [
         "insert or replace into config (key, value) values ('default_priority', '4')",
     ], text=ONE, **{"config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_sync_auto_import_newer_wins",
     _s52_sql("clean", [], text=jsonl(issue("a-1", title="Fresh from JSONL", updated_at="2026-09-20T00:00:00Z")),
              **{"config.yaml": "issue_prefix: zz\nno-auto-import: true\nsync:\n  auto_import: true\n"}),
     ["@bundle", *LIST])
case("review_cfg_sync_auto_flush_beats_legacy",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-auto-flush: true\nsync:\n  auto_flush: true\n"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_cfg_sync_auto_import_beats_legacy",
     _s52_sql("clean", [], text=jsonl(issue("a-1", title="Fresh from JSONL")),
              **{"config.yaml": "issue_prefix: zz\nno-auto-import: true\nsync:\n  auto_import: true\n"}),
     ["@bundle", *LIST])
case("review_cfg_no_history_legacy",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-history: true\n", ".br_history": "not-a-dir"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_cfg_history_enabled_beats_no_history",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-history: true\nsync:\n  history_enabled: true\n",
               ".br_history": "not-a-dir"}),
     ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("review_cfg_priority_p_upper",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_priority: P0\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_priority_p_lower_trim",
     bundle(**{"issues.jsonl": ONE, "config.yaml": 'issue_prefix: zz\ndefault_priority: " p4 "\n'}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_type_50_ok",
     bundle(**{"issues.jsonl": ONE, "config.yaml": f"issue_prefix: zz\ndefault_type: {'t' * 50}\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_type_51_fail",
     bundle(**{"issues.jsonl": ONE, "config.yaml": f"issue_prefix: zz\ndefault_type: {'t' * 51}\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_type_nonascii_fail",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndefault_type: café\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_hash_prob_zero",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nmax_collision_prob: 0\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_hash_prob_over_one",
     bundle(**{"issues.jsonl": _R52_MANY_31, "config.yaml": "issue_prefix: zz\nmax_collision_prob: 1.5\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_hash_min_gt_max",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nmin_hash_length: 6\nmax_hash_length: 4\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_cfg_display_color_no_color_flag",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n"}),
     ["@bundle", "show", "a-1", "--no-color"])
case("review_cfg_display_color_env_no_color",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n"}),
     ["@bundle", "@NO_COLOR=1", "show", "a-1"])
case("review_cfg_display_color_term_dumb",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\ndisplay:\n  color: true\n"}),
     ["@bundle", "@TERM=dumb", "show", "a-1"])

# ============================================================================
# Group 3 (S73.3): Workspace discovery — redirects, linked worktrees, metadata, env, routes
# ============================================================================
# Redirects
case("review_redir_empty_stays", bundle(**{"issues.jsonl": ONE, "redirect": "   \n"}), ["@bundle", *LIST])
case("review_redir_self_dot", bundle(**{"issues.jsonl": ONE, "redirect": ".\n"}), ["@bundle", *LIST])
case("review_redir_beside_db",
     bundle(root={"other/.beads/issues.jsonl": OTHER},
            **{"issues.jsonl": ONE, "beads.db": "hex:" + BYTES[DATABASES["clean"]["beads.db"]].hex(),
               "redirect": "../other/.beads\n"}),
     ["@bundle", *LIST])
case("review_redir_to_underscore",
     bundle(root={"other/_beads/issues.jsonl": OTHER}, **{"redirect": "../other/_beads\n"}),
     ["@bundle", *LIST])
case("review_redir_non_beads_fail",
     bundle(root={"other/notbeads/issues.jsonl": OTHER}, **{"redirect": "../other/notbeads\n"}),
     ["@bundle", *LIST])
case("review_redir_missing_target_fail",
     bundle(**{"issues.jsonl": ONE, "redirect": "../missing/.beads\n"}),
     ["@bundle", *LIST])
case("review_redir_cycle_fail",
     bundle(root={"other/.beads/redirect": "../../.beads\n", "other/.beads/issues.jsonl": OTHER},
            **{"redirect": "../other/.beads\n"}),
     ["@bundle", *LIST])


def _s52_redir_chain(hops):
    files = {".beads/redirect": "../h1/.beads\n"}
    for i in range(1, hops):
        files[f"h{i}/.beads/redirect"] = f"../../h{i + 1}/.beads\n"
    files[f"h{hops}/.beads/issues.jsonl"] = OTHER
    files[f"h{hops}/.beads/config.yaml"] = "issue_prefix: zz\n"
    return _s52_raw_bundle(**files)


case("review_redir_chain_10_ok", _s52_redir_chain(10), ["@bundle", *LIST])
case("review_redir_chain_11_fail", _s52_redir_chain(11), ["@bundle", *LIST])
case("review_redir_oversized_fail", bundle(**{"issues.jsonl": ONE, "redirect": "a" * 4097}), ["@bundle", *LIST])
case("review_redir_bad_utf8_fail", bundle(**{"issues.jsonl": ONE, "redirect": "hex:fffe"}), ["@bundle", *LIST])

# Linked git worktrees
_R52_WT_CLEAN_DB = "hex:" + BYTES[DATABASES["clean"]["beads.db"]].hex()
case("review_wt_local_db_stays",
     bundle(root={"main/.git/worktrees/w/commondir": "../..\n", "main/.beads/issues.jsonl": OTHER,
                  ".git": "gitdir: main/.git/worktrees/w\n"},
            **{"issues.jsonl": ONE, "beads.db": _R52_WT_CLEAN_DB}),
     ["@bundle", *LIST])
case("review_wt_local_custom_db_stays",
     bundle(root={"main/.git/worktrees/w/commondir": "../..\n", "main/.beads/issues.jsonl": OTHER,
                  ".git": "gitdir: main/.git/worktrees/w\n"},
            **{"issues.jsonl": ONE, "metadata.json": '{"database":"alt.db"}', "alt.db": _R52_WT_CLEAN_DB}),
     ["@bundle", *LIST])
case("review_wt_local_redirect_stays",
     bundle(root={"main/.git/worktrees/w/commondir": "../..\n", "main/.beads/issues.jsonl": OTHER,
                  "alt/.beads/issues.jsonl": _R52_EXT1, ".git": "gitdir: main/.git/worktrees/w\n"},
            **{"redirect": "../alt/.beads\n"}),
     ["@bundle", *LIST])
case("review_wt_no_beads_uses_primary",
     _s52_raw_bundle(**{
         "main/.git/worktrees/w/commondir": "../..\n",
         "main/.beads/issues.jsonl": OTHER,
         "main/.beads/config.yaml": "issue_prefix: zz\n",
         ".git": "gitdir: main/.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])
case("review_wt_no_commondir_fallback",
     _s52_raw_bundle(**{
         "main/.git/worktrees/w/HEAD": "ref: refs/heads/main\n",
         "main/.beads/issues.jsonl": OTHER,
         "main/.beads/config.yaml": "issue_prefix: zz\n",
         ".git": "gitdir: main/.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])
case("review_wt_primary_underscore_only_fail",
     _s52_raw_bundle(**{
         "main/.git/worktrees/w/commondir": "../..\n",
         "main/_beads/issues.jsonl": OTHER,
         "main/_beads/config.yaml": "issue_prefix: zz\n",
         ".git": "gitdir: main/.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])
case("review_wt_bare_repo_none",
     _s52_raw_bundle(**{
         "repo.git/worktrees/w/commondir": "../..\n",
         ".beads/issues.jsonl": ONE,
         ".beads/config.yaml": "issue_prefix: zz\n",
         ".git": "gitdir: repo.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])
case("review_wt_submodule_stays",
     bundle(root={"parent/.git/modules/sub/HEAD": "ref: refs/heads/main\n",
                  "parent/.beads/issues.jsonl": OTHER,
                  ".git": "gitdir: parent/.git/modules/sub\n"},
            **{"issues.jsonl": ONE}),
     ["@bundle", *LIST])
case("review_wt_gitdir_second_line",
     _s52_raw_bundle(**{
         "main/.git/worktrees/w/commondir": "../..\n",
         "main/.beads/issues.jsonl": OTHER,
         "main/.beads/config.yaml": "issue_prefix: zz\n",
         ".git": "\ngitdir: main/.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])
case("review_wt_underscore_local_stays",
     _s52_raw_bundle(**{
         "main/.git/worktrees/w/commondir": "../..\n",
         "main/.beads/issues.jsonl": OTHER,
         "_beads/issues.jsonl": ONE,
         "_beads/config.yaml": "issue_prefix: zz\n",
         ".git": "gitdir: main/.git/worktrees/w\n",
     }),
     ["@bundle", *LIST])

# Metadata & env DB/JSONL priority
case("review_meta_blank_fallback",
     bundle(**{"issues.jsonl": ONE, "metadata.json": '{"database":"   ","jsonl_export":"  "}'}),
     ["@bundle", *LIST])
case("review_meta_malformed_fail",
     bundle(**{"issues.jsonl": ONE, "metadata.json": "{bad"}),
     ["@bundle", *LIST])
case("review_meta_jsonl_beats_db_override",
     bundle(**{"issues.jsonl": ONE, "custom.jsonl": OTHER, "sub__issues.jsonl": _R52_EXT1,
               "metadata.json": '{"jsonl_export":"custom.jsonl"}',
               "config.yaml": "issue_prefix: zz\ndb: sub/alt.db\n"}),
     ["@bundle", *LIST])
case("review_db_override_beads_jsonl_fallback",
     bundle(**{"issues.jsonl": ONE, "sub__beads.jsonl": OTHER,
               "config.yaml": "issue_prefix: zz\ndb: sub/alt.db\n"}),
     ["@bundle", *LIST])
case("review_env_db_precedence_bd_db",
     bundle(root={"p1/.beads/issues.jsonl": _R52_EXT1, "p2/.beads/issues.jsonl": _R52_EXT2, "p3/.beads/issues.jsonl": OTHER},
            **{"issues.jsonl": ONE}),
     ["@bundle", "@BD_DB=p1/.beads/beads.db", "@BD_DATABASE=p2/.beads/beads.db", "@BEADS_DB=p3/.beads/beads.db", *LIST])
case("review_env_db_fallback_bd_database",
     bundle(root={"p2/.beads/issues.jsonl": _R52_EXT2, "p3/.beads/issues.jsonl": OTHER},
            **{"issues.jsonl": ONE}),
     ["@bundle", "@BD_DB=", "@BD_DATABASE=p2/.beads/beads.db", "@BEADS_DB=p3/.beads/beads.db", *LIST])
case("review_env_db_fallback_beads_db",
     bundle(root={"p3/.beads/issues.jsonl": OTHER}, **{"issues.jsonl": ONE}),
     ["@bundle", "@BEADS_DB=p3/.beads/beads.db", *LIST])
case("review_env_beads_dir_blank_ignored",
     bundle(**{"issues.jsonl": ONE}),
     ["@bundle", "@BEADS_DIR=   ", *LIST])

# routes.jsonl & town routing
case("review_route_comments_and_blank",
     bundle(root={"e1/.beads/issues.jsonl": _R52_EXT1},
            **{"issues.jsonl": ONE, "routes.jsonl": '# comment\n\n{"prefix":"ext1-","path":"e1"}\n'}),
     ["@bundle", "show", "ext1-1", "--json"])
case("review_route_dot_path_town",
     bundle(root={"mayor/town.json": "{}\n", "sub/.beads/issues.jsonl": ONE},
            **{"issues.jsonl": _R52_TWN1, "routes.jsonl": '{"prefix":"twn-","path":"."}\n'}),
     ["@bundle", "@in=sub", "show", "twn-1", "--json"])
case("review_route_target_redirect",
     bundle(root={"e1/.beads/redirect": "../../real/.beads\n", "real/.beads/issues.jsonl": _R52_EXT1},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"e1"}\n'}),
     ["@bundle", "show", "ext1-1", "--json"])
case("review_route_local_overrides_town",
     bundle(root={
         "mayor/town.json": "{}\n",
         "from_town/.beads/issues.jsonl": jsonl(issue("ext1-1", title="From Town")),
         "sub/from_local/.beads/issues.jsonl": jsonl(issue("ext1-1", title="From Local")),
         "sub/.beads/issues.jsonl": ONE,
         "sub/.beads/routes.jsonl": '{"prefix":"ext1-","path":"from_local"}\n',
     }, **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"from_town"}\n'}),
     ["@bundle", "@in=sub", "show", "ext1-1", "--json"])
case("review_route_mixed_local_ext_show_json",
     bundle(root={"e1/.beads/issues.jsonl": _R52_EXT1},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"e1"}\n'}),
     ["@bundle", "show", "a-1", "ext1-1", "--json"])
case("review_route_two_ext_show_json",
     bundle(root={"e1/.beads/issues.jsonl": _R52_EXT1, "e2/.beads/issues.jsonl": _R52_EXT2},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"e1"}\n{"prefix":"ext2-","path":"e2"}\n'}),
     ["@bundle", "show", "ext1-1", "ext2-1", "--json"])
case("review_route_mixed_local_ext_show_text",
     bundle(root={"e1/.beads/issues.jsonl": _R52_EXT1},
            **{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"e1"}\n'}),
     ["@bundle", "show", "a-1", "ext1-1"])
case("review_route_missing_target_fail",
     bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{"prefix":"ext1-","path":"missing"}\n'}),
     ["@bundle", "show", "ext1-1", "--json"])
case("review_route_bad_json_fail",
     bundle(**{"issues.jsonl": ONE, "routes.jsonl": '{bad\n'}),
     ["@bundle", "show", "a-1", "--json"])

# ============================================================================
# Group 4 (S73.4): show --no-db, inherited_context, sync external deps
# ============================================================================
_R52_NODB_EXT = jsonl(
    issue("a-0", title="Parent One"),
    issue("a-0b", title="Parent Two"),
    issue("a-1", title="Detailed", status="inprogress", description="Desc text", design="Design text",
          prerequisites="- [x] pre", acceptance_criteria="- [ ] todo", notes="Note text",
          assignee="bob", owner="alice", external_ref="gh-42", due_at="2026-10-01T00:00:00Z",
          defer_until="2026-09-25T14:13:20Z", estimated_minutes=90,
          bypassed_policy=True, bypass_reason="urgent", policy_gates_fired=["close_reason_min_length"],
          dependencies=[
              dep("a-1", "external:proj:cap-1", kind="blocks"),
              dep("a-1", "a-0", kind="parent-child"),
              dep("a-1", "a-0b", kind="parent-child"),
          ]),
)
case("review_nodb_ext_dep_json", _R52_NODB_EXT, ["show", "a-1", "--no-db", "--json"])
case("review_nodb_ext_dep_text", _R52_NODB_EXT, ["show", "a-1", "--no-db"])
case("review_nodb_missing_id_fail", ONE, ["show", "a-999", "--no-db", "--json"])

_R52_INH_CFG = "inherited_context:\n  enabled: true\n"
_R52_INH_JSON = jsonl(
    issue("e-1", title='Root "A" \\ \'B\'', issue_type="epic", agent_context='{"goal":"ship","step":1}'),
    issue("c-1", title="Child 1", status="in_progress", dependencies=[dep("c-1", "e-1", kind="parent-child")]),
    issue("c-2", title="Child 2", status="open", dependencies=[dep("c-2", "e-1", kind="parent-child")]),
    issue("c-3", title="Child 3", status="open", dependencies=[dep("c-3", "e-1", kind="parent-child")]),
)
_R52_INH_NONEPIC = jsonl(
    issue("r-1", title="Root Task", issue_type="task", agent_context="Root rules"),
    issue("p-1", title="Parent Task", issue_type="task", agent_context="Parent rules",
          dependencies=[dep("p-1", "r-1", kind="parent-child")]),
    issue("c-1", title="Child Task", dependencies=[dep("c-1", "p-1", kind="parent-child")]),
)
_R52_INH_MID_EPIC = jsonl(
    issue("r-1", title="Top Task", issue_type="task", agent_context="Top task rules"),
    issue("e-1", title="Mid Epic", issue_type="epic", agent_context="Mid epic rules",
          dependencies=[dep("e-1", "r-1", kind="parent-child")]),
    issue("p-1", title="Parent Task", issue_type="task", agent_context="Parent rules",
          dependencies=[dep("p-1", "e-1", kind="parent-child")]),
    issue("c-1", title="Child Task", dependencies=[dep("c-1", "p-1", kind="parent-child")]),
)
_R52_INH_EDGE = jsonl(
    issue("t-1", title="Dead Root", issue_type="epic", status="tombstone", deleted_at=T, agent_context="Dead ctx"),
    issue("p-ok", title="Live Parent", issue_type="task", agent_context="Live parent ctx",
          dependencies=[dep("p-ok", "t-1", kind="parent-child")]),
    issue("p-blank", title="Blank Parent", issue_type="task", agent_context="   \n  "),
    issue("c-live", title="Child Of Live", dependencies=[dep("c-live", "p-ok", kind="parent-child")]),
    issue("c-dead", title="Child Of Dead", dependencies=[dep("c-dead", "t-1", kind="parent-child")]),
    issue("c-blank", title="Child Of Blank", dependencies=[dep("c-blank", "p-blank", kind="parent-child")]),
)
_R52_INH_CYCLE = jsonl(
    issue("p-1", title="P1", agent_context="ctx1", dependencies=[dep("p-1", "p-2", kind="parent-child")]),
    issue("p-2", title="P2", agent_context="ctx2", dependencies=[dep("p-2", "p-1", kind="parent-child")]),
    issue("c-1", title="C1", dependencies=[dep("c-1", "p-1", kind="parent-child")]),
)

case("review_inh_json_pretty_text", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1"])
case("review_inh_json_raw_in_json", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1", "--json"])
case("review_inh_show_nodb_json", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1", "--no-db", "--json"])
case("review_inh_show_nodb_text", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1", "--no-db"])
case("review_inh_root_non_epic_text", bundle(**{"issues.jsonl": _R52_INH_NONEPIC, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1"])
case("review_inh_root_non_epic_json", bundle(**{"issues.jsonl": _R52_INH_NONEPIC, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1", "--json"])
case("review_inh_mid_epic_over_root_task", bundle(**{"issues.jsonl": _R52_INH_MID_EPIC, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1", "--json"])
case("review_inh_parent_task_only", bundle(**{"issues.jsonl": _R52_INH_EDGE, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-live", "--json"])
case("review_inh_tombstone_parent_empty", bundle(**{"issues.jsonl": _R52_INH_EDGE, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-dead", "--json"])
case("review_inh_blank_ctx_skipped", bundle(**{"issues.jsonl": _R52_INH_EDGE, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-blank", "--json"])
case("review_inh_cycle_stops", bundle(**{"issues.jsonl": _R52_INH_CYCLE, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "show", "c-1"])
case("review_inh_env_false_overrides_cfg", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "@BR_INHERITED_CONTEXT=false", "show", "c-1", "--json"])
case("review_inh_env_no_overrides_cfg", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "@BR_INHERITED_CONTEXT=NO", "show", "c-1", "--json"])
case("review_inh_env_empty_overrides_cfg", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "@BR_INHERITED_CONTEXT=", "show", "c-1", "--json"])
case("review_inh_env_yes_enables", bundle(**{"issues.jsonl": _R52_INH_JSON}),
     ["@bundle", "@BR_INHERITED_CONTEXT=yes", "show", "c-1", "--json"])
case("review_inh_update_claim_text", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "update", "c-2", "--claim"])
case("review_inh_update_already_inprog_noop", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "update", "c-1", "-s", "in_progress", "--notes", "still working"])
case("review_inh_update_two_children_text", bundle(**{"issues.jsonl": _R52_INH_JSON, "config.yaml": _R52_INH_CFG}),
     ["@bundle", "update", "c-2", "c-3", "-s", "in_progress"])

# Sync with external deps
_R52_SYNC_EXT = jsonl(
    issue("a-1", title="With Ext Dep", dependencies=[dep("a-1", "external:proj:cap-1", kind="blocks")]),
)
_R52_SYNC_EXT_WISP = jsonl(
    issue("a-1", title="With Ext Dep", dependencies=[dep("a-1", "external:proj:cap-1", kind="blocks")]),
    issue("a-wisp-1", title="Wisp", ephemeral=True),
)
case("review_sync_ext_dep_flush", bundle(**{"issues.jsonl": _R52_SYNC_EXT}),
     ["@bundle", "sync", "--flush-only", "--json"])
case("review_sync_ext_dep_status_wisp", bundle(**{"issues.jsonl": _R52_SYNC_EXT_WISP}),
     ["@bundle", "sync", "--status", "--json"])

# ============================================================================
# Group 5 (S73.5): policy.yaml workflow, status_groups, and all 5 close_policy gates
# ============================================================================
_R52_REWORK = jsonl(
    issue("a-1", title="Open one", status="open"),
    issue("a-2", title="Rework one", status="rework"),
)
case("review_pol_ready_group_blank_fallback",
     bundle(**{"issues.jsonl": _R52_REWORK, "policy.yaml": 'workflow:\n  status_groups:\n    ready: ["", "   "]\n'}),
     ["@bundle", "ready", "--json"])
case("review_pol_ready_group_dedup_ci",
     bundle(**{"issues.jsonl": _R52_REWORK, "policy.yaml": "workflow:\n  status_groups:\n    ready: [Rework, rework, OPEN]\n"}),
     ["@bundle", "ready", "--json"])
case("review_pol_ready_group_strict_bad",
     bundle(**{"issues.jsonl": _R52_REWORK, "policy.yaml": "workflow:\n  strict: true\n  statuses: [open]\n  status_groups:\n    ready: [open, bogus]\n"}),
     ["@bundle", "ready", "--json"])
case("review_pol_ready_group_nonstrict_ok",
     bundle(**{"issues.jsonl": _R52_REWORK, "policy.yaml": "workflow:\n  strict: false\n  statuses: [open]\n  status_groups:\n    ready: [open, bogus]\n"}),
     ["@bundle", "ready", "--json"])
case("review_pol_ready_text_empty_custom",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  status_groups:\n    ready: [rework]\n"}),
     ["@bundle", "ready"])
case("review_pol_list_text_custom",
     bundle(**{"issues.jsonl": _R52_REWORK, "policy.yaml": "workflow:\n  statuses: [open, rework]\n"}),
     ["@bundle", "list", "--status", "rework"])
case("review_pol_list_text_empty_custom",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, rework]\n"}),
     ["@bundle", "list", "--status", "rework"])
case("review_pol_list_csv_empty_custom",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, rework]\n"}),
     ["@bundle", "list", "--status", "rework", "--format", "csv"])
case("review_gate_two_on_one_transition",
     bundle(**{"issues.jsonl": ONE,
               "policy.yaml": 'workflow:\n  statuses: [open, in_progress]\n  gates:\n    "open -> in_progress":\n      require_all: [ci_green, security_ok]\n'}),
     ["@bundle", "gate", "report", "a-1", "--to", "in_progress", "--gate", "security_ok", "--provider", "security_ok", "--status", "pass", "--json"])
case("review_gate_two_unlisted_fail",
     bundle(**{"issues.jsonl": ONE,
               "policy.yaml": 'workflow:\n  statuses: [open, in_progress]\n  gates:\n    "open -> in_progress":\n      require_all: [ci_green, security_ok]\n'}),
     ["@bundle", "gate", "report", "a-1", "--to", "in_progress", "--gate", "other_gate", "--provider", "other_gate", "--status", "pass", "--json"])
case("review_pol_create_strict_reject",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  strict: true\n  statuses: [rework]\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_pol_create_strict_allow",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  strict: true\n  statuses: [open, rework]\n"}),
     ["@bundle", "create", "New", "--json"])
case("review_pol_q_strict_reject",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  strict: true\n  statuses: [rework]\n"}),
     ["@bundle", "q", "Quick", "--json"])
case("review_pol_unknown_key_warn",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "future_flag: true\n"}),
     ["@bundle", *LIST])

# Gate 1: require_close_reason
case("review_cpol_reason_min0_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 0\n"}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_reason_utf8_exact_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 4\n"}),
     ["@bundle", "close", "a-1", "-r", "  éééé  ", "--json"])
case("review_cpol_reason_utf8_short_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 4\n"}),
     ["@bundle", "close", "a-1", "-r", "  ééé  ", "--json"])

# Gate 2: require_acceptance_criteria_satisfied
_R52_POL_AC = "close_policy:\n  require_acceptance_criteria_satisfied:\n    enabled: true\n"
case("review_cpol_ac_desc_no_heading_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="Notes:\n- [ ] unchecked item\n")), "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_desc_other_heading_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="# Overview\n- [ ] not ac\n")), "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_desc_ac_heading_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="# Overview\n- [x] ok\n## Acceptance Criteria\n- [ ] pending\n# Later\n- [x] fine\n")),
               "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_after_ac_heading_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", description="## Acceptance Criteria\n- [x] done\n## Notes\n- [ ] outside\n")),
               "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_design_star_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", design="* [ ] open design task\n")), "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_notes_plus_tab_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", notes="+ [\t] tab box\n")), "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_tilde_fence_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="~~~\n- [ ] fenced\n~~~\n- [x] real\n")),
               "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_ac_empty_brackets_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", acceptance_criteria="- [] not a checkbox\n")),
               "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "--json"])

# Gate 3: forbid_self_close_after_in_progress (using SQLite events table!)
_R52_POL_SELF = "close_policy:\n  forbid_self_close_after_in_progress:\n    enabled: true\n"
_R52_DB_SELF_ALICE = _s52_sql("clean", [
    "insert into events (issue_id, event_type, actor, old_value, new_value, created_at) "
    "values ('a-1', 'status_changed', 'alice', 'open', 'in_progress', '2026-09-21 10:00:00')",
], text=ONE, **{"policy.yaml": _R52_POL_SELF})
_R52_DB_SELF_TWO_EV = _s52_sql("clean", [
    "insert into events (issue_id, event_type, actor, old_value, new_value, created_at) "
    "values ('a-1', 'status_changed', 'alice', 'open', 'in_progress', '2026-09-21 10:00:00')",
    "insert into events (issue_id, event_type, actor, old_value, new_value, created_at) "
    "values ('a-1', 'status_changed', 'bob', 'open', 'in_progress', '2026-09-21 11:00:00')",
], text=ONE, **{"policy.yaml": _R52_POL_SELF})
_R52_DB_SELF_TIE_ID = _s52_sql("clean", [
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, created_at) "
    "values (10, 'a-1', 'status_changed', 'alice', 'open', 'in_progress', '2026-09-21 10:00:00')",
    "insert into events (id, issue_id, event_type, actor, old_value, new_value, created_at) "
    "values (20, 'a-1', 'status_changed', 'bob', 'open', 'in_progress', '2026-09-21 10:00:00')",
], text=ONE, **{"policy.yaml": _R52_POL_SELF})

case("review_cpol_self_same_actor_fail", _R52_DB_SELF_ALICE, ["@bundle", "close", "a-1", "--actor", "alice", "--json"])
case("review_cpol_self_diff_actor_ok", _R52_DB_SELF_ALICE, ["@bundle", "close", "a-1", "--actor", "bob", "--json"])
case("review_cpol_self_case_diff_ok", _R52_DB_SELF_ALICE, ["@bundle", "close", "a-1", "--actor", "Alice", "--json"])
case("review_cpol_self_latest_alice_ok", _R52_DB_SELF_TWO_EV, ["@bundle", "close", "a-1", "--actor", "alice", "--json"])
case("review_cpol_self_latest_bob_fail", _R52_DB_SELF_TWO_EV, ["@bundle", "close", "a-1", "--actor", "bob", "--json"])
case("review_cpol_self_tie_id_bob_fail", _R52_DB_SELF_TIE_ID, ["@bundle", "close", "a-1", "--actor", "bob", "--json"])
case("review_cpol_self_bypass_json", _R52_DB_SELF_ALICE,
     ["@bundle", "close", "a-1", "--actor", "alice", "--bypass-policy", "--bypass-reason", "solo review", "--json"])

# Gate 4: require_typed_references
_R52_POL_REFS = "close_policy:\n  require_typed_references:\n    enabled: true\n"
_R52_POL_REFS_COMMIT = "close_policy:\n  require_typed_references:\n    enabled: true\n    required_kinds: [commit]\n"
_R52_POL_REFS_CUSTOM = "close_policy:\n  require_typed_references:\n    enabled: true\n    required_kinds: [Ticket]\n"
for _tag, _reason in (
    ("pr", "fixed in (pr:42)"),
    ("reviewer", "ok,reviewer:alice"),
    ("investigation", "[investigation:inv-1]"),
    ("agent_mail", "see agent-mail:m-9"),
    ("dashboard", "verified dashboard:d-7"),
):
    case(f"review_cpol_refs_builtin_{_tag}_ok",
         bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS}),
         ["@bundle", "close", "a-1", "-r", _reason, "--json"])
case("review_cpol_refs_1char_kind_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS}),
     ["@bundle", "close", "a-1", "-r", "a:123", "--json"])
case("review_cpol_refs_upper_kind_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS}),
     ["@bundle", "close", "a-1", "-r", "COMMIT:abc", "--json"])
case("review_cpol_refs_space_val_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS}),
     ["@bundle", "close", "a-1", "-r", "commit: abc", "--json"])
case("review_cpol_refs_comma_val_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS}),
     ["@bundle", "close", "a-1", "-r", "commit:,foo", "--json"])
case("review_cpol_refs_prefixed_kind_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS_COMMIT}),
     ["@bundle", "close", "a-1", "-r", "x-commit:abc", "--json"])
case("review_cpol_refs_custom_case_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_POL_REFS_CUSTOM}),
     ["@bundle", "close", "a-1", "-r", "ticket:123", "--json"])

# Gate 5: forbid_close_with_deferred_dependents
_R52_POL_DEF = "close_policy:\n  forbid_close_with_deferred_dependents:\n    enabled: true\n"
case("review_cpol_defdep_related_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2", status="deferred", dependencies=[dep("a-2", "a-1", kind="related")])),
               "policy.yaml": _R52_POL_DEF}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_defdep_open_dep_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2", status="open", dependencies=[dep("a-2", "a-1", kind="blocks")])),
               "policy.yaml": _R52_POL_DEF}),
     ["@bundle", "close", "a-1", "--json"])
case("review_cpol_defdep_bypass_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1"), issue("a-2", status="deferred", dependencies=[dep("a-2", "a-1", kind="blocks")])),
               "policy.yaml": _R52_POL_DEF}),
     ["@bundle", "close", "a-1", "--bypass-policy", "--bypass-reason", "override defdep", "--json"])

# All 5 gates together + bypass edge cases + multi-id with closed + open
_R52_POL_ALL5 = (
    "close_policy:\n"
    "  require_close_reason:\n    enabled: true\n    min_length: 20\n"
    "  require_acceptance_criteria_satisfied:\n    enabled: true\n"
    "  forbid_self_close_after_in_progress:\n    enabled: true\n"
    "  require_typed_references:\n    enabled: true\n"
    "  forbid_close_with_deferred_dependents:\n    enabled: true\n"
)
_R52_DB_ALL5 = _s52_sql("clean", [
    "update issues set acceptance_criteria = '- [ ] pending' where id = 'a-1'",
    "insert into issues (id, title, status, priority, issue_type, created_at, updated_at) "
    "values ('a-2', 'Def', 'deferred', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z')",
    "insert into dependencies (issue_id, depends_on_id, type, created_at, created_by) "
    "values ('a-2', 'a-1', 'blocks', '2026-01-02T03:04:05Z', 'import')",
    "insert into events (issue_id, event_type, actor, old_value, new_value, created_at) "
    "values ('a-1', 'status_changed', 'alice', 'open', 'in_progress', '2026-09-21 10:00:00')",
], text=jsonl(
    issue("a-1", acceptance_criteria="- [ ] pending"),
    issue("a-2", title="Def", status="deferred", dependencies=[dep("a-2", "a-1", kind="blocks")]),
), **{"policy.yaml": _R52_POL_ALL5})
case("review_cpol_all5_bypass_order", _R52_DB_ALL5,
     ["@bundle", "close", "a-1", "--actor", "alice", "-r", "short", "--bypass-policy", "--bypass-reason", "all five", "--json"])
case("review_cpol_bypass_no_violation",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 5\n"}),
     ["@bundle", "close", "a-1", "-r", "enough text", "--bypass-policy", "--bypass-reason", "precaution", "--json"])
case("review_cpol_bypass_reason_blank_no_flag",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 5\n"}),
     ["@bundle", "close", "a-1", "-r", "enough text", "--bypass-reason", "   ", "--json"])
case("review_cpol_bypass_reason_no_flag_fail",
     bundle(**{"issues.jsonl": ONE}),
     ["@bundle", "close", "a-1", "--bypass-reason", "oops", "--json"])
case("review_cpol_bypass_blank_reason_fail",
     bundle(**{"issues.jsonl": ONE}),
     ["@bundle", "close", "a-1", "--bypass-policy", "--bypass-reason", "   ", "--json"])
case("review_cpol_multi_closed_and_open_pass",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="closed", closed_at=T, acceptance_criteria="- [ ] ignored"),
                                     issue("a-2", status="open")),
               "policy.yaml": _R52_POL_AC}),
     ["@bundle", "close", "a-1", "a-2", "--json"])

# ============================================================================
# Group 6 (S73.6): Slice 35 — audit (record, coordination, label) & capacity (exempt, renew, revoke, policy)
# ============================================================================
# Audit record
case("review_arec_neg_exit_code", ONE,
     ['@stdin={"id":"int-neg1","kind":"tool_call","exit_code":-1}', "audit", "record", "--stdin", "--json"])
case("review_arec_i32_min_ok", ONE,
     ['@stdin={"id":"int-min1","kind":"tool_call","exit_code":-2147483648}', "audit", "record", "--stdin", "--json"])
case("review_arec_i32_over_fail", ONE,
     ['@stdin={"id":"int-ov1","kind":"tool_call","exit_code":2147483648}', "audit", "record", "--stdin", "--json"])
case("review_arec_i32_under_fail", ONE,
     ['@stdin={"id":"int-un1","kind":"tool_call","exit_code":-2147483649}', "audit", "record", "--stdin", "--json"])
case("review_arec_extra_map_order", ONE,
     ['@stdin={"id":"int-ex1","kind":"llm_call","extra":{"z":1,"a":"two","nested":{"k":true}}}', "audit", "record", "--stdin", "--json"])
case("review_arec_unknown_key_ignored", ONE,
     ['@stdin={"id":"int-unk1","kind":"llm_call","unknown_key":42}', "audit", "record", "--stdin", "--json"])
case("review_arec_actor_override_cli", ONE,
     ['@stdin={"id":"int-act1","kind":"llm_call","actor":"from-json"}', "audit", "record", "--stdin", "--actor", "from-cli", "--json"])
case("review_arec_created_at_preserved", ONE,
     ['@stdin={"id":"int-ts1","kind":"llm_call","created_at":"2026-01-02T03:04:05Z"}', "audit", "record", "--stdin", "--json"])
case("review_arec_underscore_beads",
     _s52_raw_bundle(**{"_beads/issues.jsonl": ONE, "_beads/config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", '@stdin={"id":"int-ub1","kind":"llm_call"}', "audit", "record", "--stdin", "--json"])
case("review_arec_appends_existing",
     bundle(**{"issues.jsonl": ONE, "interactions.jsonl": '{"id":"int-0","kind":"llm_call"}\n'}),
     ["@bundle", '@stdin={"id":"int-1","kind":"tool_call"}', "audit", "record", "--stdin", "--json"])
case("review_arec_all_fields_json", ONE,
     ['@stdin={"id":"int-all","kind":"tool_call","issue_id":"a-1","model":"m","prompt":"p","response":"r","error":"e","tool_name":"t","exit_code":0,"parent_id":"int-0","label":"good","reason":"ok","extra":{"k":"v"}}',
      "audit", "record", "--stdin", "--json"])
case("review_arec_nokind_blank_nostdin", ONE,
     ["audit", "record", "--kind", "   ", "--json"])
case("review_arec_env_toon", ONE,
     ["@BR_OUTPUT_FORMAT=toon", '@stdin={"id":"int-tn1","kind":"llm_call"}', "audit", "record", "--stdin"])
case("review_arec_quiet", ONE,
     ['@stdin={"id":"int-q1","kind":"llm_call"}', "audit", "record", "--stdin", "-q"])

# Audit coordination
case("review_acoord_claims_not_array_fail", ONE,
     ['@stdin={"claims":"nope"}', "audit", "coordination", "--stdin", "--json"])
case("review_acoord_claim_missing_issue_id", ONE,
     ['@stdin={"claims":[{"issue":{},"assessment":{"classification":"c","recommended_action":"a"},"evidence_summary":"e"}]}',
      "audit", "coordination", "--stdin", "--json"])
case("review_acoord_claim_missing_class", ONE,
     ['@stdin={"claims":[{"issue":{"id":"a-1"},"assessment":{"recommended_action":"a"},"evidence_summary":"e"}]}',
      "audit", "coordination", "--stdin", "--json"])
case("review_acoord_claim_missing_action", ONE,
     ['@stdin={"claims":[{"issue":{"id":"a-1"},"assessment":{"classification":"c"},"evidence_summary":"e"}]}',
      "audit", "coordination", "--stdin", "--json"])
case("review_acoord_claim_missing_evidence", ONE,
     ['@stdin={"claims":[{"issue":{"id":"a-1"},"assessment":{"classification":"c","recommended_action":"a"}}]}',
      "audit", "coordination", "--stdin", "--json"])
case("review_acoord_empty_array_ok", ONE,
     ["@stdin=[]", "audit", "coordination", "--stdin", "--json"])
case("review_acoord_jsonl_multi_empty_ok", ONE,
     ['@stdin={"claims":[]}\n\n{"claims":[]}\n', "audit", "coordination", "--stdin", "--json"])
case("review_acoord_key_order_hash", ONE,
     ['@stdin={"b":2,"claims":[],"a":{"y":1,"x":2}}', "audit", "coordination", "--stdin", "--json"])
case("review_acoord_long_command_empty_ok", ONE,
     ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--command", "x" * 300, "--json"])
case("review_acoord_bad_jsonl_line2_fail", ONE,
     ['@stdin={"claims":[]}\n{bad\n', "audit", "coordination", "--stdin", "--json"])
case("review_acoord_no_stdin_fail", ONE,
     ["audit", "coordination", "--json"])

# Audit label
case("review_alabel_blank_entry_id", ONE, ["audit", "label", "   ", "--label", "good", "--json"])
case("review_alabel_malformed_lines_miss",
     bundle(**{"issues.jsonl": ONE, "interactions.jsonl": '{bad\n{"id":"other"}\n'}),
     ["@bundle", "audit", "label", "int-missing", "--label", "good", "--json"])
case("review_alabel_underscore_miss",
     _s52_raw_bundle(**{"_beads/issues.jsonl": ONE, "_beads/config.yaml": "issue_prefix: zz\n",
                        "_beads/interactions.jsonl": '{"id":"other","kind":"llm_call"}\n'}),
     ["@bundle", "audit", "label", "int-missing", "--label", "good", "--json"])
case("review_alabel_no_interactions_file", ONE, ["audit", "label", "int-missing", "--label", "good", "--json"])

# Capacity exempt / renew / revoke + policy validation + lazy expire + enforcement
_R52_CAP_REQ_EXP = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n        hard: 1\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
    "      require_expiry: true\n"
    "      max_ttl_seconds: 3600\n"
)
_R52_CAP_BASE = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, review, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n        hard: 1\n"
    "    groups:\n"
    "      wip:\n        statuses: [in_progress, blocked]\n        hard: 2\n"
    "    exemptions:\n"
    "      providers: [lead, ops]\n"
    "      require_expiry: false\n"
    "      max_ttl_seconds: 86400\n"
)
_R52_CAP_ADM_SCOPE = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, review, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n        hard: 1\n"
    "    admission:\n"
    "      - name: guard_blocked\n"
    "        transitions:\n"
    "          from: [open]\n"
    "          to: [in_progress]\n"
    "        require_below:\n"
    "          statuses:\n"
    "            blocked: 2\n"
    "    scopes:\n"
    "      actor:\n"
    "        statuses:\n"
    "          review:\n            hard: 1\n"
    "        groups:\n"
    "          scoped_pool:\n            statuses: [in_progress, review]\n            hard: 2\n"
    "    exemptions:\n"
    "      providers: [lead]\n"
)
_R52_CAP_ACTIVE_REQ = _s52_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T15:00:00+00:00')",
], text=ONE, **{"policy.yaml": _R52_CAP_REQ_EXP})
_R52_CAP_EXPIRED = _s52_sql("clean", [
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
], text=ONE, **{"policy.yaml": _R52_CAP_BASE})

case("review_cap_require_expiry_exempt_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_REQ_EXP}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_require_expiry_exempt_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_REQ_EXP}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "+1h", "--robot"])
case("review_cap_require_expiry_renew_fail",
     _R52_CAP_ACTIVE_REQ,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--robot"])
case("review_cap_require_expiry_renew_ok",
     _R52_CAP_ACTIVE_REQ,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--robot"])
case("review_cap_max_ttl_exempt_over_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_REQ_EXP}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "+2h", "--robot"])
case("review_cap_expires_now_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "2026-09-21T14:13:20Z", "--robot"])
case("review_cap_expires_blank_is_none",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--expires", "   ", "--robot"])
case("review_cap_policy_max_ttl_zero_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead]\n      max_ttl_seconds: 0\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_soft_gt_hard_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 5\n        hard: 2\n    exemptions:\n      providers: [lead]\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_dup_provider_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: [lead, LEAD]\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_empty_providers_fail",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        hard: 1\n    exemptions:\n      providers: []\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_admission_status_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_ADM_SCOPE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "blocked", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_scoped_status_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_ADM_SCOPE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "review", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_scoped_group_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_ADM_SCOPE}),
     ["@bundle", "capacity", "exempt", "a-1", "--group", "scoped_pool", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_policy_flow_style_ok",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow: { statuses: [open, in_progress], capacity: { statuses: { in_progress: { hard: 1 } }, exemptions: { providers: [lead] } } }\n"}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "r", "--robot"])
case("review_cap_renew_expired_marks_db",
     _R52_CAP_EXPIRED,
     ["@bundle", "capacity", "renew", "a-1", "--status", "in_progress", "--provider", "lead", "--expires", "+1h", "--robot"])
case("review_cap_revoke_expired_marks_db",
     _R52_CAP_EXPIRED,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "lead", "--robot"])
case("review_cap_regrant_over_expired_ok",
     _R52_CAP_EXPIRED,
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "ops", "--reason", "fresh grant", "--robot"])
case("review_cap_partial_id_exempt_ok",
     bundle(**{"issues.jsonl": jsonl(issue("zz-abc12", title="Partial target")), "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "abc", "--status", "in_progress", "--provider", "lead", "--reason", "partial", "--robot"])
case("review_cap_nodb_config_exempt",
     bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nno-db: true\n", "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "nodb", "--robot"])
case("review_cap_auto_import_new_issue",
     _s52_sql("clean", [], text=jsonl(issue("a-1"), issue("a-2", title="Added in JSONL")), **{"policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-2", "--status", "in_progress", "--provider", "lead", "--reason", "imported", "--robot"])
case("review_cap_revoke_unauth_provider_ok",
     _R52_CAP_ACTIVE_REQ,
     ["@bundle", "capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "emergency-admin", "--reason", "override", "--robot"])
case("review_cap_exempt_text_output",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "plain"])
case("review_cap_exempt_quiet",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "quiet", "-q"])
case("review_cap_exempt_env_toon",
     bundle(**{"issues.jsonl": ONE, "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "@BR_OUTPUT_FORMAT=toon", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "lead", "--reason", "toon"])
case("review_cap_update_hard_limit_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="open")),
               "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])
_R52_CAP_EXEMPT_ACTIVE_DB = _s52_sql("clean", [
    "update issues set status = 'in_progress' where id = 'a-1'",
    "insert into issues (id, title, status, priority, issue_type, created_at, updated_at) "
    "values ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00')",
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T16:00:00+00:00')",
], text=jsonl(issue("a-1", status="in_progress"), issue("a-2", title="A-2", status="open")), **{"policy.yaml": _R52_CAP_BASE})
_R52_CAP_EXEMPT_EXPIRED_DB = _s52_sql("clean", [
    "update issues set status = 'in_progress' where id = 'a-1'",
    "insert into issues (id, title, status, priority, issue_type, created_at, updated_at) "
    "values ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00')",
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'lead', 'hotfix', 'alice', '2026-09-20 10:00:00', '2026-09-21T10:00:00+00:00')",
], text=jsonl(issue("a-1", status="in_progress"), issue("a-2", title="A-2", status="open")), **{"policy.yaml": _R52_CAP_BASE})
_R52_CAP_EXEMPT_UNAUTH_DB = _s52_sql("clean", [
    "update issues set status = 'in_progress' where id = 'a-1'",
    "insert into issues (id, title, status, priority, issue_type, created_at, updated_at) "
    "values ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05+00:00', '2026-01-02T03:04:05+00:00')",
    "insert into capacity_exemptions (issue_id, capacity_kind, capacity_name, provider, reason, granted_by, granted_at, expires_at) "
    "values ('a-1', 'status', 'in_progress', 'former-lead', 'hotfix', 'alice', '2026-09-21 10:00:00', '2026-09-21T16:00:00+00:00')",
], text=jsonl(issue("a-1", status="in_progress"), issue("a-2", title="A-2", status="open")), **{"policy.yaml": _R52_CAP_BASE})
case("review_cap_update_exempt_allows", _R52_CAP_EXEMPT_ACTIVE_DB,
     ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])
case("review_cap_update_leave_ends_exemption", _R52_CAP_EXEMPT_ACTIVE_DB,
     ["@bundle", "update", "a-1", "-s", "open", "--json"])
case("review_cap_update_expired_exemption_blocks", _R52_CAP_EXEMPT_EXPIRED_DB,
     ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])
case("review_cap_update_unauth_exemption_blocks", _R52_CAP_EXEMPT_UNAUTH_DB,
     ["@bundle", "update", "a-2", "-s", "in_progress", "--json"])
case("review_cap_update_group_hard_limit_fail",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="blocked"), issue("a-3", status="open")),
               "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "update", "a-3", "-s", "blocked", "--json"])
case("review_cap_update_soft_limit_warns",
     bundle(**{"issues.jsonl": ONE,
               "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      in_progress:\n        soft: 1\n        hard: 2\n"}),
     ["@bundle", "update", "a-1", "-s", "in_progress", "--json"])
case("review_cap_update_drain_overfull_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="in_progress")),
               "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "update", "a-2", "-s", "open", "--json"])
case("review_cap_update_same_status_ok",
     bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="in_progress")),
               "policy.yaml": _R52_CAP_BASE}),
     ["@bundle", "update", "a-1", "-s", "in_progress", "--notes", "still here", "--json"])
case("review_cap_create_hard_limit_fail",
     bundle(**{"issues.jsonl": ONE,
               "policy.yaml": "workflow:\n  statuses: [open, in_progress]\n  capacity:\n    statuses:\n      open:\n        hard: 1\n"}),
     ["@bundle", "create", "Second", "--json"])

# ============================================================================
# 12-26 (S73.1): numbers that br's reader writes otherwise than the core did (legacy/yamldiff): a sign before a radix, `-0`,
# `.NaN`, a float that ryu shortens or writes with an exponent, an integer past 128 bits (a float), a signed radix integer of
# 65 to 128 bits (a failure); and a `...` marker before any document, which br's reader fails on
# ============================================================================
_R52_ADD = ["@bundle", "comments", "add", "a-1", "hi", "--json"]
for _n52, _v52 in (
    ("neg_hex", "-0x10"), ("plus_hex", "+0x1f"), ("neg_oct", "-0o17"), ("plus_bin", "+0b101"), ("neg_zero", "-0"),
    ("neg_hex_64_min", "-0x8000000000000000"), ("nan_mixed", ".NaN"), ("nan_upper", ".NAN"), ("inf_mixed", ".Inf"),
    ("neg_inf_upper", "-.INF"), ("plus_inf", "+.inf"), ("long_float", "18446744073709551616.5"),
    ("many_digits", "0.1000000000000000055511151231257827"), ("exp_20", "1e20"), ("exp_neg_7", "1e-7"),
    ("exp_underflow", "1e-400"), ("exp_300", "1.5e300"), ("past_128", "1701411834604692317316873037158841057297"),
    ("neg_past_128", "-1701411834604692317316873037158841057297"), ("big_int_dot", "12345678901234567890.0"),
    ("seventeen", "0.30000000000000004"), ("sixteen_digits", "1234567890123456.7"), ("neg_float_zero", "-0.0"),
):
    case(f"review_yaml_num_{_n52}_actor", bundle(**{"issues.jsonl": ONE, "config.yaml": f"actor: {_v52}\n"}), _R52_ADD)
for _n52, _v52 in (
    ("neg_hex_65", "-0x8000000000000001"), ("plus_hex_65", "+0x10000000000000000"),
    ("neg_bin_65", "-0b1" + "0" * 64), ("plus_oct_65", "+0o2000000000000000000000"),
):
    case(f"review_yaml_num_{_n52}_fail", configured(f"x: {_v52}\n"), ["@bundle", *LIST])
for _n52, _v52 in (("plus_hex", "+0x1f"), ("nan", ".NaN"), ("exp_20", "1e20"), ("neg_zero", "-0")):
    case(f"review_yaml_num_prefix_{_n52}", bundle(**{"issues.jsonl": ONE, "config.yaml": f"issue_prefix: {_v52}\n"}),
         ["@bundle", "create", "New", "--json"])
for _n52, _t52 in (
    ("first", "...\n"), ("after_comment", "# c\n...\nissue_prefix: zz\n"), ("with_comment", "... # c\n"),
    ("after_start", "---\n...\n"), ("after_content", "issue_prefix: zz\n...\n"), ("then_doc", "---\n...\nissue_prefix: zz\n"),
    ("between", "issue_prefix: zz\n...\nx: 1\n"), ("four_dots", "....\n"),
):
    case(f"review_yaml_docend_{_n52}", bundle(**{"issues.jsonl": ONE, "config.yaml": _t52}), ["@bundle", *LIST])
# 12-26 (S73.1): folding as libyaml folds (a more-indented line keeps its breaks, an empty line replaces the break), a quote in a
# plain scalar is a character and ` #` after it a comment, and `---` twice is two documents (legacy/yamldiff at 20,000)
for _n52, _t52 in (
    ("fold_more_indented", "actor: >\n  a\n   b\n  c\n"), ("fold_blank_line", "actor: >\n  a\n\n  b\n"),
    ("fold_two_blank_lines", "actor: >\n  a\n\n\n  b\n"), ("fold_spaced_blank", "actor: >\n  a\n   \n  b\n"),
    ("fold_more_then_blank", "actor: >\n  a\n    b\n\n  c\n"), ("literal_more_indented", "actor: |\n  a\n   b\n"),
    ("plain_quote_comment", "actor:\n  name:' \"a #b\"\n"), ("plain_quote_after_word", "actor: x \"a #b\"\n"),
    ("plain_quote_after_dash", "actor: x - \"a #b\"\n"), ("quoted_after_blanks", "actor:   \"a #b\"\n"),
):
    case(f"review_yaml_{_n52}_actor", bundle(**{"issues.jsonl": ONE, "config.yaml": _t52}), _R52_ADD)
for _n52, _t52 in (
    ("twice", "---\n---\n"), ("twice_comment", "---\n--- # doc\n"), ("comment", "--- # doc\nissue_prefix: zz\n"),
):
    case(f"review_yaml_docstart_{_n52}", bundle(**{"issues.jsonl": ONE, "config.yaml": _t52}), ["@bundle", *LIST])
# 12-26 (S73.1): more of the documents' rules: extra `...` after the end are skipped, a `---` after a node is a second document, and
# the place of the error on a later line
for _n52, _t52 in (
    ("ends_twice", "issue_prefix: zz\n...\n...\n"), ("start_after_node", "issue_prefix: zz\n---\n"),
    ("blank_first", "\n...\n"), ("end_start_end", "---\n...\n---\n"), ("end_then_comment", "issue_prefix: zz\n... # c\n# d\n"),
    ("end_then_text", "issue_prefix: zz\n... x\n"),
):
    case(f"review_yaml_docend_{_n52}", bundle(**{"issues.jsonl": ONE, "config.yaml": _t52}), ["@bundle", *LIST])
