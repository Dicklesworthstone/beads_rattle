# S34: capabilities, schema, robot-docs, doctor capabilities/robot-docs/explain, query.

NO_WS = json.dumps({".beads": "not-a-dir"})

# All 102 command paths of br 0.7.6 (root + 101 subcommands)
TOLD_ALL_COMMANDS = (
    [], ["agents"], ["audit"], ["blocked"], ["capabilities"], ["capacity"], ["changelog"], ["close"],
    ["comments"], ["completions"], ["config"], ["coordination"], ["count"], ["create"], ["defer"], ["delete"],
    ["dep"], ["doctor"], ["epic"], ["gate"], ["graph"], ["history"], ["info"], ["init"], ["label"], ["lint"],
    ["list"], ["orphans"], ["q"], ["query"], ["ready"], ["reopen"], ["robot-docs"], ["scheduler"], ["schema"],
    ["search"], ["show"], ["stale"], ["stats"], ["status"], ["sync"], ["undefer"], ["update"], ["vcs-status"],
    ["upgrade"], ["version"], ["where"],
    ["audit", "record"], ["audit", "coordination"], ["audit", "label"], ["audit", "log"], ["audit", "summary"],
    ["capacity", "exempt"], ["capacity", "renew"], ["capacity", "revoke"], ["capacity", "exemptions"],
    ["comments", "add"], ["comments", "list"],
    ["config", "list"], ["config", "get"], ["config", "schema"], ["config", "set"], ["config", "delete"],
    ["config", "edit"], ["config", "path"],
    ["coordination", "status"],
    ["dep", "add"], ["dep", "import"], ["dep", "remove"], ["dep", "list"], ["dep", "tree"], ["dep", "cycles"],
    ["doctor", "capabilities"], ["doctor", "robot-docs"], ["doctor", "health"], ["doctor", "ls"],
    ["doctor", "undo"], ["doctor", "migrate-schema"], ["doctor", "explain"],
    ["epic", "status"], ["epic", "close-eligible"],
    ["gate", "report"], ["gate", "list"],
    ["history", "list"], ["history", "diff"], ["history", "restore"], ["history", "prune"],
    ["label", "add"], ["label", "remove"], ["label", "list"], ["label", "list-all"], ["label", "rename"],
    ["query", "save"], ["query", "run"], ["query", "list"], ["query", "delete"],
    ["robot-docs", "guide"],
    ["doctor", "migrate-schema", "recover"], ["doctor", "migrate-schema", "plan"],
    ["doctor", "migrate-schema", "apply"], ["doctor", "migrate-schema", "undo"],
    ["doctor", "migrate-schema", "heal"],
)

def _told_slug(words):
    return "root" if not words else "_".join(w.replace("-", "_") for w in words)

# ---- S34.2: capabilities (base)
for _name, _args in (
    ("text", ["capabilities"]),
    ("ftext", ["capabilities", "--format", "text"]),
    ("json", ["capabilities", "--json"]),
    ("fjson", ["capabilities", "--format", "json"]),
    ("ftoon", ["capabilities", "--format", "toon"]),
    ("ftoon_stats", ["capabilities", "--format", "toon", "--stats"]),
    ("quiet", ["capabilities", "-q"]),
    ("quiet_ftext", ["capabilities", "-q", "--format", "text"]),
    ("quiet_json", ["capabilities", "-q", "--json"]),
    ("quiet_fjson", ["capabilities", "-q", "--format", "json"]),
    ("quiet_ftoon", ["capabilities", "-q", "--format", "toon"]),
    ("quiet_env_json", ["@BR_OUTPUT_FORMAT=json", "capabilities", "-q"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "capabilities"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "capabilities"]),
    ("env_toon_fallback", ["@TOON_DEFAULT_FORMAT=toon", "capabilities"]),
    ("env_text_override", ["@BR_OUTPUT_FORMAT=text", "@TOON_DEFAULT_FORMAT=toon", "capabilities"]),
    ("env_json_wins_ftext", ["@BR_OUTPUT_FORMAT=json", "capabilities", "--format", "text"]),
    ("json_wins_ftext", ["capabilities", "--json", "--format", "text"]),
    ("tty", ["@tty", "capabilities"]),
    ("bad_word", ["capabilities", "extra"]),
):
    case(f"told_cap_base_{_name}", ONE, _args)
case("told_cap_base_no_ws", NO_WS, ["@bundle", "capabilities", "--json"])
case("told_cap_base_bad_cfg", configured("bad: [yaml\n"), ["@bundle", "capabilities", "--json"])

# ---- S34.3: capabilities --command / --for
for _words in TOLD_ALL_COMMANDS:
    if not _words:
        continue
    _slug = _told_slug(_words)
    _path = " ".join(_words)
    case(f"told_cap_cmd_json_{_slug}", ONE, ["capabilities", "--command", _path, "--json"])

