"""Random workspaces and commands for slice 38 (`38-doctor-writes`: S58.1-S58.6)."""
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

GOOD_INNER = "\n".join([
    "*.db", "*.db-journal", "*.db-shm", "*.db-wal*", "*-fsqlite-ns-gate", "*-fsqlite-ns-use",
    "*.vacuum-wal-cert*", "*.fsqlite-migration-state", ".br-wal-index-*/", ".br_recovery/",
    ".br_history/", ".write.lock", ".write-waiters.lock/", "*.lock", "*.tmp",
]) + "\n"

NO_WS = {".beads": "not-a-dir"}
T = "2026-01-02T03:04:05Z"


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _issue(iid, title="One", status="open", priority=2, updated_at=T, created_at=T):
    return {
        "id": iid,
        "title": title,
        "status": status,
        "priority": priority,
        "issue_type": "task",
        "created_at": created_at,
        "updated_at": updated_at,
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }


def _jsonl(*rows):
    return "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows)


ONE_JSONL = _jsonl(_issue("a-1", title="One"))
NEWER_ONE = _jsonl(_issue("a-1", title="Newer", updated_at="2027-01-01T00:00:00Z"))
OLDER_A2 = _jsonl(_issue("a-1", title="A-1"), _issue("a-2", title="Old", updated_at="2026-01-01T00:00:00Z"))


def _stored_db(kind, text=ONE_JSONL, drop_wal=False, drop_jsonl=False, extra=None):
    files = {}
    for name, ref in DATABASES[kind].items():
        if name in ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use"):
            continue
        if drop_wal and name in ("beads.db-wal", "beads.db-shm"):
            continue
        files[f".beads/{name}"] = ref
    files[".beads/.gitignore"] = GOOD_INNER
    files[".beads/.write.lock"] = "old:"
    if text is not None:
        files[".beads/issues.jsonl"] = text
    elif ".beads/issues.jsonl" not in files:
        files[".beads/issues.jsonl"] = ""
    if drop_jsonl:
        files.pop(".beads/issues.jsonl", None)
    if ".beads/config.yaml" not in files:
        files[".beads/config.yaml"] = "issue_prefix: zz\n"
    if extra:
        files.update(extra)
    return files


