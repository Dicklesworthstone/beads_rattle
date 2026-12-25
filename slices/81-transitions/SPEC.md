## S100. `workflow.transitions`, `class_transitions` and `entry_routes` of `.beads/policy.yaml`

`br` checks a change of status where it writes one, for `update` (also `--claim`), `close`, `reopen`, `defer`, `undefer` and `epic
close-eligible`, and the first status where it makes an issue, for `create` and `q` (`close_policy.rs` `validate_transition`, called
by `update.rs` before the write and by storage's preflight of every status change, GitHub #399). The core's
`transitions::transition_refusal` (spec `Transitions.antt`) decides, and gives `br`'s reason; the shell says it as a
`VALIDATION_FAILED` of the field `status`, exit 4 (7 through the oracle), and writes nothing. Before this slice the port refused
`update` and `close` under any `transitions`, and let the other commands through unchecked.

- **S100.1** Under `workflow.strict: true` with a key in `transitions`, a change FROM -> TO is allowed where FROM and TO are the same
  but for case in ASCII, or where TO is, but for case in ASCII, among the next statuses of FROM: the list of the first key that is
  FROM but for case in Unicode, then the list of the key `any`, each once (but for case in ASCII), in that order. Otherwise `br`
  refuses: `transition 'FROM' -> 'TO' is not permitted by the project workflow policy (.beads/policy.yaml workflow.transitions).
  Valid next statuses from 'FROM': LIST.`, LIST joined with `, `, or `(none)`. FROM and TO are the statuses as `br` parses them
  (lowercase, `inprogress` as `in_progress`). Several issues are checked in order before anything is written, and the first that is
  refused is said. `--bypass-policy` with a reason skips the check on `close`. A change of other fields is not checked. Only the
  issues whose status the command changes are checked: `reopen` passes over an issue that isn't closed, `undefer` changes the
  status of a deferred issue only, and `defer` and `close` pass over a closed issue or a tombstone, each before the check, so
  that a refused move of an issue passed over is never said.
  Cases: trans_upd_*, trans_close_*, trans_reopen_*, trans_defer_*, trans_undefer_*, trans_epic_*, trans_skip_*
- **S100.2** A new issue (`create`, `q`) has no FROM: its status (`open` unless `--status`) has to be, but for case in ASCII, in the
  list of the key `initial`, where there is one. Otherwise: `initial status 'TO' is not permitted by the project workflow policy
  (.beads/policy.yaml workflow.transitions, key 'initial'). Allowed initial statuses: LIST.`, with the list as written (an empty one
  says nothing before the period, a status written twice is said twice). The rules of a type don't apply here.
  Cases: trans_create_*, trans_q_*
- **S100.3** Without `strict: true`, or with an empty `transitions`, nothing of S100.1 and S100.2 is checked. `strict: true` with
  `statuses` checks the target status first, at all the same places (`defer` to `deferred`, `close` to `closed`, `q` to `open`):
  `status 'S' is not permitted by the project workflow policy (.beads/policy.yaml workflow.strict). Allowed statuses: LIST.`; the
  bypass skips it on `close`. `update --status closed` is refused before the graph, for `br close`. S is the status as `br`
  parses it (lowercase, `inprogress` as `in_progress`, blanks kept).
  Cases: trans_loose_*, trans_stat_*, trans_both_*, trans_emptymap_*
- **S100.4** The graph's keys are taken in byte order, as `br`'s map holds them, so of two keys alike but for case (`Open`, `open`)
  the first in byte order counts; a key written twice keeps its later list. Targets are compared in ASCII only, so `RËVIEW` is not
  `rëview` as a target, though it is as a key.
  Cases: trans_case_*, trans_empty_*, trans_twinkeys_*, trans_uni_*, trans_dupkey_*
- **S100.5** `class_transitions` (rules of `issue_type`, `from`, `to`) add edges for an issue whose type, after the change (`--type`),
  is the rule's, compared with FROM, TO and the type in Unicode lowercase, where the graph refuses; the targets of the type's rules
  from FROM are added to the reason's list, each once. At load, for every command, a rule is refused where `transitions` is empty,
  where a name is empty, has outer white space, a control character or one of `*?[]`, where `from` is `initial` or `any`, where a
  status is not among `statuses` under `strict`, or where it repeats another but for case:
  `VALIDATION_FAILED` of the field `workflow.class_transitions`, in `br`'s words. Without `strict` they don't apply.
  Cases: trans_class_*
- **S100.6** `entry_routes` (`label`, `to`) let a create begin at `to` where `initial` refuses it, if the new issue has the label (but
  for case) and a parent or a dependency that is an issue of the tracker. At load a route is refused without `strict`, without a
  non-empty `initial`, with an empty or padded name, with an undeclared target under `statuses`, or repeated but for case.
  Cases: trans_route_*
- **S100.7** `workflow.gates` and `workflow.required_fields` guard a real move only: to another status than the issue's, by
  `update`, `--claim`, `close` (with `--bypass-policy` too, which names them in its warning), `reopen`, `defer`, `undefer` and
  `epic close-eligible`, after the graph; never a create, nor an update that leaves the status. A gate guards the move of its
  `from -> to` under `strict` alone (`gates_enforced`), a rule of `required_fields` that of its `from -> to` or of its bare target,
  with or without `strict`, but for case in ASCII. `br` refuses
  `required_fields` as it loads the policy, and every write fails, for an unknown field, an empty list or key, more than one `->`,
  an empty side of it, or under `strict` with `statuses` a status that isn't declared. The port refuses a move that one guards
  (DISC-025), since it doesn't evaluate them, and every write under `required_fields` that `br` refuses.
  Cases: trans_req_*, trans_gate_*
