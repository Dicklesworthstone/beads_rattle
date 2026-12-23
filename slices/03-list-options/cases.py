# S23: `list`, `ready`, `blocked`, and `search` options with `--json` (and `-q` silent text/csv).
S_T1 = "2026-01-01T00:00:00Z"
S_T2 = "2026-01-02T03:04:05Z"
S_T3 = "2026-01-03T00:00:00Z"
S_T4 = "2026-01-04T00:00:00Z"
S_NOW = "2026-09-21T14:13:20Z"
S_BEFORE = "2026-09-21T14:13:19.999999999Z"
S_AFTER = "2026-09-21T14:13:20.000000001Z"

# ---- S23.1: `list` assignee, unassigned, id, labels
S_ASN = jsonl(
    issue("a-1", assignee="alice", title="One"),
    issue("a-2", assignee="Alice", title="Two"),
    issue("a-3", assignee="", title="Empty"),
    issue("a-4", assignee="   ", title="Spaces"),
    issue("a-5", title="Absent"),
    issue("a-6", assignee=None, title="Null"),
    issue("a-1.2", assignee="alice", title="Dotted"),
    issue("a-wisp-1", assignee="alice", ephemeral=True),
)
case("sifted_list_asn", S_ASN, ["list", "--json", "--assignee", "alice"])
case("sifted_list_asn_no_db", S_ASN, ["list", "--json", "--no-db", "--assignee", "alice"])
case("sifted_list_asn_case", S_ASN, ["list", "--json", "--assignee", "Alice"])
case("sifted_list_asn_miss", S_ASN, ["list", "--json", "--assignee", "nobody"])
case("sifted_list_asn_empty", S_ASN, ["list", "--json", "--assignee", ""])
case("sifted_list_asn_empty_no_db", S_ASN, ["list", "--json", "--no-db", "--assignee", ""])
case("sifted_list_unassigned", S_ASN, ["list", "--json", "--unassigned"])
case("sifted_list_asn_and_un", S_ASN, ["list", "--json", "--assignee", "alice", "--unassigned"])
case("sifted_list_asn_empty_un", S_ASN, ["list", "--json", "--assignee", "", "--unassigned"])
case("sifted_list_id_one", S_ASN, ["list", "--json", "--id", "a-1.2"])
case("sifted_list_id_two", S_ASN, ["list", "--json", "--id", "a-1", "--id", "a-5"])
case("sifted_list_id_upper", S_ASN, ["list", "--json", "--id", "A-1"])
case("sifted_list_id_miss", S_ASN, ["list", "--json", "--id", "a-999"])
case("sifted_list_id_wisp", S_ASN, ["list", "--json", "--id", "a-wisp-1"])
case("sifted_list_id_comma", S_ASN, ["list", "--json", "--id", "a-1,a-2"])

S_LBL = jsonl(
    issue("a-1", labels=["a", "b"]),
    issue("a-2", labels=["a", "b", "c"]),
    issue("a-3", labels=["a", "d"]),
    issue("a-4", labels=["b"]),
    issue("a-5"),
)
case("sifted_list_label_any", S_LBL, ["list", "--json", "--label-any", "b", "--label-any", "d"])
case("sifted_list_label_any_miss", S_LBL, ["list", "--json", "--label-any", "z"])
case("sifted_list_exclude_label", S_LBL, ["list", "--json", "--exclude-label", "c", "--exclude-label", "b"])
case("sifted_list_labels_combo", S_LBL, ["list", "--json", "--label", "a", "--label-any", "b", "--label-any", "d", "--exclude-label", "c"])

# ---- S23.2: `list` priority, priority-min, priority-max
S_PRIO = jsonl(issue("a-0", priority=0), issue("a-1", priority=1), issue("a-2", priority=2),
               issue("a-3", priority=3), issue("a-4", priority=4))
for tag, val in (
    ("zero", "0"), ("p4", "P4"), ("range", "P0 - p2"), ("range_plus", "P0-+2"), ("range_neg0", "P0--0"),
    ("comma", "0,2,4"), ("neg0", "-0"), ("comma_neg0", "1,-0"), ("plus", "+1"), ("p_plus", "P+1"),
    ("lead_zeros", "000000000000000000000001"), ("wide_ws", "\u00a01\u00a0"), ("empty", ""), ("commas", " , "),
    ("bad_five", "5"), ("bad_word", "bogus"), ("bad_back", "2-1"), ("bad_trail", "1-"),
    ("bad_triple", "1-2-3"), ("bad_p_neg0", "P-0"), ("bad_p_space", "P 1"),
):
    case(f"sifted_list_prio_{tag}", S_PRIO, ["list", "--json", f"--priority={val}"])
