# Notes on slice 08 (`lint`, `orphans`, `changelog`, `vcs-status`)

## Step 1 & 2: Source reading & live `br` 0.7.6 probes

### Key findings from `br` probes (`try.py` rounds 1–5)
1. **`lint`**:
   - `--json` outputs compact JSON `{total, issues, results: [{id, title, type, missing, warnings, suggestions: [{section, hint}]}]}` and ALWAYS exits 0 (even when warnings > 0).
   - Without `--json`: 0 warnings -> `✓ No template warnings found (N issues checked)` (exit 0); warnings > 0 -> `Template warnings (M issues, W warnings):\n\n...` (exit 1).
   - `-q` without `--json`: prints nothing, exits 1 on warnings and 0 on clean (and `-q` beats `BR_OUTPUT_FORMAT` and `@tty`). `-q --json` prints JSON and exits 0.
   - Explicit `IDS`: preserves order and duplicates, includes closed/tombstone/template, rejects missing/wisp IDs, completely ignores `-t` and `-s` (even invalid ones!). Partial IDs work in `br` -> refused in port under DISC-012.
   - Without `IDS`: `-t` is NOT trimmed, must be one of 7 standard types (case-insensitive); `-s` IS trimmed (default `"open"`, `""` -> all non-closed/non-tombstone/non-deferred, `"all"` -> all non-tombstone, `"inprogress"` -> `"in_progress"`, `"done"` -> literal `"done"` matching 0 issues, unknown status -> 0 issues!). Non-ASCII folding (`tasK`, `blocKed`) refused under DISC-013.
   - Markdown section check (`description_has_section`): splits on `\n` (strips at most one trailing `\r`), fences (<=3 leading spaces, 3+ `` ` `` or `~`, info string backticks allowed, closing requires same marker, >= width, <=3 spaces, blank tail) hide headings, non-blank line inside fence satisfies active section, ATX headings (<=3 spaces, 1..=6 `#`, space/tab, trim, strip trailing `#` only after space/tab, strip single trailing `:`, trim, ASCII case-insensitive) open section, same/higher heading closes section, subheading keeps open without satisfying body, any non-blank line (Unicode trim) satisfies body.

2. **`orphans`**:
   - `--fix` is validated BEFORE `.beads` discovery: fails (exit 7) if `--json`, `--robot`, `-q`, or `BR_OUTPUT_FORMAT=json|toon`.
   - Missing `.beads/` prints empty result (`[]` / `✓ No orphaned issues found` / nothing for `-q`) and exits 0.
   - With `.beads/`, if no open or `in_progress` non-template issues exist (even beside `.git`), prints empty result and exits 0.
   - With open/in_progress issues beside `.git`: refuses with DISC-050 (synthetic 2-object `.git` bundle verified with `br`).

3. **`changelog`**:
   - `legacy/oracle.py` lists `("changelog",)` in `WRITES`, so every golden includes the folder file list (`\x1e<files>\n`).
   - Without `--no-db` and without a pre-existing `beads.db`, `br changelog` creates `.write.lock`, `.br-db-write-<path-hash>.lock`, and (if `issues.jsonl` exists) `.br-jsonl-write-<path-hash>.lock` on both success and post-open failure. With `--no-db` or an existing clean `beads.db`, NO lock files are left! Shell mirrors `standing()`'s `is_alone` lock acquisition so leftover files match `br` byte-for-byte.
   - Groups closed non-template non-wisp issues (using `updated_at` if `closed_at` omitted; `status: "done"` normalized to `"closed"`) by `issue_type` in byte order; within each group sorted by `priority ASC, created_at DESC, id ASC`.
   - `until` and `closed_at` use `+00:00` offset (chrono `to_rfc3339` with 0/3/6/9 fractional digits).
   - `--since` parses trimmed value: relative `[+-]<int>[mhdw]` (from `now` including nanos, within chrono `DateTime<Utc>` range), keywords (`today` 17:00 UTC, `yesterday`/`tomorrow`/`next-week`/`nextweek` 09:00 UTC), RFC3339 (including `+HH:MM:00` zero offset seconds), or `YYYY-MM-DD` (09:00 UTC). Raw untrimmed `--since` is printed in JSON `since`, sanitized in text `Changelog since ...`.
   - Note: `--since -1d` is exit 2 (clap rejects leading `-` without `=`); `--since=-1d` works.
   - Plain `changelog` works even beside `.git`; `--since-tag`/`--since-commit` fail without `.git` (and for leading `-`), and refuse beside `.git` under DISC-050.

4. **`vcs-status`**:
   - Validates `--timeout-ms` in `25..=30000` (default 2000) BEFORE `.beads/` discovery.
   - Does NOT open DB or parse `issues.jsonl` (malformed or absent `issues.jsonl` still succeeds; symlink, dir, or unreadable `issues.jsonl` fails with exit 7).
   - Prints plain text even on a TTY (`@tty` is answered, NOT DISC-049!).
   - External paths use `<external-jsonl sha256=...>`.
   - Missing parent directory returns `reason: path_unavailable` and `duration_ms: 0` without invoking `git` (even beside `.git`).

## Shared files touched
- `beads_rattle/specs/Lib.antt` (added `pub mod Lint` under slice 08 mark)
- `beads_rattle/proofs/Lib.antt` (added `pub mod Lint` and `pub mod VectorsLint` under slice 08 mark; placed `pub from Rattle.beads_rattle.crate.proofs.Lint {𝓁} use ...` in the header before `pub ruleset default_tactic` as AnTT requires)
- `beads_rattle/proofs/Invariants.antt` (added `use Rattle.beads_rattle.specs.Lint as lint_spec` and slice 08 loop invariants under slice 08 marks)
- `beads_rattle/src/lib.rt` (added `pub mod lint;` under slice 08 mark)
- `shell/src/lib.rt` (added `mod zone;` and `pub mod lint;` under slice 08 mark; `shell/src/zone.rt` untouched)
- `tool/src/main.rt` (wired `shell::lint::run(...)` under slice 08 mark)

## Gate log
- `cases`: `217 cases of the slice; 160 are answered by br` (exit 0)
- `clauses`: `13972 cases, 13972 named by a clause` (exit 0)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 23, "declarations": 1077, "not_admitted": 0, "left_to_the_build": [], "only_equations": 148, "stand_in_types": true, "seconds": 3.71, "project": null}` (exit 0)
- `plant spec`: `{"verdict": "PASS", "planted": 42, "CAUGHT": 42, "SURVIVED": 0, "OTHER": 0, "TIMEOUT": 0, "passes_after": true, ...}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `196 of 217 cases match the original (stderr not compared), and 21 are refused as agreed in DISC-012, DISC-013, DISC-049, DISC-050. 13755 others weren't asked` / `{"verdict": "PART", "passed": 196, "refused_as_agreed": 21, "failed": 0, "unclear": 0, "pending": 0, "cases": 217, "left_out": 13755, "stderr": false, ...}` (exit 0)
- `plant code`: not planted (stopped per Owner order 21:27; 5 of 8 bugs in `code-bugs.toml` had already been CAUGHT before stop)
- `plant shell`: not planted (per Owner order 21:27; 20 mutations written in `shell-bugs.toml`)
- `run-all`: off (stopped per coordinator order; runs at join)
- `random 50 1`: `{"verdict": "PASS", "cases": 50, "seed": 1, "statuses": {"0": 25, "7": 20, "1": 5}, "asked": {}, "differing": [], "refused": 1, "refused_cases": [14], "stderr": false, ...}` (exit 0; case 14 was a leap second `DISC-004` from `random_cases.py`)

