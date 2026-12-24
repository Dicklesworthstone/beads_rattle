# Notes on slice 37-leftovers (round 2 — rebased onto join-26)

Prefix: `left_` (`slices/37-leftovers/prefix`).
Clauses: `S57.1`–`S57.7` (`slices/37-leftovers/SPEC.md`).
Not planted (steps 6 and 9 off by owner's order).

Scope: the 8 remaining last-of-their-number refused cases in the joined tree (`trees/37-leftovers/`):

1. `db_ready_link` (`DISC-022`, slice 20) — **left refused under `DISC-022`** (oracle `--no-db` injection discrepancy; line-by-line proof below and in `DISCREPANCIES.md`)
2. `add_db_version_18_lock_sync_read_write` (`DISC-022`, slice 20) + 5 `DISC-020` `lock_sync` cousins (`add_db_version_0_lock_sync_read_write`, `add_db_rich_aged_12_lock_sync_read_write`, `add_setup_lock_sync_{folder,read,none}`) — **answered** (all 6 pass in `run-all`, and all `add_setup_lock_sync_*` and `add_db_version_*_lock_sync_*` pass `dbafter` with 0 diffs; `add_setup_lock_sync_dead` is owned by `slices/22-setup/answered.txt`)
3. `tally_text_in_colors` (`DISC-034`, slice 00) — **left refused under `DISC-034` for slice 32** per coordinator instruction (`shell/src/tally.rt` and `beads_rattle/src/tally.rt` match `join-23`/`join-26`; removed from `answered.txt`, `cases.py`, `vectors.py`, `random.py`, `Leftovers.antt`, `leftovers.rt`, and `Invariants.antt`)
4. `labelled_q_prefix_wisp` (`DISC-029`, slice 28) — **answered** (passes in `run-all`)
5. `started_init_beads_dir_env` (`DISC-061`, slice 13) — **answered** (passes in `run-all`)
6. `started_init_beads_symlink` (`DISC-061`, slice 13) — **answered** (passes in `run-all`)
7. `examined_refuse_tty` (`DISC-069`, slice 24) — **answered** (matches live `br 0.7.6` byte-for-byte on identical `left_doc_tty_default` and 2,000/2,000 random runs; see `## Open` for the stale round-1 25-byte `ORACLE_WS` golden in `goldens.json`)
8. `edgenm_ctx_yaml_multiline` (`DISC-057`, slice 27) — **answered** (passes in `run-all`)

## Rebase onto `join-26` (modeling both Phase 3 auto-import error and Phase 5 `sync_shut`)

Resolved the conflict in `slices/37-leftovers/REBASE.md` (`shell/src/lib.rt` lines 876–879) keeping both slice 48's `doctordb::check_sync_lock_err()` error reporting and slice 37's Phase 5 `sync_shut` DB-only fallback:
- `shell/src/lib.rt` (`opened_from_inner`): removed the early `!it.no_db && !it.no_flush && !write::open_sync_lock()` refusal, and moved slice 48's `doctordb::check_sync_lock_err()` / `brerror::report(&e, it.err_json, false)` into Phase 3 auto-import (`!it.no_db && store::merge::is_importing(state, it.no_import) && !write::open_sync_lock()`, matching `br-src/src/main.rs:625-682`). Phase 5 (`finished` and partial close `done.status == 3`) keeps `sync_shut` -> `sqlwrite::apply_deferred_mutation` (matching `br-src/src/main.rs:1046-1100`).
- `shell/src/epic.rt` and `shell/src/links.rt`: wired the same `doctordb::check_sync_lock_err()` / `brerror::report(&e, it.err_json, false)` into Phase 3 auto-import (`store::merge::is_importing`).
- `shell/src/doctor_writes.rt` (`run_doctor_undo`): applied coordinator's hand fix for `examined_refuse_undo_missing` (`req_id == "latest" && !Path::new(".doctor/runs").is_dir()` -> `brerror::internal(b"doctor: no runs found in .doctor/runs/")`).
- Previous `join-23` rebase changes remain intact (`write::open_sync_lock()`, `quickly.rt` `LOCKED` + `_at` locks, `quick_create_sized` allowing `-wisp-`, `tally.rt` matching `join-23`, 11 entries in `answered.txt` with 0 overlaps).

## Why `db_ready_link` stays under `DISC-022` (line-by-line in `br-src/` and `legacy/oracle.py`)

- `br-src/src/storage/sqlite.rs:18056-18069` (`StableSchemaSource::open_optional`): calls `std::fs::symlink_metadata(path)` and returns `Err(BeadsError::SyncConflict)` (exit 7) whenever `initial_metadata.file_type().is_symlink() || !initial_metadata.is_file()`.
- `br-src/src/storage/sqlite.rs:18086-18098`: opens with `libc::O_NOFOLLOW | libc::O_CLOEXEC`, rejecting symlinks.
- `br-src/src/storage/sqlite.rs:18130-18145` (`StableSchemaSource::verify_path`): re-verifies `path_metadata.file_type().is_symlink()`.
- `legacy/oracle.py:62,330,397`: `WITHOUT_DATABASE = ("ready", "blocked")`; `no_db = clock is not None and not (args and args[0] not in WITHOUT_DATABASE)`. When capturing goldens on `["ready", "--json"]`, `oracle.py` injects `--no-db` for `br` (`br --no-db ready --json` -> exit 0, skipping SQLite), while invoking `--port` without `--no-db` (`beads ready --json`).
- Live probe proof (`left_db_ready_link_direct`: `["@bundle", "--json", "ready"]`, bypassing `args[0] in WITHOUT_DATABASE`): `br 0.7.6` exits 7, matching the port; when `--no-db` is passed (`left_db_ready_link_nodb`), both `br` and the port exit 0.

## Changed files and functions

### Specs (`beads_rattle/specs/`)
- `beads_rattle/specs/Lib.antt`: added `pub mod Leftovers`.
- `beads_rattle/specs/Quickly.antt`: updated `quick_create` and `quick_create_sized` (removed `-wisp-` rejection).
- `beads_rattle/specs/Starting.antt`: added `init_text_in`, `init_answer_in` (parameterized by display beads dir; kept `init_text` / `init_answer` intact).
- `beads_rattle/specs/ToonStart.antt`: added `style_prefix_hi` wired into `style_prefix` (style `9` `bold red` used by `doctor_rich`); added `init_head_segs_in`, `init_rich_in` (kept `init_head_segs` / `init_rich` intact).
- `beads_rattle/specs/Leftovers.antt` (new): S57.2 `pretty_json_at`, `pretty_json`, `split_lines_lf_acc`, `split_lines_lf`, `doctor_details_lines_segs`, `doctor_details_opt_segs`, `doctor_status_badge`, `doctor_status_style`, `doctor_msg_segs`, `doctor_check_segs`, `doctor_checks_segs`, `count_status`, `doctor_health_segs`, `doctor_counts_text`, `doctor_rich_segs`, `doctor_rich_no_workspace_segs`, `doctor_rich_no_workspace`, `doctor_rich`.

### Core (`beads_rattle/src/`)
- `beads_rattle/src/lib.rt`: added `pub mod leftovers;`.
- `beads_rattle/src/quickly.rt`: updated `quick_create` and `quick_create_sized` (removed `-wisp-` rejection).
- `beads_rattle/src/starting.rt`: added `init_text_in`, `init_answer_in` (`init_answer` delegates to `init_answer_in`).
- `beads_rattle/src/toon_start.rt`: added `style_prefix_hi`, `push_init_head_in`, `init_rich_in`; made `push_styled`, `push_repeat_byte`, `mk_seg`, `mk_seg_vec`, `render_panel` `pub`.
- `beads_rattle/src/examining.rt`: made `kept_checks`, `has_non_ok`, `add_check_anomalies`, `max_severity`, `severity_word`, `merged_details`, `no_workspace_check` `pub`.
- `beads_rattle/src/leftovers.rt` (new): `#![total]` proved implementation matching `Leftovers.antt` (`pretty_json`, `doctor_rich`, and helpers).

### Proofs (`beads_rattle/proofs/`)
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsLeftovers`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Leftovers as leftovers` and 5 loop invariants (`leftovers-pretty_json`, `leftovers-split_lines_lf`, `leftovers-push_doctor_details_lines`, `leftovers-push_doctor_checks`, `leftovers-count_status`). All functions in `leftovers.rt` prove automatically with no manual proof lemmas needed.

### Shell (`shell/src/`)
- `shell/src/lib.rt`: removed early `!write::open_sync_lock()` refusal in `opened_from_inner`; updated Phase 3 auto-import (`store::merge::is_importing`) to report `doctordb::check_sync_lock_err()` via `brerror::report(&e, it.err_json, false)` when `!write::open_sync_lock()`; updated `finished` and partial-close (`done.status == 3`) to check `sync_shut = !it.no_db && !it.no_flush && !write::open_sync_lock()` and commit via `sqlwrite::apply_deferred_mutation` without JSONL flush when `sync_shut` is true.
- `shell/src/epic.rt`: removed early `!write::open_sync_lock()` refusal and wired Phase 3 (`doctordb::check_sync_lock_err()`) and Phase 5 (`sync_shut`) through `write::open_sync_lock()`.
- `shell/src/links.rt`: removed early `!write::open_sync_lock()` refusal and wired Phase 3 (`doctordb::check_sync_lock_err()`) through `write::open_sync_lock()` (Phase 5 handled by `finished`).
- `shell/src/doctor_writes.rt`: applied coordinator's hand fix in `run_doctor_undo` for `examined_refuse_undo_missing`.
- `shell/src/quickly.rt`: restored `LOCKED` import; updated `run` to take the JSONL lock (`takes_file_at` / `file_locked_at` at `opened.jsonl`) and call `finished(..., None, &created.id, &created.out)` when `contains(b"-wisp-", &created.id) && !it.no_db`.
- `shell/src/starting.rt`: updated `run` (`init`) to honor trimmed non-empty `BEADS_DIR` (including explicit-only startup lock discovery), follow symlinks via `exists()`/`is_dir()`, emit canonicalized paths for JSON/TOON, and pass `display_beads` to `init_answer_in` and `init_rich_in`. `BEADS_CACHE_DIR` stays refused.
- `shell/src/examining.rt`: updated `run_flat` (`doctor`) to render Rich output via `beads_rattle::leftovers::doctor_rich(starting::is_rich_colored(), 80, &input)` on both no-workspace and workspace paths when `starting::is_tty_styled(f.no_color)` is true.
- `shell/src/changing.rt`: YAML 1.2 multiline plain, double-quoted, and single-quoted scalars in `--agent-context @file.yaml`.

### Slice files (`slices/37-leftovers/`)
- `prefix`: `left_`
- `cases.py`: 66 `left_*` cases covering the 6 answered leftover areas + `db_ready_link` parity checks (55 answered by `br`, 11 negative/error parity cases).
- `answered.txt`: 11 older cases answered (0 overlaps across all slices).
- `differences.tsv`: empty.
- `DISCREPANCIES.md`: line-by-line documentation of `db_ready_link` (`DISC-022`).
- `SPEC.md`: clauses `S57.1`–`S57.7`.
- `vectors.py`: 25 golden/unit equations in `VectorsLeftovers`.
- `random.py`: random case generator covering all answered areas.

## Gates (rebased onto `join-26`)

- `cases`: `66 cases of the slice; 55 are answered by br` (`66 captured, each 3 times with equal results; 20724 in all`, `[lane 37-leftovers cases: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 34, "declarations": 1950, "not_admitted": 0, "left_to_the_build": [], "only_equations": 25, "stand_in_types": true, "seconds": 0.62, "project": null}` (`[lane 37-leftovers spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 37-leftovers wait: exit 0]`)
- `run`: `66 of 66 cases match the original (stderr not compared). 20658 others weren't asked` (`{"verdict": "PART", "passed": 66, "refused_as_agreed": 0, "failed": 0, "unclear": 0, ...}`, `[lane 37-leftovers run: exit 0]`)
- `errors @slices/48-err-db/errors.txt`: `{"verdict": "PASS", "cases": 1214, "same": 1214, "differ": 0, "answered": 1214, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 0}` (`[lane 37-leftovers errors: exit 0]`)
- `dbafter add_setup_lock_ add_db_version_`: `{"cases": 236, "equal": 84, "differ": 152, "by_place": [["status 7 and 2", 71], ["the answer", 62], ["status 7 and 3", 14], ["config list", 5]]}` (`[lane 37-leftovers dbafter: exit 0]` — **0 diffs on any `lock_sync` case**)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 570, "1": 161, "7": 221, "66": 48}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 37-leftovers wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"66": 47, "0": 591, "1": 154, "7": 208}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 37-leftovers wait: exit 0]`)
- `run-all`: `20626 of 20724 cases match the original (stderr not compared), and 97 are refused as agreed in DISC-020, DISC-021, DISC-022, DISC-025, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-114` (`{"verdict": "FAIL", "passed": 20626, "refused_as_agreed": 97, "failed": 1, "unclear": 0, ...}` — 0 regressions: the sole failure is the stale round-1 `examined_refuse_tty` golden; `tally_text_in_colors` stays refused under `DISC-034`)

## Open

- **`examined_refuse_tty` stale round-1 golden (`ORACLE_WS` path length 25 vs 33)**:
  - `./lane 37-leftovers diff examined_refuse_tty` shows 100% byte-for-byte identity on every line except 8 spaces of panel right-padding on line 33 (`35 - 25 = 10` spaces vs `35 - 33 = 2` spaces). Both `br 0.7.6` and the port emit 2 spaces under current `ORACLE_WS=/var/tmp/beads-rattle` (verified on identical `left_doc_tty_default` and 2,000 random runs).
