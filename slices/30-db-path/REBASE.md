# Rebase of 30-db-path onto the newest join

Your tree is now the joined port (join-10: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 9 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/30-db-path.round2a`, to read.

## shell/src/examining.rt: 30-db-path changed frozen lines 4120-4120, which the current base has changed too:

```
   - fn prepare_flat(beads_dir: PathBuf, no_db_flag: bool, asked_now: Option<write::Moment>) -> Result<PreparedFlat, u8> {
   + fn prepare_flat(
   +     beads_dir: PathBuf,
   +     no_db_flag: bool,
   +     asked_now: Option<write::Moment>,
   +     db_override: Option<(PathBuf, PathBuf, bool)>,
   + ) -> Result<PreparedFlat, u8> {
```

## shell/src/examining.rt: 30-db-path changed frozen lines 4379-4379, which the current base has changed too:

```
   -     let prep = match prepare_flat(beads_dir, f.no_db, f.asked_now) {
   +     let prep = match prepare_flat(beads_dir, f.no_db, f.asked_now, db_override) {
```

## shell/src/lib.rt: 30-db-path changed frozen lines 1247-1250, which the current base has changed too:

```
   - fn standing_of(file: Option<&[u8]>, now: Option<write::Moment>, no_db: bool) -> Option<Standing> {
   -     let name = setup::database_name()?;
   -     let mut it = if !no_db && store::is_there(name.as_str()) {
   -         let state = store::facts(name.as_str(), store::Use::Read)?;
   + fn standing_of(name: &str, file: Option<&[u8]>, now: Option<write::Moment>, no_db: bool) -> Option<Standing> {
   +     let mut it = if !no_db && store::is_there(name) {
   +         let state = store::facts(name, store::Use::Read)?;
```

## shell/src/lib.rt: 30-db-path changed frozen lines 1334-1334, which the current base has changed too:

```
   -     let Some(known) = standing_of(file.as_deref(), it.now, it.no_db) else {
   +     let Some(known) = standing_of(name.as_str(), file.as_deref(), it.now, it.no_db) else {
```

## shell/src/lint.rt: 30-db-path changed frozen lines 251-262, which the current base has changed too:

```
   -         if has_nonempty_env("BEADS_DIR") || has_underscore_beads() {
   -             return Some(fail(SET_UP_OTHERWISE, 7));
   -         }
   -         let Some(start) = setup::go_to_tracker() else {
   -             return Some(match orphans(it.json, it.quiet, false, &None) {
   -                 Ok(out) => write_out(&out, 0),
   -                 Err(_) => fail("error: orphans refused\n", 7),
   -             });
   -         };
   -         let (text, _) = match issues(&it, setup::Kind::Read, store::Use::Read, false) {
   -             Ok(found) => found,
   -             Err(code) => return Some(code),
   +         let (start, text) = if it.db.is_some() {
   +             let Some(target) = dbpath::enter(it.db.as_deref()) else {
   +                 return Some(fail("error: database override .beads directory or path not found\n", 7));
   +             };
   +             let (text, _) = match dbpath::read_target_issues(
   +                 &target,
   +                 setup::Kind::Read,
   +                 store::Use::Read,
   +                 false,
   +                 it.no_db,
   +                 it.no_import,
   +                 it.is_fixed && it.no_flush,
   +             ) {
   +                 Ok(found) => found,
   +                 Err(code) => return Some(code),
   +             };
   +             (target.start, text)
   +         } else {
   +             if has_nonempty_env("BEADS_DIR") || has_underscore_beads() {
   +                 return Some(fail(SET_UP_OTHERWISE, 7));
   +             }
   +             let Some(start) = setup::go_to_tracker() else {
   +                 return Some(match orphans(it.json, it.quiet, false, &None) {
   +                     Ok(out) => write_out(&out, 0),
   +                     Err(_) => fail("error: orphans refused\n", 7),
   +                 });
   +             };
   +             let (text, _) = match issues(&it, setup::Kind::Read, store::Use::Read, false) {
   +                 Ok(found) => found,
   +                 Err(code) => return Some(code),
   +             };
   +             (start, text)
```

## shell/src/sifting.rt: 30-db-path changed frozen lines 190-192, which the current base has changed too:

```
   -         if setup::is_set_up_otherwise(kind) || setup::is_prefix_unusable() || store::is_no_file(".beads/issues.jsonl") {
   -             return Some(fail(SET_UP_OTHERWISE, 7));
   -         }
   +         let how = if is_plain { store::Use::Ready } else { store::Use::Read };
   +         let (text, _) = match dbpath::read_target_issues(&target, kind, how, false, no_db, no_import, is_fixed && no_flush) {
   +             Ok(found) => found,
   +             Err(status) => return Some(status),
   +         };
```

## shell/src/sifting.rt: 30-db-path changed frozen lines 196-212, which the current base has changed too:

```
   -         if setup::is_ruled(false) {
   -             return Some(fail(RULED, 7));
   -         }
   -         if store::is_shared() || (!no_db && is_database_shut()) {
   -             return Some(fail(SHUT, 7));
   -         }
   -     }
   - 
   -     let file_path = path.unwrap_or(format!("{FOLDER}issues.jsonl"));
   -     let file = match fs::read(file_path.as_str()) {
   -         Ok(text) => Some(text),
   -         Err(error) if in_folder && error.kind() == io::ErrorKind::NotFound => None,
   -         Err(_) => return Some(fail(&format!("error: cannot read {file_path}\n"), if in_folder { 7 } else { 3 })),
   -     };
   -     let how = if is_plain { store::Use::Ready } else { store::Use::Read };
   -     let loaded = if in_folder && !no_db {
   -         source(file.as_deref(), how, no_import, is_fixed && no_flush)
   +         (target.jsonl_path.to_string_lossy().into_owned(), text)
```

## shell/src/store.rt: 30-db-path changed frozen lines 2571-2571, which the current base has changed too:

```
   - /// The facts about the database `name` in `.beads/`, or `None`. A link is not followed, since the names of the files
   + /// The facts about the database `name` in `.beads/` (or at an explicit path), or `None`. A link is not followed, since the names of the files
```

## shell/src/told.rt: 30-db-path changed frozen lines 271-271, which the current base has changed too:

```
   -             if setup::go_to_tracker().is_some() {
   +             if let Some(db) = dbpath::db_arg(line) {
   +                 match dbpath::discover_doctor_beads_dir(&db) {
   +                     Ok(Some(_)) => {
   +                         return Some(fail(
   +                             "error: br doctor explain observes a live .beads/ workspace here, and the port doesn't (DISC-065)\n",
   +                             7,
   +                         ));
   +                     }
   +                     Ok(None) => {}
   +                     Err(code) => return Some(code),
   +                 }
   +             } else if setup::go_to_tracker().is_some() {
```

