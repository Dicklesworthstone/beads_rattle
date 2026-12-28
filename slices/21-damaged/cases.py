# S40: Damaged databases and mismatched sidecars (slice 21-damaged)

_DMG_CLEAN = {k: v for k, v in DATABASES["clean"].items() if k != "issues.jsonl"}
_DMG_CLEAN_OWN = DATABASES["clean"].get("issues.jsonl", ONE)
_DMG_SETTLED = {k: v for k, v in DATABASES["settled"].items() if k != "issues.jsonl"}
_DMG_SETTLED_OWN = DATABASES["settled"].get("issues.jsonl", ONE)
_DMG_FREED = {k: v for k, v in DATABASES["freed"].items() if k != "issues.jsonl"}
_DMG_FREED_OWN = DATABASES["freed"].get("issues.jsonl", ONE)
_DMG_RICH = {k: v for k, v in DATABASES["rich"].items() if k != "issues.jsonl"}
_DMG_RICH_OWN = DATABASES["rich"].get("issues.jsonl", ONE)
_DMG_DIRTY = {k: v for k, v in DATABASES["dirty"].items() if k != "issues.jsonl"}
_DMG_DIRTY_OWN = DATABASES["dirty"].get("issues.jsonl", ONE)
_DMG_WIDE = {k: v for k, v in DATABASES["wide"].items() if k != "issues.jsonl"}
_DMG_WIDE_OWN = DATABASES["wide"].get("issues.jsonl", ONE)


def _dmg_bundle(base, own, **over):
    merged = {k: v for k, v in ({"issues.jsonl": own} | base | over).items() if v is not ...}
    return bundle(**merged)


def _dmg_both(name, text, words):
    case(f"damaged_{name}_json", text, ["@bundle", *words, "--json"])
    case(f"damaged_{name}_text", text, ["@bundle", *words])


