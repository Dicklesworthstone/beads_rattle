# Spec of `ready`, `blocked`, `show`, `list`, `comments`, `dep cycles` and `search`, with `--json`, and of `comments add`, `create`,
`update`, `close` and two modes of `sync`

<!-- Every clause comes from a run of the original or from its source, and names its cases behind "Cases:".
     spec_cases.py compares the names with cases.tsv. -->

Original: br 0.7.6. Goldens: `goldens.json`. `ready` and `blocked` are asked with `--no-db`, and the others with a
database that has just read the file. For `show` that makes a difference (DISC-015), and for the other four none is known. The definitions are in `beads_rattle/specs/`, under the same numbers.
*Refused* means: nothing on standard output, and a status other than 0. `br` says no line number that can be relied on, so the
goldens don't show which line.

## S1. The command line

- **S1.1** The line is read as clap 4.6.7 reads `br`'s arguments (`src/cli/mod.rs` at the tag), in `shell/src/line.rt`. The port
  answers `ready`, `blocked`, `show`, `list`, `search`, `comments` (also as `comment`), `comments list`, `comments add`, `create`,
  `update`, `close`, `sync` with `--flush-only` or `--status`, and `dep cycles`. An option is `--name value` or `--name=value`, and
  one with a short name also `-n value`, `-nvalue` or `-n=value`.
  Short names go together, and the last of them may take a value (`-as open`). The twelve global options come before the command
  or after it, and in `comments add` the later `--actor` counts. After `--` each word is a word. A command of `comments` may also
  come after an id, which then doesn't count: `comments A list B` is `comments list B`. A value doesn't begin with `-`,
  but for `-` alone, the text of `-m`, the long texts of `update` and `create`, and `--reason` and `--transition-comment`. A path isn't empty. Wrong
  use, status 2, is each thing that clap refuses: a word that is no command and has no place; an option of another command, or a long name cut short; a value that is missing, or that the option's parser refuses
  (a number below 0 or above 2^64 - 1, a sort or a format outside its list, a priority above 255); an option twice in one place,
  but `-v` and the lists; `--json=…`; and options that exclude each other. `--help` decides where clap meets it first (DISC-023).
  `--no-auto-flush` and `--no-daemon` change nothing. DISC-015: `show` refuses `--no-db`.
  Cases: cli_*, dash_*, add_file_empty_name, add_file_empty_name_word, show_unknown, show_limit, show_status, show_no_flush, show_no_db, list_unknown, list_id, list_twice,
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
- **S1.10** A word that isn't UTF-8, such as the byte FF alone, is wrong use (2) for every command, wherever it stands: as an id, a text, an
  option's value, an unknown word, or behind `--`. `br`'s parser takes one only for a path. `comments add --file` with such a path goes as far as
  the locks, and then finds no file (7). One that a program before `br` has replaced by U+FFFD is a word like any other. DISC-024: such a path for
  `--db`, and DISC-023: such a word behind `--help` or `--version`, where `br` answers.
  Cases: odd_word_*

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

- **S2.6.1** `2026-01-02T03:04:05`, where `t` or a space may stand for `T`. The day has to be in the calendar. A second 60 is the
  59th with a second more in its fraction. As in `chrono`'s relaxed reading, a year may have one to four digits, or a sign and any
  number of them, and each other number one digit or two; white space, all of Unicode's, may stand at the start and the end, before
  each number, and before and after each `-` and `:`, but not between the day and the `T`. DISC-004: a year before 0 or after 9999 is
  refused. Cases: date_bad_*, date_space, date_lower, date_leap_day, date_leap_day_400, date_leap_second,
  date_leap_second_fraction, date_one_digit, date_plus_year, date_space_before, date_space_zone, date_two_spaces, date_word
- **S2.6.2** Then perhaps a dot and digits, of which nine count. Cases: date_fraction_*
- **S2.6.3** Then `Z`, `z`, `UTC` in any case, or a sign (`+`, `-` or U+2212), two digits, colons and white space, as many as there
  are or none, and two digits, 23:59 at most. White space may stand before it. The date is that moment in UTC, and in the years 0
  to 9999 (DISC-004). Cases: date_offset_*, date_new_year_*, date_leap_back, date_leap_on, date_leap_on_29, date_common_back,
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

That is so for the file. `br`'s database has such issues, and there a command changes the ephemeral ones as any other; `issues.jsonl`
never gets them. The shell hands them to the core without the word `ephemeral`, and puts it back before it stores them
(`shell/src/guests.rt`). No case shows it, since the state after a case leaves the database out; compared with `br` on lists of
commands (docs/STATE.md). One with `-wisp-` in its id no command finds for a change: DISC-307.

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
- **S7.2** A write takes the clock with its nanoseconds: `updated_at`, `created_at`, `closed_at` and the names of S12.9 have them, printed
  as S5.4 says. Cases: add_clock_*, update_clock_*, close_clock_*, create_clock_*, sync_flush_clock_*, sync_status_clock_*
- **S7.3** `ready` takes a whole second (S4.3), and not always the one that has begun, since `br` asks its database for it, with
  `datetime('now')`. That counts days from noon of 1 January 4713 BC in an `f64`, whose steps are 40 microseconds there, adds a half, and
  rounds what is behind the point to milliseconds of a day. So about the last half millisecond of a second belongs to the next one,
  between .99948 and .99952 as the float falls. At the end of a day it says 24:00:00 of that day, before which the next day's first second
  hasn't come. The shell reckons that in whole numbers (`database_second` in shell/src/write.rt), which was compared with floats on
  4,000,000 moments from 2014 to 2106. DISC-030 beyond those. Cases: ready_clock_*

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
- **S12.5** The comment's number is the greatest that S5.6 gives in the file, plus one, or 1. Its date is the second that has
  begun, without a fraction, since `br` has its database write it. The issue's `updated_at` becomes now, with its fraction (S7.2), also
  when it was made later. That goes for `--transition-comment` (S14.10), too. Cases: add_clock_*, update_clock_*_comment*,
  close_clock_*_comment, add_first, add_next_number, add_on_one_with_comments,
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
  `issues.jsonl`, but not where a link or a folder stands there, nor where the question itself is wrong. That is: `update` or `close`
  without an id that it can use (S14.1); an `update` to `closed` or `tombstone`, with `--if-unchanged` beside two ids, or with a
  `--description-file` that can't be read; a `close` with `--suggest-next` beside two ids, or with one of `--bypass-policy` and
  `--bypass-reason` alone. Cases: all add_*, among them add_db_*_missing, add_db_*_blank, add_db_*_no_file_no_db,
  add_db_*_no_file_missing_no_db, add_setup_file_folder_no_db; update_wrong_*, close_wrong_*, close_db_lived_agreed_later_no_id
- **S12.11** With `--no-db` each issue that isn't a wisp is written as its export line, in the order of the ids, as bytes. The others
  keep their `updated_at` (S2.6.4). Refused if the file has a wisp: `br` won't write a file that lost issues. What a database
  beside the file holds doesn't matter. Cases: add_no_db, add_deps_gone_no_db, add_deps_gone_tombstone, add_export_others_no_db,
  add_export_others_updated_first_no_db, add_tomb_*_no_db, add_db_*_no_db, add_random_*
- **S12.12** With `--no-auto-flush` `br` writes its database and not the file, and so does the port (DISC-019).
  Cases: add_no_auto_flush
- **S12.13** A write beside a database changes that, too: the issue and its parts, `dirty_issues`, `export_hashes`, `metadata`, and in
  `events` what happened, in `br`'s words and order (`shell/src/events.rt`). Rows keep their numbers, and new ones come last. What
  only the database has stays: old events, `close_metadata`, `capacity_occupancy`, ephemeral issues, an index that somebody else
  made (DISC-308), and in a row that the command doesn't change a REAL or a BLOB, which `br` never writes. No case shows this; `legacy/db_after_check.py` and `legacy/db_index_check.py` compare it with `br`.
