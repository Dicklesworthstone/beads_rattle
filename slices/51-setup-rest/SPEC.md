## S72: Remaining setup, flush-failure fallback, policy-gated `gate list`, and `--db` `_beads`/symlink directories

- **S72.1** When a mutating command runs without `--no-db` and without `--no-auto-flush`, and automatic JSONL export fails after the mutation is accepted (because `.br-jsonl-write-<hash>.lock` cannot be acquired, `.br_history` is a symlink/non-directory/unwritable, or atomic replacement fails; `.sync.lock` flush-failure cases are left to slice 37), the port commits the mutation to SQLite (`beads.db`) with affected rows marked dirty in `dirty_issues`, leaves `issues.jsonl` untouched, writes `.beads/last-touched`, emits a warning on standard error, prints the command's normal output, and exits 0. With `--no-db`, a history or flush failure refuses with status 7 and writes nothing.
  Cases: setupr_flush_*

- **S72.2** `ready` and `blocked` in a read-only `.beads/` directory (mode 555, with or without `beads.db`, lock files, or `issues.jsonl`) or beside a non-writable or symlinked `.write.lock` answer directly from `issues.jsonl` (matching `br --no-db`, while still enforcing `FSQLITE_TRUSTED_UNIX_*`, symlink/FIFO JSONL checks, and `policy.yaml`).
  Cases: setupr_ready_*, setupr_blocked_*

- **S72.3** `gate list <ID>` evaluates `.beads/policy.yaml` `workflow.gates` transitions whose `from` matches the issue's current status (case-insensitively, ordered lexicographically by raw YAML transition key). Each transition merges `require_all` and matching `require_if` entries (`label` case-insensitive, `priority` membership) de-duplicated case-insensitively in first-seen order with `min_reviewers` taking the maximum threshold. Satisfaction is computed from effective latest scoped verdicts in `gate_result_history` for `(issue_id, from_status, to_status, status_revision)` (legacy `gate_results` never satisfy transitions; `min_reviewers` counts distinct ASCII-lowercased passing providers equal to `reviewer` or starting with `reviewer:` / `reviewer-`). JSON and TOON emit `gated_transitions`; plain text appends a blank line and `Required gates for next transitions:` when non-empty; malformed `workflow.gates` specs exit 7.
  Cases: setupr_gate_pol_*

- **S72.4** Global `--db PATH` accepts `_beads` directories and symlinks at `.beads` whose canonical target is named `.beads` or `_beads` (refusing symlinks whose canonical target has another basename), resolving `issues.jsonl` and workspace config inside the canonical beads directory for both reads, writes, and `doctor`.
  Cases: setupr_db_*
