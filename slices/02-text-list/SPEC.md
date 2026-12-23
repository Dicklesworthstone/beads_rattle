
## S22. Text and CSV output of `list`, `ready`, `blocked` and `search`

Another printing of the answers of S4 and S6, from the same files and rules (S13.3).

- **S22.1** `list` without `--json` prints plain text: nothing when empty, else one line `{icon} {id} [● P{priority}] [{type}] - {title}`
  per issue, in the order of S6.3, limited by `--limit` (0 is unlimited). Status icons are `○` (`open`), `◐` (`in_progress`), `●` (`blocked`),
  `❄` (`deferred`, `draft`), `✓` (`closed`), `✗` (`tombstone`), `📌` (`pinned`), and `?` for any custom status. Control characters in type and
  title are escaped as in S14.13; in a pipe titles are never truncated (`--wrap`, `--stats`, and `--fields` change nothing in text mode). With
  `-q`, nothing is printed after checking the file and filters.
  Cases: aslist_list_empty, aslist_list_one, aslist_list_statuses, aslist_list_tombstone, aslist_list_no_db, aslist_list_format_text,
  aslist_list_filters, aslist_list_limit, aslist_list_limit_0, aslist_list_controls, aslist_list_wrap, aslist_list_stats,
  aslist_list_fields_text, aslist_list_quiet, aslist_list_bad_status, aslist_list_bad_status_quiet, aslist_list_bad_line
- **S22.2** `list --long` and `list --pretty` print the issue line followed by detail lines (`Status:`, `Priority: P{n}`, `Type:`, optional
  `Assignee:`, `Owner:`, `Due: YYYY-MM-DD`, `Deferred Until: YYYY-MM-DD`, and with `--long` also `Created: YYYY-MM-DD`, `Updated: YYYY-MM-DD`,
  all dates in UTC and `Updated` clamped to `Created` as in S2.6.4; labels are not shown in `list` text). `--long` indents each detail with two
  spaces; `--pretty` prefixes them with `├── ` and `└── ` on the last line, adding `Created` and `Updated` only when `--long` is also given.
  Issues are separated by a blank line, with none after the last and nothing when empty.
  Cases: aslist_list_long, aslist_list_long_one, aslist_list_long_empty, aslist_list_long_controls, aslist_list_long_no_db,
  aslist_list_pretty, aslist_list_pretty_one, aslist_list_pretty_long, aslist_list_pretty_empty, aslist_list_pretty_controls
- **S22.3** `list --tree` wins over `--pretty` and `--long`, and builds a forest after `--limit` by attaching each issue to its nearest listed
  dotted ancestor (`rfind('.')`). Roots keep the list order; each parent's children are stably sorted by `(prefix_before_last_dot,
  numeric_trailing_segment)` where a non-numeric suffix sorts as `2^64 - 1`. Children render with `├── `/`│   ` and `└── `/`    ` connectors.
  Cases: aslist_list_tree, aslist_list_tree_precedence, aslist_list_tree_limit, aslist_list_tree_empty, aslist_list_tree_chain, aslist_list_tree_all
- **S22.4** `list --format csv` always writes a header line followed by one row per issue. Without `--fields` or with `--fields ""`, the
  columns are `id,title,status,priority,issue_type,assignee,created_at,updated_at`; otherwise `--fields` is split on commas, each entry trimmed
  of Unicode white space, keeping those matching the 15 known fields (`id`, `title`, `description`, `status`, `priority`, `issue_type`,
  `assignee`, `owner`, `created_at`, `updated_at`, `closed_at`, `due_at`, `defer_until`, `notes`, `external_ref`) in order with duplicates
  preserved. Dates are UTC RFC 3339 with `+00:00` and 0, 3, 6 or 9 fractional digits; `closed_at` is emitted only for terminal statuses
  (defaulting to `updated_at` as written). Fields beginning with `=`, `+`, `-`, `@`, tab, CR or LF are quoted with a leading `'` and doubled
  quotes; other fields containing `,`, `"`, CR or LF are quoted with doubled quotes; control characters are not terminal-escaped. CSV works on
  a terminal too; `-q` suppresses output.
  Cases: aslist_list_csv, aslist_list_csv_empty, aslist_list_csv_no_db, aslist_list_csv_all_fields, aslist_list_csv_tombstone,
  aslist_list_csv_fields_empty, aslist_list_csv_fields_custom, aslist_list_csv_fields_only_bad, aslist_list_csv_fields_blank,
  aslist_list_csv_limit, aslist_list_csv_quiet, aslist_list_csv_tty, aslist_list_csv_bad_status, aslist_list_csv_quote_each
