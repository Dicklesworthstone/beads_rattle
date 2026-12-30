## S109. The pattern of a close reason (slice 89-close-regex)

`close_policy.require_close_reason.regex` in `.beads/policy.yaml` is a pattern of Rust's `regex` 1.13.1, read by `regex-syntax` 0.8.11, that the
reason of each `close` has to have in it. Until this slice the port refused every policy with one.

- **S109.1** The pattern may be found anywhere in the reason; only `^` and `$` in it bind it to the ends. The rule sees the reason without the
  white space around it, while the issue keeps it as it was given. Without `--reason` the rule sees an empty text, though the issue then
  gets the reason `done`. An empty pattern and `null` take every reason, and a number is its own digits. A list there makes the policy one
  that can't be read (7). With `enabled: false` nobody looks at the pattern, a wrong one either.
  Cases: closerx_found, closerx_not_found*, closerx_inside, closerx_trimmed, closerx_no_reason*, closerx_blank_reason, closerx_empty_pattern,
  closerx_null, closerx_number, closerx_list, closerx_disabled*

- **S109.2** A reason without it ends the command with 4 and `close_reason fails policy: must match pattern 'P'`, behind `Policy violation for
  ID: `. The rule stands behind the one of the least length and before the one of typed references. Where more than one fires, the message
  is `N gates fired:` and a line `- …` for each.
  Cases: closerx_not_found*, closerx_too_short_too*, closerx_three_rules*, closerx_bad_first

- **S109.3** The first issue whose reason fails ends the command, and none is closed. One that is closed already is passed over before
  anybody looks at the pattern, so that a command with nothing else to do ends with 3, and so does one whose issue isn't there. `--force` and
  `--no-db` change nothing. `epic close-eligible` closes with the reason `All children completed`, and the pattern holds for that. `update` and
  the reads don't look at it.
  Cases: closerx_two_ids*, closerx_closed_*, closerx_nobody, closerx_force, closerx_no_db*, closerx_epic_*, closerx_other_*, closerx_bad_closed_already

- **S109.4** `--bypass-policy` passes over the rule, over a pattern that is wrong too, and says on stderr what it passed over.
  Cases: closerx_bypass*

- **S109.5** What a pattern takes: Unicode is on, so that `\w`, `\d`, `\s`, `\b` and `(?i)` go by its tables. Classes may hold one another,
  and `&&`, `--` and `~~` cut, subtract and part them; `[[:alpha:]]` is ASCII's; `\p` knows general categories, scripts and their extensions.
  `(?i)`, `(?m)`, `(?s)`, `(?R)`, `(?U)`, `(?x)` and `(?-u)` hold to the end of their group. `.` takes no `\n`. `\b{start}`, `\b{end}`, their
  halves, `\<` and `\>` are the ends of words.
  Cases: closerx_way_*

- **S109.6** A pattern that is wrong is one gate more that fires, `policy.yaml close_reason regex is invalid ('P'): ` and the library's own
  message: `regex parse error:`, the pattern with marks under the place, or its lines with their numbers between two rules of `~` where it
  has more than one, and `error: …`. A name given twice or a flag given twice is marked at both places. `[[:foo:]]` isn't wrong: it is a class
  of its letters.
  Cases: closerx_bad_group_*, closerx_bad_class_*, closerx_bad_repeat_*, closerx_bad_count_*, closerx_bad_escape*, closerx_bad_backreference,
  closerx_bad_look_*, closerx_bad_name_*, closerx_bad_flag*, closerx_bad_property*, closerx_bad_hex*, closerx_bad_bytes*, closerx_bad_word_mark,
  closerx_bad_lines*, closerx_bad_wide*, closerx_bad_controls_text, closerx_bad_deep

- **S109.7** A pattern whose automaton would take more than 10 MiB is refused with `Compiled regex exceeds size limit of 10485760 bytes.` The
  size is the library's: that of the states it makes, and not of the pattern.
  Cases: closerx_bad_large*
