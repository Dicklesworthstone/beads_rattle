# Slice 59-review-err-writes: adversarial review cases (reverr_) for slices 45 and 46.
# Every case stays small: no database in any bundle.

_FUT = "2099-01-01T00:00:00Z"
_SHA_LO = "a" * 64
_SHA_HI = "A" * 64
_SHA_63 = "a" * 63
_SHA_65 = "a" * 65

_EMPTY_DIR = json.dumps({".beads": "not-a-dir"})
_AMBIG_TEXT = jsonl(issue("a-ab1"), issue("a-ab2"))
_AMBIG_PARENT_TEXT = jsonl(issue("a-1"), issue("a-ab1"), issue("a-ab2"))
_AMBIG_CLOSED = jsonl(issue("a-ab1", status="closed", closed_at=T), issue("a-ab2", status="closed", closed_at=T))
_AMBIG_DEF = jsonl(issue("a-ab1", status="deferred"), issue("a-ab2", status="deferred"))

# ============================================================================
# Category A: sync mode flag validation, precedence, --error-policy, --orphans,
#             and JSON / env-JSON / env-TOON / --robot modes
# ============================================================================
case("reverr_sync_skip_no_import_json", ONE, ["sync", "--skip-invalid-records", "--json"])
case("reverr_sync_skip_force_vs_dryrun", ONE, ["sync", "--skip-invalid-records", "--import-only", "--force", "--dry-run"])
case("reverr_sync_skip_no_import_vs_force", ONE, ["sync", "--skip-invalid-records", "--force"])
case("reverr_sync_dryrun_vs_apply", ONE, ["sync", "--flush-only", "--dry-run", "--apply"])
case("reverr_sync_apply_vs_bad_sha", ONE, ["sync", "--flush-only", "--apply", "--expect-plan-sha256", "bad"])
case("reverr_sync_apply_missing_sha_vs_reconcile_force", ONE, ["sync", "--reconcile-additive", "--apply", "--force"])
case("reverr_sync_sha_uppercase_json", ONE, ["sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", _SHA_HI, "--json"])
case("reverr_sync_sha_63_chars", ONE, ["sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", _SHA_63])
case("reverr_sync_sha_65_chars", ONE, ["sync", "--reconcile-additive", "--apply", "--expect-plan-sha256", _SHA_65])
case("reverr_sync_sha_without_apply_bad", ONE, ["sync", "--flush-only", "--expect-plan-sha256", "bad"])
case("reverr_sync_reconcile_add_vs_multimode", ONE, ["sync", "--reconcile-additive", "--flush-only", "--force"])
case("reverr_sync_reconcile_add_irrel_order", ONE, ["sync", "--reconcile-additive", "--witness-parallelism", "2", "--export-parallelism", "2"])
case("reverr_sync_reconcile_add_resolve_blank", ONE, ["sync", "--reconcile-additive", "--resolve-source-id", "   "])
case("reverr_sync_reconcile_add_resolve_untrimmed", ONE, ["sync", "--reconcile-additive", "--resolve-source-id", " a-1"])
case("reverr_sync_reconcile_add_resolve_dup_json", ONE, ["sync", "--reconcile-additive", "--resolve-source-id", "a-1", "--resolve-source-id", "a-1", "--json"])
case("reverr_sync_migrate_irrel_vs_multimode", ONE, ["sync", "--migrate-source-repo-path", "--flush-only", "--manifest"])
case("reverr_sync_migrate_resolve_id", ONE, ["sync", "--migrate-source-repo-path", "--resolve-source-id", "a-1"])
case("reverr_sync_multimode_vs_reconcile_force", ONE, ["sync", "--reconcile", "--flush-only", "--force"])
case("reverr_sync_nomode_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "sync"])
case("reverr_sync_nomode_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "sync"])
case("reverr_sync_nomode_robot", ONE, ["sync", "--robot"])
case("reverr_sync_reconcile_force_vs_rename", ONE, ["sync", "--reconcile", "--force", "--rename-prefix"])
case("reverr_sync_reconcile_rename_vs_orphans", ONE, ["sync", "--reconcile", "--rename-prefix", "--orphans", "strict"])
case("reverr_sync_witness_chunk_zero_vs_par_zero", ONE, ["sync", "--witness", "--witness-chunk-lines", "0", "--witness-parallelism", "0"])
case("reverr_sync_witness_par_zero_vs_export_zero", ONE, ["sync", "--flush-only", "--witness-parallelism", "0", "--export-parallelism", "0"])
case("reverr_sync_export_par_zero_vs_rebuild", ONE, ["sync", "--flush-only", "--export-parallelism", "0", "--rebuild"])
case("reverr_sync_rebuild_vs_forcedb", ONE, ["sync", "--flush-only", "--rebuild", "--force-db"])
case("reverr_sync_merge_force_and_forcedb", ONE, ["sync", "--merge", "--force", "--force-db"])
case("reverr_sync_flush_bad_error_policy_human", ONE, ["sync", "--flush-only", "--error-policy", "BOGUS"])
case("reverr_sync_flush_bad_error_policy_json", ONE, ["sync", "--flush-only", "--error-policy", "BOGUS", "--json"])
case("reverr_sync_flush_bad_error_policy_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "sync", "--flush-only", "--error-policy", "bogus"])
case("reverr_sync_flush_force_bad_error_policy_json", ONE, ["sync", "--flush-only", "--force", "--error-policy", "BOGUS", "--json"])
case("reverr_sync_import_bad_orphans_human", ONE, ["sync", "--import-only", "--no-db", "--force", "--orphans", "bogus"])
case("reverr_sync_import_bad_orphans_case_json", ONE, ["sync", "--import-only", "--no-db", "--force", "--orphans", "STRICT", "--json"])
case("reverr_sync_import_bad_orphans_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "sync", "--import-only", "--no-db", "--force", "--orphans", "bogus"])

# ============================================================================
# Category B: JSONL serde_json / chrono / preflight / conflict / semantic /
#             flush-only / import-only --no-db / reconcile --dry-run
# ============================================================================
_CONFLICT_ONE = "<<<<<<< HEAD\n" + ONE + "=======\n" + ONE + ">>>>>>> branch\n"
_CONFLICT_SEVEN = (
    "<<<<<<< b1\n=======\n>>>>>>> b2\n"
    "<<<<<<< b3\n=======\n>>>>>>> b4\n"
    "<<<<<<< b5\n"
)
_CONFLICT_CTRL = "<<<<<<< main\x07branch\n" + ONE + ">>>>>>> other\n"
_CONFLICT_AND_BAD = "<<<<<<< HEAD\n{not-json\n>>>>>>> main\n"
_TWELVE_BAD = "{bad\n" * 12

case("reverr_jsonl_import_nodb_bad_json", "{bad\n", ["sync", "--import-only", "--no-db"])
case("reverr_jsonl_import_nodb_conflict_env_toon", _CONFLICT_ONE, ["@TOON_DEFAULT_FORMAT=toon", "sync", "--import-only", "--no-db"])
case("reverr_jsonl_flush_conflict_env_toon", _CONFLICT_ONE, ["@TOON_DEFAULT_FORMAT=toon", "sync", "--flush-only"])
case("reverr_jsonl_flush_ephemeral_stale_env_toon", jsonl(issue("a-wisp-1", ephemeral=True)), ["@TOON_DEFAULT_FORMAT=toon", "sync", "--flush-only", "--no-db"])
case("reverr_jsonl_reconcile_dry_bad_env_toon", "{bad\n", ["@TOON_DEFAULT_FORMAT=toon", "sync", "--reconcile", "--dry-run"])
case("reverr_jsonl_conflict_gt5_markers", _CONFLICT_SEVEN, ["ready", "--json"])
case("reverr_jsonl_conflict_gt3_preflight", _CONFLICT_SEVEN, ["list", "--json"])
case("reverr_jsonl_conflict_branch_ctrl_human", _CONFLICT_CTRL, ["list", "--format", "text"])
case("reverr_jsonl_conflict_branch_ctrl_json", _CONFLICT_CTRL, ["list", "--json"])
case("reverr_jsonl_conflict_and_bad_json_preflight", _CONFLICT_AND_BAD, ["list", "--json"])
case("reverr_jsonl_preflight_gt10_invalid", _TWELVE_BAD, ["list", "--json"])
case("reverr_jsonl_preflight_conflict_and_dup_id", _CONFLICT_ONE + ONE, ["list", "--json"])
case("reverr_jsonl_preflight_dup_and_bad_title",
     jsonl(issue("a-1", title="   "), issue("a-1", title="ok")),
     ["list", "--json"])
case("reverr_jsonl_preflight_invalid_utf8_human",
     json.dumps({".beads/issues.jsonl": "hex:fffe"}),
     ["@bundle", "list", "--format", "text"])
case("reverr_jsonl_preflight_invalid_utf8_json",
     json.dumps({".beads/issues.jsonl": "hex:fffe"}),
     ["@bundle", "list", "--json"])
case("reverr_jsonl_show_format_text_overrides_env_json", "{bad\n", ["@BR_OUTPUT_FORMAT=json", "show", "a-1", "--format", "text"])
case("reverr_jsonl_show_json_overrides_format_text", ONE, ["show", "a-9", "--json", "--format", "text"])

# serde_json edge cases
case("reverr_jsonl_serde_lone_high_surrogate",
     f'{{"id":"a-1","title":"\\uD800","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_lone_low_surrogate",
     f'{{"id":"a-1","title":"\\uDC00","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_bad_hex_escape_pos",
     f'{{"id":"a-1","title":"\\uG123","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_high_surrogate_non_u",
     f'{{"id":"a-1","title":"\\uD800x","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_high_surrogate_bad_second",
     f'{{"id":"a-1","title":"\\uD800\\u0041","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_ctrl_in_str",
     f'{{"id":"a-1","title":"a\x01b","created_at":"{T}","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_serde_num_leading_zero", raw('"priority":01'), READY)
case("reverr_jsonl_serde_num_i32_max_plus1", raw('"priority":2147483648'), READY)
case("reverr_jsonl_serde_num_i32_min_minus1", raw('"priority":-2147483649'), READY)
case("reverr_jsonl_serde_num_i64_max_plus1_comment",
     raw(f'"comments":[{{"id":9223372036854775808,"issue_id":"a-1","author":"me","text":"hi","created_at":"{T}"}}]'), READY)
case("reverr_jsonl_serde_num_float_priority", raw('"priority":1.5'), READY)
case("reverr_jsonl_serde_num_neg_zero_priority", raw('"priority":-0'), READY)
case("reverr_jsonl_serde_num_exp_overflow", raw('"priority":1e99999999999'), READY)
case("reverr_jsonl_serde_array_issue_wrong_elem2", '["a-1","T",123]\n', READY)
case("reverr_jsonl_serde_array_comment_empty", raw('"comments":[[]]'), READY)
case("reverr_jsonl_serde_null_labels", raw('"labels":null'), READY)
case("reverr_jsonl_serde_null_status", raw('"status":null'), READY)
case("reverr_jsonl_serde_trailing_chars_vs_missing", '{"id":"a-1"} extra\n', READY)
case("reverr_jsonl_serde_unknown_field_bad_hex",
     f'{{"id":"a-1","title":"T","created_at":"{T}","updated_at":"{T}","extra":"\\u123G"}}\n', READY)
case("reverr_jsonl_serde_unknown_field_ctrl",
     f'{{"id":"a-1","title":"T","created_at":"{T}","updated_at":"{T}","extra":"a\x01b"}}\n', READY)

# chrono RFC 3339 edge cases
case("reverr_jsonl_chrono_feb29_nonleap",
     f'{{"id":"a-1","title":"T","created_at":"2023-02-29T00:00:00Z","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_chrono_tz_hour24",
     f'{{"id":"a-1","title":"T","created_at":"2026-01-01T00:00:00+24:00","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_chrono_tz_min60",
     f'{{"id":"a-1","title":"T","created_at":"2026-01-01T00:00:00+00:60","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_chrono_sec61",
     f'{{"id":"a-1","title":"T","created_at":"2026-01-01T00:00:61Z","updated_at":"{T}"}}\n', READY)
case("reverr_jsonl_chrono_year_5digit_frac",
     jsonl(issue("a-1", created_at="+10000-01-01T00:00:00.500Z", updated_at="+10000-01-01T00:00:00.500Z")),
     ["show", "a-1", "--json"])
case("reverr_jsonl_chrono_dep_year_5digit",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", created_at="+10000-01-01T00:00:00Z")]), issue("a-2")),
     ["show", "a-1", "--json"])
case("reverr_jsonl_chrono_comment_year_5digit",
     jsonl(issue("a-1", comments=[comment("a-1", created_at="+10000-01-01T00:00:00Z")])),
     ["show", "a-1", "--json"])

# Semantic IssueValidator / CommentValidator / dep metadata / ambiguous show
case("reverr_jsonl_val_title_501_nonascii", jsonl(issue("a-1", title="\u00e9" * 501)), READY)
case("reverr_jsonl_val_id_106_chars", jsonl(issue("a-" + "x" * 104)), READY)
case("reverr_jsonl_val_est_525961", jsonl(issue("a-1", estimated_minutes=525961)), READY)
case("reverr_jsonl_val_est_neg1", jsonl(issue("a-1", estimated_minutes=-1)), READY)
case("reverr_jsonl_val_priority_5", jsonl(issue("a-1", priority=5)), READY)
case("reverr_jsonl_val_priority_neg1", jsonl(issue("a-1", priority=-1)), READY)
case("reverr_jsonl_val_multi_errors_order",
     jsonl(issue("a-1", title="   ", priority=9, estimated_minutes=-5, labels=["bad label"])), READY)
case("reverr_jsonl_val_comment_body_nul_and_author_201",
     jsonl(issue("a-1", comments=[comment("a-1", author="x" * 201, text="a\x00b")])), ["show", "a-1", "--json"])
case("reverr_jsonl_val_comment_author_201_bytes",
     jsonl(issue("a-1", comments=[comment("a-1", author="\u00e9" * 101)])), ["show", "a-1", "--json"])
case("reverr_jsonl_val_comment_empty_and_bad_author",
     jsonl(issue("a-1", comments=[comment("a-1", author="   ", text="   ")])), ["show", "a-1", "--json"])
case("reverr_jsonl_val_dep_meta_ctrl_human",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="bad\x07meta")]), issue("a-2")),
     ["show", "a-1", "--format", "text"])
case("reverr_jsonl_val_dep_meta_ctrl_json",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="bad\x07meta")]), issue("a-2")),
     ["show", "a-1", "--json"])
