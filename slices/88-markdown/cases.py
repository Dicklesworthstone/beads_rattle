# S108: a description in Markdown, as `show` draws it on a terminal (`mdtext_`). `br` reads it with pulldown-cmark 0.13.4 and draws it with
# rich_rust 0.2.3. The panel is 80 columns wide, its text 76. Each text puts one part of the grammar beside its neighbours, since most of
# the rules say what one mark does to the next.


def _md_case(name, text, *words, **more):
    case("mdtext_" + name, jsonl(issue("a-1", title="t", description=text, **more)), ["@tty", "show", "a-1", *words])


# S108.1: paragraphs, breaks, headings, rules
_md_case("breaks", "# one\nsoft\nbreak  \nhard\\\nhard too   \n\n\n\nafter  many\tblank **lines**  ")
_md_case("headings", "# a #\n## b ##  \n### c \\#\n#### d#\n##### e\n###### f ######\n####### no\n#no\n#\n##\n# ")
_md_case("heading_in_text", "text\n# heading\ntext **right** behind\n## *all* `of` [it](u)")
_md_case("underlined", "One\n===\n\nTwo *em*\nlines\n---\n\n===\n\nthree\n= =\n\n    four\n---\n\n> five\n---\n- six\n---")
_md_case("rules", "**a**\n***\n---\n_ _ _\n - - -\n* *\n--\n-*-\n__\n   ***\n    ***\nb\n***\nc")
_md_case("definitions_only", "[a]: b\n\n[c]: <d e> 'f'\n")

# S108.2: emphasis
_md_case("emphasis", "*a* _b_ **c** __d__ ***e*** ___f___ *g **h** i* **j *k* l** *m**n**o*")
_md_case("emphasis_in_words", "a*b*c a_b_c a**b**c a__b__c snake_case_name _a_b_ __a__b __a_b__ *a*b a*b* 2*3*4 _(a)_b (_a_)")
_md_case("emphasis_beside_marks", "**a.**b *(*a)* *\u2014a* a*\"b\"* \u2014*a* *a\u2014*b **\u6f22**\u5b57 **\u6f22\u300d**\u5b57 *\u00a0a* $*a* \u20ac*a*b")
_md_case("emphasis_left_open", "*a **b* c** **a *b** c* *a ** b* ***a** b* ***a* b** **a* *a** * a * ** a ** ****a****\n\n*a\n\nb*")
_md_case("emphasis_of_three", "*foo**bar**baz* **foo*bar*baz** foo***bar***baz ***foo bar**baz* **a*** ***a* *a***b**")
_md_case("strike", "~~a~~ ~b~ ~~c~ ~d~~ ~~~e~~~ ~~f *g~~ h* a~~b~~c ~~ i~~ ~~j ~~ *~~k~~*")

# S108.3: escapes and entities
_md_case("escapes", "\\*a\\* \\_b\\_ \\`c\\` \\[d\\](e) \\\\ \\a \\  \\# \\& \\&amp; \\~~f~~ \\<b> \\!\\[ \\| \\\"")
_md_case("escaped_heading", "\\# no heading\n\\- no item\n1\\. no item\n\\> no quote\n\\``` no block\n**a**\\")
_md_case("entities", "&amp; &lt;b&gt; &copy; &auml; &#35; &#x23; &#X41; &quot;**a**&quot; &nbsp;| &ngE; &frac34; &AMP &ampa; &nope; &;")
_md_case("entity_codes", "&#0; &#xD800; &#1114112; &#x10FFFF; &#12345678; &#x1234567; &#; &#x; &#xg; &#65 &#128640; **a**")
_md_case("entity_marks", "&#42;a&#42; &#42; b &#91;a](b) &#35; c &#96;a&#96; **a**&#9;b")
_md_case("entity_controls", "**a** &#7;b&#27;[31mc &#8;d &#127;e &#155;f")
_md_case("entity_line_ends", "**a** &#10;b &#13;c &NewLine;d &Tab;e")

