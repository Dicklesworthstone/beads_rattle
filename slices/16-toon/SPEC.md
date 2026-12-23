
## S36. TOON output (`--format toon`, `--stats`, `BR_OUTPUT_FORMAT`, `TOON_DEFAULT_FORMAT`)

Every ported command can format its JSON answer as TOON (via `tru 0.2.5`, `indent=2`, delimiter `,`, `key_folding=Safe`, `flatten_depth=∞`),
after sanitizing all strings and keys (`\n` and `\t` kept, `\r` to `\r`, other C0/DEL/C1 control characters to `\u{hex}`).

- **S36.1** `ready`, `blocked`, `show`, and `search` take `--format toon` and `--stats`. Numbers are normalized through IEEE 754 `f64`
  to canonical decimal without exponents (`-0` as `0`, integers above `2^53` rounded to shortest round-trip `f64` decimal). Arrays of
  uniform primitive-only objects render as tables `[N]{k1,...}:`; empty arrays as `[0]:`; primitive arrays inline; arrays of primitive
  arrays and mixed arrays as `- ` list items. With `--stats` (or `TOON_STATS`), stderr receives `[stats] JSON: X chars, TOON: Y chars (Z% savings)`
  measuring UTF-8 byte lengths of pretty-printed sanitized `f64`-rounded JSON and TOON without its trailing newline.
  Cases: tooned_ready, tooned_ready_*, tooned_blocked, tooned_blocked_*, tooned_show, tooned_show_*, tooned_search, tooned_search_*
- **S36.2** `list --format toon` without `--stats` (and without `TOON_STATS`) uses `br`'s streamed list-page writer: always list-item form
  (`issues[N]:`, never tabular), omits `prerequisites` and `agent_context`, keeps exact integer digits (such as `limit`), and quotes
  strings starting with `0` followed by another digit (`"007abc"`). With `--stats` (or `TOON_STATS`) it falls back to `tru`.
  Cases: tooned_list_*
- **S36.3** String quoting and escaping: a string is unquoted iff it is non-empty, has no leading or trailing Unicode `White_Space`, is not
  `true`/`false`/`null`, is not numeric-like (with the leading-zero shortcut only in streamed `list`), does not start with `-`, and contains
  none of `:`, `"`, `\`, `[`, `]`, `{`, `}`, `\n`, `\r`, `\t`, `,`. Quoted strings escape `\`, `"`, `\n`, `\r`, `\t`; because sanitization
  already turned raw `\r` into `\r` and other controls into `\u{hex}`, their backslashes are doubled (`\\r`, `\\u{1b}`).
  Cases: tooned_edges_*
- **S36.4** Object keys are sanitized, then left unquoted iff they match `[A-Za-z_][A-Za-z0-9_.]*`. Under safe key folding, single-key
  object chains of identifier segments (`[A-Za-z_][A-Za-z0-9_]*`, no `.`, e.g. `rollup.descendants.open`) fold with `.` when no sibling
  or root literal key collides; non-identifier segments (`in-review`, `a.b`, `1st`) and multi-key objects do not fold.
  Cases: tooned_fold_*
- **S36.5** `comments`, `comments list`, `dep cycles`, and `label list-all` do not take `--format` (exit 2), and print TOON when
  `BR_OUTPUT_FORMAT` or `TOON_DEFAULT_FORMAT` selects `toon` (and JSON for `json`), preserving `dep cycles`'s exit status 5.
  Cases: tooned_comments_*, tooned_cycles_*, tooned_label_*
- **S36.6** Writes (`comments add`, `update`, `close`, `create`, `dep add`, `dep remove`, `reopen`) print TOON when `BR_OUTPUT_FORMAT` or
  `TOON_DEFAULT_FORMAT` selects `toon` (and JSON for `json`), suppress `last-touched` id fallback for `update`/`close`/`reopen`, suppress
  `dep remove`'s not-found stderr warning, respect `create --silent`, and suppress output under `-q` (except `reopen`, which prints text
  under `-q`). `sync --status` and `sync --flush-only` print JSON for env `json` and plain text for env `toon` (even on a terminal).
  Cases: tooned_add_*, tooned_update_*, tooned_close_*, tooned_create_*, tooned_link_*, tooned_unlink_*, tooned_reopen_*, tooned_sync_*
- **S36.7** Precedence: `BR_OUTPUT_FORMAT` (Unicode-trimmed, ASCII-lowercased) overrides `TOON_DEFAULT_FORMAT` unless unrecognized; `--json`
  and `--robot` win over everything; `-q` suppresses env `json`/`toon` (and makes reads silent), while an explicit `--format toon` or
  `--format json` overrides `-q`; env `json` (without `-q`) overrides `--format toon`; TOON and JSON suppress terminal colors under `@tty`.
  Cases: tooned_prec_*
