# AGENTS.md — beads_rattle

> Guidelines for AI coding agents working in this Rattle port of `br`.

---

## RULE 0 - THE FUNDAMENTAL OVERRIDE PREROGATIVE

If I tell you to do something, even if it goes against what follows below, YOU MUST LISTEN TO ME. I AM IN CHARGE, NOT YOU.

---

## RULE 0.5 - NO REWARD HACKING

A port is easy to make look finished. These are forbidden here, by name:

- **Golden regeneration reflex**: never edit `goldens.json`, and never capture again to make a check pass. If a check and a golden
  disagree, the golden is right.
- **Spec editing as progress**: changing `beads_rattle/specs/` to close a goal or pass a case is a change of what the port
  claims, not progress. Each change of the spec needs a golden, or a run of `br`, behind it.
- **Gate self-weakening**: never weaken a contract, strengthen a `requires`, add an axiom, or drop a case to land a change. If a
  gate is wrong, show the evidence, and say what its fix lets through.
- **Tautological tests**: a planted bug counts only if the check fails for the reason named in its `expect`, and the unchanged
  copy passes. A survivor is never dropped. It has found a hole.
- **Proof-class inflation**: say "proved" only of what `bazel build //...` with exit 0 proved, "tested" of the rest, and name the
  two equalities apart. `br` has no meaning in AnTT, so nothing is "proved equal to `br`".

A **self-speedup is MAINTENANCE, not a win**: a win needs `br` live in the SAME invocation, with equal output. **Reporting a loss
is a success**: one line, revert, next lever.

---

## RULE NUMBER 1: NO FILE DELETION

**YOU ARE NEVER ALLOWED TO DELETE A FILE WITHOUT EXPRESS PERMISSION.** Even a new file that you yourself created, such as a test code file. You have a horrible track record of deleting critically important files or otherwise throwing away tons of expensive work. As a result, you have permanently lost any and all rights to determine that a file or folder should be deleted.

**YOU MUST ALWAYS ASK AND RECEIVE CLEAR, WRITTEN PERMISSION BEFORE EVER DELETING A FILE OR FOLDER OF ANY KIND.**

---

## Irreversible Git & Filesystem Actions — DO NOT EVER BREAK GLASS

1. **Absolutely forbidden commands:** `git reset --hard`, `git clean -fd`, `rm -rf`, or any command that can delete or overwrite code/data must never be run unless the user explicitly provides the exact command and states, in the same message, that they understand and want the irreversible consequences.
2. **No guessing:** If there is any uncertainty about what a command might delete or overwrite, stop immediately and ask the user for specific approval. "I think it's safe" is never acceptable.
3. **Safer alternatives first:** When cleanup or rollbacks are needed, request permission to use non-destructive options (`git status`, `git diff`, `git stash`, copying to backups) before ever considering a destructive command.
4. **Mandatory explicit plan:** Even after explicit user authorization, restate the command verbatim, list exactly what will be affected, and wait for a confirmation that your understanding is correct. Only then may you execute it—if anything remains ambiguous, refuse and escalate.
5. **Document the confirmation:** When running any approved destructive command, record (in the session notes / final response) the exact user text that authorized it, the command actually run, and the execution time. If that record is absent, the operation did not happen.

---

## Git Branch: ONLY Use `main`, NEVER `master`

**The default branch is `main`. The `master` branch exists only for legacy URL compatibility.**

- **All work happens on `main`**
- **Never reference `master` in code or docs**
- **The `master` branch must stay synchronized with `main`**: after pushing to `main`, also push to `master`:
  ```bash
  git push origin main:master
  ```

---

## Privacy

- The real trackers that the port was compared on are private. Their contents, ids, titles and paths never go into this
  repository: not as cases, goldens, logs or examples. Record counts only, as `docs/PARITY.md` does.
- `corpus_cases.py` and `corpus_check.py` read the trackers where they are, from a list named by `CORPUS`, which stays outside
  this folder.
- No host names, home folders or local mount points in committed files. Paths in scripts come from the environment.

