# Notes on slice 35, `35-rare-writes` (round 2)

## Status
- **READY**: all gates (`cases`, `clauses`, `spec`, `build`, `run`, `run-all`, `random 1000 7`, `random 1000 42`) passed with 0 failures (`19395/19731` passed and `336` refused as agreed in `run-all`; `0` differing and `0` refused on both `random 1000 7` and `random 1000 42`).
- **Not planted** (`plant` is off).

## Scope (`slices/35-rare-writes.md`)

14 previously untested CLI options across `audit` and `capacity`:
1. `audit record`: `--issue-id`, `--model`, `--prompt`, `--response`, `--tool-name`, `--error`
2. `audit coordination`: `--command`
3. `audit label`: `--reason`
4. `capacity exempt`: `--robot`
5. `capacity renew`: `--reason`, `--robot`
6. `capacity revoke`: `--group`, `--reason`, `--robot`

Audit of open refusals across `differences-base.tsv` and `slices/*/differences.tsv` before slice 35: 0 open non-TTY refusals for `audit`/`capacity` (only 3 `@tty` rich-output cases `swarmed_cap_list_tty`, `swarmed_alog_tty`, `swarmed_asum_tty` under `DISC-054`). Therefore `slices/35-rare-writes/answered.txt` is empty.

## Behavior Verified Against `br 0.7.6` (`br-src/` + two rounds of `./lane 35-rare-writes ask`)

### 1. `audit record`: `--issue-id`, `--model`, `--prompt`, `--response`, `--tool-name`, `--error`
- All 6 flags are `Option<String>` (single occurrence, value required, separate leading-`-` rejected with exit 2 unless `--flag=-x`; none conflict with `--stdin`).
- With `--stdin` and valid JSON containing non-empty `"id"` and non-blank `"kind"`: `br` accepts and ignores all 6 flags, appends compact JSON to `.beads/interactions.jsonl`, leaves `.write.lock` + `.br-db-write-<hash>.lock`, and emits JSON, TOON (`BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon`), plain ID text, or silent output (`-q`). Answered in full.
- Without `--stdin` and missing or blank `--kind`, symlink `interactions.jsonl`, or missing `.beads/`: fails deterministically with exit 7 (leaving matching locks whenever a workspace exists). Answered in full.
- Without `--stdin` and non-blank `--kind` on a valid workspace: `br` builds `AuditEntry { id: None, ... }` and `append_entry` calls `new_audit_id()` hashing `std::process::id()`, producing a different `int-<16hex>` ID in stdout and `.beads/interactions.jsonl` on every run (`DISC-056`, cannot be frozen as a 3-run golden; port refuses with status 7).

### 2. `audit coordination`: `--command`
- Single string option (`default_value = "br coordination status"`; accepts `""`, blank, `--command=-x`, control characters, Unicode, and strings > 256 bytes; rejects duplicates, missing value, separate `-x`, extra positional words with exit 2).
- With `--stdin` and 0 claims (`{"claims":[]}`, `[]`, JSONL empty claims): succeeds deterministically (exit 0, no write locks, `interactions.jsonl` untouched) across JSON, TOON, plain text, and `-q`. Answered in full.
- Missing `--stdin`, empty/malformed stdin, wrong shape, bad claim, or missing `.beads/`: deterministic exit 7. Answered in full.
- One or more valid claims on stdin: `br` calls `new_audit_id()` hashing PID (`DISC-056`, non-deterministic; port refuses with status 7).

### 3. `audit label`: `--reason`
- Single string option (accepts `""`, blank, `--reason=-x`, Unicode, control characters; rejects duplicates, missing value, separate `-x`, missing `<ENTRY_ID>`, extra positional words with exit 2).
- Missing or blank `--label`, blank `<ENTRY_ID>`, missing `interactions.jsonl`, missing entry ID in `interactions.jsonl`, symlink `interactions.jsonl`, `--no-db`, or missing `.beads/`: fails deterministically with exit 7 (leaving `.write.lock` + `.br-db-write-<hash>.lock` whenever a workspace exists). Answered in full.
- Existing `<ENTRY_ID>` in `interactions.jsonl` with non-blank `--label`: `br` ALWAYS creates a new entry with `id: None` -> PID-hashed `new_audit_id()` (`DISC-056`, non-deterministic; port refuses with status 7).

