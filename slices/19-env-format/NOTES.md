# Notes on slice 19, `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` for remaining commands

## Audit of open refusals in the joined tree (`trees/19-env-format/`)

Totals across `differences-base.tsv` and `slices/*/differences.tsv` after subtracting cases already in `slices/*/answered.txt` (slice 16 already answered 32 env-format cases across these five numbers):

- **DISC-021** (15 open -> **answered in part**: 1/1 env-TOON answered, 14 `@tty` remain):
  - Answered (1): `altered_create_file_toon` (`shell/src/changing.rt`).
  - Remaining (14 `@tty` rich/colored terminal cases): `add_tty`, `add_tty_no_color_empty`, `sync_status_tty`, `sync_flush_tty`, `close_tty`, `close_tty_next`, `create_tty`, `link_tty`, `unlink_tty`, `reopen_tty`, `altered_create_dry_tty`, `altered_create_file_tty`, `fetched_imp_nodb_force_tty`, `fetched_ff_clean_tty`.
- **DISC-041** (13 open -> **answered in part**: 5/5 TOON answered, 8 `@tty` remain):
  - Answered (5): `setting_where_toon`, `setting_version_toon`, `setting_info_whats_new_toon`, `setting_info_toon`, `setting_cfg_schema_fmt_toon` (`shell/src/setting.rt`).
  - Remaining (8 `@tty` rich/colored terminal cases): `setting_where_tty`, `setting_version_tty`, `setting_info_thanks_tty`, `setting_info_tty`, `setting_cfg_list_tty`, `setting_cfg_get_tty`, `setting_cfg_set_tty`, `setting_cfg_del_tty`.
- **DISC-044** (10 open -> **answered in part**: 5/5 env-TOON answered, 5 `@tty` remain):
  - Answered (5): `gated_list_toon_text`, `gated_list_toon_default_text`, `gated_epic_status_toon_text`, `gated_epic_close_toon_text`, `gated_epic_close_dry_toon_text` (`shell/src/gate.rt`, `shell/src/epic.rt`).
  - Remaining (5 `@tty` rich/colored terminal cases): `gated_list_tty_text`, `gated_epic_status_tty_text`, `gated_epic_close_tty_text`, `gated_epic_close_dry_tty_text`, `gated_epic_close_none_tty_text`.
- **DISC-049** (7 open -> **answered in part**: 4/4 env-TOON answered, 3 `@tty` remain):
  - Answered (4): `linted_lint_text_toon`, `linted_orphans_text_toon`, `linted_changelog_text_toon`, `linted_vcs_text_toon` (`shell/src/lint.rt`).
  - Remaining (3 `@tty` rich/colored terminal cases): `linted_lint_text_tty`, `linted_orphans_text_tty`, `linted_changelog_text_tty`.
- **DISC-051** (17 open -> **answered in part**: 8/8 env-TOON answered, 9 `@tty` remain):
  - Answered (8): `labelled_ll_toon`, `labelled_la_toon`, `labelled_lren_toon`, `labelled_q_toon`, `labelled_q_toon_def`, `labelled_def_toon`, `labelled_undef_toon`, `labelled_del_toon` (`shell/src/labels.rt`, `shell/src/quickly.rt`, `shell/src/later.rt`, `shell/src/deleting.rt`).
  - Remaining (9 `@tty` rich/colored terminal cases): `labelled_ll_tty`, `labelled_ll_issue_tty`, `labelled_la_tty`, `labelled_lr_tty`, `labelled_lren_tty`, `labelled_q_tty`, `labelled_def_tty`, `labelled_undef_tty`, `labelled_del_tty`.

**What is left across all 5 numbers**: 39 `@tty` colored/rich terminal cases (0 env-format/TOON cases left). Answering those would require porting `rich_rust` ANSI color styling, Unicode box/panel framing, and terminal-width wrapping (which `BRIEF.md` explicitly notes the port refuses).

## Probed behavior (`slices/19-env-format/try.py`, `./lane 19-env-format ask`)

