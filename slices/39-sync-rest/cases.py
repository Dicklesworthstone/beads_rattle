# S59: Remaining `sync` modes (`--import-only --skip-invalid-records`, `--reconcile-additive`,
# `--flush-only --force --manifest`, `--reconcile --json`, `--witness`, `--migrate-source-repo-path`,
# and full 3-way `sync --merge` including both-sides-modified conflicts).
import sqlite3 as _s39_sqlite3
import tempfile as _s39_tempfile
import zlib as _s39_zlib


def _s39_with_sql(base_kind, orders, text=None, **more):
    """Build a deterministic @bundle from stored database `base_kind` after running SQL `orders`."""
    files = {}
    with _s39_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES[base_kind].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s39_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES[base_kind].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s39_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


def _s39_issue(id_, **more):
    fields = {
        "status": "open",
        "priority": 2,
        "issue_type": "task",
        "source_repo": ".",
        "compaction_level": 0,
        "original_size": 0,
    }
    fields.update(more)
    return issue(id_, **fields)


_S39_SHA = "a" * 64
_S39_CLEAN_NO_FILE = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_S39_NO_BEADS = json.dumps({".beads": "not-a-dir"})
_S39_BASE_A1 = jsonl(_s39_issue("a-1", title="A-1", updated_at=T))
_S39_BASE_A1_OLD = jsonl(_s39_issue("a-1", title="Base", updated_at="2026-01-01T00:00:00Z"))
_S39_TWO_CANON = jsonl(_s39_issue("a-1", title="A-1"), _s39_issue("a-2", title="A-2"))

# ---- S59.1: `sync --import-only --skip-invalid-records`
_S39_SKIP = ["sync", "--import-only", "--skip-invalid-records"]
_S39_BAD_ONE = ONE + "{bad json\n"
_S39_MULTI_BAD = "{bad1\n" + ONE + "not-json\n"
_S39_DUP_ID = ONE + jsonl(issue("a-1", title="Dup"))
_S39_EMPTY_TITLE = ONE + jsonl(issue("a-2", title=""))
_S39_EMPTY_ID = ONE + jsonl(issue(""))
_S39_BLANK_BAD = "\n" + ONE + "\n  \n{bad\n"
_S39_NEW_BAD = ONE + jsonl(issue("b-2", title="New")) + "{bad json\n"
_S39_UPD_BAD = jsonl(issue("a-1", title="Later", updated_at="2026-03-01T00:00:00Z")) + "{bad\n"
_S39_DUP_REF_BAD = jsonl(issue("a-1", external_ref="r-1"), issue("b-2", external_ref="r-1")) + "{bad\n"

