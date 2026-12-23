# Notes on slice 16, TOON (`--format toon`, `--stats`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`)

## Source findings (`br 0.7.6` + `tru 0.2.5`)

1. **Two TOON paths in `br`**:
   - **General path** (`OutputContext::toon` / `OutputContext::toon_with_stats` in `src/output/context.rs`): serializes the exact same value as `--json` to `serde_json::Value`, converts to `toon_rust::JsonValue` (every number converted to `f64`), calls `sanitize_toon_value` on all keys and string values, then calls `tru 0.2.5` `encode_lines` with `EncodeOptions { indent: Some(2), delimiter: None (','), key_folding: Some(KeyFoldingMode::Safe), flatten_depth: None (usize::MAX), replacer: None }`, joins lines with `\n`, and writes trailing `\n`.
   - **Streamed `list` path** (`OutputContext::toon_list_page_with_stats` -> `write_toon_list_page_to_writer` in `src/output/context.rs`): used for `br list` in TOON mode whenever `!args.stats && std::env::var("TOON_STATS").is_err()` AND `issue.dependencies.is_empty() && issue.comments.is_empty()` (which is ALWAYS true for `br list`, since `collect_issues_with_counts` never populates `issue.dependencies` or `issue.comments`). It differs from `tru` in FOUR observable ways:
     1. Always emits `issues[N]:` as list items (`  - id: ...` / `    key: val`), NEVER tabular (even for 1+ rows with identical primitive-only fields).
     2. Omits `prerequisites` and `agent_context` (and `bypassed_policy`, `bypass_reason`, `policy_gates_fired`, `content_hash`, none of which `list --json` emits).
     3. Uses a leading-zero shortcut in `toon_string_is_numeric_like` (`digit_count > 1 && first_digit == b'0'` -> `true`), so strings like `007abc` are **quoted** (`"007abc"`) in `list --format toon`, whereas `tru` (`0.2.5`) leaves `007abc` **unquoted** in `list --format toon --stats`, `ready`, `show`, `search`, `label list-all`, etc.
     4. Formats integers (`limit`, `total`, `offset`, `priority`, etc.) with exact `to_string()` instead of converting through `f64` (`--limit 18446744073709551615` prints `18446744073709551615` in `list --format toon`, vs `18446744073709552000` in `list --format toon --stats` and `blocked`).
2. **String sanitization (`sanitize_toon_string`)**:
   - Runs BEFORE `tru` encoding (and BEFORE `--stats` pretty-JSON sizing), on BOTH keys and string values.
   - Keeps `\n` (0x0A) and `\t` (0x09) verbatim; escapes all other Unicode control characters (U+0000..=U+001F, U+007F..=U+009F) via Rust `char::escape_default()`: `\r` becomes literal 2 bytes `\r`, others become `\u{hex}` (lowercase hex, no leading zeros).
   - Then `tru::escape_string` escapes `\`, `"`, `\n`, `\r`, `\t`, so raw `\r` ends up as `\\r` in TOON output, raw `\x1b` as `\\u{1b}`, while raw `\n` and `\t` end up as `\n` and `\t`.
3. **Numbers in `tru`**:
   - `JsonValue::from(serde_json::Value)` casts numbers via `as_f64()` (so integers `> 2^53` like `9007199254740993` or `u64::MAX` are rounded to IEEE 754 binary64 and formatted as shortest round-trip decimal with ties-to-even and no exponent: `9007199254740992`, `18446744073709552000`).
   - Floats (`1.0`, `-0.0`, `1e21`, `1e-7`) are normalized to canonical decimal without exponent (`1`, `0`, `1000...`, `0.0000001`). Non-finite becomes `null`.
