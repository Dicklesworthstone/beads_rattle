# Slice 98-kept-rows: notes

## What was wrong

`merge_check.py` and `legacy/db_steps_check.py` compare the rows of the database after writes on random trackers, and found these. In most the answer and the file were right.

- `update --status done` and `create --status done` stored `closed`: the words that an import translates were translated there too (S118.1). Later a `done` issue couldn't be claimed once
  somebody else had changed another line of the file.
- A write beside an ephemeral line lost the ordinary row of that issue (S118.2). An ephemeral issue that the command made itself counted as one that the import had left out.
- A write told the events of links and labels that the import before it had changed, or told one twice where the file had a link twice (S118.3).
- A line with its last change before its creation gave the row that earlier moment (S118.4).
- A write took over the path of another machine from the file, or lost the row's own, and `sync --import-only --force` lost it always (S118.5).
- With `--no-db` the refusal of a status came before the error of a line that can't be read (S118.6).
- A write calculated the `content_hash` of every issue anew, also of those that it didn't touch (S118.7).
- A rebuild beside a date that can't be read replaced the database where `br` refuses, or was refused for a date that nothing reads (S118.8).
- A write turned each empty column (NULL) of a row into an empty text (S118.10). Two real trackers have such rows.
- `sync --reconcile` was refused beside dates that it doesn't read (S117.5), and for the comment of a line whose issue it stores under another id (S118.11).
- A line whose links name another issue, or its own, or have `metadata` that isn't JSON, ended every command, also where the row is as new and `br` leaves the line alone (S118.12).
- A parent in another project was taken, by an import and by commands without a database, where `br` refuses it (S118.11, S118.13).
- `list --json` and `show --json` said `"original_size":0` for a row that has nothing there (S118.10), but only where another value of the database sent them past the core
  (`dbmade.rt`), such as a comment with a date in SQLite's form. The clause first said that no answer tells the two apart. The goldens showed that it was wrong.
- An import said nothing of rows that are left of an issue that is gone, where `br` ends with 4 (S118.16), and an export of all issues cleared the mark of such an issue (S118.17). A survey of all kinds of stored
  database, which compared the statuses and the rows of both programs after the same command, found both.
- `sync --merge` beside a date that can't be read said that somebody else held a lock, since a later look at the database forgot which date had stopped the first one (S118.18).
- `delete --hard` of an ephemeral child made the table of blocked issues while the child was still there, so that its epic stayed held up, and `br` refused to close it. With `--no-auto-flush` it also marked each
  issue with the word `done`: the line that the core writes again has no mark that it was a row, and the word was read as an import reads it (S118.1). Both from `legacy/db_steps_check.py`, seed 12311.
- An import left some values of a row that it stored again in their older form: nothing in `original_size` and in empty texts, and the offset in a comment's date. `br` writes the whole row anew.
- `sync --merge` stored a deleted issue again where only its comments had been put together (seed 12314), and a claim named the issues it waits for in another order than `br` (S118.20; `store_check.py`, one real tracker).
- A write, and a reconcile, dropped a link to an ephemeral issue (S118.19; seed 12319), and `blocked --json` cut the reference of another project short (S118.20).
- `label add` with several issues lost what it had stored before the one that was refused, and a refused `query delete` didn't make the missing database (S118.21).
- A title that was the same again had no event (S118.21), an import at the start of a write left the issue without a hash (S118.7; seed 12324), and `delete --hard` without ids marked an issue that only lost a link.
- `coordination status` gave a wrong number of blocked issues where the table lacked the row of a closed issue, or had one more: the comparison that should have refused left closed issues out (S118.22). A grid of 48 states
  of that table and 23 forms of the commands found it. Of its 1,104 pairs 963 are the same now (521 before), 141 are refused (579), and none has another answer (4).
- Saves of the database whose failure nobody looked at. An import that the database couldn't take ended with 0, and so did a write on a full disk (`legacy/db_full_check.py`).

## What is tested, and what isn't proved

- The first 351 cases against `br` 0.7.6, with their error texts and warnings, and with `legacy/db_after_check.py` the next reads and the rows of `events` after each write.
- 601 more for S118.7 to S118.9 and S117.5: all pass, the last five since S118.22.
- 90 more for S118.22, and the six that every stored database gets: all pass. The build before it fails 50 of the 120. That the links which the shell gives the core say what the table does is measured by the core's own
  `local_blockers` in each run, and the shell refuses where they don't. That they change nothing else is tested only.
