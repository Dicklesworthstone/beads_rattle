# Rebase of 40-db-made onto the newest join

Your tree is now the joined port (join-40: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 8 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/40-db-made.round2b`, to read.

## shell/src/epic.rt: 40-db-made changed frozen lines 237-253, which the current base has changed too:

```
   -                     let Some(now_db) = write::stamp_of(at) else {
   -                         return Some(fail("error: the clock doesn't give a date\n", 7));
   -                     };
   -                     let cfg_prefix = match write::prefix(locks.state.as_ref()) {
   -                         Ok(p) => p,
   -                         Err(()) => None,
   -                     };
   -                     let dirty_ids = crate::dbwrite::dirty_ids_between(&text, new_file, b"");
   -                     if !crate::sqlwrite::apply_deferred_mutation(
   -                         locks.state.as_ref(),
   -                         &text,
   -                         new_file,
   -                         &dirty_ids,
   -                         &now_db,
   -                         cfg_prefix.as_deref(),
   -                     ) {
   -                         return Some(fail("error: could not write deferred mutation to .beads/beads.db\n", 7));
   +                     if locks.state.is_none() {
   +                         if !crate::dbmade::persist_epic_close_db(at, &clock, &disk, new_file, false) {
   +                             return Some(fail("error: could not write deferred mutation to .beads/beads.db\n", 7));
   +                         }
   +                     } else {
   +                         let Some(now_db) = write::stamp_of(at) else {
   +                             return Some(fail("error: the clock doesn't give a date\n", 7));
   +                         };
   +                         let cfg_prefix = match write::prefix(locks.state.as_ref()) {
   +                             Ok(p) => p,
   +                             Err(()) => None,
   +                         };
   +                         let dirty_ids = crate::dbwrite::dirty_ids_between(&text, new_file, b"");
   +                         if !crate::sqlwrite::apply_deferred_mutation(
   +                             locks.state.as_ref(),
   +                             &text,
   +                             new_file,
   +                             &dirty_ids,
   +                             &now_db,
   +                             cfg_prefix.as_deref(),
   +                         ) {
   +                             return Some(fail("error: could not write deferred mutation to .beads/beads.db\n", 7));
   +                         }
```

## shell/src/lib.rt: 40-db-made changed frozen lines 1343-1348, which the current base has changed too:

```
   -         let unchanged_on_disk = !it.no_db && opened.had_file && is_same(file, &opened.disk);
   -         if !unchanged_on_disk {
   -             let backed = if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   -             if !backed || !write::replace_at(file, opened.jsonl.as_str()) {
   -                 // DISC-020. `br` would keep the change in its database, and the port has none.
   -                 return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +         if is_fresh_db && dbmade::hard_delete_blocked_by_ephemeral(extra, &opened.disk) {
   +             if opened.had_file {
   +                 let _ = write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str());
```

## shell/src/lib.rt: 40-db-made changed frozen lines 1350-1370, which the current base has changed too:

```
   -         }
   -         let is_dry_create = it.command == Some(Command::Create) && it.is_dry;
   -         if !it.no_db && !is_dry_create {
   -             if let Some(now_db) = write::stamp_of(opened.at) {
   -                 let (target_ids, path_update) = source_path_mutation(it, &opened.text, file, id);
   -                 if path_update.is_some() {
   -                     let is_create = it.command == Some(Command::Create);
   -                     let cfg_prefix = bootstrap_prefix_for(
   -                         opened.locks.state.as_ref(),
   -                         if is_create { bytes_of(&it.new.prefix) } else { None },
   -                         file,
   -                     );
   -                     let _ = sqlwrite::apply_flushed_source_paths(
   -                         opened.locks.state.as_ref(),
   -                         file,
   -                         file,
   -                         &target_ids,
   -                         path_update,
   -                         &now_db,
   -                         cfg_prefix.as_deref(),
   -                     );
   +             let _ = dbmade::persist_new_db(it, opened, None, id, extra, false);
   +         } else {
   +             let unchanged_on_disk = !it.no_db && opened.had_file && is_same(file, &opened.disk);
   +             if !unchanged_on_disk {
   +                 let backed = if opened.had_file { write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str()) } else { true };
   +                 if !backed || !write::replace_at(file, opened.jsonl.as_str()) {
   +                     // DISC-020. `br` would keep the change in its database, and the port has none.
   +                     return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +                 }
   +             }
   +             if is_fresh_db {
   +                 let _ = dbmade::persist_new_db(it, opened, Some(file), id, extra, true);
   +             } else {
   +                 let is_dry_create = it.command == Some(Command::Create) && it.is_dry;
   +                 if !it.no_db && !is_dry_create {
   +                     if let Some(now_db) = write::stamp_of(opened.at) {
   +                         let (target_ids, path_update) = source_path_mutation(it, &opened.text, file, id);
   +                         if path_update.is_some() {
   +                             let is_create = it.command == Some(Command::Create);
   +                             let cfg_prefix = bootstrap_prefix_for(
   +                                 opened.locks.state.as_ref(),
   +                                 if is_create { bytes_of(&it.new.prefix) } else { None },
   +                                 file,
   +                             );
   +                             let _ = sqlwrite::apply_flushed_source_paths(
   +                                 opened.locks.state.as_ref(),
   +                                 file,
   +                                 file,
   +                                 &target_ids,
   +                                 path_update,
   +                                 &now_db,
   +                                 cfg_prefix.as_deref(),
   +                             );
   +                         }
   +                     }
```

## shell/src/lib.rt: 40-db-made changed frozen lines 4330-4334, which the current base has changed too:

```
   -             } else if it.is_ephemeral && !it.no_db {
   -                 finished(&it, &mut opened, None, &created.id, &out)
   -             } else if beads_rattle::text::contains(b"-wisp-", &created.id) && !it.no_db {
   -                 let locked_ok = if opened.plan.as_ref().is_some_and(|p| !p.has_disk) {
   -                     write::takes_file_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), opened.jsonl.as_str())
   +             } else if (it.is_ephemeral || beads_rattle::text::contains(b"-wisp-", &created.id)) && !it.no_db {
   +                 if !it.is_ephemeral {
   +                     let locked_ok = if opened.plan.as_ref().is_some_and(|p| !p.has_disk) {
   +                         write::takes_file_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), opened.jsonl.as_str())
   +                     } else {
   +                         write::file_locked_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.disk, opened.jsonl.as_str())
   +                     };
   +                     if !locked_ok {
   +                         return fail(LOCKED, 7);
   +                     }
   +                 }
   +                 let json_bytes = if structured && !it.new.silent {
   +                     out.clone()
```

## shell/src/lib.rt: 40-db-made changed frozen lines 4336-4336, which the current base has changed too:

```
   -                     write::file_locked_at(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.disk, opened.jsonl.as_str())
   +                     let was_silent = it.new.silent;
   +                     it.new.silent = false;
   +                     let made = if use_sized {
   +                         let count = match beads_rattle::issues::read(&opened.text) {
   +                             Ok(all) => beads_rattle::issues::kept(all).len() as u64,
   +                             Err(_) => 0,
   +                         };
   +                         let size = beads_rattle::setup_more::optimal_hash_len(count, min_len, max_len, prob_p12);
   +                         beads_rattle::create::issue_create_sized(&opened.clock, false, true, &it.new, &numbers, &create_text, size, max_len)
   +                     } else {
   +                         create(&opened.clock, false, true, &it.new, &numbers, &create_text)
   +                     };
   +                     it.new.silent = was_silent;
   +                     match made {
   +                         Ok(j) => j.out,
   +                         Err(_) => Vec::new(),
   +                     }
```

## shell/src/lib.rt: 40-db-made changed frozen lines 4338-4341, which the current base has changed too:

```
   -                 if !locked_ok {
   -                     return fail(LOCKED, 7);
   -                 }
   -                 finished(&it, &mut opened, None, &created.id, &out)
   +                 let extra = dbmade::Extra::EphemeralCreate(json_bytes);
   +                 finished_db(&it, &mut opened, None, &created.id, &out, Some(&extra))
```

## shell/src/setup.rt: 40-db-made added lines where the current base has changed the lines on both sides:

```
   +         let mut sp = 0usize;
   +         while sp < after.len() && byte(after, sp) == 32 {
   +             sp = sp.saturating_add(1);
   +         }
   +         let entry_text = after.get(sp..).unwrap_or(b"");
```

## shell/src/setup.rt: 40-db-made added lines where the current base has changed the lines on both sides:

```
   +         } else if byte(entry_text, 0) != 123 && byte(entry_text, 0) != 91 && colon(entry_text).is_some() {
   +             let entry_indent = seq_indent.saturating_add(1).saturating_add(sp);
   +             let child = parse_yaml_seq_inline_map(lines, pos, entry_indent, entry_text, depth.saturating_add(1))?;
   +             items.push(child);
```

