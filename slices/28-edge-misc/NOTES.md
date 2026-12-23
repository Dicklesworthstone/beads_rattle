# Notes on slice 28-edge-misc (round 2, rebased onto join-11)

## Scope, Coordinator Updates & Rebase onto join-11

Slice 28 answers the round-2 edge-misc discrepancies in `trees/28-edge-misc/` (rebased onto join-11: round 1 + slices 18, 19, 21, 24, 25, 26, 27, 29, 30):
`DISC-012`, `DISC-007`, `DISC-029`, `DISC-028`, `DISC-031`, `DISC-009`, `DISC-058`, `DISC-104`, and the non-filter, non-`--db` portion of `DISC-024`.

Rebase summary (all 22 points of `REBASE.md` resolved keeping both behaviors):
- **Deduplicated Unicode lowering onto slice 26**: removed our duplicate `Text.unicode_lower` / UTF-8 fold helpers from `Text.antt`, `text.rt`, and `Invariants.antt`, and switched all slice 28 callers (`Relations`, `Changing`, `Create`, `slices/28-edge-misc/vectors.py`) to slice 26's full Unicode 17.0.0 `EdgeText.uni_lower` (`crate::edgetext::uni_lower`).
- **Preserved slice 26/27/29/30 changes**:
  - `Dep.antt` / `dep.rt` / `Linking.antt`: kept slice 26's `uni_lower kind` alongside our `resolve_or`/`resolve_target` on `id` and `target`.
  - `Issues.antt` / `issues.rt`: kept slice 27's `is_dep_row` + `kept_metadata` split alongside our `is_dep_shape`/`are_dep_shapes`/`is_comment_shape`/`are_comment_shapes` wisp check and `is_external_exact` acceptance.
  - `Create.antt` / `create.rt`: fixed `create_page` (single `is_dry_ext_refused`, passed `(kept all)` to `created_dry`, passed `&issues` to `needs(&issues, new)`, dropped `is_creation_refused` so `--status tombstone` and `--external-ref ""` succeed).
  - `Close.antt` / `Reopen.antt` / `Write.antt` / `Listing.antt` / `Relations.antt`: reconciled spec imports with slice 26/27/29 additions and removed unused `lowered`/`lowered_all` imports.
  - `shell/src/lib.rt`, `shell/src/saidlist.rt`, `shell/src/sifting.rt`: kept slice 29's filter/format routing (which already routes env JSON `--fields` to `sifting`) and slice 30's `--db PATH` / `dbpath::enter` intact.
  - `tool/src/main.rt`: removed `shell::edge_misc::run(&line)` call so slice 13's `shell::completions::run(&line)` handles all `completions`/`completion` shells and `--output`.
  - `slices/28-edge-misc/differences.tsv`: emptied now that slice 30 answers `edgems_list_db_missing`.
  - `slices/28-edge-misc/answered.txt`: removed `cli_command_alias_unported` (owned by `13-start`) and `aslist_env_list_json_fields` (owned by `18-toon-reads`), leaving 124 cases cleanly owned by slice 28.
  - Proofs: added `create-push_export_created_dated-returns` (`Creating.antt`) and `gitread-sync_rows_of-lines-preserved` (`GitRead.antt`), exported in `Lib.antt`.
- Steps 6 and 9 (`plant` / wrong versions) are OFF by owner order: **not planted**.

## Discrepancy Accounting (124 cases in `answered.txt`: 111 slice-28-owned assigned cases + 13 `*_elsewhere*` DB cases; 2 `DISC-024` cases now owned by `13-start` / `18-toon-reads`)