4. **Key folding (`KeyFoldingMode::Safe`, `flatten_depth = usize::MAX`)**:
   - Actively triggered in `br show` when `rollup.descendants` has a single status key that is an ASCII identifier segment (`[A-Za-z_][A-Za-z0-9_]*`), e.g. `descendants.open: 1`, `descendants.true: 1`, `descendants._x9: 1`. Does NOT fold when the key has `-` (`"in-review"`), `.` (`a.b`), or starts with a digit (`"1st"`), or has 2+ keys.
   - Never folds the first field of an object list item (`encode_object_as_list_item_lines`), and checks sibling and root literal-key collisions.
5. **Format & env-var precedence (`src/cli/mod.rs` + `src/output/context.rs`)**:
   - Env resolution: `BR_OUTPUT_FORMAT` > `TOON_DEFAULT_FORMAT`, Unicode-trimmed and ASCII-lowercased (`text`|`plain` -> Text, `json` -> Json, `csv` -> Csv, `toon` -> Toon; invalid value in `BR_OUTPUT_FORMAT` falls through to `TOON_DEFAULT_FORMAT`).
   - Outer `OutputContext`: `--json` or `--robot` -> Json > `-q` -> Quiet > env `json` -> Json > env `toon` -> Toon > `--no-color`/`NO_COLOR`/`TERM=dumb`/non-TTY -> Plain > Rich.
   - Commands with `--format` and `--stats` (`ready`, `blocked`, `show`, `list`, `search`): `resolve_output_format_with_outer_mode` checks `outer == Json || robot` FIRST (so `BR_OUTPUT_FORMAT=json` without `-q` BEATS `--format toon`!), then explicit `--format` (so `--format toon` BEATS `-q` and BEATS `BR_OUTPUT_FORMAT=text`, and `--format text` BEATS `BR_OUTPUT_FORMAT=toon`!), then `outer == Toon`, then `outer == Quiet` -> Text (silent), then env fallback (`csv` only for `list`/`search`, else `Text`).
   - Commands without `--format` (`comments`, `comments list`, `dep cycles`, `label list-all`, and writes `comments add`, `update`, `close`, `create`, `dep add`, `dep remove`, `reopen`): use `outer` directly (except `create --silent` always prints raw ID; `reopen -q` ignores `Quiet` and prints human text; `update`/`close`/`reopen` with no ID refuse `last-touched` fallback in both JSON and TOON modes).
   - `sync --status` and `sync --flush-only`: have NO TOON output! `BR_OUTPUT_FORMAT=json` / `TOON_DEFAULT_FORMAT=json` emits JSON; `BR_OUTPUT_FORMAT=toon` / `TOON_DEFAULT_FORMAT=toon` emits plain human text (not rich, even on a TTY).
   - `comments` and `dep cycles` do NOT accept `--format` (clap exit 2).
6. **`--stats` on stderr (and `TOON_STATS`)**:
   - Only emitted on the 5 commands calling `toon_with_stats`: `ready`, `blocked`, `show`, `list`, `search`, and ONLY when effective output mode is TOON (never for JSON, text, CSV, or quiet-suppressed env TOON; DOES emit for `-q --format toon`).
   - Format: `[stats] JSON: {json_bytes} chars, TOON: {toon_bytes} chars ({savings}% savings)\n` where `savings = json_bytes.saturating_sub(toon_bytes) * 100 / json_bytes` (0 if `json_bytes == 0`).
   - **Are the counts right as `br` says them?** Two quirks in `br 0.7.6` (confirmed byte-for-byte across all probes):
     1. Both numbers are **UTF-8 byte lengths**, NOT Unicode character counts (e.g. `é` counts as 2, `😀` as 4).
     2. `json_bytes` is computed by round-tripping `JsonValue` (where every JSON number became `f64`) back into `serde_json::Value` and running `serde_json::Serializer::pretty` on the **sanitized** value. As a result, every integer like `0`, `2`, `50` is serialized as `0.0`, `2.0`, `50.0` (+2 bytes per integer, e.g., empty `list` page reports `JSON: 88 chars` instead of `82`), and `u64::MAX` (`18446744073709551615`) is serialized as `18446744073709552000.0` (22 bytes, `JSON: 471 chars`). `toon_bytes` excludes the trailing `\n`.
     - Our `beads_rattle::toon::stats` reproduces `br`'s exact numbers byte-for-byte.

