# Probe batch 3: double-rounding 138/5, 23.99h, Kelvin sign, env combos, --no-activity + --activity, updated_at < created_at in stale, priority edge cases.

import datetime

def closed_h(id_, secs):
    base = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
    end = base + datetime.timedelta(seconds=secs)
    c = "2026-01-01T00:00:00Z"
    cl = end.strftime("%Y-%m-%dT%H:%M:%SZ")
    return issue(id_, status="closed", created_at=c, updated_at=cl, closed_at=cl)

# 1. Double-rounding: 138 / 5 = 27.6, 27.6 / 24.0 = 1.1500000000000001 -> 1.2 days (whereas 138 / 120 = 1.1499999999999999 -> 1.1!)
case("t_dbl_round_text", jsonl(closed_h("a-1", 138*3600), *(closed_h(f"a-{i}", 0) for i in range(2, 6))), ["stats"])
case("t_dbl_round_json", jsonl(closed_h("a-1", 138*3600), *(closed_h(f"a-{i}", 0) for i in range(2, 6))), ["stats", "--json"])
# 23.99 hours (< 24.0, prints "24.0 hours"!)
case("t_2399_text", jsonl(closed_h("a-1", 2399*3600), *(closed_h(f"a-{i}", 0) for i in range(2, 101))), ["stats"])
# 1/10000 -> 0.0001 vs 1e-4? Wait: 100 issues with 1h is 0.01; let's check 1/1000? Let's do 1/2000 (not too huge, 2000 lines ~200KB)
# Actually let's check 1/100 = 0.01, 1/1000 = 0.001 first (fast)
case("t_small_1_1000", jsonl(closed_h("a-1", 3600), *(closed_h(f"a-{i}", 0) for i in range(2, 1001))), ["stats", "--json"])

# 2. stats options & env combos
case("t_act_both", ONE, ["stats", "--activity", "--no-activity", "--json"])
case("t_env_toon_fmt_json", ONE, ["@BR_OUTPUT_FORMAT=toon", "stats", "--format", "json"])
case("t_env_tdf_json", ONE, ["@TOON_DEFAULT_FORMAT=json", "stats"])
case("t_env_bogus_tdf_json", ONE, ["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=json", "stats"])
case("t_env_csv", ONE, ["@BR_OUTPUT_FORMAT=csv", "stats"])
case("t_env_plain", ONE, ["@BR_OUTPUT_FORMAT=plain", "stats"])
case("t_env_tdf_toon_cnt", ONE, ["@TOON_DEFAULT_FORMAT=toon", "count"])
case("t_env_tdf_json_cnt", ONE, ["@TOON_DEFAULT_FORMAT=json", "count"])
case("t_env_tdf_json_stale", ONE, ["@TOON_DEFAULT_FORMAT=json", "stale"])
case("t_env_br_text_tdf_json", ONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=json", "stats"])
case("t_env_br_text_tdf_toon", ONE, ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "count"])

# 3. Unicode Kelvin sign & whitespace in count & stale
KELVIN = jsonl(issue("a-1", status="blocked", issue_type="task", updated_at="2026-07-01T00:00:00Z"),
               issue("a-2", status="open", issue_type="bug", updated_at="2026-07-01T00:00:00Z"))
case("t_cnt_kelvin_status", KELVIN, ["count", "--status", "bloc\u212aed", "--json"])
case("t_cnt_kelvin_type", KELVIN, ["count", "--type", "tas\u212a", "--json"])
case("t_cnt_nbsp_status", KELVIN, ["count", "--status", "\u00a0open\u00a0", "--json"])
case("t_cnt_nbsp_prio", KELVIN, ["count", "--priority", "\u00a0p2\u00a0", "--json"])
case("t_stale_kelvin_status", KELVIN, ["stale", "--status", "bloc\u212aed", "--json"])

# 4. Priority edge cases
case("t_prio_p_space_0", ONE, ["count", "--priority", "p 0", "--json"])
case("t_prio_00", ONE, ["count", "--priority", "00", "--json"])
case("t_prio_1_1", ONE, ["count", "--priority", "1-1", "--json"])
case("t_prio_0_1_2", ONE, ["count", "--priority", "0-1-2", "--json"])
case("t_prio_dash", ONE, ["count", "--priority", "-", "--json"])
case("t_prio_empty_comma", ONE, ["count", "--priority", " , , ", "--json"])

# 5. stale updated_at < created_at repair
REPAIR = jsonl(issue("r-1", created_at="2026-09-20T00:00:00Z", updated_at="2026-07-01T00:00:00Z"))
case("t_stale_repaired_30", REPAIR, ["stale", "--json"])
case("t_stale_repaired_0", REPAIR, ["stale", "--days", "0", "--json"])
case("t_stale_repaired_0_t", REPAIR, ["stale", "--days", "0"])

# 6. stats with real git repo? Test --no-activity vs default when .git/HEAD is a file vs dir, and also test status alias with all options
case("t_status_by_label", jsonl(issue("a-1", labels=["b", "a"])), ["status", "--by-label", "--robot"])
case("t_status_no_act", ONE, ["status", "--no-activity", "--format", "text"])
case("t_stats_stats_flag", ONE, ["stats", "--stats", "--json"])
case("t_stats_stats_text", ONE, ["stats", "--stats"])
