# Slice 26-edge-text NOTES

## Goal
Answer what `br` 0.7.6 answers and the joined port (`trees/26-edge-text/`) still refused under 11 DISC numbers (all 89 agreed refusal cases across `differences-base.tsv` and `slices/*/differences.tsv`), proved equal to the AnTT spec and verified against `br` 0.7.6.

## Status of DISC Numbers (All 11 Answered in Full — 89 / 89 Cases in `answered.txt`)
- **DISC-005** (33 cases) — **answered in full**: Unicode 17.0 `str::to_lowercase()` for statuses, `issue_type`, and `dep.type`; spaces/colons/controls/non-ASCII permitted in custom statuses & types (no NUL, `<= 50` chars); JSONL-load-only `done`/`complete`/`completed`/`finished`/`resolved` alias after trimming; human output sanitizes controls; `dep.type` allows arbitrary UTF-8 with no 50-char limit and no NUL check.
- **DISC-033** (19 cases) — **answered in full**: `update --check-acceptance` and `--uncheck-acceptance` use full Unicode 17.0 `str::to_lowercase()` (including Greek final sigma, `İ` -> `i\u0307`, `K` -> `k`, `ß`, Roman/circled chars).
- **DISC-039** (10 cases) — **answered in full**: non-ASCII `--status`, `--type`, `--desc-contains`, and `--notes-contains` on `list`, `search`, `ready`, and `blocked`, plus `search --sort title` with client-side filters over non-ASCII titles using Unicode 17.0 `str::to_lowercase()` (`search` `--desc-contains`/`--notes-contains` use `regex` simple case folding).
- **DISC-003** (7 cases) — **answered in full**: JSON scanner preserves `\u0000` and tags lone surrogates with sentinel byte `255` so unknown fields (`IgnoredAny`) accept both `\u0000` and lone surrogates, while known string fields and object keys reject lone surrogates, `dep.metadata` accepts `\u0000` and rejects lone surrogates, and unvalidated fields (`sender`, `close_reason`, `dep.type`, `comment.author`, `source_repo`) skip NUL checks.
- **DISC-036** (5 cases) — **answered in full**: `show` wrapping uses full `unicode-width 0.2.2` reverse state-machine display width (`str_width`) covering all class-9 context-dependent sequences (ZWJ emoji families, regional indicator flags, skin-tone modifiers, VS15/VS16/VS123, keycap, Arabic lam-alef, Khmer, Tifinagh, Kirat Rai, tag flags).
- **DISC-040** (5 cases) — **answered in full**: `ready --parent` / `--epic` trims, lowercases, and resolves partial/spaced/non-ASCII IDs via `resolve_id` (exact -> `{prefix}-` -> unique hash substring) using configured `issue_prefix`; `ready --assignee` (no value) resolves actor via `setting::build_startup_layer` (handling `Actor: bob`, `actor: true`, numeric/YAML values, home config files, and case-insensitive `BD_actor`).
- **DISC-013** (3 cases) — **answered in full**: `list --status` trims Unicode whitespace before checking `all`; `lint -t` / `-s` normalize via Unicode 17.0 `str::to_lowercase()`.
- **DISC-016** (2 cases) — **answered in full**: `search` with non-ASCII queries uses `regex-syntax 0.8.12` `CASE_FOLDING_SIMPLE` (`simple_fold`) across JSON, text, and CSV outputs.
- **DISC-038** (2 cases) — **answered in full**: `blocked --wrap` and `blocked --detailed --wrap` use exact `unicode-width 0.2.2` `truncate_title` (`str_width` + `single_char_width`).
- **DISC-008** (2 cases) — **answered in full**: JSONL load trims Unicode whitespace around `external_ref` before blank/internal-whitespace/length/NUL/duplicate checks (CLI `create`/`update --external-ref` remain untrimmed).
- **DISC-110** (1 case) — **answered in full**: `coordination status` text truncation uses exact `unicode-width 0.2.2` `truncate_title` for titles and comments with combining marks or any non-ASCII codepoints.

Remaining refusals: **none** (`DISCREPANCIES.md` and `differences.tsv` are empty).

