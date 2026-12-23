"""Random trackers, and the questions of slice 05: gate list, epic status, epic close-eligible."""
import base64
import gzip
import importlib.util
import json
import pathlib
import sqlite3
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("random_cases", ROOT / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

DATABASES = json.loads((ROOT / "legacy" / "databases" / "databases.json").read_text())
CLEAN_BYTES = {k: gzip.decompress(base64.b64decode(v.removeprefix("gz:"))) for k, v in DATABASES["clean"].items()}
RICH_BYTES = {k: gzip.decompress(base64.b64decode(v.removeprefix("gz:"))) for k, v in DATABASES["rich"].items()}

GATE_NAMES = ["ci_green", "CI_GREEN", "alpha", "ab", "a", "lint\x07", "sec", "g \"q\" \u00e9"]
PROVIDERS = ["ci", "gh", "p0", "p1", "bc", "a", "bot\t1", "ops"]
NOTES = [None, "", "ok", "bad\nline", 'build "#42" \u00e9', "x\x01y"]
ACTORS = [None, "", "alice", "bob", "a \"b\""]
STAT_WORDS = ["open", "in_progress", "closed", "deferred", "review"]


def _gate_bundle(rng):
    base = RICH_BYTES if rng.random() < 0.5 else CLEAN_BYTES
    ids = ["a-1", "a-2"] if base is RICH_BYTES else ["a-1"]
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, raw in base.items():
            (p / name).write_bytes(raw)
        db = sqlite3.connect(str(p / "beads.db"))
        used_ids = set()
        for _ in range(rng.randint(0, 6)):
            rid = rng.choice([rng.randint(1, 20), rng.randint(1, 500), 4294967296 + rng.randint(1, 20)])
            while rid in used_ids:
                rid += 1
            used_ids.add(rid)
            db.execute(
                "INSERT INTO gate_result_history "
                "(id, issue_id, from_status, to_status, status_revision, gate, provider, passed, note, recorded_by, recorded_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    rid,
                    rng.choice(ids),
                    rng.choice(STAT_WORDS),
                    rng.choice(STAT_WORDS),
                    rng.randint(0, 5),
                    rng.choice(GATE_NAMES),
                    rng.choice(PROVIDERS),
                    rng.choice([0, 1]),
                    rng.choice(NOTES),
                    rng.choice(ACTORS),
                    rng.choice(["2026-09-21 14:13:20", "2026-09-20 01:02:03"]),
                ),
            )
        seen_leg = set()
        for _ in range(rng.randint(0, 6)):
            iid = rng.choice(ids)
            g = rng.choice(GATE_NAMES)
            pr = rng.choice(PROVIDERS)
            if (iid, g, pr) in seen_leg:
                continue
            seen_leg.add((iid, g, pr))
            db.execute(
                "INSERT INTO gate_results (issue_id, gate, provider, passed, note, recorded_by, recorded_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (iid, g, pr, rng.choice([0, 1]), rng.choice(NOTES), rng.choice(ACTORS), "2026-09-21 14:13:20"),
            )
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        files = {".beads/config.yaml": "issue_prefix: zz\n"}
        for name in sorted(base.keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            files[f".beads/{name}"] = "hex:" + (p / name).read_bytes().hex()
        if ".beads/issues.jsonl" not in files:
            files[".beads/issues.jsonl"] = '{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
    target = rng.choice(ids)
    if rng.random() < 0.2:
        target = target.upper()
    flags = rng.choice([["--json"], ["--robot"], []])
    flags += ["--no-db"] * (rng.random() < 0.2) + ["-q"] * (rng.random() < 0.1)
    return ["@bundle", "gate", "list", target, *flags], json.dumps(files).encode("utf-8")


def _epic_tracker(rng, for_close):
    odd = rng.random() < 0.12
    n_epics = rng.randint(0, 5)
    n_tasks = rng.randint(0, 8)
    epic_ids = [f"e-{i}" for i in range(1, n_epics + 1)]
    task_ids = [f"t-{i}" for i in range(1, n_tasks + 1)]
    if rng.random() < 0.15 and epic_ids:
        task_ids.append(f"{epic_ids[0]}.1")
    all_ids = epic_ids + task_ids
    rows = []
    for eid in epic_ids:
        it = shared.issue(rng, odd, eid, all_ids)
        it["issue_type"] = rng.choice(["epic", "epic", "epic", "EPIC", "Epic"])
        if rng.random() < 0.65:
            it["status"] = rng.choice(["open", "open", "in_progress", "deferred", "blocked", "review", "closed", "tombstone"])
        if not odd and it.get("status", "").lower() in ("closed", "done", "tombstone"):
            it["closed_at"] = "2026-03-01T00:00:00Z"
        if for_close and rng.random() < 0.08:
            it["created_at"] = rng.choice(shared.SOON)
        if for_close and rng.random() < 0.12:
            for k, v in (("deleted_at", shared.date(rng, False)), ("deleted_by", "d"), ("delete_reason", "r"),
                         ("close_reason", "old"), ("closed_by_session", "s")):
                if rng.random() < 0.4:
                    it[k] = v
        rows.append(it)
    for tid in task_ids:
        it = shared.issue(rng, odd, tid, all_ids)
        it["issue_type"] = rng.choice(["task", "bug", "feature", "epic"])
        if rng.random() < 0.7:
            it["status"] = rng.choice(["closed", "closed", "closed", "tombstone", "open", "in_progress"])
        if not odd and it.get("status", "").lower() in ("closed", "done", "tombstone"):
            it["closed_at"] = "2026-03-01T00:00:00Z"
        if epic_ids and rng.random() < 0.8:
            deps = list(it.get("dependencies") or [])
            for _ in range(rng.choice([1, 1, 2])):
                deps.append({
                    "issue_id": tid,
                    "depends_on_id": rng.choice(epic_ids),
                    "type": rng.choice(["parent-child", "parent-child", "parent-child", "blocks"]),
                    "created_at": shared.date(rng, False),
                })
            it["dependencies"] = deps
        rows.append(it)
    if rng.random() < 0.12:
        wisp = shared.issue(rng, False, "a-wisp-1", all_ids)
        wisp["ephemeral"] = True
        rows.append(wisp)
    rng.shuffle(rows)
    lines = [json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=rng.choice([(",", ":"), (", ", ": ")])) for row in rows]
    data = ("\n".join(lines) + rng.choice(["\n", "", "\r\n"])).encode("utf-8", "surrogatepass")
    if odd and rng.random() < 0.35:
        data = shared.spoil(rng, data)
    return all_ids, rows, data