| DISC | Status | Answered / Total | What is answered / what is left |
|---|---|---|---|
| **DISC-012** | **Answered in full** | 40 / 40 | Partial, whitespace-padded, and Unicode case-folded ID resolution (`Relations.resolve_id` / `resolve_or` / `resolve_all` / `resolve_target`, using `EdgeText.uni_lower`) across `show`, `comments`, `comments add`, `update` (including `--parent`), `close`, `reopen`, `dep add`, `dep remove`, `dep list`, `dep tree`, `graph`, `gate list`, `lint`, `label list`/`add`/`remove`, `defer`, `undefer`, `delete`, `create --parent`/`--deps`/`--file`, `q --parent`, and `last-touched` / `dep remove` warnings. |
| **DISC-007** | **Answered in full** (+ 13 bonus DB cases) | 31 / 31 (+13) | Exact lowercase `external:…` dependencies in JSONL, `dep add` (refusing `parent-child`), `dep remove` (including `parent-child`), `dep list`, `dep tree`, `dep import`, `create --deps`, `create --file`, `close`, `ready`/`blocked`/`list`/`show` (including SQLite DB reads). Mixed-case `External:` remains refused matching `br`. Enabling `external:` in `shell/src/store.rt:push_links` also answered 13 `*_elsewhere*` DB cases previously listed under `DISC-020` (`sync_*_db_elsewhere*`, 5 cases) and `DISC-022` (`*_db_lived_agreed_new_elsewhere*`, 8 cases); all 13 verified byte-for-byte equal via `lane diff` and included in `answered.txt`. |
| **DISC-029** | **Answered in part** | 18 / 19 | Answered: `--status tombstone`, empty `--external-ref ""` (with whitespace `--external-ref "  "` refused matching `br`), child ID wrap behind `.4294967295`, wisp IDs via `--slug`, prefix, or first-line wisp in `create` and `create --file` (plus `q --parent` partial ID & child wrap). **Left refused (1 case)**: `labelled_q_prefix_wisp` (see OPEN). |
| **DISC-028** | **Answered in full** | 14 / 14 | Partial `close` across 2+ IDs (`EdgeMisc.issues_close_partial`): Phase 1 skips already-terminal and open-child issues (`parent-child` and unrequested dot-notation children); Phase 2 runs fixed-point `batch_closable` against SQLite `blocked_issues_cache` (`store::cached_waits`) or live local blockers (`EdgeMisc.local_blockers`). Status 3 with JSON `{"closed":[...],"skipped":[...]}` + pretty `CLOSE_INCOMPLETE` envelope on stdout, human closed lines on stdout and `Warning:`/`Error:`/`Hint:` on stderr, and exact `--no-db` vs DB file/history/`last-touched` side effects. Single-ID `close` stays on `Close.issues_close`, preserving `DISC-022`/`DISC-001`. |
| **DISC-104** | **Answered in full (for active cases)** | 4 / 4 | Extended YAML parser & writer (`EdgeMisc.*_ext`): `&anchor`/`*alias` scalar & sequence resolution, sequence preservation across `config set`/`config delete`, literal block scalars (`|-`, `|`, `|+`) for multiline strings, and `config delete` without `--no-db` inside a workspace (computing `deleted_from_db`, validating JSONL on fresh DB bootstrap via `beads_rattle::issues::read`, taking `.br-jsonl-write-*.lock`). |
| **DISC-024** | **Answered in full across joined slices** | 5 / 5 (across slices 13, 18, 28, 29, 30) | `cli_command_alias_unported` answered by slice 13 (`completions`), `aslist_env_list_json_fields` answered by slice 18/29 (`saidlist`/`sifting`), `cli_list_db_missing`/`cli_list_db_eq`/`odd_word_db`/`edgems_list_db_missing` answered by slice 30 (`dbpath`), and filter options answered by slice 29. |
| **DISC-031** | **Answered in full** | 2 / 2 | `dep add --type parent-child` when the issue has 2+ existing `parent-child` parents: `Dep.has_other_parent` inspects only the first `parent-child` link, matching `br`'s `LIMIT 1` query. |
| **DISC-009** | **Answered in full** | 1 / 1 | `dep_wisp_self`: `Issues.has_good_rows` checks JSON/serde field shapes on wisps (`are_dep_shapes`, `are_comment_shapes`, rejecting invalid RFC 3339 dates or missing required fields as `serde_json` does, covered by `edgems_wisp_bad_dep_date`) while skipping semantic dependency and comment validation (`are_dependencies`, `are_comments`) before `kept` filters wisps out. |
| **DISC-058** | **Answered in full** | 1 / 1 | `altered_create_file_non_ascii_ref`: `EdgeText.uni_lower` applied to intra-file `### Parent` / `### Dependencies` stand-in ID and title matching in `Changing` and `Create`. |

## New Files Added

