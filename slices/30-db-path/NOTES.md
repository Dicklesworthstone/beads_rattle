# Notes on slice 30, `--db PATH` (round 2, rebased onto join-10)

## Summary
Implemented global `--db PATH` / `--db=PATH` across all commands of the port (`S49.1`–`S49.8`), answering all 3 prior `DISC-024` cases for `--db` (`cli_list_db_missing`, `cli_list_db_eq`, `odd_word_db`) and keeping existing refusal numbers where `br` would follow `_beads`/symlinked `.beads` (`DISC-020`), create/mutate SQLite (`DISC-059`, `DISC-018`), or emit an unported flat-`doctor` error report (`DISC-069`). No new `DISC-130`/`DISC-230` entries were needed. Planted bugs (Steps 6 & 9) are OFF ("not planted").

## Rebase onto join-10 (round 1 + slices 18, 19, 21, 24, 26)
Resolved all 9 conflict points listed in `slices/30-db-path/REBASE.md`, preserving both the other slices' additions and `--db` behavior:
1. `shell/src/examining.rt` (`prepare_flat`): kept both slice 24's `acquire_locks: bool` and our `db_override: Option<(PathBuf, PathBuf, bool)>`, plus slice 24's `db_snap` (`store::doctor::read_doctor_db`). Also wired optional `cli_db: Option<&Path>` into `prepare_for_migrate_plan` and `collect_for_explain`.
2. `shell/src/examining.rt` (`run_flat`): passed `true, db_override` to `prepare_flat`.
3. `shell/src/lib.rt` (`standing_of`): kept slice 21's `Option<(Standing, bool)>`, `store::Use::Status`, and `store::standing::standing_any`, taking `name: &str` from `standing`.
4. `shell/src/lib.rt` (`standing`): passed `name.as_str()` to `standing_of`.
5. `shell/src/lint.rt` (`More::Orphans`): combined our `if it.db.is_some()` branch with slice 18's TOON handling (`it.json || it.toon` and `crate::toon::print_plain`).
6 & 7. `shell/src/sifting.rt` (`run`): combined slice 21's `how` dispatch (`Use::ListFiltered`/`Use::List`/`Use::Search`/`Use::Ready`/`Use::Read`), slice 18's TOON mode, and slice 26's `load_layer` with our `dbpath::enter` + `dbpath::read_target_issues`.
8. `shell/src/store.rt` (`facts`): updated doc comment (`(or at an explicit path)`); `facts_fixed` already uses `db_file(name)`.
9. `shell/src/told.rt` (`More::DoctorExplain`): combined slice 24's live-workspace `doctordb::run_explain_in_workspace` with `dbpath::discover_doctor_beads_dir` and passed `cli_db` through to `collect_for_explain`.
- Additional join-10 integrations:
  - `shell/src/dbpath.rt` (`source_named`): upgraded to slice 21's `store::facts_fixed(name, how, is_fixed)` and `write::is_shut_to_import(name, file)`.
  - `shell/src/doctordb.rt` (`run_migrate_plan`, `run_explain_in_workspace`): threaded `cli_db: Option<&Path>`.
  - `shell/src/history.rt` (`run`): resolved `beads_dir` via `dbpath::discover_doctor_beads_dir` when `--db` is present.

## Step 1 & Step 2 findings (`br` 0.7.6 via `br-src/` and `./lane 30-db-path ask`)
- **CLI parsing (`src/cli/mod.rs`)**: `#[arg(long, global = true)] pub db: Option<PathBuf>`. Accepted before or after any command (`--db PATH` or `--db=PATH`). Duplicate at the same level fails with exit 2; root + subcommand accepts both and the later (subcommand) value wins. Empty `--db ""` / `--db=` fails with exit 2. Non-UTF-8 OS byte arguments are accepted (`odd_word_db`).
- **Workspace discovery (`src/config/mod.rs`)**:
  - `beads_dir_from_db_path(db_path)` finds the deepest path component named `.beads` or `_beads`. When present, that directory (validated `is_dir()`, redirects followed) IS `beads_dir` and overrides `BEADS_DIR`, `BD_DB`/`BD_DATABASE`/`BEADS_DB`, and linked-worktree redirection.
  - When `--db` has no `.beads`/`_beads` component (external DB such as `nowhere.db` or `other/ext.db`), `beads_dir` falls back to `BD_DB`/`BD_DATABASE`/`BEADS_DB` (if containing `.beads`), then `BEADS_DIR`, then walking up from CWD.