## Process Notes
- Planted bugs (steps 6 and 9): **not planted** (owner order: PLANT IS OFF).
- `run-all`: **OFF** (owner order).

## New Files
- `slices/26-edge-text/`: `prefix`, `SPEC.md`, `NOTES.md`, `DISCREPANCIES.md`, `differences.tsv`, `answered.txt`, `cases.py`, `vectors.py`, `random.py`, `tables.py`, `try.py`.
- `beads_rattle/specs/EdgeTable.antt`: Generated Unicode 17.0 case/class tables, `regex-syntax 0.8.12` simple case-folding table, and `unicode-width 0.2.2` lookup tables.
- `beads_rattle/specs/EdgeText.antt`: Spec for `trimmed_edge`, UTF-8 encode/decode, `uni_lower`, `uni_upper`, `simple_fold`, `str_width`, `truncate_title`, and `resolve_id`.
- `beads_rattle/src/edge_table.rt`: Generated Rattle tables and lookups (`lookup_span`, `lookup_case`, `lookup_multi`, `lower_one`, `upper_one`, `upper_multi`, `fold_one`, `case_class_of`, `width_raw_of`, `is_non_trans_zw`, `is_emoji_pres`, `is_text_pres`, `is_emoji_mod`).
- `beads_rattle/src/edgetext.rt`: Total Rattle implementation of `EdgeText` (`WidthStep`, `WidthAcc`, `after_ws`, `before_ws`, `trimmed_edge`, `utf8_len`, `utf8_code`, `code_at`, `codes_of`, `encode_codes`, `has_cased_fwd`, `sigma_lower`, `next_before_cased`, `lower_codes`, `uni_lower`, `ascii_uppered`, `upper_codes`, `uni_upper`, `fold_codes`, `simple_fold`, `has_bit`, `is_lig_trans_info`, `set_zwj_bit`, `is_ep_info`, `is_zwj_ep_info`, `set_ep_info`, `unset_ep_info`, `is_tp_info`, `set_tp_info`, `unset_tp_info`, `is_vs123_info`, `set_vs123_info`, `unset_vs123_info`, `step_of`, `lookup_width_special`, `lookup_width`, `is_trans_zw`, `is_lig_trans_char`, `is_arabic_lam`, `is_tifinagh_base`, `is_zwj_trigger`, `is_tag_d_prev`, `is_tag_flag_prev`, `in_range`, `width_match_lig`, `width_match_emoji`, `width_match_tag`, `width_match_kirat`, `width_match_all`, `width_after_vs`, `is_vs123_quote`, `width_non_ascii_ctx`, `width_after_ep`, `width_in_str`, `apply_add`, `width_step_acc`, `width_rev`, `str_width`, `single_char_width`, `take_by_width`, `truncate_title`, `free_of_byte`, `last_byte`, `first_byte`, `has_id`, `behind_next`, `matches_hash`, `matching_ids`, `only_id`, `resolve_sub`, `resolve_norm`, `resolve_id`).
- `beads_rattle/proofs/EdgeText.antt`: Proofs for `edge_table` ASCII fast paths and `edgetext` loop invariants / return goals.

## Changed Existing Files and Functions

