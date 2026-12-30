# Slice 91-file-outside: notes

## What was wrong

- `sync --allow-external-jsonl` was refused as soon as the file lay outside `.beads`. The option was parsed and did nothing: no case gave it
  beside such a file.
- With the import declined, some forty reads that `br` answers beside a file outside or an unusable prefix ended with 7. The port checked both
  at its start. `br` checks them where a command loads its merged configuration, and the table of S111.4 says which commands do.
- `changelog`, `audit record`, `audit label` and `audit coordination` had the opposite fault: they ran where `br` refuses.
- Commands that were refused left locks behind that `br` doesn't leave, and some didn't leave those that it does.

## What is tested, and what isn't proved

- The 400 cases here, their error texts and warnings, against `br` 0.7.6.
- **The forms of `sync` that lock a file outside** can't be goldens: `br` puts their lock beside the file, `.br-jsonl-write-HASH.lock`, and HASH is that
  of the folder's path, which the oracle makes anew for each run. It writes `<path-hash>` for such a name inside `.beads` only, and it may not be
  changed. They are `import`, `import_force`, `flush`, `flush_force`, `status`, `merge` and `manifest` with `BEADS_JSONL`, and with a missing or stored
  file. They were compared outside this repository, both programs in folders of the same name one after the other, answer, errors and files
  afterwards: 187 lines with the option in every form and state, and 1,188 lines with a file outside under all commands. 4 lines differ,
  all of them by DISC-018: `br` keeps the file's date and size in the database, and the port doesn't. (52 more lines compared nothing, for
  `br` itself could make no tracker in their state.)
- Who loads the merged configuration, with an import that is declined, one that is due and none: 1,540, 800 and 1,382 lines of the same kind.
  All are the same.
- Nothing of it is proved. It is the shell's.

## What the cases can't show

- `outfile_stored_additive`: its plan holds hashes of the paths and of the identity of the file, the database and the folder, which the oracle
  makes anew for each run. So `br` gives another text each time. Two of them are in `errors-varying.tsv`, and only the status and the files
  afterwards are compared.
- The twelve `outfile_far_*` were meant for S111.5 and don't reach it. Their database was made from another file than the one beside it, so that an
  import is due, and that ends each of them with 7 before any link is looked at. `extproj_prefix_*` of slice 94 show the rule.
- The form of an error for the other commands with `--format` was compared by lines alone: 1,666 of them, the same but for the age in minutes
  that `scheduler` and `coordination status` print. There an error of `stats --format text` is plain, although the environment says `json`.
