# S94: Review of `count`, `stats`, `stale`, `orphans`, `changelog`, `lint`, `history`, and `audit`
# (`revcnt_`, slice 74-review-counts, round 2).
import hashlib as _s74_hashlib
import json as _s74_json
import sqlite3 as _s74_sqlite3
import tempfile as _s74_tempfile
import zlib as _s74_zlib


def _s74_with_sql(orders, text=ONE, **more):
    """Build a deterministic @bundle from stored clean DB after running SQL `orders` (zhex: > 4 KB)."""
    files = {}
    with _s74_tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        for name, ref in DATABASES["clean"].items():
            (p / name).write_bytes(BYTES[ref])
        db = _s74_sqlite3.connect(str(p / "beads.db"))
        for sql in orders:
            db.execute(sql)
        db.commit()
        db.execute("pragma wal_checkpoint(truncate)")
        db.close()
        for name in sorted(DATABASES["clean"].keys()):
            if name in ("beads.db-wal", "beads.db-shm"):
                continue
            raw = (p / name).read_bytes()
            files[name] = "zhex:" + _s74_zlib.compress(raw, 9).hex() if len(raw) > 4096 else "hex:" + raw.hex()
    if text is not None:
        files["issues.jsonl"] = text
    files.update(more)
    return bundle(**files)


def _s74_git_obj(kind, body):
    raw = f"{kind} {len(body)}\0".encode() + body
    sha = _s74_hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + _s74_zlib.compress(raw).hex()


def _s74_git_repo(commits, tag_name=None, tag_ts=None, tag_light=False):
    """Build a linear git repo from `commits = [(msg, ts, blob_bytes), ...]` oldest -> newest."""
    files = {
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
    }
    parent = None
    shas = []
    for msg, ts, blob in commits:
        b_sha, b_p, b_d = _s74_git_obj("blob", blob)
        t_sha, t_p, t_d = _s74_git_obj("tree", b"100644 issues.jsonl\0" + bytes.fromhex(b_sha))
        # Also nest under .beads/issues.jsonl for stats activity tests when needed
        p_line = f"parent {parent}\n" if parent else ""
        c_body = f"tree {t_sha}\n{p_line}author A <a@b> {ts} +0000\ncommitter A <a@b> {ts} +0000\n\n{msg}\n".encode()
        c_sha, c_p, c_d = _s74_git_obj("commit", c_body)
        files[b_p] = b_d
        files[t_p] = t_d
        files[c_p] = c_d
        parent = c_sha
        shas.append(c_sha)
    files[".git/refs/heads/main"] = parent + "\n"
    if tag_name:
        if tag_light:
            files[f".git/refs/tags/{tag_name}"] = shas[0] + "\n"
        else:
            tg_body = f"object {shas[0]}\ntype commit\ntag {tag_name}\ntagger A <a@b> {tag_ts} +0000\n\ntag\n".encode()
            tg_sha, tg_p, tg_d = _s74_git_obj("tag", tg_body)
            files[tg_p] = tg_d
            files[f".git/refs/tags/{tag_name}"] = tg_sha + "\n"
    return shas, files


def _s74_git_beads_repo(commits):
    """Build a git repo whose tree holds `.beads/issues.jsonl` for `stats` recent activity."""
    files = {
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n",
    }
    parent = None
    for msg, ts, jsonl_bytes in commits:
        b_sha, b_p, b_d = _s74_git_obj("blob", jsonl_bytes)
        bt_sha, bt_p, bt_d = _s74_git_obj("tree", b"100644 issues.jsonl\0" + bytes.fromhex(b_sha))
        rt_sha, rt_p, rt_d = _s74_git_obj("tree", b"40000 .beads\0" + bytes.fromhex(bt_sha))
        p_line = f"parent {parent}\n" if parent else ""
        c_body = f"tree {rt_sha}\n{p_line}author A <a@b> {ts} +0000\ncommitter A <a@b> {ts} +0000\n\n{msg}\n".encode()
        c_sha, c_p, c_d = _s74_git_obj("commit", c_body)
        files[b_p] = b_d
        files[bt_p] = bt_d
        files[rt_p] = rt_d
        files[c_p] = c_d
        parent = c_sha
    files[".git/refs/heads/main"] = parent + "\n"
    return parent, files