- `beads_rattle/specs/EdgeMisc.antt`: Spec for local blockers, text ID resolution helpers, partial multi-ID `close` (`issues_close_partial`), extended YAML parsing/formatting/mutation (`parse_yaml_ext`, `config_list_*_ext`, `config_get_run_ext`, `where_run_ext`, `config_set_ext`, `config_delete_file_ext`), and bash completion script helper (`completions_script`).
- `beads_rattle/src/edge_misc.rt`: Total, proved Rattle implementation of `EdgeMisc`.
- `beads_rattle/proofs/EdgeMisc.antt`: 5 proof lemmas (`edge_misc-is_created_after-returns-then-len-at`, `edge_misc-phase1_skip_one-returns-then-len-at`, `edge_misc-push_close_incomplete_json-returns`, `edge_misc-push_phase1_cand_one-returns-then-len-at`, `edge_misc-take_skips-returns`).
- `shell/src/edge_misc.rt`: retained unrouted (slice 13's `shell/src/completions.rt` handles all `completions`/`completion` calls in `tool/src/main.rt`).
- `slices/28-edge-misc/`: `prefix` (`edgems_`), `answered.txt` (124 cases), `cases.py` (64 `edgems_*` cases), `SPEC.md` (`S47.1`–`S47.9`), `DISCREPANCIES.md` (no new DISC number added), `differences.tsv` (empty), `vectors.py` (`VectorsEdgeMisc`, 35 equations), `random.py`, `NOTES.md`.

## Shared Files & Functions Changed

### Types & Module Wiring
- `alone/types.antt`: added `ext : List ℕ` to `Tie` and `links-DepRow`; added `edge_misc-CloseOut`, `edge_misc-SkipInfo`, `edge_misc-CloseCandidate`, `edge_misc-ExtYamlEntry`, `edge_misc-ExtAnchor`, `edge_misc-ExtYamlScan`, `edge_misc-ExtYamlDeleted`.
- `beads_rattle/specs/Lib.antt`: added `pub mod EdgeMisc`.
- `beads_rattle/src/lib.rt`: added `pub mod edge_misc;`, added `pub ext: Vec<u8>` to `Tie`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod EdgeMisc`, `pub mod VectorsEdgeMisc`; exported `edge_misc-*`, `create-push_export_created_dated-returns`, `gitread-sync_rows_of-lines-preserved`, `relations-push_local_tie_row-returns-then-len-at`, `saidshow-push_local_tie_text-returns-then-len-at`, `links-push_local_dep_text_line-returns-then-len-peer`; removed obsolete `lookups-count_out-loop-bond-preserved`.
- `beads_rattle/proofs/Invariants.antt`: imported `EdgeMisc`; added/updated invariants & measures for `opt_prepend`, `issues-are_dep_shapes`, `issues-are_comment_shapes`, `graph-is_ext_held_edges`, `graph-held_all`, `graph-by_ext_edges`, `relations-{first_dot_at,matching_ids,resolve_all}`, `create-free_child_from`, `create-push_resolved_needs`, `tree-{collect_ext_bonds,collect_ext_ids,push_ext_issues}`, and all `edge_misc-*` functions.

### Core Specs, Implementations & Proofs (`beads_rattle/`)
- `specs/Text.antt` & `src/text.rt`: added `is_external_exact`, `ext_title`.
- `specs/Relations.antt`, `src/relations.rt`, `proofs/Printing.antt`: external peer support (`ties_out`, `ext_key`, `tie_key`, `tie_row_at`, `push_local_tie_row`, `push_tie_row_for`, `push_ext_tie_row`); ID resolution using `EdgeText.uni_lower` (`first_dot_at`, `pfx_matches`, `child_matches`, `is_partial_match`, `matching_ids`, `only_match`, `resolve_partial`, `with_prefix_id`, `resolve_id_with_prefix`, `resolve_id`, `resolve_or`, `resolve_all`, `resolve_target`).
- `specs/Issues.antt` & `src/issues.rt`: added `is_dep_shape`, `are_dep_shapes`, `is_comment_shape`, `are_comment_shapes`; `has_good_rows` checks serde shapes on wisps while skipping semantic `are_dependencies`/`are_comments` (DISC-009); `is_dep_row` accepts `is_external_exact` targets (DISC-007).
- `specs/Graph.antt` & `src/graph.rt`: `is_ext_held_edges`, `held_all`, `by_ext_edges` in `reasons` for external dependency blocking.
- `specs/Listing.antt`, `src/lookups.rt`, `proofs/Lists.antt`: `count_out` counts `is_external_exact` alongside in-tracker targets (`is_in || is_external_exact`).
- `specs/Write.antt` & `src/write.rt`: `link_marks` keeps `is_external_exact`; `comments_add` resolves ID via `resolve_or`.
- `specs/Show.antt` & `src/fast.rt`: `show` and `comments` resolve IDs via `resolve_all` / `resolve_or`.
- `specs/Close.antt` & `src/close.rt`: `issues_close` resolves IDs via `resolve_all`; made `is_child_of`, `is_dotted_child`, `is_active`, `is_holder`, `is_closing_refused`, `reason_of`, `closed_lines`, `push_rows`, `answer_after` `pub(crate)` for `edge_misc.rt`.
- `specs/Reopen.antt` & `src/reopen.rt`: `issues_reopen` resolves IDs via `resolve_all`.
- `specs/Dep.antt`, `src/dep.rt`, `proofs/Linking.antt`: `has_other_parent` inspects first `parent-child` only (DISC-031); `is_local_ringed`, `is_target_dead`, `is_target_missing` handle `external:` targets; `dep_add` and `dep_remove` resolve IDs via `resolve_or`/`resolve_target` (preserving slice 26's `uni_lower kind`).
- `specs/Update.antt` & `src/update.rt`: `issues_update` resolves `ids` via `resolve_all` and `--parent` via `resolve_or`.
- `specs/Changing.antt` & `src/changing.rt`: `lookup_count`, `lookup_id`, `parsed_title_keys`, `parsed_standin_keys` use `EdgeText.uni_lower`; `resolve_storage_dep` handles `external:` and partial IDs.
- `specs/Create.antt`, `src/create.rt`, `proofs/Creating.antt`: `--status tombstone` (`created_closed_field`, `export_created_dated`, `export_created_linked`, `push_tombstone_fields`, `create-push_export_created_dated-returns`); `is_dry_ext_refused` runs unconditionally in `create_page`; `free_child_from` wraps behind `u32::MAX`; wisp creation (`created_file` preserves `text` when `!no_db`); `push_resolved_needs`; `EdgeText.uni_lower` in `create --file`; exposed `pub(crate)` `prefix_made` & `clone_issues`.
- `specs/Quickly.antt` & `src/quickly.rt`: partial `--parent` resolution and child wrap behind `u32::MAX` (keeping `-wisp-` refusal for `labelled_q_prefix_wisp`).
- `specs/SaidShow.antt`, `src/saidshow.rt`, `proofs/SaidShow.antt`: external peer rendering (`push_local_tie_text`, `push_tie_text_for`, `push_ext_tie_text`); `show_text` uses `resolve_all`, `comments_plain` uses `resolve_or`.
- `specs/Links.antt`, `src/links.rt`, `proofs/Links.antt`: added `ext` to `DepRow`; external peers in `dep_list` JSON & text (`push_local_dep_text_line`, `push_dep_text_line_for`, `push_dep_text_ext_line`); `dep_list` resolves ID via `resolve_or`; `dep_import` allows `is_external_exact` (refusing `parent-child`) and skips external nodes in `new_edge_arcs`.
- `specs/Tree.antt` & `src/tree.rt`: `collect_ext_bonds`, `collect_ext_ids`, `ext_issue`, `ext_issues`/`push_ext_issues`, `tree_issues`, `tree_neighbors` (empty for external); `dep_tree` and `graph_single` resolve IDs via `resolve_or`.
- `specs/Gate.antt` & `src/gate.rt`: `gate_list` resolves ID via `resolve_or`.
- `specs/Lint.antt` & `src/lint.rt`: `lint` resolves IDs via `resolve_all`; made `push_bytes` `pub(crate)`.
- `specs/Labels.antt` & `src/labels.rt`: `label_list` uses `resolve_or`, `label_change` uses `resolve_all`.
- `specs/Later.antt` & `src/later.rt`: `defer_issues` and `undefer_issues` use `resolve_all`.
- `specs/Deleting.antt` & `src/deleting.rt`: `delete_issues` uses `resolve_all`; made `clone_issue` `pub(crate)`.
- `src/setting.rt`: made YAML/config helper functions `pub(crate)` for `edge_misc.rt`.
- `proofs/GitRead.antt`: added `gitread-sync_rows_of-lines-preserved`.

### Shell Wiring (`shell/`)
- `shell/src/lib.rt`: added `pub mod edge_misc;`; added `ahead_text` to `Opened`; `closing()` routes `1 < ids.len()` to `edge_misc::issues_close_partial` with `store::cached_waits` (preserving `ids.len() <= 1` for `DISC-022`/`DISC-001`); resolves IDs via `edge_misc::resolve_in_text`/`resolve_target_in_text` for `last-touched` and `dep remove` warnings; wisp `create` takes `.br-jsonl-write-*.lock` without rewriting `issues.jsonl`/`.br_history` when `!no_db`.
- `shell/src/links.rt`: initialized `ahead_text: None` in `Opened`.
- `shell/src/store.rt`: `push_links` accepts `external:` targets; `told()`/`is_waiting_told()` use `edge_misc::local_blockers`; added `pub fn cached_waits`.
- `shell/src/setting.rt`: switched YAML/startup/config functions (`where`, `info`, `config list/get/set/delete`) to `beads_rattle::edge_misc::*_ext`; `run_config_delete` supports `!no_db` inside a workspace (validating `issues.jsonl` with `beads_rattle::issues::read` on fresh bootstrap, taking `.br-jsonl-write-*.lock`, setting `deleted_from_db = is_same(canonical_key(key), b"issue_prefix")`, refusing only if an existing on-disk SQLite DB holds the deleted key).

## Gates (all passed on final rebased, proved binary)

- `cases`: `64 cases of the slice; 57 are answered by br` (`64 captured, each 3 times with equal results; 19101 in all`; `[lane 28-edge-misc wait: exit 0]`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 35, "declarations": 2155, "not_admitted": 0, "left_to_the_build": [], "only_equations": 35, "stand_in_types": true, "seconds": 1.02, "project": null}` (`[lane 28-edge-misc spec: exit 0]`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`[lane 28-edge-misc wait: exit 0]`)
- `run`: `64 of 64 cases match the original (stderr not compared). 19037 others weren't asked` (`{"verdict": "PART", "passed": 64, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0, "cases": 64, "left_out": 19037, ...}`; `[lane 28-edge-misc run: exit 0]`)
- `run-all`: `17729 of 19101 cases match the original (stderr not compared), and 1372 are refused as agreed in DISC-015, DISC-019, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-027, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-043, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-052, DISC-054, DISC-055, DISC-057, DISC-059, DISC-060, DISC-061, DISC-063, DISC-064, DISC-069, DISC-070, DISC-114` (`{"verdict": "PASS", "passed": 17729, "refused_as_agreed": 1372, "failed": 0, "unclear": 0, "pending": 0, "cases": 19101, "left_out": 0, ...}`; `[lane 28-edge-misc wait: exit 0]`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 698, "7": 214, "3": 88}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 28-edge-misc wait: exit 0]`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 710, "7": 204, "3": 86}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, ...}` (`[lane 28-edge-misc wait: exit 0]`)
- `plant`: not planted (off by owner order)
- Note on `clauses`: reports `19101 cases, 19101 named by a clause` (slice 28's `S47.1`–`S47.9` are all unique and match all 64 cases; exit 1 is from pre-existing duplicate clause IDs `S28.6`, `S29.8`, `S31.1`, `S31.6`, `S37.1`–`S37.5` in other slices' `SPEC.md` files).

## OPEN

1. **`labelled_q_prefix_wisp` (`DISC-029`, 1 of 19 cases left refused)**: kept refused in `Quickly` (originally blocked by `slices/09-labels/vectors.py:198` before `vectors.py` added cross-slice `answered_by` skipping; removing the `-wisp-` check in `Quickly` and adding `labelled_q_prefix_wisp` to `answered.txt` can answer it cleanly if wanted).
2. **Remaining `DISC-104` DB-mutation & unported YAML forms (not counted)**: `config delete` without `--no-db` when an existing on-disk `beads.db` contains the deleted key in its `config` table stays refused because the port has read-only SQLite inspection (`DISC-018`). YAML tags (`!tag`), flow maps with entries (`{a: 1}`), non-plain floats, and `info --json` with 2+ DB `config` rows also remain refused under `DISC-104`. Not counted — count in real trackers: `config.yaml` files using YAML tags, flow maps with entries, or non-plain floats; `config delete` calls without `--no-db` targeting keys stored in `beads.db`; and `info --json` calls against databases with 2+ `config` rows.
