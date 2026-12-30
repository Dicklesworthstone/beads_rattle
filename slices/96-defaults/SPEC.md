## S116. What the settings give where the line says nothing (slice 96-defaults)

Colours off a terminal too, and the length of the id, the priority and the type of a new issue. All layers of settings (S41, S73.2) count alike, `BD_*` too.

- **S116.1** `display.color` is a truth: `1`, `true`, `yes`, `y`, `on` or `0`, `false`, `no`, `n`, `off`, in any case and with white space around it. Another value, an
  empty one and null count as none, and a list with one entry as that entry. The option `--no-color`, a `NO_COLOR` that isn't empty and `TERM=dumb` in small letters
  come before it. Where it says nothing, a terminal has colours and a pipe hasn't.
  With `true` the lines of `list` (`--long` and `--pretty` too), `ready`, `search`, `query run`, `show` and `epic status` carry the colours of S52 off a terminal
  too, where long titles stay whole. CSV, JSON and `-q` stay as they are. On a terminal nothing changes: panels and tables are drawn as ever.
  With `false` these draw plain lines on a terminal, and so do `blocked`, `stats` and `dep list`; `epic status` keeps its panel. `count`, `stale`, `dep tree` and
  `label list` don't ask the settings.
  Cases: defaulted_color_*

- **S116.2** A new id has as many digits as S41.2 says. `min_hash_length` and `max_hash_length` are whole numbers from 0 with white space or a `+` allowed ahead of them;
  another value, one with a point, below 0 or beyond 64 bits too, leaves 3 and 8. `max_collision_prob` is a number as a program reads it, `1e-7` and `inf` too.
  No chance is below `nan`, 0 or a number under it, so these give the longest id. If the least length is above the greatest, the greatest counts. From the least length
  0 the rule may come to no digit at all, and then the id is refused (S116.4). Beyond 25 digits the id has zeros in front.
  If the ten ids that S17 tries at each length are taken, the next has 12 digits, also if the greatest length is less. A child's id counts up (S17), whatever the
  settings say. `create`, `q` and `create --file` keep the same rule, with and without a database, and with `--dry-run`.
  Cases: defaulted_length_*

- **S116.3** `default_priority` is read like the option `--priority`: `0` to `4` or `P0` to `P4`, also with white space around it, a zero or a `+` ahead. Another value, an
  empty one too, ends `create`, `q` and `create --file` with 4, and also a `create` that names a priority itself. For `create --file` this comes after the page is read, so
  a page without an issue says so first.
  `default_type` is taken as it is, white space included: one of the known types in any case, else a type of one's own in small letters, an empty one too. More than
  50 characters, whatever their bytes, are a fault of the issue (S116.4), and don't matter where the line or the page names the type.
  Cases: defaulted_priority*, defaulted_type*, defaulted_both*

- **S116.4** A new issue is looked through as a whole before anything is stored, with `--dry-run` too: its id (105 bytes at most; `PREFIX-HASH` with 1 to 40 characters
  of hash), title, texts, type, assignee, reference, labels and estimate, in this order. One fault ends with 4 and `Validation failed: FIELD: WHY`, more of them with all in one
  message, `Validation errors: [..]`. `create --file` skips such an issue, says why on stderr, `✗ Failed to create TITLE: WHY`, and goes on; if none is left it ends with
  3 and `Nothing to do: failed to create any issues from FILE`. A wrong priority of an issue on the page is told alone, before its other faults.
  `q` warns of labels that it can't take before it says what is wrong with the issue, but after a parent that isn't there and a wrong `default_priority`.
  Cases: defaulted_wrong_*, defaulted_page_*, defaulted_q_labels_*