# ---- S40.1: Freelist tolerance (cycles, out-of-range trunks/leaves, count mismatches; rejects overflow & root overlap)
_dmg_freed_main = _DMG_FREED[MAIN]
_dmg_both("freed_cycle_list", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096, bytes([0, 0, 0, 80])))}), ["list"])
_dmg_both("freed_next_far_add", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096, bytes([0, 0, 9, 0])))}), ["comments", "add", "a-1", "hi"])
_dmg_both("freed_count_flush", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (36, bytes([0, 0, 0, 6])))}), ["sync", "--flush-only"])
_dmg_both("freed_leaf_zero_show", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 8, bytes(4)))}), ["show", "a-1"])
_dmg_both("freed_leaf_far_ready", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 8, bytes([0, 0, 9, 0])))}), ["ready"])
_dmg_both("freed_fewer_add", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 4, bytes([0, 0, 0, 5])))}), ["comments", "add", "a-1", "hi"])
_dmg_both("freed_first_add", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (32, bytes([0, 0, 0, 81])))}), ["comments", "add", "a-1", "hi"])
# Negative side of S40.1: trunk leaf count > usable/4 - 2 or free page overlapping a schema rootpage (both exit 7)
_dmg_both("freed_many_add", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 4, bytes([0, 0, 9, 0])))}), ["comments", "add", "a-1", "hi"])
_dmg_both("freed_leaf_table_add", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 8, bytes([0, 0, 0, 2])))}), ["comments", "add", "a-1", "hi"])
case("damaged_freed_leaf_index_add_text", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 8, bytes([0, 0, 0, 74])))}), ["@bundle", "comments", "add", "a-1", "hi"])
case("damaged_freed_leaf_schema_add_json", _dmg_bundle(_DMG_FREED, _DMG_FREED_OWN, **{MAIN: patched(_dmg_freed_main, (79 * 4096 + 8, bytes([0, 0, 0, 76])))}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- S40.2: Torn trailing WAL certificate record
_dmg_ccert, _dmg_scert, _dmg_shead = _DMG_CLEAN[CERT], _DMG_SETTLED[CERT], _DMG_SETTLED[HEAD]
_dmg_crec, _dmg_srec, _dmg_hlen = len(BYTES[_dmg_ccert]), len(BYTES[_dmg_scert]), len(BYTES[_dmg_shead])
_dmg_both("cert_torn_clean_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: patched(_dmg_ccert, (_dmg_crec - 9, b""))}), ["comments", "add", "a-1", "hi"])
_dmg_both("cert_torn_settled_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{CERT: patched(_dmg_scert, (_dmg_srec - 9, b""))}), ["comments", "add", "a-1", "hi"])
_dmg_both("cert_torn_short_tail_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: patched(_dmg_ccert, (_dmg_crec, b"FSQLC"))}), ["comments", "add", "a-1", "hi"])
_dmg_both("cert_torn_flush", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: patched(_dmg_ccert, (_dmg_crec - 9, b""))}), ["sync", "--flush-only"])
_dmg_both("cert_torn_list_later", _dmg_bundle(_DMG_CLEAN, newer(_DMG_CLEAN_OWN), **{CERT: patched(_dmg_ccert, (_dmg_crec - 9, b""))}), ["list"])
# Negative side of S40.2: trailing >=16-byte garbage, full-size declared-length mismatch, torn -wal-cert-head (both exit 7)
_dmg_both("cert_more_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: patched(_dmg_ccert, (_dmg_crec, b"garbage behind it"))}), ["comments", "add", "a-1", "hi"])
case("damaged_cert_rand8_add_json", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: patched(_dmg_ccert, (_dmg_crec, b"12345678"))}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("damaged_cert_right_size_add_json", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{CERT: certificate(_dmg_ccert, 10, b"\x9d")}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("damaged_cert_head_torn_add_json", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{HEAD: patched(_dmg_shead, (_dmg_hlen - 9, b""))}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])

# ---- S40.3: Extra plain user index in sqlite_master (`extended`, `indexed`)
_dmg_ext = {k: v for k, v in DATABASES["extended"].items() if k != "issues.jsonl"}
_dmg_ext_own = DATABASES["extended"]["issues.jsonl"]
_dmg_idx = {k: v for k, v in DATABASES["indexed"].items() if k != "issues.jsonl"}
_dmg_idx_own = DATABASES["indexed"]["issues.jsonl"]
_dmg_both("ext_list", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["list"])
_dmg_both("ext_show", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["show", "a-1"])
_dmg_both("ext_ready", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["ready"])
_dmg_both("ext_add", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["comments", "add", "a-1", "hi"])
_dmg_both("ext_status", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["sync", "--status"])
_dmg_both("ext_flush", _dmg_bundle(_dmg_ext, _dmg_ext_own), ["sync", "--flush-only"])
_dmg_both("ext_nodb_add", _dmg_bundle(_dmg_idx, _dmg_idx_own), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("ext_nodb_flush", _dmg_bundle(_dmg_idx, _dmg_idx_own), ["sync", "--flush-only", "--no-db"])
# Negative side of S40.3: corrupted schema SQL, zero rootpage, duplicate row/name, trigger (both exit 7)
case("damaged_ext_bad_sql_list_json", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_DMG_SETTLED[MAIN], (75 * 4096 + 1466, b"m"))}), ["@bundle", "list", "--json"])
case("damaged_ext_root0_list_json", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_DMG_SETTLED[MAIN], (75 * 4096 + 1421, b"\0"))}), ["@bundle", "list", "--json"])
for _k, _fmt in (("row_twice", "json"), ("name_twice", "text"), ("short", "json"), ("triggered", "json")):
    _db = {k: v for k, v in DATABASES[_k].items() if k != "issues.jsonl"}
    _own = DATABASES[_k]["issues.jsonl"]
    case(f"damaged_ext_{_k}_list_{_fmt}", _dmg_bundle(_db, _own), ["@bundle", "list"] + (["--json"] if _fmt == "json" else []))

