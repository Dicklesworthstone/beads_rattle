# Notes on slice 02, text and CSV output of `list`, `ready`, `blocked`, `search`

## Scope and architecture
- Slice: `02-text-list`, prefix `aslist_`, modules `SaidList` (`beads_rattle/specs/SaidList.antt`, `beads_rattle/proofs/SaidList.antt`, `beads_rattle/src/saidlist.rt`, `shell/src/saidlist.rt`), clauses `S22.1`..`S22.8`, discrepancies `DISC-037`, `DISC-038`.
- Commands: `list`, `ready`, `blocked`, `search` in text (`--format text` / default, `--long`, `--pretty`, `--tree`, `--detailed`, `--wrap`, `--stats`) and CSV (`--format csv`, `--fields` for `list` and `search`). TOON is not ported (refused with 7).
- Older `differences-base.tsv` cases now answered (`answered.txt`):
  - `cli_ready_format_text`
  - `cli_ready_text`
  - `cli_blocked_format_text`
  - `cli_blocked_text`
  - `cli_list_format_csv`
  - `cli_list_text`
  - `cli_search_text`
  (`cli_list_fields` is `["list", "--fields", "id", "--json"]`, which asks for JSON column selection and stays refused under DISC-024.)

## Findings from `br` 0.7.6 source and `lane 02-text-list ask`

### Output format precedence
1. `OutputContext::detect_mode`:
   - `--json` or `--robot` -> `Json`
   - `-q` / `--quiet` -> `Quiet`
   - `BR_OUTPUT_FORMAT`, else `TOON_DEFAULT_FORMAT` (trimmed, ASCII lower: `text|plain`, `json`, `csv`, `toon`): `json` -> `Json`, `toon` -> `Toon`, `text|plain|csv` -> falls through
2. `resolve_output_format`:
   - `outer == Json || robot` -> `Json` (`BR_OUTPUT_FORMAT=json` overrides `--format text` and `--format csv`, unless `-q`)
   - explicit `--format` -> that format (overrides `BR_OUTPUT_FORMAT=toon`)
   - `outer == Toon` -> `Toon`
   - `outer == Quiet` -> `Text`
   - else `env_fmt.unwrap_or(Text)` (for `ready` and `blocked`, `Csv` becomes `Text`)
3. `-q` suppresses `Text` and `Csv` output (after running validation/reading), does NOT suppress `Json` or explicit `--format toon`.
4. Terminal (`@tty`):
   - Without `--no-color`/`NO_COLOR`/`TERM=dumb`: Rich tables/panels/colors.
   - Even WITH `--no-color`/`NO_COLOR=1`/`TERM=dumb`: `list`, `ready`, and `search` still call `stdout.is_terminal()` and truncate titles to `terminal_width()` (80 in oracle pty).
   - `--format csv` and `--json` are unaffected by `@tty` (pty only adds `\r` on output).
   - Therefore DISC-037 refuses text output when `stdout.is_terminal()` (and when env asks for TOON without `--json`, `-q`, or `--format text|csv`).

