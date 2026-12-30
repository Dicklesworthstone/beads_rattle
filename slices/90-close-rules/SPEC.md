## S110. Moves under recorded results, a policy that is passed over, and epics under the close policy (slice 90-close-rules)

S101.5 says which gates guard a move under `strict`. This says how they are weighed against the results that `br gate report` recorded, what
`close --bypass-policy` says and writes, and which rules `epic close-eligible` keeps to.

- **S110.1** A result counts for the move that it was recorded for (from, to and the revision of the issue's status, S95.2). Of each gate and
  provider the last one counts, and names of gates and providers are the same but for case in ASCII. A named gate is passed if one provider's
  last result is a pass, whatever the others say. Else the words are `failing provider(s): A, b`, the providers as they were written, in the
  order of their names in lower case, or `no provider has reported a pass` where none has a result that counts. A pass for an older revision
  is none.
  Cases: closerule_gate_passed*, closerule_gate_failed*, closerule_gate_stale*, closerule_gate_none*, closerule_gate_one_of_two*,
  closerule_gate_other_named, closerule_gate_other_case

- **S110.2** `min_reviewers: N` needs N reviewers with a pass: providers named `reviewer`, `reviewer:…` or `reviewer-…` (S95.2), each counted once
  whatever the case of its name. Else: `transition 'FROM' ->
  'TO' requires at least N reviewer(s) to pass for ID, but only M distinct reviewer(s) have. Record a review with …`.
  Cases: closerule_gate_one_reviewer*, closerule_gate_two_reviewers*

- **S110.3** So for `close`, `reopen`, `defer`, `update --status` and `epic close-eligible`. The first issue that fails ends the command with 4, and
  nothing is written. `--force` changes nothing. With `--no-db` there are no results, and each gate lacks its pass. `strict: false` holds nothing
  up. `update --status closed` is refused before any gate is weighed (S100.3). A move that no gate guards, and a change of other fields, go
  through. An issue that `close` passes over isn't weighed: the others are closed, and the command ends with 3.
  Cases: closerule_gate_second_fails*, closerule_gate_two_ids*, closerule_gate_reopen_*, closerule_gate_defer_*, closerule_gate_update_*,
  closerule_gate_passed_no_db, closerule_gate_failed_loose, closerule_gate_failed_force, closerule_gate_closed_beside*, closerule_gate_epics*

- **S110.4** `gate report` for a gate and provider that have a result already for the move replaces that row, and the row's number is a new
  one, one above the greatest. `gate list` shows the rows by their numbers.
  Cases: closerule_gate_report_*, closerule_gate_list_*

- **S110.5** `close --bypass-policy --bypass-reason TEXT`, where the policy has `allow_bypass: true`, closes an issue though a rule of
  `close_policy` or a gate is against it. The line keeps `bypassed_policy`, `bypass_reason` and, by their names, the rules in
  `policy_gates_fired` (S12.8, S101.7). An issue that breaks no rule is closed without them. For each issue that broke one, before the
  answer, stderr has `Warning: Closing ID despite policy violation(s) (--bypass-policy): WORDS`, in the order of the ids. More than one rule is
  `N gates fired:` with `\n- ` before each, where `\n` are those two characters. A rich terminal has the line on standard output with `⚠`
  before it, in yellow. `--json` and `--quiet` have no warning. With `allow_bypass: false` the command ends with 4: `Validation failed:
  bypass-policy: .beads/policy.yaml has allow_bypass: false; --bypass-policy is disabled`.
  Cases: closerule_gate_bypass_*, closerule_over_one*, closerule_over_two*, closerule_over_not_*, closerule_over_nobody

- **S110.6** Where only some of the issues can be closed (status 3, S47), those that are closed keep the record of S110.5 just so.
  Cases: closerule_over_some*, closerule_over_none, closerule_gate_bypass_closed_beside*

- **S110.7** `epic close-eligible` weighs each epic by `close_policy` and then by S101, in the order of `epic status` (S25.6), by its own reason
  `All children completed`, which has 22 characters. The first violation ends the command with 4, and no epic is closed.
  `forbid_self_close_after_in_progress` holds nobody up here, and `allow_bypass` changes nothing: the command has no `--bypass-policy`.
  Cases: closerule_epic_length*, closerule_epic_criteria*, closerule_epic_self*, closerule_epic_typed*, closerule_epic_deferred*, closerule_epic_two*,
  closerule_epic_bypass_allowed, closerule_epic_none_eligible, closerule_epic_before_fields, closerule_epic_then_fields

- **S110.8** Its `--dry-run` ends with 0 and tells what `close_policy` has against each: with `--json`, `policy_summary` and `policy_violations`
  behind the epic's other fields, only where there is something; as text, behind the list, `Close policy would refuse ID: WORDS` for each, and then
  `The real run would refuse the whole batch; nothing would be closed.` It doesn't weigh S101. On a rich terminal they stand below the panel,
  each of the first behind a yellow `⚠` and with a small `c`.
  Cases: closerule_epic_*_dry*, closerule_gate_epics_dry

- **S110.9** `close --suggest-next` (S16.8) names an issue that no longer waits for anything here, though it still waits for another project, and a
  child of a parent that no longer does. That parent itself isn't named while its child is open.
  Cases: closerule_next_*
