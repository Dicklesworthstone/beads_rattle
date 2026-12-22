# Spec of `ready`, `blocked`, `show`, `list`, `comments`, `dep cycles` and `search`, with `--json`

<!-- Every clause comes from a run of the original or from its source, and names its cases behind "Cases:".
     spec_cases.py compares the names with cases.tsv. -->

Original: br 0.7.6. Goldens: `goldens.json`, 949 cases. `ready` and `blocked` are asked with `--no-db`, and the others with a
database that has just read the file. For `show` that makes a difference (DISC-015), and for the other four none is known. The definitions are in `beads_rattle/specs/`, under the same numbers.
*Refused* means: nothing on standard output, and a status other than 0. `br` says no line number that can be relied on, so the
goldens don't show which line.

## S1. The command line

- **S1.1** The line is read as clap 4.6.7 reads `br`'s arguments (`src/cli/mod.rs` at the tag), in `shell/src/line.rt`. The port
  answers `ready`, `blocked`, `show`, `list`, `search`, `comments` (also as `comment`), `comments list`, `comments add` and
  `dep cycles`. An option is `--name value` or `--name=value`, and one with a short name also `-n value`, `-nvalue` or `-n=value`.
  Short names go together, and the last of them may take a value (`-as open`). The twelve global options come before the command
  or after it, and in `comments add` the later `--actor` counts. After `--` each word is a word. A value doesn't begin with `-`,
  but for `-` alone and the text of `-m`. Wrong use, status 2, is each thing that clap refuses: a word that is no command and has
  no place; an option of another command, or a long name cut short; a value that is missing, or that the option's parser refuses
  (a number below 0 or above 2^64 - 1, a sort or a format outside its list, a priority above 255); an option twice in one place,
  but `-v` and the lists; `--json=…`; and options that exclude each other. `--help` decides where clap meets it first (DISC-023).
  `--no-auto-flush` and `--no-daemon` change nothing. DISC-015: `show` refuses `--no-db`.
  Cases: cli_*, show_unknown, show_limit, show_status, show_no_flush, show_no_db, list_unknown, list_id, list_twice,
  list_limit_twice, comments_limit, comments_no_flush, comments_no_db, comments_no_db_first, cycles_no_db, cycles_twice,
  cycles_unknown, cycles_word, cycles_limit, cycles_no_word, search_no_db, search_no_flush, search_unknown, search_like_an_option
- **S1.2** `--sort` is `hybrid`, which is the default, `priority` or `oldest`. Cases: cli_sort_bad, order_by_*
- **S1.3** `--limit` is a `u64`, and 0 is no limit. Without it, `ready` has no limit, and `blocked` has 50.
  Cases: cli_limit, cli_limit_*, order_limit, order_ready_51, order_blocked_51, order_blocked_limit, order_blocked_limit_*

- **S1.4** `show` takes ids, at least one, and shows the issues in the order of the ids, also one twice. An id is there if an issue has
  it, in any case of ASCII letters. If one isn't there, or is a wisp's, nothing is shown. DISC-012: `br` also takes a part of an id.
  Cases: show_two, show_same_twice, show_upper, show_child, show_missing, show_second_missing, show_empty_id, show_no_issues,
  show_nothing, show_wide_id, show_wisp, show_ephemeral, show_part_*, show_spaces, show_upper_wide
- **S1.5** `list` takes `--status`, `--type` and `--label`, each as often as one likes, `--all`, and `--limit`, which is 0 if it isn't
  there. `-s`, `-t`, `-l` and `-a` are short for them. A value doesn't begin with `-`.
  Cases: list_short_options, list_limit_*, list_status_option, list_51
- **S1.6** `comments` takes one id, as `show` does (S1.4), and perhaps the word `list` before it. Without an id it is refused, and after
  `list` that is wrong use. Cases: comments_list, comments_short, comments_upper, comments_missing, comments_wisp, comments_part,
  comments_no_id, comments_list_no_id, comments_two_ids, comments_list_two_ids
- **S1.7** `dep cycles` takes `--include-closed`, which also shows the cycles that are over, and `--blocking-only`, which changes nothing
  but the field that repeats it. Cases: cycles_both, cycles_blocking
- **S1.8** `search` takes one text, `--all`, and `--limit`, which is 50 if it isn't given. White space around the text doesn't count. Then the text
  may not be empty, or have bytes beyond ASCII (DISC-016), and the limit has to be below 2^63 - 1, since `br` asks its database for one more.
  Cases: search_white, search_wide_white, search_empty, search_blank, search_wide, search_no_word, search_two_words, search_limit_*,
  search_fifty_one, search_command, search_all_short, search_empty_and_refused
- **S1.9** What the port prints in place of `br`'s other forms. `--robot`, and `--format json`, are `--json`, and `--json` and
  `--robot` win over another `--format`. With JSON, `-q`, `-v`, `--no-color`, `--wrap`, `--no-wrap`, `--stats`, `--long`,
  `--pretty`, `--tree` and `--detailed` change nothing: they are about text or TOON. On a read, `--actor` and `--lock-timeout`
  change nothing. With `-q` and text or CSV, `br` finds its answer and prints nothing: the same status, and an empty output.
  `dep cycles` ends with 5 for a cycle there too. A file that `br` refuses with 5, as where an issue depends on itself, is
  refused (7) in each format. DISC-023: help and version. DISC-024: the commands and options that the port
  doesn't take, and every output but JSON. Cases: cli_ready_robot, cli_ready_robot_json, cli_ready_robot_format,
  cli_ready_robot_format_text, cli_ready_format, cli_ready_format_eq, cli_ready_format_text_json, cli_blocked_robot,
  cli_blocked_format, cli_show_format, cli_list_format, cli_search_format, cli_ready_quiet, cli_ready_quiet_text,
  cli_ready_quiet_format_text, cli_blocked_quiet_text, cli_show_quiet_text, cli_list_quiet_text, cli_list_quiet_csv,
  cli_search_quiet_text, cli_search_quiet_csv, cli_comments_quiet_text, cli_comments_list_quiet_text, cli_dep_cycles_quiet_text,
  cli_dep_cycles_quiet_text_none, cli_show_quiet_text_missing, cli_comments_quiet_text_missing, cli_list_quiet_text_empty_status,
  cli_ready_wrap, cli_ready_stats, cli_blocked_detailed, cli_blocked_wrap, cli_blocked_stats, cli_show_wrap, cli_show_no_wrap,
  cli_show_stats, cli_list_long, cli_list_pretty, cli_list_tree, cli_list_wrap, cli_list_stats, cli_search_long,
  cli_search_pretty, cli_search_tree, cli_search_wrap, cli_search_stats, cli_comments_wrap, cli_comments_list_wrap, cli_list_verbose, cli_list_no_color,
  cli_list_actor, cli_list_lock_timeout, cli_help, cli_version, cli_ready_text, cli_ready_brief_description

## S2. Input

### S2.1 Text

The bytes of each line have to be UTF-8: no overlong form, no surrogate, nothing above U+10FFFF. A byte order mark is refused.
Cases: text_bad_utf8, text_utf8_*, text_bom

### S2.2 Lines

A line ends with LF or with the file. A line with nothing but JSON's white space is skipped. Any other line is one issue, and the
first bad one refuses the file.
Cases: text_empty, text_empty_blocked, text_no_newline, text_crlf, text_blank_lines, text_spaces_around, text_conflict,
text_two_on_a_line, two_faults_line_then_id

### S2.3 JSON

- **S2.3.1** Numbers as in RFC 8259: no leading zero, no `+`, a digit on both sides of the dot. Cases: json_number_*
- **S2.3.2** Text: the eight short escapes, and `\u` with four hexadecimal digits, of which a surrogate pair is one character.
  Half a pair is refused, as is a control character. DISC-003: so is `\u0000`, also where `br` ignores it.
  Cases: json_escapes, json_escape_*, json_tab_in_string, json_string_*, json_delete_raw, json_nul, json_nul_*, json_lone_*,
  json_pair_then_low, json_high_escape_slash, json_capital_hex
