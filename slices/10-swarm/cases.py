# S30: slice 10-swarm (`coordination status`, `scheduler`, `capacity`, `audit`).
# NOW = 2026-09-21T14:13:20Z (1790000000)
SW_FRESH = "2026-09-21T13:00:00Z"       # 73m old
SW_BELOW_STALE = "2026-09-21T12:14:20Z" # 119m old
SW_STALE = "2026-09-21T12:13:20Z"       # 120m old
SW_STALE_FRAC = "2026-09-21T12:13:20.500Z" # 119m 59.5s -> 119m (fresh!)
SW_BELOW_ABAND = "2026-09-21T06:14:20Z" # 479m old
SW_ABAND = "2026-09-21T06:13:20Z"       # 480m old
SW_HUMAN_FRESH = "2026-09-20T15:13:20Z" # 23h = 1380m old
SW_HUMAN_STALE = "2026-09-20T14:13:20Z" # 24h = 1440m old
SW_HUMAN_ABAND = "2026-09-18T14:13:20Z" # 72h = 4320m old
SW_FUTURE = "2026-09-21T15:00:00Z"      # future -> clamped to 0m

SW_COORD = jsonl(
    issue("a-1", status="in_progress", assignee="  TopazFox  ", priority=1, issue_type="bug",
          labels=["z", "a"], updated_at=SW_STALE,
          dependencies=[dep("a-1", "a-2"), dep("a-1", "a-99", kind="related")],
          comments=[
              comment("a-1", id=1, author="alice", text="first", created_at="2026-09-21T10:00:00Z"),
              comment("a-1", id=2, author="bob", text="touching src/foo.rs", created_at="2026-09-21T11:00:00Z"),
              comment("a-1", id=3, author="carol", text="latest", created_at="2026-09-21T12:00:00Z"),
          ]),
    issue("a-2", status="in_progress", updated_at=SW_ABAND,
          dependencies=[dep("a-2", "a-1", kind="related")]),
    issue("a-3", status="open", assignee="HumanBob", updated_at=SW_FRESH),
    issue("a-4", status="open", updated_at=SW_FRESH),
    issue("a-5", status="deferred", assignee="Someone", defer_until="2026-10-01T00:00:00Z", updated_at=SW_FRESH),
    issue("a-6", status="closed", assignee="Done", closed_at=SW_FRESH, updated_at=SW_FRESH),
    issue("a-7", status="tombstone", assignee="Gone", deleted_at=SW_FRESH, updated_at=SW_FRESH),
    issue("a-8", status="open", assignee="Pin", pinned=True, updated_at=SW_FRESH),
    issue("a-9", status="open", assignee="Wisp", ephemeral=True, updated_at=SW_STALE),
    issue("a-10", status="in_progress", assignee="Tmpl", is_template=True, updated_at=SW_STALE),
    issue("a-11", status="pinned", assignee="PinnedStatus", updated_at=SW_STALE),
    issue("a-12", status="rework", assignee="Reworker", updated_at=SW_ABAND),
    issue("a-13", status="rework", updated_at=SW_STALE),
    issue("a-14", status="open", assignee="   ", updated_at=SW_STALE),
    issue("a-15", status="in_progress", assignee="   ", updated_at=SW_STALE_FRAC),
    issue("a-16", status="open", assignee="Future", updated_at=SW_FUTURE),
)

SW_THRESH = jsonl(
    issue("a-1.1", status="in_progress", assignee="O'Brien", updated_at=SW_BELOW_STALE),
    issue("a-1.2", status="in_progress", assignee="O'Brien", updated_at=SW_STALE),
    issue("a-1.3", status="in_progress", assignee="O'Brien", updated_at=SW_BELOW_ABAND),
    issue("a-1.4", status="in_progress", assignee="O'Brien", updated_at=SW_ABAND),
    issue("a-1.5", status="in_progress", assignee="O'Brien", updated_at=SW_HUMAN_FRESH),
    issue("a-1.6", status="in_progress", assignee="O'Brien", updated_at=SW_HUMAN_STALE),
    issue("a-1.7", status="in_progress", assignee="O'Brien", updated_at=SW_HUMAN_ABAND),
    issue("a-1.8", status="in_progress", assignee="O'Brien", updated_at=SW_STALE_FRAC),
)