case("reverr_jsonl_val_dep_meta_c1_ctrl",
     jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="bad\u0085meta")]), issue("a-2")),
     ["show", "a-1", "--json"])
case("reverr_jsonl_val_extref_dup_vs_comment_mismatch",
     jsonl(issue("a-1", external_ref="EXT-1"), issue("a-2", external_ref="EXT-1", comments=[comment("a-9")])),
     ["show", "a-1", "--json"])
case("reverr_jsonl_show_ambig_id_human", _AMBIG_TEXT, ["show", "a-ab", "--format", "text"])
case("reverr_jsonl_show_ambig_id_json", _AMBIG_TEXT, ["show", "a-ab", "--json"])

# ============================================================================
# Category C1: AMBIGUOUS_ID across every write command
# ============================================================================
case("reverr_upd_ambig_id_human", _AMBIG_TEXT, ["update", "a-ab", "--title", "X"])
case("reverr_upd_ambig_id_json", _AMBIG_TEXT, ["update", "a-ab", "--title", "X", "--json"])
case("reverr_upd_ambig_id_hashonly", _AMBIG_TEXT, ["update", "ab", "--title", "X", "--json"])
case("reverr_upd_ambig_parent_human", _AMBIG_PARENT_TEXT, ["update", "a-1", "--parent", "a-ab"])
case("reverr_upd_ambig_parent_json", _AMBIG_PARENT_TEXT, ["update", "a-1", "--parent", "a-ab", "--json"])
case("reverr_close_ambig_id_human", _AMBIG_TEXT, ["close", "a-ab"])
case("reverr_close_ambig_id_json", _AMBIG_TEXT, ["close", "a-ab", "--json"])
case("reverr_reopen_ambig_id_human", _AMBIG_CLOSED, ["reopen", "a-ab"])
case("reverr_reopen_ambig_id_json", _AMBIG_CLOSED, ["reopen", "a-ab", "--json"])
case("reverr_defer_ambig_id_human", _AMBIG_TEXT, ["defer", "a-ab"])
case("reverr_defer_ambig_id_json", _AMBIG_TEXT, ["defer", "a-ab", "--json"])
case("reverr_undefer_ambig_id_human", _AMBIG_DEF, ["undefer", "a-ab"])
case("reverr_undefer_ambig_id_json", _AMBIG_DEF, ["undefer", "a-ab", "--json"])

