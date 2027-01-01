# Notes on slice 39, `sync` remaining modes (`syncr_`, round 2)

Prefix: `syncr_`
Modules: `SyncRest` (`beads_rattle/specs/`, `beads_rattle/proofs/`), `syncrest` (`beads_rattle/src/`, `shell/src/`)
Clauses: `S59.1`..`S59.6`. Since 2027-01-01 the shell decides which lines a salvage keeps (`syncrest::salvaged_from`, S59.1), as the
core's `salvage_walk` below threw away lines that `br` keeps. That decision is tested, and no longer proved.
Discrepancy numbers: answers `DISC-059` / `DISC-060` (reuses `DISC-021` for `@tty` rich box on `--merge` success; no new discrepancy number needed unless a genuinely new cause appears, which would be `DISC-139`).

## Step 1 & 2: Source reading & live `br` 0.7.6 probes (4 batches via `ask`)

### Oracle determinism findings (`legacy/oracle.py`)
`"sync"` is in `SETTLED` (`legacy/oracle.py:77`), so `oracle.py` **does NOT scrub** `os.path.realpath(place)` (`<folder>`) or `os.path.basename(place)` (`<name>`) from `stdout` or `after` for any `sync` command. It also only normalizes `.br-*-write-<hash>.lock` filenames for `beads.db`, `issues.jsonl`, and `beads.base.jsonl`, and does not filter `.beads/issues.jsonl.<PID>.tmp` or freeze kernel inode `mtime` unless the bundle uses `old:`.
Because `lane cases` runs `br` 3 times in 3 distinct temp directories and requires byte-identical outputs, the following `br` outputs **cannot be golden-captured as exit-0 cases** without changing `oracle.py` (which slices may not touch), even though our port implements them faithfully:

1. **`sync --import-only --skip-invalid-records`** (`DISC-059`):
   - **Deterministic & golden-tested**:
     - When `valid >= 1 && rejected >= 1`: `br` writes exact original bytes to `.beads/.br_history/issues.pre-salvage.<stamp>.jsonl` (mode 644) and `.meta.json` (`{"target":{"kind":"relative","path":"issues.jsonl"},"protected":true,"raw_sha256":"..."}`, mode 644), atomically rewrites `.beads/issues.jsonl` (mode 600, preserving blank/whitespace lines verbatim, removing invalid JSON / validation-failed / duplicate-ID lines), leaving **no** `.tmp` file.
     - Shortcut path text (`JSONL is current (hash unchanged since last import)\n`) and `-q` (both shortcut and real DB import / `alone` / `rich` with `needs_flush` / salvage-then-duplicate-`external_ref` error) are 100% deterministic.
     - Conflict markers (even after a bad JSON line!), missing `issues.jsonl` (`-q` and `--json`), `--no-db` errors (JSONL parsed before salvage -> exit 7, 2 locks, untouched file), symlink `issues.jsonl`, and invalid flag combinations are 100% deterministic.
   - **Cannot be golden-captured by `oracle.py`**:
     - When `rejected == 0` (all lines valid, including `--no-db` valid or duplicate-`external_ref`-only) or `valid == 0` (all lines invalid): `br` 0.7.6 leaks `.beads/issues.jsonl.<PID>.tmp` (mode 600), which varies by PID on every run.
     - Non-shortcut text (`  Exact source backup: /var/tmp/.../.beads/.br_history/...`) and `--json` (`"salvage":{..."backup_path":"/var/tmp/..."}`) embed the unscrubbed tempdir path.

2. **`sync --reconcile-additive`** (`--dry-run`, `--apply`, `--expect-plan-sha256`, `--resolve-source-id`) (`DISC-060`):
   - **Deterministic & golden-tested**:
     - All `--dry-run` error cases (0 locks, exit 7): `--no-db`, absent DB, missing/bad/conflict-marker/dup-ID/symlink `issues.jsonl`, `--resolve-source-id` targeting a missing/equal/new (unconflicted) issue, two-error combinations.
     - All `--apply --expect-plan-sha256 <sha>` error cases (exit 7): with DB present (even with `--no-db`), takes 3 locks (`.write.lock`, `.br-db-write-*`, `.br-jsonl-write-*`) and fails on bad JSONL or mismatched plan SHA; with DB absent (`--no-db`), takes 2 locks (`.write.lock`, `.br-db-write-*`).
   - **Cannot be golden-captured by `oracle.py`**:
     - Every exit-0 run (even with `-q`, which `render_additive_reconcile_receipt` ignores) prints `plan_sha256`, `workspace_path_sha256`, `workspace_identity_sha256` (Unix `(st_dev, st_ino)`), `source_path_sha256`, `source_identity_sha256`, `database_path_sha256`, `database_identity_sha256`, `write_lock_authority_sha256`, and `mtime` — all varying across tempdirs and inodes.