# S108.4: code
_md_case("code_spans", "`a` `` b`c `` ` d ` `  e  ` ` ` `  ` `` ` `` `f\ng` `h` `i``j` ``k` `*l*` *`m`* `\\`n`")
_md_case("code_left_open", "`a **b** ``c ```d` e `` f\n\n`g **h**")
_md_case("code_fences", "```\na\n  b\n\n\n```\n~~~ python x\nc ```\n~~~\n````\n```\n````\n``` a`b\nd\n```\ne")
_md_case("code_fence_indents", "  ```\n  a\n    b\n c\n  ```\n   ~~~~\nd\n~~~\n ~~~~~\n    ```\n    e\n    ```\n\n```\nleft open\n")
_md_case("code_indented", "**a**\n    no code\n\n    b\n\n      c\n\n\td\n\n\n    e  \n\nf\n\n \tg")
_md_case("code_with_marks", "```\n**a** &amp; \\* <b> [c](d)\n\ttab\n\u6f22\u5b57 \U0001f680\n```\n\n```rust\n```\n\n```\n\n```")
_md_case("code_too_long", "```\n" + "0123456789" * 9 + "\nword " * 1 + "word " * 20 + "\n```\n\n`" + "code " * 20 + "`")

# S108.5: links, images, addresses
_md_case("links", "[a](b) [c](<d e>) [f](g \"h\") [i](j 'k') [l](m (n)) [](o) [p]() [q](<>) [r](s(t)u) [v](w\\)x) [*y* `z`](a \"b\\\"c\")")
_md_case("links_wrong", "[a](b c) [d] (e) [f](g \"h) [i](<j) [k](l [m](n o) [p](<q\nr>) [s](t(u) [v](\"w\" x)")
_md_case("links_in_links", "[a [b](c) d](e) [[f]](g) ![h [i](j) k](l) [![m](n)](o) [p *q](r) s* *[t*](u) [v`](w)`")
_md_case("references", "[a] [A][] [b][a] [a][c] [C  c] [\u00c9] [\u1e9e] [nope] [a](x) [a] (y) ![a] ![d][a] [b][nope]\n\n[a]: one\n[c  C]: two\n[\u00e9]: three\n[ss]: four\n[a]: later")
_md_case("reference_forms", "[a] [b] [c] [d] [e] [f] [g] [h]\n\n[a]: <x y> 'z'\n[b]:\nu\n[c]: v\n  \"w\nw\"\n[d]: v \"w\" x\n[e]: v\n\"w\" x\n[f]:\n\n[g]: v 'w\n\ntext\n[h]: u")
_md_case("reference_places", "> [a]: quoted\n\n- [b]: listed\n- c\n\n# [d]: heading\n[e]: behind\n[e]\n\n[a] [b] [d] [e]")
_md_case("images", "![a](b) c ![**d** e](f 'g') ![](h) ![i\nj](k) ! [l](m) \\![n](o) !![p](q)")
_md_case("addresses", "<https://a.b/c?d=e&f=g> <mailto:a@b.c> <a@b.c> <a.b-c@d-e.f> <a@b> <x:y> <m2:z> <ab:> <a b:c> <https://a b> <a@-b.c> https://plain.a/b_c_d")
_md_case("notes", "a[^1] b[^2] [^3] ![^1] [^1](u)\n\n[^1]: one **1**\n[^2]:\n    two\n\n    more\n\nc\n[^ 4]: no")

