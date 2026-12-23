# Notes on slice 27, `27-edge-num` (round 2)

## Scope (9 DISCs, 40 existing refused cases)

Round 2 slice in `trees/27-edge-num/`. Targets the 9 parser/limit/number/date discrepancies across 40 previously refused cases (all 40 listed in `slices/27-edge-num/answered.txt`, all 40 verified matching `br` 0.7.6 goldens byte-for-byte) plus 106 new `edgenm_*` cases (105 matching `br` + 1 agreed `DISC-057` refusal).

## Status of each DISC

- **DISC-004** (11 cases) — **Answered in full.** Lenient `chrono::DateTime<Utc>::from_str` parsing for `issues.jsonl` dates (years of 1–4 unsigned digits or `+`/`-` signed digits in `0..=9999`, 1–2 digit month/day/hour/minute/second, leap second `:60[.frac]`, Unicode whitespace around date/time/zone, short offsets without `:`, `UTC` case-insensitively, U+2212 `−` sign); strict RFC 3339 (with leap second `:60`) and `%Y-%m-%d` short/signed calendar dates for CLI options (`defer --until`, `update`/`create` `--due`/`--defer`, `changelog --since`, `audit`/`lint`); leap-second `defer_until` treated as never elapsed in `ready` (`defer = too_large`).
- **DISC-014** (10 cases, including 5 `db_*_lived_far_most` cases) — **Answered in full.** Removed the `2^62` comment ID cap; full `i64` comment ID range (`-2^63 ..= 2^63 - 1`, `9223372036854775807`) supported in JSONL and SQLite import; sequential allocation overflow check (`comments_fit` / `nums_fit`) on import, `has_comment_room` / `has_comment_room_with` on write commands (`comments add`, `update`, `close`, `reopen`, `defer`, `undefer`), and `merge.rt::stored` overflow guard in shell.
- **DISC-010** (7 cases) — **Answered in full.** Exact IEEE-754 `f64` finiteness check (`EdgeNum.is_f64_finite`, threshold `(2^54 - 1) * 2^970`) on JSON numbers in dependency `metadata`; duplicate dependencies are deduplicated by `(depends_on_id, type)` (latest `created_at`, first on tie) before validating `metadata` (`kept_metadata` / `kept_metadata_of`).
- **DISC-057** (5 cases) — **Answered in full for JSON; answered in part for YAML.**
  - **JSON (`beads_rattle` core, S31.6 / S46.1)**: All finite JSON numbers normalized in core (`EdgeNum.canon_number`): integers in `u64` or negative `i64` (excluding `-0`) stay exact integers; `-0`, fractions, exponents, and integers beyond `i64`/`u64` convert to exact nearest IEEE-754 `f64` (ties to even; values `>= (2^54 - 1) * 2^970` refused) and format with Dragon4 shortest round-trip decimal + `zmij` rules (`-5 <= exp <= 15` fixed with `.0`, else `e+`/`e-`).
  - **YAML (`shell/src/changing.rt`, S46.2)**: Supports anchors (`&name`), aliases (`*name`), floats/exponents/`-0`/`+int`, `0x` hex and `0o` octal integers, leading-zero strings (`010` -> `"010"`), `.inf`/`.nan` -> `null`, literal (`|`) and folded (`>`) block scalars (with `-`/`+` chomp and explicit indent `1..=9`), compact sequence-of-mappings (`- k: v`), literal `<<` keys, and `---`/`...` markers.
  - **Remaining under DISC-057**: YAML 1.2 constructs outside the above in `--agent-context @file.yaml`/`.yml` — specifically multiline plain/quoted scalars (e.g. `edgenm_ctx_yaml_multiline`), explicit `?` mapping keys, YAML tags (`!tag`), non-string mapping keys, and multi-document streams — stay refused with status 7 in the shell reader. Porting them would require a full YAML 1.2 event-stream parser matching `serde_yml`. How many `--agent-context` YAML files use those constructs is not counted (count `@*.yaml`/`@*.yml` arguments containing multiline plain/quoted scalars, `?` keys, tags, or multi-doc streams).
