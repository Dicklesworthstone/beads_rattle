## S118. Rows that a write keeps, and what it tells of them (slice 98-kept-rows)

A write reads the rows of the database and the lines of `issues.jsonl`, and the two may say different things of one issue. These clauses say which of them stands in the
database and in the file afterwards, and which events the write adds. Half of it shows only in the next command, so `legacy/db_after_check.py` has to run on these cases
beside the goldens.

- **S118.1** An import reads the words `done`, `complete`, `completed`, `finished` and `resolved`, in any case, as the status `closed` (S2.6). `update --status` and `create --status`
  don't: they store the word in small letters, and the issue isn't closed by it, gets no `closed_at`, and still blocks what waits for it. The file's line has the word as well. A
  later write on such an issue starts from the word, also where the import of a changed line of another issue comes first, and `sync --import-only --force`, which takes the line,
  makes it `closed`.
  Cases: keptrow_word_*, keptrow_worded_*

- **S118.2** An import skips a line with `"ephemeral": true`, whatever else it says. The ordinary row of that issue, if there is one, stays as it was, links and labels too, and
  answers come from it. The line stays in the file until a command changes the issue or `sync --flush-only --force` exports all: then the row's line comes in its place. A plain
  `sync --flush-only` ends with 7 while the line was changed after the last export. An ephemeral issue that the command makes itself goes to the database alone.
  Cases: keptrow_passing_*

- **S118.3** A link that the file has twice is one row, and so is a label. The import behind a command adds and takes links and labels without an event. `dep add` and `dep remove` tell one
  event each, `dependency_added` or `dependency_removed`, of the link that they are asked for, also where the import has just added or taken others. `update --set-labels` tells one
  event `updated` with the labels that went and those that came, each once, also where the file had one twice.
  Cases: keptrow_twice_*

- **S118.4** A line whose `updated_at` lies before its `created_at` is read as if it was last changed when it was made. Beside a row that is as new or newer, the row wins, and the next export
  of a command that changes any issue writes the row's line in its place. Without a row, the new row gets the creation for its last change, answers show that, and the line itself stays
  as it is until the issue changes. `sync --import-only`, with `--force` too, and a write with `--no-auto-flush` leave the file alone.
  Cases: keptrow_early_*

- **S118.5** `source_repo_path` of a row stays where it has one, an empty text too. A row without one takes the line's, and a new row always does. This holds for each import,
  `sync --import-only --force` and `--rebuild` included. The line keeps its path until the issue changes or all is exported by force: the line that comes then has none.
  A line that is left alone gives its path too, and so do all others beside it, also where `br` would refuse its links (S118.12).
  Cases: keptrow_path_*, keptrow_no_path_*, keptrow_bond_elsewhere_path_*, keptrow_bond_metadata_path_*

- **S118.6** The whole file is read before any rule on a status has a word: beside a line that can't be read, `update --status` ends with that line's error and 7, with `--no-db` and with
  the database, and not with the refusal of a policy, of a missing issue or of a missing comment.
  Cases: keptrow_day_*

- **S118.7** A row's `content_hash` is stored anew only by a write that says a field of the issue, and by an import that takes its line. Labels, links and comments leave it as it stands, none at
  all included. An export notes in `export_hashes` the row's own hash, or that of its content where it has none; an import notes that of the line. One answer shows it: without `beads.base.jsonl`,
  `sync --merge` goes on only where both sides are the same, and `br` compares the hash too, which a line doesn't have. So it goes on only where no row has a hash, as an earlier merge from the
  file leaves them, and each line says all that the row says. Else it ends with 6 and "beads.base.jsonl is missing and the database differs from JSONL". The import at a command's start stores the hash of the
  lines it takes, too, whatever the command then does.
  Cases: keptrow_unhashed_*, keptrow_unhashed_one_*

