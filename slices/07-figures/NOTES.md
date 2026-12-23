# Notes on slice 07, `stats`, `status`, `count`, `stale`

Status: Step 3 (capturing goldens for 170+ cases covering all rules of `stats`, `status`, `count`, `stale`).

## Existing cases in `cases.tsv` answered by slice 07 (`answered.txt`)
- `cli_command_unported` (`['stale', '--json']`, previously `DISC-024` in `differences-base.tsv`)

## Verified `br` behavior from Steps 1 & 2 (source + 3 `try.py` probe batches)

### `stats` and `status`
- `status` is an exact alias for `stats`.
- Reads all non-wisp issues (`kept (read ...)`), using `store::Use::Ready` (since `stats` reads `blocked_issues_cache`).
- Summary fields:
  - `total_issues`: count of `status != tombstone` (includes templates, closed, deferred, draft, pinned, custom).
  - `open_issues`, `in_progress_issues`, `closed_issues`, `deferred_issues`, `draft_issues`, `tombstone_issues`: exact status matches.
  - `pinned_issues`: `it.pinned || it.status == "pinned"` (includes tombstones and templates; counted once if both hold).
  - `blocked_issues`: count of issues with `status not in {closed, tombstone}` that have `status == "blocked"` OR non-empty `Graph.blockers` (deduped when both apply; includes blocked templates and epics with open non-template children).
  - `ready_issues`: `status == "open" && !pinned && !template && defer_until <= now` (FULL nanosecond `Date` comparison! Verified via `@clock=1790000000.5` vs `2026-09-21T14:13:20.5Z`) AND empty `Graph.blockers`.
  - `epics_eligible_for_closure`: count of `kind == "epic" && status not in {closed, tombstone} && !template` that have at least one non-template `parent-child` child AND every non-template `parent-child` child has `status in {closed, tombstone}` (verified: open template child is ignored; deferred epic with closed child IS eligible).
  - `average_lead_time_hours`: over all issues with `status == "closed"` (including closed templates; excluding tombstones). Each issue's `closed_at` is its `closed_at` field or `updated_at` if missing (from line parts, `date_or (updated_in parts) (text_in "closed_at" parts)`). Lead time = `floor((closed_at - created_at) / 3600s)` using full nanos borrow (`closed.nanos < created.nanos` subtracts 1s). Absent from JSON if 0 closed issues; else exact IEEE-754 `f64` `(sum as f64) / (count as f64)`:
    - JSON: shortest decimal representation (Ryū) via exact integer Dragon4 on `(m, eb)` in `u128`.
    - Text: if `avg_hours >= 24.0`, compute exact IEEE-754 `avg_days = avg_hours / 24.0` (verified double-rounding on `138/5 = 27.6h`: `27.6/24.0 -> 1.2 days`, whereas `138/120 -> 1.1 days`!) and format `{avg_days:.1} days` (round-half-to-even); else `{avg_hours:.1} hours` (verified: `479/20 = 23.95 -> 23.9 hours`, `503/21 -> 24.0 hours`, `1/4 -> 0.2 hours`, `3/4 -> 0.8 hours`, `30h -> 1.2 days`, `42h -> 1.8 days`).
- Breakdowns (fixed order: `type`, `priority`, `assignee`, `label`; tombstones excluded; templates included; keys sorted by bytes):
  - `type`: `it.kind`; `priority`: `"P0"`..`"P4"`; `assignee`: non-empty `it.assignee` else `"(unassigned)"` (empty `""` becomes `"(unassigned)"`); `label`: each label of non-tombstone issues, plus `"(no labels)"` if unlabeled non-tombstone count > 0.
  - Text escapes breakdown keys with `sanitize_terminal_inline` (`Update.clean`).
- Output format & quiet:
  - `--json` or `--robot` -> JSON (wins over `--format` and `-q` and env).
  - Else `--format json` -> JSON (wins over `-q` and env).
  - Else `--format toon` -> TOON (wins over `-q` -> REFUSE DISC-048).
  - Else `--format text` -> Quiet if `-q`, else Rich if TTY & !no_color (REFUSE DISC-048), else plain text.
  - Else `-q` -> Quiet (prints nothing, even if `BR_OUTPUT_FORMAT=json/toon`).
  - Else env (`BR_OUTPUT_FORMAT` if valid `text|plain|csv|json|toon`, else `TOON_DEFAULT_FORMAT`): `json` -> JSON, `toon` -> REFUSE DISC-048, else Text/Rich.