- **S2.3.3** The words are `true`, `false` and `null`, in lower case. Cases: json_word_*, json_words
- **S2.3.4** The grammar of arrays and objects, to a depth of 127. DISC-002: `br` ignores the depth of what it ignores.
  Cases: json_array_*, json_object_comma, json_object_open, json_comma_*, json_colon_twice, json_no_colon, json_key_number, json_wrong_close,
  json_not_closed, json_after, json_nested, json_deep, json_deep_wrong, json_cut, json_spaces, json_carriage_return
- **S2.3.5** A line is an object. Cases: json_array, json_scalar, json_empty_object

### S2.4 Fields

40 fields of an issue are known, and a known field is there once at most. Any other field is ignored, however often it is there.
The source at HEAD knows four more, `closed_by`, `closed_by_agent_name`, `closed_by_harness` and `closed_by_model`. The binary doesn't.
`id`, `title`, `created_at` and `updated_at` have to be there. `null` counts as absent for what is optional, and is refused
elsewhere. Cases: field_ignored_*, field_missing_*, field_null_*, field_nulls, field_twice, field_twice_*, field_unknown, json_escape_key

### S2.5 Types

Each known field has one type. Whole numbers are written with digits only, and -0 isn't one. They fit in an `i32`, and a
comment's number in an `i64`. `source_repo` and `agent_context` aren't empty. Cases: field_empty_source_repo, field_empty_agent_context, field_type_*, field_i32_*, field_gates, field_gates_text, field_priority_exponent, field_all,
field_odd_texts

### S2.6 Dates

- **S2.6.1** `2026-01-02T03:04:05`, where `t` or a space may stand for `T`. The day has to be in the calendar. DISC-004: a second
  60 and looser forms are refused. Cases: date_bad_*, date_space, date_lower, date_leap_day, date_leap_day_400, date_leap_second,
  date_leap_second_fraction, date_one_digit, date_plus_year, date_space_before, date_space_zone, date_two_spaces, date_word
- **S2.6.2** Then perhaps a dot and digits, of which nine count. Cases: date_fraction_*
- **S2.6.3** Then `Z`, `z`, or a sign, two digits, a colon and two digits, 23:59 at most. The date is that moment in UTC, and in
  the years 0 to 9999. Cases: date_offset_*, date_new_year_*, date_leap_back, date_leap_on, date_leap_on_29, date_common_back,
  date_century_back, date_month_*, date_short_offset, date_unicode_minus, date_year_*
- **S2.6.4** If `updated_at` is before `created_at`, `created_at` takes its place. Cases: date_updated_first, date_updated_first_by_zone
- **S2.6.5** A closed issue or a tombstone isn't closed before it was created. Without `closed_at`, its `updated_at` counts, as
  it was written. For other issues nothing is compared. The source at HEAD says that a tombstone is let off, too. The binary doesn't.
  Cases: date_closed_first, date_closed_first_open, date_closed_tombstone, date_closed_tombstone_without, date_closed_without,
  date_closed_with_defer

### S2.7 Ids

A prefix, `-`, a name, and perhaps numbers, each behind a dot. The last `-` ends the prefix. The prefix has 1 to 64 bytes of
`a-z 0-9 _ - . : #`, the name has 1 to 40 of `a-z 0-9`, and each number fits in a `u32`. The whole id has 105 bytes at most,
which the numbers can pass (id_length_105, id_bad_length_106, id_children_105, id_bad_children_107). No two issues of a file have
one id, also if one is a wisp. Cases: id_*

### S2.8 Limits

- **S2.8.1** A title has something other than white space, as Unicode has it, and 500 characters at most.
  Cases: limit_title_*, white_title_*
- **S2.8.2** `assignee`, `owner`, `created_by` and `source_system` have 200 characters at most.
  Cases: limit_assignee_*, limit_owner_*, limit_created_by_*, limit_source_system_*
- **S2.8.3** `priority` is 0 to 4, and `estimated_minutes` 0 to 525960. Cases: limit_priority_*, limit_minutes_*
- **S2.8.4** `external_ref` has 200 bytes at most, no white space, and no other issue has the same. If it is blank, there is none.
  DISC-008: white space around it. Cases: limit_external_ref_*, white_external_ref_*

### S2.9 Status

In lower case. `inprogress` is `in_progress`, and `done`, `complete`, `completed`, `finished` and `resolved` are `closed`. Without
one it is `open`. Any other text is a status of its own, with 50 characters at most. DISC-005: only printable ASCII without a space and
a colon. Cases: status_*

### S2.10 Type

In lower case. Without one it is `task`. 50 characters at most. DISC-005: only ASCII. Cases: type_*

### S2.11 Labels

1 to 50 bytes of `a-z A-Z 0-9 - _ :` each, in the order of their bytes, and each once. Then 64 at most. Cases: label_*

### S2.12 Dependencies

`issue_id`, `depends_on_id`, `type` and `created_at` have to be there. `issue_id` is the issue's, and `depends_on_id` isn't.
`metadata` is blank or JSON, also in the one of two that S3.2 drops, where `br` doesn't look (DISC-010). DISC-010: in it, a number with
an exponent or of more than 300 bytes is refused. DISC-007: so is a target
that begins with `external:`. Cases: dep_*, cycles_self

### S2.13 Comments

`id`, `issue_id`, `author`, `text` and `created_at` have to be there. `issue_id` is the issue's, the author has 200 bytes at most, and
neither author nor text is blank. Two comments of an issue with one number have to be equal. DISC-011: also if it isn't positive.
DISC-006: a `revision` is refused. DISC-014: so is a number above 2^62, since `br` fails on a file where it has no number left to give.
Cases: comment_*

### S2.14 Wisps

An issue with `ephemeral`, or with `-wisp-` in its id, is checked, and then it is as if it weren't there. DISC-009: its dependencies and
comments are checked, too. Cases: wisp_*

## S3. What is kept in memory

- **S3.1** For each issue what S4 to S6 need, in the order of the file. The order of the file shows nowhere.
  Cases: graph_later_line_*, graph_earlier_line_*

- **S3.2** Each dependency, of any kind. The kind is in small letters, and `_` is `-` if that makes one of the eleven kinds that `br`
  knows. Of two with the same target and kind the later one stays, and of two with one date the first.
  Cases: show_dependencies, show_pair_*, list_pair_*, show_parents_*
- **S3.3** The numbers of the comments, each comment once. Cases: show_comments_same_twice, show_comments_same_twice_first
- **S3.4** The number of its line, from which `show` and `list` print it.

## S4. Computations

### S4.1 Who is blocked

- **S4.1.1** `blocks`, `conditional-blocks` and `waits-for` block, and `parent-child` makes a child. Case doesn't count, and `_` is
  `-`. Other types do nothing here. A dependency on an issue that isn't in the file does nothing, either. Cases: kind_*, graph_missing_*
- **S4.1.2** An issue blocks others until it is closed or a tombstone. A template blocks nobody.
  Cases: graph_cycle_*, graph_template_*, graph_pinned_blocker_*, graph_same_pair_*
- **S4.1.3** A child of a blocked issue is blocked, whatever the parent's status, and so are its children.
  Cases: graph_chain_*, graph_closed_parent_*, graph_parent_cycle_*
- **S4.1.4** An epic with a child that isn't closed is blocked. That blocks nobody else. Cases: graph_epic_*

### S4.2 By whom

The reasons are `ID:STATUS`, `ID:parent-blocked` and `ID:child-open`, in the order of their bytes, and each once. What is printed is the
part before the last colon, so an id can be there twice. Cases: graph_blocked_by_parent_*, graph_refs_order

### S4.3 What is ready