- **S118.8** `sync --import-only --rebuild`, also with `--force`, takes over from the old database the deleted issues and those that wait for their export. If `br` can't read a date of one of these (S117.5), or of its links or
  comments, the command ends with 6 and "Automatic database recovery refused because unflushed-state preservation could not be established:", with a line for each such issue behind it, the
  deleted ones by their ids, then the others in the order in which they came to wait, and the database stays. `--force` alone, and both with `--rename-prefix`, take over only the deleted
  ones, and what can't be read of these is left behind without a word: the issue, or its links, or its comments. A date of an issue that isn't taken over ends none of them.
  Cases: keptrow_odd_*_rebuild, keptrow_odd_*_rebuild_later, keptrow_odd_*_rebuild_force*, keptrow_odd_*_rebuild_rename*, keptrow_odd_*_import_force*, keptrow_odd_*_force_rename*

- **S118.9** While an issue waits for its export, only `sync --import-only` imports a changed file. Every other command answers from the database as it is, and a date that it doesn't read ends nothing
  there either (S117.5).
  Cases: keptrow_odd_gone_*, keptrow_odd_waiting_*

- **S118.10** `br` always writes a text into the columns `owner`, `created_by`, `close_reason`, `closed_by_session`, `source_system`, `deleted_by`, `delete_reason`, `original_type` and `sender`, and a
  number into `original_size`. Where another program has left nothing there (NULL), a text shows as an empty one does, not at all, and the file gets 0 for the size. A write leaves it so in the rows
  and the columns that it doesn't change, and an import that takes the line writes them all. Three commands tell a missing size from 0: `list --json` and `show --json` leave `original_size` out, for
  `sync --reconcile` such a row isn't the same as its line, so that it marks the database for the next export, and `sync --merge` without `beads.base.jsonl` ends as in S118.7.
  Cases: keptrow_blank_*

- **S118.11** An import looks at the comments of all lines before it stores one: a comment of another issue, and a number that a line has twice, end it there. Everything else about links and comments it
  looks at only as it stores a line, first the links, then the comments. By then each link and comment that has the id of its line has the id of the issue that the line means, which may be another one
  (by its reference or its content). `sync --reconcile` looks at both only then, and with `--dry-run` at none. These end the command with 4 and "Validation failed: …", a link of an issue to itself with
  5: a link or a comment of another issue, `metadata` that isn't JSON, a parent in another project (`parent-child` to `external:…`), a comment without a text or without an author. An empty `metadata`
  is none.
  Cases: keptrow_said_*, keptrow_bond_*_newer_*, keptrow_bond_*_plan, keptrow_bond_no_metadata_*

- **S118.12** A line that is left alone, because the row is as new, may have any such link, and each command answers from the row. The line isn't the same as the row then, so that an import and a reconcile
  mark the database for the next export. An empty `metadata` where the row has `{}` is such a difference, too. The comments of such a line are put together with those of the row, and an import looks at them as they are stored. `sync --merge` without `beads.base.jsonl`
  comes to neither (S118.7).
  Cases: keptrow_bond_*_import, keptrow_bond_*_list, keptrow_bond_*_reconcile, keptrow_bond_*_merge

- **S118.13** With `--no-db`, and where the database is missing and has to be made from the file, each line is stored. So one bad link or comment ends every command that opens the database, before the
  command looks at its own words, with the text of S118.11. `show --no-db` reads the file itself, and answers. A command that only reads leaves no lock of `issues.jsonl` then, and a write does.
  Cases: keptrow_bond_*_nodb_*, keptrow_bond_*_made_*

- **S118.14** `doctor migrate-schema heal` reads the schema of the old database before it moves anything. Where a line of it can't be read, it ends with 2 and "Database error: database disk image is malformed: " with the
  reason: "could not parse CREATE INDEX SQL for `NAME`", or for an index whose table is gone "index `NAME` refers to missing ordinary table `TABLE`". Then nothing is moved, no copy is kept, and the file's lock isn't taken.
  A comment in the text of a table is no hindrance: the database is made anew, and the old one kept (S119.6).
  Cases: keptrow_heal_*