- **S22.5** `ready` without `--json` prints `✨ All work complete — no issues to work on` when no active issue (non-template, not `closed` or
  `tombstone`) exists, or `✨ No ready issues — remaining work is not currently actionable` when active issues exist but none are ready.
  Otherwise it prints `📋 Ready work (N issue[s] with no blockers):` (where `N` is the count after `--limit`, singular for 1), a blank line,
  and `{i}. [● P{priority}] [{type}] {id}: {title}` for `i = 1..N` with sanitized type and title and no pipe truncation. `--format csv` is
  wrong use (status 2).
  Cases: aslist_ready_empty, aslist_ready_only_closed, aslist_ready_only_tombstone, aslist_ready_only_template, aslist_ready_only_wisp,
  aslist_ready_only_deferred, aslist_ready_only_pinned, aslist_ready_only_inprog, aslist_ready_only_blocked, aslist_ready_one,
  aslist_ready_many, aslist_ready_sort_priority, aslist_ready_sort_oldest, aslist_ready_deferred_too, aslist_ready_limit_1,
  aslist_ready_wrap, aslist_ready_format_text, aslist_ready_format_csv, aslist_ready_stats, aslist_ready_quiet, aslist_ready_bad_line,
  aslist_ready_clock_before, aslist_ready_clock_from
- **S22.6** `blocked` without `--json` prints `✨ No blocked issues` when none exist; otherwise a leading blank line, `🚫 Blocked issues (T):`
  (where `T` is the total before `--limit`, default 50), a blank line, and for each shown issue `[● P{priority}] {id}: {title}` followed by
  either `  Blocked by {count} open dependencies: [{id1}, ...]` (always plural) or, with `--detailed`, `  Blocked by:` and one line
  `    • {blocker_id}: {blocker_title} [P{priority}] [{status}]` per blocker entry. Without `--wrap`, titles are sanitized without truncation.
  With `--wrap` in a pipe (width 80), the sanitized issue title is cut to `80 - (10 + len(id))` columns and each detailed blocker title to `50`
  columns: empty if budget is 0, first `budget` chars if `budget <= 3`, or first `budget - 3` chars plus `...` when longer. DISC-038 refuses
  displayed non-ASCII titles whose sanitized length exceeds a positive budget. `--format csv` is wrong use (status 2).
  Cases: aslist_blocked_empty, aslist_blocked_one, aslist_blocked_many, aslist_blocked_dup, aslist_blocked_limit_1, aslist_blocked_limit_51,
  aslist_blocked_limit_0, aslist_blocked_detailed, aslist_blocked_detailed_dup, aslist_blocked_wrap, aslist_blocked_wrap_bounds,
  aslist_blocked_detailed_wrap, aslist_blocked_wrap_nodet_wide_blk, aslist_blocked_wrap_wide, aslist_blocked_detailed_wrap_wide,
  aslist_blocked_wrap_wide_past_limit, aslist_blocked_format_text, aslist_blocked_format_csv, aslist_blocked_stats, aslist_blocked_quiet,
  aslist_blocked_bad_line
- **S22.7** `search` without `--json` prints `Showing {N} issue(s) matching '{query}'` if `has_more`, else `Found {N} issue(s) matching
  '{query}'` (trimmed and control-escaped query), followed by the same single-line issue rows as `list` (`--long`, `--pretty`, `--tree`,
  `--wrap`, `--stats`, and `--fields` are ignored in text mode), then on standard output `note: {H} closed match(es) hidden; rerun with --all
  to include them` when `H > 0`, and `note: showing {N} search result(s) from offset 0; more matches exist. Use --limit 0 for all results
  (current limit: {limit})` when `has_more`. `search --format csv` prints CSV as in S22.4 without the hidden-closed note. Empty queries,
  `--limit >= 2^63 - 1`, and non-ASCII queries (DISC-016) are refused as in S1.8.
  Cases: aslist_search_found, aslist_search_all, aslist_search_none, aslist_search_none_hidden, aslist_search_limit,
  aslist_search_limit_exact, aslist_search_limit_51, aslist_search_limit_0, aslist_search_long, aslist_search_pretty, aslist_search_tree,
  aslist_search_wrap, aslist_search_stats, aslist_search_fields_text, aslist_search_query_white_ctrl, aslist_search_no_db,
  aslist_search_format_text, aslist_search_csv, aslist_search_csv_fields, aslist_search_csv_empty, aslist_search_csv_no_db,
  aslist_search_quiet, aslist_search_csv_quiet, aslist_search_empty, aslist_search_empty_csv, aslist_search_empty_quiet,
  aslist_search_limit_max, aslist_search_limit_max_csv, aslist_search_wide, aslist_search_bad_line
- **S22.8** Output format precedence follows `br`: `--json` or `--robot` yields JSON; otherwise without `-q`, `BR_OUTPUT_FORMAT` (falling back
  to `TOON_DEFAULT_FORMAT`) set to `json` yields JSON even over `--format text` or `--format csv`; otherwise explicit `--format` wins (even
  over `BR_OUTPUT_FORMAT=toon`); otherwise env `toon` (without `-q`) yields TOON, `-q` yields quiet text, and env `csv` yields CSV for `list`
  and `search` and text for `ready` and `blocked` (and `plain` yields text). DISC-024 refuses `--format toon` and `--fields` with JSON.
  DISC-037 refuses text output on a terminal and env-selected TOON.
  Cases: aslist_env_*, aslist_tty_*, aslist_list_format_toon, aslist_blocked_format_toon, aslist_search_format_toon, aslist_search_fields_json
