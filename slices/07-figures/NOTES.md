# Notes on slice 07, `stats`, `status`, `count`, `stale`

Status: COMPLETE — all enabled gates green (`cases`, `clauses`, `spec`, `plant spec`, `build`, `run`, `random 1000 7`, `random 1000 42`). `plant code`, `plant shell`: **not planted** (stopped per owner order 21:27; `code-bugs.toml` and `shell-bugs.toml` are written and ready). `run-all`: **off** per owner order 21:27 (handled by the join).

## Existing cases in `cases.tsv` answered by slice 07 (`answered.txt`)
- `cli_command_unported` (`['stale', '--json']`, previously `DISC-024` in `differences-base.tsv`)

## Verified `br` behavior (source + probes + 2,000 random differential runs)

### `stats` and `status`
- `status` is an exact alias for `stats`.
- Reads all non-wisp issues (`kept (read ...)`), using `store::Use::Ready` (since `stats` reads `blocked_issues_cache`).
- Summary fields:
  - `total_issues`: count of `status != tombstone` (includes templates, closed, deferred, draft, pinned, custom).
  - `open_issues`, `in_progress_issues`, `closed_issues`, `deferred_issues`, `draft_issues`, `tombstone_issues`: exact status matches.
  - `pinned_issues`: `it.pinned || it.status == "pinned"` (includes tombstones and templates; counted once if both hold).
  - `blocked_issues`: count of issues with `status not in {closed, tombstone}` that have `status == "blocked"` OR non-empty `Graph.blockers` (deduped when both apply; includes blocked templates and epics with open non-template children).
  - `ready_issues`: `status == "open" && !pinned && !template && defer_until <= now` (full nanosecond `Date` comparison via `parts_of_line` + `date_in("defer_until")`) AND empty `Graph.blockers`.
  - `epics_eligible_for_closure`: count of `kind == "epic" && status not in {closed, tombstone} && !template` that have at least one non-template `parent-child` child AND every non-template `parent-child` child has `status in {closed, tombstone}`.
  - `average_lead_time_hours`: over all issues with `status == "closed"` (including closed templates; excluding tombstones). Each issue's `closed_at` is its `closed_at` field or `updated_at` if missing (`date_or (updated_in parts) (text_in "closed_at" parts)`). Lead time = `floor((closed_at - created_at) / 3600s)` using full nanosecond borrow (`closed.nanos < created.nanos` subtracts 1s). Absent from JSON if 0 closed issues; else exact IEEE-754 `f64` `(sum as f64) / (count as f64)`:
    - JSON: shortest decimal representation (Ryū) via exact integer Dragon4 on `(mant, eb)` in `u128`.
    - Text: if `avg_hours >= 24.0`, compute exact IEEE-754 `avg_days = avg_hours / 24.0` (preserving `f64` double-rounding, e.g. `138/5 = 27.6h -> 1.2 days`) and format `{avg_days:.1} days` (round-half-to-even); else `{avg_hours:.1} hours`.
- Breakdowns (fixed order: `type`, `priority`, `assignee`, `label`; tombstones excluded; templates included; keys sorted by bytes):
  - `type`: `it.kind`; `priority`: `"P0"`..`"P4"`; `assignee`: non-empty `it.assignee` else `"(unassigned)"`; `label`: each label of non-tombstone issues, plus `"(no labels)"` if unlabeled non-tombstone count > 0.
  - Text escapes breakdown keys with `Update.clean`.
- Output format & quiet (verified against `br-src/src/output/context.rs` + `br-src/src/cli/mod.rs` and caught by random seed 7 case 546):
  - Outer context resolves `inherited_json = has_json || has_robot || (!quiet && env_format == Json)` and `inherited_toon = !has_json && !has_robot && !quiet && env_format == Toon`.
  - `inherited_json` wins over everything (including `--format text` and `--format toon`!).
  - Otherwise an explicit `--format` wins (`json` -> JSON even with `-q`; `toon` -> REFUSE DISC-048 even with `-q`; `text` -> Quiet if `-q`, else TTY check / text).
  - Otherwise `inherited_toon` -> REFUSE DISC-048; else `-q` -> Quiet; else TTY check (`setup::is_in_colors() && !no_color` -> REFUSE DISC-048) / plain text.
