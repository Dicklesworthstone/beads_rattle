# S109: slice 89-close-regex: `close_policy.require_close_reason.regex` of `.beads/policy.yaml`, which `br` gives to the library
# `regex` 1.13.1. Before this slice the port refused each close under a policy with one (DISC-025).

_S89_ISSUES = jsonl(issue("a-1"), issue("a-2"), issue("a-3", status="closed", closed_at=T))


def _s89_policy(pattern, least=0, more="", before=""):
    """The policy with this pattern: a str is written as YAML's quoted text, anything else as the text of its one item."""
    said = json.dumps(pattern, ensure_ascii=False) if isinstance(pattern, str) else pattern[0]
    return (f"{before}close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: {least}\n    regex: {said}\n{more}")


def _s89(name, policy, *args, before=()):
    case("closerx_" + name, bundle(**{"issues.jsonl": _S89_ISSUES, "policy.yaml": policy}), ["@bundle", *before, "close", *args])


def _s89_text(name, pattern, reason):
    _s89(name, _s89_policy(pattern), "a-1", "--reason", reason, "--json")


_S89_FIXED = "^(fixed|done) in v[0-9]+$"
_S89_BYPASS = ("a-1", "--reason", "short", "--bypass-policy", "--bypass-reason", "because")
_S89_REFERENCES = "  require_typed_references:\n    enabled: true\n"

# The rule: found or not, anywhere in the reason or at its ends, on the reason without the white space around it, or on none
_s89_text("found", _S89_FIXED, "fixed in v12")
_s89_text("not_found", _S89_FIXED, "fixed in vx")
_s89("not_found_text", _s89_policy(_S89_FIXED), "a-1", "--reason", "fixed in vx")
_s89("not_found_tty", _s89_policy(_S89_FIXED), "a-1", "--reason", "fixed in vx", before=["@tty"])
_s89("not_found_toon", _s89_policy(_S89_FIXED), "a-1", "--reason", "fixed in vx", "--format", "toon")
_s89("not_found_quiet", _s89_policy(_S89_FIXED), "a-1", "--reason", "fixed in vx", "--quiet")
_s89_text("inside", "v[0-9]", "all in v1 now")
_s89_text("trimmed", "^short$", "  short\t ")
_s89("no_reason", _s89_policy("^$"), "a-1", "--json")
_s89("no_reason_not_found", _s89_policy("x"), "a-1", "--json")
_s89_text("blank_reason", "^$", "  ")
_s89_text("empty_pattern", "", "q")
_s89("null", _s89_policy(["null"]), "a-1", "--reason", "q", "--json")
_s89("number", _s89_policy(["12"]), "a-1", "--reason", "x12", "--json")
_s89("list", _s89_policy(["[a]"]), "a-1", "--reason", "x12", "--json")
_s89("disabled", "close_policy:\n  require_close_reason:\n    enabled: false\n    regex: \"(\"\n", "a-1", "--reason", "q", "--json")
_s89("disabled_text", "close_policy:\n  require_close_reason:\n    enabled: false\n    regex: \"(\"\n", "a-1", "--reason", "q")

