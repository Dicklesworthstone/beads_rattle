# S52: Rich Terminal Output (`rich_rust 0.2.3` Panels, Tables, Trees, Progress, and ANSI Styling)

This slice specifies what `br` 0.7.6 prints when standard output is a terminal and rich output is not suppressed, replacing the terminal-color refusals of DISC-021, DISC-034, DISC-035, DISC-037, DISC-041, DISC-044, DISC-045, DISC-048, DISC-049, DISC-051, DISC-054, and DISC-114 for the 73 cases listed in `answered.txt`.

## S52.1 Rich Mode and Color System Resolution
- `OutputMode::Rich` applies on a terminal when none of `--json`, `--robot`, `-q`/`--quiet`, `--no-color`, structured env (`BR_OUTPUT_FORMAT` / `TOON_DEFAULT_FORMAT` = `json`/`toon`), non-empty `NO_COLOR`, or case-insensitive `TERM=dumb` is set.
- Commands that check `config::should_use_color` (`show`, `list`, `ready`, `blocked`, `search`, `stats`, `query run`, `dep list`, `epic status`) also honor `display.color` from configuration, off a terminal too (S116.1 says which of them how) (and check `TERM != "dumb"` case-sensitively for inline `crossterm` coloring, so `@TERM=DUMB` on a TTY renders plain-layout text with inline 256-color `crossterm` SGR escapes `\x1b[38;5;Nm`).
- `rich_rust`'s color system emits 16-color SGR codes (`\x1b[{attrs};{fg}m...\x1b[0m`) when `NO_COLOR` is unset/empty and lowercased `TERM` is neither `"dumb"` nor `"unknown"`; under `@TERM=unknown` on a TTY, `OutputMode::Rich` draws full panels/tables/trees with no SGR escape sequences.
- Every `Panels` rendering primitive takes explicit `color_on: bool` and `width: usize` (defaulting to terminal columns / 80 on an 80x24 PTY).

## S52.2 Theme Styles and Stateless SGR Segment Emission
- A `Style` carries an attribute bitmask (`1`=bold, `2`=dim, `4`=italic, `8`=underline) and a standard ANSI foreground code (`0`=none, `30..37`, `90..97`). Combining styles ORs attributes and lets a non-zero RHS foreground win.
- Every styled segment emits `\x1b[`, `;`-separated active codes in order `1, 2, 3, 4, fg`, `m`, segment bytes, `\x1b[0m` when `color_on` is true and the style is non-empty; otherwise it emits raw segment bytes.
- Status, priority, issue-type, label-hash (`sum(bytes) mod 256 mod 10` over the 10-color palette), and event-type styles match `br-src/src/output/theme.rs`, `label.rs`, and `audit.rs`.
- Cell widths use Unicode 17.0 per-character display widths (`EdgeText.single_char_width`) for `rich_rust::cells::cell_len`, and `EdgeText.str_width` / `EdgeText.truncate_title` where `br` calls `UnicodeWidthStr::width` / `truncate_title`.

## S52.3 Shared `rich_rust` Primitives: `Panel`, `Table`, `Tree`, and Semantic Lines
- **Panel (`Panel::from_rich_text`)**: rounded box (`╭─╮│╰╯`), optional centered title split across 7 border segments (`╭─`, left dashes, `" "`, title, `" "`, right dashes, `─╮`) styled with `border_style`, body lines clipped/space-padded to `inner = width - 4` cells with 1-cell unstyled horizontal padding on each side, and a trailing blank inner line whenever content ends in `\n`.
- **Table (`Table::render`)**: rounded box with `panel_border`/`table_border`, centered title styled with `italic` combined over title spans, `calculate_widths` / `collapse_widths` / `expand_widths_by_weights`, `Text::wrap` per cell, per-cell styled 1-space padding on both sides, `JustifyMethod::Left` (and `Center` for `P`).
- **Tree (`Tree::render`)**: `TreeGuides::Rounded` (`"│   "`, `"    "`, `"├── "`, `"╰── "`) styled with `guide_style` (`dim`), followed by each node's styled label.
- **Semantic lines**: `ctx.success` (`✓` bold green + space + sanitized msg + `\n`), `ctx.info` (`ℹ` blue + space + sanitized msg + `\n`), `ctx.warning` (`⚠` bold yellow + space + bold yellow sanitized msg + `\n`).

## S52.4 Issue Panel (`show`) and Inline-Colored Fallback
- Rich `show` renders each issue in an `IssuePanel` (bordered with `panel_border`, titled with bold sanitized ID, wrapped to `width - 4` unless `--no-wrap`), separated by a blank line when showing multiple issues.
- Under `@TERM=DUMB` on a TTY, `show` uses plain layout with `crossterm` 256-color status icon and priority label (`astext_show_tty_term_dumb_upper`).

