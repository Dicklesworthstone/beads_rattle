# Rebase of 20-db-read onto the newest join

Your tree is now the joined port (join-13: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 4 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/20-db-read.round2b`, to read.

## shell/src/lib.rt: 20-db-read changed frozen lines 770-770, which the current base has changed too:

```
   -     Ok(Opened { locks, text, at, clock, actor })
   +     Ok(Opened { locks, text, disk, plan, dummy_id: None, at, clock, actor })
```

## shell/src/lib.rt: 20-db-read changed frozen lines 994-1002, which the current base has changed too:

```
   -     if let Some(state) = &opened.locks.state {
   -         // What is free afterwards depends on every issue that waits.
   -         let is_told = if it.closing.next {
   -             store::is_waiting_told(state, &opened.text, None, it.no_import)
   -         } else {
   -             it.closing.force || store::is_waiting_told(state, &opened.text, Some(&it.ids), it.no_import)
   -         };
   -         if !is_told {
   -             return fail(AHEAD, 7);
   +     let active_waits = match &opened.plan {
   +         Some(plan) => plan.active_waits.as_deref(),
   +         None => None,
   +     };
   +     let mut closing_for_core = Closing {
   +         reason: it.closing.reason.clone(),
   +         session: it.closing.session.clone(),
   +         comment: it.closing.comment.clone(),
   +         next: it.closing.next,
   +         force: it.closing.force,
   +         actor: it.closing.actor.clone(),
   +     };
   +     if !it.closing.force {
   +         if opened.plan.as_ref().is_some_and(|plan| dbread::has_unportable_open_child(&it.ids, plan)) {
   +             return refused(
   +                 &opened,
   +                 0,
   +                 false,
   +                 "error: nothing is closed: an issue has an open child in beads.db\n",
   +             );
   +         }
   +     }
   +     if let Some(waits) = active_waits {
   +         if !it.closing.force {
   +             match dbread::close_allowed_by_waits(&it.ids, &opened.text, waits) {
   +                 Some(false) => {
   +                     return refused(
   +                         &opened,
   +                         0,
   +                         false,
   +                         "error: nothing is closed: an issue is blocked in blocked_issues_cache or has an open child\n",
   +                     );
   +                 }
   +                 Some(true) => closing_for_core.force = true,
   +                 None => {}
   +             }
```

## shell/src/lib.rt: 20-db-read changed frozen lines 1011-1011, which the current base has changed too:

```
   -             finished(&it, &mut opened, bytes_of(&updated.file), last, &updated.out)
   +             let out_bytes = if it.closing.next {
   +                 match active_waits {
   +                     Some(waits) => dbread::close_suggest_next_out(&opened.clock, structured, &it.closing, &opened.text, &it.ids, waits)
   +                         .unwrap_or(updated.out),
   +                     None => updated.out,
   +                 }
   +             } else {
   +                 updated.out
   +             };
   +             finished(&it, &mut opened, bytes_of(&updated.file), last, &out_bytes)
```

## shell/src/links.rt: 20-db-read changed frozen lines 191-191, which the current base has changed too:

```
   -     let mut opened = Opened { locks, text, at: moment, clock, actor: actor_opt };
   +     let disk = text.clone();
   +     let mut opened = Opened { locks, text, disk, plan: None, dummy_id: None, at: moment, clock, actor: actor_opt };
```

