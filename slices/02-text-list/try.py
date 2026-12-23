# Probe list --limit near i64::MAX and u64::MAX in text, csv, json, and also ready/blocked with large limits & fractional clock, and two errors in one input.

case("t3_list_lim_i64max_text", ONE, ["list", "--limit", "9223372036854775807"])
case("t3_list_lim_i64max_m1_text", ONE, ["list", "--limit", "9223372036854775806"])
case("t3_list_lim_i64max_csv", ONE, ["list", "--format", "csv", "--limit", "9223372036854775807"])
case("t3_list_lim_i64max_m1_csv", ONE, ["list", "--format", "csv", "--limit", "9223372036854775806"])
case("t3_list_lim_u64max_text", ONE, ["list", "--limit", "18446744073709551615"])
case("t3_list_lim_i64max_json", ONE, ["list", "--json", "--limit", "9223372036854775807"])
case("t3_list_lim_u64max_json", ONE, ["list", "--json", "--limit", "18446744073709551615"])
case("t3_ready_lim_u64max_text", ONE, ["ready", "--limit", "18446744073709551615"])
case("t3_blocked_lim_u64max_text", ONE, ["blocked", "--limit", "18446744073709551615"])
# Fractional clock on ready text: defer_until at 1790000001 (2026-09-21T14:13:21Z)
DEF = jsonl(issue("a-1", title="Defer edge", defer_until="2026-09-21T14:13:21Z"))
case("t3_ready_clock_before", DEF, ["@clock=1790000000.4", "ready"])
case("t3_ready_clock_after", DEF, ["@clock=1790000000.6", "ready"])
# Two errors / precedence checks:
case("t3_list_bad_status_and_fields_json", ONE, ["list", "-s", "bogus", "--fields", "bogus", "--json"])
case("t3_list_bad_status_and_tty", ONE, ["@tty", "list", "-s", "bogus"])
case("t3_search_empty_and_tty", ONE, ["@tty", "search", "   "])
case("t3_list_bad_line_and_tty", ONE + "{\n", ["@tty", "list"])
case("t3_list_bad_status_quiet", ONE, ["list", "-s", "bogus", "-q"])
case("t3_search_empty_quiet", ONE, ["search", "   ", "-q"])
case("t3_list_env_json_format_csv", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--format", "csv"])
case("t3_list_env_toon_format_csv", ONE, ["@BR_OUTPUT_FORMAT=toon", "list", "--format", "csv"])
case("t3_list_env_csv_quiet", ONE, ["@BR_OUTPUT_FORMAT=csv", "list", "-q"])
case("t3_list_env_json_fields", ONE, ["@BR_OUTPUT_FORMAT=json", "list", "--fields", "id"])
case("t3_list_no_db_text", ONE, ["list", "--no-db"])
case("t3_list_no_db_long", ONE, ["list", "--no-db", "--long"])
case("t3_blocked_wrap_short_wide", jsonl(
    issue("a-1", title="Blocker"),
    issue("a-2", title="café 漢字", dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--wrap"])
# Also check blocked --detailed when blocker has custom status or control chars in title
case("t3_blocked_det_ctrl", jsonl(
    issue("a-1", title="blk\x07\x1b[31m\nend", status="review", priority=0),
    issue("a-2", title="child\x07title", dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--detailed"])
# Check blocked --wrap when issue has long ASCII title and non-ASCII blocker title (without --detailed!)
case("t3_blocked_wrap_nodet_wide_blk", jsonl(
    issue("a-1", title="漢" * 60),
    issue("a-2", title="short ascii", dependencies=[dep("a-2", "a-1")]),
), ["blocked", "--wrap"])
# Check list --long and --pretty when due_at or defer_until has non-zero time & offset, and when updated_at < created_at
case("t3_list_long_upd_before_cr", jsonl(
    issue("a-1", title="upd<cr", created_at="2026-05-10T12:00:00Z", updated_at="2026-05-01T12:00:00Z"),
), ["list", "--long"])
# Check list --format csv when fields has duplicate or unicode whitespace around comma
case("t3_csv_fields_uwhite", ONE, ["list", "--format", "csv", "--fields", "\u3000id\u00a0,\ttitle\n"])
# Check list --format text --fields with valid/invalid and --json
case("t3_list_no_db_csv_all", jsonl(
    issue("a-1", title="T", labels=["x"], description="d", notes="n", assignee="al", owner="ow",
          external_ref="ref1", due_at="2026-05-06T00:00:00Z", defer_until="2026-06-07T00:00:00Z"),
), ["list", "--no-db", "--format", "csv", "--fields",
    "id,title,description,status,priority,issue_type,assignee,owner,created_at,updated_at,closed_at,due_at,defer_until,notes,external_ref"])
