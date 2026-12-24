# Rebase of 52-review-setup onto the newest join

Your tree is now the joined port (join-32: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 7 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/52-review-setup.round2b`, to read.

## shell/src/lib.rt: 52-review-setup changed frozen lines 1047-1048, which the current base has changed too:

```
   -         if !backed || !write::replace_at(file, opened.jsonl.as_str()) {
   -             // DISC-020. `br` would keep the change in its database, and the port has none.
   +         if !backed {
   +             if !it.no_db {
   +                 let Some(now_db) = write::stamp_of(opened.at) else {
   +                     return fail("error: the clock doesn't give a date\n", 7);
   +                 };
   +                 let cfg_prefix = match write::prefix(opened.locks.state.as_ref()) {
   +                     Ok(p) => p,
   +                     Err(()) => None,
   +                 };
   +                 let dirty_ids = dbwrite::dirty_ids_between(&opened.text, file, id);
   +                 if !sqlwrite::apply_deferred_mutation(
   +                     opened.locks.state.as_ref(),
   +                     &opened.text,
   +                     file,
   +                     &dirty_ids,
   +                     &now_db,
   +                     cfg_prefix.as_deref(),
   +                 ) {
   +                     return fail("error: could not write deferred mutation to .beads/beads.db\n", 7);
   +                 }
   +             } else {
   +                 return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +             }
   +         } else if !write::replace_at(file, opened.jsonl.as_str()) {
```

## shell/src/lib.rt: 52-review-setup changed frozen lines 1266-1266, which the current base has changed too:

```
   -             let mut out = updated.out;
   +             let mut out = if !cap_warnings.is_empty() && structured {
   +                 dbwrite::wrap_update_warnings_json(&updated.out, &cap_warnings)
   +             } else {
   +                 updated.out
   +             };
```

## shell/src/lib.rt: 52-review-setup changed frozen lines 1280-1281, which the current base has changed too:

```
   -                 let mut seen: Vec<Vec<u8>> = Vec::new();
   -                 let mut blocks: Vec<beads_rattle::setup_more::InheritedBlock> = Vec::new();
```

## shell/src/lib.rt: 52-review-setup changed frozen lines 1283-1288, which the current base has changed too:

```
   -                     if let Ok(found) = beads_rattle::setup_more::collect_inherited(id, src) {
   -                         for b in found {
   -                             if !seen.iter().any(|s| is_same(s, &b.source_id)) {
   -                                 seen.push(b.source_id.clone());
   -                                 blocks.push(b);
   -                             }
   +                     let was_in_prog = old_statuses.get(&lowered(id)).is_some_and(|s| is_same(s, b"in_progress"));
   +                     if was_in_prog {
   +                         continue;
   +                     }
   +                     if let Ok(blocks) = beads_rattle::setup_more::collect_inherited(id, src) {
   +                         if !blocks.is_empty() {
   +                             out.push(10);
   +                             out.extend_from_slice(&beads_rattle::setup_more::render_inherited_text(&blocks));
```

## shell/src/lib.rt: 52-review-setup changed frozen lines 1292-1294, which the current base has changed too:

```
   -                 if !blocks.is_empty() {
   -                     out.push(10);
   -                     out.extend_from_slice(&beads_rattle::setup_more::render_inherited_text(&blocks));
   +             }
   +             let code = finished(&it, &mut opened, bytes_of(&updated.file), &touched, &out);
   +             if code == 0 && !departed_exemptions.is_empty() && !it.no_db && !it.no_flush {
   +                 if let Some(st) = opened.locks.state.as_ref() {
   +                     if let Some(now_db) = write::stamp_of(opened.at) {
   +                         let now_sql = sqlwrite::db_current_timestamp(&opened.clock.shown);
   +                         let cfg_prefix = write::prefix(Some(st)).ok().flatten();
   +                         let flushed = match fs::read(opened.jsonl.as_str()) {
   +                             Ok(bytes) => bytes,
   +                             Err(_) => match updated.file.as_ref() {
   +                                 Some(bytes) => bytes.clone(),
   +                                 None => opened.text.clone(),
   +                             },
   +                         };
   +                         let _ = sqlwrite::apply_left_status_exemptions(
   +                             st,
   +                             &flushed,
   +                             &departed_exemptions,
   +                             &it.change.actor,
   +                             &now_db,
   +                             &now_sql,
   +                             cfg_prefix.as_deref(),
   +                         );
   +                     }
```

## shell/src/lib.rt: 52-review-setup changed frozen lines 1297-1297, which the current base has changed too:

```
   -             finished(&it, &mut opened, bytes_of(&updated.file), &touched, &out)
   +             code
```

## shell/src/saidlist.rt: 52-review-setup changed frozen lines 300-301, which the current base has changed too:

```
   -                 Format::Csv => list_csv(lim, &filter, &fields, &text),
   -                 _ => list_text(lim, &filter, long, pretty, tree, &text),
   +                 Format::Csv => {
   +                     if pol.statuses.is_empty() {
   +                         list_csv(lim, &filter, &fields, &text)
   +                     } else {
   +                         beads_rattle::setup_more::list_csv_with_statuses(lim, &filter, &fields, &pol.statuses, &text)
   +                     }
   +                 }
   +                 _ => {
   +                     if pol.statuses.is_empty() {
   +                         list_text(lim, &filter, long, pretty, tree, &text)
   +                     } else {
   +                         beads_rattle::setup_more::list_text_with_statuses(lim, &filter, long, pretty, tree, &pol.statuses, &text)
   +                     }
   +                 }
```

