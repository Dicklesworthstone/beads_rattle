"""Random trackers and questions for slice 14: capabilities, schema, robot-docs, doctor docs, query."""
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

_P1 = "27=02|95=02|163844=0a0a89000fed0f850ee90e550db10ba80b550b330ac30a89|166537=380a033d4773617665645f71756572793a6d697373696e675f646174657b226e616d65223a20226d64222c202266696c74657273223a207b7d7d6e090435813973617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a203330307d7d200803351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e51070425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d840606042d877173617665645f71756572793a66756c6c7b226e616d65223a202266756c6c222c20226465736372697074696f6e223a202245766572792066696c746572222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3030303030315a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d2c202261737369676e6565223a2022616c696365222c2022756e61737369676e6564223a20747275652c20226964223a205b22612d31225d2c20226c6162656c223a205b226665225d2c20226c6162656c5f616e79223a205b226265225d2c20226578636c7564655f6c6162656c223a205b22736b6970225d2c20227072696f72697479223a205b22302d31225d2c20227072696f726974795f6d696e223a20302c20227072696f726974795f6d6178223a20322c20227469746c655f636f6e7461696e73223a202274222c2022646573635f636f6e7461696e73223a202264222c20226e6f7465735f636f6e7461696e73223a20226e222c2022616c6c223a20747275652c20226c696d6974223a20352c20226f6666736574223a20312c2022736f7274223a20227469746c65222c202272657665727365223a20747275652c20226465666572726564223a20747275652c20226f766572647565223a20747275657d7d8121050439821b73617665645f71756572793a656d7074795f646573637b226e616d65223a202269676e6f7265645f696e6e65725f6e616d65222c20226465736372697074696f6e223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b2265787472615f69676e6f726564223a20312c20226c696d6974223a206e756c6c7d7d811104042d820773617665645f71756572793a6374726c7b226e616d65223a20226374726c222c20226465736372697074696f6e223a2022615c75303031625b33316d5c745c725c6e5c22625c22222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352b30323a3030222c202266696c74657273223a207b226c696d6974223a20317d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6602042b813373617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30352e3132335a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0a0f22000ff00f710fdc0f580f3f0fc70fb20f970f820f22|171810=1c033d0173617665645f71756572793a6d697373696e675f646174650a1803350173617665645f71756572793a6261645f7072696f091803350173617665645f71756572793a6261645f6a736f6e081003250173617665645f71756572793a0714032d0173617665645f71756572793a66756c6c061a03390173617665645f71756572793a656d7074795f646573630514032d0173617665645f71756572793a6374726c0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02"
_P2 = "27=02|95=02|4100=001000000000|8018=0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|12281=000000000000000a000000001000000000|16376=00000000000000000a000000001000000000|20475=00000000000a000000001000000000|24568=0000000000000000|28676=001000000000|32739=00000000000000000000000000000000000000000000000000000000000a000000001000000000|36835=00000000000000000000000000000000000000000000000000000000000a000000001000000000|40891=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|65540=001000000000|69596=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|73692=0000000000000000000000000000000000000000000000000000000000000000000000000a000000001000000000|77793=00000000000000000000000000000000000000000000000000000000000000|163844=0b0bd3000fed0f890eed0e900e2a0db80d390cb60c940c260bd3|166867=510b0425810f73617665645f71756572793a7b226e616d65223a2022222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d6c0a0435813573617665645f71756572793a6261645f7072696f7b226e616d65223a20226270222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b227072696f726974795f6d696e223a20357d7d200903351f73617665645f71756572793a6261645f6a736f6e7b6e6f74206a736f6e8100080435815d73617665645f71756572793a756e61737369676e7b226e616d65223a2022756e61737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c2022756e61737369676e6564223a20747275657d7d7d070431815b73617665645f71756572793a61737369676e7b226e616d65223a202261737369676e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c202261737369676e6565223a2022616c696365227d7d7006042d814573617665645f71756572793a6c696d317b226e616d65223a20226c696d31222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275652c20226c696d6974223a20317d7d64050429813173617665645f71756572793a6f647b226e616d65223a20226f64222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b226f766572647565223a20747275657d7d5b04042f811973617665645f71756572793a706c61696e7b226e616d65223a2022706c61696e222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b7d7d811903042d821773617665645f71756572793a627567737b226e616d65223a202262756773222c20226465736372697074696f6e223a20224f70656e2062756773222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22737461747573223a205b226f70656e225d2c2022747970655f223a205b22627567225d7d7d6202042b812b73617665645f71756572793a616c6c7b226e616d65223a2022616c6c222c2022637265617465645f6174223a2022323032362d30312d30325430333a30343a30355a222c202266696c74657273223a207b22616c6c223a20747275657d7d|167940=0b0f16000ff00f160fdc0f720f400f270fc70f890f9e0fb10f59|171798=1003250173617665645f71756572793a0b1803350173617665645f71756572793a6261645f7072696f0a1803350173617665645f71756572793a6261645f6a736f6e091803350173617665645f71756572793a756e61737369676e081603310173617665645f71756572793a61737369676e0714032d0173617665645f71756572793a6c696d31061203290173617665645f71756572793a6f640515032f0173617665645f71756572793a706c61696e0414032d0173617665645f71756572793a627567730313032b0173617665645f71756572793a616c6c02|172033=0f7b000b|172045=480f370f220ef40e7b0dd80d780d590d38|175995=00000058000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000|176129=0fd2000b0ef5000fe90fbb0fab0f960f780f690f4d0f380f230f130ef5|180178=0000001700000000000000000000000000000000000000"