case("syncr_skip_bad_text", stored("clean", _S39_BAD_ONE), ["@bundle", *_S39_SKIP])
case("syncr_skip_bad_q", stored("clean", _S39_BAD_ONE), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_multi_bad_q", stored("clean", _S39_MULTI_BAD), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_dup_id_q", stored("clean", _S39_DUP_ID), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_empty_title_q", stored("clean", _S39_EMPTY_TITLE), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_empty_id_q", stored("clean", _S39_EMPTY_ID), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_blank_q", stored("clean", _S39_BLANK_BAD), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_dirty_text", stored("dirty", _S39_BAD_ONE), ["@bundle", *_S39_SKIP])
case("syncr_skip_dirty_q", stored("dirty", _S39_BAD_ONE), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_new_q", stored("clean", _S39_NEW_BAD), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_update_q", stored("clean", _S39_UPD_BAD), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_rich_extra_q", stored("rich", _S39_BAD_ONE), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_alone_q", bundle(**{"issues.jsonl": _S39_BAD_ONE}), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_bad_then_dupref_q", stored("clean", _S39_DUP_REF_BAD), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_bad_then_dupref_json", stored("clean", _S39_DUP_REF_BAD), ["@bundle", *_S39_SKIP, "--json"])
case("syncr_skip_missing_q", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_SKIP, "-q"])
case("syncr_skip_missing_json", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_SKIP, "--json"])
case("syncr_skip_nodb_missing_json", bundle(), ["@bundle", *_S39_SKIP, "--no-db", "--json"])
case("syncr_skip_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_SKIP])
case("syncr_skip_mark_json", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_SKIP, "--json"])
case("syncr_skip_bad_and_mark", stored("clean", "{bad\n=======\n"), ["@bundle", *_S39_SKIP])
case("syncr_skip_nodb_bad", bundle(**{"issues.jsonl": _S39_BAD_ONE}), ["@bundle", *_S39_SKIP, "--no-db"])
case("syncr_skip_nodb_bad_json", bundle(**{"issues.jsonl": _S39_BAD_ONE}), ["@bundle", *_S39_SKIP, "--no-db", "--json"])
case("syncr_skip_nodb_bad_q", bundle(**{"issues.jsonl": _S39_BAD_ONE}), ["@bundle", *_S39_SKIP, "--no-db", "-q"])
case("syncr_skip_nodb_mark", bundle(**{"issues.jsonl": ONE + "=======\n"}), ["@bundle", *_S39_SKIP, "--no-db"])
case("syncr_skip_nodb_bad_mark", bundle(**{"issues.jsonl": "{bad\n=======\n"}), ["@bundle", *_S39_SKIP, "--no-db"])
case("syncr_skip_symlink", stored("clean", "link:other", **{"other": _S39_BAD_ONE}), ["@bundle", *_S39_SKIP])
case("syncr_skip_flag_two_err", _S39_NO_BEADS, ["@bundle", *_S39_SKIP, "--force", "--rebuild"])
# Which lines `br` leaves out, and that it doesn't look at links and comments there. What it says of each can't be a case: the answer names the folder,
# which is another in each run; `legacy/db_steps_check.py` compares it. Nor can a file be one of which no line is left out, or every one: `br` leaves a
# file behind that has the number of its process in its name
_S39_GOOD = jsonl(issue("a-1", title="Later", updated_at=PAST), issue("a-2"))
_S39_SAID = {
    "cut": _S39_GOOD + '{"id":', "list": _S39_GOOD + '[]\n["a-7"]\n', "values": _S39_GOOD + '7\nnull\ntrue\n"x"\n', "empty_title": _S39_GOOD + jsonl(issue("a-4", title="")),
    "empty_id": _S39_GOOD + jsonl(issue("")), "odd_id": _S39_GOOD + jsonl(issue("A 4")), "no_title": _S39_GOOD + '{"id":"a-4"}\n', "twice": _S39_GOOD + jsonl(issue("a-2")),
    "twice_first_bad": jsonl(issue("a-2", title="")) + _S39_GOOD, "priority": _S39_GOOD + jsonl(issue("a-4", priority=9)), "priority_word": _S39_GOOD + jsonl(issue("a-4", priority="high")),
    "two_things": _S39_GOOD + jsonl(issue("a-4", title="", priority=9, estimated_minutes=-1)), "closed_early": _S39_GOOD + jsonl(issue("a-4", status="closed", closed_at="2020-01-01T00:00:00Z")),
    "changed_early": _S39_GOOD + jsonl(issue("a-4", updated_at="2020-01-01T00:00:00Z")) + "{bad\n", "date": _S39_GOOD + jsonl(issue("a-4", updated_at="yesterday")),
    "crlf": _S39_GOOD.replace("\n", "\r\n") + "{bad\r\n", "blank_lines": "\n" + _S39_GOOD + " \n{bad\n\n", "label": _S39_GOOD + jsonl(issue("a-4", labels=["ok", "not ok"])) + "{bad\n",
    "itself": _S39_GOOD + jsonl(issue("a-4", dependencies=[dep("a-4", "a-4")])) + "{bad\n", "another": _S39_GOOD + jsonl(issue("a-4", dependencies=[dep("a-2", "a-1")])) + "{bad\n",
    "metadata": _S39_GOOD + jsonl(issue("a-4", dependencies=[dep("a-4", "a-1", metadata="{")])) + "{bad\n", "nobody": _S39_GOOD + jsonl(issue("a-4", dependencies=[dep("a-4", "a-404")])) + "{bad\n",
    "capital": _S39_GOOD + jsonl(issue("a-4", dependencies=[dep("a-4", "External:p:x")])) + "{bad\n", "silent": _S39_GOOD + jsonl(issue("a-4", comments=[comment("a-4", text=" ")])) + "{bad\n",
    "eleven": _S39_GOOD + "{bad\n" * 11, "nothing_new": ONE + "{bad\n", "mark_behind": _S39_GOOD + "{bad\n<<<<<<< HEAD\n",
    "no_text": "hex:" + (_S39_GOOD.encode() + b'{"id":"a-5","title":"\xff\xfe"}\n').hex()}
