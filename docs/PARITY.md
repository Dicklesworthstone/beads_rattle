# Parity of beads_rattle

Programs: `tool/beads` (SHA-256 `69a5655f…9c1f`) and `tool/beads.o3` (`5528d339…2aef`), built by `bazel build` from the tree of the
commit that wrote this page. Both pass the same goldens. Everything below about random and real files ran on `beads.o3`.

| Clause | Function | Evidence | Status |
|---|---|---|---|
| S1 the command line | `shell::run`, `shell/src/line.rt` | Goldens of each form of each option on each ported command (`cli_*`), of odd or wrong command lines, and planted bugs in `shell-bugs.toml` | tested |
| S2, S3 input | `issues::kept`, the readers of `fast` | The `ensures` of each command's function. Equations for the goldens | proved |
| S4.1 to S4.4 who is blocked, what is ready | `fast::ready`, `fast::blocked` | `ensures result ≡ answers.ready …`, `answers.blocked …` | proved |
| S4.5 to S4.7 relations, rollup, checklist | `fast::show` | `ensures result ≡ shown.show ids text` | proved |
| S4.8, S4.9 what `list` shows, counts | `fast::list` | `ensures result ≡ listings.list limit filter text` | proved |
| S4.10 cycles | `fast::cycles` | `ensures result ≡ cycle.cycles blocking over_too text` | proved |
| S4.11 what is found | `fast::search` | `ensures result ≡ finding.search limit over_too asked text` | proved |
| S5 output, S6 order | the functions above, and `fast::comments` | The same `ensures`, and `result ≡ shown.comments id text` | proved |
| S7 numbers | all | No overflow, since the core is `#![total]` | proved |
| S8 effects | `shell` | Read line by line. The goldens of a write hold every file that it left | tested |
| S9 which error wins | the core | The number of the line is in the contract. `br` gives no number, so nothing compares it | proved, and not compared |
| S12 `comments add` | `write::comments_add`; `shell/src/write.rt` for the locks, the history, the file and `last-touched` | `ensures result ≡ twin.comments_add …` for the answer and the new file. 277 goldens of `comments add`, each with the files it left | proved (core), tested (shell) |
| S13 the folder around the file | `shell/src/setup.rt`, `shell/src/store.rt` | Goldens `setup_*`, `add_setup_*`, `db_*`, `add_db_*`, among them links, unreadable files and the folders above. `legacy/yamldiff`, `store_check.py`, `corpus_check.py` | tested |
| DISC-002 … DISC-025 | | 203 goldens that the port refuses, by name in `differences.tsv`, with status 7 | excluded |

What `br` does is behind "proved" only as far as the goldens and the comparisons below say it. The proofs speak of the spec.

## Gates

```
build:               bazel build //...   exit 0, no axiom
check-spec:          ADMITTED, 34 modules, 2066 declarations, 0 refused; 1081 equations
conform:             PASS, 1325 equal, 174 refused as agreed, 1499 cases; the same for both programs
field table:         compare_random.py, field_cases.py: PASS, 14,391 cases (each field with each kind of value), 192
                     refused, 0 differing
random input:        compare_random.py, random_cases.py, 6,000 files of seed 41: PASS, 0 differing, 20 refused
real trackers:       corpus_check.py on 246 files, 9,096 questions: 0 wrong, 0 refused without a number. The run before
                     the bound on ids counted 8,782 equal, 239 refused by both, 13 by the port alone (DISC-016), 63 where
                     br's engine loses issues (DISC-017)
br's database:       store_check.py on copies of 147: 13 refused by the setup; of 134, 30 answered, all as br with its
                     database, and 104 refused; the reader decides as SQLite's reading of the rule in all 134
YAML reader:         legacy/yamldiff: 4,000,000 made-up files and 4,000,000 actors, 0 dangerous; 230 real files alike
plant-bugs (spec):   212 of 212 caught
plant-bugs (code):   98 of 98 caught
plant-bugs (shell):  165 of 165 caught on the shell as it is, 33 of them about the command line
```

conform runs with `--no-stderr --refuses differences.tsv --answers 5 --refusal 7 --state-after 1e`.

