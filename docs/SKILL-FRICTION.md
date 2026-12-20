# Where the two skills helped, and where they got in the way

Kept while the port was made, with `porting-to-rattle` (P) and `rattle-mega-skill` (M) as installed on 19 December 2026. Each row
has what happened, and what was changed in the skill. The changes are in the skills' repository, in commit `da1cbf26d`.

| # | Skill, page | What happened | Change |
|---|---|---|---|
| 1 | P, FIT-SCREEN | It asks nine questions of *a program*. For a program of 47 commands and a database there is no advice on how to find the slice. What worked: look for the mode in which the output is a function of files, take the commands that people run most, and count what real inputs have before deciding what may be refused | Section "A slice of a large program" |
| 2 | P, DISCREPANCIES | "The port may refuse, and may never answer differently" made every later decision easy. The skill has no such rule | Section "Refuse, and never differ", and a line under "Never" in SKILL.md |
| 3 | P, conform.sh, compare_random.py | DISCREPANCIES says to keep agreed differences in a list, and no tool reads one. A port with one agreed refusal could never pass | `--refuses FILE`, `--may-refuse N`. `port-doctor.sh` compares the list with the register |
| 4 | P, spec_cases.py | Each clause has to name its cases. With 535 cases that means families, and only numbered ones could be named | `NAME_*`. Also no traceback for a missing file |
| 5 | P, check-spec.sh | `bytes "open"` is a good way to write text. It was refused here, as the script didn't mount the library `text`, and a real build does | Mounts what `bazel/antt.bzl` mounts |
| 6 | P, SPEC-IN-ANTT and the examples | Nothing says that `bytes "…"` exists. The example writes `[ 102, 105, 114, … ]` with a comment. The same for `record r { field = v }` | Section "Writing text, records and lists", and three lines in M, CHEATSHEET |
| 7 | P, SPEC-IN-ANTT | `48 + n ∷ rest` is `48 + (n ∷ rest)`. SPEC-PATTERNS mentions it among proof habits, where nobody looks while writing a spec | The same section |
| 8 | P, TRUTH-AND-GOLDENS | Only files named in the command are hashed. If a script wraps the original, the original has to be an argument of the script, or a new version goes unnoticed | "Pin the original" |
| 9 | P, TRUTH-AND-GOLDENS | No advice for real inputs that are private. They can't go into goldens, but comparing both programs on them in place is the best test there is | Section "Real input that is private", and `--hide` |
| 10 | P, SPEC-EXTRACTION | "Run it, don't read it" paid off twice in an hour. The query says that a missing blocker blocks, and the import has removed the dependency before. And metadata with `1e999` is refused | Both are examples there now |
| 11 | P, SKILL.md | The crates of the example are `ledger/`, `shell/`, `tool/`, and the index names only the folder above them. I guessed wrong paths | The inner paths are in the index |
| 12 | P, port-scaffold.sh | It makes one crate with the port's name, and ARCHITECTURE wants three. Nothing says how the one becomes the three | ARCHITECTURE and the scaffold's last lines say it |
| 13 | P, PLAN template | "License" has no room for the question that matters: may this port be published, and by whom | The row asks it |
| 14 | P, check-spec.sh | One refused equation with a list of 1,000 bytes prints 70 kB. With 36 of them the message that matters is lost | Five refusals with the start of their text, the others by name, all of it in `check.log`. One wrong definition went from 840 kB to 31 |
| 15 | P, SPEC-IN-ANTT | "An equation costs a fraction of a second" held for a program 20 times as large as the examples: 547 equations through a JSON parser, a graph and a printer take 5 s. Before that I didn't trust it | The number is in the table |
| 16 | P, TRUTH-AND-GOLDENS | The checkout that I read was 229 commits ahead of the program, and both say 0.7.6. Two clauses were wrong, and only the table of fields showed it | "Read the source of the version that you run" |
| 17 | P, compare_random.py | It stopped at the first difference, ran one case at a time, and knew only chance. A table of each field with each kind of value found more than thousands of random files | `--most`, `--jobs`, and the advice to write such a table |
| 18 | P, TRUTH-AND-GOLDENS | The original locks its folder, so all its runs took turns | Advice: a pool of folders in the wrapper |
| 19 | P, PLANTED-BUGS | A wrong spec survived, and no input could show a difference. The spec had a test that decides nothing. The page only knew "add a case" | A row for it |
| 20 | P, PLANTED-BUGS | Three planted bugs were refused only because a fact's name was gone, as facts are named after the code | "Keep the names of facts" |
| 21 | P, PLANTED-BUGS | The shell needs its own list and its own check, and the page didn't have one | `built-conform.sh`, with an example |
| 22 | P, ARCHITECTURE | A draft in plain Rust wasn't needed, since `as_rust.py` runs the `.rt` files. The doctor asked for `draft/` all the same | Both say so now |
| 23 | P, ARCHITECTURE | The program couldn't be called `beads_rattle`, as a crate that it uses has that name | A line there |
| 24 | M, PROOF-COOKBOOK | `++` goes to the left, and `antt` doesn't find lists that stand in `base ++ front`. A printer of 14 fields was hard until a record carried them | P, CONTRACTS-FOR-PORTS, "A function that writes text in steps", and rows in M, ERROR-TAXONOMY |
| 25 | M, PROOF-COOKBOOK | `equal_clones` doesn't fit a type with a derived `Clone`. Its law is in `TYPE-impl-Clone-members`, which no page names | "A derived `Clone`" |
| 26 | M, PROOF-COOKBOOK | From the contract of `contains` to an invariant of one's own takes `default_hasher`, `fun_ext` and a lemma on keys. The page had the first | "Keys" |
| 27 | M, PROOF-COOKBOOK | `&&` between two lookups put the second one's facts into a branch, and the proof grew | "A fact that is made in a branch exists only there" |
| 28 | M, ERROR-TAXONOMY | `open` can't be a name, and this port has a status `open` | The row names it, and where the list is |
| 29 | P, FAST-TWINS | No advice on a hot spot that is a helper deep in a chain of calls, on sets and an index under a contract, on the sizes of closures, or on how to limit threads so that callers need no argument | "Where to enter", "Sets and an index for a search", and more lines under "Threads" and "Vectors" |
| 30 | P, PERFORMANCE | `perf` is locked on the machine. Callgrind on the plain Rust worked, and a Rattle program ends at once under valgrind | Both skills say it |
| 31 | P, PERFORMANCE | A profile of one tracker hid a loop that is quadratic in the comments of one issue. Another real file showed it | "You know which part takes the time **on real input**" |
| 32 | P, PERFORMANCE | With 32 threads the port won each comparison, and on one processor it lost two of six. I found that at the end, and should have asked at the start | "The time on one processor too", a row in ANTI-PATTERNS |

