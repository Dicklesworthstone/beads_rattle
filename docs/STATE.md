# State of the port of beads_rattle

Phase: 6 of the eighth slice (`sync` where it writes nothing, `update`, `close` and `create`: PARITY, rounds 30 to 33). The seven slices before it
are at phase 6 too.
Date: 2026-12-22. Ported: `ready`, `blocked`, `show`, `list`, `comments`, `comments list`, `dep cycles`, `search`, with `--json`;
`comments add`, `create`, `update` and `close`, which write; `sync --status`, and `sync --flush-only` where nothing is to be written; with `br`'s
command line as clap reads it. `docs/SURFACE.tsv` has what is left of `br`: 75 of 101 commands (13 more are groups of others), and 398
of 521 options, with 20 more in part.

Last gates, on the code of the commit that wrote this page. The build host ran them; the commands are those of the skill
porting-to-rattle, as AGENTS.md has them:

```
spec_cases:          11342 cases, 11342 named by a clause
check-spec:          ADMITTED, 38 modules, 4038 declarations, 0 refused; 2821 equations (vectors.py); 8521 cases left to the
                     program, about the line and the folder
build:               bazel build //...  exit 0
conform (beads):     {"verdict": "PASS", "passed": 9889, "refused_as_agreed": 1453, "failed": 0, "unclear": 0, "pending": 0, "cases": 11342}
conform (beads.o3):  the same
plant-bugs (spec):   487 of 487 caught
plant-bugs (code):   255 of 255 caught. The core hasn't changed since
plant-bugs (shell):  920 of 920 caught. The first run of 919 on the program before had 12 survivors and 3 that broke another case than the one named:
                     one had found a real fault, five a condition that decided nothing. The 81 that are new, changed or had slipped
                     through were planted again on this program; the other 839 were caught on the one before
merge_check:         seed 51, 500 pairs: PASS, no answer differs, could_answer empty. On the program before, seeds 46, 47 and 48: the same
random files:        reads (seed 222): 2,500, 0 differ, 11 refused; writes (seed 221): 2,500, 0 differ, 26 refused. On the program
                     before, 4,000 of each: 1 write differs, by DISC-009: both refuse with --no-db, and br has copied the file into
                     its history by then
field table:         PASS, 21,000 reads and 21,000 writes (the table has 20,664 and 13,776), 0 differ, 235 refused of each
corpus_check:        {"files": 462, "questions": 20952, "wrong": 0, "refused_without_a_number": 0}
yamldiff:            1,000,000 random files, 1,000,000 made ones, 2,000,000 with an actor, and as many with a prefix twice, whether
                     it can be used and what it is: 0 dangerous. 443 real files: 0 dangerous
store_check:         copies of 151 real databases, exit 0: nothing wrong. The port answers `list` on 95, `show` on 88, `comments add` on 54
                     (84 with --no-db), `create` on 54, `update` on 45, `close` on 27. br fails on 37 of the 46 whose `list` is
                     refused; 10 more are refused by their setup
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5,3 --refusal 7 --state-after 1e --refusal-leaves '\.beads/\.[a-z<>-]*\.lock'`:
where the port refuses, it may leave lock files and nothing else, which nothing had compared until this round. Status 7 is both the port's
refusal and every error of `br` that the oracle reports (DISC-001), so a planted bug that turns a refusal into an error shows
only in a case where it makes the port answer (`shell_store_rows_unread`, `db_list_tomb_hidden`). The other two are answers of `br`: 5
where `dep cycles` finds one, and 3 where a `close` closes some of the issues and not the others, which the port refuses (DISC-028).
`compare_random.py` needs `--answers 5,3` as well, beside `--may-refuse 7`: without it an agreed refusal of such a case counts as a
difference.

**All goldens were captured again**, since the oracle changed: it can give a file an old date or another group, names the lock of
`beads.base.jsonl`, and passes on what a partial `close` printed. The 6,467 earlier ones stayed equal, their error texts too.

**Goldens that are gone**: `add_db_settled_cert_fifo` and `db_list_settled_cert_fifo_later`. With a named pipe as the certificate of the
WAL `br` fails in some runs and answers in others, 1 of 6 for each, and both goldens held an answer that came three times in a row. The
port refuses there now. Other cases hold what `br` does each time.

The rule for guard files of another group (`is_loose`) was compared with `br` in 252 combinations of modes, by a trial outside of the
goldens. Since then the oracle can give a file another group, and ten cases of a read have one (`db_list_lived_later_guards_*`).

An automatic sweep commits parts of this work before its gates have run (6f73cd5 to 83a7323, 85bf7fa to 2a85efd, 4e0e5d4 to
8b9e408, and cdd2543), so not each commit holds together. The gates above are those of this one. The message of cdd2543 calls
`shell/src/store/old.rt` a previous store that was kept. It isn't: it reads databases whose schema is older.

**Known**, all found after these gates, all mended in the next slice:
- An argument that isn't UTF-8 ends the program with SIGILL (132) in every command, before it does anything, where `br` ends with 2 or
  takes it as a path. No case had one.
- `comments A list B`, with a word before the subcommand, is `comments list B` to `br`. The port ends with 2.
- `sync --expect-plan-sha256 X --dry-run` ends with 2, where `br` fails with 4: clap doesn't ask for an option that a given one excludes.

The last two came out of 16,713 random command lines, read by the port and by `br`'s own parser.

**Next**:
1. The reads as text. 80,080 of 510,875 calls in 30 days, 15.7%, ask for it, and the port refuses them all. DISC-024 had said that
   agents don't read text, and nobody had counted. Then all other commands of `br`.
2. `dep add` (6,839 calls in 30 days) and `reopen` (556), and the options of `update` for labels and acceptance criteria one by one.
3. `create` in a tracker that has no `issues.jsonl` yet, and its options `--dry-run`, `--ephemeral`, `--due`, `--defer`,
   `--agent-context` and `--file`.
4. A full export of what only the database has, `sync --flush-only` with something to write.

And reads from the largest databases, which take the port longer than `br` once its import is done (REPORT).

Waiting for an answer: the owner's agreement to DISC-001 to DISC-030 (DISC-018, DISC-019, DISC-028 and DISC-029 are proposals), the two oddities in
`docs/DISCREPANCIES.md`, and the bug in `br search` (DISC-017), which is in the owner's SQL engine.