def _rand_repair(rng):
    branch = rng.choice([
        "triage", "triage", "v20", "v20", "fp", "fp", "merge", "merge",
        "nowsp", "unwritable", "preserv",
    ])
    if branch == "nowsp":
        args = ["@bundle", "doctor", "--repair"]
        if rng.random() < 0.5:
            args.append("--dry-run")
        if rng.random() < 0.5:
            args.append("--json")
        if rng.random() < 0.35:
            args.append("-q")
        if rng.random() < 0.3:
            args += ["--only", rng.choice(["gitignore", "db"])]
        if rng.random() < 0.3:
            args.append("--allow-repeated-repair")
        return args, json.dumps(NO_WS).encode()

    if branch == "triage":
        kind = rng.choice(["clean", "version_20", "version_18", "version_12", "dirty", "settled", "merging"])
        text = ONE_JSONL if kind in ("clean", "version_20", "version_18") else None
        files = _stored_db(kind, text=text)
        args = ["@bundle", "doctor", "--repair", "--robot-triage"]
        if rng.random() < 0.4:
            args.append("--dry-run")
        if rng.random() < 0.4:
            args.append("--json")
        if rng.random() < 0.3:
            args.append("-q")
        return args, json.dumps(files).encode()

    if branch == "v20":
        extra = {}
        if rng.random() < 0.4:
            # Gate 1 must win over Gate 2
            extra[".beads/.br_recovery/a.bin"] = "data"
            extra[".beads/.br_recovery/a.bin.fingerprint.json"] = json.dumps({
                "artifact": "a.bin",
                "sha256": "0" * 64,
            })
        files = _stored_db("version_20", text=ONE_JSONL, extra=extra)
        args = ["@bundle", "doctor", "--repair"]
        if rng.random() < 0.5:
            args.append("--dry-run")
        if rng.random() < 0.65:
            args.append("--json")
        if rng.random() < 0.3:
            args.append("-q")
        if rng.random() < 0.3:
            args.append("--allow-repeated-repair")
        return args, json.dumps(files).encode()

    if branch == "fp":
        kind = rng.choice(["clean", "dirty", "merging", "version_18", "version_12"])
        text = ONE_JSONL if kind in ("clean", "version_18") else None
        extra = {}
        if rng.random() < 0.45:
            valid_body = f"ok-payload-{rng.randint(1, 99)}".encode()
            extra[".beads/.br_recovery/good.bin"] = valid_body.decode()
            extra[".beads/.br_recovery/good.bin.fingerprint.json"] = json.dumps({
                "artifact": "good.bin",
                "sha256": _sha256_hex(valid_body),
            })
        sub = "nested/" if rng.random() < 0.35 else ""
        bad_kind = rng.choice(["mismatch", "missing", "traversal", "abs", "symlink", "dir"])
        if bad_kind == "mismatch":
            body = f"payload-{rng.randint(1, 999)}".encode()
            extra[f".beads/.br_recovery/{sub}art.bin"] = body.decode()
            extra[f".beads/.br_recovery/{sub}art.bin.fingerprint.json"] = json.dumps({
                "artifact": "art.bin",
                "sha256": "deadbeef" * 8,
            })
        elif bad_kind == "missing":
            extra[f".beads/.br_recovery/{sub}miss.fingerprint.json"] = json.dumps({
                "artifact": "absent.bin",
                "sha256": "1" * 64,
            })
        elif bad_kind == "traversal":
            extra[f".beads/.br_recovery/{sub}esc.fingerprint.json"] = json.dumps({
                "artifact": "../issues.jsonl",
                "sha256": "2" * 64,
            })
        elif bad_kind == "abs":
            extra[f".beads/.br_recovery/{sub}abs.fingerprint.json"] = json.dumps({
                "artifact": "/etc/passwd",
                "sha256": "3" * 64,
            })
        elif bad_kind == "symlink":
            extra[f".beads/.br_recovery/{sub}sym.bin"] = "link:../issues.jsonl"
            extra[f".beads/.br_recovery/{sub}sym.fingerprint.json"] = json.dumps({
                "artifact": "sym.bin",
                "sha256": "4" * 64,
            })
        else:
            extra[f".beads/.br_recovery/{sub}adir/"] = "mode:755:"
            extra[f".beads/.br_recovery/{sub}adir.fingerprint.json"] = json.dumps({
                "artifact": "adir",
                "sha256": "5" * 64,
            })
        files = _stored_db(kind, text=text, extra=extra)
        args = ["@bundle", "doctor", "--repair"]
        if rng.random() < 0.45:
            args.append("--dry-run")
        if rng.random() < 0.65:
            args.append("--json")
        if rng.random() < 0.25:
            args.append("-q")
        return args, json.dumps(files).encode()

    if branch == "merge":
        kind = rng.choice(["merging", "merging_old", "version_18", "version_18_dirty", "version_12", "version_12_dirty", "version_0"])
        text = ONE_JSONL if kind == "version_18" else None
        extra = {}
        if rng.random() < 0.3:
            good_b = b"good-backup"
            extra[".beads/.br_recovery/ok.bin"] = good_b.decode()
            extra[".beads/.br_recovery/ok.bin.fingerprint.json"] = json.dumps({
                "artifact": "ok.bin",
                "sha256": _sha256_hex(good_b),
            })
        files = _stored_db(kind, text=text, extra=extra)
        args = ["@bundle", "doctor", "--repair"]
        if rng.random() < 0.65:
            args.append("--json")
        if rng.random() < 0.25:
            args.append("-q")
        if rng.random() < 0.25:
            args.append("--unsafe-auto-fix")
        return args, json.dumps(files).encode()

    if branch == "unwritable":
        files = _stored_db("clean", text=ONE_JSONL, extra={".doctor": "not-a-dir"})
        args = ["@bundle", "doctor", "--repair"]
        if rng.random() < 0.5:
            args.append("--json")
        if rng.random() < 0.3:
            args.append("-q")
        return args, json.dumps(files).encode()

    # preservation marker (text mode)
    marker = {
        "dirty_preservation_warnings": [f"lost dirty a-{rng.randint(1, 9)}"],
        "history_preservation_warnings": [],
    }
    files = _stored_db("clean", text=ONE_JSONL, extra={
        ".beads/.br_recovery/beads.db.20260921T000000Z.verification-failed.json": json.dumps(marker),
    })
    args = ["@bundle", "doctor", "--repair"]
    if rng.random() < 0.5:
        args.append("--allow-repeated-repair")
    return args, json.dumps(files).encode()