for _words in (
    ["create"], ["list"], ["comments"], ["comments", "add"], ["dep"], ["dep", "add"], ["dep", "tree"],
    ["doctor"], ["doctor", "capabilities"], ["doctor", "migrate-schema"], ["doctor", "migrate-schema", "plan"],
    ["init"], ["query"], ["query", "save"], ["where"], ["sync"], ["vcs-status"], ["completions"], ["schema"],
    ["robot-docs", "guide"],
):
    _slug = _told_slug(_words)
    _path = " ".join(_words)
    case(f"told_cap_cmd_text_{_slug}", ONE, ["capabilities", "--command", _path])
    case(f"told_cap_cmd_toon_{_slug}", ONE, ["capabilities", "--command", _path, "--format", "toon"])

for _name, _args in (
    ("for_alias", ["capabilities", "--for", "br comments add", "--json"]),
    ("raw_spaces_text", ["capabilities", "--command", "  br   dep   rm  "]),
    ("raw_spaces_json", ["capabilities", "--command", "  br   dep   rm  ", "--json"]),
    ("raw_spaces_toon", ["capabilities", "--command", "  br   dep   rm  ", "--format", "toon"]),
    ("alias_comment", ["capabilities", "--command", "comment add", "--json"]),
    ("alias_robot", ["capabilities", "--command", "robot_docs guide", "--json"]),
    ("alias_coord", ["capabilities", "--command", "coord status", "--json"]),
    ("alias_completion", ["capabilities", "--command", "completion", "--json"]),
    ("alias_schedule", ["capabilities", "--command", "schedule", "--json"]),
    ("alias_unset", ["capabilities", "--command", "config unset", "--json"]),
    ("alias_doc_robot", ["capabilities", "--command", "doctor robot_docs", "--json"]),
    ("empty", ["capabilities", "--command", ""]),
    ("blank", ["capabilities", "--command", "   "]),
    ("br_only", ["capabilities", "--command", "br"]),
    ("bogus", ["capabilities", "--command", "bogus"]),
    ("bogus_json", ["capabilities", "--command", "bogus", "--json"]),
    ("help_rejected", ["capabilities", "--command", "help"]),
    ("bogus_quiet", ["capabilities", "--command", "bogus", "-q"]),
    ("bogus_quiet_json", ["capabilities", "--command", "bogus", "-q", "--json"]),
    ("bogus_quiet_fjson", ["capabilities", "--command", "bogus", "-q", "--format", "json"]),
    ("bogus_quiet_ftoon", ["capabilities", "--command", "bogus", "-q", "--format", "toon"]),
):
    case(f"told_cap_cmd_{_name}", ONE, _args)

# ---- S34.4: schema (all 14 targets)
TOLD_SCHEMA_TARGETS = (
    "all", "issue", "issue-with-counts", "issue-details", "ready-issue", "stale-issue", "blocked-issue",
    "tree-node", "statistics", "coordination-status", "additive-reconciliation", "vcs-status", "error", "commands",
)
for _t in TOLD_SCHEMA_TARGETS:
    _slug = _t.replace("-", "_")
    case(f"told_schema_text_{_slug}", ONE, ["schema", _t])
    case(f"told_schema_json_{_slug}", ONE, ["schema", _t, "--json"])
    case(f"told_schema_toon_{_slug}", ONE, ["schema", _t, "--format", "toon"])

for _name, _args in (
    ("default", ["schema"]),
    ("default_json", ["schema", "--json"]),
    ("fjson", ["schema", "error", "--format", "json"]),
    ("ftext", ["schema", "error", "--format", "text"]),
    ("toon_stats", ["schema", "error", "--format", "toon", "--stats"]),
    ("quiet", ["schema", "error", "-q"]),
    ("quiet_json", ["schema", "error", "-q", "--json"]),
    ("quiet_fjson", ["schema", "error", "-q", "--format", "json"]),
    ("quiet_ftoon", ["schema", "error", "-q", "--format", "toon"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "schema", "error"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "schema", "error"]),
    ("env_fallback", ["@TOON_DEFAULT_FORMAT=toon", "schema", "error"]),
    ("clock_3", ["@clock=1790000000.123", "schema", "error", "--json"]),
    ("clock_4", ["@clock=1790000000.1234", "schema", "error"]),
    ("clock_9", ["@clock=1790000000.000000001", "schema", "error", "--format", "toon"]),
    ("clock_0", ["@clock=1790000000.000", "schema", "error", "--json"]),
    ("tty", ["@tty", "schema", "error"]),
    ("bad_target", ["schema", "bogus"]),
):
    case(f"told_schema_{_name}", ONE, _args)
case("told_schema_no_ws", NO_WS, ["@bundle", "schema", "error", "--json"])