3. **`sync --flush-only --force --manifest` & `--flush-only --manifest`** (`DISC-060`):
   - **Deterministic & golden-tested**:
     - Clean/no-op `--flush-only --manifest` without `--force` (text, `--json`, `-q`, `--no-db`): writes no `.manifest.json` and takes no manifest lock.
     - `--flush-only --force --manifest` errors: `.manifest.json` symlink or directory (exports `issues.jsonl` + `beads.base.jsonl` + `.br_history/`, then exits 7 BEFORE taking manifest lock), `--error-policy bogus` (exits 7 before export, 2 locks), symlink `issues.jsonl`.
   - **Cannot be golden-captured by `oracle.py`**:
     - Every exit-0 `--manifest` export takes a `JsonlFamilyWriteLock` on `<tempdir>/.beads/.manifest.json`, leaving `.beads/.br-jsonl-write-<24-hex-sha256>.lock` which `oracle.py` does **not** normalize (it only normalizes `issues.jsonl` and `beads.base.jsonl` locks). Non-quiet text (`Wrote manifest to <path>`) and `--json` (`"manifest_path":"<path>"`) also embed `<tempdir>`.
     - Our port still implements full `.manifest.json` generation (2-space pretty JSON, mode 600, manifest lock, exact text & JSON stdout).

4. **`sync --reconcile --dry-run --json` & `sync --reconcile --json`** (`DISC-060`):
   - **Deterministic & golden-tested**:
     - All error cases (missing file, conflict markers, bad JSON, dup ID, dup `external_ref`, `--no-db`, `--robot`, `BR_OUTPUT_FORMAT=json`, both `--dry-run` (0 locks) and live (2 locks)).
   - **Cannot be golden-captured by `oracle.py`**:
     - Every exit-0 `--reconcile --json` (both `--dry-run` and live, even with `-q` because `-q` does not suppress `--json`) prints `"jsonl_path":"<tempdir>/.beads/issues.jsonl"`, which `oracle.py` does not scrub for `sync`.
     - Our port implements the full `br.sync.reconcile.v1` JSON output for both `--dry-run` and live apply.

5. **`sync --witness` and `sync --migrate-source-repo-path`** (`DISC-060`):
   - **Deterministic & golden-tested**:
     - `--witness -q` (basic, `--witness-chunk-lines`, `--witness-parallelism`, with `beads.base.jsonl`, `--no-db`) and all non-quiet `--witness` errors (missing file, conflict markers, symlink `issues.jsonl`, symlink `beads.base.jsonl`, `--json`, `--no-db`, two-error combos).
     - `--migrate-source-repo-path -q` / `--dry-run -q` (settled DB, `--no-db` canonical JSONL) and all non-quiet errors (equal-timestamp divergent DB/JSONL payload on `clean` and `--no-db`, `--apply --expect-plan-sha256 <wrong>` in text/`--json`/`--no-db`, conflict markers, bad JSON, two-error combos).
   - **Cannot be golden-captured by `oracle.py`**:
     - Exit-0 non-quiet `--witness` (text & `--json`) prints `Path: <tempdir>/.beads/issues.jsonl` (and `Base path: ...`).
     - Exit-0 non-quiet `--migrate-source-repo-path` (text & `--json`) prints `Target: <tempdir>`, `target_path_sha256`, and `plan_sha256` (which hashes `target_path` + `mtime`).
     - Our port implements full `br.jsonl-witness.v1` Merkle chunking/comparison/reuse/parallel-work/materialization and full `source_repo_path` migration planning & text/JSON rendering.

