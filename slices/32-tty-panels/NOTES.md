# Slice 32-tty-panels NOTES (Rebased onto `join-25`)

## Goal
Match `br` 0.7.6 terminal rich output (`rich_rust 0.2.3`: ANSI colors, panels, tables, trees, progress bars, semantic prefixes, and `crossterm` inline colors) on `join-25` (`join-21` plus slices 38, 39, 42, 43, 45, 46) across:
- **77 answered older cases** in `slices/32-tty-panels/answered.txt`:
  - 65 original `_tty` cases across `DISC-021`, `DISC-035`, `DISC-037`, `DISC-041`, `DISC-044`, `DISC-045`, `DISC-048`, `DISC-049`, `DISC-051`, `DISC-054`, and `DISC-114`
  - 4 coordinator-assigned non-TTY colored cases: `tally_text_in_colors` (`DISC-034`), `astext_show_disp_color_yaml`, `astext_show_disp_color_env`, `astext_show_disp_color_env_dumb_upper` (`DISC-035`)
  - 4 slice-29 filter `_tty` cases (`DISC-037`): `filt_list_tty_asn`, `filt_search_tty_status`, `filt_ready_tty_asn`, `filt_blocked_tty_type` (wired in `shell/src/sifting.rt`)
  - 4 new `join-25` `_tty` cases answered byte-for-byte on rebase: `rarew_cex_tty`, `rarew_cren_tty`, `rarew_crev_group_tty` (slice 35 `DISC-054`), and `syncr_merge_both_tty_ok` (slice 39 `DISC-021`)
- **137 `ttyp_*` cases** in `slices/32-tty-panels/cases.py` (133 answered byte-for-byte + 4 agreed `DISC-041` refusals in `slices/32-tty-panels/differences.tsv`), including 28 terminal write/DB/sync/delete/gate/capacity/query cases.
- **Randomized `@tty` parity tests** in `slices/32-tty-panels/random.py` covering all 11 DISCs, `@TERM=unknown`/`@TERM=DUMB`/`@TERM=dumb`, `@NO_COLOR=`/`@NO_COLOR=1`, `--no-color`, and `display.color: false`.

