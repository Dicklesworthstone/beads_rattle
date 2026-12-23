# Step 2 (round 5): verify CL_BOUND without the invalid a-5 issue
CL_BOUND = jsonl(
    issue("a-1", title="Before", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:20.499999999Z", closed_at="2026-09-20T14:13:20.499999999Z"),
    issue("a-2", title="Exact", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:20.500Z", closed_at="2026-09-20T14:13:20.500Z"),
    issue("a-3", title="Leap", status="closed", created_at="2024-01-01T00:00:00Z", updated_at="2024-02-29T09:00:00Z", closed_at="2024-02-29T09:00:00Z"),
    issue("a-4", title="NoClosedAtUpd", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-03-01T05:30:00.12+05:30"),
)
case("r5_cl_ns_bound", CL_BOUND, ["@clock=1790000000.5", "changelog", "--since=-1d", "--json"])
case("r5_cl_leap_ok", CL_BOUND, ["changelog", "--since", "2024-02-29", "--json"])
case("r5_cl_leap_bad", CL_BOUND, ["changelog", "--since", "2026-02-29", "--json"])
case("r5_cl_rel_zero_plus", CL_BOUND, ["changelog", "--since", "+0d", "--json"])
case("r5_cl_rel_zero_minus", CL_BOUND, ["changelog", "--since=-0d", "--json"])
case("r5_cl_rel_nosign", CL_BOUND, ["changelog", "--since", "0d", "--json"])
case("r5_cl_since_empty", CL_BOUND, ["changelog", "--since", "", "--json"])
case("r5_cl_since_off_neg_zero", CL_BOUND, ["changelog", "--since", "2026-03-01T00:00:00-05:00:00", "--json"])
case("r5_cl_since_off_nonzero_sec", CL_BOUND, ["changelog", "--since", "2026-03-01T00:00:00+00:00:01", "--json"])
case("r5_cl_since_space_t", CL_BOUND, ["changelog", "--since", "2026-03-01 00:00:00z", "--json"])
case("r5_cl_since_rel_underflow", CL_BOUND, ["changelog", "--since=-99999999999d", "--json"])
case("r5_cl_since_pre_1970", CL_BOUND, ["changelog", "--since", "1969-12-31T23:59:59Z", "--json"])
case("r5_cl_since_rel_pre_1970", CL_BOUND, ["changelog", "--since=-30000d", "--json"])
case("r5_cl_since_ymd_space", CL_BOUND, ["changelog", "--since", "2024-02-29", "--no-db", "--json"])