- Activity & `.git`:
  - `--no-activity` wins over `--activity`.
  - If `!no_activity` and output is not Quiet and `.git` (dir, file, or symlink) exists in tracker folder or any ancestor: refuse with status 7 (DISC-047). Otherwise `recent_activity` is omitted.

### `count`
- Uses `store::Use::Read`.
- Default visibility (when `--status` empty): excludes `closed`, `tombstone`, `deferred` (unless `--include-closed`, which includes `closed` AND `deferred`, still excluding `tombstone`). Templates excluded unless `--include-templates`.
- `--status`: repeatable, comma-split, trimmed (Unicode whitespace), lowercased (ASCII + Kelvin U+212A `K` -> `k`), `"inprogress"` -> `"in_progress"`, `"all"` (case-insensitive trimmed) matches everything except `tombstone`. Empty/unknown tokens match nothing.
- `--type`: repeatable, comma-split, trimmed, lowercased (ASCII + Kelvin `K` -> `k`).
- `--priority`: repeatable, comma-split, trimmed, empty tokens skipped; single value (`0`–`4`, optional `p`/`P`, optional `+` or `-0`) or ascending `low-high` range (`split_once('-')` when both trimmed sides non-empty); invalid or reversed fails with exit 7.
- `--assignee`: exact match; `--assignee=""` matches ONLY issues whose JSONL line literally has `"assignee":""` (`is_text_token`), yet still groups as `"(unassigned)"`.
- `--unassigned`: matches absent or empty assignee.
- `--title-contains`: ASCII case-insensitive substring (`contains (lowered needle) (lowered title)`).
- `--exclude-label`: repeatable, NOT comma-split; exact match.
- Grouping (`--by`, `--by-status`, `--by-priority`, `--by-type`, `--by-assignee`, `--by-label`): at most one selector across all 6 (else exit 7). Keys sorted by bytes; text escapes group names with `Update.clean`.
- Output mode: `--json` wins over `-q`/env; else `-q` -> quiet; else env (`BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT`): `json` -> JSON, `toon` -> DISC-048, else TTY without `--no-color`/`NO_COLOR`/`TERM=dumb` -> DISC-048, else plain text.

### `stale`
- Uses `store::Use::Read`.
- `--days`: `i64`, default 30, validated `0..=36500` (`-0` -> 0; `< 0` or `> 36500` -> exit 7).
- `--status`: repeatable, comma-split, NOT trimmed, NOT `all`-special; lowercased (ASCII + Kelvin `K` -> `k`), `"inprogress"` -> `"in_progress"`. When empty: excludes `closed` and `tombstone`, INCLUDES `deferred`. Templates always excluded.
- Threshold: `updated_at <= now - days * 86400s` with full nanosecond precision (`updated_at` already repaired to `max(updated_at, created_at)`).
- Order: `updated_at ASC` (seconds + nanos), then `id ASC`.
- `days_stale`: `floor((now - updated_at) / 86400s)` clamped at 0, with nanosecond borrow.
- Text header `Stale issues (N not updated in D+ days):\n` is always printed even when `N == 0`; control characters in status, id, title, and assignee are escaped with `Update.clean`.

## Shared files touched (strictly inside slice 07 markers or slice 07 type section)
- `alone/types.antt` — appended slice 07 stand-in types (`figures-Summary`, `figures-Float`, `figures-Scale`, `counting-GroupBy`, `counting-CountAsk`).
- `beads_rattle/specs/Lib.antt` — registered `pub mod Counting`, `pub mod Figures` under `-- modules of slice 07`.
- `beads_rattle/src/lib.rt` — registered `pub mod counting;`, `pub mod figures;` under `// modules of slice 07`.
- `beads_rattle/proofs/Invariants.antt` — added `use` lines under `-- of slice 07` and loop invariants / recursive measures under `-- invariants of slice 07`.
- `beads_rattle/proofs/Lib.antt` — registered `pub mod Counting`, `pub mod Figures`, `pub mod VectorsFigures` and their `pub from ... use ...` answer exports under `-- modules of slice 07` (note: AnTT requires `pub from ... use ...` in the module header before `pub ruleset default_tactic`).
- `shell/src/lib.rt` — registered `pub mod counting;`, `pub mod figures;` under `// modules of slice 07`.
- `tool/src/main.rt` — wired `shell::figures::run` and `shell::counting::run` under `// slice 07`.

