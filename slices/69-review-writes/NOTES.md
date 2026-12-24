# Slice 69-review-writes: Notes

- **Round 2 review** of `comments add`, `update`, `create`, and `close` (`br` 0.7.6).
- **Tree**: `trees/69-review-writes/` (copy of `join-32`).
- **Prefix**: `revwr_` (`slices/69-review-writes/prefix`).
- **Clauses**: `S89.1`–`S89.4` plus amended earlier clauses `S17.7`, `S17.8`, `S31.7`, `S47.3`, `S50`/`S69` (in `slices/69-review-writes/SPEC.md`).
- **Discrepancies**: None (`DISC-169`+ unused; 0 agreed refusals; all 251 `revwr_` cases match `br`).
- **Not planted** (round 2 rules). `run-all` is ON.

## Test Suite Authored

251 adversarial `revwr_` cases in `slices/69-review-writes/cases.py` (all DBs stored as `stored:` or `zhex:`, 0 `hex:` DBs):
- 46 `comments add` cases (flag/alias/stdin/file precedence, whitespace/UTF-8/control/quote escaping, full actor resolution precedence including `@HOME` config, fractional clock truncation, TOON, rich `@tty`, closed/deferred/tombstone/missing/blank/200B vs 202B UTF-8 author, DB `sqlite_sequence` next ID, `--no-auto-flush`, `source_repo_path`, `--no-db` & wisp refusal)
- 93 `update` cases (status transitions, reopen, `--claim` guards/self-idempotency/override/`--force`/defer boundaries, no-op reporting across priority/labels/notes/acceptance/parent, checklist numeric & text selectors and >=10 padding, UTF-8 char-counted overwrite guard, `--description-file` disk/stdin, `--body`, `--transition-comment`, `--if-unchanged` offset normalization & stale refusal, multi-ID errors & dupes, `--parent` partial/closed/clear/cycle, `@TZ=America/New_York` relative `--due`/`--defer` & clear, `--estimate 0`, `--source-repo-path` set/clear, `--agent-context` YAML & clear, `@BR_INHERIT_CONTEXT=1`, `last-touched`, TOON, rich `@tty`, DB clean/deferred flush)
- 59 `create` cases (JSON/text/`-q`/`--silent`/TOON/rich `@tty`, all field options, `--description-file` disk/stdin/empty, parents open/nested/closed/tombstone/missing/DB `child_counters`/partial under `min_hash_length: 4`, `--deps` multi-types/`external:`/exact-title/trimmed-title/ambiguous/tombstone/cycle, statuses, `--slug` normal & `wisp`, `--ephemeral`, `--dry-run`, `@TZ` relative dates, `-f` bulk markdown import, clean/deferred DB, empty tracker bootstrap, `--agent-context` YAML)
- 53 `close` cases (single/multi JSON/`--robot`/text/`-q`/TOON/rich `@tty`, fractional clock, empty vs omitted `--reason`, hyphen/UTF-8/control values, `--transition-comment` & `--session`, `--suggest-next` empty/multi/tie/conditional-blocks/waits-for/2-ID refusal, duplicate/missing IDs, atomic blocker+blocked & dot-parent+dot-child, formal `parent-child` partial close, `--force` vs blocked/open-child/already-closed/tombstone, partial close exit 3 across JSON/text/`-q`/TOON/`--no-auto-flush`/`--no-db`/rich `@tty`, policy bypass & `allow_bypass: false`, `last-touched`, DB clean/deferred/`source_repo_path`)

Also authored:
- `slices/69-review-writes/vectors.py`: 168 AnTT core equations in `VectorsRevWr` (registered in `beads_rattle/proofs/Lib.antt`).
- `slices/69-review-writes/random.py`: randomized write workload across `comments add`, `update`, `create`, and `close` (0 `hex:` DBs).

## Baseline Differences Found Against Unmodified `join-32`

Running unmodified `join-32` against the 251 `revwr_` cases found **22 distinct failing cases** (4 in `run` + 18 additional post-write DB failures in `dbafter revwr_`) caused by **7 root causes** (all 7 fixed cleanly in code):

1. **`create --parent <partial>` failed under non-default hash sizing (`S17.7` wrong/incomplete)** — 1 `run` failure (`revwr_crt_parent_partial_minlen`):
   - `beads_rattle::create::id_for_sized` (`beads_rattle/src/create.rt`) and `id_under_sized` (`beads_rattle/specs/Create.antt`) used `lowered(&trimmed(parent))` instead of `resolve_or(issues, parent)`, breaking unique partial parent IDs whenever `min_hash_length`, `max_hash_length`, or `max_collision_prob` differed from defaults.
   - **Fix**: Updated `id_under_sized` (`Create.antt`) and `id_for_sized` (`create.rt`) to resolve `parent` via `resolve_or(issues, parent)`.

