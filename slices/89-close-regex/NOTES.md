# Slice 89-close-regex: notes

## What was wrong

DISC-025 had the port refuse each `close` under a policy with `require_close_reason.regex`, since the Rattle library has no regular
expressions. That is a missing feature and not a difference to agree to: a tracker with such a policy couldn't close anything.

`shell/src/regex.rt` is now the library itself as far as `Regex::new` and `is_match` go: `regex` 1.13.1 with `regex-syntax` 0.8.11 and
`regex-automata` 0.4.18, step by step, because a wrong pattern has to be refused with the library's words and marks, and one that is too
large at the same size. The search is the plainest of the library's ways, all states at once; the others are faster and give the same.

- The names and sets of Unicode and the folding of case come from the library's own tables by `tables.py`, which reads the sources of
  `regex-syntax` in cargo's folder and writes `shell/src/regex/tables.rt`. Nobody edits that file.
- One case is left out, and `regex.rt` says so at its top: a pattern that stands for at most 250 short texts though its automaton is over the
  limit. It takes empty classes repeated in one another, six deep.

## What is tested, and what isn't proved

- The 146 cases here, their error texts and warnings, against `br` 0.7.6.
- The module alone against the real crate, on random patterns made of the grammar's own pieces and random texts: 1,009,693 pairs in two runs
  with other seeds, none answered or refused otherwise; and 240 patterns around the limit of 10 MiB. That comparison was a program of its own
  outside this repository.
- Nothing of it is proved. The module lies in the shell, whose functions promise nothing.

## What the cases can't show

- `closerx_not_found_toon` and other forms: `close` has no `--format`, so that is the error of an unknown argument, 2, before any rule.
- The time a pattern takes. The library is linear in the text, and so is this; the port is slower by a factor that no case measures.
