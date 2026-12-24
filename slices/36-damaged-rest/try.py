_T_RICH = {k: v for k, v in DATABASES["rich"].items() if k != "issues.jsonl"}
_T_RICH_OWN = DATABASES["rich"]["issues.jsonl"]
_T_RM = _T_RICH[MAIN]
_T_LBL_FF = bundle(**({"issues.jsonl": _T_RICH_OWN} | _T_RICH | {MAIN: patched(_T_RM, (27 * 4096, b"\xff"))}))
case("t_search_text_a", _T_LBL_FF, ["@bundle", "search", "A"])
case("t_search_text_z", _T_LBL_FF, ["@bundle", "search", "ZZZZ"])
case("t_search_csv_a", _T_LBL_FF, ["@bundle", "search", "A", "--format", "csv"])
case("t_ready_text", _T_LBL_FF, ["@bundle", "--no-color", "ready"])
case("t_ready_toon", _T_LBL_FF, ["@bundle", "--no-color", "ready", "--format", "toon"])
case("t_ready_quiet", _T_LBL_FF, ["@bundle", "-q", "ready"])
