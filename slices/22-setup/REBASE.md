# Rebase of 22-setup onto the newest join

Your tree is now the joined port (join-18: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 18 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/22-setup.round2c`, to read.

## beads_rattle/specs/Sync.antt: 22-setup changed frozen lines 8-8, which the current base has changed too:

```
   - from Rattle.beads_rattle.types use Standing
   + from Rattle.beads_rattle.types use Issue, Standing, setup_more-SyncInfo as SyncInfo
```

## shell/src/epic.rt: 22-setup changed frozen lines 129-129, which the current base has changed too:

```
   -     if !dry_run && !it.no_db && !store::is_open(".beads/.sync.lock") {
   +     if !dry_run && !it.no_db && !write::open_sync_lock() {
```

## shell/src/epic.rt: 22-setup changed frozen lines 138-138, which the current base has changed too:

```
   -     if !dry_run && it.no_flush {
   +     if !dry_run && it.no_flush && !it.no_db {
```

## shell/src/lib.rt: 22-setup changed frozen lines 734-734, which the current base has changed too:

```
   -     if !it.no_db && !store::is_open(".beads/.sync.lock") {
   +     if !it.no_db && !write::open_sync_lock() {
```

## shell/src/lib.rt: 22-setup changed frozen lines 743-744, which the current base has changed too:

```
   -     if it.no_flush && !(is_creation && it.is_dry) {
   -         // DISC-019
   +     if it.no_flush && !it.no_db && !(is_creation && it.is_dry) {
   +         // DISC-019 / DISC-020
```

## shell/src/lib.rt: 22-setup changed frozen lines 1679-1679, which the current base has changed too:

```
   -         if !is_same(name.as_bytes(), b"beads.db") || store::is_no_file(".beads/issues.jsonl") {
   +         if setup::is_link(jpath.as_str()) || setup::is_jsonl_unusable(jpath.as_str()) {
```

## shell/src/lib.rt: 22-setup changed frozen lines 1756-1756, which the current base has changed too:

```
   - fn flushing<U>(it: Asked, flushed: U) -> u8
   + fn flushing<U>(mut it: Asked, start: &Path, flushed: U) -> u8
```

## shell/src/lib.rt: 22-setup added lines where the current base has changed the lines on both sides:

```
   +     };
   +     let Ok(jpath) = (if it.db.is_some() {
   +         Ok(setup::beads_path("issues.jsonl"))
   +     } else {
   +         setup::jsonl_path(start)
   +     }) else {
   +         return fail(SET_UP_OTHERWISE, 7);
```

## shell/src/lib.rt: 22-setup changed frozen lines 1769-1769, which the current base has changed too:

```
   -     let Some(mut locks) = write::locked(workspace, wait, it.no_db, true, true, false) else {
   +     let Some(mut locks) = write::locked_at(workspace, wait, it.no_db, true, true, false, jpath.as_str()) else {
```

## shell/src/lib.rt: 22-setup changed frozen lines 1772-1772, which the current base has changed too:

```
   -     if store::is_no_file(".beads/issues.jsonl") {
   +     if setup::is_link(jpath.as_str()) || setup::is_jsonl_unusable(jpath.as_str()) {
```

## shell/src/lib.rt: 22-setup changed frozen lines 1781-1781, which the current base has changed too:

```
   -     // `br` looks at the word once its database is open.
```

## shell/src/lib.rt: 22-setup changed frozen lines 1789-1789, which the current base has changed too:

```
   -     let Ok(Some(text)) = file_there() else {
   +     let Ok(Some(text)) = file_there_at(jpath.as_str()) else {
```

## shell/src/lib.rt: 22-setup changed frozen lines 1792-1793, which the current base has changed too:

```
   -     // And it takes the file's lock before it looks whether there is anything to write.
   -     if !write::file_locked(&mut locks, wait, &text) {
   +     if !write::file_locked_at(&mut locks, wait, &text, jpath.as_str()) {
```

## shell/src/lib.rt: 22-setup changed frozen lines 1798-1798, which the current base has changed too:

```
   -         // No database, or `--no-db`: `br` has just read the file, and doesn't lose an issue that the import leaves out.
```

## shell/src/lib.rt: 22-setup changed frozen lines 2076-2081, which the current base has changed too:

```
   -     if command == Command::Standing {
   -         if in_folder && store::is_no_file(".beads/issues.jsonl") {
   -             return fail(SET_UP_OTHERWISE, 7);
   -         }
   -         return standing(it, target_opt.as_ref(), status);
   -     }
```

## shell/src/links.rt: 22-setup changed frozen lines 161-161, which the current base has changed too:

```
   -     if !it.no_db && !store::is_open(".beads/.sync.lock") {
   +     if !it.no_db && !write::open_sync_lock() {
```

## shell/src/links.rt: 22-setup changed frozen lines 171-171, which the current base has changed too:

```
   -     if it.no_flush {
   +     if it.no_flush && !it.no_db {
```

## shell/src/write.rt: 22-setup changed frozen lines 1048-1048, which the current base has changed too:

```
   -     locked_for(workspace, wait, no_db, no_import, is_flush, is_wrong, how)
   +     locked_for_at(workspace, wait, no_db, no_import, is_flush, is_wrong, how, default_jsonl_path().as_str())
   + }
   + 
   + #[unconfined]
   + #[partial]
   + pub fn locked_at(
   +     workspace: File,
   +     wait: u64,
   +     no_db: bool,
   +     no_import: bool,
   +     is_flush: bool,
   +     is_wrong: bool,
   +     file_path: &str,
   + ) -> Option<Locks> {
   +     let how = if is_flush { Use::Flush } else { Use::Write };
   +     locked_for_at(workspace, wait, no_db, no_import, is_flush, is_wrong, how, file_path)
```