NO_WS = json.dumps({".beads": "not-a-dir"}).encode()


def _bundle_text(raw):
    if isinstance(raw, bytes):
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return "hex:" + raw.hex()
    return raw

CAP_PATHS = [
    "agents", "audit record", "blocked", "capabilities", "capacity exempt", "close",
    "comments", "comment add", "completion", "config unset", "coord status", "count",
    "create", "defer", "delete", "dep", "dep rm", "dep tree", "doctor", "doctor capabilities",
    "doctor robot_docs", "doctor migrate-schema plan", "doctor migrate-schema heal",
    "epic status", "gate report", "graph", "history prune", "info", "init",
    "label list-all", "lint", "list", "orphans", "q", "query", "query save", "query run",
    "ready", "reopen", "robot_docs guide", "schedule", "schema", "search", "show",
    "stale", "stats", "status", "sync", "undefer", "update", "vcs-status", "upgrade",
    "version", "where", "br dep rm", "  br   comments   add  ", "", "   ", "br", "help", "bogus",
]

SCHEMA_TARGETS = [
    None, "all", "issue", "issue-with-counts", "issue-details", "ready-issue", "stale-issue",
    "blocked-issue", "tree-node", "statistics", "coordination-status", "additive-reconciliation",
    "vcs-status", "error", "commands", "bogus",
]

DOCTOR_FILTERS = [
    None, "gitignore", "GITIGNORE", "  base_jsonl  ", "fm-state_files", "refuse_gates",
    "sqlite3", "zzzz_nothing", "", "   ",
]

EXPLAIN_IDS = [
    "base_jsonl", "fm-state_files-base-jsonl-missing-or-stale", "  base_jsonl  ",
    "rust_log", "sync.merge_pending", "dirty_bitmap", "schema.columns",
    "jsonl.parse", "bogus",
]

QUERY_NAMES = ["all", "bugs", "plain", "od", "lim1", "assign", "unassign", "bad_json", "bad_prio", "", "  bugs  ", "nope"]
STATUS_VALS = ["open", "in_progress", "inprogress", "blocked", "deferred", "closed", "tombstone", "pinned", "all", "bogus"]
TYPE_VALS = ["task", "bug", "feature", "epic", "chore", "docs", "question"]
PRIO_VALS = ["0", "1", "P0", "P2", "0-1", "0-2,4", "3-1", "9"]
SORT_VALS = ["priority", "created", "created_at", "updated", "updated_at", "title", "bogus"]
CSV_FIELDS = ["id,title", "id,title,status,priority,due_at,closed_at,defer_until,notes,external_ref,owner,description", "id,bogus,title"]
JSON_FIELDS = ["id,title,status", "id, id, title, labels, dependency_count, dependent_count", "id,bogus", ""]