def _s74_mixed_tracker(n):
    """Deterministic tracker of `n` issues with mixed statuses, types, priorities, assignees, labels, dates, templates, wisps."""
    statuses = ["open", "in_progress", "blocked", "deferred", "draft", "pinned", "closed", "tombstone", "review"]
    kinds = ["task", "bug", "feature", "epic", "chore", "docs", "question", "custom"]
    assignees = [None, "", "alice", "bob", "carol", "zoe"]
    label_sets = [[], ["fe"], ["be", "urgent"], ["fe", "be"], ["ops"], ["fe", "fe"]]
    rows = []
    for i in range(1, n + 1):
        st = statuses[(i - 1) % len(statuses)]
        kd = kinds[(i - 1) % len(kinds)]
        pr = (i - 1) % 5
        asn = assignees[(i - 1) % len(assignees)]
        lbls = label_sets[(i - 1) % len(label_sets)]
        day = 1 + ((i - 1) % 28)
        month = 1 + ((i - 1) % 8)
        cr = f"2026-{month:02d}-{day:02d}T03:04:05Z"
        upd = f"2026-{month:02d}-{day:02d}T05:04:05Z"
        kw = {
            "title": f"Item {i} {kd}",
            "status": st,
            "issue_type": kd,
            "priority": pr,
            "created_at": cr,
            "updated_at": upd,
        }
        if asn is not None:
            kw["assignee"] = asn
        if lbls:
            kw["labels"] = lbls
        if st == "closed":
            hrs = (i % 48) + 1
            c_day = day + (hrs // 24)
            c_hr = 3 + (hrs % 24)
            if c_hr >= 24:
                c_day += 1
                c_hr -= 24
            if c_day > 28:
                c_day = 28
                c_hr = 23
            kw["closed_at"] = f"2026-{month:02d}-{c_day:02d}T{c_hr:02d}:04:05Z"
        elif st == "tombstone":
            kw["deleted_at"] = upd
        elif st == "deferred":
            kw["defer_until"] = "2026-09-22T00:00:00Z" if i % 2 == 0 else "2026-09-20T00:00:00Z"
        if i % 17 == 0 and st != "tombstone":
            kw["is_template"] = True
        if i % 23 == 0 and st == "open":
            kw["pinned"] = True
        if i % 11 == 0 and kd in ("bug", "task", "feature"):
            kw["acceptance_criteria"] = "- [ ] done"
            if kd == "bug":
                kw["description"] = "## Steps to Reproduce\n1. run\n"
        elif i % 13 == 0 and kd == "epic":
            kw["description"] = "## Success Criteria\nall green\n"
        iid = f"a-wisp-{i}" if (i % 41 == 0 and st == "open") else f"a-{i:03d}"
        rows.append(issue(iid, **kw))
    return jsonl(*rows)


_S74_EMPTY = ""
_S74_50 = _s74_mixed_tracker(50)
_S74_300 = _s74_mixed_tracker(300)

# ==============================================================================
# 1. `count` (S94.1) — 0, 1, 50, 300 issues + every flag & grouping
# ==============================================================================
for _tag, _data in (("zero", _S74_EMPTY), ("one", ONE), ("50", _S74_50), ("300", _S74_300)):
    case(f"revcnt_cnt_{_tag}_json", _data, ["count", "--json"])
    case(f"revcnt_cnt_{_tag}_text", _data, ["count"])

for _by in ("status", "priority", "type", "assignee", "label"):
    case(f"revcnt_cnt_50_by_{_by}_json", _S74_50, ["count", "--by", _by, "--json"])
    case(f"revcnt_cnt_50_by_{_by}_text", _S74_50, ["count", "--by", _by])
    case(f"revcnt_cnt_300_by_{_by}_json", _S74_300, ["count", "--by", _by, "--json"])

case("revcnt_cnt_300_by_status_inc_closed", _S74_300, ["count", "--by-status", "--include-closed", "--json"])
case("revcnt_cnt_300_by_priority_all", _S74_300, ["count", "--by-priority", "--status", "all", "--json"])
case("revcnt_cnt_300_by_type_tmpl", _S74_300, ["count", "--by-type", "--include-templates", "--json"])
case("revcnt_cnt_300_by_assignee_inc_closed", _S74_300, ["count", "--by-assignee", "--include-closed", "--json"])
case("revcnt_cnt_300_by_label_inc_closed", _S74_300, ["count", "--by-label", "--include-closed", "--json"])
case("revcnt_cnt_300_by_label_excl", _S74_300, ["count", "--by-label", "--exclude-label", "fe", "--json"])
case("revcnt_cnt_50_unassigned", _S74_50, ["count", "--unassigned", "--json"])
case("revcnt_cnt_300_unassigned_by_status", _S74_300, ["count", "--unassigned", "--by-status", "--json"])
case("revcnt_cnt_50_assignee_empty", _S74_50, ["count", "--assignee", "", "--json"])
case("revcnt_cnt_50_assignee_alice", _S74_50, ["count", "--assignee", "alice", "--by-type", "--json"])
case("revcnt_cnt_50_status_tomb", _S74_50, ["count", "--status", "tombstone", "--json"])
case("revcnt_cnt_50_status_all_tomb", _S74_50, ["count", "--status", "all,tombstone", "--json"])
case("revcnt_cnt_50_status_multi", _S74_50, ["count", "--status", "deferred,closed,inprogress", "--by-status", "--json"])
case("revcnt_cnt_50_type_multi", _S74_50, ["count", "--type", "bug,custom", "--json"])
case("revcnt_cnt_50_prio_range", _S74_50, ["count", "--priority", "P0-P2", "--by-priority", "--json"])
case("revcnt_cnt_50_title_ascii", _S74_50, ["count", "--title-contains", "BUG", "--json"])
case("revcnt_cnt_title_uni_no_fold", jsonl(issue("a-1", title="Éclair 100% ok_now"), issue("a-2", title="abc 100X okZnow")),
     ["count", "--title-contains", "éclair", "--json"])
case("revcnt_cnt_title_like_escape", jsonl(issue("a-1", title="Éclair 100% ok_now"), issue("a-2", title="abc 100X okZnow")),
     ["count", "--title-contains", "100%", "--json"])
case("revcnt_cnt_50_excl_multi", _S74_50, ["count", "--exclude-label", "fe", "--exclude-label", "ops", "--json"])
case("revcnt_cnt_50_toon", _S74_50, ["@BR_OUTPUT_FORMAT=toon", "count", "--by-status"])
case("revcnt_cnt_50_quiet", _S74_50, ["count", "--by-status", "-q"])
case("revcnt_cnt_50_tty", _S74_50, ["@tty", "count", "--by-status"])
case("revcnt_cnt_50_nodb", _S74_50, ["count", "--by-label", "--no-db", "--json"])
case("revcnt_cnt_conflict_by", ONE, ["count", "--by", "status", "--by-priority", "--json"])
case("revcnt_cnt_by_twice_err", ONE, ["count", "--by", "status", "--by", "priority", "--json"])
case("revcnt_cnt_bad_prio_err", ONE, ["count", "--priority", "9", "--json"])
case("revcnt_cnt_closed_before_created_err", jsonl(
    issue("a-1", status="closed", created_at="2026-01-05T10:00:00Z", updated_at="2026-01-05T10:00:00Z", closed_at="2026-01-05T05:00:00Z")
), ["count", "--include-closed", "--json"])
case("revcnt_cnt_closed_before_created_nodb_err", jsonl(
    issue("a-1", status="closed", created_at="2026-01-05T10:00:00Z", updated_at="2026-01-05T10:00:00Z", closed_at="2026-01-05T05:00:00Z")
), ["count", "--include-closed", "--no-db", "--json"])

# ==============================================================================
# 2. `stats` / `status` (S94.2) — 0, 1, 50, 300 issues + lead time, epics, capacity, activity
# ==============================================================================
for _tag, _data in (("zero", _S74_EMPTY), ("one", ONE), ("50", _S74_50), ("300", _S74_300)):
    case(f"revcnt_stats_{_tag}_json", _data, ["stats", "--json"])
    case(f"revcnt_stats_{_tag}_text", _data, ["stats"])

case("revcnt_stats_50_all_bd_json", _S74_50, ["stats", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--json"])
case("revcnt_stats_50_all_bd_text", _S74_50, ["stats", "--by-type", "--by-priority", "--by-assignee", "--by-label"])
case("revcnt_stats_300_all_bd_json", _S74_300, ["stats", "--by-type", "--by-priority", "--by-assignee", "--by-label", "--json"])
case("revcnt_status_50_alias_json", _S74_50, ["status", "--by-type", "--json"])
case("revcnt_stats_50_toon", _S74_50, ["stats", "--format", "toon"])
case("revcnt_stats_50_quiet", _S74_50, ["stats", "-q"])
case("revcnt_stats_50_tty", _S74_50, ["@tty", "stats", "--by-type"])
case("revcnt_stats_tty_disp_color_false", bundle(**{
    "issues.jsonl": ONE,
    "config.yaml": "issue_prefix: zz\ndisplay:\n  color: false\n",
}), ["@bundle", "@tty", "stats"])
case("revcnt_stats_closed_no_at_db", jsonl(issue("a-1", status="closed")), ["stats", "--json"])
case("revcnt_stats_closed_no_at_nodb", jsonl(issue("a-1", status="closed")), ["stats", "--no-db", "--json"])
case("revcnt_stats_neg_lead_jsonl_err", jsonl(
    issue("a-1", status="closed", created_at="2026-01-05T10:00:00Z", updated_at="2026-01-05T10:00:00Z", closed_at="2026-01-05T05:00:00Z")
), ["stats", "--json"])

_S74_DB_NEG_LEAD = _s74_with_sql([
    "UPDATE issues SET status = 'closed', created_at = '2026-01-05T10:00:00Z', updated_at = '2026-01-05T10:00:00Z', closed_at = '2026-01-05T05:00:00Z' WHERE id = 'a-1'",
], text=ONE)
case("revcnt_stats_db_neg_lead_json", _S74_DB_NEG_LEAD, ["@bundle", "stats", "--no-auto-import", "--json"])
case("revcnt_stats_db_neg_lead_text", _S74_DB_NEG_LEAD, ["@bundle", "stats", "--no-auto-import"])

_S74_DB_NEG36 = _s74_with_sql([
    "UPDATE issues SET status = 'closed', created_at = '2026-01-05T12:00:00Z', updated_at = '2026-01-05T12:00:00Z', closed_at = '2026-01-04T00:00:00Z' WHERE id = 'a-1'",
], text=ONE)
case("revcnt_stats_db_neg36_json", _S74_DB_NEG36, ["@bundle", "stats", "--no-auto-import", "--json"])
case("revcnt_stats_db_neg36_text", _S74_DB_NEG36, ["@bundle", "stats", "--no-auto-import"])
case("revcnt_stats_db_neg36_tty", _S74_DB_NEG36, ["@bundle", "@tty", "stats", "--no-auto-import"])

_S74_LEAD_BOUND = jsonl(
    issue("a-1", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-02T00:00:00Z", closed_at="2026-01-02T00:00:00Z"),
    issue("a-2", status="closed", created_at="2026-01-01T00:00:00Z", updated_at="2026-01-03T12:00:00Z", closed_at="2026-01-03T12:00:00Z"),
)
case("revcnt_stats_lead_days_json", _S74_LEAD_BOUND, ["stats", "--json"])
case("revcnt_stats_lead_days_text", _S74_LEAD_BOUND, ["stats"])

_S74_DEFER_BOUND = jsonl(
    issue("a-1", status="open", defer_until="2026-09-21T14:13:19Z"),
    issue("a-2", status="open", defer_until="2026-09-21T14:13:20Z"),
    issue("a-3", status="open", defer_until="2026-09-21T14:13:21Z"),
)
case("revcnt_stats_defer_bound", _S74_DEFER_BOUND, ["stats", "--json"])

_S74_EPICS_BLK = jsonl(
    issue("e-1", issue_type="epic", status="open"),
    issue("e-1.1", status="closed", closed_at=T, dependencies=[dep("e-1.1", "e-1", kind="parent-child")]),
    issue("e-2", issue_type="epic", status="open"),
    issue("e-2.1", status="tombstone", deleted_at=T, dependencies=[dep("e-2.1", "e-2", kind="parent-child")]),
    issue("e-3", issue_type="epic", status="open"),
    issue("e-3.1", status="open", is_template=True, dependencies=[dep("e-3.1", "e-3", kind="parent-child")]),
    issue("e-4", issue_type="epic", status="open", is_template=True),
    issue("e-4.1", status="closed", closed_at=T, dependencies=[dep("e-4.1", "e-4", kind="parent-child")]),
    issue("b-1", status="open"),
    issue("b-2", status="deferred", dependencies=[dep("b-2", "b-1")]),
    issue("b-3", status="draft", dependencies=[dep("b-3", "b-1")]),
    issue("b-4", status="pinned", dependencies=[dep("b-4", "b-1")]),
    issue("b-5", status="open", issue_type="epic", dependencies=[dep("b-5", "b-1")]),
    issue("b-6", status="open", dependencies=[dep("b-6", "b-5", kind="parent-child")]),
)
case("revcnt_stats_epics_blocked_json", _S74_EPICS_BLK, ["stats", "--json"])
case("revcnt_stats_epics_blocked_text", _S74_EPICS_BLK, ["stats"])

_S74_CAP_POL = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 2\n"
)
case("revcnt_stats_cap_json", bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress")), "policy.yaml": _S74_CAP_POL}),
     ["@bundle", "stats", "--json"])
case("revcnt_stats_cap_text", bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress")), "policy.yaml": _S74_CAP_POL}),
     ["@bundle", "stats"])

_S74_CAP_FULL_POL = (
    "workflow:\n"
    "  statuses: [open, in_progress, blocked, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        soft: 1\n"
    "        hard: 2\n"
    "    groups:\n"
    "      active:\n"
    "        statuses: [open, in_progress]\n"
    "        hard: 1\n"
)
_S74_CAP_FULL_B = bundle(**{"issues.jsonl": jsonl(issue("a-1", status="in_progress"), issue("a-2", status="open")), "policy.yaml": _S74_CAP_FULL_POL})
case("revcnt_stats_cap_full_json", _S74_CAP_FULL_B, ["@bundle", "stats", "--json"])
case("revcnt_stats_cap_full_text", _S74_CAP_FULL_B, ["@bundle", "stats"])
case("revcnt_stats_cap_full_tty", _S74_CAP_FULL_B, ["@bundle", "@tty", "stats"])
case("revcnt_stats_cap_full_toon", _S74_CAP_FULL_B, ["@bundle", "stats", "--format", "toon"])

_S74_CAP_BAD_SH = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        soft: 2\n"
    "        hard: 1\n"
)
_S74_CAP_BAD_ZERO = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 0\n"
)
_S74_CAP_BAD_UNDECL = (
    "workflow:\n"
    "  statuses: [open, closed]\n"
    "  capacity:\n"
    "    statuses:\n"
    "      in_progress:\n"
    "        hard: 2\n"
)
_S74_CAP_BAD_WT = (
    "workflow:\n"
    "  statuses: [open, in_progress, closed]\n"
    "  capacity:\n"
    "    counting:\n"
    "      hierarchy: all\n"
    "      weights:\n"
    "        default: 2\n"
)
case("revcnt_stats_cap_soft_gt_hard_err", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S74_CAP_BAD_SH}), ["@bundle", "stats", "--json"])
case("revcnt_stats_cap_zero_hard_err", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S74_CAP_BAD_ZERO}), ["@bundle", "stats", "--json"])
case("revcnt_stats_cap_undeclared_err", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S74_CAP_BAD_UNDECL}), ["@bundle", "stats", "--json"])
case("revcnt_stats_cap_weights_bad_mode_err", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S74_CAP_BAD_WT}), ["@bundle", "stats", "--json"])
case("revcnt_cnt_cap_soft_gt_hard_err", bundle(**{"issues.jsonl": ONE, "policy.yaml": _S74_CAP_BAD_SH}), ["@bundle", "count", "--json"])

