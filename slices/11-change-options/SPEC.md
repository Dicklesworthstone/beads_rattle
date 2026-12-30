
## S31. The remaining options of `update` and `create`

The options that S14 and S17 left out (`--type`, `--due`, `--defer`, `--estimate`, `--parent`, `--external-ref`, `--source-repo`,
`--source-repo-path` and `--agent-context` of `update`; `--due`, `--defer`, `--ephemeral`, `--agent-context`, `--dry-run` and
`--file` of `create`). Every option of `close` is in S16 already.

- **S31.1** Flexible timestamps for `--due` and `--defer`. White space around the word is trimmed. Four forms are read:
  (a) RFC 3339 (S2.6), where a trailing `:00` on an offset is also taken, and any non-zero offset second is refused;
  (b) a calendar date `YYYY-MM-DD`, also with one digit for the month or day, taken as `09:00:00` in local time;
  (c) a relative offset `[+-]N(m|h|d|w)` (lower-case unit) added to `now`, keeping `now`'s nanoseconds, and refused if it overflows
  or leaves years 0 to 9999;
  (d) keywords `today` (`17:00:00`), `yesterday` (`-1d 09:00:00`), `tomorrow` (`+1d 09:00:00`), `next-week` and `nextweek`
  (`+7d 09:00:00`), in any ASCII letter case, in local time with zero nanoseconds.
  DISC-068: forms (b) and (d) depend on local time, so the port answers them where `zone::is_utc()` is true and refuses them
  with status 7 otherwise; forms (a) and (c) need no zone and are always answered; a word that is no date fails in any zone.
  In `update`, `""` clears `due_at` or `defer_until` (and still bumps `updated_at`), while blank non-empty text fails; clearing
  `defer_until` beside `--claim` still checks the pre-update `defer_until`. In `create`, `""` and blank text leave the field unset.
  Cases: altered_due_*, altered_defer_*, altered_create_due_*, altered_create_defer_*

- **S31.2** `update --type` (`-t`). Sets `issue_type` to the lower-cased value without trimming (empty and blank strings and
  spaces are allowed; control characters are escaped in text output as in S14.13). Length is at most 50 bytes, and bytes beyond
  ASCII are refused (DISC-005). Setting the existing type still bumps `updated_at` and rewrites the file, omitting the diff line.
  In text output, a changed type prints `  type: OLD → NEW` between `priority` and `assignee`.
  Cases: altered_upd_type_*

- **S31.3** `update --estimate`. Takes a signed 32-bit integer in clap (`--estimate -1` is wrong use, status 2; `--estimate=-1`
  reaches validation and fails with status 7; `+30` and `-0` are accepted). Valid values are `0` to `525960` inclusive. Setting
  the existing value still bumps `updated_at` and rewrites the file; no diff line is printed in text output.
  Cases: altered_upd_est_*

- **S31.4** `update --parent`. `""` clears every `parent-child` link on each target issue; non-empty text is trimmed and
  lower-cased to a whole existing non-tombstone, non-wisp issue id (DISC-012 for partial ids; whitespace-only fails). Self-parent
  and any blocking cycle (`Dep.is_reached` from child to parent over `blocks`, `conditional-blocks`, `waits-for`, and reversed
  `parent-child` links, checked before no-op detection) fail before any write. A non-blocking link such as `related` is allowed.
  When setting a parent, every existing `parent-child` link on the issue is replaced by one new link to the target (dated `now`,
  `created_by` the actor). If the issue already has exactly one `parent-child` link to that target, or is clearing when it has none,
  that issue is a no-op (its line and `updated_at` stay unchanged; if no issue changes, nothing is written to `issues.jsonl` or
  `.br_history`, while `last-touched` is still written and text output still prints `Updated ID: TITLE`). When `--parent` is the
  only update option, duplicate target ids and issues with `created_at` after `now` are accepted; combined with a field update,
  duplicate ids fail.
  Cases: altered_upd_parent_*

- **S31.5** `update --external-ref`, `--source-repo` and `--source-repo-path`.
  `--external-ref ""` clears `external_ref` (allowed on multiple ids). A non-empty value has no NUL, no white space and at most
  200 bytes, must not belong to any other issue (including tombstones), and is refused on multiple target ids (including the same
  id repeated).
  `--source-repo ""` sets `source_repo` to `"."`; any non-empty value without NUL is stored verbatim with no 200-byte limit.
  `--source-repo-path` (empty or non-empty, without NUL) bumps `updated_at` and rewrites `issues.jsonl` (which omits
  `source_repo_path`, S12.8). None of the three prints a diff line in text output.
  Cases: altered_upd_ext_*, altered_upd_repo_*, altered_upd_repopath_*

- **S31.6** `--agent-context` of `update` and `create`. Trimmed empty text clears `agent_context` in `update` (subject to the
  overwrite guard of S14.7, which compares old character count against the normalized new JSON) and leaves it unset in `create`.
  A value beginning with `@` reads the file relative to the caller's working directory: `.yaml` / `.yml` (case-insensitive) is
  parsed as YAML (an empty or comment-only YAML file yields `null`) and converted to canonical JSON; any other path is parsed as
  JSON. An inline value is parsed as JSON. Canonical JSON preserves object key order and keeps the first position with the last
  value for duplicate keys. In `create --json`, `agent_context` stands after `source_repo_path` and before `compaction_level`.
  DISC-057: floating-point numbers, exponents, `-0`, integers outside `i64`/`u64`, and YAML forms beyond the port's reader are
  refused.
  Cases: altered_upd_ctx_*, altered_create_ctx_*

