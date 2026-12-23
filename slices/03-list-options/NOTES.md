# Notes on slice 03, `list`, `ready`, `blocked`, `search` options

## Scope
Missing options of four read commands (`list`, `ready`, `blocked`, `search`) with `--json` (and `--robot` where clap takes it, `--format json`, and `-q` silent text/CSV as in S1.9).
Old entry points (`fast::list`, `fast::ready`, `fast::blocked`, `fast::search`, `Filter`) are untouched; without a slice 03 option (or with `--db`, or non-silent non-JSON format) `shell::sifting::run` returns `None` and leaves the line to the existing code / slice 02.
- Prefix: `sifted_`
- Spec / proofs / core / shell: `beads_rattle/specs/Sifting.antt`, `beads_rattle/proofs/Sifting.antt`, `beads_rattle/src/sifting.rt`, `shell/src/sifting.rt`
- Clauses: `S23.1`–`S23.9` (`slices/03-list-options/SPEC.md`)
- Refusals: `DISC-039`, `DISC-040` (`slices/03-list-options/DISCREPANCIES.md`)
- Older `DISC-024` cases now answered (`slices/03-list-options/answered.txt`, 11 cases):
  `cli_ready_brief`, `cli_ready_brief_description`, `cli_ready_assignee_empty`, `cli_ready_assignee`, `cli_ready_type_short`, `cli_blocked_type`, `cli_list_offset`, `cli_list_sort`, `cli_list_fields`, `cli_list_reverse_short`, `cli_search_status`.

## Verified behavior of `br` 0.7.6 (via `br-src/` and `lane 03-list-options ask`)

### `--priority` / `-p` (`parse_priority_filter`, `Priority::from_str`)
- Comma-separated tokens, trimmed with Unicode whitespace (`Tasks.trimmed`); empty tokens skipped.
- Range detection (`split_once('-')`): only when BOTH trimmed sides are non-empty -> inclusive `low..=high` with `low <= high`. Thus `"-0"` (empty left) parses as single priority `0`; `"P0--0"` parses as `0..=0`; `"P-0"` splits as `low="P"`, `high="0"` -> error.
- Single priority: optional `'P'`/`'p'`, then `'+'` + digits in `0..=4`, or `'-'` + all-zero digits (`0`), or plain digits in `0..=4`; arbitrary leading zeros accepted.
- All-empty `--priority` (`""`, `" , "`): `list`, `search`, and `ready` skip the filter (match all); `blocked` (when blockers exist) retains nothing.