# ---- S40.4: Read-only broken WAL header tolerance (bad magic, header checksum, or non-pow2 page size)
_dmg_cwal, _dmg_swal = _DMG_CLEAN[WAL], _DMG_SETTLED[WAL]
_dmg_both("wal_magic_list", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: flipped(_dmg_cwal, 0)}), ["list"])
_dmg_both("wal_salt_show", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{WAL: flipped(_dmg_swal, 17)}), ["show", "a-1"])
_dmg_both("wal_version_ready", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{WAL: flipped(_dmg_swal, 7)}), ["ready"])
_dmg_both("wal_right_magic_list", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: log(_dmg_cwal, 3, b"\x84")}), ["list"])
_dmg_both("wal_size_100_list", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{WAL: log(_dmg_swal, 8, b"\0\0\0\x64")}), ["list"])
_dmg_both("wal_magic_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: flipped(_dmg_cwal, 0)}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("wal_size_100_nodb_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{WAL: log(_dmg_swal, 8, b"\0\0\0\x64")}), ["comments", "add", "a-1", "hi", "--no-db"])
# Negative side of S40.4: write without --no-db, valid-checksum bad WAL version, valid-checksum wrong pow2 size (both exit 7)
_dmg_both("wal_magic_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: flipped(_dmg_cwal, 0)}), ["comments", "add", "a-1", "hi"])
_dmg_both("wal_right_version_list", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: log(_dmg_cwal, 4, b"\0\x2d\xe2\x19")}), ["list"])
_dmg_both("wal_right_size_list", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: log(_dmg_cwal, 8, b"\0\0\x20\0")}), ["list"])

# ---- S40.5: Private WAL snapshot on stale SHM (`--no-db`, `sync --status`)
_dmg_cshm = _DMG_CLEAN[SHM]
_dmg_both("shm_mark0_status", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 12, b"\0")}), ["sync", "--status"])
_dmg_both("shm_salt_status", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 32, b"\1\2\3\4")}), ["sync", "--status"])
_dmg_both("shm_stock_status", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 12, b"\1" + bytes(27))}), ["sync", "--status"])
_dmg_both("shm_blank_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: patched(_dmg_cshm, (0, bytes(136)))}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("shm_unmade_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 12, b"\0")}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("shm_page_size_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 14, b"\0\2")}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("shm_more_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 16, b"\5\0\0\0")}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("shm_wal_hdr_done_nodb_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{WAL: patched(_dmg_cwal, (32, b"")), SHM: patched(_dmg_cshm, (96, b"\t\0\0\0"))}), ["comments", "add", "a-1", "hi", "--no-db"])
# Negative side of S40.5: mark=2 on sync --status, stale SHM on non-no-db write, missing SHM on sync --status (both exit 7)
_dmg_both("shm_mark2_status", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: index(_dmg_cshm, 12, b"\2")}), ["sync", "--status"])
_dmg_both("shm_blank_add", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: patched(_dmg_cshm, (0, bytes(136)))}), ["comments", "add", "a-1", "hi"])
case("damaged_shm_gone_status_json", _dmg_bundle(_DMG_CLEAN, _DMG_CLEAN_OWN, **{SHM: ...}), ["@bundle", "sync", "--status", "--json"])

# ---- S40.6: B-tree page cell-content start and sqlite_master interior separator tolerance
_dmg_rmain = _DMG_RICH[MAIN]
_dmg_both("btree_begin_late_list", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4096 + 5, b"\x0a\0"))}), ["list", "--all"])
_dmg_both("btree_begin_late_add", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4096 + 5, b"\x0a\0"))}), ["comments", "add", "a-2", "hi"])
_dmg_both("btree_begin_empty_show", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (44 * 4096 + 5, b"\x7f"))}), ["show", "a-1", "a-2"])
_dmg_both("btree_side_low_ready", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4095, b"\x0c"))}), ["ready"])
_dmg_both("btree_side_high_add", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4095, b"\x0e"))}), ["comments", "add", "a-2", "hi"])
# Negative side of S40.6: begin > usable, begin < pointer array end, interior separator wrong on issues (both exit 7)
_dmg_both("btree_begin_beyond_list", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4096 + 5, b"\x42"))}), ["list", "--all"])
_dmg_both("btree_begin_early_list", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (4096 + 5, b"\0\x10"))}), ["list", "--all"])
case("damaged_btree_wide_low_show_json", _dmg_bundle(_DMG_WIDE, _DMG_WIDE_OWN, **{MAIN: patched(_DMG_WIDE[MAIN], (4096 + 4095, b"\x13"))}), ["@bundle", "show", "a-20", "a-21", "--json"])

