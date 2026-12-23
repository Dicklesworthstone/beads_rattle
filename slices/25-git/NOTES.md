# Notes on slice 25 (`25-git`: round 2 — `DISC-047`, `DISC-050`)

## Status
- **READY — rebased onto join-10 (round 1 + slices 18, 19, 21, 24, 26); all slice 25 gates passed and 0 failures in `run-all` are caused by slice 25.**
- **Not planted** (owner order: `plant` is off).

## Rebase onto join-10 (`REBASE.md`)
Resolved all 3 conflict hunks in `shell/src/lint.rt` (plus aligned `changelog --since-tag`/`--since-commit` with slice 16's TOON output):
1. `More::Orphans`: replaced `has_git_repo`/`orphans` with `gitread::collect_orphan_commits` + `orphans_git(it.json || it.toon, ...)` + `if it.toon { return Some(crate::toon::print_plain(&out)); }` + interactive `--fix` skip loop.
2. `More::Changelog`: updated `--since-tag` and `--since-commit` calls to `changelog_git(..., it.json || it.toon, ...)` with `Ok(out) if it.toon => crate::toon::print_plain(&out)`.
3. `More::VcsStatus` (`--runtime-files`): replaced `has_git_marker`/`vcs_status` with `gitread::collect_vcs_runtime` + `vcs_runtime_git(it.json || it.toon, ...)` preserving `Ok(out) if it.toon => crate::toon::print_plain(&out)`.
4. `More::VcsStatus` (export mode): replaced `has_git_marker`/`vcs_status` with `gitread::collect_vcs_export` + `vcs_export_git(it.json || it.toon, ...)` preserving `Ok(out) if it.toon => crate::toon::print_plain(&out)`.
- `shell/src/figures.rt` already merged cleanly with both `toon::print(&out, has_stats)` and `gitread::collect_stats_activity` / `stats_git`.

## Refusal Numbers Status
- **DISC-047** (`stats` / `status` recent activity beside `.git`):
  - **All 2 existing cases answered** (`figure_stats_git`, `figure_status_git` — listed in `slices/25-git/answered.txt`, both verified identical to `br` in `run-all` and `./lane 25-git diff`).
  - Answered in full for standard loose and pack-v2 (including `OFS_DELTA` and `REF_DELTA`) SHA-1 and SHA-256 repositories, loose refs and `packed-refs`, `gitdir:` worktrees/submodules with `commondir`, `objects/info/alternates`, bare `.git` directories (`core.bare = true`), unborn `HEAD`, and broken `.git`.
  - **What remains refused (status 7)**: repositories using unsupported git storage extensions (reftable ref storage, promisor partial-clone objects, pack format > 2, unknown `repositoryformatversion >= 2` or unknown `extensions.*`). Answering those would require implementing reftable decoding, partial-clone negotiation (which requires network/subprocesses), or future pack versions.
- **DISC-050** (`orphans`, `changelog --since-tag`/`--since-commit`, and `vcs-status` beside `.git`):
  - **All 7 existing cases answered** (`linted_orphans_git_text`, `linted_orphans_git_json`, `linted_orphans_git_details`, `linted_changelog_git_tag`, `linted_changelog_git_commit`, `linted_vcs_git_text`, `linted_vcs_git_runtime` — all listed in `slices/25-git/answered.txt` and verified identical to `br` in `run-all` and `./lane 25-git diff`).
  - Answered in full for standard loose and pack-v2 SHA-1/SHA-256 repositories, index v2/v3/v4 (`assume-valid`, `skip-worktree`, unmerged stages 1–3), loose refs and `packed-refs`, `.gitignore` / `.git/info/exclude` / `core.excludesfile`, `.gitattributes` / `.git/info/attributes` / `core.autocrlf` / `core.filemode`, annotated/lightweight/taggerless/chained tags, revision expressions (`HEAD`, refs, full/abbreviated OIDs, `~N`, `^N`, `^{commit}`, `^{}`), and `orphans --fix` interactive skips.
  - **What remains refused (status 7)**:
    1. `orphans --fix` when interactive stdin answers `y` or `yes` (would invoke an interactive issue-closing transaction on `.beads/issues.jsonl` / `beads.db`; 0 of 748 real `orphans` calls in 30 days).
    2. Repositories using unsupported git storage extensions (reftable, promisor partial-clone objects, pack format > 2, index format > 4, unknown `repositoryformatversion >= 2` or unknown `extensions.*`).

## Existing Files & Functions Changed
- `alone/types.antt`: added 11 stand-in record types (`gitread-CommitDiff`, `gitread-Activity`, `gitread-SyncRow`, `gitread-CommitMsg`, `gitread-OrphanHit`, `gitread-OrphanRow`, `gitread-GitIdentity`, `gitread-GitStage`, `gitread-VcsExport`, `gitread-VcsRuntime`, `gitread-RuntimeEntry`).
- `beads_rattle/specs/Lib.antt`: exported `pub mod GitRead`.
- `beads_rattle/src/lib.rt`: exported `pub mod gitread;`.
- `beads_rattle/src/issues.rt`: widened visibility of `is_prefix` and `is_name` to `pub fn` (used by `gitread::parse_id_prefix`).
- `beads_rattle/src/lint.rt`: widened visibility of `orphans_empty`, `changelog_render`, and `vcs_scope` to `pub fn` (reused by `gitread`).
- `beads_rattle/proofs/Lib.antt`: added `pub mod GitRead`, `pub mod VectorsGitRead`, and re-exported `gitread-push_bytes-returns`.
- `beads_rattle/proofs/Invariants.antt`: imported `Rattle.beads_rattle.specs.GitRead as gitread` and added 38 loop invariants and termination measures for `beads_rattle/src/gitread.rt`.
- `shell/src/lib.rt`: added `mod gitread;`.
- `shell/src/figures.rt`:
  - `run`: updated signature to take `stats_git`; parsed `--activity-hours` (default `24`); removed `has_git_entry` and the blanket `DISC-047` refusal; calls `gitread::collect_stats_activity` and `stats_git` (preserving slice 16 `toon::print`), falling back to status 7 only on unsupported git extensions.
- `shell/src/lint.rt`:
  - added `configured_default_prefix` helper.
  - `run`: updated signature to take `orphans_git`, `changelog_git`, `vcs_export_git`, `vcs_runtime_git`; removed `has_git_marker`, `has_git_repo`, and blanket `DISC-050` refusals across `More::Orphans`, `More::Changelog` (`--since-tag`/`--since-commit`), and `More::VcsStatus` (`--runtime-files` and export mode), preserving `it.toon` -> `crate::toon::print_plain` on all paths.
- `tool/src/main.rt`:
  - `main`: wired `beads_rattle::gitread::{stats_git, orphans_git, changelog_git, vcs_export_git, vcs_runtime_git}` into `shell::figures::run` and `shell::lint::run`.

## New Files Added
- `beads_rattle/specs/GitRead.antt`: specification for `S44.1`–`S44.4`.
- `beads_rattle/src/gitread.rt`: `#![total]` proved core (116 functions, 0 open goals).
- `beads_rattle/proofs/GitRead.antt`: single manual proof (`gitread-push_bytes-returns`); all other goals proved automatically.
- `shell/src/gitread.rt`: pure-Rattle `.git` reader (~3,500 lines, panic-freedom verified): SHA-1, SHA-256, zlib/DEFLATE inflate + Adler-32, git config parser & effective config loader, repo discovery (`.git` dir/`gitdir:`/`commondir`/bare/broken/SHA-1/SHA-256/alternates), loose objects, packfiles v2 + `.idx` v2 + `OFS_DELTA`/`REF_DELTA`, refs + `packed-refs`, commit/tree/tag/rev-parse, `.git/index` v2/v3/v4, `.gitignore`/`info/exclude`, `.gitattributes`/`info/attributes`, and entry points `collect_stats_activity`, `collect_orphan_commits`, `resolve_changelog_tag`, `resolve_changelog_commit`, `collect_vcs_export`, `collect_vcs_runtime`.
- `slices/25-git/prefix`, `slices/25-git/cases.py`, `slices/25-git/vectors.py`, `slices/25-git/random.py`, `slices/25-git/answered.txt`, `slices/25-git/differences.tsv`, `slices/25-git/SPEC.md`, `slices/25-git/DISCREPANCIES.md`, `slices/25-git/NOTES.md`, `slices/25-git/try.py`.

## cases for the masked duration
`legacy/oracle.py` does not yet mask `duration_ms` in `vcs-status --json` / `--robot` output, so `gitread_vcs_*` cases in `slices/25-git/cases.py` and `slices/25-git/random.py` use plain text and `-q` (and `beads_rattle/src/gitread.rt` + `GitRead.antt` already implement full JSON rendering for `vcs_export_git` and `vcs_runtime_git` with `duration_ms: 0`). Once `legacy/oracle.py` masks `duration_ms` to `0`, add these cases at the join:
- `gitread_vcs_clean_json`: `["@bundle", "vcs-status", "--json"]` (tracked clean `.beads/issues.jsonl` in SHA-1 repo)
- `gitread_vcs_clean_robot`: `["@bundle", "vcs-status", "--robot"]` (same repo, `--robot`)
- `gitread_vcs_modified_json`: `["@bundle", "vcs-status", "--json"]` (worktree modified vs index)
- `gitread_vcs_unmerged_json`: `["@bundle", "vcs-status", "--json"]` (stages 1, 2, 3 in index)
- `gitread_vcs_sha256_json`: `["@bundle", "vcs-status", "--json"]` (SHA-256 repo)
- `gitread_vcs_broken_git_json`: `["@bundle", "vcs-status", "--json"]` (broken `.git` -> `probe_failed`)
- `gitread_vcs_bare_git_json`: `["@bundle", "vcs-status", "--json"]` (bare `.git` -> `not_git_repository`)
- `gitread_vcs_rt_all_kinds_json`: `["@bundle", "vcs-status", "--runtime-files", "--json"]` (all 10 `RuntimeFileKind` variants in index)
- `gitread_vcs_rt_non_dir_json`: `["@bundle", "vcs-status", "--runtime-files", "--json"]` (`.beads` tracked as non-directory -> `scope_crosses_tracked_non_directory`)

## Gate Results (rebased onto join-10)
- `cases`: `102 cases of the slice; 97 are answered by br` (`102 captured, each 3 times with equal results; 18628 in all`, `exit 0`)
- `clauses`: `18628 cases, 18628 named by a clause` (exit 1 only on pre-existing broad patterns in older slices; 0 warnings on `gitread_*`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 30, "declarations": 1588, "not_admitted": 0, "left_to_the_build": [], "only_equations": 95, "stand_in_types": true, "seconds": 3.19, "project": null}` (`exit 0`)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (`exit 0`)
- `run`: `102 of 102 cases match the original (stderr not compared). 18526 others weren't asked` (`passed: 102, failed: 0`, `exit 0`)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 885, "7": 99, "2": 16}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`exit 0`)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 885, "7": 97, "2": 18}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (`exit 0`)
- `run-all`: `17086 of 18628 cases match the original (stderr not compared), and 1530 are refused as agreed ...` (`failed: 12`, `exit 1`). **All 12 failures are the pre-existing slice 21 (`21-damaged`) SQLite/WAL/`sync`/`list`/`comments add` failures already present in the join-10 base** (`add_db_wal_cert_broken`, `db_list_wal_cert_broken_later`, `add_db_wal_cert_broken_later_write`, `db_list_page_comments_issue_later`, `sync_flush_db_bypassed_odd`, `sync_flush_db_indexed`, `sync_status_db_indexed`, `sync_status_db_indexed_json`, `sync_flush_state_wal_cert_broken`, `sync_flush_state_page_metadata`, `sync_flush_state_page_metadata_cell`, `fetched_ff_rich_json`). **0 failures** in `stats`, `status`, `orphans`, `changelog`, `vcs-status`, `lint`, or any command/code touched by slice 25 (including all 9 answered `DISC-047`/`DISC-050` cases and all TOON combinations).

## OPEN
- None for slice 25 (the 12 `run-all` failures are the known slice-21 DB/WAL/`sync` regressions inherited from the join-10 base; slice 25 touches none of `comments add`, `list`, `sync`, or `shell/src/store/`).
