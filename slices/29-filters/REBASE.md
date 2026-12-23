# Rebase of 29-filters onto the newest join

Your tree is now the joined port (join-10: round 1 and the round-2 slices joined so far) with your
slice joined in. At the 7 points below your change was NOT applied, because another slice changed the same lines:
the tree has the other slice's version there. `-` lines are what the frozen base had, `+` lines what YOUR change made of them.
Read the tree's version at each point and bring your change's intent in on top of it, keeping what the other slice added.
Your old tree is beside it, as `trees/29-filters.round2a`, to read.

## beads_rattle/src/sifting.rt: 29-filters changed frozen lines 1328-1328, which the current base has changed too:

```
   - fn is_good_ready_query(query: &ReadyQuery, issues: &[Issue]) -> bool
   + pub fn is_good_ready_query(query: &ReadyQuery, issues: &[Issue]) -> bool
```

## shell/src/saidlist.rt: 29-filters changed frozen lines 219-219, which the current base has changed too:

```
   -             return Some(fail("error: the port doesn't take --fields with JSON output\n", 7));
   +             return None; // S48.1: `BR_OUTPUT_FORMAT=json` + `--fields` is handled by `sifting::run`.
```

## shell/src/sifting.rt: 29-filters changed frozen lines 173-180, which the current base has changed too:

```
   -     let named = match &format {
   -         Some(name) => name.as_str(),
   -         None => "text",
   -     };
   -     let is_json = json || robot || named == "json";
   -     let is_silent = !is_json && quiet && (named == "text" || named == "csv");
   -     if !is_json && !is_silent {
   -         return None;
   +     let effective = resolve_format(line.level, cli_json, robot, quiet, explicit, toon::env_format());
   +     let is_struct = effective == Format::Json || effective == Format::Toon;
   +     let has_fields = fields.is_some();
   + 
   +     // Text output to a terminal uses ANSI colors / rich tables / terminal-width truncation (DISC-037).
   +     if effective == Format::Text && !quiet && io::stdout().is_terminal() {
   +         return Some(fail("error: br formats text for a terminal here, and the port doesn't: add --json or -q\n", 7));
```

## shell/src/sifting.rt: 29-filters changed frozen lines 257-257, which the current base has changed too:

```
   -                 json: is_json,
   +                 json: is_struct,
```

## shell/src/sifting.rt: 29-filters changed frozen lines 288-288, which the current base has changed too:

```
   -                 json: is_json,
   +                 json: is_struct,
```

## shell/src/sifting.rt: 29-filters changed frozen lines 314-314, which the current base has changed too:

```
   -             ready(clock, &query, &text)
   +             match effective {
   +                 Format::Json | Format::Toon => ready(clock, &query, &text),
   +                 Format::Text | Format::Csv => ready_text(clock, &query, &text),
   +             }
```

## shell/src/sifting.rt: 29-filters changed frozen lines 322-322, which the current base has changed too:

```
   -                 json: is_json,
   +                 json: is_struct,
```

