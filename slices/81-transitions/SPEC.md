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
  the first in byte order counts; a key written twice keeps its later list, quoted or not (`open`, `"open"`), and with other keys
  between them. A key that isn't text (`1`, `true`, `~`, `1.5`, `0x1`) is the status written so. A field of `br`'s own written twice,
  `strict` or `workflow`, fails the load at the second, after the faults before it: "duplicate field `F`", after the path of its
  mapping (`workflow: `) and with the place where that mapping begins, which serde_norway leaves out at the start of the text. A key
  of the policy that `br` doesn't know is skipped, twice or not, for `br` reads the file as its struct before it reads it as a
  `Value`, and only the struct fails the load. That `Value` refuses any key twice, so beside one `br` warns of no unknown key. The
  duplicate is found at the second key, after the values before it, so a fault in them comes first (`strict: maybe` and `strict`
  again: "invalid type"); the port names the duplicate only where it reads all the text before it, and refuses otherwise. Targets are compared in ASCII only, so `RËVIEW` is not `rëview` as a target, though it is
  as a key. The port reads the two, a key twice and a key that isn't text, in block form alone, and refuses them in a flow map
  (12-26; before, it refused both).
  Cases: trans_case_*, trans_empty_*, trans_twinkeys_*, trans_uni_*, trans_dupkey_*, trans_textkey_*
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
- **S100.8** `close_policy.attribution` is `br`'s `Attribution`: `tier`, `off` (the default) or `capture` as written, and `fields`,
  a list of text. Another tier (`none`, `Capture`, `require`) fails the load ("close_policy.attribution.tier: unknown variant ...")
  and so every command that reads the policy. Under `capture` a close records who closed it (events.rt). Where the tier, or
  `fields`, is one word on its key's line, plain or quoted, or `~` or `null`, in block maps, the port says what `br` says, at the
  value's line and column (a quote's): "unknown variant `WORD`, expected `off` or `capture`", also for `~` and `null`, whose text the
  enum takes; for `fields` "invalid type: unit value, expected a sequence" (`~`, `null`) or "invalid type: string \"WORD\", expected
  a sequence". Likewise `workflow.strict` as a plain word that isn't a boolean, or any word in quotes, also `"true"`: "invalid type:
  string \"WORD\", expected a boolean". `strict: ~` loads. Where a key on the way is written twice, serde reads the first, and the
  fault in the text before the second key comes first; where that text reads, serde says "duplicate field" at the second key
  (S100.4), also inside `attribution`: "close_policy.attribution: duplicate field `tier`" at the place where its mapping begins
  (`trans_attr_tier_good_then_bad`). Another key inside `attribution` serde skips, also written twice (`trans_attr_unknown_twice`).
  The port refuses the policy for the other forms of these faults, such as several words, since it doesn't find their words (12-26).
  Cases: trans_attr_*, trans_strict_*