# ---- S40.7: Per-command unused tables & indexes, covering-index fallbacks, --no-db metadata fallback, uncovered sync --status
_dmg_smain = _DMG_SETTLED[MAIN]
_dmg_both("page_comments_list", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (31 * 4096, b"\xff"))}), ["list"])
_dmg_both("page_events_show", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (35 * 4096, b"\xff"))}), ["show", "a-1"])
_dmg_both("page_config_search", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (40 * 4096, b"\xff"))}), ["search", "A"])
_dmg_both("page_labels_comments", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (27 * 4096, b"\xff"))}), ["comments", "a-1"])
_dmg_both("page_issues_status_cycles", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (3 * 4096, b"\xff"))}), ["dep", "cycles"])
_dmg_both("page_dirty_list", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (44 * 4096, b"\xff"))}), ["list"])
_dmg_both("page_dirty_rich_status", _dmg_bundle(_DMG_DIRTY, _DMG_DIRTY_OWN, **{MAIN: patched(_DMG_DIRTY[MAIN], (44 * 4096, b"\xff"))}), ["sync", "--status"])
_dmg_both("page_labels_rich_list", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (27 * 4096, b"\xff"))}), ["list", "--all"])
_dmg_both("page_issues_index_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (2 * 4096, b"\xff"))}), ["comments", "add", "a-1", "hi"])
_dmg_both("page_config_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (40 * 4096, b"\xff"))}), ["comments", "add", "a-1", "hi"])
_dmg_both("page_metadata_nodb_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (42 * 4096, b"\xff"))}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("page_metadata_key_nodb_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (43 * 4096, b"\xff"))}), ["comments", "add", "a-1", "hi", "--no-db"])
_dmg_both("page_status_issues", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (4096, b"\xff"))}), ["sync", "--status"])
_dmg_both("page_status_comments_issue", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (32 * 4096, b"\xff"))}), ["sync", "--status"])
_dmg_both("page_odd_active_list", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (18 * 4096 + 3, b"\0\4"))}), ["list", "--all"])
_dmg_both("page_odd_ready_show", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (16 * 4096 + 3, b"\0\4"))}), ["show", "a-1", "a-2"])
_dmg_both("page_odd_link_add", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (20 * 4096 + 4070, b"x"))}), ["comments", "add", "a-2", "hi"])
_dmg_both("page_wide_key_show", _dmg_bundle(_DMG_WIDE, _DMG_WIDE_OWN, **{MAIN: patched(_DMG_WIDE[MAIN], (13 * 4096 + 4070, b"3"))}), ["show", "a-20", "a-21"])
# Negative side of S40.7: filtered list with broken labels on rich, broken needed table, both metadata/index broken, import needing broken index (both exit 7)
_dmg_both("page_labels_rich_filtered", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (27 * 4096, b"\xff"))}), ["list", "--status", "open"])
_dmg_both("page_issues_list", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (4096, b"\xff"))}), ["list"])
_dmg_both("page_comments_show", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (31 * 4096, b"\xff"))}), ["show", "a-1"])
_dmg_both("page_events_add", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (35 * 4096, b"\xff"))}), ["comments", "add", "a-1", "hi"])
case("damaged_page_both_metadata_nodb_add_json", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (42 * 4096, b"\xff"), (43 * 4096, b"\xff"))}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
case("damaged_page_issues_index_later_add_json", _dmg_bundle(_DMG_SETTLED, newer(_DMG_SETTLED_OWN), **{MAIN: patched(_dmg_smain, (2 * 4096, b"\xff"))}), ["@bundle", "comments", "add", "a-1", "hi", "--json"])
case("damaged_page_dirty_both_list_json", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (44 * 4096, b"\xff"), (45 * 4096, b"\xff"))}), ["@bundle", "list", "--json"])
# Additional boundary cases verified against br (text config, quiet/csv skip config, text --label, status dirty index, merging --no-db)
case("damaged_page_config_list_text", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (40 * 4096, b"\xff"))}), ["@bundle", "list"])
case("damaged_page_config_list_quiet_text", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (40 * 4096, b"\xff"))}), ["@bundle", "list", "-q"])
case("damaged_page_config_search_csv_text", _dmg_bundle(_DMG_SETTLED, _DMG_SETTLED_OWN, **{MAIN: patched(_dmg_smain, (40 * 4096, b"\xff"))}), ["@bundle", "search", "A", "--format", "csv"])
case("damaged_page_labels_rich_label_text", _dmg_bundle(_DMG_RICH, _DMG_RICH_OWN, **{MAIN: patched(_dmg_rmain, (27 * 4096, b"\xff"))}), ["@bundle", "list", "--label", "a"])
case("damaged_page_dirty_both_status_json", _dmg_bundle(_DMG_DIRTY, _DMG_DIRTY_OWN, **{MAIN: patched(_DMG_DIRTY[MAIN], (44 * 4096, b"\xff"), (45 * 4096, b"\xff"))}), ["@bundle", "sync", "--status", "--json"])
_dmg_merging = {k: v for k, v in DATABASES["merging"].items() if k != "issues.jsonl"}
_dmg_merging_own = DATABASES["merging"].get("issues.jsonl", ONE)
case("damaged_page_merging_meta_nodb_add_json", _dmg_bundle(_dmg_merging, _dmg_merging_own, **{MAIN: patched(_dmg_merging[MAIN], (42 * 4096, b"\xff"))}), ["@bundle", "comments", "add", "a-1", "hi", "--no-db", "--json"])
# ---- S40.8: a WAL with frames and no index (-shm), beside a tracker without its engine's namespace files, as an older `br` left it. The
# read-only opens of `br` (`sync --status`, a read with `--no-auto-import --no-auto-flush`) read a private snapshot of the WAL, which
# its engine refuses only where both namespace files are there (`damaged_shm_gone_status_json`). 12-27: store_check on a real tracker,
# then these files left out in turn; `ready` comes after an option, which the oracle reads without `--no-db`
_DMG_NS = ("beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use")
# (`old_aged`: on schema 12, whose snapshot `br` doesn't read, so that the engine refuses the live database: busy, S40.8)
_DMG_OLD = (*_DMG_NS, CERT, "beads.db.fsqlite-migration-state")
for _dmg_left, _dmg_base, _dmg_gone in (("old", _DMG_CLEAN, _DMG_OLD), ("no_gate", _DMG_CLEAN, _DMG_NS[:1]), ("no_use", _DMG_CLEAN, _DMG_NS[1:]),
                                        ("old_aged", {k: v for k, v in aged("clean", 12).items() if k != "issues.jsonl"}, _DMG_OLD)):
    _dmg_files = _dmg_bundle(_dmg_base, _DMG_CLEAN_OWN, **{SHM: ...}, **{_dmg_name: ... for _dmg_name in _dmg_gone})
    _dmg_all = [("status", ["sync", "--status", "--json"]), ("list", ["list", "--json", "--no-auto-import", "--no-auto-flush"]),
                ("add_no_db", ["comments", "add", "a-1", "hi", "--no-db", "--json"])]
    if _dmg_left == "old":
        _dmg_all += [("show", ["show", "a-1", "--json", "--no-auto-import", "--no-auto-flush"]),
                     ("ready", ["--json", "ready", "--no-auto-import", "--no-auto-flush"]),
                     ("count", ["count", "--json", "--no-auto-import", "--no-auto-flush"]),
                     ("search", ["search", "A", "--json", "--no-auto-import", "--no-auto-flush"]),
                     ("gates", ["gate", "list", "--json", "--no-auto-import", "--no-auto-flush"]),
                     ("list_text", ["list", "--no-auto-import", "--no-auto-flush"]), ("status_text", ["sync", "--status"]),
                     ("list_plain", ["list", "--json"])]
    for _dmg_what, _dmg_words in _dmg_all:
        case(f"damaged_unindexed_{_dmg_left}_{_dmg_what}", _dmg_files, ["@bundle", *_dmg_words])
