# Notes on slice 09: `label`, `q`, `defer`, `undefer`, `delete`

Modules: `Labels`, `Quickly`, `Later`, `Deleting` (`labels`, `quickly`, `later`, `deleting`).
Prefix: `labelled_`. Clauses: `S29.1`… Discrepancies: `DISC-051`, `DISC-052` (plus `DISC-068` for local-time dates in `defer --until`, owned by the coordinator per `slices/ZONE.md`, and existing `DISC-004`, `DISC-005`, `DISC-012`, `DISC-019`, `DISC-020`, `DISC-022`, `DISC-025`, `DISC-029`).
No existing cases in `cases.tsv` / `differences-base.tsv` use `label`, `q`, `defer`, `undefer`, or `delete` as commands (so `answered.txt` is not needed).

## Verified ground truth (Steps 1–2, `br 0.7.6` via 4 rounds of `lane ask`)

### Shared shell / locking behavior
- None of the slice-09 commands fall back to `.beads/last-touched` when IDs are omitted (`named(it)` in `shell/src/lib.rt` must NOT run for `Command::Later`!).
- On early validation errors (no args to `label add`/`remove`, empty title to `q`, no IDs to `defer`/`undefer`/`delete`, unreadable `--from-file`), `br` leaves all 3 locks (`.write.lock`, `.br-db-write`, `.br-jsonl-write`) with a DB, and ONLY 2 locks (`.write.lock`, `.br-db-write`) with `--no-db` — matching `opened(&mut it, wrong = Some(...))`!
- On errors inside storage/core (e.g. `defer a-1 --until bogus --no-db`, unknown ID, bad label), `br` leaves all 3 locks both with and without `--no-db` — matching `opened(&mut it, None)`!
- Output format overrides (`DISC-051`): for ALL 8 commands, without `--json` (and without `--robot` on `defer`/`undefer`):
  - `BR_OUTPUT_FORMAT=json|toon` or `TOON_DEFAULT_FORMAT=toon` overrides output -> refuse (even with `-q`! `ctx.is_toon()`/`is_json()` runs before `ctx.is_quiet()`).
  - `@tty` without `NO_COLOR` (non-empty) and `TERM=dumb` prints rich panels/colors -> refuse (unless `-q` is set, which suppresses non-JSON/non-TOON output). With `NO_COLOR=1` or `TERM=dumb`, `@tty` prints plain text and is answered.
  - `-q` suppresses plain text for ALL 8 commands (and does not suppress `--json` or `--robot`).
- `--no-auto-flush` is refused on all 7 write commands (`DISC-019`).

### 1. `label` (`Labels` / `labels.rt`)
- **`label list [ISSUE]`** (read-only):
  - Without `ISSUE`: does not follow routes; collects unique labels across non-tombstone, non-wisp issues, sorted by bytes. JSON: `["a","b"]\n` or `[]\n`. Text: `Labels (N total):\n  a\n...` or `No labels in project.\n`.
  - With `ISSUE`: follows routes; resolves whole ID (case-insensitive ASCII; refuses wisp/missing; partial ID is `DISC-012`); **INCLUDES tombstones** (confirmed: tombstone `a-4` prints its labels). JSON: `["a"]\n` or `[]\n`. Text: `Labels for ID:\n  a\n...` or `No labels for ID.\n`.
- **`label add ISSUES... [-l/--label LABEL,...]`** & **`label remove ISSUES... [-l/--label LABEL,...]`** (writes, follow routes):
  - Argument parsing (`parse_issues_and_labels`):
    - If `-l`/`--label` given: all positionals are issues (>=1 required); `-l` values are comma-split, trimmed (Unicode whitespace), empty skipped (>=1 required).
    - If no `-l`: >=2 positionals; walk `split` back from `len-1` while `split > 1 && parse_id(args[split-1]).is_err()` (note: `parse_id` is case-sensitive lowercase, matching `Issues.is_id`!). Positional labels are NOT trimmed or comma-split.
  - Validates all labels (`Issues.is_label`: 1..=50 bytes, `[A-Za-z0-9_:-]`). Resolves all issue IDs (case-insensitive ASCII, whole ID, no wisp, no tombstone).
  - Outer loop over labels, inner loop over resolved IDs (duplicates in either list are processed in order, e.g. first `"added"`, second `"exists"`).
  - `add`: refuses if adding a new label would exceed 64 labels on that issue (adding an already-existing label on a 64-label issue succeeds as `"exists"`).
  - Succeeds even if `created_at > now` (updates `updated_at = now` only for issues whose label set actually changed).
  - If NO issue mutated: does NOT write `issues.jsonl` or `.br_history`, succeeds under `--no-db` beside a wisp, AND STILL updates `.beads/last-touched` to the last `issue_id`!
  - If mutated: writes via `file_after` (`in_place` / `--no-db` full sorted export; refuses wisp under `--no-db` with history backup). Updates `last-touched` to last `issue_id`.
  - JSON: `[{"status":"added"|"exists"|"removed"|"not_found","issue_id":"...","label":"..."}]\n`.
  - Text: `✓ Added label L to ID\n`, `✓ Label L already exists on ID\n`, `✓ Removed label L from ID\n`, `✓ Label L not found on ID (no-op)\n`.
  - Note (`br` quirk when both fail): on `--no-db` with 63 existing labels + `-l x,y`, `br` flushes `x` to `issues.jsonl` before failing with exit 7 on `y`, whereas without `--no-db` `issues.jsonl` is unchanged on exit 7. The port refuses atomically (exit 7, file unchanged) in both modes.
