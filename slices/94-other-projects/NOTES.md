# Slice 94-other-projects: notes

## What was wrong

- `ready`, `blocked`, `scheduler`, `dep list` and `dep tree` never asked the other project. So an issue that waits for `external:PROJECT:CAPABILITY` was never
  ready, however long ago the capability had been provided. Only `show` asked (S88.5), and it asked the database there as it was: what
  others had written to the file there, by `git pull` for instance, it didn't see.
- `stats`, `status` and `coordination status` counted an issue that waits for another project as blocked. `br` doesn't, met or not.
- The names of projects were changed on their way through the settings, `My-App` to `my_app`, as the names of other settings are. So the
  project of such a link was never found.
- `store_import` stored a changed file although the policy is refused, once a database is there.

A clause that was being written for slice 90 led here: it had to say what "waits for another project" means for `ready`, and no case could say it.

## What is tested, and what isn't proved

- The 234 cases here, their error texts and warnings, against `br` 0.7.6. The kinds `provider`, `waiting` and `related` of
  `legacy/databases/make.py` are the trackers.
- **How the file there is stored (S114.9)** can't be a golden. `br` holds the writers' locks there, and the lock's name has the hash of the folder's path, which the
  oracle makes anew for each run; it writes `<path-hash>` for such names inside `.beads` of the case's own folder only, and it may not be
  changed. So all cases here decline the import, or have nothing there to store. It was compared outside this repository, both programs in
  folders of the same name one after the other, answer, errors and the files of both trackers afterwards: 1,626 lines in seven lists, each
  way to name the project, each state of the tracker there and here, each command. 58 of these compared nothing, since `br` itself could make no
  tracker in their state. The others are the same but for the difference below, and the age in minutes that `scheduler` prints.
- Proved is nothing yet. The rule of `stats` and `coordination status` (`blocked_count`, `local_blockers`) and `dep_tree_met` are in the core, with their
  contracts, and `vectors.py` here states ten of the cases as equations. `docs/STATE.md` says when `bazel build //...` has built them. Which
  targets are met the shell finds out (`providing.rt`), and it promises nothing.

## A difference, on purpose

A tracker that names itself as a project, and whose file has changed: `br` holds its own lock, waits for it until the time limit, 30 seconds, passes over the
failure, and answers. The file stays unstored for that command, and `.write-waiters.lock` stays in the folder. The port gives the same answer
at once and leaves no such file. Nobody can want the wait. 13 lines of the lists show it.

## What the cases can't show

- `BD_EXTERNAL_PROJECTS_X` in the environment names no project `x` for either program; that was seen in the lists.
- The trackers there and here are small. Every command that asks reads the whole database of each project that the settings name, as `br` does.
- 18 of the lines that compared nothing are trackers here with `BEADS_JSONL`, `BD_DB` or `BEADS_CACHE_DIR` set.
