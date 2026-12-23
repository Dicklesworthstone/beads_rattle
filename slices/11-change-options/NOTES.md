# Notes on slice 11, `11-change-options`

## Scope and existing state

`shell/src/line.rt` and `differences-base.tsv` show the exact options of `create`, `update`, and `close` still refused in the base tree (`DISC-024`):

- **`close`**: all options are already present in `line.rt`, `Close.antt`, `close.rt`, and `shell/src/lib.rt`.
- **`update`**: 9 options (10 `DISC-024` cases in `answered.txt`):
  1. `--type` / `-t` (`update_option_type`, `update_option_t`)
  2. `--due` (`update_option_due`)
  3. `--defer` (`update_option_defer`)
  4. `--estimate` (`update_option_estimate`)
  5. `--parent` (`update_option_parent`)
  6. `--external-ref` (`update_option_external_ref`)
  7. `--source-repo` (`update_option_source_repo`)
  8. `--source-repo-path` (`update_option_source_repo_path`)
  9. `--agent-context` (`update_option_agent_context`)
- **`create`**: 6 options (12 `DISC-024` cases in `answered.txt`):
  1. `--due` (`create_due`, `create_due_no_db`)
  2. `--defer` (`create_defer`, `create_defer_no_db`)
  3. `--ephemeral` (`create_ephemeral`, `create_ephemeral_no_db`)
  4. `--agent-context` (`create_context`, `create_context_no_db`)
  5. `--dry-run` (`create_dry`, `create_dry_no_db`, `create_human_dry`)
  6. `--file` / `-f` (`create_opt_file_there`)

## Architecture note: `Change` and `Creation` vs top-level `vectors.py`

Top-level `vectors.py` (which may not be modified) constructs 15-field `Change` and `Creation` records and expects 3-field `Created`.
To keep all 4,476 base equations intact without duplicating `issues_update` / `issue_create`:
- New options of `update` and `create` are carried in `Change.texts` and `Creation.texts` (`Vec<Named>`) under distinct keys:
  - `update`: `issue_type`, `due_at`, `defer_until`, `estimated_minutes`, `parent`, `external_ref`, `source_repo`, `source_repo_path`, `agent_context` (inline), `agent_context_file` (`@file`), `non_utc` (marker when `!zone::is_utc()`).
  - `create`: `due_at`, `defer_until`, `agent_context`, `agent_context_file`, `ephemeral`, `dry_run`, `non_utc`.
- Shared pure helpers live in the new slice-11 module `Changing` (`specs/Changing.antt`, `src/changing.rt`, `proofs/Changing.antt`, `shell/src/changing.rt`).
- Bulk markdown import uses `create::import_seeds` and `create::import_create` (with `Parsed`, `Made`, `Planned`, `Imported` in `src/lib.rt` and `alone/types.antt`), dispatched via `shell::changing::run` in `tool/src/main.rt` when `create --file`/`-f` is passed, leaving `shell::run`'s signature unchanged.

## Verified `br` behavior (`ask` + goldens)