# ---- S40.9: the checks of br's private snapshot (S40.8), on the freed kind beside a WAL of its header alone (settled's), without -shm,
# the namespace files and the certificates: its engine's one-time pass where the marker isn't there, then br's integrity check. Pages
# that nothing takes (no list of free pages in the header), a count above the list's length, one below it; beside br's own marker
# too. 12-27 (bdr-ps9.2.11): one real tracker, and made databases with frames in their WAL
_DMG_SNAP = {k: v for k, v in (_DMG_FREED | {WAL: DATABASES["settled"][WAL]}).items()
             if k not in (*_DMG_NS, CERT, HEAD, "beads.db.fsqlite-migration-state")}
_DMG_MARK = DATABASES["freed"]["beads.db.fsqlite-migration-state"]
# _big: a WAL of 2,400 frames (freed_wal_big), where the engine checkpoints its repair of pages that nothing takes, so that the
# refusal names the copy itself, and not its repair of the count (fsqlite 0.4.10: `repair_freelist` commits in the pager alone)
_DMG_BIG = {k: v for k, v in DATABASES["freed_wal_big"].items()
            if k not in ("issues.jsonl", SHM, *_DMG_NS, CERT, HEAD, "beads.db.fsqlite-migration-state")}
for _dmg_kind, _dmg_base, _dmg_change, _dmg_marked in (
        ("whole", _DMG_SNAP, None, False), ("orphaned", _DMG_SNAP, (32, bytes(8)), False),
        ("counted", _DMG_SNAP, (36, bytes([0, 0, 0, 8])), False), ("fewer", _DMG_SNAP, (36, bytes([0, 0, 0, 6])), False),
        ("orphaned_marked", _DMG_SNAP, (32, bytes(8)), True), ("fewer_marked", _DMG_SNAP, (36, bytes([0, 0, 0, 6])), True),
        ("orphaned_big", _DMG_BIG, (32, bytes(8)), False), ("counted_big", _DMG_BIG, (36, bytes([0, 0, 0, 8])), False)):
    _dmg_main = patched(_dmg_base[MAIN], _dmg_change) if _dmg_change else _dmg_base[MAIN]
    _dmg_over = {MAIN: _dmg_main} | ({"beads.db.fsqlite-migration-state": _DMG_MARK} if _dmg_marked else {})
    _dmg_files = _dmg_bundle(_dmg_base, _DMG_FREED_OWN, **_dmg_over)
    for _dmg_what, _dmg_words in (("status", ["sync", "--status", "--json"]), ("status_text", ["sync", "--status"]),
                                  ("list", ["list", "--json", "--no-auto-import", "--no-auto-flush"]),
                                  ("add_no_db", ["comments", "add", "a-1", "hi", "--no-db", "--json"])):
        case(f"damaged_snapshot_{_dmg_kind}_{_dmg_what}", _dmg_files, ["@bundle", *_dmg_words])
# The marker as its engine reads it: a version of 0, a field missing, or no JSON, where the pass runs as without one
for _dmg_kind, _dmg_mark in (("zero", '{\n  "last_upgrade_version": 0,\n  "last_run_at": 1790000000,\n  "repairs_applied": []\n}'),
                             ("partial", '{\n  "last_upgrade_version": 1,\n  "last_run_at": 1790000000\n}'),
                             ("torn", '{\n  "last_upgrade_version": 1,\n')):
    case(f"damaged_snapshot_orphaned_marker_{_dmg_kind}_status",
         _dmg_bundle(_DMG_SNAP, _DMG_FREED_OWN, **{MAIN: patched(_DMG_SNAP[MAIN], (32, bytes(8))), "beads.db.fsqlite-migration-state": _dmg_mark}),
         ["@bundle", "sync", "--status", "--json"])
