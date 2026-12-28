
## S108. Descriptions in Markdown on a terminal (slice 88-markdown)

`br show` on a terminal with colors draws a description that has Markdown in it as `rich_rust` 0.2.3 draws what `pulldown-cmark` 0.13.4
reads, with the library's options for tables, footnotes, strikethrough and tasks, and no others. Then `br` breaks the lines itself. The
panel here is 80 columns wide, its text 76.

- **S108.1** Paragraphs are parted by one empty line however many the text has, and a line end inside one is a space. Two spaces or a
  backslash before a line end break the line. A heading has one to six `#` and then a space, a tab or the line's end; closing `#` go if a
  space stands before them. A line of `=` or `-` under a paragraph makes all its lines a heading of level 1 or 2. Three or more `*`, `-` or
  `_` with nothing but blanks between them are a rule, 76 cells wide, unless a paragraph stands above the `-`. A description of nothing but
  definitions of links leaves the panel's text empty.
  Cases: mdtext_breaks, mdtext_heading*, mdtext_underlined, mdtext_rules, mdtext_definitions_only

- **S108.2** `*`, `_` and `~` open and close by what stands on both sides of the whole run of marks: white space, punctuation (also that of
  Unicode) or anything else. `_` does neither inside a word. Where a run could do both, two lengths that add up to a multiple of three don't
  match, unless both are one. Marks that find no partner are text. One and two `~` both strike out, and only a run of the same length closes.
  Cases: mdtext_emphasis*, mdtext_strike

- **S108.3** A backslash takes the meaning of the ASCII punctuation behind it, and is itself text before anything else. An entity is one of
  HTML's 2,125 names with its semicolon, or a number of up to seven digits, or six in hexadecimal; the number 0, a surrogate and one beyond
  Unicode are U+FFFD. What an entity stands for is never a mark. `br` cleans a description of control characters before it reads the
  Markdown, so one that comes in by a number reaches the terminal.
  Cases: mdtext_escape*, mdtext_entit*

- **S108.4** Code between runs of backticks of one length keeps everything but its line ends, which are spaces, and one space on each side if
  both sides have one and there is more than spaces. A fence of three or more backticks or tildes ends at one as long, or at the end of what
  holds it, and its own indent goes from each line. Four spaces make a block, but not under a paragraph. A block is drawn two cells in, on
  a grey ground, and the language behind the fence says nothing.
  Cases: mdtext_code_*

- **S108.5** A link's text is drawn in blue with a line under it, and as a link of the terminal (OSC 8) to its target; the title isn't drawn.
  An image is a small picture and its text. Names of definitions are compared without case, by Unicode's folding, with one space for any
  white space; the first of two definitions counts, wherever it stands. No link lies in another. An address in `<>` is a link, one without
  isn't. The mark of a footnote that is defined isn't drawn, and its text is a paragraph where it stands.
  Cases: mdtext_links*, mdtext_reference*, mdtext_images, mdtext_addresses, mdtext_notes

- **S108.6** A quote has a bar before each of its lines, and one inside another has no second bar. A line of text goes on with a paragraph
  though it lacks the quote's or the item's indent. Under a paragraph of the same place, a bullet or a number starts a list only if the item
  isn't empty and the number is 1; under one of an item that it isn't part of, any does. Another bullet, or `)` for `.`, starts another list; the numbers count up from the first. What stands as
  far in as the item's text belongs to the item. A list whose items an empty line parts is loose: its texts are paragraphs. `[ ]` and
  `[x]` at the start of an item are boxes if white space follows.
  Cases: mdtext_quotes, mdtext_list*, mdtext_tasks*

- **S108.7** A table has a line of dashes under its head with as many columns as the head, else it is text. A row with fewer cells gets empty
  ones, one with more loses them. `\|` is a bar in a cell, also in code. Marks in a cell aren't drawn: the cell has their text, code with
  its backticks. The small picture of an image in a cell stands before the whole table, and its text in the cell. A column is as wide as its
  widest cell, at least three, and a table wider than the panel is broken like any line.
  Cases: mdtext_table*

- **S108.8** HTML isn't drawn, neither tags inside a line nor whole blocks, which go on to an empty line or to the end that their first line
  asks for (`-->`, `</pre>`, `?>`, `>`, `]]>`).
  Cases: mdtext_html_*

- **S108.9** A line breaks behind the last space that it has room for. White space at the break isn't drawn. Where a line is just full and
  more than one space follows, those beyond the first still take cells from the next line, which then breaks that much earlier. A line of
  nothing but white space wider than the panel is one empty line. With `--no-wrap` a line is cut at the last cell; a character two cells
  wide that has room for one of them isn't drawn, and the line stays a cell short. Characters without a width behind the last cell stay
  where the line just fits.
  Cases: mdtext_wrap_*, mdtext_cut_*, mdtext_item_not_wrapped, mdtext_plain_not_wrapped

- **S108.10** Only the description is read as Markdown, not the other texts of an issue, and only on a terminal with colors. Definitions count
  for their own issue alone. The line ends may be CR LF. A description with a NUL is refused by `br`.
  Cases: mdtext_in_details, mdtext_line_ends, mdtext_control*, mdtext_only_spaces, mdtext_two_issues, mdtext_piped, mdtext_no_color