- **S31.1 Flexible timestamps & `DISC-068`**: RFC 3339 (plus optional `:00` seconds on offset), `YYYY-MM-DD` (including 1-digit month/day, 09:00:00 local), `[+-]N(m|h|d|w)` relative to `now` (keeping nanos, years 0..=9999), keywords `today` (17:00), `yesterday` (-1d 09:00), `tomorrow` (+1d 09:00), `next-week`/`nextweek` (+7d 09:00) case-insensitive. In `update`, `""` clears (bumping `updated_at`), blank non-empty fails; clearing `defer_until` beside `--claim` still checks pre-update `defer_until`. In `create`, `""` and blank leave unset. Under `!zone::is_utc()`, forms needing local time (`YYYY-MM-DD` and keywords) are refused with status 7 by the core (`DISC-068`); RFC 3339 and relative offsets are always answered; invalid words fail in any zone.
- **S31.2 `update --type`/`-t`**: lowercases without trimming; ASCII <= 50 bytes (`DISC-005`); prints `  type: OLD → NEW` between `priority` and `assignee` when changed; setting same type still bumps `updated_at`.
- **S31.3 `update --estimate`**: clap `i32` (`--estimate -1` status 2, `--estimate=-1` status 7, `+30`/`-0` accepted); valid `0..=525960`; no diff line.
- **S31.4 `update --parent`**: `""` clears all `parent-child` links; non-empty resolves trimmed/lowercased whole living ID (`DISC-012`), rejects self-parent and cycles via `Dep.is_reached` before no-op check; no-op when already sole matching parent or clearing with none (leaves file and `updated_at` untouched, writes `last-touched`, prints `Updated ID: TITLE`). When `--parent` is the only option, duplicate IDs and `created_at > now` are accepted.
- **S31.5 `update --external-ref`, `--source-repo`, `--source-repo-path`**: `--external-ref ""` clears (multi-ID ok); non-empty <= 200 bytes, no whitespace/NUL, unique across all issues (incl. tombstones), refused on multiple IDs. `--source-repo ""` sets `"."`, non-empty verbatim (no 200-byte cap). `--source-repo-path` bumps `updated_at` and rewrites `issues.jsonl` (which omits `source_repo_path`).
- **S31.6 `--agent-context`**: trimmed empty clears in `update` (subject to S14.7 overwrite guard on normalized character count) and leaves unset in `create`; `@path` reads relative to caller CWD (`.yaml`/`.yml` case-insensitive via bounded YAML-to-JSON reader in `shell/src/changing.rt`, empty YAML -> `null`; `DISC-057` refuses floats, `-0`, huge ints, anchors/aliases/tags/multi-doc). Canonical JSON preserves key order with first-key position and last value on duplicate keys.
- **S31.7 `create --ephemeral`**: sets `"ephemeral":true` in `--json` (after `original_size`, or after `compaction_level` in `--dry-run`); without `--no-db` leaves `issues.jsonl` and `.br_history` untouched while writing `last-touched`; with `--no-db` re-exports existing non-wisp issues in ID order and writes `.br_history` and `last-touched` (failing after `.br_history` backup if a wisp is present). `DISC-019` refuses `--no-auto-flush`.
- **S31.8 `create --dry-run`**: skips writes (`issues.jsonl`, `.br_history`, `last-touched`), allows `--no-auto-flush`, `--no-db` beside wisps, `--status tombstone`, `--slug wisp`, cycles, duplicate `external_ref`. `--json` prints raw `Issue` (no `original_size`); human text prints `Dry run: would create issue ID`, `Title:`, `Type:`, `Priority: P<n>`, optional `Labels:`, `Parent:`, `Dependencies:` (control chars escaped). `DISC-021` refuses TTY/TOON.
- **S31.9 `create --file`/`-f`**: `br`'s `main.rs` takes the workspace locks before `create::execute` runs, so `shell/src/changing.rt` calls `setup::go_to_tracker()` and `opened(&mut it, None)` first, then checks conflicts with positional title, `--title`, `--external-ref` (status 7), and validates `.md`/`.markdown` (ASCII CI), no `..`, regular non-symlink file, <= 10 MiB, UTF-8 (relative to caller CWD). Empty/whitespace file prints `[]` (`--json`) or nothing without writing `issues.jsonl`, `.br_history`, or `last-touched`. Parses `## Title` and `### Section` (all 11 recognized sections + implicit first non-empty line before H3), hashes with empty creator (`created_by` omitted) and incrementing `count`, resolves backward/forward intra-file refs by stand-in ID then title (`DISC-058` for non-ASCII case folding) then storage ID (`DISC-012`) then exact storage title; Phase 2 unresolved deps or cycles fall back to per-edge non-cycling insertion, persist created issues + `.br_history` + `last-touched`, print empty stdout (matching `oracle.py` `DISC-001`), and exit 7. Under `--dry-run`, `last-touched` is written to the last created ID and text header is `Dry run: would create N issues from PATH:`.

## Shared files touched