# ---- S34.5: robot-docs guide
for _name, _args in (
    ("text", ["robot-docs", "guide"]),
    ("alias", ["robot_docs", "guide"]),
    ("ftext", ["robot-docs", "guide", "--format", "text"]),
    ("json", ["robot-docs", "guide", "--json"]),
    ("fjson", ["robot-docs", "guide", "--format", "json"]),
    ("toon", ["robot-docs", "guide", "--format", "toon"]),
    ("toon_stats", ["robot-docs", "guide", "--format", "toon", "--stats"]),
    ("quiet", ["robot-docs", "guide", "-q"]),
    ("quiet_json", ["robot-docs", "guide", "-q", "--json"]),
    ("quiet_fjson", ["robot-docs", "guide", "-q", "--format", "json"]),
    ("quiet_ftoon", ["robot-docs", "guide", "-q", "--format", "toon"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "robot-docs", "guide"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "robot-docs", "guide"]),
    ("tty", ["@tty", "robot-docs", "guide"]),
    ("bad_sub", ["robot-docs", "other"]),
    ("extra_word", ["robot-docs", "guide", "x"]),
):
    case(f"told_rdocs_{_name}", ONE, _args)
case("told_rdocs_no_ws", NO_WS, ["@bundle", "robot-docs", "guide", "--json"])

# ---- S34.6: doctor capabilities & doctor robot-docs
for _name, _args in (
    ("text", ["doctor", "capabilities"]),
    ("ftext", ["doctor", "capabilities", "--format", "text"]),
    ("fjson", ["doctor", "capabilities", "--format", "json"]),
    ("ftoon", ["doctor", "capabilities", "--format", "toon"]),
    ("global_json", ["doctor", "capabilities", "--json"]),
    ("quiet", ["doctor", "capabilities", "-q"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "doctor", "capabilities"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "doctor", "capabilities"]),
    ("tty", ["@tty", "doctor", "capabilities"]),
    ("cmd_gitignore_text", ["doctor", "capabilities", "--command", "gitignore"]),
    ("cmd_gitignore_json", ["doctor", "capabilities", "--command", "gitignore", "--format", "json"]),
    ("cmd_upper_json", ["doctor", "capabilities", "--command", "GITIGNORE", "--format", "json"]),
    ("cmd_trimmed_json", ["doctor", "capabilities", "--command", "  gitignore  ", "--format", "json"]),
    ("cmd_fm_json", ["doctor", "capabilities", "--command", "fm-state_files", "--format", "json"]),
    ("cmd_fixer_only", ["doctor", "capabilities", "--command", "refuse_gates", "--format", "json"]),
    ("cmd_det_only", ["doctor", "capabilities", "--command", "sqlite3", "--format", "json"]),
    ("cmd_none", ["doctor", "capabilities", "--command", "zzzz_nothing", "--format", "json"]),
    ("cmd_none_text", ["doctor", "capabilities", "--command", "zzzz_nothing"]),
    ("cmd_empty", ["doctor", "capabilities", "--command", ""]),
    ("cmd_blank", ["doctor", "capabilities", "--command", "   "]),
    ("git_rf", ["doctor", "--git-runtime-files", "capabilities"]),
):
    case(f"told_dcap_{_name}", ONE, _args)
case("told_dcap_no_ws", NO_WS, ["@bundle", "doctor", "capabilities"])
case("told_dcap_bad_cfg", configured("bad: [yaml\n"), ["@bundle", "doctor", "capabilities"])
case("told_dcap_bad_env", configured(""), ["@bundle", "@BEADS_DIR=missing", "doctor", "capabilities"])

for _name, _args in (
    ("text", ["doctor", "robot-docs"]),
    ("alias", ["doctor", "robot_docs"]),
    ("ftext", ["doctor", "robot-docs", "--format", "text"]),
    ("fjson", ["doctor", "robot-docs", "--format", "json"]),
    ("ftoon", ["doctor", "robot-docs", "--format", "toon"]),
    ("global_json", ["doctor", "robot-docs", "--json"]),
    ("quiet", ["doctor", "robot-docs", "-q"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "doctor", "robot-docs"]),
    ("tty", ["@tty", "doctor", "robot-docs"]),
    ("git_rf", ["doctor", "--git-runtime-files", "robot-docs"]),
):
    case(f"told_drdocs_{_name}", ONE, _args)
case("told_drdocs_no_ws", NO_WS, ["@bundle", "doctor", "robot-docs", "--format", "json"])
case("told_drdocs_bad_env", configured(""), ["@bundle", "@BEADS_DIR=missing", "doctor", "robot-docs"])

