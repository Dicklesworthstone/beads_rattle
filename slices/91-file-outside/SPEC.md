## S111. An issues' file outside `.beads`, and who looks at the merged configuration (slice 91-file-outside)

`BEADS_JSONL` or `jsonl_export` in `.beads/metadata.json` can name a file outside `.beads`. `br` checks its path in three places: where it makes a
missing database or runs with `--no-db`, where it imports the file, and where a command loads its merged configuration, for which it reads
the first ID in the file. That last place also refuses an unusable `issue_prefix`. S113 says which fault comes first.

- **S111.1** Every form of `sync` with `--allow-external-jsonl` takes such a file. Without the option each ends with 7: `Refusing to use JSONL path
  outside .beads: PATH.` and `Hint: pass --allow-external-jsonl if this is intentional.` The option changes nothing for a file inside. It
  doesn't take a link (`must not be a symlink`), a folder (`must be a regular file`), a name that doesn't end with `.jsonl`, or a path into
  `.git`. A file that isn't there is `jsonl_exists: false` for `--status`. `sync` without a form ends with 4 before all this, and
  `--reconcile-additive` without a database with 7 for the database.
  Cases: outfile_env_additive, outfile_env_plain, outfile_env_*_not_allowed, outfile_inside_*, outfile_missing_*, outfile_folder_import,
  outfile_link_import, outfile_other_name_import, outfile_git_import, outfile_stored_*

- **S111.2** `jsonl_export` has to say `..` for a place outside, and a path with `..` is refused by every form, with the option too: `contains traversal
  sequences`. `where` names the file all the same.
  Cases: outfile_meta_*, outfile_env_where

- **S111.3** Every other command refuses a file outside where it would take it in: `PLACE is outside .beads; pass --allow-external-jsonl to
  authorize it`, although only `sync` has that option.
  Cases: outfile_env_list, outfile_env_update, outfile_out_*

- **S111.4** Where nothing is to be imported, or the import is declined (`--no-auto-import`), only a command that loads its merged configuration
  sees the file's path and the prefix. These never load it: `count`, `stale`, `changelog`, `coordination status`, `label list-all`, `query list`, `query run`,
  `query save`, `query delete`, `dep cycles`, `scheduler`, and without an ID `lint` and `capacity exemptions`. `list`, `search`, `ready`, `stats` and
  `status` load it for the text alone, with `--json` and `--quiet` they don't; `blocked` for the text and with `--quiet`. `ready` loads it for
  every form where it has a `--parent`. `label list` without an ID loads it only where the import is declined. All others load it, among them
  each command that is given an ID, `epic status`, `audit summary`, `orphans`, and every other write.
  Cases: outfile_out_declined_*, outfile_prefix_*

- **S111.5** Links to other projects make `ready`, `blocked`, `stats` and `scheduler` load it for every form of output, in the way that S114.8 says.
  Cases: extproj_prefix_*

- **S111.6** `list` and `search` load it to show what they found. So `list --status bogus` ends with 4 before the prefix is looked at, and `search A
  --status bogus` with 7. `list --format csv` doesn't load it.
  Cases: outfile_order_*

- **S111.7** `--format json` and `--format toon` make an error JSON for `show` and `dep list`, and `--format text` keeps it plain. For `dep tree` the
  error is plain with each of them. `stats` and `status` answer as JSON under `BR_OUTPUT_FORMAT=json`, also with `--format text`.
  Cases: outfile_form_*
