# Notes on slice 01, `show`, `comments`, `comments list`, `dep cycles` as text

## What `br` 0.7.6 source and `ask` probes say

Sources read:
- `br-src/src/cli/commands/show.rs`
- `br-src/src/cli/commands/comments.rs`
- `br-src/src/cli/commands/dep.rs` (`dep_cycles`)
- `br-src/src/format/text.rs`, `br-src/src/format/mod.rs`
- `br-src/src/output/context.rs`
- `br-src/src/cli/mod.rs`, `br-src/src/config/mod.rs`, `br-src/src/storage/sqlite.rs`, `br-src/src/util/mod.rs`

### Key findings confirmed by `lane 01-text-show ask`
1. **Format resolution (`OutputContext` + `resolve_output_format_basic_with_outer_mode`)**:
   - `outer`: `--json` -> Json; else `-q` -> Quiet; else `BR_OUTPUT_FORMAT` fallback `TOON_DEFAULT_FORMAT` (trimmed, ASCII-lowercased: `json` -> Json, `toon` -> Toon, `text`/`plain`/`csv` -> Text).
   - For `show`: if `outer == Json`, always Json (even with `--format text` or `--format toon`); else explicit `--format` wins (even over `-q` for `json`/`toon`, and over `BR_OUTPUT_FORMAT=toon` for `text`); else `outer`.
   - For `comments`, `comments list`, `dep cycles`: no `--format`, so `outer` directly. `-q` overrides `BR_OUTPUT_FORMAT=json/toon`, while `--json -q` still prints JSON.
2. **Colors & Rich terminal mode (DISC-035)**:
   - `comments` / `comments list` / `dep cycles`: Rich/colored on a TTY unless `--no-color`, nonempty `NO_COLOR`, or `TERM` equals `dumb` (case-insensitive). Even 0 cycles on a TTY emits `\x1b[1;32m✓\x1b[0m` and 0 comments emits `💭`.
   - `show`: `should_use_color` checks `--no-color`, nonempty `NO_COLOR`, case-sensitive `TERM == "dumb"`, `display.color` / `display-color` / `display_color` (including `BD_DISPLAY_COLOR=true` and `config.yaml` `display:\n  color: true`), then `stdout.is_terminal()`. Thus `@tty @TERM=DUMB`, `display.color: true`, and `BD_DISPLAY_COLOR=true` all emit ANSI codes even on a pipe or `TERM=DUMB`.
