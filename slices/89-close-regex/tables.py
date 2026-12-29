"""tables.py REGEX_SYNTAX_FOLDER: the Unicode tables of regex-syntax 0.8.11, with which br 0.7.6 reads a close reason's `regex`, as
the port's shell/src/regex/tables.rt. Writes the file to standard output:

    python3 -I slices/89-close-regex/tables.py ~/.cargo/registry/src/*/regex-syntax-0.8.11 > shell/src/regex/tables.rt

A set of characters is one line: the kind of the property, the name that the library gives it, and its ranges in hex, each as the gap
since the end of the range before it and, if it holds more than one character, its length less one (`41-19 6-19` is A-Z and a-z).
"""
import pathlib
import re
import sys

CHAR = r"'(\\u\{[0-9a-fA-F]+\}|\\x[0-9a-fA-F]{2}|\\.|[^\\])'"
ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "0": "\0", "\\": "\\", "'": "'", '"': '"'}
# The kinds as regex.rt names them, and the file of each
KINDS = [("Age", "age"), ("Binary", "property_bool"), ("General_Category", "general_category"),
         ("Grapheme_Cluster_Break", "grapheme_cluster_break"), ("Script", "script"), ("Script_Extensions", "script_extension"),
         ("Sentence_Break", "sentence_break"), ("Word_Break", "word_break")]


def code(text):
    if text.startswith("\\u"):
        return int(text[3:-1], 16)
    if text.startswith("\\x"):
        return int(text[2:], 16)
    return ord(ESCAPES[text[1]] if text.startswith("\\") else text)


def constants(text):
    """Each `pub const NAME: … = &[…];` that holds ranges."""
    found = {}
    for name, body in re.findall(r"pub const (\w+): &'static \[\(char, char\)\]\s*=\s*&\[(.*?)\];", text, re.S):
        pair = rf"\({CHAR},\s*{CHAR}\)"
        ranges = [(code(a), code(b)) for a, b in re.findall(pair, body, re.S)]
        assert not re.sub(pair, "", body, flags=re.S).replace(",", "").strip(), name
        assert all(a <= b for a, b in ranges) and all(x[1] < y[0] for x, y in zip(ranges, ranges[1:])), name
        found[name] = ranges
    return found


def by_name(text):
    body = re.search(r"pub const BY_NAME:.*?=\s*&\[(.*?)\];", text, re.S).group(1)
    pairs = re.findall(r'\(\s*"(\w+)",\s*(\w+),?\s*\)', body)
    assert len(pairs) == body.count("(")
    return pairs


def spelled(ranges):
    said, last = [], 0
    for first, end in ranges:
        said.append(f"{first - last:x}" + (f"-{end - first:x}" if end > first else ""))
        last = end
    return " ".join(said)


def quoted(line):
    assert '"' not in line and "\\" not in line and line.isascii(), line
    return f'    "{line}",'


def main():
    folder = pathlib.Path(sys.argv[1])
    assert re.search(r'^version = "0\.8\.11"$', (folder / "Cargo.toml").read_text(), re.M), "another version of regex-syntax"
    tables = folder / "src/unicode_tables"
    read = lambda name: (tables / f"{name}.rs").read_text(encoding="utf-8")
    out = ["//! The Unicode tables of regex-syntax 0.8.11 (Unicode 16.0.0, under the Unicode License v3), as slices/89-close-regex/tables.py",
           "//! writes them: don't edit.", "",
           "/// The names of properties: as they are looked up, and the property's own.", "pub(super) static NAMES: &[&str] = &["]
    names = re.findall(r'\(\s*"([^"]+)",\s*"([^"]+)",?\s*\)', read("property_names"))
    assert len(names) == read("property_names").count('("')
    out += [quoted(f"{said} {name}") for said, name in names]
    out += ["];", "", "/// The names of a property's values: the property, the name as it is looked up, and the value's own.",
            "pub(super) static VALUES: &[&str] = &["]
    count = 0
    text = read("property_values")
    for prop, body in re.findall(r'\(\s*"(\w+)",\s*&\[(.*?)\],?\s*\)', text, re.S):
        for said, name in re.findall(r'\(\s*"([^"]+)",\s*"([^"]+)",?\s*\)', body):
            out.append(quoted(f"{prop} {said} {name}"))
            count += 1
    assert count * 2 + len(re.findall(r'^        "\w+",$', text, re.M)) + len(re.findall(r'^    \("\w+", &\[', text, re.M)) == text.count('"') // 2
    out += ["];", "", "/// The sets of characters.", "pub(super) static SETS: &[&str] = &["]
    for kind, name in KINDS:
        found = constants(read(name))
        for said, constant in by_name(read(name)):
            out.append(quoted(f"{kind} {said} {spelled(found[constant])}"))
    (word,) = constants(read("perl_word")).values()
    out.append(quoted(f"Perl Word {spelled(word)}"))
    out += ["];", "", "/// The other cases of a character (simple folding): the character, then those that it stands for as well, in hex.",
            "pub(super) static FOLDS: &[&str] = &["]
    text = read("case_folding_simple")
    folds = re.findall(rf"\({CHAR},\s*&\[(.*?)\]\)", text, re.S)
    assert len(folds) == text.count("&[") - 1
    for one, others in folds:
        out.append(f"{code(one):x} " + ",".join(f"{code(other):x}" for other in re.findall(CHAR, others)))
    start = len(out) - len(folds)
    rows = out[start:]
    del out[start:]
    for at in range(0, len(rows), 12):
        out.append(quoted(";".join(rows[at:at + 12])))
    out += ["];"]
    print("\n".join(out))


main()
