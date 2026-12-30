# Slice 95-odd-states: notes

## What was wrong

The port had most of these rules already: lists of lines that compare the two programs had led to them, but no case of this repository held them, so a
later change could have broken them unseen. The 570 cases were written for that. All of them had `br`'s output, status and files at once. Their
error texts and warnings, which another gate compares, showed 12 faults:

- `gate list`, `label list` and `audit log` in a `.beads` that takes no new file ended without the warning on the pending merge, and so did `sync
  --status` in one that can't be entered.
- `list` and `show` with `--no-db` in one that can't be entered ended with the port's own words. A look at the other commands showed the same for each
  read with `--no-db`.
- `query list`, `query save` and `sync --import-only` said nothing of unknown keys in the policy, and `show --no-db` warned of them, also of those in
  another tracker, though `br` reads no policy there.

## What is tested, and what isn't proved

- The 570 cases, 244 error texts and 290 warnings, against `br` 0.7.6.
- Lines outside this repository on the same states: routes (444 of 444 the same), other trackers (501 of 501), export names (858 of 858), closed folders
  (98 of 100; the other two write there), lacking parts (102 of 120). What differs is told below.
- Nothing of it is proved. All of it lies in the shell.

## What the cases can't show

- What stands in the database after a write that had to make a missing part: 17 of the 120 lines differ in the text of the rebuilt table `issues` where the
  column `pinned` was missing. The rows are the same. After one more line `doctor` calls the tracker "recoverable" where `br` says "healthy".
- Writes in a `.beads` that takes no new file. If the files of the locks are there already, `br` writes to its database, and warns that it couldn't export. The
  port needs a new file for each write, and ends with 7 (bead `bdr-ps9.1.14`).
- A `jsonl_export` like `./y.jsonl` with a command that locks the file: the lock's name hangs on the path as written, and the oracle hides only the usual one.
- On macOS `br` opens each folder on the way to the database, so one that can't be listed ends more commands there (bead `bdr-ps9.1.15`).
