# Notes on slice 05, `gate` and `epic`

Written when the port couldn't write `br`'s database or follow a policy. `gate report` writes since slice 23, terminals and formats are
answered since the slices on them, and the rules of a policy for these commands are in S95, S101 and S110. Where this page says "refused"
under DISC-025, DISC-043 or DISC-044, it tells what was so then.

## What the source says + what `lane 05-gate ask` confirmed (Rounds 1 & 2)

### `gate report` (`br-src/src/cli/commands/gate.rs`, `src/storage/sqlite.rs`)
- **Refused (DISC-043)**: Gate results are project-local SQLite metadata only (`gate_result_history` and `gate_results`). They never reach `issues.jsonl`.
- Proof from `lane 05-gate ask` (Round 1):
  - `t_gate_report_policy`: `["@bundle", "gate", "report", "a-1", "--gate", "ci_green", "--provider", "ci", "--status", "pass", "--to", "closed", "--note", "ok", "--json"]` with `.beads/policy.yaml` -> exit 0, printed `{"id":1,"issue_id":"a-1","from_status":"open","to_status":"closed","status_revision":0,"gate":"ci_green","provider":"ci","passed":true,"note":"ok"}`, wrote `.beads/last-touched` (`a-1\nunknown\n`), and left `.beads/issues.jsonl` completely unchanged (`{"id":"a-1","title":"A-1","created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n`).
  - `t_gate_report_no_db`: same with `--no-db` -> exit 0, still left `.beads/issues.jsonl` completely unchanged (wrote only to in-memory SQLite and `last-touched`).
  - `t_gate_report_no_policy`: without `.beads/policy.yaml` -> exit 7.
- Because the port has no SQLite writer (DISC-018), `gate report` cannot be ported without writing `br`'s database. Clap wrong use (missing `--gate`/`--provider`/`--status`, invalid `--status`, wrong number of IDs) still exits 2 via `shell/src/line/more.rt`; valid `gate report` invocations are refused with status 7 (DISC-043).

### `gate list` (`br-src/src/cli/commands/gate.rs`, `src/storage/sqlite.rs`)
- Read command (`should_auto_import` true, `--robot` supported as JSON, does NOT follow `routes.jsonl`, DOES load `.beads/policy.yaml` -> non-empty policy refused by DISC-025 so `gated_transitions` is always `[]`).
- Finds issue by case-insensitive exact ID (`A-1` -> `a-1`; partial/padded IDs refused under DISC-012). Tombstones are found (`current_status: "tombstone"`); wisps are not found (exit 7); missing IDs exit 7.
- Database rows:
  - With `--no-db` or without a database or on a replaced older schema (<13): `history = []`, `legacy_results = []`.
  - Otherwise reads `gate_result_history` (filtered by `row.issue_id == issue.id`, sorted by `id ASC`) and `gate_results` (filtered by `row.issue_id == issue.id`, sorted by `(gate, provider) ASC` byte order, excluding rows where exact case-sensitive `(gate, provider)` exists in `history`).
  - Confirmed by `t2_gate_import_keeps`: auto-import from a newer `issues.jsonl` updates `current_status` while preserving existing `gate_result_history` and `gate_results` rows in the database.
  - Confirmed by `t2_gate_full_json`: `note` and `recorded_by` are omitted in JSON iff SQL `NULL` (`None`); empty strings `""` (`Some("")`) ARE emitted. `passed` is `!= 0`. `recorded_at` is printed verbatim.
- JSON (`--json` or `--robot`, also with `-q`, `@tty`, `@BR_OUTPUT_FORMAT=toon`):
  - `{"issue_id":...,"current_status":...,"history":[...],"legacy_results":[...],"gated_transitions":[]}\n`
- Text (without `--json`/`--robot`):
  - With `-q`: prints nothing on stdout or stderr (even with `@tty` or `BR_OUTPUT_FORMAT=toon/json`).
  - Without `-q`:
    - Refused (DISC-044) when `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` asks for `json`/`toon`, or on a TTY without `--no-color`, `NO_COLOR`, or `TERM=dumb`.
    - If `history` and `legacy_results` are both empty: `No gate results recorded for {clean(id)}.\n`
    - Otherwise:
      - `Scoped gate history for {clean(id)}:\n` (even when `history` is empty and only `legacy_results` is non-empty!)
      - Each `history` row: `  {clean(gate)} [{clean(provider)}]: {pass|fail} ({clean(from)} -> {clean(to)}, revision {rev})` + (` — {clean(note)}` if `Some(note)`) + `\n`
      - If `legacy_results` is non-empty: stderr gets `Warning: Legacy unscoped gate results follow; they are audit-only and cannot satisfy a transition.\n`, then stdout gets `  {clean(gate)} [{clean(provider)}]: {pass|fail} (legacy, unscoped)\n` for each (no note in text!).