An issue that isn't blocked, isn't pinned, is no template, is `open`, and whose `defer_until`, cut to the second, has come. With
`--include-deferred` also a `deferred` one, and `defer_until` doesn't count. Cases: ready_*

### S4.4 What is listed as blocked

Each issue with a reason that isn't closed or a tombstone, also a pinned one and a template. Cases: graph_blocked_lists_all_states

### S4.5 Relations

- **S4.5.1** An issue has a relation to another if one has a dependency on the other and both are in the file. A wisp isn't.
  Cases: show_dependencies, show_dependents, show_parent_wisp
- **S4.5.2** The parent is the target of the last dependency `parent-child` in the file, of those that count.
  Cases: show_parents_*, show_parent_missing

### S4.6 The rollup

How many of the issues under it have which status: its children, theirs and so on, each once, and not the issue itself. An empty status
doesn't count. The status of it all is the one that is furthest on, of those that aren't over: `in_progress`, `blocked`, `open`,
`deferred`, `draft`, and then all others, of which the last in the order of bytes leads. If all are over, it is `closed`. If nobody is under
it, there is none. Cases: show_rollup_*

### S4.7 The checklist

In `acceptance_criteria`, a line is a task if it has white space or nothing, then `-`, `*` or `+`, white space or nothing, `[`, one
character, and `]`. The character is `x` or `X`, and then the task is done, or it is white space. What follows is its text, without the white space
around it. White space is Unicode's. Lines between two fences are no tasks. A fence is a line that begins with three or more backticks or
tildes, behind white space. One that opens may have a text behind it, but no backtick behind backticks. One that closes has the same
character, at least as often, and only spaces and tabs behind it. Cases: show_checklist_*

### S4.8 What `list` shows

- **S4.8.1** No template. Without `--status` and `--all` what isn't closed or a tombstone. With `--all`, or with the status `all`, also
  what is closed. With another `--status` the issues with one of these, also if `--all` is there.
  Cases: list_default, list_all, list_empty, list_status_*, list_template, list_tombstone, list_tombstone_deleted
- **S4.8.2** One of the types, and all of the labels, in the letters that they have. Cases: list_type_*, list_label_*
- **S4.8.3** A status is read as in S2.9, but `done` and its like are no status. One that `br` doesn't know has to be some issue's, or
  nothing is shown. DISC-013: letters beyond ASCII and spaces. Cases: list_status_*

### S4.9 Counts

`dependency_count` and `dependent_count` count the relations of S4.5 in each direction. Cases: list_counts, list_dependencies, list_pair_*

### S4.10 Cycles

- **S4.10.1** An issue waits for the target of each dependency that blocks (S4.1.1), and a parent waits for its children. Here it doesn't
  matter whether one is closed, or a template. Cases: cycles_parent_*, cycles_kind_*, cycles_status_*, cycles_missing, cycles_missing_over, cycles_wisp,
  cycles_same_pair_twice, cycles_of_refused
- **S4.10.2** Two issues are in one ring if each can be reached from the other. So the rings have no issue in common, and an issue alone
  is none. Cases: cycles_none, cycles_none_over, cycles_one_way, cycles_one_way_over, cycles_tails, cycles_tails_over, cycles_long,
  cycles_long_over, cycles_long_back, cycles_long_back_over, cycles_ladder, cycles_ladder_over, cycles_empty_file
- **S4.10.3** Of each ring one way around is shown. It begins with the smallest id, goes to the smallest next one first, as deep as it
  can, and comes back from a dead end. So it needn't be the shortest, or pass all. Cases: cycles_two, cycles_two_*, cycles_three,
  cycles_three_*, cycles_smaller_*, cycles_eight, cycles_eight_*, cycles_dead_*, cycles_deep_*, cycles_seen_*, cycles_ids_*,
  cycles_by_*, cycles_crowd, cycles_crowd_over, cycles_every_arc, cycles_every_arc_over
- **S4.10.4** A ring of issues that are all closed or tombstones is over. Any other is active. Cases: cycles_closed_*

### S4.11 What is found

- **S4.11.1** An issue is found if the text is in its title, its description, its id, or the text of one of its comments. A to Z and a to z are the same,
  and no other letters are. No other field counts. Cases: search_word, search_upper, search_nothing, search_control, search_two_lines,
  search_percent, search_underscore, search_like, search_backslash, search_quotes, search_two_spaces, search_one_space, search_kelvin, search_id,
  search_id_upper, search_other_fields, search_one_letter, search_whole_title, search_longer, search_end, search_repeats, search_overlap,
  search_in_one_comment, search_between_fields
- **S4.11.2** Closed issues are shown only with `--all`. Tombstones and templates are never shown. Cases: search_all
- **S4.11.3** Without `--all`, the number of closed issues in which the text is, too, is in the answer. With it that number is 0, whatever the limit hides.
  Cases: search_word, search_limit_all, search_limit_huge_all

## S5. Output