### Standalone Types and Specs
- `alone/types.antt`: added `edge_table-Span`, `edge_table-CaseSpan`, `edge_table-MultiSpan`, `edgetext-WidthStep`, `edgetext-WidthAcc`.
- `beads_rattle/specs/Lib.antt`: registered `pub mod EdgeTable`, `pub mod EdgeText`.
- `beads_rattle/specs/Json.antt`: `add`, `in_text`, `escape`, `unit`, `has_255`, `has_lone_token`, `has_lone_tokens`, `strip_lone`, `scan_raw`, `scan`.
- `beads_rattle/specs/Fields.antt`: `fits_token`, `fit_all`.
- `beads_rattle/specs/Fast.antt`: `line_of`.
- `beads_rattle/specs/Record.antt`: `parts_of_line`.
- `beads_rattle/specs/Write.antt`: `link_kind`.
- `beads_rattle/specs/Issues.antt`: `status_of`, `is_good_status`, `is_good_kind`, `all_texts`, `is_dependency`, `is_comment`, `is_short`, `is_title`, `is_reference`, `status_in`, `kind_of`, `has_good_texts`, `reference_in`, `bond`, `add_line`.
- `beads_rattle/specs/Checklist.antt`: `named`, `number_named`, `meant`.
- `beads_rattle/specs/Listing.antt`: `state_asked`, `asks_all`, `is_kind_asked`, `is_good_filter`.
- `beads_rattle/specs/Search.antt`: `is_in_folded`, `is_in_one_folded`, `is_in_issue_folded`, `hits_folded`, `search_hits`, `is_good_question`, `search_page`.
- `beads_rattle/specs/Sifting.antt`: `has_deferred_word`, `matches_opt_folded`, `sort_key_search`, `is_good_list_query`, `is_good_search_query`, `sift_search_items`, `search_found`, `search_page`, `resolved_parent`, `is_good_parent_with`, `is_good_ready_with`, `ready_page_with`, `ready_with_prefix`, `ready`, `is_good_blocked_query`.
- `beads_rattle/specs/Lint.antt`: `is_good_lint_kind`, `is_good_lint_status`, `is_lint_kind_match`, `is_lint_status_match`.
- `beads_rattle/specs/Update.antt`: `wanted`, `is_status_refused`, `is_text_refused`, `named_one`, `is_progress`, `status_turned`.
- `beads_rattle/specs/Create.antt`: `status_for`, `dry_answer`, `create_page`, `import_try_one`.
- `beads_rattle/specs/Reopen.antt`: `skipped_row`.
- `beads_rattle/specs/Dep.antt`: `dep_add`, `is_removal_refused`, `kind_removed`.
- `beads_rattle/specs/SaidShow.antt`: `text_width`, `can_wrap`, `show_header`.
- `beads_rattle/specs/SaidList.antt`: `fits_wrap`, `cut_title`, `search_text_page`, `search_csv_page`.
- `beads_rattle/specs/Coordination.antt`: `truncate_title`.

### Core Rattle Implementation (`beads_rattle/src/`)
- `beads_rattle/src/lib.rt`: added `pub mod edge_table; pub mod edgetext;`.
- `beads_rattle/src/json.rt`: `push_spelled` (made `pub`), `add`, `in_text`, `escape`, `unit`, `has_255`, `has_lone_token`, `has_lone_tokens`, `strip_lone`, `scan_raw`, `scan`.
- `beads_rattle/src/fields.rt`: `fits_token`, `fit_all`.
- `beads_rattle/src/fast.rt`: `scan_raw`, `scan`, `line_of`.
- `beads_rattle/src/record.rt`: `parts_of_line`.
- `beads_rattle/src/write.rt`: `link_kind`.
- `beads_rattle/src/issues.rt`: `status_of`, `is_good_status`, `is_good_kind` (made `pub`), `all_texts`, `push_edge`, `is_dependency`, `is_comment`, `is_short`, `is_title`, `is_reference`, `status_in`, `kind_of`, `has_good_texts`, `reference_in`, `bond`, `add_line`.
- `beads_rattle/src/changing.rt`: `is_good_kind`.
- `beads_rattle/src/checklist.rt`: `named`, `number_named`, `meant`.
- `beads_rattle/src/listing.rt`: `state_asked`, `asks_all`, `is_kind_asked`, `is_good_filter`.
- `beads_rattle/src/asking.rt`: `state_asked`, `asks_all`, `is_kind_asked`.
- `beads_rattle/src/search.rt`: `is_in_folded`, `is_in_one_folded`, `is_in_issue_folded`, `hits_folded`, `search_hits`, `is_good_question`, `search_page`.
- `beads_rattle/src/sifting.rt`: `has_deferred_word`, `matches_opt_folded`, `sort_key_search`, `is_good_list_query`, `is_good_search_query`, `sift_search_items`, `search_found`, `search_page`, `resolved_parent`, `is_good_parent_with`, `is_good_ready_with`, `is_ready_sifted`, `sift_ready_items`, `ready_page_with`, `ready_with_prefix`, `ready`, `is_good_blocked_query`.
- `beads_rattle/src/lint.rt`: `is_good_lint_kind`, `is_good_lint_status`, `is_lint_kind_match`, `is_lint_status_match`.
- `beads_rattle/src/update.rt`: `wanted`, `is_status_refused`, `is_text_refused`, `push_named_one`, `is_progress`, `push_status_turned`.
- `beads_rattle/src/create.rt`: `status_for`, `dry_answer`, `create_page`, `import_try_one`.
- `beads_rattle/src/reopen.rt`: `push_skipped_row`.
- `beads_rattle/src/dep.rt`: `dep_add`, `is_removal_refused`, `kind_removed`.
- `beads_rattle/src/saidshow.rt`: `text_width`, `can_wrap`, `push_status_upper`, `push_title_line`.
- `beads_rattle/src/saidlist.rt`: `fits_wrap`, `push_cut_title`, `search_text_page`, `search_csv_page`.
- `beads_rattle/src/coordination.rt`: `truncate_title`.

