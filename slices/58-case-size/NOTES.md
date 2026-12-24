# Notes on slice 58, `case-size` (`casesize_`, round 2, rebased onto join-32)

- Not planted (round 2 rules).
- `run-all` is ON.
- Prefix: `casesize_` (no new cases added; no case renamed, added, or dropped).
- Clauses / Discrepancy numbers: none (`br` and the port's behavior are unchanged).

## Size Breakdown (join-32 -> final)
- Baseline `cases.tsv` on join-32 (21,760 cases): **140,097,042 bytes** (133.61 MiB; over GitHub's 100 MiB = 104,857,600 bytes limit).
- All `hex:` entries over 4 KB across all 21,760 cases lived in 7 slice `cases.py` helpers (173 cases totaling **112,260,135 bytes**, 80.1% of the file):
  - `slices/35-rare-writes/cases.py` (`_s35_with_sql`, `rarew_`, 62 cases): 40,218,212 bytes
  - `slices/57-after-merge/cases.py` (`_s57_db`, `aftermerge_`, 49 cases): 31,810,729 bytes
  - `slices/39-sync-rest/cases.py` (`_s39_with_sql`, `syncr_`, 34 cases): 22,059,904 bytes
  - `slices/23-db-write/cases.py` (`_s23_with_sql`, `dbwrite_`, 10 cases): 6,484,673 bytes
  - `slices/05-gate/cases.py` (`_s05_with_gates`, `gated_`, 9 cases): 5,846,886 bytes
  - `slices/53-after-doctor/cases.py` (`_s53_with_sql`, `afterdoc_`, 8 cases): 5,191,484 bytes
  - `slices/32-tty-panels/cases.py` (`_ttyp_with_sql`, `ttyp_`, 1 case): 648,247 bytes
- New `cases.tsv` size with `zhex:` (`zlib.compress(raw, 9).hex()`) for files over 4 KB: **30,345,623 bytes** (28.94 MiB), saving **109,751,419 bytes** (104.67 MiB, **78.3% reduction**; well under both the 60 MB READY target and GitHub's 100 MiB limit).
- Remaining `hex:` entries over 4 KB: **0** (`remaining_hex_gt_4kb=0 zhex_cases=173`).
- Left unchanged (plain UTF-8 text, not `hex:` databases): `started_hist_list_mb` (2.1 MB of `"a"`) and `create_` non-bundle / text-length cases (1.5 MB).
- `legacy/oracle_db.py` does not exist in this tree (`legacy/` has `oracle.py`, `oracle_port.py`, `oracle_err.py`, `errors_gate.py`).

## Files Created / Changed
- **New (`slices/58-case-size/`)**:
  - `slices/58-case-size/prefix` (`casesize_`)
  - `slices/58-case-size/same_bytes.py` (verifies every changed line decodes via `legacy/oracle.py`'s rules + `zhex:` to identical bytes file-by-file, with identical case names, order, and arguments)
  - `slices/58-case-size/NOTES.md`
- **Centralized `zhex:` packing in `cases.py`** (so any future slice passing a `hex:` database > 4 KB to `bundle()` gets `zhex:` automatically, including behind `group:` / `mode:` / `old:` prefixes):
  - `cases.py`: added `import zlib`, `_pack_bundle_value`, and wired `bundle()` to pack values through `_pack_bundle_value`.
- **Changed slice `cases.py` helpers (files > 4 KB written as `"zhex:" + zlib.compress(raw, 9).hex()`)**:
  - `slices/35-rare-writes/cases.py`: `_s35_with_sql`
  - `slices/57-after-merge/cases.py`: `_s57_db`
  - `slices/39-sync-rest/cases.py`: `_s39_with_sql`
  - `slices/23-db-write/cases.py`: `_s23_with_sql`
  - `slices/05-gate/cases.py`: `_s05_with_gates`
  - `slices/53-after-doctor/cases.py`: `_s53_with_sql`
  - `slices/32-tty-panels/cases.py`: `_ttyp_with_sql`
- **Hand-rolled bundle decoders updated for `zhex:`** (slices that do not go through `vectors.py::bundled`):
  - `slices/05-gate/vectors.py`: `_read_bundle_gates` (handles `zhex:` on both `issues.jsonl` and `beads.db*`, with `import zlib as _s05_v_zlib`)
  - `slices/25-git/vectors.py`: `_v_bundle_files`
  - `slices/34-rare-options/vectors.py`: `_r_bundle_files`
  - `slices/06-links/random.py`: added `"zhex:"` to bundle-prefix escape tuple
- **`legacy/oracle.py` and `vectors.py`**: kept at the coordinator's join-32 repinned versions (already include `zhex:`).

## Gate Results (After Final Edit)
- `same_bytes.py` (join-32 baseline vs final `cases.tsv`, exit 0):
  `{"old_cases": 21760, "new_cases": 21760, "order_same": true, "added": 0, "removed": 0, "changed": 173, "differ": 0, "old_bytes": 140097042, "new_bytes": 30345623, "saved_bytes": 109751419}`
- `cases` (exit 0; first run updated the 173 `zhex:` entries in `goldens.json` with 3 equal runs each; second run after adding `cases.py::_pack_bundle_value` confirmed byte-identical `cases.tsv` and 0 re-captures):
  `0 captured, each 3 times with equal results; 21760 in all`
  `0 cases of the slice; 0 are answered by br`
- `spec` / `spec-all` (exit 0):
  `{"verdict": "ADMITTED", "status": 0, "modules": 133, "declarations": 15328, "not_admitted": 0}` (`4311 vectors; of sync the same as another: 445 ; pending: 0 ; changed since they were captured: none`)
- `build` (exit 0):
  `BUILT AND PROVED: bazel build //... exit 0`
- `run-all`:
  `21727 of 21760 cases match the original (stderr not compared), and 24 are refused as agreed in DISC-020, DISC-022, DISC-025, DISC-041`
  `{"verdict": "FAIL", "passed": 21727, "refused_as_agreed": 24, "failed": 9, "unclear": 0, "pending": 0, "cases": 21760, "left_out": 0, "stderr": false}`
  The 9 failures are **exclusively** the 9 known join-32 base failures noted by the joiner (caused by slice 50's `closed_at` fallback in `sqlwrite::populate_from_jsonl`, fixed by the joiner for join-33, left untouched per instruction):
  `syncr_merge_del_ext_fjsonl`, `syncr_merge_del_ext_actor`, `syncr_merge_del_ext_partial_fj`, `syncr_merge_miss_jsonl_fj`, `aftermerge_merge_del_ext_two_fj`, `aftermerge_merge_del_ext_agent_ctx_fj`, `aftermerge_merge_del_ext_miss_actor_fj`, `aftermerge_merge_del_ext_text`, `aftermerge_merge_del_ext_q`.
  **0 other failures** across all 21,760 cases.

## OPEN
- None.
