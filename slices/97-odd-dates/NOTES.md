# Slice 97-odd-dates: notes

## What was wrong

The port knew one form of a date in the database, the one that `br` writes, and refused every command beside another. Then:

- Each form that `br` reads is read (S117.1, S117.2), and a write leaves the dates that it doesn't change as they stand (S117.3).
- The writer of indexes left out each row whose key had a number below 0 or a REAL. SQLite's `integrity_check` found that, no answer did.
- One date that `br` can't read stopped every command. `br` stops only where it reads that date (S117.5).
- `audit log` answered beside events whose date `br` refuses (S117.6).
- `stale` and the question whether an issue is ready again went by the moment. `br` leaves both to SQLite, which sees what is stored (S117.7, S117.8).

The rules are in `shell/src/store/moments.rt`. Once the tables are read, `settled` puts the usual form in the place of any other, so the rest of the port sees nothing new, and
`put_back` returns each to its own form before the database is written. For a date that can't be read a placeholder stands there. `reading_of` says for a command line which
dates `br` reads for it; a command that it doesn't know counts as one that reads all. `write::replace_at`, through which every write of `issues.jsonl` goes, refuses a text with
a placeholder in it.

## What is tested, and what isn't proved

- The 989 cases, 114 more of the kinds that `cases.py` has for every database, their error texts and warnings, against `br` 0.7.6.
- Side by side with `br`, beyond the cases: 81 commands beside each of 18 states with a date that can't be read, 1,340 lines of 63 commands in 34 more such states, and seven
  commands, `ready` and its like, beside 32 forms of `defer_until`.
- Nothing of this is proved. It lies in the shell.

## What the cases can't show

- If an export of every line fails (`sync --flush-only`, `delete --hard`), `br` leaves an empty `issues.jsonl.PID.tmp` behind. The number changes from run to run, so
  17 cases beside a date that can't be read aren't there: `flush` and `flush_text` but beside the event, and `purge` beside `word`, `blob`, `no_day`, `comment_word` and
  `defer_word`. Side by side both programs say the same there, and the port leaves no such file (DISC-315).

## What still differs

No tracker that the port was compared on has a date in another form in `issues`, so these wait:

- `list`, `ready`, `search`, `blocked` and `graph` sort issues of one priority by what is stored. If one of them has a number and another a text, the port's order by the moment can be another.
- `search --all` and `list` with a rarer filter read fewer issues than `reading_of` says. The port then ends with 7 where `br` answers.
- An empty text for the end of a closed issue: `br` shows none, the port refuses `show`, `list --all`, `stats` and `changelog`.
- Databases of an older schema with such dates are refused as before.
