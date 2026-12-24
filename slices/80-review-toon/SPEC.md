# S100: Review of TOON and output formats across every command (slices 16, 18, 19, 31)

This slice reviews `S36` (`16-toon`), `S37` (`18-toon-reads`), `S38` (`19-env-format`), and `S50` (`31-toon-start`) across every read and write command in `br`.

## S100.1 `--toon` CLI flag and invalid `--format` values
- `br` has no `--toon` CLI flag (neither global nor per-command). Passing `--toon` exits with status 2 (clap usage error).
- Commands taking `OutputFormat` (`list`, `search`, `query run`) accept only `text`, `json`, `csv`, `toon`; commands taking `OutputFormatBasic` (`ready`, `blocked`, `show`, `stats`, `status`, `dep list`, `capabilities`, `schema`, `robot-docs guide`, `coordination status`, `scheduler`, `config schema`, `doctor capabilities`, `doctor robot-docs`) accept only `text`, `json`, `toon`. Any other value (including `csv` on a basic command) exits with status 2.
- Commands without an output-format option (`comments`, `dep cycles`, etc.) exit with status 2 on `--format`. `dep tree --format <STRING>` accepts any string as a free-form format name where only case-insensitive `mermaid` selects Mermaid and any other string (including `toon`) selects plain text unless outer JSON/TOON mode applies.

## S100.2 Full-command TOON and environment format matrix
- Every command that supports `OutputMode::Toon` in `br` (`list`, `ready`, `blocked`, `show`, `search`, `comments`, `comments add`, `dep list/tree/cycles/add/remove/import`, `graph` without `--dot`, `stats`/`status`, `count`, `stale`, `lint`, `orphans`, `changelog`, `vcs-status`, `label list/list-all/add/remove/rename`, `create`, `create -f`, `q`, `update`, `close`, `reopen`, `defer`, `undefer`, `delete`, `epic status/close-eligible`, `gate list/report`, `coordination status`, `capacity exemptions/exempt/renew/revoke`, `scheduler`, `audit log/summary/record/coordination`, `query list/save/run/delete`, `where`, `info`, `version`, `config schema`, `capabilities`, `schema`, `robot-docs guide`, `init`, `history list/diff/restore/prune`) emits TOON when selected.
- Commands that do not have a TOON renderer (`config path/list/get/set/delete`, `doctor`, `doctor health/ls/explain/--repair`, `agents`, `sync --status/--flush-only/--import-only/--merge/--reconcile`, `completions`) never emit TOON on `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon`, and on a TTY `OutputMode::Toon` suppresses `OutputMode::Rich` (no rich panels).
- `doctor capabilities --format toon` and `doctor robot-docs --format toon` intentionally emit pretty JSON.
- `graph --dot` and `graph --all --dot` take precedence over `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` and emit Graphviz DOT.
- `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` trimming uses Rust Unicode `str::trim()` everywhere (including NBSP `\u{00a0}`).

## S100.3 Post-write database parity for TOON writes
- `close` on a partial batch (`CloseIncomplete`, exit 3) commits the closed rows as dirty in `.beads/beads.db` while skipping auto-flush (leaving `.beads/issues.jsonl` unchanged), matching `br`.
- `init` creates `.beads/beads.db` (or updates it on `--force`) with `config.issue_prefix` set to the normalized prefix, so subsequent DB-backed reads (`config list`, `list`, etc.) observe the initialized prefix rather than defaulting to `br`.
- `sync --status` validates JSONL label characters before accepting `sync_external_info` fallback (and only uses `sync_external_info` when `external:` appears in the file), rejecting invalid labels just like `br`.

---

## Revised Older Clauses

### S36.6 `sync` under `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` on a TTY
- Updated (`shell/src/dbwrite.rt`, `shell/src/importing.rt`, `shell/src/syncrest.rt`): `sync --status`, `sync --flush-only` (including `--manifest`), `sync --import-only` (including `--no-db` and `--skip-invalid-records`), and `sync --merge` all suppress `OutputMode::Rich` panels on a TTY when `BR_OUTPUT_FORMAT=toon` or `TOON_DEFAULT_FORMAT=toon` selects `OutputMode::Toon`, emitting plain text instead.

### S38.2 `where`, `version`, `info`, `config` under `BR_OUTPUT_FORMAT=text|plain|csv` on a TTY
- Updated (`shell/src/setting.rt`): matching `br`'s `OutputContext::detect_mode_with_env`, `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` set to `text`, `plain`, or `csv` does not force `OutputMode::Plain`; on a TTY (when color is enabled) it falls through to `OutputMode::Rich`.

### S38.3 / S42.3 `gate report` in TOON
- Updated (`shell/src/dbwrite.rt`): `gate report` honors `BR_OUTPUT_FORMAT=toon` and `TOON_DEFAULT_FORMAT=toon` (overridden by `--json`, `--robot`, or `-q`) by serializing the gate report JSON payload through `crate::toon::print_plain` instead of refusing with exit 7.

### S35 / S38 `doctor` and `doctor --repair` with `-q` and `BR_OUTPUT_FORMAT=json`
- Updated (`shell/src/examining.rt`): `-q` suppresses `BR_OUTPUT_FORMAT=json` / `TOON_DEFAULT_FORMAT=json` for `doctor` and `doctor --repair` stdout (emitting quiet empty stdout instead of JSON), while keeping JSON error envelopes active (`f.err_json`).