---

## Toolchain: Rattle, AnTT and Bazel

- **Rattle** at commit `3237c149`, whose only target is x86-64-v3 Linux. Each checkout says where Rattle is in its own `.bazelrc`
  (`common --override_module=rattle=/path/to/checkout/rattle`), which git ignores.
- **macOS on Apple silicon** is a system of this port, too: `bash macos/build.sh` compiles the same `.rt` files with a nightly
  `rustc`. Say "tested" of that program and never "proved". What differs between the systems goes into `shell/src/host.rt` and
  `macos/host.rs`, with the same names in both. Rattle refuses some code that `rustc` takes (a function without `#[unconfined]` that
  calls one that has it), so a build on the Mac says nothing about the one on Linux.
- **Linux on arm64, and x86-64 without AVX2 or BMI2**, where Rattle's program can't run (it ends with status 132 at its first
  allocation): `bash linux/build.sh [--target aarch64-unknown-linux-musl]` builds the same sources with `rustc`, static. It changes
  a copy of `shell/src/host.rt` by the text of a few of its lines, and stops with exit 1 once one of them is changed: then change
  the script with it. Tested, never proved.
- **The verdict** is `bazel build //...` with exit status 0. A `.dev` trial is not a proof.
- **The spec alone** checks with `antt`, without the Rattle compiler, against the stand-in types in `alone/types.antt`.
  Keep them in step with `beads_rattle/src/lib.rt`.
- **Python 3.11 or later** for the scripts. Run them with `python3 -I`.
- The core (`beads_rattle/`) is `#![total]`. No axioms, no `unsafe`.

---

## The Method: Two Equalities

```
br 0.7.6  ==  the spec in AnTT  ==  the code in Rattle
       tested on goldens          proved by the compiler
```

The order of work for a command, and never another:

1. **Cases**: in `cases.py`, which writes `cases.tsv`. Look for two errors in one input.
2. **Goldens**: `golden-capture.sh` runs `br` through `legacy/oracle.py`, three times for each case. Only it writes
   `goldens.json`.
3. **Clauses**: in `docs/SPEC.md`. Each names its cases, and each case has a clause (`spec_cases.py`).
4. **Spec**: in `beads_rattle/specs/`, in the shape of the plain loop. `vectors.py` turns the goldens into equations in
   `beads_rattle/proofs/Vectors.antt`, and `check-spec.sh` checks them.
5. **Wrong specs**: one in `bugs.toml` for each decision that a person could get wrong. All must be caught.
6. **Code**: in `beads_rattle/src/`, one function for each definition of the spec, with `ensures { result ≡ twin.f … }`.
   Invariants first, then lemmas about the spec, in `beads_rattle/proofs/`.
7. **Shell and program**: `shell/` and `tool/`. Short, and read line by line.
8. **Wrong programs**: `code-bugs.toml` and `shell-bugs.toml`. All must be caught.
9. **Parity**: `built-conform.sh` on all cases, `compare_random.py` on random and real files.
10. **Speed**: only under the same contract, with `br` in the same run.

A difference from `br` that a person agreed to goes in `docs/DISCREPANCIES.md` with a number, and in `differences.tsv` for
the cases it explains. Any other difference is a bug.

### The gates

The scripts are those of the skills porting-to-rattle (`$SKILL`) and rattle-mega-skill (`$RATTLE_SKILL`). Paste each one's last
line into `docs/STATE.md`. Set `ORACLE_WS=/var/tmp/beads-rattle` for `legacy/oracle.py`: the
goldens were captured there, some show that folder, and another one gives other panel widths. Its default, `.oracle/`, is below this
repository's `.beads/`, where it refuses. Don't change `oracle.py` for that: its sha256 is in the goldens' `identity`, and
`golden-capture.sh --add` refuses an oracle with other bytes (12-27: a new default did, until it was taken out).

