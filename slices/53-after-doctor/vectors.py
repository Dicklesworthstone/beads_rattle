"""Equations checking exit-0 `afterdoc_` goldens against proved `EdgeMisc` and `Asking` specs (S74)."""

PREFIXES = ("afterdoc_",)
MODULE = "VectorsAfterDoctor"
HEAD = """
from Rattle.beads_rattle.specs.Asking use query_list
from Rattle.beads_rattle.specs.EdgeMisc use config_get_run_ext, config_list_merged_run_ext, config_list_single_run_ext
from RattleGenerated.Prelude use None, Ok, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


def _ad_opt_bytes(val):
    return "None" if val is None else f"(Some {listed(val)})"


def _ad_named_list(pairs):
    if not pairs:
        return "[]"
    items = [f"(record {{ key = {listed(k)}; text = {listed(v)} }})" for k, v in pairs]
    return "[ " + ", ".join(items) + " ]"


def _ad_forced_sync(name, arguments):
    if "--no-db" in arguments:
        return False
    return any(tag in name for tag in ("_v20_", "_merge_", "_foreign_", "_corrupt_", "_empty_db_", "_mode000_", "_v0_malformed_"))


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] != 0:
        return None
    if "-q" in arguments and "--json" not in arguments:
        return None
    out = unpack(case["out"]).partition(NEXT)[0]
    raw = json.loads(text)
    is_json = "--json" in arguments

    if "query" in arguments and "list" in arguments:
        rows = []
        if "_merge_sq_" in name:
            sq = json.dumps({"name": "mine", "created_at": "2026-09-21T14:13:20Z", "filters": {"status": ["open"]}})
            rows = [(b"saved_query:mine", sq.encode())]
        return f"query_list {str(is_json).lower()} {_ad_named_list(rows)} ≡ {listed(out)}"

    if "config" in arguments and "list" in arguments:
        proj_yaml = raw.get(".beads/config.yaml", "").encode()
        if "--project" in arguments:
            return f"config_list_single_run_ext {str(is_json).lower()} {listed(b'Project')} (Some {listed(proj_yaml)}) ≡ Ok {listed(out)}"
        jsonl_b = raw.get(".beads/issues.jsonl")
        jsonl_opt = None if not isinstance(jsonl_b, str) else bundled(jsonl_b)
        db_pairs = [(b"default_priority", b"1")] if "_dbkey_" in name and "_wiped_" not in name else []
        cli_pairs = []
        if is_json:
            cli_pairs.append((b"json", b"true"))
        if "--no-db" in arguments:
            cli_pairs.append((b"no-db", b"true"))
        if "--no-auto-flush" in arguments or _ad_forced_sync(name, arguments):
            cli_pairs.append((b"sync.auto_flush", b"false"))
        if "--no-auto-import" in arguments or _ad_forced_sync(name, arguments):
            cli_pairs.append((b"sync.auto_import", b"false"))
        return (
            f"config_list_merged_run_ext {str(is_json).lower()} {_ad_opt_bytes(jsonl_opt)} {_ad_named_list(db_pairs)} "
            f"None None (Some {listed(proj_yaml)}) [] {_ad_named_list(cli_pairs)} None ≡ Ok {listed(out)}"
        )

    if "config" in arguments and "get" in arguments:
        idx = arguments.index("get")
        key = arguments[idx + 1].encode()
        proj_yaml = raw.get(".beads/config.yaml", "").encode()
        jsonl_b = raw.get(".beads/issues.jsonl")
        jsonl_opt = None if not isinstance(jsonl_b, str) else bundled(jsonl_b)
        cli_pairs = []
        if is_json:
            cli_pairs.append((b"json", b"true"))
        if "--no-db" in arguments:
            cli_pairs.append((b"no-db", b"true"))
        if _ad_forced_sync(name, arguments):
            cli_pairs.append((b"sync.auto_flush", b"false"))
            cli_pairs.append((b"sync.auto_import", b"false"))
        return (
            f"config_get_run_ext {str(is_json).lower()} {listed(key)} {_ad_opt_bytes(jsonl_opt)} [] "
            f"None None (Some {listed(proj_yaml)}) [] {_ad_named_list(cli_pairs)} None true ≡ Ok {listed(out)}"
        )
    return None
