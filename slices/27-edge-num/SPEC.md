## S46. Edge numbers, dates, nesting, comments, metadata, cycles, clock and `--agent-context`

Updates to earlier clauses (with their original numbers) and new edge-number rules for slice 27 (`edgenm_*` and the 40 answered
cases of `answered.txt`).

- **S2.3.4** The grammar of arrays and objects has no depth limit on `issues.jsonl` lines (including ignored fields inside issues,
  dependencies and comments, matching `serde_json`'s `IgnoredAny`). Values parsed as `serde_json::Value` (dependency `metadata`
  and `--agent-context`) keep the depth limit of 127 open brackets.
  Cases: edgenm_deep_*

- **S2.6.1** A date in `issues.jsonl` is read as `chrono::DateTime<Utc>::from_str`: leading and trailing Unicode white space is
  ignored; the year is 1 to 4 unsigned digits or a `+`/`-` sign followed by 1 or more digits (value `0..=9999`, negative only
  `-0*`); month, day, hour, minute and second have 1 or 2 digits (`second` up to `60` for leap seconds); `T`, `t` or ASCII space
  separates date and time and may be followed by Unicode white space; a leap second `:60[.frac]` is stored with `at` of `:59`
  and `nanos = 1000000000 + frac` and printed as `:60[.frac]Z`.
  Cases: edgenm_dt_yr*, edgenm_dt_ws_*, edgenm_dt_t_*, edgenm_dt_sp_*, edgenm_dt_leap_*

- **S2.6.3** Optional Unicode white space may precede the zone of an `issues.jsonl` date. The zone is `Z`/`z`, `UTC` in any ASCII
  case, or a sign (`+`, `-` or U+2212 `−`) followed by 2-digit hour (`00..=23`), an optional `:`, and 2-digit minute (`00..=59`).
  The resulting UTC year must stay in `0..=9999`.
  Cases: edgenm_dt_utc_*, edgenm_dt_sp_off_*, edgenm_dt_uminus_*, edgenm_dt_off_*

- **S2.12** All dependencies in JSON must match the dependency shape and non-metadata checks (`issue_id`, non-self, non-`external:`,
  ASCII `type`), while `metadata` JSON validation runs only on the dependencies kept after S3.2 deduplication (latest `created_at`,
  first on a tie). Inside `metadata`, any valid JSON number whose magnitude is strictly below `(2^54 - 1) * 2^970` (exact IEEE-754
  `f64` finiteness, including exponents, underflow, and `0e...`) is accepted, and values at or above that threshold are refused.
  Cases: edgenm_meta_*

- **S2.13** A comment's `revision` field is unknown and ignored. Comment `id` accepts any `i64` (`-2^63 ..= 2^63 - 1`), including
  values above `2^62`. Duplicate positive `id`s on the same issue are refused unless the two comments are exact semantic duplicates
  (same `id`, `author`, `text`, and `created_at` instant); comments with `id <= 0` may share an `id` even with different bodies.
  Cases: edgenm_rev_*, edgenm_c0_*, edgenm_cneg_*, edgenm_cpos_*, edgenm_big_*, edgenm_zero_then_big

- **S3.3** Exact semantic duplicate comments (`id`, `author`, `text`, `created_at`) on one issue are collapsed to the first; non-duplicate
  comments with `id <= 0` are all kept and each receives its own auto-incremented number in S5.6.
  Cases: edgenm_c0_*, edgenm_cneg_*

- **S4.3** A `defer_until` with a leap second (`:60`) cannot be parsed by SQLite's `datetime()`, so `ready` without
  `--include-deferred` treats it as never elapsed (`defer = too_large`). The shell computes `datetime('now')` via exact IEEE-754
  `f64` Julian-day rounding in `u128` for all timestamps from 1970 through 9999 (including before 2014 and after 2106).
  Cases: edgenm_dt_leap_defer_ready, edgenm_clk_*

- **S5.6** Comment numbers are allocated sequentially across kept (non-wisp) issues; when a comment needs a fresh number (`id <= 0`
  or `id` already taken) and the greatest number so far is `2^63 - 1`, import fails. Write commands that append one or more new
  comments (`comments add`, `update --transition-comment`, `close --transition-comment`, `reopen --reason`, `defer`/`undefer`
  with `--transition-comment`) likewise fail when the new comment number would exceed `2^63 - 1`.
  Cases: edgenm_big_*

- **S17.9** Cycle detection on `create` checks reachability within 499 existing hops (500 hops including the reversed `parent-child`
  edge to the new issue), matching `br`'s `DEPENDENCY_TRAVERSAL_MAX_DEPTH = 500`.
  Cases: edgenm_parent_ring_*

- **S18.3** Cycle detection on `dep add` and `update --parent` (and `create -f`) checks reachability within 500 hops, matching
  `br`'s `DEPENDENCY_TRAVERSAL_MAX_DEPTH = 500`.
  Cases: edgenm_parent_ring_*

- **S28.6** `changelog --since` accepts `%Y-%m-%d` calendar dates with 1-to-4-digit or signed years and 1-or-2-digit month and day,
  as well as strict RFC 3339 timestamps (including leap second `:60`).
  Cases: edgenm_dt_chg_*

- **S29.8** `defer --until` accepts `%Y-%m-%d` calendar dates with 1-to-4-digit or signed years and 1-or-2-digit month and day
  (subject to DISC-068 when not in UTC), and strict RFC 3339 timestamps (including leap second `:60`, refusing short offsets).
  Cases: edgenm_dt_defer_cli_*

- **S31.1** `update`/`create` `--due` and `--defer` accept `%Y-%m-%d` calendar dates with 1-to-4-digit or signed years and
  1-or-2-digit month and day (subject to DISC-068 when not in UTC), and strict RFC 3339 timestamps (including leap second `:60`,
  refusing short offsets).
  Cases: edgenm_dt_due_cli_*

- **S31.6** `--agent-context` canonical JSON normalizes all valid JSON numbers: integers fitting in `u64` or negative `i64`
  (excluding `-0`) stay exact integers; `-0`, fractions, exponents, and integers beyond `i64`/`u64` convert to nearest IEEE-754
  `f64` (ties to even; values `>= (2^54 - 1) * 2^970` fail) and format with shortest round-trip decimal (`-5 <= exp <= 15` fixed
  point with `.0` for whole floats, otherwise scientific with `e+`/`e-`), matching `serde_json` (`zmij`).
  Cases: edgenm_ctx_*

- **S46.1** Exact `f64` finiteness and decimal-to-`f64`-to-shortest-decimal formatting live in `EdgeNum` (`beads_rattle/specs/EdgeNum.antt`,
  `beads_rattle/src/edge_num.rt`), shared by dependency `metadata` validation (S2.12) and `--agent-context` normalization (S31.6).
  Cases: edgenm_meta_*, edgenm_ctx_*

- **S46.2** The shell YAML-to-JSON reader for `--agent-context @file.yaml`/`.yml` supports anchors (`&name`), aliases (`*name`),
  floats and exponents, `0x` hex and `0o` octal integers, `.inf`/`.nan` (as `null`), literal (`|`) and folded (`>`) block scalars,
  compact sequence-of-mappings (`- k: v`), literal `<<` keys, and trailing `...` document end markers. Remaining uncommon YAML 1.2
  forms (such as multiline plain scalars) stay refused under DISC-057.
  Cases: edgenm_ctx_yaml_*