# ---- S34.7: doctor explain
for _name, _args in (
    ("list_text", ["doctor", "explain", "--list"]),
    ("list_json", ["doctor", "explain", "--list", "--json"]),
    ("list_gjson", ["--json", "doctor", "explain", "--list"]),
    ("list_quiet", ["doctor", "explain", "--list", "-q"]),
    ("list_with_bogus", ["doctor", "explain", "--list", "bogus"]),
    ("list_tty", ["@tty", "doctor", "explain", "--list"]),
    ("ws_text", ["doctor", "explain", "base_jsonl"]),
    ("ws_json", ["doctor", "explain", "base_jsonl", "--json"]),
    ("bad_ws", ["doctor", "explain", "bogus"]),
    ("bad_ws_json", ["doctor", "explain", "bogus", "--json"]),
    ("no_args", ["doctor", "explain"]),
    ("git_rf", ["doctor", "--git-runtime-files", "explain", "--list"]),
):
    case(f"told_dexp_{_name}", ONE, _args)

for _name, _args in (
    ("list_no_ws", ["@bundle", "doctor", "explain", "--list"]),
    ("no_ws_check_text", ["@bundle", "doctor", "explain", "base_jsonl"]),
    ("no_ws_check_json", ["@bundle", "doctor", "explain", "base_jsonl", "--json"]),
    ("no_ws_fm_json", ["@bundle", "doctor", "explain", "fm-state_files-base-jsonl-missing-or-stale", "--json"]),
    ("no_ws_trimmed", ["@bundle", "doctor", "explain", "  base_jsonl  "]),
    ("no_ws_gjson", ["@bundle", "--json", "doctor", "explain", "base_jsonl"]),
    ("no_ws_clock_4", ["@bundle", "@clock=1790000000.1234", "doctor", "explain", "base_jsonl", "--json"]),
    ("no_ws_clock_9", ["@bundle", "@clock=1790000000.000000001", "doctor", "explain", "base_jsonl", "--json"]),
    ("no_ws_nofixer_text", ["@bundle", "doctor", "explain", "rust_log"]),
    ("no_ws_nofixer_json", ["@bundle", "doctor", "explain", "rust_log", "--json"]),
    ("no_ws_nodet_text", ["@bundle", "doctor", "explain", "sync.merge_pending"]),
    ("no_ws_nodet_json", ["@bundle", "doctor", "explain", "sync.merge_pending", "--json"]),
    ("no_ws_slow_path", ["@bundle", "doctor", "explain", "dirty_bitmap", "--json"]),
    ("no_ws_slow_text", ["@bundle", "doctor", "explain", "dirty_bitmap"]),
    ("no_ws_refuse_gate", ["@bundle", "doctor", "explain", "schema.columns", "--json"]),
    ("no_ws_refuse_text", ["@bundle", "doctor", "explain", "schema.columns"]),
    ("no_ws_bad", ["@bundle", "doctor", "explain", "bogus"]),
):
    case(f"told_dexp_{_name}", NO_WS, _args)
case("told_dexp_bad_env", configured(""), ["@bundle", "@BEADS_DIR=missing", "doctor", "explain", "--list"])

