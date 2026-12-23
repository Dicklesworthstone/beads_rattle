# Slice 27-edge-num (round 2): edge numbers, dates, nesting, comments, metadata, cycles, clock, agent-context.
E_BIG = (1 << 63) - 1
E_F64_LIM = ((1 << 54) - 1) * (1 << 970)
E_PAIR = jsonl(issue("a-1"), issue("a-2"))

# ---- DISC-006: comment revision ignored
case("edgenm_rev_int", jsonl(issue("a-1", comments=[comment("a-1", revision=7)])), ["show", "a-1", "--json"])
case("edgenm_rev_obj_text", jsonl(issue("a-1", comments=[comment("a-1", revision={"bad": [1, 2]})])), ["comments", "a-1"])

# ---- DISC-002: unbounded depth on ignored JSON fields, depth 127 cap on metadata & agent-context
case("edgenm_deep_obj", raw('"zz":' + '{"a":' * 200 + '1' + '}' * 200))
case("edgenm_deep_dep", raw('"dependencies":[{"issue_id":"a-1","depends_on_id":"a-2","type":"blocks","created_at":"%s","zz":%s}]' % (T, "[" * 200 + "]" * 200)))
case("edgenm_deep_comment", raw('"comments":[{"id":1,"issue_id":"a-1","author":"me","text":"hi","created_at":"%s","zz":%s}]' % (T, "[" * 200 + "]" * 200)))
case("edgenm_deep_meta_127", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="[" * 127 + "]" * 127)])))
case("edgenm_deep_meta_128", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="[" * 128 + "]" * 128)])))
case("edgenm_deep_ctx_127", ONE, ["update", "a-1", "--agent-context", "[" * 127 + "]" * 127, "--json"])
case("edgenm_deep_ctx_128", ONE, ["update", "a-1", "--agent-context", "[" * 128 + "]" * 128, "--json"])

# ---- DISC-011: comments with id <= 0
case("edgenm_c0_diff_show", jsonl(issue("a-1", comments=[comment("a-1", id=0, text="a"), comment("a-1", id=0, text="b")])), ["show", "a-1", "--json"])
case("edgenm_c0_same_show", jsonl(issue("a-1", comments=[comment("a-1", id=0, text="a"), comment("a-1", id=0, text="a")])), ["show", "a-1", "--json"])
case("edgenm_cneg_diff_show", jsonl(issue("a-1", comments=[comment("a-1", id=-5, text="a"), comment("a-1", id=-5, text="b")])), ["show", "a-1", "--json"])
case("edgenm_cneg_ids_same_body", jsonl(issue("a-1", comments=[comment("a-1", id=-5, text="a"), comment("a-1", id=-6, text="a")])), ["show", "a-1", "--json"])
case("edgenm_c0_then_c1", jsonl(issue("a-1", comments=[comment("a-1", id=0, text="a"), comment("a-1", id=1, text="b")])), ["comments", "a-1"])
case("edgenm_cpos_dup_bad", jsonl(issue("a-1", comments=[comment("a-1", id=1, text="a"), comment("a-1", id=1, text="b")])))

# ---- DISC-014: comment IDs up to 2^63 - 1 and overflow on allocation
case("edgenm_big_show", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["show", "a-1", "--json"])
case("edgenm_big_text", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["comments", "a-1"])
case("edgenm_big_then_zero", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)]), issue("a-2", comments=[comment("a-2", id=0)])))
case("edgenm_big_same_zero", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG), comment("a-1", id=0, text="b")])))
case("edgenm_zero_then_big", jsonl(issue("a-1", comments=[comment("a-1", id=0, text="a"), comment("a-1", id=E_BIG, text="b")])), ["show", "a-1", "--json"])
case("edgenm_big_wisp_ok", jsonl(issue("a-wisp-1", comments=[comment("a-wisp-1", id=E_BIG)]), issue("a-2", comments=[comment("a-2", id=E_BIG)])), ["show", "a-2", "--json"])
case("edgenm_big_add_fail", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["comments", "add", "a-1", "hi", "--json"])
case("edgenm_big_m1_add_ok", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG - 1)])), ["comments", "add", "a-1", "hi", "--json"])
case("edgenm_big_upd_tc_fail", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["update", "a-1", "-s", "in_progress", "--transition-comment", "hi", "--json"])
case("edgenm_big_defer_tc_fail", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["defer", "a-1", "--transition-comment", "hi", "--json"])
case("edgenm_big_close_ok", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["close", "a-1", "-r", "why", "--json"])
case("edgenm_big_close_tc_fail", jsonl(issue("a-1", comments=[comment("a-1", id=E_BIG)])), ["close", "a-1", "--transition-comment", "hi", "--json"])
case("edgenm_big_reopen_r_fail", jsonl(issue("a-1", status="closed", closed_at=T, comments=[comment("a-1", id=E_BIG)])), ["reopen", "a-1", "-r", "why", "--json"])
case("edgenm_big_reopen_ok", jsonl(issue("a-1", status="closed", closed_at=T, comments=[comment("a-1", id=E_BIG)])), ["reopen", "a-1", "--json"])

