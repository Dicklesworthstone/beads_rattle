# Changelog

beads_rattle has no releases. Each slice is one or more commands of `br` 0.7.6, taken from cases through goldens and a spec to
proved code. A slice is done when all gates pass on it (`docs/STATE.md`).

## Unreleased

### Writes beside programs that have the database open (2026-12-31)

Until now each write put a new file in the place of `beads.db`. Another program that had the old one open with plain SQLite, such as its shell or a script, went
on in a file without a name, and all that it wrote from then on was lost. The port now writes into the file itself, through the WAL and under SQLite's own locks
(`shell/src/inplace.rt`, S12.14), as `br` does. Only a database that is made anew is still a new file, also with `br`.

What the checks for it found on the way, each a fault that no case could show, since a case runs one program at a time:

- **A commit of another program that came between the port's reading and its lock** was lost, 1 in 100 while two programs wrote all the time. The frames are in the
  WAL before its index says so, and the port took equal bytes for no change.
- **A commit that the WAL has and its index doesn't tell of**, as after a power cut, was lost at the port's next write. The first one to open the index counts the
  frames in the WAL now, as SQLite does.
- **A write that was killed at the end of its checkpoint**, or while it made the index anew, left files beside which `br` refused the database.
- **A database that got shorter** while `br` had it open: `br`'s next merge failed with "snapshot conflict". No write makes it shorter now.
- **A forced import that was killed** before the new database was there left the old one with a second name, in the backup, and `br` refuses such a file. The backup is
  a copy now.

Three things that the new way of writing got wrong at first, or that came to light beside it:

- **A wait for a lock that nobody needed.** `sync --flush-only`, `--import-only` and a salvage with nothing to do asked for SQLite's write lock, waited 14 seconds beside
  another writer, and failed. They ask for it once they have something to write (S12.14). Where the lock is somebody else's, `br` and the port say "database is busy".
- **Waits on macOS took a third longer than `br`'s**, since the port counted its pauses. It goes by the clock now.
- **A `.beads` that takes no new file** (S72.6, 54 cases). A write works there, as `br`'s does, where it was refused before. Where a file can't be put in place, the
  port says `br`'s "I/O error: Permission denied (os error 13)" with its status, and no longer words of its own.

`legacy/db_beside_check.py` is new, and has plain SQLite beside the port. It and its like now refuse a place to work in that lies below somebody's tracker: `init` takes
the lock of the tracker above its folder, and many at once leave a folder for those who wait there. `legacy/db_crash_check.py` also kills a forced import.

### `br` behind a write of the port, while somebody reads (2027-01-01)

`mixed_check.py` ran for the first time since the port writes into the file itself: 32 processes, half `br`, 500 commands each. No write was lost, but after 38 minutes two things in the
database named the same page, and nobody could write any more. Two faults, both in `shell/src/`, and both need somebody who reads, so that what the port wrote stays in the log:

- **A page that two things name.** The port left a page out of the log when its bytes stayed what they were, also one that it had just taken from the list of free ones. `br` takes such a
  page for a hole. It happens where a large value moves onto its own old copy: with 1,500 issues at 24 of 190 writes, and a few of those then broke at `br`'s next write, the same ones each
  time. Each page that is taken from the list is in the log now, as from SQLite.
- **`br` refused to go on**, with 2 or 6 and "database is busy (recovery in progress)", until somebody else had looked at the database. The port had left the index of the log without a mark
  for readers. This one came up at nearly every such write.

`legacy/db_beside_check.py` has a part for both: 343 findings in 320 rounds before, none now, and none in 160 with `br` in the port's place.

### Commands beside a damaged index, and a table that says something else than the links (2027-01-01)

Each of 55 indexes was damaged in up to three ways, and 23 forms of writes and 141 of reads asked beside each of them, `br` and the port (S56.8, S56.9, S118.22, 212 cases and 15 more).

- **Labels were lost**: beside an index of `labels` that lacks an entry, every write of any command deleted the labels that the index didn't show.
- **Writes** go on beside a damaged index that they don't have to change, as `br`'s do. Before, 723 of 1,265 pairs were refused, now 16. The six cases that were refused as
  agreed for it (DISC-115) answer.
- **Reads** ask only the indexes by which `br` finds something, and refuse where such a one is damaged. In 16 cases `br` leaves something out there without a word, and the port says that the
  database is damaged (bdr-ps9.1.25).
- **A command with nothing to store** answers beside a broken certificate of the log. `undefer` recovers and fails as `br`'s does.
- **`ready`, `blocked`, `stats`, `close`** and others believe the table `blocked_issues_cache` where it says something else than the links do.

### What random commands found after every case had passed (2027-01-01)

`legacy/db_steps_check.py` runs several random commands one after another in one tracker, now with every command and option that `random_cases.py` knows. Each find got a small grid of
states and commands around it, and 372 cases (S118.19 to S118.21, S78.5, S59.1). 365 of them pass. Seven fail, and are in bdr-ps9.1.24.

- **`query run` was refused in every tracker in which an issue had ever been deleted**, and `list --format csv` and `search` beside a tombstone gave it a closing date that it doesn't have.
- **A full disk was hidden.** The port writes `issues.jsonl` and then the database. Where the database had no room the command ended with 0, and the change's event was lost: 32 of 152 runs. Now the
  file gets back what it had, the command says what `br` says, and `legacy/db_full_check.py` looks: 0 of 152.
- **Links to ephemeral issues** were dropped by the next write and by `sync --reconcile`. `blocked --json` cut `external:p:y:z` short.
- **`label add` with several issues** lost the labels that it had stored before the one that was refused, and a refused `query delete` didn't make the missing database.
- **An import that `br` takes back** was stored: where a line says the same as an issue of the database under another id, `br` takes the line for that issue, and two links of a third line can
  become one by that. `br` then finds that what it stored isn't what the file says, and ends with 6. Found by `merge_check.py` on random pairs (S118.23, 90 cases).
- **`sync --merge`** stored a deleted issue again, where only its comments had changed.
- **`sync --import-only --skip-invalid-records`** threw away lines that `br` keeps, had words of its own, and didn't always say that an export is due. Which lines stay is decided in the shell now. It
  is tested with 444 questions, and no longer proved.
- Smaller: the order of the issues that a refused claim names, the event of a title that is the same, the hash after an import before a write, a mark that `delete --hard` left.

### Rows that are left of issues that are gone (2026-12-31)

A tracker can have labels, events, gate results or marks of an issue that it no longer has, after a change with plain SQL or by an older `br`. 244 new cases and 12 new kinds
of stored database (S118.16 to S118.18) show what `br` makes of them. The port had none of it:

- **After an import** `br` looks for such rows and ends with 4, "orphaned rows in close_metadata.issue_id", say, though the import is stored. The port ended with 0. It looks in the same
  order now, and takes away the same rows first.
- **After an export of all issues** that leaves the mark of such an issue `br` ends with 6, or warns. The port cleared the mark and said nothing.
- **`sync --merge` beside a date that can't be read** said that somebody else held a lock. It names the date now. `sync --flush-only` beside a changed file does, too, before it refuses the file.
- **`sync --import-only --skip-invalid-records`** with a file that is as it was ended with such a date, which it doesn't need to read.
- **`delete --hard` of an ephemeral child** left its epic held up in `blocked_issues_cache` by an issue that is gone, and `br` then refused to close the epic (3).
- **`delete --hard --no-auto-flush`** marked each issue with the status word `done` as changed. Beside such a mark `br` takes no changes of the file in. `legacy/db_steps_check.py` found both with
  a new seed; no case can show them, since a case is one command and leaves the database's rows out.

Beside 277 kinds of stored database, with a changed file, 1,385 pairs of five commands with `br`: 1,328 the same. Those left are in bdr-ps9.1.10, .1.19, .1.20, .1.22, .2.16 and .2.21.

### What a write keeps, and databases of other schemas: slices 98 and 99 (2026-12-31)

2,312 cases in the two slices, with the clauses S118 and S119. Five of them fail, `keptrow_odd_shown_template_*`, where `br`'s own table of who waits says something else
than the links (bdr-ps9.1.18). All of these changes lie in the shell, and `bazel build //...` took them on 12-31 with exit 0.

What the port did otherwise than `br` before:

- **Words for closed** (S118.1). `update --status done` stored `closed`. `br` stores the word, and only an import makes `closed` of it.
- **Rows lost or changed beside a file that says something else** (S118.2 to S118.5). A write lost the ordinary row of an issue whose line is ephemeral, told
  events that the import had caused, and took over the path of another machine or lost the row's own.
- **What a write doesn't touch** (S118.7, S118.10). Each write calculated the hash of every issue anew and made empty texts of columns that had nothing. In
  the 160 trackers looked at with the newest schema every stored hash was right, so that harmed none. Two trackers have such columns.
- **The old database** (S119.6). `sync --import-only --force`, `--rebuild` and `doctor migrate-schema heal` replaced it and kept nothing. It stays in
  `.beads/.br_recovery` now, as with `br`, so changes that were never exported and the history aren't lost.
- **Databases of an older or a newer schema** (S119.1 to S119.5). An emptied older one was made anew where `br` refuses, and one of a newer schema was passed
  over: reads answered from the file, and writes changed the file beside it.
- **Dates that can't be read** (S117.5, S118.8). A rebuild that `br` refuses went ahead, and many commands were refused for a date that they don't read.
- `legacy/db_after_check.py` passed anything in a tree without `shell/src/sqlwrite.rt`, since its helper couldn't start there and two missing answers counted as
  the same. What it said in such a tree before 12-30 shows nothing. It reports a missing answer as a difference now.

### Trackers in other states, defaults, and dates in other forms: slices 95 to 97 (2026-12-30)

Proved as far as the core goes (`bazel build //...` exit 0 on the state after slice 97). The settings, the dates and the order of the faults lie in the shell, and are tested. 2,039
cases more: 570 of slice 95, 366 of slice 96, and 1,103 of slice 97. The clauses are S115 to S117.

- **Trackers in other states** (S115). The cases for what slices 89 to 94 changed there.
- **Defaults** (S116). `create --file` passed over `default_priority`, `default_type` and the settings on the length of ids. `display.color: true` did nothing off a terminal.
- **Dates** (S117). The port refused every command beside a date in another form than the one that `br` writes. It reads them now, leaves them as they stand, and refuses only where `br` does. The
  writer of indexes left out rows whose key had a number below 0 or a REAL, which SQLite's `integrity_check` found and no answer showed.

### Links to other projects, the rules for closing, and the order of refusals: slices 89 to 94 (2026-12-29)

Proved since (12-30), as far as the core goes: its specs changed too (`Tree`, `Figures`, `Coordination`, `Graph`, `Close`). What lies in the shell is tested. What was tested, and where, is in
`docs/STATE.md`. 1,217 cases more, whose goldens `br` 0.7.6 gave, and one of slice 92 that had asked nothing. The clauses are S109 to S114.

What the port did otherwise than `br` before:

- **Links to other projects** (S114). `ready`, `blocked`, `scheduler`, `dep list` and `dep tree` never looked into the other project's
  tracker, so an issue that waits for `external:PROJECT:CAPABILITY` was never ready, provided or not. `stats`, `status` and
  `coordination status` counted it as blocked, which `br` doesn't. `close --suggest-next` left out what still has such a link (found by
  another session). A project's name with capitals or hyphens was changed before it was looked up.
- **The rules for closing** (S109, S110). `epic close-eligible` closed epics against every rule of `close_policy`. A `regex` in
  `require_close_reason` was refused; `shell/src/regex.rt` is `br`'s library for that, written again in Rattle, and gave the same
  answer on 1,009,693 random patterns and texts. A move behind a strict gate that has results was refused, and is weighed now. The
  warning of `--bypass-policy` was missing. A close of several issues that stopped half way lost the record of the bypass.
- **The issues' file outside `.beads`** (S111). With the import declined, some 40 reads that `br` answers were refused, and `changelog`
  and three forms of `audit` ran where `br` refuses. `sync --allow-external-jsonl` was refused for such a file. Refused commands left
  other locks than `br`'s.
- **Rows without their own number** (S112). In trackers of older versions the author of a comment was taken for its issue, and `show`
  had no comments at all. Another session found it: 9 of 94 real trackers have such rows.
- **Which fault comes first** (S113). `query save` wrote its query where `br` refuses the tracker's policy. `capacity exempt`, `renew`
  and `revoke` answered by their own words, or granted, where `br` first refuses the prefix, the file or the policy. `query` and `gate
  report` stored a changed file that `br` doesn't take. Errors of `stats --format text` came as JSON, and those of `dep tree --format
  toon` too.
- **Trackers in other states.** Reads in a `.beads` that takes no new file, beside a database of 0 bytes, or beside one that lacks a
  table, a column or an index; `..` and links on the way to the file and the database; routes and redirects by the rules of `br`'s
  reader. Their cases are those of slice 95.

Differences written down and still to be agreed to: DISC-310 to DISC-314. What is open has beads: bdr-ps9.1.14 to .17, bdr-ps9.2.12
and .13, bdr-ps9.4.7.

### Linux on arm64 and on x86-64 without AVX2: a program built by rustc (2026-12-29)

No change of the port. Rattle's program needs x86-64-v3: on an older processor it ends with status 132 at its first allocation,
even for `--version`, and Rattle has no target for arm64 (bdr-ps9.3.3).

- `linux/build.sh [--target aarch64-unknown-linux-musl]` builds one static file from the same `.rt` files with a nightly `rustc`, as
  `macos/build.sh` does: for any x86-64, or for arm64, the latter also on an x86-64 machine. It changes a copy of `shell/src/host.rt`
  in five places, and two more on arm64 (`O_NOFOLLOW`, `O_TMPFILE`), and stops where one of them has changed.
- Tested, not proved. On all 27,949 cases the x86-64 program fails where the proved one does, and in the 40 cases that print the
  target, which it names as `br`'s own musl programs do; the arm64 program the same, under qemu-aarch64. On a Xeon without AVX2 it
  runs, where Rattle's program doesn't.

### The check of the YAML reader on the reader in use (2026-12-29)

No change of the port. `legacy/yamldiff` tested the readers of YAML in `setup.rt` and `write.rt`; since 12-27 `shell/src/yaml.rt`
reads YAML, and `legacy/yamlwords` compares it with `br`'s library (serde_norway 0.9.42): the same value, or the same words of the
error (bdr-ps9.4.6).

- Its `assemble.sh` no longer made a tree that compiles: `yaml.rt` has had a module, `yaml/policy.rt`, since, and calls `jtext`.
  It copies both now, and ends with an error where a function that it takes isn't there (7d6aa2b).
- Its texts had `~`, `null`, `Null`, `true` and `False`, and `false` only in one line, but no `NULL`, `True`, `TRUE` or `FALSE`:
  a reader that took `TRUE` for a text differed on 0 of 400,000 texts. They have all of them now, and that reader differs on 137.
- 4,000,000 made-up texts, 56 kinds of answers: 0 differ. 205 real files, 195 `config.yaml` and 10 `policy.yaml`: none that `br`
  can't read, 0 differ. A reader that takes `~` for a text differs on 920 of 400,000.

### Reads beside the writers of both: the index that br is making waited for (2026-12-29)

Proved at join-152, 5e938c7 with this change, `settled_wal` and `family_now` (`bazel build //...` exit 0), where conform fails the
same 6 cases as before. It lands on the sweep's commits, which Rattle doesn't build (docs/STATE.md).

