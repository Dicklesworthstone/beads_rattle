ALL = ["label", "list-all"]
TAGGED = jsonl(issue("a-1", labels=["b", "a"]), issue("a-2", labels=["a"]), issue("a-3", labels=["Z", "a:b"], status="closed"),
               issue("a-4", labels=["a", "gone"], status="tombstone"), issue("a-5", labels=["wisp"], ephemeral=True), issue("a-6"))
case("t_json", TAGGED, ALL + ["--json"])
case("t_text", TAGGED, ALL)
case("t_robot_db", TAGGED, ALL + ["--json", "--no-db"])
case("t_none", ONE, ALL + ["--json"])
case("t_none_text", ONE, ALL)
case("t_empty", "", ALL + ["--json"])
case("t_quiet", TAGGED, ALL + ["-q"])
case("t_quiet_json", TAGGED, ALL + ["-q", "--json"])
case("t_twice", jsonl(issue("a-1", labels=["a", "a"])), ALL + ["--json"])
case("t_bad_line", ONE + "{\n", ALL + ["--json"])
case("t_no_tracker", "", ["@none"] + ALL + ["--json"])