# Beside the other rules, for several issues, and with the options of `close`
_s89("too_short_too", _s89_policy("zzz", 30), "a-1", "--reason", "short", "--json")
_s89("too_short_too_text", _s89_policy("zzz", 30), "a-1", "--reason", "short")
_s89("three_rules", _s89_policy("zzz", 30, _S89_REFERENCES), "a-1", "--reason", "short", "--json")
_s89("three_rules_text", _s89_policy("zzz", 30, _S89_REFERENCES), "a-1", "--reason", "short")
_s89("two_ids", _s89_policy("zzz"), "a-1", "a-2", "--reason", "short", "--json")
_s89("two_ids_text", _s89_policy("zzz"), "a-1", "a-2", "--reason", "short")
_s89("closed_already", _s89_policy("zzz"), "a-3", "--reason", "short", "--json")
_s89("closed_and_open", _s89_policy("zzz"), "a-3", "a-1", "--reason", "short", "--json")
_s89("nobody", _s89_policy("zzz"), "a-9", "--reason", "short", "--json")
_s89("force", _s89_policy("zzz"), "a-1", "--reason", "short", "--force", "--json")
_s89("no_db", _s89_policy("zzz"), "a-1", "--reason", "short", "--no-db", "--json")
_s89("no_db_found", _s89_policy("(?i)SHORT"), "a-1", "--reason", "short", "--no-db", "--json")
_s89("bypass", _s89_policy("zzz", before="allow_bypass: true\n"), *_S89_BYPASS, "--json")
_s89("bypass_text", _s89_policy("zzz", before="allow_bypass: true\n"), *_S89_BYPASS)
_s89("bypass_broken", _s89_policy("[", before="allow_bypass: true\n"), *_S89_BYPASS, "--json")
_s89("bypass_broken_text", _s89_policy("[", before="allow_bypass: true\n"), *_S89_BYPASS)
_s89("bypass_three", _s89_policy("zzz", 30, _S89_REFERENCES, "allow_bypass: true\n"), *_S89_BYPASS)

# The library's language: classes, their operations, Perl's and Unicode's classes, repetition, assertions, flags, escapes, groups
for _name, _pattern, _there, _not in (
        ("ascii_class", "^[[:alpha:]_-]+[^\\d\\s]$", "ab_-c", "ab_-3"),
        ("ascii_class_negated", "^[[:^digit:]]+$", "abc", "ab1"),
        ("class_and", "^[a-z&&[^aeiou]]+$", "xyz", "xaz"),
        ("class_minus", "^[a-g--c-e]+$", "abfg", "abc"),
        ("class_either", "^[a-g~~e-k]+$", "abhk", "abf"),
        ("class_marks", "^[]a^-]+$", "]a^-", "]b"),
        ("perl_unicode", "^\\w+ \\d+\\s\\W$", "größe ٣ !", "größe x !"),
        ("script", "^\\p{Greek}+$", "αβγ", "αbγ"),
        ("script_more", "^\\p{scx=Hira}+$", "ひー", "カ"),
        ("letter_kind", "^\\p{Lu}\\p{Ll}\\P{L}\\pN$", "Äß-٣", "ää-٣"),
        ("no_case", "(?i)^straſſe k$", "STRASSE \u212a", "STRAßE K"),
        ("no_case_ascii", "(?i-u)^k$", "K", "\u212a"),
        ("dot", "^a.c$", "a語c", "a\nc"),
        ("dot_all", "(?s)^a.c$", "a\nc", "ac"),
        ("lines", "(?m)^b$", "a\nb\nc", "a\nbc"),
        ("lines_crlf", "(?mR)^b$", "a\r\nb\r\nc", "a\r\nbc"),
        ("spaced", "(?x)^ a [b\\ ] \\# # what follows\n c $", "a #c", "a # c"),
        ("counted", "^a{2,3}(bc){2}d{0,1}e{1,}$", "aabcbcee", "abcbce"),
        ("lazy", "^(a+?)(b*?)(c??)d$", "aabbcd", "abcc d"),
        ("swapped", "(?U)^a+?b*$", "aab", "ba"),
        ("word_ends", "\\bv1\\b", "in v1.", "in v12"),
        ("word_starts", "\\b{start}v1\\b{end-half}", "in v1.", "inv1"),
        ("word_marks", "\\<do\\>", "to do it", "redo it"),
        ("inside_word", "\\Bend\\B", "bender", "end"),
        ("escapes", "^\\x41\\x{1F600}\\u0042\\t\\.\\-$", "A\U0001f600B\t.-", "A\U0001f600B .-"),
        ("groups", "^(?P<a>x)(?<b>y)(?:z)(?i:Q)$", "xyzq", "XYZq"),
        ("either", "^(|a|bc)(?:d||e)$", "bcd", "bb"),
        ("text_ends", "\\Aab\\z", "ab", "abb")):
    _s89_text("way_" + _name, _pattern, _there)
    _s89_text("way_" + _name + "_not", _pattern, _not)

