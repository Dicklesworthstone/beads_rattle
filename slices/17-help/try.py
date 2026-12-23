# Probe 5: exact clap indentation/formatting of newlines inside [env: NAME=VALUE] across all 6 env commands.
for cmd in ("create", "update", "defer", "undefer", "close", "reopen"):
    case(f"p5_{cmd}_long_nl", "", ["@BR_AGENT_NAME=a\nb", cmd, "--help"])
    case(f"p5_{cmd}_short_nl", "", ["@BR_AGENT_NAME=a\nb", cmd, "-h"])

for name, val in (
    ("dbl_nl", "a\n\nb"),
    ("trail_nl", "a\n"),
    ("lead_nl", "\nb"),
    ("only_nl", "\n"),
    ("crlf", "a\r\nb"),
    ("tab", "a\tb"),
    ("two_nl", "a\nb\nc"),
    ("nl_space", "a\n b"),
):
    case(f"p5_reopen_{name}", "", [f"@BR_AGENT_NAME={val}", "reopen", "--help"])
    case(f"p5_create_long_{name}", "", [f"@BR_AGENT_NAME={val}", "create", "--help"])
    case(f"p5_create_short_{name}", "", [f"@BR_AGENT_NAME={val}", "create", "-h"])