# ---- DISC-010: metadata f64 boundary & duplicate dep dropped before metadata check
case("edgenm_meta_lim_m1", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata=str(E_F64_LIM - 1))])))
case("edgenm_meta_lim_eq", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata=str(E_F64_LIM))])))
case("edgenm_meta_neg_lim_m1", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="-" + str(E_F64_LIM - 1))])))
case("edgenm_meta_neg_lim_eq", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="-" + str(E_F64_LIM))])))
case("edgenm_meta_0e_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="0e99999999999999999999")])))
case("edgenm_meta_1e_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="1e99999999999999999999")])))
case("edgenm_meta_1em_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="1e-99999999999999999999")])))
case("edgenm_meta_frac_500", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="0." + "0" * 499 + "1e500")])))
case("edgenm_meta_link_over", E_PAIR, ["dep", "add", "a-1", "a-2", "--metadata", "1e309", "--json"])
case("edgenm_meta_link_ok_text", E_PAIR, ["dep", "add", "a-1", "a-2", "--metadata", '{"v":1.5e2}'])
case("edgenm_meta_dup_winner_bad", jsonl(
    issue("a-1", dependencies=[
        dep("a-1", "a-2", created_at="2026-01-02T03:04:05Z", metadata="{}"),
        dep("a-1", "a-2", created_at="2026-01-03T00:00:00Z", metadata="{"),
    ]), issue("a-2")))
case("edgenm_meta_dup_tie_first_bad", jsonl(
    issue("a-1", dependencies=[
        dep("a-1", "a-2", created_at="2026-01-02T03:04:05Z", metadata="{"),
        dep("a-1", "a-2", created_at="2026-01-02T03:04:05Z", metadata="{}"),
    ]), issue("a-2")))

# ---- DISC-004: chrono lenient dates, leap second :60, short calendar dates
for name, dt in (
    ("yr1", "1-01-02T03:04:05Z"),
    ("yr3", "999-01-02T03:04:05Z"),
    ("yr_plus0", "+0000-01-02T03:04:05Z"),
    ("yr_neg0", "-0000-01-02T03:04:05Z"),
    ("yr_plus5", "+00001-01-02T03:04:05Z"),
    ("yr_5zero_bad", "00001-01-02T03:04:05Z"),
    ("ws_around", "\t 2026-01-02T03:04:05Z \n"),
    ("t_tab", "2026-01-02T\t03:04:05Z"),
    ("sp_tab", "2026-01-02 \t03:04:05Z"),
    ("sp_t_bad", "2026-01-02 T03:04:05Z"),
    ("utc_mix", "2026-01-02T03:04:05UtC"),
    ("sp_off_short", "2026-01-02T03:04:05 +0530"),
    ("uminus_short", "2026-01-02T03:04:05\u22120530"),
    ("off_2400_bad", "2026-01-02T03:04:05+2400"),
    ("leap_end", "9999-12-31T23:59:60Z"),
    ("leap_off", "2026-01-02T03:04:60+05:30"),
    ("leap_999", "2026-01-02T23:59:60.999999999Z"),
):
    case("edgenm_dt_" + name, jsonl(issue("a-1", created_at=dt, updated_at="9999-12-31T23:59:60Z")))

case("edgenm_dt_leap_vs_59", jsonl(issue("a-1", created_at="2026-01-02T23:59:60Z", updated_at="2026-01-02T23:59:59.999999999Z")))
case("edgenm_dt_leap_closed_59", jsonl(issue("a-1", status="closed", created_at="2026-01-02T23:59:60Z", updated_at="2026-01-03T00:00:00Z", closed_at="2026-01-02T23:59:59.999999999Z")))
case("edgenm_dt_leap_defer_ready", jsonl(issue("a-1", defer_until="2026-01-02T23:59:60Z")), ["@clock=2000000000.0", "ready", "--json"])
case("edgenm_dt_leap_show_text", jsonl(issue("a-1", created_at="2026-01-02T23:59:60.5Z", updated_at="2026-01-03T00:00:00Z")), ["show", "a-1"])
case("edgenm_dt_defer_cli_leap", ONE, ["defer", "a-1", "--until=2026-01-02T23:59:60Z", "--json"])
case("edgenm_dt_defer_cli_short_yr", ONE, ["defer", "a-1", "--until=99-1-5", "--json"])
case("edgenm_dt_defer_cli_plus_yr", ONE, ["defer", "a-1", "--until=+2027-01-05", "--json"])
case("edgenm_dt_defer_cli_5z_bad", ONE, ["defer", "a-1", "--until=00001-01-05", "--json"])
case("edgenm_dt_due_cli_leap", ONE, ["update", "a-1", "--due=2026-01-02T23:59:60Z", "--json"])
case("edgenm_dt_due_cli_short_off_bad", ONE, ["update", "a-1", "--due=2027-01-05T03:04:05+0530", "--json"])
case("edgenm_dt_due_cli_plus_yr", ONE, ["update", "a-1", "--due=+2027-01-05", "--json"])
case("edgenm_dt_chg_short", ONE, ["changelog", "--since=2026-1-5", "--json"])