- **S5.1** One line of JSON without spaces, and an LF. `"`, `\`, and what is below 32 are escaped, in the short form if there is one,
  and else as `\u00` and two small digits. Cases: print_*
- **S5.2** `ready` is an array. The fields of an issue are in alphabetical order, but for `prerequisites`, which is second. `labels` is
  always there. Other texts are left out if they are empty. Cases: field_all, field_empty_texts, field_blank_texts
- **S5.3** `blocked` is an object with `issues`, `total`, `limit`, `offset` and `has_more`. `total` counts all, and `has_more` says that the
  limit left some out. Cases: field_all_blocked, order_blocked_limit_equal
- **S5.4** Dates have no fraction, or three, six or nine digits of one, and end with `Z`. Cases: date_fraction_*

- **S5.5** `show` and `list` print all fields of an issue, in the order that `show_full` has. `status`, `priority`, `issue_type`,
  `created_at`, `updated_at`, `source_repo` (or `.`), `compaction_level` and `original_size` (or 0) are always there, and `labels` if there is one.
  Texts are left out if they are empty, but for `compacted_at_commit`. `closed_at` is there for what is closed, and is the last change if
  the file has none. Cases: show_least, show_full, show_empty_texts, show_blank_texts, show_nulls, show_zeros, show_negative,
  show_priority_default, show_closed, show_closed_*, show_done_without_date, show_open_with_closed_at, show_updated_first,
  show_tombstone, show_tombstone_deleted, show_template, show_pinned, show_custom, show_dates, show_not_ephemeral, show_status_is_empty,
  show_type_is_empty, list_least, list_full, list_empty_texts, list_blank_texts, list_nulls, list_zeros, list_negative,
  list_priority_default, list_closed, list_closed_*, list_done_without_date, list_open_with_closed_at, list_updated_first, list_pinned,
  list_custom, list_dates, list_type_is_empty
- **S5.6** Comments have the numbers of the file, in its order, unless an earlier comment has the number or it isn't positive. Then
  it is the greatest so far and 1. Cases: show_comments, show_comments_*
- **S5.7** `show` is an array. Behind the fields stand `dependencies`, `dependents`, `comments`, `parent`, `rollup` and
  `acceptance_items`, each only if there is something in it. Cases: show_dependencies, show_dependents, show_full
- **S5.8** `list` is an object like that of `blocked`. Behind the fields stand the two counts. Cases: list_counts, list_limit_*, list_no_db,
  list_refused_file, show_refused_file
- **S5.9** `dep cycles` is an object with the cycles that are shown, each as a list of ids that ends with the one it begins with, and five
  numbers and words about them. With `--include-closed` the active ones and those that are over follow once more, each if there are any.
  Cases: cycles_quoted_status, cycles_none_over, cycles_closed_two, cycles_closed_two_over, cycles_refused_file
- **S5.10** `comments` is an array of what `show` has under `comments`. It is empty if nobody has said anything.
  Cases: comments_none, comments_first, comments_refused_file, comments_empty_file
- **S5.11** `search` is an object with the issues as in `list`, with their two counts, the number of S4.11.3, and the limit. Cases: search_counts,
  search_refused_file, search_empty_file

## S6. Order

- **S6.1** `hybrid`: priorities 0 and 1 first, and then by `created_at`. `priority`: by priority, and then by `created_at`. `oldest`: by
  `created_at`. Ties go by id, in the order of bytes. Cases: order_hybrid, order_by_*
- **S6.2** `blocked`: by priority, then more blockers first, then the newest first, then by id. Cases: order_blocked

- **S6.3** `list`, `search`, and the relations of `show`: by priority, then the newest first, then by id. Relations to one issue stay as they are
  in the file. Cases: list_order, list_order_*, search_order, show_relations_order, show_pair_*
- **S6.4** Comments: by date, then by number. Those that `br` made itself and has read from no file since go before all others of their day
  in UTC, as its database has their dates as `2026-09-21 14:13:20` and others' as `2026-09-21T14:13:20Z`, and it sorts by that text. The
  file doesn't tell which they are, so the shell gives the core their numbers, also where the rows say no more than the file. With
  `--no-db` nobody knows them, and all go by their dates. Cases: show_comments, comments_list, db_show_lived_agreed,
  db_comments_lived_agreed, db_comments_lived_agreed_no_db, db_*_lived_whole*, db_show_lived_own, db_comments_lived_own, db_show_lived_turned,
  db_comments_lived_turned
- **S6.5** Cycles: by their smallest id, in the order of bytes. Cases: cycles_separate, cycles_separate_over

## S7. Numbers

- **S7.1** Dates count in seconds, from 1 March of the year -400. With the years 0 to 9999 that is below 2^39. Cases: ready_defer,
  ready_defer_included

## S8. Effects

- **S8.1** One file is read, and nothing is written but the answer. Status 0 with the answer, 2 for wrong use, and 7 if the file is
  refused, with one line on standard error. DISC-001. Cases: cli_unknown
- **S8.2** `dep cycles` has status 5 with its answer if a cycle is active, whether it is shown or not. Cases: cycles_two, cycles_closed_two

## S9. Which error wins

Every refusal looks the same: status 7 and nothing on standard output. The port names the first line that it refuses, or says that the
question can't be answered.
Cases: two_faults_line_then_id

## S10. Oddities

Copied, since nobody has said otherwise:

- **S10.1** An id can be twice in `blocked_by`, and then counts twice. Cases: graph_blocked_by_parent_blocked
- **S10.2** A blocker that isn't in the file doesn't block. The query in `br`'s source says the opposite, but the import has removed such
  dependencies before. Cases: graph_missing_ready
- **S10.4** `show` numbers comments as a new database would (S5.6). One that has been in use may have others, where two issues of the file
  have a comment with one number, and then `br` prints those (S13.3.10). Cases: show_comments_clash_*
- **S10.3** A child of a closed issue that has an open blocker is blocked. Cases: graph_closed_parent_ready

## S11. What is slow in the original

- **S11.1** Each run with `--no-db` imports the file into a new database, and asks that. With a database it does so once for each change of
  the file.

## S12. `comments add`, the first command that writes

`br` runs with its database, as agents run it, in a folder that has only the file: so what it writes is what a database that has just
read the file writes. The answer is standard output, the status, and the files after the command (legacy/oracle.py prints them).

- **S12.1** The file is read as for the commands that read, and a write refuses more: an id that isn't in the file or is a wisp's,
  and a tombstone. Two equal comments of an issue with one number are written once (S3.3). The id is whole, in any case (S1.4);
  `br` also takes the end of one (DISC-012). Cases: add_missing, add_tombstone, add_comments_renumbered, add_empty_file,
  add_refused_file, add_upper_id, add_partial_id, add_export_comments_same_twice, add_wisps_*, add_random_*
- **S12.2** The text: the file of `--file`, or `-m`/`--message`, or the words, joined by one space, in that order. Refused if it is
  blank, holds a NUL, or the file can't be read or isn't UTF-8. `-f -` reads standard input. Cases: add_words,
  add_message*, add_file*, add_stdin_*, add_no_text, add_empty, add_blank, add_wide_blank, add_escapes, add_text_like_option
- **S12.3** The author: `--author` unless it is blank, then the actor of S12.4 if it comes from `--actor`, `BD_ACTOR` or the config,
  then the first of `BD_ACTOR`, `BEADS_ACTOR`, `USER`, `LOGNAME`, `USERNAME` that isn't blank, then `unknown`. Refused if longer than
  200 bytes. Cases: add_author*, add_actor, add_env_*, add_config_actor
- **S12.4** The actor, in `last-touched`: `--actor`, `BD_ACTOR` or `actor` of `.beads/config.yaml`, then `USER`, then `unknown`.
  The first of the three that is there decides, also if it is blank, and is trimmed; in the file, YAML's quotes and a comment
  after ` #` are not part of it. Cases: add_env_*, add_actor, add_author_and_actor, add_config_actor
- **S12.5** The comment's number is the greatest that S5.6 gives in the file, plus one, or 1. Its date is now. The issue's
  `updated_at` becomes now, also when it was made later. Cases: add_first, add_next_number, add_on_one_with_comments,
  add_comments_not_positive, add_comments_shared_number, add_created_later
- **S12.6** The answer: with `--json` the comment as one object and a line feed, also with `-q`; without it `Comment added to ID`,
  and with `-q` nothing, which the shell decides. Cases: add_first, add_plain, add_quiet, add_quiet_plain
- **S12.7** The issue's line becomes its export line, in its place. Every other line stays, without the `\r` at its end and with
  one `\n`; lines that are blank go. If an issue of the file that isn't a wisp is a tombstone, the lines are sorted by their ids, as
  bytes: `br` then takes the path that keeps tombstones, and none of them is too old to be kept. Cases: add_lines_kept, add_full_other,
  add_next_number, add_tomb_*, add_random_*
- **S12.8** The export line is the record of S5.5 without `source_repo_path`, and with `updated_at` now. If `bypassed_policy` is true,
  `bypassed_policy`, `bypass_reason` and `policy_gates_fired` stand behind `closed_by_session`, the last two as they are, also empty,
  but not if they are null; else none of them. Then `labels`, `dependencies` and `comments`, each if there is one.
  - **S12.8.1** A dependency stays if its target is an issue of the file that isn't a wisp; a tombstone counts. Of two with one target
    and one kind S3.2 keeps one. Each is `issue_id`, `depends_on_id`, `type` as in S3.2, `created_at`, `created_by` (`import` if it isn't
    there or is null), `metadata` (`{}` if it is blank, else as it is) and `thread_id` (empty if none), sorted by target, then type, as
    bytes. Cases: add_dependencies, add_deps_*, add_export_link_*, add_random_*
  - **S12.8.2** Comments have the numbers of S5.6, with the new one, sorted by date, author, text and number. Cases:
    add_comments_sorted, add_comments_by_date_not_number, add_export_comments_*, add_export_wisp_comments
  Cases: add_full, add_dated, add_labels, add_unknown_fields, add_closed, add_closed_without_date, add_export_bypass_*,
  add_export_flags, add_random_*. `show` prints none of the three fields of a bypass: show_bypass_*
- **S12.9** Before the file changes, a copy of it goes to `.beads/.br_history/issues.YYYYMMDD_HHMMSS_NNNNNNNNN.jsonl`, named by now,
  with `.meta.json` beside it that has its SHA-256. Not if the latest copy has that SHA-256, or is less than 5 seconds old. Copies older
  than 30 days go, and all but the newest 100. Cases: add_history_*