_S74_ACT_1 = jsonl(issue("a-1", status="open"))
_S74_ACT_2 = jsonl(issue("a-1", status="closed", closed_at="2026-09-21T10:00:00Z"), issue("a-2", status="open"))
_S74_ACT_3 = jsonl(issue("a-1", status="open"), issue("a-2", status="open", title="Edited"))
_, _S74_ACT_GIT = _s74_git_beads_repo([
    ("old commit outside 24h", 1789800000, _S74_ACT_1.encode()),
    ("close a-1 create a-2", 1789980000, _S74_ACT_2.encode()),
    ("reopen a-1 update a-2", 1789995000, _S74_ACT_3.encode()),
])
case("revcnt_stats_act_24h_json", bundle(root=_S74_ACT_GIT, **{"issues.jsonl": _S74_ACT_3}), ["@bundle", "stats", "--json"])
case("revcnt_stats_act_24h_text", bundle(root=_S74_ACT_GIT, **{"issues.jsonl": _S74_ACT_3}), ["@bundle", "stats"])
case("revcnt_stats_act_noact_json", bundle(root=_S74_ACT_GIT, **{"issues.jsonl": _S74_ACT_3}), ["@bundle", "stats", "--no-activity", "--json"])
case("revcnt_stats_act_48h_flag", bundle(root=_S74_ACT_GIT, **{"issues.jsonl": _S74_ACT_3}), ["@bundle", "stats", "--activity", "--activity-hours", "48", "--json"])
case("revcnt_stats_act_zero_hrs", bundle(root=_S74_ACT_GIT, **{"issues.jsonl": _S74_ACT_3}), ["@bundle", "stats", "--activity-hours", "0", "--json"])
case("revcnt_stats_robot_50", _S74_50, ["stats", "--robot"])
case("revcnt_stats_act_neg_err", ONE, ["stats", "--activity-hours", "-5", "--json"])

