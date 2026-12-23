import ast, pathlib
def _load(var):
    tree = ast.parse(pathlib.Path("slices/33-query-text/cases.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == var:
                    return ast.literal_eval(node.value)
    raise RuntimeError(var)

_DB = DATABASES["clean"]["beads.db"] + "|" + _load("_QTEXT_SAVED_PATCH")
_ISS = jsonl(
    issue("a-1", title="Alpha bug", status="open", issue_type="bug", priority=1, assignee="alice",
          labels=["fe", "urgent"], description="Hot caf\u00e9 bug", notes="Check sig\u03a3",
          due_at="2026-01-01T00:00:00Z", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
)
case("try_dbg_sv", bundle(**{"issues.jsonl": _ISS, "beads.db": _DB}), ["@bundle", "query", "list", "--json"])
case("try_dbg_sv_run", bundle(**{"issues.jsonl": _ISS, "beads.db": _DB}), ["@bundle", "query", "run", "plain", "--json"])
