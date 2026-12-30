
## S47. Edge-misc: partial IDs, external deps, partial close, create edges, two parents, wisps, Unicode fold, extended YAML, and remaining CLI flags

- **S47.1** Partial, padded, and wide-case ID resolution (`Relations.resolve_id`, replacing DISC-012). Input IDs across `show`, `comments`, `comments add`, `update` (including `--parent`), `close`, `reopen`, `dep add`, `dep remove`, `dep list`, `dep tree`, `graph`, `gate list`, `lint`, `label list`/`add`/`remove`, `defer`, `undefer`, `delete`, `create --parent`/`--deps`/`--file`, and `q --parent` are trimmed of Unicode whitespace and folded via `EdgeText.uni_lower`. Resolution tries exact match, then `<prefix>-<norm>` when a prefix is given and `<norm>` has no `-`, then unique partial match on the suffix base (and exact child path after `.` if present). Ambiguous or missing matches are refused.
  Cases: edgems_part_*

- **S47.2** External dependencies (`external:...`, replacing DISC-007). Exact lowercase `external:` dependency targets are accepted in JSONL, `dep add` (refusing `parent-child`), `dep remove` (including `parent-child`), `dep list`, `dep tree`, `dep import`, `create --deps`, `create --file`, and DB reads; mixed-case `External:` remains refused. In `ready`/`blocked` (`Graph.blockers`), blocking `external:` links mark the issue held (and propagate `:parent-blocked` to children), whereas `close`, `stats`, `coordination status` and SQLite `blocked_issues_cache` (`Graph.local_blockers`) exclude `external:` blockers. All this is for a target that no project provides; S114 says when one does. In `show`, `dep list`, and `dep tree`, such external peers render with title `⏳ <project>:<capability>` (or `⏳ <id>` when fewer than 3 colon parts), status `"blocked"`, and priority `2`; in `list`, `dependency_count` includes `external:` links.
  Cases: edgems_ext_*

- **S47.3** Partial `close` across 2+ IDs (`EdgeMisc.issues_close_partial`, replacing DISC-028). When closing two or more IDs, issues already terminal or having open `parent-child` / unrequested dot-notation children are skipped in Phase 1; remaining candidates run fixed-point batch closability (`batch_closable`) using either SQLite `blocked_issues_cache` (`waits`) or live local blockers, skipping any candidate still blocked by an unclosed blocker in Phase 2. When at least one issue is skipped, exit status is 3: `--json` prints `{"closed":[...],"skipped":[...]}` followed by a pretty `CLOSE_INCOMPLETE` error envelope on stdout; human mode prints closed lines to stdout and `Warning:`/`Error:`/`Hint:` lines to stderr. Without `--no-db`, partial close leaves `issues.jsonl` and `.br_history` untouched while updating `last-touched` to the last closed ID; with `--no-db`, closed issues are written to `issues.jsonl` and `.br_history`.
  Cases: edgems_close_partial_*

- **S47.4** `create` edge cases (replacing DISC-029 except `labelled_q_prefix_wisp`). `--status tombstone` creates a tombstone with `deleted_at` and `deleted_by` (and no `closed_at`); empty `--external-ref ""` preserves the `external_ref` key verbatim while whitespace-containing `--external-ref` (e.g. `"  "`) is refused; child ID generation behind `.4294967295` wraps via saturating increment and lowest free slot search; wisp IDs (via `--slug`, prefix, or first-line wisp) are created without rewriting `issues.jsonl` or `.br_history` when `!no_db` (while taking the JSONL write lock and updating `last-touched`) and re-export without the wisp when `--no-db`.
  Cases: edgems_create_*

- **S47.5** `dep add -t parent-child` with two or more existing parents (replacing DISC-031). `Dep.has_other_parent` inspects only the first `parent-child` link on the issue, matching `br`'s `SELECT ... LIMIT 1` parent check.
  Cases: edgems_two_parents_*

- **S47.6** Wisp skipping after JSON shape validation (replacing DISC-009). In `Issues.has_good_rows`, wisp issues still enforce JSON/serde field shapes (`are_dep_shapes`, `are_comment_shapes`, rejecting invalid RFC 3339 dates or missing required fields as `serde_json` does) while skipping semantic dependency and comment validation (`are_dependencies`, `are_comments`) before `kept` filters them out.
  Cases: edgems_wisp_*

- **S47.7** Unicode case folding in `create --file` (replacing DISC-058). Intra-file `### Parent` and `### Dependencies` lookups fold stand-in IDs and titles with `EdgeText.uni_lower`; `--status tombstone` and `external:` dependencies in markdown imports are also supported.
  Cases: edgems_file_*

- **S47.8** Extended YAML configuration and `config delete` with DB (`EdgeMisc.*_ext`, replacing DISC-104 on config). The extended YAML parser supports `&anchor`/`*alias` scalar and sequence resolution, preserves sequences across `config set`/`config delete`, and formats multiline string values with YAML literal block scalars (`|-`, `|`, `|+`). `config delete` without `--no-db` inside a workspace computes `deleted_from_db`, acquires the JSONL lock on fresh bootstrap, and refuses only when an existing on-disk SQLite DB holds the deleted key.
  Cases: edgems_cfg_*

- **S47.9** Remaining CLI flags and aliases (replacing non-filter, non-`--db` DISC-024 cases; filter flags are slice 29's and `--db PATH` is slice 30's). `completions bash` / `completion bash` (now handled by slice 13's `completions`) emits `br`'s dynamic bash completion script; `BR_OUTPUT_FORMAT=json list --fields ...` routes to `sifting` JSON output; `edgems_list_db_missing` is answered by slice 30's `--db PATH`.
  Cases: edgems_completions_bash, edgems_completion_alias_bash, edgems_list_db_missing, edgems_env_json_list_fields
