# Notes on slice 14: `capabilities`, `schema`, `robot-docs`, `query`, `doctor capabilities/robot-docs/explain`

Status: READY — all specs, proofs, core, shell, cases (444/444 active: 429 passed, 15 refused as agreed, 0 failed), and 2,000 random trials (`seed 7`, `seed 42`: 0 differing) pass; `--help`/`-h`/`help`/`--version`/`-V` (DISC-023) removed per coordinator instruction (owned by slice 17).

## Scope (from `slices/14-docs.md` + coordinator handoff of DISC-023 to slice 17)

- Prefix: `told_`
- Modules: `Told`, `Asking` (`specs/` and `proofs/`), `told`, `asking` (`beads_rattle/src/` and `shell/src/`)
- Clauses: S34.2 – S34.10 (`S34.1` removed per coordinator: `--help`/`-h`/`help`/`--version`/`-V` and all 21 `DISC-023` cases belong to slice 17)
- Discrepancy numbers: DISC-064, DISC-065, DISC-114
- Older cases answered now (`answered.txt`): empty (the 21 `DISC-023` cases belong to slice 17)

## What the source says + what `lane 14-docs ask` confirmed

### 2. `capabilities` (`--command`/`--for`, `--format`, `--stats`)
- Needs no workspace; ignores bad `config.yaml` / missing `.beads/`.
- Format resolution (`resolve_output_format_basic_with_outer_mode`):
  1. Global `--json` OR (`!quiet` and `BR_OUTPUT_FORMAT=json`/`TOON_DEFAULT_FORMAT=json`) -> outer JSON mode -> compact JSON (even with `--format text` / `--format toon` or `-q` when `--json` is passed).
  2. Else `--format json` -> compact JSON (even with `-q`); `--format toon` -> TOON (even with `-q`); `--format text` -> text (empty with `-q`).
  3. Else global `-q` -> empty stdout, exit 0 **before** validating `--command`! (`capabilities --command bogus -q` exits 0!).
  4. Else `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` -> `toon`, else text.
- `--command` (and visible alias `--for`, added to `line/more.rt`):
  - Splits on whitespace, strips optional leading `"br"`, rejects empty and `"help"` (exit 7).
  - Resolves canonical names and all aliases to one of the 101 non-root commands.
  - In Text mode, header line `Command detail: <raw>` uses the raw `--command` argument verbatim; JSON/TOON depend only on the resolved canonical command.
- `--stats` writes to stderr only. No ANSI colors on `@tty`.

### 3. `schema` (`[TARGET]`, `--format`, `--stats`)
- Needs no workspace. Same format resolution as `capabilities` (note: clap validates `TARGET` as `ValueEnum` before `-q` takes effect).
- 14 targets: `all` (default), `issue`, `issue-with-counts`, `issue-details`, `ready-issue`, `stale-issue`, `blocked-issue`, `tree-node`, `statistics`, `coordination-status`, `additive-reconciliation`, `vcs-status`, `error`, `commands`.
- Text mode prints **pretty-printed JSON** (2-space indent); JSON mode (`--json`, `--format json`, `BR_OUTPUT_FORMAT=json`) prints **compact JSON**; TOON mode prints TOON (`KeyFoldingMode::Safe` aborts folding a single-key chain if any segment in the chain is not an identifier segment, e.g. `properties -> error -> $ref`).
- Contains `"generated_at"` formatted from `Utc::now()` in RFC3339 with `Z` and AutoSi fractional seconds (0, 3, 6, or 9 digits — identical to `Dates.written` / `Date.shown`).
- No ANSI colors on `@tty`.

### 4. `robot-docs guide` (alias `robot_docs guide`; `--format`, `--stats`)
- Needs no workspace. Same format resolution as `capabilities` and `schema`.
- Fixed text (2080 B), compact JSON (2875 B), or TOON (2705 B). No ANSI colors on `@tty`.

