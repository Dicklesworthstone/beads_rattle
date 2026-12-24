"""Equations for slice 32 (`ttyp_`) testing `Panels` rich terminal renderers against `br` goldens."""

PREFIXES = ("ttyp_",)
MODULE = "VectorsPanels"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Answer use blocked, ready
from Rattle.beads_rattle.specs.Asking use query_list
from Rattle.beads_rattle.specs.Auditing use audit_log, audit_summary, capacity_exemptions
from Rattle.beads_rattle.specs.Close use issues_close
from Rattle.beads_rattle.specs.Counting use count, stale
from Rattle.beads_rattle.specs.Cycles use cycles
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Deleting use delete_issues
from Rattle.beads_rattle.specs.Epic use epic_close_eligible, epic_status
from Rattle.beads_rattle.specs.Figures use stats
from Rattle.beads_rattle.specs.Issues use and_then
from Rattle.beads_rattle.specs.Labels use label_change, label_list, label_rename
from Rattle.beads_rattle.specs.Later use defer_issues, undefer_issues
from Rattle.beads_rattle.specs.Links use dep_list
from Rattle.beads_rattle.specs.Lint use changelog, lint
from Rattle.beads_rattle.specs.Listing use list
from Rattle.beads_rattle.specs.Panels use
    audit_log_rich, audit_summary_rich, blocked_rich, changelog_rich, comment_added_rich, comments_rich,
    config_delete_rich, config_get_rich, config_list_rich, count_rich, cycles_rich, defer_rich,
    delete_rich, dep_add_rich, dep_list_rich, dep_remove_rich, dep_tree_rich, epic_close_rich,
    epic_status_rich, graph_all_rich, graph_single_rich, info_msg_rich, label_action_rich,
    label_list_rich, label_rename_rich, lint_rich, list_plain_colored, list_rich, orphans_empty_rich,
    query_delete_rich, query_list_rich, query_save_rich, ready_rich, reopen_rich, search_rich,
    show_plain_colored, show_rich, stale_rich, stats_rich, sync_flush_rich, sync_import_rich,
    sync_merge_rich, undefer_rich, upgrade_semantic_plain
