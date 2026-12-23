for name, val in [
    ("q_dash", "-foo"), ("q_dash_sp", "- foo"), ("q_dot", ".foo"), ("q_dot3", "..."),
    ("q_tilde", "~"), ("q_col_end", "a:"), ("q_col_in", "a:b"), ("q_hash_in", "a#b"),
    ("q_comma", "a,b"), ("q_sq_in", "a'b"), ("q_dq_in", 'a"b'), ("q_brack", "[1]"),
    ("q_brace", "{a}"), ("q_star", "*a"), ("q_at", "@a"), ("q_bang", "!a"),
    ("q_pct", "%a"), ("q_pipe", "|a"), ("q_gt", ">a"), ("q_amp", "&a"),
    ("q_tick", "`a"), ("q_qmark", "?a"), ("q_hex", "0x10"), ("q_oct", "0o10"),
    ("q_null_cap", "NULL"), ("q_false_cap", "False"), ("q_yes", "yes"), ("q_no", "no"),
    ("q_on", "on"), ("q_off", "off"), ("q_y", "y"), ("q_n", "n"),
    ("q_sq_need", "a: 'b'"), ("q_trail", "a "), ("q_key_true", "true"),
]:
    case(f"t_{name}", json.dumps({".beads/config.yaml": ""}), ["@bundle", "config", "set", "actor", val, "--no-db", "--json"])
