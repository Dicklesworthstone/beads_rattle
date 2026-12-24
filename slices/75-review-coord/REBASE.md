# Rebase of 75-review-coord onto the newest join

Your tree is now the joined port (join-41: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 19 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/75-review-coord.round2a`, to read.

## beads_rattle/specs/DbWrite.antt: 75-review-coord changed frozen lines 20-20, which the current base has changed too:

```
   -     dbwrite-GateRule as GateRule, dbwrite-QuerySaved as QuerySaved
   +     dbwrite-GateRule as GateRule, dbwrite-QuerySaved as QuerySaved,
   +     gate-PolicyGateSpec as PolicyGateSpec, gate-PolicyTrans as PolicyTrans
```

## beads_rattle/src/setup_more.rt: 75-review-coord changed frozen lines 1046-1046, which the current base has changed too:

```
   - fn is_ready_in(now: u64, deferred_too: bool, statuses: &[Vec<u8>], it: &Issue, reasons: &[Vec<u8>]) -> bool
   + pub fn is_ready_in(now: u64, deferred_too: bool, statuses: &[Vec<u8>], it: &Issue, reasons: &[Vec<u8>]) -> bool
```

## shell/src/coordination.rt: 75-review-coord changed frozen lines 5-5, which the current base has changed too:

```
   - use crate::{amount, asked, fail, issues, setup, store, write};
   + use crate::{amount, asked, dbpath, fail, issues_with_target, setup, store, write, RULED, UNSURE};
   + use beads_rattle::auditing::Exemption;
   + use beads_rattle::coordination::CapRule;
```

## shell/src/dbwrite.rt: 75-review-coord changed frozen lines 15-16, which the current base has changed too:

```
   -     import_full_answer, import_recovery_answer, merge_answer, query_delete, query_save, reconcile_apply_text, CapPolicy,
   -     GateRule,
   +     gate_report_policy, import_full_answer, import_recovery_answer, merge_answer, query_delete, query_save,
   +     reconcile_apply_text, CapPolicy, GateRule,
```

## shell/src/dbwrite.rt: 75-review-coord changed frozen lines 1666-1666, which the current base has changed too:

```
   -     let Some(locks) = write::locked(workspace, wait, it.no_db, it.no_import, false, it.no_db) else {
   +     let Some(mut locks) = write::locked(workspace, wait, it.no_db, it.no_import, false, it.no_db) else {
```

## shell/src/dbwrite.rt: 75-review-coord changed frozen lines 1715-1724, which the current base has changed too:

```
   -     let mut db = match locks.state.as_ref() {
   -         Some(st) if !store::is_replaced(st) && st.olds.is_none() && !st.is_empty_db => sqlwrite::db_from_state(st),
   -         _ => {
   -             let mut fresh = sqlwrite::db_empty();
   -             let src = file_there().ok().flatten().unwrap_or(Vec::new());
   -             if !sqlwrite::populate_from_jsonl(&mut fresh, &src, &now_db, cfg_prefix.as_deref(), false) {
   -                 return fail("error: cannot parse .beads/issues.jsonl\n", 7);
   -             }
   -             fresh
   -         }
   +     let file_opt = match file_there() {
   +         Ok(f) => f,
   +         Err(()) => return fail("error: cannot read .beads/issues.jsonl\n", 7),
   +     };
   +     let mut db = match hydrate_db_with_import(
   +         line,
   +         locks.state.as_mut(),
   +         file_opt.as_deref(),
   +         it.no_import,
   +         &now_db,
   +         cfg_prefix.as_deref(),
   +     ) {
   +         Ok(d) => d,
   +         Err(code) => return code,
```

## shell/src/dbwrite.rt: 75-review-coord changed frozen lines 1727-1738, which the current base has changed too:

```
   -     // Resolve issue ID (case-insensitive)
   -     let want_id = lowered(raw_id);
   -     let mut found_id: Option<Vec<u8>> = None;
   -     for r in sqlwrite::db_rows(&db, "issues").iter() {
   -         if let Some(iid) = store::text_of(&r.values, 0) {
   -             if is_same(&lowered(iid), &want_id) {
   -                 found_id = Some(iid.to_vec());
   -                 break;
   -             }
   -         }
   -     }
   -     let Some(issue_id) = found_id else {
   +     // Resolve issue ID (exact ci, prefix-expanded, or unique partial)
   +     let Some(issue_id) = resolve_db_issue_id(&db, cfg_prefix.as_deref(), raw_id) else {
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 19-19, which the current base has changed too:

```
   - ) -> Result<(Vec<u8>, Vec<GateRecord>, Vec<LegacyGate>), &'static str> {
   + ) -> Result<(Vec<u8>, Vec<GateRecord>, Vec<LegacyGate>, Vec<GateRev>), &'static str> {
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 21-21, which the current base has changed too:

```
   -         return Ok((file.unwrap_or(b"").to_vec(), Vec::new(), Vec::new()));
   +         return Ok((file.unwrap_or(b"").to_vec(), Vec::new(), Vec::new(), Vec::new()));
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 46-46, which the current base has changed too:

```
   -     Ok((text, history, legacy))
   +     Ok((text, history, legacy, revs))
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 87-91, which the current base has changed too:

```
   -     if let Ok(pol) = setup::load_policy() {
   -         if pol.has_workflow_gates {
   -             return Some(fail(RULED, 7));
   -         }
   -     }
   +     let Ok(trans) = setup::load_gate_transitions() else {
   +         return Some(fail(RULED, 7));
   +     };
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 114-114, which the current base has changed too:

```
   -     let (text, history, legacy) = match db_name {
   +     let (text, history, legacy, revs) = match db_name {
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 119-119, which the current base has changed too:

```
   -         None => (file.unwrap_or(Vec::new()), Vec::new(), Vec::new()),
   +         None => (file.unwrap_or(Vec::new()), Vec::new(), Vec::new(), Vec::new()),
```

## shell/src/gate.rt: 75-review-coord changed frozen lines 124-124, which the current base has changed too:

```
   -     Some(match gate_list(it.json || it.toon, id, &history, &legacy, &text) {
   +     Some(match gate_list(it.json || it.toon, id, &history, &legacy, &revs, &trans, &text) {
```

## shell/src/setup.rt: 75-review-coord added lines where the current base has changed the lines on both sides:

```
   +         let mut after_spaces = 1usize;
   +         while after_spaces < line.content.len() && byte(line.content, after_spaces) == 32 {
   +             after_spaces = after_spaces.saturating_add(1);
   +         }
   +         let item_col = seq_indent.saturating_add(after_spaces);
```

## shell/src/setup.rt: 75-review-coord added lines where the current base has changed the lines on both sides:

```
   +         } else if byte(val_raw, 0) != 91
   +             && byte(val_raw, 0) != 123
   +             && byte(val_raw, 0) != 33
   +             && colon(val_raw).is_some()
   +         {
   +             let c = colon(val_raw)?;
   +             let raw_k = stripped(val_raw.get(..c).unwrap_or(b""));
   +             let (key_bytes, is_str) = parse_yaml_key(raw_k)?;
   +             let mut entries: Vec<(Vec<u8>, YamlVal)> = Vec::new();
   +             let seen_keys: Vec<Vec<u8>> = vec![key_bytes.clone()];
   +             let first_val_raw = uncommented(val_raw.get(c.saturating_add(1)..).unwrap_or(b""));
   +             let first_val = parse_yaml_map_val(lines, pos, item_col, first_val_raw, depth.saturating_add(1))?;
   +             if is_str {
   +                 entries.push((key_bytes, first_val));
   +             }
   +             let item = parse_yaml_map_more(lines, pos, item_col, depth.saturating_add(1), entries, seen_keys)?;
   +             items.push(item);
```

## shell/src/setup.rt: 75-review-coord added lines where the current base has changed the lines on both sides:

```
   +     parse_yaml_map_more(lines, pos, map_indent, depth, Vec::new(), Vec::new())
   + }
   + 
   + #[partial]
   + fn parse_yaml_map_more(
   +     lines: &[YamlLine<'_>], pos: &mut usize, map_indent: usize, depth: usize,
   +     mut entries: Vec<(Vec<u8>, YamlVal)>, mut seen_keys: Vec<Vec<u8>>,
   + ) -> Option<YamlVal> {
```

## shell/src/setup.rt: 75-review-coord changed frozen lines 691-692, which the current base has changed too:

```
   -     let mut entries: Vec<(Vec<u8>, YamlVal)> = Vec::new();
   -     let mut seen_keys: Vec<Vec<u8>> = Vec::new();
```

## shell/src/setup.rt: 75-review-coord changed frozen lines 727-759, which the current base has changed too:

```
   -         let val = if val_raw.len() == 0 {
   -             let save = *pos;
   -             if !skip_ignorable(lines, pos) {
   -                 return None;
   -             }
   -             if let Some(next) = lines.get(*pos) {
   -                 if next.indent == map_indent && is_item(next.content) {
   -                     parse_yaml_seq(lines, pos, map_indent, depth.saturating_add(1))?
   -                 } else if next.indent > map_indent {
   -                     parse_yaml_node(lines, pos, next.indent, depth.saturating_add(1))?
   -                 } else {
   -                     *pos = save;
   -                     YamlVal::Null
   -                 }
   -             } else {
   -                 YamlVal::Null
   -             }
   -         } else if let Some((folded, chomp, ind)) = parse_block_header(val_raw) {
   -             let s = parse_block_scalar(lines, pos, map_indent, folded, chomp, ind)?;
   -             YamlVal::Scalar(s)
   -         } else {
   -             let v = parse_yaml_scalar(val_raw)?;
   -             let mut look = *pos;
   -             if !skip_ignorable(lines, &mut look) {
   -                 return None;
   -             }
   -             if let Some(look_line) = lines.get(look) {
   -                 if look_line.indent > map_indent {
   -                     return None;
   -                 }
   -             }
   -             v
   -         };
   +         let val = parse_yaml_map_val(lines, pos, map_indent, val_raw, depth)?;
```