- **Path normalization & sibling JSONL (`ConfigPaths::resolve`)**:
  - `normalize_db_override_path`: canonicalizes existing files, else canonicalizes the parent directory and appends the filename (stripping trailing slashes such as `.beads/beads.db/`). Directories (`.beads`, `alt/.beads`) and nonexistent parent directories fail with exit 7 (both with and without `--no-db`).
  - Sibling JSONL: unless `BEADS_JSONL` or non-default `metadata.jsonl_export` overrides it, `jsonl_path` is `issues.jsonl` (or legacy `beads.jsonl`) in `db_path.parent()`. Hence `--db nowhere.db` reads `./issues.jsonl` in CWD (empty `[]` if absent), and `--db .beads/sub/my.db` reads `.beads/sub/issues.jsonl`.
  - CLI `--db` overrides `config.yaml`'s `db:`/`database:`, `BD_DB`/`BD_DATABASE`/`BEADS_DB`, and `metadata.json`'s `database`.
- **CWD-relative CLI input files**: `--file`, `--description-file`, `--from-file`, `--agent-context @file`, and `dep import` resolve relative paths against the caller's original CWD, not the target `.beads` workspace's parent.
- **Workspace-optional & `doctor` commands**:
  - `capabilities`, `schema`, `robot-docs guide`, and `--help`/`-h` ignore `--db` (exit 0 even on `--db missing/.beads/beads.db`).
  - `doctor` subcommands (`capabilities`, `robot-docs`, `explain`, `health`, `ls`) call `discover_optional_beads_dir_with_cli(cli)?` without normalizing the `--db` file itself (so `--db missing/.beads/beads.db` exits 7, while `--db alt/.beads` discovers `alt/.beads` and external `--db /nonexistent/beads.db` falls back to CWD `.beads`).
  - Flat `doctor` calls `discover_optional_beads_dir_with_cli(cli)?` and then `resolve_paths(&beads_dir, cli.db.as_ref())`; if `resolve_paths` fails, `br` renders a `DoctorReport` error with exit 1 (refused honestly by the port under `DISC-069`).
  - `orphans` calls `discover_optional_beads_dir_with_cli(cli)?` and exits 7 on an invalid explicit `--db`.
  - `vcs-status --db nowhere.db` exits 7 because sibling `./issues.jsonl` is outside `.beads/` without `--allow-external-jsonl`.

## Discrepancy & refusal accounting
- **Answered (`slices/30-db-path/answered.txt`)**: all 3 prior `DISC-024` `--db` cases (`cli_list_db_missing`, `cli_list_db_eq`, `odd_word_db`) — verified via `./lane 30-db-path diff` (`the same output`, exit 0 for all 3).
- **Agreed refusals (`slices/30-db-path/differences.tsv`)**:
  - `dbpath_underscore_beads_refused` -> `DISC-020` (`_beads` directory)
  - `dbpath_symlink_beads_refused` -> `DISC-020` (symlinked `.beads` directory)
  - `dbpath_wr_sync_import` -> `DISC-059` (`sync --import-only` without `--no-db` would create `alt/.beads/beads.db`; port refuses before acquiring lock files so no stray locks are left)
- **Not planted**: Step 6 and Step 9 are OFF.