6. **`sync --merge`** (both sides modified same field, full 3-way merge) (`DISC-060`):
   - **100% deterministic under `oracle.py`** across text, `--json`, `--robot`, `-q`, `--no-db`, `--actor`, all strategies (manual, `--force-db`, `--force-jsonl`, `--force`), all conflict kinds (`BothModified`, `AmbiguousBase`, `DeleteVsModify`, `ConvergentCreation`), comment multiset union (`+1us`), tombstone protection, merge-deletion tombstoning, missing `issues.jsonl`, missing `beads.base.jsonl`, and ID-collision relocation!
   - `@tty` on `--merge` success prints a rich Unicode panel (`╭─── Merge ───╮`), refused under `DISC-021`; `@tty` on conflict exits 7 cleanly (empty stdout).

## Shared files touched
- `alone/types.antt`: added stand-in types `syncrest-SalvageOut`, `syncrest-MergeEntry`, `syncrest-MergeOutcome`, `syncrest-IdCollisionRec`, `syncrest-WitnessChunk`.
- `beads_rattle/specs/Lib.antt`: added `pub mod SyncRest`.
- `beads_rattle/src/lib.rt`: added `pub mod syncrest;`.
- `beads_rattle/proofs/Lib.antt`: added `pub mod SyncRest`, `pub mod VectorsSyncRest`, and `pub from Rattle.beads_rattle.proofs.SyncRest use syncrest-push_bytes-returns`.
- `beads_rattle/proofs/Invariants.antt`: added `SyncRest` import and 10 loop invariant records (`syncrest-push_bytes`, `syncrest-salvage_walk`, `syncrest-salvage_rejected_json`, `syncrest-salvage_rejected_text`, `syncrest-manifest_ids_json`, `syncrest-reconcile_id_list`, `syncrest-witness_chunks_json`, `syncrest-migrate_ids_json`, `syncrest-merge_collisions_json`, `syncrest-merge_collisions_text`).
- `shell/src/lib.rt`: added `pub mod syncrest;`.
- `shell/src/importing.rt`: added `actor: Option<String>` to `SyncFlags`, parsed `--actor`, and wired `--skip-invalid-records`, `--reconcile --json`, `--flush-only [--force] --manifest`, `--merge`, `--witness`, `--migrate-source-repo-path`, and `--reconcile-additive` to `crate::syncrest` / `crate::dbwrite::run_flush_only_ex`.
- `shell/src/dbwrite.rt`: added `run_flush_only_ex(..., manifest: bool)` (with `run_flush_only` delegating with `false`), calling `crate::syncrest::finish_manifest_export` when `manifest` is true.
- `shell/src/store.rt`: extended `date_shown` to also accept `Z`-terminated RFC3339 timestamps (`YYYY-MM-DDTHH:MM:SS...Z`) stored in SQLite rows, matching `br`'s `parse_datetime` (`br-src/src/storage/sqlite.rs:19818`).

## Gate results (all passed after final code edit)
- `cases`: `159 cases of the slice; 68 are answered by br` (`159 captured, each 3 times with equal results; 19677 in all`, exit 0)
- `clauses`: `19677 cases, 19677 named by a clause` (0 warnings on `syncr_*` clauses)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 34, "declarations": 1967, "not_admitted": 0, "left_to_the_build": [], "only_equations": 68, "stand_in_types": true, "seconds": 1.16, "project": null}` (exit 0)
- `plant`: not planted (PLANT IS OFF per owner order / round 2 rules)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `158 of 159 cases match the original (stderr not compared), and 1 are refused as agreed in DISC-021. 19518 others weren't asked` (`{"verdict": "PART", "passed": 158, "refused_as_agreed": 1, "failed": 0, "unclear": 0, "pending": 0, "cases": 159, "left_out": 19518, ...}`, exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 559, "7": 441}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "br", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle_port.py", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"0": 557, "7": 443}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "br", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle_port.py", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `run-all`: `19343 of 19677 cases match the original (stderr not compared), and 334 are refused as agreed in DISC-015, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (`{"verdict": "PASS", "passed": 19343, "refused_as_agreed": 334, "failed": 0, "unclear": 0, "pending": 0, "cases": 19677, "left_out": 0, ...}`, exit 0)

## Open
- Oracle non-determinism for the 5 path/PID/inode/manifest-lock categories documented above (cannot be changed without editing `legacy/oracle.py`, which slices may not edit). Notably, our port implements all 6 modes in full (and the first run of `random 1000 7`, before fixing `_bundle` for `.manifest.json`, incidentally confirmed byte-for-byte parity with `br` on exit-0 `--flush-only --force --manifest` text, `--json`, and `-q` outputs apart from the tempdir path and unnormalized manifest lock hash).
