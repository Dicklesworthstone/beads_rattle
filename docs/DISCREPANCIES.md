# Differences between the port and the original

Every difference is in this table, or it is a bug in the port. All but the first are of one kind: **`br` answers, and the port
refuses the file**, with status 7 and the number of the line. `differences.tsv` has the cases. None of these forms is in the 246
real trackers on the build machine.

| Number | Input | Original | Port | Why | Agreed by |
|---|---|---|---|---|---|
| DISC-001 | Any input that is refused, and wrong use | An error as JSON on standard output, with status 4, 5, 7 or 8 | One line on standard error, and status 7. For wrong use 2 | `br`'s texts come from its libraries | open |
| DISC-002 | An ignored field with arrays or objects nested deeper than 126 | Ignores it | Refuses | The place in the grammar is one `u128` | open |
| DISC-003 | `\u0000`, or half a surrogate pair, in a field that `br` ignores or doesn't check | Ignores it | Refuses | One rule for all text | open |
| DISC-004 | A date with second 60, one digit for a month, spaces around its parts, an offset without a colon, `UTC`, or U+2212 as its sign | Takes it | Refuses | They aren't RFC 3339, but for second 60 | open |
| DISC-005 | A status with a space, a colon or a byte outside of ASCII. A type of an issue or of a dependency outside of ASCII | Takes it, in lower case by Unicode's tables | Refuses | No table of letters in the port | open |
| DISC-006 | A comment with `revision` | Checks its digests | Refuses | No SHA-256 in the port | open |
| DISC-007 | A dependency on `external:…` | Looks into another project | Refuses | That is another file | open |
| DISC-008 | `external_ref` with white space around it | Trims it | Refuses | Nobody has one | open |
| DISC-009 | A wisp with a dependency or a comment that would be refused elsewhere | Skips the wisp before it looks | Refuses | One rule for all issues | open |
| DISC-010 | `metadata` of a dependency with a number that has an exponent, or more than 300 bytes | Takes it if an `f64` can hold it | Refuses | No floats in the port | open |
| DISC-011 | Two different comments of one issue with one number of 0 or less | Takes both | Refuses | One rule for all numbers | open |
| DISC-012 | `show` or `comments` with a part of an id, or with spaces around it or letters beyond ASCII | Finds the issue if only one fits | Refuses | Hardly anyone does it: of some 3,800 uses with an id in two weeks of sessions, 6 left out the prefix | open |
| DISC-013 | `list --status` with spaces around `all`, or a status or type with letters beyond ASCII | Takes it, in small letters by Unicode's tables | Refuses | No table of letters in the port | open |
| DISC-014 | A comment with a number above 2^62 | Takes it, and fails if two issues have 2^63 - 1 | Refuses | Found late: before, the port answered where `br` fails | open |
| DISC-015 | `show --no-db`, and any command but `ready` and `blocked` in a folder whose `config.yaml` speaks of `inherited_context`, whose `policy.yaml` has `statuses`, or with a `routes.jsonl` | Other fields, other statuses, other folders | Refuses | Three more files that change the answer | open |
| DISC-016 | `search` for a text with bytes beyond ASCII | Finds it, with capital and small letters the same by Unicode's tables | Refuses | No table of letters in the port. Of some 5,400 lines with `br search` in three weeks of sessions, 4 have such a byte | open |

Where one answers and the other refuses: the port refuses in DISC-002 to DISC-016. **No input is known where `br` refuses and the port
answers.** That is no proof, since the proof is about the spec. Looked for by the goldens, 16,000 random files, the table of 4,797 files, and
the real trackers. This page once said "never", and it was wrong: two comments with the number 2^63 - 1 in different issues leave `br` without
a number to give, and its import fails. A case made by hand showed that, and DISC-014 came from it.

## Bugs found in the original

| Input | What it does | What it should do, and who says so | Fixed there, only here, or copied |
|---|---|---|---|
| An issue that is blocked by its own parent, which is blocked | `blocked_by` has the parent twice, and `blocked_by_count` is 2 | Each blocker once, as the name says. Nobody has been asked | copied (S10.1) |
| A dependency on an issue that isn't in the file | It doesn't block. The query has a clause that says that it does | One of the two. Nobody has been asked | copied (S10.2) |
