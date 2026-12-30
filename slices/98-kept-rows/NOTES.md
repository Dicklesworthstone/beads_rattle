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

## What is tested, and what isn't proved

- The first 351 cases against `br` 0.7.6, with their error texts and warnings, and with `legacy/db_after_check.py` the next reads and the rows of `events` after each write.
- 601 more for S118.7 to S118.9 and S117.5: 596 pass. The other five are `keptrow_odd_shown_template_own_ready`, `_own_ready_deferred`, `_own_blocked`, `_scheduler` and `_claims`, where `br`'s own table of who waits
  says something else than the links (bdr-ps9.1.18). They fail until that is ported.
- **Not captured yet**: the cases of S118.10 and S118.11 (`keptrow_blank_*`, `keptrow_said_*`), and those of `sync --reconcile` and of issues that pass or that only the database has. What their clauses say
  comes from runs of `br` beside single states, not from goldens. Read them again beside the goldens once these are there.
- `merge_check.py` with 500 random pairs for each of four seeds (9709, 31337, 4242, 60606), and `legacy/db_steps_check.py` with 300 random runs for each of two (7101, 8202).
- Nothing of this is proved. It lies in the shell.

`legacy/db_after_check.py` had a hole: where its helper `oracle_db.py` couldn't start, both programs gave no state, and two missing states counted as the same. In a tree without
`shell/src/sqlwrite.rt` it so passed anything. It now reports a missing state as a difference. The build from before these fixes shows 43 differences on the first 271 writes of this slice.

## What the cases can't show

- What a write leaves behind an earlier one of another kind, such as a write with `--no-auto-flush` after an import that gave a row its path. A case is one command. `legacy/db_steps_check.py` runs
  several in a row.

## What still differs

- A line whose links name another issue than its own (`issue_id`). `br` answers beside it, the port refuses each command. No program writes such a line.
- The order of the rows of `issues` after `create` and a `sync --import-only --force` behind it, and the row numbers of labels after a rebuild that keeps rows. No answer shows either.
- `ready` and `blocked` beside an issue that waits for one with such a word are refused (DISC-022, bdr-ps9.2.8).