# ============================================================================
# Category C2: update precedence pairs, --if-unchanged, --agent-context,
#              --priority, --due/--defer, --check-acceptance, ctrl/non-ASCII
# ============================================================================
_UPD_TOMB = jsonl(issue("a-tomb", status="tombstone", deleted_at=T, description="long existing text here"))
_UPD_DESC = jsonl(issue("a-1", description="1234567890"))
_UPD_DESC_UNI = jsonl(issue("a-1", description="\u00e9" * 9))
_UPD_BLOCKED = jsonl(issue("a-1", assignee="alice", dependencies=[dep("a-1", "a-2")]), issue("a-2", external_ref="EXT-1"))
_UPD_CLOSED_BLK = jsonl(issue("a-1", status="closed", closed_at=T, dependencies=[dep("a-1", "a-2")]), issue("a-2"))
_UPD_ACC = jsonl(issue("a-1", acceptance_criteria="- [ ] item one\n- [ ] item two\n"))
_UPD_FENCE = jsonl(issue("a-1", acceptance_criteria="- [ ] done\n```rust\nlet x = 1;"))
_UPD_LAST = json.dumps({".beads/issues.jsonl": ONE, ".beads/last-touched": "a-1\n"})
_UPD_YAML_BAD = json.dumps({".beads/issues.jsonl": ONE, "bad.yaml": "a: [1, 2\n"})

