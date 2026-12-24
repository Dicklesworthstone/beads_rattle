# Specification of slice 37-leftovers (S57)

Six of the eight remaining last-of-their-number refused cases (plus five `DISC-020` `.sync.lock` cousins) are answered in full; `tally_text_in_colors` (`DISC-034`) is left refused for slice 32 (terminal output and colors), and `db_ready_link` is left under `DISC-022` due to `legacy/oracle.py`'s `--no-db` injection on `br` alone (see `DISCREPANCIES.md`).

## S57.1: `br label list-all` Rich terminal output (`DISC-034`)

Left refused in `shell/src/tally.rt` (as in `join-23`) and out of `answered.txt` so slice 32 owns `tally_text_in_colors`.

## S57.2: `br doctor` Rich terminal output (closes `DISC-069` TTY refusal)

When flat `br doctor` runs on a TTY without `--json`, `--robot-triage`, `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` JSON/TOON, `-q`, `--no-color`, non-empty `NO_COLOR`, or `TERM=dumb`, it renders via `Leftovers.doctor_rich`:
- Rounded `Panel` (`width = 80`, `bright_black` border style `6`, `bold` title style `1`, title `"Doctor"`).
- Header lines: `"Diagnostics Report"` (`bold`), blank line, `"Status: "` (`dim`) + `"OK"` (`bold green`) or `"Issues found"` (`bold red`), `"Health: "` (`dim`) + health word (`cyan`, omitted when `no_workspace` is true), `"Checks: "` (`dim`) + `"{ok} ok, {warn} warn, {err} error"` (`cyan`), blank line.
- Each check in `shown`: badge `"[OK]"` (`bold green`), `"[WARN]"` (`bold yellow`), or `"[ERROR]"` (`bold red`), `" "`, check name (`bold`), optional `": "` (`dim`) + message (plain), `"\n"`.
- For non-OK checks with `merged_details(name, details) = Some(body)`, pretty-prints `{body}` with 2-space indentation (`Leftovers.pretty_json`, preserving key order) and emits each line as `"    "` (`dim`) + line (`dim`) + `"\n"`.
- Exit code matches `doctor_report`: `66` when `no_workspace`, `0` when all shown checks are OK, `1` otherwise.

## S57.3: `br init` with `BEADS_DIR` and symlinked `.beads` (closes `DISC-061`, updates S33.1 / S33.3 / S50.2)

- If `BEADS_DIR` is set and non-blank after trimming, `br init` targets `PathBuf::from(trimmed)` instead of `./.beads`. Startup lock discovery checks that explicit directory only (without walking up ancestors).
- Target existence follows symlinks (`exists()` / `is_dir()`): an existing directory or symlink to an existing directory is reused (`directory: "existing"`); an existing non-directory (or symlink to a file) fails with status 7; a missing path (including dangling symlink or missing parent) is created via `create_dir` (non-recursive), failing with status 7 if creation fails.
- JSON and TOON outputs emit `canonicalize(beads_dir)` and `canonicalize(beads_dir).join("beads.db")`.
- Plain text (`Starting.init_text_in`) prints `Initialized beads workspace in {display}` and Rich (`ToonStart.init_rich_in`) prints `Location: {display}`, where `{display}` is the trimmed `BEADS_DIR` when set and `"./.beads"` otherwise.
- `BEADS_CACHE_DIR` remains refused with status 7.

## S57.4: `br q` with wisp prefix (closes `DISC-029`, updates S29.7)

- `Quickly.quick_create` and `Quickly.quick_create_sized` no longer reject IDs containing `"-wisp-"`.
- Under `--no-db`, `Create.issue_create` / `Create.issue_create_sized` writes `issues.jsonl` without the wisp issue (and refuses with history backup if `issues.jsonl` already contains a wisp).
- Without `--no-db`, `shell/src/quickly.rt` acquires the JSONL lock (`takes_file_at` / `file_locked_at`) and calls `finished(..., None, &created.id, &created.out)`, leaving `issues.jsonl` and `.br_history/` untouched while updating `.beads/last-touched` and printing the normal answer.

## S57.5: Unwritable `.sync.lock` on mutating commands (closes `DISC-022` lock_sync & 5 `DISC-020` cousins)

- `write::open_sync_lock()` resolves `.sync.lock` via `setup::beads_path(".sync.lock")` (honoring `.beads/redirect`, `_beads`, and `BEADS_DIR`), follows dangling symlinks via `OpenOptions::create(true)` as `br` does, and returns `true` without creating a file when `.sync.lock` is absent.
- When `!no_db && !no_flush` and `write::open_sync_lock()` returns `false` (e.g. read-only mode 444, mode 000, directory, or dangling symlink into a missing directory):
  - If Phase 3 auto-import is needed (`store::merge::is_importing(state, no_import)` on an existing current-schema DB), the command fails with status 7 before mutating.
  - Otherwise (fresh DB, schema < 19 rebuild, or clean current-schema DB), the shell commits the mutation to the database via `sqlwrite::apply_deferred_mutation`, skips Phase 5 JSONL auto-flush and `.br_history/`, updates `.beads/last-touched`, prints the normal answer, and exits 0.

## S57.6: Multiline YAML 1.2 scalars in `--agent-context @file.yaml` (closes `DISC-057` multiline refusal, updates S46.2)

- `shell/src/changing.rt::yaml_to_json` supports YAML 1.2 multiline plain scalars, double-quoted scalars (with `\` line-break escaping and YAML 1.2 escape sequences), and single-quoted scalars (with `''` escaping) in mappings, sequences, and block values.
- Flow line folding turns 0 blank lines between content lines into a single ASCII space (`' '`) and `k >= 1` blank lines into `k` newlines (`'\n'`).
- An inline `#` comment on a plain scalar line or a comment-only line between lines terminates the plain scalar; further indented lines fail with status 7.

## S57.7: `db_ready_link` (`DISC-022`)

Left refused under `DISC-022`; see `DISCREPANCIES.md`.