### `list`
- Default limit 0. Status validation runs before output (even with `-q`).
- Note: `br list --limit 9223372036854775806` in text/csv panics inside `Vec::with_capacity(limit)` (and `u64::MAX` wraps `lim + 1` to 0); our core truncates without preallocating `limit` and never panics.
- Plain text (piped, `max_width = None`, `--wrap` is a no-op):
  - Empty -> 0 bytes.
  - Precedence: `--tree` > `--pretty` > `--long` > default.
  - Default row: `{icon} {id} [● P{n}] [{clean type}] - {clean title}\n`
  - Icons: `open`=`○`, `in_progress`=`◐`, `blocked`=`●`, `deferred|draft`=`❄`, `closed`=`✓`, `tombstone`=`✗`, `pinned`=`📌`, custom=`?`.
  - `--long`: header line + `"  "`-indented `Status:`, `Priority: P{n}`, `Type:`, optional `Assignee:`, `Owner:`, `Due: YYYY-MM-DD`, `Deferred Until: YYYY-MM-DD`, `Created: YYYY-MM-DD`, `Updated: YYYY-MM-DD`. **Verified by `ask`: `Labels:` is NEVER printed because `list_issues()` does not hydrate labels.** Blank line between issues, none after last. Dates are UTC (`take 10 date.shown`), `Updated` uses `later(updated, created)`.
  - `--pretty`: same detail lines prefixed with `├── ` (non-last) and `└── ` (last); `Created:` and `Updated:` included only when `--long` is also given. Blank line between issues.
  - `--tree`: built AFTER `--limit` truncation. Nearest listed dotted ancestor via `rfind('.')`; roots keep query sort order; each parent's children are stably sorted by `(id[..cut], id[cut+1..].parse::<u64>().unwrap_or(u64::MAX))` (encoded as `prefix ++ [0] ++ be64(natural(suffix))` using `answer::sorted`); connectors `├── `/`│   ` and `└── `/`    `.
  - `--fields` is ignored in text mode, refused in JSON mode (DISC-024).
- CSV (`--format csv`):
  - Always prints header line (even if 0 rows).
  - Default fields (`--fields` absent or `""`): `id,title,status,priority,issue_type,assignee,created_at,updated_at`.
  - All 15 fields: `id,title,description,status,priority,issue_type,assignee,owner,created_at,updated_at,closed_at,due_at,defer_until,notes,external_ref`.
  - `--fields` non-empty: split on `,`, Unicode-trim each (`tasks::trimmed`), keep matching names in order (duplicates kept, unknown dropped; if none match, empty header + empty lines).
  - Dates: `shown` with trailing `Z` replaced by `+00:00` (exact 0/3/6/9 fractional digits). `closed_at` only emitted for terminal statuses (`closed`/`tombstone`), defaulting to `updated_at` if absent.
  - Escaping: if starts with `= + - @ \t \r \n`, wrap in `"'..."` with `"` doubled; else if contains `, " \n \r`, wrap in `"..."` with `"` doubled; else raw (no control-char escaping).

### `ready`
- Default limit 0. `--format csv` is wrong use (exit 2); `BR_OUTPUT_FORMAT=csv` maps to `Text`.
- Piped text (`max_width = None`, `--wrap` is a no-op):
  - Empty: if no active issue (non-template, status not `closed`/`tombstone`) -> `✨ All work complete — no issues to work on\n`; else `✨ No ready issues — remaining work is not currently actionable\n`.
  - Non-empty: `📋 Ready work ({N} issue{s} with no blockers):\n\n` (`N` = shown count AFTER `--limit`, singular for 1), then `{i}. [● P{n}] [{clean type}] {id}: {clean title}\n` for `i = 1..=N`.

### `blocked`
- Default limit 50. `--format csv` is wrong use (exit 2); `BR_OUTPUT_FORMAT=csv` maps to `Text`.
- Piped text:
  - Empty: `✨ No blocked issues\n`.
  - Non-empty: `\n🚫 Blocked issues ({total}):\n\n` (`total` = pre-limit count).
  - Each row: `[● P{n}] {id}: {title}\n`
    - Without `--wrap`: `clean 0 title` (full, no truncation).
    - With `--wrap`: `max_width = 80`, `prefix_len = 10 + id.len()`, `max_len = 80.saturating_sub(prefix_len)`. Truncates `clean 0 title`: if `max_len == 0` -> `""`; if `len <= max_len` -> full; if ASCII -> `take max_len` when `max_len <= 3` else `take (max_len - 3) ++ "..."`; if non-ASCII with `len > max_len > 0` -> refuse (DISC-038).
  - Without `--detailed`: `  Blocked by {count} open dependencies: [{id1}, {id2}, ...]\n` (always plural `dependencies`; duplicate blocker refs kept as in `blockers`).
  - With `--detailed`: `  Blocked by:\n` then for each blocker ref: `    • {blocker_id}: {blocker_title} [P{n}] [{status}]\n`, where with `--wrap` `blocker_title` is truncated with `max_len = 80 - 30 = 50` (same ASCII/DISC-038 rule).

