# S56: Remaining damaged-database cases (slice 36-damaged-rest, answering all 40 remaining DISC-026 cases)

_DR_SETTLED = {k: v for k, v in DATABASES["settled"].items() if k != "issues.jsonl"}
_DR_SETTLED_OWN = DATABASES["settled"].get("issues.jsonl", ONE)
_DR_RICH = {k: v for k, v in DATABASES["rich"].items() if k != "issues.jsonl"}
_DR_RICH_OWN = DATABASES["rich"].get("issues.jsonl", ONE)
_DR_WIDE = {k: v for k, v in DATABASES["wide"].items() if k != "issues.jsonl"}
_DR_WIDE_OWN = DATABASES["wide"].get("issues.jsonl", ONE)

_DR_SMAIN = _DR_SETTLED[MAIN]
_DR_RMAIN = _DR_RICH[MAIN]
_DR_WMAIN = _DR_WIDE[MAIN]


def _dr_bundle(base, own, **over):
    merged = {k: v for k, v in ({"issues.jsonl": own} | base | over).items() if v is not ...}
    return bundle(**merged)


def _dr_labeled_newer(ref):
    first, _, rest = BYTES[ref].decode().partition("\n")
    obj = json.loads(first) | {"title": "NEW", "updated_at": PAST, "labels": ["x"]}
    return jsonl(obj) + rest


# Exact patches matching the 11 damaged-DB families
_P_ODD_LABEL = (118773, b"q")
_P_ODD_ROW = (118774, b"\x03")
_P_ODD_FEWER = (114691, b"\x00\x02")
_P_ODD_TURNED = (114696, b"\x0f\xed\x0f\xf7")
_P_ODD_KEY = (180166, b"q")
_P_ODD_NUMBER = (81814, b"\x09")
_P_ODD_ACTIVE = (73731, b"\x00\x04")
_P_ODD_READY = (65539, b"\x00\x04")
_P_ODD_ROWS_TURNED = (4104, b"\x0e\x44\x0e\xf2")
_P_WIDE_LOW = (8191, b"\x13")
_P_WIDE_HIGH = (8191, b"\x15")
_P_WIDE_LEAVES = (8182, b"\x00\x00\x00\x03\x2b\x00\x00\x00\x04")
_P_PAGE_LABELS_FF = (27 * 4096, b"\xff")
_P_PAGE_LABELS_IDX_FF = (28 * 4096, b"\xff")
_P_PAGE_LABELS_IDX_00 = (28 * 4096, b"\x00")
_P_PAGE_COMMENTS_IDX_FF = (32 * 4096, b"\xff")
_P_PAGE_COMMENTS_IDX_00 = (32 * 4096, b"\x00")
_P_PAGE_DEPS_ON_FF = (22 * 4096, b"\xff")
_P_PAGE_DEPS_ON_00 = (22 * 4096, b"\x00")
_P_PAGE_META_FF = (42 * 4096, b"\xff")
_P_PAGE_META_IDX_FF = (43 * 4096, b"\xff")
_P_PAGE_META_00 = (42 * 4096, b"\x00")
_P_PAGE_META_IDX_00 = (43 * 4096, b"\x00")
_P_SCHEMA_ALIAS = (308740, b"\x4b")