3. **`show` plain text (`format_issue_details`)**:
   - Target IDs: if none given, reads `.beads/last-touched` (first line trimmed, `<= 4096` bytes, valid UTF-8, follows symlinks, ignores actor on line 2; works for text, `--json`, and `-q`). Missing ID among several fails before printing anything.
   - Empty strings in JSONL (`""`) for optional fields (`description`, `design`, `prerequisites`, `acceptance_criteria`, `notes`, `assignee`, `owner`, `external_ref`, `close_reason`) become `None` in SQLite and are omitted (`owner` falls back to `USER` env var or `"unknown"`, `close_reason` falls back to `"closed"`). `BD_ACTOR` is ignored for `Owner:`.
   - Empty `USER=""` prints `Owner:  · Type: ...`; `USER` is sanitized with `sanitize_terminal_inline`.
   - Status icons: `open` `○`, `in_progress` `◐`, `blocked` `●`, `deferred`/`draft` `❄`, `closed` `✓`, `tombstone` `✗`, `pinned` `📌`, custom/empty `?`. Header prints ASCII-uppercased status, `P{priority}`, and sanitized `issue_type`.
   - Dates: `Created:` / `Updated:` / `Due:` / `Deferred until:` / `Closed:` use UTC `%Y-%m-%d` (first 10 bytes of `Date.shown`). Comments use UTC `%Y-%m-%d %H:%M UTC` (truncating seconds/fractions).
   - `Deferred until:` countdown uses nanosecond precision against `now`: empty if `defer <= now`; else `days = secs / 86400`, `"under a day"` if `days == 0`, `"1 day"` if `1`, `"{n} days"` else, with `"over "` if `days > 0 && (secs % 86400 != 0 || defer.nanos != now.nanos)`.
   - `Estimate:`: only if `estimated_minutes > 0`: `{h}h {m}m`, `{h}h`, or `{m}m`.
   - `Closed:`: for terminal statuses (`closed`, `tombstone`), date is `closed_at` or `updated_in` if absent; reason is `close_reason` or `"closed"`.
   - `Rollup:`: `Rollup: {status} ({count} {s}, ...)` in byte order of descendant statuses.
   - Body sections (each preceded by `\n`, sanitized with `sanitize_terminal_text` keeping `\n`/`\t` and escaping `\r`/C0/DEL/C1, then `wrap_body`):
     description (no heading), `Design:`, `Prerequisites:`, `Acceptance Criteria:` (raw text, NOT parsed checklist), `Notes:`, `Dependencies:` (`  -> id (type) - title`), `Dependents:` (`  <- id (type) - title`), `Comments:` (`  [YYYY-MM-DD HH:MM UTC] author: {wrapped body}`; trailing `\n` NOT trimmed in `show`).
   - Wrapping (`wrap_body`) & Unicode width (`WIDTH.md` + `width.tsv`):
     - On by default (`!no_wrap`), width from `$COLUMNS` (trimmed decimal `>= 20`) else `100`.
     - Full `unicode-width 0.2.2` display width via `slices/01-text-show/width.py` generating `beads_rattle/specs/WidthTable.antt` and `beads_rattle/src/width_table.rt` (774 sorted disjoint spans, ASCII fast path `< 128`, proved exact against `WidthTable.ranges`).
     - Handles class 0 (combining marks, soft hyphen, ZWSP, U+FE0F -> width 0), class 1 (default including punctuation `—`, `§`, `→`, `–`, `…`, `−`, `≤`, `×` -> width 1), class 2 (CJK/wide -> width 2), class 3 (`#`, `*`, `0..9`, `©`, `⚠` -> width 2 if immediately followed by U+FE0F else 1), class 4 (`✅`, `🚀` -> width 2).
     - Leading indent matches Rust `str::trim_start()` (all 25 Unicode `White_Space` characters via `Text.white_at`, measured by display width, e.g. U+3000 = width 2).
     - **DISC-036** is narrowed strictly to lines longer than the wrap width in bytes that contain a class-9 character (8 of 124,681 real issues); short lines (`<= width` bytes), all lines without class-9 characters, `--no-wrap`, `-q`, and `--json` are answered.
     - Note: `br`'s `avail = width.saturating_sub(indent_width).max(1)` is mathematically identical to `width.saturating_sub(indent_width)` because `avail` is only tested when `cur >= 1` via `cur + 1 + word_w > avail` (which is always `true` for both `avail = 0` and `avail = 1`, even for `word_w == 0`).
4. **`comments` / `comments list` plain text**:
   - `--wrap` ignored in Plain mode.
   - Empty: `No comments for {id}.\n`.
   - Non-empty: `Comments for {id}:\n`, then for each comment (sorted per S6.4): `[{clean(author)}] at {YYYY-MM-DD HH:MM UTC}\n{clean_text(trim_end_matches('\n', body))}\n\n`.
5. **`dep cycles` plain text**:
   - Exit 5 iff `active_count > 0`, else 0 (also for archived-only cycles with `--include-closed`).
   - `scope`: `"blocking dependency"` if `--blocking-only` else `"dependency"`.
   - `count == 0`: `✓ No active {scope} cycles detected. {archived} archived closed-only cycle(s) hidden; rerun with --include-closed to inspect them.\n` (if `archived > 0 && !include_closed`), else `✓ No {scope} cycles detected.\n`.
   - `count > 0`: stderr `Warning: Found {count} {scope} cycle(s):\n`, stdout `  {i+1}. {id1} -> {id2} -> ...\n`.
6. **Older DISC-024 cases now answered (`slices/01-text-show/answered.txt`)**:
   - `cli_show_format_text`, `cli_show_text`, `cli_comments_text`, `cli_dep_cycles_text`, `cli_dep_cycles_text_open`, `cli_dep_cycles_text_none`.