def case(rng, folder):
    pick = rng.random()
    if pick < 0.30:
        if rng.random() < 0.65:
            return _gate_bundle(rng)
        ids, _, data = _epic_tracker(rng, False)
        target = rng.choice(ids) if ids and rng.random() < 0.85 else "zzz-999"
        if rng.random() < 0.15:
            target = target.upper()
        flags = rng.choice([["--json"], ["--robot"], []])
        flags += ["--no-db"] * (rng.random() < 0.3) + ["-q"] * (rng.random() < 0.1)
        return ["gate", "list", target, *flags], data
    if pick < 0.65:
        _, _, data = _epic_tracker(rng, False)
        flags = ["--json"] * (rng.random() < 0.5) + ["--eligible-only"] * (rng.random() < 0.45)
        flags += ["--no-db"] * (rng.random() < 0.3) + ["-q"] * (rng.random() < 0.1)
        return ["epic", "status", *flags], data
    _, _, data = _epic_tracker(rng, True)
    dry = rng.random() < 0.35
    flags = ["--dry-run"] * dry + ["--json"] * (rng.random() < 0.5)
    flags += ["--no-db"] * (rng.random() < 0.3) + ["-q"] * (rng.random() < 0.1)
    if rng.random() < 0.35:
        flags += ["--transition-comment", rng.choice(["done", "  all closed  ", "\u00e9 \n line", "   "])]
    if rng.random() < 0.25:
        flags += ["--actor", rng.choice(["alice", "bob", "a" * 201])]
    clock = []
    if rng.random() < 0.5:
        clock = ["@clock=1790000000." + rng.choice(["5", "000001", "123456789", f"{rng.randrange(10**9):09}"])]
    return [*clock, "epic", "close-eligible", *flags], data