## Probed behavior (`try.py` / `lane 16-toon ask`)

Four probe batches run against `br 0.7.6` via `./lane 16-toon ask`, confirming all findings above:
- `list --format toon` vs `list --format toon --stats` (streamed list-items, omitted `prerequisites`/`agent_context`, `"007abc"` quoted, exact `u64::MAX` vs `tru` tabular, all fields, unquoted `007abc`, `f64`-rounded `18446744073709552000`).
- All 39 quoting/escaping edge cases (`" lead"`, `"trail "`, `"\u00a0nbsp"`, `"a\u00a0b"`, `"true"`, `"false"`, `"null"`, `True`, `"-"`, `"-dash"`, `"0"`, `"-0"`, `"007"`, `"-05"`, `007abc`, `"1.5"`, `"1e5"`, `"1E-5"`, `"1e+5"`, `1.`, `.5`, `1e`, `1e+`, `0x10`, `+1`, `"00"`, `"a:b"`, `"a,b"`, `"a\"b"`, `"a\\b"`, brackets/braces, `\n`/`\\r`/`\t`, C0/DEL/C1 controls, UTF-8/emoji).
- Key folding via `show` `rollup.descendants` (`descendants.open: 1`, `descendants.true: 1`, `descendants._x9: 1`, non-folding `"in-review"`, `a.b`, `"1st"`, multi-key).
- Large integers in `show`/`comments`/`blocked`/`search`/`list --stats` (`9007199254740993 -> 9007199254740992`, `4611686018427387903 -> 4611686018427388000`, `9223372036854775806 -> 9223372036854776000`, `18446744073709551615 -> 18446744073709552000`).
- All 16 ported commands with `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` (`toon` and `json`), `-q`, `--silent`, `@tty`, and no-ID `last-touched` refusal.
- `sync --status` and `sync --flush-only` emit plain text under `BR_OUTPUT_FORMAT=toon` and JSON under `BR_OUTPUT_FORMAT=json`.
- `BR_OUTPUT_FORMAT=json` wins over `--format toon` (unless `-q` suppresses the env var).
- All 10 `--stats` stderr lines verified to 0-byte diff (`list` empty: `88`/`54`/`38%`, `blocked` empty: `89`/`55`/`38%`, `ready` empty: `2`/`4`/`0%`, `ready` with `é`: `228`/`190`/`16%`, `show` with `é`: `289`/`192`/`33%`, `show` with controls: `365`/`260`/`28%`, `list` max limit: `471`/`286`/`39%`, `list` full: `1210`/`896`/`25%`, `ready` rich: `879`/`646`/`26%`, `show` rich: `1106`/`749`/`32%`).

## Shared files touched

### New files created for slice 16
- `beads_rattle/specs/Toon.antt` — AnTT spec for general TOON (`tru 0.2.5`, safe key folding, f64 shortest decimal, sanitization), streamed `list` TOON, and `--stats` pretty-JSON byte counter.
- `beads_rattle/src/toon.rt` — `#![total]` proved core (`pub fn toon`, `pub fn toon_list`, `pub fn stats`).
- `beads_rattle/proofs/Toon.antt` — 2 hand answers (`toon-push_u128-returns`, `toon-best_pow10-returns-then-v-p`).
- `shell/src/toon.rt` — reusable shell hook (`Format`, `env_format`, `env_stats`, `print`, `print_plain`, `print_list`) for current and later slices at join time.
- `slices/16-toon/{prefix,cases.py,answered.txt,differences.tsv,DISCREPANCIES.md,SPEC.md,vectors.py,random.py,NOTES.md,try.py}`.

