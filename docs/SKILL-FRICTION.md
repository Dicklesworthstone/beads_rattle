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

What worked as written:

- The order of the phases. The spec was right on 416 of 423 goldens at its first complete check, the other 7 were agreed refusals,
  and there was no line of Rattle yet.
- Laws about the spec first, in a file that names no goal. The fast version's 16 goals then took five trials.
- Planted bugs with an `expect`. Each of rows 19 to 21 is something that a list without it would have hidden.
- The example's `BUILD.bazel` and `MODULE.bazel` files. Only names had to change.