All 65 probes against `br 0.7.6` confirmed:
1. **`create -f FILE`**: `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` prints TOON of the JSON array (including `--dry-run` and `@tty`); `--silent` overrides both env `toon` and env `json` (prints raw ID); `-q` suppresses env `toon`/`json` (empty stdout).
2. **`where`, `version`, `info` (`--whats-new`/`--thanks`)**: env `toon` prints `toon::print_plain` of JSON (including on `@tty`); `version --short` always prints `0.7.6\n` even under env `toon`; `-q` suppresses env `toon`.
3. **`config schema`**: `br` passes `Some(format)` (default `Text`) to `resolve_output_format_basic_with_outer_mode`, so bare `@BR_OUTPUT_FORMAT=toon config schema` stays plain text, `config schema --format toon` prints TOON (even with `-q`, `@tty`, or `@BR_OUTPUT_FORMAT=json -q`), and `@BR_OUTPUT_FORMAT=json config schema --format toon` (without `-q`) prints JSON.
4. **`config path/list/get/set/delete`**: `br` checks only `ctx.is_json()` and `ctx.is_rich()` (no `ctx.is_toon()`), so under `BR_OUTPUT_FORMAT=toon` (including on `@tty`) they print plain text (not TOON and not rich colors).
5. **`gate list`, `epic status`, `epic close-eligible`**: env `toon` prints TOON (including `--dry-run`, `--no-db`, zero eligible epics, and `@tty`); `-q` suppresses env `toon`; `--robot` on `gate list` overrides env `toon` to JSON.
6. **`lint`, `orphans`, `changelog`, `vcs-status`**: env `toon` prints TOON (including on `@tty`); `lint` exits 0 in TOON/JSON even with warnings and exits 1 with empty stdout on `@BR_OUTPUT_FORMAT=toon lint -q`; `orphans --fix` refuses under env `toon`; `--robot` on `orphans`/`changelog`/`vcs-status` overrides env `toon` to JSON. Note: `br vcs-status` in JSON/TOON prints wall-clock `duration_ms` (`Instant::now()`), which varies (`4..15` ms) whenever the target parent exists and can occasionally hit `1` ms even for `path_unavailable`.
7. **`label list/add/remove/rename`, `q`, `defer`, `undefer`, `delete`**: env `toon` prints TOON (including `delete --dry-run` and `@tty`); `-q` suppresses both env `toon` and env `json`; `--robot` on `defer`/`undefer` overrides env `toon` to JSON.

## Changed files and functions

No new core modules were needed; all commands reuse slice 16's proved `beads_rattle::toon` and `shell/src/toon.rt`.

- `beads_rattle/proofs/Lib.antt`: registered `pub mod VectorsEnvFormat` under `-- modules of slice 19: env-format`.
- `shell/src/lib.rt` (`finished`): added `&& !out.is_empty()` to `if it.toon && !it.new.silent && !out.is_empty()` so failed `create --file` calls passing `&[]` do not print spurious TOON before failing with exit 7.
- `shell/src/changing.rt` (`run` — `create --file` branch): removed `setup::is_in_another_format()` refusal, added `!it.toon` to color check, passed `it.json || it.toon` to both `import_create` calls (main + wisp check).
- `shell/src/setting.rt` (`run_version`, `run_where`, `run_info`, `run_config_schema`): wired `OutMode::Toon` -> `crate::toon::print_plain(...)` and `fmt == "toon"` in `run_config_schema`, keeping `OutMode::Rich` refused under `DISC_041`.
- `shell/src/gate.rt` (`run` — `GateList`): dropped `setup::is_in_another_format()`, added `!it.toon` to color check, passed `it.json || it.toon` to `gate_list`, printed `OutMode::Toon` via `crate::toon::print_plain(&listed.out)`.
- `shell/src/epic.rt` (`is_shown_otherwise`, `run`): dropped `setup::is_in_another_format()`, added `toon: bool` guard to `is_shown_otherwise`, passed `it.json || it.toon` and printed via `crate::toon::print_plain(...)` in `EpicStatus` and all three paths of `EpicCloseEligible` (`dry_run && no_db`, `dry_run`, write + wisp check).
- `shell/src/lint.rt` (`run` — `Lint`, `Orphans`, `Changelog`, `VcsStatus`): dropped `setup::is_in_another_format()`, added `!it.toon` to color checks, updated `orphans --fix` guard to `fix && (it.json || it.toon || it.quiet)`, passed `it.json || it.toon` and printed via `crate::toon::print_plain(...)` when `it.toon`.
- `shell/src/labels.rt` (`is_shown_otherwise`, `run`): dropped `setup::is_in_another_format()`, added `toon: bool` guard to `is_shown_otherwise`, passed `it.json || it.toon` to `list`, `rename`, `change` (+ wisp checks), and printed `list` via `crate::toon::print_plain(&out)` when `it.toon`.
- `shell/src/quickly.rt` (`run`): dropped `setup::is_in_another_format()`, added `!it.toon` to color check, passed `it.json || it.toon` to `create` (+ wisp checks).
- `shell/src/later.rt` (`run`): dropped `setup::is_in_another_format()`, added `!it.toon` to color check, passed `it.json || it.toon` to `defer` and `undefer` (+ wisp checks).
- `shell/src/deleting.rt` (`run`): dropped `setup::is_in_another_format()`, added `!it.toon` to color check, passed `it.json || it.toon` to `delete` (+ wisp check), and updated DISC-052 `events_removed` guard to `is_hard && (it.json || it.toon) && !is_dry && !done.deleted.is_empty()`.
- New slice files in `slices/19-env-format/`: `prefix`, `answered.txt` (23 newly answered cases), `differences.tsv` (empty), `DISCREPANCIES.md` (empty), `SPEC.md` (`S38.1`..`S38.5`), `cases.py` (94 cases), `vectors.py` (`VectorsEnvFormat`, 48 equations), `random.py`, `try.py`, `NOTES.md`.