```bash
python3 -I $SKILL/scripts/spec_cases.py docs/SPEC.md cases.tsv
python3 -I vectors.py && bash $SKILL/scripts/check-spec.sh --types alone/types.antt beads_rattle
bash $SKILL/scripts/plant-bugs.sh bugs.toml beads_rattle -- bash $SKILL/scripts/check-spec.sh --types TYPES --only {expect} .
bazel build //...
bash $SKILL/scripts/plant-bugs.sh code-bugs.toml . -- bash $RATTLE_SKILL/scripts/rattle-check.sh --build //beads_rattle
bash $SKILL/scripts/built-conform.sh //tool:beads --no-stderr --refuses differences.tsv --answers 5,3 --refusal 7 \
  --state-after 1e --refusal-leaves '\.beads/\.[a-z<>-]*\.lock' cases.tsv goldens.json \
  -- python3 -I legacy/oracle_port.py {}
bash $SKILL/scripts/plant-bugs.sh --work PLACE shell-bugs.toml . -- bash $SKILL/scripts/built-conform.sh //tool:beads \
  --no-stderr --refuses differences.tsv --answers 5,3 --refusal 7 --state-after 1e \
  --refusal-leaves '\.beads/\.[a-z<>-]*\.lock' cases.tsv goldens.json -- python3 -I legacy/oracle_port.py {}
```

`oracle_port.py` runs `oracle.py --port` and takes the port's errors by the oracle's own rules for `br`. It also asks the port with
`--no-db` in the 11 cases of `legacy/without_database.tsv`, whose goldens are answers of `br --no-db`.

The reader of `br`'s database (`shell/src/store.rt`, DISC-022) has one more check, `store_check.py`, on copies of what `br`
reads of each real tracker, which prints counts: the port's decision against the same rule on what SQLite reads of the copy,
and, where the port answers, `br` with its database against the port. The databases of the cases are new and small, so what only
age and size bring, such as the texts that an older `br` gave its tables (`OWN_ROWS`), shows only in that run. Run it after a
change of `store.rt`, and time `list` on the largest of its copies: the goldens don't notice a reader that takes 20 seconds.
`CORPUS=LIST python3 -I store_check.py BR legacy/fixed_clock.so PORT WORK`, with WORK a new empty folder.

What a read answers beside a changed file (`shell/src/store/merge.rt`, S13.3.10) has `merge_check.py`: `br` makes and uses a
database, the file changes at random, and both programs answer. Real trackers seldom show the import's odd ways, and a case shows
only what somebody thought of. Run it with a new seed after a change of `merge.rt`, or of what a write stores (`finished_db` in
`lib.rt`): its `pairs in step` start from a file that `br` has just written, where no import writes the database for the command.
`python3 -I merge_check.py BR legacy/fixed_clock.so PORT WORK [COUNT [SEED]]`. `could_answer` has the pairs where the port refuses
and nothing in the pair says why. It should be empty. Its writes come from
`random_cases.py`. `store_check.py` has a list of its own, where a new command has to be put in by hand. Both run under a clock
(`NOW`) behind the dates of all real issues: before them `br` and the port refuse a write for that alone, and nothing is tested.

Many processes at once on one tracker have `mixed_check.py`, as agents run `br`: half of them `br`, half the port, each running
random commands, whose writes each leave a word of their own. Afterwards each write that ended with 0 is in the database and in
`issues.jsonl` once, none that failed left anything, `integrity_check` says ok, and `br doctor` is no worse; it prints each program's
statuses, failures and times. The goldens run one process at a time, so only this sees a write between two reads of another
process, or a moment of a file that a write passes through. Run it after a change of how the store is read or written (`store.rt`,
`sqlwrite.rt`, `lease.rt`, `write.rt`), and once with `ALONE=1` from the same seed: what `br` alone does too (its times, `doctor`'s
`base_jsonl`) isn't the port's, so give that run's last line as `ALONE_JSON`. The times depend on what else the machine runs, and
mean something only beside a run at the same time:
`python3 -I mixed_check.py BR legacy/fixed_clock.so PORT WORK [PROCS [COUNT [SEED]]]`, 32 processes of 500 commands by default,
about an hour.