- 360 more for S118.10 to S118.14, for `sync --reconcile`, and for issues that pass or that only the database has: all pass.
- 244 more for S118.16 to S118.18: all pass. Four of them, `keptrow_lost_*_later_gates`, ask for `gate status`, which `br` doesn't have, and so show only its usage error.
- 224 more for S118.19 to S118.21: 217 pass. The other seven are `keptrow_toward_wisp_{add,add_json,remove}` and `keptrow_toward_capital_{blocks,related,parent_child,new}_reconcile` (bdr-ps9.1.24). The port can't lend its
  core an issue with `-wisp-` in its id. The reconcile of `External:` worked for a while. But then the port's next commands refused the file that it left, so it was taken back: a refusal changes nothing, and that did.
- An export that ends at the date of a link is no case: `br` leaves a file there that has the number of its process in its name (DISC-315). `sync --import-only --skip-invalid-records` leaves it where no line goes or none stays,
  and its answer names a random folder, so its cases are in slice 39 and ask with `-q`.
- `sync --reconcile --json` that ends with 0 is no case. Its answer names a folder with a random name (`jsonl_path`), so that no two runs are the same. It is a case where it ends with an error.
- What the goldens can't show was compared on lists of single states: 308 with links and comments that `br` refuses, 175 with a parent in another project, 163 and 111 for `sync --reconcile`. What is left there are
  row numbers (below) and an empty `issues.jsonl.PID.tmp` that `br` leaves (DISC-315).
- `merge_check.py` with 500 random pairs for each of four seeds (9709, 31337, 4242, 60606), and `legacy/db_steps_check.py` with 300 random runs for each of several (7101, 8202, 9303, 12311 to 12326). Since
  12-31 it also runs with every command that `random_cases.py` knows (`WIDE=1`, seeds 1 to 16). These found what no case had shown, because a case is one command: `query run` was refused in every tracker once an issue had
  been deleted. Around each find a small grid of states and commands found more: 864 questions about links, 444 about salvage. The differences left in the seeds are the fixed clock's, which stands still within one `br`.
- Nothing of this is proved. It lies in the shell.

`legacy/db_after_check.py` had a hole: where its helper `oracle_db.py` couldn't start, both programs gave no state, and two missing states counted as the same. In a tree without
`shell/src/sqlwrite.rt` it so passed anything. It now reports a missing state as a difference. The build from before these fixes shows 43 differences on the first 271 writes of this slice.

## A rule that isn't in the core

The core's reader takes a parent in another project (`is_dep_row` in `beads_rattle/src/issues.rt`). It reads files in step with a database, too, and a database of an older `br` may hold such a link, which `br` 0.7.6
then reads. So the shell asks where a line is stored: `syncrest::has_far_parent` for an import, and `unmade_err` in `lib.rt` before each command that makes its database from the file. In 176 real trackers with
423,288 links there is no such parent, no link of another issue and none of an issue to itself. 710 links in 5 of them have an empty `metadata`, which both programs read as none.

## What the cases can't show

- What a write leaves behind an earlier one of another kind, such as a write with `--no-auto-flush` after an import that gave a row its path. A case is one command. `legacy/db_steps_check.py` runs
  several in a row.

## What still differs

- The order of the rows of `issues` after `create` and a `sync --import-only --force` behind it, the row numbers of labels after a rebuild that keeps rows, and those of links after a `sync --reconcile` that stores
  a line. No answer shows any of them (bdr-ps9.2.16).
- `br` first makes a missing database and then finds the bad line. It leaves what it made in `.beads/.br_recovery/`, as `beads.db.STAMP.rebuild-failed`. The port reads the file first and makes nothing.
- `ready` and `blocked` beside an issue that waits for one with such a word are refused (DISC-022, bdr-ps9.2.8).
- `show --json` counts a link of an issue that is gone in `br`'s `dependent_count`, and doesn't in the port's (bdr-ps9.1.19). An `update` of the port takes rows of `blocked_issues_cache` and `child_counters` away
  whose issue is gone (bdr-ps9.2.21).
