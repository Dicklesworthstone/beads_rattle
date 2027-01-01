# State of the port of beads_rattle

01-01 15:4x. **`close` counts no template among a parent's children (bdr-ps9.2.26), and `query list` refuses where its import
refuses (bdr-ps9.2.5).** A close that closes some and skips a parent said "1/2 open children" where `br` says "1/1": the core's
`parent_child_total` counted a template child, closed or not, which `br`'s `get_epic_counts` leaves out (`is_template = 0`). The
spec and the code now leave it out, as `parent_child_open` did (S16.3). Found by `merge_check.py` seed 51001, pair 79. `query
list` after a write with `--no-db` beside an unusable `issue_prefix` now ends with the import's CONFIG_ERROR, as `br`'s does
(`standing_of`, S13.1.1, which said "never" for six reads that refuse where they import). 34 new cases in `cases.py`:
`close_parent_of_open_*` (4) and `db_{query_list,count,stale,lint,changelog,label_list_all}_prefixed*` (30). Their goldens are
captured on Linux (three equal runs each), not committed yet: they are in the working tree with another session's. Without the
two fixes the port differs in 6 of them; with them in none.

```
eefd3d8 + the two fixes
  build   bazel build //... exit 0 (Elapsed time: 544.604s), on the build host, on a copy of the tree with exactly these hunks
  conform macOS, the committed cases: {"verdict": "FAIL", "cases": 26721, "pass": 26652, "fail": 58, "refused_as_agreed": 11}
          the same 58 as eefd3d8 (macOS help, tty and setting cases)
  new     the 34 on macOS, br 0.7.6 twice and the port: 34 equal (eefd3d8: 6 differ); on Linux the goldens give the same 6
```

01-01 15:0x. **An update whose labels end as they began stores `br`'s events and export mark again (bdr-ps9.2.25).** On macOS,
`merge_check.py` seed 31001 (2,000 pairs, on 261bc30) found `update a-5 --add-label a --remove-label a [--force] --allow-stale` in
2 pairs: tables `events`, `jsonl_unimported_source`, `sqlite_sequence`. The file comes out the same, and the shell, which decided by
comparing texts that nothing was to be stored, stored nothing, also in every tracker in step with its database. Now
`events::relabelled` names the issues that got or lost a label, and the write marks them (`finished_db`, `commit_deferred_db`,
`dbread::marks_after`); `tell_same` tells their label events too (`--title SAME`). `merge_check.py` starts 15% of its pairs in
step, by a generator of their own, and removes the folder of a pair whose first file `br` refuses.

```
d91edc7 + the fix, on macOS. No Rattle build (the build host is full)
  rustc   macos/build.sh --quick: 0 errors
  effect_lint.py shell/src shell/src/store: {"found": 0, "notes": 2}; beads_rattle/src: {"found": 0, "notes": 0}
  br      30 update shapes against br 0.7.6 (in step, beside a changed file, --no-auto-flush, --title SAME): all equal, tables included
  conform macos/cases.py on the committed cases: {"verdict": "FAIL", "cases": 26721, "pass": 26652, "fail": 58, "refused_as_agreed": 11}
          d91edc7 alone on the same 58: fail 58, the same list (help, tty and setting cases of macOS): no regression
  merge   merge_check.py seed 51001, 200 pairs, 21 in step: FAIL, 1 differing pair, the same on d91edc7: `close a-2 a-4` counts a
          template child in "1/2 open children", where br says 1/1 (bdr-ps9.2.26). Tables after a write: 1,756 equal
```

12-30 16:1x. **Main builds again (join-155b).** The automatic commits of 12-30 (16105bf to 4a54b68) took files of a change set
that was still being written, and pushed b209cae, which `rustc` doesn't compile (30 errors in the shell). At 4a54b68 `rustc`
compiles it, and Rattle refused one function: `unsaid_err` (`shell/src/syncrest.rt`) calls `brerror::validation` without
`#[unconfined]`. With `#[unconfined] #[partial]` on it, as on its two callers:

```
join-155b = 4a54b68 + those two lines
  spec   check-spec: {"verdict": "ADMITTED", "status": 0, "modules": 157, "declarations": 17759, "not_admitted": 0, ...}
  build  bazel build //... exit 0 (Elapsed time: 448.844s; the core's theorem checked again)
  effect_lint.py shell/src shell/src/store: {"found": 0, "notes": 2} (3 before)
  conform, beads and beads.o3 each: {"verdict": "FAIL", "passed": 27928, "refused_as_agreed": 11, "failed": 10, "unclear": 3669, ...}
  errors:   {"verdict": "PASS", "cases": 8681, "same": 8648, "differ": 33, "answered": 7887, "answered_differ": 0, ...,
             "varying": 69, "varying_fit": 17}
  warnings: {"verdict": "PASS", "cases": 19179, "same": 19179, "differ": 0, ...}
```

The join's cases step can't pass at 4a54b68: its `databases.json` lacks 8 kinds that slice 98's cases use (made again in the join by
the commit's own `legacy/databases/make.py`), and 14 cases `keptrow_*_reconcile_json` of slice 98, which its NOTES.md calls not
captured yet, print the path of the case's folder, which changes from run to run. So conform runs with join-154's goldens, and the
3,669 cases new since then have none (unclear). Its passes and failures are join-154's: the 10 are the same cases, each asked again
with `--only`. None is a fault of the port:

- 6 `cfg_path`: a file of 3 bytes that some case wrote on 12-24 into the oracle's shared home, `$ORACLE_WS/home/.config/beads/
  config.yaml`, which every case without a `~/` path in its bundle uses (bdr-ps9.4.3).
- 4 `ready --json`: the oracle asks br of each `ready` with `--no-db`, and the port without. Asked as `@bundle --json ready`, br
  beside its database gives the port's answer in all 4 (setup_list_prefix_db_ready_json 0 with the same bytes; the other three 7).
  They are cases of `legacy/without_database.tsv`'s kind, a list that a person agrees to (bdr-ps9.3.1).

The errors gate's 33 were 44 on 12-27 (bdr-ps9.1.10).

12-29 23:4x. **bdr-ps9.2.5: the reads after each write, on main (join-154).** `legacy/db_after_check.py`: of 16,660 writes, 16,524
leave a tracker whose next reads are the same, 136 don't (join-93: 100 of 15,702). Of the 136, 51 weren't there at join-93, and 15
of join-93's are gone: 5 `lived_agreed` (a title, counts), the order of two links (`revwr_crt_deps_multi_*`), 2 of a settled
certificate. Each kind left was looked at by hand, in the case's folder with both programs; none is a bug of the port's own that a
change could fix without a decision that isn't this session's:

```
db_after_check.py on join-154's beads.o3, all writes of the cases:  16,660; 16,524 the same, 136 not
  50  br's next read refuses after its write, the port's answers: br's write leaves a damage that the port's rebuild heals, or
      br's refused write runs its recovery (DISC-022, DISC-115)
   5  the other way
  18  `show` of other ids: an issue that only the database has (`A-9` beside the file's `a-9`), as at join-93
  18  one read more after the port's: beside a damaged private snapshot br's plain `list` (with its import) fails, exit 1, and the
      port's answers. That is a writable open, part 2 of bdr-ps9.2.11, for the owner (an extension of DISC-018)
  18  rows of `events`: 4 that br's refused write loses; 6 `status_changed` that the port writes for a status that br keeps as a
      word (dbread_worded, bdr-ps9.2.8); 3 cascade deletes, the order and counts of the rows (bdr-ps9.2.4); 5 whose table has
      its columns in another order, which br keeps and the port's rebuild doesn't
  10  `config list`: 3 DISC-304 (`issue_prefix` beside `prefix` or `issue-prefix`); 2 the check's own: each program reads in a
      folder of a random name, and a prefix made of it isn't masked where it isn't the whole name (`tmpnu9aa94` of a folder
      `tmpnu9aa94_`, `t6` of `tmpXX_6XXX`), the same in both programs beside the same name; 5 where br's read before it wrote
      the database, which the port's reads never do: its import made the config rows anew (3, `issue_prefix` `a` where the rows
      said `--` or `row`), or wrote into a damaged schema, after which its next read finds an index malformed and turns
      automatic sync off (2)
  17  `list` and `show`: 11 an index page that the case damaged, which br keeps and the port rebuilds (DISC-115: writing in
      place, DISC-306); 6 where br's refused write recovers the database (an older schema beside a transition lock), after
      which br reads the database and the port, as both did before, the file
the check's reads before, in a copy, with the locks named for the copy (this change), on the 224 writes whose bundle names one:
  12 differ, the same 12 in the same words as without it