### Proofs (`beads_rattle/proofs/`)
- `beads_rattle/proofs/Lib.antt`: registered `pub mod EdgeText`, `pub mod VectorsEdgeText`, updated re-exports (`fast-scan_raw-bytes-preserved`, removed `saidshow-text_width-bytes-preserved`, `sifting-ready_page_with-sorted-items-requires-clause-placed`, added 16 `EdgeText` re-exports above `pub ruleset default_tactic`).
- `beads_rattle/proofs/Invariants.antt`: updated `json-scan` -> `json-scan_raw`, added `json-has_255`, `json-has_lone_tokens`, `search-is_in_one_folded`, `search-hits_folded`, `fast-scan` -> `fast-scan_raw`, removed `saidshow-text_width`, updated `sifting-sift_ready_items`, added all 19 `edge_table` / `edgetext` loop invariants.
- `beads_rattle/proofs/Laws.antt`: updated `joined-line` (`scan` -> `scan_raw`).
- `beads_rattle/proofs/Quick.antt`: renamed `fast-scan-bytes-preserved` -> `fast-scan_raw-bytes-preserved`.
- `beads_rattle/proofs/Linking.antt`: updated `dep-dep_add-returns` for `uni_lower`.
- `beads_rattle/proofs/SaidShow.antt`: removed `saidshow-text_width-bytes-preserved`, updated `saidshow-push_title_line-returns` and `saidshow-push_show_header-returns`.
- `beads_rattle/proofs/Sifting.antt`: updated `sift-search-placed` and renamed `sifting-ready_page-sorted-items-requires-clause-placed` -> `sifting-ready_page_with-sorted-items-requires-clause-placed`.

### Shell and Tool (`shell/src/`, `tool/src/`)
- `shell/src/sifting.rt`: `load_layer`, `layer_lookup`, `normalize_prefix`, `resolve_actor_from_layer`, `run` (removed `setup::is_actor_set_otherwise()`, resolves actor via `setting::build_startup_layer`, passes configured `issue_prefix` into `ready_with_prefix`).
- `tool/src/main.rt`: `main` (passes `beads_rattle::sifting::ready_with_prefix` into `shell::sifting::run`).

## Gate Results
- `cases`: `94 captured, each 3 times with equal results; 17839 in all` (`[lane 26-edge-text cases: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 38, "declarations": 1967, "not_admitted": 0, "left_to_the_build": [], "only_equations": 88, "stand_in_types": true, "seconds": 1.9, "project": null}` (`[lane 26-edge-text spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 26-edge-text wait: exit 0]`)
- `run`: `94 of 94 cases match the original (stderr not compared). 17745 others weren't asked` (`{"verdict": "PART", "passed": 94, "refused_as_agreed": 0, "failed": 0, ...}`, `[lane 26-edge-text run: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 609, "7": 391}, "asked": {}, "differing": [], "refused": 87, ...}` (`[lane 26-edge-text wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 430, "0": 570}, "asked": {}, "differing": [], "refused": 89, ...}` (`[lane 26-edge-text wait: exit 0]`)
- Spot-check of 20 shell/cross-module `answered.txt` cases via `./lane 26-edge-text diff`: 20/20 matched `br` (`the same output`).

## OPEN
None.
