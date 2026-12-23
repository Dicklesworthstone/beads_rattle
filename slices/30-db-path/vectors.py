"""Equations for slice 30 (`--db PATH`, S49): checks DbPath pure path classification on all dbpath_* goldens."""

import posixpath

PREFIXES = ("dbpath_",)
MODULE = "VectorsDbPath"
HEAD = """-- Goldens of slice 30 (`--db PATH`, S49) as equations of DbPath. vectors.py writes this: don't edit.

from Rattle.beads_rattle.specs.DbPath use beads_dir_of, classify, is_underscore_dir, sibling_jsonl
from Rattle.beads_rattle.types use dbpath-DbPlace as DbPlace
from RattleGenerated.Prelude use None, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
"""


def _last_db_value(arguments):
    """Extract the winning `--db` value from oracle arguments (skipping `@...` prefixes)."""
    args = [w for w in arguments if not w.startswith("@")]
    found = None
    i = 0
    while i < len(args):
        w = args[i]
        if w == "--":
            break
        if w == "--db":
            if i + 1 < len(args):
                found = args[i + 1]
                i += 2
                continue
            return None
        if w.startswith("--db="):
            found = w[5:]
        i += 1
    return found


def _py_beads_dir_of(path):
    """Reference Python model of br's `beads_dir_from_db_path` (deepest `.beads`/`_beads` ancestor)."""
    parts = path.split("/")
    pos = 0
    found = None
    for idx, comp in enumerate(parts):
        if comp in (".beads", "_beads"):
            found = pos + len(comp)
        pos += len(comp) + 1
    return path[:found] if found is not None else None


def _py_norm_abs(raw_db, cwd):
    """Lexical absolute normalization inside the synthetic workspace `/w`."""
    joined = raw_db if raw_db.startswith("/") else f"{cwd}/{raw_db}"
    return posixpath.normpath(joined)


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2:
        return None
    raw_db = _last_db_value(arguments)
    if not raw_db:
        return None
    raw_bytes = raw_db.encode("utf-8")

    # Derive expected beads_dir_of(raw_db)
    derived = _py_beads_dir_of(raw_db)
    if name in ("dbpath_underscore_beads_refused",):
        return f"is_underscore_dir {listed(derived.encode())} ≡ true"
    if name in ("dbpath_missing_beads_dir", "dbpath_abs_missing_beads", "dbpath_with_help_bad_db",
                "dbpath_cmd_orphans_bad_db", "dbpath_opt_caps_bad_db", "dbpath_opt_schema_bad_db",
                "dbpath_opt_robot_docs_bad_db", "dbpath_opt_doc_caps_bad_db", "dbpath_opt_doc_robot_bad_db",
                "dbpath_opt_doc_explain_list_bad", "dbpath_opt_doc_health_bad", "dbpath_opt_doc_ls_bad",
                "dbpath_opt_doc_flat_bad"):
        return f"beads_dir_of {listed(raw_bytes)} ≡ Some {listed(derived.encode())}"
    if name in ("dbpath_db_is_beads_dir", "dbpath_db_is_beads_dir_nodb"):
        return f"classify {listed(b'/w/.beads')} {listed(b'/w/.beads')} ≡ DbPlace.DirDb"
    if name in ("dbpath_ext_nodir", "dbpath_ext_nodir_nodb", "dbpath_abs_missing"):
        return f"beads_dir_of {listed(raw_bytes)} ≡ None"

    # Compute normalized path and workspace beads_dir under synthetic root `/w`.
    cwd = "/w"
    for w in arguments:
        if w.startswith("@in="):
            cwd = "/w/" + w[4:]
    norm_db = _py_norm_abs(raw_db, cwd)
    if derived is not None:
        norm_beads = _py_norm_abs(derived, cwd)
    else:
        # External --db: check BEADS_DIR / BEADS_DB override if present, else `/w/.beads`
        norm_beads = "/w/.beads"
        for w in arguments:
            if w.startswith("@BEADS_DB="):
                env_bd = _py_beads_dir_of(w[10:])
                if env_bd:
                    norm_beads = _py_norm_abs(env_bd, cwd)
            elif w.startswith("@BEADS_DIR="):
                norm_beads = _py_norm_abs(w[11:], cwd)

    # Check classify + sibling_jsonl on every answered path shape!
    if name in ("dbpath_ext_cwd_sibling", "dbpath_ext_other_sibling", "dbpath_ext_sub_inside_beads",
                "dbpath_ext_cwd_empty", "dbpath_ext_other_empty"):
        sib = posixpath.join(posixpath.dirname(norm_db), "issues.jsonl")
        return f"sibling_jsonl {listed(norm_db.encode())} false ≡ Some {listed(sib.encode())}"

    if name in ("dbpath_trailing_slash",):
        return f"classify {listed(b'/w/.beads/beads.db/')} {listed(b'/w/.beads')} ≡ DbPlace.StandardDb"

    parent, fname = posixpath.split(norm_db)
    if norm_db == norm_beads:
        expected = "DbPlace.DirDb"
    elif parent == norm_beads and fname == "beads.db":
        expected = "DbPlace.StandardDb"
    elif parent == norm_beads:
        expected = "DbPlace.NamedDb"
    else:
        expected = "DbPlace.ExternalDb"
    return f"classify {listed(norm_db.encode())} {listed(norm_beads.encode())} ≡ {expected}"