## S52.5 Issue Tables and Lists (`list`, `ready`, `blocked`, `search`, `query run`)
- Rich `list` (and `query run`) renders `IssueTable` (`ID`, `P`, `Status`, `Type`, `Title`; plus `Assignee`, `Created`, `Updated` with `--long`), titled `Issues (N)`; `--pretty` and `--tree` use styled inline lines; `--no-color` uses plain text (`aslist_tty_list_nocolor`).
- Rich `ready` renders `IssueTable` (`ID`, `P`, `Status`, `Type`, `Title`) titled `Ready work (N issue[s] with no blockers)` (or empty table when 0).
- Rich `blocked` renders `🚫 Blocked issues (N)` followed by `[P#] id: title [K blockers]` and `  Blocked by: [...]` (or verbose bullet list with `--detailed`), or `✨ No blocked issues` when empty.
- Rich `search` renders `IssueTable` (`ID`, `P`, `Status`, `Type`, `Title`, `Assignee`, plus `Context` when description/ID snippets match) with case-insensitive query highlighting (`bold magenta`), plus hidden-closed and truncation notes.

## S52.6 Comments, Cycles, and Write Confirmations (`comments`, `dep`, `create`, `close`, `reopen`, `sync`)
- `comments` renders a `Comments: <id> (N)` panel with relative timestamps (`format_relative_time`), or un-newlined `💭 No comments for <id>.`.
- `comments add` renders `✓ Added comment to <id>\n@<author> • just now\n<body>` (no trailing `\n`).
- `dep cycles` renders a red-bordered `Dependency Cycles` / `Blocking Dependency Cycles` panel (exit 5), or `✓ No [blocking] dependency cycles detected.\n` (exit 0).
- `create`, `create --ephemeral`, `create --dry-run`, `create -f`, `close`, `close --suggest-next`, multi-ID and partial `close` (including rich stdout `⚠` warnings on exit 3), `dep add`, `dep remove` (including not-found `⚠`), and `dep import` emit rich semantic `ctx.success`/`ctx.info`/`ctx.warning` lines (with `→` arrows and relationship lines for `dep add`). `update` prints plain confirmation text even on a terminal.
- `reopen` renders an `Issue Reopened` / `Reopen Results` panel.
- `sync --status` renders a `Sync Status` panel across missing-DB, existing-DB, and uncovered-DB paths (including `✗ Coverage drift` when `coverage_drift` is true).
- `sync --flush-only` (normal and `--force`) prints plain `Nothing to export (no dirty issues)\n` on no-op and renders a `Flush (Export)` panel (including `Dirty cleared N` whenever `cleared_dirty > 0`) on all four export paths.
- `sync --import-only` renders an `Import` panel (including `Prefix renames` up to 32 rows + truncation footer) on all non-shortcut import paths (`--no-db`, automatic recovery, `--rebuild`, `--force`, incremental DB import); `sync --merge` renders a `Merge` panel (with optional `Notes:` tree); `sync --reconcile` stays plain text on a terminal.

## S52.7 Settings and Metadata (`where`, `version`, `info`, `config`)
- `where` renders `<prefix> Location` (or `Beads Location`) panel; `version` renders `br version` panel; `info` renders `Project Information` panel; `info --thanks` / `--whats-new` renders muted text (no trailing `\n`).
- `config list` renders `Configuration` (3-column `Key`/`Value`/`Source` table) and `Computed Values` (2-column `Key`/`Value` table); `config get` renders `Config Value` table; `config set` and `config delete` render bordered `Config Set` and `Config Delete` panels.

## S52.8 Gates, Epics, Links, Graphs, Stats, Counts, Stale, Lint, Orphans, Changelog, Labels, Defer/Delete/Q, Capacity/Audit, and Saved Queries
- `gate list`, `gate report`, `capacity exemptions`, and `capacity exempt`/`renew`/`revoke` emit rich `ctx.success`/`ctx.info`/`ctx.warning` lines where applicable.
- `epic status` renders `Epic Status` panel with 20-cell progress bars (`█`/`░`); `epic close-eligible` renders `Epic Close` / `Epic Close (Dry Run)` panel.
- `dep list` renders bordered `Dependencies`/`Dependents`/`Dependency relations` panel (or `ℹ No ...`); `dep tree` renders rounded `Tree`; `graph` renders `Dependency Graph` panel (single, all, and empty compact states).
- `stats` renders `Project Health` panel with 24-cell status/breakdown bars, optional git `📅 Activity (last H hours)` section, and health warnings; `count` renders `Issue Count` / `Issue Counts by ...` panel; `stale` renders `⏳ Stale issues ...` header and staleness-colored rows (no trailing `\n`).
- `lint` renders bordered `Lint Results` panel grouped by issue type with dynamic `--acceptance-criteria` tip; `orphans` renders bordered `Orphans` panel when empty (non-empty git orphans refused on rich TTY under `DISC-049`); `changelog` renders `Changelog` panel with type icons.
- `label list`/`add`/`remove`/`rename` render palette-colored text (no trailing `\n`); `q` renders `Quick Create` panel; `defer`/`undefer` render `Issue Deferred`/`Defer Results`/`Issue Undeferred`/`Undefer Results` panels; `delete` (including `delete --hard <id>` without titles on purged rows, and `delete --hard` tombstone purge single-line semantic messages) renders `🗑 Delete Complete`/`📋 Dry Run Preview`/`⚠ Blocked by Dependents` panels or semantic messages.
- `audit log` renders `Audit Log: <id>` panel; `audit summary` renders `Audit Summary (last N days)` panel.
- `query list` renders `Saved Queries` panel; `query save` renders `Query Saved` panel; `query delete` renders `Query Deleted` panel; `query run` renders `IssueTable` matching `list`.
