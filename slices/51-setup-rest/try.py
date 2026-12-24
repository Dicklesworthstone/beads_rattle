# Probe exact file tree left by `br` on writes with `--db` targeting `_beads` and symlinked `_beads`
_P_ISSUES = jsonl(issue("b-1", title="Fix b-1", issue_type="feature", priority=1))
case("probe_under_add", json.dumps({".beads": "x", "alt/_beads/issues.jsonl": _P_ISSUES, "alt/_beads/config.yaml": "issue_prefix: b\n"}),
     ["@bundle", "comments", "add", "b-1", "hi", "--json", "--db", "alt/_beads/beads.db"])
case("probe_sym_under_add", json.dumps({".beads": "x", "real/_beads/issues.jsonl": _P_ISSUES, "real/_beads/config.yaml": "issue_prefix: b\n", "alt/.beads": "link:../real/_beads"}),
     ["@bundle", "comments", "add", "b-1", "hi", "--json", "--db", "alt/.beads/beads.db"])