## The second round: `show` and `list`

With the skills as they were after the first round. The changes are in the commit of the skills' repository that names this round.

| # | Skill, page | What happened | Change |
|---|---|---|---|
| 33 | P, PORT-LOOP | Nothing is said about a finished port that gets more commands. What worked: the same phases in small, with the old goldens as the first gate of all | Section "More of the same original", and a mode in SKILL.md |
| 34 | P, FIT-SCREEN | "Count the commands that people run" found the two commands. Counting their **options and the forms of their arguments** settled the scope too: of some 3,800 ids given to `show`, 6 were a part of one. So parts are refused | The section on slices says it |
| 35 | P, TRUTH-AND-GOLDENS | `br show` prints other fields with its database than without. The first port's mode, `--no-db`, would have been the wrong original here, and nothing warned of that | "Pin the mode, for each command" |
| 36 | P, TRUTH-AND-GOLDENS | Status 2 of `br` is wrong use, and also a failing database. The wrapper took the second for the first, until a case had it | The same page, at wrappers |
| 37 | P, DISCREPANCIES, HAZARDS | The register said that `br` never refuses where the port answers. That was false for files with two comments of number 2^63 - 1. 10,000 random files, 246 real ones and the proof had not shown it, and a proof can't: it is about the spec. A case with the greatest number **twice** did | "Extremes, in pairs" in HAZARDS, and a warning at the sentence |
| 38 | P, compare_random.py | My generator made blank titles out of U+2028, so over half of its files were refused by both programs. "PASS, 6000 cases" was true and said little | The script warns if fewer than half have status 0 |
| 39 | P, golden-capture.sh | 755 cases, three runs each, one at a time: 9 minutes | `--jobs N` |
| 40 | P, plant-bugs.sh | After a change to the code several bugs had no text to stand on. It named one, and stopped | It names all of them |
| 41 | P, PLANTED-BUGS | Of 49 wrong programs four were `OTHER`. Two named a function that has another name now, one a fact at the wrong line, and one changed a condition, after which a fact's name was gone. The page had warned of the last | "When the code has changed" |
| 42 | P, TRUTH-AND-GOLDENS | With a database each question to `br` first reads the whole file. 4,975 questions about the real files would have taken hours. One import for each file, and then all questions: minutes | "Real input that is private" |
| 43 | P, HAZARDS | Three more files change what `show` and `list` say: settings, a policy with its own statuses, and routes to other folders. Nothing asks "what else does it read?" | A row under "Effects", and `strace` to find them |
| 44 | M | A trial with 11 open goals prints 300 kB. Reading it took two scripts of my own: one line for each goal, and the facts of one function without the noise | `scripts/goals.py` |
| 45 | M, PROOF-COOKBOOK | Small things that each cost a trial: a `requires` with a name is a field of `known.requires`, `deref` speaks of `result` first, a pair or a record needs a typed `let`, a set of numbers is asked by `eqb n`, and reserved words are refused behind `use … as`, too | A table, "The shape of a fact" |
| 46 | P, FAST-TWINS | "With ties, only a stable sort gives the spec's answer" stopped me for a while. If each item carries its place, the place is the last key, and nothing is tied | The section on sorting |
| 47 | P, FAST-TWINS | Work that is done once and passed along: the caller's proof stayed automatic as each helper's `requires` says *what the argument is*, and its `ensures` is still the plain function of the text | "Do it once, and pass it along" |
| 48 | P, PERFORMANCE | The first version won four of five comparisons, 22-fold in one, and lost the fifth 6.5-fold: `list --all`. Only a question with many rows shows a step that is quadratic in them | "Time the question with the largest answer" |