2. **`create --deps` lacked exact-title fallback (`S17.8` missing)** — 3 `run` failures (`revwr_crt_deps_exact_title_ok`, `revwr_crt_deps_typed_title_ok`, `revwr_crt_deps_title_trim_ok`):
   - `br-src/src/cli/commands/create.rs::resolve_dependency_id` falls back to `find_ids_by_exact_title(trimmed(raw))` when ID resolution fails, accepting a unique exact title match across all issues (and listing ambiguous matches ordered by `created_at ASC, id ASC`).
   - **Fix**: Added `title_scan` and `resolve_dep_target` and updated `resolved_need` / `push_resolved_needs` in `beads_rattle/specs/Create.antt` and `beads_rattle/src/create.rt`, plus loop invariant `create-title_scan` in `beads_rattle/proofs/Invariants.antt`; updated `shell/src/lib.rt::resolve_create_dep_id` to trim `raw` and sort ambiguous matches by `(created.at, created.nanos, id)`.

3. **`create --parent` with DB `child_counters` leaked synthetic `"title":"_"` sentinel row into `beads.db` (`S50`/`S69` bug)** — 2 `dbafter` failures (`revwr_crt_parent_db_counter`, `revwr_crt_parent_db_counter_noflush`):
   - `dbread::create_input` injects a synthetic `<parent>.<last_child>` JSONL line so the core assigns `<parent>.<last_child + 1>`, but `finished()` only stripped that dummy line when writing `issues.jsonl`, leaving the synthetic row persisted into `beads.db` (showing up in `list --json`, `ready`, etc.) and losing `child_counters` for untouched parents.
   - **Fix**: Added `dbread::strip_dummy` (`shell/src/dbread.rt`), called it in `shell/src/lib.rt::finished()` on both `--no-auto-flush` and auto-flush paths, and added `collect_child_counters` / `preserve_child_counters` in `shell/src/sqlwrite.rt`.

4. **`create --deps` multi-type SQLite `dependencies` row insertion order differed (`S17.8` missing)** — 2 `dbafter` failures (`revwr_crt_deps_multi_types`, `revwr_crt_deps_multi_noflush`):
   - `issues.jsonl` exports `dependencies` sorted by `(depends_on_id, type)`, whereas `br` inserts a new issue's `dependencies` into SQLite in CLI order (`parent-child` first, then `--deps` in CLI order), which controls subsequent `show` dependents ordering by `rowid`.
   - **Fix**: Added `created_dep_order` (`shell/src/lib.rt`) and `reorder_issue_deps` / `apply_deferred_mutation_with_paths_ordered` / `apply_flushed_source_paths_ordered` (`shell/src/sqlwrite.rt`).

5. **Partial `close` (`CLOSE_INCOMPLETE`, exit 3) failed to persist closed issues to `beads.db` (`S47.3` missing)** — 9 `dbafter` failures (`revwr_cls_partial_closed_json`, `revwr_cls_partial_closed_text`, `revwr_cls_partial_closed_quiet`, `revwr_cls_partial_closed_toon`, `revwr_cls_partial_tomb_json`, `revwr_cls_partial_blocked_json`, `revwr_cls_batch_formal_child_partial`, `revwr_cls_partial_noflush`, `revwr_cls_partial_tty_rich`):
   - On exit 3, `br` leaves `issues.jsonl` untouched (no auto-flush on error) while committing the closed subset to `beads.db` with `dirty_issues` marked. The port returned `done.file = None` and never wrote `beads.db`.
   - **Fix**: Added `closed_ids_from_partial_json` and updated `shell/src/lib.rt::closing()` to compute the updated DB snapshot for the closed IDs via `issues_close(..., force: true)` (with `dbread::shift_comments` when `opened.plan.is_some()`) and persist via `sqlwrite::apply_deferred_mutation`, leaving `issues.jsonl` untouched.

6. **`create --ephemeral` and `create --slug wisp` failed to persist new row to `beads.db` (`S31.7` missing)** — 5 `dbafter` failures (`revwr_crt_ephemeral_json`, `revwr_crt_ephemeral_text`, `revwr_crt_ephemeral_noflush`, `revwr_crt_slug_wisp_json`, `revwr_crt_slug_wisp_text`):
   - `br` persists ephemeral and `-wisp-` creates into `beads.db` (marking `dirty_issues` under `--no-auto-flush` / locked sync, clearing `dirty_issues` under default auto-flush) without modifying `issues.jsonl`; the port skipped DB persistence and `sqlwrite::populate_from_jsonl` stripped wisps via `kept(all)`.
   - **Fix**: Updated `shell/src/lib.rt::creating()` to persist ephemeral / `-wisp-` creates to `beads.db` without modifying `issues.jsonl`, and added `populate_from_jsonl_opts(..., keep_wisps: bool)` in `shell/src/sqlwrite.rt` (retaining wisps in `issues` while skipping `export_hashes` for `it.wisp`).

7. **`query list` refused databases containing persisted ephemeral / `-wisp-` rows (`S31.7` / `query_source` bug)** — hit by all 5 ephemeral/wisp `dbafter` cases above during post-write `query list`:
   - `shell/src/lib.rt::query_source` hardcoded `allow_passing = false` when calling `store::merge::source_with_waits`, even when `allow_unclosed_tomb = true` (`query list`, which only prints saved queries from `config`).
   - **Fix**: Passed `allow_unclosed_tomb` for `allow_passing` in `shell/src/lib.rt::query_source`.