- Activity & `.git`:
  - `--no-activity` wins over `--activity`.
  - If `!no_activity` and output is not Quiet and `.git` (dir or file) exists in tracker folder or any ancestor: refuse with status 7 (DISC-047). Otherwise `recent_activity` is omitted.

### `count`
- Uses `store::Use::Read`.
- Default visibility (when `--status` empty): excludes `closed`, `tombstone`, `deferred` (unless `--include-closed`, which includes `closed` AND `deferred`, still excluding `tombstone`). Templates excluded unless `--include-templates`.
- `--status`: repeatable, comma-split (`value_delimiter = ','`), trimmed (Unicode whitespace), lowercased (ASCII + Kelvin `K` -> `k`), `"inprogress"` -> `"in_progress"`. If any token trims to case-insensitive `"all"`, clears status list and sets `include_closed = true, include_deferred = true` (matches everything except `tombstone`). Otherwise empty token becomes `Custom("")` (matches nothing); unknown status matches nothing (not an error); `"done"` does NOT alias `"closed"`.
- `--type`: repeatable, comma-split, trimmed (Unicode whitespace), lowercased (ASCII + Kelvin `K` -> `k`). Empty token matches nothing.
- `--priority`: repeatable, comma-split, trimmed (Unicode whitespace), empty tokens skipped! Single value or `low-high` range (`split_once('-')` when both trimmed sides non-empty; `low <= high`). Each side: trim, strip one leading `'P'` or `'p'`, then parse `i32` (`+` or `-0` allowed; `"p 0"`, `"P-0"`, `"-0-1"`, `"5"`, `"3-1"`, `"0-1-2"`, `"-"` fail with exit 7).
- `--assignee`: exact match. Subtlety verified via `try.py`: `--assignee=""` matches ONLY issues whose JSONL line literally has `"assignee":""` (not absent `"assignee"`), and in `--by-assignee` they still group as `"(unassigned)"`!
- `--unassigned`: matches issues with absent OR empty `""` assignee.
- `--title-contains`: ASCII case-insensitive substring (`contains (lowered needle) (lowered title)` — SQLite `LIKE` is ASCII-only CI, verified on `café`/`CAFÉ`/`CAFé` and `%`/`_`/`\`).
- `--exclude-label`: repeatable, NOT comma-split; exact match.
- Grouping (`--by`, `--by-status`, `--by-priority`, `--by-type`, `--by-assignee`, `--by-label`): at most ONE selector across all 6 (else exit 7). Keys sorted by bytes (`"(unassigned)"` for empty/absent assignee, `"(no labels)"` for unlabeled). Text sanitizes group names with `Update.clean`.
- Output mode: `--json` wins over `-q`/env; else `-q` -> quiet; else env (`BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT`): `json` -> JSON, `toon` -> DISC-048, else TTY without `--no-color`/`NO_COLOR`/`TERM=dumb` -> DISC-048, else plain text.

### `stale`
- Uses `store::Use::Read`.
- `--days`: `i64`, default 30, validated `0..=36500` (including `-0` -> 0; `< 0` or `> 36500` -> exit 7).
- `--status`: repeatable, comma-split, NOT trimmed, NOT `all`-special; lowercased (ASCII + Kelvin `K` -> `k`), `"inprogress"` -> `"in_progress"`. When empty: excludes `closed` and `tombstone`, INCLUDES `deferred`. Templates always excluded.
- Threshold: `updated_at <= now - Duration::days(days)` with full nanosecond `Date` precision (`updated_at` already repaired to `max(updated_at, created_at)`).
- Order: `updated_at ASC` (seconds + nanos), then `id ASC`.
- `days_stale`: `floor((now - updated_at) / 86400s)` clamped at 0, with nanosecond borrow.
- JSON: `[{"created_at":...,"id":...,"issue_type":...,"priority":...,"status":...,"title":...,"updated_at":...,"assignee":...}]` (`assignee` omitted if empty/absent).
- Text: `Stale issues (N not updated in D+ days):\n` (always printed even if N=0), then `i. [status] Dd id title` + optional ` (assignee)` with `Update.clean` on status, id, title, assignee.

## Shared files touched
(None yet)

## Open
- Capture goldens (`./lane 07-figures cases`), then write SPEC.md clauses, AnTT specs (`Figures.antt`, `Counting.antt`), planted spec bugs, Rattle core, shell, and proofs.
