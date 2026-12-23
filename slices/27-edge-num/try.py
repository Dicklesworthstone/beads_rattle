# Probe batch 3 (final edge checks, ~42 cases).

# 1. Leap second in ready at far future clock (2033)
case("try3_leap_ready_2033", jsonl(issue("a-1", defer_until="2026-01-02T23:59:60Z")), ["@clock=2000000000.0", "ready", "--json"])
case("try3_leap_ready_59_2033", jsonl(issue("a-1", defer_until="2026-01-02T23:59:59Z")), ["@clock=2000000000.0", "ready", "--json"])

# 2. Exact 309-digit f64 overflow threshold & huge exponents
LIMIT = ((1 << 54) - 1) * (1 << 970)
case("try3_meta_lim_m1", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata=str(LIMIT - 1))])))
case("try3_meta_lim_eq", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata=str(LIMIT))])))
case("try3_meta_0e_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="0e99999999999999999999")])))
case("try3_meta_1e_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="1e99999999999999999999")])))
case("try3_meta_1em_huge", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="1e-99999999999999999999")])))
case("try3_meta_frac_500", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="0." + "0"*499 + "1e500")])))
case("try3_meta_depth_127", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="["*127 + "]"*127)])))
case("try3_meta_depth_128", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata="["*128 + "]"*128)])))

# 3. zmij / serde_json float formatting edge cases
for name, val in [
    ("neg_under", "-1e-400"),
    ("lim_m1", str(LIMIT - 1)),
    ("lim_eq", str(LIMIT)),
    ("999e13", "9999999999999999.0"),
    ("123e15", "1.23e15"),
    ("123e16", "1.23e16"),
    ("123em5", "1.23e-5"),
    ("123em6", "1.23e-6"),
    ("1e22", "1e22"),
    ("1e23", "1e23"),
    ("tie_even_lo", "9007199254740993.0"),
    ("tie_even_hi", "9007199254740995.0"),
    ("subnorm_max", "2.225073858507201e-308"),
    ("1e5", "1e5"),
    ("1e6", "1e6"),
    ("1e10", "1e10"),
    ("p00001", "0.00001"),
    ("p000009", "0.000009999999999999999"),
    ("p000001", "0.000001"),
    ("1p0e1", "1.0e1"),
    ("0e99999999999999999999", "0e99999999999999999999"),
]:
    case("try3_ctx_" + name, ONE, ["update", "a-1", "--agent-context=" + val, "--json"])

# 4. chrono DateTime<Utc> & NaiveDate edge cases
for name, dt in [
    ("T_tab", "2026-01-02T\t03:04:05Z"),
    ("sp_tab", "2026-01-02 \t03:04:05Z"),
    ("nl_Z", "2026-01-02T03:04:05\nZ"),
    ("nbsp_Z", "2026-01-02T03:04:05\u00a0Z"),
    ("off_1h", "2026-01-02T03:04:05+5:30"),
    ("off_1m", "2026-01-02T03:04:05+05:3"),
    ("plus_many0", "+000000002026-01-02T03:04:05Z"),
    ("neg_many0", "-00000000-01-02T03:04:05Z"),
    ("m_3dig", "2026-001-02T03:04:05Z"),
]:
    case("try3_dt_" + name, jsonl(issue("a-1", created_at=dt, updated_at="9999-12-31T00:00:00Z")))

case("try3_def_5z", ONE, ["defer", "a-1", "--until=00001-01-05", "--json"])
case("try3_def_neg0", ONE, ["defer", "a-1", "--until=-0000-01-05", "--json"])
case("try3_chg_short", ONE, ["changelog", "--since=2026-1-5", "--json"])

# 5. Exact nanosecond boundary for 2013 and 2107
case("try3_clk_2013_b", jsonl(issue("a-1", defer_until="2013-09-24T05:20:01Z")), ["@clock=1380000000.999513983", "ready", "--json"])
case("try3_clk_2013_a", jsonl(issue("a-1", defer_until="2013-09-24T05:20:01Z")), ["@clock=1380000000.999513984", "ready", "--json"])
case("try3_clk_2107_b", jsonl(issue("a-1", defer_until="2107-03-19T17:46:41Z")), ["@clock=4330000000.999486446", "ready", "--json"])
case("try3_clk_2107_a", jsonl(issue("a-1", defer_until="2107-03-19T17:46:41Z")), ["@clock=4330000000.999486447", "ready", "--json"])
