# Rebase of 56-oracle-env onto the newest join

Your tree is now the joined port (join-32: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 4 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/56-oracle-env.round2a`, to read.

## shell/src/lint.rt: 56-oracle-env changed frozen lines 480-481, which the current base has changed too:

```
   -         let is_utc = zone::is_utc();
   -         return Some(match changelog(&clock, is_utc, it.json || it.toon, it.quiet, &since, &text) {
   +         if let Some(ref raw) = since {
   +             match zone::resolve_local_date(clock.at, raw) {
   +                 Ok(Some(cutoff)) => {
   +                     return Some(match changelog_git(&clock, &cutoff, it.json || it.toon, it.quiet, raw, &text) {
   +                         Ok(out) if it.toon => crate::toon::print_plain(&out),
   +                         Ok(out) => write_out(&out, 0),
   +                         Err(at) => crate::jsonlerr::report_read_jsonl_err(line, target.jsonl_path.to_string_lossy().as_ref(), &text, it.no_db, true, at),
   +                     });
   +                 }
   +                 Ok(None) => {
   +                     return Some(match changelog(&clock, true, it.json || it.toon, it.quiet, &since, &text) {
   +                         Ok(out) if it.toon => crate::toon::print_plain(&out),
   +                         Ok(out) => write_out(&out, 0),
   +                         Err(0) => fail("error: invalid --since date\n", 7),
   +                         Err(at) => crate::jsonlerr::report_read_jsonl_err(line, target.jsonl_path.to_string_lossy().as_ref(), &text, it.no_db, true, at),
   +                     });
   +                 }
   +                 Err(()) => {
   +                     return Some(match changelog(&clock, false, it.json || it.toon, it.quiet, &since, &text) {
   +                         Ok(out) if it.toon => crate::toon::print_plain(&out),
   +                         Ok(out) => write_out(&out, 0),
   +                         Err(0) => fail(
   +                             "error: invalid --since date, or local time zone is not UTC for a zoneless date/keyword (DISC-068)\n",
   +                             7,
   +                         ),
   +                         Err(at) => crate::jsonlerr::report_read_jsonl_err(line, target.jsonl_path.to_string_lossy().as_ref(), &text, it.no_db, true, at),
   +                     });
   +                 }
   +             }
   +         }
   +         return Some(match changelog(&clock, true, it.json || it.toon, it.quiet, &since, &text) {
```

## shell/src/saidlist.rt: 56-oracle-env changed frozen lines 225-226, which the current base has changed too:

```
   -     // Text output to a terminal uses ANSI colors / rich tables / terminal-width truncation (DISC-037).
   -     if effective == Format::Text && !quiet && io::stdout().is_terminal() {
   +     let in_folder = path.is_none();
   +     let is_tty_text = effective == Format::Text && !quiet && io::stdout().is_terminal();
   +     // Text output to a terminal uses ANSI colors / rich tables (DISC-037); plain TTY (`list`/`ready`/`search`) truncates to `$COLUMNS` (S77.2).
   +     if is_tty_text && (level == Level::Blocked || (!in_folder && tty_uses_color(no_color))) {
```

## shell/src/sifting.rt: 56-oracle-env changed frozen lines 345-346, which the current base has changed too:

```
   -     // Text output to a terminal uses ANSI colors / rich tables / terminal-width truncation (DISC-037).
   -     if effective == Format::Text && !quiet && io::stdout().is_terminal() {
   +     let in_folder = path.is_none();
   +     let is_tty_text = effective == Format::Text && !quiet && io::stdout().is_terminal();
   +     // Text output to a terminal uses ANSI colors / rich tables (DISC-037); plain TTY (`list`/`ready`/`search`) truncates to `$COLUMNS` (S77.2).
   +     if is_tty_text && (line.level == Level::Blocked || (!in_folder && crate::saidlist::tty_uses_color(no_color))) {
```

## shell/src/sifting.rt: 56-oracle-env changed frozen lines 349-350, which the current base has changed too:

```
   - 
   -     let in_folder = path.is_none();
```

