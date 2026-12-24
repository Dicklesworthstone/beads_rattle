# Rebase of 32-tty-panels onto the newest join

Your tree is now the joined port (join-25: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 6 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/32-tty-panels.round2b`, to read.

## shell/src/lib.rt: 32-tty-panels added lines where the current base has changed the lines on both sides:

```
   +     let tty = panels::tty_info(it.no_color);
   +     let is_rich = !it.json && !it.toon && !it.env_toon && !it.quiet && tty.is_rich;
```

## shell/src/lib.rt: 32-tty-panels changed frozen lines 1805-1805, which the current base has changed too:

```
   -     dbwrite::run_flush_only(it.json, it.quiet, it.no_db, false, wait, it.now, word, it.db.is_some(), it.derived_db)
   +     dbwrite::run_flush_only(
   +         it.json,
   +         it.quiet,
   +         it.no_color,
   +         it.no_db,
   +         false,
   +         wait,
   +         it.now,
   +         word,
   +         it.db.is_some(),
   +         it.derived_db,
   +     )
```

## shell/src/quickly.rt: 32-tty-panels changed frozen lines 124-124, which the current base has changed too:

```
   -     Some(match create(&opened.clock, core_no_db, it.json || it.toon, &q, &numbers, &create_text) {
   +     Some(match create(&opened.clock, core_no_db, it.json || it.toon || is_rich, &q, &numbers, &create_text) {
```

## shell/src/quickly.rt: 32-tty-panels changed frozen lines 139-140, which the current base has changed too:

```
   -                 && create(&opened.clock, false, it.json || it.toon, &q, &numbers, &create_text).is_ok()
   -                 && create(&opened.clock, true, it.json || it.toon, &q, &numbers, &create_text).is_err();
   +                 && create(&opened.clock, false, it.json || it.toon || is_rich, &q, &numbers, &create_text).is_ok()
   +                 && create(&opened.clock, true, it.json || it.toon || is_rich, &q, &numbers, &create_text).is_err();
```

## shell/src/saidlist.rt: 32-tty-panels changed frozen lines 298-298, which the current base has changed too:

```
   -                 _ => ready_text(second, lim, ord, deferred_too, &text),
   +                 _ => {
   +                     if tty.is_rich {
   +                         match ready_json(second, lim, ord, deferred_too, &text) {
   +                             Ok(j) if is_same(&j, b"[]\n") => ready_text(second, lim, ord, deferred_too, &text),
   +                             Ok(j) => Ok(ready_rich(tty.color_on, tty.width, wrap, &j)),
   +                             Err(e) => Err(e),
   +                         }
   +                     } else if is_tty && !quiet {
   +                         match ready_json(second, lim, ord, deferred_too, &text) {
   +                             Ok(j) if is_same(&j, b"[]\n") => ready_text(second, lim, ord, deferred_too, &text),
   +                             Ok(j) => Ok(ready_plain_tty(dumb_hi, tty.width, wrap, &j)),
   +                             Err(e) => Err(e),
   +                         }
   +                     } else {
   +                         ready_text(second, lim, ord, deferred_too, &text)
   +                     }
   +                 }
```

## shell/src/saidshow.rt: 32-tty-panels changed frozen lines 268-268, which the current base has changed too:

```
   -             show_text(&now, width, &user, &own, &it.ids, &text)
   +             let plain = show_text(&now, width, &user, &own, &it.ids, &text);
   +             if mode == Mode::Text && show_is_colored(flags.no_color, in_folder) {
   +                 match (plain, show_json(&own, &it.ids, &text)) {
   +                     (Ok(pt), Ok(sj)) => Ok(beads_rattle::panels::show_plain_colored(&pt, &sj)),
   +                     (Err(e), _) | (_, Err(e)) => Err(e),
   +                 }
   +             } else {
   +                 plain
   +             }
```