# What the library refuses: what is wrong, and where, with a line of marks under the pattern
for _name, _pattern in (
        ("group_open", "(unclosed"), ("group_close", "a)b"), ("class_open", "a[b"), ("class_open_end", "[a\\"), ("class_range", "[z-a]"),
        ("class_range_kind", "[a-\\d]"), ("class_ascii", "[[:foo:]]"), ("repeat_nothing", "*a"), ("repeat_nothing_group", "(+)"),
        ("count_nothing", "{2}"), ("count_turned", "a{3,2}"), ("count_open", "a{2"), ("count_empty", "a{}"), ("count_large", "a{4294967296}"),
        ("escape", "\\q"), ("escape_end", "a\\"), ("backreference", "(a)\\1"), ("look_ahead", "a(?=b)"), ("look_behind", "(?<!a)b"),
        ("name_twice", "(?P<a>x)(?P<a>y)"), ("name_empty", "(?P<>x)"), ("name_wrong", "(?P<1a>x)"), ("name_open", "(?P<ab"),
        ("flag", "(?z)a"), ("flag_twice", "(?ii)a"), ("flag_minus", "(?i-)a"), ("flag_minus_twice", "(?i--s)a"), ("flag_open", "(?i"),
        ("property", "\\p{Foo}"), ("property_value", "\\p{sc=Foo}"), ("property_open", "\\p{Greek"), ("hex", "\\xZZ"), ("hex_open", "\\x{41"),
        ("hex_empty", "\\x{}"), ("hex_large", "\\x{110000}"), ("bytes", "(?-u)\\xff"), ("bytes_class", "(?-u)[^a]"), ("word_mark", "\\b{foo}"),
        ("lines", "a\n(b\nc"), ("lines_two_places", "(?P<n>a)\nb\n(?P<n>c)"), ("wide", "日本(語"), ("deep", "(" * 260 + "a" + ")" * 260),
        ("large", "\\w{400}"), ("large_nested", "((a{100}){100}){100}")):
    _s89_text("bad_" + _name, _pattern, "short")
for _name, _pattern in (("group_open", "(unclosed"), ("lines", "a\n(b\nc"), ("wide", "日本(語"), ("controls", "a\tb\x1b[31m("), ("large", "\\w{400}")):
    _s89(f"bad_{_name}_text", _s89_policy(_pattern), "a-1", "--reason", "short")
_s89("bad_first", _s89_policy("(", 30), "a-1", "a-2", "--reason", "short", "--json")
_s89("bad_closed_already", _s89_policy("("), "a-3", "--reason", "short", "--json")

# `epic close-eligible` has a reason of its own, "All children completed", and the rule holds for it, too
_S89_EPIC = jsonl(issue("a-1", issue_type="epic"), issue("a-2", status="closed", closed_at=T, dependencies=[dep("a-2", "a-1", "parent-child")]))
for _name, _pattern in (("found", "^All children"), ("not_found", "zzz"), ("bad", "(")):
    case("closerx_epic_" + _name, bundle(**{"issues.jsonl": _S89_EPIC, "policy.yaml": _s89_policy(_pattern)}), ["@bundle", "epic", "close-eligible", "--json"])

# Commands that this rule doesn't hold up
case("closerx_other_update", bundle(**{"issues.jsonl": _S89_ISSUES, "policy.yaml": _s89_policy("(")}), ["@bundle", "update", "a-1", "--title", "New", "--json"])
case("closerx_other_list", bundle(**{"issues.jsonl": _S89_ISSUES, "policy.yaml": _s89_policy("(")}), ["@bundle", "list", "--json"])