def _rand_undo(rng):
    mode = rng.choice(["dry_steps", "dry_steps", "dry_steps", "dry_steps", "dry_steps", "dry_err", "live_gate", "live_err"])
    run_id = rng.choice(["20260921T141320Z__r1", "run-42_ok", "rA09"])
    if mode == "dry_steps":
        use_env = rng.random() < 0.25
        runs_base = "custom_runs" if use_env else ".doctor"
        use_latest = rng.random() < 0.35
        no_actions = rng.random() < 0.12
        extra = {}
        if no_actions:
            extra[f"{runs_base}/runs/{run_id}/"] = "mode:755:"
        else:
            n_steps = rng.randint(0, 5)
            actions = []
            for idx in range(n_steps):
                kind = rng.choice([
                    "write_ok", "write_idemp", "write_nobak", "write_badhash", "write_badtgt", "write_badbak",
                    "append_ok", "chmod_diff", "chmod_same",
                    "rename_quar", "rename_badhash", "rename_idemp", "rename_fallback", "rename_outside", "rename_noto",
                    "db_ok", "db_empty", "db_cntmis", "db_shamis", "db_nosnap", "db_badpath",
                ])
                tag = f"f{idx}"
                orig_b = f"orig-content-{idx}-{rng.randint(1, 99)}\n".encode()
                orig_sha = "sha256:" + _sha256_hex(orig_b)
                if kind == "write_ok":
                    rel = f".beads/{tag}.txt"
                    extra[rel] = "modified\n"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "write_file", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "write_idemp":
                    rel = f".beads/{tag}.txt"
                    extra[rel] = orig_b.decode()
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "write_file", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "write_nobak":
                    rel = f".beads/{tag}.txt"
                    actions.append(json.dumps({"op": "write_file", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "write_badhash":
                    rel = f".beads/{tag}.txt"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = "tampered\n"
                    actions.append(json.dumps({"op": "write_file", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "write_badtgt":
                    actions.append(json.dumps({"op": "write_file", "path": "../escape.txt", "before_hash": ""}))
                elif kind == "write_badbak":
                    actions.append(json.dumps({"op": "write_file", "path": ".beads/.gitignore", "before_hash": "", "backup_path": "../escape.txt"}))
                elif kind == "append_ok":
                    rel = f".beads/{tag}.log"
                    extra[rel] = "more\n"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "append_file", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "chmod_diff":
                    rel = f".beads/{tag}.cfg"
                    extra[rel] = f"mode:644:{orig_b.decode()}"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = f"mode:600:{orig_b.decode()}"
                    actions.append(json.dumps({"op": "chmod", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "chmod_same":
                    rel = f".beads/{tag}.cfg"
                    extra[rel] = f"mode:644:{orig_b.decode()}"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = f"mode:644:{orig_b.decode()}"
                    actions.append(json.dumps({"op": "chmod", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "rename_quar":
                    rel = f".beads/{tag}.left"
                    qrel = f"{runs_base}/runs/{run_id}/quarantine/{rel}"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    extra[qrel] = orig_b.decode()
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel, "rename_to": qrel}))
                elif kind == "rename_badhash":
                    rel = f".beads/{tag}.left"
                    qrel = f"{runs_base}/runs/{run_id}/quarantine/{rel}"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    extra[qrel] = "corrupt\n"
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel, "rename_to": qrel}))
                elif kind == "rename_idemp":
                    rel = f".beads/{tag}.left"
                    qrel = f"{runs_base}/runs/{run_id}/quarantine/{rel}"
                    extra[rel] = orig_b.decode()
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel, "rename_to": qrel}))
                elif kind == "rename_fallback":
                    rel = f".beads/{tag}.left"
                    qrel = f"{runs_base}/runs/{run_id}/quarantine/{rel}"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel, "rename_to": qrel}))
                elif kind == "rename_outside":
                    rel = f".beads/{tag}.left"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel, "rename_to": ".beads/outside.txt"}))
                elif kind == "rename_noto":
                    rel = f".beads/{tag}.left"
                    extra[f"{runs_base}/runs/{run_id}/backups/{rel}"] = orig_b.decode()
                    actions.append(json.dumps({"op": "rename", "path": rel, "before_hash": orig_sha, "backup_path": rel}))
                elif kind == "db_ok":
                    srel = f"{runs_base}/runs/{run_id}/snapshots/s{idx}.json"
                    sb = json.dumps({"schema_version": "br.doctor.db_snapshot.v1", "table": "labels", "columns": ["issue_id", "label"], "rows": []}).encode()
                    extra[srel] = sb.decode()
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": "", "db_snapshots": [srel], "db_snapshot_sha256": ["sha256:" + _sha256_hex(sb)]}))
                elif kind == "db_empty":
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": ""}))
                elif kind == "db_cntmis":
                    srel = f"{runs_base}/runs/{run_id}/snapshots/s{idx}.json"
                    sb = b"{}"
                    extra[srel] = "{}"
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": "", "db_snapshots": [srel], "db_snapshot_sha256": ["sha256:" + _sha256_hex(sb), "sha256:" + _sha256_hex(sb)]}))
                elif kind == "db_shamis":
                    srel = f"{runs_base}/runs/{run_id}/snapshots/s{idx}.json"
                    extra[srel] = "{}"
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": "", "db_snapshots": [srel], "db_snapshot_sha256": ["sha256:" + "0" * 64]}))
                elif kind == "db_nosnap":
                    srel = f"{runs_base}/runs/{run_id}/snapshots/missing{idx}.json"
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": "", "db_snapshots": [srel]}))
                else:
                    actions.append(json.dumps({"op": "db_exec", "path": ".beads/beads.db", "before_hash": "", "db_snapshots": ["../escape.json"]}))
            extra[f"{runs_base}/runs/{run_id}/actions.jsonl"] = "\n".join(actions) + ("\n" if actions else "")
        if use_latest and rng.random() < 0.5:
            extra[f"{runs_base}/latest"] = f"link:runs/{run_id}"
            extra[f"{runs_base}/runs/99999999T000000Z__newer/actions.jsonl"] = ""
        files = _stored_db("clean", text=ONE_JSONL, extra=extra) if rng.random() < 0.8 else {
            ".beads/issues.jsonl": ONE_JSONL,
            ".beads/.gitignore": GOOD_INNER,
            ".beads/config.yaml": "issue_prefix: zz\n",
            **extra,
        }
        args = ["@bundle"]
        if use_env:
            args.append(f"@BR_DOCTOR_RUNS_DIR={runs_base}")
        args += ["doctor", "undo", "latest" if use_latest else run_id, "--dry-run"]
        if rng.random() < 0.7:
            args.append("--json")
        return args, json.dumps(files).encode()

    if mode == "dry_err":
        err_kind = rng.choice(["nowsp", "badid", "missing", "noruns"])
        if err_kind == "nowsp":
            args = ["@bundle", "doctor", "undo", "latest", "--dry-run"]
            if rng.random() < 0.5:
                args.append("--json")
            return args, json.dumps(NO_WS).encode()
        files = _stored_db("clean", text=ONE_JSONL)
        target = rng.choice(["../bad", "a/b", ".", "..", "a b", "bad!id"]) if err_kind == "badid" else ("missing_run" if err_kind == "missing" else "latest")
        args = ["@bundle", "doctor", "undo", target, "--dry-run"]
        if rng.random() < 0.5:
            args.append("--json")
        return args, json.dumps(files).encode()

    if mode == "live_gate":
        kind = rng.choice(["merging", "merging_old", "version_18", "version_12", "version_20", "version_0"])
        text = ONE_JSONL if kind in ("version_18", "version_20") else None
        files = _stored_db(kind, text=text, extra={f".doctor/runs/{run_id}/actions.jsonl": ""})
        args = ["@bundle", "doctor", "undo", run_id]
        if rng.random() < 0.65:
            args.append("--json")
        return args, json.dumps(files).encode()

    # live_err
    err_kind = rng.choice(["nowsp", "badid", "missing", "noruns"])
    if err_kind == "nowsp":
        args = ["@bundle", "doctor", "undo", run_id]
        if rng.random() < 0.5:
            args.append("--json")
        return args, json.dumps(NO_WS).encode()
    files = _stored_db("clean", text=ONE_JSONL)
    target = rng.choice(["../bad", "a/b", ".", "..", "bad!id"]) if err_kind == "badid" else ("no_such_run" if err_kind == "missing" else "latest")
    args = ["@bundle", "doctor", "undo", target]
    if rng.random() < 0.5:
        args.append("--json")
    return args, json.dumps(files).encode()


