# Rebase of 36-damaged-rest onto the newest join

Your tree is now the joined port (join-23: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 7 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/36-damaged-rest.round2a`, to read.

## shell/src/dbpath.rt: 36-damaged-rest changed frozen lines 473-475, which the current base has changed too:

```
   -     let found = match db_name {
   -         Some(name) => source_named(name.as_str(), &target.jsonl_path, file.as_deref(), how, no_import, is_fixed),
   -         None => Ok(Source::File(Vec::new())),
   +     let info = match db_name {
   +         Some(name) => source_named_for(name.as_str(), &target.jsonl_path, file.as_deref(), how, no_import, is_fixed, false, false),
   +         None => Ok(crate::SourceInfo {
   +             source: Source::File(Vec::new()),
   +             waits: None,
   +             show_fallback: false,
   +             has_passing: false,
   +             damaged: crate::damaged_rest::DamagedRead::none(),
   +         }),
```

## shell/src/labels.rt: 36-damaged-rest changed frozen lines 4-4, which the current base has changed too:

```
   - use crate::{asked, bytes_of, fail, finished, issues, opened, refused, setup, store, write, SET_UP_OTHERWISE, SHUT, USAGE};
   + use crate::{asked, bytes_of, fail, finished, issues, opened, refused, setup, store, write, SET_UP_OTHERWISE, SHUT, UNSURE, USAGE};
```

## shell/src/lib.rt: 36-damaged-rest added lines where the current base has changed the lines on both sides:

```
   +     }
   +     if let Some(state) = &opened.locks.state {
   +         if let Some(seek) = &state.issues_seek {
   +             for rid in resolved_ids.iter() {
   +                 match seek.seek_id(rid) {
   +                     Some(damaged_rest::TableSeek::Found(_)) => {}
   +                     Some(damaged_rest::TableSeek::Corrupt) => {
   +                         let _ = write::takes_file(&mut opened.locks, it.lock_timeout.unwrap_or(30000));
   +                         return fail(UNSURE, 7);
   +                     }
   +                     _ => return fail(UNSURE, 7),
   +                 }
   +             }
   +         }
```

## shell/src/saidlist.rt: 36-damaged-rest changed frozen lines 4-4, which the current base has changed too:

```
   - use crate::{FOLDER, amount, dbpath, fail, order, setup, store, write};
   + use crate::{FOLDER, UNSURE, amount, dbpath, fail, order, setup, store, write};
```

## shell/src/saidlist.rt: 36-damaged-rest changed frozen lines 268-268, which the current base has changed too:

```
   -         let (text, _) = match dbpath::read_target_issues(&target, kind, how, false, no_db, no_import, is_fixed && no_flush) {
   +         let (text, _, damaged) = match dbpath::read_target_info(&target, kind, how, false, no_db, no_import, is_fixed && no_flush) {
```

## shell/src/saidshow.rt: 36-damaged-rest changed frozen lines 5-5, which the current base has changed too:

```
   - use crate::{asked, fail, issues, setup, store, write};
   + use crate::{asked, fail, issues_with_damaged, setup, store, write, UNSURE};
   + use beads_rattle::text::lowered;
```

## shell/src/sifting.rt: 36-damaged-rest changed frozen lines 402-402, which the current base has changed too:

```
   -         let (text, _) = match dbpath::read_target_issues(&target, kind, how, false, no_db, no_import, is_fixed && no_flush) {
   +         let (text, _, damaged) = match dbpath::read_target_info(&target, kind, how, false, no_db, no_import, is_fixed && no_flush) {
```

