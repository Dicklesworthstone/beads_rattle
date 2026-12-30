## S115. Trackers in odd states (slice 95-odd-states)

What somebody else, or a crash, leaves in the folder: a database of 0 bytes, one without a part of its schema, a `.beads` with other permissions,
keys that `br` doesn't know in `policy.yaml`, lines of every form in `routes.jsonl`, other trackers with broken files, and an issues' file somewhere
else. In all of them the port answers with `br`'s output, status, words and files.

- **S115.1** A database of 0 bytes has no schema, so the look for a pending merge at the start of a read fails: `br` warns of it
  (`sync_merge_pending_unknown`) and reads without taking the issues' file in. The answer is that of an empty tracker. `show` alone sees that the file
  has the issue and ends with 6; any other command that names it ends with 3. A write takes the file in first and then does its work, and with
  `--no-auto-import` it ends with 3. `sync --flush-only` refuses to write no issues over a file that has some. A broken line in the file ends a write
  with 7, and no read. With `--no-db` only the file counts. `init` ends with 2, and `init --force` makes the database again.
  Cases: oddly_empty_*

- **S115.2** Beside a database without the table `comments`, `labels` or `capacity_occupancy`, without an index or without the column `pinned`, each command
  answers as beside a whole one whose missing part is empty, a write that needs the part included, and a changed issues' file is taken in as ever.
  Without the table `metadata` each read ends with 2 and each write with 6: `br` can't tell then whether a merge is pending.
  Cases: oddly_lacking_*

- **S115.3** If `.beads` takes no new files (mode 555), a command that opens the database first warns that it can't look for a pending merge, and then ends
  with 7, since it can't make the writers' lock. `config list` and `where` warn and answer, `history list` answers, and so does a read with `--no-db`. If
  the folder can't be listed (311), nothing changes. If it can't be entered (644), each command ends with 8, but for two: `sync --status` warns first and
  ends with 7, naming the database, and a read with `--no-db` ends with 7, naming the issues' file. `show --no-db` opens that file by itself, and ends
  with 8 too.
  Cases: oddly_mode_*

- **S115.4** A key of `policy.yaml` that `br` doesn't know, at the top or in a section that takes any key, gives one warning with the keys in the order of
  their names. It comes as the storage is opened, once for each command, also with `--quiet` and `--no-db`, and for an import and a saved query too. `config
  list`, `where`, `history list` and `show --no-db` open no storage, and don't warn. A key that isn't a text gives no warning. In `workflow.capacity` an
  unknown key ends the command with 7.
  Cases: oddly_policy_*

- **S115.5** A line of `routes.jsonl` is a prefix and a path: as an object, whose other keys count for nothing, or as a list of the two. Blank lines and those
  that begin with `#` are skipped. Anything else ends `show` with 7, also for an ID that leads nowhere else, with the line's number and the words of
  `serde_json`. The first line with the right prefix counts. A prefix with blanks around it or without its hyphen fits no ID.
  Cases: oddly_route_*

- **S115.6** `show --no-db` follows a line to another tracker, and from there one `redirect`: a file that says a folder. An empty one, one that names its own
  folder, a folder of that name and a link that leads nowhere count as none. A target that isn't there, or isn't a folder, ends the command with 7, and a
  file that can't be read with 8. The other tracker's settings and `metadata.json` count: a broken one ends the command with 8, an unusable prefix with 7.
  Its policy isn't read. A missing issues' file ends it with 8, a broken line with 7. All that holds for the whole command, also if another ID of it is here.
  Cases: oddly_far_*

- **S115.7** `jsonl_export` in `metadata.json` names the issues' file. An empty or blank name is `issues.jsonl`. A folder and a name that doesn't end with
  `.jsonl` end each command that would read it with 7; so does a way through `..`, in other words for one that leaves `.beads` than for one that comes
  back to it. A file elsewhere that isn't there counts as none for a read beside a database, and ends one with `--no-db` with 7. Only `where` names any
  of them without a complaint. A `sync` has words of its own for them (S111.2).
  Cases: oddly_export_*