## Files added
- `slices/30-db-path/prefix` (`dbpath_`)
- `slices/30-db-path/try.py`
- `slices/30-db-path/cases.py` (155 `dbpath_*` cases)
- `slices/30-db-path/answered.txt` (3 `DISC-024` cases)
- `slices/30-db-path/differences.tsv` (3 existing-number refusals: `DISC-020`, `DISC-059`)
- `slices/30-db-path/DISCREPANCIES.md` (empty)
- `slices/30-db-path/SPEC.md` (`S49.1`–`S49.8`)
- `slices/30-db-path/vectors.py` (150 equations)
- `slices/30-db-path/random.py`
- `slices/30-db-path/NOTES.md`
- `beads_rattle/specs/DbPath.antt`: `is_beads_name`, `trim_scan`, `trim_slashes`, `beads_scan`, `beads_dir_of`, `split_scan`, `split_parent_file`, `is_underscore_dir`, `classify`, `sibling_jsonl`
- `beads_rattle/src/dbpath.rt`: `#![total]` proved core implementing `DbPlace`, `PathParts`, `trim_slashes`, `beads_dir_of`, `split_parent_file`, `is_underscore_dir`, `classify`, `sibling_jsonl`
- `shell/src/dbpath.rt`: `Target`, `db_arg`, `enter`, `discover_doctor_beads_dir`, `resolve_doctor_db`, `db_name_of`, `is_absent_non_utf8_db`, `source_named`, `read_target_issues`

## Shared files changed (with every changed function)
- `alone/types.antt`: added stand-in types `dbpath-DbPlace` (`StandardDb`, `NamedDb`, `ExternalDb`, `DirDb`) and `dbpath-PathParts`
- `beads_rattle/specs/Lib.antt`: added `pub mod DbPath`
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsDbPath`
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.DbPath as dbpath` and loop invariants `dbpath-trim_scan`, `dbpath-beads_scan`, `dbpath-split_scan`
- `beads_rattle/src/lib.rt`: added `pub mod dbpath`
- `shell/src/line.rt`: added `Key::Db`; updated `global` (`"db"` -> `Key::Db`)
- `shell/src/store.rt`: added `db_file`, `is_folder_shut_path`, `is_no_file_path`; updated `is_there`, `is_hidden`, `is_shut`, `is_loose`, `opened`, `is_uncertified`, `is_of_one_format`, `is_unindexed`, `is_orphaned`, `is_unmakeable`, `is_database`, `facts`, `facts_fixed`
- `shell/src/write.rt`: updated `authority`, `is_fixed`, `beside`, `is_held`; added `is_file_lock_open_at`, `is_shut_to_a_read_at`, `is_unrenewable_at`
- `shell/src/setup.rt`: added `is_unloadable_db`, `is_set_up_otherwise_db`; updated `is_plain_metadata`, `is_refused_key`, `is_unloadable`, `is_set_up_otherwise`
- `shell/src/lib.rt`: added `mod dbpath`, `Asked.{db, derived_db}`, `enter_write`, `issues_with_target`; updated `asked`, `opened`, `standing_of`, `standing`, `flushing`, `query_source`, `issues`, `run`
- `shell/src/setting.rt`: updated `parse_opts` (`Key::Db`)
- `shell/src/saidlist.rt`: updated `run`
- `shell/src/sifting.rt`: updated `run`
- `shell/src/gate.rt`: updated `read_with_gates`, `run`
- `shell/src/epic.rt`: updated `run`
- `shell/src/links.rt`: updated `run_import`
- `shell/src/labels.rt`: updated `run`
- `shell/src/quickly.rt`: updated `run`
- `shell/src/later.rt`: updated `run`
- `shell/src/deleting.rt`: updated `run`
- `shell/src/changing.rt`: updated `run`
- `shell/src/asking.rt`: updated `run`
- `shell/src/auditing.rt`: updated `read_db_state`, `run_cap_exemptions`, `run_cap_mutate`, `run_audit_log`, `run_audit_summary`, `run_audit_record`, `run_audit_coord`, `run_audit_label`
- `shell/src/lint.rt`: updated `run`
- `shell/src/importing.rt`: updated `SyncFlags`, `parse_flags`, `run_import_only`, `run_reconcile`, `run_flush_force`, `run`
- `shell/src/told.rt`: replaced `doctor_env_blocked` with `has_non_utf8_env` + `has_doctor_override_env`; updated `check_doctor_prefix`, `run`
- `shell/src/examining.rt`: updated `DoctorFlags`, `parse_doctor_flags`, `run_health`, `run_ls`, `config_says_no_db`, `prepare_for_migrate_plan`, `prepare_flat`, `collect_for_explain`, `run_flat`, `run`
- `shell/src/doctordb.rt`: updated `run_migrate_plan`, `run_explain_in_workspace`
- `shell/src/history.rt`: updated `run`