The real trackers are private, and are read where they are. Only counts are recorded. Each was compared in a new folder with
`br` and a database that has just read the file, which the port then checks as it does in place. In place `br` answers from
its own database, which the port doesn't read for an answer: there it refuses (DISC-022), unless the database holds the file
and nothing else.

## Review rounds

| Round | Point of view | Found | Then |
|---|---|---|---|
| 1 | Goldens against the first spec | 7 of 423, all forms that the port refuses | DISC-002 to DISC-008 |
| 2 | Random files, and each field with each value, against the draft | `br` at the tag treats tombstones and the fields `closed_by*` otherwise than its source at HEAD. `source_repo` and `agent_context` may not be empty | The source is read at the tag. New goldens, S2.5 |
| 3 | Real trackers | Nothing | |
| 4 | Random files against the fast version | Nothing | |
| 5 | Real trackers, with `search` | 61 of 9,097 questions to `search` differed: `br`'s SQL engine loses rows of a subquery on large trackers | DISC-017 |
| 6 | Real trackers in their own folders | 6 named another file in their settings, and in 69 of 85 git worktrees `br` read the main checkout | DISC-020, `shell/src/setup.rt` |
| 7 | Real trackers with `br`'s database, in place | 13 of 142 databases held what their file didn't | DISC-022, `shell/src/store.rt` |
| 8 | `br` on its own database, on copies of the real ones | Where the port answered, `br` differed in 6 of 33: it printed the folder that each issue was made in, which its export leaves out. Its export's filter then showed a second gap: tombstones that expired | The reader also refuses rows that the file lacks, and for a read, those folders. 22 goldens with databases |
| 9 | conform, with the refusal's own status | `show --no-db` ended with the usage error, 2 | It refuses with 7 |
| 10 | The planted bugs, under that conform | A bug of the reader passed the case it named: "not found" ends with 7 as a refusal does (DISC-001) | It names the case where the bug answers |
| 11 | Real trackers, with the rule of round 8 | It refused 1,709 of 9,097 questions, where the round before refused none: 53 trackers carry the folder on their lines, and `br` prints the same | The rule compares each row's folder with its line's |
| 12 | `br`'s import, read for what it skips without a flag | Its equality leaves out the folder: a line that got one at an equal `updated_at` is skipped, and the rule of round 8 answered there. A count of rows against lines let through an expired tombstone's row beside an ephemeral line | Each row of `issues` has to be an issue of the file. 10 goldens, made by `br` |
| 13 | A draft of `update`'s cases, one for each rule of `br`'s validator on a record of the file, with `show` beside each | `br`'s import applies the same rules, so `show` refuses each record that `update` refuses. One of 38: an id of 107 bytes (a 64-byte prefix, a 40-byte hash and `.1`), which `br` refuses above 105 and the reader of S2 reads | S2.7 and `is_id` bound the whole id to 105 bytes. Four cases at the edge (`id_length_105`, `id_bad_length_106`, `id_children_105`, `id_bad_children_107`), three wrong specs and two wrong programs, all caught |
| 14 | All 132 wrong shells on this code | One survived: the actor's empty value let through. Its case writes `actor:` with nothing after the colon, which an earlier check refuses, so no case came to the value | Three cases with a space after the colon (`add_setup_actor_list_spaced`, `_comment_only`, `_spaced_empty`), refused as DISC-020. Caught by the first |
| 15 | `br`'s argument parser (clap 4.6.7) and its global options, read in the source while `update`'s were drafted; 73 cases of other spellings, captured as a draft, and 49 more on `br` alone for the parser's rules | The shell read one spelling of each option and called every other word wrong use (2). Of the 60 on commands it answers, 45 differ: `--status=open`, `-sopen`, `-as open`, `-q`, `--no-color`, `-v`, `--no-auto-import`, a global option before the command, `--` before an id, `comment` for `comments`, `--robot`, `--format json`, `-m -x`. In each `br` answers, and in some it prints its help. No case had another spelling | `shell/src/line.rt` reads the line as clap does, with all of `br`'s options on each ported command, and refuses what the port doesn't take with 7 (S1.1, S1.9, DISC-023, DISC-024). 271 cases (`cli_*`, the forms of `comments add`, `db_*_no_import`, `db_*_stale`) |
| 16 | The 271 cases on the new reader, and the oracle beside them | Four wrong. `help bogus` is wrong use (2) in `br`, and the port refused it as help (7). `--robot --format text` is JSON in `br`, and the port refused it as text (7). The oracle took status 5 as `dep cycles`' answer only with JSON on stdout, so text and `-q` with a cycle were recorded as errors. `br coord --json` is wrong use inside a command that the port doesn't port, where the port reads nothing. The oracle also found a write by the first words, so `comment add` and `--json comments add` wrote unseen | The reader walks `help`'s words as commands, and `--robot` and `--json` win over `--format`. The oracle finds the command as clap does, and takes 5 from `dep cycles` in each format (round 17): two repins, with all 1,225 earlier goldens equal byte for byte. The case became `completion bash`, and DISC-024 says that wrong use inside an unported command ends with 7 |
| 17 | The counts of the random run on the new shell, beside those of the last run | Its refusals went from 20 to 24, and four more answers of `br` had status 5. The oracle's new rule took each status 5 of `dep cycles` as an answer, and `br` ends with 5 too for a file that it refuses, such as one with an issue that depends on itself. No golden had such a file with `dep cycles`, so conform passed | The oracle reads `br`'s standard error, and takes 5 as an answer only if `br` reports no error, as JSON or as `Error:`. A third repin changed no golden. Three cases hold the refusal in each format (`cycles_self`, `cli_dep_cycles_self_text`, `cli_dep_cycles_self_quiet`), beside those of a found cycle |
| 18 | A trace (`strace`) of every file that `br` opens, command by command, and a case for each path: there, empty, broken, a folder | `br` reads `.beads/policy.yaml` for every command, and `.beads/routes.jsonl` and `mayor/town.json` in the folders above for those that take an id. The port read none of them. With a policy that names more ready statuses, `ready` left those issues out without a word: 10 of 200 real trackers have one, and 7 of them had such issues that day. With a broken policy or route `br` fails, and the port answered. The port also looked for `.beads` in this folder alone, and failed on a tracker without `issues.jsonl`, where `br` has no issues. Every comparison had run on the issues alone, without the files beside them, and the one on real trackers left out `ready` | The shell refuses such rules (S13.5, DISC-025), and finds the folder as `br` does (S13.4). `corpus_check.py` takes the files beside the issues along, and asks `ready` and `blocked` too. On five trackers with a policy the old program fails there (2 of 246 questions), and the new one doesn't |
| 19 | The same list of paths, with symbolic links and without permission to read or write | `br` refuses a link at `.beads`, `issues.jsonl`, `.write.lock` and the database. With one at `.br_history` it ends with 0, and keeps the change in its database alone. The port followed each one, and `comments add` wrote where they led. No case could make a link, since the oracle's files were texts | The shell refuses them, with the locks that `br` leaves (S13.6, DISC-020, DISC-022). The oracle makes links and sets modes, and lists a link as a link. Two repins changed none of the 1,499 earlier goldens |
| 20 | All cases captured again, in three passes with three orders, where each case had run three times in a row before | Three goldens in the making weren't stable. Where `.beads` is a link that leads nowhere, `br` looks in the folders above, and there the oracle had left the tracker of the last `ready`. So `br` answered from another case's file, three times in a row alike. A hole of the harness: the port looks in the folders above as `br` does | The oracle runs `ready` and `blocked` in a folder beside the others, and stops if a tracker is above its cases. Four cases have a dead link below a tracker of their own (`setup_*_below_link_dead`). None of the 1,499 goldens from before this slice changed, byte for byte |
| 21 | All 197 wrong shells on the shell of round 20 | One survived: a link at a lock is followed. For `.write.lock` an earlier check refuses, and the names of the two other locks hold a hash of the folder's path, which no case could spell. With names that the oracle fills in, 194 cases more: each lock as a link, a dead link, a folder, a file of mode 444 or 0; a `.beads` that can't be written; each file of the database by mode. On them and the like of before, 341 in all, the shell was wrong in 63. It answered 35 reads and made 21 writes where `br` fails, wrote the file four times where `br` leaves it as it was, and left locks three times where `br` leaves none. A read of somebody else's tracker, in a folder that one can't write, is such a case | The shell asks for each file what `br` opens, and how (S13.7). Without the survivor nobody had looked: DISC-018 took one of these for an agreed difference, and it was a bug |