case("sifted_list_prio_two", S_PRIO, ["list", "--json", "-p", "0", "-p", "3-4"])
case("sifted_list_pmin", S_PRIO, ["list", "--json", "--priority-min", "2"])
case("sifted_list_pmax", S_PRIO, ["list", "--json", "--priority-max", "2"])
case("sifted_list_pmin_max", S_PRIO, ["list", "--json", "--priority-min", "1", "--priority-max", "3"])
case("sifted_list_pmin_eq_max", S_PRIO, ["list", "--json", "--priority-min", "2", "--priority-max", "2"])
case("sifted_list_pmin_gt_max", S_PRIO, ["list", "--json", "--priority-min", "3", "--priority-max", "1"])
case("sifted_list_pmin_bad", "", ["list", "--json", "--priority-min", "5"])
case("sifted_list_pmax_bad", S_PRIO, ["list", "--json", "--priority-max", "5"])

# ---- S23.3: `list` title-contains, desc-contains, notes-contains
S_TXT = jsonl(
    issue("a-1", title="100% _a\\b \"Q\"\tCAF\u00c9", description="Hello \u212a \u0130 \u017f \u00df", notes="Note \u212a \u0130 \u017f"),
    issue("a-2", title="100x yayb caf\u00e9", description="", notes=""),
    issue("a-3", title="Plain \u65e5\u672c", description=None, notes=None),
)
case("sifted_list_title_esc", S_TXT, ["list", "--json", "--title-contains", "% _a\\"])
case("sifted_list_title_case", S_TXT, ["list", "--json", "--title-contains", "caf"])
case("sifted_list_title_uni_lo", S_TXT, ["list", "--json", "--title-contains", "caf\u00e9"])
case("sifted_list_title_uni_hi", S_TXT, ["list", "--json", "--title-contains", "CAF\u00c9"])
case("sifted_list_title_cjk", S_TXT, ["list", "--json", "--title-contains", "\u65e5\u672c"])
case("sifted_list_title_empty", S_TXT, ["list", "--json", "--title-contains", ""])
case("sifted_list_desc", S_TXT, ["list", "--json", "--desc-contains", "HELLO"])
case("sifted_list_desc_empty", S_TXT, ["list", "--json", "--desc-contains", ""])
case("sifted_list_desc_kelvin", S_TXT, ["list", "--json", "--desc-contains", "k"])
case("sifted_list_desc_dotted_i", S_TXT, ["list", "--json", "--desc-contains", "i"])
case("sifted_list_desc_dotted_i_end", jsonl(issue("a-1", description="foo \u0130"), issue("a-2", description="foo")),
     ["list", "--json", "--desc-contains", "i"])
case("sifted_list_desc_longs", S_TXT, ["list", "--json", "--desc-contains", "s"])
case("sifted_list_desc_sharp", S_TXT, ["list", "--json", "--desc-contains", "ss"])
case("sifted_list_desc_wide", S_TXT, ["list", "--json", "--desc-contains", "caf\u00e9"])
case("sifted_list_notes", S_TXT, ["list", "--json", "--notes-contains", "NOTE"])
case("sifted_list_notes_empty", S_TXT, ["list", "--json", "--notes-contains", ""])
case("sifted_list_notes_kelvin", S_TXT, ["list", "--json", "--notes-contains", "K"])
case("sifted_list_notes_dotted_i", S_TXT, ["list", "--json", "--notes-contains", "I"])
case("sifted_list_notes_wide", S_TXT, ["list", "--json", "--notes-contains", "caf\u00e9"])