### `search`
- Default limit 50. Validates query (trimmed non-empty, ASCII, limit < 2^63 - 1) before output.
- Piped text (`max_width = None`, ignores `--long`, `--pretty`, `--tree`, `--wrap`, `--stats`, `--fields`):
  - Header: `Showing {N} issue(s) matching '{clean trimmed query}'\n` if `has_more`, else `Found {N} issue(s) matching '{clean trimmed query}'\n`.
  - Rows: same single-line format as `list`.
  - Trailing notes (stdout):
    1. If `hidden_closed_count > 0`: `note: {N} closed match(es) hidden; rerun with --all to include them\n`
    2. If `has_more`: `note: showing {N} search result(s) from offset 0; more matches exist. Use --limit 0 for all results (current limit: {limit})\n`
- CSV (`--format csv`): same CSV as `list`, no hidden_closed_count note, truncation note goes to stderr.

## Shared files touched
- `beads_rattle/specs/Lib.antt`: added `pub mod SaidList` under slice 02 mark.
- `beads_rattle/src/lib.rt`: added `pub mod saidlist;` under slice 02 mark.
- `beads_rattle/src/answer.rt`: visibility `fn` -> `pub fn` on `ready_items` and `blocked_items`.
- `beads_rattle/src/listing.rt`: visibility `fn` -> `pub fn` on `is_good_filter` and `list_items`.
- `beads_rattle/src/search.rt`: visibility `fn` -> `pub fn` on `hits`, `found_items`, `count_hidden`, and `is_good_question`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.SaidList as saidlist` under `-- of slice 02` and 25 loop invariants + `saidlist-push_tree_node-size` under `-- invariants of slice 02`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod SaidList` and `pub mod VectorsSaidList` under slice 02 mark, and exported the 19 `SaidList` proof answers above `pub ruleset default_tactic` (because `pub from` is a header `use` line and cannot follow a declaration).
- `shell/src/lib.rt`: added `pub mod saidlist;` under slice 00/02 module lines.
- `tool/src/main.rt`: wired `if let Some(status) = shell::saidlist::run(...)` after `shell::tally::run`.

## Not counted (for real trackers)
- DISC-037: count calls of `list`, `ready`, `blocked`, `search` with `stdout` on a terminal or `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT=toon`.
- DISC-038: of 745 calls of `blocked` in 30 days, 0 passed `--wrap`; not counted in trackers: count blocked issues and their blockers whose sanitized title contains non-ASCII bytes and exceeds `70 - id.len()` or `50` bytes.

## Gates
- `cases`: `153 cases of the slice; 139 are answered by br` (exit 0; 13908 in all)
- `clauses`: `13908 cases, 13908 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 24, "declarations": 1000, "not_admitted": 0, "left_to_the_build": [], "only_equations": 110, "stand_in_types": true, ...}` (exit 0)
- `plant spec`: `{"verdict": "PASS", "planted": 45, "CAUGHT": 45, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `136 of 153 cases match the original (stderr not compared), and 17 are refused as agreed in DISC-016, DISC-024, DISC-037, DISC-038. 13755 others weren't asked` (exit 0; `{"verdict": "PART", "passed": 136, "refused_as_agreed": 17, "failed": 0, "unclear": 0, "pending": 0, "cases": 153, "left_out": 13755, ...}`)
- `plant code`: `{"verdict": "PASS", "planted": 8, "CAUGHT": 8, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `plant shell`: not planted (stopped per coordinator/owner order; `slices/02-text-list/shell-bugs.toml` is written)
- `run-all`: not run (off per coordinator order; join runs all cases)
- `random`: not run (skipped per coordinator order to report `SLICE 02 READY` immediately after `build` and `run`; `slices/02-text-list/random.py` is written)

## Open
nothing.