# ==============================================================================
# 3. `stale` (S94.3) — 0, 1, 50, 300 issues + clock boundaries, statuses, fractional clock
# ==============================================================================
for _tag, _data in (("zero", _S74_EMPTY), ("one", ONE), ("50", _S74_50), ("300", _S74_300)):
    case(f"revcnt_stale_{_tag}_json", _data, ["stale", "--json"])
    case(f"revcnt_stale_{_tag}_text", _data, ["stale"])

_S74_STALE_CLOCK = jsonl(
    issue("a-1", created_at="2025-01-01T00:00:00Z", updated_at="2025-09-21T14:13:20Z", assignee="alice"),
    issue("a-2", updated_at="2026-08-22T14:13:20Z"),
    issue("a-3", updated_at="2026-08-22T14:13:21Z"),
    issue("a-4", updated_at="2026-09-20T14:13:19Z", assignee=""),
    issue("a-5", updated_at="2026-09-20T14:13:20Z"),
    issue("a-6", updated_at="2026-09-20T14:13:21Z"),
    issue("a-7", updated_at="2026-09-21T14:13:19Z"),
    issue("a-8", updated_at="2026-09-21T14:13:20Z"),
    issue("a-9", updated_at="2026-09-21T14:13:21Z"),
    issue("a-10", updated_at="2026-09-20T16:13:20+02:00"),
    issue("a-11", updated_at="2026-09-20T16:13:21+02:00"),
    issue("a-12", updated_at="2026-09-20T14:13:20Z", status="deferred"),
    issue("a-13", updated_at="2026-09-20T14:13:20Z", status="closed", closed_at="2026-09-20T14:13:20Z"),
    issue("a-14", updated_at="2026-09-20T14:13:20Z", status="tombstone", deleted_at="2026-09-20T14:13:20Z"),
    issue("a-15", updated_at="2026-09-20T14:13:20Z", is_template=True),
)
case("revcnt_stale_d0_json", _S74_STALE_CLOCK, ["stale", "--days", "0", "--json"])
case("revcnt_stale_d0_text", _S74_STALE_CLOCK, ["stale", "--days", "0"])
case("revcnt_stale_d1_json", _S74_STALE_CLOCK, ["stale", "--days", "1", "--json"])
case("revcnt_stale_d1_text", _S74_STALE_CLOCK, ["stale", "--days", "1"])
case("revcnt_stale_d30_json", _S74_STALE_CLOCK, ["stale", "--days", "30", "--json"])
case("revcnt_stale_d365_json", _S74_STALE_CLOCK, ["stale", "--days", "365", "--json"])
case("revcnt_stale_d36500_json", _S74_STALE_CLOCK, ["stale", "--days", "36500", "--json"])
case("revcnt_stale_d36501_err", _S74_STALE_CLOCK, ["stale", "--days", "36501", "--json"])
case("revcnt_stale_neg1_err", ONE, ["stale", "--days=-1", "--json"])
case("revcnt_stale_neg0_err", ONE, ["stale", "--days", "-0", "--json"])
case("revcnt_stale_status_closed", _S74_STALE_CLOCK, ["stale", "--days", "0", "--status", "closed", "--json"])
case("revcnt_stale_status_tomb", _S74_STALE_CLOCK, ["stale", "--days", "0", "--status", "tombstone", "--json"])
case("revcnt_stale_status_multi", _S74_STALE_CLOCK, ["stale", "--days", "0", "--status", "deferred,closed", "--json"])
case("revcnt_stale_status_space", _S74_STALE_CLOCK, ["stale", "--days", "0", "--status", " open ", "--json"])
case("revcnt_stale_status_all", _S74_STALE_CLOCK, ["stale", "--days", "0", "--status", "all", "--json"])
case("revcnt_stale_frac_clk", jsonl(
    issue("a-1", updated_at="2026-09-21T14:13:20.499Z"),
    issue("a-2", updated_at="2026-09-21T14:13:20.500Z"),
    issue("a-3", updated_at="2026-09-21T14:13:20.501Z"),
), ["@clock=1790000000.5", "stale", "--days", "0", "--json"])
case("revcnt_stale_50_toon", _S74_50, ["@BR_OUTPUT_FORMAT=toon", "stale", "--days", "30"])
case("revcnt_stale_50_quiet", _S74_50, ["stale", "--days", "30", "-q"])
case("revcnt_stale_50_tty", _S74_50, ["@tty", "stale", "--days", "30"])
case("revcnt_stale_upd_before_created", jsonl(
    issue("a-1", created_at="2026-01-02T03:04:05Z", updated_at="2025-09-21T14:13:20Z"),
), ["stale", "--days", "300", "--json"])
case("revcnt_stale_tty_zero", _S74_EMPTY, ["@tty", "stale"])
case("revcnt_stale_future_upd", jsonl(
    issue("a-1", created_at="2026-09-21T14:13:20Z", updated_at="2026-09-25T00:00:00Z"),
), ["stale", "--days", "0", "--json"])