- `alone/types.antt`: added `Parsed`, `Made`, `Planned`, `Imported` record types for slice 11.
- `beads_rattle/specs/Lib.antt`: added `pub mod Changing` under slice 11 mark.
- `beads_rattle/specs/Update.antt`: extended for all 9 `update` options + `DISC-068` (`non_utc`).
- `beads_rattle/specs/Create.antt`: extended for all 6 `create` options (`--due`, `--defer`, `--ephemeral`, `--agent-context`, `--dry-run`, `--file`) + `DISC-068`.
- `beads_rattle/src/lib.rt`: added `pub mod changing;` and `Parsed`, `Made`, `Planned`, `Imported` structs.
- `beads_rattle/src/update.rt`: extended core for all 9 `update` options + `DISC-068`.
- `beads_rattle/src/create.rt`: extended core for all 6 `create` options + `import_seeds`, `import_create`.
- `beads_rattle/proofs/Invariants.antt`: added `use Rattle.beads_rattle.specs.Changing as changing`, updated `update-push_named` / `create-push_texts_given`, added loop invariants and measures for `changing`, `update`, `create`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod VectorsChanging` (and `pub mod Changing` + answer re-exports for slice 11).
- `beads_rattle/proofs/Updating.antt`: updated proofs for `update` options.
- `beads_rattle/proofs/Creating.antt`: updated proofs for `create` options and bulk import.
- `shell/src/line.rt`: switched the 9 `update` options and 6 `create` options from `Key::Refused` to active keys (`AgentContext`, `Ephemeral`, `DryRun`, `ImportFile`, `Field(...)`).
- `shell/src/lib.rt`: added `pub mod changing;` and `mod zone;`, wired `update` and `create` options, `is_whole` for `update --parent`/non-empty `--external-ref`, `--no-auto-flush` allowed for `create --dry-run`, `ephemeral`/`dry_run` write handling, `zone::is_utc()` -> `"non_utc"`.
- `tool/src/main.rt`: wired `shell::changing::run` for `create --file`/`-f`.

## Gates

- `cases`: `233 cases of the slice; 173 are answered by br` (exit 0)
- `clauses`: `13988 cases, 13988 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 23, "declarations": 1279, "not_admitted": 0, "left_to_the_build": [], "only_equations": 215, "stand_in_types": true, "seconds": 2.06, "project": null}` (exit 0)
- `spec-all`: `{"verdict": "ADMITTED", "status": 0, "modules": 45, "declarations": 6283, "not_admitted": 0, ...}` (exit 0)
- `plant spec`: not planted (owner order 21:27: PLANT IS OFF)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `216 of 233 cases match the original (stderr not compared), and 17 are refused as agreed in DISC-005, DISC-007, DISC-012, DISC-019, DISC-021, DISC-029, DISC-057, DISC-058. 13755 others weren't asked` (`verdict: PART`, `passed: 216`, `refused_as_agreed: 17`, `failed: 0`, exit 0)
- `plant code`: not planted (owner order 21:27: PLANT IS OFF)
- `plant shell`: not planted (owner order 21:27: PLANT IS OFF)
- `run-all`: not run (coordinator order 21:29: build, then run — not run-all, not plant)
- `random`: not run (coordinator order 21:29)

## OPEN

(None.)

## cases for DISC-068

The oracle pins `TZ=UTC`, so these cases are recorded here for the coordinator to run after joining slices:

1. **Date in `America/New_York` (refused by port, status 7; answered by `br`)**:
   - `TZ=America/New_York`: `update a-1 --due 2027-01-15 --json` on `ONE`
   - `TZ=America/New_York`: `update a-1 --defer 2027-1-5 --json` on `ONE`
   - `TZ=America/New_York`: `create New --due 2027-01-15 --json` on `ONE`
   - `TZ=America/New_York`: `create -f .beads/f.md --due 2027-01-15 --json` on `a_file("## One\n")`
2. **Keyword in `America/New_York` (refused by port, status 7; answered by `br`)**:
   - `TZ=America/New_York`: `update a-1 --due tomorrow --json` on `ONE`
   - `TZ=America/New_York`: `update a-1 --defer next-week --json` on `ONE`
   - `TZ=America/New_York`: `create New --defer today --json` on `ONE`
   - `TZ=America/New_York`: `create -f .beads/f.md --defer yesterday --json` on `a_file("## One\n")`
3. **Relative offset `+2h` in `America/New_York` (answered by both)**:
   - `TZ=America/New_York`: `update a-1 --due +2h --json` on `ONE`
   - `TZ=America/New_York`: `create New --defer +2h --json` on `ONE`
   - `TZ=America/New_York`: `create -f .beads/f.md --due +2h --json` on `a_file("## One\n")`
4. **RFC 3339 timestamp in `America/New_York` (answered by both)**:
   - `TZ=America/New_York`: `update a-1 --due 2027-01-01T12:30:45Z --json` on `ONE`
   - `TZ=America/New_York`: `create New --due 2027-01-01T12:00:00-05:00 --json` on `ONE`
5. **`TZ=UTC0` and `TZ=Etc/UTC` (answered by both for dates and keywords)**:
   - `TZ=UTC0`: `update a-1 --due 2027-01-15 --json` on `ONE`
   - `TZ=UTC0`: `create New --due 2027-01-15 --defer tomorrow --json` on `ONE`
   - `TZ=Etc/UTC`: `update a-1 --due tomorrow --json` on `ONE`
   - `TZ=Etc/UTC`: `create New --due today --json` on `ONE`
6. **Invalid word in `America/New_York` (`br` fails, and port fails with status 7)**:
   - `TZ=America/New_York`: `update a-1 --due notadate --json` on `ONE`
   - `TZ=America/New_York`: `create New --defer 2027-02-29 --json` on `ONE`