- **S118.15** A command that begins with an import of a changed file, and `sync --import-only`, end with 7 and the words of S117.5 at the first of these dates that `br` can't read, whatever the command itself would read:
  - the last change of any issue. A creation that can't be read is taken for none here, and then no line of that id is taken for another issue ("ID collision");
  - of the issues that a line replaces, the comments;
  - of those that a line leaves alone, the comments, where the line has some; and then the whole issue with its links and comments, before the next line is stored, or at the end;
  - the row of each issue to which a link of a stored line leads, if no line is stored for it, but not that issue's links and comments.
  The other dates of an issue that a line replaces aren't read, and are right afterwards. An issue without a line is read only for such a link, or by the command itself. `--rename-prefix` gives the lines their
  new ids first. So most of them replace nothing and leave nothing alone, and of an older issue only its last change is read, or its row for a link.
  `sync --flush-only` takes nothing in: beside a changed file with nothing to export it ends with 7, "Refusing a no-op flush because the JSONL changed since its last certified sync", or, if the
  file has an issue that the database lacks, "Refusing to export stale database that would lose issues". `sync --reconcile` doesn't read the row to which a link leads.
  Cases: keptrow_taken_*

- **S118.16** Once an import is stored, `br` looks for rows of an issue that isn't there, in this order: `dependencies.issue_id`, `labels.issue_id`, `comments.issue_id`, `events.issue_id`, `dirty_issues.issue_id`,
  `export_hashes.issue_id`, `blocked_issues_cache.issue_id`, `child_counters.parent_id`, `close_metadata.issue_id`, `gate_result_history.issue_id`, `gate_results.issue_id`. At the first one it ends with 4 and
  "Validation failed: jsonl import: orphaned rows in TABLE.COLUMN" (JSON: `VALIDATION_FAILED`). The import stays stored all the same, and the command itself does nothing. So the next command works.
  - An import of a changed file, at a command's start or by `sync --import-only`, also with `--rename-prefix`, takes away such rows of the first eight tables before it looks. So only the last three stop it. Where the
    file is as it was, nothing is imported, and nothing looked at.
  - `sync --reconcile` takes none away and looks at all eleven, with a file that is as it was, too. Where it stores a line it makes `blocked_issues_cache` and `child_counters` anew first.
  - `sync --import-only --force` and `--rebuild`, `--merge`, `--flush-only` and `--status`, `config set`, and a command with `--no-auto-import` or `--no-db` don't look.
  Cases: keptrow_lost_*

- **S118.17** A row of `dirty_issues` whose issue isn't there is taken away by the export of a write that gives the file only what changed. An export of all issues doesn't: `br` writes the file, and for `sync --flush-only`
  `beads.base.jsonl`, and then finds that the row is left. The database keeps its marks and what it knew of the old file.
  - `sync --flush-only`, also with `--force` or `--manifest`, ends with 6 and "flush JSONL export finalization committed, but database authority changed before it could be witnessed; reconcile committed state before
    retrying: Sync conflict: Full-export finalization left dirty rows after exact reconciliation".
  - A write that exports everything, as where there is no file or after `delete --hard`, ends with 0 and warns that its export failed, with the same reason.
  - A write that exports nothing leaves the row.
  Cases: keptrow_marked_*

- **S118.18** `sync --merge` ends with 7 and the words of S117.5 at a date that `br` can't read, and has the locks of both files by then. `sync --flush-only` beside a changed file ends so, too, if something waits for the
  export: `br` makes the whole export to compare it with the file, before it refuses the file (S118.17). There it doesn't read the row of an issue that passes and waits. If nothing waits, it refuses the file as in S118.15.
  Cases: keptrow_undated_*

