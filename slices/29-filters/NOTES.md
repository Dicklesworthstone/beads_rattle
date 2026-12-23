# Notes on slice 29-filters (round 2, rebased onto join-10: slices 18, 19, 21, 24, 26)

Prefix: `filt_`.
Module: `Filters` (`beads_rattle/specs/Filters.antt`, `beads_rattle/src/filters.rt`, `beads_rattle/proofs/Filters.antt`).
Clauses: `S48.1`–`S48.6` in `slices/29-filters/SPEC.md`.
Numbers: `DISC-024` (filter option refusals on `list`, `ready`, `search`, `blocked`, `count`, `stale`; `--db` is slice 30's). No new discrepancies introduced (`slices/29-filters/DISCREPANCIES.md` is empty).

## Audit of joined tree (`trees/29-filters/`)

Inspected `br-src/src/cli/mod.rs` (`ListArgs`, `SearchArgs`, `ReadyArgs`, `BlockedArgs`, `CountArgs`, `StaleArgs`), `shell/src/line.rt`, `shell/src/line/more.rt`, `shell/src/saidlist.rt`, `shell/src/sifting.rt`, `shell/src/counting.rt`, `shell/src/lib.rt`, and `shell/src/toon.rt`:

1. **`count` and `stale`** (`shell/src/counting.rt`, slice 07 + slice 18):
   - All 15 options of `CountArgs` and both options of `StaleArgs` are already parsed in `line/more.rt` and answered in `counting.rt` across JSON, TOON, and text (`@tty` is `DISC-048`). No `Key::Refused` filter options remain.
2. **`list`, `search`, `ready`, `blocked`**:
   - Every option in `ListArgs` (28 fields), `SearchArgs`, `ReadyArgs` (18 fields), and `BlockedArgs` (9 fields) is already parsed in `shell/src/line.rt` with all short flags and conflicts.
   - (`--created-after`/`--before`, `--updated-*`, `--closed-*`, `--no-labels`, `--has-*`, `--mol-type` do not exist in `br 0.7.6` `src/cli/mod.rs`.)
   - Before slice 29, `shell/src/sifting.rt` handled slice-03 options only for JSON, TOON (added by slice 18), and `-q` silent text/CSV, refusing Text and CSV output with any slice-03 filter/sort/offset/fields/brief option under `DISC-024`.
   - Slice 29 answers Text and CSV output for every filter/sort/offset/fields/brief option of `list`, `search`, `ready`, and `blocked`, harmonized on top of:
     - **Slice 18 (`18-toon-reads`)**: unified format resolution (`resolve_format` with `toon::env_format()`), streamed `toon::print_list` vs `toon::print(&out, show_stats)`, and `shell/src/saidlist.rt` forwarding `BR_OUTPUT_FORMAT=json` + `--fields` (`aslist_env_list_json_fields`, already listed in `slices/18-toon-reads/answered.txt`).
     - **Slice 21 (`21-damaged`)**: granular `store::Use` selection (`ListText`/`ListTextLabel`/`ListFiltered`/`List`, `SearchText`/`Search`, `Ready`).
     - **Slice 26 (`26-edge-text`)**: full Unicode 17.0 case folding (`DISC-039`), `regex` simple case folding for non-ASCII `search` queries (`DISC-016`), full `unicode-width 0.2.2` truncation for `blocked --wrap` (`DISC-038`), and `ready --parent`/`--epic` partial-ID resolution with configured `issue_prefix` (`ready_text_with_prefix` + `load_layer`) and full startup-layer actor resolution (`DISC-040`).

## Rebase onto join-10 (`REBASE.md`)

All 7 conflict points from `slices/29-filters/REBASE.md` were integrated cleanly while preserving all joined round-2 behaviors:
1. `beads_rattle/src/sifting.rt`: exported `pub fn resolved_parent` and `pub fn is_good_ready_with` (replacing old `is_good_ready_query` from before slice 26).
2. `shell/src/saidlist.rt`: already returns `None` for `effective == Format::Json && fields.is_some()` (from slice 18); no extra change needed.
3–7. `shell/src/sifting.rt`: unified `resolve_format` / `is_struct` / `DISC-037` terminal guard, deduplicated `toon` import and `show_stats` / `is_toon` handling, preserved slice 21's `store::Use` selection across all formats (`ListText`, `ListTextLabel`, `ListFiltered`, `List`, `SearchText`, `Search`, `Ready`), preserved slice 26's `load_layer` / `default_prefix` / actor resolution, passed `json: is_struct` for `List`/`Search`/`Blocked`, and dispatched `Ready` Text/CSV to `ready_text(&default_prefix, clock, &query, &text)`.

## Files added and changed

### New files
- `beads_rattle/specs/Filters.antt` — S48 spec (`is_good_list_text_query`, `list_text_page`, `list_text`, `list_csv_page`, `list_csv`, `search_text_of`, `search_text_found`, `search_text_page`, `search_text`, `search_csv_found`, `search_csv_page`, `search_csv`, `is_ready_restrictive`, `ready_text_filtered`, `ready_text_page_with`, `ready_text_page`, `ready_text_with_prefix`, `ready_text`, `blocked_text_page`, `blocked_text`).
- `beads_rattle/src/filters.rt` — `#![total]` proved core matching `Filters.antt` (`list_text`, `list_csv`, `search_text`, `search_csv`, `ready_text_with_prefix`, `ready_text`, `blocked_text` and helpers).
- `beads_rattle/proofs/Filters.antt` — 6 `sorted-*-requires-clause-placed` proof answers (including `filters-ready_text_page_with-sorted-requires-clause-placed`) + 4 byte-append proof answers (`filters-push_search_head-returns`, `filters-push_hidden_note-returns`, `filters-push_more_note-returns`, `filters-ready_text_filtered-returns-else-len-ge1`).
- `slices/29-filters/{prefix,try.py,cases.py,differences.tsv,answered.txt,DISCREPANCIES.md,SPEC.md,vectors.py,random.py,NOTES.md}`.

### Existing files changed in place
- `beads_rattle/specs/Lib.antt`: added `pub mod Filters` under `-- modules of slice 29: filters`.
- `beads_rattle/src/lib.rt`: added `pub mod filters;` under `// modules of slice 29: filters`.
- `beads_rattle/src/sifting.rt`: changed visibility `fn` → `pub fn` (no logic changes) on `any_terminal_state`, `asks_all_trimmed`, `count_sift_hidden`, `has_client_filters`, `has_non_ascii_title`, `has_priority_token`, `is_good_blocked_query`, `is_good_ready_with`, `is_good_search_query`, `is_opt_ascii`, `is_priority_filter`, `is_sort_key`, `is_title_sort`, `is_valid_prio_bound`, `items_after`, `items_first`, `parent_family`, `parent_root`, `resolved_parent`, `sift_blocked_items`, `sift_list_items`, `sift_ready_items`, `sift_search_items`.
- `beads_rattle/src/saidlist.rt`: changed visibility `fn` → `pub fn` (no logic changes) on `picked`, `push_plain_rows`, `list_text_of`, `csv_page`, `has_active`, `ready_text_of`, `blocked_text_of`.
- `beads_rattle/proofs/Sifting.antt`: changed visibility to `pub` (no proof changes) on `sift-list-placed`, `sift-search-placed`, `sift-ready-placed`, `sift-blocked-placed`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod Filters`, `pub mod VectorsFilters`, and exported the 10 proof answers from `Filters` above `pub ruleset default_tactic`.
- `shell/src/sifting.rt` (`explicit_in`, `resolve_format`, `run`): unified format resolution across JSON/TOON/Text/CSV, added `--long`/`--pretty`/`--tree`/`--detailed`/`--wrap` capture and `DISC-037` terminal check, preserved slice 18 TOON + slice 21 `store::Use` + slice 26 `load_layer`/`default_prefix`/actor resolution, and dispatched Text/CSV to `beads_rattle::filters::{list_text,list_csv,search_text,search_csv,ready_text_with_prefix,blocked_text}`.
- `tool/src/main.rt` (`main`): passed the 6 `beads_rattle::filters::*` core functions (`ready_text_with_prefix` for `ready_text`) into `shell::sifting::run`.

## Discrepancy & `answered.txt` disposition
- **`DISC-024` (partial — filter portion answered in full)**:
  - Answered in full for all filter, sort, offset, fields, and brief options of `list`, `search`, `ready`, `blocked`, `count`, and `stale` across JSON, TOON, text, and CSV.
  - `aslist_env_list_json_fields` is already listed in `slices/18-toon-reads/answered.txt` in join-10, so `slices/29-filters/answered.txt` is empty.
  - Remaining `DISC-024` cases in `differences-base.tsv` are out of scope for slice 29: `--db` (`cli_list_db_missing`, `cli_list_db_eq`, `odd_word_db` — slice 30's) and `cli_command_alias_unported`.
- **Agreed refusals in `slices/29-filters/differences.tsv` (4 cases)**:
  - Only the 4 `@tty` terminal-text cases remain refused under `DISC-037`: `filt_list_tty_asn`, `filt_search_tty_status`, `filt_ready_tty_asn`, `filt_blocked_tty_type`.
  - The 4 Unicode/partial-ID cases (`filt_list_desc_wide_txt`, `filt_search_status_wide_txt`, `filt_ready_parent_part_txt`, `filt_blocked_wrap_wide_txt`) are now answered identically to `br` on top of slice 26.

## Planted bugs
- Not planted (`plant` is off by owner order / round 2 rules).

## Open
(none)

## Gates (rebased onto join-10)
- `cases`: `148 cases of the slice; 137 are answered by br` (`148 captured, each 3 times with equal results; 18674 in all`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 30, "declarations": 1579, "not_admitted": 0, "left_to_the_build": [], "only_equations": 137, "stand_in_types": true, "seconds": 9.23, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `144 of 148 cases match the original (stderr not compared), and 4 are refused as agreed in DISC-037. 18526 others weren't asked`
- `run-all`: `17119 of 18674 cases match the original (stderr not compared), and 1543 are refused as agreed in ...` (`{"verdict": "FAIL", "passed": 17119, "refused_as_agreed": 1543, "failed": 12, "unclear": 0, "pending": 0, "cases": 18674, "left_out": 0, ...}`) — all 12 failures are the pre-existing slice-21 cases in the joined base (`add_db_wal_cert_broken`, `db_list_wal_cert_broken_later`, `add_db_wal_cert_broken_later_write`, `db_list_page_comments_issue_later`, `sync_flush_db_bypassed_odd`, `sync_flush_db_indexed`, `sync_status_db_indexed`, `sync_status_db_indexed_json`, `sync_flush_state_wal_cert_broken`, `sync_flush_state_page_metadata`, `sync_flush_state_page_metadata_cell`, `fetched_ff_rich_json`), with 0 failures from slice 29.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 636, "1": 123, "7": 236, "2": 5}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 609, "1": 111, "7": 276, "2": 4}, "asked": {}, "differing": [], "refused": 1, "refused_cases": [234], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (case 234 is a truncated/spoiled JSONL input under `DISC-002`).