# ==============================================================================
# 4. `orphans` (S94.4) — 0, 1, 50, 300 issues + git refs, boundaries, --db, templates
# ==============================================================================
_, _S74_ORP_GIT_1 = _s74_git_repo([
    ("older commit on a-1 and a-001", 1789990000, b"1\n"),
    ("latest fix A-1, a-1.2, foo-2, ba-1, a-1x, a-002", 1789995000, b"2\n"),
])
case("revcnt_orp_zero_json", _S74_EMPTY, ["orphans", "--json"])
case("revcnt_orp_zero_text", _S74_EMPTY, ["orphans"])
case("revcnt_orp_one_nogit", ONE, ["orphans", "--json"])
case("revcnt_orp_one_git_json", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "--json"])
case("revcnt_orp_one_git_details", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "--details"])
case("revcnt_orp_50_git_json", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": _S74_50}), ["@bundle", "orphans", "--json"])
case("revcnt_orp_50_git_text", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": _S74_50}), ["@bundle", "orphans", "--details"])
case("revcnt_orp_300_git_json", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": _S74_300}), ["@bundle", "orphans", "--json"])

_S74_ORP_MIXED = jsonl(
    issue("a-1", status="open"),
    issue("a-1.2", status="in_progress"),
    issue("foo-2", status="open"),
    issue("ba-1", status="open"),
    issue("a-1x", status="open"),
    issue("a-001", status="closed", closed_at=T),
    issue("a-002", status="blocked"),
)
case("revcnt_orp_mixed_prefix_bound", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": _S74_ORP_MIXED}),
     ["@bundle", "orphans", "--json"])

_, _S74_ORP_ML1 = _s74_git_repo([("First line subject\n\nSecond paragraph a-1", 1789990000, b"x\n")])
case("revcnt_orp_multiline_body", bundle(root=_S74_ORP_ML1, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "--json"])

_, _S74_ORP_ML2 = _s74_git_repo([("First line\nsecond line a-1", 1789990000, b"x\n")])
case("revcnt_orp_multiline_para", bundle(root=_S74_ORP_ML2, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "--json"])

case("revcnt_orp_zero_open_badgit", bundle(root={".git/HEAD": "broken\n", ".git/config": "bad"}, **{
    "issues.jsonl": jsonl(issue("a-1", status="closed", closed_at=T))
}), ["@bundle", "orphans", "--json"])
case("revcnt_orp_zero_open_pack", bundle(root={
    ".git/HEAD": "ref: refs/heads/main\n",
    ".git/config": "[core]\n\trepositoryformatversion = 0\n\tbare = false\n",
    ".git/refs/heads/main": "0" * 40 + "\n",
    ".git/objects/pack/pack-abc.pack": "PACK\x00\x00\x00\x02\x00\x00\x00\x00",
}, **{"issues.jsonl": jsonl(issue("a-1", status="closed", closed_at=T))}), ["@bundle", "orphans", "--json"])

_, _S74_ORP_FOO_GIT = _s74_git_repo([("fix foo-1", 1789990000, b"x\n")])
case("revcnt_orp_db_other_prefix", _s74_json.dumps({
    **_S74_ORP_FOO_GIT,
    "other/.beads/config.yaml": "issue_prefix: foo\n",
    "other/.beads/issues.jsonl": jsonl(issue("foo-1")),
}), ["@bundle", "orphans", "--db", "other/.beads/beads.db", "--json"])

case("revcnt_orp_template_excl", bundle(root=_S74_ORP_GIT_1, **{
    "issues.jsonl": jsonl(issue("a-1", is_template=True), issue("foo-2"))
}), ["@bundle", "orphans", "--json"])

case("revcnt_orp_toon", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "@BR_OUTPUT_FORMAT=toon", "orphans"])
case("revcnt_orp_quiet", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "-q"])
case("revcnt_orp_robot", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "orphans", "--robot"])
case("revcnt_orp_fix_skip", bundle(root=_S74_ORP_GIT_1, **{"issues.jsonl": ONE}), ["@bundle", "@stdin=n\n", "orphans", "--fix"])
case("revcnt_orp_fix_json_err", ONE, ["orphans", "--fix", "--json"])

# ==============================================================================
# 5. `changelog` (S94.5) — 0, 1, 50, 300 issues + --since, --since-tag, --since-commit, TTY, DB writes
# ==============================================================================
for _tag, _data in (("zero", _S74_EMPTY), ("one", jsonl(issue("a-1", status="closed", closed_at=T))), ("50", _S74_50), ("300", _S74_300)):
    case(f"revcnt_chg_{_tag}_json", _data, ["changelog", "--json"])
    case(f"revcnt_chg_{_tag}_text", _data, ["changelog"])