SW_WORKSPACE = jsonl(
    issue("a-1", status="open", updated_at=SW_FRESH),
    issue("a-2", status="open", defer_until="2026-10-01T00:00:00Z", updated_at=SW_FRESH),
    issue("a-3", status="open", defer_until="2026-09-21T14:13:20Z", updated_at=SW_FRESH),
    issue("a-4", status="open", dependencies=[dep("a-4", "a-1")], updated_at=SW_FRESH),
    issue("a-5", status="closed", closed_at=SW_FRESH, dependencies=[dep("a-5", "a-1")], updated_at=SW_FRESH),
    issue("a-6", status="deferred", dependencies=[dep("a-6", "a-1")], updated_at=SW_FRESH),
    issue("a-7", status="open", pinned=True, dependencies=[dep("a-7", "a-1")], updated_at=SW_FRESH),
    issue("a-8", status="open", is_template=True, dependencies=[dep("a-8", "a-1")], updated_at=SW_FRESH),
    issue("a-9", status="open", issue_type="epic", updated_at=SW_FRESH),
    issue("a-10", status="open", dependencies=[dep("a-10", "a-9", kind="parent-child")], updated_at=SW_FRESH),
)

SW_SUBSEC = jsonl(
    issue("a-1", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1Z"),
    issue("a-2", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1234Z"),
    issue("a-3", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00.1234567Z"),
    issue("a-4", status="in_progress", assignee="u", updated_at="2026-09-21T14:00:00+02:00"),
    issue("a-5", status="in_progress", assignee="u", updated_at="2026-09-21T12:00:00Z"),
)

SW_RES_ACTIVE = json.dumps([
    {"holder": "Other", "path_pattern": "src/foo.rs", "exclusive": False,
     "expires_ts": "2026-09-21T13:00:00Z", "released_ts": "2026-09-21T12:30:00Z"},
    {"holder": "TopazFox", "path_pattern": "src/foo.rs", "exclusive": True,
     "reason": "work on a-1", "expires_ts": "2026-09-21T15:00:00Z", "thread_id": "a-1"},
])
SW_RES_EXPIRED = json.dumps({"reservations": [
    {"holder": "Other", "path_pattern": "src/foo.rs", "exclusive": False,
     "expires_ts": "2026-09-21T13:00:00Z", "released_ts": "2026-09-21T12:30:00Z"},
    {"holder": "Reworker", "path_pattern": "   ", "exclusive": True,
     "expires_ts": "2026-09-21T14:13:20Z"},
    {"holder": "Nobody", "path_pattern": "src/nope.rs", "exclusive": True,
     "expires_ts": "2026-09-21T16:00:00Z", "released_ts": "2026-09-21T14:00:00Z", "thread_id": "a-12"},
]})
SW_RES_SINGLE = json.dumps({
    "holder": "topazfox", "path_pattern": "src/foo.rs", "exclusive": True,
    "expires_ts": "2026-09-21T14:13:20.001+00:00", "reason": None, "thread_id": None, "extra_field": 42
})
SW_RES_JSONL = (
    json.dumps({"holder": "Reworker", "path_pattern": "src/a.rs", "exclusive": True, "expires_ts": "2026-09-21T14:13:20Z"}) + "\n\n" +
    json.dumps({"holder": "Other", "path_pattern": "latest", "exclusive": False, "expires_ts": "2026-09-21T16:00:00+01:00"}) + "\n"
)
SW_AGENTS = json.dumps({"agents": [
    {"name": "topazfox", "task_description": "old", "last_active_ts": "2026-09-21T13:00:00Z", "contact_policy": "open"},
    {"name": "  TopazFox ", "task_description": "new\twork", "last_active_ts": "2026-09-21T14:00:00.500Z", "contact_policy": "auto\x07"},
]})
SW_AGENTS_SINGLE = json.dumps({
    "name": "reworker", "task_description": "single", "last_active_ts": "2026-09-21T14:00:00Z", "contact_policy": "block"
})

# ---- S30.1 - S30.4: coordination status
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_coord_{how}", SW_COORD, ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_empty", "", ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_one", ONE, ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_one_claim", jsonl(issue("a-1", status="in_progress", assignee="u", updated_at=SW_FRESH)),
         ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_workspace", SW_WORKSPACE, ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_subsec", SW_SUBSEC, ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_no_db", SW_COORD, ["coordination", "status", "--no-db", *words])
    case(f"swarmed_coord_{how}_quiet", SW_COORD, ["coordination", "status", "-q", *words])
    case(f"swarmed_coord_{how}_clock_frac", SW_COORD, ["@clock=1790000000.5", "coordination", "status", *words])
    case(f"swarmed_coord_{how}_bad_line", ONE + "{\n", ["coordination", "status", *words])
    case(f"swarmed_coord_{how}_dirty_db", stored("dirty", ONE), ["@bundle", "coordination", "status", *words])
    case(f"swarmed_coord_{how}_res_active",
         bundle(root={"r.json": SW_RES_ACTIVE, "a.json": SW_AGENTS}, **{"issues.jsonl": SW_COORD}),
         ["@bundle", "coordination", "status", "--reservations", "r.json", "--agents", "a.json", "--owner-kind", "human", *words])
    case(f"swarmed_coord_{how}_res_expired",
         bundle(root={"r.json": SW_RES_EXPIRED}, **{"issues.jsonl": SW_COORD}),
         ["@bundle", "coordination", "status", "--reservations", "r.json", *words])
    case(f"swarmed_coord_{how}_thresh_swarm",
         bundle(root={"r.json": "[]"}, **{"issues.jsonl": SW_THRESH}),
         ["@bundle", "coordination", "status", "--reservations", "r.json", "--owner-kind", "swarm-agent", *words])
    case(f"swarmed_coord_{how}_thresh_human",
         bundle(root={"r.json": "[]"}, **{"issues.jsonl": SW_THRESH}),
         ["@bundle", "coordination", "status", "--reservations", "r.json", "--owner-kind", "human", *words])
    case(f"swarmed_coord_{how}_thresh_unknown",
         bundle(root={"r.json": "[]"}, **{"issues.jsonl": SW_THRESH}),
         ["@bundle", "coordination", "status", "--reservations", "r.json", "--owner-kind", "unknown", *words])

case("swarmed_coord_alias_robot", SW_COORD, ["coord", "status", "--robot"])
case("swarmed_coord_format_json", SW_COORD, ["coordination", "status", "--format", "json"])
case("swarmed_coord_format_text", SW_COORD, ["coordination", "status", "--format", "text"])
case("swarmed_coord_format_text_json", SW_COORD, ["coordination", "status", "--format", "text", "--json"])
case("swarmed_coord_stats_json", SW_COORD, ["coordination", "status", "--stats", "--json"])
case("swarmed_coord_quiet_robot", SW_COORD, ["coordination", "status", "-q", "--robot"])
case("swarmed_coord_quiet_fmt_json", SW_COORD, ["coordination", "status", "-q", "--format", "json"])
case("swarmed_coord_env_json", SW_COORD, ["@BR_OUTPUT_FORMAT=json", "coordination", "status"])
case("swarmed_coord_env_json_q", SW_COORD, ["@BR_OUTPUT_FORMAT=json", "coordination", "status", "-q"])
case("swarmed_coord_env_toon_q", SW_COORD, ["@BR_OUTPUT_FORMAT=toon", "coordination", "status", "-q"])
case("swarmed_coord_env_toon_fmt_text", SW_COORD, ["@BR_OUTPUT_FORMAT=toon", "coordination", "status", "--format", "text"])
case("swarmed_coord_tty", SW_COORD, ["@tty", "coordination", "status"])
case("swarmed_coord_format_toon", SW_COORD, ["coordination", "status", "--format", "toon"])
case("swarmed_coord_env_toon", SW_COORD, ["@BR_OUTPUT_FORMAT=toon", "coordination", "status"])
case("swarmed_coord_env_toon_default", SW_COORD, ["@TOON_DEFAULT_FORMAT=toon", "coordination", "status"])
case("swarmed_coord_toon_stats", SW_COORD, ["coordination", "status", "--format", "toon", "--stats"])
case("swarmed_coord_comments_0", SW_COORD, ["coordination", "status", "--comments", "0", "--json"])
case("swarmed_coord_comments_1", SW_COORD, ["coordination", "status", "--comments", "1", "--json"])
case("swarmed_coord_comments_tie", jsonl(
    issue("a-1", status="in_progress", assignee="u", updated_at=SW_FRESH, comments=[
        comment("a-1", id=1, author="first", text="one", created_at="2026-09-21T12:00:00Z"),
        comment("a-1", id=2, author="second", text="two", created_at="2026-09-21T12:00:00Z"),
    ])
), ["coordination", "status", "--comments", "2", "--json"])
case("swarmed_coord_res_single",
     bundle(root={"r.json": SW_RES_SINGLE, "a.json": SW_AGENTS_SINGLE}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.json", "--agents", "a.json", "--json"])
case("swarmed_coord_res_jsonl_c0",
     bundle(root={"r.jsonl": SW_RES_JSONL}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.jsonl", "--comments", "0", "--json"])
case("swarmed_coord_res_empty_file",
     bundle(root={"r.json": "  \n\t "}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.json", "--json"])
case("swarmed_coord_res_in_sub",
     bundle(root={"sub/r.json": "[]"}, **{"issues.jsonl": ONE}),
     ["@bundle", "@in=sub", "coordination", "status", "--reservations", "r.json", "--json"])
case("swarmed_coord_res_missing", SW_COORD, ["coordination", "status", "--reservations", "missing.json", "--json"])
case("swarmed_coord_res_missing_q", SW_COORD, ["coordination", "status", "--reservations", "missing.json", "-q"])
case("swarmed_coord_res_bad_json",
     bundle(root={"r.json": "{bad"}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.json", "--json"])
case("swarmed_coord_res_bad_row",
     bundle(root={"r.json": '{"reservations":[{"holder":"x"}]}'}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.json", "--json"])
case("swarmed_coord_res_scalar",
     bundle(root={"r.json": "42"}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--reservations", "r.json", "--json"])
case("swarmed_coord_agents_missing", SW_COORD, ["coordination", "status", "--agents", "missing.json", "--json"])
case("swarmed_coord_agents_bad",
     bundle(root={"a.json": '[{"name":"x"}]'}, **{"issues.jsonl": SW_COORD}),
     ["@bundle", "coordination", "status", "--agents", "a.json", "--json"])
case("swarmed_coord_text_trunc", jsonl(
    issue("a-1", status="in_progress", assignee="a\x07b", updated_at=SW_FRESH, title="t" * 72,
          comments=[comment("a-1", id=1, author="c\x1b[31m", text="x" * 96)]),
    issue("a-2", status="in_progress", assignee="u", updated_at=SW_FRESH, title="t" * 73,
          comments=[comment("a-2", id=1, author="c", text="x" * 97)]),
    issue("a-3", status="in_progress", assignee="u", updated_at=SW_FRESH, title="é" * 72),
    issue("a-4", status="in_progress", assignee="u", updated_at=SW_FRESH, title="é" * 73),
    issue("a-5", status="in_progress", assignee="u", updated_at=SW_FRESH, title="—" * 73),
    issue("a-6", status="in_progress", assignee="u", updated_at=SW_FRESH, title="→" * 73),
    issue("a-7", status="in_progress", assignee="u", updated_at=SW_FRESH, title="✓" * 73),
    issue("a-8", status="in_progress", assignee="u", updated_at=SW_FRESH, title="中" * 36),
    issue("a-9", status="in_progress", assignee="u", updated_at=SW_FRESH, title="中" * 37),
    issue("a-10", status="in_progress", assignee="u", updated_at=SW_FRESH, title="😀" * 36),
    issue("a-11", status="in_progress", assignee="u", updated_at=SW_FRESH, title="😀" * 37),
    issue("a-12", status="in_progress", assignee="u", updated_at=SW_FRESH, title="a\x07b\t\n\x1b[31m" + "q" * 70),
), ["coordination", "status"])
case("swarmed_coord_text_trunc_unclassified", jsonl(
    issue("a-1", status="in_progress", assignee="u", updated_at=SW_FRESH, title="e\u0301" * 75)
), ["coordination", "status"])
case("swarmed_coord_no_tracker", bundle(root={"x": "1"}), ["@bundle", "coordination", "status", "--json"])
case("swarmed_coord_cli_bad_owner", ONE, ["coordination", "status", "--owner-kind", "bot", "--json"])
case("swarmed_coord_cli_word", ONE, ["coordination", "status", "extra", "--json"])
case("swarmed_coord_cli_no_sub", ONE, ["coordination", "--json"])

# ---- S30.5 - S30.6: scheduler
SW_SCHED = jsonl(
    issue("a-1", priority=2, labels=["z", "a"], updated_at=SW_STALE, assignee="TopazFox", title='a"b\x07c'),
    issue("a-2", priority=1, issue_type="bug", updated_at=SW_FRESH),
    issue("a-3", priority=2, labels=["a"], updated_at=SW_FRESH, dependencies=[dep("a-3", "a-1")]),
    issue("a-4", priority=3, updated_at=SW_FRESH, dependencies=[dep("a-4", "a-2", kind="related")]),
    issue("a-5", status="in_progress", updated_at=SW_FRESH),
    issue("a-6", priority=2, labels=["a"], updated_at=SW_FRESH, assignee="FreshBot"),
    issue("a-7", priority=2, labels=["a"], updated_at=SW_STALE, assignee="   "),
    issue("a-8", priority=0, issue_type="feature", updated_at=SW_FRESH),
    issue("a-9", priority=4, issue_type="chore", updated_at=SW_FRESH),
    issue("a-10", status="open", defer_until="2026-10-01T00:00:00Z", updated_at=SW_FRESH),
    issue("a-11", status="open", pinned=True, updated_at=SW_FRESH),
    issue("a-12", status="open", is_template=True, updated_at=SW_FRESH),
    issue("a-13", status="open", ephemeral=True, updated_at=SW_FRESH),
)
SW_SCHED_MANY_DEPS = jsonl(
    issue("a-0", priority=2),
    *(issue(f"a-{i}", priority=2, dependencies=[dep(f"a-{i}", "a-0")]) for i in range(1, 13))
)
SW_SCHED_DOMAINS = jsonl(
    *(issue(f"a-{i}", priority=2, labels=["hot"]) for i in range(1, 8))
)

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_sched_{how}", SW_SCHED, ["scheduler", *words])
    case(f"swarmed_sched_{how}_empty", "", ["scheduler", *words])
    case(f"swarmed_sched_{how}_one", ONE, ["scheduler", *words])
    case(f"swarmed_sched_{how}_limit", SW_SCHED, ["scheduler", "--limit", "2", "--candidate-limit", "4", *words])
    case(f"swarmed_sched_{how}_no_db", SW_SCHED, ["scheduler", "--no-db", *words])
    case(f"swarmed_sched_{how}_quiet", SW_SCHED, ["scheduler", "-q", *words])
    case(f"swarmed_sched_{how}_clock_frac", SW_SCHED, ["@clock=1790000000.5", "scheduler", *words])
    case(f"swarmed_sched_{how}_bad_line", ONE + "{\n", ["scheduler", *words])
    case(f"swarmed_sched_{how}_dirty_db", stored("dirty", ONE), ["@bundle", "scheduler", *words])

case("swarmed_sched_alias_robot", SW_SCHED, ["schedule", "--robot"])
case("swarmed_sched_format_json", SW_SCHED, ["scheduler", "--format", "json"])
case("swarmed_sched_format_text", SW_SCHED, ["scheduler", "--format", "text"])
case("swarmed_sched_cand_0", SW_SCHED, ["scheduler", "--candidate-limit", "0", "--json"])
case("swarmed_sched_hours_0", SW_SCHED, ["scheduler", "--stale-claim-hours", "0", "--json"])
case("swarmed_sched_hours_max", ONE, ["scheduler", "--stale-claim-hours=9223372036854775807", "--json"])
case("swarmed_sched_hours_neg", ONE, ["scheduler", "--stale-claim-hours=-1", "--json"])
case("swarmed_sched_hours_neg_q", ONE, ["scheduler", "--stale-claim-hours=-1", "-q"])
case("swarmed_sched_hours_neg_sep", ONE, ["scheduler", "--stale-claim-hours", "-1", "--json"])
case("swarmed_sched_many_deps", SW_SCHED_MANY_DEPS, ["scheduler", "--json"])
case("swarmed_sched_domains", SW_SCHED_DOMAINS, ["scheduler", "--json"])
case("swarmed_sched_env_json", SW_SCHED, ["@BR_OUTPUT_FORMAT=json", "scheduler"])
case("swarmed_sched_env_json_q", SW_SCHED, ["@BR_OUTPUT_FORMAT=json", "scheduler", "-q"])
case("swarmed_sched_env_toon_q", SW_SCHED, ["@BR_OUTPUT_FORMAT=toon", "scheduler", "-q"])
case("swarmed_sched_tty", SW_SCHED, ["@tty", "scheduler"])
case("swarmed_sched_format_toon", SW_SCHED, ["scheduler", "--format", "toon"])
case("swarmed_sched_env_toon", SW_SCHED, ["@BR_OUTPUT_FORMAT=toon", "scheduler"])
case("swarmed_sched_cli_word", ONE, ["scheduler", "extra", "--json"])

# ---- S30.7 - S30.8: capacity
SW_POLICY = """workflow:
  statuses: [open, in_progress, closed]
  capacity:
    statuses:
      in_progress:
        hard: 1
    exemptions:
      providers:
        - operator
"""

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_cap_list_{how}_empty", ONE, ["capacity", "exemptions", *words])
    case(f"swarmed_cap_list_{how}_id", ONE, ["capacity", "exemptions", "a-1", *words])
    case(f"swarmed_cap_list_{how}_id_hist", ONE, ["capacity", "exemptions", "a-1", "--history", *words])
    case(f"swarmed_cap_list_{how}_rich", stored("rich_elsewhere", None), ["@bundle", "capacity", "exemptions", *words])
    case(f"swarmed_cap_list_{how}_rich_hist", stored("rich_elsewhere", None),
         ["@bundle", "capacity", "exemptions", "a-1", "--history", *words])
    case(f"swarmed_cap_list_{how}_rich_other_id", stored("rich_elsewhere", None),
         ["@bundle", "capacity", "exemptions", "a-2", "--history", *words])
    case(f"swarmed_cap_list_{how}_no_db", stored("rich_elsewhere", None),
         ["@bundle", "capacity", "exemptions", "--no-db", *words])
    case(f"swarmed_cap_list_{how}_quiet", ONE, ["capacity", "exemptions", "-q", *words])

case("swarmed_cap_list_robot", ONE, ["capacity", "exemptions", "--robot"])
case("swarmed_cap_list_robot_q", ONE, ["capacity", "exemptions", "-q", "--robot"])
case("swarmed_cap_list_upper_id", ONE, ["capacity", "exemptions", "A-1", "--json"])
case("swarmed_cap_list_missing_id", ONE, ["capacity", "exemptions", "a-9", "--json"])
case("swarmed_cap_list_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "capacity", "exemptions"])
case("swarmed_cap_list_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "capacity", "exemptions"])
case("swarmed_cap_list_tty", ONE, ["@tty", "capacity", "exemptions"])

# Mutating capacity commands: failure paths (same locks) + policy path (DISC-055)
case("swarmed_cap_exempt_no_policy", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--json"])
case("swarmed_cap_exempt_no_db", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--no-db", "--json"])
case("swarmed_cap_exempt_no_flag", ONE,
     ["capacity", "exempt", "a-1", "--provider", "operator", "--reason", "r", "--json"])
case("swarmed_cap_exempt_bad_exp", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "bogus", "--json"])
case("swarmed_cap_exempt_exp_rel", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "+7d", "--json"])
case("swarmed_cap_exempt_exp_date", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "2026-10-01", "--json"])
case("swarmed_cap_exempt_exp_kw", ONE,
     ["capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "tomorrow", "--json"])
case("swarmed_cap_exempt_policy", bundle(**{"issues.jsonl": ONE, "policy.yaml": SW_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r", "--expires", "+7d", "--json"])
case("swarmed_cap_exempt_policy_text", bundle(**{"issues.jsonl": ONE, "policy.yaml": SW_POLICY}),
     ["@bundle", "capacity", "exempt", "a-1", "--status", "in_progress", "--provider", "operator", "--reason", "r"])
case("swarmed_cap_renew_no_policy", ONE,
     ["capacity", "renew", "a-1", "--group", "g", "--provider", "operator", "--json"])
case("swarmed_cap_renew_bad_exp", ONE,
     ["capacity", "renew", "a-1", "--status", "in_progress", "--provider", "operator", "--expires", "bogus", "--json"])
case("swarmed_cap_revoke_no_policy", ONE,
     ["capacity", "revoke", "a-1", "--status", "in_progress", "--provider", "operator", "--json"])
case("swarmed_cap_cli_conflict", ONE,
     ["capacity", "exempt", "a-1", "--status", "open", "--group", "g", "--provider", "p", "--reason", "r"])
case("swarmed_cap_cli_no_provider", ONE,
     ["capacity", "exempt", "a-1", "--status", "open", "--reason", "r"])
case("swarmed_cap_cli_no_sub", ONE, ["capacity", "--json"])

# ---- S30.9: audit log
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_alog_{how}_empty", ONE, ["audit", "log", "a-1", *words])
    case(f"swarmed_alog_{how}_dirty", stored("dirty", ONE), ["@bundle", "audit", "log", "a-1", *words])
    case(f"swarmed_alog_{how}_rich", stored("rich_elsewhere", None), ["@bundle", "audit", "log", "a-1", *words])
    case(f"swarmed_alog_{how}_lived", stored("lived_dirty", None), ["@bundle", "audit", "log", "a-1", *words])
    case(f"swarmed_alog_{how}_closed", stored("closed", None), ["@bundle", "audit", "log", "a-1", *words])
    case(f"swarmed_alog_{how}_no_db", stored("dirty", ONE), ["@bundle", "audit", "log", "a-1", "--no-db", *words])
    case(f"swarmed_alog_{how}_quiet", ONE, ["audit", "log", "a-1", "-q", *words])

case("swarmed_alog_upper", ONE, ["audit", "log", "A-1", "--json"])
case("swarmed_alog_missing", ONE, ["audit", "log", "a-9", "--json"])
case("swarmed_alog_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "audit", "log", "a-1"])
case("swarmed_alog_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "audit", "log", "a-1"])
case("swarmed_alog_tty", ONE, ["@tty", "audit", "log", "a-1"])
case("swarmed_alog_cli_no_id", ONE, ["audit", "log", "--json"])

# ---- S30.10: audit summary
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_asum_{how}_empty", ONE, ["audit", "summary", *words])
    case(f"swarmed_asum_{how}_dirty", stored("dirty", ONE), ["@bundle", "audit", "summary", *words])
    case(f"swarmed_asum_{how}_lived", stored("lived_dirty", None), ["@bundle", "audit", "summary", *words])
    case(f"swarmed_asum_{how}_closed", stored("closed", None), ["@bundle", "audit", "summary", *words])
    case(f"swarmed_asum_{how}_days0", stored("dirty", ONE), ["@bundle", "audit", "summary", "--days", "0", *words])
    case(f"swarmed_asum_{how}_days7", ONE, ["audit", "summary", "--days", "7", *words])
    case(f"swarmed_asum_{how}_no_db", stored("dirty", ONE), ["@bundle", "audit", "summary", "--no-db", *words])
    case(f"swarmed_asum_{how}_quiet", ONE, ["audit", "summary", "-q", *words])

case("swarmed_asum_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", "audit", "summary"])
case("swarmed_asum_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", "audit", "summary"])
case("swarmed_asum_tty", ONE, ["@tty", "audit", "summary"])
case("swarmed_asum_cli_bad_days", ONE, ["audit", "summary", "--days", "-1", "--json"])

# ---- S30.11: audit record
SW_AREC_FULL = json.dumps({
    "id": "int-fixed-1", "kind": "  tool_call  ", "created_at": "2025-01-02T03:04:05+02:00",
    "actor": "ignored", "issue_id": "a-1", "model": "m1", "prompt": "p", "response": "r",
    "error": "e", "tool_name": "t", "exit_code": -1, "parent_id": "int-0", "label": "ok",
    "reason": "why", "extra": {"z": 1, "a": [True, False, None, "hi"]}
}, separators=(",", ":"))
SW_AREC_MIN = json.dumps({"id": "int-fixed-2", "kind": "llm_call"}, separators=(",", ":"))

for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_arec_{how}_min", ONE, [f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", *words])
    case(f"swarmed_arec_{how}_full", ONE, [f"@stdin={SW_AREC_FULL}", "audit", "record", "--stdin", *words])
    case(f"swarmed_arec_{how}_no_db", ONE, [f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", "--no-db", *words])
    case(f"swarmed_arec_{how}_quiet", ONE, [f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", "-q", *words])
    case(f"swarmed_arec_{how}_clock_frac", ONE, ["@clock=1790000000.25", f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", *words])

case("swarmed_arec_actor_env", ONE, ["@BD_ACTOR=bob", f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", "--json"])
case("swarmed_arec_actor_cli", ONE, [f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", "--actor", "carol", "--json"])
case("swarmed_arec_append", bundle(**{"issues.jsonl": ONE, "interactions.jsonl": '{"id":"int-0","kind":"x"}\n'}),
     ["@bundle", f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin", "--json"])
case("swarmed_arec_nulls_unknown", ONE,
     ['@stdin={"id":"int-3","kind":"llm_call","extra":null,"issue_id":null,"exit_code":null,"unknown_key":9}',
      "audit", "record", "--stdin", "--json"])
case("swarmed_arec_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin"])
case("swarmed_arec_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", f"@stdin={SW_AREC_MIN}", "audit", "record", "--stdin"])
case("swarmed_arec_err_no_kind", ONE, ["audit", "record", "--json"])
case("swarmed_arec_err_blank_kind", ONE, ["audit", "record", "--kind", "   ", "--json"])
case("swarmed_arec_err_empty_stdin", ONE, ["@stdin=", "audit", "record", "--stdin", "--json"])
case("swarmed_arec_err_bad_stdin", ONE, ["@stdin={bad", "audit", "record", "--stdin", "--json"])
case("swarmed_arec_err_stdin_blank_kind", ONE, ['@stdin={"id":"int-1","kind":"  "}', "audit", "record", "--stdin", "--json"])
case("swarmed_arec_err_no_db", ONE, ["audit", "record", "--no-db", "--json"])
case("swarmed_arec_cli_bad_exit", ONE, ["audit", "record", "--kind", "x", "--exit-code", "nope"])

# ---- S30.12: audit coordination
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"swarmed_acoord_{how}_empty", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", *words])
    case(f"swarmed_acoord_{how}_array", ONE, ["@stdin=[]", "audit", "coordination", "--stdin", *words])
    case(f"swarmed_acoord_{how}_jsonl", ONE, ['@stdin={"claims":[]}\n\n{"claims":[]}\n', "audit", "coordination", "--stdin", *words])
    case(f"swarmed_acoord_{how}_quiet", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "-q", *words])

case("swarmed_acoord_norm1", ONE, ['@stdin={"b":2,"claims":[],"a":{"d":4,"c":3}}', "audit", "coordination", "--stdin", "--json"])
case("swarmed_acoord_norm2", ONE, ['@stdin={"a":{"c":3,"d":4},"claims":[],"b":2}', "audit", "coordination", "--stdin", "--json"])
case("swarmed_acoord_no_db", ONE, ['@stdin={"claims":[]}', "audit", "coordination", "--stdin", "--no-db", "--json"])
case("swarmed_acoord_env_json", ONE, ["@BR_OUTPUT_FORMAT=json", '@stdin={"claims":[]}', "audit", "coordination", "--stdin"])
case("swarmed_acoord_toon", ONE, ["@BR_OUTPUT_FORMAT=toon", '@stdin={"claims":[]}', "audit", "coordination", "--stdin"])
case("swarmed_acoord_err_no_stdin", ONE, ["audit", "coordination", "--json"])
case("swarmed_acoord_err_empty", ONE, ["@stdin=", "audit", "coordination", "--stdin", "--json"])
case("swarmed_acoord_err_bad_json", ONE, ["@stdin={", "audit", "coordination", "--stdin", "--json"])
case("swarmed_acoord_err_shape", ONE, ['@stdin={"other":1}', "audit", "coordination", "--stdin", "--json"])
case("swarmed_acoord_err_bad_claim", ONE,
     ['@stdin={"claims":[{"issue":{"id":"a-1"},"assessment":{"classification":"fresh"}}]}',
      "audit", "coordination", "--stdin", "--json"])

# ---- S30.13: audit label
case("swarmed_alabel_err_no_label", ONE, ["audit", "label", "int-1", "--json"])
case("swarmed_alabel_err_blank_label", ONE, ["audit", "label", "int-1", "--label", "   ", "--json"])
case("swarmed_alabel_err_blank_id", ONE, ["audit", "label", "   ", "--label", "good", "--json"])
case("swarmed_alabel_err_no_file", ONE, ["audit", "label", "int-1", "--label", "good", "--json"])
case("swarmed_alabel_err_missing", bundle(**{"issues.jsonl": ONE, "interactions.jsonl": '{"id":"int-0","kind":"x"}\n'}),
     ["@bundle", "audit", "label", "int-1", "--label", "good", "--json"])
case("swarmed_alabel_err_no_db", ONE, ["audit", "label", "int-1", "--label", "good", "--no-db", "--json"])
case("swarmed_alabel_cli_no_id", ONE, ["audit", "label", "--label", "good", "--json"])
case("swarmed_audit_cli_no_sub", ONE, ["audit", "--json"])
