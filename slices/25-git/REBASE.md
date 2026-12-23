# Rebase of 25-git onto the newest join

Your tree is now the joined port (join-10: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 3 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/25-git.round2a`, to read.

## shell/src/lint.rt: 25-git changed frozen lines 264-269, which the current base has changed too:

```
   -         let has_git = has_git_repo(&start);
   -         return Some(match orphans(it.json, it.quiet, has_git, &Some(text)) {
   -             Ok(out) => write_out(&out, 0),
   -             Err(0) => fail("error: br orphans needs git to scan commits beside a .git repository (DISC-050)\n", 7),
   -             Err(at) => fail(&format!("error: line {at} of .beads/issues.jsonl is refused\n"), 7),
   -         });
   +         let details = own_flag(line, "--details");
   +         let default_prefix = configured_default_prefix();
   +         let commits = match gitread::collect_orphan_commits(Path::new(".beads/issues.jsonl"), Path::new(".beads")) {
   +             Ok(Some(c)) => c,
   +             Ok(None) => Vec::new(),
   +             Err(()) => {
   +                 return Some(fail(
   +                     "error: br orphans needs git to scan commits in this unsupported git repository format (DISC-050)\n",
   +                     7,
   +                 ));
   +             }
   +         };
   +         let out = match orphans_git(it.json, it.quiet, details, &default_prefix, &commits, &text) {
   +             Ok(out) => out,
   +             Err(at) => return Some(fail(&format!("error: line {at} of .beads/issues.jsonl is refused\n"), 7)),
   +         };
   +         let status = write_out(&out, 0);
   +         if status != 0 || !fix {
   +             return Some(status);
   +         }
   +         let rows = match core_issues::read(&text) {
   +             Ok(all) => orphans_rows_of(&default_prefix, &commits, &core_issues::kept(all)),
   +             Err(_) => Vec::new(),
   +         };
   +         if rows.len() == 0 {
   +             return Some(0);
   +         }
   +         if write_out(b"\nInteractive close mode:\n", 0) != 0 {
   +             return Some(1);
   +         }
   +         let stdin = io::stdin();
   +         let mut reader = stdin.lock();
   +         for row in &rows {
   +             let mut prompt = b"Close ".to_vec();
   +             push_clean(&mut prompt, &row.id);
   +             prompt.extend_from_slice(b" (");
   +             push_clean(&mut prompt, &row.title);
   +             prompt.extend_from_slice(b")? [y/N] ");
   +             if io::stdout().write_all(&prompt).is_err() || io::stdout().flush().is_err() {
   +                 return Some(1);
   +             }
   +             let mut ans = String::new();
   +             if reader.read_line(&mut ans).is_ok() {
   +                 let norm = ans.trim().to_ascii_lowercase();
   +                 if norm == "y" || norm == "yes" {
   +                     return Some(fail(
   +                         "error: interactive close via orphans --fix (answering yes) is not supported by the port (DISC-050)\n",
   +                         7,
   +                     ));
   +                 }
   +                 let mut skipped = b"  Skipped ".to_vec();
   +                 push_clean(&mut skipped, &row.id);
   +                 skipped.push(10);
   +                 if write_out(&skipped, 0) != 0 {
   +                     return Some(1);
   +                 }
   +             }
   +         }
   +         return Some(0);
```

## shell/src/lint.rt: 25-git changed frozen lines 397-398, which the current base has changed too:

```
   -         let has_git = has_git_marker(&beads_dir);
   -         return Some(match vcs_status(it.json, it.quiet, true, false, false, has_git, timeout_ms, &label) {
   +         let db_name = setup::database_name();
   +         let info = match gitread::collect_vcs_runtime(&beads_dir, db_name.as_deref()) {
   +             Ok(info) => info,
   +             Err(()) => {
   +                 return Some(fail(
   +                     "error: br vcs-status --runtime-files encountered an unsupported git repository format (DISC-050)\n",
   +                     7,
   +                 ));
   +             }
   +         };
   +         return Some(match vcs_runtime_git(it.json, it.quiet, timeout_ms, &label, &info) {
```

## shell/src/lint.rt: 25-git changed frozen lines 471-472, which the current base has changed too:

```
   -     let has_git = if parent_exists { has_git_marker(&parent) } else { false };
   -     Some(match vcs_status(it.json, it.quiet, false, external, !parent_exists, has_git, timeout_ms, &label) {
   +     let info = match gitread::collect_vcs_export(&parent, &path, file_name) {
   +         Ok(info) => info,
   +         Err(()) => {
   +             return Some(fail(
   +                 "error: br vcs-status encountered an unsupported git repository format (DISC-050)\n",
   +                 7,
   +             ));
   +         }
   +     };
   +     Some(match vcs_export_git(it.json, it.quiet, external, timeout_ms, &label, &info) {
```