# S108.6: quotes and lists
_md_case("quotes", "> a\nb\n> c\n\n>d\n>\n> e\n\n> > f\n> g\n>> h\n\n> # i\n> - j\n>   k\n>\n> ```\n> l\n> ```\n    > no\n>     m")
_md_case("lists", "- a\n- b\n\n\n- c\n* d\n+ e\n+f\n-\n- g\n\n  h\n\n i\n1. j\n2) k\n3) l\n7. m\n7. n")
_md_case("list_numbers", "0. a\n1. b\n\n003. c\n4. d\n\n123456789. e\n1234567890. f\n\ntext\n2. no item\n1. an item\n\n-1. no")
_md_case("list_starts", "text\n- a\ntext\n* \ntext\n1.\ntext\n14. b\ntext\n1) c")
_md_case("lists_in_lists", "- a\n  - b\n    - c\n      d\n   - e\n  1. f\n\n     g\n- - h\n  - - i\n- # j\n- > k\n  l\n1. - m\n   2. n")
_md_case("list_tight_and_loose", "- a\n- b\n\n  c\n- d\n\n- e\n\n1. f\n   ```\n   g\n   ```\n2. h\n\n       i\n\n   j")
_md_case("list_indents", "-   a\n\n    b\n-     c\n\n- \td\n-\te\n  -  f\n     g\n    h\n -\n   i\n\n10. j\n    k\n   l")
_md_case("tasks", "- [ ] a\n- [x] b\n- [X] c\n- [y] d\n- [ ]e\n- [ ]\n- [x]\tf\n1. [x] g\n- [ ] [x] h\n-  [ ] i\n- \\[ ] j\n- [ ] \n\n  k\n\n[x] l")
_md_case("tasks_in_quotes", "> - [x] a\n>   b\n> [ ] c\n\n- > [ ] d\n- [ ] > e\n- [ ] # f\n- [ ]\n  g")
_md_case("list_wrap", "- " + "alpha beta " * 9 + "\n  1. " + "gamma  delta " * 9 + "\n     > " + "epsilon " * 14 + "\n- [x] " + "zeta " * 20 + "\n- " + "x" * 90)

# S108.7: tables
_md_case("table", "| a | b | c | d |\n|---|:--|:-:|--:|\n| 1 | 2 | 3 | 4 |\n| long cell | x | long cell | long cell |\n|e|\n|1|2|3|4|5|\nafter")
_md_case("table_marks", "a | **b** `c|d` | e\\|f\n-|-|-\n*g* | [h](i) | ~~j~~<br>k\n&amp; | ![l](m) | `n\\|o`\n\\| | <p@q.r> | s")
_md_case("table_cells", "a | **b** `c` | e\\|f `n\\|o`\n-|-|-\n*g* | [h](i) | ~~j~~<br>k  \n&amp; | ![l](m) | ``p ` q``\n\\| | <p@q.r> | [s][t] \\*u\\* http://v\n\n[t]: w")
_md_case("table_wrong", "| a | b |\n|---|\n| 1 | 2 |\n\n| a |\n| - | - |\n\na\n-\n\n| a |\n|:-:|\n\n|a|b\n|-|-|x\n\n||\n|-|\n\n| \\| |\n|-|-|")
_md_case("table_ends", "text\n| a | b |\n|---|---|\n| 1 | 2 |\n> quote\n\n| c |\n|---|\n# heading\n\n| d |\n|---|\n- item\n\n| e |\n|---|\n\n| f |")
_md_case("table_places", "- | a | b |\n  |---|---|\n  | 1 | 2 |\n\n> | c |\n> |---|\n> | \u6f22\u5b57 |\n> | \U0001f680 e\u0301 |\n\n    | d |\n    |---|")
_md_case("table_too_wide", "| a | b |\n|---|---|\n| " + "word " * 12 + "| " + "more " * 8 + "|")

# S108.8: HTML is left out
_md_case("html_inline", "a <b>c</b> <br/> <x-y z='1' \"2\"> <d e=f g = \"h\ni\"> <!-- j --> <!---> k --> <?l?> <!M n> <![CDATA[o]]> </p > <1> <q r='s> **t** </ u>")
_md_case("html_blocks", "<div>\n**a**\n</div>\n\n**b**\n<p>c\n\n  <table><tr>\n\n    <td>d\n\n<x-y>\ne\n\n<x-y> f\n\ng\n<x-y>\nh")
_md_case("html_ends", "<!-- a\n\n**b** --> c\nd\n\n<pre>\n\n*e*\n</pre>\n<?f\n\ng?>\n<!H\ni>\nj\n<![CDATA[\n\nk]]>\n<script>\nl")
_md_case("html_spaces", "   <div>\n  a\n  </div>\n\n- <div>\n    b\n\n> <!--\n>   c\n> -->\n>  d")