- **S12.10** `.beads/last-touched` is the id and the actor, each with a line feed. `issues.jsonl` and it get mode 600, the history the
  mode of the umask. The locks `.write.lock`, `.br-db-write-H.lock` and `.br-jsonl-write-H.lock` stay, also after a refusal, where H
  begins a SHA-256 of the path. The last one, the file's, is taken only to write the file where a database is there that `br` can use:
  a refusal of the issue, the text or the author comes before it. With `--no-db` a write takes it at once, also where there is no
  `issues.jsonl`, but not where a link or a folder stands there. Cases: all add_*, among them add_db_*_missing, add_db_*_blank,
  add_db_*_no_file_no_db, add_db_*_no_file_missing_no_db, add_setup_file_folder_no_db
- **S12.11** With `--no-db` each issue that isn't a wisp is written as its export line, in the order of the ids, as bytes. The others
  keep their `updated_at` (S2.6.4). Refused if the file has a wisp: `br` won't write a file that lost issues. What a database
  beside the file holds doesn't matter. Cases: add_no_db, add_deps_gone_no_db, add_deps_gone_tombstone, add_export_others_no_db,
  add_export_others_updated_first_no_db, add_tomb_*_no_db, add_db_*_no_db, add_random_*
- **S12.12** With `--no-auto-flush` `br` writes its database and not the file. The port has none, and refuses (DISC-019).
  Cases: add_no_auto_flush

## S13. The folder around the file

What `br` reads besides the file and the arguments. These clauses are the shell's (`shell/src/setup.rt`, `shell/src/store.rt`): the
spec in AnTT has none of them, and only the goldens test them.

- **S13.1** The configuration in four layers (`~/.config/beads` or `~/.config/bd`, `~/.beads`, `.beads/config.yaml`, the variables),
  `.beads/metadata.json`, `.beads/redirect`, a `.git` that is a file, `.beads/beads.jsonl`, and variables that aren't UTF-8 or move
  `br`'s files. The port follows the actor and the history's size. Where one of the others says what could change the answer, it
  refuses, status 7 (DISC-020). A write refuses before `.write.lock` where `br` fails while it loads its configuration, and holding
  it for the rest, as `br` does. Cases: setup_*, add_setup_*
  - **S13.1.1** The prefix of new ids (`issue_prefix`, `issue-prefix`, `prefix`, in any letters, in a file or as `BD_ISSUE_PREFIX` or
    `BD_PREFIX`; `issue.prefix` is another key). `br` makes one of the value: its letters, digits and `_-.:#`, 64 of them at most,
    without the signs at the end. If nothing is left, each command fails, also with `--no-db`, a write once it holds its three
    locks. Null, or nothing after the colon, is no value. A later layer's prefix takes the place of an earlier one's under the
    same key; of two keys `br` takes either, by chance. The port refuses where any layer has one that `br` couldn't use.
    Cases: setup_list_prefix_*, add_setup_prefix_*
  - **S13.1.2** A whole number from 2^64 to 2^128-1 in the YAML, in ten or after `0x`, `0o` or `0b`, as a value, an item or a key
    of any name, fails `br` while it loads the file. A longer one is a fraction, and one with a zero before it a text or a fraction.
    The port refuses each that has 19 signs or more. Cases: setup_list_number_*, add_setup_number_*
- **S13.2** `comments add` without `--json` and `-q` prints as `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT` and a terminal say. The port
  prints the plain text, and refuses where `br` prints otherwise (DISC-021). Cases: add_format_*, add_tty*
