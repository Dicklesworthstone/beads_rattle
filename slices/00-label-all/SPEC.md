
## S20. `label list-all`

A read, from the same text as `list` (S13.3).

- **S20.1** Each label of an issue counts once, also of a closed issue, but not of a tombstone or a wisp. The labels come in the order of
  their bytes. Cases: tally_json, tally_json_no_db, tally_json_one, tally_json_twice_on_one, tally_json_tombstone_alone, tally_json_ten,
  tally_json_bad_line, tally_text_bad_line
- **S20.2** `--json` prints an array of objects with `label` and `count` on one line, also if it is empty. `-q` changes nothing there.
  There is no `--robot`, and no word. Cases: tally_json_none, tally_json_empty, tally_json_quiet, tally_robot, tally_word,
  tally_json_toon_asked, tally_json_in_colors
- **S20.3** Without it: `Labels (N total):`, and a line for each, with `issue` for one and `issues` for any other number; or
  `No labels in project.` With `-q` nothing. DISC-034: another format that a variable asks for, and colors.
  Cases: tally_text, tally_text_*