- A read of the port beside writers of both programs could end with SHUT (7), or with `DATABASE_ERROR` "database is busy
  (recovery in progress)" (2), where `br` answers: 2 of 32,500 reads beside 8 writing processes, half of them the port's, and 1 of
  2,909 in a run of `mixed_check.py`. Both times that a build told, the check whether the engine can go on from the WAL
  (`opened`) had refused, and the second time it said why: it had read an index of 0 bytes beside a WAL of its header alone. That
  is what `br` makes for a moment where it opens a database that the port's write left without either. `br`'s reads never failed
  so in these runs, most likely because its opener holds `br`'s locks meanwhile (made without an opener, that state makes `br`
  refuse from 30 ms on). The check reads the two files now as `family_now` does, and waits for the index, up to 100 ms. Where
  that moment is made on purpose between two reads of one command, the build before refuses 3 times of 3, for this reason, and the
  change answers 3 times of 3; where the index never comes, both refuse, as `br` does.

### Reads beside the writers of br: a stale index looked at again (2026-12-29)

Proved at join-151, 5e938c7 with this change and `family_now` (`bazel build //...` exit 0), where conform fails the same 6 cases
as before. It lands on the sweep's commits, which Rattle doesn't build (docs/STATE.md).

- A read of the port beside writers of `br` could end with `SYNC_CONFLICT`, "engine recovery refused before opening", where `br`
  answers: 6 of 1,500 reads beside 8 writing processes of `br`. The port's checks read the WAL and its index one after the other,
  and met the moment when the index was stale beside the WAL, which `br`'s readers wait out under SQLite's locks. They look again
  now at a stale index, up to 100 times 1 ms apart; one that stays stale, as a crash leaves it, is answered as before. With the
  change 0 of 3,000.

### Reads among other processes, and a check of many at once (2026-12-28)

Proved at join-149, 5e938c7 with this change (`bazel build //...` exit 0), where conform fails the same 6 cases as before. It
lands on the sweep's 9797aac to 4cfc9e8, which Rattle doesn't build (docs/STATE.md).

- A read of the port that another process's write met said "can't tell what br would answer" (status 7), where `br` answers:
  116 of 2,920 reads among 16 processes of `br` and 16 of the port. It reads the database's files again now, while a write changes
  them, as SQLite's reader does, and waits out the moment when `br` makes a WAL and its index anew. From the same seed at the same
  time 110 of 2,909 reads failed without it, and none with its first version; join-149's own program failed 1 of 1,220, with
  `SYNC_CONFLICT`, which `br`'s reads never say (open, docs/STATE.md).
- `mixed_check.py`: many processes of `br` and of the port at once on one tracker, with random commands. No write is lost or
  doubled, and none that failed leaves anything.

### Rattle builds main again (2026-12-28)

`bazel build //...` exits with 0 on b11c2eb with five answers more in `proofs/Panels.antt`, and conform fails the same 17 cases
as before them.

- The panels of `sync --status`, `config set`, `graph` of one issue, `count --by-*` and `lint` were proved by the default tactic
  until `render_panel` learned to cut titles. They have answers by hand now, as `changelog` had.
- The goldens of the errors' and warnings' words for the 47 cases of the entry below: 3 and 42.

### A status like `done` that `br` wrote itself (2026-12-28)

Proved at d94a9b7 (`bazel build` exit 0), where conform fails the same 17 cases as before it, and tested on 322f74f with `rustc`,
where it makes 25 cases pass and fails none. Rattle doesn't build 322f74f itself (5 goals of `panels.rt`), so nothing is proved there.

- Beside `br`'s database, where it doesn't import the file, a status such as `done`, `resolved` or `finished` that `br` wrote itself
  stays what it is, as in `br`: `update` keeps it, `reopen` passes over the issue as already done, `close` closes it, and `count`
  counts it under its own word. The port wrote `closed` in `update`, and reopened the issue.
- `ready` and `blocked` refuse where `br` with its database would answer otherwise than the `br --no-db` of the goldens: where an
  issue waits for such an issue, where one waits itself (`blocked`), and beside a table of who waits that `br` doesn't believe
  (DISC-022, 4 cases).
- Three databases more that `br` made, and 47 cases.

### 9,841 lines of dead code out, and `ready` beside locks that can't be opened (2026-12-28)

conform on macOS fails 47 cases for 58 before, all explained in `docs/STATE.md`, and no golden's answer changed. The gates of the
errors' and warnings' words ran on it later the same day (`docs/STATE.md`, 12-29 21:2x), and **Rattle hasn't built it yet**.

- `shell/src` lost its functions, types and constants that nothing used: the readers of YAML before `yaml.rt`, the readers of
  `policy.yaml` before `yaml/policy.rt`, and three engines for `workflow.capacity` beside the one in `capacity.rt`.
- 11 cases of `ready` and `blocked` compared the port, asked with a database, with `br --no-db`. The gate asks both alike now, and
  only there (`legacy/without_database.tsv`). 11 new cases (`setupr_made_*`, S72.2a) ask the same folders with the database.
- Three planted bugs lay in dead code and tested nothing. They lie in the code that does the work now.

### What a terminal shows: its own width, `br`'s wrapping, and Markdown (2026-12-28)

Tested on macOS, where conform fails the same 58 cases as before it, all explained in `docs/STATE.md`. **Not built by Rattle yet**,
so nothing here is proved. 77 new cases (`mdtext_*`, slice 88-markdown, S108), compared beside `br` far beyond them.

- A description with Markdown on a colored terminal was drawn by a reader that knew the common forms. 8 in 100 descriptions of a
  public tracker came out otherwise than from `br`, though every captured case passed. The port has the parser of `br`'s library now
  (`shell/src/markdown.rt`), and none of 1,037 public and 13,600 random texts differs.
- Every panel and table was 80 columns wide on any terminal. They take the terminal's width, as `br` does, and so does plain
  `blocked --wrap`. Titles that don't fit end in `...`, and windows too narrow for a frame are drawn as `br` draws them.
- Lines with two or more spaces at a break wrapped a cell late, a line cut before a character two cells wide was a cell too long,
  characters without a width behind a full line were lost, and so was a line of nothing but wide spaces.
- `show` of issues in several trackers was refused on a colored terminal.
- `show --no-db` answered beside lines that `br` refuses, such as one with a number for a title.
- In a `.beads` that nobody may enter, a command ends with `br`'s I/O error (8), before it tries for a lock.

### Commands over routes, and beside another process's locks (2026-12-28)

In the trees of join-135 and join-136, whose `bazel build //...` ended with 0. No case can hold a lock or show two trackers at work,
so these were found by running both programs side by side.

- 79 of 115 commands whose ids lead to other trackers differed from `br`, though every captured case passed: ids in two trackers were
  refused, `label`, `defer`, `undefer`, `delete` and `lint` found nothing there, `last-touched` was written in the far tracker, and
  a far tracker was changed although the file here was damaged. All 115 are the same now, and 79 more beside damaged files.
- While another process held a lock, the port ended with 7 and words of its own. It waits as long as `br`, in `br`'s queue, and
  ends with 2 and `br`'s words. Reads that import a changed file wait, too.
- Commands without an id named the missing id before the error of the file: 30 of 360 runs. None now.

### Databases, snapshots and policies: the lab's work merged (2026-12-28)

`bazel build //...` exit 0. 467 new cases. conform fails 8 of them, beside main's 20 (`docs/STATE.md`): beside a status like
`done` that `br` wrote, the port refuses 4 reads that `br` answers, and in 4 writes it changes that status where `br` keeps it
(bdr-ps9.2.8).

- The `status` that `br` writes beside its database, tables of other kinds beside its own, and `sync --status` and
  `sync --flush-only` as it answers them.
- The private snapshot that `br` reads beside a WAL without `-shm`, its checks, and an unmarked database with pages that nothing
  uses, refused where `br` refuses it.
- Cases of `policy.yaml`: the types that `br` gives its values, and a key given twice.
- An empty `source_repo` or `agent_context` on a line fails the import, as in `br`.

### Main builds again (2026-12-28)

`bazel build //...` exit 0 on main for the first time since an automatic commit at 00:30. conform still has 17 failures and
errors 3 answers that differ, all in `setup` cases, from work on the routed commands that is still open (`docs/STATE.md`).

- Five faults that only Rattle's build reports: two structs without `#[derive(Drop)]`, a closure argument without
  `+ Unconditional + Drop`, a `File` in a static, a call that passed an unchecked `max_len` where its contract wants it below 255,
  and a loop invariant left behind a function's new argument.
- `macos/as_rust.py` drops `+ Unconditional` for `rustc`.

### `blocked --detailed` through the index (2026-12-28)

