# Changelog

beads_rattle has no releases. Each slice is one or more commands of `br` 0.7.6, taken from cases through goldens and a spec to
proved code. A slice is done when all gates pass on it (`docs/STATE.md`).

## Unreleased

### The reader: an id has 105 bytes at most (2026-12-20)

- `br`'s import refuses an id longer than 105 bytes. The reader bounded the prefix (64) and the name (40), and read an id that
  numbers behind dots took past 105, so every command answered where `br` refuses the file. S2.7 and `is_id` have the bound now,
  with four cases at its edge (`id_length_105`, `id_bad_length_106`, `id_children_105`, `id_bad_children_107`), three wrong specs
  and two wrong programs. A draft of `update`'s cases found it: a record for each rule of `br`'s validator, with `show` beside each
- Three cases for a planted shell bug that survived, `shell_setup_actor_empty_value`: its case wrote `actor:`, which an earlier
  check refuses, so none reached the empty value (`add_setup_actor_list_spaced`, `_comment_only`, `_spaced_empty`, DISC-020)

### `comments add`, the first command that writes (2026-12-20)

- The spec: the export line, the line put in its place, the number of the new comment, the author, and `--no-db` (S12 of
  `docs/SPEC.md`, `beads_rattle/specs/Write.antt`), with 144 write cases and 28 wrong specs
- The code, `beads_rattle/src/write.rt`, proved equal to the spec
- The shell of the write: the locks, the history and its budget, the new file and `last-touched` (`shell/src/write.rt`)
- What `br` reads besides the file and the arguments: its configuration in four layers, `metadata.json`, the variables, a
  terminal, a redirect and a git worktree's main checkout. The port refuses where they change the answer (DISC-020,
  DISC-021, `shell/src/setup.rt`), before `.write.lock` or holding it, as `br` fails. Its YAML reader is compared with
  `br`'s library on 4 million made-up files, 4 million actors and the 230 real files (`legacy/yamldiff`)
- `br`'s database: the shell reads `dirty_issues`, `metadata` and `issues` from the SQLite file and its WAL, and refuses
  where the database may hold what the file doesn't: changes not written out, another hash, a row that isn't an issue of
  the file, and for a read a row whose folder, which `br` prints and its export leaves out, isn't its line's (DISC-022,
  `shell/src/store.rt`). 30 cases bring databases that `br` made (`legacy/databases`; `make.py` keeps those it made and
  adds the missing). `store_check.py` compares the decision with SQLite, and with `br` on copies of the real databases.
  The rule compares each row with the file: "a row with a folder" refused where both print the same one, and let through
  a folder that `br`'s import skipped; a count of rows against lines let through an expired tombstone's row
- `show --no-db` is refused with status 7, as every agreed difference, and no longer as wrong use (2). conform checks the
  status (`--refusal 7`)
- The oracle: variables as bytes, files anywhere in the folder and in a home of the call's own, `gz:` for binary files, a
  terminal, the files after a write in every store folder, and a panic of `br` as a refusal
- The surface of `br` 0.7.6 walked from its help, with 30 days of use (`docs/SURFACE.tsv`)
- `goldens.json` names `br` by its file's name, and no longer by the path on the host that captured it: the capture tool
  stopped writing paths outside the port's folder

### `search` (2026-12-20)

- The spec of what is found (S4.11), and its code, proved equal to it
- DISC-017: on large trackers `br search` loses some issues, through a bug in its SQL engine. The port doesn't

### `comments` and `dep cycles` (2026-12-19)

- Comments with their numbers (S5.6, S5.10), and cycles of dependencies (S4.10), proved equal to their spec

### `show` and `list` (2026-12-19)

- The record of an issue, its relations, rollup and checklist (S4.5 to S4.7, S5), and `list` with its filters (S4.8, S4.9)
- A fast `list` under the same contract

### `ready` and `blocked` (2026-12-19)

- Goldens, and a spec checked against them, then the code, proved equal to the spec for every input
- Wrong specs, programs and shells, all caught
- Fast versions under the same contracts: runs of bytes, sets, an index, and threads, with twelve wrong versions of them
- Parity on random files and on real trackers, and times against `br` (`docs/REPORT.md`)