### `epic status` (`br-src/src/cli/commands/epic.rs`, `src/storage/sqlite.rs`)
- Read command (`should_auto_import` true, no `--robot` flag, does NOT follow `routes.jsonl`, non-empty `policy.yaml` refused by DISC-025).
- Open epics: non-wisp (`kept`), non-template (`!template`), `kind == "epic"` (case-insensitive via `kind_of`), `!is_terminal(status)` (so `closed`, `done`, `tombstone` excluded; `deferred`, `in_progress`, `blocked`, `draft`, `pinned`, custom statuses included).
- Sorted by `priority ASC, created_at DESC, id ASC` (`newest_key`).
- Child counts (`get_epic_counts`): for each non-wisp, non-template issue, if it has a `parent-child` edge to the epic (deduplicated per child/epic via `is_child_of`), `total_children += 1`, and if `is_terminal(child.status)` (`closed` or `tombstone`), `closed_children += 1`. Dotted children without a `parent-child` edge and `blocks` edges do NOT count.
- `eligible_for_close = total_children > 0 && closed_children == total_children`.
- `--eligible-only` filters to `eligible_for_close == true`.
- JSON (`--json`, also with `-q`, `@tty`, `@BR_OUTPUT_FORMAT=toon`):
  - `[{"epic":{...},"total_children":N,"closed_children":M,"eligible_for_close":bool},...]\n`
  - Confirmed by `t2_epic_all_json`: `"epic"` has exact `Record.antt` `fields_shown` EXCEPT `labels` is omitted (because `list_issues` doesn't hydrate labels/deps/comments, and `content_hash` is `#[serde(skip)]`).
- Text (without `--json`):
  - With `-q`: prints nothing.
  - Without `-q`: refused (DISC-044) when `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` asks for `json`/`toon`, or on a TTY without `--no-color`, `NO_COLOR`, or `TERM=dumb`.
  - If empty: `No open epics found\n`.
  - Else for each epic:
    - `{✓ if eligible else ○} {clean(id)} {clean(title)}\n   Progress: {closed}/{total} children closed ({pct}%)\n` + (`   Eligible for closure\n` if eligible) + `\n`
    - `pct = 0` if `total == 0` else `(min(closed, total) * 100) / total`.

### `epic close-eligible` (`br-src/src/cli/commands/epic.rs`, `src/storage/sqlite.rs`)
- Write command when NOT `--dry-run`; read-only preview when `--dry-run` (takes `.write.lock` + `.br-db-write` (+ `.br-jsonl-write` if creating DB from `issues.jsonl`) when `!no_db`, and takes NO locks when `--no-db --dry-run`; allows `--no-auto-flush` and `--no-db` beside wisps and ignores blank `--transition-comment` on `--dry-run`).
- Does NOT follow `routes.jsonl`; non-empty `policy.yaml` refused by DISC-025.
- Does NOT write or modify `.beads/last-touched`!
- Does NOT check `blocks` dependencies or open dotted children (unlike `close`)!
- Non-dry-run when 0 eligible epics:
  - Does NOT write `issues.jsonl` or `.br_history`, does NOT fail on `--no-db` beside wisps or blank `--transition-comment`.
  - JSON: `{"closed":[],"count":0}\n`; text: `No epics eligible for closure\n`; `-q` without `--json`: nothing.
  - Note: `--no-auto-flush` on non-dry-run `epic close-eligible` is refused (DISC-019).
- Non-dry-run when >= 1 eligible epics:
  - Atomic batch: refused (exit 7, nothing written) if ANY eligible epic has `created_at > now`, or if `--transition-comment` is present and blank/refused or actor > 200 bytes (`is_comment_refused`).
  - Beside a wisp with `--no-db`: refused (exit 7) after copying `issues.jsonl` to `.br_history` (S12.11).
  - Closes each eligible epic in `epic status` order: `status = "closed"`, `updated_at = now`, `closed_at = now`, `close_reason = "All children completed"`, `undeleted_parts` (removes `deleted_at`/`deleted_by`/`delete_reason` only if `deleted_at` was present; keeps `closed_by_session`, `defer_until`, `bypassed_policy` etc.), optional trimmed `--transition-comment` with sequential comment IDs starting at `next_number(kept all)` in `epic status` order and whole-second `created_at`. Writes via `file_after` (in place with DB, sorted by ID with `--no-db`).
  - JSON: `{"closed":[...],"count":N}\n` (IDs in `epic status` order).
  - Text: `✓ Closed N epic(s)\n` followed by `  - {clean(id)}\n` for each (in `epic status` order). `-q` without `--json`: nothing.
- `--dry-run`:
  - JSON: identical to `epic status --eligible-only --json` (even when empty: `[]\n`).
  - Text: `Would close N epic(s):\n` followed by `  - {clean(id)}: {clean(title)}\n` for each (even when 0: `Would close 0 epic(s):\n`). `-q` without `--json`: nothing.
- Plain text (without `--json` and `-q`) refused (DISC-044) when `BR_OUTPUT_FORMAT`/`TOON_DEFAULT_FORMAT` asks for `json`/`toon`, or on a TTY without `--no-color`, `NO_COLOR`, or `TERM=dumb`.

## Shared files touched
- `alone/types.antt`: added stand-in types `gate-GateRecord`, `gate-LegacyGate`, `gate-GateListed` under `-- slice 05: gate`.
- `beads_rattle/specs/Lib.antt`: added `pub mod Epic` and `pub mod Gate` under `-- modules of slice 05: gate, epic`.
- `beads_rattle/src/lib.rt`: added `pub mod epic;` and `pub mod gate;` under `// modules of slice 05: gate, epic`.
- `beads_rattle/proofs/Invariants.antt`: added `use` lines for `Epic` and `Gate` under `-- of slice 05`, and all 19 loop invariants under `-- invariants of slice 05: gate, epic`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod Epic`, `pub mod Gate`, `pub mod VectorsGate` under `-- modules of slice 05: gate, epic`, and re-exported the 16 hand proof answers from `Epic` and `Gate` in the header right above `pub ruleset default_tactic` (AnTT requires `pub from ... use` in the module header, above declarations).
- `shell/src/store.rt`: appended `pub fn gate_rows(state: &State)` to decode `gate_result_history` and `gate_results` from `state.tables` (returning empty on `state.is_replaced`).
- `shell/src/lib.rt`: added `pub mod epic;` and `pub mod gate;` under `// modules of slice 05: gate, epic`.
- `tool/src/main.rt`: added dispatch calls to `shell::gate::run` and `shell::epic::run` under `// slice 05: gate, epic`.

## Open
- None.

## Gates
- `cases`: `188 cases of the slice; 157 are answered by br` (`2 captured, each 3 times with equal results; 13943 in all`)
- `clauses`: `13943 cases, 13943 named by a clause`
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 25, "declarations": 1006, "not_admitted": 0, "left_to_the_build": [], "only_equations": 101, "stand_in_types": true, "seconds": 2.59, "project": null}`
- `plant spec`: `{"verdict": "PASS", "planted": 42, "CAUGHT": 42, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}`
- `build`: `BUILT AND PROVED: bazel build //... exit 0`
- `run`: `161 of 188 cases match the original (stderr not compared), and 27 are refused as agreed in DISC-012, DISC-019, DISC-022, DISC-025, DISC-043, DISC-044. 13755 others weren't asked` (`{"verdict": "PART", "passed": 161, "refused_as_agreed": 27, "failed": 0, "unclear": 0, "pending": 0, "cases": 188, "left_out": 13755, ...}`)
- `plant shell`: `{"verdict": "PASS", "planted": 18, "CAUGHT": 18, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}`
- `plant code`: not planted (stopped per owner order: PLANT IS OFF; 4/4 `gate.rt` bugs caught before stop; `slices/05-gate/code-bugs.toml` written with 8 bugs)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 254, "0": 746}, "asked": {}, "differing": [], "refused": 1, "refused_cases": [869], "stderr": false, ...}` (case 869: `odd=True` JSONL under `--no-db`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 225, "0": 775}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}`
- `run-all`: not run (off per coordinator order; the join runs all cases itself)