case("reverr_upd_closed_no_beads", _EMPTY_DIR, ["@bundle", "update", "a-1", "--status", "closed"])
case("reverr_upd_tombstone_no_beads_json", _EMPTY_DIR, ["@bundle", "update", "a-1", "--status", "tombstone", "--json"])
case("reverr_upd_descfile_no_beads", _EMPTY_DIR, ["@bundle", "update", "a-1", "--description-file", "nope.txt"])
case("reverr_upd_closed_vs_descfile", ONE, ["update", "a-1", "--status", "closed", "--description-file", "nope.txt"])
case("reverr_upd_descfile_vs_ifunchanged_multi", ONE, ["update", "a-1", "a-2", "--description-file", "nope.txt", "--if-unchanged", "bad"])
case("reverr_upd_ifunchanged_multi_vs_missing_id", ONE, ["update", "a-9", "a-8", "--if-unchanged", "bad"])
case("reverr_upd_missing_id_vs_bad_prio", ONE, ["update", "a-9", "--priority", "9"])
case("reverr_upd_bad_prio_vs_bad_due", ONE, ["update", "a-1", "--priority", "9", "--due", "bad"])
case("reverr_upd_bad_due_vs_bad_defer", ONE, ["update", "a-1", "--due", "bad", "--defer", "+1z"])
case("reverr_upd_bad_defer_vs_session", ONE, ["update", "a-1", "--defer", "bad", "--session", "s1"])
case("reverr_upd_session_vs_agent_ctx", ONE, ["update", "a-1", "--session", "s1", "--agent-context", "{bad"])
case("reverr_upd_agent_ctx_vs_ifunchanged", ONE, ["update", "a-1", "--agent-context", "{bad", "--if-unchanged", "bad"])
case("reverr_upd_tombstone_vs_overwrite", _UPD_TOMB, ["update", "a-tomb", "--description", ""])
case("reverr_upd_tombstone_vs_claim", _UPD_TOMB, ["update", "a-tomb", "--claim"])
case("reverr_upd_overwrite_vs_bad_label", _UPD_DESC, ["update", "a-1", "--description", "", "--add-label", "bad label"])
case("reverr_upd_overwrite_uni_half_fail", _UPD_DESC_UNI, ["update", "a-1", "--description", "\u00e9" * 4, "--json"])
case("reverr_upd_bad_acc_vs_bad_label", _UPD_ACC, ["update", "a-1", "--check-acceptance", "0", "--add-label", "bad label"])
case("reverr_upd_bad_label_vs_blocked_claim", _UPD_BLOCKED, ["update", "a-1", "--claim", "--add-label", "bad label"])
case("reverr_upd_parent_self_vs_blocked_claim", _UPD_BLOCKED, ["update", "a-1", "--parent", "a-1", "--claim"])
case("reverr_upd_blocked_claim_vs_assigned", _UPD_BLOCKED, ["update", "a-1", "--claim", "--actor", "bob"])
case("reverr_upd_closed_claim_vs_blocked", _UPD_CLOSED_BLK, ["update", "a-1", "--claim"])
case("reverr_upd_assigned_vs_dup_extref",
     jsonl(issue("a-1", assignee="alice"), issue("a-2", external_ref="EXT-1")),
     ["update", "a-1", "--claim", "--actor", "bob", "--external-ref", "EXT-1"])