### 4. `capacity exempt --robot`, `capacity renew --reason --robot`, `capacity revoke --group --reason --robot`
- `--robot` sets `OutputMode::Json` via `command_requests_robot_json` (`br-src/src/cli/mod.rs:1766`), overriding `-q`, `BR_OUTPUT_FORMAT=toon`, `TOON_DEFAULT_FORMAT=toon`, and `@tty`.
- Without `--json`/`--robot`/`-q`: `BR_OUTPUT_FORMAT=toon` and `TOON_DEFAULT_FORMAT=toon` emit TOON; `@tty` with `--no-color`, `NO_COLOR=1`, or `TERM=dumb` emits plain `✓ ...` text; `@tty` on a color terminal emits ANSI bold green `\x1b[1;32m✓\x1b[0m ...` (refused with status 7 under `DISC-054` before mutating the database).
- `capacity exempt`: trims and ASCII-lowercases `capacity_name` regardless of `.beads/policy.yaml` casing (`In_Progress`/`WIP` -> `in_progress`/`wip`), preserves trimmed `--provider` casing, parses flexible `--expires` (`RFC3339`, `YYYY-MM-DD` at 09:00:00 UTC, `+Nm`/`+Nh`/`+Nd`/`+Nw` rejecting `+Ns`, `today` at 17:00:00 UTC, `tomorrow`, `next-week`/`nextweek`), and replaces any existing active, expired, or revoked exemption row.
- `capacity renew`: preserves `capacity_exemptions.reason` in stdout JSON and records trimmed `--reason` (or `NULL` when omitted/blank) only in `capacity_exemption_history`; omitting `--expires` clears `expires_at` when `require_expiry: false`; `max_ttl_seconds` allows exact equality (`now + max_ttl_seconds`) and rejects anything later; rejects missing, ended, and expired exemptions.
- `capacity revoke`: `--group` targets `capacity_kind = 'group'` (rejecting `status` rows of the same name), requires neither `.beads/policy.yaml` nor an authorized/non-empty `--provider`, preserves stored `provider` and `reason` in stdout JSON, sets `ended_at`/`ended_action = "revoked"`/`ended_by` (actor)/`state = "revoked"`, logs trimmed `--provider` and `--reason` in `capacity_exemption_history`, and sanitizes control characters in human text via `sanitize_terminal_inline` (`clean 0`).

## Bugs Found and Fixed in Existing Port Code

1. **Missing TOON output in `shell/src/dbwrite.rt` (`run_capacity_mutate`)**: `capacity_mutate` was called with `it.json` instead of `it.json || it.toon` and never routed through `crate::toon::print_plain`, so `@BR_OUTPUT_FORMAT=toon` / `@TOON_DEFAULT_FORMAT=toon` printed plain text instead of TOON. Fixed.
2. **Missing rich color-TTY refusal in `shell/src/dbwrite.rt` (`run_capacity_mutate`)**: on a color `@tty` without `--json`/`--robot`/`-q`/`--no-color`/`NO_COLOR`/`TERM=dumb`/env-format, `br` prints `\x1b[1;32m✓\x1b[0m ...` (`OutputContext::success`). Added `DISC-054` refusal after `capacity_mutate` validates (so invalid calls still leave matching locks, while valid color-TTY calls refuse with status 7 without modifying DB or `last-touched`; `--no-color`, `NO_COLOR=1`, `TERM=dumb`, `--robot`, `--json`, `-q`, and TOON are all answered).
3. **Re-grant over expired exemption wrongly rejected in `shell/src/dbwrite.rt` (`run_capacity_mutate`)**: the expired-row guard ran for `action == 0` (`exempt`), causing `capacity exempt` to exit 7 over an expired row where `br` succeeds (`INSERT OR REPLACE`). Scoped the guard to `action != 0` and treated unparseable `expires_at` as expired to match `sqlite.rs:4978`.
4. **Incomplete/inaccurate `--expires` parsing in `shell/src/dbwrite.rt` (`parse_expires_date`)**: previously parsed `YYYY-MM-DD` as `00:00:00Z` instead of `09:00:00Z`, omitted `today` (`17:00:00Z`) and `next-week`/`nextweek` (`+7d 09:00:00Z`), and accepted `+Ns` / uppercase units. Removed the duplicate helper and delegated to the proved core `beads_rattle::changing::flexible_date(&clock, crate::zone::is_utc(), raw)`.
5. **Uppercase `policy.yaml` capacity names not lowercased in `beads_rattle/specs/DbWrite.antt` & `beads_rattle/src/dbwrite.rt` (`find_ci`, `capacity_mutate`)**: `find_ci` returned the policy entry's original casing (`"WIP"`) instead of `lowered w` (`"wip"`), contradicting `sqlite.rs:4889` (`capacity_name.trim().to_lowercase()`). Updated `find_ci` to return `Some (lowered w)` and guarded against blank `name_in`.
6. **Missing terminal sanitization in `beads_rattle/specs/DbWrite.antt` & `beads_rattle/src/dbwrite.rt` (`cap_expiry_text`, `cap_text`, `push_cap_expiry_text`, `push_cap_text_a`, `push_cap_text_b`)**: human `✓ ...` output emitted raw bytes instead of `sanitize_terminal_inline`, failing when a DB `provider` contained control characters (`ops\x1b[31m`). Wired `Update.clean 0` / `update::push_clean`.

