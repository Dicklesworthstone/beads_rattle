"""Random trackers and `query run` / `query list` / `query save` questions for slice 33 (`33-query-text`, S53)."""
import ast
import base64
import gzip
import hashlib
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("random_cases", ROOT / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

_DBS = json.loads((ROOT / "legacy" / "databases" / "databases.json").read_text())
_CLEAN_DB_BYTES = gzip.decompress(base64.b64decode(_DBS["clean"]["beads.db"].removeprefix("gz:")))
_CLEAN_DB = f"stored:clean/beads.db@{hashlib.sha256(_CLEAN_DB_BYTES).hexdigest()[:8]}"


def _load_patch(var_name):
    tree = ast.parse((pathlib.Path(__file__).resolve().parent / "cases.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var_name:
                    return ast.literal_eval(node.value)
    raise RuntimeError(f"{var_name} not found in cases.py")


_DB_SPEC = _CLEAN_DB + "|" + _load_patch("_QTEXT_PATCH")
_SAVED_DB_SPEC = _CLEAN_DB + "|" + _load_patch("_QTEXT_SAVED_PATCH")

ISSUE_STATUSES = [
    "open", "in_progress", "blocked", "deferred", "closed", "tombstone", "pinned",
    "CAF\u00c9", "\u0130tem", "\u023abc", "\u023eest", "\u2c62ab", "\u039f\u03a3",
    "\u03a3\u0391", "s", "\u017f", "\u00b5", "\u03bc", "\u00df", "\ua7ce", "\U00016ea0",
]
ISSUE_TYPES = [
    "task", "bug", "feature", "epic", "CAF\u00c9", "\u0130tem", "\u023abc", "\u2c62ab",
    "\u039f\u03a3", "\u03a3\u0391", "s", "\u017f", "\u00b5", "\u03bc", "\u00df", "\ua7ce", "\U00016ea0",
]
TEXT_POOL = [
    "caf\u00e9 latte", "CAF\u00c9 brew", "has i\u0307 dot", "has \u0130 capital",
    "plain i only", "has k and \u017f long s", "has \u212a kelvin", "Greek \u03bf\u03c2 end",
    "Greek \u03bf\u03c3 mid", "Has \u03a3\u0391 start", "Has \u039f\u03a3 final",
    "has \u00b5 micro and \u03bc mu", "has \u023a and \u2c65", "has \u2c62 and \u026b",
    "has \u1e9e and \u00df", "has \ua7ce and \ua7cf", "has \U00016ea0 and \U00016ebb",
    "=Formula \"quote\"\x07 %_\\", "Alpha plain", "z title", "\u00c9 upper", "B title",
]
GOOD_QUERIES = [
    "all", "plain", "  all  ", "s_kelvin", "s_desc", "s_notes", "s_type", "s_title", "s_longs",
]
CUSTOM_QUERIES = [
    "caf\u00e9", "\u00a0caf\u00e9\u3000", "s_idot", "s_sigma",
]
SAVED_ALL_QUERIES = [
    "plain", "sv_status", "sv_type", "sv_assignee", "sv_unassigned", "sv_id",
    "sv_label", "sv_label_any", "sv_exclude_label", "sv_priority", "sv_pmin", "sv_pmax",
    "sv_title", "sv_desc", "sv_notes", "sv_all", "sv_limit", "sv_offset",
    "sv_sort", "sv_reverse", "sv_deferred", "sv_overdue", "sv_combined",
]
BAD_QUERIES = ["s_bad_st", "s_bad_sort", "bad_json", "nope"]
BUILTIN_STATUSES = [
    "open", "closed", "deferred", "inprogress", "tombstone", "BLOC\u212aED", " \u00a0ALL\t ",
]
FILTER_STATUSES = [
    "CAF\u00c9", "\u0130TEM", "i\u0307tem", "\u023aBC", "\u023eEST", "BLOC\u212aED", "\u2c62AB",
    "\u039f\u03a3", "\u03bf\u03c3", "\u03a3\u0391", "\u017f", "s", "\u00b5", "\u03bc",
    "\u1e9e", "\ua7ce", "\U00016ea0", " \u00a0ALL\t ", "open", "closed", "deferred",
    "inprogress", "tombstone", "UNKNOWN_\u00c9", "",
]
FOLD_VARIANTS = {
    "CAF\u00c9": ["CAF\u00c9", "caf\u00e9", "Caf\u00e9"],
    "\u0130tem": ["\u0130TEM", "i\u0307tem"],
    "\u023abc": ["\u023aBC", "\u2c65bc"],
    "\u023eest": ["\u023eEST", "\u2c66est"],
    "\u2c62ab": ["\u2c62AB", "\u026bab"],
    "\u039f\u03a3": ["\u039f\u03a3", "\u03bf\u03c2"],
    "\u03a3\u0391": ["\u03a3\u0391", "\u03c3\u03b1"],
    "blocked": ["BLOC\u212aED", "blocked"],
    "\u00df": ["\u1e9e", "\u00df"],
    "\ua7ce": ["\ua7ce", "\ua7cf"],
    "\U00016ea0": ["\U00016ea0", "\U00016ebb"],
}
FILTER_TYPES = [
    "CAF\u00c9", "\u0130TEM", "TAS\u212a", "\u2c62AB", "\u023aBC", "\u03a3\u0391",
    "\u017f", "\u00b5", "\u03bc", "\u1e9e", "\ua7ce", "\U00016ea0", "task", "bug", "unknown_\u00e9",
]
NEEDLES = [
    "\u00c9", "\u00e9", "\u0130", "i\u0307", "i", "I", "\u212a", "k", "\u017f", "s",
    "\u00b5", "\u03bc", "\u039f\u03a3", "\u03a3", "\u023a", "\u2c62", "\u1e9e", "\u00df",
    "\ua7ce", "\ua7cf", "\U00016ea0", "caf\u00e9", "CAF\u00c9", "", "%_\\",
]
GOOD_JSON_FIELDS = [
    "id,title,status", "\u00a0id\u00a0, title, issue_type, assignee",
    "id,description,notes,dependency_count,dependent_count",
]
BAD_JSON_FIELDS = ["id,\u00e9", "id,bogus"]
CSV_FIELDS = [
    "id,title", "\u00a0id\u00a0, title, status, issue_type", "id,\u00e9,title",
]
GOOD_PRIOS = ["0", "P1", "\u00a0P1\u00a0", "0-2", "+1,-0"]
BAD_PRIOS = ["9", "3-1"]
GOOD_SORTS = ["title", "priority", "created", "created_at", "updated", "updated_at"]


def _random_tracker(rng):
    count = rng.choices([0, 1, 3, 5, 7], weights=[1, 2, 4, 4, 3])[0]
    if count == 0:
        return [], ""
    names = [f"a-{i}" for i in range(1, count + 1)]
    if count >= 4 and rng.random() < 0.5:
        names[1] = "a-1.1"
        names[2] = "a-1.10"
    rows = []
    for name in names:
        row = shared.issue(rng, False, name, names)
        row["title"] = rng.choice(TEXT_POOL)
        st = rng.choice(ISSUE_STATUSES)
        row["status"] = st
        if st in ("closed", "tombstone"):
            row["closed_at"] = "2026-01-05T00:00:00Z"
        row["issue_type"] = rng.choice(ISSUE_TYPES)
        row["description"] = rng.choice(TEXT_POOL) if rng.random() < 0.85 else None
        row["notes"] = rng.choice(TEXT_POOL) if rng.random() < 0.85 else None
        asn = rng.choice([None, "", "\u00c9va", "alice"])
        if asn is None:
            row.pop("assignee", None)
        else:
            row["assignee"] = asn
        row["labels"] = rng.sample(["fe", "be", "urgent"], rng.randint(0, 2))
        row["is_template"] = rng.random() < 0.1
        if rng.random() < 0.40:
            row["due_at"] = rng.choice(["2026-01-01T00:00:00Z", "2027-01-01T00:00:00Z"])
        if rng.random() < 0.25:
            row["defer_until"] = "2027-01-01T00:00:00Z"
        if row["description"] is None:
            row.pop("description", None)
        if row["notes"] is None:
            row.pop("notes", None)
        rows.append(row)
    lines = [json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows]
    return rows, ("\n".join(lines) + "\n")


def _pick_valid_status(rng, rows):
    if rows and rng.random() < 0.75:
        st = rng.choice(rows)["status"]
        if st in FOLD_VARIANTS:
            return rng.choice(FOLD_VARIANTS[st])
        return st
    return rng.choice(BUILTIN_STATUSES)


def case(rng, folder):
    rows, jsonl_text = _random_tracker(rng)
    if rng.random() < 0.02:
        jsonl_text = "{\n"
    use_saved_all = rng.random() < 0.40
    db_spec = _SAVED_DB_SPEC if use_saved_all else _DB_SPEC
    bundle_data = json.dumps(
        {".beads/config.yaml": "issue_prefix: zz\n", ".beads/issues.jsonl": jsonl_text, ".beads/beads.db": db_spec},
        ensure_ascii=False,
    ).encode("utf-8")

    # Occasional `query list` across all 23 saved queries
    if rng.random() < 0.08:
        args = ["@bundle"]
        if rng.random() < 0.35:
            args.append("@BR_OUTPUT_FORMAT=" + rng.choice(["text", "json", "toon"]))
        args += ["query", "list"]
        if rng.random() < 0.40:
            args.append("--json")
        if rng.random() < 0.15:
            args.append("-q")
        return args, bundle_data

    # Randomized `query save` covering valid (all 29 options, JSON/text/TOON/-q, with/without DB) and invalid cases
    if rng.random() < 0.20:
        no_existing_db = rng.random() < 0.15
        if no_existing_db:
            if rng.random() < 0.25:
                save_bundle = json.dumps({".beads/config.yaml": "issue_prefix: zz\n"}, ensure_ascii=False).encode("utf-8")
                args = ["@bundle"]
            else:
                save_bundle = jsonl_text.encode("utf-8")
                args = []
        else:
            save_bundle = bundle_data
            args = ["@bundle"]
        if rng.random() < 0.30:
            args.append("@BR_OUTPUT_FORMAT=" + rng.choice(["text", "json", "toon", "csv"]))
        args += ["query", "save"]
        r_kind = rng.random()
        if r_kind < 0.28:
            kind = rng.choice(["dup", "colon", "slash", "empty", "prio", "pmin", "pmax", "sort", "nodb", "badfmt"])
            if kind == "dup":
                args += [rng.choice(["plain", "\u00a0plain\u3000", "bad_json"]), "--type", "bug", "--json"]
            elif kind == "colon":
                args += ["a:b", "--overdue", "--json"]
            elif kind == "slash":
                args += ["a/b", "--all", "--json"]
            elif kind == "empty":
                args += ["\u00a0\u3000", "--json"]
            elif kind == "prio":
                args += ["e_p", "--priority", rng.choice(BAD_PRIOS), "--json"]
            elif kind == "pmin":
                args += ["e_pmin", "--priority-min", "5", "--json"]
            elif kind == "pmax":
                args += ["e_pmax", "--priority-max", "5", "--json"]
            elif kind == "sort":
                args += ["e_s", "--sort", rng.choice(["bogus", "PRIORITY"]), "--json"]
            elif kind == "nodb":
                args += ["e_nd", "--no-db", "--overdue", "--json"]
            else:
                args += ["e_f", "--format", "bogus"]
            return args, save_bundle
        qname = rng.choice(["new_q", "\u00a0trim_q\u3000", "na\u00efve_q", "123", "a\x1b[31mb"])
        args.append(qname)
        if rng.random() < 0.40:
            args += [rng.choice(["-d", "--description"]), rng.choice(["", "My query", "Caf\u00e9 \u00e9"])]
        if rng.random() < 0.35:
            args += [rng.choice(["-s", "--status"]), rng.choice(["open", "CAF\u00c9", "", "nonexistent_\u00e9"])]
        if rng.random() < 0.35:
            args += [rng.choice(["-t", "--type"]), rng.choice(["bug", "\u0130tem", ""])]
        if rng.random() < 0.25:
            args += ["--assignee", rng.choice(["", "alice", "\u00c9va"])]
        if rng.random() < 0.20:
            args.append("--unassigned")
        if rng.random() < 0.20:
            args += ["--id", "a-1"]
        if rng.random() < 0.25:
            args += [rng.choice(["-l", "--label"]), rng.choice(["fe", "urgent"])]
        if rng.random() < 0.20:
            args += ["--label-any", "be"]
        if rng.random() < 0.20:
            args += ["--exclude-label", "skip"]
        if rng.random() < 0.30:
            args += [rng.choice(["-p", "--priority"]), rng.choice(["", "0-1,P4", "\u00a0P2\u3000"])]
        if rng.random() < 0.20:
            args += ["--priority-min", rng.choice(["0", "1", "3"])]
        if rng.random() < 0.20:
            args += ["--priority-max", rng.choice(["1", "2", "4"])]
        if rng.random() < 0.20:
            args += ["--title-contains", "Alpha"]
        if rng.random() < 0.20:
            args += ["--desc-contains", "Caf\u00e9"]
        if rng.random() < 0.20:
            args += ["--notes-contains", "\u03a9"]
        if rng.random() < 0.25:
            args.append(rng.choice(["-a", "--all"]))
        if rng.random() < 0.20:
            args += ["--limit", rng.choice(["0", "5"])]
        if rng.random() < 0.20:
            args += ["--offset", rng.choice(["0", "2"])]
        if rng.random() < 0.25:
            args += ["--sort", rng.choice(GOOD_SORTS)]
        if rng.random() < 0.20:
            args.append(rng.choice(["-r", "--reverse"]))
        if rng.random() < 0.20:
            args.append("--deferred")
        if rng.random() < 0.30:
            args.append("--overdue")
        for out_flag in ("--long", "--pretty", "--tree", "--wrap", "--stats"):
            if rng.random() < 0.12:
                args.append(out_flag)
        if rng.random() < 0.15:
            args += ["--format", rng.choice(["text", "json", "csv", "toon"])]
        if rng.random() < 0.15:
            args += ["--fields", "id,bogus_field"]
        if rng.random() < 0.45:
            args.append("--json")
        if rng.random() < 0.20:
            args.append("-q")
        return args, save_bundle

    args = ["@bundle"]
    if rng.random() < 0.30:
        args.append(rng.choice(["@clock=1790000000", "@clock=1790000000.25", "@clock=1750000000"]))
    if rng.random() < 0.12:
        args.append("@BR_OUTPUT_FORMAT=" + rng.choice(["text", "json", "toon"]))

    if use_saved_all:
        qname = rng.choice(SAVED_ALL_QUERIES)
    else:
        r_q = rng.random()
        if r_q < 0.75:
            qname = rng.choice(GOOD_QUERIES)
        elif r_q < 0.92:
            qname = rng.choice(CUSTOM_QUERIES)
        else:
            qname = rng.choice(BAD_QUERIES)
    args += ["query", "run", qname]

    fmt = rng.choice(["json", "text", "csv", "toon"])
    if fmt == "json":
        args.append(rng.choice(["--json", "--format=json"]))
    elif fmt in ("csv", "toon"):
        args += ["--format", fmt]
    if rng.random() < 0.10:
        args.append("-q")
    if rng.random() < 0.02:
        args.append("--no-db")

    if rng.random() < 0.45:
        if rng.random() < 0.85:
            args += ["-s", _pick_valid_status(rng, rows)]
        else:
            args += ["-s", rng.choice(FILTER_STATUSES)]
        if rng.random() < 0.15:
            args += ["-s", _pick_valid_status(rng, rows)]
    if rng.random() < 0.40:
        args += ["-t", rng.choice(FILTER_TYPES)]
    if rng.random() < 0.40:
        args += ["--desc-contains", rng.choice(NEEDLES)]
    if rng.random() < 0.40:
        args += ["--notes-contains", rng.choice(NEEDLES)]
    if rng.random() < 0.20:
        args += ["--title-contains", rng.choice(NEEDLES)]
    if rng.random() < 0.18:
        args += ["--assignee", rng.choice(["", "\u00c9va", "\u00e9va", "alice"])]
    if rng.random() < 0.10:
        args.append("--unassigned")
    if rng.random() < 0.18:
        args += ["-p", rng.choice(GOOD_PRIOS if rng.random() < 0.92 else BAD_PRIOS)]
    if rng.random() < 0.12:
        args += ["--priority-min", rng.choice(["0", "1", "2"] if rng.random() < 0.93 else ["5"])]
    if rng.random() < 0.12:
        args += ["--priority-max", rng.choice(["2", "4"] if rng.random() < 0.93 else ["5"])]
    if rng.random() < 0.15:
        args += ["-l", rng.choice(["fe", "be", "\u00c9tiq"])]
    if rng.random() < 0.12:
        args += ["--label-any", rng.choice(["fe", "urgent"])]
    if rng.random() < 0.10:
        args += ["--exclude-label", rng.choice(["be", "urgent"])]
    if rng.random() < 0.30:
        args.append("-a")
    if rng.random() < 0.18:
        args.append("--deferred")
    if rng.random() < 0.28:
        args.append("--overdue")
    if rng.random() < 0.30:
        args += ["--sort", rng.choice(GOOD_SORTS if rng.random() < 0.92 else ["bogus"])]
    if rng.random() < 0.20:
        args.append("-r")
    if rng.random() < 0.20:
        args += ["--limit", rng.choice(["0", "1", "3"])]
    if rng.random() < 0.15:
        args += ["--offset", rng.choice(["0", "1", "4"])]

    if fmt == "json" and rng.random() < 0.30:
        args += ["--fields", rng.choice(GOOD_JSON_FIELDS if rng.random() < 0.90 else BAD_JSON_FIELDS)]
    elif fmt == "csv" and rng.random() < 0.35:
        args += ["--fields", rng.choice(CSV_FIELDS)]
    elif fmt == "toon":
        if rng.random() < 0.25:
            args.append("--stats")
        if rng.random() < 0.25:
            args += ["--fields", rng.choice(GOOD_JSON_FIELDS if rng.random() < 0.90 else BAD_JSON_FIELDS)]
    elif fmt == "text":
        if rng.random() < 0.20:
            args.append("--long")
        if rng.random() < 0.20:
            args.append("--pretty")
        if rng.random() < 0.20:
            args.append("--tree")
        if rng.random() < 0.15:
            args += ["--fields", rng.choice(GOOD_JSON_FIELDS + BAD_JSON_FIELDS)]

    return args, bundle_data