def _rand_heal(rng):
    branch = rng.choice([
        "nodb", "v19", "v20", "v0", "v12", "v12_dirty", "v12_super",
        "newer", "orphan_lbl", "orphan_dep", "orphan_cmt", "orphan_abs",
        "unreadable", "no_jsonl", "dup_jsonl", "empty_id_jsonl",
        "v18", "v18_dirty", "v18_audit_err",
        "nowsp", "malformed", "v12_idblank",
    ])
    is_json = rng.random() < 0.65
    dry_run = rng.random() < 0.65
    discard = rng.random() < 0.55
    args = ["@bundle", "doctor", "migrate-schema", "heal"]
    if dry_run:
        args.append("--dry-run")
    if discard:
        args.append("--discard-db-only")
    if is_json:
        args.append("--json")

    if branch == "nowsp":
        return args, json.dumps(NO_WS).encode()
    if branch == "nodb":
        files = {".beads/issues.jsonl": ONE_JSONL, ".beads/.gitignore": GOOD_INNER, ".beads/config.yaml": "issue_prefix: zz\n"}
        return args, json.dumps(files).encode()
    if branch == "v19":
        return args, json.dumps(_stored_db("clean", text=ONE_JSONL)).encode()
    if branch == "v20":
        return args, json.dumps(_stored_db("version_20", text=ONE_JSONL)).encode()
    if branch == "v0":
        return args, json.dumps(_stored_db("version_0", text=None)).encode()
    if branch == "v12":
        return args, json.dumps(_stored_db("version_12", text=None)).encode()
    if branch == "v12_dirty":
        return args, json.dumps(_stored_db("version_12_dirty", text=None)).encode()
    if branch == "v12_super":
        return args, json.dumps(_stored_db("version_12_dirty", text=NEWER_ONE)).encode()
    if branch == "newer":
        return args, json.dumps(_stored_db("old_changed", text=OLDER_A2)).encode()
    if branch == "orphan_lbl":
        return args, json.dumps(_stored_db("old_label_nobody", text=None)).encode()
    if branch == "orphan_dep":
        return args, json.dumps(_stored_db("old_link_nobody", text=None)).encode()
    if branch == "orphan_cmt":
        return args, json.dumps(_stored_db("old_said_nobody", text=None)).encode()
    if branch == "orphan_abs":
        return args, json.dumps(_stored_db("old_label_nobody", text=ONE_JSONL)).encode()
    if branch == "unreadable":
        return args, json.dumps(_stored_db("old_date_broken", text=None)).encode()
    if branch == "no_jsonl":
        return args, json.dumps(_stored_db("version_12", text=None, drop_jsonl=True)).encode()
    if branch == "dup_jsonl":
        return args, json.dumps(_stored_db("version_12", text=ONE_JSONL + ONE_JSONL)).encode()
    if branch == "empty_id_jsonl":
        bad = '{"id":"  ","title":"x","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n'
        return args, json.dumps(_stored_db("version_12", text=bad)).encode()
    if branch == "malformed":
        return args, json.dumps(_stored_db("version_0_schema_table_gone", text=ONE_JSONL)).encode()
    if branch == "v12_idblank":
        return args, json.dumps(_stored_db("old_id_blank", text=None)).encode()
    if branch == "v18":
        return args, json.dumps(_stored_db("version_18", text=ONE_JSONL)).encode()
    if branch == "v18_dirty":
        return args, json.dumps(_stored_db("version_18_dirty", text=None)).encode()
    # v18_audit_err (patched old_id_blank to v18)
    files = _stored_db("old_id_blank", text=None)
    files[".beads/beads.db"] = files[".beads/beads.db"] + "|63=12"
    return args, json.dumps(files).encode()


