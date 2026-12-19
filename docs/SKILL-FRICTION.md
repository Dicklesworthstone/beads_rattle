# Where the two skills helped, and where they got in the way

Kept while the port was made, with `porting-to-rattle` (P) and `rattle-mega-skill` (M) as installed on 19 December 2026. Each row
has what happened, and what was changed in the skill. "open" means that nothing was changed yet.

| # | Skill, page | What happened | Change |
|---|---|---|---|
| 1 | P, FIT-SCREEN | It asks nine questions of *a program*. For a program of 100 commands and a database there is no advice on how to find the slice. What worked: look for the mode in which the output is a function of files, take the commands that people run most, and count what real inputs have before deciding what may be refused | open |
| 2 | P, DISCREPANCIES | "The port may refuse, and may never answer differently" made every later decision easy. The skill has no such rule | open |
| 3 | P, conform.sh, compare_random.py | DISCREPANCIES says to keep agreed differences in a list, and no tool reads one. A port with one agreed refusal could never pass | `--refuses FILE`, `--may-refuse N` |
| 4 | P, spec_cases.py | Each clause has to name its cases. With 535 cases that means families, and only numbered ones could be named | `NAME_*`. Also no traceback for a missing file |
| 5 | P, check-spec.sh | `bytes "open"` is how upstream's own specs write text. It was refused here, as the script didn't mount the library `text`, and a real build does | Mounts what `bazel/antt.bzl` mounts |
| 6 | P, SPEC-IN-ANTT and the examples | Nothing says that `bytes "…"` exists. The example writes `[ 102, 105, 114, … ]` with a comment. The same for `record r { field = v }` | open |
| 7 | P, SPEC-IN-ANTT | `48 + n ∷ rest` is `48 + (n ∷ rest)`. SPEC-PATTERNS mentions it among proof habits, where nobody looks while writing a spec | open |
| 8 | P, TRUTH-AND-GOLDENS | Only files named in the command are hashed. If a script wraps the original, the original has to be an argument of the script, or a new version goes unnoticed | open |
| 9 | P, TRUTH-AND-GOLDENS | No advice for real inputs that are private. They can't go into goldens, but comparing both programs on them in place is the best test there is | open |
| 10 | P, SPEC-EXTRACTION | "Run it, don't read it" paid off twice in an hour. The query says that a missing blocker blocks, and the import has removed the dependency before. And metadata with `1e999` is refused | Example to add |
| 11 | P, SKILL.md | The crates of the example are `ledger/`, `shell/`, `tool/`, and the index names only the folder above them. I guessed wrong paths | open |
| 12 | P, port-scaffold.sh | It makes one crate with the port's name, and ARCHITECTURE wants three. Nothing says how the one becomes the three | open |
| 13 | P, PLAN template | "License" has no room for the question that matters: may this port be published, and by whom | open |
| 14 | P, check-spec.sh | One refused equation with a list of 1,000 bytes prints 70 kB. With 36 of them the message that matters is lost | open |
| 15 | P, SPEC-IN-ANTT | "An equation costs a fraction of a second" held for a program 20 times as large as the examples: 528 equations through a JSON parser, a graph and a printer take 5 s. Before that I didn't trust it | Number to add |

What worked as written: the order of the phases. The spec was right on 416 of 423 goldens at its first complete check, the other 7 were
agreed refusals, and there was no line of Rattle yet.