### `list` (`src/cli/commands/list.rs`, `list_fields.rs`, `storage/sqlite.rs`)
- `--assignee ""` matches ONLY issues whose JSONL line has literal `"assignee":""` (`Token::Text`), NOT absent or `null`. `--unassigned` matches absent, `null`, or `""`, NOT whitespace `"   "`.
- `--id` is exact case-sensitive match (repeatable; missing/wisp ids match nothing).
- `--label` (AND), `--label-any` (OR), `--exclude-label` (NOT ANY).
- `--priority-min` / `--priority-max`: inclusive, validated in `0..=4` even on empty tracker; `min > max` matches nothing.
- `--title-contains`: SQLite `LIKE` with `escape_like_pattern` (`\`, `%`, `_` literal) — pure ASCII case-insensitive, exact on non-ASCII bytes (zero refusals).
- `--desc-contains` / `--notes-contains`: `list` uses Rust `str::to_lowercase()` (for ASCII needles over arbitrary UTF-8, only `U+0130` `İ` -> `i` + U+0307 and `U+212A` `K` -> `k` produce ASCII; `U+017F` `ſ` and `ß` do not). Non-ASCII needles refused (`DISC-039`). Empty `""` matches absent/`null`/empty.
- `--deferred` / `--overdue` / `--status`:
  - `--status` recognizes trimmed ASCII case-insensitive `"all"` (ignoring other `--status` arguments when present) and validates unknown statuses against known statuses and statuses present on issues.
  - `--overdue` checks `due_at < Utc::now()` (full nanosecond precision) and excludes terminal (`closed`, `tombstone`) issues.
  - In `apply_client_filters` (triggered by `--id`, `--priority-min`, `--priority-max`, `--desc-contains`, `--notes-contains`, `--deferred`, `--overdue`), `deferred` issues are excluded unless `--deferred`, `--all`, `(!overdue && states.is_empty())`, or an explicit `--status deferred` (ASCII ci) is present. Notably `--status all` + client filter (or `--overdue`) excludes `deferred` unless `--deferred` or `--all` is also given.
- `--sort`: `priority` (default), `created_at`/`created`, `updated_at`/`updated`, `title` (exact lowercase; SQL `COLLATE NOCASE` = ASCII case-insensitive). `--reverse` / `-r` flips primary keys (`priority DESC, created_at ASC`, `created_at ASC`, `updated_at ASC`, `title DESC`) while always breaking ties by `id ASC`.
- `--offset` / `--limit`: `has_more = (limit > 0) && (offset < total) && (limit < total - offset)`. Without client filters, SQL rejects `offset >= 2^63` or `limit >= 2^63`; with client filters any `u64` is accepted.
  - Upstream `br` 0.7.6 bug noticed: `list --json --fields id --limit 9223372036854775807` (without other filters) panics with `capacity overflow` in `Vec::with_capacity(limit)`.
- `--fields`: validated and applied ONLY when outputting JSON (skipped on `-q` without `--json`). Comma-separated Unicode-trimmed exact names from the 26 `ALLOWED_FIELDS`, rejects empty/unknown even on empty tracker, deduplicates keeping first occurrence. Absent or empty-string optional fields serialize as `null`, `labels` as `[]`, `source_repo` defaults to `"."`, `closed_at` on terminal issues uses `closed_at` or `updated_at`.

### `search` (`src/cli/commands/search.rs`)
- Same filters, sorting, `--offset`, `--fields` as `list`, with default `--limit 50`, and:
  - Does NOT run `validate_status_filter` (unknown ASCII status returns 0 issues + `hidden_closed_count`).
  - `--desc-contains` / `--notes-contains` use `regex` simple case folding (for ASCII needles over arbitrary UTF-8, only `U+017F` `ſ` -> `s` and `U+212A` `K` -> `k` fold to ASCII; `İ` does not).
  - Without client filters, SQL rejects `offset >= 2^63` or `limit >= 2^63 - 1` (probing `limit + 1`); with client filters any `u64` is accepted.
  - With client filters + `--sort title`, `br` sorts by Rust `title.to_lowercase()`; when >= 2 matching issues include a non-ASCII title, refused under `DISC-039`.
  - `hidden_closed_count` is `0` when `--all`, `--status all`, a terminal `--status`, or `--overdue` is given; otherwise counts non-template `closed` issues matching the search query and all non-status filters.

### `ready` (`src/cli/commands/ready.rs`)
- Filters ready issues by `--assignee` (bare `--assignee` or `--assignee=""` resolves current actor via `--actor`, `BD_ACTOR`, `.beads/config.yaml` `actor:`, `USER`, `"unknown"`; home/non-plain/non-`BD_ACTOR` actor config refused under `DISC-040`), `--unassigned`, `--label`/`-l`, `--label-any`, `--exclude-label`, `--type`/`-t`, `--priority`/`-p`, and `--parent`/`--recursive`/`--epic`.
- `--epic X` equals `--parent X --recursive`. Parent must exist as a non-wisp issue (ASCII case-insensitive exact match; partial/spaced/non-ASCII refused under `DISC-040`). Without `-r`: direct `parent-child` children; with `-r`: cycle-safe transitive descendants excluding root (`Relations.family`). `--recursive` alone has no effect.
- `--brief` emits 8 fields in `ReadyIssue` order: `created_at`, `id`, `issue_type`, `labels`, `priority`, `status`, `title`, `updated_at`.

### `blocked` (`src/cli/commands/blocked.rs`)
- Filters blocked issues by `--type`/`-t`, `--priority`/`-p`, `--label`/`-l`, sorts and applies `--limit` (default 50).
- In JSON mode, if NO issue in the tracker (including closed/tombstone) has any blocker reason, returns an empty page immediately without validating `--priority` or `--type`. Under `-q` without `--json`, validation still runs.

## Shared files touched (minimal insertions only)
- `alone/types.antt`: added stand-in records `sifting-Query`, `sifting-ReadyQuery`, `sifting-BlockedQuery`.
- `beads_rattle/specs/Lib.antt`: added `pub mod Sifting` under slice 03 mark.
- `beads_rattle/src/lib.rt`: added `pub mod sifting;` under slice 03 mark.
- `beads_rattle/src/answer.rt`: added `pub` to 7 existing helpers (`is_ready`, `is_blocked`, `ready_key`, `blocked_key`, `push_created`, `push_ready_rows`, `push_blocked_rows`).
- `beads_rattle/src/listing.rt`: added `pub` to 7 existing helpers (`state_asked`, `is_state_asked`, `is_kind_asked`, `has_labels`, `are_states`, `are_plain`, `push_row`).
- `beads_rattle/src/search.rt`: added `pub` to `hits`.
- `beads_rattle/src/rollup.rt`: added `pub` to `family`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Sifting as sifting` and 28 loop invariants under slice 03 marks.
- `beads_rattle/proofs/Lib.antt`: added `pub mod Sifting`, `pub mod VectorsSifting`, and re-export of the 8 hand answers of `Sifting` in the module header.
- `shell/src/setup.rt`: added `pub fn is_actor_set_otherwise() -> bool` for bare `ready --assignee`.
- `shell/src/lib.rt`: added `pub mod sifting;` under slice 03 mark.
- `tool/src/main.rt`: added `if let Some(status) = shell::sifting::run(...)` under slice 03 mark.

## Gates passed
- `cases`: `265 cases of the slice; 220 are answered by br` (`3 captured, each 3 times with equal results; 14020 in all`)
- `clauses`: `14020 cases, 14020 named by a clause`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 17, "declarations": 858, "not_admitted": 0, "left_to_the_build": [], "only_equations": 261, "stand_in_types": true, "seconds": 4.9, "project": null}`
- `plant spec`: `{"verdict": "PASS", "planted": 43, "CAUGHT": 43, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `250 of 265 cases match the original (stderr not compared), and 15 are refused as agreed in DISC-039, DISC-040. 13755 others weren't asked`
- `plant code`: not planted (stopped by owner/coordinator order; `slices/03-list-options/code-bugs.toml` written with 8 mutations)
- `plant shell`: not planted (stopped by owner/coordinator order; `slices/03-list-options/shell-bugs.toml` written with 12 mutations)
- `run-all`: off per coordinator order (join runs all cases; `slices/03-list-options/answered.txt` lists all 11 newly answered older cases)
- `random`: not run per coordinator order (`slices/03-list-options/random.py` written)

## Open
(None.)