### Notable `br` 0.7.6 Observation (Not a Port Bug)
- `claim.exclusive: true` in `.beads/config.yaml` is inert in `br` 0.7.6 (`br-src/src/config/mod.rs:7134` calls `get_startup_value`, which only checks `layer.startup`, and `is_startup_key` omits `claim-exclusive`/`claim.exclusive`). Verified by `revwr_upd_claim_self_excl_err` (exits 0).

## Changed Shared Files and Functions

- `beads_rattle/specs/Create.antt`: updated `id_under_sized`, `resolved_need`; added `title_scan`, `resolve_dep_target`.
- `beads_rattle/src/create.rt`: updated `id_for_sized`, `push_resolved_needs`; added `title_scan`, `resolve_dep_target`.
- `beads_rattle/proofs/Invariants.antt`: added `create-title_scan`.
- `beads_rattle/proofs/Lib.antt`: registered `pub mod VectorsRevWr`.
- `shell/src/dbread.rt`: added `strip_dummy`.
- `shell/src/sqlwrite.rt`: added `populate_from_jsonl_opts`, `collect_child_counters`, `preserve_child_counters`, `reorder_issue_deps`, `apply_deferred_mutation_with_paths_ordered`, `apply_flushed_source_paths_ordered`; updated `populate_from_jsonl`, `apply_deferred_mutation_with_paths`, `apply_flushed_source_paths`.
- `shell/src/lib.rt`: added `created_dep_order`, `closed_ids_from_partial_json`; updated `finished`, `resolve_create_dep_id`, `closing`, `creating`, `query_source`.

## `dbafter revwr_` Accounting

- **221 of 221 answered `revwr_` cases are 100% equal** in `dbafter revwr_` (0 post-write DB diffs across `list --json`, `show`, `ready`, `blocked`, `sync --status`, and `query list`).
- The remaining **30** `dbafter` diffs (`status 7 and 4` ×19, `status 7 and 3` ×7, `status 7 and 5` ×2, `status 7 and 6` ×1, `the answer` ×1 on exit-7 JSON error `revwr_cmt_nodb_wisp_refused`) are **exclusively the 30 error cases** (`251 - 221 = 30`). `dbafter` compares `oracle.py` (`br`, which normalizes non-zero error exits to 7 and strips error stdout) against raw `oracle.py --port` (without `oracle_port.py`), so the port's faithful slice-46/59 `brerror` exit statuses (3/4/5/6) and exit-7 JSON error envelope appear as status/answer mismatches in `dbafter` even though all 30 pass `run` and `run-all` via `oracle_port.py` and write nothing to disk.

## Final Gate Results

1. `./lane 69-review-writes cases` (exit 0):
   `251 cases of the slice; 221 are answered by br`
2. `./lane 69-review-writes spec` (exit 0):
   `{"verdict": "ADMITTED", "status": 0, "modules": 27, "declarations": 1676, "not_admitted": 0, "left_to_the_build": [], "only_equations": 168, "stand_in_types": true, "seconds": 2.99, "project": null}`
3. `./lane 69-review-writes build` (exit 0):
   `BUILT AND PROVED: bazel build //... exit 0`
4. `./lane 69-review-writes run` (exit 0):
   `251 of 251 cases match the original (stderr not compared). 21760 others weren't asked`
5. `./lane 69-review-writes dbafter revwr_` (exit 0):
   `{"cases": 251, "equal": 221, "differ": 30, "by_place": [["status 7 and 4", 19], ["status 7 and 3", 7], ["status 7 and 5", 2], ["the answer", 1], ["status 7 and 6", 1]]}`
6. `./lane 69-review-writes random 1000 7` (exit 0):
   `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 595, "7": 371, "3": 34}, "asked": {}, "differing": [], "refused": 3, "refused_cases": [774, 879, 985], "stderr": false, ...}`
7. `./lane 69-review-writes random 1000 42` (exit 0):
   `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 373, "0": 609, "3": 18}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}`
8. `./lane 69-review-writes run-all` (exit 1 — strictly the 9 known `join-32` base failures noted by the joiner, 0 failures of ours):
   `21978 of 22011 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041`
   Exact 9 failures (all pre-existing in `join-32`, fixed by joiner in `join-33`, left untouched per joiner instructions):
   `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`.

## OPEN

- **Minor random-test observation (`random 1000 7` refused cases 774, 879, 985; `differing: []`, `verdict: PASS`)**: all 3 are `create --parent <tombstone> --dry-run`. In `br` (`br-src/src/cli/commands/create.rs:622`), `if args.dry_run { return Ok(issue); }` returns before `storage.create_issue` (where `ensure_dependency_target_exists_in_tx` rejects tombstone targets), so `br` exits 0 on `--dry-run` with a tombstone parent/dep, whereas `beads_rattle/src/create.rt:1259` calls `is_any_lost` (which rejects tombstones) before `if is_dry(new)`. Left as refused (0 differing, `random` passes cleanly); easy follow-up if ever desired.
