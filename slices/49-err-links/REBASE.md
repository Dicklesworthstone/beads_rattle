# Rebase of 49-err-links onto the newest join

Your tree is now the joined port (join-25: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 1 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/49-err-links.round2a`, to read.

## shell/src/lib.rt: 49-err-links changed frozen lines 1664-1671, which the current base has changed too:

```
   -         Err(line) => refused(
   -             &opened,
   -             line,
   -             wisp,
   -             "error: br dep refuses this, or the port does: an issue that isn't there, a tombstone or a wisp; an issue on itself; a \
   -              kind that br doesn't know, or that has to be named, since the two have several links; metadata that isn't JSON; another \
   -              parent; a ring of issues that wait for each other; a target in another project\n",
   -         ),
   +         Err(line) => {
   +             if line == 0 {
   +                 if wisp {
   +                     if opened.had_file {
   +                         let _ = write::back_up_at(opened.at, &opened.disk, opened.jsonl.as_str());
   +                     }
   +                     return report_opened(&it, &opened, &stale_export_error(&opened.disk, None));
   +                 }
   +                 let diagnosed = if is_link {
   +                     diagnose_dep_add(&opened.text, id, target, &kind, &it.metadata)
   +                 } else {
   +                     diagnose_dep_remove(&opened.text, id, target, &it.kind)
   +                 };
   +                 if let Some(e) = diagnosed {
   +                     return report_opened(&it, &opened, &e);
   +                 }
   +             }
   +             refused(
   +                 &opened,
   +                 line,
   +                 wisp,
   +                 "error: br dep refuses this, or the port does: an issue that isn't there, a tombstone or a wisp; an issue on itself; a \
   +                  kind that br doesn't know, or that has to be named, since the two have several links; metadata that isn't JSON; another \
   +                  parent; a ring of issues that wait for each other; a target in another project\n",
   +             )
   +         }
```