- **DISC-030** (2 cases) — **Answered in full.** Shell `write.rt::database_second` emulates SQLite's `datetime('now')` Julian-day IEEE-754 `f64` arithmetic bit-for-bit in `u128` (`f64_from_u128_pow2`, `f64_add`, `f64_div_u64`) across the entire `1970..9999` range (including before 2014-11-10 and after 2106-02-07).
- **DISC-032** (2 cases) — **Answered in full.** Level-synchronous BFS `Cycles.hop` / `Cycles.hops` enforces `br`'s exact `DEPENDENCY_TRAVERSAL_MAX_DEPTH = 500` hop cap (`hops (least len 500)` in `Dep.is_reached` and `Changing.is_parent_reached`, `hops (least len 499)` in `Create.is_ringed`).
- **DISC-011** (1 case) — **Answered in full.** Comments with `id <= 0` may share an `id` even when bodies differ (`Issues.go_together` / `is_same_comment` / `has_same_comment`); only exact semantic duplicates `(id, author, text, created_at)` on one issue collapse in `Relations.said_from` and `Issues.numbers_from`.
- **DISC-002** (1 case) — **Answered in full.** Unbounded JSON nesting depth on `issues.jsonl` lines (`Json.split` / `deep_split_run`, using `Vec<bool>` stack), while preserving the depth-127 cap on `serde_json::Value` (`Json.is_json`, dependency `metadata`, `--agent-context`).
- **DISC-006** (1 case) — **Answered in full.** Removed `"revision"` from `Fields.comment_fields` so comment `revision` is treated as an unknown field and ignored.

## Files added and modified

### New files
- `beads_rattle/specs/EdgeNum.antt`: `is_f64_finite`, base-`2^32` limb ops, `dec_to_f64_bits`, Dragon4 + `f64_to_zmij`, `canon_number`
- `beads_rattle/src/edge_num.rt`: total verified implementation of `EdgeNum`
- `beads_rattle/proofs/EdgeNum.antt`: proofs for `asking::split_slice`, `edge_num` bounds/overflows/return paths, and `issues::nums_fit`
- `slices/27-edge-num/`: `prefix`, `answered.txt`, `cases.py`, `differences.tsv`, `DISCREPANCIES.md`, `SPEC.md`, `vectors.py`, `random.py`, `try.py`, `NOTES.md`

### Modified `beads_rattle/specs/`
- `Lib.antt`: added `pub mod EdgeNum`
- `Fields.antt`: removed `"revision"` from `comment_fields`
- `Json.antt`: added `deep_split_run` / `deep_next_need` / `deep_next_inside` / `deep_outer_*`; updated `split` to unbounded depth while keeping `walk` (127) for `is_json`
- `Dates.antt`: leap second `:60` in `is_possible` / `date_at`; split strict `date_rfc3339`/`is_rfc3339`, `%Y-%m-%d` `calendar_ymd`/`is_calendar_ymd`, and lenient `date` (`skip_ws`, `take_digits`, `is_valid_year_digits`, `year_digits_of`, `after_year`, `parse_zone`, `parse_time`)
- `Cycles.antt`: added level-synchronous BFS `hop` and `hops`
- `Dep.antt`: `is_reached` uses `hops (least (length issues) 500)`
- `Create.antt`: `is_ringed` uses `hops (least (length issues) 499)`
- `Changing.antt`: `is_parent_reached` uses `hops (least (length issues) 500)`; `flexible_trimmed` uses `date_rfc3339` and `calendar_ymd`; `canon_tokens` delegates `Number` to `EdgeNum.canon_number`
- `Issues.antt`: `is_f64_finite` in `are_moderate`; split `is_dep_row`/`are_dep_rows`/`kept_metadata`; removed `2^62` cap; added `is_same_comment`/`has_same_comment`/`go_together`; `defer_in` leap-second handling; added `is_num_used`/`nums_fit`/`issues_nums`/`comments_fit` and split `read_raw`/`read`
- `Fast.antt`: added `all_dep_rows`, `kept_metadata_of`, updated `all_dependencies` and `numbers_of` (`List (List Part)`)
- `Relations.antt`: updated `said_from` to exact semantic duplicate collapse (`List (List Part)`)
- `Write.antt`: added `has_comment_room`, updated `add_page` to check room before appending
- `Update.antt`, `Close.antt`, `Reopen.antt`: added `has_comment_room` check; `Update.antt` uses `is_rfc3339`/`date_rfc3339`
- `Later.antt`: `parse_until` uses `date_rfc3339` and `calendar_ymd`; `deferred_with` and `undeferred_with` check `has_comment_room` (`count_status_transitions`)
- `Auditing.antt`, `Lint.antt`: CLI date options use `date_rfc3339` and `calendar_ymd`