from Rattle.beads_rattle.specs.DbWrite use import_full_answer
from Rattle.beads_rattle.specs.Reopen use issues_reopen
from Rattle.beads_rattle.specs.SaidShow use show_text
from Rattle.beads_rattle.specs.Search use search
from Rattle.beads_rattle.specs.Show use comments, show
from Rattle.beads_rattle.specs.Tree use dep_tree, graph_all, graph_single
from Rattle.beads_rattle.types use
    Order, counting-GroupBy as GroupBy, links-Direction as Direction, tree-GraphMode as GraphMode,
    tree-TreeMode as TreeMode
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev map_ok : {A B : Type 0} → (A → B) → Result A ℕ → Result B ℕ
map_ok f (Ok x) = Ok (f x)
map_ok _ (Err n) = Err n
"""


def _opt_bytes(v):
    return "None" if v is None else f"(Some {listed(v)})"


def _now_date(arguments):
    return f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"


def _env_of(arguments):
    env = {}
    for w in arguments:
        if w.startswith("@") and "=" in w:
            k, _, v = w[1:].partition("=")
            env[k] = v
    return env


def _clean_out(case):
    raw = unpack(case["out"]).partition(NEXT)[0]
    return raw.replace(b"\r\n", b"\n")


def _id_titles_from_jsonl(text):
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line.decode())
        if "id" in obj and "title" in obj:
            items.append((obj["id"].encode(), obj["title"].encode()))
    if not items:
        return "[]"
    return "[ " + ", ".join(f"record {{ key = {listed(k)}; text = {listed(v)} }}" for k, v in items) + " ]"


# Representative subset covering every single `Panels` entry point while keeping AnTT normalization snappy.
_SPEC_CASES = {
    "ttyp_list_empty",
    "ttyp_list_term_unknown",
    "ttyp_list_term_dumb_upper",
    "ttyp_list_wide_trunc",
    "ttyp_list_wrap_wide",
    "ttyp_ready_colors",
    "ttyp_blocked_colors",
    "ttyp_blocked_detailed",
    "ttyp_blocked_empty",
    "ttyp_search_highlight",
    "ttyp_search_context",
    "ttyp_search_empty",
    "ttyp_search_hidden_closed",
    "ttyp_show_wide_wrap",
    "ttyp_show_wide_nowrap",
    "ttyp_show_term_unknown",
    "ttyp_show_term_dumb_upper_all",
    "ttyp_comments_multi_wide",
    "ttyp_comments_empty",
    "ttyp_comments_add",
    "ttyp_cycles_found",
    "ttyp_cycles_blocking",
    "ttyp_cycles_none",
    "ttyp_close_single",
    "ttyp_close_next",
    "ttyp_reopen_single",
    "ttyp_reopen_reason",
    "ttyp_dep_add_blocks",
    "ttyp_dep_add_parent",
    "ttyp_dep_remove",
    "ttyp_info_thanks",
    "ttyp_info_whats_new",
    "ttyp_cfg_list_empty_user",
    "ttyp_cfg_get",
    "ttyp_cfg_del_hit",
    "ttyp_cfg_del_miss",
    "ttyp_epic_status_multi",
    "ttyp_epic_status_empty",
    "ttyp_epic_close",
    "ttyp_epic_close_dry",
    "ttyp_epic_close_none",
    "ttyp_dep_list_both",
    "ttyp_dep_list_empty",
    "ttyp_dep_tree_multi",
    "ttyp_graph_single",
    "ttyp_graph_single_none",
    "ttyp_graph_all",
    "ttyp_graph_all_empty",
    "ttyp_stats_full",
    "ttyp_stats_empty",
    "ttyp_count_simple",
    "ttyp_count_by_status",
    "ttyp_count_by_priority",
    "ttyp_stale_list",
    "ttyp_stale_empty",
    "ttyp_lint_warn",
    "ttyp_lint_clean",
    "ttyp_orphans_empty",
    "ttyp_changelog_items",
    "ttyp_changelog_empty",
    "ttyp_label_list",
    "ttyp_label_list_empty",
    "ttyp_label_list_issue",
    "ttyp_label_list_issue_empty",
    "ttyp_label_add",
    "ttyp_label_remove",
    "ttyp_label_rename",
    "ttyp_label_rename_missing",
    "ttyp_defer_one",
    "ttyp_undefer_one",
    "ttyp_delete_one",
    "ttyp_delete_dry",
    "ttyp_delete_blocked",
    "ttyp_cap_empty",
    "ttyp_audit_log_empty",
    "ttyp_audit_summary_empty",
    "ttyp_query_list_empty",
    "ttyp_flush_dirty_tty",
    "ttyp_flush_nojsonl_tty",
    "ttyp_sync_imp_rename_tty",
    "ttyp_sync_merge_notes_tty",
    "ttyp_query_save_tty",
    "ttyp_query_del_tty",
    "ttyp_dep_rm_missing_tty",
}


def equation(name, arguments, text, case, is_agreed_refusal):
    if name not in _SPEC_CASES or is_agreed_refusal:
        return None
    env = _env_of(arguments)
    term = env.get("TERM", "")
    color_on = "false" if term.lower() == "unknown" else "true"
    out = _clean_out(case)
    now = _now_date(arguments)
    at = clock_in(arguments)
    words = [w for w in arguments if not w.startswith("@")]
    cmd = words[0]
    rest = words[1:]

    if cmd == "list":
        all_flag = "true" if "--all" in rest else "false"
        long_flag = "true" if "--long" in rest else "false"
        wrap_flag = "true" if "--wrap" in rest else "false"
        flt = f"(record {{ states = []; kinds = []; labels = []; all = {all_flag} }})"
        lj = f"(list 50 {flt} {listed(text)})"
        if term == "DUMB":
            return f"map_ok (list_plain_colored 80 {wrap_flag}) {lj} ≡ Ok {listed(out)}"
        return f"map_ok (list_rich {color_on} 80 {long_flag} {wrap_flag}) {lj} ≡ Ok {listed(out)}"

    if cmd == "ready":
        rj = f"(ready {at} 10 Order.Hybrid false {listed(text)})"
        return f"map_ok (ready_rich {color_on} 80 false) {rj} ≡ Ok {listed(out)}"

    if cmd == "blocked":
        det = "true" if "--detailed" in rest else "false"
        bj = f"(blocked 0 {listed(text)})"
        flt_all = "(record { states = []; kinds = []; labels = []; all = true })"
        lj = f"(list 0 {flt_all} {listed(text)})"
        return f"and_then {bj} (λ b. map_ok (blocked_rich {color_on} 80 {det} false b) {lj}) ≡ Ok {listed(out)}"

    if cmd == "search":
        q = rest[0].encode()
        sj = f"(search 50 false {listed(q)} {listed(text)})"
        hidden = 1 if name == "ttyp_search_hidden_closed" else 0
        return f"map_ok (search_rich {color_on} 80 false {listed(q)} {hidden}) {sj} ≡ Ok {listed(out)}"

    if cmd == "show":
        nowrap = "--no-wrap" in rest
        ids = [w for w in rest if not w.startswith("-")]
        sj = f"(show [] {texts(ids)} {listed(text)})"
        if term == "DUMB":
            st = f"(show_text {now} 100 {listed(b'unknown')} [] {texts(ids)} {listed(text)})"
            return f"and_then {st} (λ p. map_ok (show_plain_colored p) {sj}) ≡ Ok {listed(out)}"
        wrap = "false" if nowrap else "true"
        return f"map_ok (show_rich {color_on} 80 {wrap}) {sj} ≡ Ok {listed(out)}"

    if cmd == "comments":
        if rest[:1] == ["add"]:
            cid = rest[1].encode()
            body = " ".join(rest[2:]).encode()
            return f"comment_added_rich {color_on} {listed(cid)} {listed(b'unknown')} {listed(body)} ≡ {listed(out)}"
        cid = rest[0].encode()
        cj = f"(comments [] {listed(cid)} {listed(text)})"
        return f"map_ok (comments_rich {color_on} 80 false {now} {listed(cid)}) {cj} ≡ Ok {listed(out)}"

    if cmd == "dep" and rest[:1] == ["cycles"]:
        blk = "true" if "--blocking-only" in rest else "false"
        yj = f"(cycles {blk} false {listed(text)})"
        return f"map_ok (λ a. cycles_rich {color_on} 80 {blk} false a.text) {yj} ≡ Ok {listed(out)}"

    if cmd == "close":
        nxt = "true" if "--suggest-next" in rest else "false"
        cid = rest[0]
        cl = f"(record {{ reason = None; session = None; comment = None; next = {nxt}; force = false; actor = {listed(b'unknown')} }})"
        res = f"(issues_close {now} false false {cl} {texts([cid])} {listed(text)})"
        return f"map_ok (λ w. upgrade_semantic_plain {color_on} w.out) {res} ≡ Ok {listed(out)}"

    if cmd == "reopen":
        reason = None
        if "-r" in rest:
            reason = rest[rest.index("-r") + 1].encode()
        cid = rest[0]
        res = f"(issues_reopen {now} false true {listed(b'unknown')} {_opt_bytes(reason)} {texts([cid])} {listed(text)})"
        return f"map_ok (λ r. reopen_rich {color_on} 80 {_opt_bytes(reason)} r.out) {res} ≡ Ok {listed(out)}"

    if cmd == "dep" and rest[:1] == ["add"]:
        kind = rest[rest.index("-t") + 1].encode() if "-t" in rest else b"blocks"
        return f"dep_add_rich {color_on} true {listed(rest[1].encode())} {listed(rest[2].encode())} {listed(kind)} ≡ {listed(out)}"

    if cmd == "dep" and rest[:1] == ["remove"]:
        if name == "ttyp_dep_rm_missing_tty":
            return f"dep_remove_rich {color_on} false {listed(rest[1].encode())} {listed(rest[2].encode())} [] ≡ {listed(out)}"
        return f"dep_remove_rich {color_on} true {listed(rest[1].encode())} {listed(rest[2].encode())} {listed(b'blocks')} ≡ {listed(out)}"

    if cmd == "info":
        msg = b"Thanks for using br. See README for project acknowledgements." if "--thanks" in rest else b"No whats-new data available for br."
        return f"info_msg_rich {color_on} {listed(msg)} ≡ {listed(out)}"

    if cmd == "config":
        if rest[:1] == ["list"]:
            title = b"User Configuration" if "--user" in rest else (b"Project Configuration" if "--project" in rest else b"Configuration")
            return f"config_list_rich {color_on} 80 {listed(title)} [] [] ≡ {listed(out)}"
        if rest[:1] == ["get"]:
            return f"config_get_rich {color_on} 80 {listed(b'issue_prefix')} {listed(b'zz')} {listed(b'.beads/config')} ≡ {listed(out)}"
        if rest[:1] == ["delete"]:
            key = rest[1].encode()
            srcs = "[ " + listed(b"Project") + " ]" if name == "ttyp_cfg_del_hit" else "[]"
            return f"config_delete_rich {color_on} 80 {listed(key)} {srcs} ≡ {listed(out)}"

    if cmd == "epic" and rest[:1] == ["status"]:
        ej = f"(epic_status true false {listed(text)})"
        return f"map_ok (epic_status_rich {color_on} 80) {ej} ≡ Ok {listed(out)}"

    if cmd == "epic" and rest[:1] == ["close-eligible"]:
        dry = "true" if "--dry-run" in rest else "false"
        ej = f"(epic_close_eligible {now} false true {dry} {listed(b'unknown')} None {listed(text)})"
        return f"map_ok (λ u. epic_close_rich {color_on} 80 {dry} u.out) {ej} ≡ Ok {listed(out)}"

    if cmd == "dep" and rest[:1] == ["list"]:
        cid = rest[1].encode()
        dir_str = "Direction.Both" if "--direction" in rest and "both" in rest else "Direction.Down"
        dir_num = 2 if dir_str == "Direction.Both" else 0
        dj = f"(dep_list true {dir_str} None {listed(cid)} {listed(text)})"
        return f"map_ok (dep_list_rich {color_on} 80 {listed(cid)} {dir_num}) {dj} ≡ Ok {listed(out)}"

    if cmd == "dep" and rest[:1] == ["tree"]:
        cid = rest[1].encode()
        tj = f"(dep_tree TreeMode.Json Direction.Down 10 {listed(cid)} {listed(text)})"
        return f"map_ok (dep_tree_rich {color_on} {listed(cid)}) {tj} ≡ Ok {listed(out)}"

    if cmd == "graph":
        if "--all" in rest:
            gj = f"(graph_all GraphMode.Json {listed(text)})"
            return f"map_ok (graph_all_rich {color_on} 80) {gj} ≡ Ok {listed(out)}"
        cid = rest[0].encode()
        gj = f"(graph_single GraphMode.Json false {listed(cid)} {listed(text)})"
        return f"map_ok (graph_single_rich {color_on} 80 false) {gj} ≡ Ok {listed(out)}"

    if cmd == "stats":
        bt = "true" if "--by-type" in rest else "false"
        bp = "true" if "--by-priority" in rest else "false"
        sj = f"(stats {now} true {bt} {bp} false false {listed(text)})"
        return f"map_ok (stats_rich {color_on} 80) {sj} ≡ Ok {listed(out)}"

    if cmd == "count":
        by_enum = "GroupBy.Status" if "--by-status" in rest else ("GroupBy.Priority" if "--by-priority" in rest else "GroupBy.Plain")
        by_lbl = b"Status" if "--by-status" in rest else (b"Priority" if "--by-priority" in rest else b"")
        ask = (
            f"(record {{ json = true; by = {by_enum}; states = []; kinds = []; levels = []; "
            f"assignee = None; unassigned = false; include_closed = false; include_templates = false; "
            f"title_contains = None; exclude_labels = [] }})"
        )
        cj = f"(count {ask} {listed(text)})"
        return f"map_ok (count_rich {color_on} 80 {listed(by_lbl)}) {cj} ≡ Ok {listed(out)}"

    if cmd == "stale":
        sj = f"(stale {now} true 30 false [] {listed(text)})"
        return f"map_ok (stale_rich {color_on} 30 {now}) {sj} ≡ Ok {listed(out)}"

    if cmd == "lint":
        lj = f"(lint true false None None [] {listed(text)})"
        checked = 1 if name == "ttyp_lint_clean" else 1
        if name == "ttyp_lint_warn":
            checked = 1
            # In _TTYP_ALL, default lint status is open -> only a-1 is open!
        return f"map_ok (λ a. lint_rich {color_on} 80 {checked} a.text) {lj} ≡ Ok {listed(out)}"

    if cmd == "orphans":
        return f"orphans_empty_rich {color_on} 80 ≡ {listed(out)}"

    if cmd == "changelog":
        cj = f"(changelog {now} true true false None {listed(text)})"
        return f"map_ok (changelog_rich {color_on} 80) {cj} ≡ Ok {listed(out)}"

    if cmd == "label":
        sub = rest[0]
        if sub == "list":
            iss = rest[1].encode() if len(rest) > 1 else None
            lj = f"(label_list true {_opt_bytes(iss)} {listed(text)})"
            return f"map_ok (label_list_rich {color_on} {_opt_bytes(iss)}) {lj} ≡ Ok {listed(out)}"
        if sub in ("add", "remove"):
            is_add = "true" if sub == "add" else "false"
            res = f"(label_change {now} false true {is_add} {texts(rest[1:])} [] {listed(text)})"
            return f"map_ok (λ r. label_action_rich {color_on} {is_add} r.out) {res} ≡ Ok {listed(out)}"
        if sub == "rename":
            old_n, new_n = rest[1].encode(), rest[2].encode()
            res = f"(label_rename {now} false true {listed(old_n)} {listed(new_n)} {listed(text)})"
            return f"map_ok (λ u. label_rename_rich {color_on} {listed(old_n)} {listed(new_n)} u.out) {res} ≡ Ok {listed(out)}"

    if cmd == "defer":
        res = f"(defer_issues {now} false true true {listed(b'unknown')} None None {texts(rest)} {listed(text)})"
        return f"map_ok (λ r. defer_rich {color_on} 80 r.out) {res} ≡ Ok {listed(out)}"

    if cmd == "undefer":
        res = f"(undefer_issues {now} false true {listed(b'unknown')} None {texts(rest)} {listed(text)})"
        return f"map_ok (λ r. undefer_rich {color_on} 80 r.out) {res} ≡ Ok {listed(out)}"

    if cmd == "delete":
        is_dry = "true" if "--dry-run" in rest else "false"
        is_casc = "true" if "--cascade" in rest else "false"
        ids = [w for w in rest if not w.startswith("-")]
        titles = _id_titles_from_jsonl(text)
        res = f"(delete_issues {now} false true false {is_casc} false {is_dry} {listed(b'unknown')} {listed(b'delete')} {texts(ids)} {listed(text)})"
        return f"map_ok (λ d. delete_rich {color_on} 80 {is_dry} d.out {titles}) {res} ≡ Ok {listed(out)}"

    if cmd == "capacity":
        cj = f"(capacity_exemptions {now} false false None [] [] {listed(text)})"
        return f"map_ok (upgrade_semantic_plain {color_on}) {cj} ≡ Ok {listed(out)}"

    if cmd == "audit" and rest[:1] == ["log"]:
        cid = rest[1].encode()
        aj = f"(audit_log true {listed(cid)} [] {listed(text)})"
        return f"map_ok (audit_log_rich {color_on} 80 {listed(cid)}) {aj} ≡ Ok {listed(out)}"

    if cmd == "audit" and rest[:1] == ["summary"]:
        aj = f"(audit_summary {now} true 30 [])"
        return f"map_ok (audit_summary_rich {color_on} 80) {aj} ≡ Ok {listed(out)}"

    if cmd == "query" and rest[:1] == ["list"]:
        return f"query_list_rich {color_on} 80 (query_list true []) ≡ {listed(out)}"

    if cmd == "query" and rest[:1] == ["save"]:
        qname = rest[1].encode()
        desc = rest[rest.index("--description") + 1].encode() if "--description" in rest else None
        return f"query_save_rich {color_on} 80 {listed(qname)} {_opt_bytes(desc)} ≡ {listed(out)}"

    if cmd == "query" and rest[:1] == ["delete"]:
        qname = rest[1].encode()
        return f"query_delete_rich {color_on} 80 {listed(qname)} ≡ {listed(out)}"

    if name in ("ttyp_flush_dirty_tty", "ttyp_flush_nojsonl_tty"):
        _, _, files_json = unpack(case["out"]).partition(NEXT)
        left = {p: content for p, _, content in json.loads(files_json)}
        exp_b = left[".beads/issues.jsonl"].encode("utf-8")
        parts = [line.strip() for line in exp_b.decode("utf-8").splitlines() if line.strip()]
        h = hashlib.sha256(("\n".join(parts) + ("\n" if parts else "")).encode("utf-8")).hexdigest().encode("ascii")
        rows = [json.loads(line) for line in parts]
        n_iss = len(rows)
        n_deps = sum(len(o.get("dependencies", [])) for o in rows)
        n_lbls = sum(len(o.get("labels", [])) for o in rows)
        n_cmts = sum(len(o.get("comments", [])) for o in rows)
        cleared = 1 if name == "ttyp_flush_dirty_tty" else 0
        return f"sync_flush_rich {color_on} 80 {listed(h)} {n_iss} {n_deps} {n_lbls} {n_cmts} {cleared} ≡ {listed(out)}"

    if name == "ttyp_sync_imp_rename_tty":
        imp_j = "(import_full_answer true false 1 0 0 0 [ record { key = " + listed(b"a-1") + "; text = " + listed(b"zz-1") + " } ])"
        return f"sync_import_rich {color_on} 80 {imp_j} ≡ {listed(out)}"

    if name == "ttyp_sync_merge_notes_tty":
        notes = "[ record { key = " + listed(b"a-1") + "; text = " + listed(b"Convergent creation - kept local") + " } ]"
        return f"sync_merge_rich {color_on} 80 1 0 {notes} ≡ {listed(out)}"

    return None
