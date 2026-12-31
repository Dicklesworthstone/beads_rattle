# Slice 99-other-schemas: notes

## What was wrong

One pair of `merge_check.py` had an empty database of schema 12 without `issues.jsonl`. The port made it anew, and `br` refuses each write there. Asking every command beside such states
(4 older schemas, a newer one, with and without issues, with and without a file) found more.

- Commands that open the database made an emptied older one anew, or answered as if there was none (S119.1). `init --force` replaced it.
- Reads beside a database of a newer schema answered from the file, and writes changed the file beside it (S119.5). `br` refuses all of them.
- `sync --import-only --force`, `--rebuild` and `doctor migrate-schema heal` replaced the database and kept nothing of the old one (S119.6). What only it held, a change that was never exported
  or the history in `events`, was gone. `br` moves it to `.beads/.br_recovery`. No golden shows that, as the oracle leaves this folder out. The cases found it by the one refusal in which the
  folder has a part.
- A refusal at the start left no lock file of `issues.jsonl`, and after a first fix left one where `br` doesn't. `br` takes that lock only once it knows that there is a file.

## How the port keeps the old database

`br` moves the database and its side files, makes an empty one, and imports into it: if the machine stops in between, the tracker has no database, or half of one, and the old one lies in
`.br_recovery`. The port gives the old files a second name there, or a copy where the engine wants a file with one name only, and then puts the finished new database in the old one's place in one
step. So there is a whole database at each moment. The names and the contents of the kept files are the same as `br`'s, but `br` leaves more: copies that its own compaction makes
(`….vacuum-PID-STAMP.bak`), which hold nothing that the new database hasn't.

## What is tested, and what isn't proved

- The 322 cases against `br` 0.7.6, with their error texts and warnings.
- The kept copies, by hand: 20 commands beside 14 kinds of databases, and a forced import, a rebuild, a heal and an update beside 244 kinds, each in both programs by the real clock, compared by the
  names in `.br_recovery` and the issues in each copy. Of these 976 answers 939 were the same at first. The rest is mended, but for a database with a capital letter in an id (bdr-ps9.1.22) and one with
  a setting under a doubled key (bdr-ps9.1.20).
- Nothing of this is proved. It lies in the shell.

## What the cases can't show

- What is in `.br_recovery`, as said above.
- The hidden lock files: beside schema 20 `br`'s reads leave `.br-db-write-*.lock` and `.write.lock`, and `doctor --repair` beside an older one `.br-db-openers-*.lock`. The port doesn't leave
  them. They are empty, and no answer shows them.

## What still differs

- `sync --import-only --rename-prefix` beside a missing database or a text in its place refuses where `br` moves the old files to `.br_recovery` and imports (bdr-ps9.2.18). `br` does so with the other options that no
  recovery could honour, too.
- `doctor --repair --dry-run` beside a text without `issues.jsonl` names five local repairs before it says that there is no file to rebuild from; `br` names none (bdr-ps9.2.18).
- `br`'s repair counts more files that it kept than the port's: the copies that its engine makes as it compacts, and the log that a write of the port doesn't leave (DISC-018).
