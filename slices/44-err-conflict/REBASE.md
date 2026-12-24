# Rebase of 44-err-conflict onto the newest join

Your tree is now the joined port (join-26: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 20 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/44-err-conflict.round2a`, to read.

## shell/src/dbpath.rt: 44-err-conflict changed frozen lines 533-533, which the current base has changed too:

```
   -             return Err(fail(SHUT, 7));
   +             return Err(crate::conflict::report_read_refusal_raw(
   +                 name.as_str(),
   +                 &target.jsonl_path,
   +                 None,
   +                 json_mode,
   +                 true,
   +                 SHUT,
   +             ));
```

## shell/src/dbpath.rt: 44-err-conflict changed frozen lines 543-544, which the current base has changed too:

```
   -     let found = match db_name {
   -         Some(name) => source_named(name.as_str(), &target.jsonl_path, file.as_deref(), how, no_import, is_fixed && no_flush),
   +     let found = match db_name.as_deref() {
   +         Some(name) => source_named(name, &target.jsonl_path, file.as_deref(), how, no_import, is_fixed && no_flush),
```

## shell/src/dbpath.rt: 44-err-conflict changed frozen lines 550-550, which the current base has changed too:

```
   -         Err(why) => Err(fail(why, 7)),
   +         Err(why) => {
   +             if let Some(name) = db_name.as_deref() {
   +                 Err(crate::conflict::report_read_refusal_raw(
   +                     name,
   +                     &target.jsonl_path,
   +                     file.as_deref(),
   +                     json_mode,
   +                     true,
   +                     why,
   +                 ))
   +             } else {
   +                 Err(fail(why, 7))
   +             }
   +         }
```

## shell/src/dbwrite.rt: 44-err-conflict changed frozen lines 629-629, which the current base has changed too:

```
   -         return fail(LOCKED, 7);
   +         return crate::conflict::report_write_refusal_raw(json, no_db, true, jpath, asked_now, LOCKED);
```

## shell/src/importing.rt: 44-err-conflict changed frozen lines 339-339, which the current base has changed too:

```
   -             return fail(LOCKED, 7);
   +             return crate::conflict::report_write_refusal_raw(use_json, true, false, ".beads/issues.jsonl", flags.now, LOCKED);
```

## shell/src/importing.rt: 44-err-conflict changed frozen lines 394-394, which the current base has changed too:

```
   -             return fail(LOCKED, 7);
   +             return crate::conflict::report_write_refusal_raw(use_json, false, false, ".beads/issues.jsonl", flags.now, LOCKED);
```

## shell/src/importing.rt: 44-err-conflict changed frozen lines 614-614, which the current base has changed too:

```
   -         return fail(SHUT, 7);
   +         let jpath = target.jsonl_path.to_string_lossy().into_owned();
   +         return crate::conflict::report_write_refusal_raw(use_json, flags.no_db, true, jpath.as_str(), flags.now, SHUT);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 864-864, which the current base has changed too:

```
   -         return Err(fail(LOCKED, 7));
   +         return Err(conflict::report_write_refusal(it, jpath.as_str(), false, LOCKED));
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2066-2066, which the current base has changed too:

```
   -             return fail(LOCKED, 7);
   +             return conflict::report_read_refusal(&it, name.as_str(), Path::new(jpath.as_str()), None, true, LOCKED);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2080-2080, which the current base has changed too:

```
   -             return fail(SHUT, 7);
   +             return conflict::report_read_refusal(&it, name.as_str(), Path::new(jpath.as_str()), None, true, SHUT);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2105-2105, which the current base has changed too:

```
   -             return fail(SHUT, 7);
   +             return conflict::report_read_refusal(&it, name.as_str(), Path::new(jpath.as_str()), file.as_deref(), true, SHUT);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2112-2112, which the current base has changed too:

```
   -             return fail(UNSURE, 7);
   +             return conflict::report_read_refusal(&it, name.as_str(), Path::new(jpath.as_str()), file.as_deref(), true, UNSURE);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2412-2412, which the current base has changed too:

```
   -         return fail(SHUT, 7);
   +         let jpath = match setup::jsonl_path(&start) {
   +             Ok(p) => p,
   +             Err(()) => setup::beads_path("issues.jsonl"),
   +         };
   +         return conflict::report_write_refusal(&it, jpath.as_str(), command == Command::Flush, SHUT);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2466-2466, which the current base has changed too:

```
   -     let (path, text, own, waits, show_fallback, has_passing) = if let Some(ref target) = target_opt {
   +     let (path, text, own, waits, show_fallback, has_passing, disk_file) = if let Some(ref target) = target_opt {
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2482-2482, which the current base has changed too:

```
   -                 return fail(SHUT, 7);
   +                 return conflict::report_read_refusal(&it, name.as_str(), &target.jsonl_path, None, true, SHUT);
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2509-2509, which the current base has changed too:

```
   -                 Err(why) => return fail(why, 7),
   +                 Err(why) => return conflict::report_read_refusal(&it, name.as_str(), &target.jsonl_path, file.as_deref(), true, why),
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2517-2517, which the current base has changed too:

```
   -         (shown_path, text, own, info.waits, info.show_fallback, info.has_passing)
   +         (shown_path, text, own, info.waits, info.show_fallback, info.has_passing, disk_copy)
```

## shell/src/lib.rt: 44-err-conflict changed frozen lines 2524-2524, which the current base has changed too:

```
   -         (path, text, Vec::new(), None, false, false)
   +         (path, text, Vec::new(), None, false, false, None)
```

## shell/src/saidlist.rt: 44-err-conflict changed frozen lines 268-268, which the current base has changed too:

```
   -         let (text, _) = match dbpath::read_target_issues(&target, kind, how, false, no_db, no_import, is_fixed, no_flush) {
   +         let (text, _) = match dbpath::read_target_issues_fmt(
   +             &target,
   +             kind,
   +             how,
   +             false,
   +             no_db,
   +             no_import,
   +             is_fixed,
   +             no_flush,
   +             effective == Format::Json,
   +         ) {
```

## shell/src/sifting.rt: 44-err-conflict changed frozen lines 402-402, which the current base has changed too:

```
   -         let (text, _) = match dbpath::read_target_issues(&target, kind, how, false, no_db, no_import, is_fixed, no_flush) {
   +         let (text, _) = match dbpath::read_target_issues_fmt(&target, kind, how, false, no_db, no_import, is_fixed, no_flush, true) {
```