```

The reads before a write run in a copy of the folder at another path, where the locks whose names hold the hash of the folder's
path (`.br-db-openers-HASH.transition.lock` and the others) were nobody's: in the 224 writes whose bundle has one, those reads saw
another state than the command did. In `add_db_version_0_lock_transition_*` both programs' reads before seemed to read the
database, where in the folder itself both read the file, as `br` says ("another br process has the database open"). A difference
there would have been taken for the write's. `oracle_db.py` now names them for the copy (`relock`).

12-29 23:2x. **bdr-ps9.3.3: Linux on arm64 and on x86-64 without AVX2, built by `rustc` and tested.** Rattle's program needs
x86-64-v3, and nothing checks for it. On a Xeon E3-1245 V2 (no AVX2, no BMI2) `beads` and `beads.o3` of join-154 end with status
132 even for `--version`: an illegal instruction, `shrx` (BMI2), in `heap::local::fill_segment` under `allocate_generic`, the
first allocation after `beads::main` begins. `linux/build.sh` builds a static program from the same `.rt` files with a nightly
`rustc`, for `x86_64-unknown-linux-musl` (any x86-64) or `aarch64-unknown-linux-musl` (also from an x86-64 machine, linked by
`rust-lld`), as `macos/build.sh` does. `host.rt` is changed in a copy, in 5 places and 2 more on arm64 (the numbers of
`O_NOFOLLOW` and `O_TMPFILE`), each of which has to be there once, or it stops with exit 1. `br version` names the program's own
target, as `br`'s musl programs do, so the 40 cases that print it differ in that word. Nothing proves these programs.

```
all 27,949 cases, conform as in the gates, in a copy of join-154's tree (e6d53eb and the line of vectors.py):
  join-154's beads.o3, on the build host:        27,928 pass, 11 refused as agreed, 10 fail (6 cfg_path: a config of the host's;
                                                 4 `ready --json` of main, as there)
  rustc, x86_64-unknown-linux-musl, gnu's name:  the same 10 on the build host; 2 unclear, of the copy of the tree (beads.o3's too)
    the same, on the Xeon (no AVX2):             27,932 pass, 11 agreed, 4 fail (main's 4; no such config there), 2 unclear
  linux/build.sh, x86_64-unknown-linux-musl:     27,886 pass, 11 agreed, 50 fail: the 10, and the 40 cases that print the target,
                                                 each first at that word; 2 unclear
    the same, on the Xeon:                       27,892 pass, 11 agreed, 44 fail: main's 4, and the 40; 2 unclear
  linux/build.sh, aarch64-unknown-linux-musl:    under qemu-aarch64 on the build host: the same 50, at aarch64-unknown-linux-musl
    in an arm64 container (Docker on a Mac):     version, init, create, list, ready and an error, by hand
  beads and beads.o3 of join-154, on the Xeon:   status 132 for each command, --version too
  linux/build.sh with a changed line of host.rt: exit 1, "has 0 times, not once"; a wrong option, target or OUT: exit 2
```

A message on an old processor, before the first such instruction, is the third criterion of the bead and is not done: Rattle's
program can't ask the processor. An `asm fn` computes on its arguments alone, beside a reference in Rattle with the one same
answer, and an extern is outside the verdict; adding one is the owner's to decide. A launcher outside the proved program could
choose between the two programs (bdr-ps9.4.5).

12-29 21:0x. **bdr-ps9.4.6: the YAML reader in use, checked.** `legacy/yamlwords` compares `shell/src/yaml.rt` with `br`'s
library: values, and the errors' words. It hadn't been run on this tree, and its `assemble.sh` no longer made one that compiles
(`yaml/policy.rt`, `jtext`); it does now, and ends with an error where a function that it takes is gone (7d6aa2b). Its texts
lacked `NULL`, `True`, `TRUE` and `FALSE`, so a reader that took `TRUE` for a text wasn't caught; they have them now. No change of
the port. `legacy/yamldiff` tested the readers before `yaml.rt`; whether it may go is the owner's to say.

```
legacy/yamlwords on 50af81d with this change, built with a nightly rustc (on 2293abf the same, whose yaml.rt is the same):
  4,000,000 made-up texts, seed 20261229:   56 kinds of answers, 0 on which the library panics, 0 differ, exit 0 (120 s)
  205 real files (195 config.yaml, 10 policy.yaml, of one build host's trackers): 0 that br can't read, 0 differ, exit 0
  planted on 2293abf, 400,000 texts each:   `~` not null: 920 differ; `TRUE` not true: 137 differ (0 before the new words); exit 1
  assemble.sh's tree before:                doesn't compile: no src/port/policy.rs, no jtext in brerror.rs
```

12-29 01:4x. **bdr-ps9.2.6: the port's SHUT beside writers of both, answered.** In the run of 6a0e082 one read of the port
(`search`) ended with SHUT (7), where `br` answers. Lab builds that tell which test refused (a line at each `return` of
`is_shut_to_import`, `source_named_for`, `is_shut_to_a_read_at`, and later `opened`) caught it twice in 32,500 reads of
`repro-conflict.sh` beside 8 writing processes, half of them the port's. Both times `opened`, whether the engine can go on from
the WAL, said "shut", and the diagnosis after it found the index busy (2); the second time, with a line at each of `opened`'s
returns, because it had read an index of 0 bytes beside a WAL of its header alone: what `br` makes for a moment where it opens a
database that the port's write left without WAL and index, the moment that `family_now` already waits out (6f1f485), here
between two reads of one command. Where the diagnosis finds nothing any more, the answer is a bare SHUT (7), most likely so in the
run of 6a0e082. `index_and_wal` reads the two files for `opened` as `family_now` does: again while the index's header moves,
and beside a WAL it waits for the index to be whole, up to 100 ms. `br`'s reads never failed so; made without an opener of `br`
at work, that state makes `br` refuse from 30 ms on, so its readers most likely don't wait but block on `br`'s locks while the
opener makes the index. The other readers of the index were looked through: on an ordinary read only these three refuse on what
they find in it (`family_now`, the checks of `conflict.rt`, `opened`); `merged` falls back to the WAL's frames alone, the
`is_shm_*` checks only choose the message after a refusal, and `is_unindexed` only lets the old-schema refusal go.

```
join-152, 5e938c7 with family_now, settled_wal and index_and_wal:
                                        check-spec 17,725 admitted; bazel build //... exit 0
  its program, 26,732 cases:            conform 26,715 pass, 11 refused as agreed, 6 fail (the 6 cfg_path ones)
                                        errors 7,971: 0 answered otherwise; warnings 18,673, all the same
the moment made between two reads of one command (pause-check.sh: a lab build that pauses 400 ms before `opened`; the WAL's
header and an index of 0 bytes at 150 ms, the whole index at 450 ms), 3 times each:
  before (5e938c7 with settled_wal):    2, 2, 2, each "opened frames_none index_len=Some(0) wal_len=32"
  with index_and_wal:                   0, 0, 0
  no WAL or index at all:               0 for both; an index never whole: 2 for both, as br
repro-conflict.sh, 8 processes writing comments, half of them br's:
  before, telling:                      1 of 7,500, 0 of 9,000, 1 of 16,000 reads
  both at the same time, 3 loops each:  0 of 24,000 before, 0 of 24,000 with it: at the rate before about 1 was due, so no answer
```

What stands for a planted bug is the build before in the moment made on purpose: it refuses, for the named reason, where the
change answers. The patch applies to HEAD's `store.rt` unchanged. With it `settled_wal`'s comment calls `walRestartHdr` the
likeliest cause, as the paragraph below does: that comment is the only change that wasn't in join-152's tree.

12-29 00:4x. **bdr-ps9.2.6: the port's SYNC_CONFLICT beside `br`'s writers, answered.** One read of the port in three of the four
mixed runs ended with `SYNC_CONFLICT` (6), where none of `br`'s 9,768 reads did. `repro-conflict.sh` (the lab's: 8 processes
writing comments while the port reads with `count` and `blocked`) catches it, always with "engine recovery refused before opening:
WAL contains frames that may hold committed, uncheckpointed changes", and only beside writers of `br`: 6 of 1,500 reads beside
them, 0 of 1,500 beside writers of the port. A lab build that tells when it looks again saw each such index settle 1 ms later,
so it is a moment of a writer and not damage: most likely the one where a writer starts its WAL again, since SQLite writes the
index's new header (new salts, no frames) before the WAL's (`walRestartHdr`), and for that moment the index is stale beside the
old frames. `br`'s readers hold SQLite's locks then and wait; the port's checks (`conflict.rt`), reading the two files one after
the other, refused. `settled_wal` looks again at a stale index, up to 100 times with 1 ms between, at the five places that read
the WAL and its index together; one that stays stale, as a crash leaves it, is answered as before. No case changes, since no file
changes without another process:

```
join-151, 5e938c7 with family_now and settled_wal:
                                        check-spec 17,725 admitted; bazel build //... exit 0
  its program, 26,732 cases:            conform 26,715 pass, 11 refused as agreed, 6 fail (the 6 cfg_path ones)
                                        errors 7,971: 0 answered otherwise; warnings 18,673, all the same
repro-conflict.sh, 1,500 reads beside 8 processes of br writing, three trackers at the same time:
  join-149's program (Bazel's):         2 SYNC_CONFLICT
  with settled_wal (rustc's build):     0
  the same, telling (BR_DIAG):          0; 4 times the index was stale, and each was settled 1 ms later
before, join-149's program:             3 of 1,500 beside mixed writers, 6 of 1,500 beside br's, 0 of 1,500 beside the port's
```

It lands, as 6f1f485 did, on the sweep's commits, which Rattle doesn't build (below); the patch applies to HEAD's `conflict.rt`
unchanged. What stands for a planted bug here is the run of join-149's program beside it: without `settled_wal` the same check
fails, for the named reason.

12-28 23:4x. **bdr-ps9.2.6: many processes at once, and the port's reads among them.** `mixed_check.py` runs `br` and the port in
many processes on one tracker (its paragraph in AGENTS.md). Its first run, 16 processes of `br` and 16 of join-147's program, 500
random commands each: no write lost, doubled or left by a command that failed, and `integrity_check` ok. But **116 of the port's
2,920 reads said "can't tell what br would answer"** (status 7), which `br` never says. Each was one of two moments:
- a write committed while the port read the database's three files one after another, without the read mark that SQLite's readers
  hold in the index, so the index's header moved between its first and its last read, and `family_now` gave up;
- a WAL beside an index of 0 bytes: what `br` makes for a moment where it opens a database that has neither, as the port's write
  leaves one (`br`'s own writes leave both). `br`'s readers say `BusyRecovery` there, and so does the port's preflight, byte for byte;
  but the facts are a second read, which met the moment after the preflight had seen the files whole.

`family_now` (`store.rt`) reads the files again now, up to 100 times with 1 ms between, while the header moves, as SQLite's reader
tries again (`walTryBeginRead`); and beside a WAL whose index isn't whole it waits for the index, asking only its size, as `br`'s
engine asks of its readers ("Retry the operation after a short delay"), and then reads what is there, as before. A single process
never meets either, so no case changes:

```
join-149, 5e938c7 with family_now:      check-spec 17,725 admitted; bazel build //... exit 0
  its program, 26,732 cases:            conform 26,715 pass, 11 refused as agreed, 6 fail (the 6 cfg_path ones)
                                        errors 7,971: 0 answered otherwise; warnings 18,673, all the same
mixed_check.py, 32 x 500, seed 1, two trackers at the same time (rustc builds, macos/as_rust.py):
  main's code:                          port reads 2,909: 110 fail (102 "can't tell" 7, 7 DATABASE_ERROR 2, 1 SYNC_CONFLICT 6)
  with family_now (its first version):  port reads 2,909: 0 fail
  both:                                 PASS: no write lost, doubled or left by a failed command; integrity_check ok
mixed_check.py, 32 x 200, seed 2, join-149's program:
                                        PASS; port reads 1,220: 1 fails (SYNC_CONFLICT 6)
```

One read of the port ended with `SYNC_CONFLICT` (6) in three of the four mixed runs (a `blocked` and a `count` among them), and
none of `br`'s 9,768 reads in them did. Open: the runs kept only the code, and `mixed_check.py` keeps each failure's message now.

These commit onto the sweep's 9797aac to 4cfc9e8, which Rattle doesn't build. The sweep committed 35 files of `shell/src` of the
other session's work, and not its `lib.rt` and `syncpath.rt`: so the committed files call `locked_out`, `note_lacking`, `pin_fault`,
`is_resolved` and `written_fault`, which only those two define, and `lib.rt` at HEAD still calls `diagnose_close_policy_violation`,
`is_plain_nodb_fallback` and `has_close_reason_regex`, which the committed files no longer have (join-150, 4cfc9e8 with
`family_now`: the build failed. rustc's build of the same tree names 31 errors, all from that split: these 8 names, the module
`regex`, which only the uncommitted `lib.rt` declares, and a type in `lib.rt` that the committed files changed; none in
`family_now`). So what is proved is 5e938c7 with this change, and nothing on main since the sweep.

join-148 had the same gates with a first version, which read all three files again while it waited for the index: beside a WAL
whose index never comes (a damaged tracker, where both programs fail with 2) that opened the database 218 times for one `list`,
where main opens it 20 times. Waiting by the size, join-149's program opens it 22 times, and takes 0.28 s there against main's 0.08.

`store_check.py`, which AGENTS.md asks for after a change of `store.rt`, didn't run: its copies need more room than the build pool
has (3.6 to 4.9 GB free while this ran, and its guard stops below 5 GB). The change reads again only where a database's files move
during a read, or a WAL has no whole index; on copies of real trackers that nobody writes, only the second can happen.

What `br` alone does, from the same seed: no status 2 in 5,786 reads and 9,709 writes, its slowest write 11.5 s, and `doctor`'s
`base_jsonl` warns afterwards (the merge anchor is older than the file after writes without a sync), as in the mixed runs, so that
warning is `br`'s own (`ALONE_JSON`). **Beside the port, `br`'s own commands fail with `DATABASE_LOCKED`: 20 of its 2,843 reads
and 276 to 279 of its 5,157 writes in ab1**, the same with or without `family_now`, and the port's writes as often; their slowest
waited 30 s. Alone `br` has none, so the port's presence brings them. Most likely through how the port writes (DISC-306), though
no trace has shown which lock ran out: it replaces the whole file, so it waits, holding `.write.lock`, until no process has the
database open, while readers come and go, and every writer and reader behind it waits too. Writing as `br` does, into the WAL,
would end that: a decision for JE (bdr-ps9.2.6). The same on macOS, smaller (8 processes of 60 commands, the program of
`macos/build.sh` with `family_now`): 0 of the port's reads fail, and 3 of `br`'s commands and 3 of the port's fail with
`DATABASE_LOCKED`; `br` alone, 0. The port's slowest `list` took 0.8 s without the change and 13.5 s with its first version in
ab1, and 8.3 s in join-149's run, where `br`'s took 30 s in each: a read that refused at once before may wait now.

12-28 20:2x. **Rattle builds main again: answers for 5 goals of `panels.rt`.** Since a64233f gave `render_panel`'s spec the
cutting of titles (`fit_title`, `panel_top_narrow`), the default tactic, which unfolds every `abbrev` on both sides, no longer closed
the goals of `sync_status_rich`, `config_set_rich`, `graph_single_rich`, `count_rich` (its second return) and `lint_rich`, so neither
322f74f nor b11c2eb built. `proofs/Panels.antt` answers the five as it answered `changelog_rich` already: each argument of
`render_panel` on its own (from the callees' `ensures`, or `grind_qf` where a branch decides the segments), then `render_panel_eq`.
`render_panel` stays an `abbrev`, as the equations of `VectorsPanels` compute through it. No code or spec changed. The errors and
warnings stages captured the goldens of b11c2eb's 47 cases, which no run had reached: 3 errors and 42 warnings, all `*_worded_*`,
and no other entry changed.

```
join-145, b11c2eb with these answers:   check-spec 17,725 admitted; bazel build //... exit 0
  its program, 26,721 cases:            conform 26,693 pass, 11 refused as agreed, 17 fail
                                        errors 7,961: 0 answered otherwise; warnings 18,672, all the same
```

The 17 are those of the next paragraph: 6 `cfg_path` cases and the 11 of `legacy/without_database.tsv`, which b11c2eb's gate
didn't ask with `--no-db` yet. The sweep's 7 commits since (c9776f0 to 8cadb74, the paragraph after next) change nothing that these
goals read: in the core one line of `Vectors.antt`, and `panels.rt` and the specs not at all. Main's code, 8cadb74 with the answers:

```
join-147, 3218829's code:               check-spec admitted; bazel build //... exit 0
  its program, 26,732 cases:            conform 26,704 pass, 11 refused as agreed, 17 fail
                                        errors 7,971: 0 answered otherwise; warnings 18,673, all the same
  conform of 24 cases, the tree's own legacy/oracle_port.py:  24 pass
```

11 of the 17 failed only because the lab's gate ran its own older copy of `oracle_port.py`, without the `--no-db` of
`legacy/without_database.tsv`. With the tree's own wrapper those 11 and the 11 `setupr_made_*` pass, so main fails conform in the 6
`cfg_path` cases only, which see a settings file outside the tree on the host that ran them.

12-28 16:4x. **bdr-ps9.2.8: a status like `done` that `br` wrote itself, beside its database** (S39.11). Where `br` doesn't import
the file, it answers from its row and keeps the word: `done` doesn't end an issue, and it holds others up. The port read it as
`closed`, and 4 of its writes stored `closed` (24341a7's note below said 8 refusals; d94a9b7 corrected it). Now the core's
`status_in` reads a row's status as `br` reads its own (`row_status_of`: small letters, `inprogress` as `in_progress`, no other word
changed), and a write's plan marks such lines as rows (`store::merge::as_worded_rows`). `ready` and `blocked` are `br`'s with
`--no-db` in the goldens (`WITHOUT_DATABASE` of `legacy/oracle.py`), whose import reads the word as `closed`. `br` with its database
answers otherwise where an issue waits for such an issue, where such an issue waits itself (`blocked`), and beside a table of who
waits that it doesn't believe: measured with a copy of the oracle without that rule. There the port refuses: 4 cases, agreed under
DISC-022 in `differences-base.tsv`, as `db_ready_link` is (not in `legacy/without_database.tsv`, which is for 11 other cases).

Three databases more that `br` made (`legacy/databases/make.py`: `worded_alone`, `worded_waiting`, `worded_stale`; the old kinds
unchanged, byte for byte) and 47 new cases: 29 `dbread_worded_*` (each of the five words now with `list`, `show`, `count`, `update`,
`close` and `reopen`), and 18 that the generators of other slices make of every database (`add_db_worded_*_missing`,
`sync_*_db_worded_*`). Nine planted bugs in `shell-bugs.toml`, each built by `rustc` and run on the `dbread_worded_*` cases, all
caught, each by the case that it names. They found three parts of the first try that nothing needed (a second marking of what the
core wrote, the removal of that mark from the file's lines, and a forced plan, which such a write takes already). Those are gone.

Proved at d94a9b7, and tested on 322f74f, which Rattle doesn't build (5 goals of `panels.rt`, in code that this change doesn't
reach: `panels.rt` doesn't use `issues`). `rustc` below is the code without its contracts, as `as_rust.py` writes it: a trial.

```
join-142, d94a9b7 with this change:      check-spec 17,710 admitted; bazel build //... exit 0
  its program, 26,644 cases (join-143):  conform 26,616 pass, 11 refused as agreed, 17 fail; errors 3 answered otherwise; warnings 18,554, all the same
join-144, 322f74f with this change:      check-spec 17,725 admitted; bazel build fails in 5 goals of panels.rt (322f74f's own)
rustc, 322f74f with this change:         26,721 cases: conform 26,693 / 11 / 17; errors 0 answered otherwise; warnings 18,630, all the same
rustc, 322f74f alone, the same cases:    conform 26,668 / 11 / 42; errors 0 answered otherwise; warnings 2 answered otherwise
```

The 17 are main's: 6 `cfg_path` cases (a settings file outside the tree, on the host that captured them) and the 11 of
`legacy/without_database.tsv`, which the other session's uncommitted gate answers. The 3 errors at d94a9b7 are answered in 322f74f.
The 25 more of 322f74f alone are all `dbread_worded_*`, and nothing fails with this change that passes without it. `cases.tsv`,
`goldens.json` and `Vectors.antt` are join-144's. Its capture asked 2 old cases again, `linted_vcs_runtime_conflict_jsonl` and
`revdoc_vcs_rt_conflict_jsonl`: `golden-capture.sh` keeps the checksum of an argument that names a file in the port's folder, and
their `.beads/issues.jsonl` is this tracker's own, which 322f74f changed. Their exit, stdout and stderr are the same; only that
checksum is new. `ubs` on `make.py` and `cases.py`: 1 critical and 1 warning, both on lines that this change doesn't touch.

12-28 16:3x. **The 11 `ready` and `blocked` cases, and dead code** (after 322f74f). The owner agreed to both today. Tested on macOS,
**not built by Rattle or checked by `antt` yet**, like the paragraph below. Neither the core nor the spec changed.

- The gate gives the port `--no-db` where the golden is an answer of `br --no-db`: in the 11 cases whose digests stand in
  `legacy/without_database.tsv`, and in no other (`legacy/oracle_port.py`; `oracle.py` is as it was). What that lets through: a
  port that is wrong in those 11 folders only when it uses a database. So 11 new cases `setupr_made_*` ask the same folders with the
  database (S72.2a), captured with the tools and the identity of the present goldens. Two older programs that have those faults,
  from before the work on the locks, fail all 11 new ones.
- 9,841 fewer lines in `shell/src`: functions, types and constants that nothing in the program used, among them the readers of
  YAML before `yaml.rt` and three more engines for `workflow.capacity`. `rustc`'s `dead_code` found them in a scratch copy whose
  modules were all private but for what `tool/src/main.rt` uses. It names no function or type any more, but 26 fields and
  variants, left as they are. No proof, contract or `tool/` file named any of them.
- Three planted bugs of slices 11 and 12 lay in that dead code, so they had tested nothing. They have a place in the code that does
  the work now. 91 wrong shells had no place after the cut, 88 again.
- **`legacy/yamldiff` tests nothing now.** It copies functions by name from `setup.rt` and `write.rt`. 9 of them were gone before
  today, 10 went with the dead code, and the reader in use, `yaml.rt`, was never among them. `legacy/yamlwords` compares that one
  with `br`'s library, and hasn't been run on this tree.

```
macos conform:       26,680 cases, 26,626 pass, 7 refused as agreed, 47 fail
macos planted bugs:  the 3 with a new place: each fails the case that its `expect` names, and the unchanged program passes it
macos errors:        NOT RUN on the program without the dead code: two runs ended without a result, the second because the disk of
macos warnings:      NOT RUN  the test machine was full. The 11 new cases passed both with the program before the cut. Next
```

After those runs only comments of `shell/src` changed. The final sources compile, and nothing else was tested on them.

The 47: 39 `stats` and `status` cases that count commits by git's own clock, which no fixed clock reaches on macOS, and the 8
`dbread_worded_*` (bdr-ps9.2.8).

12-28 16:xx. **Slice 88-markdown, and what a terminal shows** (the commits after f4db143). Tested on macOS, **not built by
Rattle or checked by `antt` yet**: the Linux host is reserved for another project's release. New or changed since join-136:

- 77 cases `mdtext_*` (S108), their goldens captured with the tools and the identity of the present ones, and 7 equations
  (`VectorsMarkdown`). The other 26,597 cases and goldens are unchanged.
- `shell/src/markdown.rt`, the parser of `br`'s library, and `shell/src/markdown/tables.rt`, which `slices/88-markdown/tables.py`
  writes. The port's own reader of Markdown is gone from `panels.rt`.
- The core: panels, tables and `blocked --wrap` at the terminal's width (`Panels`, `ToonStart`, `SaidList`, `Filters`).
  `blocked_text` takes a width for a yes or no, 0 for uncut. The four generators of its 44 equations wrote `true` and `false`
  until 16:00: a build before that fails on them.
- Of the 3 errors that answered otherwise, in a `.beads` of mode 0, none is left: `check_hidden_err` in `doctordb.rt` ends with
  `br`'s I/O error where it can't look at the database.
- Slice 02's planted bugs: 13 named text that the code no longer has, and have a new place. In all slices 127 of 844 still name text
  that isn't there or stands twice (28 and 7 wrong specs, 3 and 1 wrong cores, 88 wrong shells).

```
macos conform:       26,669 cases, 26,604 pass, 7 refused as agreed, 58 fail
macos errors:        of 1,696 in the groups that the last change can reach, 1,693 the same; `br` panics in the other 3 (DISC-301)
macos warnings:      2,052 of the same groups, all the same
```

The 58: 39 `stats` and `status` cases that count commits by git's own clock (no fixed clock reaches git on macOS), 11 `ready` and
`blocked` cases, and the 8 `dbread_worded_*` (bdr-ps9.2.8). The goldens of the 11 are `br --no-db ready` (`WITHOUT_DATABASE` in
`legacy/oracle.py`), and the gate gave the port no `--no-db`. Run by hand with the same line, `br` and the port agree in all 11.
Decided since: the paragraph above.

12-28 15:xx. **The lab's work since join-115, merged onto main** (fded09a). 467 new cases with their goldens, 173 new error
goldens and 298 new warning goldens, all captured by the tools, and the code that answers them:

- Beside a database: the `status` that `br` writes (`dbwrite_status_*`, 128 cases), tables of other kinds beside `br`'s
  (`dbwrite_tabled_*`), the private snapshot that `br` reads beside a WAL without `-shm` and the checks that it runs on it
  (S40.8, S40.9; `damaged_snapshot_*`), an unmarked database whose pages aren't all used (bdr-ps9.2.11: `store.rt` accounts for
  every page as `br`'s engine does, and refuses where it does; `damaged_unindexed_*`), `sync --status` and `sync --flush-only`
  (S42.2), the reads that `br` answers from the file beside an older schema (S42.9), and rows whose status is a word that `br`'s
  import makes `closed` (S39.11, `dbread_worded_*`).
- Cases of `policy.yaml`: the types that `br` gives its values, and a key given twice (`review_yaml_*`, `trans_dupkey_*`,
  `trans_attr_*`).
- The core: an empty `source_repo` or `agent_context` on a line fails the import as in `br`, and a wisp's isn't checked (S32.10).
- `doctor`: a read that fails, a folder where a file should be, and the file healed beside a database.

Main's side was kept wherever both changed one thing: its `setup.rt` and `yaml.rt` replace the lab's reader of `policy.yaml` and
its refusal of a prefix that `br` picks by chance, so those are dropped. The lab's join of the merged tree (join-136), against the
tree's own goldens and the captures of the new cases:

```
build:               bazel build //...  exit 0
conform:             26,565 passed, 7 refused as agreed, 25 failed, of the 26,597 cases of this cases.tsv
errors:              7,957 cases, 7,921 the same, answered_differ 3: FAIL; 68 vary in br's runs, the port fits 16
warnings:            18,556 cases, 18,554 the same, 2 differ: FAIL; 9 vary in br's runs
```

The committed tree is join-136's, file for file, but for these notes, the comments of `differences.tsv` (the cases step writes
its own), `macos/as_rust.py`, and a tool of the lab's that stays out (`legacy/yamldiff/closure.py`). `cases.tsv`, the three
goldens files and the `Vectors*.antt` equations are the ones that its cases step wrote. The failures, by the full lists of a run
of the same checks on join-136's proved program: main's 20 of the paragraph below, and 8 of the 15 `dbread_worded_*` cases in
conform (2 of them also in warnings), all beside a status such as `done` that `br` wrote itself. In 4 the port refuses with status
7 where `br` answers (`count`, `ready`, `close`, `blocked`). **In the other 4 it answers wrong, and writes:** `update` writes
`closed` where `br` keeps `done` or `resolved`, and `reopen` reopens an issue that `br` skips as already done. Main did that before
these cases came: the lab's refusal of such writes (12-27) was left out of the merge for the other session's `from_row` mark, and
the mark doesn't reach these writes. bdr-ps9.2.8, next.

12-28 14:3x. **Main builds again.** The sweep of 13:00 (a81c493, e73b79f) committed `mod capacity;` and the files that the
paragraphs below found missing, and main still didn't build. The lab's joins of e73b79f found five faults, one stage at a time
(join-130 to join-134); `rustc` builds of the same tree saw none of them:

- `capacity.rt`: `Limit` and `Book` had no `#[derive(Drop)]` (32 errors, with the next one).
- `setting.rt`: `at_start`'s closure, `L: Fn() -> T`, could be neither dropped nor called. It is
  `L: Fn() -> T + Unconditional + Drop` now: with `+ Drop` alone each call owed the closure's `requires` (join-133). No caller's
  closure has one. `macos/as_rust.py` drops `+ Unconditional` for `rustc`, as it drops `+ Drop`.
- `write.rt`: the static `KEPT` held the `File`s of the locks taken, and a static can't hold a type with ghost parameters. It
  holds their device and inode, and `keep` leaves its copy of the file open with `mem::forget`, so the lock stays taken until the
  process ends, as before. `is_kept` compares the same two numbers that it compared.
- `lib.rt`: `diagnose_create` passed `max_len` to `issue_create_sized`, whose `requires` is `max_size < 255`, where the code
  beside it already used `safe_max_len`. Both calls use `safe_max_len` now.
- `proofs/Invariants.antt`: `create.is_any_lost` takes `dry` since its last change, and the loop invariant of `create-is_any_lost`
  didn't.

The lab's join of e73b79f with these five (join-135), against the tree's own goldens:

```
build:               bazel build //...  exit 0
conform:             26,106 passed, 7 refused as agreed, 17 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,748 the same, answered_differ 3: FAIL; 68 vary in br's runs, the port fits 16
warnings:            18,262 cases, 18,262 the same: PASS; 9 vary in br's runs
```

join-128 (the paragraph below) had 8 failed and answered_differ 0. The failures that are new since: 11 cases of `setup ready`
and its relatives (`setup_ready_link_file_dead`, `setup_ready_link_lock`, `setup_ready_mode_folder_read`,
`setup_ready_mode_folder_read_no_file`, `setupr_ready_ro_json`, `setupr_ready_ro_text`, `setupr_ready_ro_no_file`,
`setupr_blocked_ro_json`, `setupr_ready_lock_read`, `setupr_ready_lock_folder`, `setupr_ready_link_text`), and the 3 errors that
answer otherwise, `add_setup_mode_folder_none`, `setup_list_mode_folder_none` and `setup_show_mode_folder_none`. They come with
main's work on the routed commands since join-126 (bdr-ps9.3.1), not with these five: a `rustc` build of e73b79f without them,
through the same three checks and goldens, fails the same 20 cases and no other. Main is not green until they pass.

12-28 02:2x, `blocked --detailed` through the index (bdr-ps9.2.7). Main still doesn't build (the next paragraph), so this was
joined on the last tree that builds, join-126's (12ffcaf with `fast::position_in` and the 64 KiB), with this one change.
`blocked --detailed` looked up each blocker's issue with `graph::position`, a search from the front, for each blocker of each row,
and `--wrap` did it once more to measure the titles. `saidlist.rt`'s `push_blocked_details` and `can_wrap_blockers`, and the four
functions between them and `blocked_text_of`, take the index of `fast::index_of`, which `blocked_text_of` builds once. They look
up through `fast::position_in`, under the same `ensures`. No hand answer changed. The lab's join of it (join-128), against
join-126's goldens:

```
build:               bazel build //...  exit 0
conform:             26,113 passed, 9 refused as agreed, 8 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,740 the same, answered_differ 0: PASS; 68 vary in br's runs, the port fits 16
warnings:            18,258 cases, 18,250 the same, 8 differ
```

Each number is join-126's, with the same unclear names and the same 8 warnings. By callgrind, on 10,000 issues with 50,000 links
beside `br`'s database, `rustc` builds of that tree before and after (opt-level 3): `blocked --detailed --wrap --limit 0` took
73.3 billion instructions before and 65.1 after, and `blocked_text_of` itself 10.1 billion and 0.09. The output was the same. The
times of that run say nothing: the host's load was 51 to 69. The large check of join-126's proved program on 100,000 issues, `br`
in the same run: `blocked --detailed --limit 0` took 49.0 s where `br` took 8.5, and with `--wrap` 95.8 s where `br` took 13.0.
That is maintenance until the large check runs again with this program.

12-28 01:0x. **Main doesn't build since 94a7597.** At 00:30 an automatic sweep committed, as four commits (3a19418, 08fcb36,
c992f39, 94a7597), 30 files of the shell, the core and the lists that another session had not committed, and left out others
that they need: `shell/src/lib.rt` (`mod capacity;`), `setup.rt` (`issues_file`, `policy_file`, `plain_capacity`), `setting.rt`
(`settings_here`, `begun_beside`), `doctordb.rt` (`report_no_tracker`), `changing.rt` and more. The lab's join of a `git archive`
of 2971099 (join-127): cases and spec exit 0, then `bazel build //...` exit 1, "nothing named `capacity` is in scope". A `rustc`
build of the same tree gives 39 errors, all of that kind. The paragraph below was written for 2971099 as if its tree were 12ffcaf
with the one change: its gates hold for that tree (12ffcaf with `fast::position_in` and the 64 KiB), not for 2971099's.

12-28 00:4x, the tree of 2971099 as joined (join-126): 12ffcaf, with two changes to the core (bdr-ps9.2.7, bdr-ps9.4.1):

- `dep tree` and `graph` found each dependency's target with `graph::position`, a search from the front, for every dependency
  of every issue: dependencies times issues. `fast::position_in` looks it up in the index of `fast::index_of`, with the
  `ensures` of `position` and its own answer, `fast-position_in-returns` (the lookup of `fast::links`, with `place-position`).
  `tree.rt`'s `add_down_neighbors`, `push_blocking_arcs_of` and `push_active_bonds_arcs` take it, and their callers build
  the index once.
- A read gives a thread each 64 KiB of the file, where it gave each 1 MiB: at 1 MiB a file of 10,000 issues (3 to 10 MB)
  got 3 to 10 threads of 64. The lab's tree has had this since 12-27, and main hadn't. No contract names the number.

The lab's join of a `git archive` of it against join-125's goldens (join-126):

```
build:               bazel build //...  exit 0
conform:             26,113 passed, 9 refused as agreed, 8 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,740 the same, answered_differ 0: PASS; 68 vary in br's runs, the port fits 16
warnings:            18,258 cases, 18,250 the same, 8 differ
```

Each number is join-125's, with the same 23 unclear names and the same 8 warnings. The time on 10,000 issues with 50,000 links
and 200,000 comments beside `br`'s database, each command twice in turns, while the host ran at a load of 55 to 69 on 64
processors. The proved programs of join-125 and join-126: `dep tree --json` 4.4 to 5.5 s before, 3.2 to 4.2 after. `list`, `show`,
`ready` and `count` moved within the noise: the same program differed by up to a second between rounds, in either direction. By
`rustc` builds of the lab's tree with and without the index (opt-level 3): `dep tree` 5.2 s before, 3.4 after, as long as
`list`; `graph ISSUE` 11.5 and 9.7; `graph --all` 11.0 and 9.5. Outputs were the same in every pair. That is maintenance, not a
win. The shell's `fast::read` of 12ffcaf, timed at 100,000 issues the same way: `update --status in_progress` 720.7 s before and
434.0 after, the same output, and the same file but for the write's own time (`br` took 10.4 s in the large check).

What is still quadratic or worse, by callgrind at 3,000 and 10,000 issues (each function's own instructions): `graph`'s
`scc_reps` runs two passes to a fixed point over all arcs for each issue (43% of `graph ISSUE` at 10,000); `epic status`
counts each epic's children through all issues (25%); `blocked --detailed` 9%; `stats` 2%. Each needs a new proof.

12-28 00:1x, the tree of 12ffcaf: e115aba, with the shell's 37 calls of the core's `issues::read` taking `fast::read`, under
the same `ensures` (`twin.read 1 [] [] text.now`, `specs.Issues` in both). `issues::read` checks each issue against all before
it, a loop (n²/2 comparisons for each read of the file); `fast::read` keeps the ids in a set. A write calls it at least once
(`meant_ids`), `create --file` and the markdown import several times (bdr-ps9.2.7). The lab's join of a `git archive` of it
against join-124's goldens (join-125):

```
build:               bazel build //...  exit 0
conform:             26,113 passed, 9 refused as agreed, 8 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,740 the same, answered_differ 0: PASS; 68 vary in br's runs, the port fits 16
warnings:            18,258 cases, 18,250 the same, 8 differ
```

Each number is join-124's, with the same 23 unclear names in conform and the same 8 warnings (the `db_*_aged_damaged` of below).

The time, by `rustc` builds of the lab's tree with and without the change (opt-level 3), each write on a copy of its own, on
10,000 issues with 50,000 links and 200,000 comments beside `br`'s database: `update --status in_progress` 38.4 s before, 33.4
after; `comments add` 27.2 and 25.8; `close --force` 36.7 and 33.7; `update --priority` 13.0 and 12.4; the same status and
lines in each. That is maintenance, not a win: `br` hasn't run beside the new program, and took 0.5 to 4 s there.

12-27 23:1x, the tree of e115aba: 991a3f2, with `ready` and `blocked` taking the core's indexed `fast::all_links` in the three
modules that still took `graph::all_links`, which looks each link's target up through all issues (`edge_misc.rt`'s
`local_blockers`, which a read beside `br`'s database calls, and the pages of `setup_more.rt` and `sifting.rt`; bdr-ps9.2.7). The
two carry the same `ensures`. 991a3f2's code has a918dd2's cold work too (`shell/src/yaml.rt`, the change of
`shell/src/examining.rt`), which no join had built. The lab's join of a `git archive` of it against join-122's goldens (join-124):

```
build:               bazel build //...  exit 0
conform:             26,113 passed, 9 refused as agreed, 8 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,740 the same, answered_differ 0: PASS; 68 vary in br's runs, the port fits 16
warnings:            18,258 cases, 18,250 the same, 8 differ
```

Each number is join-122's, and what fails is what fails there (below). The time, by a `rustc` build of the lab's tree with and
without the change (opt-level 3), on 10,000 issues with 50,000 links beside `br`'s database: `ready --json` 5.5 s before, 3.6 to
4.0 after; `blocked --json` 5.4 to 6.1 before, 3.6 to 3.8 after; `list --json` 3.5 both; the outputs the same. That is
maintenance, not a win: `br` hasn't run beside the new program. Beside the old one, at 100,000 issues, `ready` and `blocked` took
48 to 56 s, `list` 5 to 7, and `br` 1.1 to 1.6 (`large_check`, bdr-ps9.2.7).

12-27 19:1x, the tree of 3e7f0db itself (main at 18:39: the refactor of 17:31, the store and doctor commits of 17:48, and the three
fixes of 7da77c0, 4b9b8b0 and 3e7f0db), by the lab's join of a `git archive` of it against the lab's goldens (join-122):

```
build:               bazel build //...  exit 0
conform:             26,113 passed, 9 refused as agreed, 8 failed, of the 26,130 cases of this cases.tsv
errors:              7,784 cases, 7,740 the same, answered_differ 0: PASS; 68 vary in br's runs, the port fits 16 (12-27 20:4x)
warnings:            18,258 cases, 18,250 the same, 8 differ
aged_check.py:       129 real trackers, 9,254 questions, 79 answered otherwise, standard error the same in all (12-27 20:01)
```

The aged run's 79: 77 on the one tracker of DISC-022 and 2 searches with `--format` that the check doesn't classify; 961 searches
are DISC-017's. The run used the `aged_check.py` and `corpus_check.py` that come in with this paragraph: their DISC-017 check also
runs `br`'s query on the file's records where `br` warns that it reads the file instead of its database.

`store_check.py`, 12-27 20:2x, on 5 of the 151 real databases: a full run keeps copies of about 23 GB, and the pool has 15 GB free.
With the `store_check.py` that comes in with this paragraph, 3e7f0db's proved program (join-122) answers 7 questions otherwise,
all on one tracker beside a WAL without its `-shm`: 6 writes with `--no-db`, where `br` says `Sync conflict: Private recovery
changed database payload …` and the port `Database error: unable to open database file` (status 6 both), and one `sync --status`,
where the port says `database is busy (recovery in progress)` (status 2 against `br`'s 6). It also refuses 2 `sync --status` that
`br` answers. The lab's tree of join-123 answers all of them as `br` (exit 0); its change to `shell/src/conflict.rt` is the fix,
and it waits with the rest of that tree.

The check itself. Main's version counted as READER WRONG each answer where the port answers and the rule of S13.3.9 says refuse:
26 lines on these 5 trackers, in each of which the port's answer is `br`'s byte for byte. S39.6 and S42.9 have the port answer
there, so the rule is out of date there, not the port. It lists such lines apart now, and a READER WRONG needs an answer that
differs from `br`'s. It also masks the random name of `br`'s private snapshot (`/tmp/.tmp` and 6 letters, `/snapshot.db`), which
differs between two runs of `br` itself, sorts the ids of DISC-303, and asks the file where `br` says that it reads the file:
there a search that it had called RULE WRONG is DISC-017's.

What fails: in conform, 6 `setting_cfg_path_*` and `envfmt_cfg_path_toon`, from a user config file of the build host's own (not
the port's), and `revdoc_fix_bad_cfg_json` and `revdoc_fix_bad_meta_json`, which the port now answers where DISC-069 agreed a
refusal (the second byte for byte as `br`; the first differs in the YAML error of `metadata`). The warnings' 8: db_{blocked,count,
list,list_later,ready,search,show,stats}_aged_damaged, from the doctor commit's reader (bdr-ps9.2.9 has the cause and a tested fix).

The errors and warnings lines are the repository's `legacy/errors_gate.py`'s, run in join-122's folder at 20:4x. The lab's join had
run an older copy of the gate, which said errors 7,514 the same and answered_differ 226. That copy gives the port none of the
`--no-db` that the oracle gives `br` for `ready` and `blocked` (`legacy/oracle.py`, `WITHOUT_DATABASE`), and it doesn't compare the
cases that vary. The repository's gate does both (`for_the_port`, since 4e4b91c), with no change to `legacy/oracle.py`. So no
`--repin` is needed, though this paragraph said one was at 19:1x. The lab's tree of join-123 with its own gate, which is this one
with two masks more (the random name of `br`'s private snapshot, and how long its engine's one-time pass took): errors 7,957 cases,
7,914 the same, answered_differ 0, PASS; warnings 18,556 cases, 18,554 the same, 2 differ: `dbread_worded_done_close` and
`_count`, lab cases of the DISC-022 extension that waits for the owner.

12-27 18:0x, the spec alone on the tree of this commit (the commits of 17:31 that record the shell's refactor, and two fixes): `antt`
refused it, since `beads_rattle/src/lib.rt` has `lost` in `Edge` and `Bond` and `ephemeral` in `Issue`, and `alone/types.antt` had
not, and `specs/Examining.antt` wrote `none` for `None` in `repair_report`. With both fixed:

```
vectors.py:          4481 vectors; pending: 0; changed since they were captured: none
check-spec:          ADMITTED, 154 modules, 17665 declarations, 0 refused
```

No build, conform or errors gate has run on this tree yet; those below are older.

12-27 18:2x, two lines that `rustc` takes and Rattle refuses, mended: `.map(<[u8]>::to_vec)` in `shell/src/sqlwrite.rt` ("this has
no size, so it has to be behind a reference") and `at.seconds as i64` in `shell/src/mutate.rt` (a cast goal that nothing proves; now
`i64::try_from(…).unwrap_or(i64::MAX)`, the same number for every clock before 2^63 seconds). The lab's join of the tree of 17:47
(HEAD 7da77c0 with the four files then uncommitted) and the lab's own changes, with these two:

```
build:               bazel build //...  exit 0
```

That is a proof for that joined tree, not for this commit's. Its conform and errors gates are in the lab's notes. `ubs` has no
scanner for `.rt` files: on these two it exits 3 and checks nothing, so the message of 4b9b8b0 ("ubs: as the two files were") says
more than was done.

Phase: after join-96, at phase 4: **the program for macOS, and what a write does to `br`'s database** (2026-12-26). Of 26,130 cases,
26,119 are answered as `br` answers them and 11 are refused as agreed. Four faults of the port's writes are gone, which no golden showed,
since the goldens leave the database out (DISC-018):

1. The history. `br` keeps a row in `events` for each change, and the port wrote none. It writes them now (`shell/src/events.rt`, S12.13).
2. A stop in the middle of a write could leave a database that `br` found malformed at its next write. The order of the steps is
   another one now (`put_in_place`, S12.14), and the engine's record of the file's inode is written with it, so `br doctor` finds nothing
   wrong right after a write.
3. The port knew nothing of the lock that `br` holds while a database is open (`shell/src/lease.rt`). It takes it now, and waits for it.
4. A write dropped indexes that somebody else had made. Plain ones stay and are kept right (`added_entries` in `shell/src/sqlwrite.rt`);
   beside one of another form the port refuses, and changes nothing (DISC-308).

And a fifth, found while this was written down: a REAL or a BLOB in a row that a write carries over came back as NULL. `br` keeps it, and so
does the port now. `db_index_check.py` puts such values into each tracker's history, and the program before failed it in 30 pairs. It also
has an index over whole numbers and REALs, whose order the port has to get right to the last bit.

The program for macOS on Apple silicon is compiled from the same `.rt` files by `rustc` (`macos/build.sh`). It is tested, not proved.

Gates, on the build host, on the code of the commit that wrote these lines (`tool/beads` `ed7306ca…2ad0`, `tool/beads.o3`
`c8358148…61db`), in a copy without a `.beads` folder (with this repository's own tracker above the oracle's folder, 10 cases that name a
path below it are unclear):

```
cases:               26130; none new
build:               bazel build --keep_going //...  exit 0, 8 targets
conform (beads):     {"verdict": "PASS", "passed": 26119, "refused_as_agreed": 11, "failed": 0, "unclear": 0, "pending": 0, "cases": 26130}
conform (beads.o3):  the same. The 6 of `config path` pass with an oracle home of this run's own
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7784, "same": 7740, "differ": 44, "answered": 7740,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68, "varying": 68, "varying_fit": 16}
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "PASS", "cases": 18258, "same": 18258, "differ": 0,
                     "answered": 18258, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 9, "varying": 9, "varying_fit": 0}
db_after_check:      15,713 writes: 15,601 leave what br leaves, `events` included; 112 don't: 31 `list --json`, 40 `show`,
                     22 `config list` (DISC-304), 16 `events` (DISC-309), 2 `query list`, 1 the next read
db_crash_check:      Linux: {"commands": 4, "kills": 174, "wrong": 0}, before each write, sync, rename and unlink. macOS:
                     {"commands": 4, "kills": 64, "wrong": 0}, before each rename and unlink
db_index_check:      {"verdict": "PASS", "pairs": 72, "same": 42, "failed alike": 0, "refused": 30, "wrong": 0}, on Linux and on macOS
plant-bugs:          crash-bugs.toml, 3 of 3 CAUGHT on Linux and on macOS, the unchanged copy passes before and after.
                     shell-bugs.toml: the three whose text this work moved, aimed again: 3 CAUGHT, two by conform, and
                     `shell_s319_success_unsaid` by the warnings gate, the only one that sees what it changes
macOS cases:         MACOS_LINE
ubs:                 the six changed Python files: 4 critical, all read and none a fault: a table's name quoted for SQLite, and three
                     programs that the user names on the command line and the script starts
```

**The crash check was hollow on Linux at first.** `strace -e inject=…:when=N` counts each system call by itself, so of eight steps three
were never hit, the last rename among them, and the check said that all was well. `swap_new_before_wal` survived it, and gave it away.
Now a step that was never hit is a failure.

**Open**:
- A status such as `done` or `resolved`, which `update --status` puts into the database as it is, the port reads as `closed`: the core's
  reader does so, as is right for a line of the file, and the database's rows go through it, too. `count` and `list` then answer
  otherwise than `br`, and the port's next write to that issue makes it `closed`. A bug, no agreed difference.
- DISC-306 to DISC-309 are proposals, and nobody has agreed to them.
- 551 planted bugs of all tables have no single place in the code any more. They hadn't before this work, either.
- Beside a table that somebody else made, without a mark of the schema that names it, `br` goes on, and the port ends with 6 in words that
  `br` has for a schema that it can't mend. Nothing is changed. To go on, a write has to carry that table over whole; until then the port
  should refuse with 7. No case has such a table.

Join-96's paragraph, as it was: phase 4. Of 26,130 cases, 26,113 are answered as `br` answers them, 11 are refused as agreed, and the 6 of the
build host's shared home fail as at join-42 (below). Join 96 adds 3 cases to slice 82, a later key line of a map that is a flow
collection (`[a]: x`, `{a}: x`), for the wrong shell that survived join-95 (below). `br` refuses each with serde's words, and the
port as a policy that it doesn't follow (DISC-025).

Gates of join-96, on the build host, on the code of the commit that wrote these lines:

```
cases:               26130; 3 new
check-spec:          ADMITTED, 154 modules, 17651 declarations, 0 refused (the 3 have no equation: the shell decides them)
build:               bazel build //...  exit 0; tool/beads and tool/beads.o3 are join-91's bytes
conform (beads):     {"verdict": "FAIL", "passed": 26113, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26130}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below
errors:              legacy/errors_gate.py check (this commit's): {"verdict": "PASS", "cases": 7784, "same": 7740, "differ": 44,
                     "answered": 7740, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68, "varying": 68,
                     "varying_fit": 16}. The 44: join-95's 41 and the 3 new ones
warnings:            legacy/errors_gate.py check --warnings (this commit's): {"verdict": "PASS", "cases": 18258, "same": 18258,
                     "differ": 0, "answered": 18258, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 9, "varying": 9,
                     "varying_fit": 0}
plant-bugs:          shell_s101_flow_indicator_key with its expect viol_spec_close_flow_key_seq: SURVIVED (787 s), the unchanged copy
                     passes. With a key `[a]` the port still refuses that policy; why is not yet known
ubs:                 slices/82-violations/cases.py 0 critical, 0 warnings
```

Join-95's paragraph, as it was: of 26,127 cases, 26,110 are answered as `br` answers them, 11 are refused as agreed (DISC-115 6,
DISC-069 2, DISC-025 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Joins 93 to 95 change no
code: the programs are join-91's, to the byte. 231 more goldens are equations of the spec: 215 that the lists of four slices had
left to the running program, though their generators could model them, and 16 of 20 new cases. The wrong specs are aimed at
today's spec, and all 691 were planted again at once: 679 were caught, and the 12 others had come to change what their case no
longer reaches (a definition that nothing calls any more, a reader that the file's dates and lines no longer go through). Aimed again,
each is caught. A `show --no-db` with JSON is an equation of `SetupMore.show_no_db`: the generator had written it as a show of the
database, and join 94's spec check refused it.

Gates of join-95, on the build host, on the code of the commit that wrote these lines:

```
cases:               26127; 12 new (20 since join-91)
check-spec:          ADMITTED, 154 modules, 17651 declarations, 0 refused
build:               bazel build //...  exit 0; tool/beads and tool/beads.o3 are join-91's bytes (14c169ee…38a8, c34597a8…406e)
conform (beads):     {"verdict": "FAIL", "passed": 26110, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26127}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below
errors:              legacy/errors_gate.py check (this commit's): {"verdict": "PASS", "cases": 7781, "same": 7740, "differ": 41,
                     "answered": 7740, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68, "varying": 68,
                     "varying_fit": 16}. Each case that the port prints the same is named in a slice's errors.txt now (7 new ones, of
                     slices 45, 46 and 49). The 41: join-87's 39, and slice 82's viol_spec_close_flow_below_if_text and _all_text, a
                     gate written as a flow map, which the port refuses in its own words as a policy that it doesn't follow (DISC-025)
warnings:            legacy/errors_gate.py check --warnings (this commit's): {"verdict": "PASS", "cases": 18258, "same": 18258,
                     "differ": 0, "answered": 18258, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 9, "varying": 9,
                     "varying_fit": 0}; none of the 9 that vary fits: br's --verbose log (DISC-305, proposed)
plant-bugs:          all 691 wrong specs at once, on join-93's spec (the same files as this join's but Vectors.antt), three parts:
                     679 CAUGHT, the unchanged copy passes. Of the 12 others, 6 changed a definition that nothing calls any more
                     (Update.lowered_all, Create.is_creation_refused, Checklist.is_odd and is_any_odd), 5 the reader of the options'
                     dates or of a dependency's metadata, which the file's dates and lines no longer reach (slice 27 gave them their own),
                     and 1 Show.all_lowered, which only show --no-db calls, with no case of capitals. Each is aimed again: 8 CAUGHT on
                     join-93's spec, and 4 on this join's, with its new cases. Wrong shells, on join-93's programs (these bytes): join-90's
                     5 of S13.3.9.4, join-91's 5 of S54.1 and S59.5, and 2 of S101 aimed at new cases: 10 CAUGHT.
                     shell_s13394_unread_schema_unasked failed on other cases than its own, and is aimed at them: CAUGHT.
                     shell_s101_flow_indicator_key (a key may begin with `{` or `[`) SURVIVED, and again on this join with slice 82's 3
                     new cases for it: a line below its key that begins with `{` or `[`, as theirs do, is read whole as a flow value and
                     never comes to this reader. A later key line of a map does (`[a]: x` after `strict: false`): the next join's cases
ubs:                 vectors.py 2 critical, 15 warnings, the same as join-91's copy (the 2: line 643 runs each slice's own generator
                     with exec); slices/82-violations/cases.py 0 critical, 0 warnings; cases.py (alone, UBS_MODULE_TIMEOUT=3000)
                     2 critical, 5 warnings, join-90's: line 4399 runs each slice's cases.py with exec, and 5 json.loads of the
                     generator's own files. Its taint and SQL analyses ran out of their budgets on the file (ubs says partial)
```

Join-91's paragraph, as it was: join 91 changes two
error messages, and the errors gate. Where `doctor --selftest` can't make its throwaway folder (`--selftest-dir`, or the temporary
folder: missing, a file, a folder it can't write), the port says `br`'s error with status 4, where it said another with 7 (S54.1, whose
text said 7 as well); `sync --migrate-source-repo-path --apply` with a plan's token that doesn't match says `br`'s `Sync conflict`
with status 6 (S59.5). Both are cases that vary between `br`'s runs (a random folder, a token of the file's time), which no gate had
compared: `legacy/errors_gate.py` now compares each such case with the template of `br`'s runs, a word of letters and digits being
one token, and fails where a case that a slice names doesn't fit.

Gates of join-91, on the build host, on the code of the commit that wrote these lines:

```
cases:               26107; none new
check-spec:          ADMITTED, 154 modules, 17420 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 26090, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26107}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below
errors:              legacy/errors_gate.py check (this commit's): {"verdict": "PASS", "cases": 7770, "same": 7731, "differ": 39,
                     "answered": 7731, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68, "varying": 68,
                     "varying_fit": 16}. The 39 of join-87. The 16 that fit are named in the slices' errors.txt: the 12 of --selftest
                     (rare_doc_selftest_*), syncr_mig_apply_wrong, _json, revsync_mig_apply_missing_jsonl, revshow_id_nodb_ambig. Of the
                     other 52, 45 lack the end of br's recovery message (DISC-115), and 7 answer otherwise than br
warnings:            legacy/errors_gate.py check --warnings (this commit's): {"verdict": "PASS", "cases": 18249, "same": 18249,
                     "differ": 0, "answered": 18249, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 9, "varying": 9,
                     "varying_fit": 0}; none of the 9 that vary fits: br's --verbose log (DISC-305, proposed)
plant-bugs:          join-89's 44 wrong shells of S101 and S31.9 that join-88's runs had left unsettled, on join-89's programs: 44
                     CAUGHT, none survived, the unchanged copy passes (three parts of 15, 15 and 14). This join's 5 new ones, of S54.1
                     and S59.5, are planted with the next join's: each is caught only where its case is compared, by the varying fit
ubs:                 legacy/errors_gate.py 0 critical, 8 warnings: json.loads without a try, all on the gate's own files (join-90's
                     copy has 6; the 2 new read errors-varying.tsv, which the gate's capture writes)
```

Join-90's paragraph, as it was: join 90 is in S13.3.9.4:
where a read-only command opens an older database whose heal `br`'s audit refuses, or fails at a table it can't open (a page of
`issues` that is zeros, a table rooted on a page of the schema), `br` warns and reads `issues.jsonl` instead, and the port did that
only where its reader of the whole database could read it, so it said the engine's error with status 2. Now it asks as `br` does,
in `br`'s order: the header, the engine's own recovery of the WAL's index (which fails as a write says it, before any heal), the
schema, then the tables. The 4 cases of the warnings gate that differed are the same now, and 12 cases more ask `ready`, `blocked`,
`show`, `search`, `count` and `stats` there. Slice 82 has 4 cases more, of a flow mapping below a top-level key.

Gates of join-90, on the build host, on the code of the commit that wrote these lines:

```
cases:               26107; 16 new: 4 of slice 82 (viol_spec_flow_below_then_top, viol_spec_close_flow_below, _strict,
                     viol_spec_gate_list_flow_below) and 12 of the root's, db_{ready,blocked,show,search,count,stats}_aged_
                     {damaged,schema_root_in_schema}
check-spec:          ADMITTED, 154 modules, 17420 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 26090, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26107}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7770, "same": 7731, "differ": 39, "answered": 7730,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 39 of join-87. The one same that no
                     list names, viol_spec_close_flow_below_strict, is listed for the next join
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "PASS", "cases": 18249, "same": 18249, "differ": 0,
                     "answered": 18249, "answered_differ": 0, "answered_not_captured": 0, "not_captured": 9}: db_list_aged_damaged,
                     _schema_root_in_schema and their _later, join-89's 4, are the same
the varying cases:   68 errors and 9 warnings whose three runs of br differed, so that no gate compared them (not_captured).
                     Compared with br's two answers on this code, what both hold as it is and each place where they differ as a gap:
                     1 error fits, 22 have another status than br's, 45 lack the end of br's recovery message (DISC-115), and none
                     of the 9 warnings fits: br's --verbose log (DISC-305, proposed). The next join compares them in the gate
plant-bugs:          join-89's 44 bugs of S101 and S31.9 that join-88's runs left unsettled: those whose runs have ended are each
                     CAUGHT, and the rest still run (the next commit has the result)
ubs:                 the changed Python: slices/82-violations/cases.py 0 critical, 0 warnings; cases.py (alone, with
                     UBS_MODULE_TIMEOUT=3000, as its scan takes some 15 minutes) 2 critical, 5 warnings, all there before this join
                     (its 8 new lines call neither): the `exec` with which it runs each slice's cases.py, counted by two rules, and
                     `json.loads` without a try on the lab's own files
```

Join-89's paragraph, as it was: join 89 adds cases that decide what three wrong shells of S101 had passed (a skipped issue's gates, which needs a database whose gate has
a result for an issue that another blocks: the new kind `rich_held`; a same-status comment with a later issue that fails a gate, in
either order), and it lists in the slices' errors.txt the 518 error cases that the port already answered as `br` does and that no list
named, so that the errors gate fails where their words change. Before, it failed only on 7,210 of the 7,726 that were the same.

Gates of join-89, on the build host, on the code of the commit that wrote these lines:

```
cases:               26091; 16 new: 4 of slice 82 (viol_bypass_skip_held, _results, viol_comment_same_then_gate, _gate_then_same)
                     and 12 that the root cases make of each kind of database, of the new kind rich_held
check-spec:          ADMITTED, 154 modules, 17420 declarations, 0 refused
build:               bazel build //...  exit 0; the programs are join-88's, byte for byte
conform (beads):     {"verdict": "FAIL", "passed": 26074, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26091}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7768, "same": 7729, "differ": 39, "answered": 7728,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 39 of join-87. Answered: 7,728 of the
                     7,729 the same (join-88: 7,210 of 7,726); the one left, add_db_rich_held_missing, is listed for the next join
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18235, "same": 18231, "differ": 4,
                     "answered": 18235, "answered_differ": 4, "answered_not_captured": 0, "not_captured": 9}. The 4 of join-88
plant-bugs:          see join-88's line; the 44 bugs of S101 and S31.9 that its runs left unsettled are planted again on this code,
                     each part in a Bazel output base of its own (the next commit has the result)
ubs:                 the changed Python, slices/82-violations/cases.py and legacy/databases/make.py: 1 critical, 1 warning, both
                     in make.py and both there before this join: it runs `br`, the original that its command line names (a "command
                     injection"), and it reads one of its own JSON files without a try
databases.json:      make.py's new kind rich_held; the 193 kinds before it unchanged, byte for byte
```

Join-88's paragraph, as it was: join 88 is in slice 11
(S31.9): what `create --file` says on standard error, in `br`'s order, where the port had said nothing on an answer: each item that
it doesn't make and why, each label that it skips, each parent and dependency that Phase 2 can't wire (ambiguous, unresolved, the
issue itself); and on a failure (status 5) its Phase 1 lines and the lookup's own error for an unresolved dependency, where the port
had said other words and a line that `br` never prints. The warnings gate's differences go from 9 to 4.

Gates of join-88, on the build host, on the code of the commit that wrote these lines:

```
cases:               26075; 18 new, all of slice 11 (altered_create_file_*)
check-spec:          ADMITTED, 154 modules, 17420 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 26058, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26075}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     11, those of join-85
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7765, "same": 7726, "differ": 39, "answered": 7210,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 39 of join-87. Slice 47's errors.txt
                     names 4 more of `create --file` (status 5), all the same. Of the 7,726 the same, 516 are in no errors.txt, so
                     that a change of their words would pass: 16 of S101.11's order and 500 of 18 other slices (the review slices
                     above all). The next join lists them
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18222, "same": 18218, "differ": 4,
                     "answered": 18222, "answered_differ": 4, "answered_not_captured": 0, "not_captured": 9}. The 4 heals of a
                     damaged older schema (db_list_aged_damaged and _later, db_list_aged_schema_root_in_schema and _later); the 5 of
                     `create --file` of join-87 are the same now
plant-bugs:          wrong shells, each with the gates' check in a copy (bwrap hides the stray config from `config path`'s 6 cases;
                     with --only, the warnings gate on the bug's case too). 15 of S31.9 and one of S101 aimed again, on join-88's
                     code: 8 planted, all caught; the other 8 not: their part's unchanged copy failed, because it built in the same
                     Bazel output base as another plant's copy at the same time (wrapped/bazel gives a copy one of four bases by the
                     checksum of its path), and read that copy's program. 50 of S101 on join-87's code: 15 planted alone in their
                     base, 11 caught, 4 survived: shell_s101_bypass_names_skipped_issue (a skipped issue's gates; its case,
                     viol_bypass_skip_held, comes with the next join), shell_s101_flow_line_as_block_key,
                     shell_s101_order_status_first and shell_s101_order_duplicate_after_rules (the order cases were in no errors.txt,
                     above). The other 35 shared a base with another part, and count for nothing: they are planted again
ubs:                 the changed Python: slices/11-change-options/cases.py 0 critical, 0 warnings
probes:              on a trial program of join-88's code (the same .rt, specs and BUILD files): the 70 altered_create_file_ cases,
                     br's standard error captured on each: warnings 52 of 52 the same, errors 18 of 18 (join-87's program: 34 of 51
                     and 14 of 18); conform on join-87's cases 26,040 and 11 agreed, the 6 above; errors PASS, 7,722 of 7,761
```

Join-87's paragraph, as it was: join 87 is in slice 82
(S101.10, S101.11): where `br`'s serde can't read `workflow.gates`, its words at the place where it puts them, where the port had
refused; a flow map or list on the line below its key, which `br` reads, and where the port's check of the policy's lines had said
an error of its own (a wrong answer since that check was written); and `update`'s own checks before the store's rules, in `br`'s
order, where the port had said a violation first. Join 86, the same tree without the order fix, passed the same gates and was not
published apart.

Gates of join-87, on the build host, on the code of the commit that wrote these lines:

```
cases:               26057; 95 new, all of slice 82
check-spec:          ADMITTED, 154 modules, 17402 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 26040, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 26057}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     11, those of join-85
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7761, "same": 7722, "differ": 39, "answered": 7206,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62, and 5 refusals of
                     slice 82 (DISC-025): viol_field_int_key, and 4 policies in flow form whose text doesn't say what `br`'s serde
                     makes of a value (viol_spec_flow_below_num, viol_spec_flow_trans_min_quoted, viol_spec_flow_trans_num,
                     viol_spec_flow_trans_priority_quoted). Slice 82's errors.txt names 61 more, all the same
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18208, "same": 18199, "differ": 9,
                     "answered": 18208, "answered_differ": 9, "answered_not_captured": 0, "not_captured": 9}. The 9 as at join-81
plant-bugs:          slice 82's 17 wrong specs, all caught (join-85). 50 wrong shells for S101 to S101.11 are in shell-bugs.toml, not
                     yet planted: the check of a wrong shell needs an unchanged copy that passes all cases, and the 6 above fail
ubs:                 the changed Python: slices/82-violations/cases.py 0 critical, 0 warnings; policy_diff.py 2 critical, as at
                     join-84 (it runs the program named on its command line, without a shell), 0 warnings
probes:              on a trial program of join-87's code (the same .rt, specs and BUILD files): 128 shapes of `gates`, each through
                     both programs: 92 the same, 36 refused, 0 answered otherwise; the probe found join-85's wrong answer for a flow
                     map below its key. 20 pairs of an error of `update` and a violation (order_both.py): 20 the same, join-85 3 of 12
random policies:     policy_diff.py, seed 861, on the same trial program: 2,000 cases, 1,995 the same, 0 refused, 0 answered otherwise;
                     the 5 others are partial closes, in which each program stores its own run's closed_at (PARITY.md)
random files:        on join-87's beads.o3, through legacy/oracle_port.py, the seeds of join-72: reads (343) 2,500, writes of all
                     kinds (342) 4,000, `update` of labels and checklists (341) 4,000, `dep add` (351) 3,000, `dep remove` (352)
                     1,500, `reopen` (353) 1,000: all PASS, 0 differ, 0 refused
merged files:        merge_check.py on join-87's beads.o3, seeds 61 and 62, 500 pairs each: both PASS, no answer differs,
                     could_answer empty; only the port refuses in 9 pairs (4 and 5), as on join-72 (DISC-022)
reads after writes:  legacy/db_after_check.py on join-87's program, all 15,661 writes of the cases: 15,564 the same, 97 not (36
                     the next `list --json`, 25 `show a-1`, 17 `show`, 16 `config list`, 2 `query list`, 1 the count of reads):
                     42 refused after br's write and answered after the port's, 5 the other way, 17 other ids, 5 DISC-304, 28
                     content. All 97 pass their cases (the same files); only br writes the database (DISC-022). join-62: 192 of
                     15,273
real trackers:       the aged check (aged_check.py) on join-87's beads.o3: 129 trackers, 9,255 questions, 79 answered otherwise, as
                     on join-85: 77 on one tracker whose state `br`'s first read changes, which a port that writes no database
                     can't follow (PARITY.md, "Aged trackers"), all refused by the port; and 2 searches as text on another, whose
                     JSON the DISC-017 check couldn't compare. 925 DISC-017 searches counted apart. Standard error differs in none
                     of the others
```

What join 87 answers (slices/82-violations/SPEC.md): S101.10, `failed to parse PATH: workflow.gates.KEY.require_all: WORDS at line
L column C` and its kin, for a gate that is neither a name nor a map, a `min_reviewers` that is no plain integer or is too large,
a map without it (named by its least key in byte order) or an empty one, and an item of `require_if` or `priority` that `br` can't
read; L and C those of the list's start for `require_all`, of the item for `require_if` and `priority`. Where the text doesn't say
what `br`'s serde makes of a value, the port refuses. S101.11, `update`: an id that isn't there, `--if-unchanged`, a priority or a
date it can't read, a status that `workflow.statuses` lacks or a move that `workflow.transitions` refuses, a label it refuses, a
parent that isn't there, a blocked issue to start, and a duplicate id, each before a violation of the store's rules, which then
come issue by issue in the order of the ids.

The version before this one, kept as it was:

Phase: join-85, at phase 4. Of 25,962 cases, 25,945 are answered as `br` answers them, 11 are refused as agreed (DISC-115 6,
DISC-069 2, DISC-025 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Join 85 is in slice 82
(S101.9): where `br`'s serde can't read `workflow.required_fields`, its words, with the line and the column of the node that
fails, where the port had refused in its own words. And a database of version 13 to 18 that `br`'s reviewed migration surely
refuses: `br` audits it against the file and reads, where the port had refused the tracker whole (DISC-022).

Gates of join-85, on the build host, on the code of the commit that wrote these lines:

```
cases:               25962; 38 new, all of slice 82
check-spec:          ADMITTED, 154 modules, 17402 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25945, "refused_as_agreed": 11, "failed": 6, "unclear": 0, "pending": 0, "cases": 25962}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     11 (DISC-115 6, DISC-069 2, DISC-025 2, DISC-022 1). New: viol_field_int_key_good, a key that isn't text
                     in `required_fields` (`1:`), which `br` keeps as "1" and the port's reader leaves out; the port refuses it,
                     where before it passed over the rule (and wrote, where `br` failed, in viol_field_int_key)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7684, "same": 7648, "differ": 36, "answered": 7146,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62, and two refusals of
                     slice 82: viol_field_after_gates (a fault of `gates` above `required_fields`, S101.10) and viol_field_int_key.
                     trans_req_bad_field is the same now; so are the 82 that slice 82's errors.txt names
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18190, "same": 18181, "differ": 9,
                     "answered": 18190, "answered_differ": 9, "answered_not_captured": 0, "not_captured": 9}. The 9 as at join-81
plant-bugs:          slice 82's 17 wrong specs, all caught. 23 wrong shells for S101 and S101.9 are in shell-bugs.toml, not yet
                     planted: the check of a wrong shell needs an unchanged copy that passes all cases, and the 6 above fail
ubs:                 the changed Python (slices/82-violations/cases.py): 0 critical, 0 warnings
real trackers:       the aged check (aged_check.py) on a trial program with join-85's reviewed migration (not S101.9's words): 129
                     trackers, 9,255 questions, 79 answered otherwise: 77 on the one tracker that the port refuses whole, and 2
                     searches as text on another, whose JSON the DISC-017 check couldn't compare; 924 searches where `br`'s engine
                     misses what its own query finds by SQLite (DISC-017), counted apart. Join-84's: 236, on 3 trackers
```

What join 85 answers (slices/82-violations/SPEC.md, S101.9): `failed to parse PATH: workflow.required_fields.KEY[N]: WORDS at line
L column C`, `br`'s serde's words for an item that is no field (`unknown variant ...`, with a plain item's text as written and a
quoted one's words, or `invalid type: sequence` for a list), and for a value that is no list (`invalid type: string "TEXT"`,
`boolean`, `integer`, `unit value`, `map`), L and C those of the node's first character, C in characters; the first fault in the
order of the text, also before a fault of `strict`, `gates` or a key at the top on a later line. Probed on 75 shapes of policy: 56
the same, the rest refused (flow forms above the rule, an empty value, a byte order mark, anchors, tags, floats), none answered
otherwise. The probe found `1: [signoff]`, where the port's reader left the key out and wrote, and `br` failed: now refused.

The version before this one, kept as it was:

Phase: join-84, at phase 4. Of 25,924 cases, 25,908 are answered as `br` answers them, 10 are refused as agreed (DISC-115 6,
DISC-069 2, DISC-025 1, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Join 84 is slice 82:
the rules of `required_fields` and the `gates` of `workflow` in `.beads/policy.yaml`, evaluated at each guarded change of status as
`br` evaluates them, with `br`'s violations, and `--bypass-policy` with the gates it names. Before, the port refused every move
that one of them guarded.

Gates of join-84, on the build host, on the code of the commit that wrote these lines:

```
cases:               25924; 81 new, all of slice 82
check-spec:          ADMITTED, 154 modules, 17402 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25908, "refused_as_agreed": 10, "failed": 6, "unclear": 0, "pending": 0, "cases": 25924}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     10 (DISC-115 6, DISC-069 2, DISC-025 1, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7647, "same": 7612, "differ": 35, "answered": 7112,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62, and
                     trans_req_bad_field: a field that `br` can't read in `required_fields`, where `br`'s message names its line and
                     column, and the port's reader of YAML keeps no positions. Slice 82's 49 named in its errors.txt are the same
slice 82, stderr:    its 81 cases with standard error compared: 81 the same. Slice 81's 144: 143, all but trans_dupkey_upd (DISC-025)
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18190, "same": 18181, "differ": 9,
                     "answered": 18190, "answered_differ": 9, "answered_not_captured": 0, "not_captured": 9}. The 9 as at join-81
plant-bugs:          slice 82's 17 wrong specs, all caught; none planted in its new code of the shell
ubs:                 the changed Python: 2 critical (policy_diff.py runs the program named on its command line, without a shell),
                     2 warnings (vectors.py reads its own JSON without a try). By design
real trackers:       the aged check (aged_check.py) on a trial program with the code of join-84: 129 trackers, 9,255 questions,
                     236 answered otherwise, all on the 3 trackers that the port refuses whole (83, 77, 76); 921 searches where
                     `br`'s engine misses what its own query finds by SQLite (DISC-017), counted apart. Join-83's: 262 and 26
```

What slice 82 answers (docs/SPEC.md, S101): each rule of `required_fields` whose `from` and `to` match a move, with
`acceptance_criteria`, `prerequisites` and `transition_comment` checked as `br` checks them, the change's own values before the
issue's; each gate of a move under `strict` (`require_all`, then `require_if` by label and priority; a named gate needs a reported
pass, `min_reviewers` its reviewers), in `br`'s order, with its words, and a refusal where the database holds results of gates
for the issue, which the port doesn't weigh against the issue's revision (DISC-025); the violations together, as `br` prints
them, and the issues that `close` passes over (not found, closed, an epic with open children, blocked) before the rules; the rules
before capacity; the comment of a move to the same status; `--bypass-policy` with `policy_gates_fired` and `bypass_reason` as `br`
writes them, only for the moves that a rule guards; and `close_policy`'s unchecked acceptance criteria with all of Unicode's white
space (`char::is_whitespace`), where before only ASCII's.

Found on the way, and mended: join-83's `close` checked the graph on every id, where `br` passes over those it doesn't close, and
the gates of `close_policy` (slice 22) did too. `policy_diff.py` now makes 9 issues with acceptance criteria, prerequisites,
labels and priorities, a blocked issue and an epic with a child, gates with `min_reviewers` and `require_if`, and commands with
comments, two ids, `--force` and the fields of `update`: on a trial program of slice 82, 1,988 of 2,000 the same, none answered
otherwise; 8 the port refuses, most a field that `br` can't read in `required_fields` (as above), and 4 that both refuse.

The version before this one, kept as it was:

Phase: join-83, at phase 4. Of 25,843 cases, 25,824 are answered as `br` answers them, 13 are refused as agreed (DISC-115 6,
DISC-025 4, DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Joins 82 and 83 are
slice 81: `workflow.transitions`, `class_transitions`, `entry_routes` and `statuses` of `.beads/policy.yaml`, checked at every
change of status and where an issue is made, as `br`'s store checks them. Before, the port refused `update` and `close` under them,
and let the other commands through unchecked.

Gates of join-83, on the build host, on the code of the commit that wrote these lines:

```
cases:               25843; 144 new, all of slice 81 (128 in join-82, 16 in join-83)
check-spec:          ADMITTED, 153 modules, 17342 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25824, "refused_as_agreed": 13, "failed": 6, "unclear": 0, "pending": 0, "cases": 25843}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     13 (DISC-115 6, DISC-025 4, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7598, "same": 7554, "differ": 44, "answered": 7063,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62, and 10 of slice 81
                     that the port refuses: a move that a gate or a rule of `required_fields` guards
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18155, "same": 18146, "differ": 9,
                     "answered": 18155, "answered_differ": 9, "answered_not_captured": 0, "not_captured": 9}. The 9 as at join-81
plant-bugs:          slice 81's 17 wrong specs, all caught; none planted in its new code of the shell
real trackers:       the aged check not yet run on join-83's program
```

What slice 81 answers (docs/SPEC.md, S100): each change of status under `strict` against the graph (its own key, then `any`, and
the rules of the issue's type), with `br`'s reason word for word; the first status of a new issue against `initial`, unless an entry
route admits it; `statuses` at every change and every new issue. Only the issues that a command moves are checked: `reopen` passes
over one that isn't closed, `undefer` over one that isn't deferred, `defer` and `close` over a closed one or a tombstone, and `defer`
over one deferred already to the same time.

Two random checks against `br`, new in the repository:

- `policy_diff.py`: random policies (`strict`, `statuses`, `transitions`, `class_transitions`, `entry_routes`, `required_fields`,
  `gates`), each with one random command, through both programs. On a trial program before the last fixes, 64 of 4,000 were answered
  otherwise than `br` answers them: `reopen`, `undefer` and `defer` checked issues that `br` passes over, a status with a blank
  (`' in_progress'`) was let through, and a status was said as it was typed (`Triage`, where `br` says `triage`). On join-83's code,
  on two seeds of 4,000 each: none, and 38 and 33 refused, each a move that a gate or `required_fields` guards, or a field that `br`
  can't read in `required_fields`.
- `fuzz_cases.py`: random trackers (2 to 8 issues, with dependencies, labels, comments, dates and checklists) with one random command
  each, through golden-capture and conform: 2,000 of 2,000 the same. A first run had 881 of 1,500 that `br` refused: a label of the
  trackers that `br` doesn't take (`über`), so most cases tested only a refusal. Wrong labels now go only to `label add`.

The version before this one, kept as it was:

Phase: join-81, at phase 4. Of 25,699 cases, 25,684 are answered as `br` answers them, 9 are refused as agreed (DISC-115 6,
DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Joins 79 to 81, by hand, came from
the real trackers asked again on aged copies (PARITY.md, "Aged trackers"): what an older `br` left in a database, which a fresh copy
never shows.

Gates of join-81, on the build host, on the code of the commit that wrote these lines:

```
cases:               25699; 13 new
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25684, "refused_as_agreed": 9, "failed": 6, "unclear": 0, "pending": 0, "cases": 25699}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     9 (DISC-115 6, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7520, "same": 7486, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18093, "same": 18084, "differ": 9,
                     "answered": 18093, "answered_differ": 9, "answered_not_captured": 0, "not_captured": 9}
plant-bugs:          not run on joins 79 to 81; no bug was planted in their new code of the shell
real trackers:       the aged check, on trial programs of these joins' code (below); not yet on join-81's own program
```

What joins 79 to 81 changed, each found by the aged check (`br` and the port asked the same questions of 129 real trackers, each
copied with the database that `br` had left beside it, of every age):

- A date that SQLite's `CURRENT_TIMESTAMP` wrote (`YYYY-MM-DD HH:MM:SS`) is read, and shown as `br` shows it (RFC 3339)
- Three more texts that an older `br` gave its tables (`OWN_ROWS`, now 165)
- `show` answered from the database has the external projects, the policy's rollup and the inherited context, as from the file
- `--no-db` reads the file before it refuses, so a damaged file gets `br`'s error (also `query save` and `query delete`)
- `br`'s start refuses a WAL that its engine must recover, under the workspace's lock, then the database's
- A `policy.yaml` in JSON (flow style over several lines, with tabs or comments) is read as `br` reads it, and no tab error is made up
- The audit before a rebuild of an older schema is the one of `doctor migrate-schema heal`, as in `br`: on one real tracker the
  port had listed 1,906 issues that a rebuild would lose, and `br` lists 1,083

The aged check found 579 answers that differ of 9,248 questions (JSON and text) on join-78's code, and 508 after joins 79 and 80.
On a trial program before join-81's last fix, of 4,601 JSON questions: 133 differ, and 42 more differ only on standard error (the
audit above, the last fix). Of the 133: 82 on two trackers where `br`'s check of a reviewed migration of its core tables decides,
which the port doesn't have yet, 38 on one with a damaged WAL, and 13 of `search`.

The 9 that still differ in the warnings gate: the 5 of `create --file` and the 4 heals of a damaged older schema, as at join-78
(below).

The lines of the gates of join-78 (the version before this one), kept as they were. Its paragraph:

Phase: join-78, at phase 4. Of 25,686 cases, 25,671 are answered as `br` answers them, 9 are refused as agreed (DISC-115 6,
DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Since join-74, joins 75 to 78 by hand:
what `br` does at its start and says on standard error where a command succeeds, which no gate had compared. A new gate compares it
(`legacy/errors_gate.py --warnings`, PARITY.md): on join-74's program 167 of its 18,083 cases differed, on join-78's 17.

Gates of join-78, on the build host, on the code of the commit that wrote these lines:

```
cases:               25686; none new
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25671, "refused_as_agreed": 9, "failed": 6, "unclear": 0, "pending": 0, "cases": 25686}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     9 (DISC-115 6, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7517, "same": 7483, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62
warnings:            legacy/errors_gate.py check --warnings: {"verdict": "FAIL", "cases": 18083, "same": 18066, "differ": 17,
                     "answered": 18083, "answered_differ": 17, "answered_not_captured": 0, "not_captured": 9}
plant-bugs:          not run on joins 75 to 78; no bug was planted in their new code of the shell, which only the warnings gate tests
real trackers:       not run again since join-73 (below)
```

What `br` does at its start, now ported (`lib::startup`, `doctordb`), each where it opens the database, for a read too:

- It heals a database of an older schema (a rebuild from the file, with the old one kept in `.beads/.br_recovery`, or a migration
  in place), and says so. Where a lock stops it, a read warns and reads the file; where the workspace's lock, the database family's
  or the database's write authority stops it, it refuses, a read too (its `?`s, `main.rs` 186–192). Where its audit refuses a
  rebuild that would lose rows, a read of `br`'s warns with the audit; join-78's says nothing there (2 of the 17 below)
- It moves a torn WAL aside, and makes the modes of loose sidecars 0600. New databases are 0600; the port's writes had made them 0644
- It warns where a sync merge is pending, or can't tell, as JSON or text

What it says after a command that succeeds, now ported: `AUTO_FLUSH_FAILED` where the export after a write fails or refuses (its
three sync conflicts and its guards of an empty or stale database, in its words), the notes where a limit cut `list`, `ready`,
`blocked`, `query run` or a CSV `search`, the labels that `q` skips (the port's diagnosis of a failed `q` had refused them), the
advisory of `update` where a text field is replaced by one that keeps fewer than half its words, the cycle in a chain of parents,
the ID collisions of `sync --merge`, and the backup of `agents --add` that can't be made.

The 17 that still differ in the warnings gate, by what `br` says there:

- 8 are answered as `br` answers them in the tree after join-78 (not yet a join): its engine's error where the export after
  `comments add` reads a damaged index (6, `add_db_page_*`, `dmgr_autoflush_*`), and the audit's refusal on a read (2)
- 5 of `create --file`: its line for each item that it can't create or each label, parent or dependency that it skips. The port
  creates and skips the same, and says nothing: the core's import returns no outcome for each item
- 4 where `br` heals a damaged database of an older schema: 2 with its engine's error of a damaged page, 2 where a table's root is
  the schema's own page and its audit counts the schema's rows as 13 labels. The port reads the file there, as `br` does, and
  says nothing

The lines of the gates of join-74 (the version before this one), kept as they were. Its paragraph:

Phase: join-74 of a fleet of slices, at phase 4. Of 25,686 cases, 25,671 are answered as `br` answers them, 9 are refused as
agreed (DISC-115 6, DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Since join-72:
`show A-9` beside a database that has both `A-9` and `a-9` (join-73), and the input of one case, which took the clock (join-74).
The programs of join-73 and join-74 are the same bytes.

Gates of join-74, on the build host, on the code of the commit that wrote these lines:

```
cases:               25686; none new. One asked again, since its input had changed (join-72's section)
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused; 10858 equations from goldens in 62 Vectors files
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25671, "refused_as_agreed": 9, "failed": 6, "unclear": 0, "pending": 0, "cases": 25686}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     9 (DISC-115 6, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7517, "same": 7483, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62
real trackers:       corpus_check.py on join-73's beads.o3, json and text: 140 files, 11,010 questions, 0 wrong, 0 refused
                     without a number
```

The case asked again, `revsync_merge_del_ext_check_db`, was asked in join-73 with its input still taking the hour, and in join-74
with the date that its recipe now gives (66 repins, 32 of them of this case). Two builds of `cases.tsv` now give it the same bytes.

Found after these gates, on copies of real trackers **with their own databases**. `corpus_check.py` gives each program a new
database that `br` fills from the file, so it never meets a database that `br` has used for months:

- 5 of the 129 real trackers that have a database have a FrankenSQLite namespace sidecar open to the group (`-fsqlite-ns-use` or
  `-ns-gate` 0664 beside a database of 0600). There `br`'s read warns `sync_merge_pending_unknown` on standard error ("an fsqlite
  namespace sidecar ... is group/other accessible"), imports nothing, answers from the database, and makes the sidecars 0600, so
  that its next read imports. The port answers the same (S13.3.8, `store::is_loose`), but doesn't warn and doesn't mend the modes.
  No gate could see it: the goldens keep no standard error where a case succeeds (`legacy/oracle.py` passes `br`'s on only with
  `ORACLE_SAY`), and the errors gate takes only the cases that end with status 2 or 7. The `*_loose` cases are of this state
- On a copy of one of the 5, after `br`'s import (216 s, the database from 75 to 149 MB), SQLite's `integrity_check` finds a row of
  `comments` out of order ("Rowid out of order"), twice on two copies, at the same page and cell. The port then refuses `count`
  and `ready` (status 7), since its reader checks that table for them, and answers `list`. `br` answers all three. Of the 129 live
  databases, 127 pass SQLite's check, and 2 have only pages that are never used

The lines of the gates of join-72 (the version before this one), kept as they were. Its paragraph:

Phase: join-72 of a fleet of slices, at phase 4. Of 25,686 cases, 25,671 are answered as `br` answers them, 9 are refused as
agreed (DISC-115 6, DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Of the 101
commands 92 are answered in all their cases, and of the 472 options 470, as at join-68. Since join-68, fixes by hand to what
`merge_check.py` found (CHANGELOG). Since join-69 that check asks nine reads and every kind of write of each random pair of a
database and a changed file, and on join-69's program it found 57 wrong answers in 500 pairs, where every case, every error and
16,000 random commands had passed. On join-72's, none in 1,000 pairs.

Gates of join-72, on the build host, on the code of the commit that wrote these lines:

```
cases:               25686; none new since join-68. One asked again, since its input had changed (below)
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused; 10858 equations from goldens (4311 in Vectors.antt,
                     6547 in 61 other modules), counted as the lines `= refl` of the Vectors files
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25671, "refused_as_agreed": 9, "failed": 6, "unclear": 0, "pending": 0, "cases": 25686}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     9 (DISC-115 6, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7517, "same": 7483, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. The 34 as at join-62
random files:        on beads.o3, through legacy/oracle_port.py: reads (seed 343) 2,500, writes of all kinds (342) 4,000, `update`
                     of labels and checklists (341) 4,000, `dep add` (351) 3,000, `dep remove` (352) 1,500, `reopen` (353) 1,000:
                     all PASS, 0 differ, 0 refused
merge_check:         on beads.o3, seed 61 and seed 62, 500 pairs each: PASS, no answer differs. 11 `sync --flush-only` equal but
                     for the order of br's HashSet (DISC-303). Only the port refuses in 9 pairs (4 and 5), as DISC-022 agrees
                     (below). On join-69's program, seed 61: FAIL, 57 differ
field table:         on join-69's program: 20,664 reads, 13,776 writes, 20,664 `dep add`: PASS, 0 differ, 0 refused
reads after writes:  legacy/db_after_check.py on the same 731 writes: 635 the same, 96 not (41 the next `list --json`, 39 `show`,
                     13 `config list`, 2 `query list`, 1 another). At join-68, 619
```

What the 57 of join-69 were (22 `show`, 16 `sync --flush-only`, 9 `reopen`, 4 `dep remove`, 2 `comments add`, 2 `close`, 1
`create`, 1 `update`), by what was fixed (each tried on its pair first, then gated here):

- most of the 22 `show`: beside a database on an old schema whose upgrade `br`'s audit refuses, or whose rebuild from the file
  fails, `br` warns at its start and reads the file as with `--no-db` (`main.rs` 170-235). The port warned only where its read
  failed, and a read that succeeded read the old database. No golden had such a read, and goldens keep no standard error where a
  case succeeds
- 12 writes that changed nothing beside a missing file (`reopen` of an open issue, `dep remove` of no link): `br`'s flush writes the
  file where it is missing and the database has issues
- comments and links that tie on what the port sorted by, exported in another order than `br`'s `normalize_issue_for_export`;
  an incoming comment dropped as equal to another where `br` drops only one equal as a whole, number too
- readers of the file where `br` reads it line by line (the audit of an old schema, the check of a false "not found"), and `show
  --no-db` beside no file; a refused upgrade before the errors of a command's own words
- 1 pair of the check's own: each program wrote in a folder named for it, and `br` takes a prefix from the folder's name

What is left of the pairs is not the port's: 11 `sync --flush-only` that name the absent ids in `br`'s `HashSet` order (DISC-303:
six runs of `br` on fresh copies gave both orders), and 9 pairs where only the port refuses. 8 of the 9 have a file whose link,
in one issue, names another as its `issue_id`: the port's reader refuses the file, and `br` checks it only where its import takes
that issue again, which its automatic import does only for an issue that has changed. 1 has a recovery folder beside the database,
not examined further. Both are refusals of DISC-022 ("a file that the port refuses, where it would be imported").

The case asked again: `revsync_merge_del_ext_check_db`, whose database took the hour of each build of `cases.tsv` (`recorded_at` of
`close_metadata`, which defaults to CURRENT_TIMESTAMP). The gate takes a changed input for a new case, so 30 of the 64 repins in
`goldens.json` are of it, each with the same answer. Its recipe gives the date after these gates (slice 62).

Fixed after these gates, on join-73 (gated: the spec admitted, `bazel build //...` exit 0, conform as here, errors PASS): `show A-9`
beside the database's `A-9` and `a-9` shows `a-9`, as `br` does (`shell/src/dbmade.rt`'s direct read had kept one row of each
lowered id). The 3 `show A-9` reads after writes are the same there.

The lines of the gates of join-68 (the version before join-72), kept as they were. Its paragraph:

Phase: join-68 of a fleet of slices, at phase 4. Of 25,686 cases, 25,671 are answered as `br` answers them, 9 are refused as
agreed (DISC-115 6, DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Of the 101
commands, 92 are answered in all their cases (99 at join-62): the 36 new cases (`dmgw_*`, S13.7.9) found where `create`, `update`,
`close`, `label` (`label add`), `defer` and `q` refuse beside a damaged database, one case each (DISC-115), and `doctor` has the 2
of DISC-069 and `ready` the 1 of DISC-022 as before. Of the 472 options, 470 (471): `--json` and `update --title`, in the same cases
(`docs/SURFACE.tsv`). Since join-62, joins of fixes by hand (CHANGELOG): `br`'s automatic recovery of a write beside a database that
is damaged where the write meets it only as it writes (S13.7.9), a database made from the file as `br` makes it, a fifo in place of
the file, and the database's own issues that neither file has, which a write keeps in the database.

Gates of join-68, on the build host, on the code of the commit that wrote these lines:

```
cases:               25686; the 36 new since join-62 captured, each 3 times with equal results
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused; 10858 equations from goldens (4311 in Vectors.antt,
                     6547 in 61 other modules), counted as the lines `= refl` of the Vectors files
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "FAIL", "passed": 25671, "refused_as_agreed": 9, "failed": 6, "unclear": 0, "pending": 0, "cases": 25686}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     9 (DISC-115 6, DISC-069 2, DISC-022 1)
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7517, "same": 7483, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 68}. 34 differ, as at join-62 (their kinds there,
                     below)
reads after writes:  legacy/db_after_check.py on the same 731 writes: 619 the same, 112 not (46 the next `list --json`, 39 `show`,
                     13 `config list`, 13 `query list`, 1 another). At join-62, 586
```

What the 112 are, by the first read that differs (the shapes named were probed on the build host):

- 20 a `show` of other ids, of an issue that only the database has (`A-9` beside the file's `a-9`: ids are case-sensitive, and
  `br`'s import keeps it). In 8 writes that flush, the port's database had lost it: fixed in the code after these gates, not yet
  gated. In 10 `sync --status` or `--flush-only` the port refused the read before the write too (DISC-022). 2 others.
- 42 reads that `br` refuses after its write and the port answers after its own (23 `list`, 7 `config list`, 2 `query list`, 10
  `show`). Among them 7 after `comments add --no-db`, where `br`'s next read imports the file into a damaged database and fails
  (DISCREPANCIES.md, the sixth), and 6 beside an opener lease that the case made unwritable: `br`'s refused write leaves
  `.br_recovery/beads.db.STAMP.rebuild-failed` and an `-fsqlite-ns-use` that names this file, and its next read moves the database
  aside and fails to put it back. The port's refused write leaves the folder as it was.
- 19 the other way (7 `list`, 11 `query list`, 1 `show`). Among them 3 where `br`'s write, refused for the schema, still heals the
  mode of `-fsqlite-ns-use`, rewrites its identity record and takes its opener lease (`*_loose_write`), so that the port's next
  read finds a folder it can't tell.
- 30 where both answer, with other text (16 `list`, 8 `show`, 6 `config list`), and 1 with another number of reads.

Of the 40 that the second check of join-62 had found (below), 35 are the same now. Of the 5, add_setup_ignored is `br`'s own: two
keys of `config.yaml` name the prefix, and its `config list` says "qq" in 8 runs of 10 and "zz" in 2.

ubs on the Python changed since join-62: `vectors.py` (one prefix added to a tuple): 1 critical and 15 warnings, all in code that
was there before (its `exec` of its own spec modules, `json.loads` of its own tables), and ubs's Python scanner ended with an error of
its own (exit 2), so the scan is partial. The 14 new lines of `cases.py` (the `dmgw_*` cases) are not scanned, as `cases.py` was not.

The lines of the gates of join-62 (the version before join-68), kept as they were. Its paragraph:

Phase: join-62 of a fleet of slices, at phase 4. Of 25,650 cases, 25,641 are answered as `br` answers them, 3 are refused as
agreed (DISC-069 2, DISC-022 1), and the 6 of the build host's shared home fail as at join-42 (below). Of the 101 commands, 99 are
answered in all their cases (94 at join-42): `doctor` has the 2 of DISC-069 and `ready` the 1 of DISC-022. Of the 472 options, 471
(469 then) (`docs/SURFACE.tsv`). Since join-42, the last version here, it has joined slices 40 (a database that `br` makes from the
file), 74, 75 and 80 (reviews of the counts, of coordination and of TOON) and 79 (the last refusals), and twenty joins of fixes by
hand, most of them about what a database holds after a write and what `br` does beside a damaged one, which three slices had listed
(CHANGELOG): 944 new cases. DISC-041 (rich output on a terminal) and DISC-025 (a session's capacity) are answered now.

Gates of join-62, on the build host, on the code of the commit that wrote these lines:

```
cases:               25650; those new or changed since the base captured again, each 3 times with equal results
check-spec:          ADMITTED, 151 modules, 17242 declarations, 0 refused; 10858 equations from goldens (4311 in Vectors.antt,
                     6547 in 61 other modules), counted as the lines `= refl` of the Vectors files
build:               bazel build //...  exit 0 (429 s)
conform (beads):     {"verdict": "FAIL", "passed": 25641, "refused_as_agreed": 3, "failed": 6, "unclear": 0, "pending": 0, "cases": 25650}
conform (beads.o3):  the same
the 6 that fail:     those of join-42 below: the 3-byte user config is still in the build host's shared oracle home
agreed refusals:     3 (DISC-069 2, DISC-022 1), of which the joined program answers 0
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 7512, "same": 7478, "differ": 34, "answered": 6995,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 58}. Of the 34, 23 start a program
                     (upgrade, version --check: DISC-042, DISC-062), 4 take the port's own --jsonl (DISC-024), in 6 br panics (status
                     -6): 3 on an environment that isn't UTF-8 (DISC-301), revcnt_audit_sum_days_ovf_err and
                     revcnt_audit_sum_huge_days_err ("DateTime - TimeDelta overflowed"), revfilt_tty_list_def_max_rich
                     ("capacity overflow"): DISC-302; and revthin_doc_allowrep_preserv_json is a doctor --repair that the port refuses (DISC-070)
reads after writes:  legacy/db_after_check.py on the 731 writes whose next reads differed on join-41's program (of its 14,450): 586
                     the same now, 145 not (75 the next `list --json`, 39 `show`, 17 `config list`, 13 `query list`, 1 another).
                     At join-44, the first join measured so, 81 were the same
share of real calls: join-56's program on the forms of 473,966 calls of 30 days: 94.14 % answered; 3.81 % wrong use, 1.11 % an
                     error of input or output, 0.94 % an issue that isn't on the tracker, each the same in br; none refused for its form
```

Known and not yet answered, found since join-42 by probes of the build host: where a write finds its database damaged only as it
writes (a WAL certificate, or an index of a table that it writes in) beside a file, `br` moves the database's files into
`.br_recovery`, makes it again from the file, and goes on (`create`, `update`, `close`) or fails with CONFIG_ERROR (`comments add`,
`label add`, `defer`); the port fails with the write's DATABASE_ERROR. 35 cases of `comments add` show it, in what a read finds after
them. Later joins are at work on it.

Found after these gates, by the same check on all of join-62's writes: 40 writes whose next reads were the same on join-41's program
differ on this one, 37 of them again in a second run (3 were `br`'s own reads varying). This version makes a database from the file
where none was (slice 40), and in each the new database differs from `br`'s so that the port's next read refuses it or reads
otherwise: `update --claim --status X` stores X where `br` stores `in_progress` (10), a dependency without `created_by` or with blank
`metadata` and the blocked cache's time in another form than `br`'s (4), the old database's stray files (`-fsqlite-ns-gate`, `-shm`, …),
which `br` moves aside first and the port leaves (13), and a file that is a fifo, which the port's `config list` then waits on (10).
None is in a case of the gates. Later joins mend them.

ubs on the Python changed since join-42: slices 40, 79 and 80 nothing; slice 74 five warnings and slice 75 four (`sha1` of git's own
objects, `json.loads` without a `try` on the port's own case tables), kept. `cases.py` (391 KB): ubs's Python scanner didn't finish,
in an hour on the build host or in twice 30 minutes here, so it is not scanned. Slice 75's `random.py` shadows Python's own `random`
for ubs's helper, which runs in the scanned folder; it was scanned under another name.

The lines of the gates of join-42 (the version before join-62), kept as they were. Its paragraph:

Phase: join-42 of a fleet of slices, at phase 4. Of 24,706 cases, 24,687 are answered as `br` answers them, 13 are refused as
agreed (DISC-041 7, DISC-025 3, DISC-069 2, DISC-022 1), and 6 fail for the build host's shared home, not for the program (below).
Of the 101 commands, 94 are answered in all their cases (95 at join-37: `doctor` now has the 2 of DISC-069), and of the 472 options
469 (469 then) (`docs/SURFACE.tsv`). Since join-37, the last version here, it has joined slices 47 (its list of `br`'s errors of
reads, which the slices joined since its base answer), 52 (a review of a folder's setup), 61 (the options with one or two cases), 62
(`sync` in all its modes), 65 (the filters and sorts of `list`, `ready`, `search` and `blocked`), 68 (`show` in every form), 69 (what
`update`, `create`, `close` and `comments add` answer and write), 71 (15 answered errors that a join had lost), 72 (labels, `reopen`,
`defer`, `undefer`, `delete`), 76 (`doctor` on healthy trackers, `init`, `upgrade`, `vcs-status`), 78 (the last of `br`'s errors in its own
words) and 87 (help, version and clap's texts): 2,759 new cases. Each passed its gates on its own base first. Where two met, the join
was made by hand (CHANGELOG). Slices of reviews and of the last refusals (40, 41, 63, 64, 70, 73 to 75, 79 to 86, 88) are at work on
later joins.

Gates of join-42, on the build host, on the code of the commit that wrote these lines:

```
cases:               24706; those new or changed since the base captured again, each 3 times with equal results
check-spec:          ADMITTED, 146 modules, 16892 declarations, 0 refused; 10662 equations from goldens (4311 in Vectors.antt,
                     6351 in 56 slices' modules), counted as the lines `= refl` of the Vectors files (join-37's, counted so,
                     are 9372: its line below said 9366 and 52 facts)
build:               bazel build //...  exit 0 (1514 s)
conform (beads):     {"verdict": "FAIL", "passed": 24687, "refused_as_agreed": 13, "failed": 6, "unclear": 0, "pending": 0, "cases": 24706}
conform (beads.o3):  the same
the 6 that fail:     setting_cfg_path_text, _no_tracker, _no_project_file, _toon, _tty and envfmt_cfg_path_toon: `config path`
                     prints the user's config.yaml as "(exists)" where the goldens have "(not found)". The build host's shared
                     oracle home holds a user config of 3 bytes (`{}`), which one agent's trial wrote there on 12-24, and `br`
                     prints "(exists)" there too (a capture of a new case showed it). They pass once the file is gone
agreed refusals:     13 (DISC-041 7, DISC-025 3, DISC-069 2, DISC-022 1), of which the joined program answers 0
errors:              legacy/errors_gate.py check: {"verdict": "FAIL", "cases": 7388, "same": 7318, "differ": 70, "answered": 6995,
                     "answered_differ": 1, "answered_not_captured": 0, "not_captured": 58}. The one answered that differs is
                     envk_sess_pol_two_s1 (`update --status` past a session's capacity): slice 78 answers it on its own base
                     with br's WORKFLOW_CAPACITY_EXCEEDED and status 4, and a check of capacity that a slice of join-40 put
                     before it refuses it with 7 (found at join-42; the next join mends it). No joined slice answers the other 69:
                     58 are cases of the review slices (review_ 20, revdoc_ 15, revsync_ 12, revthin_ 9, revfilt_ 2),
                     joined before their own errors gate ran; 8 start a program (upgrade, version --check: DISC-042,
                     DISC-062); in 3 br panics on an environment that isn't UTF-8 (DISC-301)
```

The lines of the gates of join-37 (the version before join-42), kept as they were:

```
cases:               21947; those new or changed since the base captured again, each 3 times with equal results
check-spec:          ADMITTED, 137 modules, 15524 declarations, 0 refused; 9366 equations from goldens (4311 in Vectors.antt,
                     5055 in 47 slices' modules), and 52 facts
build:               bazel build //...  exit 0 (588 s)
conform (beads):     {"verdict": "PASS", "passed": 21936, "refused_as_agreed": 11, "failed": 0, "unclear": 0, "pending": 0, "cases": 21947}
conform (beads.o3):  the same
agreed refusals:     11 (DISC-041 7, DISC-025 3, DISC-022 1), of which the joined program answers 0
errors:              legacy/errors_gate.py check: {"verdict": "FAIL", "cases": 7033, "same": 7002, "differ": 31, "answered": 6974,
                     "answered_differ": 1, "answered_not_captured": 0, "not_captured": 56}. The one answered that differs is
                     dmgr_alias_show_later_json: slice 67 answers it on its own base, the join of the
                     slices of errors changed it, and slice 78 mends it. Of the other 30, slice 78
                     answers 19; 8 start a program (upgrade, version --check: DISC-042, DISC-062); in 3 br panics (DISC-301)
```

The lines of the gates of join-25 (the version before that), kept as they were; those of the writes, the real calls and the real
trackers below were not run again on join-37 or join-42:

```
cases:               20566, of which the slices' new ones captured again in the joined tree, each 3 times with equal results
check-spec:          ADMITTED, 124 modules, 14532 declarations, 0 refused; 9084 equations from goldens, and 52 facts: 15 about
                     DISC-068, 9 about spec functions, 28 about the seeds and sizes of create's ids (a5a13d1 said 8795 and 24:
                     it was 8767 and 52)
build:               bazel build //...  exit 0 (1255 s)
conform (beads):     {"verdict": "PASS", "passed": 20418, "refused_as_agreed": 148, "failed": 0, "unclear": 0, "pending": 0, "cases": 20566}
conform (beads.o3):  the same
agreed refusals:     148, of which the joined program answers 0
errors:              legacy/errors_gate.py check: {"verdict": "PASS", "cases": 6236, "same": 2381, "differ": 3855, "answered": 2086,
                     "answered_differ": 0, "answered_not_captured": 0, "not_captured": 55}: br's errors of 6,291 cases captured
                     3 times each, 55 of them not the same twice (DISC-300); the 2,086 that slices 43, 45 and 46 answered are
                     the same, and 295 more
state after writes:  legacy/db_after_check.py against br: on d7725b9's program, 11764 writes that pass every case, 10491 read the
                     same after, 1273 don't (the cases leave br's database out of the state after a write, DISC-018). On this
                     one, the 106 writes of saved queries (qtext_, told_q, dbwrite_q): 106 the same. On join-20's, the 229 writes of
                     slices 22 and 35 (setupx_, rarew_): 218 the same, 11 not, each br's `source_repo_path` in the next `list --json`.
                     On join-22's, the 163 writes of slice 38 (docw_): 116 the same, 47 not (27 `config list`, 20 `query list`).
                     On join-23's, the 158 of slice 39 (syncr_): 154 the same, 4 not: after `sync --merge` the port refuses
                     the next `list --json`. On slice 42's own tree, its 82 writes (envk_): 71 the same, 11 not, each
                     br's `source_repo_path` in the next `list --json`
share of real calls: the program of 6604cd3 on the forms of 473,966 calls of 30 days: none refused for its form (it was
                     0.93 % on 17c9f26); 3.76 % wrong use, which br refuses too
corpus_check:        the program of 0da6c50 on 462 real trackers, JSON and text: 38,393 questions, 0 wrong, 0 refused
                     without a number
plant-bugs:          wrong specs of each slice, all caught, but 07 and 09 have none run; wrong cores and shells of 01, 02, 04, 05 and
                     17 in part, all caught; the rest not run, and the older lists not run again on the joined code
corpus_check (text): slice 01's own program on 462 real trackers: 17,441 questions, 0 wrong, 2 refused without a number
```

The lines below are those of e52763c, the version before the join, and were not run again on it.
Date: 2026-12-22. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`;
`comments add`, `create`, `update`, `close`, `reopen`, `dep add` and `dep remove`, which write; `sync --status`, and `sync --flush-only` where nothing is to be written; with `br`'s
command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 72 of 101 commands (13 more are groups of others), and 379
of 521 options, with 28 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          13729 cases, 13729 named by a clause
check-spec:          ADMITTED, 41 modules, 5831 declarations, 0 refused; 4476 equations (vectors.py); 9253 cases left to the
                     program, about the line and the folder
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "PASS", "passed": 12057, "refused_as_agreed": 1672, "failed": 0, "unclear": 0, "pending": 0, "cases": 13729}
conform (beads.o3):  the same
plant-bugs (spec):   690 of 690 caught. The 212 that are new or changed ran on this slice's spec, and had 2 survivors and 2 that broke another
                     case than the one named at first. The other 478 ran on the spec before
plant-bugs (code):   367 of 367 caught, 113 of them new or changed, on this slice's core
plant-bugs (shell):  987 of 987 caught, each on the program that last changed its part: all 120 of line.rt on this one, the others on the
                     drafts of rounds 34 and 35 or on the one published before. The first run of 919 there had 12 survivors and 3 that broke another case than
                     the one named: one had found a real fault, five a condition that decided nothing
merge_check:         seed 61, 500 pairs: PASS, no answer differs, could_answer empty. On the programs before, seeds 46, 47, 48 and 51: the same
random files:        reads (seed 343): 2,500, 0 differ, 14 refused; writes of all kinds (seed 342): 4,000, 0 differ, 41 refused; `update` for labels and
                     checklists alone (seed 341): 4,000, 0 differ, 2 refused; `dep remove` alone (352): 1,500, 0 differ, 6 refused; `reopen`
                     alone (353): 1,000, 0 differ, 1 refused; `dep add` alone (351): 3,000, 5 refused, and 1 differs, where both
                     refuse, and `br` has copied the file into its history by then (DISC-009)
command lines:       13,719 random ones, read by the port and by br's own parser: none of a ported command differs
field table:         on the program before, 21,000 reads and 21,000 writes, 0 differ, 235 refused of each; 20,664 of `dep add`, 0 differ, 225 refused
corpus_check:        {"files": 462, "questions": 20952, "wrong": 0, "refused_without_a_number": 0}
yamldiff:            1,000,000 random files, 1,000,000 made ones, 2,000,000 with an actor, and as many with a prefix twice, whether
                     it can be used and what it is: 0 dangerous. 443 real files: 0 dangerous
store_check:         copies of 151 real databases, exit 0: nothing wrong. The port answers `list` on 95, `show` on 88, `comments add` on 54
                     (84 with --no-db), `create`, `reopen`, `dep remove` and `update` for labels on 54, `update` on 45, `dep add` on 35,
                     `close` on 27, and `update` for tasks on 14 of the 48 that have a task. br fails on 37 of the 46 whose `list` is
                     refused; 10 more are refused by their setup
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5,3 --refusal 7 --state-after 1e --refusal-leaves '\.beads/\.[a-z<>-]*\.lock'`:
where the port refuses, it may leave lock files and nothing else, which nothing had compared until this round. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`). The other two are answers of `br`: 5
where `dep cycles` finds one, and 3 where a `close` closes some of the issues and not the others, which the port refuses (DISC-028).
Standard error isn't compared: the port has error texts of its own, and the few warnings that `br` prints beside an answer were held against
the port's by eye alone. `compare_random.py` needs `--answers 5,3` as well, beside `--may-refuse 7`: without it an agreed refusal of such a case counts as a
difference.

**Goldens that are gone**: `add_db_settled_cert_fifo` and `db_list_settled_cert_fifo_later`. With a named pipe as the certificate of the
WAL `br` fails in some runs and answers in others, 1 of 6 for each, and both goldens held an answer that came three times in a row. The
port refuses there now. Other cases hold what `br` does each time.

The rule for guard files of another group (`is_loose`) was compared with `br` in 252 combinations of modes, by a trial outside of the
goldens. Since then the oracle can give a file another group, and ten cases of a read have one (`db_list_lived_later_guards_*`).

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323, 85bf7fa to 2a85efd, 4e0e5d4 to
8b9e408, and cdd2543), so not each commit holds together. The gates above are those of this one. The message of cdd2543 calls
`shell/src/store/old.rt` a previous store that was kept. It isn't: it reads databases whose schema is older.

**A gate that had passed on the wrong thing.** The check of this slice's last spec had run on the equations of the round before: the script
that writes them had stopped at a new case, and the build host's helper went on without it. Six cases were missing. With them the spec is
admitted as well, so nothing had been hidden, and `check-spec.sh` now refuses equations that aren't of these goldens. The gates above
ran after that.

**Next**:
1. The reads as text: 80,080 of 510,875 calls in 30 days, 15.7%. And `--help` and `--version`: 26,444 calls, 5.2%. The port refuses
   both. DISC-024 had said that agents don't read text, and nobody had counted either. Then all other commands of `br`.
2. `create` in a tracker that has no `issues.jsonl` yet, and its options `--dry-run`, `--ephemeral`, `--due`, `--defer`,
   `--agent-context` and `--file`.
3. A full export of what only the database has, `sync --flush-only` with something to write.

And reads from the largest databases, which take the port longer than `br` once its import is done (REPORT).

Waiting for an answer: the owner's agreement to DISC-001 to DISC-033 (DISC-018, DISC-019, DISC-028, DISC-029, DISC-032 and DISC-033 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
