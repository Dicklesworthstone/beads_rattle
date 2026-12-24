# Notes on slice 65-review-filters (`revfilt_`, round 2 review of slices 03, 29, and 34)

- Round-2 adversarial review of slices `03-list-options` (S23), `29-filters` (S48), and `34-rare-options` (S54): the filters, sorts, pagination, Unicode folding, `.beads/policy.yaml` rules, and TTY/text/CSV/JSON/TOON rendering of `list`, `ready`, `search`, and `blocked`.
- Not planted (round-2 rule). `run-all` is ON.
- **Total differences found and fixed**: **41** distinct failing cases across **9** real bug groups (**40** of the initial 275 `revfilt_*` cases failed on unmodified `join-31` baseline `run`, plus **1** additional real bug discovered by `random 1000 7` case 865 on rich TTY with `@COLUMNS=100`, locked down by 5 new `revfilt_tty_cols_*` cases -> **280** `revfilt_*` cases total, 259 answered by `br`, 21 errors; **0** refusals added).

## Baseline Differences Found & Fixed (9 Bug Groups, 41 Discrepancies)

1. **Bug A — `search` non-ASCII query + `--sort title` / `-r` (4 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_sort_search_uni_title_{json,txt,rev_json,rev_txt}`.
   - Cause: `br-src/src/cli/commands/search.rs` sets `needs_post_query_ordering = true` for `!query.is_ascii()`, sorting `--sort title` via Unicode `to_lowercase()`, whereas `beads_rattle/src/sifting.rt` (`sift_search_items`) only enabled Unicode title sort on `has_client_filters(query)`.
   - Fix: threaded `uni_title = has_client_filters(query) || !all_within(0, 127, asked)` through `sift_search_items`, `search_found`, `search_text_found`, and `search_csv_found`.

2. **Bug B — `search` non-ASCII query huge `--limit`/`--offset` bounds (3 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_lim_search_uni_{max_json,huge_off_json,huge_off_txt}`.
   - Cause: `br` clears SQL `limit`/`offset` for non-ASCII search queries and paginates in Rust `usize`, accepting `limit`/`offset` up to `u64::MAX`, whereas `beads_rattle/src/sifting.rt` (`is_good_search_query`) and `beads_rattle/src/search.rt` (`is_good_question`) rejected `>= 2^63 - 1` / `>= 2^63`.
   - Fix: exempted `!all_within(0, 127, asked)` in `is_good_search_query` and `is_good_question`.

3. **Bug C — `.beads/policy.yaml` ignored in `sifting.rt`, incomplete in `saidlist.rt`, and stale ASCII/case checks in `setup_more.rt` (12 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_st_pol_{txt,tty,csv,sift_json,sift_txt,uni_status_json,uni_type_json}` (7), `revfilt_par_pol_ready_{prio_json,prio_txt,tty,brief_json}` (4), `revfilt_par_pol_strict_bad_sift` (1).
   - Cause: `shell/src/sifting.rt` never called `setup::load_policy()`; `shell/src/saidlist.rt` passed `pol.statuses` only to JSON `list` (not text, CSV, or TTY); `beads_rattle/src/setup_more.rt` (`is_good_filter_with`) kept leftover `are_plain` checks rejecting non-ASCII `--status`/`--type` and `are_states_with` did not Unicode-lowercase `extra`.
   - Fix: added `is_state_in_extra` (using `uni_lower`), removed `are_plain` from `is_good_filter_with`, added `list_with_statuses`, `list_text_with_statuses`, `list_csv_with_statuses`, `ready_with_prefix_statuses`, `ready_text_with_prefix_statuses` (treating non-default ready status groups as restrictive in empty text messages), and wired `setup::load_policy()` + `validate_ready_status_group` into `shell/src/sifting.rt` and `shell/src/saidlist.rt`.

4. **Bug D — `search` TTY untrimmed query, missing `"showing "` title, missing stdout truncation note, and ASCII-only highlight/context snippets (6 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_tty_search_{trunc_rich,trunc_plain,trim_rich,trim_plain,uni_ctx_rich,uni_hl_rich}`.
   - Cause: `shell/src/sifting.rt` and `shell/src/saidlist.rt` passed untrimmed `asked.as_bytes()` to `search_rich`/`search_plain_tty`; `beads_rattle/src/panels.rt` omitted `"showing "` from `search_rich` title and omitted stdout truncation notes when `has_more` is true, and matched highlight/snippet text using ASCII bytes and byte radius 32 instead of Unicode simple case folding (`edge_table::fold_one`), Unicode whitespace normalization (`norm_ws_utf8`), and character-index radius 32.
   - Fix: passed `&trimmed(asked.as_bytes())` in both shell files; updated `panels.rt` with UTF-8 simple-fold helpers (`utf8_step`, `utf8_cp_at`, `ci_match_len_go`, `ci_match_len`, `char_count_utf8`, `drop_chars_utf8`, `take_chars_utf8`, `find_ci_char_pos`, `norm_ws_utf8`), `search_more_note`, `search_rich_title`, `search_rich_hidden`, and updated `highlight_segs_go`/`highlight_segs`/`snippet_around`/`id_match_fallback`/`push_row_cell_context`/`search_plain_tty`/`search_rich` (with explicit AnTT proofs in `proofs/Panels.antt`).

5. **Bug E — `blocked` rich TTY count, external blocker ID truncation, and validation skip (4 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_tty_blocked_{lim_rich,filt_lim_rich,noblock_badp_rich,ext_det_rich}`.
   - Cause: `blocked_rich` printed truncated `elems.len()` instead of pre-limit `nat_field(b"total", &parts)`; `push_blocked_detail_rows` called `strip_blocker_suffix` on already-stripped JSON `blocked_by` items (chopping `:cap` off `external:proj:cap`); `shell/src/sifting.rt` set `query.json = true` for rich TTY `blocked`, skipping `--priority`/`--type` validation when no blockers exist.
   - Fix: used `nat_field(b"total", &parts)` in `blocked_rich`, removed redundant `strip_blocker_suffix` in `push_blocked_detail_rows`, and stopped setting `query.json = true` on rich TTY `blocked` in `shell/src/sifting.rt`.

6. **Bug F — Non-TTY `blocked --detailed` dropped missing/external blockers (4 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_tty_blocked_ext_det_{txt,sift_txt}`, `revfilt_tty_blocked_cols_det_wrap_txt`, `revfilt_db_blocked_nodb_det_txt`.
   - Cause: `beads_rattle/src/saidlist.rt` (`push_blocked_detail_one`) returned early when a blocker ID was not in `issues`, whereas `br` prints `    • <blocker_ref> (not found)\n`. (Note: non-TTY `blocked --wrap` with `@COLUMNS=45` matched `br` with width 80 because `br` uses `OutputContext::width()`, which ignores `COLUMNS`.)
   - Fix: added `push_blocked_detail_missing` in `beads_rattle/src/saidlist.rt` and called it when `issues.len() <= at` (updated `specs/SaidList.antt` and `proofs/SaidList.antt`).

7. **Bug G — `ready --parent`/`--epic` ignored JSONL-inferred default prefix (2 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_par_infer_pfx_{json,txt}`.
   - Cause: `shell/src/sifting.rt` fell back straight to `"br"` when `.beads/config.yaml` omitted `issue_prefix`, whereas `br` infers the prefix from the first non-tombstone issue in `.beads/issues.jsonl`.
   - Fix: exported `beads_rattle::setting::first_jsonl_prefix_text` and used it as fallback before `"br"` in `shell/src/sifting.rt`.

8. **Bug H — `list` huge `--limit` SQL bounds across JSON, text, CSV, and TTY (5 baseline failures)**:
   - Unmodified `join-31` failed: `revfilt_lim_list_{st_huge_json,st_max_txt,def_huge_off0_json}`, `revfilt_tty_list_{st_max_rich,def_max_rich}`.
   - Cause: `br` clears SQL `limit` for unfiltered default-visible structured scans (`offset == 0 && limit >= 96`, JSON/TOON only), fails in SQL for filtered JSON `limit >= 2^63` and non-client-filtered text/CSV/TTY `limit >= 2^63 - 1` (`+1` probe); `listing.rt`, `setup_more.rt`, `saidlist.rt`, and TTY paths in `shell/src/{sifting,saidlist}.rt` did not match these bounds.
   - Fix: added `is_default_scan_filter` in `listing.rt` and `is_default_visible_structured_scan` in `sifting.rt`, enforced `< 2^63` (JSON) / `< 2^63 - 1` (text/CSV/TTY) in `listing.rt`, `setup_more.rt`, `saidlist.rt`, `sifting.rt`, `filters.rt`, and shell TTY branches.

9. **Bug I — Rich TTY `OutputContext::width()` vs plain TTY `terminal_width()` under `COLUMNS` (1 failure caught by `random 1000 7` case 865, plus 5 new deterministic `revfilt_tty_cols_*` cases)**:
   - `random 1000 7` case 865 (`["@bundle", "@tty", "@COLUMNS=100", "list", ... "--long", ...]`) rendered 93 columns wide in `br` vs 100 columns in our port.
   - Cause: in `br`, `OutputContext::width()` (`rich_rust::terminal::get_terminal_width()`) reads `TIOCGWINSZ` (80 on the standard 24x80 PTY) and **ignores `COLUMNS`**, whereas `format::text::terminal_width()` reads `COLUMNS` first for plain TTY `list`/`ready`/`search` and styled `list --tree`/`--pretty`. `shell/src/panels.rt` passed `tty.width` (reading `COLUMNS`) to both.
   - Fix: added `panels::rich_width() -> u64` (`80`) in `shell/src/panels.rt` and passed it to `list_rich`, `ready_rich`, `search_rich`, and `blocked_rich` in `shell/src/sifting.rt` and `shell/src/saidlist.rt` while keeping `tty.width` for plain TTY and styled `--tree`/`--pretty`.

## Older Clauses Found Wrong or Missing (Updated in `slices/65-review-filters/SPEC.md`)
- **S22.1 / S22.4 / S22.6 / S22.7**: Missing `list` text/CSV SQL limit bound `< 2^63 - 1` and `.beads/policy.yaml` status support; missing non-TTY `blocked --detailed` `(not found)` rendering for external/missing blockers; missing `search` non-ASCII Rust pagination bound up to `u64::MAX`.
- **S23.4 / S23.5 / S23.7 / S23.8 / S23.9**: Missing `.beads/policy.yaml` `workflow.statuses` and `workflow.status_groups.ready` across S23 options; missing `list` unfiltered default-visible structured scan exception (`limit >= 96`, `offset == 0`); missing JSONL-inferred default prefix for `ready --parent`/`--epic`; missing rich TTY `blocked` filter validation on empty blockers; missing `search` non-ASCII Unicode `--sort title` and `u64::MAX` pagination.
- **S41.4**: Incomplete coverage of `.beads/policy.yaml` statuses and ready status groups across text/CSV/TTY/S23 options and Unicode status/type values.
- **S48.2 / S48.4 / S48.5**: Missing `.beads/policy.yaml` integration, text/TTY `limit < 2^63 - 1` enforcement, JSONL-inferred prefix in `ready`, non-default ready group restrictive empty message, and `blocked --detailed` `(not found)` / `OutputContext::width()` behavior.
- **S52.1 / S52.5**: Conflated `OutputContext::width()` (ignores `COLUMNS`, uses `TIOCGWINSZ` / 80) with `terminal_width()` (honors `COLUMNS`); missed `search` TTY trimmed query, `"showing "` title prefix, stdout truncation note, and Unicode highlight/context snippets; missed `blocked_rich` pre-limit `total`, unstripped external blocker IDs, and empty-blocker validation.

## Changed Shared Files and Functions
- `beads_rattle/src/listing.rt`, `specs/Listing.antt`: `is_default_scan_filter`, `list_page`.
- `beads_rattle/src/search.rt`, `specs/Search.antt`: `is_good_question`.
- `beads_rattle/src/setting.rt`: made `first_jsonl_prefix_text` `pub`.
- `beads_rattle/src/setup_more.rt`, `specs/SetupMore.antt`: `is_state_in_extra`, `are_states_with` (`pub`), `is_good_filter_with`, `list_page_with`, `is_ready_in` (`pub`), `is_default_ready_group` (`pub`).
- `beads_rattle/src/saidlist.rt`, `specs/SaidList.antt`, `proofs/SaidList.antt`: `list_text_page`, `list_csv_page`, `push_blocked_detail_missing`, `push_blocked_detail_one`, `push_blocked_details`, `push_blocked_detail_block`.
- `beads_rattle/src/sifting.rt`, `specs/Sifting.antt`, `proofs/Sifting.antt`: `is_default_visible_structured_scan`, `is_good_list_query_with`, `list_page`, `list_with_statuses`, `is_good_search_query`, `sift_search_items`, `search_found`, `search_page`, `is_ready_sifted_in`, `sift_ready_items_in`, `ready_page_with_statuses`, `ready_with_prefix_statuses`.
- `beads_rattle/src/filters.rt`, `specs/Filters.antt`, `proofs/Filters.antt`: `is_good_list_text_query_with`, `list_text_page`, `list_text_with_statuses`, `list_csv_page`, `list_csv_with_statuses`, `search_text_found`, `search_text_page`, `search_csv_found`, `search_csv_page`, `ready_text_page_with_statuses`, `ready_text_with_prefix_statuses`.
- `beads_rattle/src/panels.rt`, `specs/Panels.antt`, `proofs/Panels.antt`: `utf8_step`, `utf8_cp_at`, `add_step_u64`, `u64_to_usize`, `ci_match_len_go`, `ci_match_len`, `char_count_utf8`, `drop_chars_utf8`, `take_chars_utf8`, `find_ci_char_pos`, `push_plain_if`, `highlight_segs_go`, `highlight_segs`, `norm_ws_utf8`, `norm_ws`, `snippet_around`, `id_match_fallback`, `push_row_cell_context`, `search_more_note`, `search_plain_tty`, `search_rich_title`, `search_rich_hidden`, `search_rich`, `push_blocked_detail_rows`, `blocked_rich`.
- `beads_rattle/proofs/Invariants.antt`, `beads_rattle/proofs/Lib.antt`: loop invariants and exports for `VectorsRevFilt` and new/updated proofs in `Sifting`, `Filters`, `Panels`.
- `shell/src/panels.rt`: `rich_width`.
- `shell/src/sifting.rt`: policy loading/validation (`list`/`ready`), JSONL prefix inference (`ready`), TTY text SQL limit checks (`list`), trimmed query (`search`), rich TTY width (`panels::rich_width()`), removed `query.json = true` on rich TTY `blocked`.
- `shell/src/saidlist.rt`: `filter_to_query`, policy status support for `list` text/CSV/TTY, TTY text SQL limit check (`list`), trimmed query (`search`), rich TTY width (`panels::rich_width()`).

## Gate Results (Final)
- `cases`: `280 cases of the slice; 259 are answered by br` (`21429 in all`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 35, "declarations": 2211, "not_admitted": 0, "left_to_the_build": [], "only_equations": 220, "stand_in_types": true, "seconds": 1.03, "project": null}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `280 of 280 cases match the original (stderr not compared). 21149 others weren't asked` (`verdict: PART, passed: 280, refused_as_agreed: 0, failed: 0`)
- `run-all`: `21390 of 21429 cases match the original (stderr not compared), and 35 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` (`failed: 4` — **only** the 4 pre-existing `join-31` `syncr_merge_*` cases from slice 50's `closed_at` fallback that the joiner explicitly instructed not to touch: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`; 0 failures of ours)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 434, "0": 559, "2": 7}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 439, "0": 556, "2": 5}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}`

## OPEN
- None.