_S74_CHG_DATES = jsonl(
    issue("a-1", status="closed", issue_type="bug", priority=1, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:19Z", closed_at="2026-09-20T14:13:19Z"),
    issue("a-2", status="closed", issue_type="bug", priority=0, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T14:13:20Z", closed_at="2026-09-20T14:13:20Z"),
    issue("a-3", status="closed", issue_type="feature", priority=2, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-21T14:13:20Z", closed_at="2026-09-21T14:13:20Z"),
    issue("a-4", status="closed", issue_type="éclair", priority=2, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-21T10:00:00Z", closed_at="2026-09-21T10:00:00Z"),
    issue("a-5", status="closed", issue_type="chore", priority=3, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-20T16:13:20+02:00", closed_at="2026-09-20T16:13:20+02:00"),
    issue("a-6", status="closed", issue_type="docs", priority=2, created_at="2025-01-01T00:00:00Z", updated_at="2025-09-21T14:13:20Z", closed_at="2025-09-21T14:13:20Z"),
    issue("a-7", status="closed", issue_type="question", priority=2, is_template=True, created_at="2026-01-01T00:00:00Z", updated_at="2026-09-21T10:00:00Z", closed_at="2026-09-21T10:00:00Z"),
    issue("a-8", status="tombstone", deleted_at="2026-09-21T10:00:00Z"),
    issue("a-9", status="closed", issue_type="epic", priority=1),
)
case("revcnt_chg_all_types_json", _S74_CHG_DATES, ["changelog", "--json"])
case("revcnt_chg_all_types_text", _S74_CHG_DATES, ["changelog"])
case("revcnt_chg_since_exact", _S74_CHG_DATES, ["changelog", "--since", "2026-09-20T14:13:20Z", "--json"])
case("revcnt_chg_since_rel_1d", _S74_CHG_DATES, ["changelog", "--since=-1d", "--json"])
case("revcnt_chg_since_rel_365d", _S74_CHG_DATES, ["changelog", "--since=-365d", "--json"])
case("revcnt_chg_since_future", _S74_CHG_DATES, ["changelog", "--since=+1d", "--json"])
case("revcnt_chg_since_ymd", _S74_CHG_DATES, ["changelog", "--since", "2026-09-20", "--json"])
case("revcnt_chg_since_yesterday", _S74_CHG_DATES, ["changelog", "--since", "yesterday", "--json"])
case("revcnt_chg_since_ws", _S74_CHG_DATES, ["changelog", "--since", " -1d ", "--json"])
case("revcnt_chg_50_toon", _S74_50, ["@BR_OUTPUT_FORMAT=toon", "changelog"])
case("revcnt_chg_50_quiet", _S74_50, ["changelog", "-q"])
case("revcnt_chg_50_tty", _S74_50, ["@tty", "changelog"])
case("revcnt_chg_db_clean", stored("clean", jsonl(issue("a-1", status="closed", closed_at=T))), ["@bundle", "changelog", "--json"])
case("revcnt_chg_db_clean_match", stored("clean", ONE), ["@bundle", "changelog", "--json"])

_S74_CHG_SHAS, _S74_CHG_GIT = _s74_git_repo(
    [("v1 release", 1789913600, b"x\n")],
    tag_name="v1", tag_ts=1789913600,
)
case("revcnt_chg_tag_json", bundle(root=_S74_CHG_GIT, **{"issues.jsonl": _S74_CHG_DATES}), ["@bundle", "changelog", "--since-tag", "v1", "--json"])
case("revcnt_chg_tag_tty", bundle(root=_S74_CHG_GIT, **{"issues.jsonl": _S74_CHG_DATES}), ["@bundle", "@tty", "changelog", "--since-tag", "v1"])
case("revcnt_chg_commit_json", bundle(root=_S74_CHG_GIT, **{"issues.jsonl": _S74_CHG_DATES}), ["@bundle", "changelog", "--since-commit", _S74_CHG_SHAS[0][:7], "--json"])
case("revcnt_chg_commit_tty", bundle(root=_S74_CHG_GIT, **{"issues.jsonl": _S74_CHG_DATES}), ["@bundle", "@tty", "changelog", "--since-commit", _S74_CHG_SHAS[0][:7]])

# ==============================================================================
# 6. `lint` (S94.6) — 0, 1, 50, 300 issues + filters, explicit IDs, markdown edge cases, TTY
# ==============================================================================
for _tag, _data in (("zero", _S74_EMPTY), ("one", ONE), ("50", _S74_50), ("300", _S74_300)):
    case(f"revcnt_lint_{_tag}_json", _data, ["lint", "--json"])
    case(f"revcnt_lint_{_tag}_text", _data, ["lint"])

case("revcnt_lint_50_status_all", _S74_50, ["lint", "--status", "all", "--json"])
case("revcnt_lint_50_status_empty", _S74_50, ["lint", "--status", "", "--json"])
case("revcnt_lint_50_status_closed", _S74_50, ["lint", "--status", "closed", "--json"])
case("revcnt_lint_50_status_deferred", _S74_50, ["lint", "--status", "deferred", "--json"])
case("revcnt_lint_50_status_tomb", _S74_50, ["lint", "--status", "tombstone", "--json"])
case("revcnt_lint_50_type_bug", _S74_50, ["lint", "--type", "bug", "--json"])
case("revcnt_lint_50_type_chore", _S74_50, ["lint", "--type", "chore", "--json"])
case("revcnt_lint_bad_type_err", ONE, ["lint", "--type", "custom", "--json"])
case("revcnt_lint_explicit_order", _S74_50, ["lint", "a-003", "a-001", "a-001", "--json"])
case("revcnt_lint_explicit_partial", ONE, ["lint", "1", "--json"])
case("revcnt_lint_explicit_tomb_tmpl", jsonl(
    issue("a-1", status="tombstone", deleted_at=T),
    issue("a-2", is_template=True),
), ["lint", "a-1", "a-2", "--json"])
case("revcnt_lint_explicit_ignores_type", ONE, ["lint", "a-1", "--type", "bug", "--json"])

_S74_LINT_MD = jsonl(
    issue("m-1", issue_type="bug", description="   ## Steps to Reproduce: ###\n1. click\n##\tAcceptance Criteria\n- ok\n"),
    issue("m-2", issue_type="bug", description="    ## Steps to Reproduce\nindented\n```\n## Acceptance Criteria\nfenced\n```\n"),
    issue("m-3", issue_type="bug", description="## Steps to Reproduce\n### Sub\nbody\n## Acceptance Criteria\n## Next\nempty\n"),
    issue("m-4", issue_type="bug", description="## Steps to Reproduce\n````\n```\nstill code\n````\n", acceptance_criteria="   "),
    issue("m-5", issue_type="epic", description="## Success Criteria###\nno space before hash\n"),
    issue("m-6", issue_type="epic", description="## Success Criteria ###\nwith space\n"),
)
case("revcnt_lint_md_edges_json", _S74_LINT_MD, ["lint", "--json"])
case("revcnt_lint_md_edges_text", _S74_LINT_MD, ["lint"])
case("revcnt_lint_50_toon", _S74_50, ["@BR_OUTPUT_FORMAT=toon", "lint"])
case("revcnt_lint_50_quiet", _S74_50, ["lint", "-q"])
case("revcnt_lint_50_tty", _S74_50, ["@tty", "lint"])
case("revcnt_lint_tty_empty_status", jsonl(issue("a-1"), issue("a-2", status="deferred"), issue("a-3", status="in_progress")),
     ["@tty", "lint", "--status", ""])
case("revcnt_lint_tty_desc_only", jsonl(issue("a-1", issue_type="epic")), ["@tty", "lint"])
case("revcnt_lint_tty_clean", jsonl(issue("a-1", acceptance_criteria="- ok")), ["@tty", "lint"])

# ==============================================================================
# 7. `history` (S94.7) — list, diff, restore, prune (with DB for dbafter revcnt_)
# ==============================================================================
def _s74_meta(path="issues.jsonl", protected=False):
    return _s74_json.dumps({"target": {"kind": "relative", "path": path}, "protected": protected, "raw_sha256": None})


_S74_HIST_MANY = {
    "issues.jsonl": ONE,
    ".br_history/issues.20250921_141320.jsonl": ONE,
    ".br_history/issues.20250921_141320.jsonl.meta.json": _s74_meta(),
    ".br_history/issues.20260920_141319.jsonl": "x" * 1023,
    ".br_history/issues.20260920_141319.jsonl.meta.json": _s74_meta(),
    ".br_history/issues.20260920_141320.jsonl": "x" * 1024,
    ".br_history/issues.20260920_141320.jsonl.meta.json": _s74_meta(),
    ".br_history/issues.20260921_141319.jsonl": "x" * 1076,
    ".br_history/issues.20260921_141319.jsonl.meta.json": _s74_meta(protected=True),
    ".br_history/issues.20260921_141320.jsonl": ONE,
    ".br_history/issues.20260921_141320.jsonl.meta.json": _s74_meta(),
    ".br_history/issues.20260921_141321.jsonl": ONE + "\n",
    ".br_history/issues.20260921_141321.jsonl.meta.json": _s74_meta(),
    ".br_history/other.20260921_141318.jsonl": "y" * 200,
    ".br_history/other.20260921_141318.jsonl.meta.json": _s74_meta("other.jsonl"),
    ".br_history/issues.20260921_141317.jsonl": "no meta\n",
}
_S74_HIST_DB_BUNDLE = _s74_with_sql([], text=ONE, **{k: v for k, v in _S74_HIST_MANY.items() if k != "issues.jsonl"})
_S74_HIST_50 = {"issues.jsonl": ONE}
for _hi in range(1, 51):
    _hn = f"issues.202608{_hi // 3 + 1:02d}_{_hi % 24:02d}{_hi % 60:02d}00.jsonl"
    _S74_HIST_50[f".br_history/{_hn}"] = ONE
    _S74_HIST_50[f".br_history/{_hn}.meta.json"] = _s74_meta()

case("revcnt_hist_list_zero", bundle(**{"issues.jsonl": ONE}), ["@bundle", "history", "list", "--json"])
case("revcnt_hist_default_list", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "--json"])
case("revcnt_hist_list_many_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "list", "--json"])
case("revcnt_hist_list_many_text", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "list"])
case("revcnt_hist_list_50_json", bundle(**_S74_HIST_50), ["@bundle", "history", "list", "--json"])
case("revcnt_hist_list_toon", _S74_HIST_DB_BUNDLE, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "history", "list"])
case("revcnt_hist_list_tty", _S74_HIST_DB_BUNDLE, ["@bundle", "@tty", "history", "list"])
case("revcnt_hist_diff_same", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "diff", "issues.20260921_141320.jsonl", "--json"])
case("revcnt_hist_diff_diff_text", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "diff", "issues.20260921_141321.jsonl"])
case("revcnt_hist_diff_diff_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "diff", "issues.20260921_141321.jsonl", "--json"])
case("revcnt_hist_restore_db_force_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "restore", "issues.20260921_141320.jsonl", "--force", "--json"])
case("revcnt_hist_restore_db_force_text", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "restore", "issues.20260921_141320.jsonl", "--force"])
case("revcnt_hist_restore_noforce_err", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "restore", "issues.20260921_141320.jsonl", "--json"])
case("revcnt_hist_prune_db_keep2_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--keep", "2", "--json"])
case("revcnt_hist_prune_db_keep0_text", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--keep", "0"])
case("revcnt_hist_prune_db_older0_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--older-than", "0", "--json"])
case("revcnt_hist_prune_db_older1_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--older-than", "1", "--json"])
case("revcnt_hist_prune_db_older365_json", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--older-than", "365", "--json"])
case("revcnt_hist_prune_db_maxbytes0", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--max-bytes", "0", "--json"])
case("revcnt_hist_prune_db_maxbytes_mid", _S74_HIST_DB_BUNDLE, ["@bundle", "history", "prune", "--max-bytes", "1500", "--json"])
case("revcnt_hist_prune_50_keep10", bundle(**_S74_HIST_50), ["@bundle", "history", "prune", "--keep", "10", "--json"])

# ==============================================================================
# 8. `audit` (S94.8) — log, summary, record, coordination, label (with DB for dbafter revcnt_)
# ==============================================================================
_S74_EV_SQL_SMALL = [
    # Strictly distinct actor totals at EVERY window:
    # d0: bob=3, carol=1; d1: bob=3, alice=2, carol=1;
    # d30: alice=4, bob=3, carol=1; d365: alice=5, bob=3, carol=1.
    "INSERT INTO events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at, agent_name, harness, model) "
    "VALUES (1, 'a-1', 'created', 'alice', NULL, 'open', NULL, '2025-09-21 14:13:20', 'ag1', 'h1', 'm1')",
    "INSERT INTO events (id, issue_id, event_type, actor, old_value, new_value, comment, created_at) "
    "VALUES (2, 'a-1', 'status_changed', 'alice', 'open', 'in_progress', 'started', '2026-09-10T10:00:00Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, comment, created_at) "
    "VALUES (3, 'a-1', 'commented', 'alice', 'day-before-minus-1s', '2026-09-20T14:13:19Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, comment, created_at) "
    "VALUES (4, 'a-1', 'commented', 'alice', 'day-before-exact', '2026-09-20T14:13:20Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, comment, created_at) "
    "VALUES (5, 'a-1', 'updated', 'alice', 'day-before-plus-1s', '2026-09-20T14:13:21Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, created_at) "
    "VALUES (6, 'a-1', 'closed', 'bob', '2026-09-21T14:13:20Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, created_at) "
    "VALUES (7, 'a-1', 'reopened', 'bob', '2026-09-21T14:13:21Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, created_at) "
    "VALUES (8, 'a-1', 'updated', 'bob', '2026-09-21T14:13:22Z')",
    "INSERT INTO events (id, issue_id, event_type, actor, created_at) "
    "VALUES (9, 'a-1', 'label_added', 'carol_long_actor_name', '2026-09-21T14:13:20.500Z')",
]
_S74_EV_DB_SMALL = _s74_with_sql(_S74_EV_SQL_SMALL, text=ONE)

# 50 and 300 events with strictly distinct actor totals (15, 12, 10, 8, 5 = 50; 100, 80, 60, 40, 20 = 300)
def _s74_ev_bulk(counts):
    ev_types = ["created", "updated", "closed", "commented", "reopened", "label_added"]
    sqls = []
    eid = 1
    for actor, cnt in counts:
        for k in range(cnt):
            et = ev_types[k % len(ev_types)]
            day = 1 + (k % 20)
            sqls.append(
                f"INSERT INTO events (id, issue_id, event_type, actor, created_at) "
                f"VALUES ({eid}, 'a-1', '{et}', '{actor}', '2026-09-{day:02d}T10:00:{k % 60:02d}Z')"
            )
            eid += 1
    return _s74_with_sql(sqls, text=ONE)


_S74_EV_DB_50 = _s74_ev_bulk([("alice", 15), ("bob", 12), ("carol", 10), ("dave", 8), ("eve", 5)])
_S74_EV_DB_300 = _s74_ev_bulk([("alice", 100), ("bob", 80), ("carol", 60), ("dave", 40), ("eve", 20)])

case("revcnt_audit_log_zero", stored("clean", ONE), ["@bundle", "audit", "log", "a-1", "--json"])
case("revcnt_audit_log_small_json", _S74_EV_DB_SMALL, ["@bundle", "audit", "log", "a-1", "--json"])
case("revcnt_audit_log_small_text", _S74_EV_DB_SMALL, ["@bundle", "audit", "log", "a-1"])
case("revcnt_audit_log_partial_id", _S74_EV_DB_SMALL, ["@bundle", "audit", "log", "1", "--json"])
case("revcnt_audit_log_upper_id", _S74_EV_DB_SMALL, ["@bundle", "audit", "log", "A-1", "--json"])
case("revcnt_audit_log_50_json", _S74_EV_DB_50, ["@bundle", "audit", "log", "a-1", "--json"])
case("revcnt_audit_log_toon", _S74_EV_DB_SMALL, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "audit", "log", "a-1"])
case("revcnt_audit_log_tty", _S74_EV_DB_SMALL, ["@bundle", "@tty", "audit", "log", "a-1"])
case("revcnt_audit_log_partial_tty", _S74_EV_DB_SMALL, ["@bundle", "@tty", "audit", "log", "1"])
case("revcnt_audit_log_prefix_prio", jsonl(issue("zz-1"), issue("a-1")), ["audit", "log", "1", "--json"])
case("revcnt_audit_log_ambig_err", jsonl(issue("a-1"), issue("a-10")), ["audit", "log", "1", "--json"])
case("revcnt_audit_log_ws", ONE, ["audit", "log", " a-1 ", "--json"])
case("revcnt_audit_log_nodb", ONE, ["audit", "log", "1", "--no-db", "--json"])
case("revcnt_audit_log_missing_err", _S74_EV_DB_SMALL, ["@bundle", "audit", "log", "a-9", "--json"])

case("revcnt_audit_sum_zero", stored("clean", ONE), ["@bundle", "audit", "summary", "--json"])
case("revcnt_audit_sum_d0_json", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "0", "--json"])
case("revcnt_audit_sum_d1_json", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "1", "--json"])
case("revcnt_audit_sum_d30_text", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "30"])
case("revcnt_audit_sum_d365_json", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "365", "--json"])
case("revcnt_audit_sum_50_json", _S74_EV_DB_50, ["@bundle", "audit", "summary", "--days", "30", "--json"])
case("revcnt_audit_sum_50_text", _S74_EV_DB_50, ["@bundle", "audit", "summary", "--days", "30"])
case("revcnt_audit_sum_300_json", _S74_EV_DB_300, ["@bundle", "audit", "summary", "--days", "30", "--json"])
case("revcnt_audit_sum_toon", _S74_EV_DB_50, ["@bundle", "@BR_OUTPUT_FORMAT=toon", "audit", "summary", "--days", "30"])
case("revcnt_audit_sum_tty", _S74_EV_DB_50, ["@bundle", "@tty", "audit", "summary", "--days", "30"])
case("revcnt_audit_sum_long_tty", _S74_EV_DB_SMALL, ["@bundle", "@tty", "audit", "summary", "--days", "30"])
case("revcnt_audit_sum_days_max_ok", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "96486009", "--json"])
case("revcnt_audit_sum_days_ovf_err", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "96486010", "--json"])
case("revcnt_audit_sum_huge_days_err", _S74_EV_DB_SMALL, ["@bundle", "audit", "summary", "--days", "100000000", "--json"])

