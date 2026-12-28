# Slice 88-markdown: notes

## What was wrong

The port drew a description in Markdown by a reader of its own, some 870 lines that knew the common forms. All captured cases passed it: 14
of them had Markdown, and none had an entity, a table, a definition of a link, HTML, or marks side by side. Played beside `br` 0.7.6 on
1,037 descriptions of a public tracker, about 8 in 100 were drawn otherwise, and of random texts made of the grammar's own pieces 80 in 100.

`shell/src/markdown.rt` is now the library's own parser, function by function: `pulldown-cmark` 0.13.4 with `ENABLE_TABLES`,
`ENABLE_FOOTNOTES`, `ENABLE_STRIKETHROUGH` and `ENABLE_TASKLISTS`, the four that `rich_rust` 0.2.3 switches on. What the library has for
other options is left out. `MdEmitter` in `shell/src/panels.rt` takes its events as `rich_rust`'s `Markdown::render` does.

- The names of entities, the marks of Unicode and the folding of case come from the library's tables by `tables.py`, which reads the
  sources of `pulldown-cmark` and `unicase` in cargo's folder and writes `shell/src/markdown/tables.rt`. Nobody edits that file.
- Oddities that are the library's and stay: an empty paragraph in a tight item ends all that follows; the first run of backticks without a
  partner isn't remembered; what names of links may add to a text is limited to its length, or 100,000 bytes; one folding of three
  characters gives the third first.
- An image in a table: `rich_rust` writes its picture straight into the output while the table is still being collected.

Two faults of the wrapping turned up beside it, and both were in plain descriptions, too:

- A line of nothing but wide spaces, wider than the panel, gave no line instead of an empty one. The core's `wrap_cuts` (S52.3) had it
  wrong, code and spec alike, from a reading of `Text::wrap_line` that stopped before its last lines.
- A line that just fits lost the characters without a width behind its last cell.

## What is tested and what is proved

The parser and the drawing are in the shell, so they are tested and not proved. The breaks of the lines come from the core's `wrap_cuts`.
Tested on macOS on 2026-12-28 with `br`'s own macOS program in the same run, byte for byte with all escapes:

- the 1,037 public descriptions at widths 9, 55 and 100: all the same;
- 13,600 random texts (seeds 2 to 8), each at one to four widths from 0 to 150: all the same. The program before the change differs in
  341 of 400 (seed 2, width 100);
- random texts with wide characters, odd white space and long words in the fields that are wrapped or cut, nine commands (`show`,
  `comments`, `dep list`, `lint`, `list`, `ready`, `blocked` among them) at 12 widths from 0 to 132: 1,162,000 lines of `br`, all the same;
- the 77 cases of this slice. The program before the change fails 45 of the first 74.

## What the cases can't show

A captured case has a terminal of 24 lines and 80 columns. Other widths are only in the comparison above.

`--no-wrap` is an option of `show` and stands behind it. `revshow_md_nowrap_tty` and `revshow_md_plain_nowrap` (slice 68) have it in front,
so that they are cases of a wrong command line. `mdtext_item_not_wrapped` and `mdtext_plain_not_wrapped` ask what they meant to.