# ---- DISC-030: ready clock outside 2014..2106 at exact nanosecond boundaries
case("edgenm_clk_2013_before", jsonl(issue("a-1", defer_until="2013-09-24T05:20:01Z")), ["@clock=1380000000.999513983", "ready", "--json"])
case("edgenm_clk_2013_from", jsonl(issue("a-1", defer_until="2013-09-24T05:20:01Z")), ["@clock=1380000000.999513984", "ready", "--json"])
case("edgenm_clk_2107_before", jsonl(issue("a-1", defer_until="2107-03-19T17:46:41Z")), ["@clock=4330000000.999486446", "ready", "--json"])
case("edgenm_clk_2107_from", jsonl(issue("a-1", defer_until="2107-03-19T17:46:41Z")), ["@clock=4330000000.999486447", "ready", "--json"])
case("edgenm_clk_1970_from", jsonl(issue("a-1", defer_until="1970-01-01T00:00:01Z")), ["@clock=0.9995", "ready", "--json"])
case("edgenm_clk_1970_eod", jsonl(issue("a-1", defer_until="1970-01-02T00:00:00Z")), ["@clock=86399.9996", "ready", "--json"])
case("edgenm_clk_2200_from", jsonl(issue("a-1", defer_until="2200-01-01T00:00:01Z")), ["@clock=7258118400.9995", "ready", "--json"])

# ---- DISC-032: 500-hop cycle limit (update --parent too)
E_CHAIN_501 = jsonl(*(
    issue(f"a-{i}", dependencies=([dep(f"a-{i}", f"a-{i + 1}")] if i < 501 else []))
    for i in range(1, 502)
))
E_CHAIN_502 = jsonl(*(
    issue(f"a-{i}", dependencies=([dep(f"a-{i}", f"a-{i + 1}")] if i < 502 else []))
    for i in range(1, 503)
))
case("edgenm_parent_ring_501", E_CHAIN_501, ["update", "a-1", "--parent", "a-501", "--json"])
case("edgenm_parent_ring_502", E_CHAIN_502, ["update", "a-1", "--parent", "a-502", "--json"])

# ---- DISC-057: --agent-context floats, exponents, -0, huge ints, and YAML
for name, val in (
    ("zero_f", "0.0"),
    ("neg_zero_f", "-0.0"),
    ("e15", "1e15"),
    ("e16", "1e16"),
    ("em5", "1e-5"),
    ("em6", "1e-6"),
    ("u64_over", "18446744073709551616"),
    ("i64_under", "-9223372036854775809"),
    ("underflow", "1e-400"),
    ("neg_underflow", "-1e-400"),
    ("overflow", "1e400"),
    ("subnorm", "5e-324"),
    ("tie_even", "9007199254740993.0"),
    ("lim_m1", str(E_F64_LIM - 1)),
    ("lim_eq", str(E_F64_LIM)),
):
    case("edgenm_ctx_" + name, ONE, ["update", "a-1", "--agent-context=" + val, "--json"])

case("edgenm_ctx_float_text", ONE, ["update", "a-1", "--agent-context", '{"a":1.5,"b":-0,"c":1e-6}'])

for name, yml in (
    ("anchor_scalar", "a: &x 42\nb: *x\n"),
    ("anchor_seq", "a: &x\n  - 1\n  - 2\nb: *x\n"),
    ("merge_key", "base: &b\n  k: 1\nchild:\n  <<: *b\n  m: 2\n"),
    ("seq_map", "items:\n  - a: 1\n    b: 2\n  - a: 3\n"),
    ("block_lit", "s: |\n  hello\n  world\n"),
    ("block_fold", "s: >\n  hello\n  world\n"),
    ("float", "f: 1.5\ne: 1e2\nz: -0.0\n"),
    ("inf_nan", "a: .inf\nb: .nan\n"),
    ("hex_oct", "h: 0x10\no: 0o10\nl: 010\n"),
    ("doc_end", "---\na: 1\n...\n"),
    ("multiline", "a: hello\n  world\n"),
):
    case("edgenm_ctx_yaml_" + name, bundle(**{"issues.jsonl": ONE, "a.yaml": yml}),
         ["@bundle", "update", "a-1", "--agent-context", "@.beads/a.yaml", "--json"])