case("reverr_upd_ifunchanged_not_a_date", ONE, ["update", "a-1", "--if-unchanged", "not-a-date"])
case("reverr_upd_ifunchanged_trailing_input", ONE, ["update", "a-1", "--if-unchanged", "2026-01-02T03:04:05Zextra"])
case("reverr_upd_ifunchanged_no_tz", ONE, ["update", "a-1", "--if-unchanged", "2026-01-02T03:04:05"])
case("reverr_upd_ifunchanged_tz_nocolon", ONE, ["update", "a-1", "--if-unchanged", "2026-01-02T03:04:05+0000"])
case("reverr_upd_ifunchanged_ctrl_chars_human", ONE, ["update", "a-1", "--if-unchanged", "bad\x07\x1b"])
case("reverr_upd_ifunchanged_ctrl_chars_json", ONE, ["update", "a-1", "--if-unchanged", "bad\x07\x1b", "--json"])
case("reverr_upd_ifunchanged_c1_ctrl_json", ONE, ["update", "a-1", "--if-unchanged", "bad\u0085x", "--json"])
case("reverr_upd_descfile_empty_path_json", ONE, ["update", "a-1", "--description-file", "", "--json"])

case("reverr_upd_agent_ctx_trailing_comma_arr", ONE, ["update", "a-1", "--agent-context", "[1,]"])
case("reverr_upd_agent_ctx_trailing_comma_obj", ONE, ["update", "a-1", "--agent-context", '{"a":1,}'])
case("reverr_upd_agent_ctx_bad_hex_esc", ONE, ["update", "a-1", "--agent-context", '"\\u123G"'])
case("reverr_upd_agent_ctx_lone_surrogate", ONE, ["update", "a-1", "--agent-context", '"\\uD800"'])
case("reverr_upd_agent_ctx_eof_dot", ONE, ["update", "a-1", "--agent-context", "1."])
case("reverr_upd_agent_ctx_depth_128", ONE, ["update", "a-1", "--agent-context", "[" * 128 + "]" * 128])
case("reverr_upd_agent_ctx_obj_depth_128", ONE, ["update", "a-1", "--agent-context", '{"a":' * 128 + "1" + "}" * 128])
case("reverr_upd_agent_ctx_yaml_invalid", _UPD_YAML_BAD, ["@bundle", "update", "a-1", "--agent-context", "@bad.yaml", "--json"])
case("reverr_upd_agent_ctx_at_empty", ONE, ["update", "a-1", "--agent-context", "@", "--json"])

case("reverr_upd_prio_reversed_range_json", ONE, ["update", "a-1", "--priority", "3-1", "--json"])
case("reverr_upd_prio_reversed_range_human", ONE, ["update", "a-1", "--priority", "3-1"])
case("reverr_upd_prio_synonym_high_json", ONE, ["update", "a-1", "--priority", "high", "--json"])
case("reverr_upd_prio_synonym_critical_human", ONE, ["update", "a-1", "--priority", "CRITICAL"])
case("reverr_upd_prio_p5_json", ONE, ["update", "a-1", "--priority", "P5", "--json"])
case("reverr_upd_prio_neg1_json", ONE, ["update", "a-1", "--priority", "-1", "--json"])
case("reverr_upd_prio_i32_overflow", ONE, ["update", "a-1", "--priority", "2147483648", "--json"])
case("reverr_upd_prio_ctrl_nonascii_human", ONE, ["update", "a-1", "--priority", "bad\x07\u00e9"])
case("reverr_upd_prio_ctrl_nonascii_json", ONE, ["update", "a-1", "--priority", "bad\x07\u00e9", "--json"])