for _state, _text in _S39_SAID.items():
    for _kind in ("clean", "dirty"):
        case(f"syncr_skip_left_{_state}_{_kind}_q", stored(_kind, _text), ["@bundle", *_S39_SKIP, "-q"])
    if _state in ("itself", "another", "metadata", "capital", "silent", "mark_behind", "no_text"):
        case(f"syncr_skip_left_{_state}", stored("clean", _text), ["@bundle", *_S39_SKIP])
        case(f"syncr_skip_left_{_state}_json", stored("clean", _text), ["@bundle", *_S39_SKIP, "--json"])

# ---- S59.2: `sync --reconcile-additive`
_S39_ADD = ["sync", "--reconcile-additive"]
_S39_ADD_APPLY = [*_S39_ADD, "--apply", "--expect-plan-sha256", _S39_SHA]

case("syncr_add_dry_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_ADD, "--dry-run", "--no-db"])
case("syncr_add_dry_nodb_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_ADD, "--dry-run", "--no-db", "--json"])
case("syncr_add_dry_alone", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_missing", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_bad_json", stored("clean", "{bad\n"), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_bad_and_mark", stored("clean", "{bad\n=======\n"), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_dup_id", stored("clean", _S39_DUP_ID), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_dry_symlink", stored("clean", "link:other", **{"other": ONE}), ["@bundle", *_S39_ADD, "--dry-run"])
case("syncr_add_res_miss", stored("clean", ONE), ["@bundle", *_S39_ADD, "--dry-run", "--resolve-source-id", "z-9"])
case("syncr_add_res_miss_json", stored("clean", ONE), ["@bundle", *_S39_ADD, "--dry-run", "--resolve-source-id", "z-9", "--json"])
case("syncr_add_res_equal", stored("clean", ONE), ["@bundle", *_S39_ADD, "--dry-run", "--resolve-source-id", "a-1"])
case("syncr_add_res_new", stored("clean", ONE + jsonl(issue("b-2"))), ["@bundle", *_S39_ADD, "--dry-run", "--resolve-source-id", "b-2"])
case("syncr_add_res_two_err", stored("clean", "{bad\n"), ["@bundle", *_S39_ADD, "--dry-run", "--resolve-source-id", "z-9"])
case("syncr_add_apply_wrong", stored("clean", ONE), ["@bundle", *_S39_ADD_APPLY])
case("syncr_add_apply_wrong_json", stored("clean", ONE), ["@bundle", *_S39_ADD_APPLY, "--json"])
case("syncr_add_apply_wrong_q", stored("clean", ONE), ["@bundle", *_S39_ADD_APPLY, "-q"])
case("syncr_add_apply_nodb_absent", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_ADD_APPLY, "--no-db"])
case("syncr_add_apply_nodb_present", stored("clean", ONE), ["@bundle", *_S39_ADD_APPLY, "--no-db"])
case("syncr_add_apply_bad_jsonl", stored("clean", "{bad\n"), ["@bundle", *_S39_ADD_APPLY])
case("syncr_add_apply_res_miss", stored("clean", ONE), ["@bundle", *_S39_ADD_APPLY, "--resolve-source-id", "z-9"])
case("syncr_add_apply_missing", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_ADD_APPLY])

# ---- S59.3: `sync --flush-only --force --manifest` and `--flush-only --manifest`
_S39_MAN = ["sync", "--flush-only", "--manifest"]
_S39_MAN_FORCE = ["sync", "--flush-only", "--force", "--manifest"]

case("syncr_man_clean_text", stored("clean", ONE), ["@bundle", *_S39_MAN])
case("syncr_man_clean_json", stored("clean", ONE), ["@bundle", *_S39_MAN, "--json"])
case("syncr_man_clean_q", stored("clean", ONE), ["@bundle", *_S39_MAN, "-q"])
case("syncr_man_nodb_noforce_q", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_MAN, "--no-db", "-q"])
case("syncr_man_nodb_noforce_json", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_MAN, "--no-db", "--json"])
case("syncr_man_symlink_q", stored("clean", ONE, **{".manifest.json": "link:other", "other": "x"}), ["@bundle", *_S39_MAN_FORCE, "-q"])
case("syncr_man_symlink_text", stored("clean", ONE, **{".manifest.json": "link:other", "other": "x"}), ["@bundle", *_S39_MAN_FORCE])
case("syncr_man_symlink_json", stored("clean", ONE, **{".manifest.json": "link:other", "other": "x"}), ["@bundle", *_S39_MAN_FORCE, "--json"])
case("syncr_man_symlink_nodb_q", bundle(**{"issues.jsonl": ONE, ".manifest.json": "link:other", "other": "x"}), ["@bundle", *_S39_MAN_FORCE, "--no-db", "-q"])
case("syncr_man_dir_q", stored("clean", ONE, **{".manifest.json/x": "1"}), ["@bundle", *_S39_MAN_FORCE, "-q"])
case("syncr_man_bad_policy", stored("clean", ONE), ["@bundle", *_S39_MAN_FORCE, "--error-policy", "bogus", "-q"])
case("syncr_man_bad_policy_json", stored("clean", ONE), ["@bundle", *_S39_MAN_FORCE, "--error-policy", "bogus", "--json"])
case("syncr_man_two_err_policy_link", stored("clean", ONE, **{".manifest.json": "link:other", "other": "x"}), ["@bundle", *_S39_MAN_FORCE, "--error-policy", "bogus", "-q"])
case("syncr_man_jsonl_symlink", stored("clean", "link:other", **{"other": ONE}), ["@bundle", *_S39_MAN_FORCE, "-q"])