# ---- S34.8 - S34.10: query list, query run, query save, query delete
# Deterministic patches against stored clean/beads.db:
# P1: clean/beads.db (matching ONE) + 9 saved_query:* rows in config (including empty name, empty desc, ctrl chars, full filters, and 3 malformed rows).
# P2: clean/beads.db with issues/hash cleared (so auto-import loads issues.jsonl) + 10 saved_query:* rows for query run tests.
_TOLD_P1 = "27=02|95=02|163844=0a0a89000fed0f850ee90e550db10ba80b550b330ac30a89|166537=380a033d4773617665645f71756572793a6d697373696e675f646174657b226e616d65223a20226d64222c202266696c74657273223a207b7d7d6e090435813973617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a203330307d7d200803351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e51070425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d840606042d877173617665645f71756572793a66756c6c7b226e616d65223a202266756c6c222c20226465736372697074696f6e223a202245766572792066696c746572222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3030303030315a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d2c202261737369676e6565223a2022616c696365222c2022756e61737369676e6564223a20747275652c20226964223a205b22612d31225d2c20226c6162656c223a205b226665225d2c20226c6162656c5f616e79223a205b226265225d2c20226578636c7564655f6c6162656c223a205b22736b6970225d2c20227072696f72697479223a205b22302d31225d2c20227072696f726974795f6d696e223a20302c20227072696f726974795f6d6178223a20322c20227469746c655f636f6e7461696e73223a202274222c2022646573635f636f6e7461696e73223a202264222c20226e6f7465735f636f6e7461696e73223a20226e222c2022616c6c223a20747275652c20226c696d6974223a20352c20226f6666736574223a20312c2022736f7274223a20227469746c65222c202272657665727365223a20747275652c20226465666572726564223a20747275652c20226f766572647565223a20747275657d7d8121050439821b73617665645f71756572793a656d7074795f646573637b226e616d65223a202269676e6f7265645f696e6e65725f6e616d65222c20226465736372697074696f6e223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b2265787472615f69676e6f726564223a20312c20226c696d6974223a206e756c6c7d7d811104042d820773617665645f71756572793a6374726c7b226e616d65223a20226374726c222c20226465736372697074696f6e223a2022615c75303031625b33316d5c745c725c6e5c22625c22222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352b30323a3030222c202266696c74657273223a207b226c696d6974223a20317d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6602042b813373617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3132335a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0a0f22000ff00f710fdc0f580f3f0fc70fb20f970f820f22|171810=1c033d0173617665645f71756572793a6d697373696e675f646174650a1803350173617665645f71756572793a6261645f7072696f091803350173617665645f71756572793a6261645f6a736f6e081003250173617665645f71756572793a0714032d0173617665645f71756572793a66756c6c061a03390173617665645f71756572793a656d7074795f646573630514032d0173617665645f71756572793a6374726c0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02"
_TOLD_P2 = "27=02|95=02|4100=001000000000|8018=0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|12281=000000000000000a000000001000000000|16376=00000000000000000a000000001000000000|20475=00000000000a000000001000000000|24568=0000000000000000|28676=001000000000|32739=00000000000000000000000000000000000000000000000000000000000a000000001000000000|36835=00000000000000000000000000000000000000000000000000000000000a000000001000000000|40891=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|65540=001000000000|69596=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|73692=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|77793=00000000000000000000000000000000000000000000000000000000000000|163844=0b0bd3000fed0f890eed0e900e2a0db80d390cb60c940c260bd3|166867=510b0425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d6c0a0435813573617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a20357d7d200903351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e8100080435815d73617665645f71756572793a756e61737369676e7b226e616d65223a2022756e61737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022756e61737369676e6564223a20747275657d7d7d070431815b73617665645f71756572793a61737369676e7b226e616d65223a202261737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c202261737369676e6565223a2022616c696365227d7d7006042d814573617665645f71756572793a6c696d317b226e616d65223a20226c696d31222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c20226c696d6974223a20317d7d64050429813173617665645f71756572793a6f647b226e616d65223a20226f64222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b226f766572647565223a20747275657d7d5b04042f811973617665645f71756572793a706c61696e7b226e616d65223a2022706c61696e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6202042b812b73617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0b0f16000ff00f160fdc0f720f400f270fc70f890f9e0fb10f59|171798=1003250173617665645f71756572793a0b1803350173617665645f71756572793a6261645f7072696f0a1803350173617665645f71756572793a6261645f6a736f6e091803350173617665645f71756572793a756e61737369676e081603310173617665645f71756572793a61737369676e0714032d0173617665645f71756572793a6c696d31061203290173617665645f71756572793a6f640515032f0173617665645f71756572793a706c61696e0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02|172033=0f7b000b|172045=480f370f220ef40e7b0dd80d780d590d38|175995=00000058000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|176129=0fd2000b0ef5000fe90fbb0fab0f960f780f690f4d0f380f230f130ef5|180178=0000001700000000000000000000000000000000000000"

QDB_LIST = bundle(**{"issues.jsonl": ONE, "beads.db": DATABASES["clean"]["beads.db"] + "|" + _TOLD_P1})