- **S13.3** `br`'s database: `.beads/beads.db`, or the one `metadata.json` names, read with the committed frames of its WAL. Without
  `--no-db` it is what `br` answers from, after an import of the file if that has changed. The database holds the file if it has what
  an import into a new one would store (S13.3.1 to S13.3.8). There the port answers from the file, and writes only there. Else a read
  is answered from the rows as that import leaves them (S13.3.10). Where the port can't tell what they are, and where it can't read the
  database or the file, it refuses, status 7 (DISC-022). Cases: db_*, add_db_*
  - **S13.3.1** What `br` says of the two. `dirty_issues` has no row, `needs_flush` and `jsonl_unimported_source` aren't `true`,
    `jsonl_row_receipt_version` is absent or `1`, there is no `sync_merge_pending_v1` or `_v2`, and `jsonl_content_hash` is the
    file's: SHA-256 of each line that isn't blank, without the ASCII white space around it (not `\x0b`), and `\n` after it. Each of
    these decides alone: a change that `br` makes in the second of an issue's dates leaves the dates as they were, and then only the
    row in `dirty_issues` tells of it, where `br` answers with its own row. Only `true` is a flag that is set: `TRUE` and `1` are none.
    The hash alone decides where the same lines stand in another order: `br` imports them again, finds its rows as they are, and writes.
    Cases: db_*_paired_*, add_db_paired_*, db_*_flags_odd_*, add_db_flags_odd_*, db_*_receipt_2_*, add_db_receipt_2_*, db_*_flush_needed*, db_*_unimported*
  - **S13.3.2** Each row of `issues`, printed as an export prints it, is the line of an issue that the port reads from the file (S3,
    S12.8), and each such issue has its row: every column but `content_hash`, which `br` reads for none of these commands. `br`
    prints the row, and a row that somebody changed with a script has no flag. Neither has one that `br` kept: its import skips
    a row whose `updated_at` isn't older than the line's, and its test for a change (`sync_equals`) compares neither the dates, nor
    `source_repo_path`, nor the numbers of comments. It also keeps the row of a tombstone that has expired, which it writes to no
    file. `source_repo_path` counts for a read alone, as `br` never writes it to the file; NULL or empty is none.
    Cases: db_list_rich*, db_show_rich*, add_db_rich*, db_*_path*, db_*_tomb*, db_*_created, db_*_dated
  - **S13.3.3** `labels` has the labels of the file. `dependencies` has the links that S12.8.1 keeps, with all their columns, and those
    of one issue to one target, and its parents, in the order in which an import stores them: `br` takes them in the order of the
    rows, and `show` prints the last parent. Cases: db_*_rich_label, db_*_rich_link, db_*_rich_turned
  - **S13.3.4** `comments` has the comments of the file with the numbers that S5.6 gives them, each with its issue, author, text and
    date, where a date in SQLite's form `YYYY-MM-DD HH:MM:SS`, which `br` writes for a comment that it makes, is that time in UTC.
    Cases: db_*_renumbered, db_*_reallocated*, db_*_said_*, db_*_imported*
  - **S13.3.5** For `ready` and `blocked`, which read who waits from `blocked_issues_cache`: its rows are the issues that S4 blocks, each
    with its reasons in the order of S4.2, unless `blocked_cache_state` is `stale`, and then `br` works them out anew. A row of an
    issue that is done counts for nothing. Cases: db_ready_rich*, db_blocked_rich*
  - **S13.3.6** For a write: the rows of `close_metadata` with `bypassed_policy` have the reason and the gates of their lines (S12.8);
    the counter of `comments` in `sqlite_sequence` (AUTOINCREMENT), from which `br` takes the next number, isn't above the greatest
    number of the file; and `jsonl_row_hashes` is a map from each id to the SHA-256 of its line, without the white space around it,
    in the order of the ids, as without the right one `br` leaves the line of the issue as it was. That map may be another one, or
    none, where `br` imports the file before the write (S13.3.10.1), and stores the map anew: where `jsonl_row_receipt_version` is
    absent, as an older `br` leaves a database, where `jsonl_unimported_source` is `true`, and where the lines stand in another order,
    though each is the same. There each link of an issue that an import stores has its issue: an import drops one to nobody, or to an
    ephemeral issue, and so finds that line otherwise than it is stored the next time, and the write after it exports every issue
    anew, or none. No read looks at `close_metadata`: beside a row there that isn't `br`'s a write is refused, and a read goes on.
    Cases: db_*_bypassed_odd, add_db_bypassed_odd_*, add_db_rich_policy*, add_db_rich_hashes*, add_db_sequence*, add_db_advanced*,
    add_db_rich_unsealed*, add_db_*_older*, add_db_loose*, add_db_older_*, db_*_nobody_*
  - **S13.3.7** The table `config` has no prefix of new ids that `br` couldn't use (S13.1.1): `show` and `comments` fail with one.
    Cases: db_*_rich_prefix, add_db_rich_prefix*
  - **S13.3.8** `--no-auto-import` and `--allow-stale` have `br` skip its import, and answer from the database as it is. Where that holds
    the file they change nothing, but for one thing: a write with one of them needs the right map of S13.3.6 also without the receipt,
    since nothing stores it anew.
    A read of `br` does the same without a flag where one of `-fsqlite-ns-gate` and `-fsqlite-ns-use` lets others do what the
    database itself doesn't: a class, the group or the others, has a right there that it doesn't have on `beads.db`, as with 644
    beside 600. If the group isn't the database's, the right has to be both of the database's group and of its others. `br` can't look
    then whether a merge is half done, says so on standard error (`sync_merge_pending_unknown`), and answers from the database as it
    is, also where the file says more. Then it closes the two files, so that the next read imports. A write closes them first, and
    imports as ever. The port writes nothing in a read, and so its next one answers as this one.
    Cases: db_*_no_import, db_*_stale, add_db_*_no_import, add_db_*_stale, db_list_lived_later_guards_*, db_*_lived_later_loose,
    db_list_lived_*_loose, db_list_lived_later_loose_*, add_db_lived_later_loose
  - **S13.3.9** A database whose schema is older (`user_version` below 19, in its header and in the WAL). `br` brings it up to date
    before the command (`heal_stale_schema`). From version 13 on it changes the tables with the rows that are there, and the port
    refuses all commands. With `--no-db` a write of `br` fails beside each older schema, and so does the port's. A write of `br` holds
    three locks by the time it refuses an older database, and two for a later one. One whose WAL says a later version is a later one,
    also under an older header.
    Cases: db_*_version_*, add_db_version_*, db_*_rich_aged_13, add_db_aged_lived_no_db
    - **S13.3.9.1** The schema. `br`'s engine reads it to find the version, and fails where it can't: so the schema's own tree has to be
      whole, each row one that a version of `br` or `bd` wrote, no name there twice, and each table and index with a first page of its
      own within the file. The rows have to fit each other, too: an index is on a table that is there and has the columns in the index's
      brackets, and a table has one index without a text (`sqlite_autoindex_…`) for each `UNIQUE` and `PRIMARY KEY` in its own, but for
      an `INTEGER PRIMARY KEY`. A tool that rebuilt `issues` left that index with a text, and there `br` fails. An index that somebody
      else made is fine in the form `CREATE INDEX name ON table(column, …)`, with a name of small letters, digits and `_` that is no
      word of SQL, and a number may stand for a column. For anything else in the schema the port refuses.
      Cases: db_*_version_0_schema_*, add_db_version_0_schema_*, db_*_version_0_ind*, add_db_version_0_ind*, db_*_aged_extended*,
      add_db_aged_extended*, db_*_head_schema_*, add_db_head_schema_*
    - **S13.3.9.2** Below 13 `br` makes a new database from the file, if nothing gets lost by that: the file has each issue of the old
      one, as a tombstone, with the same content, or in a copy whose `updated_at` isn't earlier while no row of `dirty_issues` names the
      issue (without that table each may have changed). The date counts as the line says it, also one before `created_at`, which an
      import would raise (S2.6.4). Then a write is the one with the file alone (S12), whatever else the two say, and `show` answers from
      the file. Else `br` keeps the old one, and a write fails. The port doesn't compare the content: an issue that is newer in the
      database, or in `dirty_issues`, is one that the file lacks, unless it is a tombstone there.
      Cases: add_db_aged_lived_*, db_show_aged_lived_*, add_db_aged_waiting_*, db_show_aged_waiting_*, add_db_old_plain,
      add_db_old_changed, add_db_old_untracked
    - **S13.3.9.3** `br` has to read the old rows for that, and it reads less than SQLite holds. An issue needs an id that isn't blank,
      a title, a status, a type, a priority and the two dates. A date is one of S2.4 or in SQLite's form, and one that may be missing
      may be blank. A flag is a number, a text no blob. A label, a link and a comment needs its issue, which has to be there, and what
      it says: a label that isn't blank, the other id and the type, the author and the text. Beside a row that isn't so, or a table
      that can't be read, a write fails, and `show` answers as in S13.3.9.4. Cases: add_db_old_*
    - **S13.3.9.4** A read but `show` answers from the file, whatever the tables hold: `br` makes the new database, or goes on without the
      old one. In the second case `show` prints other fields (DISC-015), so there the port refuses it. The same holds where `br` can't
      put the old database away (S13.7.7). Cases: db_*_aged_*, db_*_old_*, setup_*_aged_recovery_*, setup_show_aged_*
    - **S13.3.9.5** Without a file `br` keeps a database below 13 that has issues, and a read without it finds none.
      Cases: db_list_aged_no_file, add_db_aged_no_file*, setup_show_aged_file_none, db_*_version_*_no_file
    - **S13.3.9.6** To put a new database in the place of one below 13, `br` needs the folder's lock and the database's, as a write does, a
      database that it can write, and guards that aren't open to others as in S13.3.8. Without one of these a read fails, status 7,
      and a write too, which holds two locks by then. A lock of the openers or of the transition that can't be opened, or the file's,
      has a read go on without the old database, where the port refuses `show`; a write finds the first two under all three locks.
      Cases: db_list_version_0_lock_*, db_list_version_0_read, db_list_version_0_loose, db_list_version_0_open, db_list_rich_aged_12_*,
      db_show_version_*_too, db_show_rich_aged_*_too, add_db_version_*_write, add_db_rich_aged_*_write
  - **S13.3.10** A read beside a database that doesn't hold the file (`auto_import_if_stale`, `import_from_jsonl`). `merge_check.py`
    compares all of this with `br` on random pairs of a database and a file.
    - **S13.3.10.1** When. `br` imports the file first if its hash isn't the stored one, if `jsonl_unimported_source` is `true`, or if
      `jsonl_row_receipt_version` isn't `1` or is absent. It doesn't without a file, with a flag of S13.3.8, or where the database has
      changes of its own: a row in `dirty_issues`, or `needs_flush` `true`. Then it answers from the rows as they are, and what the file
      says doesn't matter, nor whether it can be read. The table of S13.3.5 counts then, and an import makes it anew.
      An import is a write to the database, and needs what S13.7 asks for one: the folder's lock, the database's, and `.sync.lock`,
      which may be a link here, too; a database that can be written; its WAL, the index, the certificate and the head; and the trees
      and the list of free pages. The file's lock it doesn't need. Without one of these the read fails, status 7, though it would
      answer beside the same files if there were nothing to import.
      Cases: db_list_*_later, db_*_lived_own, db_*_lived_no_file, db_*_lived_*_no_import, db_*_lived_*_stale, db_*_lived_dirty_*,
      db_comments_said_text_*, db_list_*_as_is, db_comments_*_as_is, add_db_*_as_is, db_list_flags_odd_more, db_list_receipt_2_more, db_list_flush_needed_more,
      db_list_unimported_more, db_*_lived_sequence_low_own
    - **S13.3.10.2** Which issues. Those of the file as S3 keeps them. One without a row is stored. One with a row replaces that if its
      `updated_at` is later, and the row is no tombstone; else the row stays, as does one that the file lacks. A replaced row keeps its
      `source_repo_path`, unless that is NULL, and has the labels and links of the line, of two links with one target and type the later
      one (S12.8.1). In the end each link to an issue without a row goes, but for `external:…`. `br` fails, status 7, for a line that it
      can't read, and for one whose row, known by its id alone, was made at another time, by the nanosecond. A row with the line's
      `external_ref` it takes whenever it was made, and also if it has another id: a file that hands the reference of a-2 on to a-6
      has `br` write the line of a-6 over a-2 (S13.3.10.4).
      Cases: db_*_lived_new, db_*_lived_later, db_*_lived_later_alone, db_*_lived_later_fraction, db_*_lived_later_path,
      db_*_lived_later_behind_*, db_*_lived_later_ref, db_*_lived_later_twice, db_show_lived_later_links, db_*_lived_older,
      db_*_lived_older_alone, db_*_lived_equal, db_*_lived_same_moment, db_*_lived_less, db_*_lived_empty,
      db_*_lived_blank, db_*_lived_wisp, db_*_lived_tomb_*, db_*_lived_found*, db_*_lived_created*, db_*_lived_broken, db_*_lived_bytes,
      db_*_lived_conflict, db_*_lived_line_twice, db_show_path_*_later_*, db_show_clean_later_*
    - **S13.3.10.3** Comments. Those of row and line are joined, whether the row stays or not: each is known by its date, author and
      text, and is there as often as on the side that has it more often. If the second side (the row's for a line that replaces it, else
      the line's) adds none, those of the first keep their order, and a row that stays keeps its comments untouched. Else all are sorted
      by date, author, text and number. The comments of all rows to be replaced are deleted before the first issue is stored, those of a
      row that stays just before they are stored anew. Each gets its own number, or, where that is 0 or taken, the one after the greatest
      that the table has or ever gave (`sqlite_sequence`). Their dates then have the form of an import (S6.4).
      Cases: db_comments_twins_*, db_*_lived_later_unsorted, db_*_lived_later_counted, db_*_lived_turned, db_*_lived_said_*,
      db_*_lived_later_renumbered, db_*_lived_later_same, db_*_lived_later_swapped, db_*_lived_later_taken, db_*_lived_later_tied,
      db_*_lived_later_fractions, db_*_lived_older_moved, db_*_lived_counted, db_*_lived_far_over, db_*_lived_sequence_low_new*
    - **S13.3.10.4** What the port refuses, and `br` doesn't. A line that meets a row of another id: by its `external_ref`, or, if it has
      no row, by its `content_hash`, the SHA-256 of 32 of the issue's values, each behind its length. Rows that `br` would print otherwise
      than the port reads a file that says the same, as with a value of DISC-007 or DISC-014, or a wisp (S2.14). A table of
      S13.3.5 that says otherwise than S4, where it counts. And everything beside a merge that has begun, or a changed schema that `br`
      hasn't checked. Cases: db_*_passing_*, db_*_elsewhere_gone, db_*_lived_displaced, db_*_lived_ref_*, db_*_lived_same_content*,
      db_show_hashed_*, db_*_lived_external, db_*_lived_far_most, db_*_lived_passing_*
  - **S13.3.11** A write beside a database that doesn't hold the file. `br` imports the file first by the rule of S13.3.10.1. Then it
    writes the line of the one issue anew in its place, and leaves the others as they are, if each row that has a line says what the
    line says, the path aside. Rows that the file lacks stay in the database, and are no change. So there the answer and the file are
    those with the file alone (S12), and the port gives them, if after the import
    - the rows that have a line are those of a new database made from the file (S13.3.1), in every column but the path, with their
      labels, links, comments and rows of `close_metadata`;
    - each link in the file has its issue there: `br` drops one to nobody;
    - neither a comment of any row nor the counter of S13.3.6 has a greater number than the file's comments (S5.6);
    - no row that the file lacks is a tombstone, since then `br` sorts the lines (S12.7), or has the id of the command.

    Everywhere else the port refuses (DISC-022). Where a row differs from its line `br` writes every line from its rows, or, if the file
    also lacks a row, none, with status 0. With a flag of S13.3.8 it imports nothing, and writes the line from its row: there only
    what the lines say has to be what the rows say, and not the bytes, such as blanks or the order of the lines.
    `br` imports as soon as it holds the folder's lock and the database's. What stops an import (S13.3.10.1) stops the write there,
    before the file's lock, status 7. Without an import the same faults are found under three.
    Cases: add_db_lived_agreed_*, add_db_clean_new_unsorted, add_db_bypassed_*_later, add_db_upper_new_to_*, add_db_unchecked_*,
    add_db_*_later_write, add_db_*_as_is_no_import, add_db_paired_*
- **S13.4** The folder is the next one from here upwards that has a folder `.beads`. A file of that name is none, and neither is a link
  that leads nowhere. DISC-020: `br` also takes a `_beads` there. If there is none, it is refused. The path of `-f` counts from where
  the program began. A tracker without `issues.jsonl` has no issues. A write there is refused, and leaves `.write.lock` and the lock
  for the database.
  Cases: setup_ready_below, setup_show_below, setup_list_below, setup_*_below_*, add_setup_below, add_setup_below_*,
  setup_list_no_file, setup_ready_no_file, setup_show_no_file, add_setup_no_file
- **S13.5** The rules of the project. `.beads/policy.yaml` is read by every command, and `.beads/routes.jsonl` by those that take an id,
  as are the routes of a town: a folder with `mayor/town.json`, this one or one above. Blank lines and comments are no rules, and
  a folder in the place of `routes.jsonl` or `town.json` isn't there. Anything else is refused, status 7 (DISC-025), after a write has
  taken its locks. `br` itself refuses a policy or a route that it can't read, or that isn't UTF-8, there too.
  Cases: setup_ready_policy_*, setup_list_policy_*, setup_blocked_policy_group, setup_list_status_policy, setup_show_policy_*,
  add_setup_policy_*, setup_show_routes_*, setup_comments_routes_*, setup_list_routes_*, add_setup_routes_*, setup_show_town,
  setup_show_town_*, setup_list_town_above_broken, add_setup_town_above_broken
- **S13.6** A symbolic link at `.beads`, `issues.jsonl` or the database is refused, status 7 (DISC-020, DISC-022), and for
  a write also one at `.br_history`. For one at a lock see S13.7. A write refuses for `.beads` and the database before any lock, and for `issues.jsonl` holding
  `.write.lock` and the database's lock. Links at `config.yaml`, `last-touched`, a file of `-f` or a copy in the history are
  followed as `br` follows them: the first three are read or written through, and the last is no copy. A file that can't be read
  is refused. A write replaces `issues.jsonl` also if its mode forbids writing. Without a place for the history nothing is written.
  Cases: setup_*_link_*, add_setup_link_*, setup_*_mode_*, add_setup_mode_*, add_setup_history_file, db_*_link, db_list_link_wal, add_db_link
- **S13.7** What `br` finds beside the file has to be what it left there, and has to let it do what it does. Else `br` fails, and the
  port refuses, status 7, both with the same files left. A write that fails leaves nothing, or `.write.lock` and the database's
  lock ("two locks"), or these and the file's ("three"). Where this says more than one, the first that fails decides. The
  database is `beads.db`, and `-shm` stands for `beads.db-shm`, and so on.
  - **S13.7.1** The folder. A read without `--no-db` needs a folder `.beads` where it can make files, also beside a database. With
    `--no-db` a read needs none of what follows. Cases: setup_*_mode_folder_read, setup_*_mode_folder_read_*
  - **S13.7.2** The locks of S12.10 are files that can be opened to write. None is a symbolic link, but for `.sync.lock`. A read beside
    a database takes none, unless it imports the file (S13.3.10.1) or replaces the database (S13.3.9), and one that makes a database
    takes the file's only if `issues.jsonl` is there. Without `.sync.lock` a write of `br` changes its database alone, and the port
    refuses (DISC-020). The engine has two more. `.br-db-openers-<path-hash>.lock` is like the locks: a write needs it beside a
    database (two locks), and without `--no-db` also where it makes one (three). A read that replaces the database does without it,
    where the port refuses (DISC-022). `.br-db-openers-<path-hash>.transition.lock` is only for making one, where the file is there.
    Cases: setup_list_lock_*, db_list_lock_*, setup_*_link_lock, add_setup_link_lock, add_setup_lock_*, setup_list_openers_*,
    setup_list_transition_*, db_list_openers_*, db_list_transition_*, add_db_openers_*, add_db_transition_*
  - **S13.7.3** The names of the database's files. The database has one name (no hard link), can be written by a write and read by a
    read. `-fsqlite-ns-gate` and `-fsqlite-ns-use` are files of this user with one name that can be written, the second of at most 40
    bytes. `-shm` is a file that can be written. `-journal` is absent, a link that leads nowhere, or empty, and can be read, and
    written by a write without `--no-db`. `-wal` can be read. A write without `--no-db` also writes it and `-wal-cert`, and leaves no lock
    at all where `-shm` or `-wal` is a link, a folder, a named pipe, has two names or can't be read; otherwise two locks. Where `br`
    reads a named pipe, such as `beads.db`, `-journal`, the WAL with `--no-db`, `-wal-cert` or `-wal-cert-head`, it reads it as
    empty, without waiting for a writer, and so does the port. A write without `--no-db` beside a named pipe at
    `.fsqlite-migration-state` waits without end in `br`, and one at `-wal-cert` where the WAL's frames count ends with 0 in some
    runs and with 7 in others. No golden holds either, and the port refuses both.
    Cases: db_list_mode_*, add_db_mode_*, db_list_shm_*, add_db_shm_*, db_list_wal_*, add_db_wal_*, db_list_journal_*, add_db_journal_*,
    db_list_fsqlite_ns_*, add_db_fsqlite_ns_*, db_list_main_*, add_db_main_*, db_list_fsqlite_migration_state_*,
    add_db_fsqlite_migration_state_*
  - **S13.7.4** The database's own file. With `--no-db` a write looks into it only for a merge, and one that doesn't begin with SQLite's 16
    bytes needs nothing but that it can be opened. Else (two locks for a write): a header as the engine knows it (the size of a page
    a power of two from 512, at least 480 bytes of it for data, the fractions 64, 32 and 32, a format to read of 2 at most, the format
    of the schema 4 or 0, no table of pointers, the encoding 1 or 0, an engine of version 1 at most), and for a write both formats the
    same and not 0; `user_version` 19 (for another one see S13.3.9); and pages whose kind and
    cells are those of a tree, each page in one tree, and each cell a record with nothing behind its values, which stands behind the
    places of the cells. This holds for all trees, but with `--no-db` for the schema, `sqlite_sequence` and `metadata` alone. `br` finds
    damage in the ten indexes that only the write itself changes when it has three locks. That of `dirty_issues` a write reads before it
    imports, with two locks, and with `--no-auto-import` as late as the ten. A read of `br` sees only the trees that
    its search takes: beside another it answers, and beside a damaged index it may print less, with status 0 (DISC-026).
    The numbers of a table's rows grow, and each inner cell's number parts those on its two sides. A page's cells begin where its
    header says, behind their places. Each of the 55 indexes has what its table has: for each row that its condition takes, the values
    of its columns and the row's number, in SQLite's order, and nothing else. `br` prints labels and links from an index alone and
    finds rows by one, so beside an index that says otherwise it prints that, or less, with status 0; a write of `br` notices it only
    for some, when it has three locks (DISC-026).
    The schema has the 73 tables and indexes of `br`, each once, with a text that one of its versions wrote, and with a first page of
    its own within the file. `br`'s engine reads the schema before anything else, also with `--no-db`, and fails where a letter is
    another; where one of the 73 is gone, `br` fails once it needs that. Beside an index or a trigger of somebody else's it goes on
    (DISC-026). A row of `issues` that ends before its last columns has their defaults.
    A write also needs the list of free pages whole, and no root of a tree on it. A row `sync_merge_pending_v1` or `_v2` in `metadata`
    stops a write, also with `--no-db`, when it holds two locks, before it could find such damage; and `br` reads there as before,
    where the port refuses. The row `runtime_schema_witness_v1` names version 19 and the schema's cookie, unless the schema was
    changed: `br` then mends it, and the port refuses (DISC-022), but for a trigger or an index of another's name, where both do.
    Cases: db_*_page_*, add_db_page_*, db_list_head_*, add_db_head_*, db_list_merging*, add_db_merging*, db_list_unchecked, add_db_unchecked*,
    db_list_indexed, add_db_indexed*, db_list_triggered, add_db_triggered*, db_list_freed*, add_db_freed*, db_list_text_*, add_db_text_*,
    db_list_nothing_*, add_db_nothing_*, db_list_schema_*, add_db_schema_*, db_list_extended, add_db_extended*, db_list_row_twice,
    add_db_row_twice*, db_list_name_twice, add_db_name_twice*, db_list_short, add_db_short*, db_*_odd_*, add_db_odd_*,
    db_*_wide*, add_db_wide*
  - **S13.7.5** The WAL and its index (two locks for a write). A WAL shorter than its header of 32 bytes is none. Its header has a magic
    number, version 3007000, a size of a page and its own sum. The index, `-shm`, has at least 136 bytes and two equal copies of its
    header, with version 3007000, its sum, the WAL's size of a page and salts, a last frame that the WAL has, and not one beyond it
    in the database or at a reader; each frame up to the last has the salts and the running sum, and the last ends a commit. An index
    of zeros, or none, is fine only beside a WAL that has its header alone, and none is not with `--no-db`. The frames up to the index's
    last one are the ones that count. Without a WAL, a write also needs an index with no more frames in the database than it has.
    Cases: db_list_clean_index_*, add_db_clean_index_*, db_list_clean_wal_*, add_db_clean_wal_*, db_list_settled_index_*,
    add_db_settled_index_*, db_list_settled_wal_*, add_db_settled_wal_*
  - **S13.7.6** The certificate of the WAL, for a write without `--no-db`. `-wal-cert` is absent, empty, or ends with a whole record: `FSQLCERT`,
    version 4, its length, its CRC-32C and its length again. `-wal-cert-head` is absent or one such record. Where frames count, the
    certificate alone is read (two locks). Else the head has to be one that can be read (two locks), and what they hold comes later
    (three). The port writes through no link there (DISC-020). A named pipe there has `br` end with 0 in some runs and with 7 in others,
    also in a read that imports: no golden holds that, and the port refuses.
    Cases: db_list_*_cert_*, add_db_*_cert_*, db_list_wal_cert_*, add_db_wal_cert_*, db_list_*_head_*, add_db_*_head_*, db_list_*_loose,
    add_db_*_loose*, db_list_*_use_long, add_db_*_use_long*
  - **S13.7.7** No database, but files of one. A `-wal` of more than 32 bytes or a `-journal` with something in it, or either as anything
    but a file (a link, a folder, a named pipe), stops both (two locks). With `issues.jsonl`, `br` moves the files of the database into
    `.beads/.br_recovery`: each file there has to be one that can be read, links, folders and named pipes move as they are, and
    `.br_recovery` is a folder that can be written, if it is there (three). Without `issues.jsonl` a read makes the database in place:
    `-fsqlite-ns-gate` and `-fsqlite-ns-use` are no link, nothing there is a folder or a named pipe, `-wal-cert-head` is no link to
    something, and `.br_recovery` and `.fsqlite-migration-state` don't matter, but for a named pipe at the second, which `br` reads and
    waits on without end: no golden holds that, and the port refuses. A write with `--no-db` looks at none of this.
    Cases: setup_list_recovery_*, setup_list_journal_*, setup_list_shm_*, setup_list_wal_*, setup_list_fsqlite_*, add_setup_recovery_*,
    add_setup_journal_*, add_setup_shm_*, add_setup_wal_*, add_setup_fsqlite_*
  - **S13.7.8** With `FSQLITE_TRUSTED_UNIX_DATABASE` or `FSQLITE_TRUSTED_UNIX_GID` alone the engine opens nothing (two locks beside a database or with
    `--no-db`, else three). Cases: setup_*_shared_*, add_setup_shared_*, db_list_shared_*, add_db_shared_*