def _fmt_env(rng):
    r = rng.random()
    if r < 0.12:
        return ["@BR_OUTPUT_FORMAT=" + rng.choice(["text", "json", "toon", "plain"])]
    if r < 0.2:
        return ["@TOON_DEFAULT_FORMAT=" + rng.choice(["text", "json", "toon"])]
    return []


def _fmt_flags(rng, allow_csv=False):
    out = []
    if rng.random() < 0.35:
        out.append("--json")
    if rng.random() < 0.45:
        choices = ["text", "json", "toon"] + (["csv"] if allow_csv else [])
        out += ["--format", rng.choice(choices)]
    if rng.random() < 0.2:
        out.append("-q")
    return out


def case(rng, folder):
    _, data = shared.case(rng, folder)
    pick = rng.random()
    if pick < 0.18:
        args = _fmt_env(rng) + ["capabilities"] + _fmt_flags(rng)
        if rng.random() < 0.65:
            args += [rng.choice(["--command", "--for"]), rng.choice(CAP_PATHS)]
        if rng.random() < 0.15:
            args.append("--stats")
        return args, data

    if pick < 0.32:
        args = _fmt_env(rng)
        if rng.random() < 0.3:
            args.append(rng.choice(["@clock=1790000000.123", "@clock=1790000000.1234", "@clock=1790000000.000000001"]))
        args.append("schema")
        target = rng.choice(SCHEMA_TARGETS)
        if target is not None:
            args.append(target)
        args += _fmt_flags(rng)
        if rng.random() < 0.15:
            args.append("--stats")
        return args, data

    if pick < 0.40:
        args = _fmt_env(rng) + [rng.choice(["robot-docs", "robot_docs"]), "guide"] + _fmt_flags(rng)
        if rng.random() < 0.15:
            args.append("--stats")
        return args, data

    if pick < 0.48:
        args = _fmt_env(rng) + ["doctor"]
        if rng.random() < 0.08:
            args.append("--git-runtime-files")
        args.append("capabilities")
        if rng.random() < 0.5:
            args += ["--format", rng.choice(["text", "json", "toon"])]
        flt = rng.choice(DOCTOR_FILTERS)
        if flt is not None:
            args += ["--command", flt]
        if rng.random() < 0.2:
            args.append("--json")
        if rng.random() < 0.2:
            args.append("-q")
        return args, data

    if pick < 0.54:
        args = _fmt_env(rng) + ["doctor", rng.choice(["robot-docs", "robot_docs"])]
        if rng.random() < 0.5:
            args += ["--format", rng.choice(["text", "json", "toon"])]
        if rng.random() < 0.2:
            args.append("--json")
        if rng.random() < 0.2:
            args.append("-q")
        return args, data

    if pick < 0.64:
        jpos = rng.choice(["none", "before", "after"])
        if rng.random() < 0.4:
            args = (["--json"] if jpos == "before" else []) + ["doctor", "explain", "--list"]
            if jpos == "after":
                args.append("--json")
            if rng.random() < 0.2:
                args.append("-q")
            return args, data
        args = ["@bundle"]
        if rng.random() < 0.3:
            args.append(rng.choice(["@clock=1790000000.1234", "@clock=1790000000.000000001"]))
        if jpos == "before":
            args.append("--json")
        args += ["doctor", "explain", rng.choice(EXPLAIN_IDS)]
        if jpos == "after":
            args.append("--json")
        return args, NO_WS

    if pick < 0.76:
        use_db = rng.random() < 0.65
        args = []
        if rng.random() < 0.2:
            args.append("@BR_OUTPUT_FORMAT=" + rng.choice(["text", "json"]))
        if use_db:
            if rng.random() < 0.5:
                b = json.dumps({".beads/issues.jsonl": '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n', ".beads/beads.db": _CLEAN_DB + "|" + _P1}).encode()
            else:
                b = json.dumps({".beads/issues.jsonl": _bundle_text(data), ".beads/beads.db": _CLEAN_DB + "|" + _P2}).encode()
            args = ["@bundle"] + args + ["query", "list"]
            if rng.random() < 0.5:
                args.append("--json")
            if rng.random() < 0.2:
                args.append("-q")
            return args, b
        args += ["query", "list"]
        if rng.random() < 0.5:
            args.append("--json")
        if rng.random() < 0.2:
            args.append("-q")
        if rng.random() < 0.2:
            args.append("--no-db")
        return args, data

    # query run with random issues + saved queries + CLI overrides
    b = json.dumps({".beads/issues.jsonl": _bundle_text(data), ".beads/beads.db": _CLEAN_DB + "|" + _P2}).encode()
    args = ["@bundle"]
    if rng.random() < 0.15:
        args.append(rng.choice(["@clock=1785000000", "@clock=1790000000"]))
    args += ["query", "run", rng.choice(QUERY_NAMES)]
    fmt_kind = rng.choice(["text", "json", "csv", "toon"])
    if fmt_kind == "json":
        args.append(rng.choice(["--json", "--format=json"]))
    elif fmt_kind in ("csv", "toon"):
        args += ["--format", fmt_kind]
    if rng.random() < 0.15:
        args.append("-q")
    if rng.random() < 0.25:
        args += ["-s", rng.choice(STATUS_VALS)]
    if rng.random() < 0.2:
        args += ["-t", rng.choice(TYPE_VALS)]
    if rng.random() < 0.2:
        args += ["-p", rng.choice(PRIO_VALS)]
    if rng.random() < 0.15:
        args += ["--priority-min", rng.choice(["0", "1", "2", "5"])]
    if rng.random() < 0.15:
        args += ["--priority-max", rng.choice(["2", "4", "5"])]
    if rng.random() < 0.15:
        args += ["--assignee", rng.choice(["alice", "bob"])]
    if rng.random() < 0.15:
        args.append("--unassigned")
    if rng.random() < 0.2:
        args += ["-l", rng.choice(["a", "b", "fe"])]
    if rng.random() < 0.15:
        args += ["--label-any", rng.choice(["a", "B", "be"])]
    if rng.random() < 0.15:
        args += ["--exclude-label", rng.choice(["a", "z_9"])]
    if rng.random() < 0.15:
        args += ["--title-contains", rng.choice(["T", "two", "%_\\"])]
    if rng.random() < 0.15:
        args += ["--desc-contains", rng.choice(["a", "two"])]
    if rng.random() < 0.15:
        args += ["--notes-contains", rng.choice(["a", "line"])]
    if rng.random() < 0.35:
        args.append("-a")
    if rng.random() < 0.25:
        args += ["--limit", rng.choice(["0", "1", "3"])]
    if rng.random() < 0.2:
        args += ["--offset", rng.choice(["0", "1", "5"])]
    if rng.random() < 0.3:
        args += ["--sort", rng.choice(SORT_VALS)]
    if rng.random() < 0.25:
        args.append("-r")
    if rng.random() < 0.2:
        args.append("--deferred")
    if rng.random() < 0.2:
        args.append("--overdue")
    if fmt_kind == "text":
        if rng.random() < 0.25:
            args.append("--long")
        if rng.random() < 0.25:
            args.append("--pretty")
        if rng.random() < 0.2:
            args.append("--tree")
        if rng.random() < 0.2:
            args.append("--wrap")
    elif fmt_kind == "csv" and rng.random() < 0.35:
        args += ["--fields", rng.choice(CSV_FIELDS)]
    elif fmt_kind == "json" and rng.random() < 0.35:
        args += ["--fields", rng.choice(JSON_FIELDS)]
    return args, b