## Gate results (verbatim last lines after final rebased edit)
- `cases`: `155 cases of the slice; 131 are answered by br` (exit 0; 18,681 in all)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 4, "declarations": 322, "not_admitted": 0, "left_to_the_build": [], "only_equations": 150, "stand_in_types": true, "seconds": 0.76, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `152 of 155 cases match the original (stderr not compared), and 3 are refused as agreed in DISC-020, DISC-059. 18526 others weren't asked` (`{"verdict": "PART", "passed": 152, "refused_as_agreed": 3, "failed": 0, "unclear": 0, "pending": 0, "cases": 155, "left_out": 18526, ...}`, exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 816, "2": 58, "1": 50, "7": 76}, "asked": {}, "differing": [], "refused": 8, "refused_cases": [55, 119, 245, 434, 465, 649, 657, 946], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 830, "7": 72, "2": 55, "1": 43}, "asked": {}, "differing": [], "refused": 4, "refused_cases": [300, 623, 943, 959], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `run-all`: `{"verdict": "FAIL", "passed": 17130, "refused_as_agreed": 1539, "failed": 12, "unclear": 0, "pending": 0, "cases": 18681, "left_out": 0, ...}` (exit 1) — **0 regressions from `30-db-path`**. All 12 failures are the exact 12 pre-existing `21-damaged` failures already in join-10 (none invoke `--db`):
  - `add_db_wal_cert_broken`, `db_list_wal_cert_broken_later`, `add_db_wal_cert_broken_later_write`, `sync_flush_state_wal_cert_broken` (`21-damaged`'s `is_torn_cert` in `store.rt`)
  - `sync_flush_db_indexed`, `sync_status_db_indexed`, `sync_status_db_indexed_json` (`21-damaged`'s `frames_for` / private WAL snapshot in `store.rt`)
  - `sync_flush_state_page_metadata`, `sync_flush_state_page_metadata_cell` (`21-damaged`'s `Use::Flush` / `Use::Without` in `write.rt` / `store.rt`)
  - `db_list_page_comments_issue_later` (`21-damaged`'s `Use::List` + `Use::Import`)
  - `sync_flush_db_bypassed_odd` (passes with exit 0 matching `br`, left in `DISC-027` without `slices/21-damaged/answered.txt`)
  - `fetched_ff_rich_json` (`21-damaged`'s `Use::Flush` in `write::locked`; `importing.rt` had zero diff from `round2a`)

## Open
- Flat `br doctor` with an explicit `--db` that fails `resolve_paths` (e.g., `--db alt/.beads` or `--db missing/nowhere.db` when a `.beads` workspace is discovered) catches the error in `br` and emits a `DoctorReport` error (`"metadata": "Failed to read metadata.json: ..."`) with exit 1; the port currently refuses those cases under `DISC-069` (exit 7, seen in the 8 and 4 refused cases of `random 1000 7` and `random 1000 42`).
- Writes (`create`, `update`, `close`, `reopen`, `comments add`, `dep add/remove/import`, `label add/remove/rename`, `q`, `defer`, `undefer`, `delete`, `epic close-eligible`, `sync --flush-only/--import-only/--reconcile`) with `--db` pointing to a non-standard database path (named custom DB inside `.beads/` or external DB outside `.beads/`) are refused because `br` writes/creates that custom SQLite file and sibling JSONL outside standard `.beads/beads.db` + `.beads/issues.jsonl` (`DISC-018`/`DISC-020`); standard `--db .../beads.db` inside any `.beads/` workspace (including another folder) works in full.
- `_beads` directories, symlinked `.beads` directories, and `.beads/redirect` chains under `--db` remain refused under `DISC-020`.
- `run-all` exited 1 solely due to the 12 pre-existing join-10 `21-damaged` failures listed above (0 failures caused by `30-db-path`; all 18,669 other cases including all 155 `dbpath_*` cases and all 3 answered `DISC-024` cases pass).