### Modified `beads_rattle/src/`
- `lib.rt`: added `pub mod edge_num;`
- `fields.rt`: removed `"revision"` from `is_comment_field`
- `json.rt`: updated `split` to unbounded `Vec<bool>` stack (`last_bool`, `pop_bool`, `deep_next_need`, `deep_step_inside`, `deep_flush`, `deep_take_outer`)
- `dates.rt`: leap second `:60`, `date_rfc3339`, `is_rfc3339`, `calendar_ymd`, `is_calendar_ymd`, lenient `date` (`byte_at`, `next`, `is_date_sep`, `skip_ws`, `take_digits`, `is_valid_year_digits`, `year_digits_of`, `after_year`, `parse_zone`, `parse_time`)
- `cycles.rt`: added `hop`, `hops`, `cap`
- `dep.rt`: `is_reached` uses `hops(cap(issues.len(), 500), ...)`
- `create.rt`: `is_ringed` uses `hops(cap(issues.len(), 499), ...)`
- `changing.rt`: `is_parent_reached` uses `hops(cap(issues.len(), 500), ...)`; `flexible_trimmed` uses `date_rfc3339` & `calendar_ymd`; `canon_tokens` uses `edge_num::canon_number`
- `issues.rt`: `is_f64_finite` in `are_moderate`; `is_dep_row`/`all_dep_rows`/`kept_metadata_of`; removed `2^62`; `is_same_comment`/`has_same_comment`/`go_together`/`clone_*_in`/`numbers_of`; `defer_in` leap second; `kept_nums`/`nums_fit`/`comments_fit`/`read_raw`/`read`
- `fast.rt`: `read` checks `comments_fit(&all)`
- `comments.rt`: `said_from` exact semantic duplicate collapse
- `write.rt`: added `has_comment_room_with`, room check in `add_page`
- `update.rt`, `close.rt`, `reopen.rt`, `later.rt`: `has_comment_room_with` checks; `update.rt`/`later.rt` use `date_rfc3339`/`is_rfc3339`/`calendar_ymd`
- `auditing.rt`, `lint.rt`: use `date_rfc3339`/`is_rfc3339`/`calendar_ymd`
- `asking.rt`: `split_slice` calls `json::split(toks.to_vec())` directly (unbounded depth)
- `saidlist.rt`: flattened `csv_value` early returns to keep proof obligations small with expanded `Dates.date`

### Modified `beads_rattle/proofs/`
- `Lib.antt`: added `EdgeNum` and `VectorsEdgeNum`, exported all new slice 27 proofs
- `Facts.antt`: updated `said-none` to `List (List Part)`
- `Laws.antt`: updated `joined-read` (`read_raw`), `dependencies-inner` (`all_dep_rows-inner`, `kept_metadata-inner`), `numbers-comments`; added `is_num_used-eq`, `pow2_small-pos`/`mono`, `pow10_small-pos`/`mono`, `mul-le`, `nat-suc`, `extract_f64_dist`, `dragon_choice_eq`, `dragon_run_dist`
- `Rings.antt`, `Cycles.antt`: added `hops-still` and `cycles-hops-returns-then-eq`
- `Quick.antt`: updated `fast-read-returns`, added `fast-read-returns-in_err-all` and `fast-read-returns-then-not-comments_fit`
- `Changing.antt`: updated `changing-canon_tokens-returns-in-Number` for `EdgeNum.canon_number`
- `Steps.antt`: updated `comments-said_from-loop-part-preserved` for `has_same_comment`
- `SaidShow.antt`: added `saidshow-push_due_line-returns`
- `Coordination.antt`: added `coordination-parse_res_jsonl-returns-else-parse_res_line`
- `Invariants.antt`: updated/added invariants and termination measures for `json`, `dates`, `cycles`, `issues`, `later`, `edge_num`

### Modified `shell/src/`
- `write.rt`: `database_second` pure-`u128` IEEE-754 `f64` Julian-day emulation (`f64_from_u128_pow2`, `f64_add`, `f64_div_u64`)
- `store/merge.rt`: `stored` returns `Option<Vec<Remark>>` and refuses on `9223372036854775807 <= base`, propagated via `?` in `imported`
- `changing.rt`: YAML-to-JSON reader (`normalize_yaml_number`, `plain_scalar_to_json`, `split_anchor`, `parse_block_scalar_header`, `parse_block_scalar`, `parse_value_after_header`, `parse_block_map_with_first`, `parse_block_seq`, `parse_flow_*`, `yaml_to_json`)

## Planted bugs

Not planted (round 2 owner order: `plant` is off).

## Gates

- `cases`: `106 cases of the slice; 81 are answered by br` (exit 0)
- `clauses`: `17851 cases, 17851 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 31, "declarations": 1551, "not_admitted": 0, "left_to_the_build": [], "only_equations": 96, "stand_in_types": true, "seconds": 1.42, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `{"verdict": "PART", "passed": 105, "refused_as_agreed": 1, "failed": 0, "unclear": 0, "pending": 0, "cases": 106, "left_out": 17745, "stderr": false, "port": ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads"], ...}` (exit 0)
- `run-all`: `{"verdict": "PASS", "passed": 16039, "refused_as_agreed": 1812, "failed": 0, "unclear": 0, "pending": 0, "cases": 17851, "left_out": 0, "stderr": false, "port": ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads"], ...}` (exit 0; all 40 `answered.txt` cases and all 17,851 cases pass with 0 failures)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 787, "7": 213}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 776, "7": 224}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)

## OPEN

(None.)