- **S12.14** The port writes into the database's own file, as `br` and SQLite do, since others may have it open (`shell/src/inplace.rt`):
  - **S12.14.1** Before the command changes anything it takes SQLite's lock of the one that writes. If somebody has written since the
    command read the database, it begins anew. Where somebody else has the lock for too long, it ends with 2, "database is busy".
    `sync --flush-only` asks for the lock only once it has something to export, and says without it that there is nothing.
  - **S12.14.2** The pages that change go behind the last frame of the WAL, and are on the disk before the WAL's index says so. A page
    that stays as it was keeps its number, a tree its first page, and the database never gets shorter.
  - **S12.14.3** Who is the first to have the WAL's index open counts the frames in the WAL itself: after the machine stopped, the
    index may be from before the last commits.
  - **S12.14.4** If nobody reads just then, and no `br` has the database open, the WAL's pages go into the file, then the index says that
    no frame counts, and then the frames go, in this order: beside frames and an index of other salts `br` refuses the database, and who
    has it open looks for the frames that the index names. A WAL of its header alone stays, and the index.
  - **S12.14.5** Where the database is made anew (`--force`, `--rebuild`, none there, an older schema) a new file takes the old one's
    place (`put_in_place` in `shell/src/sqlwrite.rt`), as with `br`. Before that the port is alone: it has `br`'s lease of the database's
    openers (`shell/src/lease.rt`) and the two locks of `br`'s engine (DISC-306). What the WAL holds goes into the old file first, then
    the WAL and what belongs to it go, then the new file comes, and then its WAL and index. The engine's record of the database's
    identity gets the new file's inode, without which `br doctor` calls it foreign.
  - **S12.14.6** A page that a write takes from the list of free ones is in the WAL, also if its bytes stay what they were. `br`'s engine
    takes a page that is no longer on the list and not in the WAL for a hole, and gives it away a second time.
  - **S12.14.7** The WAL's index has a mark that the next reader can use, also where no frame counts. A `br` that has only opened the
    database makes none of its own, and without one it ends with "database is busy (recovery in progress)" once there are frames.

  So at each moment either the old database or the new one is there, whole. No case shows this, since a case runs one program at a time:
  `legacy/db_beside_check.py` has plain SQLite beside the port, and `legacy/db_crash_check.py` kills the port before each step, also in
  the wrong orders of `crash-bugs.toml`.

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
    without the signs at the end. If nothing is left, each write fails, once it holds its three locks, and so does each read that
    makes its database from the file (`--no-db`, or no database), as `ready` and `blocked` do, which are `br`'s with `--no-db`
    here. Beside a database another read fails only where it loads its merged configuration: `list` and `search` as text,
    `stats` but not with `--json`, `show`, `comments`, `dep`, `graph`, `epic status`, `orphans`, `audit` and `label list ID`
    always, `count`, `stale`, `lint`, `changelog`, `query list` and `label list-all` only where they import the file, as after a
    write with `--no-db`. Null, or nothing after the colon,
    is no value. A later layer's prefix takes the place of an earlier one's under the same key; of two keys `br` takes either,
    by chance. The port refuses where any layer has one that `br` couldn't use.
    Cases: setup_list_prefix_*, add_setup_prefix_*, db_query_list_*, db_count_prefixed_*, db_stale_prefixed_*,
    db_lint_prefixed_*, db_changelog_prefixed_*, db_label_list_all_prefixed_*
  - **S13.1.2** A whole number from 2^64 to 2^128-1 in the YAML, in ten or after `0x`, `0o` or `0b`, as a value, an item or a key
    of any name, fails `br` while it loads the file. A longer one is a fraction, and one with a zero before it a text or a fraction.
    The port refuses each that has 19 signs or more. Cases: setup_list_number_*, add_setup_number_*