## The third round: `comments` and `dep cycles`

| # | Skill, page | What happened | Change |
|---|---|---|---|
| 49 | P, cases.py and the scripts that use it | `br dep cycles` answers with status 5 if it finds a cycle. `--refuses` took each status but 0 for a refusal, so right answers counted as refused | `--answers 5`, and how the wrapper keeps real errors apart |
| 50 | P, PLANTED-BUGS | The bug "one step less" survived, on 891 goldens. The spec's bound on the steps was too large by one, and the code had a special case only for that | "Bounds on steps" |
| 51 | P, plant_bugs.py | It read each file anew from the live folder before each bug. An edit of mine during a long run would have gone into it | It reads its own copy, made once at the start |
| 52 | P, plant_bugs.py | After a change I wanted 21 of 165 bugs, and `--only` took one word | `--only` more than once, and a word that fits no bug is refused |
| 53 | P, FAST-TWINS | "A shortcut that proposes, and a test that decides" was about one row of a table. The same works for a whole graph: levels that nobody proves, and a test that each link goes up | A second example there, and the question to ask before proving a clever algorithm |
| 54 | M, PROOF-COOKBOOK | A search with a bound on its steps had no recipe, and counting to `len() + 1` left an overflow goal that can't be closed | "A loop that may run out of steps" |
| 55 | M, PROOF-COOKBOOK | The contracts of `VecDeque` are equations of lists, which is what a stack under a contract needs. No page said so | "A stack or a queue" |
| 56 | M, ERROR-TAXONOMY | `elim f x [`, `{true}` without a name, and `.2` of a product that has a name: one trial each | Three rows, with the messages |
| 57 | M, ERROR-TAXONOMY | A hook of the agent's own tools had made a hidden folder in `proofs/`, as the shell stood there, and the build stopped. The row said "a stray file" | It names this cause |
| 58 | M, PROOF-COOKBOOK | Two lists side by side had only the index loop with `drop now.at` on both, which needed hand answers in the third round. Slice patterns on both, `while let ([hit, ..], [it, ..]) = (marks, left)`, closed by themselves | "Two lists at once" |
| 59 | M, PROOF-COOKBOOK | A page of fourteen pushes after four calls left its `returns` goal open. Split as the spec is split, one function per definition with that definition as its `ensures`, every goal closed, and a run of fields that two pages share became one definition and one function | "One function for each definition of the spec" |
| 60 | P, PARITY-GATE | 949 goldens, 4,000 random files and a table of fields agreed, and the 246 real trackers didn't: `search` differed 62 times. The original's SQL engine loses rows of a subquery on large real data. Made-up trackers of 8,000 issues didn't show it | "Real files at full size" |
| 61 | P, DISCREPANCIES | The rule "refuse, and never differ" can't cover an original that is wrong where no input says so. What made the difference acceptable: a second oracle, the original's own query run by real SQLite on its own database, and every other byte from the original itself | "When the original is wrong by its own meaning" |
| 62 | P, scripts | Shrinking a difference on a private file was done by a script of the port's own, and its first version wrote nothing until the end and ran past its time | `scripts/shrink.py`, which writes each candidate to the output itself and prints counts only, and "Shrink a difference" |
| 63 | P, FIT-SCREEN | The owner asked for a complete port. The skill counted commands of a slice, not the distance to "complete". A table from the original's own `--help`, with 30 days of use and a state for each option, said it: 8 of 101 commands, 21 of 521 options (5 in part), about half of the calls | "The surface, counted", and a word in CERTIFY |
| 64 | P, PLANTED-BUGS | A bug in code whose goal has a hand answer came back `OTHER` with a goal's name as `expect`: the refusal points at the answer's line. The second time, a new command made an old `old` appear twice, and the tool refused the list, as it should | `expect` is the claim as the refusal quotes it; lengthen `old` |

What worked as written:

- The order of the phases. The spec was right on 416 of 423 goldens at its first complete check, the other 7 were agreed refusals,
  and there was no line of Rattle yet.
- Laws about the spec first, in a file that names no goal. The fast version's 16 goals then took five trials.
- Planted bugs with an `expect`. Each of rows 19 to 21 is something that a list without it would have hidden.
- The example's `BUILD.bazel` and `MODULE.bazel` files. Only names had to change.
