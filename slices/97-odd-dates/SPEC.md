## S117. Dates that stand in the database in another form (slice 97-odd-dates)

`br` writes each date as text, `2026-01-02T03:04:05+00:00`, with a fraction where there is one. Older trackers and other programs have left other forms. The dates meant
are `created_at`, `updated_at`, `closed_at`, `due_at`, `defer_until`, `compacted_at` and `deleted_at` of an issue, and `created_at` of a link and of a comment. Events have
a rule of their own (S117.6).

- **S117.1** A whole number counts from the beginning of 1970, forwards or backwards. Its size, without the sign, says in what: up to 10^10 seconds, up to 10^13 milliseconds, up to
  10^16 microseconds, else nanoseconds. A REAL is seconds with a fraction. A text may have any offset, which is worked in, or `Z`, a `t` or a space for the `T`, or
  be SQLite's `2026-01-02 03:04:05`, which has neither an offset nor a fraction. Answers and `issues.jsonl` show the moment as they show any other.
  Cases: olddate_seconds_*, olddate_millis_*, olddate_micros_*, olddate_nanos_*, olddate_real_*, olddate_offset_*, olddate_zulu_*, olddate_sqlite_*, olddate_early_*, sync_status_db_odd_dates_*, sync_flush_db_odd_dates_*, add_db_odd_dates_*

- **S117.2** NULL and an empty text are no date where an issue may lack one. Where there has to be one (`created_at`, `updated_at`, a link, a comment) they are the beginning
  of 1970.
  Cases: olddate_empty_*

- **S117.3** A write leaves each date as it stands that it doesn't change itself, in the rows that it changes too. What it does change it writes in the usual form.
  Cases: olddate_*_update, olddate_*_other, olddate_*_due, olddate_*_comment, olddate_*_label, olddate_*_close, olddate_*_reopen, olddate_*_create, olddate_*_link, olddate_*_unlink, olddate_*_delete, olddate_*_undefer

- **S117.4** The import of a newer file writes the dates of the issues that it takes anew, in the usual form, and leaves those of the others. With `--no-auto-import` all stay.
  Without `issues.jsonl` nothing is imported, and the answer is the database's.
  Cases: olddate_*_later_*, olddate_*_no_file

- **S117.5** Any other text, a day that no month has, and a BLOB can't be read. That ends a command that reads this date, with 7 and `Configuration error: unparseable datetime: TEXT`,
  or `Configuration error: unexpected BLOB storage class for datetime column`; for a comment, `Configuration error: invalid comment timestamp for ID: ` stands before that text.
  A command that doesn't read it answers as ever:
  - `show`, `comments list`, `dep list`, `label list`, `lint`, `audit log` and `graph` read the issues that they name. `dep tree` reads those that hang on it too: what it depends on, or with
    `--direction up` what depends on it, or with `both` whatever links lead to. `list` and `ready` read those that their conditions let through; a plain `list` as text and `ready` only when they
    were made and last changed. With `--all`, `list` and `search` leave out the deleted ones, unless `--status` asks for them.
  - `blocked` reads the issues that depend on another one, `epic status` and `epic close-eligible` the epics, `changelog` the closed ones, `lint`, `orphans`, `scheduler` and `graph --all` the open ones,
    `lint --status all` all but the deleted ones.
  - Templates aren't among those that `list`, `search`, `ready`, `scheduler`, `orphans`, `coordination status`, `changelog`, `epic status`, `graph --all`, and `lint` without an id read. `ready` and `scheduler` read none
    that is pinned, ephemeral, put off to a later day (S117.8), or waits for another by the table that `br` keeps for that.
  - `stats` and `count --by` read when issues were made, closed and put off, the deleted ones' and the templates' too. `count --by label` reads none, but with `--include-closed` whole issues as long as
    there are 64 at most that it counts. A plain `count`, `dep cycles`, `label list-all`, `audit summary`, `graph` and `label list` without an id, and `sync --status` read none.
  - Of a comment only `show`, `comments list` and `coordination status` read the date, the last for an issue in progress or open with an assignee. Of a link only
    `graph --all` and `dep remove` do.
  - A write reads the issues that it names, `label rename` none. If the export behind it meets such a date, the write stays in the database and waits for the next export, the file stays
    as it was, and the command ends with 0 and a warning, `Warning: Mutation succeeded, but automatic JSONL export failed.` with the error behind it. A last change that
    can't be read is none any more by then: the write has put its own time there.
  - `sync --flush-only` with something to export reads all, and ends with 7, and so does a write behind which all are to be exported, with its warning. For a link or a comment "Export error: Dependency export: " or
    "Export error: Comment export: " stands before the text then. Ephemeral issues aren't among them, but for the row of one that waits for its export.
  - `sync --import-only --force` reads none, and mends the dates of the issues that it takes. What `--rebuild` reads is in S118.8. `sync --reconcile` reads the last change of all issues, and then, whole, with its links
    and comments, each one whose line it leaves alone, because the row is as new or a tombstone. An issue that a newer line replaces isn't read, nor is one that the file doesn't have.
    With `--dry-run` it reads only the last changes. What is wrong with the file comes first.
  - A command that begins with an import of a changed file, and `sync --import-only`, meet the dates of S118.15 first.
  Cases: olddate_word_*, olddate_blob_*, olddate_no_day_*, olddate_link_word_*, olddate_comment_word_*, olddate_defer_word_*, keptrow_odd_*

- **S117.6** The date of an event has to be a text, one with an offset or SQLite's. Another text, an empty one too, ends `audit log` with 7 and `Configuration error: Invalid event timestamp: TEXT`,
  and a number, a BLOB or NULL with `events row missing created_at for ID`. Only the events of the issue that is asked about count, and `audit summary` reads no date.
  Cases: olddate_event_word_*, olddate_*_log, olddate_*_log_text, olddate_*_log_other, olddate_*_summary

- **S117.7** `stale` compares and sorts what stands in the database, not the moments: numbers come before texts, texts go by their bytes, and BLOBs come last. So a number is
  always stale, and an offset counts by its digits.
  Cases: olddate_*_stale, olddate_*_stale_text

- **S117.8** Whether an issue that is put off is ready again, SQLite decides (`datetime(defer_until) <= datetime('now')`), for `ready`, `scheduler` and the count in `coordination status`.
  It takes a day alone, `2026-01-02`, for a date, which `br` itself can't read, and any number, also one in a text, for a Julian day. So seconds since 1970 are no date
  to it, and such an issue isn't ready before `--include-deferred`. `list --deferred` goes by the status alone.
  Cases: olddate_*_ready, olddate_*_ready_text, olddate_*_ready_whose, olddate_*_scheduler, olddate_*_coordination, olddate_*_defer, olddate_defer_day_*, olddate_defer_days_*
