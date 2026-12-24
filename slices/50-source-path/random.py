"""Random workspaces and commands for slice 50 (`50-source-path`: S71.1)."""
import base64
import gzip
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATABASES = {}
for _kind, _files in json.loads((ROOT / "legacy" / "databases" / "databases.json").read_text()).items():
    for _name, _data in _files.items():
        _raw = gzip.decompress(base64.b64decode(_data.removeprefix("gz:")))
        DATABASES.setdefault(_kind, {})[_name] = f"stored:{_kind}/{_name}@{hashlib.sha256(_raw).hexdigest()[:8]}"

T = "2026-01-02T03:04:05Z"


def _issue(iid, title="One", status="open", priority=2):
    return {
        "id": iid,
        "title": title,
        "status": status,
        "priority": priority,
        "issue_type": "task",
        "created_at": T,
        "updated_at": T,
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }


def _jsonl(*rows):
    return "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows)


ONE_JSONL = _jsonl(_issue("a-1", title="One"))
TWO_JSONL = _jsonl(_issue("a-1", title="One"), _issue("a-2", title="Two"))


def _stored_db(kind, text=None, extra=None):
    files = {}
    for name, ref in DATABASES[kind].items():
        if name in ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
            continue
        files[f".beads/{name}"] = ref
    if text is not None:
        files[".beads/issues.jsonl"] = text
    if ".beads/config.yaml" not in files:
        files[".beads/config.yaml"] = "issue_prefix: zz\n"
    if extra:
        files.update(extra)
    return files


YAML_CONFIGS = [
    "issue_prefix: zz\n",
    "issue_prefix: 0x10\n",
    "issue_prefix: 0o10\n",
    "issue_prefix: 0b101\n",
    "issue_prefix: +42\n",
    'issue_prefix: "p\\x71\\u0032"\n',
    "issue_prefix: 'p''q'\n",
    "issue_prefix: zz\ndefault_priority: 1\n",
    "issue_prefix: zz\ndefault_type: spike\n",
    "issue_prefix: zz\nmin_hash_length: 5\nmax_hash_length: 6\n",
    "issue_prefix: zz\nmax_collision_prob: 0.01\n",
    "issue_prefix: zz\nno-db: true\n",
]


def _rand_create(rng):
    layout = rng.choice(["plain", "plain", "empty", "empty_cfg", "clean_db", "lived_db", "redirect", "env_dir", "subdir", "symlink"])
    title = f"Task {rng.randint(1, 999)}"
    args = ["@bundle"]
    if layout == "plain":
        cfg = rng.choice(YAML_CONFIGS)
        jl = ONE_JSONL if rng.random() < 0.7 else TWO_JSONL
        files = {".beads/issues.jsonl": jl, ".beads/config.yaml": cfg}
    elif layout == "empty":
        files = {".beads/": "mode:755:"}
    elif layout == "empty_cfg":
        files = {".beads/config.yaml": "issue_prefix: zz\n"}
    elif layout == "clean_db":
        files = _stored_db("clean", text=ONE_JSONL)
    elif layout == "lived_db":
        files = _stored_db("lived", text=None)
    elif layout == "redirect":
        files = {
            ".beads/redirect": "../other/.beads\n",
            "other/.beads/issues.jsonl": ONE_JSONL,
            "other/.beads/config.yaml": "issue_prefix: zz\n",
        }
    elif layout == "env_dir":
        args.append("@BEADS_DIR=alt/.beads")
        files = {"alt/.beads/issues.jsonl": ONE_JSONL, "alt/.beads/config.yaml": "issue_prefix: zz\n"}
    elif layout == "subdir":
        args.append("@in=sub")
        files = {".beads/issues.jsonl": ONE_JSONL, ".beads/config.yaml": "issue_prefix: zz\n", "sub/.keep": ""}
    else:
        args.append("@in=lnk")
        files = {
            "real/.beads/issues.jsonl": ONE_JSONL,
            "real/.beads/config.yaml": "issue_prefix: zz\n",
            "lnk": "link:real",
        }

    args += ["create", title]
    mode = rng.choice(["auto", "auto", "noflush", "dry"] if layout == "empty" else ["auto", "auto", "noflush", "nodb", "dry"])
    if mode == "noflush":
        args.append("--no-auto-flush")
    elif mode == "nodb":
        args.append("--no-db")
    elif mode == "dry":
        args.append("--dry-run")
    if rng.random() < 0.65:
        args.append("--json")
    elif rng.random() < 0.25:
        args.append("--silent")
    return args, json.dumps(files).encode()


def _rand_create_file(rng):
    n = rng.randint(1, 3)
    md = "".join(f"## Item {i} {rng.randint(1, 99)}\n\nBody {i}.\n\n" for i in range(1, n + 1))
    use_db = rng.random() < 0.35
    if use_db:
        files = _stored_db("clean", text=ONE_JSONL, extra={"tasks.md": md})
    else:
        files = {".beads/issues.jsonl": ONE_JSONL, ".beads/config.yaml": "issue_prefix: zz\n", "tasks.md": md}
    args = ["@bundle", "create", "--file", "tasks.md"]
    if rng.random() < 0.3:
        args.append("--no-auto-flush")
    elif rng.random() < 0.2:
        args.append("--no-db")
    elif rng.random() < 0.15:
        args.append("--dry-run")
    if rng.random() < 0.65:
        args.append("--json")
    return args, json.dumps(files).encode()


def _rand_update_path(rng):
    kind = rng.choice(["fresh_set", "fresh_clear", "lived_set", "lived_clear", "lived_title_noflush"])
    args = ["@bundle", "update"]
    if kind in ("fresh_set", "fresh_clear"):
        files = {".beads/issues.jsonl": TWO_JSONL, ".beads/config.yaml": "issue_prefix: zz\n"}
        target = rng.choice(["a-1", "a-2"])
        val = f"/repo/path/{rng.randint(1, 99)}" if kind == "fresh_set" else ""
        args += [target, "--source-repo-path", val]
        if rng.random() < 0.3:
            args.append("--no-auto-flush")
    elif kind in ("lived_set", "lived_clear"):
        files = _stored_db("lived", text=None)
        target = rng.choice(["a-1", "a-2"])
        val = f"/repo/path/{rng.randint(1, 99)}" if kind == "lived_set" else ""
        args += [target, "--source-repo-path", val]
        if rng.random() < 0.3:
            args.append("--no-auto-flush")
    else:
        files = _stored_db("lived", text=None)
        args += ["a-1", "--title", f"Title {rng.randint(1, 99)}", "--no-auto-flush"]
    if rng.random() < 0.65:
        args.append("--json")
    return args, json.dumps(files).encode()


def _rand_q(rng):
    cfg = rng.choice([
        "issue_prefix: zz\n",
        "issue_prefix: zz\ndefault_priority: 1\ndefault_type: bug\nmin_hash_length: 5\n",
    ])
    files = {".beads/issues.jsonl": ONE_JSONL, ".beads/config.yaml": cfg}
    args = ["@bundle", "q", f"Quick {rng.randint(1, 999)}"]
    if rng.random() < 0.65:
        args.append("--json")
    return args, json.dumps(files).encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.55:
        return _rand_create(rng)
    if r < 0.72:
        return _rand_create_file(rng)
    if r < 0.92:
        return _rand_update_path(rng)
    return _rand_q(rng)