## Changed and Added Files

- Existing files changed:
  - `beads_rattle/specs/DbWrite.antt`: `find_ci`, `cap_expiry_text`, `cap_text`, `capacity_mutate`
  - `beads_rattle/src/dbwrite.rt`: `find_ci`, `push_cap_expiry_text`, `push_cap_text_a`, `push_cap_text_b`, `capacity_mutate`
  - `shell/src/dbwrite.rt`: removed `parse_expires_date`, updated `run_capacity_mutate`
  - `beads_rattle/proofs/Lib.antt`: exported `pub mod VectorsRareWrites`
- Slice files in `slices/35-rare-writes/`:
  - `prefix` (`rarew_`), `cases.py` (213 cases), `SPEC.md` (`S55.1`–`S55.6`), `answered.txt` (empty), `differences.tsv` (3 color-TTY cases under `DISC-054`: `rarew_cex_tty`, `rarew_cren_tty`, `rarew_crev_group_tty`), `DISCREPANCIES.md` (`DISC-054`, `DISC-056`), `vectors.py` (`VectorsRareWrites`, 129 equations), `random.py`, `try.py`, `NOTES.md`.

## Gate Results (Exact Last Lines)

- `cases`: `213 cases of the slice; 108 are answered by br` (`213 captured, each 3 times with equal results; 19731 in all`, exit 0)
- `clauses`: `19731 cases, 19731 named by a clause` (exit 1 solely from pre-existing broad-wildcard warnings in older slices; 0 warnings on `rarew_*`)
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 36, "declarations": 2307, "not_admitted": 0, "left_to_the_build": [], "only_equations": 129, "stand_in_types": true, "seconds": 0.9, "project": null}` (exit 0)
- `build`: `BUILT AND PROVED: bazel build //... exit 0` (exit 0)
- `run`: `210 of 213 cases match the original (stderr not compared), and 3 are refused as agreed in DISC-054. 19518 others weren't asked` (exit 0)
- `run-all`: `19395 of 19731 cases match the original (stderr not compared), and 336 are refused as agreed in DISC-015, DISC-020, DISC-021, DISC-022, DISC-025, DISC-026, DISC-029, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, DISC-057, DISC-061, DISC-069, DISC-114` (exit 0)
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"7": 209, "0": 613, "2": 178}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"2": 141, "0": 625, "7": 234}, "asked": {}, "differing": [], "refused": 0, "refused_cases": [], "stderr": false, "commands": [["python3", "-I", "legacy/oracle.py", "BR", "legacy/fixed_clock.so"], ["python3", "-I", "legacy/oracle.py", "--port", "bazel-bin/tool/beads.o3"]]}` (exit 0)

## OPEN

None. All 14 options are covered and verified; the only remaining refusals are color-terminal ANSI styling on `capacity exempt`/`renew`/`revoke` (`DISC-054`, 3 cases in `differences.tsv`) and `br`'s non-deterministic PID-hashed `new_audit_id()` writes (`DISC-056`).
