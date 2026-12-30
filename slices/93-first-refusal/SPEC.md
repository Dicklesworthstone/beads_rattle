## S113. Which of several faults ends a command (slice 93-first-refusal)

A tracker can have more than one fault: a policy that `br` refuses, an unusable `issue_prefix`, a file with a broken line, or one outside
`.beads` (S111). The first that `br` meets is the one that it names, and what stands behind it isn't done.

- **S113.1** A command that may import, beside a database, first opens the storage, and with it the policy: a refused policy ends it. Then, if the
  file has changed, it checks the file's path (S111), then the prefix, before it reads a line of the file, and then the lines. Only then it looks at
  its own words: an unknown ID, a priority out of range, or a blank name of a query come last.
  Cases: early_later_*, early_broken_*, early_policy_*, outfile_far_*

- **S113.2** Where nothing is to be imported, the prefix and the path matter only to the commands of S111.4 that load the merged configuration, and
  the lines of the file to nobody. A refused policy ends these reads and writes all the same.
  Cases: early_*_declined

- **S113.3** `query save` and `query delete` open the storage and then look at the name. With the import declined they write beside an unusable prefix or a
  broken file, but not beside a refused policy.
  Cases: early_*_query_*

- **S113.4** `audit log` and the other forms of `audit` load the merged configuration before anything else, so that the prefix comes before the policy.
  Cases: early_*_log*

- **S113.5** Without a database, or with `--no-db`, the prefix comes first, then the lines of the file, and then the policy.
  Cases: early_*_no_db

- **S113.6** `capacity exempt`, `renew` and `revoke` that have nothing to import, or are not to, look at their own words first: at `--status` and `--group`,
  then at `--expires`. Then come the policy, the prefix and the ID. With `--no-db` the lines of the file come before the ID. With a changed file
  S113.1 holds, and so it does for a refused policy as long as the import isn't declined.
  Cases: early_capacity_*

- **S113.7** Beside a file that is no database, a read ends with 6 for that before it looks at the prefix, and `audit log` with 7 for the prefix. Both
  warn before that they can't tell whether a merge is pending.
  Cases: early_no_database_*
