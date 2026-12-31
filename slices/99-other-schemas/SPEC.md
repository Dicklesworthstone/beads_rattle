## S119. Beside a database of another schema (slice 99-other-schemas)

`br` 0.7.6 writes schema 19. An older database it makes anew from `issues.jsonl` at the start of a command, if it can prove that nothing is lost by that (S13.7). These clauses say
what each command does where it can't, and beside a database of a schema that it doesn't know yet. In none of them does the database change, but for S119.2 and S119.6.

- **S119.1** An older database without any issue, and no `issues.jsonl`: there is nothing to make it anew from. A command that opens the database ends with 7 and "cannot heal the schema-N
  database: there is no issues.jsonl to rebuild from and …": for the schemas 0 and 12 no reviewed migration exists, for 13 and 18 it did not complete, and the words say why. So does
  `doctor migrate-schema heal`, but its `--dry-run` answers. Not even `init --force` makes a new one: `init`, `agents --add` and `create --no-db` end with 2, "this command does
  not upgrade the tracker database". `list`, `ready`, `count`, `stats`, `search`, `epic status`, `comments list`, `show` and `query list` warn with the words of the refusal and read the file instead,
  as with `--no-db`: the first ones answer with nothing, `comments list` ends with 3, `query list` with 4, and `show` with 8, as the file isn't there. `sync --status`, and `list` with
  `--no-auto-import --no-auto-flush`, warn that read-only invocations never upgrade the database. `history list`, `agents --check` and `list --no-db` don't look at it.
  Cases: otherschema_emptied_12_*, otherschema_emptied_0_*, otherschema_emptied_13_*, otherschema_emptied_18_*

- **S119.2** The same database beside a file, an empty one too: each command that opens it makes it anew from the file first and says so, "br: tracker database was on schema N (this br uses 19);
  rebuilt it from the JSONL — backup at …", and then does its work. `init` and `agents --add` end with 2 as in S119.1, and `sync --status` warns and reads the file alone.
  Cases: otherschema_emptied_12_blank_*, otherschema_emptied_12_file_*, otherschema_emptied_18_file_*

- **S119.3** An older database without issues that has a link or a label of an issue, or no table `issues` at all, and no file: the refusal ends with 2 and names what a rebuild can't carry, "the
  database holds relation rows without an owning issue (1 dependencies row(s))", or "(1 labels row(s))", or "the database has no recognizable beads `issues` table". A row in `dirty_issues` or in
  `events` counts for nothing: then it is as in S119.1. `doctor migrate-schema heal` says for all of them what it says there.
  Cases: otherschema_emptied_links_*, otherschema_emptied_labels_*, otherschema_emptied_marks_*, otherschema_emptied_events_*, otherschema_emptied_tables_*

- **S119.4** An older database with an issue, and no file: the refusal ends with 2, "there is no issues.jsonl to compare the database's 1 issue(s) against". Its advice says what `doctor migrate-schema heal`
  would do: make it anew for the schemas 0 and 12, migrate it in place for 18. `list` warns with these words and answers with nothing. `heal` itself, and `init` and `agents --add`, as in S119.1.
  Cases: otherschema_version_0_*, otherschema_version_12_*, otherschema_version_18_*

- **S119.5** A database of schema 20, with issues or without, beside a file or not: each command that opens it, to read or to write, and `create --no-db`, ends with 2, "this command does not upgrade the tracker database … expected 19,
  found 20". `sync --merge` ends with 7, "Database schema version 20 is newer than this br binary supports (19); refusing to modify or downgrade it". `where`, `config list` and `config get` answer,
  and warn that a pending merge can't be ruled out. `history list`, `agents --check` and `list --no-db` answer as ever. `doctor migrate-schema heal` says that no heal is needed.
  Cases: otherschema_version_20_*, otherschema_emptied_20_*

- **S119.6** `sync --import-only --force` and `--rebuild` keep the database that they replace, with the files that belong to it, as `.beads/.br_recovery/NAME.STAMP.bak`, and so does `doctor migrate-schema heal`. STAMP is the
  moment, to the nanosecond. If there is a file of that name, the command ends with 6, "Refusing to replace recovery namespace target '…' while moving '…'", and the database is as before. The cases
  show that where the heal at the start of the same command has just made such a copy, as their clock stands still.
  Cases: otherschema_emptied_12_blank_import_force, otherschema_emptied_12_blank_rebuild, otherschema_emptied_12_file_import_force, otherschema_emptied_12_file_rebuild, otherschema_emptied_18_file_import_force, otherschema_emptied_18_file_rebuild

- **S119.7** A file of the database's name that isn't one. FAULT is "database file too small for header: N bytes (< 100)", or for a longer one "invalid database header: invalid database header magic".
  Beside `issues.jsonl` each command that opens the database, to read or to write, `sync --import-only --force` and `--rebuild` too, ends with 6, "Automatic database recovery refused because unflushed-state preservation
  could not be established: - the original database could not be opened (Database error: database disk image is malformed: FAULT) …". Without `issues.jsonl` there is nothing to recover from, and they end with 2,
  "Database error: database disk image is malformed: FAULT". A read warns first that a pending merge can't be ruled out. `where`, `config set`, `agents --add`, `history prune` and `doctor migrate-schema heal`
  answer. `init` ends with 2, "Already initialized", with `--force` with FAULT and 2, and so does `doctor --repair-indexes`. The file stays as it is.
  Cases: otherschema_text_*, otherschema_long_*

- **S119.8** A log (`beads.db-wal`) that is longer than its own header, without its index (`beads.db-shm`). `br` can't tell whether it holds rows that the database lacks, and so each command that takes the writers' locks or
  may import, `where`, `init` and `agents --add` too, ends with 6, "engine recovery refused before opening: WAL contains frames that may hold committed, uncheckpointed changes; …", whether the database is whole, empty or a text.
  The locks of the writers stay behind. `doctor migrate-schema heal` says that no heal is needed. A read with `--no-auto-import --no-auto-flush`, and `sync --status`, warn that a pending merge can't be ruled out and go on to open the database:
  - it is whole: "Database error: unable to open database file: 'PATH'", with 2. `doctor --repair` and `--repair-indexes` end with 4, "could not prove that no sync merge is pending (…)";
  - it is empty or a text: "Refusing writable database open because committed WAL frames exist without a stable readable main-database header", with 6. `doctor --repair-indexes` does nothing for an empty one, with 0, and ends
    with S119.7's FAULT and 2 for a text. `doctor --repair` makes the database anew from the file, says what it couldn't keep, and ends with 2; its answer names a folder of its own in each run, and so it has no case.
  `doctor` names all of this and ends with 1. For a text SQLite's own shell says "Error: in prepare, file is not a database (26)".
  Cases: otherschema_log_*