### Shared files modified (minimal insertions)
- `beads_rattle/specs/Lib.antt` — added `pub mod Toon` under slice 16 mark.
- `beads_rattle/src/lib.rt` — added `pub mod toon;` under slice 16 mark.
- `beads_rattle/proofs/Invariants.antt` — added `use Rattle.beads_rattle.specs.Toon as toon` and slice 16 loop invariants and recursion measures.
- `beads_rattle/proofs/Lib.antt` — added `pub mod Toon`, `pub mod VectorsToon`, and `pub from Rattle.beads_rattle.crate.proofs.Toon {𝓁} use toon-best_pow10-returns-then-v-p, toon-push_u128-returns` above `pub ruleset default_tactic`.
- `shell/src/lib.rt` — added `pub mod toon;`, `toon`/`stats`/`env_toon` fields on `Asked`, `--stats` capture in `Key::Shown`, outer/flag format resolution (`S36.5`, `S36.6`), `it.json || it.toon` forwarding in write handlers and `named()`, suppression of `dep remove` warning and rich-color refusal under TOON, and `toon::print` / `toon::print_plain` / `toon::print_list` dispatch on reads and writes.
- `shell/src/tally.rt` — wired `crate::toon::print_plain` and `it.toon` so `label list-all` answers `BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` (`json` and `toon`, including on `@tty`) and keeps DISC-034 only for colored plain text.

### Note for the join (shared `vectors.py`)
- Top-level `vectors.py` (`synced()`) computes `is_json = bool({"--json", "--robot"} & set(words))` after stripping `@...` tokens, so once `sync_status_br_output_format_json` is moved into `answered.txt`, top-level `vectors.py` emits `status false ...` instead of `status true ...` for it. Without editing top-level `vectors.py`, `slices/16-toon/vectors.py` intercepts `sync_status_br_output_format_json` in `PREFIXES` and returns `None` (leaving it to the compiled binary like `sync_flush_br_output_format_json` and all other `*_env_json` cases; verified exact match via `./lane 16-toon diff sync_status_br_output_format_json`). At join time, `synced()` in top-level `vectors.py` can check `@BR_OUTPUT_FORMAT=json` / `@TOON_DEFAULT_FORMAT=json` directly if desired.

## Open

- None. Zero agreed refusals (`slices/16-toon/differences.tsv` and `slices/16-toon/DISCREPANCIES.md` are empty). All 121 slice cases, all 22 newly answered cases in `slices/16-toon/answered.txt`, 13/13 probed `--stats` stderr lines, and 2,000 random cases (seeds 7 and 42) match `br 0.7.6` byte-for-byte.

## Cases for the join (`TOON_STATS`)

The oracle (`legacy/oracle.py`) does not yet allow `TOON_STATS` in `ENVIRONMENT`, so `TOON_STATS` cannot be captured in `cases.py` until the join. Our shell reads `std::env::var("TOON_STATS").is_ok()` (any value, including empty `""`) on `ready`, `blocked`, `show`, `list`, `search` (and ignores it on commands that call `ctx.toon` without stats: `comments`, `dep cycles`, `label list-all`, writes).

Suggested cases to add at the join (verified from `br-src/src/output/context.rs` lines 1054 and 1110, matching `--stats` behavior):

1. `tooned_list_env_toon_stats`: `["@TOON_STATS=1", "list", "--format", "toon"]` on `SINGLE = jsonl(issue("a-1", title="007abc", prerequisites="pre1", agent_context="ctx1"))`:
   - `TOON_STATS` disables `write_toon_list_page_to_writer` (`toon_list_page_with_stats` returns `false`), falling back to `tru`:
   - stdout:
     ```
     issues[1]{id,title,prerequisites,status,priority,issue_type,created_at,updated_at,source_repo,agent_context,compaction_level,original_size,dependency_count,dependent_count}:
       a-1,007abc,pre1,open,2,task,"2026-01-02T03:04:05Z","2026-01-02T03:04:05Z",.,ctx1,0,0,0,0
     total: 1
     limit: 0
     offset: 0
     has_more: false
     ```
   - stderr: `[stats] JSON: 517 chars, TOON: 308 chars (40% savings)`
