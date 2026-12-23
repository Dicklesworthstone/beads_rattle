# Tiny 5th probe for the --status all + client filter deferred quirk and blocked edge cases.
DEF = jsonl(issue("a-1", status="deferred", title="hit"), issue("a-2", status="open", title="hit"),
            issue("a-3", status="closed", closed_at=T, title="hit"))
case("p5_list_st_all_id", DEF, ["list", "--json", "--status", "all", "--id", "a-1"])
case("p5_list_st_all_pmin", DEF, ["list", "--json", "--status", "all", "--priority-min", "0"])
case("p5_list_st_all_desc", DEF, ["list", "--json", "--status", "all", "--desc-contains", ""])
case("p5_search_st_all_id", DEF, ["search", "hit", "--json", "--status", "all", "--id", "a-1"])
case("p5_search_st_all_pmin", DEF, ["search", "hit", "--json", "--status", "all", "--priority-min", "0"])
case("p5_list_st_all_def_pmin", DEF, ["list", "--json", "--status", "all", "--deferred", "--priority-min", "0"])
case("p5_list_st_open_def_pmin", DEF, ["list", "--json", "--status", "open", "--priority-min", "0"])
case("p5_search_st_open_def_pmin", DEF, ["search", "hit", "--json", "--status", "open", "--priority-min", "0"])
case("p5_list_st_all_all_pmin", DEF, ["list", "--json", "--status", "all", "--all", "--priority-min", "0"])
case("p5_list_no_st_pmin", DEF, ["list", "--json", "--priority-min", "0"])
case("p5_ready_asn_home_cfg", bundle(**{"issues.jsonl": jsonl(issue("a-1", assignee="homey")),
                                        "../.beads/config.yaml": "actor: homey\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("p5_ready_asn_actor_cap", bundle(**{"issues.jsonl": jsonl(issue("a-1", assignee="eve")),
                                         "config.yaml": "Actor: eve\n"}),
     ["@bundle", "ready", "--json", "--assignee"])
case("p5_list_st_all_space_pmin", DEF, ["list", "--json", "--status", " all ", "--priority-min", "0"])
