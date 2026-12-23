# Rebase of 23-db-write onto the newest join

Your tree is now the joined port (join-14: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 21 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/23-db-write.round2b`, to read.

## shell/src/epic.rt: 23-db-write changed frozen lines 190-194, which the current base has changed too:

```
   -                 if !write::file_locked(&mut locks, wait, &text) {
   -                     return Some(fail(LOCKED, 7));
   -                 }
   -                 if !write::back_up(at, &text) || !write::replace(new_file) {
   -                     return Some(fail("error: the history or the new file can't be written, and nothing is changed\n", 7));
   +                 if it.no_flush && !it.no_db {
   +                     let Some(now_db) = write::stamp_of(at) else {
   +                         return Some(fail("error: the clock doesn't give a date\n", 7));
   +                     };
   +                     let cfg_prefix = match write::prefix(locks.state.as_ref()) {
   +                         Ok(p) => p,
   +                         Err(()) => None,
   +                     };
   +                     let dirty_ids = crate::dbwrite::dirty_ids_between(&text, new_file, b"");
   +                     if !crate::sqlwrite::apply_deferred_mutation(
   +                         locks.state.as_ref(),
   +                         &text,
   +                         new_file,
   +                         &dirty_ids,
   +                         &now_db,
   +                         cfg_prefix.as_deref(),
   +                     ) {
   +                         return Some(fail("error: could not write deferred mutation to .beads/beads.db\n", 7));
   +                     }
   +                 } else {
   +                     if !write::file_locked(&mut locks, wait, &text) {
   +                         return Some(fail(LOCKED, 7));
   +                     }
   +                     if !write::back_up(at, &text) || !write::replace(new_file) {
   +                         return Some(fail("error: the history or the new file can't be written, and nothing is changed\n", 7));
   +                     }
```

## shell/src/lib.rt: 23-db-write changed frozen lines 790-795, which the current base has changed too:

```
   -         if !write::file_locked(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.text) {
   -             return fail(LOCKED, 7);
   -         }
   -         if !write::back_up(opened.at, &opened.text) || !write::replace(file) {
   -             // DISC-020. `br` would keep the change in its database, and the port has none.
   -             return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +         if it.no_flush && !it.no_db {
   +             let Some(now_db) = write::stamp_of(opened.at) else {
   +                 return fail("error: the clock doesn't give a date\n", 7);
   +             };
   +             let cfg_prefix = match write::prefix(opened.locks.state.as_ref()) {
   +                 Ok(p) => p,
   +                 Err(()) => None,
   +             };
   +             let dirty_ids = dbwrite::dirty_ids_between(&opened.text, file, id);
   +             if !sqlwrite::apply_deferred_mutation(
   +                 opened.locks.state.as_ref(),
   +                 &opened.text,
   +                 file,
   +                 &dirty_ids,
   +                 &now_db,
   +                 cfg_prefix.as_deref(),
   +             ) {
   +                 return fail("error: could not write deferred mutation to .beads/beads.db\n", 7);
   +             }
   +         } else {
   +             if !write::file_locked(&mut opened.locks, it.lock_timeout.unwrap_or(30000), &opened.text) {
   +                 return fail(LOCKED, 7);
   +             }
   +             if !write::back_up(opened.at, &opened.text) || !write::replace(file) {
   +                 // DISC-020. `br` would keep the change in its database, and the port has none.
   +                 return fail("error: the history or the new file can't be written, and nothing is changed\n", 7);
   +             }
```

## shell/src/lib.rt: 23-db-write changed frozen lines 1379-1384, which the current base has changed too:

```
   - fn standing_of(name: &str, file: Option<&[u8]>, now: Option<write::Moment>, no_db: bool) -> Option<(Standing, bool)> {
   -     let (mut it, has_issues) = if !no_db && store::is_there(name) {
   -         let state = store::facts(name, store::Use::Status)?;
   -         let (mut it, has_issues) = store::standing::standing_any(&state, file)?;
   -         write::beside(name, file.is_some(), &mut it);
   -         (it, has_issues)
   + fn standing_of(name: &str, file: Option<&[u8]>, now: Option<write::Moment>, no_db: bool) -> Option<(Standing, bool, bool)> {
   +     let (mut it, has_issues, from_existing_db) = if !no_db && store::is_there(name) {
   +         if let Some(state) = store::facts(name, store::Use::Status) {
   +             let (mut it, has_issues) = store::standing::standing_any(&state, file)?;
   +             write::beside(name, file.is_some(), &mut it);
   +             (it, has_issues, true)
   +         } else {
   +             // Carried schema < 13 read-only fallback (S42.2, DISC-027); keep `-shm` and un-carried rows refused under DISC-022.
   +             let state = store::facts(name, store::Use::Read)?;
   +             if !store::is_replaced(&state) || store::is_there(format!("{name}-shm").as_str()) {
   +                 return None;
   +             }
   +             let text = file?;
   +             let wstate = store::facts(name, store::Use::Write)?;
   +             let olds = wstate.olds.as_ref()?;
   +             if !store::old::is_carried(olds, text) {
   +                 return None;
   +             }
   +             let mut fallback = Standing {
   +                 dirty: 0,
   +                 owes: false,
   +                 rows: 0,
   +                 outgoing: 0,
   +                 exported: None,
   +                 imported: None,
   +                 hash: None,
   +                 newer: false,
   +                 missing: false,
   +                 foreign: false,
   +                 lone: false,
   +                 torn: false,
   +                 journal: false,
   +                 held: false,
   +             };
   +             let (kept, _) = outgoing_in(text)?;
   +             fallback.outgoing = kept;
   +             fallback.hash = Some(store::file_hash(text));
   +             fallback.imported = Some(write::stamp_of(write::now(now))?);
   +             write::beside(name, true, &mut fallback);
   +             (fallback, true, false)
   +         }
```

## shell/src/lib.rt: 23-db-write changed frozen lines 1415-1415, which the current base has changed too:

```
   -     Some((it, has_issues))
   +     Some((it, has_issues, from_existing_db))
```

## shell/src/lib.rt: 23-db-write changed frozen lines 1469-1469, which the current base has changed too:

```
   -     let Some((known, has_issues)) = standing_of(name.as_str(), file.as_deref(), it.now, it.no_db) else {
   +     let Some((known, has_issues, from_existing_db)) = standing_of(name.as_str(), file.as_deref(), it.now, it.no_db) else {
```

## shell/src/setup.rt: 23-db-write changed frozen lines 868-868, which the current base has changed too:

```
   -         return false;
   +         return None;
```

## shell/src/setup.rt: 23-db-write changed frozen lines 871-873, which the current base has changed too:

```
   -         [] | [Token::Null] => false,
   -         [Token::Number(digits)] => !is_same(digits, b"0"),
   -         _ => true,
   +         [] | [Token::Null] => None,
   +         [Token::Number(digits)] => {
   +             let n = beads_rattle::text::natural(digits);
   +             if n == 0 { None } else { Some(n) }
   +         }
   +         _ => None,
```

## shell/src/store.rt: 23-db-write changed frozen lines 927-929, which the current base has changed too:

```
   - const ISSUE_ID: usize = 0;
   - const ISSUE_STATUS: usize = 7;
   - const ISSUE_EPHEMERAL: usize = 33;
   + pub(crate) const ISSUE_ID: usize = 0;
   + pub(crate) const ISSUE_STATUS: usize = 7;
   + pub(crate) const ISSUE_EPHEMERAL: usize = 33;
```

## shell/src/store.rt: 23-db-write changed frozen lines 932-932, which the current base has changed too:

```
   - const ISSUE_PATH: usize = 36;
   + pub(crate) const ISSUE_PATH: usize = 36;
```

## shell/src/store.rt: 23-db-write changed frozen lines 1137-1137, which the current base has changed too:

```
   - fn is_sqlite_date(text: &[u8]) -> bool {
   + pub(crate) fn is_sqlite_date(text: &[u8]) -> bool {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1162-1162, which the current base has changed too:

```
   - fn date_written(text: &[u8]) -> Vec<u8> {
   + pub(crate) fn date_written(text: &[u8]) -> Vec<u8> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1243-1243, which the current base has changed too:

```
   - fn date_shown(text: &[u8]) -> Option<Vec<u8>> {
   + pub(crate) fn date_shown(text: &[u8]) -> Option<Vec<u8>> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1256-1256, which the current base has changed too:

```
   - fn issue_shown(values: &[Value], with_path: bool) -> Option<Vec<u8>> {
   + fn issue_shown_with(values: &[Value], with_path: bool, allow_ephemeral: bool) -> Option<Vec<u8>> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1288-1288, which the current base has changed too:

```
   - fn link_shown(values: &[Value]) -> Option<Vec<u8>> {
   + pub(crate) fn link_shown(values: &[Value]) -> Option<Vec<u8>> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1305-1305, which the current base has changed too:

```
   - fn close_shown(values: &[Value]) -> Option<Vec<u8>> {
   + pub(crate) fn close_shown(values: &[Value]) -> Option<Vec<u8>> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1546-1547, which the current base has changed too:

```
   - #[derive(Drop)]
   - enum Value {
   + #[derive(Clone, Drop)]
   + pub(crate) enum Value {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1615-1618, which the current base has changed too:

```
   - #[derive(Drop)]
   - struct Row {
   -     number: u64,
   -     values: Vec<Value>,
   + #[derive(Clone, Drop)]
   + pub(crate) struct Row {
   +     pub(crate) number: u64,
   +     pub(crate) values: Vec<Value>,
```

## shell/src/store.rt: 23-db-write changed frozen lines 1809-1812, which the current base has changed too:

```
   - #[derive(Drop)]
   - struct Table {
   -     name: Vec<u8>,
   -     rows: Vec<Row>,
   + #[derive(Clone, Drop)]
   + pub(crate) struct Table {
   +     pub(crate) name: Vec<u8>,
   +     pub(crate) rows: Vec<Row>,
```

## shell/src/store.rt: 23-db-write changed frozen lines 1815-1815, which the current base has changed too:

```
   - fn rows_of<'a>(name: &[u8], tables: &'a [Table]) -> Option<&'a [Row]> {
   + pub(crate) fn rows_of<'a>(name: &[u8], tables: &'a [Table]) -> Option<&'a [Row]> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 1871-1871, which the current base has changed too:

```
   - fn text_of(values: &[Value], i: usize) -> Option<&[u8]> {
   + pub(crate) fn text_of(values: &[Value], i: usize) -> Option<&[u8]> {
```

## shell/src/store.rt: 23-db-write changed frozen lines 2112-2112, which the current base has changed too:

```
   -     if version >= MIGRATED || how == Use::Without || how == Use::FlushMeta {
   +     if version >= MIGRATED || is_without(how) || how == Use::FlushMeta {
```