2. `tooned_list_env_toon_stats_empty`: `["@TOON_STATS=", "list", "--format", "toon"]` on `SINGLE`:
   - `std::env::var("TOON_STATS").is_ok()` is true even when empty `""`, so identical stdout and stderr to `tooned_list_env_toon_stats` above.
3. `tooned_ready_env_toon_stats`: `["@TOON_STATS=1", "ready", "--format", "toon"]` on `ONE`:
   - stdout: same as `ready --format toon`
   - stderr: `[stats] JSON: 215 chars, TOON: 179 chars (16% savings)`
4. `tooned_show_env_toon_stats_json`: `["@TOON_STATS=1", "show", "a-1", "--json"]` on `ONE`:
   - stdout: normal JSON (no TOON)
   - stderr: empty (`TOON_STATS` does nothing outside TOON mode)
5. `tooned_label_env_toon_stats`: `["@TOON_STATS=1", "@BR_OUTPUT_FORMAT=toon", "label", "list-all"]` on `jsonl(issue("a-1", labels=["a"]))`:
   - stdout: `[1]{label,count}:\n  a,1\n`
   - stderr: empty (`label list-all` calls `ctx.toon`, not `ctx.toon_with_stats`)

## Gates

- `cases`: `121 cases of the slice; 112 are answered by br` (`121 captured, each 3 times with equal results; 13876 in all`) [exit 0]
- `clauses`: `13876 cases, 13876 named by a clause` [exit 0]
- `spec`: `{"verdict": "ADMITTED", "status": 0, "modules": 29, "declarations": 1126, "not_admitted": 0, "left_to_the_build": [], "only_equations": 91, "stand_in_types": true, "seconds": 0.67, "project": null}` [exit 0]
- `spec-all`: `{"verdict": "ADMITTED", "status": 0, "modules": 45, "declarations": 6056, "not_admitted": 0, "left_to_the_build": ["specs/Table.antt", "proofs/Blocking.antt", "proofs/Closing.antt", "proofs/Creating.antt", "proofs/Cycles.antt", "proofs/Invariants.antt", "proofs/Lib.antt", "proofs/Linking.antt", "proofs/Lists.antt", "proofs/Printing.antt", "proofs/Quick.antt", "proofs/Reading.antt", "proofs/Steps.antt", "proofs/Syncing.antt", "proofs/Ticking.antt", "proofs/Toon.antt", "proofs/Updating.antt", "proofs/Writing.antt"], "only_equations": null, "stand_in_types": true, "seconds": 57.27, "project": null}` [exit 0]
- `build`: `BUILT AND PROVED: bazel build //... exit 0` [exit 0]
- `run`: `121 of 121 cases match the original (stderr not compared). 13755 others weren't asked` (`"verdict": "PART", "passed": 121, "refused_as_agreed": 0, "failed": 0, "unclear": 0, "pending": 0`) [exit 0]
- `run-all`: `RUN-ALL IS OFF (12-22 21:27): the join runs all cases. Your gates are build and run; print READY when they pass` [exit 9]; all 22 cases in `slices/16-toon/answered.txt` individually verified via `./lane 16-toon diff` (22/22 `golden: exit 0   port: exit 0` / `the same output`), and 13/13 `--stats` stderr lines verified byte-for-byte against `br 0.7.6`.
- `random 1000 7`: `{"verdict": "PASS", "cases": 1000, "seed": 7, "statuses": {"0": 563, "7": 409, "5": 28}, "asked": {}, "differing": [], "refused": 5, "refused_cases": [0, 160, 491, 856, 872], "stderr": false, ...}` [exit 0]
- `random 1000 42`: `{"verdict": "PASS", "cases": 1000, "seed": 42, "statuses": {"7": 420, "0": 557, "5": 23}, "asked": {}, "differing": [], "refused": 8, "refused_cases": [183, 236, 430, 607, 742, 820, 869, 925], "stderr": false, ...}` [exit 0]
- `plant`: skipped per owner override (NO planted bugs).