# ---- S23.4: `list` deferred, overdue, status interaction, clock
S_DUE = jsonl(
    issue("a-1", title="hit", due_at=S_BEFORE),
    issue("a-2", title="hit", due_at=S_NOW),
    issue("a-3", title="hit", due_at=S_AFTER),
    issue("a-4", title="hit", due_at="2026-09-21T16:13:19+02:00"),
    issue("a-5", title="hit", status="deferred", due_at=S_BEFORE),
    issue("a-6", title="hit", status="closed", closed_at=S_T2, due_at=S_BEFORE),
    issue("a-7", title="hit", status="tombstone", deleted_at=S_T2, due_at=S_BEFORE),
    issue("a-8", title="hit"),
)
case("sifted_list_deferred", S_DUE, ["list", "--json", "--deferred"])
case("sifted_list_deferred_open", S_DUE, ["list", "--json", "--status", "open", "--deferred"])
case("sifted_list_overdue", S_DUE, ["list", "--json", "--overdue"])
case("sifted_list_overdue_frac", S_DUE, ["@clock=1790000000.000000002", "list", "--json", "--overdue"])
case("sifted_list_overdue_def", S_DUE, ["list", "--json", "--overdue", "--deferred"])
case("sifted_list_overdue_all", S_DUE, ["list", "--json", "--overdue", "--all"])
case("sifted_list_overdue_st_def", S_DUE, ["list", "--json", "--overdue", "--status", "DEFERRED"])
case("sifted_list_overdue_st_all", S_DUE, ["list", "--json", "--overdue", "--status", "all"])
case("sifted_list_overdue_st_closed", S_DUE, ["list", "--json", "--overdue", "--status", "closed"])
case("sifted_list_st_all_pmin", S_DUE, ["list", "--json", "--status", "all", "--priority-min", "0"])
case("sifted_list_st_all_def_pmin", S_DUE, ["list", "--json", "--status", "all", "--deferred", "--priority-min", "0"])
case("sifted_list_st_all_all_pmin", S_DUE, ["list", "--json", "--status", "all", "--all", "--priority-min", "0"])
case("sifted_list_st_all_sp_sort", S_DUE, ["list", "--json", "--status", " all ", "--sort", "priority"])
case("sifted_list_st_all_uni_sort", S_DUE, ["list", "--json", "--status", "all", "--status", "caf\u00e9", "--sort", "priority"])
case("sifted_list_st_bogus_sort", S_DUE, ["list", "--json", "--status", "bogus", "--sort", "priority"])
case("sifted_list_status_wide", S_DUE, ["list", "--json", "--status", "caf\u00e9", "--sort", "priority"])
case("sifted_list_type_wide", S_DUE, ["list", "--json", "--type", "caf\u00e9", "--sort", "priority"])