## New files created for slice 07
- `beads_rattle/specs/{Figures,Counting}.antt`
- `beads_rattle/src/{figures,counting}.rt`
- `beads_rattle/proofs/{Figures,Counting}.antt`
- `shell/src/{figures,counting}.rt`
- `slices/07-figures/{prefix,cases.py,SPEC.md,DISCREPANCIES.md,differences.tsv,answered.txt,vectors.py,bugs.toml,code-bugs.toml,shell-bugs.toml,random.py,NOTES.md,try.py}`

## What went wrong and what we learned
1. `pub from ... use ...` in `beads_rattle/proofs/Lib.antt` cannot appear after `pub ruleset default_tactic` (AnTT restricts `pub from ... use ...` to the header); placing slice 07's `pub from ... use ...` directly under `-- modules of slice 07` works cleanly alongside `pub mod`.
2. In `Figures.antt`, `f64_div` / `dragon_init` / `lead_json` use concrete numeric fuel (`12`, `116`, `20`, `25`), so `auto` hits its step limit if it unfolds them inside outer formatting functions; keeping outer proofs compositional (`ap`, `Wrote`/`also`) closed all 21 goals cleanly without unfolding the inner arithmetic.
3. For `figures::summarize`, switching from an indexed `while at < len` loop to a two-slice `while let ([it, rest @ ..], [r, others @ ..])` loop discharged every goal automatically.
4. For `counting::push_stale_text_rows`, initializing `idx = 0` and incrementing `idx += 1` before pushing discharged `overflow_add-idx` automatically from `idx + length item-iterator ≡ length items`.
5. Random differential testing (`random 1000 7`, case 546) caught a real `br` format-precedence quirk: `TOON_DEFAULT_FORMAT=json` / `BR_OUTPUT_FORMAT=json` without `-q` produces `InheritedOutputMode::Json` in `outer_ctx`, which overrides `--format text` (unlike `BR_OUTPUT_FORMAT=toon`, which `--format text` overrides). Fixed in `shell/src/figures.rt` and `SPEC.md`, after which both random seeds (2,000 cases total) passed with 0 differences.

## OPEN
- None. (`plant code`, `plant shell`: not planted per owner order 21:27; `run-all`: off per owner order 21:27.)

## Last line of each gate
- `cases`: `271 cases of the slice; 243 are answered by br` (`271 captured, each 3 times with equal results; 14026 in all`)
- `clauses`: `14026 cases, 14026 named by a clause`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 25, "declarations": 1136, "not_admitted": 0, "left_to_the_build": [], "only_equations": 224, "stand_in_types": true, "seconds": 0.47, "project": null}`
- `plant spec`: `{"verdict": "PASS", "planted": 35, "CAUGHT": 35, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}`
- `plant code`: `not planted` (owner order 21:27)
- `plant shell`: `not planted` (owner order 21:27)
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `259 of 271 cases match the original (stderr not compared), and 12 are refused as agreed in DISC-047, DISC-048. 13755 others weren't asked`
- `run-all`: `RUN-ALL IS OFF (12-22 21:27): the join runs all cases. Your gates are build and run; print READY when they pass`
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 579, "7": 415, "2": 6}, "asked": {}, "differing": [], "refused": 6, "refused_cases": [0, 53, 167, 260, 898, 962], "stderr": false, ...}`
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 402, "0": 593, "2": 5}, "asked": {}, "differing": [], "refused": 2, "refused_cases": [517, 553], "stderr": false, ...}`
