# Rebase of 51-setup-rest onto the newest join

Your tree is now the joined port (join-32: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 7 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/51-setup-rest.round2c`, to read.

## shell/src/dbpath.rt: 51-setup-rest changed frozen lines 533-533, which the current base has changed too:

```
   -             return Err(fail(SHUT, 7));
   +             if kind == setup::Kind::Plain && write::is_plain_nodb_fallback(name.as_str()) {
   +                 None
   +             } else {
   +                 return Err(fail(SHUT, 7));
   +             }
   +         } else {
   +             Some(name)
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 979-995, which the current base has changed too:

```
   -                 let Some(now_db) = write::stamp_of(opened.at) else {
   -                     return fail("error: the clock doesn't give a date\n", 7);
   -                 };
   -                 let cfg_prefix = match write::prefix(opened.locks.state.as_ref()) {
   -                     Ok(p) => p,
   -                     Err(()) => None,
   -                 };
   -                 let dirty_ids = dbwrite::dirty_ids_between(&opened.text, new_file, id);
   -                 if !sqlwrite::apply_deferred_mutation(
   -                     opened.locks.state.as_ref(),
   -                     &opened.text,
   -                     new_file,
   -                     &dirty_ids,
   -                     &now_db,
   -                     cfg_prefix.as_deref(),
   -                 ) {
   -                     return fail("error: could not write deferred mutation to .beads/beads.db\n", 7);
   +                 if let Err(code) = commit_deferred_db(opened, new_file, id) {
   +                     return code;
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 1004-1014, which the current base has changed too:

```
   -         let (needs_lock, outcome) = if it.command == Some(Command::Create) && it.is_dry {
   -             (false, dbread::FlushOutcome::NoChange)
   -         } else {
   -             dbread::plan_flush(
   -                 plan,
   -                 &opened.disk,
   -                 shifted_file.as_deref(),
   -                 opened.dummy_id.as_deref(),
   -                 is_eph,
   -                 &opened.clock,
   -             )
   +         let (plan_has_disk, shifted_file, needs_lock, outcome) = {
   +             let Some(plan) = &opened.plan else {
   +                 return fail(AHEAD, 7);
   +             };
   +             let (shifted_file, shifted_out) = dbread::shift_comments(plan, file, out, is_add_json);
   +             final_out = shifted_out;
   +             let (needs_lock, outcome) = if is_dry_create {
   +                 (false, dbread::FlushOutcome::NoChange)
   +             } else {
   +                 dbread::plan_flush(
   +                     plan,
   +                     &opened.disk,
   +                     shifted_file.as_deref(),
   +                     opened.dummy_id.as_deref(),
   +                     is_eph,
   +                     &opened.clock,
   +                 )
   +             };
   +             (plan.has_disk, shifted_file, needs_lock, outcome)
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 1016-1026, which the current base has changed too:

```
   -         if needs_lock {
   -             let wait = it.lock_timeout.unwrap_or(30000);
   -             let locked_ok = if plan.has_disk {
   -                 write::file_locked_at(&mut opened.locks, wait, &opened.disk, opened.jsonl.as_str())
   -             } else {
   -                 write::takes_file_at(&mut opened.locks, wait, opened.jsonl.as_str())
   -             };
   -             if !locked_ok {
   -                 return fail(LOCKED, 7);
   -             }
   -         }
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 1043-1049, which the current base has changed too:

```
   -         if !write::file_locked_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.disk, opened.jsonl.as_str()) {
   -             return fail(LOCKED, 7);
   -         }
   -         let backed = if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   -         if !backed || !write::replace_at(file, opened.jsonl.as_str()) {
   -             // DISC-020. `br` would keep the change in its database, and the port has none.
   -             return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +         let wait = it.lock_timeout.unwrap_or(30000);
   +         let lock_ok = write::file_locked_at(&mut opened.locks, wait, &opened.disk, opened.jsonl.as_str());
   +         let backed = lock_ok && if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   +         let write_ok = backed && write::replace_at(file, opened.jsonl.as_str());
   +         if !write_ok {
   +             if !it.no_db {
   +                 if let Err(code) = commit_deferred_db(opened, file, id) {
   +                     return code;
   +                 }
   +                 let _ = io::stderr().write_all(b"Warning: Auto-flush failed; changes remain in database\n");
   +             } else if !lock_ok {
   +                 return fail(LOCKED, 7);
   +             } else {
   +                 return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +             }
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 1483-1488, which the current base has changed too:

```
   -                         if !write::file_locked_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.disk, opened.jsonl.as_str()) {
   -                             return fail(LOCKED, 7);
   -                         }
   -                         let backed = if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   -                         if !backed || !write::replace_at(file, opened.jsonl.as_str()) {
   -                             return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +                         if it.no_flush && !it.no_db {
   +                             if let Err(code) = commit_deferred_db(&opened, file, &done.last_id) {
   +                                 return code;
   +                             }
   +                         } else {
   +                             let wait = it.lock_timeout.unwrap_or(30000);
   +                             let lock_ok = write::file_locked_at(&mut opened.locks, wait, &opened.disk, opened.jsonl.as_str());
   +                             let backed = lock_ok && if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   +                             let write_ok = backed && write::replace_at(file, opened.jsonl.as_str());
   +                             if !write_ok {
   +                                 if !it.no_db {
   +                                     if let Err(code) = commit_deferred_db(&opened, file, &done.last_id) {
   +                                         return code;
   +                                     }
   +                                     let _ = io::stderr().write_all(b"Warning: Auto-flush failed; changes remain in database\n");
   +                                 } else if !lock_ok {
   +                                     return fail(LOCKED, 7);
   +                                 } else {
   +                                     return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +                                 }
   +                             }
```

## shell/src/lib.rt: 51-setup-rest changed frozen lines 2482-2482, which the current base has changed too:

```
   -                 return fail(SHUT, 7);
   +                 if kind == setup::Kind::Plain && write::is_plain_nodb_fallback(name.as_str()) {
   +                     None
   +                 } else {
   +                     return fail(SHUT, 7);
   +                 }
   +             } else {
   +                 Some(name)
```