# S108.9: how a line breaks and where it is cut. Two spaces at a break, wide characters at the last cell, a line of nothing but wide spaces.
_WORDS = "One sentence ends here.  Another begins.  And one more follows it.  Then the next.   Three spaces.    Four spaces now.  End."
_md_case("wrap_two_spaces", _WORDS + "  " + _WORDS)
_md_case("wrap_two_spaces_marked", "**a** " + _WORDS + "  " + _WORDS)
# Full lines, then more than one space: the spaces beyond the first take cells from the next line, which would just fit without them
_FULL = "a" * 70 + " aaaaa" + "  " + "b" * 10 + " " + "c" * 65 + "   " + "d" * 9 + " " + "e" * 65 + "  " + "f" * 10 + " " + "g" * 64
_md_case("wrap_full_lines", _FULL)
_md_case("wrap_full_lines_marked", _FULL + "\n\n**h**")
_md_case("wrap_wide", "a" + "\u6f22" * 60 + " " + "\u5b57\u3000" * 30, notes="x")
_md_case("wrap_wide_marked", "# a" + "\u6f22" * 60 + "\n\n- b" + "\u6f22" * 60 + "\n\n**c**" + "\U0001f680" * 45)
_md_case("wrap_wide_spaces", "a\n" + "\u3000" * 40 + "\nb")
_md_case("wrap_wide_spaces_marked", "**a**\n\n" + "&#x3000;" * 40 + "\n\n- &#x3000;" + "\u3000" * 40 + "\n\nb")
_md_case("wrap_no_width", "**" + "a" * 75 + "\u200d**&#7; " + "b" * 75 + "e\u0301\u0301 c")
_md_case("cut_wide", "a" + "\u6f22" * 60, "--no-wrap")
_md_case("cut_wide_marked", "**a**" + "\u6f22" * 60 + "\n\n**" + "b" * 76 + "**&#7;\u200d\n\n" + "c" * 77, "--no-wrap")

# S108.10: which descriptions are read as Markdown, and where one is drawn
_md_case("in_details", "# plan\n- step", design="**not** read", notes="- nor this", acceptance_criteria="- [ ] nor `this`", comments=[comment("a-1", text="**no**")])
_md_case("line_ends", "# a\r\n- b\r\n- c  \r\nd\\\r\ne\r\r\n```\r\nf\r\n```\r\n| g |\r\n|---|\r\n| h |")
_md_case("controls", "# a\x07b\n- c\x1b[31md\n\n`e\x7ff`\tg \u0085h \u2028i \u202ej\ufeff")
_md_case("control_nul", "# a\n`b\x00c`")
_md_case("only_spaces", "# \u3000  \n  ")
# `--no-wrap` is a word of `show`. The two cases of slice 68 that give it before `show` only see the wrong use.
_md_case("item_not_wrapped", "* " + "alpha beta " * 9 + "\n- [x] " + "gamma " * 16, "--no-wrap")
_md_case("plain_not_wrapped", "alpha beta " * 9, "--no-wrap")
case("mdtext_two_issues", jsonl(issue("a-1", description="# one\n[a]\n\n[a]: b"), issue("a-2", description="**two** [a]"), issue("a-3", description="plain [a]")),
     ["@tty", "show", "a-1", "a-2", "a-3"])
case("mdtext_piped", jsonl(issue("a-1", description="# one\n- **two** &amp; `three`")), ["show", "a-1"])
case("mdtext_no_color", jsonl(issue("a-1", description="# one\n- **two** &amp; `three`")), ["@tty", "--no-color", "show", "a-1"])
