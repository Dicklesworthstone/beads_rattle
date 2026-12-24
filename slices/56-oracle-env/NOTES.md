# Slice 56-oracle-env — Notes

Round 2 slice (`56-oracle-env`, prefix `oenv_`, clauses `S77.1`–`S77.9`, rebased onto `join-32`, not planted).
Covers the 9 environment variables previously blocked by `legacy/oracle.py` (`slices/42-env-keys/NOTES.md`, part B):
`TZ`, `COLUMNS`, `XDG_CACHE_HOME`, `HOME`, `PATH`, `TMPDIR`, `GIT_CONFIG_SYSTEM`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`.

Per coordinator instruction, `legacy/oracle.py` was updated by the coordinator (added the 9 names to `ENVIRONMENT`, `@HOME=REL` with `~/` bundle placement inside the case folder) and not edited by this slice.

---

## Core & Shell Changes

### Proved `#![total]` Core (`beads_rattle::oenv`, `Oenv.antt`, `Invariants.antt`, `types.antt`)
- `alone/types.antt`: added `oenv-TzTransition`, `oenv-PosixRule`, `oenv-PosixTz`, `oenv-ZoneInfo`.
- `beads_rattle/specs/Oenv.antt` & `beads_rattle/src/oenv.rt` (registered in `specs/Lib.antt`, `src/lib.rt`, `proofs/Invariants.antt`, `proofs/Lib.antt` with `VectorsOenv`):
  1. **TZif v1/v2/v3 + POSIX TZ resolver (`S77.1`)**: `parse_tzif`, `parse_posix_tz`, `zone_from_posix`, `utc_offset_at`, `resolve_local_timestamp`, `is_local_date_form`. Resolves calendar `YYYY-MM-DD` (09:00 local) and keywords (`today` 17:00 local, `yesterday`/`tomorrow`/`next-week`/`nextweek` 09:00 local) using IANA TZif transition tables and POSIX DST rules (`Mm.w.d[/time]`, `Jn`, `n`). Ambiguous fall-back times pick the smaller UTC offset / later UTC instant (`max_opt_nat` / `find_latest_utc`, matching `chrono 0.4.45`'s `MappedLocalTime::Ambiguous` first variant in `tz_info/timezone.rs` & `tz_info/rule.rs`), and nonexistent spring-forward gap times shift forward by one hour.
  2. **COLUMNS terminal width & plain-TTY title truncation (`S77.2`)**: `parse_columns_terminal` (trimmed positive decimal with optional leading `+`), `truncate_tty_text`.
  3. **`GIT_CONFIG_NOSYSTEM` boolean parser (`S77.9`)**: `parse_git_env_bool` matching Git's `git_env_bool` (`""` -> `Some(false)`, case-insensitive `true`/`yes`/`on`/`false`/`no`/`off`, signed ASCII integers -> `Some(nonzero)`, anything else -> `None`).

### Thin Shell Fixes & Join-32 Rebase Integration
- `shell/src/zone.rt`: restored full TZif/POSIX timezone resolver (`load_zone`, `resolve_local_date`, `resolve_texts_dates`), superseding `DISC-068`.
- `shell/src/lib.rt`: wired `zone::resolve_texts_dates` into `create`/`update`; added `if it.no_db && command != Command::Show && !write::is_tmpdir_writable()` on the inline `--no-db` read path so `list`/`ready`/`blocked`/`search` with `--no-db --json` fail with exit 7 when `$TMPDIR` is missing, non-directory, or unwritable (while `show --no-db` stays unaffected).
- `shell/src/lint.rt` (`REBASE.md` point 1): merged `zone::resolve_local_date` for `changelog --since` on top of slice 32's `is_rich` / `panels::changelog_rich` output.
- `shell/src/panels.rt`, `shell/src/saidlist.rt`, `shell/src/sifting.rt`, `shell/src/asking.rt` (`REBASE.md` points 2–4):
  - Kept slice 32's full Rich + plain TTY rendering and cleared `answered.txt` (slice 32 already answered `aslist_tty_list_nocolor`).
  - Split Rich `tty.width` (`80`, matching `rich_rust::Console::width()` reading PTY `TIOCGWINSZ` and ignoring `$COLUMNS`) from `panels::term_width()` (delegating to proved `beads_rattle::oenv::parse_columns_terminal` for `$COLUMNS` else `80`), passing `term_w` to `list_tree_styled`, `list_blocks_styled`, `list_plain_tty`, `list_plain_colored`, `ready_plain_tty`, and `search_plain_tty` while keeping `tty.width` (80) for Rich tables and panels (`init`, `history list`, Rich `list`/`ready`/`blocked`/`search`, `show`, `changelog`, etc.).
- `shell/src/changing.rt`, `shell/src/later.rt`, `shell/src/dbwrite.rt`: wired local-date timezone resolution into `create --file`, `defer --until`, and `capacity --expires`.
- `shell/src/setup.rt`: fixed `home_files()` to join with `PathBuf::from(&home)` so empty `HOME=""` resolves relative paths instead of root `/`.
- `shell/src/examining.rt`: updated `check_multiple_br_in_path` to iterate `env::split_paths(&path_var)`.
- `shell/src/doctordb.rt`: fixed `has_sqlite3_on_path` to return `false` when `PATH` is empty.
- `shell/src/write.rt`, `shell/src/auditing.rt`, `shell/src/dbwrite.rt`, `shell/src/dbpath.rt`: added `write::is_tmpdir_writable()` check for `--no-db` reads (excluding `Use::Show`) and `--no-db` writes (after `.br-db-write-*.lock`, before `.br-jsonl-write-*.lock`), with `locked_workspace_and_db` for non-`--no-db` callers.
- `shell/src/gitread.rt`: added `has_git_on_path()` to all 6 Git entry points; added `write::is_tmpdir_writable()` -> `probe_failed` before `has_git_on_path()` -> `git_unavailable` in `vcs-status`; fixed `load_effective_config` to resolve relative `GIT_CONFIG_SYSTEM`/`GIT_CONFIG_GLOBAL` against `work_tree`, enforce `parse_git_env_bool` (`probe_failed` on invalid `GIT_CONFIG_NOSYSTEM`), guard empty `HOME=""`, and remove dead `GIT_CONFIG_COUNT`.

---

## Empirical Findings & Case Hygiene
- **DST ambiguity (`oenv_tz_create_dst_ambig_json`)**: `chrono 0.4.45` (`tz_info/timezone.rs:251-255` and `tz_info/rule.rs:266-270`) constructs `MappedLocalTime::Ambiguous(smaller_ut_offset, larger_ut_offset)` without swapping in `from_local_datetime`, so `br`'s `LocalResult::Ambiguous(dt, _)` selects the smaller UTC offset (later UTC instant). Caught by `VectorsOenv` during `lane spec` and matched in `Oenv.antt` / `oenv.rt`.
- **Non-deterministic outputs excluded from deterministic goldens**:
  - `doctor --json` with a poisoned startup cache prints the full path `startup-<sha256>.json` hashing the per-run temp directory; tested via text mode (`oenv_xdg_doc_file_text`, `oenv_xdg_doc_dir000_text`, `oenv_xdg_doc_ok_text`, `oenv_xdg_doc_empty_fallback`, `oenv_xdg_doc_override_br`, `oenv_home_doc_cache_file`, `oenv_tmp_doc_cache_file`).
  - `vcs-status --json` emits wall-clock `"duration_ms"`; tested via text mode across all `oenv_path_vcs_*`, `oenv_tmp_vcs_*`, and `oenv_gcfg_*` cases.
- **`@in=sub` + `@HOME=myhome`**: because `oracle.py` leaves `HOME` as the relative string `myhome` and places `~/` bundle entries under `os.path.join(place, inside, HOME)`, `oenv_home_cfg_set_outside` and `oenv_home_cfg_del_outside` (and `random.py`) use `~/.config/beads/config.yaml`.
- **`dbafter oenv_`**: `{"cases": 56, "equal": 54, "differ": 2, "by_place": [["config list", 2]]}` — all 54 `TZ`/`HOME`/`TMPDIR`/`XDG_CACHE_HOME` write cases match; the 2 differences are `oenv_col_init_tty_panel_40` and `oenv_col_init_tty_panel_120` (pre-existing `init` default prefix `br` vs directory name `sub` in `starting.rt`).

---

## Final Gate Results (on `join-32`)
- `cases`: `127 captured, each 3 times with equal results; 21887 in all` (`127 cases of the slice; 118 are answered by br`, `exit 0`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 24, "declarations": 1240, "not_admitted": 0, "left_to_the_build": [], "only_equations": 39, "stand_in_types": true, "seconds": 1.44, "project": null}` (`39 equations in VectorsOenv`, `exit 0`)
- `spec-all`: `{"verdict": "ADMITTED", "status": 0, "modules": 135, "declarations": 15455, "not_admitted": 0, ...}` (`4311 vectors`, `exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (all 54 functions in `oenv.rt` proved automatically with zero manual proof files)
- `run`: `127 of 127 cases match the original (stderr not compared). 21760 others weren't asked` (`{"verdict": "PART", "passed": 127, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 127, "left_out": 21760, "stderr": false}`, `exit 0`)
- `run-all`: `21854 of 21887 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041` (`{"verdict": "FAIL", "passed": 21854, "refused_as_agreed": 24, "failed": 9, "unclear": 0, "pending": 0, "cases": 21887, "left_out": 0, "stderr": false}` — the 9 failures are exclusively the 9 known base `join-32` `sync --merge` tombstone cases noted by the joiner: `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`; 0 failures from slice 56)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"1": 166, "0": 780, "7": 54}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 49, "0": 771, "1": 180}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false}` (`exit 0`)

## OPEN
None.