## Gates

- `cases`: `94 cases of the slice; 92 are answered by br` (`94 captured, each 3 times with equal results; 17839 in all`) [exit 0]
- `clauses`: `17839 cases, 17839 named by a clause` [exit 0]
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 35, "declarations": 1968, "not_admitted": 0, "left_to_the_build": [], "only_equations": 48, "stand_in_types": true, "seconds": 1.26, "project": null}` [exit 0]
- `build`: `BUILT AND PROVED: bazel build //... exit 0` [exit 0]
- `run`: `94 of 94 cases match the original (stderr not compared). 17745 others weren't asked` (`{"verdict": "PART", "passed": 94, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 94, "left_out": 17745, "stderr": false, ...}`) [exit 0]
- `diff` (all 23 cases in `slices/19-env-format/answered.txt`): 23/23 `golden: exit 0   port: exit 0, says ''` / `the same output` [exit 0]
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 744, "7": 254, "1": 2}, "asked": {}, "differing": [], "refused": 5, "refused_cases": [416, 464, 549, 938, 972], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` [exit 0]
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 283, "0": 715, "1": 2}, "asked": {}, "differing": [], "refused": 1, "refused_cases": [133], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` [exit 0]
- `plant`: not planted (off by owner's order).
- `run-all`: off by owner's order.

## Pre-existing issues surfaced by random differential testing (outside slice 19)

None of the following affect `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` (stdout matched `br` byte-for-byte on every one); noted for future slices / base maintenance, and avoided in `slices/19-env-format/random.py`:

1. **`create -f` with empty markdown + `--no-db` (slice 11)**: even under `--json`, `br` does not create `.beads/.br-jsonl-write-<path-hash>.lock` when 0 issues are imported under `--no-db`, while `shell/src/changing.rt` calls `opened(&mut it, None)` eagerly and leaves that lock file.
2. **`create -f` with valid earlier task + later tombstone parent (slice 11)**: `br` persists created issues (`.beads/.br_history/`) before exiting 7 on dropped edges, while `import_create` rejects the tombstone parent before writing `.br_history/`.
3. **`config list` when `layer.runtime` has both YAML `prefix:`/`issue-prefix:` and JSONL-detected `issue_prefix:` (slice 04 / `br` itself)**: `br-src/src/config/mod.rs` (`get_value`) iterates Rust's `HashMap` `layer.runtime`, yielding non-deterministic `Computed values: prefix:` across runs of `br`.
4. **`delete` soft-delete (slice 09)**: (a) when a wisp has a dependency on a deleted issue, `soft_file` preserves the untouched raw wisp line from `lines_of(text)`; (b) when deleting both a living issue and an already-tombstone issue that has an incoming dependency from the first, `kept_tomb_line_for` rewrites the already-tombstone issue's `updated_at` based on pre-delete `has_incoming`, whereas `br` already removed that edge when deleting the first issue.

## OPEN

None. Zero agreed refusals in slice 19 (`slices/19-env-format/differences.tsv` and `slices/19-env-format/DISCREPANCIES.md` are empty). All 23 open env-format/TOON refusals across DISC-021, DISC-041, DISC-044, DISC-049, and DISC-051 are answered and verified identical to `br 0.7.6`; the remaining 39 open cases under those five numbers are all `@tty` rich/colored terminal cases.
