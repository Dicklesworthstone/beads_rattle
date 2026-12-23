# The width of a text, as `br` 0.7.6 has it

`br` asks the crate `unicode-width`, version **0.2.2** (the binary names it). `width.tsv` beside this page is made from that crate's own table by a small program
of the coordinator. Don't edit it by hand.

**Why it is needed**: of 120,000 real issues one in three has a line of more than 100 bytes with a character beyond ASCII, most often `—`, `§`, `→`, `–`, `…`, `−`, `≤`, `×`.

## The rule

The width of a text is the sum over its characters, by the class that `width.tsv` gives:

| Code | A character of this class | Counts |
|---|---|---|
| (not in the table) | every other one, ASCII letters among them | 1 |
| `0` | such as a combining accent, or U+FE0F itself | 0 |
| `2` | such as `中` | 2 |
| `3` | such as `⚠`, `©`, and also the ASCII characters `0` to `9`, `#` and `*` | 2 if U+FE0F stands right after it, else 1 |
| `4` | such as `✅`, `🚀` | 2 |
| `9` | such as U+200D, a flag's letters, a skin color, Arabic alef | the text is refused (DISC-036): here the crate looks at the neighbours |

Checked against the crate itself: 96,369,150 texts that the rule answers, 0 wrong: each character beside each odd one, before and after U+FE0F, and 3 million random
texts. Of 124,681 real issues 8 have a character of class 9 in such a line. So DISC-036 is that class alone, and its row says those numbers.

## What it means for `show`

- `wrap_body` measures the whole line, the indent and each word. Refuse only where a **body or comment line is longer than the width in bytes** and holds a character of class
  9. (A line that isn't longer in bytes can't be wider: no character counts more than its bytes. That holds for class 3 with U+FE0F too.)
- The indent is what `trim_start` takes off: all Unicode white space, not only blanks and tabs. Look at what `Text.antt` has for it.
- Decode UTF-8 in the spec as the other modules do (`parts_of`, `Text.antt`): `rg` before you write a decoder.

## How to have the table in the port

One generator, `slices/01-text-show/width.py`, reads `width.tsv` and writes two files, each with a first line that says so: `beads_rattle/specs/WidthTable.antt` (a list of
`from`, `to`, `code`) and `beads_rattle/src/width_table.rt` (the same as a constant). The function that looks a character up has the contract `result ≡` the spec's lookup
in the spec's list. A plain walk through the 742 or so rows is fast enough, and easy to prove. ASCII first: a byte below 128 needs no table but for class 3.

Cases: each class alone, class 3 with and without U+FE0F, a wide character at the edge of the width, a word that is just as wide as what is left and one more, an
indent of odd white space, class 9 refused, class 9 in a short line answered, with `--no-wrap` answered. Wrong specs: each code taken for another one.
