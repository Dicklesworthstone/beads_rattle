# Slice 90-close-rules: notes

## What was wrong

- Each move that a gate guards was refused as soon as the database held any result for the issue (DISC-025). So a tracker that used gates as
  they are meant, with results reported by its CI, couldn't close anything through the port.
- `epic close-eligible` closed epics against every rule of `close_policy`. It only knew S101. Nobody had missed it: the cases that this slice
  adds for the bypass led to the question what the other closing command does. It wrote what `br` refuses, so of all of these it was the worst.
- `close --bypass-policy` said nothing of the rules that it passed over, and a close that could close only some of its issues lost the record
  of the bypass for those that it did close.
- `gate report` for a result that was there already kept the old row's number, and each save numbered the rows of a table anew where
  numbers were missing. `br` never does.
- `--suggest-next` left out what still waits for another project. Another session found that one, on a tracker with such links.

## What is tested, and what isn't proved

- The 139 cases here, their error texts and warnings, against `br` 0.7.6. The kind `gated` of `legacy/databases/make.py` holds the results,
  reported by `br` itself, and after them moves that make some of them stale.
- Lines outside this repository that compare whole sequences of commands between the two programs: 128 of `epic close-eligible` with each
  rule, 25 of moves under gates, 18 of closes that close only some, 12 of rows with gaps in their numbers. All are the same.
- `strip_ext_issues` and `local_blockers` of `Graph.antt`, on which `--suggest-next` stands now, are in the core with their contracts. They are
  proved only once `bazel build //...` has built them; `docs/STATE.md` says when. The weighing of the results lies in the shell
  (`setup.rt`, `gate_violations` and `reported`), which promises nothing.

## What the cases can't show

- `close` and `epic close-eligible` have no `--format`: the cases `*_toon` show clap's 2 and nothing of the rules.
- Who recorded a result, and when, isn't weighed by either program. No case has two results of one gate and provider with a clock that
  goes backwards: the last is the one with the greatest number.
