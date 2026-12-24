"""Cases for slice 40-db-made (`dbmade_`): fresh SQLite DB creation on writes and DB-backed follow-up reads."""

_S60_LATER = "2099-01-01T00:00:00Z"
_S60_LABELS_63 = jsonl(
    issue("a-1", labels=[f"l{i:02}" for i in range(64)]),
    issue("a-2", labels=[f"l{i:02}" for i in range(63)]),
)
_S60_TOMB = jsonl(
    issue("a-1"),
    issue("a-2", status="tombstone", deleted_at=T, delete_reason="gone"),
)
_S60_EPIC = jsonl(
    issue("a-1", issue_type="epic"),
    issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "a-1", "parent-child")]),
)
_S60_POLICY_GATE = (
    "workflow:\n"
    "  strict: true\n"
    "  gates:\n"
    "    \"open -> closed\":\n"
    "      require_all:\n"
    "        - ci_green\n"
)
_S60_POLICY_CLOSING = (
    "close_policy:\n"
    "  require_close_reason:\n"
    "    enabled: true\n"
    "    min_length: 10\n"
    "allow_bypass: false\n"
)
_S60_REWORK = jsonl(
    issue("a-1"),
    issue("a-2", status="rework"),
    issue("a-3", dependencies=[dep("a-3", "a-2")]),
)

# S60.1: Fresh DB creation on `create` / `create --file`, `source_repo_path`, raw status, ephemeral/wisp, and bootstrap prefix.
case("dbmade_create_srp_json", ONE, ["create", "Fresh task", "--json"])
case("dbmade_create_srp_text", ONE, ["create", "Fresh text"])
case("dbmade_create_srp_frac_clock", ONE, ["@clock=1790000000.123456789", "create", "Fractional clock", "--json"])
case("dbmade_create_empty_ref", ONE, ["create", "Empty ref", "--external-ref", "", "--json"])
case("dbmade_create_nodb", ONE, ["create", "No db task", "--no-db", "--json"])
case("dbmade_create_status_done", ONE, ["create", "Done task", "-s", "done", "--json"])
case("dbmade_create_status_empty", ONE, ["create", "Empty status", "-s", "", "--json"])
case("dbmade_create_status_alias", ONE, ["create", "Alias status", "-s", "InProgress", "--json"])
case("dbmade_create_ephemeral_json", ONE, ["create", "Ephemeral task", "--ephemeral", "--json"])
case("dbmade_create_wisp_slug", ONE, ["create", "Wisp slug", "--slug", "wisp", "--json"])
case("dbmade_create_wisp_beside", jsonl(issue("a-1"), issue("a-wisp-1"), issue("a-2", ephemeral=True)), ["create", "Beside wisp", "--json"])
case("dbmade_create_prefix_hyphen", bundle(**{"issues.jsonl": jsonl(issue("my-proj-1")), "config.yaml": ""}), ["@bundle", "create", "Hyphen", "--json"])
case("dbmade_create_prefix_tomb_first", bundle(**{"issues.jsonl": jsonl(issue("b-2", status="tombstone", deleted_at=T), issue("a-1")), "config.yaml": ""}), ["@bundle", "create", "After tomb", "--json"])
case("dbmade_create_prefix_wisp_first", bundle(**{"issues.jsonl": jsonl(issue("b-wisp-2"), issue("a-1")), "config.yaml": ""}), ["@bundle", "create", "Wisp prefix", "--json"])
case("dbmade_create_file_ephemeral", bundle(**{"issues.jsonl": ONE}, root={"in.md": "## First\n\n## Second\n"}), ["@bundle", "create", "--file", "in.md", "--ephemeral", "--json"])
case("dbmade_create_unicode_quotes", ONE, ["create", 'Quote "ok" \u00e9 \U0001f600', "--json"])

# S60.2: Fresh DB creation on `update` (raw status, source_repo_path, future created_at, no-op multi-ID labels, partial commits, out-of-range due).
case("dbmade_update_status_done", ONE, ["update", "a-1", "--status", "done", "--json"])
case("dbmade_update_status_complete", ONE, ["update", "a-1", "--status", "complete", "--json"])
case("dbmade_update_status_resolved", ONE, ["update", "a-1", "--status", "resolved", "--json"])
case("dbmade_update_srp_json", ONE, ["update", "a-1", "--source-repo-path", "/work/repo", "--json"])
case("dbmade_update_future_created", jsonl(issue("a-1", created_at=_S60_LATER, updated_at=_S60_LATER)), ["update", "a-1", "--title", "Earlier clock", "--json"])
case("dbmade_update_noop_multi_labels", jsonl(issue("a-1", labels=["b", "d"]), issue("a-2", labels=["B", "d"])), ["update", "a-1", "a-2", "--add-label", "b", "--json"])
case("dbmade_update_bulk_label_limit", _S60_LABELS_63, ["update", "a-2", "--add-label", "x", "--add-label", "y", "--json"])
case("dbmade_update_tomb_parent_title", _S60_TOMB, ["update", "a-1", "--title", "Saved before fail", "--parent", "a-2", "--json"])
case("dbmade_update_out_of_range_due", ONE, ["update", "a-1", "--due", "+3000000d", "--json"])
case("dbmade_update_missing_id", ONE, ["update", "a-999", "--title", "Nope", "--json"])