# ---- S59.4: `sync --reconcile --dry-run --json` and `sync --reconcile --json`
_S39_REC_DRY_J = ["sync", "--reconcile", "--dry-run", "--json"]
_S39_REC_LIVE_J = ["sync", "--reconcile", "--json"]

case("syncr_rec_dry_json_missing", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_bad", stored("clean", "{bad\n"), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_bad_mark", stored("clean", "{bad\n=======\n"), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_dup_id", stored("clean", _S39_DUP_ID), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_dup_ref", stored("clean", jsonl(issue("a-1", external_ref="r-1"), issue("b-2", external_ref="r-1"))), ["@bundle", *_S39_REC_DRY_J])
case("syncr_rec_dry_json_nodb_miss", bundle(), ["@bundle", *_S39_REC_DRY_J, "--no-db"])
case("syncr_rec_dry_json_nodb_bad", bundle(**{"issues.jsonl": "{bad\n"}), ["@bundle", *_S39_REC_DRY_J, "--no-db"])
case("syncr_rec_dry_robot_mark", stored("clean", ONE + "=======\n"), ["@bundle", "sync", "--reconcile", "--dry-run", "--robot"])
case("syncr_rec_dry_env_json_mark", stored("clean", ONE + "=======\n"), ["@bundle", "@BR_OUTPUT_FORMAT=json", "sync", "--reconcile", "--dry-run"])
case("syncr_rec_live_json_missing", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_REC_LIVE_J])
case("syncr_rec_live_json_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_REC_LIVE_J])
case("syncr_rec_live_json_bad", stored("clean", "{bad\n"), ["@bundle", *_S39_REC_LIVE_J])
case("syncr_rec_live_json_nodb_bad", bundle(**{"issues.jsonl": "{bad\n"}), ["@bundle", *_S39_REC_LIVE_J, "--no-db"])

# ---- S59.5: `sync --witness` and `sync --migrate-source-repo-path`
_S39_WIT = ["sync", "--witness"]
_S39_MIG = ["sync", "--migrate-source-repo-path"]
_S39_MIG_APPLY = [*_S39_MIG, "--apply", "--expect-plan-sha256", _S39_SHA]

case("syncr_wit_q_basic", stored("clean", ONE), ["@bundle", *_S39_WIT, "-q"])
case("syncr_wit_q_chunks", stored("clean", ONE + jsonl(issue("a-2"))), ["@bundle", *_S39_WIT, "--witness-chunk-lines", "1", "--witness-parallelism", "2", "-q"])
case("syncr_wit_q_base", stored("clean", ONE, **{"beads.base.jsonl": ONE}), ["@bundle", *_S39_WIT, "-q"])
case("syncr_wit_q_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_WIT, "--no-db", "-q"])
case("syncr_wit_missing", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_WIT])
case("syncr_wit_missing_json", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_WIT, "--json"])
case("syncr_wit_missing_nodb", bundle(), ["@bundle", *_S39_WIT, "--no-db"])
case("syncr_wit_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_WIT])
case("syncr_wit_mark_json", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_WIT, "--json"])
case("syncr_wit_jsonl_link", stored("clean", "link:other", **{"other": ONE}), ["@bundle", *_S39_WIT])
case("syncr_wit_base_link", stored("clean", ONE, **{"beads.base.jsonl": "link:other", "other": ONE}), ["@bundle", *_S39_WIT])
case("syncr_wit_two_err_mark_link", stored("clean", ONE + "=======\n", **{"beads.base.jsonl": "link:other", "other": ONE}), ["@bundle", *_S39_WIT])