- **S31.7** `create --ephemeral`. Marks the created issue with `"ephemeral":true` (printed right after `original_size` in
  `--json`, or after `compaction_level` under `--dry-run`). Validation, relation checks, cycle checks and `external_ref`
  uniqueness run as in S17. Without `--no-db`, `issues.jsonl` is untouched and no `.br_history` backup is written, while
  `last-touched` is written and all write locks are taken. With `--no-db`, existing non-wisp issues are re-exported in id order
  (omitting the new ephemeral issue), `.br_history` and `last-touched` are written, and an existing wisp in `issues.jsonl` fails
  after writing `.br_history`. DISC-019: `--no-auto-flush` is refused.
  Cases: altered_create_eph_*

- **S31.8** `create --dry-run`. Validates fields and resolves parent and dependencies without writing `issues.jsonl`,
  `.br_history` or `last-touched` (locks are taken; `--no-auto-flush` and `--no-db` beside a wisp are answered). Cycle detection
  and `external_ref` uniqueness are skipped, and `--status tombstone` (`deleted_at`, `deleted_by`, no `closed_at`) and
  `--slug wisp` are answered. `--json` prints the raw `Issue` (no `original_size`, labels trimmed and deduplicated in insertion
  order, dependencies parent-first then `--deps` in insertion order without deduplication and without `metadata` or `thread_id`).
  Text output prints `Dry run: would create issue ID`, `Title:`, `Type:` (lower-cased), `Priority: P<n>`, and optional `Labels:`,
  `Parent:` and `Dependencies:` lines (control characters escaped via `clean`). `--silent` prints `ID`; `-q` without `--json` or
  `--silent` prints nothing. DISC-021: terminal colors and TOON format are refused.
  Cases: altered_create_dry_*

- **S31.9** `create --file` (`-f`). Conflicts with a positional title, `--title` and `--external-ref` (status 7). The path must
  end with `.md` or `.markdown` (ASCII case-insensitive), contain no `..`, exist as a regular non-symlink file, be at most 10 MiB,
  and be valid UTF-8. An empty or whitespace-only file prints `[]` with `--json` and nothing otherwise, without writing
  `issues.jsonl`, `.br_history` or `last-touched`; non-whitespace content without an `## ` header fails.
  Each `## Title` starts an issue; the first non-empty line before any `### ` is an implicit description (overridden by
  `### Description`). Recognized `### ` sections (case-insensitive) are `ID`, `Parent`, `Priority`, `Type`, `Description`,
  `Design`, `Acceptance Criteria`/`Acceptance`, `Assignee`, `Labels`, `Dependencies`/`Deps`, and
  `Agent Context`/`Agent-Context`/`Agent_Context` (stored raw without JSON parsing); unknown sections are ignored.
  Issues are hashed with empty creator (`created_by` omitted), incrementing the issue count after each created issue; invalid
  individual issues and invalid labels are skipped (status 7 if zero issues are created; S116.4). Where an item says no priority or type,
  the settings' count (S116.3), and they say how long the ids are (S116.2). CLI `--assignee` and `--parent` act as
  fallbacks, `--owner`, `--estimate`, `--due`, `--defer`, `--status`, `--prerequisites`, `--ephemeral`, `--dry-run`, `--silent`
  apply, `--labels` and `--deps` append, and CLI `--type`, `--priority`, `--agent-context`, `--slug` are ignored.
  Backward intra-file parents yield hierarchical child ids (and fail per-issue under `--dry-run` because the parent is not
  persisted); forward or duplicate-key intra-file parents and all dependencies resolve in Phase 2 (skipped under `--dry-run`),
  matching stand-in id then title (ASCII case-insensitive; DISC-058 for non-ASCII case folding), then storage id (DISC-012 for
  partial ids) then exact storage title. Ambiguous intra-file references and self-dependencies are skipped; unresolved edges or
  cycles in Phase 2 fall back to per-edge non-cycling insertion, still write the created issues, `.br_history` and `last-touched`,
  and exit with status 7. Under `--dry-run`, `last-touched` is written to the last created id and text prints
  `Dry run: would create N issues from PATH:`; otherwise `✓ Created N issues from PATH:` followed by `  ID: TITLE` lines.
  On standard error, in this order (`create.rs` 975-1420), each text with its control characters escaped: in Phase 1, for each
  item in turn, why it isn't created (`✗ Failed to create issue: title cannot be empty`, `✗ Failed to resolve parent for TITLE:
  ERROR`, `✗ Failed to create TITLE: ERROR`, a backward intra-file parent under `--dry-run` giving `Issue not found: ID` before its
  priority is read), or `warning: skipping invalid label 'LABEL' for issue ID: REASON` for each label of it that is skipped (its
  own, then those of `--labels`); then, but under `--dry-run`, Phase 2: each deferred parent (`warning: ambiguous parent 'REF' for
  issue ID matches multiple imported issues: IDS`, `warning: unresolved parent 'REF' for issue ID`, `warning: skipping
  self-parent for issue ID`), then each dependency of each item (`ambiguous dependency`, `warning: unresolved dependency 'DEP' for
  issue ID: ERROR`, where ERROR is the lookup's, or `Validation failed: deps: dependency title 'T' matches multiple issues: IDS`
  for a title of several stored issues, `warning: skipping self-dependency for issue ID`). A type before a colon that isn't a
  dependency type makes the whole text the id (`foo:a-1`), never a warning of its own.
  DISC-007 (`external:` deps), DISC-019 (`--no-auto-flush`), DISC-021 (TTY/TOON), DISC-029 (`--status tombstone` without `--dry-run`).
  Cases: altered_create_file_*