### 5. `doctor capabilities` (`--format`, `--command`) and `doctor robot-docs` (alias `robot_docs`; `--format`)
- Flat `doctor` checks run first: `--git-runtime-files` with a subcommand -> exit 7; `--selftest` or `--bundle` with a subcommand -> runs flat doctor selftest/bundle (slice 15 -> DISC-065).
- `dispatch_subcommand` calls `discover_optional_beads_dir_with_cli`: fails (exit 7) if `BEADS_DIR` / `BD_DB` / `BD_DATABASE` / `BEADS_DB` points to an invalid path, or non-UTF8 env var; succeeds with or without `.beads/` and even with broken `config.yaml`.
- Both ignore global `--json`, `-q`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`, `@tty`.
- `--format json` and `--format toon` BOTH emit identical pretty-printed JSON; `--format text` (default) emits text/markdown.
- `doctor capabilities --command <filter>`: trims filter; if non-empty, filters `fixers` (by `id`, `addressed_findings`, `filter_ids`), `detectors` (by `id`), and `finding_id_map` (by `check_name`, `finding_id`) via ASCII case-insensitive substring match.

### 6. `doctor explain` (`[FINDING_ID]`, `--list`, `--json`)
- Same flat `doctor` prefix checks (`--git-runtime-files`, `--selftest`, `--bundle`) and optional beads dir discovery.
- Global `--json` BEFORE `doctor` DOES set `args.json = true` (merged by clap). Ignores `-q`, `BR_OUTPUT_FORMAT`, `@tty`.
- `--list` ignores any positional `FINDING_ID` and prints all 69 `(finding_id, check_name)` pairs (text `{:<56} {}` or pretty JSON).
- Without `--list`: trims `FINDING_ID`, matches first entry in `finding_id_map` by `finding_id` or `check_name`; unknown -> exit 7 (both inside and outside a workspace).
- Known `FINDING_ID` outside a workspace: prints full explain output (`observed_status: "no_workspace"`, `observed_at` with `+00:00` and AutoSi fractions, detector metadata, matching fixers with `dry_run_command` / `command`, `next_commands`).
- Known `FINDING_ID` inside a workspace: `br` runs flat `doctor`'s 66 live workspace checks (slice 15) -> refused with status 7 under DISC-065.

### 7. `query list`, `query run`, `query save`, `query delete`
- All require a `.beads` workspace and fail (exit 7) with `--no-db` (`ensure_query_storage_available`).
- All participate in startup auto-import (`should_auto_import` = true), so invalid `issues.jsonl` fails with exit 7.
- `query save` and `query delete` acquire `.write.lock` + `.br-db-write-<path-hash>.lock` at startup (even with `--no-db` or bad name/missing query!), and would write to `beads.db`'s `config` table -> refused with status 7 under DISC-064 (taking the same two locks first when `.beads/` exists so failure cases match `br`'s leftover lock files!).
- `query list`: reads `saved_query:<suffix>` rows from `beads.db`'s `config` table (empty if no `beads.db`), parses `SavedQuery` JSON (skipping malformed entries), sorts by key suffix (byte order), formats `created_at` in UTC RFC3339 with `+00:00`.
  - JSON (`--json` or `BR_OUTPUT_FORMAT=json` without `-q`): compact `{"queries":[...],"count":N}\n` (with `"description":""` kept when `Some("")`, omitted when `None`).
  - Quiet (`-q` without `--json`): empty stdout (even if `BR_OUTPUT_FORMAT=json|toon`).
  - Text (pipe): `No saved queries\n`, or `Saved queries:\n  <clean_name>[ - <clean_desc>]\n\n<N> query(ies) total\n` (omitting ` - ` when description is `None` or `""`).
  - `@tty` (Rich box panel) or `BR_OUTPUT_FORMAT=toon`: refused under DISC-114.
- `query run`: looks up `saved_query:<name.trim()>` in `config`, parses `SavedQuery` JSON (missing/malformed -> exit 7), merges `SavedFilters` with CLI `ListArgs` (`merge_with_cli`), runs full `list` filtering, sorting, pagination, and output:
  - Filters: `status`, `type`, `assignee`, `unassigned`, `id`, `label`, `label-any`, `exclude-label`, `priority` (with `P0-P4`, ranges, commas), `priority-min`, `priority-max`, `title-contains`, `desc-contains`, `notes-contains`, `all`, `deferred`, `overdue`.
  - Sort & paging: `sort` (`priority`, `created_at`/`created`, `updated_at`/`updated`, `title`), `reverse`, `offset`, `limit`.
  - Formats: `json` (full + `--fields`), `csv` (default + `--fields`, with formula-injection escaping and `+00:00` dates), `text` (plain, `--long`, `--pretty`, `--pretty --long`, `--tree`, `--wrap`; note `br list` does NOT load labels in `--long`/`--pretty`!), `toon` (full streamed `ListPage` format; `--toon` with `--fields` or `@tty` rich mode -> DISC-114).

## Shared files touched

- `alone/types.antt` (stand-ins for `told-DocFixer`, `told-DocDetector`, `told-DocFinding`, `asking-SavedFilters`, `asking-RunArgs`)
- `beads_rattle/specs/Lib.antt` (`pub mod Told`, `pub mod Asking` under slice 14 mark)
- `beads_rattle/src/lib.rt` (`pub mod told;`, `pub mod asking;` under slice 14 mark)
- `beads_rattle/proofs/Lib.antt` (`pub mod Told`, `pub mod Asking` and `pub from` answer imports under slice 14 mark)
- `beads_rattle/proofs/Invariants.antt` (`use` imports and loop invariants for `told-*` and `asking-*` under slice 14 marks)
- `shell/src/line/more.rt` (`"command" | "for"` visible alias on `More::Capabilities`)
- `shell/src/store.rt` (`pub fn saved_queries` reading `saved_query:*` rows from `config` table; `pub fn allow_unchecked` used only by `query_source` so clean DBs whose `runtime_schema_witness_v1` cookie trails header schema cookie are still readable by `query list`/`query run`)
- `shell/src/lib.rt` (`pub mod asking; pub mod told;`, `pub(crate) fn query_locks`, `pub(crate) fn query_source`)
- `tool/src/main.rt` (dispatch `shell::told::run` and `shell::asking::run` under slice 14 mark)

## New files added

- `beads_rattle/specs/Told.antt`, `beads_rattle/specs/Asking.antt`
- `beads_rattle/src/told.rt`, `beads_rattle/src/asking.rt`
- `beads_rattle/proofs/Told.antt`, `beads_rattle/proofs/Asking.antt`
- `shell/src/told.rt`, `shell/src/told/caps.rt`, `shell/src/told/doctor.rt`, `shell/src/told/schema.rt`, `shell/src/told/toon.rt`, `shell/src/asking.rt`
- `slices/14-docs/{prefix,try.py,cases.py,differences.tsv,answered.txt,SPEC.md,DISCREPANCIES.md,vectors.py,bugs.toml,random.py,NOTES.md}`

## OPEN

- **250 `UNCLEAR` goldens on the build host (`told_help_*`, `told_ver_*`)**: these are the DISC-023 cases captured in `goldens.json` before the coordinator reassigned DISC-023 (`--help`, `-h`, `help`, `--version`, `-V`) to slice 17. Because `./lane 14-docs cases` does not forward `--gone`, those 250 removed goldens remain in the host's `goldens.json` and cause `lane 14-docs run` to emit `"verdict": "UNCLEAR"` with `failed: 0` (`429 passed`, `15 refused_as_agreed`, `250 unclear`). All 444 active slice 14 cases pass with 0 failures.
- **`br doctor --selftest` and `--bundle`**: omitted from `cases.py` because `br` prints wall-clock elapsed milliseconds / varying archive sizes across runs; refused with status 7 under DISC-065.
- **`random 1000 42` case 299 (`refused: 1`, `differing: []`)**: pre-existing `DISC-010` refusal (duplicate dependency with non-JSON `"metadata": "nope"` generated by `random_cases.py`).
- **`DISC-114` ("not counted")**: non-ASCII occurrence in `saved_query:*` config rows in real trackers, and non-ASCII case-folding in `query run --status`/`--type`/`--desc-contains`/`--notes-contains` (count non-ASCII bytes in `saved_query:*` rows in real trackers).
- **`vectors.py` / `sync_status_opt_help`**: coordinator confirmed they will mend `vectors.py` at the join.

## Gates

- `cases`: `444 cases of the slice; 394 are answered by br` (exit 0)
- `clauses`: `14199 cases, 14199 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 24, "declarations": 1436, "not_admitted": 0, "left_to_the_build": [], "only_equations": 355, "stand_in_types": true, "seconds": 4.84, "project": null}` (exit 0)
- `spec-all`: `{"verdict": "ADMITTED", "status": 0, "modules": 46, "declarations": 6488, "not_admitted": 0, ...}` (exit 0)
- `plant spec`: `{"verdict": "PASS", "planted": 26, "CAUGHT": 26, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0; ran before owner order 21:27)
- `plant code`: not planted (owner order 21:27: PLANT IS OFF)
- `plant shell`: not planted (owner order 21:27: PLANT IS OFF)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `{"verdict": "UNCLEAR", "passed": 429, "refused_as_agreed": 15, "failed": 0, "unclear": 250, "pending": 0, "cases": 694, "left_out": 13755, "stderr": false, ...}` (`429 of 694 cases match the original (stderr not compared), and 15 are refused as agreed in DISC-064, DISC-065, DISC-114. 13755 others weren't asked`; the 250 `unclear` are exclusively the removed `told_help_*`/`told_ver_*` DISC-023 cases reassigned to slice 17)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 797, "7": 194, "2": 9}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 788, "7": 203, "2": 9}, "asked": {}, "differing": [], "refused": 1, "refused_cases": [299], "stderr": false, ...}` (exit 0)
- `run-all`: `RUN-ALL IS OFF (12-22 21:27): the join runs all cases. Your gates are build and run; print READY when they pass` (exit 9)