# ---- S56.1: Corrupted sqlite_autoindex_labels_1 (odd_label, odd_row, odd_fewer, odd_turned)
case("dmgr_lbl_odd_label_list_flt_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_LABEL)}), ["@bundle", "list", "--status", "open", "--json"])
case("dmgr_lbl_odd_row_list_flt_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROW)}), ["@bundle", "list", "--status", "open", "--json"])
case("dmgr_lbl_odd_row_search_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROW)}), ["@bundle", "search", "A", "--json"])
case("dmgr_lbl_odd_turned_list_toon", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_TURNED)}), ["@bundle", "list", "--all", "--format", "toon"])
case("dmgr_lbl_odd_turned_show_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_TURNED)}), ["@bundle", "show", "a-1", "--no-color"])
case("dmgr_lbl_odd_fewer_show_a4_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_FEWER)}), ["@bundle", "show", "a-4", "--json"])
case("dmgr_lbl_odd_row_add_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROW)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_lbl_odd_label_add_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_LABEL)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_lbl_odd_turned_add_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_TURNED)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_lbl_odd_row_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROW)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_lbl_odd_turned_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_TURNED)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_lbl_odd_label_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_LABEL)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_lbl_odd_label_status_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_LABEL)}), ["@bundle", "sync", "--status"])
case("dmgr_lbl_odd_row_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROW)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_lbl_odd_fewer_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_FEWER)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_lbl_odd_turned_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_TURNED)}), ["@bundle", "sync", "--status", "--json"])

# ---- S56.2: Corrupted idx_metadata_key on reads (odd_key)
case("dmgr_meta_odd_key_list_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "list", "--all"])
case("dmgr_meta_odd_key_search_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "search", "A", "--json"])
case("dmgr_meta_odd_key_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_meta_odd_key_status_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "sync", "--status"])
case("dmgr_meta_odd_key_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_meta_odd_key_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_KEY)}), ["@bundle", "comments", "add", "a-2", "hi", "--json"])

# ---- S56.3: Out-of-order dependencies rowids (odd_number) and partial issues indexes (odd_active, odd_ready)
case("dmgr_dep_odd_number_add_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_NUMBER)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_dep_odd_number_add_a2_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_NUMBER)}), ["@bundle", "comments", "add", "a-2", "hi"])
case("dmgr_dep_odd_number_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_NUMBER)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_dep_odd_number_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_NUMBER)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_dep_odd_number_status_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_NUMBER)}), ["@bundle", "sync", "--status"])
case("dmgr_part_odd_active_add_a7_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ACTIVE)}), ["@bundle", "comments", "add", "a-7", "hi", "--json"])
case("dmgr_part_odd_active_upd_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ACTIVE)}), ["@bundle", "update", "a-2", "--priority", "0", "--json"])
case("dmgr_part_odd_active_close_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ACTIVE)}), ["@bundle", "close", "a-7", "--force", "--json"])
case("dmgr_part_odd_active_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ACTIVE)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_part_odd_active_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ACTIVE)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_part_odd_ready_add_a7_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_READY)}), ["@bundle", "comments", "add", "a-7", "hi", "--json"])
case("dmgr_part_odd_ready_upd_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_READY)}), ["@bundle", "update", "a-7", "--title", "X", "--json"])
case("dmgr_part_odd_ready_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_READY)}), ["@bundle", "comments", "add", "a-2", "hi", "--no-db", "--json"])
case("dmgr_part_odd_ready_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_READY)}), ["@bundle", "sync", "--status", "--json"])

# ---- S56.4: Out-of-order issues rowids, bad interior separators, and swapped leaves
case("dmgr_tree_rows_turned_show_a2_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "show", "a-2", "--json"])
case("dmgr_tree_rows_turned_show_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_tree_rows_turned_add_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_tree_rows_turned_upd_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "update", "a-1", "--title", "X", "--json"])
case("dmgr_tree_rows_turned_nodb_add_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_tree_rows_turned_status_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_tree_rows_turned_status_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_ROWS_TURNED)}), ["@bundle", "sync", "--status"])
case("dmgr_tree_wide_low_show_a21_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LOW)}), ["@bundle", "show", "a-21", "--json"])
case("dmgr_tree_wide_low_upd_a20_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LOW)}), ["@bundle", "update", "a-20", "--title", "X", "--json"])
case("dmgr_tree_wide_low_nodb_add_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LOW)}), ["@bundle", "comments", "add", "a-20", "hi", "--no-db", "--json"])
case("dmgr_tree_wide_low_status_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LOW)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_tree_wide_high_show_a20_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_HIGH)}), ["@bundle", "show", "a-20", "--json"])
case("dmgr_tree_wide_high_add_a21_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_HIGH)}), ["@bundle", "comments", "add", "a-21", "hi", "--json"])
case("dmgr_tree_wide_high_nodb_add_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_HIGH)}), ["@bundle", "comments", "add", "a-20", "hi", "--no-db", "--json"])
case("dmgr_tree_wide_high_status_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_HIGH)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_tree_wide_leaves_add_a20_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LEAVES)}), ["@bundle", "comments", "add", "a-20", "hi", "--json"])
case("dmgr_tree_wide_leaves_nodb_add_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LEAVES)}), ["@bundle", "comments", "add", "a-20", "hi", "--no-db", "--json"])
case("dmgr_tree_wide_leaves_status_json", _dr_bundle(_DR_WIDE, _DR_WIDE_OWN, **{MAIN: patched(_DR_WMAIN, _P_WIDE_LEAVES)}), ["@bundle", "sync", "--status", "--json"])

# ---- S56.5: Phantom-empty invalid index root pages (0xff vs 0x00) on show and --no-db
case("dmgr_phantom_labels_idx_rich_show_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_phantom_labels_idx_zero_show_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_00)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_phantom_labels_idx_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_phantom_labels_idx_status_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_phantom_labels_idx_status_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "sync", "--status"])
case("dmgr_phantom_comments_idx_show_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_COMMENTS_IDX_FF)}), ["@bundle", "show", "a-1", "--no-color"])
case("dmgr_phantom_comments_idx_zero_show_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_COMMENTS_IDX_00)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_phantom_comments_idx_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_COMMENTS_IDX_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_phantom_both_meta_nodb_add_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_META_FF, _P_PAGE_META_IDX_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db"])
case("dmgr_phantom_both_meta_zero_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_META_00, _P_PAGE_META_IDX_00)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_phantom_both_meta_status_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_META_FF, _P_PAGE_META_IDX_FF)}), ["@bundle", "sync", "--status", "--json"])

# ---- S56.6: Unreadable labels table on show/search/ready and AUTO_FLUSH_FAILED on comments add
case("dmgr_page_labels_settled_ready_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "--json", "ready"])
case("dmgr_page_labels_settled_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_page_labels_settled_status_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_page_labels_settled_status_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "sync", "--status"])
case("dmgr_page_labels_rich_show_a2_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "show", "a-2", "--json"])
case("dmgr_page_labels_rich_show_a1_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_page_labels_rich_search_empty_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "search", "ZZZZ", "--json"])
case("dmgr_page_labels_rich_search_hit_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "search", "A", "--json"])
case("dmgr_page_labels_rich_search_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "search", "A"])
case("dmgr_page_labels_rich_ready_json", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "--json", "ready"])
case("dmgr_page_labels_rich_ready_text", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_PAGE_LABELS_FF)}), ["@bundle", "--no-color", "ready"])
case("dmgr_autoflush_labels_idx_add_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "comments", "add", "a-1", "hi"])
case("dmgr_autoflush_labels_idx_zero_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_00)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_autoflush_deps_on_add_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_DEPS_ON_FF)}), ["@bundle", "comments", "add", "a-1", "hi"])
case("dmgr_autoflush_deps_on_zero_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_DEPS_ON_00)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_autoflush_deps_on_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_DEPS_ON_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_autoflush_deps_on_status_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_DEPS_ON_FF)}), ["@bundle", "sync", "--status", "--json"])
case("dmgr_autoflush_deps_on_status_text", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_PAGE_DEPS_ON_FF)}), ["@bundle", "sync", "--status"])
case("dmgr_autoflush_labels_idx_later_add_json", _dr_bundle(_DR_SETTLED, newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_PAGE_LABELS_IDX_FF)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- S56.7: labels.rootpage aliasing a non-root sqlite_master leaf page (schema_root_in_schema)
case("dmgr_alias_list_later_labeled_json", _dr_bundle(_DR_SETTLED, _dr_labeled_newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "list", "--json"])
case("dmgr_alias_ready_later_json", _dr_bundle(_DR_SETTLED, newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "--json", "ready"])
case("dmgr_alias_search_later_json", _dr_bundle(_DR_SETTLED, newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "search", "NEW", "--json"])
case("dmgr_alias_show_same_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_alias_show_later_json", _dr_bundle(_DR_SETTLED, newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "show", "a-1", "--json"])
case("dmgr_alias_add_same_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("dmgr_alias_nodb_add_json", _dr_bundle(_DR_SETTLED, _DR_SETTLED_OWN, **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("dmgr_alias_status_later_json", _dr_bundle(_DR_SETTLED, newer(_DR_SETTLED_OWN), **{MAIN: patched(_DR_SMAIN, _P_SCHEMA_ALIAS)}), ["@bundle", "sync", "--status", "--json"])

# The first pages of indexes of `rich`, by `select name, rootpage from sqlite_master`
_DR_PAGES = {"issues_index": 3, "issues_status": 4, "issues_assignee": 7, "issues_updated": 9, "dependencies_index": 21, "dependencies_issue": 22,
             "dependencies_on": 23, "dependencies_type": 24, "labels_index": 29, "labels_label": 30, "labels_issue": 31, "comments_issue": 33,
             "comments_created": 34, "events_type": 38, "hashes_index": 49, "blocked_index": 51}


def _dr_shut(page):
    """`rich` with an index whose first page says that it is none."""
    return _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, ((_DR_PAGES[page] - 1) * 4096, b"\xff"))})


# ---- S56.8: a write beside an index that can't be read, which it has something to change in or hasn't (bdr-ps9.1.7)
_DR_WRITES = {"create": ["create", "t"], "title": ["update", "a-1", "--title", "y"], "assignee": ["update", "a-1", "--assignee", "z"],
              "close": ["close", "a-4"], "reopen": ["reopen", "a-5"], "reopen_open": ["reopen", "a-1"], "label_add": ["label", "add", "a-1", "k"],
              "label_remove": ["label", "remove", "a-1", "l"], "dep_add": ["dep", "add", "a-1", "a-3"], "dep_remove": ["dep", "remove", "a-2", "a-1"],
              "comment": ["comments", "add", "a-3", "ho"]}
for _verb, _words in _DR_WRITES.items():
    for _page in ("issues_assignee", "dependencies_issue", "dependencies_on", "labels_index", "labels_issue", "comments_issue", "hashes_index",
                  "blocked_index"):
        case(f"dmgr_past_{_verb}_{_page}", _dr_shut(_page), ["@bundle", *_words, "--json"])
# By this index `br` finds the issue whose date a comment changes, and the date stays
case("dmgr_past_comment_issues_index", _dr_shut("issues_index"), ["@bundle", *_DR_WRITES["comment"], "--json"])
# A WAL certificate that stops each write, and a command that has nothing to store. `undefer a-1` has: that issue has a date
_DR_IDLE = {"reopen": ["reopen", "a-1"], "undefer": ["undefer", "a-1"], "undefer_open": ["undefer", "a-3"], "label_add": ["label", "add", "a-1", "l"],
            "label_remove": ["label", "remove", "a-1", "nope"], "dep_add": ["dep", "add", "a-1", "a-9"], "dep_remove": ["dep", "remove", "a-1", "a-5"]}
for _verb, _words in _DR_IDLE.items():
    for _name, _over in (("cert_x", {CERT: "x" * 400}), ("head_x", {HEAD: "x"})):
        case(f"dmgr_idle_{_verb}_{_name}", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **_over), ["@bundle", *_words, "--json"])
# A label that the index lacks: the write doesn't see it, and leaves it where it is
for _verb in ("create", "title", "close", "label_add", "label_remove", "dep_add", "comment"):
    case(f"dmgr_past_{_verb}_labels_fewer", _dr_bundle(_DR_RICH, _DR_RICH_OWN, **{MAIN: patched(_DR_RMAIN, _P_ODD_FEWER)}),
         ["@bundle", *_DR_WRITES[_verb], "--json"])

# ---- S56.9: a read beside an index that can't be read: each with the indexes that it asks, and one that it doesn't
_DR_READS = (
    ("count_label", ["count", "--by", "label", "--json"], "labels_index labels_issue issues_status"),
    ("count_exclude", ["count", "--exclude-label", "l", "--json"], "labels_index labels_issue issues_status"),
    ("label_list", ["label", "list", "a-1", "--json"], "labels_index labels_issue"),
    ("label_list_all", ["label", "list-all", "--json"], "labels_index labels_label"),
    ("lint", ["lint", "--json"], "labels_index issues_status"),
    ("orphans", ["orphans", "--json"], "labels_index issues_status"),
    ("changelog", ["changelog", "--json"], "issues_status issues_updated"),
    ("stats", ["stats", "--json"], "issues_index issues_status dependencies_issue dependencies_type labels_index"),
    ("ready", ["--json", "ready"], "issues_index dependencies_issue dependencies_on dependencies_type labels_index"),
    ("ready_parent", ["--json", "ready", "--parent", "a-3"], "issues_index dependencies_type labels_issue"),
    ("blocked", ["--json", "blocked"], "issues_index dependencies_on dependencies_type labels_index blocked_index"),
    ("blocked_detailed", ["--json", "blocked", "--detailed"], "issues_index dependencies_on"),
    ("dep_list", ["dep", "list", "a-2", "--json"], "issues_index dependencies_index dependencies_issue dependencies_on"),
    ("dep_tree", ["dep", "tree", "a-2", "--json"], "issues_index dependencies_index dependencies_issue dependencies_type"),
    ("dep_cycles", ["dep", "cycles", "--json"], "dependencies_issue dependencies_type"),
    ("graph", ["graph", "a-3", "--json"], "issues_index dependencies_index dependencies_on dependencies_type"),
    ("epic_status", ["epic", "status", "--json"], "issues_index dependencies_index dependencies_on dependencies_type"),
    ("stale", ["stale", "--days", "1", "--json"], "issues_updated issues_status"),
    ("scheduler", ["scheduler", "--json"], "dependencies_issue dependencies_type labels_index"),
    ("coordination", ["coordination", "status", "--json"], "labels_index blocked_index issues_assignee"),
    ("show_linked", ["show", "a-2", "--json"], "dependencies_index dependencies_issue dependencies_on labels_index"),
    ("show_alone", ["show", "a-5", "--json"], "dependencies_index labels_index comments_issue"),
    ("comments", ["comments", "a-3", "--json"], "issues_index comments_issue"),
    ("search", ["search", "A", "--json"], "issues_status labels_index labels_issue"),
    ("search_exclude", ["search", "A", "--exclude-label", "l", "--json"], "issues_status labels_index labels_issue"),
    ("list_any", ["list", "--label-any", "l", "--json"], "labels_index labels_label"),
    ("list_exclude", ["list", "--exclude-label", "l", "--json"], "labels_index labels_issue"),
    ("list_assignee", ["list", "--assignee", "x", "--json"], "issues_assignee labels_issue"),
)
for _name, _words, _pages in _DR_READS:
    for _page in _pages.split():
        case(f"dmgr_read_{_name}_{_page}", _dr_shut(_page), ["@bundle", *_words])