- **S13.2** A write without `--json` and `-q` prints as `BR_OUTPUT_FORMAT` and `TOON_DEFAULT_FORMAT` say, and `comments add` also as
  a terminal says. The port prints the plain text, and refuses where `br` prints otherwise (DISC-021). Cases: add_format_*, add_tty*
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
    issue that is done counts for nothing. An `update` that starts an issue (S14.6) asks the same table for it, and there such a
    row counts. So does a `close` for each of its ids, and with `--suggest-next` for every issue. DISC-022: the port refuses if the
    table says something else of these issues than the file, unless `br` makes the table anew first, after an import or where it is
    stale. Cases: db_ready_rich*, db_blocked_rich*, update_db_rich*, close_db_rich*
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
  - **S13.3.7** The table `config` has each setting once. It has no unique key, and where one is there twice `br` makes a new database from
    the file, whatever the command: DISC-022. If the row `issue_prefix` is empty or has nothing that `br` could use (S13.1.1), `show`,
    `comments` and every write fail, with the locks of a write taken, while `list`, `ready`, `blocked` and the two modes of `sync` don't ask
    for it. Only `create` uses it otherwise (S17.2).
    Cases: db_*_rich_prefix, add_db_rich_prefix*, db_*_prefixed, db_*_prefixed_*, add_db_prefixed, add_db_prefixed_*
  - **S13.3.8** `--no-auto-import` and `--allow-stale` have `br` skip its import, and answer from the database as it is. Where that holds
    the file they change nothing, but for one thing: a write with one of them needs the right map of S13.3.6 also without the receipt,
    since nothing stores it anew. For `--no-auto-import` together with `--no-auto-flush` see S13.7.5.1.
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
      put the old database away (S13.7.7). Where its audit refuses the heal, or fails at a table that it can't open, `br` says why on
      standard error, `warning: WHY. This read-only command reads issues.jsonl directly instead (as with --no-db).`, WHY being the
      audit's refusal or the engine's error for that table's page (`Database error: internal error: OpenRead failed: could not open
      storage cursor on root page 2`): also where a table's root is a page of the schema, or a page of `issues` is zeros.
      Cases: db_*_aged_*, db_*_old_*, setup_*_aged_recovery_*, setup_show_aged_*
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
      than the port reads a file that says the same, as with a value of DISC-007 or DISC-014, or a wisp (S2.14). (A status like
      `done` that `br` wrote itself, which its import makes `closed`, is answered since 12-28, but by `ready` and `blocked` where
      who waits names it: S39.11.) A table of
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
    - no row that the file lacks is a tombstone, since then `br` sorts the lines (S12.7), or has the id of the command;
    - for a `close` without `--force`, no row that the file lacks has a link to one of its ids, or an id that is one of them, a dot and
      more: it could be a child that holds the issue open (S16.3, S16.4). For `--suggest-next`, which names all that waited (S16.8), and
      for a `create` (S17.4, S17.7) there is no such row at all.

    Everywhere else the port refuses (DISC-022). Where a row differs from its line `br` writes every line from its rows, or, if the file
    also lacks a row, none, with status 0. With a flag of S13.3.8 it imports nothing, and writes the line from its row: there only
    what the lines say has to be what the rows say, and not the bytes, such as blanks or the order of the lines.
    `br` imports as soon as it holds the folder's lock and the database's. What stops an import (S13.3.10.1) stops the write there,
    before the file's lock, status 7. Without an import the same faults are found under three.
    Cases: add_db_lived_agreed_*, add_db_clean_new_unsorted, add_db_bypassed_*_later, add_db_upper_new_to_*, add_db_unchecked_*,
    add_db_*_later_write, add_db_*_as_is_no_import, add_db_paired_*, close_db_lone_*, add_db_lone_*, update_db_lone_*
- **S13.4** The folder is the next one from here upwards that has a folder `.beads`. A file of that name is none, and neither is a link
  that leads nowhere. DISC-020: `br` also takes a `_beads` there. If there is none, it is refused. The path of `-f` counts from where
  the program began. A tracker without `issues.jsonl` has no issues. A write there is refused, and leaves `.write.lock` and the lock
  for the database. With a folder or a named pipe in its place every command is refused, and a write leaves the same.
  Cases: setup_ready_below, setup_show_below, setup_list_below, setup_*_below_*, add_setup_below, add_setup_below_*,
  setup_list_no_file, setup_ready_no_file, setup_show_no_file, add_setup_no_file, setup_list_file_folder, setup_file_pipe_*
- **S13.5** The rules of the project. `.beads/policy.yaml` is read by every command, and `.beads/routes.jsonl` by those that take an id,
  as are the routes of a town: a folder with `mayor/town.json`, this one or one above. Blank lines and comments are no rules, and
  a folder in the place of `routes.jsonl` or `town.json` isn't there. A policy or a route that `br` can't read, that isn't UTF-8 or that says
  something it can't take ends the command with 7, after a write has taken its locks. What the rules of a policy do say S41.4, S99 and S110; keys
  that nobody knows S115.4; where a route leads S41.5, S114 and S115.5.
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
    another; where one of the 73 is gone, `br` fails once it needs that. Beside an index of somebody else's it goes on (DISC-026). A trigger
    in the schema stops `br` where it reads or writes the database, and with `--no-db` it passes over it, and so does the port. A row of `issues` that ends before its last columns has their defaults.
    A row of `comments`, `events`, `gate_result_history` or `capacity_exemption_history` has a place for its number, where SQLite writes
    NULL. An early engine of `br` left the place out, so that each other value stands one place before its column, and a later one wrote
    the number itself there. The place is there if the row has as many values as the table has columns, or NULL stands in it, or the row
    is shorter and its own number stands in it; the number is always the tree's (`storage_cursor_payload_includes_rowid_alias`,
    fsqlite-vdbe 0.4.10; no case yet).
    A write also needs the list of free pages, and no root of a tree on it. The list has as many pages as the header counts, and what
    stands behind them is nothing to `br`; it fails where a trunk comes twice before that count, or has more leaves than fit. A row `sync_merge_pending_v1` or `_v2` in `metadata`
    stops a write, also with `--no-db`, when it holds two locks, before it could find such damage; and `br` reads there as before,
    where the port refuses. The row `runtime_schema_witness_v1` names version 19 and the schema's cookie, unless the schema was
    changed: `br` then mends it, and the port refuses (DISC-022), but for a trigger or an index of another's name, where both do.
    Cases: db_*_page_*, add_db_page_*, db_list_head_*, add_db_head_*, db_list_merging*, add_db_merging*, db_list_unchecked, add_db_unchecked*,
    db_list_indexed, add_db_indexed*, db_list_triggered, add_db_triggered*, update_db_triggered*, close_db_triggered*, create_db_triggered*, db_list_freed*, add_db_freed*, db_list_text_*, add_db_text_*,
    db_list_nothing_*, add_db_nothing_*, db_list_schema_*, add_db_schema_*, db_list_extended, add_db_extended*, db_list_row_twice,
    add_db_row_twice*, db_list_name_twice, add_db_name_twice*, db_list_short, add_db_short*, db_*_odd_*, add_db_odd_*,
    db_*_wide*, add_db_wide*
  - **S13.7.5** The WAL and its index (two locks for a write). A WAL shorter than its header of 32 bytes is none. Its header has a magic
    number, version 3007000, a size of a page and its own sum. The index, `-shm`, has at least 136 bytes and two equal copies of its
    header, with version 3007000, its sum, the WAL's size of a page and salts, a last frame that the WAL has, and not one beyond it
    in the database or at a reader; each frame up to the last has the salts and the running sum, and the last ends a commit. An index
    of zeros, or none, is fine only beside a WAL that has its header alone, and none is not with `--no-db`. The frames up to the index's
    last one are the ones that count. Without a WAL, a write also needs an index with no more frames in the database than it has.
    The mark that says whether the index was made (byte 12) is 0 or 1.
    Cases: db_list_clean_index_*, add_db_clean_index_*, db_list_clean_wal_*, add_db_clean_wal_*, db_list_settled_index_*,
    add_db_settled_index_*, db_list_settled_wal_*, add_db_settled_wal_*
    - **S13.7.5.1** `br` makes an index anew before it does anything else (`recover_wal_index_for_startup`), but for `sync --status`: where
      there is none beside a WAL of at least 32 bytes, where its mark is 0, and where it is another WAL's by its size of a page, its order
      of bytes or its salts. One that names no WAL, as SQLite makes it beside a WAL that has its header alone, stays. With
      `--no-auto-import` and `--no-auto-flush` together a read of `br` opens the database to read alone, can't make one, and fails where
      there is none. `--allow-stale` isn't `--no-auto-import` there. With `--no-db` nothing is made. Where the WAL has frames and the
      index isn't its own, or was never made, the new one doesn't come about: `br` fails under two locks, also in `sync --flush-only`.
      `sync --status` reads such a WAL without its index, and answers, where the port refuses (DISC-026).
      Cases: db_list_fixed_*, db_list_no_import_*, db_list_no_flush_*, db_list_stale_*, db_*_fixed_unindexed, db_*_fixed_bare,
      sync_*_db_clean_index_*, sync_*_db_settled_*
    - **S13.7.5.2** For a new index `br` checks the whole database on a copy, all tables and indexes, and fails if one isn't as its engine
      has it. The port checks what S13.7.4 says of a database of its own version. Beside an older one (S13.3.9) it knows neither the
      tables nor the indexes, and refuses each command that reads the database. DISC-022: `br` answers if that one is whole. All 14 such
      databases that were found in use were not: `br` 0.7.6 fails beside them, status 1 the first time and 6 from then on, until its
      `doctor` has mended them. `sync --status` makes no index, and fails where one is needed (S15.9). An index beside a WAL of fewer than 32
      bytes stays as it is, and so does one as SQLite makes it, which names no WAL.
      Cases: db_*_aged_unindexed*, add_db_aged_unindexed*, db_*_aged_bare*, add_db_aged_bare*, sync_*_db_aged_*, update_db_aged_*,
      close_db_aged_*, create_db_aged_*, db_list_aged_index_stock*, add_db_aged_index_stock*, db_list_aged_indexed_wal_*,
      add_db_aged_indexed_wal_*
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
  - **S13.7.9** A write that its database refuses with damage that the write meets only as it writes, beside a database and a file
    and without `--no-db`, has `br` recover: a WAL or certificate that is corrupt, or a malformed index of a table that the write
    writes in (each write adds an event and marks its issue dirty; `label add` writes labels and `comments add` comments). Not where
    it fails before it writes, with the write's own error: a malformed page of a table (its reads find it first, add_db_page_events),
    a file newer than the database (its import comes first, add_db_*_later_write), a malformed index of `dirty_issues` without
    `--no-auto-import` (it looks for changes that wait first, add_db_page_dirty_index). An index that the write neither reads nor has
    to change stays as it is, and the write answers (S56.8). The recovery: it moves the files of the database into `.br_recovery`, each as
    `NAME.STAMP.bak`, and makes the database again from the file. For `create`, `update` and `close` the write then goes on as beside
    a database made from the file (S60), with the answer and the file of one. For `comments add`, `label add`, `defer` and `undefer` the new
    database stays as its WAL has it, beside no SHM, the files stay moved, and the write fails with status 7 (`CONFIG_ERROR`): "automatic
    database recovery failed after `comment add`, `label add`, `defer` or `undefer` write", for the issue of the first two, and the write's own
    error after it. The next command finds a WAL with frames beside no SHM, and refuses (S13.7.5.1). `q` refuses with the write's own
    error. A busy database is no damage. Where nothing is to be changed, as by `reopen` of an open issue, it writes nothing and answers
    (S56.8). Cases: dmgw_*

## S14. `update`, the second command that writes

As in S12, the answer is standard output, the status, and the files after the command. The definitions are in
`beads_rattle/specs/Update.antt`. The last clause, and what the others say about `last-touched`, are the shell's.

- **S14.1** The ids, each whole and in any case (S1.4), in the order of the answer. The file is read as in S12.1. Each issue is asked
  before any is changed, and one refusal refuses all of them, with nothing written. Refused: an id that isn't in the file or is a
  wisp's; a tombstone, if anything is asked; one id twice, unless nothing is asked but `--append-notes` of a text that is there and
  a checklist that is so already (S14.15), or labels alone that only come or only go (S14.16).
  DISC-012: `br` also takes a part of an id, and white space around it. Without an id, the issue is that of `last-touched`: its first
  line, trimmed, if the file is UTF-8 of at most 4,096 bytes, and unless its second line, trimmed, names another than the actor of
  S12.4. With `--json` that is refused.
  Cases: update_two, update_two_*, update_twice, update_twice_*, update_missing, update_partial_id, update_upper_id, update_spaced_id,
  update_empty_id, update_among_others, update_tombstone, update_tombstone_*, update_wisp, update_no_id_*, update_empty_file,
  update_valid_*, update_priority_9_in_file, update_assignee_201_in_file, update_tick_on_ids_*, update_tick_add_ids_*,
  update_label_twice_*, update_last_touched_*, update_tick_touched, update_label_touched
- **S14.2** `--status` is taken in small letters, and `inprogress` is `in_progress`. `closed` and `tombstone` are refused, also beside
  `--claim`. Each other text is a status, also an empty one and `done`, which S2.6 reads as `closed` in the file and which here isn't
  closed. Refused: more than 50 characters. DISC-005: a space, a colon, a control character or a letter beyond ASCII, which `br` takes.
  Cases: update_status, update_status_*, update_human_status_control, update_empty_status_human
- **S14.3** `--priority`: without the white space at its ends, one `p` or `P`, then perhaps a `+`, then digits for 0 to 4. `-` may
  stand before zeros only. The priority that the issue has isn't written, and changes nothing.
  Cases: update_priority_*, update_nothing_same_priority, update_cli_priority_*
- **S14.4** `--title`: not blank, and 500 characters at most. `--assignee` and `--owner`: 200 characters at most, and empty is none. No
  text may hold a NUL. Cases: update_title, update_title_*, update_assignee, update_assignee_*, update_owner, update_owner_*,
  update_empty_people, update_empty_people_*, update_description_file_nul, update_description_stdin_nul
- **S14.5** `--claim` makes the status `in_progress` and the assignee the actor, whatever `--status` and `--assignee` say. The actor is
  that of S12.4, whole also with a line break in it, and 200 characters at most. Refused for a closed issue, a deferred one, one whose
  `defer_until` is after now, and one of another assignee: trimmed, and not blank, it isn't the actor's name. `--force` changes none of
  that. The keys `claim-exclusive` and `claim.exclusive` of the configuration should refuse a second claim by the same actor. In `br`
  0.7.6 they change nothing.
  Cases: update_claim, update_claim_*, update_exclusive_*, update_done_claim_other_case, update_empty_assignee_claim
- **S14.6** A start, which is `--claim`, or `--status` with `in_progress` in any case but not `inprogress`, is refused without `--force`
  if the issue waits for another: a blocker of S4.1 that isn't there only for a parent or a child, whatever the status of the issue
  itself. A blocker whose status is `child-open` or `parent-blocked` doesn't count: `br` takes those for its own words.
  Cases: update_progress_blocked, update_progress_blocked_*, update_open_blocked, update_start_*, update_claim_blocked,
  update_claim_blocked_*, update_claim_blocker_*, update_claim_link_*, update_claim_related, update_claim_epic_children,
  update_claim_child_of_blocked, update_two_blocker_and_blocked
- **S14.7** `--description` (also `--body`), `--design`, `--acceptance-criteria` (also `--acceptance`), `--prerequisites` and `--notes`:
  refused without `--force` if the new text has fewer than half as many characters as the old one. `--description-file` is a file, from
  where the program began, or `-` for standard input. Its text is taken as it is, with a byte order mark. Refused if it can't be read or
  isn't UTF-8.
  Cases: update_description, update_description_*, update_body, update_design_*, update_acceptance_*, update_prerequisites_*,
  update_notes, update_notes_*, update_shrink_*, update_clear_empty
- **S14.8** `--append-notes`, once or several times: the texts are one block, with a line feed between two. A blank one is refused. The
  notes get the block on a line of its own, unless they end with it already and it begins a line there. Then nothing is written.
  Cases: update_append, update_append_*, update_two_append_*
- **S14.9** `--if-unchanged`, for one id: a date, trimmed, which has to be the same instant as `updated_at`, to the nanosecond.
  Cases: update_if_unchanged, update_if_unchanged_*
- **S14.10** `--transition-comment`: refused if the status of an issue doesn't change, if it is blank or holds a NUL, or if the actor
  has more than 200 bytes. Each issue gets it as a comment by the actor, trimmed, with the numbers of S12.5 in the order of the ids.
  Cases: update_transition_comment, update_transition_comment_*, update_claim_comment_actor_*, update_two_comments, update_with_comments
- **S14.11** Each field that is named is written, also with its old value, but the priority. `updated_at` becomes now. Refused if
  something is written, other than labels alone, and `created_at` is after now. A status that is named, or a claim, takes `closed_at`, `close_reason`
  and `closed_by_session` away, with `deleted_at` also `deleted_by` and `delete_reason`, and what S12.8 says of a bypassed policy, if
  the issue was closed. The line is that of S12.8, in the place of S12.7, or in a file as S12.11 has it. If nothing is written the file stays, byte
  for byte, and there is no copy in the history. `last-touched` gets the last id also then (S12.10).
  Cases: update_reopen, update_reopen_*, update_closed_*, update_open_*, update_bypassed_title, update_created_later,
  update_created_later_nothing, update_no_db, update_no_db_*, update_nothing, update_nothing_*, update_all, update_random_*
- **S14.12** The answer with `--json`, also with `-q`: a list with `id`, `title`, `status`, `priority`, `assignee`, `owner` and
  `updated_at` of each issue. An empty assignee or owner is `null`. With `--append-notes` also `notes`: `appended`, the block; `applied`,
  whether it was written; `chars_before` and `chars_after`; `text`. S14.15 has what stands before that. Cases: update_quiet_json, update_claim_all, update_env_json,
  update_tty_json, and those above with `--json`
- **S14.13** Without `--json`, for each issue `Updated ID: TITLE`, then a line `  NAME: OLD → NEW` for `status`, `priority` (`P2`),
  `assignee` and `owner` if it changed, where `(none)` is for an empty name, then what S14.16 and S14.15 have, and with `--append-notes` whether they were written, and how
  many lines and characters the notes have. If nothing is asked it is `No updates specified for ID`, also with `--force`. In the title,
  the assignee and the owner a control character is written as Rust's `escape_default` writes it. `-q` prints nothing. A terminal
  changes nothing. DISC-021: other formats.
  Cases: update_human, update_human_*, update_quiet, update_all_human, update_env_toon, update_tty, update_tty_plain
- **S14.14** The options, the locks, the setup and the rules are as for `comments add` (S1.1, S12.10, S13). `--description` beside
  `--description-file`, and `--notes` beside `--append-notes`, are wrong use. There is no `--robot` and no `--format`. `--agent-name`,
  `--harness` and `--model`, and the variables for them, change neither the file nor the answer: `br` keeps them in its database.
  `--session` is refused, as the only status that it goes with is `closed`. DISC-024 has the options that the port doesn't take yet.
  Cases: update_cli_*, update_option_*, update_attribution, update_attribution_*, update_session_*, update_policy, update_policy_*,
  update_inherited, update_no_auto_flush, update_lock_timeout, update_below, update_below_file, update_no_file, update_db_*
- **S14.15** `--check-acceptance`, `--uncheck-acceptance` and `--add-acceptance`, each once or several times, change the checklist of S4.7
  where it stands. They don't go with `--acceptance-criteria` (wrong use), and their value may begin with a hyphen.
  - **S14.15.1** Which tasks: if each part between commas is digits, with white space around them or not, these are their numbers, from 1.
    Any other value is one text as a whole, trimmed, and in any case: the task that has this text, if it is one, or else the one
    that has it as a part. Refused: a number that isn't there, 0 too; a text of no task, or of several; a blank value; a task to
    be checked and unchecked at once. DISC-033: a text beyond ASCII, and any text beside a task with U+0130 or U+212A.
    Cases: update_tick_on_*, update_tick_off_*, update_tick_twice, update_tick_twice_human, update_tick_against*, update_tick_wrong_*, update_tick_picks_*,
    update_tick_among_*, update_tick_beside_*, update_tick_alone_*, update_tick_no_value*
  - **S14.15.2** Only the character between the brackets changes, to `x` or a space, and only where the task isn't so yet: an `X` stays.
    Cases: update_tick_both, update_tick_both_human, update_tick_on_in_*, update_tick_off_in_*
  - **S14.15.3** A new task is a line `- [ ] TEXT`, with its text trimmed and with the bullet of the last task that was there. It goes behind the
    last line, before the line ends that the text has there, or takes the place of a blank text. The line end is CR and LF if the text has that
    anywhere, else LF. Refused: a blank text, one with a CR or an LF in it, and any if the checklist ends in an open block of code.
    Its number can't be asked for in the same command. Cases: update_tick_add, update_tick_add_*
  - **S14.15.4** If the text is another one then, it is written (S14.11). With `--json` the answer has `acceptance_criteria` behind `updated_at`, also if
    nothing changed: `items` as in S4.7, `checked_count`, `total`, `remaining`, and the numbers of the tasks that were asked to be `checked` and
    `unchecked`, in their order and each once, and of those `added`. Without it there is a line `ID acceptance criteria (N items)`, one for each task,
    `  [x] NUMBER  TEXT`, where the numbers are as wide as the last one and a control character is written as in S14.13, and
    `checked N (1,2) · unchecked N (3) · added N (4) · N of N complete · N remaining`, without the groups that are empty.
    Cases: update_tick_done_*, update_tick_attached*, update_tick_no_db*, update_tick_odd_title, update_tick_later_issue,
    update_tick_done_later_issue, update_tick_beside_*, update_tick_done_beside_wisp, update_tick_off_beside_field*
- **S14.16** `--add-label`, `--remove-label`, each once or several times, and `--set-labels` (also `--labels`), whose values are one list with commas
  between the labels, white space around them, and blank ones left out. First the new ones come, then the others go, and then the list takes the place
  of all, also an empty one. Each is a label of S2.11, or the command is refused, as it is with more than 64 of them, also before some go.
  The issue is written if one of these steps changes something, even if a later one takes it back. The answer with `--json` doesn't have them. Without
  it there is a line `  labels: +NEW -GONE` if the labels are others in the end, below those of S14.13: the new ones in the order in which
  they were asked for, and the others too, before those that aren't on the list.
  Cases: update_label_*

## S15. `sync --flush-only` and `sync --status`

Both read the database that `br` has beside the file, and neither imports a changed file into it. Without one `br` makes it from
the file first, as for any command (S13.3.1), under the locks of a write.

- **S15.1** Exactly one of the eight modes. The port answers two, and with `--flush-only` no `--force` (DISC-027). `br` fails on
  two modes or none, on `--dry-run` or `--rebuild` with another mode than theirs, and on `--export-parallelism 0`, before it looks
  for `.beads`. Wrong use, status 2, is what clap refuses, also an option without the one it needs: `--skip-invalid-records`
  without `--import-only`, `--expect-plan-sha256` without `--apply` (but not beside `--dry-run`, which `--apply` doesn't go
  with), `--resolve-source-id` without `--reconcile-additive`,
  `--witness-chunk-lines` and `--witness-parallelism` without `--witness`, `--force-db` and `--force-jsonl` without `--merge`; and
  `--dry-run` with `--apply`, and two of `--force`, `--force-db` and `--force-jsonl`. `--robot` is `--json`. With `-q` and no JSON
  nothing is printed. With `--status` an `--error-policy` isn't looked at, and `--force` changes nothing. `--manifest`,
  `--orphans`, `--rename-prefix`, `--allow-external-jsonl`, `--export-parallelism`, `--actor`, `--no-auto-import`, `--allow-stale`
  and `--no-auto-flush` change nothing. DISC-021: other formats, and a terminal.
  Cases: sync_flush_opt_*, sync_status_opt_*, sync_no_mode, sync_both_modes, sync_twice, sync_two_faults, sync_*_tty*,
  sync_*_format_*
- **S15.2** `--flush-only` has nothing to write if no issue is dirty, the last import kept nothing that the file lacks
  (`needs_flush`), the file is the one of the last import or export by its hash, the database has each of the file's issues, and
  the file each tombstone of the database that hasn't expired and none that has. Then it says so, in JSON with the name of the
  error policy, and `beads.base.jsonl` becomes the file, byte for byte, with mode 600. One that is it already stays as it is. If
  the name is a link's or a folder's, or the old one can't be read, `br` fails. Where one of these isn't so, `br` writes the file,
  or fails: DISC-027. So it is without a database and with `--no-db` (S15.9) if the file has an issue that an import leaves out, a
  wisp or an ephemeral one. The locks, and what fails between them: `.write.lock`; the database's; the file's if `br` reads the
  file itself; then a policy, a prefix that can't be used if `br` reads the file itself, and the word of `--error-policy`; the
  file's, if it isn't held yet, before it looks whether there is anything to write; and the one of `beads.base.jsonl`, if that is
  written. `.sync.lock` doesn't count. A link at `issues.jsonl` stops it under the first two. `br` reads `metadata` first, and the
  rows only once it holds the file's lock. So what is wrong with the WAL, with `metadata`, with the schema, with a database of two
  formats (its bytes 18 and 19) or with a lock of the openers stops it under two locks, and what is wrong with a row, an index or
  a tree under three. It writes nothing to the database: where no frame of the WAL counts, neither the certificate nor its head
  matters, and where one does, the certificate is absent, empty, or ends with a whole record, also behind a link. `br` reads one
  whose last record is cut off, too (DISC-027).
  Cases: sync_flush_db_*, sync_flush_file_*, sync_flush_alone_*, sync_flush_no_db_*, sync_flush_base_*, sync_flush_lock_*,
  sync_flush_without_*, sync_flush_beside_*, sync_flush_setup_*, sync_flush_faults_*
- **S15.3** `--status` writes nothing. A line that begins with `<<<<<<<`, `=======`, `>>>>>>>` or `|||||||` is a mark of a merge
  that somebody has to finish. A file with one is no file with issues, and isn't read.
  Cases: sync_status_file_mark_*
- **S15.4** The file is newer if its hash isn't the stored one, or if `metadata` says that some of its rows aren't imported. The
  database is ahead if an issue is dirty, if `needs_flush` is set, or if there is no file and it has issues.
  Cases: sync_status_db_*, sync_status_file_*
- **S15.5** Nine things can be wrong, in this order: no database beside the file, or one that doesn't begin as SQLite's do
  (`recoverable`); its index without a WAL (`degraded`); a WAL of 1 to 31 bytes (`recoverable`); a mark in the file (`unsafe`); a
  journal of SQLite, a `.beads.lock` that is half an hour old, a newer file, and a database that is ahead (`degraded`). The health
  is the worst of them, or `healthy`. The first three show only with `--no-db`: else `br` makes the database, or fails.
  Cases: sync_status_beside_*, sync_status_orphan_*, sync_status_without_*, sync_status_no_db_*, sync_*_held_*
- **S15.6** `coverage` counts the issues that an export would have, tombstones too, and the ids of the file. It isn't there if
  there is no file, or a line of it is no object with an id, as a mark. They have drifted apart if the two numbers differ.
  Cases: sync_status_alone_wisp*, sync_status_alone_ephemeral*
- **S15.7** The JSON is indented by two spaces. `last_export_time`, `last_import_time` and `jsonl_content_hash` are there if the
  database has them and they aren't empty, as an import leaves the first. `git_export` is always the same: `br` doesn't ask git.
  Cases: those above with `--json`
- **S15.8** In words: the number of dirty issues, the two times, whether there is a file, and a verdict. Of a newer file, a
  database ahead and a drift it names the first.
  Cases: those above without `--json`
- **S15.9** With `--no-db`, and without a database, the answer is that of a database that `br` has just made of the file: nothing
  dirty, the file's hash, and as `last_import_time` this moment; without a file neither. With `--no-db` the anomalies beside a
  database count all the same, `--status` answers beside each one and takes no lock, and `--flush-only` takes the three locks of a
  write at once, also without a file, and fails beside an older schema and a merge half done. Without a database both take the
  locks of a write, and their files stay. Where `--status` can't open the database, or can't read its schema or `sqlite_sequence`,
  `br` opens it once more to mend it, under `.write.lock` and the database's lock, and fails: those two files stay. So it is
  beside a WAL of 32 bytes or more without an index, and beside an older schema also where the index is one that is made anew
  (S13.7.5.1). It doesn't try again where only `metadata` or an older version stops it, nor
  where the database's name is a link's, a folder's or a named pipe's. Beside guards that are open to others it mends their modes
  under the same two locks, and then answers. Without a database a folder at `issues.jsonl` stops it before any lock, and a folder
  `.beads` where it can make no file under those of a write. `br` answers the next call from the database that it made, with the
  first moment, and the port, which makes none, with a new one (DISC-027).
  Cases: sync_*_no_db*, sync_*_no_folder, sync_*_alone_*, sync_*_below*, sync_*_orphan_*, sync_*_state_*
- **S15.10** Of what stands around the file, both read `metadata.json`, `config.yaml` and a policy (S13.4, S13.5), and fail on one that
  can't be read. Neither reads the routes, nor asks whether a write would keep a history or flush. A prefix that can't be used stops
  them only where `br` reads the file itself, so not beside a database. The days that a tombstone is kept count for `--flush-only`
  alone: with fewer of them than its age, the export would leave it out (DISC-027). Beside a database `--status` answers whatever
  stands at `.write.lock`, the database's lock or the file's. `.sync.lock` and the lock of a transition don't count for either, and
  those of the openers stop both.
  Cases: sync_*_setup_*, sync_status_lock_*

## S16. `close`, the third command that writes

As in S14, the answer is standard output, the status, and the files after the command. The definitions are in
`beads_rattle/specs/Close.antt`. The last clause, and what the others say about `last-touched`, are the shell's.

- **S16.1** The ids are those of S14.1, also without an id, and the file is read as in S12.1. DISC-012: a part of an id.
  Cases: close_one, close_two, close_upper, close_unknown, close_empty_file, close_wisp, close_wisp_*, close_id_*, close_no_id_*
- **S16.2** Each issue is asked before any is closed, and one refusal refuses all of them, with nothing written. Refused: an id that
  isn't in the file or is a wisp's; one id twice, also with `--force`; an issue that is closed or a tombstone, or was made after now; and
  without `--force` one that S16.3, S16.4 or S16.5 holds open. DISC-028: where only some are refused, `br` closes the others.
  Beside a wisp with `--no-db` it has then copied the file into the history before it fails (S12.11), and so does the port, but not where
  an id isn't there or comes twice.
  Cases: close_twice, close_twice_*, close_unknown_beside, close_unknown_beside_force, close_closed_*_and_a_wisp_no_db,
  close_status_*, close_created_*, close_template,
  close_pinned, close_full, close_blocked_force, close_blocked_force_*
- **S16.3** Held open by a child: an issue with a dependency `parent-child` on it that isn't closed, a tombstone or a template (S4.1).
  Being closed along with its parent doesn't help. A blocker of S4 for epics (`child-open`) doesn't count here. The reason says
  `N/M open children`: M the children that aren't templates, closed or not, and N those that hold it open (`get_epic_counts`).
  Cases: close_parent, close_parent_*, close_link_parent_child, close_link_parent_child_*
- **S16.4** Held open by a dotted child: an issue that is `open` or `in_progress` and no template, whose id is the closed one's, a dot,
  and more without another dot. One that is closed along doesn't count.
  Cases: close_dotted, close_dotted_*
- **S16.5** Held open by a blocker: a dependency of the kinds of S4.1, but not `parent-child`, on an issue there that isn't closed, a
  tombstone or a template, and isn't closed along. A blocker with the status `parent-blocked` doesn't count: `br` takes that for its own
  word. The parent's own blockers don't count.
  Cases: close_link_blocks, close_link_blocks_*, close_link_conditional_blocks, close_link_conditional_blocks_*, close_link_waits_for,
  close_link_waits_for_*, close_link_related, close_link_related_*, close_link_discovered_from, close_link_discovered_from_*,
  close_link_duplicates, close_link_duplicates_*, close_link_odd, close_link_odd_*, close_blocker_*, close_blocked_human,
  close_blocked_by_two, close_chain, close_chain_*, close_cycle, close_cycle_*, close_child_of_*
- **S16.6** The status becomes `closed`, `closed_at` and `updated_at` now, and `close_reason` the text of `--reason`, or `done` without
  one. An empty reason isn't written (S12.8). `closed_by_session` becomes the text of `--session`, and stays without it. `deleted_by`
  and `delete_reason` go with `deleted_at` (S14.11). What a bypassed policy left stays. `--transition-comment` is that of S14.10. The
  line is that of S12.8, in the place of S12.7, or in a file as S12.11 has it. `last-touched` gets the last id (S12.10).
  Cases: close_reason_*, close_session_*, close_comment, close_comment_*, close_open_*, close_actor_long, close_one_no_db
- **S16.7** The answer with `--json`, also with `-q`: a list with `id`, `title`, `status`, `closed_at` and `close_reason` of each issue in
  the order of the ids. The date has the offset `+00:00` and no `Z`. An empty reason is there. Without `--json` it is
  `✓ Closed ID: TITLE (REASON)` for each, where a control character is written as in S14.13. `-q` prints nothing.
  Cases: close_one_*, close_two_human, close_title_control, and those above with `--json`
- **S16.8** `--suggest-next`, for one id: what was blocked (S4.4) before the closing, isn't afterwards, and is `open` or `in_progress`, by
  priority, the newest first, then by id. A link to `external:…`, in any letter case, doesn't count here, before or after: `br` asks its
  table `blocked_issues_cache`, which has none of these, so an issue that still waits for another project is named too, and `ready`
  leaves it out all the same. With `--json` an object with `closed`, the list of S16.7, and `unblocked`, each with `id`,
  `title` and `priority`. Without it, after an empty line `Unblocked N issue(s):` and a line `  ID: TITLE` for each, or nothing if there
  is none. Refused for two ids. Cases: close_next, close_next_*, closerule_next_*
- **S16.9** The options, the locks, the setup and the rules are as for `update` (S14.14), and there is `--robot`. `--agent-name`,
  `--harness` and `--model`, and the variables for them, change neither the file nor the answer. `--bypass-policy` needs a
  `--bypass-reason` that isn't blank, and the other way round; without a policy the two change nothing, and S110.5 says what they do
  with one. A terminal changes the plain answer as S52.6 says, unless `NO_COLOR` or `TERM=dumb` says that it is to be plain.
  What holds an issue open `br` reads from the database, which can say more than the file does (S13.3.5).
  Cases: close_opt_*, close_attribution, close_attribution_*, close_bypass, close_bypass_*, close_env_*, close_tty, close_tty_*,
  close_policy, close_policy_*, close_inherited, close_below, close_no_file, close_db_*

## S17. `create`, the fourth command that writes

As in S14, the answer is standard output, the status, and the files after the command. The definitions are in
`beads_rattle/specs/Create.antt`. SHA-256, the settings, the locks and `last-touched` are the shell's.

- **S17.1** One issue, with the title that is a word or `--title`. Both, or two words, are wrong use. Refused, with nothing written: no title,
  or one that S2.8.1 refuses; a value that S2.8.2 to S2.8.4, S2.10 or S2.11 refuse of a line, the actor among them; a priority that S14.3
  refuses. An estimate beyond an `i32` is wrong use. The title stays as it is, with its blanks and line breaks. Without its option the type is
  `task`, the priority 2 and the status `open`. A type and a status are in small letters, and else as they are given: `done` stays `done`, and
  a type may be empty. DISC-005: a status with a blank in it.
  Cases: create_plain, create_plain_no_db, create_no_title, create_no_title_no_db, create_title_*, create_both_titles,
  create_both_titles_no_db, create_two_words, create_two_words_no_db, create_two_faults, create_two_faults_no_db, create_description_*,
  create_body, create_body_no_db, create_priority_p1, create_priority_p1_no_db, create_priority_small_p, create_priority_small_p_no_db,
  create_priority_blank, create_priority_blank_no_db, create_priority_bad, create_priority_bad_no_db, create_priority_word,
  create_priority_word_no_db, create_priority_empty, create_priority_empty_no_db, create_type_*, create_status_*, create_closed,
  create_closed_no_db, create_estimate_*, create_assignee_*, create_owner_*, create_ref_200, create_ref_200_no_db, create_ref_201,
  create_ref_201_no_db, create_labels_51, create_labels_51_no_db, create_label_*
- **S17.2** The prefix of the id. `.beads/config.yaml` says it as `issue_prefix` or `issue-prefix`, or else the row `issue_prefix` of `br`'s
  database, or else it is that of the first line of the file whose `status` isn't written `tombstone`, also if that is a wisp: its id up to
  the last `-`. `br` makes it small, and leaves the letters, the digits and `_-.:#` of ASCII, 64 of them at most, without the signs at the
  end. If nothing is left, it fails for one that is configured (S13.1), and takes `br` for one of the file. In the YAML a null or empty value
  counts as none; an empty row in the database is one that `br` can't use, and it fails if the YAML has no prefix. DISC-020: a value that YAML takes for a number or a
  truth, and the key `prefix`. DISC-022: a row `prefix` or `issue-prefix` beside the other in the database, since `br` takes one of them by
  chance, another one from run to run, and two rows `issue_prefix`, for which it makes the database anew (S13.3.7).
  Where `br` makes a new database, because the schema is older than 13 (S13.3.9), the row of the old one is gone, and the prefix is that of
  the YAML or of the file. DISC-020: a value on the next line, one with a `\`, a quote or a tag in it, and a key that isn't at the left.
  Cases: create_prefix_crlf, create_prefix_*_crlf, create_prefix_*_crlf_no_db, create_prefix_crlf_no_db, create_prefix_quoted_key, create_prefix_quoted_key_no_db, create_prefix_next_line,
  create_prefix_next_line_no_db, create_prefix_escaped, create_prefix_escaped_no_db, create_prefix_quote_in, create_prefix_quote_in_no_db,
  create_prefix_nested, create_prefix_nested_no_db, create_prefix_tagged, create_prefix_tagged_no_db, create_prefix_block,
  create_prefix_block_no_db, create_prefix_other, create_prefix_other_no_db, create_prefix_dash, create_prefix_dash_no_db, create_prefix_quoted,
  create_prefix_quoted_no_db, create_prefix_double, create_prefix_double_no_db, create_prefix_comment, create_prefix_comment_no_db,
  create_prefix_commented, create_prefix_commented_no_db, create_prefix_null, create_prefix_null_no_db, create_prefix_nothing,
  create_prefix_nothing_no_db, create_prefix_none, create_prefix_none_no_db, create_prefix_both_same, create_prefix_both_same_no_db,
  create_prefix_capital_key, create_prefix_capital_key_no_db, create_prefix_long, create_prefix_long_no_db, create_prefix_long_64,
  create_prefix_long_64_no_db, create_prefix_cut_at_sign, create_prefix_cut_at_sign_no_db, create_prefix_signs, create_prefix_signs_no_db,
  create_prefix_unusable, create_prefix_unusable_no_db, create_prefix_wide, create_prefix_wide_no_db, create_prefix_file_*,
  create_prefix_number, create_prefix_number_no_db, create_prefix_exponent, create_prefix_exponent_no_db, create_prefix_word,
  create_prefix_word_no_db, create_prefix_short_key, create_prefix_short_key_*, create_db_prefixed, create_db_prefixed_*, create_db_rich,
  create_db_rich_*, create_db_*_configured, create_db_*_unconfigured
- **S17.3** What is hashed: the title, the description or nothing, the actor, the clock in nanoseconds since 1970, and a number from 0 to 9,
  each behind its length in bytes and a colon. A clock whose nanoseconds are beyond an `i64`, in the year 2262, is 0 there. The actor is that of S12.4.
  Cases: create_description_blank, create_description_wide, create_actor, create_actor_no_db, create_actor_empty, create_actor_empty_no_db,
  create_actor_200, create_actor_200_no_db, create_actor_201, create_actor_201_no_db, create_env_user, create_env_actor, create_title_wide_500, create_clock_*
- **S17.4** The id ends with the last digits in base 36, in small letters and with zeros before them, of the first 64 bits of that SHA-256.
  They are 3, or as many up to 8 that two of N random ones are alike with a chance below 1 in 4, `1 - e^(-N² / (2 · 36^size))`. N is the
  number of issues, with tombstones and without wisps: 4 begin at 164 issues, and 5 at 984.
  Cases: create_count_163, create_count_163_*, create_count_164, create_count_164_*, create_count_983, create_count_983_no_db,
  create_count_984, create_count_984_no_db, create_empty_file, create_empty_file_no_db
- **S17.5** `--slug` stands between the prefix and the digits, with a dash behind each: its letters and digits of ASCII, made small, and one dash
  for all that stands between two of them. It has 48 bytes at most, and with the prefix and a dash 64, and then no dash at its end. An empty
  one is none, and a child has none.
  Cases: create_slug, create_slug_no_db, create_slug_empty, create_slug_empty_no_db, create_slug_nothing, create_slug_nothing_no_db,
  create_slug_long, create_slug_long_no_db, create_slug_49, create_slug_49_no_db, create_slug_cut_at_dash, create_slug_cut_at_dash_no_db,
  create_slug_wide, create_slug_wide_no_db, create_slug_digits, create_slug_digits_no_db, create_slug_dashes, create_slug_dashes_no_db,
  create_slug_with_parent, create_slug_with_parent_no_db, create_slug_wisps, create_slug_wisps_no_db, create_slug_prefix_*
- **S17.6** The id is the first that no issue has, no tombstone either, of the ten numbers of S17.3 with that many digits, and then of the
  ten with one digit more, up to 8. Behind those `br` goes on with 12 digits, and the port refuses.
  Cases: create_taken, create_taken_no_db, create_taken_*
- **S17.7** `--parent ID` makes a child, whose id is the parent's, a dot and a number: the greatest that a child has, and 1. Tombstones
  count, and `007` is 7. If the parent has no child, the greatest number counts that begins what follows its dot in any other id: 4 in
  `a-1.4.2` without `a-1.4`, and in `a-1.4.2-x`, whose prefix is longer. The parent is found in any case of letters and with blanks around
  it. It has to be there, and may be closed, but no tombstone and no wisp. DISC-012: a part of an id. DISC-029: the number 4294967295.
  `br` keeps the greatest number of each parent in a table of its database, too, and there a child that was taken out of the file still
  counts until it imports a file (S13.3.10.1): where the table gives another number than the file, the port refuses (DISC-022).
  Cases: create_parent, create_parent_*, create_child_*, create_prefix_of_a_child, create_db_numbered_*, create_db_*_child
- **S17.8** `--deps` takes a list with commas, and may be there again. A part is `KIND:ID`, with a kind of S2.12 in any case of letters or
  `blocked-by` for `blocks`, or an id alone, which blocks. Blanks around the two don't count. A word before the colon that is no such kind
  belongs to the id. Refused: a part that is empty; an id that isn't there, is a wisp's or a tombstone's; and the parent of `--parent` once
  more. The same kind and target twice are one. DISC-007: `external:…`.
  Cases: create_deps, create_deps_no_db, create_deps_*, create_all, create_all_no_db
- **S17.9** Refused: a ring. A parent waits for its children (S4.10.1), so the new issue may not wait, by a kind that holds an issue open, for
  one that waits for its parent. A ring that was there before doesn't matter.
  DISC-032: a ring of more than 500 issues. Cases: create_ring, create_ring_no_db, create_ring_*, create_deps_and_parent, create_deps_and_parent_no_db,
  create_deps_parent_child_and_parent, create_deps_parent_child_and_parent_no_db
- **S17.10** The new issue has `created_at` and `updated_at` now, the actor as `created_by`, `closed_at` now if it is `closed`, and as
  `source_repo` the name of the folder that has `.beads`, after all links. An empty text is left out, and a blank one stays. Labels are trimmed,
  and an empty one is dropped. A reference that another issue has, also a tombstone, is refused. DISC-029: an empty reference, and a new
  tombstone.
  Cases: create_acceptance, create_acceptance_no_db, create_acceptance_*, create_prerequisites_*, create_labels, create_labels_no_db,
  create_labels_*, create_ref_blank, create_ref_blank_no_db, create_ref_taken, create_ref_taken_*, create_ref_empty, create_ref_empty_no_db,
  create_tombstone, create_tombstone_no_db, create_attribution, create_attribution_*
- **S17.11** The answer with `--json`, also with `-q`: the line of the file, with `source_repo_path`, the folder, behind `source_repo`. Without
  it `✓ Created ID: TITLE`, where a control character is written as in S14.13, and nothing with `-q`. `--silent` prints the id alone, also
  with `--json`, with `-q` and on a terminal.
  Cases: create_human, create_human_no_db, create_human_child, create_human_escapes, create_quiet, create_quiet_json, create_quiet_silent,
  create_silent, create_silent_no_db, create_silent_child, create_silent_json, create_tty_plain, create_tty_no_color, create_tty_silent, create_tty_json, create_env_toon
- **S17.12** The file gets the line in its place by id (S12.7), and with `--no-db` every line is written anew (S12.11). `last-touched` gets the
  id. No other issue changes, not even the parent's `updated_at`. Beside a wisp `--no-db` fails, and has copied the file into the history
  before that, but not where something else is wrong. An id that is a wisp's (S2.14), by its prefix or its slug, `br` keeps out of the file,
  and with `--no-db` that issue is nowhere: DISC-029.
  Cases: create_wisp_beside, create_wisp_beside_*, create_slug_wisp, create_slug_wisp_*, create_prefix_wisp, create_prefix_wisp_*,
  create_refused_file, create_refused_file_no_db, create_no_file, create_no_file_no_db
- **S17.13** The options, the locks, the setup and the rules are as for `update` (S14.14). `--description-file` is that of S14.7.
  `--agent-name`, `--harness` and `--model` change neither the file nor the answer. DISC-020: the settings `default_priority`,
  `default_type`, `min_hash_length`, `max_hash_length` and `max_collision_prob` in any layer, and a prefix in another layer than the folder's
  file. DISC-024: `--ephemeral`, `--due`, `--defer`, `--agent-context`, `--dry-run` and `--file`. They are refused under the locks, where `br`
  finds what is wrong with one. DISC-021: a terminal, or a variable, that changes the plain answer.
  Cases: create_text_*, create_opt_*, create_prefix_priority, create_prefix_priority_no_db, create_prefix_type, create_prefix_type_no_db,
  create_prefix_hash, create_prefix_hash_*, create_prefix_chance, create_prefix_chance_no_db, create_prefix_env, create_prefix_env_no_db,
  create_prefix_home, create_priority_env, create_priority_home, create_ephemeral, create_ephemeral_*, create_due, create_due_*,
  create_defer, create_defer_*, create_context, create_context_*, create_dry, create_dry_*, create_human_dry, create_tty, create_env_json,
  create_robot, create_policy, create_policy_*, create_inherited, create_below, create_db_*

## S18. `dep add` and `dep remove`, the fifth and the sixth command that write

As in S14, the answer is standard output, the status, and the files after the command. The definitions are in
`beads_rattle/specs/Dep.antt`. Both write one link of one issue, and no other issue changes. The last clause, and what the others say about
`last-touched` and standard error, are the shell's.

- **S18.1** Two words: the issue, and the one that it depends on. Letters of an id count as small ones. The issue has to be in the file, and be
  no tombstone and no wisp. The target of `add` has to be so, too, and may not be the issue itself, whatever the kind. That of
  `remove` may be a tombstone or the issue itself, and has to be in the file: a link to an issue that is gone can't be removed. A closed issue
  is like any other. `rm` is `remove`. DISC-007: `external:…`. DISC-012: a part of an id.
  Cases: link_plain, link_plain_no_db, link_upper*, link_padded*, link_one_word*, link_no_word*, link_three_words*, link_first_missing*, link_second_missing*,
  link_both_missing*, link_part_of_id*, link_empty_id*, link_self*, link_from_*, link_to_*, link_beside_wisp*, link_beside_gone*, link_external*,
  unlink_plain, unlink_plain_no_db, unlink_upper*, unlink_padded*, unlink_one_word*, unlink_no_word*, unlink_three_words*, unlink_first_missing*,
  unlink_second_missing*, unlink_both_missing*, unlink_part_of_id*, unlink_empty_id*, unlink_self*, unlink_from_*, unlink_to_*,
  unlink_beside_wisp*, unlink_beside_gone*, unlink_external*, unlink_dangling*, unlink_rm
- **S18.2** Refused of a new link: a kind that isn't one of `br`'s eleven names (S3.2), in any case of letters, with nothing trimmed; metadata that
  is neither blank nor JSON (S2.12), also where the link is there already; and with `parent-child` a link of that kind to another issue, there or
  not. Without `--type` the kind is `blocks`. DISC-010: numbers in the metadata. DISC-031: an issue with two parents.
  Cases: link_kind_*, link_meta_*, link_parent_*
- **S18.3** Refused: a ring. By a kind that holds an issue open (S4.1.1) the issue then waits for the target, and by `parent-child` the target
  for the issue. If the one that is waited for already waits for the other, over links that hold an issue open and from parents to
  their children (S4.10.1), whatever the status of the issues on the way, that is a ring. The other kinds make none. DISC-032: a ring of more
  than 501 issues. Cases: link_ring_*, link_dotted_blocks_parent*
- **S18.4** The new link has the target, the kind in small letters, `created_at` now, the actor as `created_by`, the metadata as it was given, `{}` if
  it is blank, and an empty `thread_id`. It gets its place among the others by target and kind (S12.8.1), and a link of another kind to the same
  target stays beside it. The line is that of S12.8 with `updated_at` now, also if that is before `created_at`, in the place of S12.7, or
  in a file as S12.11 has it. `last-touched` gets the issue.
  Cases: link_order*, link_beside_dangling*, link_actor_*, link_clock, link_clock_early, link_made_later*, link_others_lines*,
  link_with_comments*
- **S18.5** The answer with `--json`, also with `-q`: `status`, `issue_id`, `depends_on_id`, `type` and `action`: `ok` with `added` or `removed`. Without
  it `✓ Added dependency: ID -> TARGET (KIND)`, or `Removed`, where a control character of the kind is written as in S14.13, and nothing with `-q`.
  A link that is there with this kind isn't written again, also one of a ring: `exists` and `already_exists`, or
  `Dependency already exists: ID → TARGET`. The file stays as it is, and `last-touched` gets the issue all the same.
  Cases: link_again*, link_human_*, link_custom_*, link_one_human, link_one_quiet, link_one_json_quiet, link_one_robot, link_one_format, link_quiet_env_*
- **S18.6** `remove` takes the link of the kind that `--type` names: one of the issue's own links to the target if a kind of theirs is that text, also a
  kind of the user's, and else one of the eleven names in any case of letters. Another one is refused. Without `--type` it takes the one
  link that there is, and refuses if there are several. With none to take the answer is `not_found` twice, with the kind asked for or
  `unknown`, or without `--json` nothing on standard output and `Warning: Dependency not found: ID → TARGET` on standard error, with status 0. The file
  stays as it is, and `last-touched` gets the issue.
  Cases: unlink_two_kinds*, unlink_one_of_two*, unlink_turned*, unlink_custom_*, unlink_capital_*, unlink_kind_*, unlink_again*, unlink_order*,
  unlink_parent*, unlink_in_ring*, unlink_with_metadata*, unlink_closed*, unlink_alias*, unlink_human_*, unlink_beside_dangling*,
  unlink_actor_*, unlink_clock, unlink_clock_early, unlink_made_later*, unlink_others_lines*, unlink_with_comments*
- **S18.7** The options, the locks, the setup and the rules are as for `update` (S14.14). There is no `--robot` here but as `--json`, and `--metadata`
  is an option of `add` alone. Each of the two
  reads every issue of `br`'s database for a ring (`add`), or the one that changes (S13.3.5). DISC-021: a terminal, or a variable, that changes the
  plain answer. Cases: link_one_*, unlink_one_*, link_before, unlink_before, link_no_file, unlink_no_file, link_empty_file, unlink_empty_file, link_refused_file,
  unlink_refused_file, link_policy, unlink_policy, link_env_*, unlink_env_*, link_tty*, unlink_tty*, link_below, unlink_below, link_inherited, unlink_inherited,
  link_configured_actor, unlink_configured_actor, link_not_utf8, unlink_not_utf8, link_dash_word, unlink_dash_word, link_limit_word, unlink_limit_word, link_toon,
  unlink_toon, unlink_metadata*,
  link_db_lone_*, link_db_lived*, link_db_rich*, link_db_version_*, link_db_tomb*, link_db_triggered*, link_db_bypassed*, link_db_clean*,
  link_db_closed*, link_db_dirty*, link_db_flush_needed*, link_db_kept*, link_db_newer*, link_db_nobody*, link_db_numbered*, link_db_path*,
  link_db_policed*, link_db_prefixed_*, link_db_said_date*, link_db_settled*, link_db_twins*, link_db_wide*, unlink_db_lone_*,
  unlink_db_lived*, unlink_db_rich*, unlink_db_version_*, unlink_db_tomb*, unlink_db_triggered*, unlink_db_bypassed*, unlink_db_clean*,
  unlink_db_closed*, unlink_db_dirty*, unlink_db_flush_needed*, unlink_db_kept*, unlink_db_newer*, unlink_db_nobody*, unlink_db_numbered*,
  unlink_db_path*, unlink_db_policed*, unlink_db_prefixed_*, unlink_db_said_date*, unlink_db_settled*, unlink_db_twins*, unlink_db_wide*

## S19. `reopen`, the seventh command that writes

The definitions are in `beads_rattle/specs/Reopen.antt`.

- **S19.1** The ids are those of S14.1, and the file is read as in S12.1. Each has to be in the file, and be no wisp. Without an id it is the one of
  `last-touched`, without `--json` and `--robot` and with the actor who is named there. DISC-012: a part of an id.
  Cases: reopen_one, reopen_one_no_db, reopen_upper*, reopen_missing*, reopen_empty_id*, reopen_no_id*, reopen_wisp*, reopen_last_touched
- **S19.2** Reopened is what is closed (S4.1), and no tombstone. The others are skipped, and that is no fault. Refused, for all of them: a closed one
  that is named twice or was made after now, and a comment that `br` doesn't take (S14.10) if there is a closed one. One that is skipped may be named
  twice, and is then skipped twice. Beside a wisp `--no-db` fails, but not where nothing is reopened.
  Cases: reopen_two*, reopen_twice*, reopen_open, reopen_open_*, reopen_in_progress*, reopen_other*, reopen_gone*, reopen_made_later*, reopen_later*,
  reopen_closed_later*, reopen_beside_wisp*, reopen_capital_status*, reopen_done_status*, reopen_actor_*
- **S19.3** The status becomes `open`, and `updated_at` now. `closed_at`, `close_reason`, `closed_by_session`, `bypassed_policy` with what belongs to it, `defer_until`,
  `deleted_at`, `deleted_by` and `delete_reason` go, the last two also where there is no `deleted_at`, other than in S14.11. The line is that of S12.8 in the
  place of S12.7, or in a file as S12.11 has it. `--reason`, also an empty one, adds the comment `Reopened: REASON` by the actor, as in S14.10, and the
  comments of several issues have numbers in the order of the ids. `last-touched` gets the last id that is reopened, and stays as it is without one.
  Cases: reopen_reason*, reopen_deferred*, reopen_deleted_*, reopen_bypassed*, reopen_closed_by*, reopen_blocked*, reopen_blocker*, reopen_assignee*,
  reopen_template*, reopen_pinned*, reopen_epic*, reopen_many_numbers*, reopen_clock, reopen_clock_early
- **S19.4** The answer with `--json` or `--robot`: an object with `reopened`, a list with `id`, `title` and `status` of each, and `skipped`, a list with `id` and
  `reason` of each, which isn't there if it is empty. The reason is `already STATUS`, or `cannot reopen tombstone issue`. Without it a line `✓ Reopened ID: TITLE` for each,
  with ` (REASON)` behind it if there is one, and then `⊘ Skipped ID: REASON`. A control character of a title or a reason is written as in S14.13. `-q` changes nothing, but that no
  variable makes it JSON or TOON then.
  Cases: reopen_one_human, reopen_title_control*, reopen_status_*, reopen_one_quiet, reopen_one_json_quiet, reopen_one_robot, reopen_one_format, reopen_one_reason_human, reopen_quiet_env_*
- **S19.5** The options, the locks, the setup and the rules are as for `update` (S14.14), and there is `--robot`. `--agent-name`, `--harness` and `--model` change
  neither the file nor the answer. DISC-021: a terminal, or a variable, that changes the plain answer.
  Cases: reopen_one_*, reopen_no_file, reopen_empty_file, reopen_refused_file, reopen_policy, reopen_env_*, reopen_tty*, reopen_below, reopen_inherited, reopen_configured_actor,
  reopen_not_utf8, reopen_dash_word, reopen_limit_word, reopen_toon,
  reopen_db_lived*, reopen_db_rich*, reopen_db_version_*, reopen_db_tomb*, reopen_db_triggered*, reopen_db_bypassed*, reopen_db_clean*,
  reopen_db_closed*, reopen_db_dirty*, reopen_db_flush_needed*, reopen_db_kept*, reopen_db_newer*, reopen_db_nobody*, reopen_db_numbered*,
  reopen_db_path*, reopen_db_policed*, reopen_db_prefixed_*, reopen_db_said_date*, reopen_db_settled*, reopen_db_twins*, reopen_db_wide*