def _rand_apply(rng):
    branch = rng.choice(["nowsp", "empty_tok", "ws_tok", "v19", "v18", "v18_dirty", "v12", "v0", "v20"])
    args = ["@bundle", "doctor", "migrate-schema", "apply", "--plan-token"]
    if branch == "nowsp":
        args.append("tok")
        if rng.random() < 0.5:
            args.append("--json")
        return args, json.dumps(NO_WS).encode()
    if branch == "empty_tok":
        args.append("")
        files = _stored_db("clean", text=ONE_JSONL)
    elif branch == "ws_tok":
        args.append(rng.choice(["   ", "\t", " \n "]))
        files = _stored_db("clean", text=ONE_JSONL)
    else:
        args.append(f"tok-{rng.randint(1, 999)}")
        kind = {"v19": "clean", "v18": "version_18", "v18_dirty": "version_18_dirty", "v12": "version_12", "v0": "version_0", "v20": "version_20"}[branch]
        text = ONE_JSONL if kind in ("clean", "version_18", "version_20") else None
        files = _stored_db(kind, text=text)
    if rng.random() < 0.6:
        args.append("--json")
    return args, json.dumps(files).encode()


def _rand_recover(rng):
    branch = rng.choice(["nowsp", "nodb", "wal_frames", "missing_wal"])
    args = ["@bundle", "doctor", "migrate-schema", "recover"]
    if rng.random() < 0.6:
        args.append("--json")
    if branch == "nowsp":
        return args, json.dumps(NO_WS).encode()
    if branch == "nodb":
        files = {".beads/issues.jsonl": ONE_JSONL, ".beads/.gitignore": GOOD_INNER, ".beads/config.yaml": "issue_prefix: zz\n"}
        return args, json.dumps(files).encode()
    if branch == "wal_frames":
        kind = rng.choice(["clean", "version_18", "version_12", "version_20"])
        text = ONE_JSONL if kind in ("clean", "version_18", "version_20") else None
        return args, json.dumps(_stored_db(kind, text=text)).encode()
    kind = rng.choice(["clean", "dirty", "version_18"])
    text = ONE_JSONL if kind in ("clean", "version_18") else None
    return args, json.dumps(_stored_db(kind, text=text, drop_wal=True)).encode()


