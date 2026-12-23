# Rebase of 42-env-keys onto the newest join

Your tree is now the joined port (join-21: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 6 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/42-env-keys.round2a`, to read.

## shell/src/lib.rt: 42-env-keys changed frozen lines 2172-2172, which the current base has changed too:

```
   -             if show_fallback {
   +             let base = if show_fallback {
```

## shell/src/saidshow.rt: 42-env-keys changed frozen lines 258-258, which the current base has changed too:

```
   -             show_json(&own, &it.ids, &text)
   +             match show_json(&own, &it.ids, &text) {
   +                 Ok(out) if inherit => beads_rattle::envkeys::show_json_with_inherited(&it.ids, &text, &out),
   +                 other => other,
   +             }
```

## shell/src/saidshow.rt: 42-env-keys changed frozen lines 268-268, which the current base has changed too:

```
   -             show_text(&now, width, &user, &own, &it.ids, &text)
   +             if inherit && mode != Mode::Quiet {
   +                 match show_text(&now, width, &user, &own, &it.ids, &text) {
   +                     Ok(plain) => match beads_rattle::envkeys::show_text_prefixes(&it.ids, &text) {
   +                         Ok(prefixes) => {
   +                             let mut any = false;
   +                             for p in &prefixes {
   +                                 if p.len() != 0 {
   +                                     any = true;
   +                                 }
   +                             }
   +                             if !any {
   +                                 Ok(plain)
   +                             } else {
   +                                 let mut out = Vec::new();
   +                                 let mut idx = 0usize;
   +                                 while idx < it.ids.len() {
   +                                     if 0 < idx {
   +                                         out.push(10);
   +                                     }
   +                                     if let Some(pref) = prefixes.get(idx) {
   +                                         out.extend_from_slice(pref);
   +                                     }
   +                                     let one = vec![it.ids[idx].clone()];
   +                                     match show_text(&now, width, &user, &own, &one, &text) {
   +                                         Ok(piece) => out.extend_from_slice(&piece),
   +                                         Err(e) => {
   +                                             return Some(match e {
   +                                                 0 => fail(
   +                                                     "error: there is no such issue, or the text needs Unicode width rules the port doesn't have\n",
   +                                                     7,
   +                                                 ),
   +                                                 at => fail(&format!("error: line {at} of {path_shown} is refused\n"), 7),
   +                                             });
   +                                         }
   +                                     }
   +                                     idx += 1;
   +                                 }
   +                                 Ok(out)
   +                             }
   +                         }
   +                         Err(e) => Err(e),
   +                     },
   +                     Err(e) => Err(e),
   +                 }
   +             } else {
   +                 show_text(&now, width, &user, &own, &it.ids, &text)
   +             }
```

## shell/src/setup.rt: 42-env-keys changed frozen lines 1116-1118, which the current base has changed too:

```
   -     if kind != Kind::Plain && env::var_os("BR_INHERITED_CONTEXT").is_some() {
   -         return true;
   -     }
```

## shell/src/setup.rt: 42-env-keys changed frozen lines 1123-1124, which the current base has changed too:

```
   -     // With BR_STARTUP_CACHE, `br` may take the configuration from a cache of an earlier run.
   -     if env::var_os("BR_STARTUP_CACHE").is_some() {
   +     // With BR_STARTUP_CACHE enabled, `br` may take the configuration from a cache of an earlier run (DISC-020).
   +     if is_startup_cache_enabled() {
```

## shell/src/setup.rt: 42-env-keys changed frozen lines 1139-1146, which the current base has changed too:

```
   -     }
   -     // DISC-015. `br` looks for this key in the folder's file alone (src/inheritance.rs).
   -     if kind != Kind::Plain {
   -         if let Ok(text) = fs::read(".beads/config.yaml") {
   -             if beads_rattle::text::contains(b"inherited_context", &text) {
   -                 return true;
   -             }
   -         }
```

