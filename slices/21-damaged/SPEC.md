
## S40. Damaged databases and mismatched sidecars

Updates to S13.7.4, S13.7.5.1, S13.7.6, and S15.6 where `br` tolerates damaged pages, incomplete sidecars, or extra user indexes without returning corrupted output. Cases where `br`'s answer depends on SQLite/fsqlite reading corrupted index values, dropping comments/labels, skipping auto-flush with status 0, or rowid-seek vs full-scan query plans stay refused under DISC-026.

- **S40.1** Freelist tolerance (updating S13.7.4). On a write, the freelist walk tolerates trunk cycles, out-of-range trunk or leaf pointers, leaf page 0, and mismatches against the header freelist count; it still rejects any trunk whose leaf count exceeds `usable / 4 - 2` and any free page overlapping a schema `rootpage` (or `sqlite_master` page).
  Cases: damaged_freed_*
- **S40.2** Torn trailing WAL certificate record (updating S13.7.6). `-wal-cert` is accepted when absent, empty, ending cleanly on a complete v4 record, or consisting of zero or more valid v4 records followed by a torn trailing record (either fewer than 8 trailing bytes after a valid record or matching a prefix of `FSQLCERT` at offset 0, or 8..155 trailing bytes starting with `FSQLCERT`, version 4 if at least 10 bytes, and a declared record size strictly greater than the remaining bytes if at least 14 bytes). Non-prefix bytes at offset 0, trailing non-magic garbage of 8 bytes or more, wrong version, declared size `<= remaining`, full-length records whose declared length does not match, flipped checksums, and torn `-wal-cert-head` files are still rejected.
  Cases: damaged_cert_*
- **S40.3** Extra plain user indexes in `sqlite_master` (updating S13.7.4). Beside `br`'s 73 required schema rows, the schema accepts additional plain `CREATE [UNIQUE] INDEX ... ON <table>(<cols>)` entries whose table and columns exist and whose root pages are unique, in `2..=page_count`, and not on the freelist; non-`--no-db` opens also require a matching `runtime_schema_witness_v1` schema cookie, and writes (except `sync --flush-only`) and private WAL snapshot recovery verify their B-tree pages are whole. Duplicate names/roots, missing required rows, unparseable SQL, unwitnessed extra indexes without `--no-db`, and triggers are still rejected.
  Cases: damaged_ext_*
- **S40.4** Read-only broken WAL header tolerance (updating S13.7.5). On read-only opens (reads without write/import, `sync --status`, and `--no-db` writes), a WAL of 32 bytes or more whose magic is invalid, whose header checksum fails, or whose declared page size is not a power of two in `512..=65536` is ignored (treated as zero WAL frames, allowing a stale schema witness cookie when no extra indexes are present). Valid-header wrong WAL versions (`!= 3007000`), valid-power-of-two wrong page sizes, and broken WAL headers on writes without `--no-db` are still rejected.
  Cases: damaged_wal_*
- **S40.5** Private WAL snapshot on stale SHM (updating S13.7.5.1). For `--no-db` writes, `sync --status`, and fixed read-only opens (`--no-auto-import --no-auto-flush`), when `-shm` is present (and has a valid init mark 0 or 1, not 2+) but stale (blank, `is_init == 0`, mismatched page size/byte order/salts, `mx_frame` past WAL, or header-only WAL with `nBackfill > 0`), the reader scans committed WAL frames directly into a private snapshot and verifies full integrity across all tables and indexes (refusing older schemas). Missing `-shm` on `sync --status` beside both namespace files (S40.8), invalid init mark (`>= 2`), and stale `-shm` on non-`--no-db` writes with WAL frames are still rejected.
  Cases: damaged_shm_*
- **S40.6** B-tree page header cell-content start and `sqlite_master` interior separators (updating S13.7.4). On a page with zero cells, the cell-content-start header field is not checked; on a page with cells, the field must lie in `header_end + cells * 2 ..= usable`, and every cell pointer must lie in `header_end + cells * 2 .. usable` without requiring pointers `>= cell_content_start`. Interior table separator key monotonicity is skipped for `sqlite_master` (root page 1) while remaining enforced on data tables such as `issues`.
  Cases: damaged_btree_*