## `join-25` Rebase Summary (6 `REBASE.md` Points + Slice 22/35/39/42/45 Integration)
All `beads_rattle/` specs, sources, and proofs joined cleanly onto `join-25` without conflicts. All 6 `REBASE.md` points and adjacent `join-25` slice interactions in `shell/src/` were resolved while keeping every other slice's additions intact:
1. **`shell/src/lib.rt` (REBASE #1 & #2)**:
   - Restored `let tty = panels::tty_info(it.no_color); let is_rich = !it.json && !it.toon && !it.env_toon && !it.quiet && tty.is_rich;` in `closing`, upgrading multi-ID `issues_close_bypass` output via `upgrade_semantic_plain` when `is_rich`.
   - Passed `it.no_color` beside `jpath.as_str()` (slice 22) in `flushing` -> `dbwrite::run_flush_only`.
2. **`shell/src/dbwrite.rt` (Slices 22, 35, 39, 45)**:
   - Wired `no_color: bool` into `run_flush_only` (forwarding to `run_flush_only_ex`) and `run_flush_only_ex` beside `manifest: bool` (slice 39) and `jpath: &str` (slice 22).
   - Moved `let torn_wal = jsonlerr::detect_torn_wal(no_db);` (slice 45) from the `run_flush_only` wrapper into `run_flush_only_ex` before `let Some(workspace)` where it is used.
   - Added a `DISC-041` rich-TTY guard at the top of `run_flush_only_ex` for `--manifest` (which embeds `<folder>` inside an 80-col rich panel).
   - Removed the stale `DISC-054` rich-TTY refusal left in `run_capacity_mutate` (slice 35) and passed `it.no_color || has_no_color` to `panels::tty_info`, answering `ttyp_cap_exempt_tty` and `rarew_{cex,cren,crev_group}_tty`.
3. **`shell/src/syncrest.rt` & `shell/src/importing.rt` (Slice 39)**:
   - Added `no_color: bool` to `syncrest::run_merge_full` (matching `importing.rt`), replaced its blanket `DISC-021` refusal with a targeted `DISC-021` guard only when `tty.is_rich && !collisions.is_empty()` (before disk writes), and rendered `beads_rattle::panels::sync_merge_rich` on rich TTY (answering `syncr_merge_both_tty_ok`).
   - Added a `DISC-021` rich-TTY guard in `importing.rt` before `syncrest::run_import_skip_invalid` (whose salvage warnings print workspace backup paths in rich mode).
4. **`shell/src/quickly.rt` (REBASE #3 & #4, Slice 22)**:
   - Updated `let structured = it.json || it.toon || is_rich;` while preserving slice 22's `quick_create_sized`, `create`, and both `wisp` checks.
5. **`shell/src/saidlist.rt` (REBASE #5, Slice 22)**:
   - In `Level::Ready`, preserved slice 22's `is_default` + `beads_rattle::setup_more::{ready_with_statuses, ready_text_with_statuses}` while dispatching `ready_rich` / `ready_plain_tty` (delegating empty `"[]\n"` to text).
6. **`shell/src/saidshow.rt` (REBASE #6, Slices 22 & 42)**:
   - Preserved slice 22's `effective_no_db` (`show_no_db` / `show_no_db_text`) and slice 42's `inherit` (`show_text_prefixes`) across both `tty.is_rich` (`show_rich` with per-issue inherited prefixes) and non-rich colored text (`show_plain_colored`).
7. **`shell/src/doctor_writes.rt` (Slice 38)**:
   - Audited: only invoked from `examining.rt` after `examining.rt:4692`'s `DISC-069`/`DISC-070` rich-TTY refusal.

## Write-Command Terminal Audit Against `br-src`
Every write command reaching `shell/src/lib.rt` (`is_write || Flush || Standing`) and all write handlers in `shell/src/` either render `br`'s exact panel/semantic output or keep refusing with a DISC number:
- **Rich panel / semantic output**: `comments add` (`comment_added_rich`), `close` single/multi/partial (`upgrade_semantic_plain` + stdout `rich_warning`), `create` / `create --ephemeral` / `--dry-run` / `-f` (`upgrade_semantic_plain`), `dep add` / `dep remove` (`dep_add_rich` / `dep_remove_rich`), `dep import` (`upgrade_semantic_plain`), `reopen` (`reopen_rich`), `sync --status` (`sync_status_rich` with `coverage_drift`), `sync --flush-only` (all 4 export sites via `emit_flush_export` / `sync_flush_rich` with `cleared_dirty`), `sync --import-only` (5 non-shortcut sites via `sync_import_rich` with 32-row `prefix_renames`), `sync --merge` (`sync_merge_rich` with `Notes:` tree in both `dbwrite.rt` and `syncrest.rt`), `delete` soft/hard/purge (`delete_rich` / `upgrade_semantic_plain`), `epic close-eligible` (`epic_close_rich`), `q` (`quick_create_rich`), `defer`/`undefer` (`defer_rich`/`undefer_rich`), `label add/remove/rename` (`label_action_rich`/`label_rename_rich`), `gate report` (`upgrade_semantic_plain`), `capacity exempt/renew/revoke` (`upgrade_semantic_plain`), `query save`/`delete` (`query_save_rich`/`query_delete_rich`), `config delete` (`config_delete_rich`).
- **Plain text on TTY in `br`**: `update` (non-policy), `sync --reconcile`, `sync --witness`, `sync --migrate-source-repo-path`, `audit record`/`coordination`/`label`.
- **Handled by slice 31**: `init`, `agents`, `history`.
- **Refused on rich TTY with DISC number**: `where`/`info`/`config set`/`sync --flush-only --manifest` (`DISC-041`), non-empty git `orphans` (`DISC-049`), `sync --import-only --skip-invalid-records` and `sync --merge` with collisions (`DISC-021`), `doctor` writes (`DISC-069`/`DISC-070`).

## Process Notes
- Planted bugs: **not planted** (owner order 21:27: `PLANT IS OFF`).
- All proof obligations in `beads_rattle` discharge under `#![total]` with zero `axiom`, `unsafe`, `sorry`, `#[trusted]`, or `#[partial]` in `beads_rattle`.
- `panels-changelog_rich-returns` congruence proof in `beads_rattle/proofs/Panels.antt` (exported in `beads_rattle/proofs/Lib.antt`) discharges deterministically on `join-25`.

## Gate Results (`join-25`, Final After Last Edit)
- `cases`: `137 cases of the slice; 137 are answered by br` (`[lane 32-tty-panels wait: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 54, "declarations": 3843, "not_admitted": 0, "left_to_the_build": [], "only_equations": 84, "stand_in_types": true, "seconds": 0.88, "project": null}` (`[lane 32-tty-panels spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 32-tty-panels wait: exit 0]`)
- `run`: `133 of 137 cases match the original (stderr not compared), and 4 are refused as agreed in DISC-041. 20566 others weren't asked` (`{"verdict": "PART", "passed": 133, "refused_as_agreed": 4, "failed": 0, "unclear": 0, "pending": 0, "cases": 137, "left_out": 20566, "stderr": false, ...}`, `[lane 32-tty-panels run: exit 0]`)
- `run-all`: `20628 of 20703 cases match the original (stderr not compared), and 75 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-026, DISC-029, DISC-041, DISC-057, DISC-061, DISC-069` (`{"verdict": "PASS", "passed": 20628, "refused_as_agreed": 75, "failed": 0, "unclear": 0, "pending": 0, "cases": 20703, "left_out": 0, "stderr": false, ...}`, `[lane 32-tty-panels wait: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 965, "7": 12, "5": 19, "1": 4}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 32-tty-panels wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 967, "5": 20, "7": 9, "1": 2, "2": 2}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 32-tty-panels wait: exit 0]`)
- `dbafter ttyp_`: `{"cases": 61, "equal": 57, "differ": 4, "by_place": [["list --json", 4]]}` (`[lane 32-tty-panels dbafter: exit 0]`). Improved from 54/61 on `join-18` to 57/61 on `join-25` (0 slice-32 regressions; remaining 4 diffs are pre-existing non-slice-32 `join-25` behaviors: `ttyp_create_plain`, `ttyp_sync_imp_rename_tty`, `ttyp_close_partial_tty`, `ttyp_create_eph_tty`).

## OPEN
- **`DISC-041` path-dependent panels (`where`, `info`, `config set`, `sync --flush-only --manifest`)**: `where_rich`, `info_rich`, and `config_set_rich` are implemented and proved in `beads_rattle::panels`, but remain refused under `DISC-041` on rich TTY because `oracle.py` substitutes `<folder>` after 80-col panel padding/truncation and `ORACLE_WS` path lengths differ across golden capture and runs.
- **`DISC-021` rich salvage / merge-collision warnings**: `sync --import-only --skip-invalid-records` and `sync --merge` with ID collisions remain refused on rich TTY under `DISC-021`.
- **`DISC-049` non-empty git `orphans` on rich TTY**: Empty `orphans` renders `orphans_empty_rich`; non-empty git `orphans` on rich TTY remains refused under `DISC-049`.
- **`@COLUMNS=<n>`**: Rejected by `oracle.py`'s env allowlist; TTY cases run at default 80 columns. Core renderers accept arbitrary `width: u64`.