# S60.3: Fresh DB creation on `comments add`, `dep add`/`remove`, `close` (including exit 3 partial), `delete`, `defer`, `label`, `q`, `epic close-eligible`.
case("dbmade_add_future_created", jsonl(issue("a-1", created_at=_S60_LATER, updated_at=_S60_LATER)), ["comments", "add", "a-1", "hello", "--json"])
case("dbmade_add_comment_tie", jsonl(issue("a-1", comments=[comment("a-1", created_at=NOW_AT, author="zed", text="z")])), ["comments", "add", "a-1", "a", "--actor", "amy", "--json"])
case("dbmade_dep_order_tie", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind="related")]), issue("a-2")), ["dep", "add", "a-1", "a-2", "--type", "blocks", "--json"])
case("dbmade_dep_remove_future", jsonl(issue("a-1", created_at=_S60_LATER, updated_at=_S60_LATER, dependencies=[dep("a-1", "a-2")]), issue("a-2")), ["dep", "remove", "a-1", "a-2", "--json"])
case("dbmade_close_partial_exit3", jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2")), ["close", "a-1", "a-2", "--json"])
case("dbmade_delete_soft_json", ONE, ["delete", "a-1", "--json"])
case("dbmade_delete_hard_json", ONE, ["delete", "a-1", "--hard", "--json"])
case("dbmade_delete_hard_wisp", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]), issue("a-wisp-1")), ["delete", "a-1", "--hard", "--json"])
case("dbmade_delete_noflush_json", ONE, ["delete", "a-1", "--no-auto-flush", "--json"])
case("dbmade_defer_out_of_range", ONE, ["defer", "a-1", "--until=-1000000d", "--json"])
case("dbmade_label_add_future", jsonl(issue("a-1", created_at=_S60_LATER, updated_at=_S60_LATER)), ["label", "add", "a-1", "urgent", "--json"])
case("dbmade_q_plain", ONE, ["q", "Quick task"])
case("dbmade_epic_close_eligible_json", _S60_EPIC, ["epic", "close-eligible", "--json"])
case("dbmade_reopen_closed_json", jsonl(issue("a-1", status="closed", closed_at=T)), ["reopen", "a-1", "--json"])
case("dbmade_dotted_child_create", jsonl(issue("a-1"), issue("a-1.1")), ["create", "Next child", "--parent", "a-1", "--json"])

# S60.4: `init`, `config delete`, multiline `config set`, `sync --import-only --no-db --rebuild --rename-prefix`, and `sync --flush-only` tombstones.
case("dbmade_init_prefix_json", bundle(root={"sub/x": ""}), ["@bundle", "@in=sub", "init", "--prefix", "My_Proj!", "--json"])
case("dbmade_init_ctrl_prefix_tty", bundle(root={"sub/x": ""}), ["@bundle", "@in=sub", "@tty", "init", "--prefix", "a\tb\nc"])
case("dbmade_cfg_delete_bootstrap", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nactor: alice\n"}), ["@bundle", "config", "delete", "actor", "--json"])
case("dbmade_cfg_set_multiline", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n"}), ["@bundle", "config", "set", "notes", "line1\nline2", "--json"])
case("dbmade_imp_nodb_rename_json", bundle(**{"issues.jsonl": jsonl(issue("old-1", title="Renamed")), "config.yaml": "issue_prefix: new\n"}), ["@bundle", "sync", "--import-only", "--no-db", "--rebuild", "--rename-prefix", "--json"])
case("dbmade_sync_flush_tomb_null_closed", bundle(**{"issues.jsonl": _S60_TOMB}), ["@bundle", "sync", "--flush-only", "--json"])

# S60.5: Valid `.beads/policy.yaml` acceptance on `list` (built-in/no `--status`) and `show`, refusal on broken/typed policy, and DB-backed `gate report`.
case("dbmade_policy_list_group", bundle(**{"issues.jsonl": _S60_REWORK, "policy.yaml": "workflow:\n  status_groups:\n    ready: [open, rework]\n"}), ["@bundle", *LIST])
case("dbmade_policy_list_closing", bundle(**{"issues.jsonl": _S60_REWORK, "policy.yaml": _S60_POLICY_CLOSING}), ["@bundle", *LIST])
case("dbmade_policy_show_closing", configured("", **{"policy.yaml": _S60_POLICY_CLOSING}), ["@bundle", "show", "a-1", "--json"])
case("dbmade_policy_list_broken", bundle(**{"issues.jsonl": _S60_REWORK, "policy.yaml": "a: b: c\n"}), ["@bundle", *LIST])
case("dbmade_policy_list_bad_type", bundle(**{"issues.jsonl": _S60_REWORK, "policy.yaml": "close_policy: 5\n"}), ["@bundle", *LIST])
case("dbmade_policy_gate_report_json", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S60_POLICY_GATE}), ["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--json"])