Q_RICH = jsonl(
    issue("a-1", title="Bug alpha, \"1\"", issue_type="bug", priority=1, assignee="alice", owner="carol",
          labels=["fe", "urgent"], description="Desc Alpha", design="Design 1",
          acceptance_criteria="- [ ] A", prerequisites="- [ ] P", notes="Note 1",
          estimated_minutes=30, external_ref="gh-1", created_by="bob",
          due_at="2026-09-01T00:00:00Z", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-05T00:00:00Z",
          dependencies=[dep("a-1", "a-1.1")]),
    issue("a-1.1", title="=Formula child", issue_type="task", priority=2, labels=["fe"],
          created_at="2026-01-02T00:00:00Z", updated_at="2026-01-02T00:00:00Z"),
    issue("a-1.10", title="Child 10\x07bell", issue_type="task", priority=2,
          created_at="2026-01-02T00:00:01.25Z", updated_at="2026-01-02T00:00:01.25Z"),
    issue("a-1.2.1", title="Grandchild skips", issue_type="task", priority=2,
          created_at="2026-01-02T00:00:02Z", updated_at="2026-01-02T00:00:02Z"),
    issue("a-2", title="Beta %_\\ feat", issue_type="feature", priority=0, status="deferred",
          defer_until="2027-01-01T00:00:00Z", due_at="2026-08-01T00:00:00Z", labels=["be"],
          description="Desc Beta", created_at="2026-01-03T00:00:00Z", updated_at="2026-01-03T00:00:00Z"),
    issue("a-3", title="Closed item", issue_type="chore", priority=3, status="closed",
          closed_at="2026-01-05T00:00:00Z", close_reason="done", due_at="2026-01-04T12:00:00Z",
          created_at="2026-01-04T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
    issue("a-4", title="Tombstone", status="tombstone", deleted_at="2026-01-05T00:00:00Z",
          created_at="2026-01-04T00:00:00Z", updated_at="2026-01-05T00:00:00Z"),
    issue("a-5", title="Wisp", ephemeral=True, created_at="2026-01-04T00:00:00Z", updated_at="2026-01-04T00:00:00Z"),
    issue("a-6", title="Template", is_template=True, created_at="2026-01-04T00:00:00Z", updated_at="2026-01-04T00:00:00Z"),
    issue("a-7", title="In progress", status="in_progress", priority=4, issue_type="docs",
          created_at="2026-01-04T00:00:01Z", updated_at="2026-01-06T00:00:00Z"),
    issue("a-8", title="Pinned work", status="pinned", priority=2, issue_type="question",
          created_at="2026-01-04T00:00:02Z", updated_at="2026-01-04T00:00:02Z"),
    issue("a-9", title="Blocked work", status="blocked", priority=1, issue_type="epic",
          created_at="2026-01-04T00:00:03Z", updated_at="2026-01-04T00:00:03Z"),
)
QDB_RUN = bundle(**{"issues.jsonl": Q_RICH, "beads.db": DATABASES["clean"]["beads.db"] + "|" + _TOLD_P2})
QDB_EMPTY = bundle(**{"issues.jsonl": "", "beads.db": DATABASES["clean"]["beads.db"] + "|" + _TOLD_P2})

# query list (S34.8)
for _name, _args in (
    ("empty_text", ["query", "list"]),
    ("empty_json", ["query", "list", "--json"]),
    ("empty_quiet", ["query", "list", "-q"]),
    ("empty_quiet_json", ["query", "list", "-q", "--json"]),
    ("env_json", ["@BR_OUTPUT_FORMAT=json", "query", "list"]),
    ("env_json_quiet", ["@BR_OUTPUT_FORMAT=json", "query", "list", "-q"]),
    ("env_toon", ["@BR_OUTPUT_FORMAT=toon", "query", "list"]),
    ("tty", ["@tty", "query", "list"]),
    ("no_db", ["query", "list", "--no-db"]),
    ("no_db_json", ["query", "list", "--no-db", "--json"]),
):
    case(f"told_q_list_{_name}", ONE, _args)
case("told_q_list_no_ws", NO_WS, ["@bundle", "query", "list"])
case("told_q_list_bad_line", ONE + "{\n", ["query", "list", "--json"])
for _name, _args in (
    ("db_text", ["@bundle", "query", "list"]),
    ("db_json", ["@bundle", "query", "list", "--json"]),
    ("db_quiet", ["@bundle", "query", "list", "-q"]),
    ("db_quiet_json", ["@bundle", "query", "list", "-q", "--json"]),
    ("db_toon", ["@bundle", "@BR_OUTPUT_FORMAT=toon", "query", "list"]),
    ("db_tty", ["@bundle", "@tty", "query", "list"]),
):
    case(f"told_q_list_{_name}", QDB_LIST, _args)

# query run (S34.9)
for _name, _args in (
    ("missing", ["query", "run", "nope", "--json"]),
    ("no_db", ["query", "run", "bugs", "--no-db", "--json"]),
):
    case(f"told_q_run_{_name}", ONE, _args)
case("told_q_run_no_ws", NO_WS, ["@bundle", "query", "run", "bugs", "--json"])
case("told_q_run_empty_tracker", QDB_EMPTY, ["@bundle", "query", "run", "all", "--json"])
case("told_q_run_empty_text", QDB_EMPTY, ["@bundle", "query", "run", "all"])
case("told_q_run_empty_csv", QDB_EMPTY, ["@bundle", "query", "run", "all", "--format", "csv"])
case("told_q_run_empty_toon", QDB_EMPTY, ["@bundle", "query", "run", "all", "--format", "toon"])

for _name, _args in (
    ("bugs_json", ["@bundle", "query", "run", "bugs", "--json"]),
    ("bugs_text", ["@bundle", "query", "run", "bugs"]),
    ("bugs_trimmed", ["@bundle", "query", "run", "  bugs  ", "--json"]),
    ("empty_name", ["@bundle", "query", "run", "", "--json"]),
    ("bad_json", ["@bundle", "query", "run", "bad_json", "--json"]),
    ("bad_prio_saved", ["@bundle", "query", "run", "bad_prio", "--json"]),
    ("override_status_all", ["@bundle", "query", "run", "bugs", "--status", "all", "--json"]),
    ("override_type", ["@bundle", "query", "run", "bugs", "-t", "task", "--json"]),
    ("override_status_inprog", ["@bundle", "query", "run", "plain", "-s", "inprogress", "--json"]),
    ("override_status_tomb", ["@bundle", "query", "run", "plain", "-s", "tombstone", "--json"]),
    ("override_status_bad", ["@bundle", "query", "run", "plain", "-s", "nonexistent", "--json"]),
    ("override_all", ["@bundle", "query", "run", "plain", "-a", "--json"]),
    ("plain_default", ["@bundle", "query", "run", "plain", "--json"]),
    ("assignee_saved", ["@bundle", "query", "run", "assign", "--json"]),
    ("assignee_override_unassigned", ["@bundle", "query", "run", "assign", "--unassigned", "--json"]),
    ("unassigned_saved", ["@bundle", "query", "run", "unassign", "--json"]),
    ("unassigned_override_assignee", ["@bundle", "query", "run", "unassign", "--assignee", "alice", "--json"]),
    ("both_assignee_unassigned", ["@bundle", "query", "run", "all", "--assignee", "alice", "--unassigned", "--json"]),
    ("id_filter", ["@bundle", "query", "run", "all", "--id", "a-1", "--id", "a-3", "--json"]),
    ("label_and", ["@bundle", "query", "run", "all", "-l", "fe", "-l", "urgent", "--json"]),
    ("label_any", ["@bundle", "query", "run", "all", "--label-any", "be", "--label-any", "urgent", "--json"]),
    ("exclude_label", ["@bundle", "query", "run", "all", "--exclude-label", "fe", "--json"]),
    ("priority_single", ["@bundle", "query", "run", "all", "-p", "P0", "--json"]),
    ("priority_range", ["@bundle", "query", "run", "all", "-p", "0-1,4", "--json"]),
    ("priority_bad", ["@bundle", "query", "run", "all", "-p", "9", "--json"]),
    ("priority_rev_range", ["@bundle", "query", "run", "all", "-p", "3-1", "--json"]),
    ("priority_minmax", ["@bundle", "query", "run", "all", "--priority-min", "1", "--priority-max", "2", "--json"]),
    ("priority_min_bad", ["@bundle", "query", "run", "all", "--priority-min", "5", "--json"]),
    ("priority_max_bad", ["@bundle", "query", "run", "all", "--priority-max", "5", "--json"]),
    ("title_contains", ["@bundle", "query", "run", "all", "--title-contains", "ALPHA", "--json"]),
    ("title_like_chars", ["@bundle", "query", "run", "all", "--title-contains", "%_\\", "--json"]),
    ("desc_contains", ["@bundle", "query", "run", "all", "--desc-contains", "beta", "--json"]),
    ("notes_contains", ["@bundle", "query", "run", "all", "--notes-contains", "NOTE", "--json"]),
    ("limit_saved", ["@bundle", "query", "run", "lim1", "--json"]),
    ("limit_override_zero", ["@bundle", "query", "run", "lim1", "--limit", "0", "--json"]),
    ("limit_offset", ["@bundle", "query", "run", "all", "--offset", "2", "--limit", "3", "--json"]),
    ("offset_past_end", ["@bundle", "query", "run", "all", "--offset", "99", "--limit", "2", "--json"]),
    ("offset_no_limit", ["@bundle", "query", "run", "all", "--offset", "7", "--json"]),
    ("sort_priority", ["@bundle", "query", "run", "all", "--sort", "priority", "--json"]),
    ("sort_priority_rev", ["@bundle", "query", "run", "all", "--sort", "priority", "-r", "--json"]),
    ("sort_created", ["@bundle", "query", "run", "all", "--sort", "created", "--json"]),
    ("sort_created_rev", ["@bundle", "query", "run", "all", "--sort", "created_at", "-r", "--json"]),
    ("sort_updated", ["@bundle", "query", "run", "all", "--sort", "updated", "--json"]),
    ("sort_updated_rev", ["@bundle", "query", "run", "all", "--sort", "updated_at", "-r", "--json"]),
    ("sort_title", ["@bundle", "query", "run", "all", "--sort", "title", "--json"]),
    ("sort_title_rev", ["@bundle", "query", "run", "all", "--sort", "title", "-r", "--json"]),
    ("sort_default_rev", ["@bundle", "query", "run", "all", "-r", "--json"]),
    ("sort_bad", ["@bundle", "query", "run", "all", "--sort", "bogus", "--json"]),
    ("deferred_flag", ["@bundle", "query", "run", "plain", "--deferred", "--json"]),
    ("overdue_saved", ["@bundle", "query", "run", "od", "--json"]),
    ("overdue_with_deferred", ["@bundle", "query", "run", "od", "--deferred", "--json"]),
    ("overdue_early_clock", ["@bundle", "@clock=1785000000", "query", "run", "od", "--json"]),
    ("text_all", ["@bundle", "query", "run", "all"]),
    ("text_long", ["@bundle", "query", "run", "bugs", "--long"]),
    ("text_long_two", ["@bundle", "query", "run", "all", "--limit", "2", "--long"]),
    ("text_pretty", ["@bundle", "query", "run", "bugs", "--pretty"]),
    ("text_pretty_long", ["@bundle", "query", "run", "bugs", "--pretty", "--long"]),
    ("text_tree", ["@bundle", "query", "run", "all", "--tree"]),
    ("text_tree_rev", ["@bundle", "query", "run", "all", "--tree", "--reverse"]),
    ("text_wrap", ["@bundle", "query", "run", "bugs", "--wrap"]),
    ("text_quiet", ["@bundle", "query", "run", "all", "-q"]),
    ("csv_default", ["@bundle", "query", "run", "all", "--format", "csv"]),
    ("csv_fields", ["@bundle", "query", "run", "all", "--format", "csv", "--fields", "id,title,bogus,due_at,closed_at,defer_until,notes,external_ref,owner,description"]),
    ("csv_quiet", ["@bundle", "query", "run", "all", "--format", "csv", "-q"]),
    ("json_fields_all", ["@bundle", "query", "run", "bugs", "--json", "--fields", "id,title,status,priority,issue_type,assignee,owner,created_at,updated_at,created_by,description,design,acceptance_criteria,prerequisites,notes,closed_at,close_reason,due_at,defer_until,estimated_minutes,external_ref,source_repo,source_repo_path,labels,dependency_count,dependent_count"]),
    ("json_fields_dup", ["@bundle", "query", "run", "bugs", "--json", "--fields", "id, id, title"]),
    ("json_fields_bad", ["@bundle", "query", "run", "bugs", "--json", "--fields", "id,bogus"]),
    ("json_fields_empty", ["@bundle", "query", "run", "bugs", "--json", "--fields", ""]),
    ("json_quiet", ["@bundle", "query", "run", "bugs", "-q", "--json"]),
    ("toon_all", ["@bundle", "query", "run", "all", "--format", "toon"]),
    ("toon_stats", ["@bundle", "query", "run", "bugs", "--format", "toon", "--stats"]),
    ("toon_quiet", ["@bundle", "query", "run", "bugs", "-q", "--format", "toon"]),
    ("toon_fields", ["@bundle", "query", "run", "bugs", "--format", "toon", "--fields", "id,title"]),
    ("tty", ["@bundle", "@tty", "query", "run", "bugs"]),
    ("non_ascii_desc", ["@bundle", "query", "run", "all", "--desc-contains", "\u00e9", "--json"]),
    ("non_ascii_notes", ["@bundle", "query", "run", "all", "--notes-contains", "\u00e9", "--json"]),
    ("non_ascii_status", ["@bundle", "query", "run", "all", "-s", "\u00e9", "--json"]),
    ("non_ascii_type", ["@bundle", "query", "run", "all", "-t", "\u00e9", "--json"]),
):
    case(f"told_q_run_{_name}", QDB_RUN, _args)

# query save & delete (S34.10)
case("told_q_save_ok", QDB_LIST, ["@bundle", "query", "save", "newq", "--status", "open", "--json"])
case("told_q_save_text", QDB_LIST, ["@bundle", "query", "save", "newq", "-d", "My query", "--status", "open"])
case("told_q_save_exists", QDB_LIST, ["@bundle", "query", "save", "bugs", "--json"])
case("told_q_save_bad_colon", QDB_LIST, ["@bundle", "query", "save", "a:b", "--json"])
case("told_q_save_bad_slash", QDB_LIST, ["@bundle", "query", "save", "a/b", "--json"])
case("told_q_save_empty", QDB_LIST, ["@bundle", "query", "save", "  ", "--json"])
case("told_q_save_no_db", ONE, ["query", "save", "newq", "--no-db", "--json"])
case("told_q_save_no_ws", NO_WS, ["@bundle", "query", "save", "newq", "--json"])
case("told_q_del_ok", QDB_LIST, ["@bundle", "query", "delete", "bugs", "--json"])
case("told_q_del_text", QDB_LIST, ["@bundle", "query", "delete", "bugs"])
case("told_q_del_missing", QDB_LIST, ["@bundle", "query", "delete", "nope", "--json"])
case("told_q_del_no_db", ONE, ["query", "delete", "bugs", "--no-db", "--json"])
case("told_q_del_no_ws", NO_WS, ["@bundle", "query", "delete", "bugs", "--json"])
# With --no-db, `br`'s storage reads the file before `query` refuses --no-db, so the file's error comes first, for save and delete as
# for list (12-25: the port refused --no-db first in both)
case("told_q_save_no_db_dup", ONE + ONE, ["query", "save", "newq", "--no-db", "--json"])
case("told_q_save_no_db_dup_text", ONE + ONE, ["query", "save", "newq", "--no-db"])
case("told_q_del_no_db_dup", ONE + ONE, ["query", "delete", "bugs", "--no-db", "--json"])