case("revcnt_audit_rec_db_json", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r1","kind":"tool_call","exit_code":0,"extra":{"z":1,"a":2}}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_rec_db_neg_exit", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r2","kind":"tool_call","exit_code":-1,"tool_name":"sh","error":"boom"}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_rec_db_text", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r3","kind":"llm_call","model":"m1","prompt":"hi","response":"ok"}',
    "audit", "record", "--stdin",
])
case("revcnt_audit_rec_bad_exit_err", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r4","kind":"tool_call","exit_code":2147483648}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_rec_neg0_err", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r5","kind":"tool_call","exit_code":-0}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_rec_min_i32", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r6","kind":"tool_call","exit_code":-2147483648}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_rec_below_i32_err", stored("clean", ONE), [
    "@bundle",
    '@stdin={"id":"int-r7","kind":"tool_call","exit_code":-2147483649}',
    "audit", "record", "--stdin", "--json",
])
case("revcnt_audit_coord_zero_json", stored("clean", ONE), [
    "@bundle",
    '@stdin={"claims":[]}',
    "audit", "coordination", "--stdin", "--json",
])
case("revcnt_audit_coord_bad_claim_err", stored("clean", ONE), [
    "@bundle",
    '@stdin={"claims":[{"issue_id":"a-1"}]}',
    "audit", "coordination", "--stdin", "--json",
])
case("revcnt_audit_label_blank_err", stored("clean", ONE), [
    "@bundle", "audit", "label", "int-e1", "--label", "   ", "--json",
])
case("revcnt_audit_label_missing_err", stored("clean", ONE), [
    "@bundle", "audit", "label", "int-nope", "--label", "good", "--json",
])
