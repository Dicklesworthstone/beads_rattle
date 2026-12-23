# Rebase of 28-edge-misc onto the newest join

Your tree is now the joined port (join-11: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 22 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/28-edge-misc.round2a`, to read.

## beads_rattle/proofs/Linking.antt: 28-edge-misc changed frozen lines 106-106, which the current base has changed too:

```
   -       λ all. add_page now no_db json (has_wisp all) actor (lowered id) (lowered target) (lowered kind) metadata text (kept all)
   +       λ all. add_page now no_db json (has_wisp all) actor (resolve_or (kept all) id) (resolve_target (kept all) target) (lowered kind) metadata text (kept all)
```

## beads_rattle/proofs/Linking.antt: 28-edge-misc changed frozen lines 111-114, which the current base has changed too:

```
   -     let a : known.deref-2.result.now ≡ lowered id = known.deref-2.ensures.value ∙ known.lowered.ensures.value in
   -     let b : known.deref-3.result.now ≡ lowered target = known.deref-3.ensures.value ∙ known.lowered-2.ensures.value in
   -     let c : known.deref-4.result.now ≡ lowered kind = known.deref-4.ensures.value ∙ known.lowered-3.ensures.value in
   -     let d : known.deref-5.result.now ≡ kept all = known.deref-5.ensures.value ∙ known.kept.ensures.value in
   +     let iss1 : known.deref-2.result.now ≡ kept all = known.deref-2.ensures.value ∙ known.kept-issues.ensures.value in
   +     let iss2 : known.deref-3.result.now ≡ kept all = known.deref-3.ensures.value ∙ known.kept-issues.ensures.value in
   +     let a : known.deref-4.result.now ≡ resolve_or (kept all) id =
   +       known.deref-4.ensures.value ∙ known.resolve_or-rid.ensures.value ∙ ap (λ it. resolve_or it id) iss1
   +     in
   +     let b : known.deref-5.result.now ≡ resolve_target (kept all) target =
   +       known.deref-5.ensures.value ∙ known.resolve_target-rtarget.ensures.value ∙ ap (λ it. resolve_target it target) iss2
   +     in
   +     let c : known.deref-6.result.now ≡ lowered kind = known.deref-6.ensures.value ∙ known.lowered.ensures.value in
   +     let d : known.deref-7.result.now ≡ kept all = known.deref-7.ensures.value ∙ known.kept-issues.ensures.value in
```

## beads_rattle/specs/Changing.antt: 28-edge-misc changed frozen lines 17-18, which the current base has changed too:

```
   -     byte_at, contains, is_blank, is_digit, is_empty, is_less, is_same, is_utf8, is_whole,
   -     lowered, natural, starts, too_large, white_at, within
   +     byte_at, contains, is_blank, is_digit, is_empty, is_external_exact, is_less, is_same, is_utf8, is_whole,
   +     lowered, natural, starts, too_large, unicode_lower, white_at, within
```

## beads_rattle/specs/Close.antt: 28-edge-misc changed frozen lines 12-12, which the current base has changed too:

```
   -     clean, comment_of, is_comment_refused, lowered_all, text_part, undeleted_parts, written_with
   +     clean, comment_of, is_comment_refused, text_part, undeleted_parts, written_with
```

## beads_rattle/specs/Create.antt: 28-edge-misc changed frozen lines 507-509, which the current base has changed too:

```
   -         (cond (is_dry_ext_refused new.texts) (Err 0)
   -           (created_dry now json new (id_for new (prefix_for new.prefix text all) numbers (kept all))))
   -         (cond (is_creation_refused new || (no_db && has_wisp all)) (Err 0)
   +         (created_dry now json (kept all) new (id_for new (prefix_for new.prefix text all) numbers (kept all)))
   +         (cond (no_db && has_wisp all) (Err 0)
```

## beads_rattle/specs/Dep.antt: 28-edge-misc changed frozen lines 11-12, which the current base has changed too:

```
   - from Rattle.beads_rattle.specs.Relations use is_there
   - from Rattle.beads_rattle.specs.Text use is_same, lowered
   + from Rattle.beads_rattle.specs.Relations use is_there, resolve_or, resolve_target
   + from Rattle.beads_rattle.specs.Text use is_external_exact, is_same, lowered
```

## beads_rattle/specs/Dep.antt: 28-edge-misc changed frozen lines 142-142, which the current base has changed too:

```
   -       λ all. add_page now no_db json (has_wisp all) actor (lowered id) (lowered target) (lowered kind) metadata text (kept all)
   +       λ all. add_page now no_db json (has_wisp all) actor (resolve_or (kept all) id) (resolve_target (kept all) target) (lowered kind) metadata text (kept all)
```

## beads_rattle/specs/Issues.antt: 28-edge-misc changed frozen lines 8-9, which the current base has changed too:

```
   -     all_within, byte_at, characters, contains, has_white, is_blank, is_digit, is_empty, is_less, is_same, is_utf8,
   -     lowered, natural, within
   +     all_within, byte_at, characters, contains, has_white, is_blank, is_digit, is_empty, is_external_exact, is_less,
   +     is_same, is_utf8, lowered, natural, within
```

## beads_rattle/specs/Listing.antt: 28-edge-misc changed frozen lines 8-8, which the current base has changed too:

```
   - from Rattle.beads_rattle.specs.Text use all_within, is_same, least, lowered, too_large
   + from Rattle.beads_rattle.specs.Text use all_within, is_external_exact, is_same, least, lowered, too_large
```

## beads_rattle/specs/Relations.antt: 28-edge-misc changed frozen lines 9-9, which the current base has changed too:

```
   - from Rattle.beads_rattle.specs.Issues use is_among, is_terminal, no
   + from Rattle.beads_rattle.specs.Issues use is_among, is_terminal, last, no
```

## beads_rattle/specs/Reopen.antt: 28-edge-misc changed frozen lines 13-13, which the current base has changed too:

```
   -     clean, comment_of, file_after, gone, is_comment_refused, lowered_all
   +     clean, comment_of, file_after, gone, is_comment_refused
```

## beads_rattle/src/changing.rt: 28-edge-misc changed frozen lines 16-17, which the current base has changed too:

```
   -     all_within, at, behind, contains, front, is_blank, is_digit, is_less, is_same, is_utf8, is_whole, lowered, natural, starts,
   -     white_at, within,
   +     all_within, at, behind, contains, front, is_blank, is_digit, is_external_exact, is_less, is_same, is_utf8,
   +     is_whole, lowered, natural, starts, unicode_lower, white_at, within,
```

## beads_rattle/src/create.rt: 28-edge-misc changed frozen lines 1104-1105, which the current base has changed too:

```
   -     let lost = is_any_lost(&issues, &needs(new));
   -     if bad_texts | lost {
   +     let bad_ext = is_dry_ext_refused(&new.texts);
   +     let lost = is_any_lost(&issues, &needs(&issues, new));
   +     if bad_texts | bad_ext | lost {
```

## beads_rattle/src/create.rt: 28-edge-misc changed frozen lines 1109-1111, which the current base has changed too:

```
   -         if is_dry_ext_refused(&new.texts) {
   -             return Err(0);
   -         }
```

## beads_rattle/src/dep.rt: 28-edge-misc changed frozen lines 336-336, which the current base has changed too:

```
   -     add_page(clock, no_db, json, is_wisp, actor, &lowered(id), &lowered(target), &lowered(kind), metadata, text, &kept(all))
   +     let issues = kept(all);
   +     let rid = resolve_or(&issues, id);
   +     let rtarget = resolve_target(&issues, target);
   +     add_page(clock, no_db, json, is_wisp, actor, &rid, &rtarget, &lowered(kind), metadata, text, &issues)
```

## beads_rattle/src/issues.rt: 28-edge-misc changed frozen lines 344-345, which the current base has changed too:

```
   - fn is_dependency(id: &[u8], parts: &[Part]) -> bool
   -     ensures { result ≡ twin.is_dependency id.now parts.now }
   + fn is_dep_shape(parts: &[Part]) -> bool
   +     ensures { result ≡ twin.is_dep_shape parts.now }
```

## shell/src/lib.rt: 28-edge-misc added lines where the current base has changed the lines on both sides:

```
   +     let how = match command {
   +         Command::Ready | Command::Blocked => store::Use::Ready,
   +         Command::Show => store::Use::Show,
   +         _ => store::Use::Read,
   +     };
```

## shell/src/lib.rt: 28-edge-misc changed frozen lines 1679-1683, which the current base has changed too:

```
   -     };
   -     let how = match command {
   -         Command::Ready | Command::Blocked => store::Use::Ready,
   -         Command::Show => store::Use::Show,
   -         _ => store::Use::Read,
```

## shell/src/saidlist.rt: 28-edge-misc changed frozen lines 215-219, which the current base has changed too:

```
   -         if cli_json || robot || explicit == Some(Format::Json) {
   -             return None; // the JSON reads, with `--fields` too: slice 03's `sifting` answers them (found at the join, 12-22)
   -         }
   -         if fields.is_some() {
   -             return Some(fail("error: the port doesn't take --fields with JSON output\n", 7));
   +         if cli_json || robot || explicit == Some(Format::Json) || fields.is_some() {
   +             return None; // the JSON reads, with `--fields` too: slice 03's `sifting` answers them
```

## shell/src/saidlist.rt: 28-edge-misc added lines where the current base has changed the lines on both sides:

```
   +     let how = match level {
   +         Level::Ready | Level::Blocked => store::Use::Ready,
   +         _ => store::Use::Read,
   +     };
```

## shell/src/saidlist.rt: 28-edge-misc changed frozen lines 251-254, which the current base has changed too:

```
   -     };
   -     let how = match level {
   -         Level::Ready | Level::Blocked => store::Use::Ready,
   -         _ => store::Use::Read,
```

## shell/src/sifting.rt: 28-edge-misc changed frozen lines 177-177, which the current base has changed too:

```
   -     let is_json = json || robot || named == "json";
   +     let env_fmt = if !json && !robot && !quiet { crate::toon::env_format() } else { None };
   +     let is_json = json || robot || named == "json" || env_fmt == Some(crate::toon::Format::Json);
```

