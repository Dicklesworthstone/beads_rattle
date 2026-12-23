
## S49. Global `--db PATH`

`--db PATH` overrides the SQLite database path for every command of the port, matching `br` 0.7.6 (`src/cli/mod.rs`, `src/config/mod.rs`).

- **S49.1** Placement, spelling, repetition, and `--help` precedence: `--db PATH` and `--db=PATH` are accepted before or after any command.
  Passing `--db` twice at the same command level is wrong use (status 2); passing it once at root and once after the command is accepted and
  the later value wins. An empty value (`--db=`, `--db ""`) or missing value is wrong use (status 2). A non-UTF-8 `--db` value is accepted
  by clap's `PathBuf` parser (`odd_word_db`) and resolved by its raw Unix bytes. `--help`/`-h` wins before workspace or database lookup.
  Cases: dbpath_before_*, dbpath_after_*, dbpath_twice_*, dbpath_empty_*, dbpath_missing_value, dbpath_with_help_bad_db
- **S49.2** Workspace derivation from `--db` path shapes: scanning ancestors from deepest to shallowest (`DbPath.beads_dir_of`), if a
  component is `.beads` (or `_beads`), that ancestor is the `.beads` workspace directory, allowing relative paths, `./`, `..`, another folder's
  `.beads/beads.db` (even with no `.beads` in CWD), trailing slashes (`.beads/beads.db/`), symlinked parent folders (`sym/.beads/beads.db`),
  and bare `beads.db` when already inside `.beads/`. Missing `.beads` directories, non-existent absolute parents, `--db .beads` (directory as
  database, with or without `--no-db`), and `.beads/redirect` mismatches fail (status 7). `_beads` and symlinked `.beads` directories stay
  refused under DISC-020.
  Cases: dbpath_dot_slash, dbpath_dotdot_from_sub, dbpath_sub_dotdot, dbpath_alt_beads_list, dbpath_alt_no_root_beads, dbpath_alt_from_sub, dbpath_trailing_slash, dbpath_symlink_parent, dbpath_in_beads_dir_bare, dbpath_missing_beads_dir, dbpath_db_is_beads_dir, dbpath_db_is_beads_dir_nodb, dbpath_abs_missing, dbpath_abs_missing_beads, dbpath_underscore_beads_refused, dbpath_symlink_beads_refused, dbpath_redirect_in_alt
- **S49.3** Named database inside `.beads/` (`DbPlace::Named`): when `--db` resolves to `<beads_dir>/<name>` with `<name> != "beads.db"`
  (e.g. `alt/.beads/custom.db`), reads use that named SQLite database if present (honoring `--no-db`) and `<beads_dir>/issues.jsonl` as the
  sibling JSONL. Writes that would create or mutate a non-`beads.db` database stay refused (DISC-018/DISC-020).
  Cases: dbpath_named_*
- **S49.4** External database outside `.beads/` or inside a subdirectory of `.beads/` (`DbPlace::External`): when `--db` has no `.beads`
  ancestor, workspace discovery falls back to `BD_DB`/`BD_DATABASE`/`BEADS_DB` (if containing `.beads`), then `BEADS_DIR`, then walking up
  from CWD. The parent directory of `--db` must exist (with or without `--no-db`); reads use that SQLite file if present and its sibling
  `issues.jsonl` (`DbPath.sibling_jsonl`, empty if absent), not `.beads/issues.jsonl`. Missing workspace or missing parent directory fails
  (status 7).
  Cases: dbpath_ext_*
- **S49.5** Existing databases, missing JSONL, and config/env precedence: CLI `--db` overrides `BEADS_DIR` (when `--db` contains `.beads`),
  `BD_DB`/`BD_DATABASE`/`BEADS_DB`, `config.yaml`'s `db:`/`database:`, and `metadata.json`'s `database` (while `metadata.json` is still
  validated and non-default `jsonl_export` still takes priority). When `--db` is external, `BEADS_DIR` or `BEADS_DB` (with `.beads`) can supply
  the workspace directory. Existing SQLite databases at `--db` are read via `store` (`--no-db` bypasses them); missing sibling `issues.jsonl`
  yields an empty tracker.
  Cases: dbpath_alt_existing_*, dbpath_alt_no_jsonl*, dbpath_beads_dir_*, dbpath_beads_db_*, dbpath_bd_db_*, dbpath_cfg_db_overridden, dbpath_meta_db_overridden
- **S49.6** Read commands across all ported slices with `--db`: `show`, `list`, `ready`, `blocked`, `search`, `comments`, `dep cycles`,
  `label list-all`, `label list`, `where`, `info`, `config`, `gate list`, `epic status`, `dep list`, `dep tree`, `graph`, `stats`, `status`,
  `count`, `stale`, `lint`, `orphans` (failing on invalid explicit `--db`), `changelog`, `vcs-status` (rejecting external JSONL without
  `--allow-external-jsonl`), `coordination status`, `scheduler`, `capacity exemptions`, `audit log`, `audit summary`, and `query list` answer
  from the target database and workspace in JSON, text, CSV, and TOON.
  Cases: dbpath_cmd_*
- **S49.7** Write commands and `sync` modes with `--db` pointing to `<beads_dir>/beads.db`: `comments add`, `update`, `close`, `reopen`,
  `create`, `dep add`, `dep remove`, `dep import`, `label add`, `label remove`, `label rename`, `q`, `defer`, `undefer`, `delete`,
  `epic close-eligible`, `audit record`, `sync --status`, `sync --flush-only`, `sync --flush-only --force`, `sync --import-only`, and
  `sync --reconcile --dry-run` operate on the target `.beads` workspace (`source_repo`, `source_repo_path`, `config.yaml`, locks, history,
  `last-touched`, `beads.base.jsonl`, `interactions.jsonl`), while resolving relative CLI file paths (`--file`, `--description-file`,
  `--from-file`, `dep import`) from the caller's original working directory.
  Cases: dbpath_wr_*
- **S49.8** Workspace-optional commands and `doctor`: `capabilities`, `schema`, and `robot-docs guide` ignore `--db` (even if invalid);
  `doctor`, `doctor health`, `doctor ls`, `doctor capabilities`, `doctor robot-docs`, and `doctor explain` validate `--db` through
  optional-workspace discovery (failing with status 7 when an explicit `--db` cannot be resolved) and inspect the target workspace.
  Cases: dbpath_opt_*