- **S118.19** What becomes of a link that an import, `sync --reconcile` or `dep add` stores depends on where it leads:
  - to an issue that the database has and no export writes, an ephemeral one or one with `-wisp-` in its id: it stays, in the file too when the issue is written again, and the issue waits for it as for any other;
  - to an issue that isn't there: the database doesn't take it, and answers don't show it. The line keeps it until the issue is written again. `dep add` and `dep remove` end with 3, "Issue not found";
  - to another project (`external:…`): it stays;
  - to `External:…` with a capital: every import ends with 6, "Import semantic verification failed: issue ID does not match its normalized JSONL payload (differing fields: dependencies); rolling back the import", and so does
    every command that begins with one. Nothing is stored. `sync --reconcile` ends with 0 and stores the link, and `dep add` ends with 3.

  The port refuses two of these, and the cases fail (bdr-ps9.1.24): `dep add` and `dep remove` of an id with `-wisp-`, and the reconcile of `External:`, whose link its own commands couldn't read afterwards.
  Cases: keptrow_toward_*

- **S118.20** The references of the issues that one waits for are sorted as texts of the form `ID:STATUS`, and not by the ids: `a-1-b`, `a-1.10`, `a-1.1`, `a-1.2`, `a-1`. `blocked` shows them in this order, and so does the refusal of
  `update --status in_progress` and `--claim` ("cannot claim blocked issue: …"). `close` sorts the ids themselves: `a-1`, `a-1-b`, `a-1.1`, `a-1.10`, `a-1.2`. An issue of another project is shown by its whole reference,
  `external:p:x`. It holds up `blocked` and `ready`, but neither `close` nor `update --status in_progress`.
  Cases: keptrow_outside_*, keptrow_many_*

- **S118.21** `label add` and `label remove` with several issues are a change of its own for each label and issue. Where one is refused, a deleted issue say, what came before it stays in the database, without an export, and the command ends with 4.
  With `--no-db` nothing of it is kept. A command that is refused only after `br` has opened its storage has made a missing database, as `query delete` of a query that isn't there. `update --title` is a change and has its
  event also where the title is the same.
  Cases: keptrow_partly_*, keptrow_unmade_*, keptrow_same_title*

- **S118.22** Who waits for whom stands in a table of its own, `blocked_issues_cache`, and commands believe it where it says something else than the links, as after somebody's own SQL:
  - `ready`, `scheduler` and `stats` take an issue with a row for one that waits, and any other for one that doesn't;
  - `blocked` shows the issues with a row, and for whom they wait by their rows, in the rows' own order. If the list of one can't be read, it works all of it out from the links;
  - `coordination status` counts the rows as `blocked`, those of closed issues too;
  - `close` and `update --status in_progress` are refused by the row, and name the issues that it names. Without one they go through, also where a link leads to an open issue.

  If `metadata` has `blocked_cache_state` = `stale`, no command asks the table. The port gets there by giving its core links that say what the table does, and refuses where no link can: where an issue that has or lacks a row has or lacks it
  by its parent or its children; for `blocked` where a list is empty, names one issue twice, isn't in the order that `br` gives it, or names an issue that is gone by another word than `unknown`; and for `coordination status` where
  a row belongs to an issue that isn't there, or to a claim without a link that could hold it up. None of the 11 commands of `br` that were tried leaves such a table, and in 194 real trackers each issue that isn't closed had the
  row that its links say.
  Cases: keptrow_waits_*, keptrow_odd_shown_template_own_ready, keptrow_odd_shown_template_own_ready_deferred, keptrow_odd_shown_template_own_blocked, keptrow_odd_shown_template_scheduler, keptrow_odd_shown_template_claims

- **S118.23** An import takes a line that says the same as an issue of the database, under another id, for that issue, and then the links that name the one name the other. `br` leaves doubled links of a line out before that (S12.8.1), and not
  again afterwards. So where a line that it stores names both issues by links of one type, every import, and every command that begins with one, ends with 6, "Import semantic verification failed: issue ID does not match its normalized JSONL
  payload (differing fields: dependencies); rolling back the import", and nothing is stored. Links of two types stay two. A line that is no newer than its issue isn't looked at, and of several lines for one issue only the last one counts.
  A link that leads to its own issue by then ends the import with 5, "Issue cannot depend on itself: ID". `sync --reconcile` and `sync --import-only --force` do none of this to doubled links, and end with 0.
  Cases: keptrow_joined_*