- **S40.7** Per-command unused tables and indexes, covering-index fallbacks, `--no-db` metadata fallback, and uncovered `sync --status` (updating S13.7.4 and S15.6). Commands only require the tables and indexes they actually query: read commands (`list`, `show`, `ready`, `blocked`, `comments`, `search`, `dep cycles`) do not require `dirty_issues` or its indexes, while `sync --status` reads `dirty_issues` or falls back to its covering index `sqlite_autoindex_dirty_issues_1`; non-quiet text `list` and `search` require `config` while JSON, CSV, and `-q` modes do not; unfiltered JSON `list` falls back to `sqlite_autoindex_labels_1` when `labels` is damaged, filtered JSON `list` and text `list --label` require `labels`, and text/CSV `list` without label filters does not require `labels`; `--no-db` checks `sync_merge_pending_v1`/`v2` when at least one of `metadata` or `idx_metadata_key` is readable (refusing under DISC-026 when both are damaged); `comments add` tolerates damaged `sqlite_autoindex_issues_1`/`idx_issues_status` without import and damaged `sqlite_autoindex_dependencies_1`/`idx_dependencies_issue` when no links exist; and `sync --status` omits `coverage` (setting `coverage_drift: false`) via `beads_rattle::sync::status_uncovered` when `issues` is damaged. Tables that ARE whole are still validated so non-damage mismatches (such as `config` prefix checks) remain unchanged.
  Cases: damaged_page_*
- **S40.8** A WAL with frames and no `-shm` (updating S40.5). The read-only opens of `br` (`sync --status`, a read with
  `--no-auto-import --no-auto-flush`) read a private snapshot of the WAL's frames then, as of a stale `-shm` (S40.5), and answer
  from it; a write with `--no-db` inspects the pending merge in it, and goes on. A snapshot of an older schema (below 19 in the
  main file's header) it doesn't read, and its engine refuses the live database, whose index only a writable open makes: `sync
  --status` fails as busy (recovery in progress), and the write with `--no-db` with that fault in its refusal of the inspection. The admission of the engine's namespace refuses the snapshot where both `beads.db-fsqlite-ns-gate` and
  `beads.db-fsqlite-ns-use` are there and the record in them names another file, as in a tracker that was copied (`unable to open
  database file`, `damaged_shm_gone_status_json`; S119.8). Where it names this file, or either is missing, as beside a tracker of an
  older `br`, the read answers. Another open (`list` without those options) refuses as before, because WAL
  frames may hold uncheckpointed changes (S13.7.5).
  Cases: damaged_unindexed_*
- **S40.9** The checks of the private snapshot (updating S40.8: a WAL of 32 bytes or more, without frames too, and no `-shm`).
  `br` copies the database with its WAL and `beads.db.fsqlite-migration-state`, and its engine's open of the copy runs a one-time
  pass where that marker isn't a JSON object with `last_upgrade_version` of 1 or more, `last_run_at` and `repairs_applied`: beside
  pages from 2 to the header's count that no tree of the schema takes, with its overflow pages, and that aren't on the list of free
  pages, or a count of free pages in the header above the list's length, it repairs the copy, and `br`'s witness of the copy refuses:
  `Private recovery changed database payload` and the copy's WAL, or the copy itself where the engine checkpointed its repair of
  pages that nothing takes: a WAL of 1,000 frames or more in the port, where the engine's own target lies between 750 and 1,500
  frames (the cases have none and 2,400). Its repair of the count it doesn't checkpoint, and that names the WAL. Beside a count
  below the list's length the pass changes nothing; it prints its line all the same,
  `fsqlite: applied migration repairs (took N.Ns). Original DB preserved at …/snapshot.db.pre-migration-bak`. Then `br`'s
  integrity check of the copy refuses each of the three (`Private WAL snapshot failed integrity validation`), beside a marker too.
  A write with `--no-db` refuses with one line, in its refusal of the inspection; `sync --status` and the read print a line, the
  warning `sync_merge_pending_unknown` of the first snapshot, four lines more of four more snapshots, and the last one's error.
  Each snapshot is a folder of its own in the folder for temporary files: `.tmp` and 6 letters or digits. Where it refuses, `sync
  --status` takes the write locks of the workspace and of the database family, whose files stay (`.write.lock` and
  `.br-db-write-<path-hash>.lock`), as beside every WAL without its index where it refuses; the read takes neither. Beside a
  WAL of its header alone and no namespace files the write with `--no-db` answers (`damaged_snapshot_whole_add_no_db`).
  Cases: damaged_snapshot_*