`bazel build //...` exit 0, and conform, errors and warnings as before, on the last tree that builds (`docs/STATE.md`: main
doesn't build since an automatic commit at 00:30).

- `blocked --detailed` looked up each blocker by going through all issues, for each blocker of each row, and `--wrap` did it
  twice. It uses the index now. On 10,000 issues the lookups took 0.09 billion instructions where they took 10.1.

### `dep tree` and `graph` through the index; a thread for each 64 KiB of a read (2026-12-28)

`bazel build //...` exit 0, and conform, errors and warnings as on the tree before (`docs/STATE.md`).

- `dep tree` and `graph` looked each dependency's target up by going through all issues. They use the index now
  (`fast::position_in`, with the contract of `graph::position` and a proof of its own). On 10,000 issues `dep tree` took 3.4 s
  where it took 5.2, as long as `list`.
- A read of the file starts a thread for each 64 KiB, not each 1 MiB, up to 32, as the lab's tree did since 12-27.
- Still quadratic or worse on large trackers, each needing a new proof: `graph`'s strongly connected components, `epic status`,
  `blocked --detailed` (bdr-ps9.2.7).

### Writes read the file without checking each issue against all before it (2026-12-28)

`bazel build //...` exit 0, and conform, errors and warnings as on the tree before (`docs/STATE.md`).

- The shell read the file at 37 places with the core's `issues::read`, which checks each new issue against all before it: n²/2
  comparisons for each read. They take `fast::read` now, which keeps the ids in a set, under the same contract. Each write reads
  so at least once. On 10,000 issues a write took 5 to 13% less. At 100,000, four of five writes hadn't ended after 15 minutes
  before, where `br` took 10 s (bdr-ps9.2.7). The change hasn't been timed there yet.

### `ready` and `blocked` without a walk through all issues for each link (2026-12-27)

`bazel build //...` exit 0, and conform, errors and warnings as on the tree before (`docs/STATE.md`).

- `ready` and `blocked`, and the blockers that a read beside `br`'s database compares, looked each link's target up by going through
  all issues: links times issues. They use the core's index now (`fast::all_links`, under the same contract). On 10,000 issues with
  50,000 links that was a third of their time; on 100,000 they took 48 to 56 s where `list` took 5 to 7

### A program for macOS, and writes that treat `br`'s database as `br` does (2026-12-26)

Conform 26,119 of 26,130 equal with 11 refused as agreed and none different, the errors gate 7,740 of 7,784 the same with none answered
otherwise, the warnings gate all 18,258 the same, and `bazel build //...` exit 0.

- **macOS on Apple silicon**: `bash macos/build.sh` compiles the same `.rt` files with `rustc`. Tested, not proved. `macos/cases.py` plays all
  cases against `br`'s own macOS program, and `macos/goldens.json` has the answers that differ from those on Linux
- **History**: each write adds the rows of `events` that `br` adds, with who did it where the policy asks for that (S12.13)
- **A stop in the middle of a write** leaves the old database or the new one, whole (S12.14). `legacy/db_crash_check.py` kills the port
  before each step, and `crash-bugs.toml` has three wrong orders, which it catches
- **`br`'s lock for an open database**: the port takes it, and waits for others as long as `--lock-timeout` says (DISC-306)
- **Indexes that somebody else made** stay, if they are on plain columns. Beside others the port refuses and changes nothing (DISC-308).
  `legacy/db_index_check.py` compares twelve forms of them
- After a write `br doctor` finds nothing wrong: the engine's own record names the new file
- A REAL or a BLOB in a row that a write carries over stays what it is. It had come back as NULL
- `export_hashes` leaves out the rows that a forced import put back, as `br` does

### Join 96: three cases of a key that is a flow collection (2026-12-26)

Conform 26,113 of 26,130 equal with 11 refused as agreed and the 6 of `config path`, the errors gate 7,740 of 7,784 the same with
none answered otherwise, and the warnings gate all 18,258 the same. The programs are join-91's, to the byte.

- Slice 82: `viol_spec_close_flow_key_top_seq`, `_seq` and `_map`, a later key line of a map that is a flow collection (`[a]: x`,
  `{a}: x`), which `br` refuses with serde's `expected field identifier`, and the port as a policy that it doesn't follow (DISC-025).
  They are for `shell_s101_flow_indicator_key`, which survived the flow maps below a key: those are read whole as a value, and never
  come to the key's reader. Planted on join 96, it survived these too

### Joins 93 to 95: 231 more goldens as equations, and every wrong spec planted again (2026-12-26)

Conform 26,110 of 26,127 equal with 11 refused as agreed and the 6 of `config path`, the errors gate 7,740 of 7,781 the same with
none answered otherwise, and the warnings gate all 18,258 the same. The programs are join-91's, to the byte.

- 215 cases that the program answers as `br` does had no equation of the spec: a slice's `answered.txt` named them, which leaves a
  case to the running program. With the lists of 17 slices emptied in a copy, their owners' generators made an equation for 251 of
  the 532 names, and 215 of those held. They are off the lists of slices 26, 27, 28 and 33, and their old refusals are out of
  `differences-base.tsv` (154) and of 11 slices' `differences.tsv` (61), which the lists had dropped at each join's merge. The 36
  that were refused stay: the generators can't model their TOON and terminal output. In join 92, the same tree without the old
  refusals taken out, the spec check refused 192 of them: the merge put each refusal back, and the generator wrote `is_refused … ≡ true`
- 8 new cases, captured three times from `br`: `link_parent_after_blocks` and `unlink_parent_after_blocks` (a parent behind a link
  of another kind: what decides is the first parent, not the first link; S18.2), and `create_deps_external_blanks` and
  `create_deps_external_typed_blanks` (an `external:` target with blanks around it, which only the first trim reaches, since a target
  that is looked up is trimmed again; S17.8), each also with `--no-db`. The two of `link` are `br`'s errors, and are in slice 49's
  `errors.txt`
- `bugs.toml`: the 111 wrong specs whose text was no longer in the spec (105 gone, 6 more than once) are aimed at today's spec
  again, each planted before it went back. One more is new, for the twin of `reopen` with a prefix: 691 in all
- Then all 691 were planted at once, on join 93's spec: 679 caught. The 12 others no longer changed what decides their case. 6
  changed a definition that nothing calls any more (`Update.lowered_all`, `Create.is_creation_refused`, `Checklist.is_odd` and
  `is_any_odd`, left in the spec), 5 the reader of the options' dates or of a dependency's metadata, which the file's dates and lines
  no longer reach (they have readers of their own since slice 27), and 1 `Show.all_lowered`, which only `show --no-db` calls, with
  no case of an id in capitals. Each is aimed again, and caught: 8 on join 93's spec, and 4 on join 95's, with their new cases
- 12 new cases in join 95, captured three times from `br`, for those survivors: a time for `--if-unchanged` with the offset
  `+24:00` (`update_if_unchanged_offset_24`), a dependency's metadata that ends with the wrong bracket or with none
  (`dep_metadata_bad_wrong_close`, `_open`, and `link_meta_wrong_close`, `link_meta_open_after_value`, each also with `--no-db`),
  `show A-1 --no-db` (`show_upper_no_db`, also as text), and in slice 82 a gate written as a flow map below its move: `{note: x}`,
  which `br` keeps, and `{require_if: x}` and `{require_all: ci_green}`, which it refuses. Of these, 7 are `br`'s errors that the port
  prints the same, now in the `errors.txt` of slices 45, 46 and 49. The port refuses the 2 of slice 82 in its own words, as a policy
  that it doesn't follow (DISC-025)
- `vectors.py`: a `show --no-db` with JSON is an equation of `SetupMore.show_no_db`, the function that the core answers it with. It
  was written as a show of the database, and join 94's spec check refused both new cases of it
- DISCREPANCIES: DISC-002, 004, 006, 010, 011 and 014 are answered by slice 27, and DISC-007, 009 and 012 by slice 28. None of their
  cases is refused. DISC-028, 029, 030, 031 and 032 are answered as well: each has cases, and none is refused. 11 refusals are left, of
  DISC-022, 025, 069 and 115

### Join 91: two error messages, and the errors gate's cases that vary (2026-12-26)

Conform 26,090 of 26,107 equal with 11 refused as agreed and the 6 of `config path`, the errors gate 7,731 of 7,770 the same with
none answered otherwise, and the warnings gate all 18,249 the same.

- S54.1: where `doctor --selftest` can't make its throwaway folder (`--selftest-dir`, or the temporary folder without it: missing, a
  file, a folder it can't write), the port says `br`'s error, `Validation failed: selftest: cannot create a throwaway workspace: …
  at path "…"`, with status 4, and as JSON a `VALIDATION_FAILED` error. It said another error, with status 7. The clause said 7 too:
  it had never been checked, because those cases vary (the folder's name is random)
- S59.5: `sync --migrate-source-repo-path --apply` with a plan's token that doesn't match says `br`'s `Sync conflict: … plan
  changed: expected GIVEN, current TOKEN` with status 6, and in JSON a `SYNC_CONFLICT` error
- The errors gate (`legacy/errors_gate.py`) compares a case that varies between `br`'s own runs with the template of its
  runs: a word of letters and digits is one token, so that two random hashes don't share single characters by chance. A case that
  fits is named in a slice's `errors.txt`, and only a named one that doesn't fit fails. Before, these 68 cases were not compared at
  all. Now 16 fit, and are named: the 12 of `--selftest`, the 2 above, and 2 more
- 5 wrong shells for those two messages (`shell-bugs.toml`, 1,062 in all)

### Join 90: a read-only command on an older database it can't heal (2026-12-26)

Conform 26,090 of 26,107 equal with 11 refused as agreed and the 6 of `config path`, the errors gate 7,731 of 7,770 the same with
none answered otherwise, and the warnings gate all 18,249 the same.

- S13.3.9.4: where `br` opens an older database at a read-only command and its audit refuses the heal, or fails at a table that it
  can't open (a page of `issues` that is zeros, a table rooted on a page of the schema), it warns on standard error and reads
  `issues.jsonl` instead (as with `--no-db`). The port did so only where its reader of the whole database could read it, and so said
  the engine's error, with status 2. It asks as `br` does now, in `br`'s order: the header, the engine's own recovery of the WAL's
  index (which comes before any heal, and fails as a write says it), the schema, the tables, and the audit. The 4 cases of `list`
  that the warnings gate had found differ no more, and 12 cases more ask the other read-only commands there
- Slice 82: 4 cases of a flow mapping below a top-level key in `policy.yaml` (`viol_spec_flow_below_then_top`, `close` with and
  without `--strict`, `gate list`), which two wrong shells of S10.1 now expect
- Five wrong shells of the new path, and `add_db_rich_held_missing` listed for the errors gate
- DISC-305, proposed: `br`'s `--verbose` log on standard error, which differs in each run and which the port doesn't print

### Join 89: cases for three wrong shells, and the errors gate's lists (2026-12-26)

Join-89 changes no code (its programs are join-88's, byte for byte): 16 cases more, conform 26,074 of 26,091 equal with 11 refused
as agreed and the 6 of `config path`, the errors gate 7,729 of 7,768 the same with none answered otherwise, the warnings gate 18,231
of 18,235 (the same 4).

- The errors gate fails only on the cases that some slice's `errors.txt` names. 516 that the port answered as `br` does were in no
  list, so a change of their words would have passed; with 2 new cases, 518 are listed now: 7,728 of the 7,729 the same. Among them
  were the 16 cases of `update`'s order of checks, whose wrong shells had survived
- `viol_bypass_skip_held`: `close --bypass-policy` of two issues where the second is skipped as blocked, with a gate result stored for
  it, from a new kind of database, `rich_held` (make.py; the other 193 kinds unchanged): the case that the wrong shell
  `shell_s101_bypass_names_skipped_issue` needed. `viol_bypass_skip_held_results`, the same with the results in `policy.yaml` alone,
  doesn't reach the skip: `br` reads a-1 from the database, open and unblocked, and closes both
- `viol_comment_same_then_gate` and `_gate_then_same`: a same-status update with a transition comment and a later issue that fails a
  gate, in either order (S101.4: each is refused in its turn); `shell_s101_same_status_comment_let_through` expects the first now

### Join 88: what create --file says on standard error (2026-12-26)

Join-88, slice 11 (18 cases more): the spec admitted, `bazel build //...` exit 0, conform 26,058 of 26,075 equal, 11 refused as
agreed and the 6 of `config path` as before, the errors gate 7,726 of 7,765 the same with none answered otherwise (4 more of slice
11 named in slice 47's errors.txt), the warnings gate 18,218 of 18,222 (the 4 heals of a damaged older schema; 9 at join-87).

- `create --file` (S31.9) says on standard error what `br` says, in its order: in Phase 1, for each item in turn, why it isn't
  made (an empty title, a parent it can't resolve, under `--dry-run` a parent made earlier in the file, a priority, a type, a title
  too long) or each label of it that it skips, its own before those of `--labels`; then, but under `--dry-run`, each parent that it
  defers and can't wire (ambiguous, unresolved, the issue itself), then each dependency (ambiguous, unresolved with the lookup's
  own error, a title of several stored issues, the issue itself). On an answer the port had said none of these, and on a failure
  (status 5) it had said other words, and a line about a dependency type that `br` never prints (a type it doesn't know makes the
  whole text the id)
- 15 wrong shells for these lines in shell-bugs.toml; 8 planted, all caught (docs/STATE.md)

### Join 87: br's words for gates it can't read, and update's order (2026-12-25)

Join-87, slice 82 (95 cases more): the spec admitted, `bazel build //...` exit 0, conform 26,040 of 26,057 equal, 11 refused as
agreed and the 6 of `config path` as before, the errors gate 7,722 of 7,761 the same with none answered otherwise (61 more of
slice 82's errors named in its errors.txt), the warnings gate 18,199 of 18,208 (the 9 known). Join 86 was the same tree without the order fix; it
passed the same gates and was not published apart.

- Where `br`'s serde can't read `workflow.gates` (S101.10): its words, at the place where `br` puts them, for a gate that is
  neither a name nor a map (`data did not match any variant of untagged enum Raw`), a `min_reviewers` that is no plain integer or
  is too large, a map without it (named by its least key) or an empty one, and an item of `require_if` or `priority` that it can't
  read. The place is the start of the list for `require_all`, and the item for `require_if` and `priority`. Where the text doesn't
  say what `br`'s serde makes of a value, the port refuses (DISC-025). 128 probed shapes: 92 the same, 36 refused, none answered
  otherwise
- A flow map or list on the line below its key (`closed:`, then `{require_all: [ci_green]}`), which `br` reads: the port's check
  of the policy's lines had said "mapping values are not allowed in this context", a wrong answer since that check was written
- `update`'s order (S101.11): an id that isn't there, a priority or a date it can't read, a status that `workflow.statuses` lacks,
  a label it refuses, a parent that isn't there, a blocked issue to start, a duplicate id: each comes before a violation of the
  store's rules, as in `br`, where the port had said the violation first. 2 of 2,000 random policies had shown it; 20 probes and 17
  cases now agree

### Join 85: br's words for a policy it can't read (2026-12-25)

Join-85, slice 82 (38 cases more): the spec admitted, `bazel build //...` exit 0, conform 25,945 of 25,962 equal, 11 refused as
agreed (1 new, DISC-025) and the 6 of `config path` as before, the errors gate 7,648 of 7,684 the same with none answered
otherwise, the warnings gate 18,181 of 18,190 (the 9 known).

- Where `br`'s serde can't read `workflow.required_fields`: its words (`unknown variant ...`, `invalid type: ...`) with the line
  and the column of the node, counted in characters, at the first fault in the order of the text (S101.9), where the port had
  refused in its own words. 56 of 75 probed shapes the same, the rest refused, none answered otherwise
- A key that isn't text two levels down in the policy (`1: [signoff]` under `required_fields`): `br` keeps it as "1" and fails or
  enforces it; the port's reader had left it out, and wrote. Now refused (DISC-025)
- A database of version 13 to 18 that `br`'s reviewed migration surely refuses (a core table's column or declared type isn't
  `br`'s): the port audits it against the file and reads, as `br` does, where it had refused the tracker whole (DISC-022). On aged
  copies of the real trackers, 79 answers of 9,255 differ, where join-84 had 236

### Join 84: required fields and gates (2026-12-25)

Join-84, slice 82 (81 cases): the spec admitted, `bazel build //...` exit 0, conform 25,908 of 25,924 equal, 10 refused as agreed
(3 fewer, DISC-025) and the 6 of `config path` as before, the errors gate 7,612 of 7,647 the same with none answered otherwise, the
warnings gate 18,181 of 18,190 (the 9 known).

- `workflow.required_fields` (`acceptance_criteria`, `prerequisites_complete`, `transition_comment`) and the `gates` of a move under
  `strict` (`require_all`, `require_if` by label and priority, `min_reviewers`), evaluated with `br`'s violations and their order,
  where before the port refused every move that one of them guarded
- `close --bypass-policy`: `policy_gates_fired` and `bypass_reason` as `br` writes them, for the moves that a rule guards
- `close` passes over what it won't close (not found, closed, an epic with open children, blocked) before any rule: join-83 checked
  the graph on every id, and the gates of `close_policy` did so since slice 22. The rules come before capacity, and the comment of a
  move to the same status is checked where `br` checks it
- `close_policy`'s unchecked acceptance criteria with all of Unicode's white space (`char::is_whitespace`), as `br` reads them
- `policy_diff.py` widened (9 issues, gates, comments, two ids, `--force`, the fields of `update`): 1,988 of 2,000 the same on a
  trial program of slice 82, none answered otherwise. On aged copies of the real trackers, 236 answers of 9,255 differ, all on the 3
  that the port refuses whole; `aged_check.py` counts DISC-017's searches apart

### Joins 82 and 83: workflow transitions (2026-12-25)

Join-83, slice 81 (144 cases): the spec admitted, `bazel build //...` exit 0, conform 25,824 of 25,843 equal, 13 refused as agreed
(4 new, DISC-025) and the 6 of `config path` as before, the errors gate 7,554 of 7,598 the same with none answered otherwise, the
warnings gate 18,146 of 18,155 (the 9 known).

- `workflow.transitions`, `class_transitions`, `entry_routes` and `statuses` of `.beads/policy.yaml` at every change of status
  (`update`, `--claim`, `close`, `reopen`, `defer`, `undefer`, `epic close-eligible`) and where an issue is made (`create`, `q`),
  with `br`'s reasons word for word
- Only the issues that a command moves are checked, as in `br`: `reopen`, `undefer`, `defer` and `close` pass over the others first
- A status in `statuses` matches but for case in Unicode, with blanks kept, and is said as `br` parsed it
- `policy_diff.py` (random policies with one command each, through both programs) and `fuzz_cases.py` (random trackers with one
  command each, as cases): 64 answers wrong of 4,000 on a trial program, none on join-83's code; 2,000 of 2,000 the same

### Joins 79 to 81: real trackers with the databases that `br` left beside them (2026-12-25)

Join-81, made on join-78 by hand, with the same gates: the spec admitted, `bazel build //...` exit 0, conform 25,684 equal, 9
refused as agreed and the 6 of `config path` as before, the errors gate 7,486 of 7,520 the same, the warnings gate 18,084 of 18,093.
The real trackers asked again on aged copies, with `br`'s own databases: 579 answers differed of 9,248 on join-78's code; the
fixes below take most of them (STATE.md).

- Dates that SQLite's `CURRENT_TIMESTAMP` wrote; three more table texts of an older `br`
- `show` from the database with the external projects, the policy's rollup and the inherited context
- `--no-db` reads the file before it refuses (`query save`, `query delete`), so a damaged file gets `br`'s error
- `br`'s start refuses a WAL that needs its engine's recovery, under the workspace's lock and then the database's
- `policy.yaml` in JSON style over several lines, with tabs and comments, read as `br` reads it
- The audit before a rebuild of an older schema is `doctor migrate-schema heal`'s, as in `br` (1,906 issues listed to lose on one
  real tracker became `br`'s 1,083)

### Joins 75 to 78: `br`'s start, and what it says where a command succeeds (2026-12-25)

Join-78, made on join-74 by hand, with the same gates: the spec admitted, `bazel build //...` exit 0, conform 25,671 equal, 9 refused
as agreed and the 6 of `config path` as before, the errors gate 7,483 of 7,517 the same, and a new gate of standard error where
`br` succeeds (`legacy/errors_gate.py --warnings`, 18,083 cases): 167 differed on join-74's program, 17 on join-78's (STATE.md).

- At its start, for a read too: the heal of an older schema with its notice, its lock warnings and refusals; a torn WAL moved aside;
  loose sidecars made 0600; the warning of a pending or unknown sync merge. New databases are 0600 (the port's writes made 0644)
- `AUTO_FLUSH_FAILED` in `br`'s words where the export after a write fails, refuses (a sync conflict, an empty or stale database)
  or can't take its lock
- The notes of a cut `list`, `ready`, `blocked`, `query run` and CSV `search`; `q`'s skipped labels; `update`'s advisory where a
  text field is rewritten; a cycle in a chain of parents; `sync --merge`'s ID collisions; `agents --add`'s backup that can't be made
- `q` no longer gives an invalid label as the reason it failed: `br` skips such a label
- `config list` beside a main file that isn't SQLite warns as `br` does, and said the inspection of an empty database once only

### Join-74: `show` of an id held in two cases, and one case that took the clock (2026-12-24)

Join-74, made on join-72 by hand, with the same gates: the spec admitted, `bazel build //...` exit 0, conform 25,671 equal, 9
refused as agreed and the 6 of `config path` as before, and the errors gate 7,483 of 7,517 the same, all 6,995 that slices answered.
The real trackers: 140 files, 11,010 questions, 0 wrong.

- `show A-9` beside a database that holds both `A-9` and `a-9` shows `a-9`, as `br` does: the direct read from the database had
  kept one row of each lowered id
- `revsync_merge_del_ext_check_db`'s recipe gives `close_metadata.recorded_at`, which had taken the hour of each build of
  `cases.tsv` and so asked the case again at every join (30 of 64 repins)
- Found on copies of real trackers with their own databases, not yet mended (STATE.md): where a FrankenSQLite sidecar is open to
  the group, `br`'s read warns, and makes it 0600, and the port does neither. No gate compares standard error where a case succeeds

### Joins by hand: what random pairs of a database and a changed file found (2026-12-24)

Join-72, made on join-68 by hand, and checked again as one port: the spec admitted (151 modules, 17,242 declarations, 0 refused,
10,858 equations from goldens), `bazel build //...` exit 0, and all 25,686 cases with both programs: 25,671 equal to `br`, 9 refused
as agreed (DISC-115 6, DISC-069 2, DISC-022 1), and the 6 of `config path` that fail as at join-42. The errors gate: 7,483 of 7,517
the same, and all 6,995 that slices answered. 16,000 random commands on `beads.o3` (reads, writes of all kinds, `update` of labels
and checklists, `dep add`, `dep remove`, `reopen`): 0 differ, 0 refused. `merge_check.py`, which since join-69 asks nine reads and
every kind of write of each pair, found 57 wrong answers in 500 pairs on join-69's program, where every case had passed. On
join-72's: none, in the 500 pairs of seed 61 and 500 of a new seed, 62 (STATE.md).

- Beside a database on an old schema whose upgrade `br` refuses, or whose rebuild from the file fails, `ready`, `blocked`, `show`,
  `list`, `comments`, `dep cycles` and `search` warn and read the file as with `--no-db`, as `br`'s start does (`main.rs` 170-235),
  and with `--no-auto-import` and `--no-auto-flush` both they warn with `br`'s other message. The port had warned only where its
  read failed, so that a read that succeeded read the old database. Beside a WAL without its index `br` can't read the version,
  and neither warns
- A refused upgrade comes before the errors of a command's own words (`close --suggest-next` of three ids)
- After a write, the flush writes the file where it is missing and the database has issues, also where the write changed nothing
  (`reopen` of an open issue, `dep remove` of no link)
- The export sorts comments by date, author, text and number, and links by target, type, date, author, metadata and thread, as
  `br`'s `normalize_issue_for_export` does. An incoming comment is dropped only where it equals another as a whole, its number too
- `show --no-db` beside no file fails with `br`'s I/O error (8). `show` of an id that the file has and the database lacks gives
  `br`'s divergence (6) also where the file has a line that the port's full reader refuses, and the audit of an old schema reads
  such a file line by line, its tombstones too
- The database's own issues that neither file has stay in the database that a write makes from the file, now also for the writes
  that flush
- `merge_check.py` runs both programs in folders of one name (`br` takes a prefix from the folder's name where no file has one),
  compares the ids of DISC-303 sorted, and lists the pairs where only the port refuses
- DISC-303 (proposed): `sync --flush-only`, refused for a stale database, names the ids that the database lacks in the order of a
  `HashSet` of `br`'s, which is new in each run

### Joins by hand: the automatic recovery of a damaged write, a database made as `br` makes it (2026-12-24)

Join-68, made on join-62 by hand, and checked again as one port: the spec admitted (151 modules, 17,242 declarations, 0 refused,
10,858 equations from goldens), `bazel build //...` exit 0, and all 25,686 cases with both programs: 25,671 equal to `br`, 9 refused
as agreed (DISC-115 6, DISC-069 2, DISC-022 1), and the 6 of `config path` that fail as at join-42. The 36 new cases are writes
beside a damaged database (`dmgw_*`), and 6 of them are refusals agreed: of the 101 commands 92 are answered in all their cases
(99 before), and of the 472 options 470 (471). The errors gate compares 7,517 of `br`'s errors: the port prints 7,483 the same
(7,478), and all 6,995 that slices answered. Of the 731 writes whose next reads differed on join-41's program, 619 read the same
now (586).

- A write beside a database that is damaged where the write meets it only as it writes, a WAL certificate or an index of a table
  that it writes in, and a file: the port moves the database's files into `.br_recovery` and makes the database again from the
  file, as `br` does; `create`, `update` and `close` go on, and `comments add`, `label add` and `defer` fail with `br`'s status 7
  (S13.7.9, `shell/src/doctordb.rt`). Damage that the write meets before it writes (a table, a newer file, the index of
  `dirty_issues` without `--no-auto-import`) fails with the write's own error, in both. What differs is DISC-115
- A database made from the file as `br` makes it (`shell/src/dbmade.rt`, `shell/src/sqlwrite.rt`): `update --claim --status X`
  stores `in_progress`, a dependency without `created_by` or with null has "import", blank `metadata` is `{}`, the blocked cache's
  time has `br`'s form, and the old database's stray files are moved aside first
- A fifo in place of `issues.jsonl`: the port's reads of it don't wait on it any more
- The database's own issues that neither file has (`A-9` beside the file's `a-9`) stay in the database that a write makes from
  the file, but for the writes that flush (`comments add`, `update`): those still lose them at join-68 (STATE.md)

### Five slices and twenty joins by hand: a database made from the file, reviews, the last refusals, what a write leaves in the database (2026-12-24)

Join-62, made on join-42 (21c5176) in twenty joins, and checked again as one port: the spec admitted (151 modules, 17,242
declarations, 0 refused, 10,858 equations from goldens), `bazel build //...` exit 0, and all 25,650 cases with both programs:
25,641 equal to `br`, 3 refused as agreed (DISC-069 2, DISC-022 1), and the 6 of `config path` that fail as at join-42, for the
same file of the build host's shared home. Of the 101 commands 99 are answered in all their cases (94 before), and of the 472
options 471 (469). The errors gate compares 7,512 of `br`'s errors: the port prints 7,478 the same, and all 6,995 that slices
answered (6,994 before).

- Slice 40, a database that `br` makes from the file, and reads of it (`shell/src/dbmade.rt`, `VectorsDbMade`)
- Slices 74, 75 and 80, reviews of the counts (`count`, `stats`, `stale`, `orphans`, `changelog`, `lint`, `history`, `audit`), of
  coordination and of TOON: the differences they found mended in the spec, the core and the shell
- Slice 79, the last refusals: the 7 of DISC-041 (the rich panels of `where`, `info` and `config set` on a terminal) and the 3 of
  DISC-025 (a session's capacity on `update`) answered. The one of DISC-022 stays: `br` refuses a `beads.db` that is a link, and
  the oracle runs `ready` with `--no-db`
- By hand, from the lists of three slices that compared what a read finds after each write (`legacy/db_after_check.py`) and
  `br`'s errors: after every write that flushed, the live database is written as `br` writes it (it had been for `reopen` only),
  with the dates of comments as `br`'s insert gives them; an opener lease; a chain of `redirect` files; the locks of `doctor`
- By hand: the prefix of new ids is checked where `br` checks it, in each read that makes its database from the file, so in `ready`
  and `blocked` always, and beside a database only in the reads that load the merged configuration (S13.1.1); `q`'s wisp goes into
  the database as `create`'s does; `label add` and `label remove` keep in the database what `br`'s loop wrote before its refusal;
  where the recovery of a missing database stops at a sidecar of mode 0, the read and the write leave `.br_recovery/` and an
  empty `beads.db`, as `br`'s do
- By hand, beside a damaged database: one whose `config` table is damaged is made again from the file; an import needs the indexes
  that `br`'s does, and not those of `config`, `capacity_occupancy`, the labels' and the metadata's keys and the two of dependencies;
  the folder of each issue (`source_repo_path`) in a database made again is that of the file `br` imported, and a row that the
  database had keeps its own; issues that only the database has stay in the written file; `config list` refuses beside a WAL with
  frames and no usable SHM, as `br`'s engine does at startup
- What a read finds after a write: of the 731 writes whose next reads differed on join-41's program (of 14,450), 586 read the same
  now and 145 don't. At join-44, the first join measured so, 81 did
- Known and still to do (STATE.md): beside a damaged database and a file, `br`'s writes move the database aside and make it again
  from the file, and the port's fail with the write's own error (35 cases of `comments add` show it). Of the 34 errors that
  differ, 3 that no slice had looked at are panics of `br` (`audit summary --days` past its range 2, `list` on a terminal 1:
  DISC-302), where the port refuses, and 1 is a `doctor --repair` that it refuses (DISC-070)

### Twelve slices of reviews and of `br`'s last errors: setup, sync, filters, `show`, writes, labels, `doctor`, help (2026-12-24)

Join-42, made on join-37 (5dac2d9) in five joins, and checked again as one port: the spec admitted (146 modules, 16,892
declarations, 0 refused, 10,662 equations from goldens), `bazel build //...` exit 0, and all 24,706 cases with both programs:
24,687 equal to `br`, 13 refused as agreed (DISC-041 7, DISC-025 3, DISC-069 2, DISC-022 1), and 6 that fail. The 6 are the cases
of `config path`: the build host's shared oracle home holds a user `config.yaml` (`{}`) that a slice's trial wrote there, which
`br` finds too; they pass once it is gone. Of the 101 commands 94 are answered in all their cases (95 before: `doctor` now has the
2 of DISC-069), and of the 472 options 469 (469). The errors gate compares 7,388 of `br`'s errors: the port prints 7,318 the same,
and of the 6,995 that slices answered, 6,994. The one is `envk_sess_pol_two_s1` (below).

- Slice 47, `br`'s errors of reads: 778 of its 801 cases answered (`errors.txt`); of the 23 others 12 vary in `br`, 8 need the
  network, and in 3 `br` panics (DISC-301)
- Slice 52, a review of a folder's setup, clause by clause (`config.yaml`'s four layers, YAML scalars, redirects, worktrees):
  220 new cases
- Slice 61, the 69 options that had one or two cases (`thin-options.tsv`): 382 new
- Slice 62, `sync` in all its modes: 205 new
- Slice 65, the filters and sorts of `list`, `ready`, `search` and `blocked`: 280 new
- Slice 68, `show` in every form: 206 new
- Slice 69, what `update`, `create`, `close` and `comments add` answer and write: 251 new
- Slice 71, the order of `br`'s checks where joins had met two slices' checks (the 15 answered errors that differed at join-32,
  in four kinds): one kind (a schema's root page) mended in the code, and the order chosen by hand for the other three checked
  against `br`'s source
- Slice 72, labels, `reopen`, `defer`, `undefer`, `delete`: 311 new
- Slice 76, `doctor` on healthy trackers, `init`, `upgrade`, `vcs-status`: 269 new, 2 refused (DISC-069: `doctor --fix` where
  `config.yaml` or `metadata.json` can't be parsed)
- Slice 78, the last of `br`'s errors in its own words: 21 answered
- Slice 87, help, `version` and clap's texts: 635 new
- By hand, where slices met: `doctor --repair`'s refusals before a write exit with 4, as `br`; the 9 places that report a broken
  sync setup (`importing`, `syncrest`, `dbwrite`) exit with 8; `build_repair_preservation_report` calls slice 76's `prepare_flat`
  with its two new arguments (the build had refused the old call); 72's `diagnose_delete_error` takes the prefix and the file it
  simulates; `dbwrite` reads `err_json` once; slice 76's prelude of `run_doctor_repair` kept with the base's checks
- `revdoc_vcs_timeout_min` (`vcs-status --timeout-ms 25` outside a repository) left out of slice 76's cases: `br`'s own answer
  depends on whether its git probe ends within 25 ms, so it changes with the host's load. The bounds stay covered (24 refused, 1000
  answered)
- Known, for the next join: `envk_sess_pol_two_s1` (`update --status` past a session's hard capacity). Slice 78 answers it on
  its base with `br`'s `WORKFLOW_CAPACITY_EXCEEDED` and status 4, but a check of capacity that an earlier join put before it
  refuses it first, with 7
- `legacy/oracle_db.py` from slice 77, the state after a write read through each of `br`'s database layouts
- `docs/SURFACE.tsv` from `surface.py` again

### Eighteen slices of the second round: panels, damaged databases, setups, the oracle's environment, and `br`'s errors (2026-12-24)

Join-37, made on join-25 (1d386a8) in twelve joins, and checked again as one port: the spec admitted (137 modules, 15,524
declarations, 0 refused, 9,366 equations from goldens and 52 facts), `bazel build //...` exit 0, and all 21,947 cases with both
programs: 21,936 equal to `br`, 11 refused as agreed (DISC-041 7, DISC-025 3, DISC-022 1), 0 different. Of the 101 commands 95 are
now answered in all their cases (39 before), and of the 472 options 469 (438). The errors gate compares 7,033 of `br`'s errors: the
port prints 7,002 the same, and of the 6,974 that slices answered, 6,973. The one is `dmgr_alias_show_later_json` (below).

The code, the slices and the generated proofs of join-37 went in ahead of these documents, in twelve automatic commits (1ef4628
to 5692dd1, "record cold … work already in the tree") by a tool outside this project that commits the files of a working tree left
unchanged for a while. Their 235 files are join-37's, compared byte for byte with the joined tree; this entry, the documents, `cases.tsv`
and `goldens.json` complete it.

- Slice 32, panels on a terminal (`rich_rust`'s colors, panels, tables and trees): 137 new cases, and 77 older ones answered
- Slice 36, the rest of damaged databases: the 40 cases of DISC-026, and 92 new
- Slice 37, what was left: 11 refused cases answered, and 66 new
- Slice 50, `source_repo_path` of new issues in `br`'s database: 25 cases
- Slice 51, the rest of a folder's setup: 13 refused cases (12 of DISC-020, 1 of DISC-025), and 60 new
- Slices 53 and 57, what a read finds after `doctor`'s writes (91 cases) and after a merge (49)
- Slice 56, the environment that the oracle used to fix: `TZ` (local zones, from `/usr/share/zoneinfo` or a POSIX rule: DISC-068
  now holds only where no zone can be read), `COLUMNS`, `HOME`, `PATH`, `TMPDIR`, `XDG_CACHE_HOME` and `GIT_CONFIG_*`: 127 cases.
  `legacy/oracle.py` takes them (`@HOME=REL` gives a case a home of its own), and every golden was captured again with it, three
  times each
- Slice 58, smaller cases: `cases.tsv` had grown past GitHub's 100 MB for a file (140 MB at join-32). A file of a case's input
  over 4 KB is now written compressed (`zhex:`, zlib's output in hex), and `cases.tsv` is 30.6 MB, with no case renamed, added or
  dropped
- The errors of `br`, in its words, by slices that list cases and answer them (`errors.txt`): 44, conflicts (898); 48, the database
  (1,214); 49, links, comments, queries and capacity (666); 54, b-tree pages (140); 55, the schema (158); 66, the workspace (554);
  67, issues (531)
- Slices 59 and 60, reviews of the errors of writes and of wrong use: 238 and 496 new cases, of which 231 and 496 answered
- DISCREPANCIES: rows for DISC-068 (narrowed), DISC-243 (`br`'s hint for a status or type varies from run to run) and DISC-301
  (`br` panics on an environment variable that isn't UTF-8)

Made by hand at the joins, where two slices met:

- Two slices split `read_target_issues` two ways (48: a wrapper and `_err`; 36: the body into `read_target_info`): `_err` takes
  `err_json`, and the read reports a missing workspace as 48 does
- `err_json` was declared twice in `Asked` (48 and 49 each added it, beside 45's `json_err`): one field, 49's initializer
- One slice taught the database's writer the import's rule for a closed issue without a close date, and another taught the readers
  the merge's: the merge's tombstones went through the import's rule, and nine cases failed. The writer now takes the merge's
  tombstones (`populate_from_jsonl_keeping`)
- Three slices of errors each put their check first. They are now in `br`'s order: a read checks the schema's pages before its rows,
  a write a private recovery before a conflict, and `show`'s own branch runs the checks too. 15 answered errors had failed; 1 still
  does, which slice 78 mends
- Slices 66 and 67 each wrote a `diagnose_jsonl_leaf_err`, with other arguments: 66's stays, and answers the cases of both
- Where slice 56 finds no local date for `changelog --since`, it gave its plain refusal, and 8 of slice 66's answered errors failed:
  that branch runs 66's check first

**Not planted** (the owner's order).

### `br`'s errors in its own words: wrong use, writes and `issues.jsonl`, slices 46, 45 and 43 (2026-12-23)

Joined on 0cb356c, one after the other, and checked again as one port: the spec admitted (124 modules, 14,532 declarations, 0
refused, 9,084 equations from goldens and 52 facts), `bazel build //...` exit 0, and all 20,566 cases with both programs: 20,418
equal to `br`, 148 refused as agreed, 0 different. These are the first slices of the errors gate: of 6,236 errors of `br`'s that
it compares, the port prints 2,381 the same, with status, standard output and standard error, and each of the 2,086 that the three
slices answered.

- Slice 46, the errors of writes: 809 of 809, in `br`'s order of checks, with its hints, its JSON context and its statuses
- Slice 45, the errors of `issues.jsonl`: 578 of 578, the checks of `sync`'s modes, an issue not found, `sync --flush-only`'s errors,
  the preflight, `serde_json`'s parse errors, the validation of an import, and a pinned file that can't be opened
- Slice 43, wrong use: 680 of 680 and 19 new cases (`errusage_`), as clap 4.6.7 prints them (`shell/src/usage.rt`)
- At the join slice 45's `let torn_wal` stood in `run_flush_only`, whose body slice 39 had moved into `run_flush_only_ex`: the build
  stopped, and the line moved by hand

**Not planted** (the owner's order).

### Environment variables and keys that no case had named: slice 42 (2026-12-23)

Joined on 9828c7a and checked again as one port: the spec admitted (124 modules, 14,532 declarations, 0 refused, 9,084 equations
from goldens and 52 facts), `bazel build //...` exit 0, and all 20,547 cases with both programs: 20,399 equal to `br`, 148 refused as
agreed, 0 different.

- Slice 42 takes the 31 environment variables and keys of `config.yaml` that `docs/SURFACE.tsv` listed with no case. 15 now have
  cases, 192 of them, of which 189 equal `br`'s and 3 are refused (DISC-025: `update` under a `policy.yaml` with `BR_SESSION`):
  `BR_DOCTOR_STALE_LOCK_THRESHOLD_SECS`, `BR_STARTUP_CACHE_DIR`, `BR_DISABLE_READ_ONLY_FAST_OPEN`, `BR_DISABLE_PARALLEL_JSONL_EXPORT`,
  `BR_MCP_READ_SNAPSHOT`, `BR_SESSION`, `inherited_context.enabled` and `BR_INHERITED_CONTEXT`, and the keys `json`, `no-git-ops`,
  `no-push`, `hierarchy.max-depth`, `git.*`, `routing.*`, `validation.*` and `directory.*`
- 9 can't be set through `legacy/oracle.py`, which keeps the surroundings of each run fixed: `TZ`, `COLUMNS`, `XDG_CACHE_HOME`, `HOME`,
  `PATH`, `TMPDIR`, `GIT_CONFIG_SYSTEM`, `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_NOSYSTEM`. They have no case yet
- 7 act only where no case compares: `TOON_STATS` and `RUST_LOG` on stderr, `EDITOR` and `VISUAL` start an editor (DISC-042),
  `GITHUB_TOKEN` and `GH_TOKEN` serve `upgrade`, which the port refuses (DISC-062), and `COMPLETE` starts the completion of
  `clap_complete` before anything else

**Not planted** (the owner's order).

### `doctor`'s writes, and the rest of `sync`: slices 38 and 39 (2026-12-23)

Joined on a5a13d1, one after the other, and checked again as one port: the spec admitted (122 modules, 14,271 declarations, 0 refused,
8,927 equations from goldens and 52 facts), `bazel build //...` exit 0, and all 20,355 cases with both programs: 20,210 equal to `br`,
145 refused as agreed, 0 different. Of the agreed refusals the joined program answers none.

- Slice 38, `doctor`'s writes: `doctor --repair`, `doctor undo` and `doctor migrate-schema apply|recover|heal|undo`, in each output,
  on databases of each schema that they take; 163 cases. Where `br`'s answer holds a hash of its process id or a temporary folder's
  name, three runs of `br` differ, and the port refuses (DISC-138)
- Slice 39, the rest of `sync`: `--import-only --skip-invalid-records`, `--reconcile-additive` with its plan, `--flush-only --manifest`,
  `--reconcile --json`, `--witness`, `--migrate-source-repo-path`, and a three-way `--merge` with each strategy; 159 cases. A `--merge`
  on a terminal prints a panel, and the port refuses it (DISC-021)
- At the join the two slices met where no line of either did: slice 22 had given `run_flush_only` the path of the file, and slice 39
  moved its body into `run_flush_only_ex` from the older signature. The build stopped; the path is now `run_flush_only_ex`'s last
  parameter, by hand
- What each program reads after its own write: of slice 38's 163, 116 read the same, and in 47 the next `config list` or `query list`
  differs; of slice 39's 158, 154, and after 4 `sync --merge` the port refuses the next `list --json`. A slice is at work on the first
- Corrected: a5a13d1 said 8,795 equations from goldens and 24 facts. It was 8,767 and 52: 28 facts about the seeds and sizes of
  `create`'s ids were counted as neither
- `docs/SURFACE.tsv` again: of 472 options, 439 are answered in all their cases, 33 in some, and none is named by no case

**Not planted** (the owner's order).

### A folder's setup, the rare writes of `audit` and `capacity`, and a gate for what errors say: slices 22 and 35 (2026-12-23)

Joined on 249f94e, and checked again as one port: the spec admitted (118 modules, 13,923 declarations, 0 refused, 8,795 equations from
goldens and the same 24 facts), `bazel build //...` exit 0, and all 20,033 cases with both programs: 19,889 equal to `br`, 144 refused
as agreed, 0 different. Of the agreed refusals the joined program answers none.

- Slice 22, a folder's setup: `inherited_context` in `config.yaml` (DISC-015, all 8), the rules of `policy.yaml` and the five
  `close_policy` gates (DISC-025, 44 of 45), and `metadata.json` naming another file, `.beads/redirect` and linked worktrees (DISC-020,
  137 of 152). 189 refusals answered, and 72 cases of its own
- Slice 35, the rare writes: `audit record` with all its options, `audit coordination --command`, `audit label --reason`, and
  `capacity exempt`, `renew` and `revoke` in each output; 213 cases. Where `br`'s answer holds an id hashed from its process id, the
  port refuses (DISC-056)
- An error is compared as an error on both sides: the port's run goes through `legacy/oracle_port.py`, which takes its errors by the
  oracle's rule for `br`'s. And what an error says has a gate of its own, `legacy/errors_gate.py`: `br`'s errors of 6,100 cases, captured
  three times each, against the port's, byte for byte. None is the same yet. `shell/src/brerror.rt` prints them as `br` does: 4,283 of
  4,323 of `br`'s JSON errors in a survey rebuilt byte for byte by a plain-Rust copy of it; the other 40 need a wrapper that the test's
  driver lacks
- What each program reads after its own write: of the 229 writes of slices 22 and 35, 218 read the same; in 11, `br`'s next
  `list --json` has the `source_repo_path` that its database keeps, and the port's not
- `docs/SURFACE.tsv` again: of 472 options, 439 are answered in all their cases, 31 in some, and 2 are named by no case

**Not planted** (the owner's order).

### Text beyond ASCII in `query run`, and `query save` with all its options: slice 33 (2026-12-23)

Joined on d7725b9, and checked again as one port: the spec admitted (115 modules, 13,500 declarations, 0 refused, 8,646 equations from
goldens and the same 24 facts), `bazel build //...` exit 0, and all 19,748 cases with both programs: 19,418 equal to `br`, 330 refused
as agreed, 0 different. Of the agreed refusals the joined program answers none.

- `query run` folds `--status`, `--type`, `--desc-contains` and `--notes-contains` as Rust's `to_lowercase` does, beyond ASCII (`İ`,
  the final sigma, `K`), and `--title-contains` and `--sort title` as SQLite's ASCII `LIKE` and `NOCASE` do; 3 cases of DISC-114 answered.
  The 3 left are on a terminal
- `query save` with all 29 of its options, and `query run --overdue`. Its checks and its record are the core's, proved, and slice 23's
  writer stores them: one `query save`, where the two slices had one each
- What each program reads after its own write: the 106 writes of saved queries read the same after `br`'s and after the port's
- `docs/SURFACE.tsv` again: of 472 options, 429 are answered in all their cases, 28 in some, and 15 are named by no case (slices 35 and
  38 work on them)

**Not planted** (the owner's order).

### `br`'s database written, and the rare options of `doctor`, `status` and `scheduler`: slices 23 and 34 (2026-12-23)

Joined on cfb75a4, and checked again as one port: the spec admitted (114 modules, 13,285 declarations, 0 refused, 8,431 equations from
goldens and the same 24 facts), `bazel build //...` exit 0, and all 19,518 cases with both programs: 19,185 equal to `br`, 333 refused
as agreed, 0 different. Of the agreed refusals the joined program answers none.

- 23: the port writes `br`'s database where `br` writes there: a writer of SQLite's B-tree pages in the shell (`shell/src/sqlwrite.rt`),
  and the core's decisions about it proved (`DbWrite.antt`, `dbwrite.rt`, and parts of `sync` and `delete`). `sync --flush-only`,
  `--import-only`, `--merge` and `--reconcile`; `--no-auto-flush` on each command that writes; `gate report`; `query save` and
  `query delete`; `capacity exempt`, `renew` and `revoke`; `delete --hard --json`; `doctor --repair-indexes`, `doctor undo --dry-run`
  and `doctor migrate-schema heal`. No case of DISC-019, 027, 043, 052, 055, 059, 060, 064 or 070 is refused now (197 cases). What is
  left of DISC-052, 059, 060 and 070 has no case yet (docs/DISCREPANCIES.md); slices 38 and 39 work on it
- 16 older equations stated refusals that 23 answers now: their cases are left to the running program, where they pass. 151 new
  equations come from 23's and 34's goldens
- 34: `doctor --selftest` and `--bundle` with their options, as far as `br` checks them before it starts itself again: the conflicts,
  what they require, the failures before the start. The runs themselves start `br` (DISC-062) and vary from run to run, so no case
  holds one. `status` and `stats` with `--activity` and `--activity-hours`, as `git log --since` reads the hours; `scheduler --robot`.
  It also found that a `doctor` subcommand behind those options ran, where `br` refuses with status 2
- Joined by hand: 23 and 34 both changed how `doctor`'s options are read (`--repair-indexes`, and `--selftest` and `--bundle`); the
  join keeps both
- DISC-034 had no row: slice 00 wrote it in its own table, and the join didn't carry it over. It has one now
- `legacy/oracle_db.py` and `legacy/db_after_check.py`: what each program reads after its own write, `br` against the port. The cases
  compare the files after a write and leave `br`'s database out (DISC-018), so a write whose only effect is in the database passed
  every case. Of 11,764 writes that pass, 1,273 (10.8 %) leave a tracker whose next reads differ from `br`'s. Slices 40 and
  41 work on them
- `docs/SURFACE.tsv` again from `surface.py`: no option is refused in all its cases now; of 472, 407 are answered in all, 31 in some.
  README: a table of all 101 commands from it, and the Commands, Comparison and Limitations sections, which still described the port
  of e52763c, rewritten

**Not planted** (the owner's order).

### More of `br`'s database read: slice 20 (2026-12-23)

Joined on 2e32f3f, and checked again as one port: the spec admitted (111 modules, 13,044 declarations, 0 refused, the same 8,296
equations from goldens and 24 facts), `bazel build //...` exit 0, and all 19,231 cases with both programs: 18,701 equal to `br`, 530
refused as agreed, 0 different.

- Where `br` reads its database and the port had refused (DISC-022), the port reads it now in 838 of the 840 cases: unchecked and
  older schemas (13 to 18) with their checks, WAL and SHM states, an empty file, a pending merge, duplicate config keys, the four phases
  of the import's collisions, ephemeral rows, `show` from the file where an old database can't be rebuilt, `blocked_issues_cache` for
  `ready`, `blocked`, `update` and `close`, and the writes beside a database. Two cases are left: a linked database, and a write beside
  a lock that can't be written, which needs a writer of the database
- All of it is in the shell (`shell/src/dbread.rt`), with its meaning tested and not proved; the core is unchanged
- `docs/SURFACE.tsv` again from `surface.py`: of 472 options, 359 are answered in all their cases, 54 in some

**Not planted** (the owner's order).

### Ids as `br` resolves them, external dependencies, partial close, and more of YAML: slice 28 (2026-12-23)

Joined with the slices below, and checked again as one port: the spec admitted (110 modules, 13,044 declarations, 0 refused; 8,296
equations from goldens, 15 facts about DISC-068, and 9 facts about functions of the spec), `bazel build //...` exit 0, and all 19,179
cases with both programs: 17,819 equal to `br`, 1,360 refused as agreed, 0 different.

- Partial, padded and case-folded ids wherever `br` takes an id (DISC-012); lowercase `external:` dependencies in the file and in `dep add`,
  `dep remove`, `dep list` and `dep tree` (DISC-007); `close` of several ids where some are closed already or have open children
  (DISC-028); anchors, aliases and kept sequences in `config.yaml` (DISC-104); a second parent (DISC-031); the fields of wisps (DISC-009);
  ids beyond ASCII inside a file of `create --file` (DISC-058). No case of those numbers is refused now, and 18 of the 19 of DISC-029
- 84 older equations stated the refusals that slice 28 answers now: their cases are left to the running program, where they pass, and the
  slice's own 26 equations from goldens take their place
- Joined by hand: slice 28 had answered the loop goal of slice 25 in its own tree too; the join keeps the answer that the builds before
  proved, once

**Not planted** (the owner's order).

### `init`, `history` and `agents` in TOON and in a terminal: slice 31 (2026-12-23)

Joined with the slices below, and checked again as one port: the spec admitted (108 modules, 12,928 declarations, 0 refused; 8,354
equations from goldens, and 15 facts about DISC-068), `bazel build //...` exit 0, and all 19,115 cases with both programs: 17,631 equal
to `br`, 1,484 refused as agreed, 0 different. None of the 1,484 is answered by the joined program while still listed as refused.

- TOON for `init`, `history` and `agents` where `--format toon`, `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` asks for it, and their rich
  panels where stdout is a terminal (slice 31). No case of DISC-063 is refused now
- The generator of equations leaves a case that a slice answers to the running program before any of its parts, the base's own too, and
  not only where a slice owns the case: the base's model of `sync --status` lacked that `br` rebuilds an older database from its file
  (found by slice 20 in its own tree). 87 equations of the base's generators went to conform that way, where their cases pass
- Every run of every agent now uses the join's own folder for the cases, `/var/tmp/beads-rattle`: br lays its panels out with the real
  path before the wrapper hides it, and a lane's longer folder of each step had changed their widths (found by slice 31)

**Not planted** (the owner's order).

### Damaged databases, git read by the port, edge numbers and dates, every filter, and `--db`: slices 21, 25, 27, 29 and 30 (2026-12-23)

Joined with the slices below, and checked again as one port: the spec admitted (106 modules, 12,817 declarations, 0 refused; 8,363
equations from goldens, and 15 facts about DISC-068), `bazel build //...` exit 0, and all 19,037 cases with both programs: 17,541 equal
to `br`, 1,496 refused as agreed, 0 different. None of the 1,496 is answered by the joined program while still listed as refused.

- Damaged databases and the files beside them (slice 21): 170 of the 209 cases of DISC-026 are answered as `br` answers them. The 39 left
  depend on how SQLite reacts to corrupt pages and indexes, and keep their number
- `.git` read by the port itself (slice 25), since Rattle can't start a program: `recent_activity` of `stats` and `status`, `orphans`,
  `changelog --since-tag` and `--since-commit`, and `vcs-status` beside a repository. Loose objects and packs (both kinds of delta), SHA-1
  and SHA-256, loose and packed refs, `gitdir:` files, alternates, the index in versions 2 to 4, ignore and attribute files. No case of
  DISC-047 or 050 is refused now
- Edge numbers and dates (slice 27): dates as `chrono` reads them (DISC-004), comment numbers over all of `i64` (DISC-014, 011), floats
  of a dependency's `metadata` to the last bit of `f64` (DISC-010), nesting beyond 126 (DISC-002), a comment's `revision` (DISC-006),
  `ready` at the edges of the clock (DISC-030), rings of more than 500 issues (DISC-032), and `--agent-context` numbers (DISC-057). No case
  of those numbers is refused now
- Every option of filtering, sorting, offset, fields and brief output of `list`, `search`, `ready`, `blocked`, `count` and `stale`, in
  JSON, TOON, text and CSV (slice 29), and `--db PATH` for every command, reads and writes (slice 30): both were refused under DISC-024
- Found at the join, and joined by hand:
  - under `--db`, `orphans` and `changelog --since-tag`/`--since-commit` now read git beside the target's file, and not beside a
    `.beads` of the working folder. Slices 25 and 30 had changed the same lines, each without the other
  - slice 27 made the spec's date parser, an `abbrev`, much larger. A loop of slice 25 (the rows of `sync` in a commit, a date in each),
    proved in its own tree, then failed at the join's build. Its goal is answered by hand in `proofs/GitRead.antt`, from the facts of the
    calls, with no contract changed

**Not planted** (the owner's order).

### Text beyond ASCII, and the format variables for the other commands: slices 26 and 19 (2026-12-23)

Joined with the slices below, and checked again as one port: the spec admitted (97 modules, 12,009 declarations, 0 refused; 7,893 equations
from goldens), `bazel build //...` exit 0, and all 18,360 cases with both programs: 16,648 equal to `br`, 1,712 refused as agreed, 0 different.

- Text beyond ASCII as `br` takes it (slice 26): Unicode 17.0's small letters for statuses, types, the kinds of a dependency and the
  checklist of acceptance; `regex-syntax`'s simple case folding for `search`; `unicode-width` 0.2.2 for the wrap of `show` and the cut of
  titles in `blocked --wrap` and `coordination status`; `\u0000` and lone surrogates in the JSON scanner; spaces around `external_ref`;
  partial and spaced ids for `ready --parent`/`--epic`. All 89 cases of DISC-003, 005, 008, 013, 016, 033, 036, 038, 039, 040 and 110 are
  answered: no case of those numbers is refused now
- `BR_OUTPUT_FORMAT` and `TOON_DEFAULT_FORMAT` for `create`, `where`, `version`, `info`, `config`, `gate`, `epic`, `lint`, `orphans`,
  `changelog`, `vcs-status`, `label` and `defer` (slice 19): 23 older refusals answered (DISC-021, 041, 044, 049, 051 in part). What is
  left of those numbers is the terminal's colored panels
- The generator now leaves to the running program every older case that another slice answers, not only those whose format a variable
  chooses: 26 equations of older owners went to conform that way, where their cases pass

**Not planted** (the owner's order).

### TOON for the other reads, and `doctor` beside a database: slices 18 and 24 (2026-12-23)

The first two slices of a second round, which works on what the port still refused, by number. Joined with the seventeen slices below,
and checked again as one port: the spec admitted (93 modules, 11,780 declarations, 0 refused; 7,783 equations from goldens), `bazel build
//...` exit 0, and all 18,172 cases with both programs: 16,348 equal to `br`, 1,824 refused as agreed, 0 different.

- TOON where `--format toon`, `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` asks for it, and JSON where a variable asks for JSON, for `dep list`,
  `dep tree`, `graph`, `stats`, `count`, `stale`, `coordination`, `scheduler`, `capacity list`, `audit`, `query`, and `show` without an id;
  the options of slice 03 with TOON for `list`, `search`, `ready` and `blocked`. 31 older refusals are answered (DISC-045, 048, 054, 114 and
  024 in part). The rich panels of a terminal stay refused
- `doctor` and `doctor --quick` beside an existing `beads.db`, read without writing (S43.4); `doctor --robot-triage`, `doctor
  --git-runtime-files` (the index of git, read), `doctor migrate-schema plan`, and `doctor explain` inside a workspace (S43.1 to S43.5). 9
  older refusals answered (DISC-065 and 069 in part)
- Found at the join: slice 14's equations for `doctor explain` had modelled the old refusal inside a workspace; they now leave those two
  cases to the running program, where they pass. Every older refusal that another slice answers is now left so (`vectors.py`), since the
  owner's generator never saw it answered

**Not planted** (the owner's order).

### `init`, `history`, `agents`, `upgrade --help`, `completions`: slice 13 (2026-12-22)

Joined with the sixteen slices below, and checked again as one port: the spec admitted (90 modules, 11,604 declarations, 0 refused; 7,691
equations from goldens), `bazel build //...` exit 0, and all 18,011 cases with both programs: 16,147 equal to `br`, 1,864 refused as agreed,
0 different. All seventeen slices of the fleet are in.

- `init` (`--prefix`, `--force`, `--backend`): the folder and its files as `br` makes them. It doesn't make `beads.db`, and refuses
  `BEADS_DIR`, `BEADS_CACHE_DIR` and a linked `.beads`: DISC-061
- `history list`, `history diff`, `history restore`, `history prune`, with the folder of backups that `br` keeps
- `agents` (`--add`, `--remove`, `--update`, `--check`, `--dry-run`, `--force`): the search for `AGENTS.md` or `CLAUDE.md` upwards to the
  project's root, and the block that `br` writes into it
- `completions` for each shell that `br` knows
- `upgrade` asks GitHub over HTTPS in every mode, which Rattle's library can't: DISC-062. TOON and a terminal for `init`, `history` and
  `agents`: DISC-063
- Found at the join: the first capture of slice 13 ran under a folder with a `.git` above it, and `br agents` took that folder as the
  project's root. All 266 cases were captured again under one with no project above it (golden-capture `--gone`, with the reason). And the
  equations of 05 and 06 now leave to the running program the cases where `BR_OUTPUT_FORMAT` chooses the format, as the other slices do:
  since slice 16 those are answered, and their `vectors.py` took the format from the arguments alone

**Not planted** (the owner's order).

### TOON for every read, `capabilities`, `schema`, `robot-docs`, `query`, and `doctor` without writing: slices 14, 15 and 16 (2026-12-22)

Joined with the thirteen slices below, and checked again as one port: the spec admitted (85 modules, 11,209 declarations, 0 refused; 7,509
equations from goldens), `bazel build //...` exit 0, and all 17,745 cases with both programs: 15,894 equal to `br`, 1,851 refused as agreed,
0 different.

- **TOON** (slice 16): `--format toon`, `--stats`, `BR_OUTPUT_FORMAT` and `TOON_DEFAULT_FORMAT` for the reads of the port's first
  commands, as `br` writes it, with its own streamed form for `list`. Since the variables now count for the shared path, 30 inputs that
  other slices had agreed to refuse are answered, each equal to `br`'s golden: TOON for `show`, `comments`, `dep cycles`, `list`, `ready`,
  `blocked`, `search` and `create --dry-run`, and `BR_OUTPUT_FORMAT=json` for `gate`, `epic`, `dep import`, `lint`, `orphans`,
  `changelog`, `vcs-status`, `label`, `q`, `defer` and `delete`. They are listed in `slices/16-toon/answered.txt`
- `capabilities`, `schema`, `robot-docs`, `query run`, `query list`, `doctor capabilities`, `doctor robot-docs`, `doctor explain --list`
  (slice 14). `query save` and `query delete` write to the database alone: DISC-064. `doctor explain` of a finding runs the live checks:
  DISC-065. TOON or a terminal for `query`: DISC-114
- `doctor`, `doctor --quick`, `doctor health`, `doctor ls`, `doctor migrate-schema plan` with `--no-db` (slice 15). Beside an existing
  database, and the checks of git's files: DISC-069. Everything that writes the database or files (`--repair`, `undo`, `migrate-schema
  apply|recover|heal|undo`): DISC-070
- Found by the join's gates and mended in it: slices 01 and 02 refused TOON before slice 16's writers, which answer it, were asked. Both now
  hand it on

**Not planted**: none of the three ran wrong cores or shells; wrong specs 14 26, all caught; 15 and 16 none.

### The swarm's commands, and the other options of `update` and `create`: slices 10 and 11 (2026-12-22)

Joined with the eleven slices below, and checked again as one port: the spec admitted (78 modules, 10,190 declarations, 0 refused; 7,017
equations from goldens), `bazel build //...` exit 0, and all 17,049 cases with both programs: 15,173 equal to `br`, 1,876 refused as agreed,
0 different. The 466 new cases were captured in the joined tree, each three times with equal results.

- `coordination status`, `scheduler`, `capacity exemptions`, `capacity exempt`, `capacity renew`, `capacity revoke`, `audit log`,
  `audit summary`, `audit record`, `audit coordination`, `audit label` (slice 10). Where `br` writes only to tables of its database that
  never reach the file, or answers with an id made from its process id, the port refuses: DISC-055, DISC-056. TOON and the panels for a
  terminal: DISC-054. Titles beyond the table of widths that the port has: DISC-110
- `update --type`, `-t`, `--due`, `--defer`, `--estimate`, `--parent`, `--external-ref`, `--source-repo`, `--source-repo-path`,
  `--agent-context`, and `create --due`, `--defer`, `--ephemeral`, `--agent-context`, `--dry-run`, `--file` (slice 11), which were refused
  under DISC-024. Dates without a zone are read in UTC alone, and refused where the time zone is another (DISC-068); seven facts in
  `VectorsChanging.antt` say so, and are no goldens. A float or a YAML anchor in `--agent-context`: DISC-057. Names matched only by Unicode
  case folding in `create --file`: DISC-058
- The join needed the same three mends as before, by hand: one `mod zone;` for the four slices that use it, slice 02's `--fields` with
  JSON, and its agreed refusal that the joined port answers

**Not planted**: neither slice ran its wrong cores or shells (the owner's order). Wrong specs: 10 43, 11 45, all caught.

### Text output, the options of the reads, settings, gates, links, figures, lint, labels, the modes of `sync`, and help: eleven slices of a fleet (2026-12-22)

Eleven slices, written by a fleet of agents, each from cases to proved code in a tree of its own (`slices/`), then joined and checked again
as one port: the spec admitted (72 modules, 9,285 declarations, 0 refused; 6,637 equations from goldens), `bazel build //...` exit 0, and
all 16,583 cases with both programs: 14,719 equal to `br`, 1,864 refused as agreed, 0 different. The slices' own cases were captured
again in the joined tree, each three times with equal results.

- **Text and CSV**, which the port refused for all reads (DISC-024): `show`, `comments`, `comments list` and `dep cycles` (slice 01), and
  `list`, `ready`, `search` and `blocked` (02), with `--long`, `--pretty`, the width of wrapped text and the format variables
- The options of those reads (03): `--assignee`, `--unassigned`, `--sort`, `--label`, `--title-contains`, `--fields` and the others
- Where the tracker is and its settings (04): `where`, `config get`, `config list`, `config set`, `info`, `version`
- `gate report`, `gate list`, `epic status` (05)
- `dep list`, `dep tree` (also `--format mermaid`), `dep import`, `graph` (also `--dot`) (06)
- `stats`, `count`, `status`, `stale`, with the `--by-…` options (07), where they need no other program
- `lint`, whose status for findings is an answer, and `vcs-status`, `changelog`, `orphans` where they need no other program (08). Five
  facts in `VectorsLint.antt` are about the port's own refusal of a date without a zone outside UTC (DISC-068), and are no goldens
- `label add`, `label remove`, `label list`, `delete`, `q`, `defer`, `undefer` (09)
- The modes of `sync` that were refused: `--import-only`, `--merge`, `--dry-run`, `--force`, `--reconcile-additive` (12)
- `--help`, `-h`, `help …`, `--version` and `-V` for every command (17), which was DISC-023
- New differences, proposed and not yet agreed, in `docs/DISCREPANCIES.md`: DISC-035 to DISC-045, DISC-047 to DISC-052, DISC-059,
  DISC-060 and DISC-104

The join's gates found two faults, mended in the join: slice 02 refused `list --json --fields` ahead of slice 03, which answers it; and
slices 08 and 09 each declared the module `zone`.

**Not all planted.** On the owner's order the fleet stopped planting wrong versions, to port the rest at once. Wrong specs, all caught:
01 36, 02 45, 03 43, 04 40, 05 42, 06 29, 08 42, 12 16, 17 21; 07 and 09 none. Wrong cores and shells were planted only by 01 (8 and 11),
02 (8 cores), 04 (8 cores), 05 (18 shells) and 17 (7 cores), all caught. The other lists are written and not run. Until they are, a hole
in those slices' code or shells is ruled out by the proofs and the cases alone. The wrong versions of the slices before were not run again
on the joined code either.

### `dep add`, `dep remove`, `reopen`, and `update` for labels and checklists (2026-12-22)

Three answers of the version before were wrong, and are mended:

- **An argument that isn't UTF-8 ended every command with a signal (status 132)**, before it did anything. It is wrong use now (2), as in
  `br`, or a path that isn't there (S1.10). No case had had one
- `comments A list B` is `comments list B`, as for `br`. It ended with 2
- `sync --expect-plan-sha256 X --dry-run` is refused with 7, and not as wrong use: `br`'s parser doesn't ask for an option beside one that
  excludes it. This one and the last came out of random command lines, read by the port and by `br`'s own parser. 13,719 more of them for
  the commands here: none differs

And the slice:

- `dep add` and `dep remove` (S18), with a kind, metadata and the check for a ring. **`br` looks only 500 links far for one**: it writes a link that
  closes a longer ring, and `dep cycles` finds it afterwards. The port refuses it (DISC-032). An issue with two parents: DISC-031
- `reopen` (S19), with a reason
- `update --check-acceptance`, `--uncheck-acceptance` and `--add-acceptance` (S14.15), by number or by text. A text beyond ASCII is refused
  (DISC-033)
- `update --add-label`, `--remove-label` and `--set-labels` (S14.16). Labels that come and go in one command leave the issue as it was, but for
  `updated_at`, which `br` moves too
- 13,729 cases, 2,387 of them new; 690 planted bugs in the spec, 367 in the core and 987 in the shell

### `create`, `update`, `close`, and `sync` where nothing is to be written (2026-12-22)

Three answers of the port as it was published before were wrong, and are mended:

- **`comments add` wrote the fraction of the second into the date of the new comment, where `br` writes the whole second.** Every real
  call did. No golden showed it, since the oracle's clock always stood at a whole second. It takes a fraction now (`@clock=`), and so
  do the generators. By the same fault `ready` took the wrong second in the last half thousandth of one
- **Beside a database of an old schema whose WAL is only its header, and without the index of a WAL, the port answered where `br` fails**
  in every command. 14 of 151 real databases are so. `store_check.py` found them; none of the made databases was
- A line of `config.yaml` with a tab alone, between a key and its list, was read otherwise than `br` reads it. None of 443 real files
  has one

Three faults were found after the gates of this slice, and it was published with them. The slice above mends them:

- An argument that isn't UTF-8 ends every command with a signal (status 132), before it does anything. `br` ends with 2, or takes it, if
  it is a path
- `comments A list B` ends with 2, where `br` answers for B
- `sync --expect-plan-sha256 X --dry-run` ends with 2, where `br` fails with 4

And the slice:

- `create`, with 21 of its 27 options (S17). The id is `br`'s: the first digits of a SHA-256 of title, description, creator and time, as
  many as the number of issues asks for. Refused are `--dry-run`, `--ephemeral`, `--due`, `--defer`, `--agent-context` and `--file`
  (DISC-024), and what `br` would write in a form that it can't read again, or never write to the file (DISC-029)
- A `close` or a `create` beside an issue that only `br`'s database has is refused where that issue could count (S13.3.11)
- Clause S13.3.7 was wrong: a setting that is there twice isn't one that can't be used

- `update` with every option that agents use often but those for labels and acceptance criteria one by one: status, priority, title,
  assignee, owner, the long texts, `--append-notes`, `--claim`, `--transition-comment`, `--if-unchanged` and `--force` (S14)
- `close`, with `--reason`, `--force`, `--session`, `--transition-comment` and `--suggest-next` (S16). It closes all the issues that it is
  asked for, or none: **where `br` can close only some, its change stays in its database alone**, and `issues.jsonl` says `open` until
  another command writes it (DISC-028). A commit of the file right after loses the close
- `sync --status`, and `sync --flush-only` where nothing is to be written (S15). An export of what only the database has is refused
  (DISC-027)
- **Where `issues.jsonl` is a named pipe every command of the port had waited without end**, a write with its locks held. `br` refuses at
  once, and so does the port now
- An `update` that starts an issue, and a `close`, ask `br`'s table of who waits, which can be out of date. The port refuses where the
  table says something else than the file (S13.3.5). A read had asked only for issues that aren't done, and `br` believes such a
  row of a closed issue too
- `deleted_by` and `delete_reason` go away with a new status only beside a `deleted_at`. The draft had dropped them always. Three
  thousand random writes hadn't noticed, since the generator set the three together. It makes each alone now
- `random_cases.py` makes `close` commands too, half as many as `update`. The table of the surface has the three commands
- The oracle can give a file an old date (`old:`) or another group (`group:`), names the lock of `beads.base.jsonl`, and passes on what a
  `close` printed that closed only some. All goldens were captured again, and the 6,467 earlier ones stayed equal
- What the port leaves behind where it refuses was compared by nothing: a refusal that is agreed counted as one, whatever it had written.
  Measured on all of them it was nothing but lock files, and `conform.sh` asks for that now (`--refusal-leaves`)
- 11,342 cases in all, 4,875 of them new; 487 planted bugs in the spec, 255 in the core and 920 in the shell

### What stands beside the file (2026-12-20)

- A trace of every file that `br` opens, command by command, showed four that the port had never read: `.beads/policy.yaml`,
  `.beads/routes.jsonl`, `mayor/town.json` in the folders above, and `.beads` itself there. With a policy that names more ready
  statuses, **`ready` had left issues out without a word**. The port refuses such rules now (S13.5, DISC-025). To follow a policy is
  a slice to come
- `.beads` is found in the folders above, as `br` finds it, and a tracker without `issues.jsonl` has no issues (S13.4)
- Symbolic links: `br` refuses one at `.beads`, `issues.jsonl`, `.write.lock` and the database. The port had followed each,
  and **`comments add` wrote where they led**. It refuses them, with the locks that `br` leaves (S13.6, DISC-020, DISC-022)
- `corpus_check.py` takes the files beside the issues along, and asks `ready` and `blocked` too
- The oracle makes links and sets modes, gives a case that brings files a folder of its own, and stops if a tracker is above its
  cases: one there had answered three of the new ones. The goldens were captured again in three orders, and all 1,499 earlier
  ones stayed equal byte for byte
- 156 cases of the folder (`setup_*`, `add_setup_*`, `db_*_link`), and 32 planted bugs in the shell for them
- One of all 197 planted bugs in the shell survived, and what it led to was larger: `br` fails where it can't write in `.beads/`, or
  can't open a lock or a file of its database, **also for a read**. There the port had answered, or written. It asks now for each
  file what `br` opens, and how (S13.7). `ready` and `blocked` fail there too, as `br` does without `--no-db`
- The oracle fills in the hash of the folder's path where a case names a lock with `<path-hash>`, so that a case can put anything
  in a lock's place. The goldens were captured again, and all 1,655 earlier ones stayed equal byte for byte
- 197 more cases (`*_lock_*`, `*_mode_*`, `add_db_*_no_db`, `add_wisps_*`, `dep_twice_bad_*`), and 25 more planted bugs in the shell
- That rule was written from the cases at hand, and they changed only modes and links. A table of every file that `br` opens, makes or
  renames, for each way of asking, showed what they left out: the port answered, and with `comments add` wrote, beside a WAL, an
  index, a certificate or a page of the database that stops `br`, and beside what a deleted database had left. S13.7 is written from
  that table now, and the reader checks each part of the database that the command reads. Where `br` goes on beside such
  damage, the port refuses (DISC-026)
- 1,539 more cases for it (`setup_*`, `add_setup_*`, `db_*`, `add_db_*`), 3,388 in all. They name their databases by a checksum
  (`stored:`) and change bytes in them. All 1,849 earlier goldens kept their output, errors, status and files
- 128 more planted bugs in the shell, 350 in all
- `store_check.py` writes, too, on copies of the real databases: `comments add` by `br` and by the port, with and without `--no-db`
- **A database with the file's hash could still answer otherwise.** `br`'s import compares rows without their dates, path and
  comment numbers, and keeps its own row where it isn't older, without a flag. Such a database printed its own dates and
  comment numbers, and its counter numbered a new comment above the file's. Two of 27 real databases that a write takes had
  renumbered comments. The reader compares the dates, the comments with their numbers, and for a write the counter (S13.3,
  DISC-022), and reads both forms of date that `br` writes, and a comment's number where `br`'s engine writes it into the record
- Named pipes beside the database: the oracle makes them (`fifo:`). The port had **waited without end** at three, where `br`
  reads one as empty, refused at a journal beside a database where `br` answers, and answered at two where `br` fails. Its
  reader opens without waiting now, and where `br` itself waits without end the port refuses (S13.7.3, S13.7.7). Beside a
  certificate that is a named pipe, where the WAL has changes, `br` ends with 0 in some runs and with 7 in others: no golden
  holds that, and the port refuses there too. The goldens were captured again, and all 3,454 earlier ones stayed equal byte
  for byte
- The last three survivors of the planted bugs each got the case that decides: a stored WAL frame's sum alone, a schema cell
  placed in its page's header, and a named pipe at the journal of a database that is gone
- Once the reader compared dates, the cases of three flags were refused for that reason too, and planted bugs that ignored the
  flags survived. Each flag now has a database where it alone decides. **A change that `br` makes in the second of an issue's
  dates leaves the dates as they were**: then only the row of `dirty_issues` tells of it, and `br` prints its own title. For
  `needs_flush` and `jsonl_unimported_source`, which `br` sets only beside another difference, SQL sets them alone
- `legacy/databases/make.py` stops where the clock's library is missing: the loader skips it with a warning, and `br` had run on
  the real clock
- The page rule had the same blind spot. The reader walks `issues` and `comments` whole and stops at any row that isn't one,
  so their place in the list of trees that a read needs whole decided nothing: both left it, and the planted bug of `comments`
  went with its entry. `metadata` stays, as its reader passes over a row without a key; it got its case, a cell placed among
  the places of the cells, where `br` fails
- 161 more cases, 3,549 in all, and 25 more planted bugs in the shell, 375 in all
- **The schema of the database was read as a parser of `CREATE TABLE` understood it, and `br`'s engine reads all of it.** With one
  letter changed in any text or name there, `br` failed in 1,561 of 1,800 trials, and the port answered in each of them. The
  parser is gone. The reader knows each row of the schema by a digest, in every text that `br`'s versions left on 90 real
  databases (162 rows for 73 tables and indexes), and wants all of them, each once, with a first page of its own
- A read had needed the trees that seven commands seemed to need. Beside a damaged index of the comments `br show` leaves them out,
  with status 0. A read needs every tree whole now, each page in one tree alone, and each record of the size that it says
- **`list` and `ready` had taken 19 to 30 seconds on a tracker of 29 MB** whose database holds the file: for each issue the reader
  looked for its line from the top of the file, twice. It goes through the lines once, in 0.7 seconds. The answers had been
  right all along, so no gate had noticed. `all_said`, a function of the core that had no contract, went with it
- An index or a trigger of somebody else's in the database stops the port now, also with `--no-db`, where `br` goes on: 15 goldens
  that the port had answered are agreed refusals since (DISC-026)
- `store_check.py` asks SQLite whether a database is whole, compares its schema with that of a new one, and looks at 8 trackers at
  a time
- 61 more cases, 3,610 in all, 415 of them agreed refusals; 378 planted bugs in the shell
- A random write found a refusal that no page named: `metadata` that isn't JSON in a dependency that is there twice, where `br` drops
  one before it looks (DISC-010)
- **A clause of the proved spec was wrong.** S12.8 left an empty `bypass_reason` and an empty `policy_gates_fired` out of the line that
  a write exports, and `br` prints both, but for null. The spec, the code and the planted bugs agreed with each other, and no golden
  had asked. A case of the database did. Clause, spec, code and bugs are corrected behind new goldens
- The field table and the random files had asked the reading commands alone. They write now, too (`WRITES=1`), with the files that a
  write leaves, and the table goes over each field a second time on an issue where `bypassed_policy` is set, as others wait for it
- **A value that somebody changed in `br`'s database, with `sqlite3` say, sets no flag, and `br` prints it. The port had answered from
  the file.** It reads every column of `issues`, `labels`, `dependencies` and `comments` now, prints each row as an export would,
  and compares it with the file's line; also the links' order, the table of who waits, the reasons of a policy, the hash
  of each line, and that each index has the rows of its table (S13.3)
- An `issue_prefix` that `br` can't use fails each of its commands, and so does a whole number from 2^64 to 2^128 - 1 anywhere in
  its configuration. The port had answered beside both (S13.1.1, DISC-020)
- **Beside a database whose schema is older than version 13, the port reads now**, as `br` makes a new one from the file there, or goes on
  without it: `list` answers on 48 of 134 real trackers, and had on 21. The schema has to be one that `br`'s engine
  can read: known rows, or a plain index more, that fit each other (S13.3.9)
- A database that an older `br` left without its hashes of lines takes a comment where each link has its issue, and is refused
  elsewhere, as `br` then writes each line anew, or none (S13.3.6)
- Refused writes leave the locks that `br` leaves, also beside a whole database, and counts below 0 are read
- `store_check.py` asks all ten questions of each real database, and compares each answer with `br`'s
- 888 more cases, 4,498 in all, 626 of them agreed refusals; 160 more planted bugs in the shell, 538 in all, and 4 more in the
  spec, 216 in all
- **`comments add` had read the file with the plain reader of the spec, and looked each link's target up in a list of all ids.** It
  uses the fast reader, the index of the ids and the starts of the lines now, under the same contract, as the other commands do. With
  `--no-db` on a tracker of 7,900 issues and 83 MB it takes 3.1 to 3.6 seconds (`beads.o3`: 2.4 to 2.8), where `br` takes 24.5 to
  24.9 in the same run, with the same answer and the same file
- `legacy/yamldiff` makes numbers at the limits of 64 and 128 bits, and prefixes that `br` can't use. With the rule for long numbers
  taken out it counts 5,546 dangers in 400,000 files, and with it none
- **A read beside a database that isn't what the file says is answered now.** The port had refused there, on more than half of the real
  trackers. It reads the rows, puts the lines of a changed file into them as `br`'s import does, writes nothing, and answers from
  the result (`shell/src/store/merge.rt`, S13.3.10). It refuses where it can't tell: where a line falls on the row of another id, and
  where a row is something that the core reads otherwise (S13.3.10.4). A write still needs the two to say the same
- **A wrong answer is mended**: `br` prints the comments that it made itself before all others of their day, also before earlier ones, as
  its database has the dates of the two in different forms. The port had sorted them by time. The shell gives the core the numbers of
  those comments now, and the order is in the spec (S6.4)
- **Two more wrong answers beside a changed file.** One real tracker showed the first: the two files that guard the database were open to
  the group there, and the database wasn't. `br` imports nothing before a read then, and answers from the rows as they are (S13.3.8).
  The second came from asking each odd state of the folder again beside a file that has changed: an import is a write to the
  database, and `br` fails where a lock, a mode, the WAL, its certificate or a page stops that. In 31 states the port had answered, as the
  read alone would (S13.3.10.1). Before, all cases of such states had a file that was equal to the database. 525 more cases
- All 624 wrong shells on this code: one survived, which takes two comments of different hours for the same. The case for it had
  moved the comment by a fraction of a second, too, and the rule about that caught it. Five more cases, 5,578 in all
- `merge_check.py` has `br` make and use a database, changes the file at random, and asks both programs
- **A comment beside a file that has changed is written now**, where `br`'s import leaves each row as its line says it: then `br` writes
  the one line anew, and so does the port (S13.3.11). It had refused each such write. And beside a database below version 13, of which
  `br` makes a new one, `comments add` and `show` answer if the file has each of the old issues (`shell/src/store/old.rt`, S13.3.9)
- Three wrong answers of that code were found before it was committed, by random pairs and what they led to, while every golden passed.
  Beside an old database `br` compares its dates with those that the lines say, and the port had taken those that an import stores,
  which are never before `created_at`. The same lines in another order are another file, which `br` imports, and beside a link to
  nobody it then writes every line anew. With `jsonl_unimported_source` it does so for the same bytes, too. The pairs that were refused
  for no reason showed a fourth fault: in an old database only an id and a label can't be blank, and the port had asked that of each
  text that has to be there. Each has its goldens and its planted bugs now
- A refused write leaves the locks that `br` leaves: two where it fails while it imports, three where it fails later, and the file's
  lock with `--no-db` where there is no file. Beside a named pipe as the certificate `br` ends with 0 in some runs and with 7 in others,
  so the port refuses there, and the two goldens that held an answer are gone
- The file is hashed once, and its lines are read on eight threads
- `merge_check.py` writes, too, and gives one database in seven an older version. `store_check.py` keeps a copy only where something is
  wrong: they had taken 20 GB in each run
- 891 more cases, 6,467 in all, 792 of them agreed refusals; 79 more planted bugs in the shell and 2 fewer, 701 in all

### The command line as `br` reads it (2026-12-20)

- `shell/src/line.rt` reads the line as clap 4.6.7 does with `br`'s arguments: `--x=v`, `-sv`, `-s=v`, clusters such as
  `-as open`, the global options before the command or after it, `--`, the aliases `comment` and `rm`, `help` and its words,
  options given twice, values that begin with `-`, and each option's parser. The shell had read one spelling of each option
  and called every other wrong use: of 60 draft cases on commands it answered, 45 differed (S1.1)
- What changes nothing beside JSON is taken: `--wrap`, `--no-wrap`, `--stats`, `--long`, `--pretty`, `--tree`, `--detailed`,
  `-v`, `--no-color`, and `--actor` and `--lock-timeout` on a read. `--robot` and `--format json` are `--json`, and win over
  `--format text`. With `-q` and text or CSV the port finds the answer and prints nothing, as `br` does (S1.9)
- `--no-auto-import` and `--allow-stale` are taken: where the port answers, `br`'s database holds the file (S13.3)
- `br`'s help, its version, its other formats, and its commands and options that aren't ported are refused with 7 (DISC-023,
  DISC-024)
- The oracle finds the command as clap does, past global options and through aliases, so `comment add` and
  `--json comments add` show what they wrote. It takes status 5 of `dep cycles` as an answer in each format, also in text and
  with `-q`, unless `br` reports an error: it ends with 5 too where a file has an issue that depends on itself. Three
  repins, and all 1,225 earlier goldens stayed equal byte for byte
- 274 cases of the line (`cli_*`, `add_` forms, `db_*_no_import`, `db_*_stale`, `cycles_self`), 33 planted bugs in the
  shell for it

### The reader: an id has 105 bytes at most (2026-12-20)

- `br`'s import refuses an id longer than 105 bytes. The reader bounded the prefix (64) and the name (40), and read an id that
  numbers behind dots took past 105, so every command answered where `br` refuses the file. S2.7 and `is_id` have the bound now,
  with four cases at its edge (`id_length_105`, `id_bad_length_106`, `id_children_105`, `id_bad_children_107`), three wrong specs
  and two wrong programs. A draft of `update`'s cases found it: a record for each rule of `br`'s validator, with `show` beside each
- Three cases for a planted shell bug that survived, `shell_setup_actor_empty_value`: its case wrote `actor:`, which an earlier
  check refuses, so none reached the empty value (`add_setup_actor_list_spaced`, `_comment_only`, `_spaced_empty`, DISC-020)

### `comments add`, the first command that writes (2026-12-20)

- The spec: the export line, the line put in its place, the number of the new comment, the author, and `--no-db` (S12 of
  `docs/SPEC.md`, `beads_rattle/specs/Write.antt`), with 144 write cases and 28 wrong specs
- The code, `beads_rattle/src/write.rt`, proved equal to the spec
- The shell of the write: the locks, the history and its budget, the new file and `last-touched` (`shell/src/write.rt`)
- What `br` reads besides the file and the arguments: its configuration in four layers, `metadata.json`, the variables, a
  terminal, a redirect and a git worktree's main checkout. The port refuses where they change the answer (DISC-020,
  DISC-021, `shell/src/setup.rt`), before `.write.lock` or holding it, as `br` fails. Its YAML reader is compared with
  `br`'s library on 4 million made-up files, 4 million actors and the 230 real files (`legacy/yamldiff`)
- `br`'s database: the shell reads `dirty_issues`, `metadata` and `issues` from the SQLite file and its WAL, and refuses
  where the database may hold what the file doesn't: changes not written out, another hash, a row that isn't an issue of
  the file, and for a read a row whose folder, which `br` prints and its export leaves out, isn't its line's (DISC-022,
  `shell/src/store.rt`). 30 cases bring databases that `br` made (`legacy/databases`; `make.py` keeps those it made and
  adds the missing). `store_check.py` compares the decision with SQLite, and with `br` on copies of the real databases.
  The rule compares each row with the file: "a row with a folder" refused where both print the same one, and let through
  a folder that `br`'s import skipped; a count of rows against lines let through an expired tombstone's row
- `show --no-db` is refused with status 7, as every agreed difference, and no longer as wrong use (2). conform checks the
  status (`--refusal 7`)
- The oracle: variables as bytes, files anywhere in the folder and in a home of the call's own, `gz:` for binary files, a
  terminal, the files after a write in every store folder, and a panic of `br` as a refusal
- The surface of `br` 0.7.6 walked from its help, with 30 days of use (`docs/SURFACE.tsv`)
- `goldens.json` names `br` by its file's name, and no longer by the path on the host that captured it: the capture tool
  stopped writing paths outside the port's folder

### `search` (2026-12-20)

- The spec of what is found (S4.11), and its code, proved equal to it
- DISC-017: on large trackers `br search` loses some issues, through a bug in its SQL engine. The port doesn't

### `comments` and `dep cycles` (2026-12-19)

- Comments with their numbers (S5.6, S5.10), and cycles of dependencies (S4.10), proved equal to their spec

### `show` and `list` (2026-12-19)

- The record of an issue, its relations, rollup and checklist (S4.5 to S4.7, S5), and `list` with its filters (S4.8, S4.9)
- A fast `list` under the same contract

### `ready` and `blocked` (2026-12-19)

- Goldens, and a spec checked against them, then the code, proved equal to the spec for every input
- Wrong specs, programs and shells, all caught
- Fast versions under the same contracts: runs of bytes, sets, an index, and threads, with twelve wrong versions of them
- Parity on random files and on real trackers, and times against `br` (`docs/REPORT.md`)