Programs that know nothing of `br`'s locks have `legacy/db_beside_check.py`: plain SQLite has `beads.db` open, writes, is killed or loses
its power while the port runs. Neither the cases nor `mixed_check.py` have such a program, and until 12-31 the port lost what it wrote.
Run it after a change of `inplace.rt`, `store.rt`, `sqlwrite.rt`, `lease.rt` or `write.rt`; it takes about two minutes:
`python3 -I legacy/db_beside_check.py BR PORT WORK [SECONDS [ROUNDS]]`. After the same changes run `legacy/db_crash_check.py`: it finds
what a killed write leaves that `br` won't open.

The shell's YAML reader (`yaml.rt`) is checked against `br`'s own parser, `serde_norway` 0.9.42, in `legacy/yamlwords`: `assemble.sh`
makes Rust of the reader, and the program runs both on random YAML and on real `config.yaml` files, and compares the values and the
errors' words. There may be no difference. Run it after a change of `yaml.rt`. The older `legacy/yamldiff` copies functions of
`setup.rt` and `write.rt` that are gone, so it tests nothing now.

---

## Code Editing Discipline

### No Script-Based Changes

**NEVER** run a script that processes/changes code files in this repo. Brittle regex-based transformations create far more problems than they solve.

- **Always make code changes manually**, even when there are many instances
- For many simple changes: use parallel subagents
- For subtle/complex changes: do them methodically yourself

Generated files are the exception, and only their generators write them: `cases.tsv` (`cases.py`), `goldens.json`
(`golden-capture.sh`), `beads_rattle/proofs/Vectors*.antt` (`vectors.py`), `docs/SURFACE.tsv` (`surface.py`),
`legacy/databases/databases.json` (`legacy/databases/make.py`, which has `br` make them), `shell/src/markdown/tables.rt`
(`slices/88-markdown/tables.py`, from the sources of `br`'s Markdown library), `shell/src/regex/tables.rt`
(`slices/89-close-regex/tables.py`, from those of its library for regular expressions), `legacy/yamldiff/src/main.rs`
(`legacy/yamldiff/assemble.sh`, ignored by git).

### No File Proliferation

If you want to change something or add a feature, **revise existing code files in place**.

**NEVER** create variations like `write_v2.rt`, `Write_improved.antt` or `cases_new.py`.

New files are reserved for **genuinely new functionality** that makes zero sense to include in any existing file: a new spec
module for a new command, say, and its code beside it.

---

## Project Structure

```
beads_rattle/            the core crate, #![total]
  specs/                 the spec in AnTT; specs/Lib.antt lists the modules
  src/                   the code; src/lib.rt has the types and the entry points
  proofs/                answers to goals; proofs/Lib.antt exports them; Vectors.antt is generated
shell/                   files, the clock, arguments
tool/                    the program, //tool:beads and //tool:beads.o3
alone/types.antt         stand-ins for the core's types
legacy/                  oracle.py, fixed_clock.c, LICENSE.beads_rust, and the checks of what a write leaves (db_*_check.py)
macos/                   the program for macOS: how it is built, and its cases
linux/                   the program for Linux on arm64 and on older x86-64: how it is built
docs/                    SPEC.md, DISCREPANCIES.md, PARITY.md, REPORT.md, STATE.md, PLAN.md, SKILL-FRICTION.md, SURFACE.tsv
```

`docs/STATE.md` is the first thing to read when you take over: the phase, the gates' last lines, and what is next.

---

## Before You Commit

- The gates that the change touches, with their last lines in `docs/STATE.md`
- Changed `.rt` files and no Rattle build (on the Mac): `python3 -I $SKILL/scripts/effect_lint.py shell/src shell/src/store` with
  `found: 0`. It finds in seconds a function without `#[unconfined]` that calls one with it, which `rustc` takes and Rattle refuses
  (12-30: one in `syncrest.rt` kept main from building)
- `ubs` on the changed Python files
- `git diff --cached --name-only`: name the files, never `git add .` on a tree that others work in
- No private data (see Privacy)