- **`label rename OLD_NAME NEW_NAME`** (write, does not follow routes):
  - Validates `old` and `new` (`is_label`, not trimmed). Never updates `last-touched`.
  - `old == new`: exit 0, no write; JSON `{"old_name":O,"new_name":N,"affected_issues":0}\n`; text `Label 'O' already has that name; no changes made.\n`.
  - Otherwise scans non-tombstone, non-wisp issues containing `old`: removes `old`, adds `new` (if already present, still counts in `affected_issues` and updates `updated_at = now`). Succeeds even if `created_at > now`.
  - `affected_issues == 0`: no write; text `Label 'O' not found on any issues.\n`.
  - `affected_issues > 0`: writes via `file_after`; text `✓ Renamed label 'O' to 'N' on N issue[s]\n`.

### 2. `q` (`Quickly` / `quickly.rt`)
- Write, does not follow routes. Checks `setup::is_creation_set_otherwise()` (`DISC-020`).
- `title = args.title.join(" ").trim()` (Unicode whitespace); empty -> exit 7 (`wrong` before storage open!).
- Priority defaults to `2` (`Update.level_named`), type defaults to `"task"` (lowercased, <=50 bytes, ASCII per `DISC-005`). Estimate: `-e` is `i32`, `0..=525960` (negative -> exit 7; `-e -5` is clap exit 2, `-e=-5` is exit 7).
- Labels (`-l`, repeatable, comma-split, trimmed, empty skipped): **invalid labels are skipped** (warning on stderr, NOT an error); deduplicated preserving first order; >64 valid labels -> exit 7.
- Description (`-d`/`--body`): empty string `""` omitted in JSONL; NUL or >102400 chars rejected; NOT included in hash seed!
- Without `--parent`: prefix via `Create.prefix_for` (folder `config.yaml`, DB `issue_prefix`, or first non-tombstone line's prefix; empty file + no config uses folder name in `br` and varies per run, refused by port as in `create`). Hash seed = `measured(title) ++ "0:" ++ "0:" ++ measured(stamp(now)) ++ "1:<nonce>"` (empty description and empty creator!). ID collision/length logic identical to `Create` (`size_for`, 10 nonces up to 8 digits).
- With `--parent`: resolves parent (trimmed, case-insensitive ASCII, whole ID, no wisp, no tombstone, closed OK). Child ID via `Create.child_id` (`DISC-029` at `4294967295`). Adds `parent-child` dep (`created_by = actor`, `metadata = "{}"`, `thread_id = ""`). Checks `store::is_next_child` beside a DB as `create` does.
- Refuses generated `-wisp-` ID (`DISC-029`).
- Exported line has `"source_repo":"."`, `created_by = actor`, `status = "open"`, `created_at = updated_at = now`. File written via `Create.with_line`. `last-touched` = new ID.
- JSON: `{"id":"...","title":"..."}\n`. Text: `{id}\n`. `-q` without `--json`: empty.

### 3. `defer` and `undefer` (`Later` / `later.rt`)
- Writes, follow routes. Need >=1 ID (no `last-touched` fallback; empty IDs -> `wrong` before storage open).
- `--robot` acts identically to `--json` (compact single-line JSON; wins over `BR_OUTPUT_FORMAT=toon` and `-q`).
- `--agent-name`, `--harness`, `--model` are accepted and change neither stdout nor files.
- `--until` (`parse_flexible_timestamp`, trimmed):
  1. RFC 3339 (also accepts `:00` offset seconds like `+02:00:00`, stripping `:00`; rejects `:01` etc.). Preserves nanos. Needs no zone (always answered).
  2. `YYYY-MM-DD` (4-digit year `0000..=9999`, valid month/day): `09:00:00` local time -> **needs UTC (`DISC-068`)**.
  3. Relative `[+-]<digits>(m|h|d|w)` (lowercase unit only; overflow or result outside `0000-01-01T00:00:00Z ..= 9999-12-31T23:59:59.999999999Z` fails): added to `now`, preserving `now.nanos`! Needs no zone (always answered).
  4. Keywords (ASCII case-insensitive): `today` (`17:00:00` on `now`'s date, 0 nanos), `yesterday` (`-1d 09:00:00`), `tomorrow` (`+1d 09:00:00`), `next-week` / `nextweek` (`+7d 09:00:00`) -> **needs UTC (`DISC-068`)**.
  - Core decides whether the word is a valid local-time form (`Later.needs_utc`): invalid words fail in ANY timezone before `DISC-068` triggers!
  - Formatting of `defer_until`: in stdout JSON and text, uses `+00:00` instead of `Z` (`2027-01-02T03:04:05.500+00:00`); in `issues.jsonl`, uses `Z` (`2027-01-02T03:04:05.500Z`).
- **`defer`**:
  - Resolves all IDs (case-insensitive ASCII, whole ID, no wisp). Missing -> exit 7.
  - Classifies each ID in order:
    - `closed` or `tombstone` -> skipped (`cannot defer {status} issue`).
    - `deferred` with identical `defer_until` (both `None` or equal `at` and `nanos`) -> skipped (`already deferred`).
    - Otherwise -> deferred (`previous_status = it.status`, `status = "deferred"`, `defer_until = until`).
  - Refuses if any deferred ID appears twice among deferred IDs, or has `created_at > now`, or if `--transition-comment` is given and either invalid (`is_comment_refused`) OR any deferred issue already had `status == "deferred"` (same-status update rejects transition comment!). Duplicate skipped IDs are allowed; blank `--transition-comment` when all IDs are skipped is ignored.
  - Updates `status = "deferred"`, `defer_until = until` (or removes `defer_until` if `None`), `updated_at = now`, appends transition comment (`whole now`) with sequential IDs. Does NOT touch `last-touched` if nothing deferred; else sets `last-touched` to last deferred ID.
  - JSON: `{"deferred":[{"id":...,"title":...,"previous_status":...,"status":"deferred"(,"defer_until":"...+00:00")}](,"skipped":[{"id":...,"reason":...}])}\n`.
  - Text: `⏱ Deferred ID: CLEAN_TITLE (until TIME | indefinitely)\n` then `⊘ Skipped ID: REASON\n`.
- **`undefer`**:
  - Resolves all IDs. Classifies each ID in order:
    - `status != "deferred"` and no `defer_until` -> skipped (`not deferred (status: {status})`).
    - `closed` or `tombstone` (even with `defer_until`) -> skipped (`cannot undefer {status} issue`).
    - `status == "deferred"` -> restored status `"open"`, clears `defer_until`, attaches `--transition-comment` (validated!).
    - Non-deferred non-terminal with `defer_until` -> status unchanged, clears `defer_until`, ignores `--transition-comment` (even if blank, and does not advance comment number!).
  - Refuses duplicate undeferred IDs, `created_at > now` on any undeferred ID, or invalid `--transition-comment` when at least one `deferred` issue is undeferred.
  - `last-touched` = last undeferred ID (if any).
  - JSON: `{"undeferred":[{"id":...,"title":...,"previous_status":...,"status":...}](,"skipped":[...])}\n` (never includes `defer_until`).
  - Text: `✓ Undeferred ID: CLEAN_TITLE (now STATUS)\n` then `⊘ Skipped ID: REASON\n`.

### 4. `delete` (`Deleting` / `deleting.rt`)
- Write, follows routes.
- Collects IDs from positionals + `--from-file PATH` (literal file relative to `start`, NOT `-` stdin; lines trimmed of Unicode whitespace, blank lines and `#`-prefixed lines skipped; unreadable or non-UTF-8 -> `wrong` before storage open!).
- Empty IDs: if `!hard` -> `wrong` (exit 7); if `hard` -> **purge all tombstones** (`tombstone_ids` = sorted IDs of all non-wisp issues with `status == "tombstone"`).
- Non-empty IDs: deduplicated, resolved (whole ID, case-insensitive ASCII, no wisp; missing -> exit 7), deduplicated and sorted by bytes.
- Direct dependents (`blocked_dependents` = sorted unique IDs outside `ids`):
  - Any issue `Y` (including tombstones!) with an incoming dep `Y -> X` (`X in ids`) of kind `blocks`, `conditional-blocks`, or `waits-for`.
  - Any issue `P` (including tombstones!) where `X in ids` has an outgoing `parent-child` dep `X -> P` (`P` waits for its child `X`!).
- Cascade (`full_cascade` = sorted unique IDs outside `ids` reachable by repeating direct-dependent steps from `ids`; handles cycles cleanly).
- Mode precedence:
  1. `!blocked_dependents.is_empty() && !force && !cascade` -> **preview mode** (wins over `--dry-run`!), exit 0, no file write, no `last-touched` change.
     - JSON: `{"preview":true,"would_delete":[...],"cascade_delete":[...],"blocked_dependents":[...],"orphaned_issues":[]}\n`.
     - Text: `The following issues depend on issues being deleted:\n  - ID\n` + if `full_cascade.len() > blocked_dependents.len()` `\nN additional issue(s) would be transitively affected by --cascade:\n  - ID\n` (those in `full_cascade \ blocked_dependents`) + `\nUse --force to orphan these dependents, or --cascade to delete them recursively.\n--cascade would delete M total dependent(s).\nNo changes made (preview mode).\n`.
  2. `--dry-run` -> **dry-run preview**, exit 0, no file write.
     - JSON: `{"preview":true,"would_delete":[...],"cascade_delete":[if cascade],"blocked_dependents":[],"orphaned_issues":[if force]}\n`.
     - Text: `Dry-run: Would delete N issue(s):\n  - ID: CLEAN_TITLE\n` + optional `Would also cascade delete M dependent(s):\n  - ID\n` + optional `Would orphan K dependent(s):\n  - ID\n`.
  3. Actual delete (`final_ids` = sorted union of `ids` and `full_cascade` if `--cascade`):
     - Removes all deps (any type, incoming or outgoing) where `issue_id in final_ids || depends_on_id in final_ids`. `dependencies_removed` = total unique dep edges removed. Any surviving issue that lost a dep gets `updated_at = now` and line rewritten.
     - Soft delete (`!hard`): non-tombstones get `status = "tombstone"`, `updated_at = now`, `deleted_at = now`, `deleted_by = actor`, `delete_reason = reason` (default `"delete"`, omitted if `""`), `original_type = it.kind`, `bypassed_policy` cleared; **`closed_at` is NOT added if absent** (kept if already present!), `close_reason`/`closed_by_session`/`labels` kept. Already-tombstone issues stay unchanged (unless dep removal bumped `updated_at`). Succeeds even if `created_at > now`. Writes sorted file (since a tombstone exists) unless zero non-tombstones were deleted and zero deps were removed!
     - Hard delete (`--hard`): purges `final_ids` completely; exports all remaining issues sorted by ID (or empty file if none remain). `labels_removed` = sum of label counts of purged issues.
       - **`DISC-052`**: under `--hard --json`, if any dependency edge connects two issues both inside `final_ids` (where `br` loops over a `HashSet` in random order, making `events_removed` non-deterministic across runs on 3+ linked issues), OR beside an existing `beads.db` whose `events` table has rows, the port refuses with status 7! Otherwise `events_removed` = number of issues in `final_ids` that had >=1 touching dep edge. Plain text (`delete --hard` without `--json`) does not print `events_removed` and IS answered even with internal edges.
     - Purge all tombstones (`--hard`, no IDs): does NOT call `remove_all_dependencies`, so `dependencies_removed: 0`, `events_removed: 0` (still checks DB `events` for `--json`), surviving issues keep their old `updated_at` (dangling links to purged tombstones disappear on full export). 0 tombstones -> no file write. Dry-run JSON uses `DeletePreviewResult` with `would_delete: tombstones`. Text: `Dry-run: no tombstones to purge.` / `Dry-run: Would purge N tombstone(s):\n  - ID` / `✓ No tombstones to purge.` / `✓ Purged N tombstone(s)\n  - ID`.
     - `last-touched`: if `.beads/last-touched` exists and its first line (trimmed) is in `result.deleted`, `.beads/last-touched` is removed (even on soft-delete no-op of an already-tombstone issue!).
     - JSON: `{"deleted":[...],"deleted_count":N,"dependencies_removed":D,"labels_removed":L,"events_removed":E,"references_updated":0,"orphaned_issues":[...]}\n`.
     - Text: `Deleted N issue(s):\n  - ID\n` + optional `Removed D dependency link(s)\n` + optional `Orphaned K issue(s):\n  - ID\n`.

## Shared files touched (smallest possible insertions)
- `beads_rattle/specs/Lib.antt`: 4 `pub mod` lines under `-- modules of slice 09` (`Deleting`, `Labels`, `Later`, `Quickly`)
- `alone/types.antt`: stand-in record types `quickly-Quick` and `deleting-Deleted`
- `beads_rattle/src/lib.rt`: 4 `pub mod` lines under `// modules of slice 09` (`deleting`, `labels`, `later`, `quickly`)
- `beads_rattle/proofs/Invariants.antt`: 4 `use` lines under `-- of slice 09` and slice 09 loop invariants under `-- invariants of slice 09`
- `beads_rattle/proofs/Lib.antt`: `pub mod VectorsLabels`, `pub mod Deleting`, `pub mod Labels`, `pub mod Later`, and answer `pub from ... use` lines above `pub ruleset`
- `shell/src/line/more.rt`: added `"body"` visible alias to `More::Q` `"description"` option (matching `br-src/src/cli/mod.rs:1194`)
- `shell/src/lib.rt`: `mod zone; pub mod deleting; pub mod labels; pub mod later; pub mod quickly;` under `// modules of slice 09`, plus `Command::Later` alongside `Command::Create` in `opened()` so slice-09 write commands do not fall back to `.beads/last-touched`
- `shell/src/write.rt`: added `pub fn clear_last_touched(deleted: &[Vec<u8>])` for `delete`
- `shell/src/store.rt`: added `pub fn has_events(state: &State) -> bool` for `delete --hard --json` (`DISC-052`)
- `tool/src/main.rt`: 4 `if let Some(status) = ...` dispatch checks under `// slice 09`

## Open
(none currently)

## cases for DISC-068

Per `slices/ZONE.md`, the oracle pins `TZ=UTC` so local-time refusal cases cannot be captured in `cases.py` yet. When joining slices, add these cases for `defer --until`:
1. `labelled_def_ny_date`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "2027-01-15", "--json"]` — refused (status 7, `DISC-068`)
2. `labelled_def_ny_tomorrow`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "tomorrow", "--json"]` — refused (status 7, `DISC-068`)
3. `labelled_def_ny_today`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "today", "--json"]` — refused (status 7, `DISC-068`)
4. `labelled_def_ny_yesterday`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "yesterday", "--json"]` — refused (status 7, `DISC-068`)
5. `labelled_def_ny_next_week`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "next-week", "--json"]` — refused (status 7, `DISC-068`)
6. `labelled_def_ny_rel`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "+2h", "--json"]` — answered (status 0, equals `br`)
7. `labelled_def_ny_rfc`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "2027-01-15T12:00:00Z", "--json"]` — answered (status 0, equals `br`)
8. `labelled_def_utc0`: `ONE`, `["@TZ=UTC0", "defer", "a-1", "--until", "2027-01-15", "--json"]` — answered (status 0, equals `br`)
9. `labelled_def_etc_utc`: `ONE`, `["@TZ=Etc/UTC", "defer", "a-1", "--until", "tomorrow", "--json"]` — answered (status 0, equals `br`)
10. `labelled_def_ny_bad`: `ONE`, `["@TZ=America/New_York", "defer", "a-1", "--until", "not-a-date", "--json"]` — both `br` and port refuse (status 7)

## Gates
- `cases`: `383 cases of the slice; 299 are answered by br` (`383 captured, each 3 times with equal results; 14138 in all`, exit 0)
- `clauses`: `14138 cases, 14138 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 27, "declarations": 1367, "not_admitted": 0, "left_to_the_build": [], "only_equations": 310, "stand_in_types": true, "seconds": 3.96, "project": null}` (exit 0)
- `plant spec`: `34/34 CAUGHT, 0 SURVIVED` (passed before owner order; post-refinement re-run also caught 34/34 before plant was turned off)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `332 of 383 cases match the original (stderr not compared), and 51 are refused as agreed in DISC-004, DISC-005, DISC-012, DISC-019, DISC-020, DISC-022, DISC-025, DISC-029, DISC-051, DISC-052. 13755 others weren't asked` (`{"verdict": "PART", "passed": 332, "refused_as_agreed": 51, "failed": 0, "unclear": 0, "pending": 0, "cases": 383, ...}`, exit 0)
- `plant code`: not planted (`slices/09-labels/code-bugs.toml` written; disabled by owner order "PLANT IS OFF")
- `plant shell`: not planted (`slices/09-labels/shell-bugs.toml` written; disabled by owner order "PLANT IS OFF")
- `run-all`: not run (disabled by coordinator order; join runs all cases)
- `random`: not run (`slices/09-labels/random.py` written; reported immediately per coordinator order once `build` and `run` passed)
