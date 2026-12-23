"""Equations for slice 28 (edge-misc, S47) in VectorsEdgeMisc.antt."""

PREFIXES = ("edgems_",)
MODULE = "VectorsEdgeMisc"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.EdgeMisc use
    completions_script, config_delete_file_ext, config_list_single_run_ext, config_set_ext,
    issues_close_partial, resolve_in_text
from Rattle.beads_rattle.specs.EdgeText use uni_lower
from Rattle.beads_rattle.specs.Links use dep_list
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Show use show
from Rattle.beads_rattle.specs.Text use ext_title, is_external_exact
from Rattle.beads_rattle.specs.Tree use dep_tree
from Rattle.beads_rattle.types use Order, links-Direction as Direction, tree-TreeMode as TreeMode
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

_NOW = f"(or_no_date (date {listed(shown_at(NOW * 10**9))}))"

_UNIT_JSONL = b'{"id":"a-xyz1","title":"T","status":"open","priority":2,"issue_type":"task","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
_UNIT_CFG = b"issue_prefix: zz\n"

# Direct unit equations for core EdgeMisc / Text / Relations functions.
lines.extend([
    f"pub edgems_unit_unicode_lower_ascii : uni_lower {listed(b'AbC-1')} ≡ {listed(b'abc-1')}\n"
    "edgems_unit_unicode_lower_ascii = refl\n",
    f"pub edgems_unit_unicode_lower_umlaut : uni_lower {listed('Über'.encode())} ≡ {listed('über'.encode())}\n"
    "edgems_unit_unicode_lower_umlaut = refl\n",
    f"pub edgems_unit_ext_exact_yes : is_external_exact {listed(b'external:p:c')} ≡ true\n"
    "edgems_unit_ext_exact_yes = refl\n",
    f"pub edgems_unit_ext_exact_no : is_external_exact {listed(b'External:p:c')} ≡ false\n"
    "edgems_unit_ext_exact_no = refl\n",
    f"pub edgems_unit_ext_title : ext_title {listed(b'external:proj:cap')} ≡ {listed('⏳ proj:cap'.encode())}\n"
    "edgems_unit_ext_title = refl\n",
    f"pub edgems_unit_completions_unknown : completions_script {listed(b'zsh')} ≡ None\n"
    "edgems_unit_completions_unknown = refl\n",
    f"pub edgems_unit_resolve_in_text_hit : resolve_in_text {listed(b'xyz')} {listed(_UNIT_JSONL)} ≡ Some {listed(b'a-xyz1')}\n"
    "edgems_unit_resolve_in_text_hit = refl\n",
    f"pub edgems_unit_cfg_set_multiline : is_refused (config_set_ext true true {listed(b'notes')} {listed(b'line1\nline2')} {listed(b'.beads/config.yaml')} {listed(_UNIT_CFG)}) ≡ false\n"
    "edgems_unit_cfg_set_multiline = refl\n",
    f"pub edgems_unit_cfg_del_ext : is_refused (config_delete_file_ext {listed(b'issue_prefix')} {listed(_UNIT_CFG)}) ≡ false\n"
    "edgems_unit_cfg_del_ext = refl\n",
])


def _closing_rec():
    return (
        f"(record {{ reason = None; session = None; comment = None; next = false; force = false; actor = {listed(b'unknown')} }})"
    )


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] == 2:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    if not words:
        return None
    cmd = words[0]
    raw_out = unpack(case["out"])
    stdout = raw_out.partition(NEXT)[0]
    at = clock_in(arguments)
    now_t = f"(or_no_date (date {listed(shown_at(at))}))"

    if cmd in ("completions", "completion") and len(words) == 2:
        return f"completions_script {listed(words[1].encode())} ≡ Some {listed(stdout)}"

    if name.startswith("edgems_close_partial_"):
        no_db = "true" if "--no-db" in words else "false"
        is_json = "true" if "--json" in words else "false"
        ids = [w for w in words[1:] if not w.startswith("-")]
        call = f"issues_close_partial {now_t} {no_db} {is_json} {_closing_rec()} {texts(ids)} [] false {listed(text)}"
        if case["exit"] == 0:
            left_there = {p: c for p, _, c in json.loads(raw_out.partition(NEXT)[2])}
            last_id = (left_there.get(".beads/last-touched", "").splitlines() or [""])[0].encode()
            file_b = left_there[".beads/issues.jsonl"].encode()
            return (
                f"{call} ≡ Ok (record {{ status = 0; out = {listed(stdout)}; err = []; "
                f"file = Some {listed(file_b)}; last_id = {listed(last_id)} }})"
            )
        if case["exit"] == 3 and is_json == "true":
            left_there = {p: c for p, _, c in json.loads(raw_out.partition(NEXT)[2])}
            last_id = (left_there.get(".beads/last-touched", "").splitlines() or [""])[0].encode()
            file_opt = f"Some {listed(left_there['.beads/issues.jsonl'].encode())}" if no_db == "true" and last_id else "None"
            return (
                f"{call} ≡ Ok (record {{ status = 3; out = {listed(stdout)}; err = []; "
                f"file = {file_opt}; last_id = {listed(last_id)} }})"
            )
        if case["exit"] == 3 and is_json == "false":
            return f"is_refused ({call}) ≡ false"
        return None

    if cmd == "show" and "--json" in words:
        ids = [w for w in words[1:] if not w.startswith("-")]
        call = f"show [] {texts(ids)} {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return f"is_refused ({call}) ≡ true"

    if cmd == "ready" and "--json" in words:
        call = f"ready {database_second(at)} 0 Order.Hybrid false {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return f"is_refused ({call}) ≡ true"

    if cmd == "blocked" and "--json" in words:
        call = f"blocked 50 {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return None

    if cmd == "list" and "--json" in words and "--db" not in words:
        call = f"list 0 (record {{ states = []; kinds = []; labels = []; all = false }}) {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return f"is_refused ({call}) ≡ true"

    if cmd == "dep" and len(words) >= 3 and words[1] == "list" and "--json" in words:
        call = f"dep_list true Direction.Down None {listed(words[2].encode())} {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return None

    if cmd == "dep" and len(words) >= 3 and words[1] == "tree" and "--json" in words:
        call = f"dep_tree TreeMode.Json Direction.Down 10 {listed(words[2].encode())} {listed(text)}"
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(stdout)}"
        return None

    if name == "edgems_cfg_anchor_list":
        files = json.loads(text)
        cfg = files[".beads/config.yaml"].encode()
        return f"config_list_single_run_ext true {listed(b'Project')} (Some {listed(cfg)}) ≡ Ok {listed(stdout)}"

    return None