# ---- S23.5: `list` sort, reverse, offset, limit
S_SRT = jsonl(
    issue("a-1", priority=1, title="_under", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-2", priority=1, title="ab", created_at="2026-01-01T00:00:00.5Z", updated_at="2026-01-01T00:00:00.5Z"),
    issue("a-3", priority=1, title="a", created_at="2026-01-01T00:00:00.500001Z", updated_at="2026-01-04T00:00:00Z"),
    issue("a-4", priority=2, title="A", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
    issue("a-5", priority=2, title="\u00e9clair", created_at=S_T3, updated_at=S_T1),
    issue("a-6", priority=0, title="\u00c9clair", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-02T00:00:00+02:00"),
    issue("a-7", priority=1, title="Zebra", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
)
case("sifted_list_reverse", S_SRT, ["list", "--json", "-r"])
case("sifted_list_sort_prio", S_SRT, ["list", "--json", "--sort", "priority"])
case("sifted_list_sort_prio_rev", S_SRT, ["list", "--json", "--sort", "priority", "--reverse"])
case("sifted_list_sort_created", S_SRT, ["list", "--json", "--sort", "created_at"])
case("sifted_list_sort_created_short", S_SRT, ["list", "--json", "--sort", "created", "--reverse"])
case("sifted_list_sort_updated", S_SRT, ["list", "--json", "--sort", "updated_at"])
case("sifted_list_sort_updated_short", S_SRT, ["list", "--json", "--sort", "updated", "--reverse"])
case("sifted_list_sort_title", S_SRT, ["list", "--json", "--sort", "title"])
case("sifted_list_sort_title_rev", S_SRT, ["list", "--json", "--sort", "title", "--reverse"])
case("sifted_list_sort_bad", "", ["list", "--json", "--sort", "id"])
case("sifted_list_sort_upper", S_SRT, ["list", "--json", "--sort", "PRIORITY"])

case("sifted_list_off_zero", S_SRT, ["list", "--json", "--offset", "0"])
case("sifted_list_off_lim_more", S_SRT, ["list", "--json", "--offset", "2", "--limit", "2"])
case("sifted_list_off_lim_exact", S_SRT, ["list", "--json", "--offset", "5", "--limit", "2"])
case("sifted_list_off_lim_zero", S_SRT, ["list", "--json", "--offset", "2", "--limit", "0"])
case("sifted_list_off_past", S_SRT, ["list", "--json", "--offset", "10", "--limit", "2"])
case("sifted_list_off_cli", S_SRT, ["list", "--json", "--priority-min", "1", "--offset", "1", "--limit", "2"])
case("sifted_list_off_max", ONE, ["list", "--json", "--offset", "9223372036854775807"])
case("sifted_list_off_huge", ONE, ["list", "--json", "--offset", "9223372036854775808"])
case("sifted_list_off_huge_cli", ONE, ["list", "--json", "--id", "a-1", "--offset", "9223372036854775808"])
case("sifted_list_lim_huge_sort", ONE, ["list", "--json", "--sort", "priority", "--limit", "9223372036854775808"])
case("sifted_list_lim_max_sort", ONE, ["list", "--json", "--sort", "priority", "--limit", "9223372036854775807"])

# ---- S23.6: `list` fields, empty, quiet, bad line, db
S_FLDS = jsonl(
    issue("a-1", description="", design="", acceptance_criteria="", prerequisites="", notes="",
          assignee="", owner="", created_by="", close_reason="", external_ref="   ",
          estimated_minutes=0, status="closed", updated_at=S_T3,
          labels=["z", "a"], dependencies=[dep("a-1", "a-2")]),
    issue("a-2", description="desc", design="des", acceptance_criteria="ac", prerequisites="pre",
          notes="nt", assignee="al", owner="ow", created_by="cb", close_reason="cr",
          due_at=S_T3, defer_until=S_T4, estimated_minutes=5, external_ref="EXT-1",
          source_repo="myrepo", source_repo_path="/tmp/r"),
    issue("a-3", description=None, assignee=None, estimated_minutes=None),
    issue("a-4", status="tombstone", deleted_at=S_T2),
)
S_ALL_F = ("id,title,status,priority,issue_type,assignee,owner,created_at,updated_at,created_by,"
           "description,design,acceptance_criteria,prerequisites,notes,closed_at,close_reason,"
           "due_at,defer_until,estimated_minutes,external_ref,source_repo,source_repo_path,"
           "labels,dependency_count,dependent_count")
case("sifted_list_fields_all", S_FLDS, ["list", "--json", "--all", "--fields", S_ALL_F])
case("sifted_list_fields_tomb", S_FLDS, ["list", "--json", "--status", "tombstone", "--fields", "id,status,closed_at"])
case("sifted_list_fields_dup", S_FLDS, ["list", "--json", "--fields", " title, id , title,priority "])
case("sifted_list_fields_wide_ws", S_FLDS, ["list", "--json", "--fields", "\u00a0id\u00a0,\u00a0labels\u00a0"])
case("sifted_list_fields_no_db", S_FLDS, ["list", "--json", "--no-db", "--all", "--fields", "id,labels,dependency_count,dependent_count"])
case("sifted_list_fields_empty_file", "", ["list", "--json", "--fields", "id,title"])
for tag, val in (("empty", ""), ("space", " "), ("comma", ","), ("trail", "id,"), ("lead", ",id"),
                 ("double", "id,,title"), ("bogus", "bogus"), ("upper", "ID"), ("type", "type")):
    case(f"sifted_list_fields_bad_{tag}", "", ["list", "--json", "--fields", val])
case("sifted_list_empty_file", "", ["list", "--json", "--assignee", "alice"])
case("sifted_list_bad_line", ONE + "{\n", ["list", "--json", "--assignee", "alice"])
case("sifted_list_format_json", S_ASN, ["list", "--format", "json", "--assignee", "alice"])
case("sifted_list_quiet_json", S_ASN, ["list", "-q", "--json", "--assignee", "alice"])
case("sifted_list_quiet_text", S_ASN, ["list", "-q", "--assignee", "alice"])
case("sifted_list_quiet_csv", S_ASN, ["list", "-q", "--format", "csv", "--assignee", "alice"])
case("sifted_list_quiet_bad_fields", ONE, ["list", "-q", "--fields", "bogus"])
case("sifted_list_quiet_json_bad_fields", ONE, ["list", "-q", "--json", "--fields", "bogus"])
case("sifted_list_quiet_bad_prio", ONE, ["list", "-q", "--priority", "bogus"])
case("sifted_list_db_clean", stored("clean", ONE), ["@bundle", "list", "--json", "--sort", "title"])

# ---- S23.7: `ready` filters, parent/recursive/epic, brief
S_RDY = jsonl(
    issue("a-1", issue_type="epic", title="root", priority=0, assignee="alice", labels=["a", "b"],
          description="long desc", notes="n", owner="ow", created_by="cb", acceptance_criteria="ac",
          prerequisites="pr", estimated_minutes=15),
    issue("a-2", issue_type="bug", title="child", priority=1, assignee="bob", labels=["a", "c"],
          dependencies=[dep("a-2", "a-1", kind="parent-child")]),
    issue("a-3", issue_type="feature", title="grand", priority=2, assignee="", labels=["b"],
          dependencies=[dep("a-3", "a-2", kind="PARENT_CHILD")]),
    issue("a-4", issue_type="custom", title="other", priority=3, assignee="   ", labels=["d"]),
    issue("a-5", issue_type="task", title="absent_asn", priority=4),
    issue("a-1.1", title="dotted_only", priority=2),
    issue("a-6", status="closed", closed_at=S_T2, title="closed_parent"),
    issue("a-7", title="child_of_closed", dependencies=[dep("a-7", "a-6", kind="parent-child")]),
    issue("a-8", status="tombstone", deleted_at=S_T2, title="tomb_parent"),
    issue("a-9", title="child_of_tomb", dependencies=[dep("a-9", "a-8", kind="parent-child")]),
    issue("a-10", title="cyc1", dependencies=[dep("a-10", "a-11", kind="parent-child")]),
    issue("a-11", title="cyc2", dependencies=[dep("a-11", "a-10", kind="parent-child")]),
    issue("a-12", title="two_parents", dependencies=[dep("a-12", "a-1", kind="parent-child"),
                                                     dep("a-12", "a-2", kind="parent-child")]),
    issue("a-13", title="blocked_parent", dependencies=[dep("a-13", "a-5")]),
    issue("a-14", title="child_of_blocked", dependencies=[dep("a-14", "a-13", kind="parent-child")]),
    issue("a-wisp-1", ephemeral=True),
)
case("sifted_ready_asn", S_RDY, ["ready", "--json", "--assignee", "bob"])
case("sifted_ready_asn_case", S_RDY, ["ready", "--json", "--assignee", "Bob"])
case("sifted_ready_asn_bare", jsonl(issue("a-1", assignee="unknown"), issue("a-2", assignee="bob")),
     ["ready", "--json", "--assignee"])
case("sifted_ready_asn_eq_empty", jsonl(issue("a-1", assignee="unknown"), issue("a-2", assignee="")),
     ["ready", "--json", "--assignee="])
case("sifted_ready_asn_actor", S_RDY, ["ready", "--json", "--assignee", "--actor", "bob"])
case("sifted_ready_asn_bd_actor", S_RDY, ["@BD_ACTOR=bob", "ready", "--json", "--assignee"])
case("sifted_ready_asn_user", S_RDY, ["@USER=bob", "ready", "--json", "--assignee"])
case("sifted_ready_asn_blank_actor", S_RDY, ["@BD_ACTOR=alice", "@USER=bob", "ready", "--json", "--assignee", "--actor", "  "])
case("sifted_ready_asn_blank_bd", S_RDY, ["@BD_ACTOR=  ", "@USER=bob", "ready", "--json", "--assignee"])
case("sifted_ready_asn_cfg", bundle(**{"issues.jsonl": S_RDY, "config.yaml": "actor: bob\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("sifted_ready_asn_no_db", S_RDY, ["@USER=bob", "ready", "--json", "--no-db", "--assignee"])
case("sifted_ready_asn_actor_cap", bundle(**{"issues.jsonl": S_RDY, "config.yaml": "Actor: bob\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("sifted_ready_asn_actor_odd", bundle(**{"issues.jsonl": S_RDY, "config.yaml": "actor: true\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("sifted_ready_unassigned", S_RDY, ["ready", "--json", "--unassigned"])
case("sifted_ready_label", S_RDY, ["ready", "--json", "-l", "a"])
case("sifted_ready_label_two", S_RDY, ["ready", "--json", "-l", "a", "-l", "c"])
case("sifted_ready_label_any", S_RDY, ["ready", "--json", "--label-any", "b", "--label-any", "d"])
case("sifted_ready_exclude_label", S_RDY, ["ready", "--json", "--exclude-label", "a", "--exclude-label", "d"])
case("sifted_ready_labels_combo", S_RDY, ["ready", "--json", "-l", "a", "--label-any", "b", "--label-any", "c", "--exclude-label", "b"])
case("sifted_ready_type", S_RDY, ["ready", "--json", "-t", "BUG", "-t", "CUSTOM"])
case("sifted_ready_type_wide", S_RDY, ["ready", "--json", "-t", "caf\u00e9"])
case("sifted_ready_prio", S_RDY, ["ready", "--json", "-p", "0-1,4"])
case("sifted_ready_prio_empty", S_RDY, ["ready", "--json", "--priority="])
case("sifted_ready_prio_bad", "", ["ready", "--json", "-p", "bogus"])
case("sifted_ready_parent", S_RDY, ["ready", "--json", "--parent", "a-1"])
case("sifted_ready_parent_upper", S_RDY, ["ready", "--json", "--parent", "A-1"])
case("sifted_ready_parent_rec", S_RDY, ["ready", "--json", "--parent", "a-1", "-r"])
case("sifted_ready_epic", S_RDY, ["ready", "--json", "--epic", "a-1"])
case("sifted_ready_epic_closed", S_RDY, ["ready", "--json", "--epic", "a-6"])
case("sifted_ready_parent_tomb", S_RDY, ["ready", "--json", "--parent", "a-8"])
case("sifted_ready_parent_cyc", S_RDY, ["ready", "--json", "--parent", "a-10", "--recursive"])
case("sifted_ready_parent_blocked", S_RDY, ["ready", "--json", "--parent", "a-13"])
case("sifted_ready_rec_alone", S_RDY, ["ready", "--json", "--recursive"])
case("sifted_ready_parent_miss", S_RDY, ["ready", "--json", "--parent", "a-999"])
case("sifted_ready_parent_wisp", S_RDY, ["ready", "--json", "--parent", "a-wisp-1"])
case("sifted_ready_parent_empty", "", ["ready", "--json", "--parent", "a-1"])
S_RDY_ONE = jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1", kind="parent-child")]))
case("sifted_ready_parent_part", S_RDY_ONE, ["ready", "--json", "--parent", "1"])
case("sifted_ready_parent_space", S_RDY, ["ready", "--json", "--parent", " a-1 "])
case("sifted_ready_epic_part", S_RDY_ONE, ["ready", "--json", "--epic", "1"])
case("sifted_ready_brief", S_RDY, ["ready", "--json", "--brief"])
case("sifted_ready_brief_limit", S_RDY, ["ready", "--json", "--brief", "--sort", "priority", "--limit", "2"])
case("sifted_ready_brief_empty", "", ["ready", "--json", "--brief"])
case("sifted_ready_brief_clock", jsonl(issue("a-1", description="big", defer_until=S_NOW)),
     ["@clock=1790000000.9999", "ready", "--json", "--brief"])
case("sifted_ready_robot", S_RDY, ["ready", "--robot", "--brief", "-p", "1"])
case("sifted_ready_format_json", S_RDY, ["ready", "--format", "json", "--brief", "-p", "1"])
case("sifted_ready_quiet_brief", S_RDY, ["ready", "-q", "--brief"])
case("sifted_ready_quiet_bad_parent", S_RDY, ["ready", "-q", "--parent", "a-999"])
case("sifted_ready_bad_line", ONE + "{\n", ["ready", "--json", "--brief"])

# ---- S23.8: `blocked` type, priority, label
S_BLK = jsonl(
    issue("a-1", priority=0, issue_type="bug", labels=["x", "y"], dependencies=[dep("a-1", "a-9")]),
    issue("a-2", priority=1, issue_type="task", labels=["x"], dependencies=[dep("a-2", "a-9"), dep("a-2", "a-8")]),
    issue("a-3", priority=2, issue_type="custom", labels=["y"], dependencies=[dep("a-3", "a-9")]),
    issue("a-4", priority=1, issue_type="epic", labels=["x", "y"]),
    issue("a-5", priority=2, issue_type="task", dependencies=[dep("a-5", "a-4", kind="parent-child")]),
    issue("a-8", priority=2),
    issue("a-9", priority=2),
)
case("sifted_blocked_type", S_BLK, ["blocked", "--json", "-t", "BUG", "-t", "CUSTOM"])
case("sifted_blocked_type_epic", S_BLK, ["blocked", "--json", "--type", "epic"])
case("sifted_blocked_type_miss", S_BLK, ["blocked", "--json", "--type", "chore"])
case("sifted_blocked_type_wide", S_BLK, ["blocked", "--json", "--type", "caf\u00e9"])
case("sifted_blocked_prio", S_BLK, ["blocked", "--json", "-p", "0-1"])
case("sifted_blocked_prio_comma", S_BLK, ["blocked", "--json", "-p", "0,2"])
case("sifted_blocked_prio_empty", S_BLK, ["blocked", "--json", "--priority="])
case("sifted_blocked_prio_bad", S_BLK, ["blocked", "--json", "-p", "bogus"])
case("sifted_blocked_label", S_BLK, ["blocked", "--json", "-l", "x"])
case("sifted_blocked_label_two", S_BLK, ["blocked", "--json", "-l", "x", "-l", "y"])
case("sifted_blocked_combo_limit", S_BLK, ["blocked", "--json", "-l", "x", "-p", "0-1", "--limit", "1"])
case("sifted_blocked_no_db", S_BLK, ["blocked", "--json", "--no-db", "-t", "bug"])
case("sifted_blocked_robot", S_BLK, ["blocked", "--robot", "-t", "bug"])
case("sifted_blocked_format_json", S_BLK, ["blocked", "--format", "json", "-t", "bug"])
case("sifted_blocked_empty_bad_prio", ONE, ["blocked", "--json", "-p", "bogus"])
case("sifted_blocked_closed_dep_bad_prio", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status="closed", closed_at=S_T2)),
     ["blocked", "--json", "-p", "bogus"])
case("sifted_blocked_closed_blocked_bad_prio", jsonl(issue("a-1", status="closed", closed_at=S_T2, dependencies=[dep("a-1", "a-2")]), issue("a-2")),
     ["blocked", "--json", "-p", "bogus"])
case("sifted_blocked_quiet_empty_bad_prio", ONE, ["blocked", "-q", "-p", "bogus"])
case("sifted_blocked_quiet_type", S_BLK, ["blocked", "-q", "-t", "bug"])
case("sifted_blocked_bad_line", ONE + "{\n", ["blocked", "--json", "-t", "bug"])

# ---- S23.9: `search` all filters, sort, reverse, offset, fields, hidden_closed_count
S_SCH = jsonl(
    issue("a-1", title="hit Alpha", status="open", priority=1, issue_type="bug", assignee="alice",
          labels=["x", "y"], description="desc \u212a \u017f \u0130", notes="note \u212a \u017f",
          due_at=S_BEFORE, created_at=S_T1, updated_at=S_T3, dependencies=[dep("a-1", "a-2")]),
    issue("a-2", title="hit beta", status="closed", closed_at=S_T2, priority=1, issue_type="bug", assignee="alice",
          labels=["x"], description="desc1", notes="note1", due_at=S_BEFORE, created_at=S_T2, updated_at=S_T2),
    issue("a-3", title="hit Gamma", status="closed", closed_at=S_T3, priority=3, issue_type="task", assignee="bob",
          labels=["z"], description="desc2", notes="note2", created_at=S_T3, updated_at=S_T3),
    issue("a-4", title="hit delta", status="deferred", priority=2, issue_type="feature", assignee="",
          labels=["y"], due_at=S_BEFORE, created_at=S_T2, updated_at=S_T4),
    issue("a-5", title="hit eps", status="tombstone", deleted_at=S_T2, priority=0, issue_type="bug", assignee="alice",
          labels=["x"]),
    issue("a-6", title="other", status="in_progress", priority=0, issue_type="chore",
          comments=[comment("a-6", text="comment HIT here")]),
)
case("sifted_search_st_open", S_SCH, ["search", "hit", "--json", "-s", "open"])
case("sifted_search_st_inprog", S_SCH, ["search", "hit", "--json", "-s", "inprogress"])
case("sifted_search_st_closed", S_SCH, ["search", "hit", "--json", "-s", "closed"])
case("sifted_search_st_tomb", S_SCH, ["search", "hit", "--json", "-s", "tombstone"])
case("sifted_search_st_def", S_SCH, ["search", "hit", "--json", "-s", "deferred"])
case("sifted_search_st_all_sp", S_SCH, ["search", "hit", "--json", "-s", " all "])
case("sifted_search_st_bogus", S_SCH, ["search", "hit", "--json", "-s", "bogus"])
case("sifted_search_st_done", S_SCH, ["search", "hit", "--json", "-s", "done"])
case("sifted_search_st_open_closed", S_SCH, ["search", "hit", "--json", "-s", "open", "-s", "closed"])
case("sifted_search_status_wide", S_SCH, ["search", "hit", "--json", "-s", "caf\u00e9"])
case("sifted_search_type", S_SCH, ["search", "hit", "--json", "-t", "BUG"])
case("sifted_search_type_wide", S_SCH, ["search", "hit", "--json", "-t", "caf\u00e9"])
case("sifted_search_asn", S_SCH, ["search", "hit", "--json", "--assignee", "alice"])
case("sifted_search_asn_empty", S_SCH, ["search", "hit", "--json", "--assignee", ""])
case("sifted_search_unassigned", S_SCH, ["search", "hit", "--json", "--unassigned"])
case("sifted_search_id", S_SCH, ["search", "hit", "--json", "--id", "a-1", "--id", "a-2"])
case("sifted_search_label", S_SCH, ["search", "hit", "--json", "-l", "x"])
case("sifted_search_label_any", S_SCH, ["search", "hit", "--json", "--label-any", "y", "--label-any", "z"])
case("sifted_search_exclude_label", S_SCH, ["search", "hit", "--json", "--exclude-label", "x"])
case("sifted_search_prio", S_SCH, ["search", "hit", "--json", "-p", "0-1"])
case("sifted_search_prio_empty", S_SCH, ["search", "hit", "--json", "--priority="])
case("sifted_search_prio_bad", S_SCH, ["search", "hit", "--json", "-p", "bogus"])
case("sifted_search_pmin", S_SCH, ["search", "hit", "--json", "--priority-min", "2"])
case("sifted_search_pmax", S_SCH, ["search", "hit", "--json", "--priority-max", "1"])
case("sifted_search_pmin_bad", S_SCH, ["search", "hit", "--json", "--priority-min", "5"])
case("sifted_search_title", S_SCH, ["search", "hit", "--json", "--title-contains", "ALPHA"])
case("sifted_search_desc", S_SCH, ["search", "hit", "--json", "--desc-contains", "DESC"])
case("sifted_search_desc_kelvin", S_SCH, ["search", "hit", "--json", "--desc-contains", "k"])
case("sifted_search_desc_longs", S_SCH, ["search", "hit", "--json", "--desc-contains", "s"])
case("sifted_search_desc_longs_mid", jsonl(issue("a-1", title="hit", description="foo \u017f bar"), issue("a-2", title="hit", description="foo bar")),
     ["search", "hit", "--json", "--desc-contains", "s"])
case("sifted_search_desc_longs_end", jsonl(issue("a-1", title="hit", description="foo \u017f"), issue("a-2", title="hit", description="foo")),
     ["search", "hit", "--json", "--desc-contains", "s"])
case("sifted_search_desc_dotted_i", S_SCH, ["search", "hit", "--json", "--desc-contains", "i"])
case("sifted_search_desc_wide", S_SCH, ["search", "hit", "--json", "--desc-contains", "caf\u00e9"])
case("sifted_search_notes", S_SCH, ["search", "hit", "--json", "--notes-contains", "NOTE"])
case("sifted_search_notes_longs", S_SCH, ["search", "hit", "--json", "--notes-contains", "S"])
case("sifted_search_notes_wide", S_SCH, ["search", "hit", "--json", "--notes-contains", "caf\u00e9"])
case("sifted_search_deferred", S_SCH, ["search", "hit", "--json", "--deferred"])
case("sifted_search_overdue", S_SCH, ["search", "hit", "--json", "--overdue"])
case("sifted_search_overdue_frac", S_DUE, ["@clock=1790000000.000000002", "search", "hit", "--json", "--overdue"])
case("sifted_search_overdue_def", S_SCH, ["search", "hit", "--json", "--overdue", "--deferred"])
case("sifted_search_overdue_all", S_SCH, ["search", "hit", "--json", "--overdue", "--all"])
case("sifted_search_overdue_st_all", S_SCH, ["search", "hit", "--json", "--overdue", "--status", "all"])
case("sifted_search_st_all_id", S_SCH, ["search", "hit", "--json", "--status", "all", "--id", "a-4"])
case("sifted_search_sort_prio_rev", S_SCH, ["search", "hit", "--json", "--all", "--sort", "priority", "-r"])
case("sifted_search_sort_created", S_SCH, ["search", "hit", "--json", "--all", "--sort", "created_at"])
case("sifted_search_sort_updated_rev", S_SCH, ["search", "hit", "--json", "--all", "--sort", "updated", "-r"])
case("sifted_search_sort_title_sql", S_SRT, ["search", "a-", "--json", "--sort", "title"])
case("sifted_search_sort_title_rev", S_SRT, ["search", "a-", "--json", "--sort", "title", "-r"])
case("sifted_search_sort_title_cli_ascii", S_SCH, ["search", "hit", "--json", "--all", "--sort", "title", "--priority-min", "0"])
case("sifted_search_sort_title_cli_wide", S_SRT, ["search", "a-", "--json", "--sort", "title", "--priority-min", "0"])
case("sifted_search_sort_bad", S_SCH, ["search", "hit", "--json", "--sort", "id"])
case("sifted_search_off_more", S_SCH, ["search", "hit", "--json", "--all", "--offset", "1", "--limit", "1"])
case("sifted_search_off_exact", S_SCH, ["search", "hit", "--json", "--all", "--offset", "3", "--limit", "2"])
case("sifted_search_off_lim0", S_SCH, ["search", "hit", "--json", "--all", "--offset", "1", "--limit", "0"])
case("sifted_search_off_huge", ONE, ["search", "a-1", "--json", "--offset", "9223372036854775808"])
case("sifted_search_off_huge_cli", ONE, ["search", "a-1", "--json", "--id", "a-1", "--offset", "9223372036854775808"])
case("sifted_search_lim_max_sql", ONE, ["search", "a-1", "--json", "--status", "open", "--limit", "9223372036854775807"])
case("sifted_search_lim_max_cli", ONE, ["search", "a-1", "--json", "--id", "a-1", "--limit", "18446744073709551615"])
case("sifted_search_fields", S_SCH, ["search", "hit", "--json", "--fields", "id,title,labels,dependency_count,assignee"])
case("sifted_search_fields_bad", S_SCH, ["search", "hit", "--json", "--fields", "bogus"])
case("sifted_search_quiet_bad_fields", S_SCH, ["search", "hit", "-q", "--fields", "bogus"])
case("sifted_search_quiet_bad_sort", S_SCH, ["search", "hit", "-q", "--sort", "bogus"])
case("sifted_search_quiet_status", S_SCH, ["search", "hit", "-q", "--status", "open"])
case("sifted_search_no_db", S_SCH, ["search", "hit", "--json", "--no-db", "--status", "open", "--fields", "id,status"])
case("sifted_search_bad_line", ONE + "{\n", ["search", "a", "--json", "--status", "open"])
case("sifted_search_empty_file", "", ["search", "a", "--json", "--status", "open"])
