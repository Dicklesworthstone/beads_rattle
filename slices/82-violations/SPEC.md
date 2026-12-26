## S101. `workflow.required_fields` and `workflow.gates` of `.beads/policy.yaml`

`br`'s store checks every real move of a status before it writes it, for `update` (also `--claim`), `close`, `reopen`, `defer`,
`undefer` and `epic close-eligible`: after the graph of S100, the fields that `workflow.required_fields` requires of the move, on
the issue as the change leaves it, and under `strict` the gates that guard it (`sqlite.rs` 7471-7640, `close_policy.rs`
`required_fields_for`, `evaluate_transition_required_fields`, `evaluate_gates`). The core's `setup_more::required_unmet` (spec
`SetupMore.antt`) decides the fields, and the core's `gate::required_gates_for` the gates; the shell says what fails as one
`POLICY_VIOLATION`, exit 4 (7 through the oracle), and writes nothing. Before this slice the port refused every move that either
guards (DISC-025).

- **S101.1** A rule `from -> to` guards a move FROM -> TO where both of its sides, trimmed, are FROM and TO but for case in ASCII; a
  bare rule guards every move to its target, but for case in ASCII. The fields of all the rules that guard the move are required,
  each once, in the order of the rules (keys in byte order, a key written twice once, with its later list) and of their lists. FROM
  and TO are the statuses as `br` parses them.
  Cases: viol_pre_key_case, viol_acp_from_open, viol_comment_undefer_free, viol_gate_other_move
- **S101.2** `acceptance_criteria`: the criteria, as the change leaves them, trimmed, are not empty (else `transition 'FROM -> TO'
  requires non-empty acceptance criteria for ID`, reason `missing`), and have no unchecked box: a line that, after its white space,
  is `-`, `*` or `+`, white space, `[`, one white character, `]`, outside code blocks of three backticks or tildes, where a block
  that is open ends only at a line of its own mark (else `... requires all acceptance criteria to be satisfied for ID; N unchecked
  item(s) remain`, reason `unchecked`, with the items' texts, trimmed). `acceptance_criteria_present` only the first. `update`
  leaves the criteria it is given (`--acceptance-criteria`), or the checklist as `--check-acceptance` and the others change it
  (S14.15); a move to `closed` by `update` is refused before, for `br close` (S100.3).
  Cases: viol_ac_*, viol_acp_*
- **S101.3** `prerequisites_complete`: the prerequisites, as the change leaves them, are a checklist (S4.7) with items, all checked.
  Else `... requires a non-empty completed prerequisite checklist for ID; N item(s), M unchecked`, reason `no_checklist_items` where
  there are none, and `unchecked` otherwise, with the total and the open items' texts.
  Cases: viol_pre_*
- **S101.4** `transition_comment`: the move's comment is there and not only white space. Else `... requires a new non-empty
  transition comment for ID`. The comment is `--transition-comment` of `update`, `close`, `defer`, `undefer` and `epic
  close-eligible`, and `Reopened: REASON` for `reopen --reason REASON`. A move to the status that the issue has is no move: nothing
  of S101 is checked for it, and a comment that `update` gives it is refused in its turn, after the issues before it (`issue ID:
  transition comments and workflow-policy bypasses cannot be attached to a same-status update`).
  Cases: viol_comment_*
- **S101.5** Under `strict`, with a gate whose key `from -> to` is the move but for case in ASCII: each gate that its `require_all`
  names, then each of `require_if` whose condition the issue meets as the change leaves it (a label of the issue but for case in
  ASCII, and its priority among those listed, where given), each once. A named gate needs a reported pass: `transition 'FROM' ->
  'TO' requires gate 'NAME' to pass for ID, but no provider has reported a pass. Record a result with ...`; `min_reviewers: N`
  above 0 needs N reviewers. Without `strict` no gate is checked. Gates come after the fields in the list. Where the database holds
  results of gates for the issue, the port refuses the move (DISC-025): it doesn't weigh them against the issue's revision.
  Cases: viol_gate_*, viol_both_*
- **S101.6** One requirement that fails is said alone: `Policy violation for ID: MESSAGE`. Several are `N workflow requirement(s)
  failed:` with a line `- MESSAGE` each. The JSON error has each one's gate, message and detail. Several issues are checked in order,
  each after its graph (S100.1), and the first that fails is said; an issue that the command passes over is not checked (S100.1).
  `close` passes over, unless `--force`, a blocked issue and a parent with an open child (S16.2) before any rule of the policy:
  the gates of `close_policy`, the graph and these (`close.rs` 913-1028); `edge_misc::close_targets` names those it closes.
  The same without a database. The check comes before the capacity of the session (`sqlite.rs` 7716): where both fail, the
  violation is said.
  Cases: viol_two_*, viol_*_text, viol_*_nodb, viol_order_capacity, viol_skip_*
- **S101.7** `close --bypass-policy` skips the check, and closes. `close.rs` weighs the same fields and gates of each issue that it
  closes (S16.2), with the close's transition comment, and the close's record (S12.8) names their gates after those of
  `close_policy` that it bypassed: `transition_acceptance_criteria_missing`, `gate_ci_green`, … An issue that misses none of them,
  nor a gate of `close_policy`, is closed without a record of a bypass (`close.rs` 171-200, 1119-1130). Before 12-25 the port
  refused such a close. Cases: viol_bypass_*
- **S101.8** White space is `char::is_whitespace`, beyond ASCII too (U+00A0, U+2009, U+3000, …), wherever the boxes of S101.2 and
  those of close_policy's `require_acceptance_criteria_satisfied` (S41.10) are read: before a line, between the bullet and `[`,
  inside the box, after the `#` of a heading, and before a fence. The whole text is trimmed first, so this shows only from its
  second line on (`close_policy.rs` 2749-2905). Before 12-25 the gate of S41.10 took ASCII alone, and closed what br refuses.
  Cases: viol_ws_*
- **S101.9** A rule's list that `br`'s serde can't read fails the load as `failed to parse PATH: workflow.required_fields.KEY[N]:
  WORDS at line L column C` (`CONFIG_ERROR`, exit 7), or `...KEY: WORDS` where the value itself is no list. It stops at the first
  node that fails in the order of the text, also before a fault of `strict`, `gates` or a key at the top on a later line, and after
  one on an earlier line. An item that is no field is `unknown variant `TEXT`, expected one of `acceptance_criteria`,
  `acceptance_criteria_present`, `prerequisites_complete`, `transition_comment``, with a plain item's text as written (`1.5`, `~`,
  `true`) and a quoted one's words; an item that is a list or a map is `invalid type: sequence` (`map`) `, expected a YAML tag
  starting with '!'`. A value that is no list is `invalid type: string "TEXT"` (`boolean `true``, `integer `5``, `unit value` for
  `~`, `map`) `, expected a sequence`. L and C are those of the node's first character, C counted in characters. The port says
  them for a block map under `workflow`, each value a list on one line, a block list, or a node on its line or the next; for a
  map or list in flow form above the rule, and an empty value (which `br` takes as an empty list), it still refuses.
  Cases: viol_field_*, trans_req_bad_field