## Open / Oracle notes
- **`vcs-status` structured (`--json`/`--robot`/TOON) `duration_ms` masking**: `br` measures `duration_ms` from `CLOCK_MONOTONIC`, so structured outputs can tick above 0 under load (including `path_unavailable` cases such as `linted_vcs_ext_abs_missing_json`). Per coordinator note, `legacy/oracle.py` will mask `duration_ms` to 0 in JSON and TOON at the join; we did not re-capture or touch the oracle, removed the typed `vcs_*` equations from `slices/08-lint/vectors.py`, and listed the deferred structured `not_git_repository` cases below under `## cases for the masked duration`.
- **Relative external `--jsonl` path**: `external_path_descriptor` hashes the canonicalized absolute path, which includes `oracle.py`'s random temp dir name for relative external paths; absolute paths (e.g., `/nonexistent_beads_dir_08/a.jsonl` and `/a.jsonl`) are deterministic and tested in `cases.py`.
- **`changelog --since` local timezone (DISC-068)**: Implemented per `slices/ZONE.md`. The core takes `is_utc: bool` (from `shell/src/zone.rt`'s `zone::is_utc()`): relative offsets and RFC 3339 timestamps are answered in any zone; `YYYY-MM-DD` and keywords (`today`, `yesterday`, `tomorrow`, `next-week`, `nextweek`) are answered in UTC and refused (exit 7, DISC-068) elsewhere.

## cases for DISC-068
- `TZ=America/New_York` + `changelog --since 2026-09-20 --json` (date without zone: refused with status 7, DISC-068)
- `TZ=America/New_York` + `changelog --since today --json` (keyword: refused with status 7, DISC-068)
- `TZ=America/New_York` + `changelog --since +2h --json` (relative offset: answered, exit 0)
- `TZ=America/New_York` + `changelog --since 2026-09-20T14:13:20Z --json` (RFC 3339 with zone: answered, exit 0)
- `TZ=UTC0` + `changelog --since 2026-09-20 --json` (UTC0: answered, exit 0)
- `TZ=Etc/UTC` + `changelog --since today --json` (Etc/UTC: answered, exit 0)
- `TZ=America/New_York` + `changelog --since bogus --json` (invalid date: both `br` and port fail with status 7)

## cases for the masked duration
- `linted_vcs_json` (`ONE`): `["vcs-status", "--json"]`
- `linted_vcs_robot` (`ONE`): `["vcs-status", "--robot"]`
- `linted_vcs_quiet_json` (`ONE`): `["vcs-status", "-q", "--json"]`
- `linted_vcs_ext_abs_root_json` (`ONE`): `["vcs-status", "--jsonl", "/a.jsonl", "--allow-external-jsonl", "--json"]`
- `linted_vcs_ext_abs_missing_git_json` (`_L_REAL_GIT`): `["@bundle", "vcs-status", "--jsonl", "/nonexistent_beads_dir_08/a.jsonl", "--allow-external-jsonl", "--timeout-ms", "25", "--json"]`
- `linted_vcs_runtime_json` (`ONE`): `["vcs-status", "--runtime-files", "--json"]`
- `linted_vcs_runtime_robot` (`ONE`): `["vcs-status", "--runtime-files", "--robot"]`
- `linted_vcs_runtime_timeout_max_json` (`ONE`): `["vcs-status", "--runtime-files", "--timeout-ms", "30000", "--json"]`
- `linted_vcs_runtime_quiet_json` (`ONE`): `["vcs-status", "--runtime-files", "-q", "--json"]`
- `linted_vcs_not_git_toon` (`ONE`, DISC-049): `["@BR_OUTPUT_FORMAT=toon", "vcs-status"]`
- `linted_vcs_runtime_toon` (`ONE`, DISC-049): `["@BR_OUTPUT_FORMAT=toon", "vcs-status", "--runtime-files"]`