def _rand_ms_undo(rng):
    branch = rng.choice(["nowsp", "badid", "missing", "bad_receipt", "wrong_db_path"])
    dry = rng.random() < 0.5
    is_json = rng.random() < 0.6
    if branch == "nowsp":
        args = ["@bundle", "doctor", "migrate-schema", "undo", "r1"]
        files = NO_WS
    elif branch == "badid":
        bad = rng.choice(["../bad", "a/b", "a\\b", ".", "..", ""])
        args = ["@bundle", "doctor", "migrate-schema", "undo", bad]
        files = _stored_db("clean", text=ONE_JSONL)
    elif branch == "missing":
        rid = f"missing_{rng.randint(1, 99)}"
        args = ["@bundle", "doctor", "migrate-schema", "undo", rid]
        files = _stored_db("clean", text=ONE_JSONL)
    elif branch == "bad_receipt":
        rid = f"r{rng.randint(1, 9)}"
        args = ["@bundle", "doctor", "migrate-schema", "undo", rid]
        files = _stored_db("clean", text=ONE_JSONL, extra={
            f".beads/.br_recovery/schema-migrations/{rid}/applied.json": rng.choice(["{bad json", "[]", "123"]),
        })
    else:
        rid = f"r{rng.randint(1, 9)}"
        args = ["@bundle", "doctor", "migrate-schema", "undo", rid]
        files = _stored_db("clean", text=ONE_JSONL, extra={
            f".beads/.br_recovery/schema-migrations/{rid}/applied.json": json.dumps({
                "schema_version": "br.doctor.schema_migration.applied.v1",
                "run_id": rid,
                "database_path": f"/other/{rng.randint(1, 99)}/.beads/beads.db",
            }),
        })
    if dry:
        args.append("--dry-run")
    if is_json:
        args.append("--json")
    return args, json.dumps(files).encode()


def case(rng, folder):
    r = rng.random()
    if r < 0.25:
        return _rand_repair(rng)
    if r < 0.57:
        return _rand_undo(rng)
    if r < 0.87:
        return _rand_heal(rng)
    if r < 0.92:
        return _rand_apply(rng)
    if r < 0.96:
        return _rand_recover(rng)
    return _rand_ms_undo(rng)