case("reverr_upd_due_invalid_unit", ONE, ["update", "a-1", "--due", "+5s", "--json"])
case("reverr_upd_due_i64_overflow", ONE, ["update", "a-1", "--due", "+99999999999999999999d", "--json"])
case("reverr_upd_due_neg_overflow", ONE, ["update", "a-1", "--due", "-99999999999999999999w", "--json"])
case("reverr_upd_due_utc_range_overflow", ONE, ["update", "a-1", "--due", "+100000000d", "--json"])
case("reverr_upd_est_525961_json", ONE, ["update", "a-1", "--estimate", "525961", "--json"])
case("reverr_upd_title_501_nonascii", ONE, ["update", "a-1", "--title", "\u00e9" * 501, "--json"])
case("reverr_upd_label_52_bytes_nonascii", ONE, ["update", "a-1", "--add-label", "\u00e9" * 26, "--json"])

case("reverr_upd_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "update", "a-9", "--title", "X"])
case("reverr_upd_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "update", "a-9", "--title", "X"])
case("reverr_upd_missing_env_json_quiet", ONE, ["@BR_OUTPUT_FORMAT=json", "update", "-q", "a-9", "--title", "X"])
case("reverr_upd_idless_env_json", _UPD_LAST, ["@bundle", "@BR_OUTPUT_FORMAT=json", "update", "--title", "X"])
case("reverr_upd_idless_env_toon", _UPD_LAST, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "update", "--title", "X"])

case("reverr_upd_acc_check_text_ambig", _UPD_ACC, ["update", "a-1", "--check-acceptance", "item", "--json"])
case("reverr_upd_acc_check_and_uncheck_same", _UPD_ACC, ["update", "a-1", "--check-acceptance", "1", "--uncheck-acceptance", "1", "--json"])
case("reverr_upd_acc_add_multiline", _UPD_ACC, ["update", "a-1", "--add-acceptance", "a\nb", "--json"])
case("reverr_upd_acc_add_unclosed_fence", _UPD_FENCE, ["update", "a-1", "--add-acceptance", "x", "--json"])

# ============================================================================
# Category C3: close, reopen, defer, undefer, epic close-eligible
# ============================================================================
_CLOSE_MIX = jsonl(
    issue("a-open"),
    issue("a-closed", status="closed", closed_at=T),
    issue("a-parent", issue_type="epic"),
    issue("a-child", dependencies=[dep("a-child", "a-parent", kind="parent-child")]),
    issue("a-blocked", dependencies=[dep("a-blocked", "a-open")]),
)
_CLOSE_SIX = jsonl(*[issue(f"a-c{i}", status="closed", closed_at=T) for i in range(1, 7)])
_REOPEN_FUT = jsonl(issue("a-fut", status="closed", created_at=_FUT, updated_at=_FUT, closed_at=_FUT))
_DEFER_BOTH = jsonl(issue("a-def", status="deferred"), issue("a-has-until", defer_until=_FUT))
_EPIC_ELIG = jsonl(
    issue("a-ep", issue_type="epic"),
    issue("a-ch", status="closed", closed_at=T, dependencies=[dep("a-ch", "a-ep", kind="parent-child")]),
)
_EPIC_FUT = jsonl(
    issue("a-ep", issue_type="epic", created_at=_FUT, updated_at=_FUT),
    issue("a-ch", status="closed", closed_at=T, dependencies=[dep("a-ch", "a-ep", kind="parent-child")]),
)
_EPIC_WISP = jsonl(
    issue("a-ep", issue_type="epic"),
    issue("a-ch", status="closed", closed_at=T, dependencies=[dep("a-ch", "a-ep", kind="parent-child")]),
    issue("a-wisp-1", ephemeral=True),
)

case("reverr_close_bypass_no_reason_no_beads", _EMPTY_DIR, ["@bundle", "close", "a-1", "--bypass-policy"])
case("reverr_close_reason_no_bypass_no_beads_json", _EMPTY_DIR, ["@bundle", "close", "a-1", "--bypass-reason", "why", "--json"])
case("reverr_close_bypass_vs_suggest_multi", ONE, ["close", "a-1", "a-2", "--bypass-policy", "--suggest-next"])
case("reverr_close_suggest_multi_vs_missing_id", ONE, ["close", "a-9", "a-8", "--suggest-next", "--json"])
case("reverr_close_all_skipped_blocked_env_toon", _CLOSE_MIX, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-blocked"])
case("reverr_close_all_skipped_env_json_quiet", _CLOSE_MIX, ["@BR_OUTPUT_FORMAT=json", "close", "-q", "a-closed"])
case("reverr_close_all_skipped_mixed_hint_blocked_wins", _CLOSE_MIX, ["close", "a-closed", "a-parent", "a-blocked", "--json"])
case("reverr_close_all_skipped_mixed_hint_children_wins", _CLOSE_MIX, ["close", "a-closed", "a-parent", "--json"])
case("reverr_close_all_skipped_gt5_skips", _CLOSE_SIX, ["close", "a-c1", "a-c2", "a-c3", "a-c4", "a-c5", "a-c6", "--json"])
case("reverr_close_partial_quiet_human", _CLOSE_MIX, ["close", "-q", "a-open", "a-closed"])
case("reverr_close_partial_env_toon", _CLOSE_MIX, ["@TOON_DEFAULT_FORMAT=toon", "close", "a-open", "a-closed"])
case("reverr_close_partial_env_json", _CLOSE_MIX, ["@BR_OUTPUT_FORMAT=json", "close", "a-open", "a-closed"])
case("reverr_close_partial_env_json_quiet", _CLOSE_MIX, ["@BR_OUTPUT_FORMAT=json", "close", "-q", "a-open", "a-closed"])
case("reverr_close_partial_blocked_and_open", _CLOSE_MIX, ["close", "a-open", "a-blocked", "--json"])
case("reverr_close_partial_children_and_open", _CLOSE_MIX, ["close", "a-open", "a-parent", "--json"])
case("reverr_close_id_ctrl_not_found_human", ONE, ["close", "bad\x07id"])
case("reverr_close_id_ctrl_not_found_json", ONE, ["close", "bad\x07id", "--json"])

case("reverr_reopen_idless_env_toon", _UPD_LAST, ["@bundle", "@TOON_DEFAULT_FORMAT=toon", "reopen"])
case("reverr_reopen_dup_closed_env_json", _AMBIG_CLOSED, ["@BR_OUTPUT_FORMAT=json", "reopen", "a-ab1", "a-ab1"])
case("reverr_reopen_future_created_json", _REOPEN_FUT, ["reopen", "a-fut", "--json"])

case("reverr_defer_no_ids_no_beads", _EMPTY_DIR, ["@bundle", "defer"])
case("reverr_undefer_no_ids_no_beads_json", _EMPTY_DIR, ["@bundle", "undefer", "--json"])
case("reverr_defer_bad_until_vs_missing_id", ONE, ["defer", "a-9", "--until", "+1s", "--json"])
case("reverr_defer_until_i64_overflow", ONE, ["defer", "a-1", "--until", "+99999999999999999999d", "--json"])
case("reverr_defer_same_status_comment_env_toon", _DEFER_BOTH, ["@TOON_DEFAULT_FORMAT=toon", "defer", "a-def", "--until", "+2d", "--transition-comment", "hi"])
case("reverr_undefer_blank_comment_json", _DEFER_BOTH, ["undefer", "a-def", "--transition-comment", "   ", "--json"])
case("reverr_undefer_dup_id_env_toon", _DEFER_BOTH, ["@TOON_DEFAULT_FORMAT=toon", "undefer", "a-def", "a-def"])
case("reverr_undefer_mixed_has_until_then_def_blank_comment", _DEFER_BOTH, ["undefer", "a-has-until", "a-def", "--transition-comment", "   ", "--json"])

case("reverr_epic_close_blank_comment_env_toon", _EPIC_ELIG, ["@TOON_DEFAULT_FORMAT=toon", "epic", "close-eligible", "--transition-comment", "   "])
case("reverr_epic_close_future_created_json", _EPIC_FUT, ["epic", "close-eligible", "--json"])
case("reverr_epic_close_wisp_nodb_env_json", _EPIC_WISP, ["@BR_OUTPUT_FORMAT=json", "epic", "close-eligible", "--no-db"])

# ============================================================================
# Category C4: delete and label error paths (in slice 46 scope, previously exit-7)
# ============================================================================
_DEL_BAD_UTF8 = json.dumps({".beads/issues.jsonl": ONE, "ids.bin": "hex:fffe"})
_DEL_WISP = jsonl(issue("a-1"), issue("a-wisp-1", ephemeral=True))
_LBL_64 = jsonl(issue("a-1", labels=[f"l{i}" for i in range(64)]))
_LBL_WISP = jsonl(issue("a-1", labels=["old"]), issue("a-wisp-1", ephemeral=True))

case("reverr_del_no_ids_human", ONE, ["delete"])
case("reverr_del_no_ids_json", ONE, ["delete", "--json"])
case("reverr_del_no_ids_env_toon", ONE, ["@TOON_DEFAULT_FORMAT=toon", "delete"])
case("reverr_del_fromfile_missing_human", ONE, ["delete", "--from-file", "nope.txt"])
case("reverr_del_fromfile_missing_json", ONE, ["delete", "--from-file", "nope.txt", "--json"])
case("reverr_del_fromfile_empty_path_json", ONE, ["delete", "--from-file", "", "--json"])
case("reverr_del_fromfile_bad_utf8_json", _DEL_BAD_UTF8, ["@bundle", "delete", "--from-file", "ids.bin", "--json"])
case("reverr_del_missing_id_human", ONE, ["delete", "a-9"])
case("reverr_del_missing_id_json", ONE, ["delete", "a-9", "--json"])
case("reverr_del_sorted_missing_order", ONE, ["delete", "z-9", "a-9", "--json"])
case("reverr_del_ambig_id_human", _AMBIG_TEXT, ["delete", "a-ab"])
case("reverr_del_ambig_id_json", _AMBIG_TEXT, ["delete", "a-ab", "--json"])
case("reverr_del_blank_id_json", ONE, ["delete", "   ", "--json"])
case("reverr_del_wisp_nodb_json", _DEL_WISP, ["delete", "a-1", "--no-db", "--json"])

case("reverr_lbl_list_missing_human", ONE, ["label", "list", "a-9"])
case("reverr_lbl_list_missing_json", ONE, ["label", "list", "a-9", "--json"])
case("reverr_lbl_list_ambig_json", _AMBIG_TEXT, ["label", "list", "a-ab", "--json"])
case("reverr_lbl_add_too_few_args_human", ONE, ["label", "add", "a-1"])
case("reverr_lbl_add_too_few_args_json", ONE, ["label", "add", "a-1", "--json"])
case("reverr_lbl_add_flag_no_issue_json", ONE, ["label", "add", "-l", "bug", "--json"])
case("reverr_lbl_add_flag_empty_label_json", ONE, ["label", "add", "a-1", "-l", " , ", "--json"])
case("reverr_lbl_add_bad_label_human", ONE, ["label", "add", "a-1", "bad label"])
case("reverr_lbl_add_bad_label_json", ONE, ["label", "add", "a-1", "bad label", "--json"])
case("reverr_lbl_add_label_too_long_json", ONE, ["label", "add", "a-1", "x" * 51, "--json"])
case("reverr_lbl_add_reversed_args_hint_human", ONE, ["label", "add", "backend", "a-1"])
case("reverr_lbl_add_reversed_args_hint_json", ONE, ["label", "add", "backend", "a-1", "--json"])
case("reverr_lbl_remove_reversed_args_hint_json", ONE, ["label", "remove", "backend", "a-1", "--json"])
case("reverr_lbl_add_missing_id_json", ONE, ["label", "add", "a-9", "bug", "--json"])
case("reverr_lbl_add_ambig_id_json", _AMBIG_TEXT, ["label", "add", "a-ab", "bug", "--json"])
case("reverr_lbl_add_tombstone_json", _UPD_TOMB, ["label", "add", "a-tomb", "bug", "--json"])
case("reverr_lbl_remove_tombstone_json", _UPD_TOMB, ["label", "remove", "a-tomb", "bug", "--json"])
case("reverr_lbl_add_exceeds_64_json", _LBL_64, ["label", "add", "a-1", "l64", "--json"])
case("reverr_lbl_rename_bad_old_human", ONE, ["label", "rename", "bad old", "ok"])
case("reverr_lbl_rename_bad_new_json", ONE, ["label", "rename", "ok", "bad new", "--json"])
case("reverr_lbl_rename_wisp_nodb_env_toon", _LBL_WISP, ["@TOON_DEFAULT_FORMAT=toon", "label", "rename", "old", "new", "--no-db"])

# S79.9: br's startup imports a file that its database hasn't seen before `close` or `update` looks at its words, so an
# import that fails says so first (merge_check seed 64, pair 130: the port named --suggest-next).
_S59_DUP_CMT = stored("clean", jsonl(
    issue("a-1", comments=[comment("a-1", id=1, author="bob", text="one", created_at=T),
                           comment("a-1", id=1, author="bob", text="two", created_at=T)]),
    issue("a-2"),
))
case("reverr_close_suggest_multi_vs_import_fault", _S59_DUP_CMT, ["@bundle", "close", "a-1", "a-2", "--suggest-next", "--json"])
case("reverr_close_suggest_multi_vs_import_fault_text", _S59_DUP_CMT, ["@bundle", "close", "a-1", "a-2", "--suggest-next"])
case("reverr_close_bypass_vs_import_fault", _S59_DUP_CMT, ["@bundle", "close", "a-1", "--bypass-policy", "--json"])
case("reverr_close_suggest_multi_vs_import_fault_no_import", _S59_DUP_CMT,
     ["@bundle", "close", "a-1", "a-2", "--suggest-next", "--no-auto-import", "--json"])
case("reverr_close_suggest_multi_vs_import_fault_no_db", _S59_DUP_CMT, ["@bundle", "close", "a-1", "a-2", "--suggest-next", "--no-db", "--json"])
case("reverr_update_closed_vs_import_fault", _S59_DUP_CMT, ["@bundle", "update", "a-1", "--status", "closed", "--json"])
case("reverr_update_unchanged_multi_vs_import_fault", _S59_DUP_CMT, ["@bundle", "update", "a-1", "a-2", "--if-unchanged", T, "--json"])
case("reverr_close_suggest_multi_vs_import_fine", stored("clean", jsonl(issue("a-1"), issue("a-2"))),
     ["@bundle", "close", "a-1", "a-2", "--suggest-next", "--json"])