case("syncr_mig_dry_q_settled", stored("settled", None), ["@bundle", *_S39_MIG, "--dry-run", "-q"])
case("syncr_mig_nodb_canon_q", bundle(**{"issues.jsonl": _S39_BASE_A1}), ["@bundle", *_S39_MIG, "--no-db", "-q"])
case("syncr_mig_div_text", stored("clean", ONE), ["@bundle", *_S39_MIG])
case("syncr_mig_div_json", stored("clean", ONE), ["@bundle", *_S39_MIG, "--json"])
case("syncr_mig_div_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_MIG, "--no-db"])
case("syncr_mig_apply_wrong", stored("settled", None), ["@bundle", *_S39_MIG_APPLY])
case("syncr_mig_apply_wrong_json", stored("settled", None), ["@bundle", *_S39_MIG_APPLY, "--json"])
case("syncr_mig_apply_nodb", bundle(**{"issues.jsonl": ONE}), ["@bundle", *_S39_MIG_APPLY, "--no-db"])
case("syncr_mig_mark", stored("clean", ONE + "=======\n"), ["@bundle", *_S39_MIG])
case("syncr_mig_bad_json", stored("clean", "{bad\n"), ["@bundle", *_S39_MIG])
case("syncr_mig_two_err_bad_apply", stored("clean", "{bad\n"), ["@bundle", *_S39_MIG_APPLY])

# ---- S59.6: `sync --merge` (both sides modified same field + full 3-way merge)
_S39_MERGE = ["sync", "--merge"]

_S39_M_BOTH_EXT_NEWER = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_BOTH_DB_NEWER = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-04-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_BOTH_TIE = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-03-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_BOTH_FUTURE = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalFuture', updated_at = '2027-01-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="ExtTitle", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_DIFF_FIELD = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalTitle', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="Base", description="ExtDesc", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_BOTH_PRIO = _s39_with_sql(
    "clean",
    ["UPDATE issues SET priority = 0, updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="Base", priority=1, updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_BOTH_STATUS = _s39_with_sql(
    "clean",
    ["UPDATE issues SET status = 'in_progress', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="Base", status="blocked", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_LOCAL_ONLY = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'LocalOnly', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=_S39_BASE_A1,
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_EXT_ONLY = stored(
    "clean",
    jsonl(_s39_issue("a-1", title="ExtOnly", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_SAME_EDIT = _s39_with_sql(
    "clean",
    ["UPDATE issues SET title = 'SameEdit', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="SameEdit", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1_OLD},
)
_S39_M_NEW_BOTH_SIDES = _s39_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'LocalNew', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-02-01T00:00:00Z', '.', 0, 0)"
    ],
    text=_S39_BASE_A1 + jsonl(_s39_issue("b-3", title="ExtNew", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_AMBIG = stored(
    "clean",
    jsonl(_s39_issue("a-1", title="ExtStale", updated_at=T)),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_DEL_LOCAL = _s39_with_sql(
    "clean",
    ["DELETE FROM issues WHERE id = 'a-1'"],
    text=_S39_BASE_A1,
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_DEL_VS_MOD = _s39_with_sql(
    "clean",
    ["DELETE FROM issues WHERE id = 'a-1'"],
    text=jsonl(_s39_issue("a-1", title="ExtMod", updated_at="2026-03-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_DEL_EXT = stored("clean", "", **{"beads.base.jsonl": _S39_BASE_A1})
_S39_M_DEL_EXT_PARTIAL = _s39_with_sql(
    "clean",
    [
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'A-2', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-01-02T03:04:05Z', '.', 0, 0)"
    ],
    text=_S39_BASE_A1,
    **{"beads.base.jsonl": _S39_TWO_CANON},
)
_S39_M_TOMB = stored(
    "tomb",
    jsonl(
        _s39_issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"),
        _s39_issue("a-2", title="Resurrect", updated_at="2026-10-01T00:00:00Z"),
    ),
    **{
        "beads.base.jsonl": jsonl(
            _s39_issue("a-1", title="DB", updated_at="2026-09-21T14:13:20Z"),
            _s39_issue("a-2", title="A-2", updated_at=T),
        )
    },
)
_S39_M_COMMENTS_ONLY = _s39_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'from db', '2026-02-01T00:00:00Z')",
        "UPDATE issues SET updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'",
    ],
    text=jsonl(
        _s39_issue(
            "a-1",
            title="A-1",
            updated_at="2026-03-01T00:00:00Z",
            comments=[comment("a-1", id=1, author="bob", text="from jsonl", created_at="2026-03-01T00:00:00Z")],
        )
    ),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_COMMENTS_BOTH = _s39_with_sql(
    "clean",
    [
        "INSERT INTO comments (id, issue_id, author, text, created_at) VALUES (1, 'a-1', 'alice', 'from db', '2026-02-01T00:00:00Z')",
        "UPDATE issues SET title = 'LocalTitle', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'",
    ],
    text=jsonl(
        _s39_issue(
            "a-1",
            title="ExtTitle",
            updated_at="2026-03-01T00:00:00Z",
            comments=[comment("a-1", id=1, author="bob", text="from jsonl", created_at="2026-03-01T00:00:00Z")],
        )
    ),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_MULTI = _s39_with_sql(
    "clean",
    [
        "UPDATE issues SET title = 'Local1', updated_at = '2026-02-01T00:00:00Z' WHERE id = 'a-1'",
        "INSERT INTO issues (id, title, status, priority, issue_type, created_at, updated_at, source_repo, compaction_level, original_size) "
        "VALUES ('a-2', 'Local2', 'open', 2, 'task', '2026-01-02T03:04:05Z', '2026-02-01T00:00:00Z', '.', 0, 0)",
    ],
    text=jsonl(
        _s39_issue("a-1", title="Ext1", updated_at="2026-03-01T00:00:00Z"),
        _s39_issue("a-2", title="A-2", updated_at=T),
    ),
    **{"beads.base.jsonl": _S39_TWO_CANON},
)
_S39_M_ID_COLL = stored(
    "clean",
    jsonl(_s39_issue("a-1", title="Other", created_at="2026-05-01T00:00:00Z", updated_at="2026-05-01T00:00:00Z")),
    **{"beads.base.jsonl": _S39_BASE_A1},
)
_S39_M_CONV = stored("clean", jsonl(_s39_issue("a-1", title="ExtConv", updated_at="2026-03-01T00:00:00Z")))

case("syncr_merge_both_manual", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE])
case("syncr_merge_both_manual_json", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_both_manual_q", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "-q"])
case("syncr_merge_both_fdb_text", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-db"])
case("syncr_merge_both_fdb_json", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_both_fdb_robot", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-db", "--robot"])
case("syncr_merge_both_fdb_q", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-db", "-q"])
case("syncr_merge_both_fjsonl_text", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-jsonl"])
case("syncr_merge_both_fjsonl_json", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_both_force_ext_text", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force"])
case("syncr_merge_both_force_ext_json", _S39_M_BOTH_EXT_NEWER, ["@bundle", *_S39_MERGE, "--force", "--json"])
case("syncr_merge_both_force_db_json", _S39_M_BOTH_DB_NEWER, ["@bundle", *_S39_MERGE, "--force", "--json"])
case("syncr_merge_both_force_tie_json", _S39_M_BOTH_TIE, ["@bundle", *_S39_MERGE, "--force", "--json"])
case("syncr_merge_both_future_note", _S39_M_BOTH_FUTURE, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_diff_field_man", _S39_M_DIFF_FIELD, ["@bundle", *_S39_MERGE])
case("syncr_merge_diff_field_fdb", _S39_M_DIFF_FIELD, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_both_priority_man", _S39_M_BOTH_PRIO, ["@bundle", *_S39_MERGE])
case("syncr_merge_both_status_fjsonl", _S39_M_BOTH_STATUS, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_both_tty_ok", _S39_M_BOTH_EXT_NEWER, ["@bundle", "@tty", *_S39_MERGE, "--force-db"])
case("syncr_merge_both_tty_err", _S39_M_BOTH_EXT_NEWER, ["@bundle", "@tty", *_S39_MERGE])
case("syncr_merge_local_only_text", _S39_M_LOCAL_ONLY, ["@bundle", *_S39_MERGE])
case("syncr_merge_local_only_json", _S39_M_LOCAL_ONLY, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_ext_only_text", _S39_M_EXT_ONLY, ["@bundle", *_S39_MERGE])
case("syncr_merge_ext_only_json", _S39_M_EXT_ONLY, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_both_same_edit", _S39_M_SAME_EDIT, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_new_both_sides", _S39_M_NEW_BOTH_SIDES, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_ambig_manual", _S39_M_AMBIG, ["@bundle", *_S39_MERGE])
case("syncr_merge_ambig_fdb", _S39_M_AMBIG, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_ambig_fjsonl", _S39_M_AMBIG, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_ambig_force", _S39_M_AMBIG, ["@bundle", *_S39_MERGE, "--force", "--json"])
case("syncr_merge_del_local", _S39_M_DEL_LOCAL, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_del_vs_mod_man", _S39_M_DEL_VS_MOD, ["@bundle", *_S39_MERGE])
case("syncr_merge_del_vs_mod_fdb", _S39_M_DEL_VS_MOD, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_del_vs_mod_fjsonl", _S39_M_DEL_VS_MOD, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_del_vs_mod_force", _S39_M_DEL_VS_MOD, ["@bundle", *_S39_MERGE, "--force", "--json"])
case("syncr_merge_del_ext_man", _S39_M_DEL_EXT, ["@bundle", *_S39_MERGE])
case("syncr_merge_del_ext_fjsonl", _S39_M_DEL_EXT, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_del_ext_actor", _S39_M_DEL_EXT, ["@bundle", *_S39_MERGE, "--force-jsonl", "--actor", "alice", "--json"])
case("syncr_merge_del_ext_partial_man", _S39_M_DEL_EXT_PARTIAL, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_del_ext_partial_fj", _S39_M_DEL_EXT_PARTIAL, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_tomb_prot", _S39_M_TOMB, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_comments_only", _S39_M_COMMENTS_ONLY, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_comments_both_fj", _S39_M_COMMENTS_BOTH, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_multi_issues", _S39_M_MULTI, ["@bundle", *_S39_MERGE, "--force-db"])
case("syncr_merge_id_collision", _S39_M_ID_COLL, ["@bundle", *_S39_MERGE, "--json"])
case("syncr_merge_conv_no_base_man", _S39_M_CONV, ["@bundle", *_S39_MERGE])
case("syncr_merge_conv_no_base_fdb", _S39_M_CONV, ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_conv_no_base_fj", _S39_M_CONV, ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_miss_jsonl_man", bundle(**_S39_CLEAN_NO_FILE), ["@bundle", *_S39_MERGE])
case("syncr_merge_miss_jsonl_fdb", bundle(**_S39_CLEAN_NO_FILE, **{"beads.base.jsonl": _S39_BASE_A1}), ["@bundle", *_S39_MERGE, "--force-db", "--json"])
case("syncr_merge_miss_jsonl_fj", bundle(**_S39_CLEAN_NO_FILE, **{"beads.base.jsonl": _S39_BASE_A1}), ["@bundle", *_S39_MERGE, "--force-jsonl", "--json"])
case("syncr_merge_nodb_noncanon", bundle(**{"issues.jsonl": jsonl(issue("a-1", title="Ext")), "beads.base.jsonl": _S39_BASE_A1_OLD}), ["@bundle", *_S39_MERGE, "--no-db"])
case("syncr_merge_nodb_canon", bundle(**{"issues.jsonl": jsonl(_s39_issue("a-1", title="Ext")), "beads.base.jsonl": _S39_BASE_A1_OLD}), ["@bundle", *_S39_MERGE, "--no-db", "--json"])
case("syncr_merge_mark", stored("clean", _S39_BASE_A1 + "=======\n", **{"beads.base.jsonl": _S39_BASE_A1}), ["@bundle", *_S39_MERGE])
case("syncr_merge_bad_json", stored("clean", "{bad\n", **{"beads.base.jsonl": _S39_BASE_A1}), ["@bundle", *_S39_MERGE])
case("syncr_merge_base_bad", stored("clean", _S39_BASE_A1, **{"beads.base.jsonl": "{bad\n"}), ["@bundle", *_S39_MERGE])
case("syncr_merge_base_link", stored("clean", _S39_BASE_A1, **{"beads.base.jsonl": "link:other", "other": _S39_BASE_A1}), ["@bundle", *_S39_MERGE])
case("syncr_merge_two_err_base_jsonl", stored("clean", _S39_BASE_A1 + "=======\n", **{"beads.base.jsonl": "{bad\n"}), ["@bundle", *_S39_MERGE])