## New files

- `beads_rattle/specs/WidthTable.antt` (generated by `slices/01-text-show/width.py` from `width.tsv`)
- `beads_rattle/specs/SaidShow.antt`
- `beads_rattle/src/width_table.rt` (generated by `slices/01-text-show/width.py` from `width.tsv`)
- `beads_rattle/src/saidshow.rt`
- `beads_rattle/proofs/SaidShow.antt`
- `shell/src/saidshow.rt`
- `slices/01-text-show/{prefix,try.py,cases.py,differences.tsv,answered.txt,SPEC.md,DISCREPANCIES.md,vectors.py,width.py,bugs.toml,code-bugs.toml,shell-bugs.toml,random.py,NOTES.md}`

## Shared files touched

- `alone/types.antt`: added `pub record width_table-Span` under slice 01 marker.
- `beads_rattle/specs/Lib.antt`: added `pub mod WidthTable` and `pub mod SaidShow` under slice 01 marker.
- `beads_rattle/src/lib.rt`: added `pub mod width_table;` and `pub mod saidshow;` under slice 01 marker.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.WidthTable as width_table`, `use Rattle.beads_rattle.specs.SaidShow as saidshow`, `width_table-lookup_in`, and `saidshow-*` loop invariants under slice 01 markers.
- `beads_rattle/proofs/Lib.antt`: added `pub mod SaidShow`, `pub mod VectorsSaidShow`, and exported the 21 slice 01 proof answers under slice 01 markers.
- `shell/src/setup.rt`: added `pub fn has_display_color(in_folder: bool) -> bool`.
- `shell/src/lib.rt`: added `pub mod saidshow;` under slice 01 marker and exempted `Command::Show | Command::Comments | Command::Cycles` from the DISC-024 refusal at the end of `asked`.
- `tool/src/main.rt`: added `shell::saidshow::run(...)` dispatch under slice 01 marker.

## Gates

- `cases`: `195 cases of the slice; 171 are answered by br` (exit 0)
- `clauses`: `13950 cases, 13950 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 24, "declarations": 1001, "not_admitted": 0, "left_to_the_build": [], "only_equations": 127, "stand_in_types": true, "seconds": 2.09, "project": null}` (exit 0)
- `plant spec`: `{"verdict": "PASS", "planted": 36, "CAUGHT": 36, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `168 of 195 cases match the original (stderr not compared), and 27 are refused as agreed in DISC-012, DISC-015, DISC-035, DISC-036. 13755 others weren't asked` / `{"verdict": "PART", "passed": 168, "refused_as_agreed": 27, "failed": 0, "unclear": 0, "pending": 0, "cases": 195, "left_out": 13755, "stderr": false, ...}` (exit 0)
- `plant code`: `{"verdict": "PASS", "planted": 8, "CAUGHT": 8, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `plant shell`: `{"verdict": "PASS", "planted": 11, "CAUGHT": 11, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `run-all`: turned off by coordinator (run by the join).
- `random`: `slices/01-text-show/random.py` written; not run after coordinator instructed to print `SLICE 01 READY` immediately once `build` and `run` passed.

## Open

- `legacy/oracle.py`'s `ENVIRONMENT` regex does not include `COLUMNS`, so `@COLUMNS=...` directives are rejected by the oracle as unknown words (`exit 1`). `shell/src/saidshow.rt` honors `$COLUMNS` (`>= 20`, else `100`) to match `br`, and the six `astext_show_wrap_cols_*` cases test column-boundary wrapping at the default 100 columns instead.
- `setup::has_display_color` refuses `show` text whenever `display.color` / `display-color` / `display_color` (or `BD_DISPLAY_COLOR`) is set without `--no-color`, `NO_COLOR`, or `TERM=dumb`, regardless of whether its value is `true` or `false` (not counted how often real configs explicitly set `display.color: false`). Answered since: `setup::has_display_color` is gone, and `panels::uses_color` does as the value says (S116.1).
