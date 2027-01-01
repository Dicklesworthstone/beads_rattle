#!/usr/bin/env python3
"""Writes cases.tsv: each case is a name, a command line and an issues.jsonl.

    python3 -I cases.py > cases.tsv

The list that it wrote is what counts. What `br` answers is in goldens.json, and no answer is here.
Names begin with the section of docs/SPEC.md that they are about.
"""
import base64
import gzip
import hashlib
import json
import pathlib
import struct
import zlib

NOW = 1790000000  # 2026-09-21T14:13:20Z, as in legacy/oracle.py
T = "2026-01-02T03:04:05Z"
CASES = []
READY, BLOCKED = ["ready", "--json"], ["blocked", "--json"]


def case(name, text, args=None):
    assert name not in {c[0] for c in CASES}, name
    CASES.append((name, args or READY, text))


def both(name, text):
    case(name + "_ready", text)
    case(name + "_blocked", text, BLOCKED)


def issue(id_, **more):
    """An issue with what is required, and `more`. A value of `...` leaves a field out."""
    row = {"id": id_, "title": id_.upper(), "created_at": T, "updated_at": T, **more}
    return {k: v for k, v in row.items() if v is not ...}


def dep(a, b, kind="blocks", **more):
    row = {"issue_id": a, "depends_on_id": b, "type": kind, "created_at": T, **more}
    return {k: v for k, v in row.items() if v is not ...}


def comment(a, **more):
    row = {"id": 1, "issue_id": a, "author": "me", "text": "hi", "created_at": T, **more}
    return {k: v for k, v in row.items() if v is not ...}


def jsonl(*rows):
    return "".join((r if isinstance(r, str) else json.dumps(r, separators=(",", ":"), ensure_ascii=False)) + "\n"
                   for r in rows)


def raw(*members):
    """One line that says exactly this, after the required fields."""
    head = f'"id":"a-1","title":"x","created_at":"{T}","updated_at":"{T}"'
    return "{" + ",".join([head, *members]) + "}\n"


ONE = jsonl(issue("a-1"))

# ---- S1: the command line
case("cli_limit", jsonl(issue("a-1"), issue("a-2"), issue("a-3")), READY + ["--limit", "2"])
case("cli_limit_zero", jsonl(issue("a-1"), issue("a-2")), READY + ["--limit", "0"])
case("cli_limit_equal", jsonl(issue("a-1"), issue("a-2")), READY + ["--limit", "2"])
case("cli_limit_large", ONE, READY + ["--limit", "18446744073709551615"])
case("cli_limit_bad", ONE, READY + ["--limit", "x"])
case("cli_limit_too_large", ONE, READY + ["--limit", "18446744073709551616"])
case("cli_sort_bad", ONE, READY + ["--sort", "newest"])
case("cli_unknown", ONE, READY + ["--frob"])
case("cli_blocked_sort", ONE, BLOCKED + ["--sort", "oldest"])

# ---- S1.1, S1.9: the line as clap 4.6.7 reads it. Each form of an option once on each command that has it: `=`, a value
# glued to a short name, short names in a cluster, a global option before the command and after it, `--`, aliases, help,
# and the options that the port doesn't take. One file, in which each command has something to say.
LINE = jsonl(issue("a-1", issue_type="bug", labels=["x"], comments=[comment("a-1")], dependencies=[dep("a-1", "a-2")]),
             issue("a-2"), issue("a-3", status="closed", closed_at=T),
             issue("a-4", dependencies=[dep("a-4", "a-5")]), issue("a-5", dependencies=[dep("a-5", "a-4")]))
for name, args in (
        # ready
        ("ready_limit_eq", ["ready", "--limit=1", "--json"]), ("ready_limit_plus", ["ready", "--limit", "+1", "--json"]),
        ("ready_limit_minus", ["ready", "--limit", "-1", "--json"]), ("ready_limit_eq_minus", ["ready", "--limit=-1", "--json"]),
        ("ready_limit_word", ["ready", "--limit=abc", "--json"]), ("ready_limit_zeros", ["ready", "--limit", "0001", "--json"]),
        ("ready_limit_zeros_long", ["ready", "--limit", "0" * 20 + "1", "--json"]),
        ("ready_limit_big", ["ready", "--limit", "99999999999999999999", "--json"]),
        ("ready_limit_empty", ["ready", "--limit=", "--json"]), ("ready_limit_missing", ["ready", "--json", "--limit"]),
        ("ready_sort_eq", ["ready", "--sort=oldest", "--json"]), ("ready_sort_bad", ["ready", "--sort=bogus", "--json"]),
        ("ready_sort_upper", ["ready", "--sort", "Priority", "--json"]),
        ("ready_robot", ["ready", "--robot"]), ("ready_robot_json", ["ready", "--robot", "--json"]),
        ("ready_robot_format", ["ready", "--robot", "--format", "json"]),
        ("ready_robot_format_text", ["ready", "--robot", "--format", "text"]),
        ("ready_format", ["ready", "--format", "json"]), ("ready_format_eq", ["ready", "--format=json"]),
        ("ready_format_text", ["ready", "--format", "text"]), ("ready_format_toon", ["ready", "--format", "toon"]),
        ("ready_format_csv", ["ready", "--format", "csv"]), ("ready_format_bad", ["ready", "--format", "bogus"]),
        ("ready_format_text_json", ["ready", "--format", "text", "--json"]), ("ready_format_twice", ["ready", "--format", "json", "--format", "json"]),
        ("ready_text", ["ready"]), ("ready_quiet", ["ready", "-q", "--json"]), ("ready_quiet_text", ["ready", "-q"]),
        ("ready_wrap", ["ready", "--wrap", "--json"]), ("ready_stats", ["ready", "--stats", "--json"]),
        ("ready_brief", ["ready", "--brief", "--json"]), ("ready_assignee_empty", ["ready", "--assignee", "--json"]),
        ("ready_assignee", ["ready", "--assignee", "me", "--json"]), ("ready_unassigned_assignee", ["ready", "--unassigned", "--assignee", "me", "--json"]),
        ("ready_type_short", ["ready", "-t", "bug", "--json"]), ("ready_deferred_twice", ["ready", "--include-deferred", "--include-deferred", "--json"]),
        ("ready_dashes", ["ready", "--json", "--"]), ("ready_dashes_word", ["ready", "--json", "--", "a-1"]),
        ("ready_word", ["ready", "a-1", "--json"]), ("before_ready", ["--json", "ready"]),
        # blocked
        ("blocked_limit_eq", ["blocked", "--limit=1", "--json"]), ("blocked_robot", ["blocked", "--robot"]),
        ("blocked_format", ["blocked", "--format", "json"]), ("blocked_format_text", ["blocked", "--format", "text"]),
        ("blocked_text", ["blocked"]), ("blocked_quiet", ["blocked", "-q", "--json"]), ("blocked_quiet_text", ["blocked", "-q"]),
        ("blocked_detailed", ["blocked", "--detailed", "--json"]), ("blocked_wrap", ["blocked", "--wrap", "--json"]),
        ("blocked_stats", ["blocked", "--stats", "--json"]), ("blocked_type", ["blocked", "--type", "bug", "--json"]),
        ("blocked_sort_priority", ["blocked", "--sort", "priority", "--json"]), ("before_blocked", ["--json", "blocked"]),
        # show
        ("show_format", ["show", "a-1", "--format", "json"]), ("show_format_eq", ["show", "--format=json", "a-1"]),
        ("show_format_text", ["show", "a-1", "--format", "text"]), ("show_text", ["show", "a-1"]),
        ("show_quiet", ["show", "a-1", "-q", "--json"]), ("show_quiet_text", ["show", "a-1", "-q"]),
        ("show_wrap", ["show", "a-1", "--wrap", "--json"]), ("show_no_wrap", ["show", "a-1", "--no-wrap", "--json"]),
        ("show_wrap_no_wrap", ["show", "a-1", "--wrap", "--no-wrap", "--json"]), ("show_stats", ["show", "a-1", "--stats", "--json"]),
        ("show_dashes", ["show", "--json", "--", "a-1"]), ("show_dashes_option", ["show", "--json", "--", "--all"]),
        ("show_lone_dash", ["show", "--json", "-"]), ("show_no_ids", ["show", "--json"]), ("show_ids_around", ["show", "a-1", "--json", "a-2"]),
        ("show_dash_id", ["show", "--json", "-a-1"]), ("before_show", ["--json", "show", "a-1"]),
        # list
        ("list_eq", ["list", "--status=open", "--json"]), ("list_attached", ["list", "-sopen", "--json"]),
        ("list_short_eq", ["list", "-s=open", "--json"]), ("list_cluster", ["list", "-as", "open", "--json"]),
        ("list_cluster_attached", ["list", "-asopen", "--json"]), ("list_cluster_eq", ["list", "-as=open", "--json"]),
        ("list_json_eq", ["list", "--json=true"]), ("list_eq_empty", ["list", "--status=", "--json"]),
        ("list_abbreviated", ["list", "--stat", "open", "--json"]), ("list_dash_value", ["list", "--status", "-x", "--json"]),
        ("list_status_missing", ["list", "--json", "--status"]), ("list_type_eq", ["list", "--type=bug", "--json"]),
        ("list_type_attached", ["list", "-tbug", "--json"]), ("list_label_eq", ["list", "--label=x", "--json"]),
        ("list_label_attached", ["list", "-lx", "--json"]), ("list_label_short", ["list", "-l", "x", "--json"]),
        ("list_all_short", ["list", "-a", "--json"]), ("list_all_twice", ["list", "-a", "-a", "--json"]),
        ("list_limit_eq", ["list", "--limit=1", "--json"]), ("list_limit_plus", ["list", "--limit", "+1", "--json"]),
        ("list_dashes", ["list", "--json", "--"]), ("list_dashes_word", ["list", "--json", "--", "extra"]),
        ("list_word", ["list", "--json", "extra"]), ("list_help_after_dashes", ["list", "--json", "--", "--help"]),
        ("list_offset_word", ["list", "--offset", "abc", "--json"]), ("list_offset_then_bad", ["list", "--offset", "1", "--bogus", "--json"]),
        ("list_offset", ["list", "--offset", "1", "--json"]), ("list_priority_min_big", ["list", "--priority-min", "300", "--json"]),
        ("list_priority_min_eq_minus", ["list", "--priority-min=-1", "--json"]), ("list_sort", ["list", "--sort", "priority", "--json"]),
        ("list_format", ["list", "--format", "json"]), ("list_format_csv", ["list", "--format", "csv"]),
        ("list_text", ["list"]), ("list_quiet_text", ["list", "-q"]),
        ("list_long", ["list", "--long", "--json"]), ("list_pretty", ["list", "--pretty", "--json"]),
        ("list_tree", ["list", "--tree", "--json"]), ("list_wrap", ["list", "--wrap", "--json"]),
        ("list_stats", ["list", "--stats", "--json"]), ("list_fields", ["list", "--fields", "id", "--json"]),
        ("list_reverse_short", ["list", "-r", "--json"]),
        # search
        ("search_limit_eq", ["search", "--limit=1", "a", "--json"]), ("search_dashes", ["search", "--json", "--", "-a"]),
        ("search_lone_dash", ["search", "--json", "-"]), ("search_two_words", ["search", "a", "b", "--json"]),
        ("search_none", ["search", "--json"]), ("search_status", ["search", "a", "--status=open", "--json"]),
        ("search_all_short", ["search", "a", "-a", "--json"]), ("search_format", ["search", "a", "--format", "json"]),
        ("search_text", ["search", "a"]), ("search_quiet", ["search", "a", "-q", "--json"]),
        ("search_long", ["search", "a", "--long", "--json"]), ("search_wrap", ["search", "a", "--wrap", "--json"]),
        ("search_stats", ["search", "a", "--stats", "--json"]), ("before_search", ["--json", "search", "a"]),
        ("search_pretty", ["search", "a", "--pretty", "--json"]), ("search_tree", ["search", "a", "--tree", "--json"]),
        # comments, and comments list
        ("comment_alias", ["comment", "a-1", "--json"]), ("comment_alias_list", ["comment", "list", "a-1", "--json"]),
        ("comments_wrap", ["comments", "a-1", "--wrap", "--json"]), ("comments_list_wrap", ["comments", "list", "a-1", "--wrap", "--json"]),
        ("comments_wrap_first", ["comments", "--wrap", "a-1", "--json"]), ("comments_id_then_list", ["comments", "a-1", "list", "--json"]),
        ("comments_two_ids", ["comments", "a-1", "a-2", "--json"]), ("comments_json_first", ["comments", "--json", "a-1"]),
        ("comments_dashes", ["comments", "--json", "--", "a-1"]), ("comments_list_dashes", ["comments", "list", "--json", "--", "a-1"]),
        ("comments_quiet", ["comments", "a-1", "-q", "--json"]), ("comments_text", ["comments", "a-1"]),
        ("comments_format", ["comments", "a-1", "--format", "json"]), ("before_comments", ["--json", "comments", "a-1"]),
        ("comments_help_word", ["comments", "help"]), ("comments_id_then_help", ["comments", "a-1", "help"]),
        ("comments_id_then_list_id", ["comments", "a-1", "--json", "list", "a-2"]), ("comments_id_then_other_id", ["comments", "a-2", "list", "a-1", "--json"]),
        ("comments_dashes_then_list", ["comments", "--json", "--", "a-1", "list"]),
        # --dry-run doesn't go with --apply, and so clap doesn't ask for that beside a plan's hash
        ("sync_plan_dry_run", ["sync", "--expect-plan-sha256", "x", "--dry-run"]), ("sync_plan_alone", ["sync", "--expect-plan-sha256", "x"]),
        # dep cycles
        ("dep_json_first", ["dep", "--json", "cycles"]), ("dep_alone", ["dep", "--json"]), ("dep_word", ["dep", "bogus", "--json"]),
        ("dep_cycles_quiet", ["dep", "cycles", "-q", "--json"]), ("dep_cycles_text", ["dep", "cycles"]),
        ("dep_cycles_word", ["dep", "cycles", "a-1", "--json"]), ("before_dep", ["--json", "dep", "cycles"]),
        ("dep_help_word", ["dep", "help"]),
        # The global options, once each, after the command and before it
        ("list_no_color", ["list", "--json", "--no-color"]), ("list_verbose", ["list", "--json", "-v"]),
        ("list_verbose_two", ["list", "--json", "-vv"]), ("list_verbose_long", ["list", "--json", "--verbose"]),
        ("list_verbose_twice", ["list", "--json", "-v", "-v"]), ("list_verbose_eq", ["list", "--json", "--verbose=2"]),
        ("list_no_auto_import", ["list", "--json", "--no-auto-import"]), ("list_allow_stale", ["list", "--json", "--allow-stale"]),
        ("list_actor", ["list", "--json", "--actor", "x"]), ("list_actor_eq", ["list", "--json", "--actor=x"]),
        ("list_quiet", ["list", "--json", "-q"]), ("list_quiet_long", ["list", "--json", "--quiet"]),
        ("list_lock_timeout", ["list", "--json", "--lock-timeout", "5"]), ("list_lock_timeout_eq", ["list", "--json", "--lock-timeout=5"]),
        ("list_no_daemon", ["list", "--json", "--no-daemon"]), ("list_no_auto_flush", ["list", "--json", "--no-auto-flush"]),
        ("list_db_missing", ["list", "--json", "--db", "nowhere.db"]), ("list_db_eq", ["list", "--json", "--db=nowhere.db"]),
        ("list_no_color_twice", ["list", "--json", "--no-color", "--no-color"]), ("list_quiet_twice", ["list", "--json", "-q", "-q"]),
        ("list_quiet_twice_cluster", ["list", "--json", "-qq"]), ("list_cluster_globals", ["list", "--json", "-qv"]),
        ("list_actor_missing", ["list", "--json", "--actor"]), ("list_actor_twice", ["list", "--json", "--actor", "a", "--actor", "b"]),
        ("list_actor_empty", ["list", "--json", "--actor="]),
        ("before_json", ["--json", "list"]), ("before_no_color", ["--no-color", "list", "--json"]),
        ("before_quiet", ["-q", "list", "--json"]), ("before_no_db", ["--no-db", "list", "--json"]),
        ("before_actor", ["--actor", "x", "list", "--json"]), ("before_unknown", ["--nothing", "list", "--json"]),
        ("before_lock_timeout_word", ["--lock-timeout=abc", "list", "--json"]),
        ("json_twice_across", ["--json", "list", "--json"]), ("quiet_twice_across", ["-q", "list", "--json", "-q"]),
        ("before_command_option", ["--status", "open", "list", "--json"]),
        # Help and version, and the words that are no command
        ("help", ["--help"]), ("help_short", ["-h"]), ("help_word", ["help"]), ("help_word_list", ["help", "list"]),
        ("help_word_bogus", ["help", "bogus"]), ("help_word_two", ["help", "comments", "add"]),
        ("help_word_two_bogus", ["help", "comments", "bogus"]), ("help_word_option", ["help", "list", "--json"]),
        ("help_word_after_other", ["help", "stale"]), ("help_word_under_other", ["help", "stale", "x"]),
        ("list_help", ["list", "--help"]), ("list_help_short", ["list", "-h"]),
        ("list_help_then_bad", ["list", "--help", "--bogus"]), ("list_bad_then_help", ["list", "--bogus", "--help"]),
        ("list_help_eq", ["list", "--help=x"]), ("version", ["--version"]), ("version_short", ["-V"]),
        ("list_version_short", ["list", "-V"]), ("list_version", ["list", "--version"]),
        ("upper_command", ["LIST", "--json"]), ("nothing", ["--json"]), ("lone_dash", ["-", "--json"]),
        ("command_unported", ["stale", "--json"]), ("command_alias_unported", ["completion", "bash"]),
        # -q in text or CSV: br finds its answer, and prints nothing. In TOON it prints
        ("search_quiet_text", ["search", "a", "-q"]), ("comments_quiet_text", ["comments", "a-1", "-q"]),
        ("comments_list_quiet_text", ["comments", "list", "a-1", "-q"]), ("dep_cycles_quiet_text", ["dep", "cycles", "-q"]),
        ("ready_quiet_format_text", ["ready", "-q", "--format", "text"]), ("ready_quiet_toon", ["ready", "-q", "--format", "toon"]),
        ("list_quiet_csv", ["list", "-q", "--format", "csv"]), ("search_quiet_csv", ["search", "a", "-q", "--format", "csv"]),
        ("show_quiet_text_missing", ["show", "a-9", "-q"]), ("comments_quiet_text_missing", ["comments", "a-9", "-q"]),
        ("list_quiet_text_empty_status", ["list", "-q", "--status="]), ("before_quiet_text", ["-q", "ready"]),
        ("dep_cycles_text_open", ["dep", "cycles", "--blocking-only"])):
    case("cli_" + name, LINE, args)
for name, text, args in (
        ("ready_brief_description", jsonl(issue("a-1", description="d")), ["ready", "--brief", "--json"]),
        ("dep_cycles_text_none", ONE, ["dep", "cycles"]),
        ("dep_cycles_quiet_text_none", ONE, ["dep", "cycles", "-q"]),
        # Refused with status 5 too, as a found cycle ends: br says so on standard error.
        ("dep_cycles_self_text", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1")])), ["dep", "cycles"]),
        ("dep_cycles_self_quiet", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1")])), ["dep", "cycles", "-q"])):
    case("cli_" + name, text, args)

# ---- S1.1, S12: comments add, which also writes. A global option before the command and in it: the later one counts.
for name, args in (
        ("add_message_eq", ["comments", "add", "a-1", "--message=hi", "--json"]),
        ("add_message_attached", ["comments", "add", "a-1", "-mhi", "--json"]),
        ("add_message_short_eq", ["comments", "add", "a-1", "-m=hi", "--json"]),
        ("add_message_dash", ["comments", "add", "a-1", "-m", "-x", "--json"]),
        ("add_message_eq_dash", ["comments", "add", "a-1", "--message=-x", "--json"]),
        ("add_message_dashes", ["comments", "add", "a-1", "--message", "--", "--json"]),
        ("add_message_twice", ["comments", "add", "a-1", "-m", "a", "--message", "b", "--json"]),
        ("add_content", ["comments", "add", "a-1", "--content", "hi", "--json"]),
        ("add_content_eq", ["comments", "add", "a-1", "--content=hi", "--json"]),
        ("add_author_eq", ["comments", "add", "a-1", "hi", "--author=bob", "--json"]),
        ("add_author_dash", ["comments", "add", "a-1", "hi", "--author", "-x", "--json"]),
        ("add_file_dash", ["comments", "add", "a-1", "--file", "-x", "--json"]),
        ("add_text_dash", ["comments", "add", "a-1", "hi", "-x", "--json"]),
        ("add_text_after_dashes", ["comments", "add", "a-1", "--json", "--", "-x"]),
        ("add_cluster", ["comments", "add", "a-1", "-qm", "hi", "--json"]),
        ("add_cluster_attached", ["comments", "add", "a-1", "-qmhi", "--json"]),
        ("add_alias", ["comment", "add", "a-1", "hi", "--json"]),
        ("add_lock_timeout_eq", ["comments", "add", "a-1", "hi", "--lock-timeout=5", "--json"]),
        ("add_json_between", ["comments", "--json", "add", "a-1", "hi"]),
        ("before_add", ["--json", "comments", "add", "a-1", "hi"]),
        ("before_add_quiet", ["-q", "comments", "add", "a-1", "hi"]),
        ("before_add_actor", ["--actor", "x", "comments", "add", "a-1", "hi", "--json"]),
        ("add_actor_across", ["--actor", "a", "comments", "add", "a-1", "hi", "--actor", "b", "--json"]),
        ("add_actor_three", ["--actor", "a", "comments", "--actor", "b", "add", "a-1", "hi", "--json"]),
        ("add_no_db_before", ["--no-db", "comments", "add", "a-1", "hi", "--json"]),
        ("add_jsonl", ["comments", "add", "a-1", "hi", "--jsonl", "x.jsonl", "--json"]),
        ("add_no_words", ["comments", "add", "--json"])):
    case("cli_" + name, LINE, args)

# ---- S2.1, S2.2: text and lines
case("text_empty", "")
case("text_empty_blocked", "", BLOCKED)
case("text_no_newline", ONE[:-1])
case("text_crlf", ONE.replace("\n", "\r\n"))
case("text_blank_lines", "\n \t\r\n" + ONE + "\n" + jsonl(issue("a-2")) + " ")
case("text_spaces_around", "  " + ONE[:-1] + " \t\n")
case("text_bad_utf8", raw('"notes":"\udcff"').encode("utf-8", "surrogateescape"))
case("text_utf8_cut", ONE.encode() + b"\xc3")
case("text_utf8_overlong", raw('"notes":"\udcc0\udc80"').encode("utf-8", "surrogateescape"))
case("text_utf8_surrogate", raw('"notes":"\udced\udca0\udc80"').encode("utf-8", "surrogateescape"))
case("text_utf8_wide", raw('"notes":"é ‰ 😀 \U0010ffff"'))
case("text_utf8_above", raw('"notes":"\udcf4\udc90\udc80\udc80"').encode("utf-8", "surrogateescape"))
case("text_utf8_overlong_three", raw('"notes":"\udce0\udc9f\udcbf"').encode("utf-8", "surrogateescape"))
case("text_utf8_cut_in_line", raw('"notes":"x"').encode()[:-3] + b"\xc3")
case("text_bom", "\ufeff" + ONE)
case("text_conflict", "<<<<<<< ours\n" + ONE)
case("text_two_on_a_line", ONE[:-1] + ONE)

# ---- S2.3: JSON
case("json_cut", "{\n")
case("json_array", "[]\n")
case("json_scalar", "1\n")
case("json_array_like_object", '["id","a-1"]\n' + ONE)
case("json_empty_object", "{}\n")
case("json_spaces", f'{{ "id" : "a-1" ,\t"title":"x", "created_at":"{T}" , "updated_at" : "{T}" , "labels" : [ "b" , "a" ] }}\n')
case("json_comma_end", raw()[:-2] + ",}\n")
case("json_comma_twice", raw()[:-2] + ',,"zz":1}\n')
case("json_no_colon", raw()[:-2] + ',"zz" 1}\n')
case("json_colon_twice", raw()[:-2] + ',"zz"::1}\n')
case("json_key_number", raw()[:-2] + ',1:1}\n')
case("json_object_open", raw('"zz":1')[:-2] + "\n")
case("json_after", raw()[:-1] + " 1\n")
case("json_wrong_close", raw('"zz":[1}'))
case("json_not_closed", raw('"zz":[1'))
case("json_array_comma", raw('"zz":[1,]'))
case("json_array_empty_comma", raw('"zz":[,]'))
case("json_object_comma", raw('"zz":{"a":1,}'))
case("json_words", raw('"zz":[true,false,null]'))
case("json_word_bad", raw('"zz":nul'))
case("json_word_long", raw('"zz":nulll'))
case("json_word_upper", raw('"zz":True'))
case("json_nested", raw('"zz":[[],{},[{"a":[1,{"b":[]}]}]]'))
case("json_deep", raw('"zz":' + "[" * 300 + "]" * 300))
case("json_deep_wrong", raw('"zz":' + "[" * 300 + "]" * 299))
for name, text in {"zero": "0", "minus_zero": "-0", "negative": "-12", "fraction": "1.50", "exponent": "1e5",
                   "exponent_sign": "1.5E-07", "exponent_plus": "2e+3", "huge": "9" * 40, "huge_exponent": "1e999"}.items():
    case("json_number_" + name, raw('"zz":' + text))
for name, text in {"leading_zero": "01", "dot_end": "1.", "dot_start": ".5", "plus": "+1", "minus": "-", "exponent_cut": "1e",
                   "exponent_sign_cut": "1e+", "two_dots": "1.2.3", "minus_leading_zero": "-01", "letters": "1a",
                   "two_exponents": "1e2e3"}.items():
    case("json_number_bad_" + name, raw('"zz":' + text))
case("json_escapes", raw(r'"notes":"\"\\\/\b\f\n\r\t\u0041\u00e9\u20ac\uD83D\uDE00\u007f\u001f"'))
case("json_escape_bad", raw(r'"notes":"\x41"'))
case("json_escape_hex_bad", raw(r'"notes":"\u00g1"'))
case("json_escape_hex_cut", raw(r'"notes":"\u00e"'))
case("json_escape_low_alone", raw(r'"notes":"\ude00"'))
case("json_escape_high_alone", raw(r'"notes":"\ud83d"'))
case("json_escape_high_then_text", raw(r'"notes":"\ud83dx"'))
case("json_escape_high_then_escape", raw(r'"notes":"\ud83d\n"'))
case("json_escape_high_high", raw(r'"notes":"\ud83d\ud83d"'))
case("json_escape_edges", raw(r'"notes":"\u007f\u0080\u07ff\u0800\ud7ff\ue000\uffff\ud800\udc00\udbff\udfff"'))
case("json_escape_key", '{"\\u0069d":"a-1","title":"x","created_at":"%s","updated_at":"%s"}\n' % (T, T))
case("json_escape_high_then_escape_then_low", raw(r'"notes":"\ud83d\n\ude00"'))
case("json_tab_in_string", raw('"notes":"a\tb"'))
case("json_string_open", '{"id":"a-1')
case("json_string_backslash_end", '{"id":"a-1\\')
case("json_delete_raw", raw('"notes":"a\x7fb"'))
case("json_nul", raw(r'"notes":"a\u0000b"'))

case("json_carriage_return", ONE.replace(",", ",\r"))
case("json_lone_in_unknown", raw(r'"zz":"\ud800"'))
case("json_lone_in_unknown_key", raw(r'"\ud800":1'))
case("json_nul_in_unknown", raw(r'"zz":"\u0000"'))
case("json_nul_in_text", raw(r'"sender":"\u0000"'))
case("json_pair_then_low", raw(r'"notes":"\ud83d\ude00\ude00"'))
case("json_high_escape_slash", raw(r'"notes":"\ud83d\\ude00"'))
case("json_capital_hex", raw(r'"notes":"\u00E9\u00AF"'))
# ---- S2.4, S2.5: the fields
for key in ("id", "title", "created_at", "updated_at"):
    case("field_missing_" + key, jsonl(issue("a-1", **{key: ...})))
    case("field_null_" + key, jsonl(issue("a-1", **{key: None})))
case("field_twice", raw('"id":"a-1"'))
case("field_twice_null", raw('"notes":null', '"notes":null'))
case("field_twice_unknown", raw('"zz":1', '"zz":2'))
case("field_unknown", raw('"zz":{"id":"b-1"}'))
case("field_nulls", jsonl(issue("a-1", **{k: None for k in (
    "description", "design", "acceptance_criteria", "prerequisites", "notes", "assignee", "owner", "estimated_minutes",
    "created_by", "closed_at", "close_reason", "closed_by_session", "closed_by", "closed_by_agent_name", "closed_by_harness",
    "closed_by_model", "bypassed_policy", "bypass_reason", "policy_gates_fired", "due_at", "defer_until", "external_ref",
    "source_system", "source_repo", "source_repo_path", "agent_context", "deleted_at", "deleted_by", "delete_reason",
    "original_type", "compaction_level", "compacted_at", "compacted_at_commit", "original_size", "sender")})))
for key in ("status", "priority", "issue_type", "ephemeral", "pinned", "is_template", "labels", "dependencies", "comments"):
    case("field_null_bad_" + key, jsonl(issue("a-1", **{key: None})))
for key, value in {"description": 1, "title": 1, "status": 1, "priority": "1", "issue_type": 7, "pinned": 1, "ephemeral": "true",
                   "is_template": 0, "estimated_minutes": "5", "labels": "x", "dependencies": {}, "comments": {},
                   "due_at": 5, "closed_at": "soon", "compaction_level": "1", "original_size": 1.5, "bypassed_policy": 1,
                   "policy_gates_fired": ["a", 1], "agent_context": {"a": 1}, "design": ["x"], "sender": False}.items():
    case("field_type_" + key, jsonl(issue("a-1", **{key: value})))
case("field_all", jsonl(issue(
    "a-1", description="d", design="de", acceptance_criteria="ac", prerequisites="pr", notes="n", assignee="as", owner="ow",
    estimated_minutes=90, created_by="cb", due_at=T, defer_until=T, external_ref="jira-1", source_system="s", source_repo="r",
    source_repo_path="/r", agent_context="{}", compaction_level=-1, original_size=2147483647, sender="se", labels=["l"],
    pinned=False, ephemeral=False, is_template=False)))
case("field_all_blocked", jsonl(
    issue("a-1", description="d", design="de", acceptance_criteria="ac", prerequisites="pr", notes="n", assignee="as", owner="ow",
          estimated_minutes=90, created_by="cb", labels=["l"], dependencies=[dep("a-1", "a-2")]), issue("a-2")), BLOCKED)
case("field_empty_texts", jsonl(issue("a-1", description="", acceptance_criteria="", prerequisites="", notes="", assignee="",
                                      owner="", created_by="")))
case("field_blank_texts", jsonl(issue("a-1", description=" ", notes="\n", assignee=" ")))
case("field_i32_low", raw('"compaction_level":-2147483648'))
case("field_i32_too_low", raw('"compaction_level":-2147483649'))
case("field_i32_too_high", raw('"original_size":2147483648'))
case("field_i32_minus_zero", raw('"original_size":-0'))
case("field_i32_exponent", raw('"original_size":1e2'))

case("field_priority_exponent", raw('"priority":1e0'))
case("field_gates_text", raw('"policy_gates_fired":"a"'))
case("field_gates", raw('"policy_gates_fired":["a","b"]', '"bypassed_policy":true', '"bypass_reason":"r"'))
case("field_odd_texts", jsonl(issue("a-1", agent_context="not json", original_type="odd", source_repo_path="x/../y", closed_by="x",
                                    closed_by_agent_name="y", close_reason="z")))
# ---- S2.6: dates
for name, text in {
        "fraction_1": "2026-01-02T03:04:05.1Z", "fraction_3": "2026-01-02T03:04:05.120Z", "fraction_4": "2026-01-02T03:04:05.1234Z",
        "fraction_6": "2026-01-02T03:04:05.123456Z", "fraction_7": "2026-01-02T03:04:05.1234567Z",
        "fraction_9": "2026-01-02T03:04:05.000000001Z", "fraction_zeros": "2026-01-02T03:04:05.000000000Z",
        "fraction_12": "2026-01-02T03:04:05.123456789999Z", "offset_plus": "2026-01-02T03:04:05+05:30",
        "offset_minus": "2026-01-02T23:04:05.25-08:00", "offset_zero": "2026-01-02T03:04:05+00:00",
        "offset_minus_zero": "2026-01-02T03:04:05-00:00", "offset_exact": "2026-01-02T05:30:00+05:30",
        "offset_to_midnight": "2026-01-02T16:00:00-08:00", "offset_most": "2026-01-02T00:00:00+23:59",
        "new_year_back": "2026-01-01T00:30:00+01:00", "new_year_on": "2025-12-31T23:30:00-01:00",
        "leap_back": "2024-03-01T00:30:00+01:00", "common_back": "2025-03-01T00:30:00+01:00", "century_back": "2100-03-01T00:30:00+01:00",
        "leap_on": "2024-02-28T23:30:00-01:00", "leap_on_29": "2024-02-29T23:30:00-01:00", "month_on": "2026-04-30T23:30:00-01:00",
        "month_back": "2026-05-01T00:30:00+01:00", "leap_day": "2024-02-29T00:00:00Z", "leap_day_400": "2000-02-29T00:00:00Z",
        "year_0": "0000-01-01T00:00:00Z", "year_9999": "9999-12-31T23:59:59.999999999Z", "space": "2026-01-02 03:04:05Z",
        "lower": "2026-01-02t03:04:05z",
        "bad_year_9999_on": "9999-12-31T23:59:59-01:00", "bad_feb_30": "2026-02-30T00:00:00Z", "bad_feb_29": "2026-02-29T00:00:00Z",
        "bad_feb_29_century": "2100-02-29T00:00:00Z", "bad_month_0": "2026-00-01T00:00:00Z", "bad_month_13": "2026-13-01T00:00:00Z",
        "bad_day_0": "2026-01-00T00:00:00Z", "bad_day_31": "2026-04-31T00:00:00Z", "bad_hour_24": "2026-01-02T24:00:00Z",
        "bad_minute_60": "2026-01-02T03:60:00Z", "bad_second_61": "2026-01-02T03:04:61Z", "bad_no_zone": "2026-01-02T03:04:05",
        "bad_only_day": "2026-01-02", "bad_dot": "2026-01-02T03:04:05.Z", "bad_offset_24": "2026-01-02T03:04:05+24:00",
        "bad_offset_minute": "2026-01-02T03:04:05+01:60", "bad_letters": "2026-01-02T03:04:05Zx", "bad_empty": "",
        "bad_slash": "2026/01/02T03:04:05Z"}.items():
    case("date_" + name, jsonl(issue("a-1", created_at=text, updated_at="9999-12-31T00:00:00Z" if "9999" not in name else text)))
case("date_updated_first", jsonl(issue("a-1", created_at="2026-05-01T00:00:00Z")))
case("date_updated_first_by_zone", jsonl(issue("a-1", created_at="2026-01-02T03:04:05-01:00", updated_at="2026-01-02T03:30:00Z")))
case("date_closed_first", jsonl(issue("a-1", status="closed", created_at="2026-05-01T00:00:00Z",
                                      updated_at="2026-05-02T00:00:00Z", closed_at="2026-04-30T00:00:00Z")))
case("date_closed_first_open", jsonl(issue("a-1", created_at="2026-05-01T00:00:00Z", updated_at="2026-05-02T00:00:00Z",
                                           closed_at="2026-04-30T00:00:00Z")))
case("date_closed_tombstone", jsonl(issue("a-1", status="tombstone", created_at="2026-05-01T00:00:00Z",
                                          updated_at="2026-05-02T00:00:00Z", closed_at="2026-04-30T00:00:00Z")))
case("date_closed_tombstone_without", jsonl(issue("a-1", status="tombstone", created_at="2026-05-01T00:00:00Z")))
for key in ("closed_by", "closed_by_agent_name", "closed_by_harness", "closed_by_model"):
    case("field_ignored_" + key, jsonl(issue("a-1", **{key: 5})))
for key in ("source_repo", "agent_context"):
    case("field_empty_" + key, jsonl(issue("a-1", **{key: ""})))
case("date_closed_without", jsonl(issue("a-1", status="closed", created_at="2026-05-01T00:00:00Z")))

for name, text in {"leap_second": "2026-01-02T23:59:60Z", "leap_second_fraction": "2026-01-02T03:04:60.5Z",
                   "short_offset": "2026-01-02T03:04:05+0530", "unicode_minus": "2026-01-02T03:04:05\u221205:30",
                   "space_before": " 2026-01-02T03:04:05Z", "two_spaces": "2026-01-02  03:04:05Z", "one_digit": "2026-1-2T3:4:5Z",
                   "plus_year": "+2026-01-02T03:04:05Z", "word": "2026-01-02T03:04:05 UTC", "space_zone": "2026-01-02T03:04:05 Z",
                   "bad_year_10000": "+10000-01-02T03:04:05Z", "bad_negative": "-0001-01-02T03:04:05Z",
                   "bad_before_0": "0000-01-01T00:00:00+01:00", "bad_comma": "2026-01-02T03:04:05,5Z",
                   "bad_offset_hour": "2026-01-02T03:04:05+05", "bad_no_t": "2026-01-0203:04:05Z"}.items():
    case("date_" + name, jsonl(issue("a-1", created_at=text, updated_at="9999-12-31T00:00:00Z")))
for key in ("defer_until", "due_at"):
    case("date_bad_before_0_" + key, jsonl(issue("a-1", **{key: "0000-01-01T00:00:00+01:00"})))
    case("date_bad_after_9999_" + key, jsonl(issue("a-1", **{key: "9999-12-31T23:59:59-01:00"})))
case("date_closed_with_defer", jsonl(issue("a-1", status="closed", defer_until=T), issue("a-2", status="tombstone", deleted_at=T)))
# ---- S2.7: ids
for name, text in {"dots": "a-1.2.30", "prefix_marks": "a_b-c.d:e#f-x9", "long_prefix": "p" * 64 + "-1", "long_hash": "a-" + "9" * 40,
                   "child_max": "a-1.4294967295", "child_zeros": "a-1.0007",
                   "bad_no_hyphen": "abc", "bad_upper": "A-1", "bad_hash_upper": "a-B", "bad_empty": "", "bad_no_hash": "a-",
                   "bad_no_prefix": "-a", "bad_prefix_65": "p" * 65 + "-1", "bad_hash_41": "a-" + "9" * 41, "bad_child_empty": "a-1.",
                   "bad_child_letter": "a-1.x", "bad_child_max": "a-1.4294967296", "bad_space": "a b-1", "bad_accent": "é-1",
                   "bad_hash_mark": "a-1_2",
                   # 105 bytes in all at most, which a child path can pass when the prefix and the hash are within theirs.
                   "length_105": "p" * 62 + "-" + "h" * 40 + ".1", "bad_length_106": "p" * 63 + "-" + "h" * 40 + ".1",
                   "children_105": "a-1" + ".1" * 51, "bad_children_107": "a-1" + ".1" * 52}.items():
    case("id_" + name, jsonl(issue(text, title="x")))
case("id_twice", jsonl(issue("a-1"), issue("a-2"), issue("a-1")))
case("id_twice_wisp", jsonl(issue("a-wisp-1"), issue("a-wisp-1")))

# ---- S2.8: limits of text and numbers
case("limit_title_500", jsonl(issue("a-1", title="é" * 500)))
case("limit_title_501", jsonl(issue("a-1", title="é" * 501)))
case("limit_title_blank", jsonl(issue("a-1", title=" \t")))
case("limit_title_empty", jsonl(issue("a-1", title="")))
for key in ("assignee", "owner", "created_by"):
    case(f"limit_{key}_200", jsonl(issue("a-1", **{key: "é" * 200})))
    case(f"limit_{key}_201", jsonl(issue("a-1", **{key: "é" * 201})))
for name, value in {"0": 0, "4": 4, "5": 5, "minus": -1}.items():
    case("limit_priority_" + name, jsonl(issue("a-1", priority=value)))
case("limit_priority_float", raw('"priority":1.0'))
case("limit_priority_minus_zero", raw('"priority":-0'))
case("limit_minutes_0", jsonl(issue("a-1", estimated_minutes=0)))
case("limit_minutes_525960", jsonl(issue("a-1", estimated_minutes=525960)))
case("limit_minutes_525961", jsonl(issue("a-1", estimated_minutes=525961)))
case("limit_minutes_minus", jsonl(issue("a-1", estimated_minutes=-1)))
case("limit_external_ref_200", jsonl(issue("a-1", external_ref="r" * 200)))
case("limit_external_ref_201", jsonl(issue("a-1", external_ref="r" * 201)))
case("limit_external_ref_space", jsonl(issue("a-1", external_ref="r s")))
case("limit_external_ref_around", jsonl(issue("a-1", external_ref=" r ")))
case("limit_external_ref_twice", jsonl(issue("a-1", external_ref="r"), issue("a-2", external_ref=" r")))
case("limit_external_ref_same", jsonl(issue("a-1", external_ref="r"), issue("a-2", external_ref="r")))
case("limit_external_ref_blank_twice", jsonl(issue("a-1", external_ref=""), issue("a-2", external_ref=" ")))
case("limit_external_ref_wisp", jsonl(issue("a-wisp-1", external_ref="r"), issue("a-2", external_ref="r")))

for name, text in {"nbsp": "\u00a0", "all": "\t\n\u000b\f\r \u0085\u00a0\u1680\u2000\u2005\u200a\u2028\u2029\u202f\u205f\u3000",
                   "not_us": "\x1c", "not_zero_width": "\u200b", "not_zero_width_more": "\u2060", "not_mongolian": "\u180e",
                   "not_arrow": "\u2192", "not_kana": "\u3042", "not_accent": "\u00e0"}.items():
    case("white_title_" + name, jsonl(issue("a-1", title=text)))
for name, text in {"nbsp": "a\u00a0b", "nbsp_around": "\u00a0b", "vt": "a\u000bb", "not_us": "a\x1cb", "nul": "a\0b"}.items():
    case("white_external_ref_" + name, jsonl(issue("a-1", external_ref=text)))
case("limit_source_system_200", jsonl(issue("a-1", source_system="x" * 200)))
case("limit_source_system_201", jsonl(issue("a-1", source_system="x" * 201)))
# ---- S2.9, S2.10: status and type
for name, text in {"upper": "OPEN", "in_progress": "In_Progress", "inprogress": "InProgress", "done": "done", "done_upper": " Done ",
                   "completed": "Completed", "finished": "finished", "resolved": "resolved", "complete": "complete",
                   "draft": "draft", "pinned": "pinned", "blocked": "blocked", "deferred": "deferred", "tombstone": "tombstone",
                   "custom": "Review", "spaced_open": " open", "empty": ""}.items():
    both("status_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status=text, dependencies=[dep("a-2", "a-3")]),
                                 issue("a-3")))
case("status_long_50", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status="s" * 50)), BLOCKED)
case("status_long_51", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status="s" * 51)), BLOCKED)
for name, text in {"bug": "Bug", "epic": "EPIC", "custom": "Tech-Debt", "empty": "", "spaced": " bug", "long_50": "t" * 50,
                   "long_51": "t" * 51}.items():
    case("type_" + name, jsonl(issue("a-1", issue_type=text)))

for name, text in {"kelvin": "bloc\u212aed", "accent": "\u00c9", "done_nbsp": "\u00a0done", "done_us": "\x1fdone"}.items():
    case("status_wide_" + name, jsonl(issue("a-1", status=text), issue("a-2")))
case("type_accent", jsonl(issue("a-1", issue_type="\u00c9")))
both("status_colon", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status="a:b")))
# ---- S2.11: labels
case("label_order", jsonl(issue("a-1", labels=["b", "a", "b", "A", "a:c", "a-b", "a_b", "10", "9"])))
case("label_long_50", jsonl(issue("a-1", labels=["l" * 50])))
case("label_long_51", jsonl(issue("a-1", labels=["l" * 51])))
case("label_empty", jsonl(issue("a-1", labels=[""])))
case("label_bad", jsonl(issue("a-1", labels=["a b"])))
case("label_accent", jsonl(issue("a-1", labels=["é"])))
case("label_number", jsonl(issue("a-1", labels=[1])))
case("label_64", jsonl(issue("a-1", labels=[f"l{i}" for i in range(64)] + ["l0"])))
case("label_65", jsonl(issue("a-1", labels=[f"l{i}" for i in range(65)])))

# ---- S2.12: dependencies
case("dep_self", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1")])))
case("dep_of_another", jsonl(issue("a-1", dependencies=[dep("a-2", "a-3")])))
for key in ("issue_id", "depends_on_id", "type", "created_at"):
    case("dep_missing_" + key, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", **{key: ...})])))
case("dep_twice_field", raw('"dependencies":[{"issue_id":"a-1","issue_id":"a-1","depends_on_id":"a-2","type":"blocks","created_at":"%s"}]' % T))
case("dep_unknown_field", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", zz=1)]), issue("a-2")))
case("dep_not_object", jsonl(issue("a-1", dependencies=["a-2"])))
case("dep_bad_date", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", created_at="x")])))
case("dep_metadata", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="{\"a\": [1]}", thread_id="t", created_by="me")]), issue("a-2")))
case("dep_metadata_blank", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=" ", thread_id=None, created_by=None)]), issue("a-2")))
case("dep_metadata_null", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=None)]), issue("a-2")))
case("dep_metadata_bad", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="{")]), issue("a-2")))
case("dep_metadata_scalar", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata="1")]), issue("a-2")))
case("dep_target_empty", jsonl(issue("a-1", dependencies=[dep("a-1", "")])))
case("dep_wisp_self", jsonl(issue("a-wisp-1", dependencies=[dep("a-wisp-1", "a-wisp-1")]), issue("a-2")))
for name, kind in {"blocks": "blocks", "conditional": "conditional-blocks", "waits": "waits-for", "waits_low": "Waits_For",
                   "conditional_upper": "CONDITIONAL_BLOCKS", "parent_child": "parent-child", "parent_child_low": "parent_child",
                   "related": "related", "discovered": "discovered-from", "replies": "replies-to", "duplicates": "duplicates",
                   "supersedes": "supersedes", "caused": "caused-by", "parent": "parent", "custom": "zeta", "empty": ""}.items():
    both("kind_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind)]), issue("a-2", dependencies=[dep("a-2", "a-3")]),
                               issue("a-3")))

for name, text in {"words": "null", "lf": "{\n}", "nothing": "{}", "pair": r'"\ud83d\ude00"', "long_number": "9" * 50,
                   "depth_126": "[" * 126 + "]" * 126, "depth_127": "[" * 127 + "]" * 127, "bad_depth_128": "[" * 128 + "]" * 128,
                   "bad_key": "{a:1}", "bad_comma": "[1,]", "bad_quotes": "'a'", "bad_dot": ".5", "bad_two": "1 2",
                   "bad_control": '"a\tb"', "bad_lone": r'"\ud800"', "huge_number": "1e999", "huge_number_inside": '{"a":[1e400]}',
                   "exponent": "1e5", "nul": r'"\u0000"', "twice": '{"a":1,"a":2}', "blank_wide": "\u3000", "bom": "\ufeff{}",
                   # 12-26: only the kind of the bracket, and the depth at the end, refuse these (two wrong specs that dropped each,
                   # wrong_bracket and open_at_the_end, passed every case)
                   "bad_wrong_close": "[1}", "bad_open": "[1"}.items():
    case("dep_metadata_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", metadata=text)])))
# br drops the older of two before it checks metadata, and on a tie the second
for name, rows in {"older": [("{", T), ("{}", "2026-01-03T00:00:00Z")], "newer": [("{}", T), ("{", "2026-01-03T00:00:00Z")],
                   "tied": [("{}", T), ("{", T)]}.items():
    case("dep_twice_bad_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=text, created_at=at) for text, at in rows]),
                                        issue("a-2")))
for name, text in {"odd": "NOT AN ID", "external_only": "external", "external": "external:x:y", "external_upper": "External:x:y"}.items():
    case("dep_target_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", text)])))
case("dep_target_external_related", jsonl(issue("a-1", dependencies=[dep("a-1", "external:x:y", "related")])))
case("dep_self_related", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1", "related")])))
case("dep_type_long", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", "k" * 300, created_by="x" * 300, thread_id="y" * 300)])))
case("dep_type_nul", jsonl(issue("a-1", dependencies=[dep("a-1", "c-1", "a\0b")])))
case("dep_type_kelvin", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "bloc\u212as")]), issue("a-2")))
case("dep_type_accent", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "\u00c9")]), issue("a-2")))
# ---- S2.13: comments
case("comment_good", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", id=2)])))
case("comment_same_twice", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1")])))
case("comment_other_issue", jsonl(issue("a-1", comments=[comment("a-2")])))
for key in ("id", "issue_id", "author", "text", "created_at"):
    case("comment_missing_" + key, jsonl(issue("a-1", comments=[comment("a-1", **{key: ...})])))
case("comment_id_text", jsonl(issue("a-1", comments=[comment("a-1", id="1")])))
case("comment_unknown_field", jsonl(issue("a-1", comments=[comment("a-1", zz=1)])))

case("comment_same_number", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", text="b")])))
case("comment_same_number_author", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", id=2), comment("a-1", author="b")])))
case("comment_same_number_date", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", created_at="2026-01-02T03:04:05.1Z")])))
case("comment_same_but_zone", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", created_at="2026-01-02T04:04:05+01:00")])))
case("comment_same_number_0", jsonl(issue("a-1", comments=[comment("a-1", id=0), comment("a-1", id=0, text="b")])))
case("comment_same_number_two_issues", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-2", comments=[comment("a-2")])))
for name, value in {"minus": -1, "most": 2**63 - 1, "too_large": 2**63, "least": -2**63, "too_small": -2**63 - 1}.items():
    case("comment_id_" + name, jsonl(issue("a-1", comments=[comment("a-1", id=value)])))
for name, more in {"author_200": {"author": "é" * 100}, "author_201": {"author": "a" * 201}, "author_blank": {"author": " "},
                   "text_blank": {"text": " \n"}, "text_nbsp": {"text": "\u00a0"}, "revision_null": {"revision": None},
                   "revision": {"revision": {"identity": "0" * 64, "generation": 0, "head": "0" * 64, "ancestors": [],
                                             "state": "active", "updated_at": T, "updated_by": "me"}}}.items():
    case("comment_" + name, jsonl(issue("a-1", comments=[comment("a-1", **more)])))
# ---- S2.14: wisps
both("wisp_by_id", jsonl(issue("a-wisp-1"), issue("a-2", dependencies=[dep("a-2", "a-wisp-1")])))
both("wisp_by_field", jsonl(issue("a-1", ephemeral=True), issue("a-2", dependencies=[dep("a-2", "a-1")])))
case("wisp_needs_dashes", jsonl(issue("a-wisp"), issue("wisp-1"), issue("a-wisps-1")))
case("wisp_is_checked", jsonl(issue("a-wisp-1", priority=9), issue("a-2")))
case("wisp_parent", jsonl(issue("a-wisp-1", issue_type="epic", dependencies=[dep("a-wisp-1", "a-3")]),
                          issue("a-2", dependencies=[dep("a-2", "a-wisp-1", "parent-child")]), issue("a-3")), BLOCKED)

# ---- S4: what is blocked, and by whom
both("graph_missing", jsonl(issue("a-1", dependencies=[dep("a-1", "a-9")])))
both("graph_missing_parent", jsonl(issue("a-1", dependencies=[dep("a-1", "a-9", "parent-child"), dep("a-1", "a-3")]),
                                   issue("a-2", dependencies=[dep("a-2", "a-9", "parent-child")]), issue("a-3")))
both("graph_later_line", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2")))
both("graph_earlier_line", jsonl(issue("a-2"), issue("a-1", dependencies=[dep("a-1", "a-2")])))
both("graph_cycle", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", dependencies=[dep("a-2", "a-1")])))
both("graph_parent_cycle", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-3")]),
                                 issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]), issue("a-3")))
both("graph_parent_cycle_free", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                                      issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")])))
both("graph_chain_down", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                               issue("a-2", dependencies=[dep("a-2", "a-3", "parent-child")]),
                               issue("a-3", dependencies=[dep("a-3", "a-4")]), issue("a-4")))
both("graph_missing_above", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                                  issue("a-2", dependencies=[dep("a-2", "a-9")])))
both("graph_chain_long", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                               issue("a-2", dependencies=[dep("a-2", "a-3", "parent-child")]),
                               issue("a-3", dependencies=[dep("a-3", "a-4", "parent-child")]),
                               issue("a-4", dependencies=[dep("a-4", "a-5", "parent-child")]),
                               issue("a-5", dependencies=[dep("a-5", "a-6")]), issue("a-6")))
both("graph_chain_up", jsonl(issue("a-4"), issue("a-3", dependencies=[dep("a-3", "a-4")]),
                             issue("a-2", dependencies=[dep("a-2", "a-3", "parent-child")]),
                             issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")])))
both("graph_closed_parent", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                                  issue("a-2", status="closed", dependencies=[dep("a-2", "a-3")]), issue("a-3")))
both("graph_template_parent", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                                    issue("a-2", is_template=True, dependencies=[dep("a-2", "a-3")]), issue("a-3")))
both("graph_template_blocker", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", is_template=True)))
both("graph_pinned_blocker", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", pinned=True)))
both("graph_epic", jsonl(issue("a-1", issue_type="epic"), issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]),
                         issue("a-3"), issue("a-4", dependencies=[dep("a-4", "a-3", "parent-child")])))
both("graph_epic_closed_child", jsonl(issue("a-1", issue_type="epic"),
                                      issue("a-2", status="closed", dependencies=[dep("a-2", "a-1", "parent-child")])))
both("graph_epic_template_child", jsonl(issue("a-1", issue_type="epic"),
                                        issue("a-2", is_template=True, dependencies=[dep("a-2", "a-1", "parent-child")])))
both("graph_epic_in_epic", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child")]),
                                 issue("a-2", issue_type="epic", dependencies=[dep("a-2", "a-3", "parent-child")]),
                                 issue("a-3", issue_type="epic")))
both("graph_epic_blocked_too", jsonl(issue("a-1", issue_type="epic", dependencies=[dep("a-1", "a-3")]),
                                     issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")]), issue("a-3")))
both("graph_blocked_by_parent", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-2", "parent-child")]),
                                      issue("a-2", dependencies=[dep("a-2", "a-3")]), issue("a-3")))
both("graph_same_pair_two_kinds", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "waits-for"), dep("a-1", "a-2")]), issue("a-2")))
both("graph_same_pair_twice", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-2", created_at="2026-01-03T00:00:00Z")]),
                                    issue("a-2")))
case("graph_refs_order", jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-x"), dep("a-1", "a-x.2"), dep("a-1", "a-x.10"), dep("a-1", "a-x0"), dep("a-1", "a:b-1"),
                               dep("a-1", "a-a")]),
    issue("a-x", status="zeta"), issue("a-x.2"), issue("a-x.10", status="blocked"), issue("a-x0"), issue("a:b-1"), issue("a-a")), BLOCKED)
case("graph_blocked_lists_all_states", jsonl(
    *(issue(f"a-{i}", dependencies=[dep(f"a-{i}", "a-0")], **more) for i, more in enumerate(
        [{"status": s} for s in ("closed", "tombstone", "deferred", "draft", "in_progress", "blocked", "pinned", "odd")]
        + [{"pinned": True}, {"is_template": True}, {"defer_until": "2999-01-01T00:00:00Z"}], 1)), issue("a-0")), BLOCKED)

# ---- S4: what is ready
for name, more in {
        "in_progress": {"status": "in_progress"}, "pinned": {"pinned": True}, "template": {"is_template": True},
        "custom": {"status": "review"}, "closed": {"status": "closed"}, "deferred": {"status": "deferred"}}.items():
    case("ready_not_" + name, jsonl(issue("a-1", **more), issue("a-2")))
    case("ready_with_deferred_" + name, jsonl(issue("a-1", **more), issue("a-2")), READY + ["--include-deferred"])
DEFER = jsonl(*(issue(f"a-{name}", defer_until=text) for name, text in {
    "before": "2026-09-21T14:13:19Z", "now": "2026-09-21T14:13:20Z", "nines": "2026-09-21T14:13:20.999999999Z",
    "after": "2026-09-21T14:13:21Z", "zone": "2026-09-21T16:13:20+02:00", "zone1": "2026-09-21T16:13:21+02:00",
    "day": "2026-09-20T23:59:59Z", "tomorrow": "2026-09-22T00:00:00Z", "year": "2025-12-31T23:59:59Z", "leap": "2024-02-29T12:00:00Z",
    "old": "0000-01-01T00:00:00Z", "far": "9999-12-31T23:59:59Z"}.items()))
case("ready_defer", DEFER)
case("ready_defer_included", DEFER, READY + ["--include-deferred"])

ORDER = jsonl(
    issue("a-9", priority=2, created_at="2026-01-01T00:00:00Z"), issue("a-8", priority=1, created_at="2026-01-03T00:00:00Z"),
    issue("a-7", priority=0, created_at="2026-01-04T00:00:00Z"), issue("a-6", priority=1, created_at="2026-01-02T00:00:00Z"),
    issue("a-5", priority=4, created_at="2026-01-01T00:00:00Z"), issue("a-4", priority=3, created_at="2026-01-01T00:00:00.000000001Z"),
    issue("a-10", priority=2, created_at="2026-01-01T01:00:00+01:00"), issue("a-1", priority=2, created_at="2025-12-31T23:59:59.999999999Z"))
case("order_hybrid", ORDER)
for policy in ("hybrid", "priority", "oldest"):
    case("order_by_" + policy, ORDER, READY + ["--sort", policy])
case("order_limit", ORDER, READY + ["--limit", "3", "--sort", "priority"])
BORDER = jsonl(
    issue("a-0"), issue("a-00"),
    issue("a-1", priority=2, dependencies=[dep("a-1", "a-0")]),
    issue("a-2", priority=2, dependencies=[dep("a-2", "a-0"), dep("a-2", "a-00")]),
    issue("a-3", priority=1, dependencies=[dep("a-3", "a-0")]),
    issue("a-4", priority=2, created_at="2026-01-02T04:00:00Z", dependencies=[dep("a-4", "a-0")]),
    issue("a-6", priority=2, dependencies=[dep("a-6", "a-0")]), issue("a-5", priority=2, dependencies=[dep("a-5", "a-0")]))
case("order_blocked", BORDER, BLOCKED)
case("order_blocked_limit", BORDER, BLOCKED + ["--limit", "2"])
case("order_blocked_limit_equal", BORDER, BLOCKED + ["--limit", "6"])
case("order_blocked_limit_zero", BORDER, BLOCKED + ["--limit", "0"])
case("order_ready_51", jsonl(*(issue(f"a-{i}") for i in range(1, 52))))
case("order_blocked_51", jsonl(issue("a-0"), *(issue(f"a-{i}", dependencies=[dep(f"a-{i}", "a-0")]) for i in range(1, 52))), BLOCKED)

# ---- S5: what is printed
case("print_escapes", jsonl(issue("a-1", description="".join(map(chr, range(1, 35))) + "/\\\x7f\x80é\u2028\U0001f600</script>")))
case("print_title", jsonl(issue("a-1", title='"quoted" \\ \t title')))
case("print_custom", jsonl(issue("a-1", issue_type='we"ird\\'), issue("a-2", dependencies=[dep("a-2", "a-3")], status='o"dd'), issue("a-3")), BLOCKED)

# ---- S9: two faults at once. All of them are status 7
case("two_faults_line_then_id", jsonl(issue("a-1"), issue("a-1"), "{"))


# ---- `show` and `list`, which are asked with a database that has just read the file
def show(name, text, *ids):
    case("show_" + name, text, ["show", *(ids or ["a-1"]), "--json"])


def listing(name, text, *words):
    case("list_" + name, text, ["list", "--json", *words])


def show_and_list(name, text):
    show(name, text)
    listing(name, text, "--all")


FULL = issue("a-1", title='First "q" \u00e9', description="d\n\x01x", design="de", acceptance_criteria="- [ ] one\n- [x] two \n",
             prerequisites="pre", notes="n", status="closed", priority=1, issue_type="bug", assignee="bob", owner="o",
             estimated_minutes=30, created_by="me", updated_at="2026-01-03T03:04:05.120+01:00", closed_at="2026-02-03T03:04:05Z",
             close_reason="why", closed_by_session="s", due_at="2026-03-01T00:00:00.5Z", defer_until="2026-03-02T00:00:00Z",
             external_ref="X-1", source_system="ss", source_repo="r", source_repo_path="/p", agent_context="{}", deleted_at=T,
             deleted_by="db", delete_reason="dr", original_type="ot", compaction_level=2, compacted_at=T, compacted_at_commit="c",
             original_size=5, sender="se", pinned=True, bypassed_policy=True, bypass_reason="br", policy_gates_fired=["g"],
             labels=["z", "b", "z"], comments=[comment("a-1", id=3)])
TEXT_FIELDS = ("description design acceptance_criteria prerequisites notes assignee owner created_by close_reason closed_by_session "
               "external_ref source_system source_repo_path deleted_by delete_reason original_type compacted_at_commit sender").split()

# ---- S5.5: one issue with all that it has
show_and_list("least", ONE)
show_and_list("full", jsonl(FULL))
show_and_list("empty_texts", jsonl(issue("a-1", **{key: "" for key in TEXT_FIELDS})))
show_and_list("blank_texts", jsonl(issue("a-1", **{key: " " for key in TEXT_FIELDS}, source_repo=" ", agent_context=" ")))
show_and_list("nulls", jsonl(issue("a-1", **{key: None for key in TEXT_FIELDS + [
    "estimated_minutes", "closed_at", "due_at", "defer_until", "source_repo", "agent_context", "deleted_at", "compaction_level",
    "compacted_at", "original_size"]})))
show_and_list("zeros", jsonl(issue("a-1", estimated_minutes=0, compaction_level=0, original_size=0, priority=0)))
show_and_list("negative", jsonl(issue("a-1", compaction_level=-3, original_size=-2147483648)))
show_and_list("priority_default", jsonl(issue("a-1")))
for name, more in {"closed": {"status": "closed", "closed_at": "2026-01-03T00:00:00Z"}, "closed_without_date": {"status": "closed"},
                   "done_without_date": {"status": "Done", "updated_at": "2026-01-05T01:00:00.25+01:00"},
                   "open_with_closed_at": {"status": "open", "closed_at": "2026-01-03T00:00:00Z", "close_reason": "cr"},
                   "closed_updated_first": {"status": "closed", "updated_at": "2026-01-01T00:00:00Z", "closed_at": T},
                   "updated_first": {"updated_at": "2026-01-01T00:00:00Z"}, "tombstone": {"status": "tombstone"},
                   "tombstone_deleted": {"status": "tombstone", "deleted_at": T, "deleted_by": "x", "original_type": "bug"},
                   "template": {"is_template": True}, "pinned": {"pinned": True}, "custom": {"status": "Review", "issue_type": "Odd"},
                   "dates": {"created_at": "2026-01-02T03:04:05.123456789Z", "updated_at": "2026-01-02 05:04:05.5+01:00",
                             "due_at": "2026-12-31t23:59:59.000z", "defer_until": "0001-01-01T00:00:00-00:30"}}.items():
    show_and_list(name, jsonl(issue("a-1", **more)))
show("wisp", jsonl(issue("a-wisp-1"), issue("a-2")), "a-wisp-1")
show("ephemeral", jsonl(issue("a-1", ephemeral=True)))
show("not_ephemeral", jsonl(issue("a-1", ephemeral=False)))

# ---- S1.4: which issues `show` is asked for
TWO = jsonl(issue("a-1"), issue("a-2", priority=1), issue("ab-12.3"))
show("two", TWO, "a-2", "a-1")
show("same_twice", TWO, "a-1", "a-1")
show("upper", TWO, "A-1")
show("spaces", TWO, " a-1 ")
show("child", TWO, "ab-12.3")
show("missing", TWO, "a-3")
show("second_missing", TWO, "a-1", "b-9")
show("empty_id", TWO, "")
show("part_of_name", TWO, "ab-1.3")
show("part_of_path", TWO, "ab-12")
show("part_without_prefix", TWO, "12.3")
show("part_of_two", jsonl(issue("a-12"), issue("a-13")), "a-1")
show("part_of_prefix", TWO, "b-12.3")
show("no_issues", "", "a-1")
show("refused_file", jsonl(issue("a-1"), issue("a-2", priority=9)))
show("wide_id", TWO, "\u00e4-1")
show("upper_wide", jsonl(issue("k-1")), "\u212a-1")
# 12-26: `--no-db` lowers the ids in its own words, which only an upper id shows (a wrong spec that kept them, case_of_an_id, passed
# every case: show_upper goes the other way)
case("show_upper_no_db", TWO, ["show", "A-1", "--json", "--no-db"])
case("show_upper_no_db_text", TWO, ["show", "A-1", "--no-db"])
case("show_nothing", TWO, ["show", "--json"])
case("show_unknown", ONE, ["show", "a-1", "--json", "--frob"])

# ---- S4.5: relations
LINKED = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-5"), dep("a-1", "a-4", "related"), dep("a-1", "a-3", "parent-child"), dep("a-1", "a-2", "Discovered_From"),
                               dep("a-1", "a-9", "related"), dep("a-1", "a-6", "odd_kind"), dep("a-1", "a-wisp-7")]),
    issue("a-2", title='t"2', priority=3), issue("a-3", issue_type="epic", status="in_progress"),
    issue("a-4", created_at="2026-01-01T00:00:00Z"), issue("a-5", status="Done", priority=1), issue("a-6", priority=0), issue("a-wisp-7"))
show("dependencies", LINKED)
listing("dependencies", LINKED, "--all")
show("dependents", LINKED, "a-2", "a-3", "a-4", "a-5", "a-6")
for order in (("related", "blocks", "parent-child"), ("parent-child", "related", "blocks"), ("blocks", "parent-child", "related")):
    text = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind) for kind in order]), issue("a-2"))
    show("pair_" + order[0].replace("-", "_"), text, "a-1", "a-2")
    listing("pair_" + order[0].replace("-", "_"), text)
TWICE = jsonl(issue("a-1", dependencies=[
    dep("a-1", "a-2"), dep("a-1", "a-2", created_at="2026-01-03T00:00:00Z"), dep("a-1", "a-2", "BLOCKS")]), issue("a-2"))
show("pair_twice", TWICE, "a-1", "a-2")
listing("pair_twice", TWICE)
for name, dates in {"early": ("01", "01", "01"), "late": ("01", "01", "03"), "first": ("03", "01", "01"), "middle": ("01", "02", "02")}.items():
    show("parents_" + name, jsonl(issue("a-1", dependencies=[
        dep("a-1", target, "parent-child", created_at=f"2026-01-{day}T00:00:00Z") for target, day in zip(("a-2", "a-3", "a-2"), dates)]),
        issue("a-2"), issue("a-3")))
show("parents_fraction", jsonl(issue("a-1", dependencies=[
    dep("a-1", target, "parent-child", created_at=f"2026-01-01T00:00:00.{part}Z") for target, part in (("a-2", 5), ("a-3", 1), ("a-2", 7))]),
    issue("a-2"), issue("a-3")))
show("parents_four", jsonl(issue("a-1", dependencies=[
    dep("a-1", target, "parent_child", created_at=f"2026-01-0{day}T00:00:00Z") for target, day in (("a-2", 5), ("a-3", 1), ("a-2", 5), ("a-3", 1))]),
    issue("a-2"), issue("a-3")))
show("parent_missing", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "parent-child"), dep("a-1", "a-9", "parent-child")]), issue("a-2")))
show("parent_wisp", jsonl(issue("a-1", dependencies=[dep("a-1", "a-wisp-2", "parent-child")]), issue("a-wisp-2")))
show("relations_order", jsonl(issue("a-1"), *(
    issue(f"a-{name}", priority=priority, created_at=f"2026-01-0{day}T00:00:00Z", dependencies=[dep(f"a-{name}", "a-1", kind)])
    for name, priority, day, kind in (("z", 2, 1, "blocks"), ("y", 2, 2, "related"), ("x", 2, 1, "waits-for"), ("w", 0, 1, "blocks"),
                                      ("v", 4, 1, "blocks"), ("u", 3, 2, "blocks"))), issue("a-t", dependencies=[dep("a-t", "a-1"), dep("a-t", "a-1", "related")])))
COUNTED = jsonl(
    issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-2", "related"), dep("a-1", "a-9"), dep("a-1", "a-wisp-4")]),
    issue("a-2", dependencies=[dep("a-2", "a-3", "parent-child")]), issue("a-3", dependencies=[dep("a-3", "a-2")]),
    issue("a-wisp-4", dependencies=[dep("a-wisp-4", "a-2")]), issue("a-5", status="closed", dependencies=[dep("a-5", "a-2")]))
listing("counts", COUNTED)

# ---- S4.6: the rollup
def tree(*children, root="epic"):
    return jsonl(issue("a-1", issue_type=root), *(
        issue(name, **more, dependencies=[dep(name, parent, "parent-child")]) for name, parent, more in children))


show("rollup_open", tree(("a-2", "a-1", {}), ("a-3", "a-1", {"status": "closed"})))
show("rollup_closed", tree(("a-2", "a-1", {"status": "tombstone"}), ("a-3", "a-1", {"status": "closed"})))
show("rollup_deep", tree(("a-2", "a-1", {}), ("a-3", "a-2", {"status": "in_progress"}), ("a-4", "a-3", {"status": "deferred"}),
                         ("a-5", "a-4", {"status": "Done"})), "a-1", "a-2", "a-4", "a-5")
show("rollup_cycle", jsonl(*(issue(f"a-{i}", dependencies=[dep(f"a-{i}", f"a-{i % 3 + 1}", "parent-child")]) for i in (1, 2, 3))))
show("rollup_diamond", jsonl(issue("a-1"), *(issue(f"a-{i}", dependencies=[dep(f"a-{i}", "a-1", "parent-child")]) for i in (2, 3)),
                             issue("a-4", status="draft", dependencies=[dep("a-4", "a-2", "parent-child"), dep("a-4", "a-3", "parent-child")])))
STATES = ("draft", "deferred", "open", "blocked", "in_progress", "pinned", "review", "zeta", "closed", "tombstone")
for count in range(1, len(STATES) + 1):
    show(f"rollup_states_{count}", tree(*((f"a-{i}", "a-1", {"status": state}) for i, state in enumerate(STATES[:count], 2))))
show("rollup_custom", tree(("a-2", "a-1", {"status": "review"}), ("a-3", "a-1", {"status": "alpha"}), ("a-4", "a-1", {"status": "closed"})))
show("rollup_wisp", tree(("a-wisp-2", "a-1", {}), ("a-3", "a-wisp-2", {})))
show("rollup_not_by_blocks", jsonl(issue("a-1"), issue("a-2", dependencies=[dep("a-2", "a-1"), dep("a-2", "a-1", "related")])))
show("rollup_template", tree(("a-2", "a-1", {"is_template": True})))
show("rollup_many", tree(*((f"a-{i}", "a-1", {}) for i in range(2, 14))))

# ---- S5.6: comments
show("comments", jsonl(issue("a-1", comments=[
    comment("a-1", id=7, text='q"\n', created_at="2026-01-03T00:00:00Z"), comment("a-1", id=5, author="b", created_at="2026-01-02T00:00:00.5Z"),
    comment("a-1", id=6, created_at="2026-01-03T01:00:00+01:00"), comment("a-1", id=90, created_at="2026-01-01T00:00:00Z")])))
show("comments_same_twice", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1", id=2), comment("a-1")])))
show("comments_same_twice_first", jsonl(issue("a-1", comments=[comment("a-1"), comment("a-1"), comment("a-1", id=5)]),
                                        issue("a-2", comments=[comment("a-2", id=5), comment("a-2", id=8)])), "a-1", "a-2")
show("comments_of_others", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-2", comments=[comment("a-2", id=2)])))
show("comments_clash_first", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-2", comments=[comment("a-2")])))
show("comments_clash_second", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-2", comments=[comment("a-2")])), "a-2")
show("comments_clash_elsewhere", jsonl(issue("a-1", comments=[comment("a-1", id=3)]), issue("a-2", comments=[comment("a-2")]),
                                       issue("a-3", comments=[comment("a-3")])))
show("comments_clash_moves", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-2", comments=[comment("a-2")]),
                                   issue("a-3", comments=[comment("a-3", id=2)])), "a-3")
show("comments_clash_more", jsonl(*(issue(f"a-{i}", comments=[comment(f"a-{i}")]) for i in (1, 2, 3))), "a-1", "a-2", "a-3")
show("comments_clash_wisp", jsonl(issue("a-1", comments=[comment("a-1")]), issue("a-wisp-2", comments=[comment("a-wisp-2")])))
show("comments_blank_author", jsonl(issue("a-1", comments=[comment("a-1", author=" a ", text=" b\t")])))

BIG = 2**63 - 1
for name, numbers in {"most": (BIG, BIG), "most_then_1": (BIG, 1), "below": (BIG - 1, BIG - 1), "below_then_most": (BIG - 1, BIG - 1, 5, 5)}.items():
    text = jsonl(*(issue(f"a-{i}", comments=[comment(f"a-{i}", id=number)]) for i, number in enumerate(numbers, 1)))
    case("comment_two_issues_" + name, text)
    show("comments_big_" + name, text, f"a-{len(numbers)}")
show("comments_not_positive", jsonl(issue("a-1", comments=[comment("a-1", id=-5), comment("a-1", id=7), comment("a-1", id=0)])))
show("comments_not_positive_twice", jsonl(issue("a-1", comments=[comment("a-1", id=-5), comment("a-1", id=-5), comment("a-1", id=-6)])))
show("comments_given_then_there", jsonl(issue("a-1", comments=[comment("a-1", id=0), comment("a-1", id=1), comment("a-1", id=2, text="b")])))
show_and_list("status_is_empty", jsonl(issue("a-1", status="")))
show_and_list("type_is_empty", jsonl(issue("a-1", issue_type="")))
listing("status_empty_there", jsonl(issue("a-1", status="")), "--status", "")
show("rollup_empty_status", tree(("a-2", "a-1", {"status": ""}), ("a-3", "a-2", {"status": ""})))
show("rollup_empty_status_too", tree(("a-2", "a-1", {"status": ""}), ("a-3", "a-2", {"status": "closed"})))

# ---- S4.7: the checklist
CHECKLISTS = {
    "bullets": "- [ ] a\n* [x] b\n+ [X] c\n# [ ] d\n1. [ ] e\n-- [ ] f",
    "spaces": "  - [ ] a\n\t-\t[x]\tb \n-[ ]c\n-    [ ]    d\n- [ ]\n- [ ] \n-\n- [\n- [ \n- [x\n- \n[ ] e",
    "markers": "- [-] a\n- [/] b\n- [] c\n- [xx] d\n- [  ] e\n- [\t] f\n- (x) g\n- [x]]\n- [x] [ ] h\n- x [ ] i",
    "ends": "- [ ] a\r\n- [x] b\r\r\n- [ ] c\rd\n- [ ] e\n\r\n\n- [ ] f",
    "wide_marker": "- [\u00a0] a\n- [\u2003] b\n- [\u3000] c\n- [\u0085] d\n- [\u200b] e\n- [\u00e9] f",
    "wide_spaces": "\u00a0- [ ] a\n-\u2003[ ] b\n- [ ]\u3000c d\u00a0\n- [ ] \u00a0\n\u2028- [x] e\u2029\n- [ ] f\u0085g",
    "wide_text": "- [ ] \u00e9t\u00e9 \U0001f600\n\u00e9 - [ ] no",
    "fence": "- [ ] a\n```\n- [ ] no\n```\n- [ ] b\n~~~ md\n- [ ] no\n```\n- [ ] no\n~~~~\n- [ ] c",
    "fence_length": "````\n- [ ] no\n```\n- [ ] no\n`````\n- [ ] a\n``\n- [ ] b",
    "fence_closer": "```\n- [ ] no\n``` x\n- [ ] no\n```\u00a0\n- [ ] no\n``` \t\n- [ ] a",
    "fence_opener": "``` a`b\n- [ ] a\n~~~ a`b\n- [ ] no\n~~~\n- [ ] b\n  ```rust\n- [ ] no",
    "fence_open": "- [ ] a\n```\n- [ ] no",
    "fence_indent": "\u3000```\n- [ ] no\n \t```\n- [x] a\n- ```\n- [ ] b",
    "fence_cr": "```\r\n- [ ] no\r\n```\r\n- [ ] a\r\n",
    "other_fence": "~~~\n- [ ] no\n```\n```\n~~\n~~~\n- [ ] a",
    "many": "\n".join(f"- [{' x'[i % 2]}] {i}" for i in range(12)),
    "none": "must work",
    "escapes": '- [ ] "a" \\ \x01',
}
for name, text in CHECKLISTS.items():
    show("checklist_" + name, jsonl(issue("a-1", acceptance_criteria=text)))

# ---- S4.8: what `list` shows
MIXED = jsonl(*(issue(f"a-{i}", **more) for i, more in enumerate([
    {}, {"status": "closed", "issue_type": "bug", "labels": ["x"]}, {"status": "tombstone"}, {"status": "deferred", "labels": ["x", "y"]},
    {"status": "in_progress", "issue_type": "epic", "labels": ["y"]}, {"status": "review", "issue_type": "Odd"}, {"is_template": True, "labels": ["x"]},
    {"status": "pinned", "pinned": True}, {"status": "Done", "labels": ["X"]}, {"status": "blocked", "issue_type": "feature"},
    {"status": "draft", "ephemeral": True, "labels": ["x"]}, {"status": "draft", "issue_type": "chore"}], 1)))
listing("default", MIXED)
listing("all", MIXED, "--all")
listing("empty", "")
listing("refused_file", jsonl(issue("a-1", priority=9)))
for state in ("open", "closed", "tombstone", "deferred", "in_progress", "inprogress", "review", "REVIEW", "Closed", "pinned", "blocked", "draft",
              "done", "nothing", "all", "ALL", " all ", "", " open", "\u00e9"):
    name = {"REVIEW": "review_upper", "ALL": "all_upper", " all ": "all_spaces", "": "empty", " open": "space", "\u00e9": "wide"}.get(state, state.lower())
    if state == "Closed":
        name = "closed_upper"
    listing("status_" + name, MIXED, "--status", state)
listing("status_two", MIXED, "--status", "open", "--status", "closed")
listing("status_same_twice", MIXED, "--status", "open", "--status", "open")
listing("status_open_and_all", MIXED, "--status", "open", "--all")
listing("status_tombstone_all", MIXED, "--status", "tombstone", "--all")
listing("status_all_and_open", MIXED, "--status", "open", "--status", "all")
listing("status_all_and_unknown", MIXED, "--status", "nothing", "--status", "all")
listing("status_unknown_and_open", MIXED, "--status", "open", "--status", "nothing")
listing("status_unused", ONE, "--status", "closed")
listing("status_only_on_wisp", jsonl(issue("a-1"), issue("a-2", status="odd", ephemeral=True)), "--status", "odd")
listing("status_only_on_template", jsonl(issue("a-1"), issue("a-2", status="odd", is_template=True)), "--status", "odd")
listing("status_comma", MIXED, "--status", "open,closed")
for kind in ("bug", "epic", "odd", "ODD", "task", "nothing", "", " task"):
    name = {"ODD": "odd_upper", "": "empty", " task": "space"}.get(kind, kind)
    listing("type_" + name, MIXED, "--type", kind)
listing("type_two", MIXED, "--type", "epic", "--type", "feature")
listing("type_all", MIXED, "--type", "bug", "--all")
for label in ("x", "X", "y", "none", ""):
    listing("label_" + {"X": "upper", "": "empty"}.get(label, label), MIXED, "--label", label)
listing("label_two", MIXED, "--label", "x", "--label", "y")
listing("label_same_twice", MIXED, "--label", "x", "--label", "x", "--all")
listing("label_all", MIXED, "--label", "x", "--all")
listing("label_status_type", MIXED, "--label", "y", "--status", "in_progress", "--type", "epic")
for count in ("0", "1", "3", "7", "8", "18446744073709551615"):
    listing("limit_" + (count if len(count) < 9 else "most"), MIXED, "--limit", count)
listing("limit_bad", MIXED, "--limit", "-1")
listing("limit_too_large", MIXED, "--limit", "18446744073709551616")
listing("limit_status", MIXED, "--limit", "1", "--status", "closed")
listing("limit_label", MIXED, "--limit", "1", "--label", "x", "--all")
listing("limit_97", jsonl(*(issue(f"a-{i}", priority=i % 5) for i in range(1, 101))), "--limit", "97")
listing("order", ORDER)
listing("order_limit", ORDER, "--limit", "4")
listing("order_ties", jsonl(issue("b-1"), issue("a-2"), issue("a-10"), issue("a-1"), issue("a-1.2"), issue("a-1.10")))
listing("order_all", jsonl(issue("a-1", status="closed"), issue("a-2"), issue("a-3", priority=0, status="closed"), issue("a-4", priority=4)), "--all")
case("list_short_options", MIXED, ["list", "--json", "-a", "-s", "closed", "-t", "bug", "-l", "x"])
case("list_unknown", ONE, ["list", "--json", "--frob"])
case("list_51", jsonl(*(issue(f"a-{i}") for i in range(1, 52))), ["list", "--json"])
case("list_status_option", MIXED, ["list", "--json", "--status", "--all"])
case("list_no_db", MIXED, ["list", "--json", "--no-db"])
case("show_no_db", LINKED, ["show", "a-1", "--json", "--no-db"])
case("show_no_flush", LINKED, ["show", "a-1", "--json", "--no-auto-flush", "--no-daemon"])
case("show_limit", ONE, ["show", "a-1", "--json", "--limit", "3"])
case("show_status", ONE, ["show", "a-1", "--json", "--status", "open"])
case("list_id", ONE, ["list", "a-1", "--json"])
case("list_twice", ONE, ["list", "--json", "--all", "--all"])
case("list_limit_twice", ONE, ["list", "--json", "--limit", "1", "--limit", "1"])

# ---- S1.6, S5.10: `comments`
SAID = jsonl(
    issue("a-1", comments=[comment("a-1", id=4, text='one\n"two"\t\u00e9', created_at="2026-01-01T00:00:00.5+02:00"),
                           comment("a-1", id=3, author="you", created_at="2025-12-31T21:00:00Z"),
                           comment("a-1", id=2, created_at="2025-12-31T22:00:00.500Z")]),
    issue("a-2"), issue("a-wisp-1"),
    issue("a-3", comments=[comment("a-3", id=3), comment("a-3", id=0, text="new"), comment("a-3", id=0, text="new")]))
case("comments_list", SAID, ["comments", "list", "a-1", "--json"])
case("comments_short", SAID, ["comments", "a-1", "--json"])
case("comments_first", SAID, ["comments", "--json", "a-3"])
case("comments_upper", SAID, ["comments", "list", "A-1", "--json"])
case("comments_none", SAID, ["comments", "a-2", "--json"])
case("comments_missing", SAID, ["comments", "a-9", "--json"])
case("comments_wisp", SAID, ["comments", "a-wisp-1", "--json"])
case("comments_part", SAID, ["comments", "3", "--json"])
case("comments_no_id", SAID, ["comments", "--json"])
case("comments_list_no_id", SAID, ["comments", "list", "--json"])
case("comments_two_ids", SAID, ["comments", "a-1", "a-2", "--json"])
case("comments_list_two_ids", SAID, ["comments", "list", "a-1", "a-2", "--json"])
case("comments_limit", SAID, ["comments", "a-1", "--json", "--limit", "1"])
case("comments_no_db", SAID, ["comments", "a-1", "--json", "--no-db"])
case("comments_no_db_first", SAID, ["comments", "a-3", "--json", "--no-db"])
case("comments_no_flush", SAID, ["comments", "a-1", "--json", "--no-auto-flush"])
case("comments_refused_file", SAID + "{", ["comments", "a-1", "--json"])
case("comments_empty_file", "", ["comments", "a-1", "--json"])

# ---- S4.10, S5.9: `dep cycles`
CYCLES, OVER = ["dep", "cycles", "--json"], ["dep", "cycles", "--json", "--include-closed"]


def web(text, **more):
    """Issues from a text such as `1>2,3 2>1*`: the first waits for the others. `+` in front of a target makes it a parent."""
    rows = []
    for word in text.split():
        name, _, targets = word.partition(">")
        over = name.endswith("*")
        name = name.rstrip("*")
        deps = [dep(f"a-{name}", "a-" + t.lstrip("+"), "parent-child" if t[0] == "+" else "blocks") for t in targets.split(",") if t]
        rows.append(issue(f"a-{name}", **({"status": "closed", "closed_at": T} if over else {}), dependencies=deps, **more))
    return jsonl(*rows)


for name, text in {
    "none": "1 2>1 3>1,2",
    "two": "1>2 2>1",
    "three": "1>2 2>3 3>1",
    "three_back": "3>1 2>3 1>2",
    "tails": "0>1 1>2 2>1,3 3>4 4",
    "smaller_outside": "0 1>0,2 2>0,1",
    "separate": "4>3 3>4 2>1 1>2",
    "one_way": "1>2 2>1,3 3>4 4>3",
    "eight": "1>2 2>1,3 3>2",
    "eight_up": "2>1,3 1>2 3>2",
    "dead_end": "1>2 2>3,4 3>2 4>1",
    "deep_first": "1>2 2>3,4 3>4 4>1",
    "deep_first_back": "4>1 3>4 2>4,3 1>2",
    "seen_again": "1>2,3 2>4 3>1 4>2,5 5>3",
    "two_ways": "1>3,2 2>1 3>1",
    "ids_as_bytes": "10>2 2>10 9>10",
    "by_bytes": "1>9,10 9>1 10>1",
    "parent_only": "1>+2 2",
    "parent_and_blocks": "1>+2,2 2",
    "parent_ring": "1>+2 2>+1",
    "parent_turned": "1>+2 2>1",
    "parent_long": "1>+2 2>+3 3>1",
    "closed_two": "1*>2 2*>1",
    "closed_one": "1*>2 2>1",
    "closed_and_open": "1*>2 2*>1 3>4 4>3",
    "closed_behind": "1>2 2>1 3*>4 4*>3",
    "closed_beside": "1*>2 2*>1,3 3",
    "missing": "1>2 2>3",
    "long": "12>1 11>12 10>11 9>10 8>9 7>8 6>7 5>6 4>5 3>4 2>3 1>2",
    "long_back": "1>2 2>3 3>4 4>5 5>6 6>7 7>8 8>9 9>10 10>11 11>12 12>1",
    "every_arc": "1>2 2>3,4,5,6,7 3>2 4>2 5>2 6>2 7>1",
    "crowd": "1>2,3,4 2>1,3,4 3>1,2,4 4>1,2,3",
    "ladder": "1>2 2>1,3 3>4 4>3,5 5>6 6>5",
}.items():
    case("cycles_" + name, web(text), CYCLES)
    case("cycles_" + name + "_over", web(text), OVER)
RING = web("1>2 2>1")
case("cycles_empty_file", "", CYCLES)
case("cycles_blocking", RING, CYCLES + ["--blocking-only"])
case("cycles_both", web("1*>2 2*>1 3>4 4>3"), ["dep", "cycles", "--include-closed", "--blocking-only", "--json"])
case("cycles_no_db", RING, CYCLES + ["--no-db"])
case("cycles_twice", RING, CYCLES + ["--blocking-only", "--blocking-only"])
case("cycles_unknown", RING, CYCLES + ["--frob"])
case("cycles_word", RING, CYCLES + ["a-1"])
case("cycles_limit", RING, CYCLES + ["--limit", "1"])
case("cycles_no_word", RING, ["dep", "--json"])
case("cycles_refused_file", RING + "{", CYCLES)
# br refuses this file with status 5, its status for errors of dependencies, and reports an error, not a cycle.
case("cycles_self", jsonl(issue("a-1", dependencies=[dep("a-1", "a-1")])), CYCLES)
for kind in ("related", "waits-for", "conditional_blocks", "Blocks", "discovered-from", "odd"):
    name = kind.lower().replace("-", "_")
    case("cycles_kind_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind)]), issue("a-2", dependencies=[dep("a-2", "a-1", kind)])), CYCLES)
for name, more in {
    "tombstone": dict(status="tombstone", deleted_at=T), "template": dict(is_template=True), "pinned": dict(status="pinned", pinned=True),
    "deferred": dict(status="deferred"), "odd": dict(status="odd"), "empty": dict(status=""),
}.items():
    case("cycles_status_" + name, web("1>2 2>1", **more), OVER)
case("cycles_wisp", jsonl(issue("a-1", dependencies=[dep("a-1", "a-wisp-2")]), issue("a-wisp-2", dependencies=[dep("a-wisp-2", "a-1")])), CYCLES)
case("cycles_quoted_status", jsonl(issue("a-1", status='o"k', dependencies=[dep("a-1", "a-2")]), issue("a-2", dependencies=[dep("a-2", "a-1")])), CYCLES)
case("cycles_same_pair_twice", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-2", "waits-for"), dep("a-1", "a-2")]),
                                     issue("a-2", dependencies=[dep("a-2", "a-1")])), CYCLES)
case("cycles_of_refused", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "external:p:c")]),
                                issue("a-2", dependencies=[dep("a-2", "a-1")])), CYCLES)

# ---- S4.11, S5.11: `search`
def search(name, text, *words):
    case("search_" + name, text, ["search", *words, "--json"])


FOUND = jsonl(
    issue("a-1", title="A Needle here"), issue("a-2", description="some\nNEEDLE\ttext", priority=0), issue("a-needle1"),
    issue("a-4", comments=[comment("a-4"), comment("a-4", id=2, text="a nEEdle", author="pin")]),
    issue("a-5", status="closed", closed_at=T, title="needle closed"), issue("a-6", status="tombstone", title="needle gone"),
    issue("a-7", is_template=True, title="needle template"), issue("a-8", status="deferred", title="needle later"),
    issue("a-9", notes="pin", design="pin", acceptance_criteria="pin", labels=["pin"], assignee="pin", owner="pin", created_by="pin",
          external_ref="pin", issue_type="pin", close_reason="pin", agent_context="pin", prerequisites="pin"),
    issue("a-10", status="closed", closed_at=T, comments=[comment("a-10", id=5, text="needle")]),
    issue("a-11", title="caf\u00c9 \u212aelvin 100% a_b x\\y \"q\""), issue("a-12", status="pinned", title="needle pinned", pinned=True),
    issue("a-wisp-1", title="needle wisp"), issue("a-13", ephemeral=True, title="needle ephemeral"),
    issue("a-14", title="two  spaces", priority=0, dependencies=[dep("a-14", "a-1")]), issue("a-15", status="review", title="needle review"),
    issue("a-16", status="closed", closed_at=T, is_template=True, title="needle closed template"))
for name, word in {
    "word": "needle", "upper": "NEEDLE", "nothing": "nowhere", "white": " \tneedle\r\n", "wide_white": "\u3000needle\u00a0", "control": "\x1fneedle",
    "empty": "", "blank": " \n", "two_lines": "some\nneedle", "percent": "100%", "underscore": "a_b", "like": "a%b", "backslash": "x\\y",
    "quotes": '"q"', "two_spaces": "two  spaces", "one_space": "two spaces", "kelvin": "kelvin", "wide": "caf\u00e9", "id": "a-1", "id_upper": "A-1",
    "other_fields": "pin", "one_letter": "e", "whole_title": "a needle here", "longer": "a needle here!", "end": "here", "command": "list",
}.items():
    search(name, FOUND, word)
search("all", FOUND, "needle", "--all")
search("all_short", FOUND, "-a", "needle")
for limit in (0, 1, 6, 7, 8, 2**63 - 2, 2**63 - 1, 2**64 - 1, 2**64):
    search(f"limit_{limit}", FOUND, "needle", "--limit", str(limit))
search("limit_all", FOUND, "needle", "--all", "--limit", "8")
search("limit_huge_all", FOUND, "needle", "--all", "--limit", str(2**63 - 1))
search("fifty_one", jsonl(*(issue(f"a-{i}") for i in range(1, 52))), "a-")
search("repeats", jsonl(issue("b-1", title="aaab"), issue("b-2", title="aab"), issue("b-3", title="ababac")), "aab")
search("overlap", jsonl(issue("b-1", title="ababac"), issue("b-2", title="abac")), "abac")
search("order", jsonl(issue("b-3", priority=1), issue("b-1"), issue("b-2", created_at="2026-01-02T00:00:00Z"), issue("b-4", priority=1)), "b")
search("counts", LINKED, "a-")
search("in_one_comment", jsonl(issue("b-1", comments=[comment("b-1", text="on"), comment("b-1", id=2, text="e")])), "one")
search("between_fields", jsonl(issue("b-1", title="on", description="e")), "one")
search("no_word", FOUND)
search("two_words", FOUND, "needle", "here")
search("like_an_option", FOUND, "-needle")
search("no_db", FOUND, "needle", "--no-db")
search("no_flush", FOUND, "needle", "--no-auto-flush", "--no-daemon")
search("unknown", FOUND, "needle", "--frob")
search("refused_file", FOUND + "{", "needle")
search("empty_file", "", "needle")
search("empty_and_refused", FOUND + "{", "")



# ---- S12: comments add. The answer, and the files after it (legacy/oracle.py)
def add(name, text, *words, before=()):
    case("add_" + name, text, [*before, "comments", "add", *words])


def _pack_bundle_value(data):
    """Compress hex: bundle files over 4 KB to zhex: so any slice calling bundle() gets zhex: automatically."""
    if not isinstance(data, str):
        return data
    prefix, rest = "", data
    if rest.startswith("group:"):
        prefix += "group:"
        rest = rest[6:]
    if rest.startswith("mode:"):
        mode, sep, tail = rest[5:].partition(":")
        if sep:
            prefix += "mode:" + mode + ":"
            rest = tail
    if rest.startswith("old:"):
        prefix += "old:"
        rest = rest[4:]
    if rest.startswith("hex:") and len(rest) > 4 + 2 * 4096:
        return prefix + "zhex:" + zlib.compress(bytes.fromhex(rest[4:]), 9).hex()
    return data


def bundle(home=None, root=None, **files):
    """A folder: issues.jsonl, config.yaml and what else the case names, by its path under .beads/ with / as __; the files
    of a home folder of its own, by their path in it, in `home`; and others in the folder, by their path, in `root`."""
    out = {".beads/config.yaml": "issue_prefix: zz\n"}
    out.update({".beads/" + path.replace("__", "/"): data for path, data in files.items()})
    out.update({"~/" + path: data for path, data in (home or {}).items()})
    out.update(root or {})
    out = {k: _pack_bundle_value(v) for k, v in out.items()}
    return json.dumps(out, ensure_ascii=False)


TALKED = jsonl(issue("a-1"), issue("a-2", comments=[comment("a-2", id=7), comment("a-2", id=3, text="older", created_at="2026-01-01T00:00:00Z")]),
               issue("a-3"))
add("first", ONE, "a-1", "hello", "--json")
add("next_number", TALKED, "a-1", "hello", "--json")
add("on_one_with_comments", TALKED, "a-2", "third", "--json")
add("words", ONE, "a-1", "two", "words", " three ", "--json")
add("message", ONE, "a-1", "-m", "by -m", "--json")
add("message_long", ONE, "a-1", "--message", "by --message", "--json")
add("message_and_words", ONE, "a-1", "words", "-m", "the message", "--json")
add("no_text", ONE, "a-1", "--json")
add("empty", ONE, "a-1", "", "--json")
add("blank", ONE, "a-1", " \t\n", "--json")
add("wide_blank", ONE, "a-1", "\u3000\u00a0", "--json")
add("escapes", ONE, "a-1", 'q"b\\s/ line\nline\ttab \x01\x1f\x7f \u00e9 \U0001f600 \u2028 </script>', "--json")
add("text_like_option", ONE, "a-1", "--", "-x", "--json")
add("file", bundle(**{"issues.jsonl": ONE, "note.txt": "from a file\n"}), "a-1", "--file", ".beads/note.txt", "--json", before=["@bundle"])
add("file_short", bundle(**{"issues.jsonl": ONE, "note.txt": "f"}), "a-1", "-f", ".beads/note.txt", "--json", before=["@bundle"])
add("file_and_message", bundle(**{"issues.jsonl": ONE, "note.txt": "file wins"}), "a-1", "-f", ".beads/note.txt", "-m", "m", "--json",
    before=["@bundle"])
add("file_missing", ONE, "a-1", "--file", ".beads/none.txt", "--json")
add("file_blank", bundle(**{"issues.jsonl": ONE, "note.txt": " \n"}), "a-1", "-f", ".beads/note.txt", "--json", before=["@bundle"])
add("file_nul", bundle(**{"issues.jsonl": ONE, "note.txt": "a\x00b"}), "a-1", "-f", ".beads/note.txt", "--json", before=["@bundle"])
add("file_stdin", ONE, "a-1", "-f", "-", "--json")
add("author", ONE, "a-1", "hi", "--author", "ann", "--json")
add("actor", ONE, "a-1", "hi", "--actor", "bob", "--json")
add("author_and_actor", ONE, "a-1", "hi", "--author", "ann", "--actor", "bob", "--json")
add("author_blank", ONE, "a-1", "hi", "--author", " ", "--actor", "bob", "--json")
add("author_200", ONE, "a-1", "hi", "--author", "x" * 200, "--json")
add("author_201", ONE, "a-1", "hi", "--author", "x" * 201, "--json")
add("author_wide_200", ONE, "a-1", "hi", "--author", "\u00e9" * 100, "--json")
add("author_wide_201", ONE, "a-1", "hi", "--author", "\u00e9" * 100 + "x", "--json")
for variable in ("USER", "LOGNAME", "USERNAME", "BD_ACTOR", "BEADS_ACTOR"):
    add("env_" + variable.lower(), ONE, "a-1", "hi", "--json", before=[f"@{variable}=v-{variable.lower()}"])
add("env_order", ONE, "a-1", "hi", "--json", before=["@USERNAME=u3", "@LOGNAME=u2", "@USER=u1", "@BEADS_ACTOR=u0"])
add("env_blank", ONE, "a-1", "hi", "--json", before=["@BD_ACTOR= ", "@USER=u1"])
add("env_and_actor", ONE, "a-1", "hi", "--actor", "bob", "--json", before=["@USER=u1"])
add("config_actor", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nactor: carol\n"}), "a-1", "hi", "--json",
    before=["@bundle", "@USER=u1"])
add("missing", TALKED, "a-9", "hi", "--json")
add("upper_id", TALKED, "A-1", "hi", "--json")
add("partial_id", TALKED, "1", "hi", "--json")
add("tombstone", jsonl(issue("a-1", status="tombstone", deleted_at=T)), "a-1", "hi", "--json")
add("closed", jsonl(issue("a-1", status="closed", closed_at=T)), "a-1", "hi", "--json")
add("closed_without_date", jsonl(issue("a-1", status="closed")), "a-1", "hi", "--json")
add("plain", ONE, "a-1", "hi")
add("quiet", ONE, "a-1", "hi", "-q", "--json")
add("no_db", TALKED, "a-1", "hi", "--json", "--no-db")
add("no_auto_flush", TALKED, "a-1", "hi", "--json", "--no-auto-flush")
add("lock_timeout", ONE, "a-1", "hi", "--json", "--lock-timeout", "5")
add("refused_file", ONE + "{\n", "a-1", "hi", "--json")
add("empty_file", "", "a-1", "hi", "--json")
add("full", jsonl(FULL), "a-1", "hi", "--json")
add("full_other", jsonl(FULL, issue("a-2")), "a-2", "hi", "--json")
add("dated", jsonl(issue("a-1", created_at="2026-01-01T02:00:00.5+02:00", updated_at="2026-01-01T00:00:00.123456789Z")), "a-1", "hi", "--json")
add("labels", jsonl(issue("a-1", labels=["z", "b", "z", "B"])), "a-1", "hi", "--json")
add("dependencies", jsonl(issue("a-1", dependencies=[dep("a-1", "a-3", "related"), dep("a-1", "a-2"), dep("a-1", "a-2", "parent-child")]),
                          issue("a-2"), issue("a-3")), "a-1", "hi", "--json")
add("unknown_fields", jsonl(issue("a-1", whatever={"deep": [1]}, zzz=None)), "a-1", "hi", "--json")
# What the export keeps of the dependencies (S12.8). With --no-db every line is written, so each case shows all of them.
for name, first, second in (("blocks_found", "blocks", "discovered-from"), ("found_blocks", "discovered-from", "blocks"),
                            ("blocks_blocks", "blocks", "blocks"), ("related_related", "related", "related"),
                            ("parents", "parent-child", "parent-child"), ("blocks_related", "blocks", "related")):
    add("deps_back_" + name, jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", first)]),
                                   issue("a-2", dependencies=[dep("a-2", "a-1", second, created_at="2026-01-03T00:00:00Z")])),
        "a-1", "hi", "--json", "--no-db")
add("deps_kinds", jsonl(issue("a-1", dependencies=[dep("a-1", f"a-{n}", kind) for n, kind in enumerate(
    ("Blocks", "BLOCKS", "parent_child", "Parent-Child", "waits_for", "custom-kind", "", "Custom_Kind", "Caused_By"), start=2)]),
    *(issue(f"a-{n}") for n in range(2, 11))), "a-1", "hi", "--json", "--no-db")
GONE = jsonl(issue("a-1", dependencies=[dep("a-1", "gone-1"), dep("a-1", "a-2", "related"), dep("a-1", "a-3"),
                                         dep("a-1", "a-4-wisp-x", "related")]),
             issue("a-2", status="tombstone"), issue("a-3", ephemeral=True), issue("a-4-wisp-x"))
add("deps_gone", GONE, "a-1", "hi", "--json")
add("deps_gone_no_db", GONE, "a-1", "hi", "--json", "--no-db")  # refused: the export would lose the wisps
# A comment on a wisp, or on nothing, in a file with wisps: also with --no-db br doesn't get to its export, and makes no copy
WISPS = jsonl(issue("a-1"), issue("a-2", ephemeral=True), issue("a-wisp-3"), issue("a-4", status="tombstone"), issue("a-5", issue_type="epic"))
for name, words in (("ephemeral", ["a-2", "hi"]), ("ephemeral_upper", ["A-2", "hi"]), ("id", ["a-wisp-3", "hi"]), ("missing", ["a-9", "hi"]),
                    ("tombstone", ["a-4", "hi"]), ("blank", ["a-1", " "]), ("ephemeral_blank", ["a-2", " "]),
                    ("ephemeral_author", ["a-2", "hi", "--author", "x" * 201])):
    add(f"wisps_{name}", WISPS, *words, "--json")
    add(f"wisps_{name}_no_db", WISPS, *words, "--json", "--no-db")
add("deps_gone_tombstone", jsonl(issue("a-1", dependencies=[dep("a-1", "gone-1"), dep("a-1", "a-2", "related")]),
                                 issue("a-2", status="tombstone")), "a-1", "hi", "--json", "--no-db")
# Fields of the export line that the cases above leave open (S12.8).
add("export_bypass_false", jsonl(issue("a-1", bypassed_policy=False, bypass_reason="", policy_gates_fired=[])), "a-1", "hi", "--json")
add("export_bypass_reason_only", jsonl(issue("a-1", bypass_reason="r", policy_gates_fired=["z", "a", "z"])), "a-1", "hi", "--json")
for name, more in {"nothing": {}, "null": {"bypass_reason": None, "policy_gates_fired": None}, "empty": {"bypass_reason": "", "policy_gates_fired": []},
                   "no_reason": {"bypass_reason": "", "policy_gates_fired": ["g"]}, "no_gates": {"bypass_reason": "r", "policy_gates_fired": []},
                   "empty_gate": {"bypass_reason": " ", "policy_gates_fired": [""]}}.items():
    text = jsonl(issue("a-1", bypassed_policy=True, **more))
    add(f"export_bypass_{name}", text, "a-1", "hi", "--json")
    add(f"export_bypass_{name}_no_db", text, "a-1", "hi", "--json", "--no-db")
    case(f"show_bypass_{name}", text, ["show", "a-1", "--json"])
add("export_bypass_gates", jsonl(issue("a-1", bypassed_policy=True, policy_gates_fired=["z", "a", "z", ""])), "a-1", "hi", "--json")
add("export_comments_same_twice", jsonl(issue("a-1", comments=[comment("a-1", id=2), comment("a-1", id=2)])), "a-1", "hi", "--json")
add("export_link_fields", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=' {"a": 1, "b":[ ]} ', created_by="", thread_id=""),
                                                         dep("a-1", "a-3", metadata="\t", created_by=" ", thread_id=" t ")]),
                                issue("a-2"), issue("a-3")), "a-1", "hi", "--json")
add("export_link_nulls", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata=None, created_by=None, thread_id=None)]),
                               issue("a-2")), "a-1", "hi", "--json")
add("export_flags", jsonl(issue("a-1", ephemeral=False, pinned=False, is_template=True, estimated_minutes=0, original_size=0,
                                compaction_level=0, compacted_at_commit="")), "a-1", "hi", "--json")
add("export_comments_tied", jsonl(issue("a-1", comments=[
    comment("a-1", id=1, author="b", text="x"), comment("a-1", id=2, author="a", text="y"), comment("a-1", id=3, author="a", text="x"),
    comment("a-1", id=4, author="a", text="x", created_at="2026-01-02T03:04:05.5Z"),
    comment("a-1", id=5, author="a", text="x", created_at="2026-01-02T04:04:05+01:00")])), "a-1", "hi", "--json")
add("export_wisp_comments", jsonl(issue("a-0-wisp-q", comments=[comment("a-0-wisp-q", id=9)]),
                                  issue("a-1", comments=[comment("a-1", id=2)])), "a-1", "hi", "--json")
add("export_others_no_db", jsonl(issue("a-2", created_at="2026-01-05T00:00:00Z", updated_at="2026-01-01T00:00:00Z", status="closed"),
                                 issue("a-1"), issue("a-10", issue_type="Bug", status="Open")), "a-1", "hi", "--json", "--no-db")
# A tombstone anywhere in the file: br takes another path (retention), which sorts the lines by id (add_random_0).
for name, more in (("plain", {}), ("deleted_long_ago", {"deleted_at": "2026-01-01T00:00:00Z"}),
                   ("deleted_lately", {"deleted_at": "2026-09-20T00:00:00Z"}),
                   ("deleted_31_days_ago", {"deleted_at": "2026-08-21T14:13:19Z"}),
                   ("deleted_30_days_ago", {"deleted_at": "2026-08-22T14:13:21Z"})):
    UNSORTED = jsonl(issue("a-3"), issue("a-1"), issue("a-2", status="tombstone", **more))
    add("tomb_" + name, UNSORTED, "a-1", "hi", "--json")
    add("tomb_" + name + "_no_db", UNSORTED, "a-1", "hi", "--json", "--no-db")
add("tomb_none", jsonl(issue("a-3"), issue("a-1"), issue("a-2", status="closed")), "a-1", "hi", "--json")
add("deps_twice", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", created_by="one", metadata='{"n":1}'),
                                                   dep("a-1", "a-2", created_at="2026-01-05T00:00:00Z", created_by="two"),
                                                   dep("a-1", "a-2", "BLOCKS", created_by="three")]), issue("a-2")),
    "a-1", "hi", "--json", "--no-db")
add("deps_back_twice", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "related")]),
                             issue("a-2", dependencies=[dep("a-2", "a-1", "blocks"), dep("a-2", "a-1", "waits-for")])),
    "a-1", "hi", "--json", "--no-db")
add("deps_back_db", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "blocks")]),
                          issue("a-2", dependencies=[dep("a-2", "a-1", "discovered-from", created_at="2026-01-03T00:00:00Z")])),
    "a-2", "hi", "--json")
add("lines_kept", '{"id": "a-2", "title": "two", "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z", "zzz": 1}\r\n'
    "\n  \n" + jsonl(issue("a-1")) + '{"title":"three","id":"a-3","created_at":"2026-01-02T03:04:05+01:00","updated_at":"2026-01-02T03:04:05Z"}',
    "a-1", "hi", "--json")
add("comments_renumbered", jsonl(issue("a-1", comments=[comment("a-1", id=0), comment("a-1", id=-2, text="b")]),
                                 issue("a-2", comments=[comment("a-2", id=1, text="c"), comment("a-2", id=1, text="d")])), "a-2", "hi", "--json")
add("comments_not_positive", jsonl(issue("a-1", comments=[comment("a-1", id=0), comment("a-1", id=-2, text="b")]), issue("a-2")),
    "a-2", "hi", "--json")
add("comments_shared_number", jsonl(issue("a-1", comments=[comment("a-1", id=4)]), issue("a-2", comments=[comment("a-2", id=4, text="d")])),
    "a-2", "hi", "--json")
add("created_later", jsonl(issue("a-1", created_at="2099-01-01T00:00:00Z", updated_at="2099-01-01T00:00:00Z")), "a-1", "hi", "--json")
add("comments_sorted", jsonl(issue("a-1", comments=[comment("a-1", id=5, text="late", created_at="2026-01-05T00:00:00Z"),
                                                    comment("a-1", id=2, text="early", created_at="2026-01-01T00:00:00Z"),
                                                    comment("a-1", id=4, author="a", created_at="2026-01-05T00:00:00Z")])), "a-1", "hi", "--json")
# Numbers that run against the dates. comments_sorted has them in one order by both, so it can't tell them apart.
add("comments_by_date_not_number", jsonl(issue("a-1", comments=[comment("a-1", id=1, text="late", created_at="2026-01-05T00:00:00Z"),
                                                                comment("a-1", id=2, text="early", created_at="2026-01-01T00:00:00Z")])),
    "a-1", "hi", "--json")
# Two copies of one dependency with one date: which stays? In deps_twice the later date is never tied.
add("deps_tied", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", created_by="one", metadata='{"n":1}'),
                                                  dep("a-1", "a-2", created_by="two", metadata='{"n":2}')]), issue("a-2")),
    "a-1", "hi", "--json")
# Another issue updated before it was created, with --no-db: S2.6.4 puts created_at in its place. Open, since
# export_others_no_db closed it without closed_at, which S2.6.5 refuses.
add("export_others_updated_first_no_db", jsonl(issue("a-2", created_at="2026-01-05T00:00:00Z", updated_at="2026-01-01T00:00:00Z"),
                                               issue("a-1")), "a-1", "hi", "--json", "--no-db")
add("history_same", bundle(**{"issues.jsonl": ONE, ".br_history__issues.20260920_000000_000000000.jsonl": ONE,
                              ".br_history__issues.20260920_000000_000000000.jsonl.meta.json":
                              '{"target":{"kind":"relative","path":"issues.jsonl"},"protected":false,"raw_sha256":"%s"}'
                              % __import__("hashlib").sha256(ONE.encode()).hexdigest()}), "a-1", "hi", "--json", before=["@bundle"])
add("history_older", bundle(**{"issues.jsonl": ONE, ".br_history__issues.20260920_000000_000000000.jsonl": "old\n"}),
    "a-1", "hi", "--json", before=["@bundle"])
add("history_recent", bundle(**{"issues.jsonl": ONE, ".br_history__issues.20260921_141300_000000000.jsonl": "old\n"}),
    "a-1", "hi", "--json", before=["@bundle"])
for name, stamp in (("throttled", "20260921_141318_000000000"), ("too_old", "20260801_000000_000000000"),
                    ("future", "20261001_000000_000000000"), ("odd_name", "2026092_141300_000000000")):
    add("history_" + name, bundle(**{"issues.jsonl": ONE, f".br_history__issues.{stamp}.jsonl": "old\n"}), "a-1", "hi", "--json",
        before=["@bundle"])
add("history_budget", bundle(**{"issues.jsonl": ONE, ".br_history__issues.20260920_000000_000000000.jsonl": "old\n" * 20}),
    "a-1", "hi", "--json", before=["@bundle", "@BR_HISTORY_MAX_BYTES=60"])
# What the shell decides alone, each found by a planted bug in the shell that survived the cases above (shell-bugs.toml).


def sidecar(text, protected=False, kind="relative", path="issues.jsonl"):
    return '{"target":{"kind":"%s","path":"%s"},"protected":%s,"raw_sha256":"%s"}' % (
        kind, path, "true" if protected else "false", __import__("hashlib").sha256(text.encode()).hexdigest())


def copies(*stamps, text="old\n", **more):
    """A copy of issues.jsonl in .br_history for each stamp, with a sidecar if `more` says how."""
    out = {}
    for stamp in stamps:
        out[f".br_history__issues.{stamp}.jsonl"] = text
        if more:
            out[f".br_history__issues.{stamp}.jsonl.meta.json"] = sidecar(text, **more)
    return out


add("author_spaced", ONE, "a-1", "hi", "--author", " ann ", "--json")
add("actor_spaced", ONE, "a-1", "hi", "--actor", " bob ", "--json")
add("env_user_spaced", ONE, "a-1", "hi", "--json", before=["@USER= u1 "])
add("config_and_env_actor", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nactor: carol\n"}), "a-1", "hi", "--json",
    before=["@bundle", "@BD_ACTOR=dan"])
add("config_actor_quoted", bundle(**{"issues.jsonl": ONE, "config.yaml": 'issue_prefix: zz\nactor: "carol"\n'}), "a-1", "hi", "--json",
    before=["@bundle"])
add("config_actor_comment", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\nactor: carol # me\n"}), "a-1", "hi",
    "--json", before=["@bundle"])
add("quiet_plain", ONE, "a-1", "hi", "-q")
add("file_not_utf8", bundle(**{"issues.jsonl": ONE, "note.txt": "hex:61ff0a"}), "a-1", "-f", ".beads/note.txt", "--json",
    before=["@bundle"])
# 30 days to the nanosecond: the first stays, and the second goes.
add("history_30_days", bundle(**{"issues.jsonl": ONE, **copies("20260822_141320_000000000")}), "a-1", "hi", "--json", before=["@bundle"])
add("history_30_days_1ns", bundle(**{"issues.jsonl": ONE, **copies("20260822_141319_999999999")}), "a-1", "hi", "--json",
    before=["@bundle"])
# 100 copies, a minute apart: with the new one the first goes.
add("history_hundred", bundle(**{"issues.jsonl": ONE, **copies(*(f"20260901_{n // 60:02}{n % 60:02}00_000000000" for n in range(100)))}),
    "a-1", "hi", "--json", before=["@bundle"])
add("history_budget_verified", bundle(**{"issues.jsonl": ONE, **copies("20260920_000000_000000000", protected=False)}), "a-1", "hi",
    "--json", before=["@bundle", "@BR_HISTORY_MAX_BYTES=60"])
# Protected copies: one 2 seconds old, which would hold the new copy back, and one 51 days old, which would go.
add("history_protected", bundle(**{"issues.jsonl": ONE, **copies("20260921_141318_000000000", "20260801_000000_000000000", protected=True)}),
    "a-1", "hi", "--json", before=["@bundle"])
# A protected copy with the new copy's name: the new one takes the next.
add("history_collision", bundle(**{"issues.jsonl": ONE, **copies("20260921_141320_000000000", protected=True)}), "a-1", "hi", "--json",
    before=["@bundle"])
add("history_suffixed", bundle(**{"issues.jsonl": ONE, **copies("20260921_141318_000000000.2")}), "a-1", "hi", "--json",
    before=["@bundle"])
add("history_absolute", bundle(**{"issues.jsonl": ONE, **copies("20260921_141318_000000000", kind="absolute")}), "a-1", "hi", "--json",
    before=["@bundle"])
add("history_same_legacy", bundle(**{"issues.jsonl": ONE, **copies("20260920_000000_000000000", text=ONE)}), "a-1", "hi", "--json",
    before=["@bundle"])


# ---- What br reads besides the file and the arguments (DISC-020, DISC-021): its configuration, .beads/metadata.json, the
# variables, and whether standard output is a terminal. Each rule of shell/src/setup.rt has a case where br answers
# otherwise, which the port refuses, and one where br answers as without it, which the port answers.
def configured(config, home=None, **files):
    return bundle(home=home, **{"issues.jsonl": ONE, "config.yaml": "issue_prefix: zz\n" + config, **files})


OTHER = jsonl(issue("a-1", title="other file"), issue("a-9"))
IGNORED = ("sync-branch: main\nissue-prefix: qq\nno-daemon: true\nauto-start-daemon: false\ndefault_type: bug\n"
           "allow_legacy_ids: true\nproject: x\n")
LIST = ["list", "--json"]
case("setup_list_no_auto_import", configured("no-auto-import: true\n"), ["@bundle", *LIST])
case("setup_list_sync_auto_import", configured("sync:\n  auto_import: false\n"), ["@bundle", *LIST])
case("setup_list_env_no_auto_import", ONE, ["@BD_NO_AUTO_IMPORT=true", *LIST])
case("setup_show_no_db", configured("no-db: true\n"), ["@bundle", "show", "a-1", "--json"])
case("setup_list_no_db", configured("no-db: true\n"), ["@bundle", *LIST])
case("setup_list_ignored", configured(IGNORED), ["@bundle", *LIST])
case("setup_list_not_yaml", configured("a: b: c\n"), ["@bundle", *LIST])
# A line with a tab alone: `br` finds no list behind it.
case("setup_list_tab_line_and_list", configured("a:\n\t\n- x\n"), ["@bundle", *LIST])
case("setup_list_tab_line", configured("a: x\n\t\nb: y\n"), ["@bundle", *LIST])
case("setup_list_tab_line_no_db", configured("a:\n  \t\n  - x\n"), ["@bundle", *LIST, "--no-db"])
# The prefix of new ids: br keeps the letters, digits and signs that it may have, 64 of them, takes the signs at its end off,
# and fails for every command if nothing is left. Then what isn't such a key, and what says nothing.
for name, text in (("empty", 'issue_prefix: ""\n'), ("blank", 'issue_prefix: "  "\n'), ("signs", "issue_prefix: '!!!'\n"), ("ends", "issue_prefix: '-_.'\n"),
                   ("dash", "issue-prefix: ''\n"), ("short", "prefix: ''\n"), ("capital", "Issue_Prefix: ''\n"), ("list", "issue_prefix: []\n"),
                   ("list_of_one", "issue_prefix: [zz]\n"), ("block", "issue_prefix: |\n  zz\n"), ("null", "issue_prefix: ~\n"),
                   ("nothing", "issue_prefix:\n"), ("number", "issue_prefix: 7\n"), ("accent", "issue_prefix: \u00e9\n"), ("accent_more", "issue_prefix: \u00e9z\n"),
                   ("long", f"issue_prefix: {'a' * 70}\n"), ("long_ends", f"issue_prefix: '{'-' * 64}a'\n"), ("long_enough", f"issue_prefix: '{'-' * 63}!a'\n"), ("dotted", "issue.prefix: ''\n"),
                   ("inside", "issue:\n  prefix: ''\n"), ("items", "issue_prefix:\n  - '--'\n"), ("items_good", "issue_prefix:\n- zz\n"),
                   ("map", "issue_prefix:\n  a: b\n"), ("block_signs", "issue_prefix: |1\n --\n"), ("upper", "issue_prefix: Q\n"),
                   ("long_signs", f"issue_prefix: '{'_.:#' * 16}a'\n"), ("quoted_key", "\"issue_prefix\": ''\n"), ("crlf", "issue_prefix: ''\r\n")):
    text = bundle(**{"issues.jsonl": ONE, "config.yaml": text})
    case(f"setup_list_prefix_{name}", text, ["@bundle", *LIST])
    add(f"setup_prefix_{name}", text, "a-1", "hi", "--json", before=["@bundle"])
    add(f"setup_prefix_{name}_no_db", text, "a-1", "hi", "--json", "--no-db", before=["@bundle"])
for name, path in (("home", ".config/beads/config.yaml"), ("home_bd", ".config/bd/config.yaml"), ("home_legacy", ".beads/config.yaml")):
    text = configured("", home={path: "issue-prefix: ''\n"})
    case(f"setup_list_prefix_{name}", text, ["@bundle", *LIST])
    add(f"setup_prefix_{name}", text, "a-1", "hi", "--json", before=["@bundle"])
# Without a prefix in the file: where two keys name one, br takes either, by chance, and so it fails in some runs with BD_PREFIX.
NO_PREFIX = bundle(**{"issues.jsonl": ONE, "config.yaml": ""})
for name, word in (("bd", "@BD_ISSUE_PREFIX="), ("bd_signs", "@BD_ISSUE_PREFIX=--"), ("bd_short", "@BD_PREFIX= "), ("bd_good", "@BD_ISSUE_PREFIX=q"),
                   ("br", "@BR_ISSUE_PREFIX="), ("beads", "@BEADS_ISSUE_PREFIX=")):
    case(f"setup_list_prefix_env_{name}", NO_PREFIX, ["@bundle", word, *LIST])
    add(f"setup_prefix_env_{name}", NO_PREFIX, "a-1", "hi", "--json", before=["@bundle", word])
# A whole number that needs more than 64 bits and no more than 128: br's YAML has no place for it, and it fails on the file. One
# above that is a fraction.
for name, text in (("64", "x: 18446744073709551615\n"), ("65", "x: 18446744073709551616\n"), ("65_plus", "x: +18446744073709551616\n"),
                   ("65_quoted", "x: '18446744073709551616'\n"), ("65_zeros", "x: 0018446744073709551616\n"), ("65_dot", "x: 18446744073709551616.0\n"),
                   ("65_item", "x:\n  - 18446744073709551616\n"), ("65_flow", "x: [1, 18446744073709551616]\n"), ("65_key", "18446744073709551616: x\n"),
                   ("65_inner_key", "x:\n  18446744073709551616: y\n"), ("65_hex", "x: 0x10000000000000000\n"),
                   ("65_octal", "x: 0o2000000000000000000000\n"), ("65_binary", f"x: 0b1{'0' * 64}\n"),
                   ("128", "x: 340282366920938463463374607431768211455\n"), ("129", "x: 340282366920938463463374607431768211456\n"),
                   ("64_hex", "x: 0xffffffffffffffff\n"), ("128_hex", f"x: 0x{'f' * 32}\n"), ("129_hex", f"x: 0x1{'0' * 32}\n")):
    case(f"setup_list_number_{name}", configured(text), ["@bundle", *LIST])
    add(f"setup_number_{name}", configured(text), "a-1", "hi", "--json", before=["@bundle"])
case("setup_list_metadata_other", configured("", **{"beads.jsonl": OTHER,
     "metadata.json": '{"database":"beads.db","jsonl_export":"beads.jsonl"}'}), ["@bundle", *LIST])
case("setup_list_metadata_plain", configured("", **{"metadata.json": '{"database":"beads.db","jsonl_export":"issues.jsonl"}'}),
     ["@bundle", *LIST])
case("setup_list_metadata_broken", configured("", **{"metadata.json": "{"}), ["@bundle", *LIST])
case("setup_list_env_jsonl", configured("", **{"other.jsonl": OTHER}), ["@bundle", "@BEADS_JSONL=.beads/other.jsonl", *LIST])
case("setup_ready_env_dir", configured("", **{"inner__issues.jsonl": OTHER, "inner__config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "@BEADS_DIR=.beads/inner", "ready", "--json"])
case("setup_list_home", configured("", home={".config/beads/config.yaml": "no-auto-import: true\n"}), ["@bundle", *LIST])
case("setup_list_home_bd", configured("", home={".config/bd/config.yaml": "no-auto-import: true\n"}), ["@bundle", *LIST])
case("setup_list_home_bd_shadowed", configured("", home={".config/beads/config.yaml": "issue_prefix: qq\n",
     ".config/bd/config.yaml": "no-auto-import: true\n"}), ["@bundle", *LIST])
case("setup_list_home_legacy", configured("", home={".beads/config.yaml": "no-auto-import: true\n"}), ["@bundle", *LIST])
case("setup_ready_inherited", ONE, ["@BR_INHERITED_CONTEXT=x", "ready", "--json"])
# metadata.json as br's struct reads it: the types of its four fields, each once, and the names it gives.
for name, metadata, more in (
        ("empty", "{}", {}),
        ("pretty", '{\n  "database": "beads.db",\n  "jsonl_export": "issues.jsonl"\n}\n', {}),
        ("unknown", '{"x": [1, {"y": 2}], "backend": "sqlite", "deletions_retention_days": 3}', {}),
        ("database_number", '{"database": 5}', {}),
        ("export_null", '{"jsonl_export": null}', {}),
        ("twice", '{"database": "beads.db", "database": "beads.db"}', {}),
        ("backend_number", '{"backend": 1}', {}),
        ("days_text", '{"deletions_retention_days": "x"}', {}),
        ("days_negative", '{"deletions_retention_days": -1}', {}),
        ("escaped_key", '{"jsonl\\u005fexport": "beads.jsonl"}', {"beads.jsonl": OTHER}),
        ("export_spaced", '{"jsonl_export": " issues.jsonl"}', {}),
        ("export_blank", '{"jsonl_export": "  "}', {}),
        ("database_other", '{"database": "beads_v2.db", "jsonl_export": "issues.jsonl"}', {})):
    case("setup_list_metadata_" + name, configured("", **{"metadata.json": metadata, **more}), ["@bundle", *LIST])
# Without issues.jsonl br reads beads.jsonl. With another database it reads the file beside that one.
case("setup_list_beads_jsonl_only", bundle(**{"beads.jsonl": OTHER}), ["@bundle", *LIST])
case("setup_list_db_elsewhere", configured("db: sub/beads.db\n", **{"sub__issues.jsonl": OTHER}), ["@bundle", *LIST])
case("setup_list_db_same", configured("db: beads.db\n"), ["@bundle", *LIST])
case("setup_list_env_bd_db", configured("", **{"sub__issues.jsonl": OTHER}), ["@bundle", "@BD_DB=.beads/sub/beads.db", *LIST])
case("setup_list_env_beads_db_empty", ONE, ["@BEADS_DB=", *LIST])
# Another folder: the one .beads/redirect names, or in a linked git worktree without a database the main checkout's. Where
# br finds no main checkout, as for a submodule, it stays, and the port refuses anyway.
MAIN = {".git": "gitdir: main/.git/worktrees/w\n", "main/.git/worktrees/w/commondir": "../..\n",
        "main/.beads/issues.jsonl": OTHER, "main/.beads/config.yaml": "issue_prefix: zz\n"}
case("setup_list_worktree", configured("", root=MAIN), ["@bundle", *LIST])
add("setup_worktree", configured("", root=MAIN), "a-1", "hi", "--json", before=["@bundle"])
case("setup_list_submodule", configured("", root={".git": "gitdir: modules/x\n", "modules/x/HEAD": "ref: refs/heads/main\n"}),
     ["@bundle", *LIST])
case("setup_list_redirect", configured("", **{"redirect": "other\n", "other__issues.jsonl": OTHER,
     "other__config.yaml": "issue_prefix: zz\n"}), ["@bundle", *LIST])
case("setup_list_redirect_followed", configured("", **{"redirect": "../other/.beads\n"}, root={
     "other/.beads/issues.jsonl": OTHER, "other/.beads/config.yaml": "issue_prefix: zz\n"}), ["@bundle", *LIST])
# br reads every variable with env::vars, which panics on one that isn't UTF-8, BD_ or not. With BR_STARTUP_CACHE it may
# take its configuration from a cache.
case("setup_ready_env_not_utf8", ONE, ["@USER=hex:ff", "ready", "--json"])
case("setup_list_env_bd_not_utf8", ONE, ["@BD_NOTE=hex:c328", *LIST])
add("setup_env_not_utf8", ONE, "a-1", "hi", "--json", before=["@BR_X=hex:80"])
case("setup_list_startup_cache", ONE, ["@BR_STARTUP_CACHE=1", *LIST])
# .beads/policy.yaml, which each command loads as it opens its database: one that br can't read, or that breaks a rule, stops
# it, and `workflow.status_groups.ready` says which statuses are ready.
REWORK = jsonl(issue("a-1"), issue("a-2", status="rework"), issue("a-3", dependencies=[dep("a-3", "a-2")]))
CLOSING = "close_policy:\n  require_close_reason:\n    enabled: true\n    min_length: 10\nallow_bypass: false\n"
for name, policy in (
        ("group", "workflow:\n  status_groups:\n    ready: [open, rework]\n"),
        ("group_open", "workflow:\n  status_groups:\n    ready: [open]\n"),
        ("group_unknown", "workflow:\n  strict: true\n  statuses: [open, closed]\n  status_groups:\n    ready: [open, rework]\n"),
        ("closing", CLOSING), ("empty", ""), ("comment", "# none yet\n"), ("unknown", "x: 1\n"), ("broken", "a: b: c\n"),
        ("type", "close_policy: 5\n"), ("not_utf8", "hex:78ff"), ("workflow_type", "workflow: [open]\n")):
    case(f"setup_ready_policy_{name}", bundle(**{"issues.jsonl": REWORK, "policy.yaml": policy}), ["@bundle", "ready", "--json"])
    case(f"setup_list_policy_{name}", bundle(**{"issues.jsonl": REWORK, "policy.yaml": policy}), ["@bundle", *LIST])
case("setup_blocked_policy_group", bundle(**{"issues.jsonl": REWORK, "policy.yaml": "workflow:\n  status_groups:\n    ready: [open, rework]\n"}),
     ["@bundle", "blocked", "--json"])
case("setup_list_policy_folder", configured("", **{"policy.yaml__x": ""}), ["@bundle", *LIST])
case("setup_list_status_policy", bundle(**{"issues.jsonl": ONE, "policy.yaml": "workflow:\n  statuses: [open, rework]\n"}),
     ["@bundle", *LIST, "--status", "rework"])
for name, policy in (("closing", CLOSING), ("broken", "a: b: c\n")):
    case(f"setup_show_policy_{name}", configured("", **{"policy.yaml": policy}), ["@bundle", "show", "a-1", "--json"])
    add(f"setup_policy_{name}", configured("", **{"policy.yaml": policy}), "a-1", "hi", "--json", before=["@bundle"])
# .beads/routes.jsonl, for the commands that take an id: each line is a route, blank or a comment.
for name, routes in (("broken", "{}\n"), ("word", "x\n"), ("comment", "# prefix\n\n  # more\n"), ("comment_broken", "# one\n{}\n"),
                     ("comment_crlf", "\r\n# one\r\n"), ("empty", ""), ("not_utf8", "hex:23ff0a"),
                     ("here", '{"prefix":"a-","path":"."}\n'), ("other", '{"prefix":"b-","path":"elsewhere"}\n')):
    case(f"setup_show_routes_{name}", configured("", **{"routes.jsonl": routes}), ["@bundle", "show", "a-1", "--json"])
case("setup_show_routes_folder", configured("", **{"routes.jsonl__x": ""}), ["@bundle", "show", "a-1", "--json"])
for name, routes in (("broken", "{}\n"), ("comment", "# prefix\n")):
    case(f"setup_comments_routes_{name}", configured("", **{"routes.jsonl": routes}), ["@bundle", "comments", "a-1", "--json"])
    case(f"setup_list_routes_{name}", configured("", **{"routes.jsonl": routes}), ["@bundle", *LIST])
    add(f"setup_routes_{name}", configured("", **{"routes.jsonl": routes}), "a-1", "hi", "--json", before=["@bundle"])
# A town: mayor/town.json here or in a folder above, whose .beads/routes.jsonl counts too.
BELOW = {"t/.beads/issues.jsonl": ONE, "t/.beads/config.yaml": "issue_prefix: zz\n"}
case("setup_show_town", configured("", root={"mayor/town.json": "{}"}), ["@bundle", "show", "a-1", "--json"])
case("setup_show_town_folder", configured("", root={"mayor/town.json/x": ""}), ["@bundle", "show", "a-1", "--json"])
case("setup_show_town_above", bundle(root={"mayor/town.json": "{}", **BELOW}), ["@bundle", "@in=t", "show", "a-1", "--json"])
case("setup_show_town_above_broken", bundle(root={"mayor/town.json": "{}", **BELOW}, **{"routes.jsonl": "{\n"}),
     ["@bundle", "@in=t", "show", "a-1", "--json"])
case("setup_list_town_above_broken", bundle(root={"mayor/town.json": "{}", **BELOW}, **{"routes.jsonl": "{\n"}),
     ["@bundle", "@in=t", *LIST])
add("setup_town_above_broken", bundle(root={"mayor/town.json": "{}", **BELOW}, **{"routes.jsonl": "{\n"}), "a-1", "hi", "--json",
    before=["@bundle", "@in=t"])
# In a folder below the one with .beads, which br looks for upwards. What isn't a folder doesn't count, and _beads does.
for name, args in (("ready", ["ready", "--json"]), ("show", ["show", "a-1", "--json"]), ("list", LIST)):
    case(f"setup_{name}_below", configured(""), ["@bundle", "@in=sub/deep", *args])
add("setup_below", configured(""), "a-1", "hi", "--json", before=["@bundle", "@in=sub/deep"])
add("setup_below_file", configured("", root={"sub/note.txt": "from below\n"}), "a-1", "-f", "note.txt", "--json", before=["@bundle", "@in=sub"])
add("setup_below_file_above", configured("", root={"note.txt": "from above\n"}), "a-1", "-f", "note.txt", "--json", before=["@bundle", "@in=sub"])
case("setup_list_below_other", configured("", root=BELOW | {"t/.beads/issues.jsonl": OTHER}), ["@bundle", "@in=t/sub", *LIST])
case("setup_list_below_beads_file", configured("", root={"sub/.beads": "x"}), ["@bundle", "@in=sub", *LIST])
case("setup_list_below_underscore", configured("", root={"sub/_beads/issues.jsonl": OTHER, "sub/_beads/config.yaml": "issue_prefix: zz\n"}),
     ["@bundle", "@in=sub", *LIST])
case("setup_list_below_git_file", configured("", root={"sub/.git": "gitdir: ../modules/x\n"}), ["@bundle", "@in=sub", *LIST])
case("setup_list_below_worktree", configured("", root=MAIN), ["@bundle", "@in=sub", *LIST])
case("setup_list_below_policy", configured("", **{"policy.yaml": "a: b: c\n"}), ["@bundle", "@in=sub", *LIST])
# A tracker without its file
case("setup_list_no_file", bundle(), ["@bundle", *LIST])
case("setup_ready_no_file", bundle(), ["@bundle", "ready", "--json"])
case("setup_show_no_file", bundle(), ["@bundle", "show", "a-1", "--json"])
add("setup_no_file", bundle(), "a-1", "hi", "--json", before=["@bundle"])
# Symbolic links. br follows one at .beads if it leads to a folder of that name, refuses one at issues.jsonl that leads out of
# the folder and one at its lock, and keeps the change in its database alone where .br_history is one.
ELSEWHERE = {"real/issues.jsonl": ONE, "real/config.yaml": "issue_prefix: zz\n"}
FOLDER_LINK = json.dumps(ELSEWHERE | {".beads": "link:real"})
TRACKER_LINK = json.dumps({"t/.beads/issues.jsonl": ONE, "t/.beads/config.yaml": "issue_prefix: zz\n", ".beads": "link:t/.beads"})
FILE_LINK = bundle(root=ELSEWHERE, **{"issues.jsonl": "link:../real/issues.jsonl"})
for name, text in (("folder", FOLDER_LINK), ("tracker", TRACKER_LINK), ("file", FILE_LINK),
                   ("file_inside", bundle(**{"data.jsonl": ONE, "issues.jsonl": "link:data.jsonl"})),
                   ("file_dead", bundle(**{"issues.jsonl": "link:none.jsonl"})),
                   ("folder_dead", json.dumps({".beads": "link:none"})),
                   ("lock", configured("", **{"other": "", ".write.lock": "link:other"})),
                   ("history", configured("", **{"other__x": "", ".br_history": "link:other"})),
                   ("touched", configured("", **{"other": "old", "last-touched": "link:other"})),
                   ("config", bundle(**{"issues.jsonl": ONE, "other.yaml": "actor: zed\n", "config.yaml": "link:other.yaml"})),
                   ("copy", bundle(**{"issues.jsonl": ONE, "old.jsonl": "old\n",
                                      ".br_history__issues.20260920_000000_000000000.jsonl": "link:../old.jsonl"})),
                   ("policy_dead", configured("", **{"policy.yaml": "link:none"}))):
    case(f"setup_list_link_{name}", text, ["@bundle", *LIST])
    case(f"setup_ready_link_{name}", text, ["@bundle", "ready", "--json"])
    case(f"setup_show_link_{name}", text, ["@bundle", "show", "a-1", "--json"])
    add(f"setup_link_{name}", text, "a-1", "hi", "--json", before=["@bundle"])
# Each of the locks as a link, as a dead one, as a folder, and as a file that can't be opened for writing or at all. The oracle
# knows the hash in a lock's name. br takes them for a write, and to make its database. It takes `openers` wherever it opens
# its database, and `transition` where it writes its WAL back.
LOCKS = {"write": ".write.lock", "db": ".br-db-write-<path-hash>.lock", "file": ".br-jsonl-write-<path-hash>.lock", "sync": ".sync.lock",
         "openers": ".br-db-openers-<path-hash>.lock", "transition": ".br-db-openers-<path-hash>.transition.lock"}
SHUT = (("link", "link:other"), ("dead", "link:none"), ("folder", "mode:755"), ("read", "mode:444:"), ("none", "mode:0:"))
for lock, path in LOCKS.items():
    for kind, data in SHUT:
        text = configured("", **{"other": "", path + "/" * (kind == "folder"): data})
        for name, option in (("", []), ("_no_db", ["--no-db"])):
            case(f"setup_list_lock_{lock}_{kind}{name}", text, ["@bundle", *LIST, *option])
            add(f"setup_lock_{lock}_{kind}{name}", text, "a-1", "hi", "--json", *option, before=["@bundle"])
# A dead link at .beads isn't a folder: br looks on above it.
BELOW_DEAD = configured("", root={"sub/.beads": "link:none"})
for name, args in (("ready", ["ready", "--json"]), ("show", ["show", "a-1", "--json"]), ("list", LIST)):
    case(f"setup_{name}_below_link_dead", BELOW_DEAD, ["@bundle", "@in=sub", *args])
add("setup_below_link_dead", BELOW_DEAD, "a-1", "hi", "--json", before=["@bundle", "@in=sub"])
add("setup_link_note", configured("", root={"note.txt": "from a file\n", "n": "link:note.txt"}), "a-1", "-f", "n", "--json", before=["@bundle"])
# What can't be read or written
for name, text in (("file_none", bundle(**{"issues.jsonl": "mode:0:" + ONE})),
                   ("file_read", bundle(**{"issues.jsonl": "mode:444:" + ONE})),
                   ("file_all", bundle(**{"issues.jsonl": "mode:666:" + ONE})),
                   ("config_none", bundle(**{"issues.jsonl": ONE, "config.yaml": "mode:0:issue_prefix: zz\n"})),
                   ("metadata_none", configured("", **{"metadata.json": "mode:0:{}"})),
                   ("policy_none", configured("", **{"policy.yaml": "mode:0:"})),
                   ("routes_none", configured("", **{"routes.jsonl": "mode:0:"})),
                   ("folder_none", configured("", root={".beads/": "mode:0"}))):
    case(f"setup_list_mode_{name}", text, ["@bundle", *LIST])
    case(f"setup_show_mode_{name}", text, ["@bundle", "show", "a-1", "--json"])
    add(f"setup_mode_{name}", text, "a-1", "hi", "--json", before=["@bundle"])
add("setup_mode_folder_read", configured("", root={".beads/": "mode:555"}), "a-1", "hi", "--json", before=["@bundle"])
add("setup_mode_history_read", configured("", **{".br_history__": "mode:555"}), "a-1", "hi", "--json", before=["@bundle"])
add("setup_mode_note_none", configured("", root={"note.txt": "mode:0:text\n"}), "a-1", "-f", "note.txt", "--json", before=["@bundle"])
add("setup_history_file", configured("", **{".br_history": "x"}), "a-1", "hi", "--json", before=["@bundle"])
# What the program reads from standard input, for `-f -`
for name, text in (("text", "from stdin\n\n"), ("blank", " \n"), ("nul", "hex:610062"), ("not_utf8", "hex:61ff")):
    add("stdin_" + name, ONE, "a-1", "-f", "-", "--json", before=["@stdin=" + text])
for name, config, more in (
        ("no_db", "no-db: true\n", []),
        ("auto_flush_off", "sync:\n  auto_flush: false\n", []),
        ("env_no_auto_flush", "", ["@BD_NO_AUTO_FLUSH=true"]),
        ("history_off", "sync:\n  history_enabled: false\n", []),
        ("env_no_history", "", ["@BD_NO_HISTORY=true"]),
        ("lock_timeout", "lock-timeout: 5000\n", []),
        ("db", "db: .beads/other.db\n", []),
        ("env_beads_db", "", ["@BEADS_DB=.beads/other.db"]),
        ("env_bd_database", "", ["@BD_DATABASE=.beads/other.db"]),
        ("env_cache_dir", "", ["@BEADS_CACHE_DIR=.beads/cache"]),
        ("actor_capital", "Actor: carol\n", []),
        ("actor_null", "actor: ~\n", []),
        ("actor_number", "actor: 0x10\n", []),
        ("actor_list", "actor:\n- carol\n- dan\n", []),
        # With a space after the colon and nothing more on the line, or only a comment: what follows decides.
        ("actor_list_spaced", "actor: \n- carol\n- dan\n", []),
        ("actor_comment_only", "actor: # me\n", []),
        ("actor_spaced_empty", "actor: \n", []),
        ("env_actor_mixed", "", ["@BD_Actor=eve"]),
        ("ignored", IGNORED, [])):
    add("setup_" + name, configured(config), "a-1", "hi", "--json", before=["@bundle", *more])
add("setup_metadata_database", configured("", **{"metadata.json": '{"database":"beads_v2.db","jsonl_export":"issues.jsonl"}'}),
    "a-1", "hi", "--json", before=["@bundle"])
add("setup_home_actor", configured("", home={".config/beads/config.yaml": "actor: hx\n"}), "a-1", "hi", "--json",
    before=["@bundle"])
# A copy 2 seconds old holds a new one back, but not with the interval at 0.
add("setup_history_interval", configured("", **copies("20260921_141318_000000000")), "a-1", "hi", "--json",
    before=["@bundle", "@BR_HISTORY_MIN_INTERVAL_SECS=0"])
# How br prints without --json: as the variables say, and in colors to a terminal (DISC-021).
add("format_json", ONE, "a-1", "hi", before=["@BR_OUTPUT_FORMAT=json"])
add("format_text", ONE, "a-1", "hi", before=["@BR_OUTPUT_FORMAT= Text "])
add("format_toon_after_other", ONE, "a-1", "hi", before=["@BR_OUTPUT_FORMAT=yaml", "@TOON_DEFAULT_FORMAT=toon"])
add("format_csv_over_json", ONE, "a-1", "hi", before=["@BR_OUTPUT_FORMAT=csv", "@TOON_DEFAULT_FORMAT=json"])
add("format_quiet", ONE, "a-1", "hi", "-q", before=["@BR_OUTPUT_FORMAT=json"])
add("tty", ONE, "a-1", "hi", before=["@tty"])
add("tty_json", ONE, "a-1", "hi", "--json", before=["@tty"])
add("tty_no_color", ONE, "a-1", "hi", before=["@tty", "@NO_COLOR=1"])
add("tty_no_color_empty", ONE, "a-1", "hi", before=["@tty", "@NO_COLOR="])
add("tty_term_dumb", ONE, "a-1", "hi", before=["@tty", "@TERM=DUMB"])
# br's database, as br made it (legacy/databases/make.py). Where it may hold what the file doesn't, br answers from it,
# and the port refuses (DISC-022): a row of dirty_issues, another hash, needs_flush, a path, a row more. Where it holds
# the file, both answer alike. With --no-db br doesn't open it. `ready` and `blocked` aren't here: the oracle runs them with --no-db.
DATABASES, BYTES = {}, {}  # each file of each kind by its name in the oracle, and the bytes behind that name
for kind, files in json.loads((pathlib.Path(__file__).parent / "legacy" / "databases" / "databases.json").read_text()).items():
    for name, data in files.items():
        data = gzip.decompress(base64.b64decode(data.removeprefix("gz:")))
        DATABASES.setdefault(kind, {})[name] = f"stored:{kind}/{name}@{hashlib.sha256(data).hexdigest()[:8]}"
        BYTES[DATABASES[kind][name]] = data


def stored(kind, text, name="beads.db", **more):
    """A folder with the database of `kind`, its files named after `name`, and `text` as issues.jsonl, or, with None, the
    file and the metadata.json that br left with it."""
    files = {path.replace("beads.db", name, 1): data for path, data in DATABASES[kind].items()}
    said = {} if text is None else {"issues.jsonl": text}
    return bundle(**(said | files | said | more))  # first, as it was when most cases were captured, and over the kind's own


FILE = jsonl(issue("a-1", title="FILE"))
case("db_list_clean", stored("clean", ONE), ["@bundle", *LIST])
case("db_list_dirty", stored("dirty", ONE), ["@bundle", *LIST])
case("db_list_newer", stored("newer", FILE), ["@bundle", *LIST])
case("db_list_kept", stored("kept", FILE), ["@bundle", *LIST])
case("db_list_other_file", stored("clean", OTHER), ["@bundle", *LIST])
case("db_list_named", stored("dirty", ONE, name="other.db", **{"metadata.json": '{"database":"other.db"}'}),
     ["@bundle", *LIST])
case("db_list_named_clean", stored("clean", ONE, name="other.db", **{"metadata.json": '{"database":"other.db"}'}), ["@bundle", *LIST])
case("db_list_named_elsewhere", stored("dirty", ONE, **{"metadata.json": '{"database":"other.db"}'}), ["@bundle", *LIST])
case("db_list_no_db", stored("dirty", ONE), ["@bundle", *LIST, "--no-db"])
case("db_show_dirty", stored("dirty", ONE), ["@bundle", "show", "a-1", "--json"])
case("db_list_not_sqlite", bundle(**{"issues.jsonl": ONE, "beads.db": "not a database\n"}), ["@bundle", *LIST])
case("db_list_empty", bundle(**{"issues.jsonl": ONE, "beads.db": ""}), ["@bundle", *LIST])
add("db_clean", stored("clean", ONE), "a-1", "hi", "--json", before=["@bundle"])
add("db_dirty", stored("dirty", ONE), "a-1", "hi", "--json", before=["@bundle"])
add("db_kept", stored("kept", FILE), "a-1", "hi", "--json", before=["@bundle"])
add("db_newer", stored("newer", FILE), "a-1", "hi", "--json", before=["@bundle"])
for name, text in (("clean", stored("clean", ONE)), ("dirty", stored("dirty", ONE)), ("kept", stored("kept", FILE)), ("newer", stored("newer", FILE)),
                   ("other_file", stored("clean", OTHER)), ("not_sqlite", bundle(**{"issues.jsonl": ONE, "beads.db": "not a database\n"})),
                   ("empty", bundle(**{"issues.jsonl": ONE, "beads.db": ""}))):
    add(f"db_{name}_no_db", text, "a-1", "hi", "--json", "--no-db", before=["@bundle"])
DATABASE_LINK = stored("clean", ONE, name="real.db", **{"beads.db": "link:real.db"})
case("db_list_link", DATABASE_LINK, ["@bundle", *LIST])
case("db_ready_link", DATABASE_LINK, ["@bundle", "ready", "--json"])
case("db_list_link_wal", stored("clean", ONE, **{"real-wal": DATABASES["clean"]["beads.db-wal"], "beads.db-wal": "link:real-wal"}),
     ["@bundle", *LIST])
add("db_link", DATABASE_LINK, "a-1", "hi", "--json", before=["@bundle"])
PAST = "2026-10-01T00:00:00Z"  # after each date of a database


def newer(file):
    """The file with another title and a later date in its first line, so that a read has `br` write to its database first. None
    if that line is no issue."""
    first, _, rest = (BYTES[file].decode() if file in BYTES else file).partition("\n")
    try:
        return jsonl(json.loads(first) | {"title": "NEW", "updated_at": PAST}) + rest
    except (TypeError, ValueError):
        return None


# Locks that can't be opened, beside a database that holds the file, and beside one that `br` has to write to
for lock, path in LOCKS.items():
    for kind, data in (("link", "link:other"), ("read", "mode:444:")):
        case(f"db_list_lock_{lock}_{kind}", stored("clean", ONE, **{"other": "", path: data}), ["@bundle", *LIST])
        case(f"db_list_lock_{lock}_{kind}_later", stored("clean", newer(ONE), **{"other": "", path: data}), ["@bundle", *LIST])
        add(f"db_lock_{lock}_{kind}_later_write", stored("clean", newer(ONE), **{"other": "", path: data}), "a-1", "hi", "--json", before=["@bundle"])
    case(f"setup_list_lock_{lock}_no_file", bundle(**{"other": "", path: "link:other"}), ["@bundle", *LIST])
# The folder that br moves an old database to, the journal of SQLite, which br never makes, and what a database that is
# gone may have left: each of them as something that br can't use. The links lead to names of the database, which the
# oracle leaves out, since br writes through some of them.
LEFT = tuple((kind, data.replace("link:", "link:beads.db-")) for kind, data in SHUT) + (("file", "x"), ("empty", ""), ("fifo", "fifo:"))


def side(path):
    """A file of the database in the names of the cases."""
    return path.removeprefix("beads.db").strip("-.").replace("-", "_") or "main"


# Writes that no golden can hold, by what `br` does there, also to import a file. The port refuses each at once.
NO_GOLDEN = {"db_settled_cert_read": "waits without end", "db_fsqlite_migration_state_fifo": "waits without end",
             "db_wal_cert_fifo": "ends with 0 in some runs and with 7 in others",
             "db_settled_cert_fifo": "ends with 0 in most runs and with 7 in others, also where a read imports"}


def thrice(place, name, files, *words, file=ONE):
    """A read, a write and a write with --no-db beside the same files. One that is `...` isn't there. Beside a database also a
    read that imports a newer file into it first."""
    files = {path: data for path, data in ({"issues.jsonl": file} | files).items() if data is not ...}
    text = bundle(**files)
    case(f"{place}_list_{name}", text, ["@bundle", *words, *LIST])
    if f"{place}_{name}" not in NO_GOLDEN:
        add(f"{place}_{name}", text, "a-1", "hi", "--json", before=["@bundle", *words])
        later = newer(files.get("issues.jsonl", ""))
        if place == "db" and later:
            case(f"db_list_{name}_later", bundle(**files | {"issues.jsonl": later}), ["@bundle", *words, *LIST])
            add(f"db_{name}_later_write", bundle(**files | {"issues.jsonl": later}), "a-1", "hi", "--json", before=["@bundle", *words])
    add(f"{place}_{name}_no_db", text, "a-1", "hi", "--json", "--no-db", before=["@bundle", *words])


for name, path in (("openers", LOCKS["openers"]), ("transition", LOCKS["transition"]), ("recovery", ".br_recovery"),
                   ("journal", "beads.db-journal"), *((side(path), path) for path in DATABASES["dirty"] if path != "beads.db")):
    more = {"recovery": (("folder_read", "mode:555"), ("folder_none", "mode:0")), "journal": (("link_file", "link:beads.db-full"),),
            "wal": (("long", "x" * 33), ("header", "x" * 32))}
    for kind, data in (*LEFT, ("hard", "hard:beads.db-other"), *more.get(name, ())):
        files = {"beads.db-other": "", "beads.db-full": "x", path + "/" * kind.startswith("folder"): data}
        if name not in ("openers", "transition"):  # above
            thrice("setup", f"{name}_{kind}", files)
        if (name, kind) != ("fsqlite_migration_state", "fifo"):  # br reads it there, and waits without end
            case(f"setup_list_{name}_{kind}_no_file", bundle(**files), ["@bundle", *LIST])  # br makes an empty database in another way
        if path in DATABASES["clean"]:
            continue  # below
        if name in ("openers", "transition") and kind in ("link", "read"):  # the read is above
            for word, option in (("", []), ("_no_db", ["--no-db"])):
                add(f"db_{name}_{kind}{word}", stored("clean", ONE, **files), "a-1", "hi", "--json", *option, before=["@bundle"])
        else:
            thrice("db", f"{name}_{kind}", DATABASES["clean"] | files)
# One file of the database is gone, a link to where it is now, a link to nowhere, a second name, a folder, broken or empty, a
# named pipe, which a program that reads it waits on, or it alone is left.
for path, data in DATABASES["clean"].items():
    for kind, files in (("gone", {path: ...}), ("moved", {path: "link:beads.db-moved", "beads.db-moved": data}), ("dead", {path: "link:beads.db-none"}),
                        ("hard", {path: "hard:beads.db-moved", "beads.db-moved": data}), ("folder", {path: ..., path + "/": "mode:755"}),
                        ("broken", {path: "x"}), ("empty", {path: ""}), ("fifo", {path: "fifo:"}),
                        ("alone", {other: ... for other in DATABASES["clean"] if other != path})):
        thrice("db", f"{side(path)}_{kind}", DATABASES["clean"] | files)
# What the index of the WAL (-shm), the WAL and its certificate hold. The database `clean` has a change in its WAL, and
# `settled` has none. br takes neither an index that doesn't fit the WAL nor, for a write, a broken certificate, and it reads
# the certificate's head only where the WAL has no change.
SHM, WAL, CERT, HEAD = "beads.db-shm", "beads.db-wal", "beads.db-wal-cert", "beads.db-wal-cert-head"


def patched(data, *changes):
    """A file of a database with other bytes at some places. None there is the end of the file."""
    return data + "".join(f"|{at}={new.hex()}" for at, new in changes)


def flipped(data, *places):
    return patched(data, *((at, bytes([BYTES[data][at] ^ 1])) for at in places))


def summed(data, order):
    """SQLite's sum of the words of a WAL or its index, in the order of bytes that `struct` names."""
    a = b = 0
    for x, y in struct.iter_unpack(order + "II", data):
        a = (a + x + b) & 0xFFFFFFFF
        b = (b + y + a) & 0xFFFFFFFF
    return a, b


def index(data, at, new):
    """The index of a WAL with a field changed in both copies of its header, and their sums right."""
    one = bytearray(BYTES[data][:40])
    one[at:at + len(new)] = new
    return patched(data, (0, (bytes(one) + struct.pack("<II", *summed(one, "<"))) * 2))


def log(data, at, new):
    """A WAL with a field changed in its header, and the header's sum right. The frames' sums go on from it, and are wrong then."""
    head = bytearray(BYTES[data][:24])
    head[at:at + len(new)] = new
    return patched(data, (0, bytes(head) + struct.pack(">II", *summed(head, ">" if head[3] & 1 else "<"))))


def certificate(data, at, new):
    """The certificate of a WAL with a field changed in its last record, and the record's CRC-32C right."""
    end = len(BYTES[data])
    start = end - int.from_bytes(BYTES[data][-4:], "little")
    one = bytearray(BYTES[data][start:])
    one[at:at + len(new)] = new
    crc = 0xFFFFFFFF
    for byte in one[:-8]:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ (0x82F63B78 if crc & 1 else 0)
    one[-8:-4] = (crc ^ 0xFFFFFFFF).to_bytes(4, "little")
    return patched(data, (start, bytes(one)))


# Writes besides `comments add` where the damage that a write finds starts br's automatic recovery (S13.7.9): `create`, `update`
# and `close` go on beside the database that it makes from the file, `label add` and `defer` fail as `comments add` does, and
# `q` doesn't recover. Beside three certificates and three indexes of tables that a write writes in (below).
DAMAGED_WRITES = (("create", ["create", "t"]), ("update", ["update", "a-1", "--title", "y"]), ("close", ["close", "a-1"]),
                  ("label_add", ["label", "add", "a-1", "l"]), ("defer", ["defer", "a-1"]), ("q", ["q", "t"]))

for kind in ("clean", "settled"):
    files = {path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"}
    shm, wal, cert, head = files[SHM], files[WAL], files[CERT], DATABASES["settled"][HEAD]
    size, records = len(BYTES[wal]), len(BYTES[cert])
    done = patched(shm, (96, b"\t\0\0\0"))  # more frames are in the database than the WAL has
    states = {
        "same": {}, "index_blank": {SHM: patched(shm, (0, bytes(136)))}, "index_short": {SHM: patched(shm, (32767, b""))},
        "index_tiny": {SHM: patched(shm, (40, b""))}, "index_copies": {SHM: flipped(shm, 9)}, "index_sum": {SHM: flipped(shm, 41, 89)},
        "index_version": {SHM: index(shm, 0, b"\x19\xe2\x2d\0")}, "index_unmade": {SHM: index(shm, 12, b"\0")},
        "index_page_size": {SHM: index(shm, 14, b"\0\2")}, "index_more": {SHM: index(shm, 16, b"\5\0\0\0")},
        "index_none": {SHM: index(shm, 16, bytes(8))}, "index_pages": {SHM: index(shm, 20, b"\3\0\0\0")},
        "index_last_sum": {SHM: index(shm, 24, b"\1\2\3\4")}, "index_salt": {SHM: index(shm, 32, b"\1\2\3\4")}, "index_done": {SHM: done},
        "index_reader": {SHM: patched(shm, (104, b"\7\0\0\0"))}, "index_gone": {SHM: ...}, "index_second": {SHM: flipped(shm, 57)},
        "index_fewer": {SHM: index(shm, 16, max(BYTES[shm][16] - 1, 0).to_bytes(4, "little"))},
        "wal_right_version": {WAL: log(wal, 4, b"\0\x2d\xe2\x19")}, "wal_right_size": {WAL: log(wal, 8, b"\0\0\x20\0")},
        "wal_right_size_100": {WAL: log(wal, 8, b"\0\0\0\x64")}, "wal_right_big": {WAL: log(wal, 3, b"\x83")}, "wal_right_magic": {WAL: log(wal, 3, b"\x84")},
        "wal_right_salt": {WAL: log(wal, 16, b"\1\2\3\4")},
        "wal_header": {WAL: patched(wal, (32, b""))}, "wal_header_index_gone": {WAL: patched(wal, (32, b"")), SHM: ...},
        "wal_header_index_blank": {WAL: patched(wal, (32, b"")), SHM: patched(shm, (0, bytes(136)))},
        "wal_header_index_done": {WAL: patched(wal, (32, b"")), SHM: done}, "wal_header_cert_x": {WAL: patched(wal, (32, b"")), CERT: "x" * 400},
        "wal_more": {WAL: patched(wal, (size, b"x" * 40))}, "wal_more_index_gone": {WAL: patched(wal, (size, b"x" * 40)), SHM: ...},
        "wal_short": {WAL: patched(wal, (31, b""))}, "wal_short_index_gone": {WAL: patched(wal, (31, b"")), SHM: ...},
        "wal_short_index_done": {WAL: patched(wal, (31, b"")), SHM: done}, "wal_empty_index_gone": {WAL: "", SHM: ...},
        "wal_empty_index_done": {WAL: "", SHM: done}, "wal_empty_index_x": {WAL: "", SHM: "x"}, "wal_gone_index_gone": {WAL: ..., SHM: ...},
        "wal_gone_index_done": {WAL: ..., SHM: done}, "wal_gone_cert_x": {WAL: ..., CERT: "x" * 400}, "wal_salt": {WAL: flipped(wal, 17)},
        "wal_magic": {WAL: flipped(wal, 0)}, "wal_version": {WAL: flipped(wal, 7)},
        "cert_x": {CERT: "x" * 400}, "cert_gone": {CERT: ...}, "cert_empty": {CERT: ""}, "cert_flipped": {CERT: flipped(cert, records - 40)},
        "cert_first_flipped": {CERT: flipped(cert, 40)}, "cert_magic": {CERT: flipped(cert, records - 156)}, "cert_end": {CERT: flipped(cert, records - 1)},
        "cert_right_version": {CERT: certificate(cert, 8, b"\5")}, "cert_right_magic": {CERT: certificate(cert, 0, b"X")},
        "cert_right_size": {CERT: certificate(cert, 10, b"\x9d")}, "head_right_version": {HEAD: certificate(head, 8, b"\5")},
        "cert_torn": {CERT: patched(cert, (records - 9, b""))}, "cert_more": {CERT: patched(cert, (records, b"garbage behind it"))},
        "cert_folder": {CERT: ..., CERT + "/": "mode:755"}, "cert_none": {CERT: "mode:0:" + cert},
        "cert_read": {CERT: "mode:444:" + cert}, "cert_link": {CERT: "link:beads.db-moved", "beads.db-moved": cert},
        "head_x": {HEAD: "x"}, "head_gone": {HEAD: ...}, "head_empty": {HEAD: ""}, "head_flipped": {HEAD: flipped(head, 40)},
        "head_twice": {HEAD: patched(head, (len(BYTES[head]), BYTES[head]))}, "head_none": {HEAD: "mode:0:" + head},
        "head_read": {HEAD: "mode:444:" + head}, "head_folder": {HEAD: ..., HEAD + "/": "mode:755"},
        "head_link": {HEAD: "link:beads.db-moved", "beads.db-moved": head}, "use_long": {"beads.db-fsqlite-ns-use": "x" * 41},
        "gate_long": {"beads.db-fsqlite-ns-gate": "x" * 41},
        "loose": {path: mode + files[path] for path, mode in (("beads.db", "mode:600:"), ("beads.db-fsqlite-ns-gate", "mode:666:"),
                                                              ("beads.db-fsqlite-ns-use", "mode:644:"))}}
    if kind == "clean":
        states |= {"wal_torn": {WAL: patched(wal, (size - 9, b""))}, "wal_page": {WAL: flipped(wal, size - 5)}, "wal_frame_salt": {WAL: flipped(wal, 41)},
                   # the sum that the one frame stores, and nothing else, where the index holds the sum of the frames
                   "wal_frame_sum": {WAL: flipped(wal, 48)}}
        for name in ("same", "index_gone", "cert_gone", "cert_empty", "cert_folder", "cert_none", "cert_read", "cert_link", "head_gone"):
            del states[name]  # above and below
    else:  # named pipes beside `clean` are above, with the other files of a database
        states |= {"cert_fifo": {CERT: "fifo:"}, "head_fifo": {HEAD: "fifo:"}, "wal_fifo": {WAL: "fifo:"}, "index_fifo": {SHM: "fifo:"}}
    for name, change in states.items():
        thrice("db", f"{kind}_{name}", files | change, file=DATABASES[kind].get("issues.jsonl", ONE))
        if kind == "settled" and name in ("cert_x", "head_x", "wal_header_cert_x"):
            text = {path: data for path, data in ({"issues.jsonl": DATABASES[kind].get("issues.jsonl", ONE)} | files | change).items()
                    if data is not ...}
            for verb, words in DAMAGED_WRITES:
                case(f"dmgw_{verb}_{kind}_{name}", bundle(**text), ["@bundle", *words, "--json"])
        if name in ("wal_header_cert_x", "wal_gone_cert_x"):  # what an import finds under two locks, a write without one finds under three
            text = {path: data for path, data in (files | change).items() if data is not ...}
            add(f"db_{kind}_{name}_later_no_import", bundle(**text | {"issues.jsonl": newer(DATABASES[kind].get("issues.jsonl", ONE))}),
                "a-1", "hi", "--json", "--no-auto-import", before=["@bundle"])
# The database's own file. br takes only a header that its engine knows, its own version of the schema, and whole pages where
# the command reads them; a write needs them all. With --no-db it looks only for a merge that is half done, and it does
# nothing with a file that isn't SQLite's.
MAIN, SETTLED = "beads.db", dict(DATABASES["settled"])
main, own = SETTLED[MAIN], SETTLED.pop("issues.jsonl")
size = len(BYTES[main])
heads = {
    "page_size_1": (16, b"\0\1"), "page_size_2048": (16, b"\x08\0"), "page_size_256": (16, b"\1\0"), "page_size_4095": (16, b"\x0f\xff"),
    "write_version_1": (18, b"\1"), "write_version_3": (18, b"\3"), "read_version_1": (19, b"\1"), "read_version_3": (19, b"\3"),
    "versions_0": (18, b"\0\0"), "versions_1": (18, b"\1\1"), "versions_3": (18, b"\3\3"), "reserved": (20, b"\1"),
    "fraction_most": (21, b"\x41"), "fraction_least": (22, b"\x21"), "fraction_leaf": (23, b"\x21"), "counter": (24, bytes([0, 0, 0, 99])),
    "count_0": (28, bytes(4)), "count_1": (28, bytes([0, 0, 0, 1])), "count_90": (28, bytes([0, 0, 0, 90])), "free_page": (32, bytes([0, 0, 0, 7])),
    "free_count": (36, bytes([0, 0, 0, 7])), "free_both": (32, bytes([0, 0, 0, 7, 0, 0, 0, 1])), "cookie": (40, bytes([0, 0, 3, 7])),
    "format_0": (44, bytes(4)), "format_1": (44, bytes([0, 0, 0, 1])), "format_5": (44, bytes([0, 0, 0, 5])), "cache": (48, bytes([0, 0, 0, 1])),
    "largest_root": (52, bytes([0, 0, 0, 5])), "encoding_0": (56, bytes(4)), "encoding_2": (56, bytes([0, 0, 0, 2])), "encoding_4": (56, bytes([0, 0, 0, 4])),
    "schema_0": (60, bytes(4)), "schema_18": (60, bytes([0, 0, 0, 18])), "schema_20": (60, bytes([0, 0, 0, 20])), "vacuum": (64, bytes([0, 0, 0, 1])),
    "application": (68, bytes([0, 0, 0, 7])), "engine_1": (72, bytes([0, 0, 0, 1])), "engine_2": (72, bytes([0, 0, 0, 2])), "identity": (76, b"\1" * 16),
    "magic": (15, b"\1"), "cut_15": (15, b""), "cut_16": (16, b""), "cut_99": (99, b""), "cut_100": (100, b""), "cut_page": (4096, b""),
    "cut_half": (size // 8192 * 4096, b""), "cut_in_page": (size - 9, b""), "more": (size, b"x" * 9), "more_page": (size, bytes(4096))}
for name, change in heads.items():
    thrice("db", f"head_{name}", SETTLED | {MAIN: patched(main, change)}, file=own)
clean = DATABASES["clean"]
for name in ("magic", "schema_0", "schema_20", "read_version_3", "count_1", "cookie"):  # here the WAL has a newer first page
    thrice("db", f"head_{name}_under_wal", clean | {MAIN: patched(clean[MAIN], heads[name])})
    thrice("db", f"head_{name}_wal_gone", clean | {MAIN: patched(clean[MAIN], heads[name]), WAL: ..., SHM: ...})
# The first page of some tables and indexes of `settled`, by `select name, rootpage from sqlite_master`, and a leaf of that
# table itself: its first byte says what kind of page it is.
for name, page in (("issues", 2), ("issues_index", 3), ("issues_status", 4), ("dependencies", 20), ("dependencies_index", 21), ("dependencies_issue", 22),
                   ("dependencies_on", 23), ("labels", 28), ("labels_index", 29), ("comments", 32), ("comments_issue", 33), ("sequence", 35), ("events", 36), ("config", 41),
                   ("config_key", 42), ("metadata", 43), ("metadata_key", 44), ("dirty", 45), ("hashes", 48), ("blocked_cache", 50), ("occupancy", 70),
                   ("schema", 79)):
    broken = SETTLED | {MAIN: patched(main, ((page - 1) * 4096, b"\xff"))}
    thrice("db", f"page_{name}", broken, file=own)
    if name in ("issues", "issues_index", "dependencies", "dependencies_on", "labels_index", "comments", "config", "events",
                "issues_status", "dependencies_index", "labels", "comments_issue"):
        for what, words in (("show", ["show", "a-1"]), ("comments", ["comments", "a-1"]), ("search", ["search", "A"]), ("dep_cycles", ["dep", "cycles"])):
            case(f"db_{what}_page_{name}", bundle(**{"issues.jsonl": own} | broken), ["@bundle", *words, "--json"])
for name, page in (("issues_updated", 9), ("issues_ready", 17), ("issues_active", 19), ("comments_created", 34), ("events_issue", 37), ("events_type", 38),
                   ("events_created", 39), ("events_actor", 40), ("dirty_index", 46), ("dirty_marked", 47)):  # br finds the damage as it writes
    text = bundle(**{"issues.jsonl": own} | SETTLED | {MAIN: patched(main, ((page - 1) * 4096, b"\xff"))})
    add(f"db_page_{name}", text, "a-1", "hi", "--json", before=["@bundle"])
    if name in ("events_type", "issues_updated", "comments_created"):
        for verb, words in DAMAGED_WRITES:
            case(f"dmgw_{verb}_page_{name}", text, ["@bundle", *words, "--json"])
    if name in ("dirty_index", "dirty_marked"):  # it looks for changes that wait before it imports, and not at all with the flag
        add(f"db_page_{name}_no_import", text, "a-1", "hi", "--json", "--no-auto-import", before=["@bundle"])
thrice("db", "page_cells", SETTLED | {MAIN: patched(main, (4096 + 3, b"\1\0"))}, file=own)  # more cells than the page of `issues` holds
thrice("db", "page_cell_start", SETTLED | {MAIN: patched(main, (4096 + 8, b"\0\1"))}, file=own)  # and its first cell elsewhere
# The one cell of the schema's last leaf, page 79, placed in the page's own header, where the bytes behind it read as a
# row with no values: where the cells begin (5, 6), the count of free bytes (7), and the cell's place (8, 9).
thrice("db", "page_schema_cell", SETTLED | {MAIN: patched(main, (78 * 4096 + 5, b"\1\0\1\0\5"))}, file=own)
# A thirteenth cell of `metadata`'s leaf, page 43, at 33, inside the places of the cells, where its own place's last byte
# begins it: 33 bytes, the rowid 13, and a row whose one value is a blob, in the free space behind. The reader of
# `metadata` passes over a row without a key, so only the check of the page sees where it lies.
thrice("db", "page_metadata_cell", SETTLED | {MAIN: patched(main, (42 * 4096 + 3, b"\0\x0d"), (42 * 4096 + 32, b"\0\x21"),
                                                             (42 * 4096 + 34, bytes([13, 2, 0x4a]) + bytes(31)))}, file=own)
# The schema, which br's engine reads before anything else, and br itself doesn't look at while its witness is right. Three
# of its rows stand on page 76, each behind the size of its payload, its number, and the kinds of its five values: the type,
# the name, the table, the first page and the text. That of `idx_labels_label` has its values from 1394 on, that of
# `sqlite_autoindex_labels_1`, whose text is NULL, begins at 1468, and that of `labels` names its first page at 1540.
LEAF = 75 * 4096
IN_SCHEMA = {
        "type": (LEAF + 1398, b"y"), "name": (LEAF + 1414, b"m"), "table": (LEAF + 1420, b"t"), "text": (LEAF + 1466, b"m"),
        "text_empty": (LEAF + 1475, b"\x0d"), "longer": (LEAF + 1468, b"\x2c"), "root_shared": (LEAF + 1421, b"\x1f"),
        "root_0": (LEAF + 1421, b"\0"), "root_1": (LEAF + 1421, b"\1"), "root_far": (LEAF + 1421, b"\x7f"),
        "root_in_schema": (LEAF + 1540, b"\x4b")}
for name, change in IN_SCHEMA.items():
    thrice("db", f"schema_{name}", SETTLED | {MAIN: patched(main, change)}, file=own)
for kind in ("extended", "row_twice", "name_twice", "short"):
    thrice("db", kind, {path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"}, file=DATABASES[kind]["issues.jsonl"])
# What `settled` becomes by one change, and the list of free pages: its first page is 80, which names 6 more. Then each
# flag that says the database holds what the file doesn't, where nothing else says so.
for kind in ("merging", "merging_old", "unchecked", "indexed", "triggered", "freed", "dirty_same_second", "flush_needed", "unimported"):
    thrice("db", kind, {path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"}, file=DATABASES[kind]["issues.jsonl"])
# A merge half done stops a write before the damage of page 40, which it finds when it has the third lock.
MERGING = DATABASES["merging"]
add("db_merging_page_events_actor", bundle(**MERGING | {MAIN: patched(MERGING[MAIN], (39 * 4096, b"\xff"))}), "a-1", "hi", "--json", before=["@bundle"])
FREED = {path: data for path, data in DATABASES["freed"].items() if path != "issues.jsonl"}
for name, change in (("next", (79 * 4096, bytes([0, 0, 0, 80]))), ("next_far", (79 * 4096, bytes([0, 0, 9, 0]))), ("fewer", (79 * 4096 + 4, bytes([0, 0, 0, 5]))),
                     ("many", (79 * 4096 + 4, bytes([0, 0, 9, 0]))), ("leaf_far", (79 * 4096 + 8, bytes([0, 0, 9, 0]))), ("leaf_0", (79 * 4096 + 8, bytes(4))),
                     ("leaf_twice", (79 * 4096 + 8, bytes([0, 0, 0, 82]))), ("leaf_table", (79 * 4096 + 8, bytes([0, 0, 0, 2]))),
                     ("leaf_index", (79 * 4096 + 8, bytes([0, 0, 0, 74]))), ("leaf_schema", (79 * 4096 + 8, bytes([0, 0, 0, 76]))),
("leaf_x", (80 * 4096, b"x" * 4096)), ("count", (36, bytes([0, 0, 0, 6]))), ("first", (32, bytes([0, 0, 0, 81])))):
    thrice("db", f"freed_{name}", FREED | {MAIN: patched(FREED[MAIN], change)}, file=DATABASES["freed"]["issues.jsonl"])
# A file that isn't SQLite's, beside others that br can't use.
for word, data in (("text", "x"), ("nothing", "")):
    for name, more in {
            "same": {}, "hard": {"beads.db-other": "hard:beads.db"}, "read": {MAIN: "mode:444:" + data}, "none": {MAIN: "mode:0:" + data},
            "gate_folder": {"beads.db-fsqlite-ns-gate": ..., "beads.db-fsqlite-ns-gate/": "mode:755"}, "use_long": {"beads.db-fsqlite-ns-use": "x" * 41},
            "index_folder": {SHM: ..., SHM + "/": "mode:755"}, "index_blank": {SHM: patched(clean[SHM], (0, bytes(136)))}, "journal": {"beads.db-journal": "x"},
            "openers_folder": {LOCKS["openers"] + "/": "mode:755"}, "wal_none": {WAL: "mode:0:" + clean[WAL]}, "wal_flipped": {WAL: flipped(clean[WAL], 17)},
            "wal_gone": {WAL: ..., SHM: ...}}.items():
        thrice("db", f"{word}_{name}", clean | {MAIN: data} | more)
# The two variables that share a database with other users: with one of them alone, br opens no database.
for name, word in (("shared_database", "@FSQLITE_TRUSTED_UNIX_DATABASE=x"), ("shared_gid", "@FSQLITE_TRUSTED_UNIX_GID=1000")):
    thrice("setup", name, {}, word)
    thrice("db", name, DATABASES["clean"], word)
    case(f"setup_list_{name}_no_db", configured(""), ["@bundle", word, *LIST, "--no-db"])
    case(f"setup_ready_{name}", configured(""), ["@bundle", word, "ready", "--json"])
# What a write leaves beside the file, where something else stands
for kind, data in SHUT[2:]:
    add(f"setup_touched_{kind}", configured("", **{"last-touched" + "/" * (kind == "folder"): data}), "a-1", "hi", "--json", before=["@bundle"])
case("setup_list_file_folder", bundle(**{"issues.jsonl/": "mode:755"}), ["@bundle", *LIST])
add("setup_file_folder", bundle(**{"issues.jsonl/": "mode:755"}), "a-1", "hi", "--json", before=["@bundle"])
add("setup_file_folder_no_db", bundle(**{"issues.jsonl/": "mode:755"}), "a-1", "hi", "--json", "--no-db", before=["@bundle"])
# A named pipe in its place, which br refuses: who reads it waits for somebody to write into it.
for name, text in {"": bundle(**{"issues.jsonl": "fifo:"}), "_db": stored("clean", "fifo:")}.items():
    for word, command in {"list": ["list"], "ready": ["ready"], "blocked": ["blocked"], "show": ["show", "a-1"], "comments": ["comments", "a-1"],
                          "search": ["search", "x"], "cycles": ["dep", "cycles"], "add": ["comments", "add", "a-1", "hi"],
                          "update": ["update", "a-1", "--status", "open"], "close": ["close", "a-1"]}.items():
        case(f"setup_file_pipe_{word}{name}", text, ["@bundle", *command, "--json"])
        if word != "show":  # br waits there with --no-db
            case(f"setup_file_pipe_{word}{name}_no_db", text, ["@bundle", *command, "--json", "--no-db"])
# A folder that can't be written: br can make neither its locks nor its database there.
for name, text in (("", configured("", root={".beads/": "mode:555"})), ("_db", stored("clean", ONE, root={".beads/": "mode:555"})),
                   ("_locks", configured("", root={".beads/": "mode:555"}, **{path: "" for path in LOCKS.values()})),
                   ("_no_file", bundle(root={".beads/": "mode:555"}))):
    for command, args in (("list", LIST), ("list_no_db", [*LIST, "--no-db"]), ("show", ["show", "a-1", "--json"]),
                          ("ready", ["ready", "--json"]), ("comments", ["comments", "a-1", "--json"]), ("search", ["search", "a", "--json"])):
        case(f"setup_{command}_mode_folder_read{name}", text, ["@bundle", *args])
# A file of the database, or all of them, that br can't write, or can't read
for name, paths in [(side(path), [path]) for path in DATABASES["clean"]] + [("all", list(DATABASES["clean"]))]:
    for kind, mode in (("read", "mode:444:"), ("none", "mode:0:")):
        text, later = (stored("clean", file, **{path: mode + DATABASES["clean"][path] for path in paths}) for file in (ONE, newer(ONE)))
        case(f"db_list_mode_{name}_{kind}", text, ["@bundle", *LIST])
        if (name, kind) != ("wal_cert", "read"):  # br waits there without end
            add(f"db_mode_{name}_{kind}", text, "a-1", "hi", "--json", before=["@bundle"])
            case(f"db_list_mode_{name}_{kind}_later", later, ["@bundle", *LIST])
            add(f"db_mode_{name}_{kind}_later_write", later, "a-1", "hi", "--json", before=["@bundle"])
        add(f"db_mode_{name}_{kind}_no_db", text, "a-1", "hi", "--json", "--no-db", before=["@bundle"])
        if name == "all":
            case(f"db_list_mode_{name}_{kind}_no_db", text, ["@bundle", *LIST, "--no-db"])
# Settings of the home folder that can't be read
for name, path in (("home", ".config/beads/config.yaml"), ("home_folder", ".config/beads/"), ("home_legacy", ".beads/config.yaml")):
    text = configured("", home={path: "mode:0" + ":default_type: bug\n" * (path[-1] != "/")})
    case(f"setup_list_mode_{name}_none", text, ["@bundle", *LIST])
    add(f"setup_mode_{name}_none", text, "a-1", "hi", "--json", before=["@bundle"])
# A source_repo_path, which br prints, and its export leaves out: a write goes on. A row that the file lacks, a tombstone
# that expired: br shows it.
case("db_list_path", stored("path", ONE), ["@bundle", *LIST])
case("db_show_path", stored("path", ONE), ["@bundle", "show", "a-1", "--json"])
add("db_path", stored("path", ONE), "a-1", "hi", "--json", before=["@bundle"])
# The file has the path that br keeps: both print it. Another one: br prints its own. An empty one: br prints none. One
# that the file got after br imported it without: br skips the row, which is otherwise equal, and prints none.
case("db_list_path_in_file", stored("path_in_file", None), ["@bundle", *LIST])
case("db_show_path_in_file", stored("path_in_file", None), ["@bundle", "show", "a-1", "--json"])
case("db_list_path_other", stored("path_other", None), ["@bundle", *LIST])
case("db_show_path_other", stored("path_other", None), ["@bundle", "show", "a-1", "--json"])
add("db_path_in_file", stored("path_in_file", None), "a-1", "hi", "--json", before=["@bundle"])
case("db_show_path_empty", stored("path_empty", None), ["@bundle", "show", "a-1", "--json"])
case("db_list_path_added", stored("path_added", None), ["@bundle", *LIST])
case("db_show_path_added", stored("path_added", None), ["@bundle", "show", "a-1", "--json"])
case("db_show_tomb", stored("tomb", None), ["@bundle", "show", "a-2", "--json"])
case("db_list_tomb", stored("tomb", None), ["@bundle", *LIST, "--all"])
add("db_tomb", stored("tomb", None), "a-1", "hi", "--json", before=["@bundle"])
# The same row, and a line of an ephemeral issue that br didn't import: as many rows as lines.
case("db_show_tomb_hidden", stored("tomb_hidden", None), ["@bundle", "show", "a-2", "--json"])
case("db_list_tomb_hidden", stored("tomb_hidden", None), ["@bundle", *LIST, "--status", "tombstone"])
# Fewer rows than lines: br imported no ephemeral issue, and the port leaves it out, too (S3).
case("db_list_skipped", stored("skipped", None), ["@bundle", *LIST])
# br's import keeps its own issue where the file's updated_at isn't later, and sets no flag where the two differ only in
# what sync_equals doesn't compare: the dates of the issue, and the numbers of its comments. It numbers a comment whose
# number is taken from the table's counter, as it numbers each new one, and a newer file can leave that counter behind
# the greatest number. A comment that only the database has it keeps, and sets needs_flush. Then the same, changed by
# SQLite. Where the database holds the file, both answer alike, as with the counter for a read; elsewhere the port
# refuses (DISC-022).
for kind in ("renumbered", "dated", "counted", "collided", "advanced", "reallocated", "created", "sequence", "said_date",
             "said_text", "imported"):
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST])
    case(f"db_show_{kind}", stored(kind, None), ["@bundle", "show", "a-1", "--json"])
    case(f"db_comments_{kind}", stored(kind, None), ["@bundle", "comments", "a-1", "--json"])
    add(f"db_{kind}", stored(kind, None), "a-1", "hi", "--json", before=["@bundle"])
    add(f"db_{kind}_no_db", stored(kind, None), "a-1", "hi", "--json", "--no-db", before=["@bundle"])
case("db_show_reallocated_two", stored("reallocated", None), ["@bundle", "show", "a-2", "--json"])
case("db_comments_reallocated_two", stored("reallocated", None), ["@bundle", "comments", "a-2", "--json"])
case("db_show_imported_two", stored("imported_two", None), ["@bundle", "show", "a-2", "--json"])
case("db_comments_imported_two", stored("imported_two", None), ["@bundle", "comments", "a-2", "--json"])
add("db_imported_two", stored("imported_two", None), "a-1", "hi", "--json", before=["@bundle"])
# A tracker with every field that br stores, and its database with one of the values changed by SQLite, as somebody's script
# changes it: br prints what its database has, or writes that to the file (S13.3). An option before the command has the oracle
# run `ready` and `blocked` with the database here, too, and those two read a table of their own.
for kind in (kind for kind in DATABASES if kind.startswith("rich")):
    # A prefix in the file's configuration would stand for the one in the database.
    text = stored(kind, None, **({"config.yaml": ""} if kind == "rich_prefix" else {}))
    case(f"db_list_{kind}", text, ["@bundle", *LIST, "--all"])
    case(f"db_show_{kind}", text, ["@bundle", "show", "a-2", "a-5", "a-7", "--json"])
    case(f"db_ready_{kind}", text, ["@bundle", "--json", "ready"])
    case(f"db_blocked_{kind}", text, ["@bundle", "--json", "blocked"])
    add(f"db_{kind}", text, "a-2", "hi", "--json", before=["@bundle"])
    add(f"db_{kind}_closed", text, "a-5", "hi", "--json", before=["@bundle"])
    if kind in ("rich", "rich_prefix"):
        add(f"db_{kind}_no_db", text, "a-2", "hi", "--json", "--no-db", before=["@bundle"])
        case(f"db_comments_{kind}", text, ["@bundle", "comments", "a-3", "--json"])
# The same database with a few bytes changed, as a disk or an engine may leave it: each page is one of its kind with records in
# its cells, but an index doesn't have what its table has, the numbers of the rows don't grow, or a page's cells don't begin where it
# says. br prints labels and links from an index alone, finds rows by one, and looks at some of it as it writes. The pages are
# those of `select name, rootpage from sqlite_master`, and the places those of their cells.
for name, page, at, new in (
        ("label", 29, 4085, b"q"), ("link", 21, 4070, b"x"), ("row", 29, 4086, b"\3"), ("fewer", 29, 3, b"\0\2"), ("turned", 29, 8, b"\x0f\xed\x0f\xf7"),
        ("key", 44, 4038, b"q"), ("ready", 17, 3, b"\0\4"), ("active", 19, 3, b"\0\4"), ("number", 20, 3990, b"\x09"), ("begin_beyond", 2, 5, b"\x42"),
        ("begin_early", 2, 5, b"\0\x10"), ("begin_late", 2, 5, b"\x0a\0"), ("begin_empty", 45, 5, b"\x7f"), ("rows_turned", 2, 8, b"\x0e\x44\x0e\xf2"),
        ("side_low", 1, 4095, b"\x0c"), ("side_high", 1, 4095, b"\x0e")):
    text = stored("rich", None, **{MAIN: patched(DATABASES["rich"][MAIN], ((page - 1) * 4096 + at, new))})
    case(f"db_list_odd_{name}", text, ["@bundle", *LIST, "--all"])
    case(f"db_show_odd_{name}", text, ["@bundle", "show", "a-1", "a-2", "a-7", "--json"])
    case(f"db_ready_odd_{name}", text, ["@bundle", "--json", "ready"])
    add(f"db_odd_{name}", text, "a-2", "hi", "--json", before=["@bundle"])
    add(f"db_odd_{name}_no_db", text, "a-2", "hi", "--json", "--no-db", before=["@bundle"])
# A file that says more than br's import keeps, and in another order, beside the database that the import made.
text = stored("loose", None)
case("db_list_loose", text, ["@bundle", *LIST, "--all"])
case("db_show_loose", text, ["@bundle", "show", "a-1", "a-2", "--json"])
case("db_ready_loose", text, ["@bundle", "--json", "ready"])
for name, id_ in (("", "a-1"), ("_first", "a-2")):
    add(f"db_loose{name}", text, id_, "hi", "--json", before=["@bundle"])
add("db_paired", stored("paired", None), "a-2", "hi", "--json", before=["@bundle"])
# The same lines in another order, or with a blank more: `br` imports them again, and finds every row as it is.
PAIRED = BYTES[DATABASES["paired"]["issues.jsonl"]].decode()
for name, text in (("reordered", "".join(reversed(PAIRED.splitlines(True)))), ("respaced", PAIRED.replace(",", ", ", 1))):
    add(f"db_paired_{name}", stored("paired", text), "a-2", "hi", "--json", before=["@bundle"])
    add(f"db_paired_{name}_no_import", stored("paired", text), "a-2", "hi", "--json", "--no-auto-import", before=["@bundle"])
    case(f"db_list_paired_{name}", stored("paired", text), ["@bundle", *LIST])
    case(f"db_show_paired_{name}", stored("paired", text), ["@bundle", "show", "a-1", "a-2", "--json"])
# And one of 130 issues, whose table and some indexes have a page above their leaves: whole, and with a number there that sends
# a search for issue 20 or 21 to the wrong side, two leaves in each other's place, or another date in the index by date.
for name, *change in (("",), ("_low", 2, 4095, b"\x13"), ("_high", 2, 4095, b"\x15"), ("_key", 14, 4070, b"3"),
                      ("_leaves", 2, 4086, b"\0\0\0\3\x2b\0\0\0\4")):
    more = {MAIN: patched(DATABASES["wide"][MAIN], ((page - 1) * 4096 + at, new)) for page, at, new in ([change] if change else [])}
    text = stored("wide", None, **more)
    case(f"db_list_wide{name}", text, ["@bundle", *LIST, "--limit", "1"])
    case(f"db_show_wide{name}", text, ["@bundle", "show", "a-20", "a-21", "--json"])
    if name in ("", "_low"):
        add(f"db_wide{name}", text, "a-20", "hi", "--json", before=["@bundle"])
# --no-auto-import and --allow-stale: br doesn't import the file, and answers from its database as it is (S1.9). Where the
# port answers, that holds the file, and the import would change nothing. Elsewhere it refuses (DISC-022).
for flag, word in (("--no-auto-import", "no_import"), ("--allow-stale", "stale")):
    case(f"db_list_clean_{word}", stored("clean", ONE), ["@bundle", *LIST, flag])
    case(f"db_list_other_file_{word}", stored("clean", OTHER), ["@bundle", *LIST, flag])
    case(f"db_list_dirty_{word}", stored("dirty", ONE), ["@bundle", *LIST, flag])
    case(f"db_list_newer_{word}", stored("newer", FILE), ["@bundle", *LIST, flag])
    case(f"db_list_empty_{word}", bundle(**{"issues.jsonl": ONE, "beads.db": ""}), ["@bundle", *LIST, flag])
    case(f"db_show_path_{word}", stored("path", ONE), ["@bundle", "show", "a-1", "--json", flag])
    case(f"db_search_other_file_{word}", stored("clean", OTHER), ["@bundle", "search", "a", "--json", flag])
    add(f"db_clean_{word}", stored("clean", ONE), "a-1", "hi", "--json", flag, before=["@bundle"])
    add(f"db_other_file_{word}", stored("clean", OTHER), "a-1", "hi", "--json", flag, before=["@bundle"])
case("db_list_no_import_first", stored("clean", ONE), ["@bundle", "--no-auto-import", *LIST])
# Without the row by which br knows that it has the hash of each line, it imports the file again before a write, and a missing
# or another hash says nothing. With one of the flags it doesn't, and the hash of a changed line has to be there.
for kind in ("rich", "rich_unsealed", "rich_older", "rich_hashes"):
    for flag, word in (("--no-auto-import", "no_import"), ("--allow-stale", "stale")):
        add(f"db_{kind}_{word}", stored(kind, None), "a-2", "hi", "--json", flag, before=["@bundle"])
for kind, id_ in (("wide_older", "a-20"), ("loose_older", "a-1")):
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST, "--limit", "1"])
    add(f"db_{kind}", stored(kind, None), id_, "hi", "--json", before=["@bundle"])
case("db_show_below", stored("below", None), ["@bundle", "show", "a-1", "a-2", "a-3", "--json"])
case("db_show_bypassed_odd", stored("bypassed_odd", None), ["@bundle", "show", "a-1", "a-2", "--json"])  # no read prints that row
for kind in ("closed", "bypassed", "below", "bypassed_odd"):
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST, "--all"])
    for id_ in ("a-1", "a-2"):
        add(f"db_{kind}_{id_[2:]}", stored(kind, None), id_, "hi", "--json", before=["@bundle"])
for kind, id_ in (("policed", "a-1"), ("policed_past", "a-1"), ("bypassed_empty", "a-1"), ("bypassed_empty", "a-2"),
                  ("bypassed_nothing", "a-1"), ("bypassed_nothing", "a-2")):
    add(f"db_{kind}_{id_[2:]}", stored(kind, None), id_, "hi", "--json", before=["@bundle"])
for name in ("plain", "nobody", "nobody_first", "ephemeral", "passing", "tomb"):
    add(f"db_older_{name}", stored(f"older_{name}", None), "a-1", "hi", "--json", before=["@bundle"])
add("db_older_tomb_itself", stored("older_tomb", None), "a-2", "hi", "--json", before=["@bundle"])
case("db_list_older_nobody", stored("older_nobody", None), ["@bundle", *LIST])
# With the hashes of the lines `br` imports the file only if its bytes are others, though each line is the same, or if it is told to.
NOBODY = BYTES[DATABASES["nobody"]["issues.jsonl"]].decode()
for name, kind, text in (("as_is", "nobody", None), ("blanks", "nobody", NOBODY + "\n"), ("unimported", "nobody_unimported", None),
                         ("turned", "nobody", "".join(reversed(NOBODY.splitlines(keepends=True))))):
    case(f"db_list_nobody_{name}", stored(kind, text), ["@bundle", *LIST])
    for flags, word in (([], ""), (["--no-auto-import"], "_no_import"), (["--allow-stale"], "_stale")):
        add(f"db_nobody_{name}{word}", stored(kind, text), "a-1", "hi", "--json", *flags, before=["@bundle"])
# A refusal beside a database that is there: br takes the file's lock only once it has something to write there.
for kind in sorted(DATABASES):
    add(f"db_{kind}_missing", stored(kind, None if "issues.jsonl" in DATABASES[kind] else ONE), "a-404", "hi", "--json", before=["@bundle"])
for kind in ("clean", "settled", "older_plain"):
    text = None if "issues.jsonl" in DATABASES[kind] else ONE
    for name, words in (("blank", ["a-1", " "]), ("author", ["a-1", "hi", "--author", "x" * 201]), ("missing_no_db", ["a-404", "hi", "--no-db"]),
                        ("missing_no_import", ["a-404", "hi", "--no-auto-import"]), ("missing_stale", ["a-404", "hi", "--allow-stale"]),
                        ("missing_no_flush", ["a-404", "hi", "--no-auto-flush"])):
        add(f"db_{kind}_{name}", stored(kind, text), *words, "--json", before=["@bundle"])
    add(f"db_{kind}_no_prefix", stored(kind, text, **{"config.yaml": "issue_prefix: ''\n"}), "a-1", "hi", "--json", before=["@bundle"])
    for name, id_, file in (("broken", "a-1", "{\n"), ("other_missing", "a-404", OTHER), ("no_file", "a-1", None), ("no_file_missing", "a-404", None)):
        files = {"issues.jsonl": file or ""} | {path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"}
        if file is None:
            del files["issues.jsonl"]
            add(f"db_{kind}_{name}_no_db", bundle(**files), id_, "hi", "--json", "--no-db", before=["@bundle"])
        add(f"db_{kind}_{name}", bundle(**files), id_, "hi", "--json", before=["@bundle"])
# The reads beside a sound database with an unusable prefix: br refuses it only where the command loads its merged configuration
# (S13.1.1), which depends on the command and on the form of its answer. These held what the reads after a write found (12-24)
UNPREFIXED = stored("clean", None if "issues.jsonl" in DATABASES["clean"] else ONE, **{"config.yaml": "issue_prefix: ''\n"})
for name, words in (("list", ["list"]), ("list_json", ["list", "--json"]), ("list_csv", ["list", "--format", "csv"]),
                    ("ready_csv", ["ready", "--format", "csv"]), ("ready_json", ["ready", "--json"]), ("show_json", ["show", "a-1", "--json"]),
                    ("count", ["count"]), ("stats", ["stats"]), ("stats_json", ["stats", "--json"]), ("query_list", ["query", "list"]),
                    ("label_list", ["label", "list", "a-1"]), ("changelog", ["changelog"]), ("orphans_json", ["orphans", "--json"]),
                    ("lint", ["lint"])):
    case(f"setup_list_prefix_db_{name}", UNPREFIXED, ["@bundle", *words])
# A database of another version of the schema. br brings an older one up to date first: from 13 on with its rows, and below that
# it makes a new one from the file if that has all of its issues, and else it reads the file.
def aged(kind, version):
    """The files of a kind with another version in the database's header, whose WAL has nothing."""
    return DATABASES[kind] | {MAIN: patched(DATABASES[kind][MAIN], (60, struct.pack(">I", version)))}


for kind in [f"version_{version}{end}" for version in (0, 12, 18, 20) for end in ("", "_dirty")]:
    text = stored(kind, None)
    for name, words in (("list", LIST), ("ready", ["--json", "ready"]), ("blocked", ["--json", "blocked"]), ("show", ["show", "a-1", "--json"]),
                        ("search", ["search", "DB", "--json"]), ("comments", ["comments", "a-1", "--json"]), ("cycles", ["dep", "cycles", "--json"])):
        case(f"db_{name}_{kind}", text, ["@bundle", *words])
    for name, words in (("no_import", ["--no-auto-import"]), ("fixed", ["--no-auto-import", "--no-auto-flush"]), ("no_db", ["--no-db"])):
        case(f"db_list_{kind}_{name}", text, ["@bundle", *LIST, *words])
    add(f"db_{kind}", text, "a-1", "hi", "--json", before=["@bundle"])
    add(f"db_{kind}_no_db", text, "a-1", "hi", "--json", "--no-db", before=["@bundle"])
for kind in ("version_0_viewed", "version_0_indexed", "version_12_in_wal", "version_18_in_wal",
             *(f"version_0_index_{name}" for name in ("two", "column", "tail", "front", "none", "open", "end", "name", "table", "type", "word",
                                                      "onto", "typed", "elsewhere", "comma", "digit", "words", "unit", "dollar", "number",
                                                      "select")),
             *(f"version_0_schema_{name}" for name in ("own_gone", "own_more", "table_gone", "column_gone", "rebuilt", "comment", "quoted", "tabs",
                                                       "unique", "descending", "table_last", "view_alone"))):
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST])
    add(f"db_{kind}", stored(kind, None), "a-1", "hi", "--json", before=["@bundle"])
    add(f"db_{kind}_no_db", stored(kind, None), "a-1", "hi", "--json", "--no-db", before=["@bundle"])
# A later version in the WAL, under each header: br looks at the header first, and then its engine at the WAL.
thrice("db", "version_20_in_wal", DATABASES["version_20_in_wal"], file=own)
for version in (12, 18):
    thrice("db", f"version_20_in_wal_over_{version}", aged("version_20_in_wal", version), file=own)
for kind in ("rich", "rich_title", "rich_label", "rich_waits", "rich_prefix", "rich_policy", "merging", "short"):
    for version in (12, 13):
        text = bundle(**aged(kind, version))
        case(f"db_list_{kind}_aged_{version}", text, ["@bundle", *LIST, "--all"])
        case(f"db_ready_{kind}_aged_{version}", text, ["@bundle", "--json", "ready"])
        case(f"db_blocked_{kind}_aged_{version}", text, ["@bundle", "--json", "blocked"])
for name, change in {"broken": {"issues.jsonl": "{\n"}, "no_file": {"issues.jsonl": ...}, "other": {"issues.jsonl": OTHER},
                     "damaged": {MAIN: patched(aged("settled", 12)[MAIN], (4096, bytes(4096)))},
                     "schema_letter": {MAIN: patched(aged("settled", 12)[MAIN], (BYTES[main].index(b"CREATE INDEX idx_labels_label") + 9, b"X"))},
                     "schema_damaged": {MAIN: patched(aged("settled", 12)[MAIN], (100, bytes(200)))},
                     "cut": {MAIN: patched(aged("settled", 12)[MAIN], (4096 * 3, b""))}}.items():
    thrice("db", f"aged_{name}", aged("settled", 12) | change, file=own)
for name, change in IN_SCHEMA.items():
    thrice("db", f"aged_schema_{name}", SETTLED | {MAIN: patched(aged("settled", 12)[MAIN], change)}, file=own)
# Other reads beside the two of these whose heal br's audit fails or refuses, a page of `issues` that is zeros and `labels` rooted on a
# page of the schema: its start warns and reads the file for each command that opens the database, as for `list`, where the port's
# reader of the whole database reads neither (12-26: the port had said nothing on `list`)
for name, change in (("damaged", (4096, bytes(4096))), ("schema_root_in_schema", IN_SCHEMA["root_in_schema"])):
    text = bundle(**(aged("settled", 12) | {MAIN: patched(aged("settled", 12)[MAIN], change)}))
    for command, words in (("ready", ["--json", "ready"]), ("blocked", ["--json", "blocked"]), ("show", ["show", "a-1", "--json"]),
                           ("search", ["search", "A", "--json"]), ("count", ["count", "--json"]), ("stats", ["stats", "--json"])):
        case(f"db_{command}_aged_{name}", text, ["@bundle", *words])
for kind in ("extended", "row_twice", "name_twice"):
    thrice("db", f"aged_{kind}", aged(kind, 12), file=own)
for name, version in (("empty", 12), ("empty_0", 0), ("empty_19", 19)):  # one page, a leaf without a row: no table at all
    page = b"\x0d\0\0\0\0\x10\0\0" + bytes(4096 - 108)
    thrice("db", f"aged_{name}", SETTLED | {MAIN: patched(main, (28, struct.pack(">3I", 1, 0, 0)), (52, bytes(4)),
                                                          (60, struct.pack(">I", version)), (100, page), (4096, b""))}, file=own)

# Most old trackers have a WAL that is its header alone, and no index: `br` makes the index anew on a copy, and checks the whole
# database there, before it looks at the version.
BARE = {WAL: patched(SETTLED[WAL], (32, b"")), SHM: ...}
UNINDEXED = {"unindexed": BARE, "unindexed_blank": BARE | {SHM: patched(SETTLED[SHM], (0, bytes(136)))},
             "unindexed_salt": BARE | {SHM: index(SETTLED[SHM], 32, b"\1\2\3\4")}, "unindexed_unmade": BARE | {SHM: index(SETTLED[SHM], 12, b"\0")},
             "unindexed_page_size": BARE | {SHM: index(SETTLED[SHM], 14, b"\0\2")}, "unindexed_big": BARE | {SHM: index(SETTLED[SHM], 13, b"\1")},
             "unindexed_copies": BARE | {SHM: flipped(SETTLED[SHM], 9)}, "unindexed_sum": BARE | {SHM: flipped(SETTLED[SHM], 41, 89)},
             "bare": {WAL: BARE[WAL]}, "bare_wal_short": BARE | {WAL: patched(SETTLED[WAL], (31, b""))}, "bare_wal_empty": BARE | {WAL: ""},
             "bare_wal_right_size": {WAL: patched(log(SETTLED[WAL], 8, b"\0\0\x20\0"), (32, b""))}}
for name, change in UNINDEXED.items():
    thrice("db", f"aged_{name}", aged("settled", 12) | change, file=own)
# With both flags `br` opens the database to read alone, and can't make an index. The mark of an index is 0 or 1.
FIXED = {"fixed": ["--no-auto-import", "--no-auto-flush"], "no_import": ["--no-auto-import"], "no_flush": ["--no-auto-flush"],
         "stale": ["--allow-stale", "--no-auto-flush"]}
for name, change in ({"settled": {}} | UNINDEXED).items():
    text = bundle(**{path: data for path, data in ({"issues.jsonl": own} | SETTLED | change).items() if data is not ...})
    for word, flags in FIXED.items():
        case(f"db_list_{word}_{name}", text, ["@bundle", *LIST, *flags])
    if name in ("unindexed", "bare"):
        for word, words in (("ready", ["--json", "ready"]), ("blocked", ["--json", "blocked"]), ("show", ["show", "a-1", "--json"]),
                            ("search", ["search", "a", "--json"]), ("comments", ["comments", "a-1", "--json"]), ("cycles", ["dep", "cycles", "--json"])):
            case(f"db_{word}_fixed_{name}", text, ["@bundle", *words, *FIXED["fixed"]])
for kind in ("clean", "settled"):
    shm, old = DATABASES[kind][SHM], BYTES[DATABASES[kind][SHM]]
    for name, change in {"mark_2": index(shm, 12, b"\2"), "mark_2_none": index(shm, 12, b"\2" + old[13:16] + bytes(8)),
                         "none_salt": index(shm, 16, bytes(8) + old[24:32] + b"\1\2\3\4"), "stock": index(shm, 12, b"\1" + bytes(27))}.items():
        thrice("db", f"{kind}_index_{name}", {path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"} | {SHM: change},
               file=DATABASES[kind].get("issues.jsonl", ONE))
for version in (0, 7, 13, 18):
    thrice("db", f"aged_unindexed_{version}", aged("settled", version) | BARE, file=own)
for name, page in (("issues_status", 4), ("events_actor", 40)):  # which no answer needs, and the check finds
    thrice("db", f"aged_unindexed_page_{name}", SETTLED | {MAIN: patched(aged("settled", 12)[MAIN], ((page - 1) * 4096, b"\xff"))} | BARE, file=own)
for kind in ("row_twice", "name_twice", "extended", "version_0_viewed"):
    thrice("db", f"aged_unindexed_{kind}", (aged(kind, 12) if kind[0] != "v" else DATABASES[kind]) | BARE, file=own)

# Beside `lived`, a file that says more or less than the database: `br` imports it before a read, and answers from its rows. Each
# name is for what the import does with one kind of line.
ROWS = {row["id"]: row for row in map(json.loads, BYTES[DATABASES["lived"]["issues.jsonl"]].decode().splitlines())}


def lived(*more, of=ROWS, **changes):
    """Its file with other fields in some issues (a_1={...}), without one (a_1=...), and with more lines."""
    rows = []
    for id_, row in of.items():
        change = changes.pop(id_.replace("-", "_"), {})
        if change is not ...:
            rows.append({key: value for key, value in {**row, **change}.items() if value is not ...})
    assert not changes, changes
    return jsonl(*rows, *more)


def spoken(number, text, at, id_="a-1", author="x"):
    return comment(id_, id=number, text=text, author=author, created_at=f"2026-09-{at}:00:00Z")


SPOKEN = ROWS["a-1"]["comments"]
SPOKEN_EARLY = next(one for one in SPOKEN if one["text"] == "early")
BESIDE = {
    "turned": jsonl(*reversed(ROWS.values())),
    "new": lived(issue("a-9", labels=["q"], source_repo_path="/n", dependencies=[
        dep("a-9", "a-6"), dep("a-9", "a-405"), dep("a-9", "a-3", "parent-child")], comments=[
            spoken(1, "taken", "21T09", "a-9"), spoken(20, "free", "21T08", "a-9"), spoken(2, "taken too", "21T07", "a-9")])),
    "found": lived(issue("a-404")), "found_later": lived(issue("a-404"), a_5={"updated_at": PAST}),  # the first import dropped the link to it
    "later": lived(a_1={"title": "NEW", "updated_at": PAST, "description": ..., "labels": ["z"], "dependencies": [dep("a-1", "a-6", "related")],
                        "comments": [SPOKEN[1], spoken(30, "one more", "21T12")]}),
    "later_path": lived(a_1={"updated_at": PAST, "source_repo_path": "/v"}, a_2={"updated_at": PAST, "source_repo_path": "/v"}),
    "later_alone": lived(a_2={"title": "NEW", "updated_at": PAST}),
    "later_fraction": lived(a_2={"title": "NEW", "updated_at": "2026-02-02T03:04:05.5Z"}),
    "later_twice": lived(a_1={"updated_at": PAST, "comments": [spoken(1, "other", "21T11")]}),
    "later_renumbered": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN[1], "id": 50}, *SPOKEN[2:]]}),
    "later_swapped": lived(a_1={"updated_at": PAST, "comments": [spoken(7, "x7", "19T01")]},
                           a_2={"updated_at": PAST, "comments": [spoken(1, "x1", "19T01", "a-2")]}),
    "later_ref": lived(a_2={"title": "NEW", "updated_at": PAST, "external_ref": "E-3"}),
    "older": lived(a_1={"title": "OLD", "updated_at": T, "labels": [], "comments": [spoken(40, "found late", "21T09"), *SPOKEN[:3]]}),
    "older_alone": lived(a_1={"title": "OLD", "updated_at": T}),
    "older_moved": lived(a_1={"updated_at": T, "comments": [spoken(7, "taken", "21T09")]}),
    "equal": lived(a_1={"title": "OTHER", "source_repo_path": "/v"}),
    "tomb_later": lived(a_4={"title": "BACK", "status": "open", "deleted_at": ..., "updated_at": PAST, "comments": [spoken(60, "to a grave", "21T09", "a-4")]}),
    "tomb_line": lived(a_2={"status": "tombstone", "deleted_at": "2026-09-20T00:00:00Z", "updated_at": PAST}),
    "less": lived(a_2=..., a_3=..., a_6=...),
    "wisp": lived(a_6={"title": "W", "ephemeral": True, "updated_at": PAST}),
    "counted": lived(issue("a-8", comments=[spoken(100, "far", "21T09", "a-8")]), issue("a-9", comments=[spoken(1, "taken", "21T09", "a-9")])),
    "created": lived(a_6={"created_at": "2026-01-01T00:00:00Z"}),
    "created_later": lived(a_6={"created_at": "2026-01-01T00:00:00Z", "updated_at": PAST}),
    "displaced": lived({**ROWS["a-3"], "id": "a-33"}, a_3={"title": "ANOTHER", "created_at": "2026-01-01T00:00:00Z"}),
    "ref_taken": lived(a_2=..., a_6={"external_ref": "E-2", "updated_at": PAST}),
    "ref_moved": lived(issue("a-9", external_ref="E-2"), a_2={"external_ref": ...}),
    "same_content": lived({**ROWS["a-3"], "id": "b-3", "updated_at": PAST, "title": "A-3"}),
    "same_content_tomb": lived({**ROWS["a-4"], "id": "b-4", "updated_at": PAST}),
    "tomb_older": lived(a_2={"status": "tombstone", "deleted_at": "2026-01-20T00:00:00Z", "updated_at": T}),
    # The same moments in other forms, and others by a fraction of a second.
    "same_moment": lived(a_2={"title": "OTHER", "updated_at": "2026-02-02T04:04:05.000+01:00"}),
    "created_form": lived(a_2={"title": "NEW", "created_at": "2026-01-02T05:04:05.0+02:00", "updated_at": PAST}),
    "created_fraction": lived(a_2={"created_at": "2026-01-02T03:04:05.000000001Z"}),
    "said_form": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN_EARLY, "created_at": "2026-09-21T12:00:00.000+02:00"}]}),
    "said_fraction": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN_EARLY, "created_at": "2026-09-21T10:00:00.5Z"}]}),
    "said_moved": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN[0], "created_at": "2026-09-21T10:00:00.5Z"}, *SPOKEN[1:]]}),
    "said_hours_later": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN[0], "created_at": "2026-09-21T10:00:00Z"}, *SPOKEN[1:]]}),
    "said_by_other": lived(a_1={"updated_at": PAST, "comments": [{**SPOKEN[0], "author": "y"}, *SPOKEN[1:]]}),
    # br says it twice, and so does the file, or only one of the two.
    "said_twice": lived(a_1={"updated_at": PAST, "comments": [spoken(41, "twice", "21T09"), spoken(42, "twice", "21T09"), *SPOKEN[1:]]}),
    "said_twice_older": lived(a_1={"updated_at": T, "comments": [{**SPOKEN[1], "id": 41}, {**SPOKEN[1], "id": 42}]}),
    "broken": lived("{"), "bytes": "hex:" + (lived() + "{").encode().hex() + "ff", "conflict": lived("<<<<<<< HEAD"), "line_twice": lived(ROWS["a-2"]),
    # Which of two comments is new, and in which order new ones get their numbers: 7 and 11 are taken, and 0 is none.
    "said_second": lived(a_1={"updated_at": PAST, "comments": [one for one in SPOKEN if one["text"] == "mine, too"]}),
    "later_taken": lived(a_1={"updated_at": PAST, "comments": [spoken(7, "zz", "21T23"), spoken(11, "yy", "21T03")]}),
    "later_tied": lived(a_1={"updated_at": PAST, "comments": [
        spoken(7, "q", "21T23", author="z"), spoken(0, "r", "21T23", author="b"), spoken(11, "p", "21T23", author="b")]}),
    "later_fractions": lived(a_1={"updated_at": PAST, "comments": [
        {**spoken(7, "a", "21T23"), "created_at": "2026-09-21T23:00:00.5Z"}, spoken(11, "b", "21T23")]}),
    # All that br has is there, and so they get their numbers in the order of the line, and not of their dates.
    "later_unsorted": lived(a_2={"updated_at": PAST, "comments": [
        spoken(1, "zz", "21T23", "a-2"), *ROWS["a-2"]["comments"], spoken(8, "yy", "21T03", "a-2")]}),
    "later_counted": lived(a_6={"updated_at": PAST, "comments": [spoken(1, "zz", "21T03", "a-6")]}),  # 11 was the greatest, and is free now
    "later_behind_blanks": lived(a_3={"title": "NEW", "updated_at": PAST}).replace('{"id":"a-3"', '\n \n{"id":"a-3"'),
    "later_behind_a_wisp": lived(a_2={"ephemeral": True}, a_3={"title": "NEW", "updated_at": PAST}, a_5={"title": "NEW", "updated_at": PAST}),
    "ref_handed_on": lived(a_2={"external_ref": ..., "updated_at": PAST}, a_6={"external_ref": "E-2", "updated_at": PAST}),
    "ref_moved_later": lived(issue("a-9", external_ref="E-2"), a_2={"external_ref": ..., "updated_at": PAST}),
    "later_same": lived(a_1={"updated_at": PAST, "comments": [spoken(50, "s", "21T23"), spoken(7, "s", "21T23")]}),
    "far_most": lived(issue("a-8", comments=[spoken((1 << 63) - 1, "far", "21T09", "a-8")])),
    "far_over": lived(issue("a-8", comments=[spoken((1 << 63) - 1, "far", "21T09", "a-8")]), issue("a-9", comments=[spoken(1, "taken", "21T09", "a-9")])),
    "created_fraction_alone": lived(a_6={"created_at": "2026-01-02T03:04:05.000000001Z"}),
    "external": lived(issue("a-9", dependencies=[dep("a-9", "external:x:y")])),
    "empty": "", "blank": "\n \n"}
MORE = {"new": ["a-9"], "counted": ["a-9"], "same_content_tomb": ["b-4"], "far_most": ["a-8"], "far_over": ["a-8", "a-9"], "external": ["a-9"]}
for name, text in BESIDE.items():
    ids = [*ROWS, *MORE.get(name, [])]
    for kind in ("lived", *(["lived_dirty"] if name in ("new", "later", "older", "less", "empty", "broken", "bytes", "conflict", "line_twice") else [])):
        beside = stored(kind, text)
        case(f"db_list_{kind}_{name}", beside, ["@bundle", *LIST, "--all"])
        case(f"db_show_{kind}_{name}", beside, ["@bundle", "show", *(id_ for id_ in ids if kind == "lived" or id_ in ROWS), "--json"])
        case(f"db_ready_{kind}_{name}", beside, ["@bundle", "--json", "ready"])
        case(f"db_blocked_{kind}_{name}", beside, ["@bundle", "--json", "blocked"])
        case(f"db_comments_{kind}_{name}", beside, ["@bundle", "comments", "a-1", "--json"])
for name, text in (("new", BESIDE["new"]), ("later", BESIDE["later"])):
    for flag, word in (("--no-auto-import", "no_import"), ("--allow-stale", "stale")):
        case(f"db_list_lived_{name}_{word}", stored("lived", text), ["@bundle", *LIST, "--all", flag])
        case(f"db_comments_lived_{name}_{word}", stored("lived", text), ["@bundle", "comments", "a-1", "--json", flag])
# Its own file; none, where br answers from the rows; and the rows that lack a row of `metadata`, where br imports the same file again.
for kind in ("lived", "lived_dirty"):
    alone = bundle(**{path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"})
    for name, beside in (("own", stored(kind, None)), ("no_file", alone)):
        case(f"db_list_{kind}_{name}", beside, ["@bundle", *LIST, "--all"])
        case(f"db_show_{kind}_{name}", beside, ["@bundle", "show", *ROWS, "--json"])
        case(f"db_ready_{kind}_{name}", beside, ["@bundle", "--json", "ready"])
        case(f"db_blocked_{kind}_{name}", beside, ["@bundle", "--json", "blocked"])
        case(f"db_comments_{kind}_{name}", beside, ["@bundle", "comments", "a-1", "--json"])
for name in ("broken", "bytes", "conflict", "line_twice"):  # which br reads only to import it
    case(f"db_list_lived_{name}_stale", stored("lived", BESIDE[name]), ["@bundle", *LIST, "--all", "--allow-stale"])
    case(f"db_ready_lived_{name}_no_import", stored("lived", BESIDE[name]), ["@bundle", "--json", "ready", "--no-auto-import"])
case("db_search_lived_new", stored("lived", BESIDE["new"]), ["@bundle", "search", "a-9", "--json"])
case("db_cycles_lived_later", stored("lived", lived(a_6={"dependencies": [dep("a-6", "a-1")], "updated_at": PAST},
                                                    a_2={"dependencies": [dep("a-2", "a-6")], "updated_at": PAST})),
     ["@bundle", "dep", "cycles", "--json"])
# Flags of `metadata` with other values, beside the file that br left and beside another.
for kind in ("flags_odd", "receipt_2", "flush_needed", "unimported"):
    said = BYTES[DATABASES[kind]["issues.jsonl"]].decode()
    case(f"db_list_{kind}_as_is", stored(kind, None), ["@bundle", *LIST])
    case(f"db_list_{kind}_more", stored(kind, said + jsonl(issue("a-2"))), ["@bundle", *LIST])
    case(f"db_comments_{kind}_as_is", stored(kind, None), ["@bundle", "comments", "a-1", "--json"])  # an import gives br's own another form of date
    add(f"db_{kind}_as_is", stored(kind, None), "a-1", "ho", "--json", before=["@bundle"])
    add(f"db_{kind}_as_is_no_import", stored(kind, None), "a-1", "ho", "--json", "--no-auto-import", before=["@bundle"])
    # Only an import needs the lock, so this shows whether br makes one also where it changes nothing.
    case(f"db_list_{kind}_as_is_locked", stored(kind, None, **{"other": "", LOCKS["write"]: "link:other"}), ["@bundle", *LIST])
# The file that the database last saw, whose comment it has with another text: a flag has br import it again, and join the two.
for kind in ("said_text", "said_text_unimported", "said_text_receipt_2", "said_text_older", "said_text_dirty"):
    case(f"db_comments_{kind}_as_is", stored(kind, None), ["@bundle", "comments", "a-1", "--json"])
    case(f"db_comments_{kind}_stale", stored(kind, None), ["@bundle", "comments", "a-1", "--json", "--allow-stale"])
# Its own comments beside imported ones of the same day where the rows say no more than the file but a path, which a write leaves
# alone, and where they say no more at all, so that a read, too, answers from the file.
for kind in ("lived_whole", "lived_agreed"):
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST, "--all"])
    case(f"db_show_{kind}", stored(kind, None), ["@bundle", "show", "a-1", "a-6", "--json"])
    for flag, word in ((None, ""), ("--allow-stale", "_stale"), ("--no-db", "_no_db")):
        case(f"db_comments_{kind}{word}", stored(kind, None), ["@bundle", "comments", "a-1", "--json", *([flag] if flag else [])])
    add(f"db_{kind}", stored(kind, None), "a-1", "hi", "--json", before=["@bundle"])
# A write beside a changed file, which `br` imports first. It writes one line anew where each other row says what its line says,
# as those of `lived_agreed` do. Each name is for what else the import finds.
AGREED = {row["id"]: row for row in map(json.loads, BYTES[DATABASES["lived_agreed"]["issues.jsonl"]].decode().splitlines())}
PASSED = {"status": "closed", "closed_at": PAST, "bypassed_policy": True, "bypass_reason": "why"}


def agreed(*more, **changes):
    return lived(*more, of=AGREED, **changes)


def as_name(id_):
    """An id in the name of a case, which has no capitals."""
    return "upper_" * (id_ != id_.lower()) + id_.lower().replace("-", "_")


CHANGED = {
    "later": agreed(a_2={"title": "NEW", "updated_at": PAST}),
    "later_self": agreed(a_1={"title": "NEW", "updated_at": PAST, "description": ..., "labels": ["z"], "dependencies": [dep("a-1", "a-6", "related")]}),
    "later_said": agreed(a_1={"updated_at": PAST, "comments": [*AGREED["a-1"]["comments"], spoken(30, "one more", "21T12")]}),
    "later_unsaid": agreed(a_1={"updated_at": PAST, "comments": AGREED["a-1"]["comments"][:1]}),
    "later_unsaid_most": agreed(a_6={"updated_at": PAST, "comments": ...}),  # it had the greatest number, which only the counter knows now
    "later_said_twice": agreed(a_1={"updated_at": PAST, "comments": [spoken(7, "taken", "21T12")]}),  # 7 is on a-2
    "new": agreed(issue("a-9", labels=["q"], dependencies=[dep("a-9", "a-6")], comments=[spoken(20, "free", "21T08", "a-9")])),
    "new_taken": agreed(issue("a-9", comments=[spoken(7, "taken", "21T08", "a-9")])),
    "new_far": agreed(issue("a-9", comments=[spoken(1000, "far", "21T08", "a-9")])),
    "new_wisp": agreed(issue("a-9", ephemeral=True)),
    "new_dangling": agreed(issue("a-9", dependencies=[dep("a-9", "a-404")])),
    "new_elsewhere": agreed(issue("a-9", dependencies=[dep("a-9", "external:x:y")])),
    "new_passed": agreed(issue("a-9", **PASSED)),
    "less": agreed(a_5=...),  # nobody has a link to it
    "less_said": agreed(a_6=...),  # which has the greatest number
    "less_linked": agreed(a_3=...),
    "less_tomb": agreed(a_4=...),
    "older": agreed(a_2={"title": "OLD", "updated_at": T}),
    "equal": agreed(a_2={"title": "OTHER"}),
    "equal_label": agreed(a_2={"labels": ["z"]}),
    "equal_link": agreed(a_2={"dependencies": [dep("a-2", "a-6")]}),
    "equal_said": agreed(a_2={"comments": []}),
    "path": agreed(a_1={"source_repo_path": "/v"}, a_2={"source_repo_path": "/v"}),
    "path_later": agreed(a_1={"updated_at": PAST, "source_repo_path": "/v"}, a_2={"updated_at": PAST, "source_repo_path": "/v"}),
    "same_moment": agreed(a_2={"updated_at": "2026-02-02T04:04:05.000+01:00"}),
    "later_passed": agreed(a_2={"updated_at": PAST, **PASSED}),
    "turned": jsonl(*reversed(AGREED.values())),
    "blanks": agreed().replace("\n", "\n \n\n"),
    "broken": agreed("{"), "line_twice": agreed(AGREED["a-2"]), "conflict": agreed("<<<<<<< HEAD"), "empty": ""}
for name, text in CHANGED.items():
    add(f"db_lived_agreed_{name}", stored("lived_agreed", text), "a-1", "hi", "--json", before=["@bundle"])
for name, id_ in (("later", "a-2"), ("less", "a-5"), ("less", "A-5"), ("less", "a-2"), ("new", "a-9"), ("new_wisp", "a-9"), ("less_tomb", "a-4"), ("later", "a-404")):
    add(f"db_lived_agreed_{name}_to_{as_name(id_)}", stored("lived_agreed", CHANGED[name]), id_, "hi", "--json", before=["@bundle"])
# With a flag `br` imports nothing. Then other bytes that say the same don't matter, and anything else does.
for name in ("later", "new", "less", "blanks", "turned", "same_moment"):
    for flag, word in (("--no-auto-import", "no_import"), ("--allow-stale", "stale"), ("--no-db", "no_db")):
        add(f"db_lived_agreed_{name}_{word}", stored("lived_agreed", CHANGED[name]), "a-1", "hi", "--json", flag, before=["@bundle"])
# Without a tombstone nobody sorts the lines, and with one that only the database has, `br` does.
add("db_clean_new_unsorted", stored("clean", jsonl(issue("a-3"), issue("a-1"), issue("a-2"))), "a-1", "hi", "--json", before=["@bundle"])
add("db_lived_agreed_less_tomb_turned", stored("lived_agreed", jsonl(*(row for row in reversed(AGREED.values()) if row["id"] != "a-4"))),
    "a-1", "hi", "--json", before=["@bundle"])
# A row of closings stays, whatever a later line says.
GATED = {row["id"]: row for row in map(json.loads, BYTES[DATABASES["bypassed"]["issues.jsonl"]].decode().splitlines())}
for name, row in (("as_is", GATED["a-2"]), ("other", GATED["a-2"] | {"bypass_reason": "new", "updated_at": PAST}),
                  ("gone", {key: value for key, value in GATED["a-2"].items() if not key.startswith("bypass")} | {"updated_at": PAST})):
    add(f"db_bypassed_{name}_later", stored("bypassed", jsonl(GATED["a-1"] | {"title": "NEW", "updated_at": PAST}, row)),
        "a-1", "hi", "--json", before=["@bundle"])

# A number that only a row without a line has, below which the counter stands; an id in capitals that only the database has; and
# one whose schema `br` hasn't checked.
add("db_lived_agreed_low_less_said", stored("lived_agreed_low", CHANGED["less_said"]), "a-1", "hi", "--json", before=["@bundle"])
for id_ in ("a-9", "A-9"):
    add(f"db_upper_new_to_{as_name(id_)}", stored("upper", jsonl(issue("a-1"), issue("a-9", title="NEW"))), id_, "hi", "--json", before=["@bundle"])
add("db_unchecked_other_file", stored("unchecked", OTHER), "a-1", "hi", "--json", before=["@bundle"])
add("db_unchecked_later", stored("unchecked", jsonl(
    json.loads(BYTES[DATABASES["unchecked"]["issues.jsonl"]]) | {"title": "NEW", "updated_at": PAST})), "a-1", "hi", "--json", before=["@bundle"])
# The counter stands far above each comment that is left. And a path that the database alone has isn't written.
for name in ("later", "new"):
    add(f"db_lived_agreed_high_{name}", stored("lived_agreed_high", CHANGED[name]), "a-1", "hi", "--json", before=["@bundle"])
add("db_path_new", stored("path", ONE + jsonl(issue("a-9"))), "a-1", "hi", "--json", before=["@bundle"])

# A database below version 13, of which `br` makes a new one, if the file has each of its issues.
for name in ("later", "later_said", "new", "new_dangling", "less", "less_tomb", "older", "equal", "equal_label", "equal_said", "path", "turned",
             "broken", "line_twice", "empty"):
    files = aged("lived_agreed", 12) | {"issues.jsonl": CHANGED[name]}
    add(f"db_aged_lived_{name}", bundle(**files), "a-1", "hi", "--json", before=["@bundle"])
    case(f"db_show_aged_lived_{name}", bundle(**files), ["@bundle", "show", "a-1", "a-2", "a-6", "--json"])
# A line whose `updated_at` lies before its `created_at`: an import raises it to that, and `br` compares here before it imports.
for name, created, updated in (("below", "2026-02-02T03:04:05Z", T), ("raised", "2026-03-02T03:04:05Z", "2026-02-02T03:04:05Z")):
    files = aged("lived_agreed", 12) | {"issues.jsonl": agreed(a_2={"created_at": created, "updated_at": updated})}
    add(f"db_aged_lived_date_{name}", bundle(**files), "a-1", "hi", "--json", before=["@bundle"])
    case(f"db_show_aged_lived_date_{name}", bundle(**files), ["@bundle", "show", "a-1", "a-2", "a-6", "--json"])
for name, text in (("own", None), ("tomb", agreed(a_2={"status": "tombstone", "deleted_at": "2026-01-20T00:00:00Z", "updated_at": T})),
                   ("later", CHANGED["later"]), ("less", CHANGED["less"])):  # a change of a-2 waits there
    files = aged("lived_dirty", 12) | ({} if text is None else {"issues.jsonl": text})
    add(f"db_aged_waiting_{name}", bundle(**files), "a-1", "hi", "--json", before=["@bundle"])
    case(f"db_show_aged_waiting_{name}", bundle(**files), ["@bundle", "show", "a-1", "--json"])
for flag, word in (("--no-auto-import", "no_import"), ("--allow-stale", "stale"), ("--no-db", "no_db")):
    add(f"db_aged_lived_{word}", bundle(**aged("lived_agreed", 12)), "a-1", "hi", "--json", flag, before=["@bundle"])
for kind in (kind for kind in DATABASES if kind.startswith("old_")):
    add(f"db_{kind}", stored(kind, None), "a-1", "hi", "--json", before=["@bundle"])
    case(f"db_show_{kind}", stored(kind, None), ["@bundle", "show", "a-1", "a-2", "--json"])
    case(f"db_list_{kind}", stored(kind, None), ["@bundle", *LIST, "--all"])
add("db_old_untracked_tombs", stored("old_untracked", jsonl(*(issue(id_, status="tombstone", deleted_at=T) for id_ in ("a-1", "a-2")), issue("a-3"))),
    "a-3", "hi", "--json", before=["@bundle"])  # nobody knows which of its changes wait, and a tombstone wins over each
# Where the old database goes, and what else is in the way of a new one.
for name, files in (("file", {".br_recovery": "x"}), ("folder", {".br_recovery/": "mode:755"}), ("folder_read", {".br_recovery/": "mode:555"}),
                    ("link", {".br_recovery": "link:elsewhere"}), ("wal_read", {"beads.db-wal": "mode:0:"})):
    thrice("setup", f"aged_recovery_{name}", aged("settled", 12) | files)
    case(f"setup_show_aged_recovery_{name}", bundle(**(aged("settled", 12) | files)), ["@bundle", "show", "a-1", "--json"])
for lock, path in LOCKS.items():
    for kind, data in (("folder", "mode:755"), ("none", "mode:0:")):
        case(f"setup_show_aged_{lock}_{kind}", bundle(**(aged("settled", 12) | {path + "/" * (kind == "folder"): data})),
             ["@bundle", "show", "a-1", "--json"])

# A row that the port can't say as a line, as it would read that as no issue: by its flag, and by its id alone.
for name, words in (("list", LIST), ("show", ["show", "a-2", "--json"]), ("ready", ["--json", "ready"])):
    case(f"db_{name}_passing_more", stored("passing", jsonl(issue("a-1"), issue("a-2"), issue("a-3"))), ["@bundle", *words])
for name, words in (("list", LIST), ("show", ["show", "a-wisp-2", "--json"]), ("ready", ["--json", "ready"])):
    case(f"db_{name}_passing_by_id_more", stored("passing_by_id", jsonl(issue("a-1"), issue("a-3"))), ["@bundle", *words])
# A comment that the database has twice, beside a newer line that has it once, twice and three times.
TWIN = json.loads(BYTES[DATABASES["twins"]["issues.jsonl"]])
for count, name in ((1, "once"), (2, "twice"), (3, "thrice")):
    text = jsonl({**TWIN, "updated_at": PAST, "comments": [{**TWIN["comments"][0], "id": 51 + at} for at in range(count)]})
    case(f"db_comments_twins_{name}", stored("twins", text), ["@bundle", "comments", "a-1", "--json"])
# A link into another project that only the database has: br keeps it, as it keeps the row.
for name, words in (("list", LIST), ("show", ["show", "a-1", "--json"]), ("ready", ["--json", "ready"]), ("comments", ["comments", "a-1", "--json"])):
    case(f"db_{name}_elsewhere_gone", stored("elsewhere", jsonl(issue("a-1"), issue("a-2"))), ["@bundle", *words])
# A row that no import stores, and a counter below the numbers that are there.
for kind in ("lived_passing", "lived_sequence_low"):
    for name, beside in (("own", stored(kind, None)), ("new", stored(kind, BESIDE["new"]))):
        case(f"db_list_{kind}_{name}", beside, ["@bundle", *LIST, "--all"])
        case(f"db_show_{kind}_{name}", beside, ["@bundle", "show", "a-1", "a-6", "--json"])
        case(f"db_ready_{kind}_{name}", beside, ["@bundle", "--json", "ready"])
        case(f"db_comments_{kind}_{name}", beside, ["@bundle", "comments", "a-1", "--json"])
    case(f"db_comments_{kind}_new_a_9", stored(kind, BESIDE["new"]), ["@bundle", "comments", "a-9", "--json"])
# Databases of older schemas without a file, and with one that lacks their issue.
for kind in ("version_0", "version_12", "version_0_dirty"):
    alone = bundle(**{path: data for path, data in DATABASES[kind].items() if path != "issues.jsonl"})
    for name, beside in (("no_file", alone), ("empty", stored(kind, "")), ("other", stored(kind, jsonl(issue("a-2"))))):
        case(f"db_list_{kind}_{name}", beside, ["@bundle", *LIST, "--all"])
        case(f"db_ready_{kind}_{name}", beside, ["@bundle", "--json", "ready"])
# The two files that guard a database, open to more people than the database itself: then `br` can't look for a merge, and so it
# imports nothing before a read. The numbers are the modes of the database, of the first and of the second, and `g` before one says
# that this file is of another group.
GUARDS = (MAIN, "beads.db-fsqlite-ns-gate", "beads.db-fsqlite-ns-use")


def guarded(kind, modes):
    return {path: ("group:mode:" + mode[1:] if mode[0] == "g" else "mode:" + mode) + ":" + DATABASES[kind][path]
            for path, mode in zip(GUARDS, modes.split("_"))}


for modes in ("600_600_600", "600_640_600", "600_604_600", "600_600_610", "600_600_601", "640_640_640", "640_644_600", "640_600_660", "604_640_600", "604_604_604",
              "644_644_644", "644_664_600", "644_600_654", "664_664_664", "664_600_666", "666_666_666", "666_600_677",
              "600_g600_600", "640_g640_600", "640_600_g640", "640_g600_600", "664_g664_600", "604_g604_604", "644_g644_644", "666_g666_g666",
              "g640_640_640", "g640_g640_g640"):
    case(f"db_list_lived_later_guards_{modes}", stored("lived", BESIDE["later"], **guarded("lived", modes)), ["@bundle", *LIST, "--all"])
LOOSE = guarded("lived", "600_600_644")
for name, words in (("show", ["show", *ROWS, "--json"]), ("ready", ["--json", "ready"]), ("blocked", ["--json", "blocked"]),
                    ("comments", ["comments", "a-1", "--json"]), ("search", ["search", "NEW", "--json"]), ("cycles", ["dep", "cycles", "--json"])):
    case(f"db_{name}_lived_later_loose", stored("lived", BESIDE["later"], **LOOSE), ["@bundle", *words])
for name in ("new", "less", "broken", "line_twice"):
    case(f"db_list_lived_{name}_loose", stored("lived", BESIDE[name], **LOOSE), ["@bundle", *LIST, "--all"])
for word, flag in (("no_import", "--no-auto-import"), ("stale", "--allow-stale"), ("no_db", "--no-db")):
    case(f"db_list_lived_later_loose_{word}", stored("lived", BESIDE["later"], **LOOSE), ["@bundle", *LIST, "--all", flag])
add("db_lived_later_loose", stored("lived", BESIDE["later"], **LOOSE), "a-1", "hi", "--json", before=["@bundle"])
# A database below schema version 13 `br` replaces before a read, and it needs the locks of a write for that, and the right to.
for kind, files in (("version_0", DATABASES["version_0"]), ("rich_aged_12", aged("rich", 12)), ("version_18", DATABASES["version_18"])):
    for name, more in {**{f"lock_{lock}_{how}": {"other": "", LOCKS[lock]: data} for lock in LOCKS for how, data in (("link", "link:other"), ("read", "mode:444:"))},
                       "read": {MAIN: "mode:444:" + files[MAIN]}, "loose": {path: mode + files[path] for path, mode in zip(GUARDS, ("mode:600:", "mode:600:", "mode:644:"))},
                       "open": {path: "mode:644:" + files[path] for path in GUARDS}}.items():
        case(f"db_list_{kind}_{name}", bundle(**files | more), ["@bundle", *LIST, "--all"])
        case(f"db_show_{kind}_{name}_too", bundle(**files | more), ["@bundle", "show", "a-1", "--json"])
        add(f"db_{kind}_{name}_write", bundle(**files | more), "a-1", "hi", "--json", before=["@bundle"])
for modes in ("600_640_600", "600_600_610", "640_640_640", "644_600_654", "666_666_666"):
    add(f"db_lived_agreed_later_guards_{modes}", stored("lived_agreed", newer(DATABASES["lived_agreed"]["issues.jsonl"]), **guarded("lived_agreed", modes)),
        "a-1", "hi", "--json", before=["@bundle"])
# An import keeps the path of a row also if it is empty, and gives one to a row that has none.
for kind, old in (("path_empty", ""), ("path_in_file", "/w"), ("clean", None)):
    for name, new in (("other", {"source_repo_path": "/v"}), ("none", {})):
        case(f"db_show_{kind}_later_{name}", stored(kind, jsonl(issue("a-1", updated_at=PAST, **new))), ["@bundle", "show", "a-1", "--json"])
# Of two links to one issue in a line, an import keeps the later one, and both if they are of two types.
case("db_show_lived_later_links", stored("lived", lived(a_1={"updated_at": PAST, "dependencies": [
    dep("a-1", "a-2", created_at=PAST, created_by="y"), dep("a-1", "a-2"), dep("a-1", "a-2", "related"), dep("a-1", "a-404")]})),
     ["@bundle", "show", "a-1", "a-2", "--json"])
# The table of who waits, which an import makes anew, and which br believes without one.
for kind in ("rich_waits", "rich_waits_more", "rich_waits_done", "rich_title", "rich_label", "rich_link", "rich_turned_parents"):
    lines = BYTES[DATABASES[kind]["issues.jsonl"]].decode().splitlines()
    for name, words in (("list", [*LIST, "--all"]), ("ready", ["--json", "ready"]), ("blocked", ["--json", "blocked"]), ("show", ["show", "a-2", "a-7", "--json"])):
        case(f"db_{name}_{kind}_moved", stored(kind, jsonl(*reversed(lines))), ["@bundle", *words])
# The hash by which an import finds an issue under another id: it covers these fields, and no others.
HASHED = json.loads(BYTES[DATABASES["hashed"]["issues.jsonl"]])
for name, change in {"same": {}, "labels": {"labels": ["q"], "due_at": T, "source_repo": "r", "updated_at": PAST, "estimated_minutes": 3},
                     **{key: {key: ...} for key in HASHED if key not in ("id", "title", "created_at", "updated_at")}, "title": {"title": "A-2"},
                     "status_open": {"status": "open"}, "priority_0": {"priority": 0}, "reference": {"external_ref": "r"}}.items():
    more = {key: value for key, value in {**HASHED, "id": "b-1", "updated_at": PAST, **change}.items() if value is not ...}
    case(f"db_show_hashed_{name}", stored("hashed", jsonl(HASHED, more)), ["@bundle", "show", "a-1", "--json"])  # its date says if b-1 is a-1
case("db_show_hashed_otherwise", stored("hashed_otherwise", jsonl(HASHED, {**HASHED, "id": "b-1", "updated_at": PAST})), ["@bundle", "show", "a-1", "--json"])



# ---- S14: update

def update(name, text, *words, before=()):
    case("update_" + name, text, [*before, "update", *words])


LATER = "2026-12-31T00:00:00Z"  # after NOW
PAIR = jsonl(issue("a-1"), issue("a-2"))
NOTED = jsonl(issue("a-1", notes="first"))
LONG = "word " * 40

# The status: known names in any case, the alias, a custom one, the two that `update` leaves to `close` and `delete`
update("status", ONE, "a-1", "--status", "in_progress", "--json")
update("status_same", ONE, "a-1", "--status", "open", "--json")
update("status_upper", ONE, "a-1", "--status", "IN_PROGRESS", "--json")
update("status_alias", ONE, "a-1", "--status", "inprogress", "--json")
update("status_each", jsonl(issue("a-1"), issue("a-2"), issue("a-3"), issue("a-4"), issue("a-5")), "a-1", "--status",
       "blocked", "--json")
for status in ("deferred", "draft", "pinned", "open"):
    update("status_" + status + "_from_progress", jsonl(issue("a-1", status="in_progress")), "a-1", "--status", status,
           "--json")
update("status_custom", ONE, "a-1", "--status", "review", "--json")
update("status_custom_upper", ONE, "a-1", "--status", "Review", "--json")
update("status_custom_50", ONE, "a-1", "--status", "r" * 50, "--json")
update("status_custom_51", ONE, "a-1", "--status", "r" * 51, "--json")
update("status_empty", ONE, "a-1", "--status", "", "--json")
update("status_spaced", ONE, "a-1", "--status", " open", "--json")
update("status_colon", ONE, "a-1", "--status", "a:b", "--json")
update("status_wide", ONE, "a-1", "--status", "\u00c9TAT", "--json")
update("status_wide_51", ONE, "a-1", "--status", "\u00e9" * 26, "--json")
update("status_tab", ONE, "a-1", "--status", "a\tb", "--json")
for word in ("done", "Done", "complete", "resolved"):
    update("status_" + word.lower() + ("_upper" if word[0].isupper() else ""), ONE, "a-1", "--status", word, "--json")
update("status_done_in_file", jsonl(issue("a-1", status="done", closed_at=T)), "a-1", "--title", "t", "--json")
update("status_done_reopen", jsonl(issue("a-1", status="done", closed_at=T)), "a-1", "--status", "open", "--json")
update("status_closed", ONE, "a-1", "--status", "closed", "--json")
update("status_closed_upper", ONE, "a-1", "--status", "Closed", "--json")
update("status_tombstone", ONE, "a-1", "--status", "tombstone", "--json")
update("status_closed_missing", ONE, "a-9", "--status", "closed", "--json")
# Reopening: the close fields go, also the reason and the session
CLOSED = jsonl(issue("a-1", status="closed", closed_at=T, close_reason="done", closed_by_session="s1"))
update("reopen", CLOSED, "a-1", "--status", "open", "--json")
update("reopen_progress", CLOSED, "a-1", "--status", "in_progress", "--json")
update("closed_title", CLOSED, "a-1", "--title", "new", "--json")
# A record that `br` reads but that its validator refuses after any change
update("open_with_closed_at", jsonl(issue("a-1", closed_at=T)), "a-1", "--title", "new", "--json")
update("open_with_closed_at_reopened", jsonl(issue("a-1", closed_at=T)), "a-1", "--status", "open", "--json")
update("created_later", jsonl(issue("a-1", created_at=LATER, updated_at=LATER)), "a-1", "--title", "new", "--json")
update("created_later_nothing", jsonl(issue("a-1", created_at=LATER, updated_at=LATER)), "a-1", "--json")
update("priority_9_in_file", jsonl(issue("a-1", priority=9)), "a-1", "--title", "new", "--json")
update("assignee_201_in_file", jsonl(issue("a-1", assignee="x" * 201)), "a-1", "--title", "new", "--json")
# Each rule of the validator, on a record that the file brings
for name, row in (("title_501", issue("a-1", title="t" * 501)), ("title_blank", issue("a-1", title=" ")),
                  ("status_51", issue("a-1", status="s" * 51)), ("type_51", issue("a-1", issue_type="k" * 51)),
                  ("estimate_minus", issue("a-1", estimated_minutes=-1)),
                  ("estimate_525961", issue("a-1", estimated_minutes=525961)),
                  ("estimate_525960", issue("a-1", estimated_minutes=525960)),
                  ("nul_description", issue("a-1", description="a\u0000b")), ("nul_notes", issue("a-1", notes="\u0000")),
                  ("owner_201", issue("a-1", owner="o" * 201)), ("created_by_201", issue("a-1", created_by="c" * 201)),
                  ("source_system_201", issue("a-1", source_system="s" * 201)),
                  ("external_ref_201", issue("a-1", external_ref="e" * 201)),
                  ("external_ref_space", issue("a-1", external_ref="a b")),
                  ("external_ref_wide_space", issue("a-1", external_ref="a\u00a0b")),
                  ("labels_65", issue("a-1", labels=[f"l{n}" for n in range(65)])),
                  ("labels_64", issue("a-1", labels=[f"l{n}" for n in range(64)])),
                  ("label_spaced", issue("a-1", labels=["a b"])),
                  ("closed_without_date", issue("a-1", status="closed")),
                  ("closed_before_created", issue("a-1", status="closed", closed_at="2026-01-01T00:00:00Z")),
                  ("id_upper", issue("A-1")), ("id_upper_hash", issue("a-B")), ("id_underscore", issue("a_b-1")),
                  ("id_child", issue("a-1.2")), ("id_child_word", issue("a-1.x")), ("id_two_dashes", issue("a-1-2")),
                  ("id_prefix_65", issue("p" * 65 + "-1")), ("id_prefix_64", issue("p" * 64 + "-1")),
                  ("id_hash_41", issue("a-" + "h" * 41)), ("id_hash_40", issue("a-" + "h" * 40)),
                  ("id_child_big", issue("a-1.4294967296")), ("id_long", issue("p" * 64 + "-" + "h" * 40 + ".1")),
                  ("id_hash_mark", issue("a#b-1")), ("id_no_dash", issue("a1"))):
    update("valid_" + name, jsonl(row), row["id"], "--title", "new", "--json")

# The title
update("title", ONE, "a-1", "--title", "new title", "--json")
update("title_same", ONE, "a-1", "--title", "A-1", "--json")
update("title_empty", ONE, "a-1", "--title", "", "--json")
update("title_blank", ONE, "a-1", "--title", " \t", "--json")
update("title_500", ONE, "a-1", "--title", "t" * 500, "--json")
update("title_501", ONE, "a-1", "--title", "t" * 501, "--json")
update("title_wide_500", ONE, "a-1", "--title", "\u00e9" * 500, "--json")
update("title_wide_501", ONE, "a-1", "--title", "\u00e9" * 501, "--json")
update("title_nul", ONE, "a-1", "--title", "a\u0001b", "--json")
update("title_spaced", ONE, "a-1", "--title", "  pad  ", "--json")

# The priority
for name, value in (("0", "0"), ("4", "4"), ("p1", "p1"), ("p3_upper", "P3"), ("spaced", " 2 "), ("plus", "+2"),
                    ("minus_zero", "-0"), ("zeros", "002"), ("5", "5"), ("minus", "-1"), ("word", "high"), ("empty", ""),
                    ("pp", "PP1"), ("big", "99999999999")):
    update("priority_" + name, ONE, "a-1", "--priority", value, "--json")
update("priority_same", ONE, "a-1", "--priority", "2", "--json")
update("priority_same_only", ONE, "a-1", "-p", "2", "--json")

# The assignee and the owner
update("assignee", ONE, "a-1", "--assignee", "bob", "--json")
update("assignee_clear", jsonl(issue("a-1", assignee="bob")), "a-1", "--assignee", "", "--json")
update("assignee_blank", ONE, "a-1", "--assignee", " ", "--json")
update("assignee_200", ONE, "a-1", "--assignee", "x" * 200, "--json")
update("assignee_201", ONE, "a-1", "--assignee", "x" * 201, "--json")
update("owner", ONE, "a-1", "--owner", "ann", "--json")
update("owner_clear", jsonl(issue("a-1", owner="ann")), "a-1", "--owner", "", "--json")

# --claim: the actor, an issue of someone else, of the actor, closed, deferred, blocked, an epic held by its children
update("claim", ONE, "a-1", "--claim", "--json")
update("claim_actor", ONE, "a-1", "--claim", "--actor", "bob", "--json")
update("claim_user", ONE, "a-1", "--claim", "--json", before=["@USER=u1"])
update("claim_taken", jsonl(issue("a-1", assignee="ann")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_own", jsonl(issue("a-1", assignee="bob")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_own_spaced", jsonl(issue("a-1", assignee=" bob ")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_blank_assignee", jsonl(issue("a-1", assignee=" ")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_closed", CLOSED, "a-1", "--claim", "--json")
update("claim_deferred", jsonl(issue("a-1", status="deferred")), "a-1", "--claim", "--json")
update("claim_defer_later", jsonl(issue("a-1", defer_until=LATER)), "a-1", "--claim", "--json")
update("claim_defer_past", jsonl(issue("a-1", defer_until=T)), "a-1", "--claim", "--json")
update("claim_in_progress", jsonl(issue("a-1", status="in_progress")), "a-1", "--claim", "--json")
BLOCKED_ONE = jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2"))
update("claim_blocked", BLOCKED_ONE, "a-1", "--claim", "--json")
update("claim_blocked_force", BLOCKED_ONE, "a-1", "--claim", "--force", "--json")
update("progress_blocked", BLOCKED_ONE, "a-1", "--status", "in_progress", "--json")
update("progress_blocked_upper", BLOCKED_ONE, "a-1", "--status", "In_Progress", "--json")
update("progress_blocked_alias", BLOCKED_ONE, "a-1", "--status", "inprogress", "--json")
update("open_blocked", BLOCKED_ONE, "a-1", "--status", "open", "--json")
update("claim_blocker_closed", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]),
                                     issue("a-2", status="closed", closed_at=T)), "a-1", "--claim", "--json")
update("claim_related", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "related")]), issue("a-2")), "a-1", "--claim",
       "--json")
update("claim_epic_children", jsonl(issue("a-1", issue_type="epic"),
                                    issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")])), "a-1", "--claim",
       "--json")
update("claim_child_of_blocked", jsonl(issue("a-1", issue_type="epic", dependencies=[dep("a-1", "a-3")]), issue("a-3"),
                                       issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child")])), "a-2", "--claim",
       "--json")
# Edges: a deferral that ends now, a blocker whose status ends like a mark that start leaves out, a template blocker, a
# blocker with its own blocker, a pinned issue, a done one
NOW_AT = "2026-09-21T14:13:20Z"
update("claim_defer_now", jsonl(issue("a-1", defer_until=NOW_AT)), "a-1", "--claim", "--json")
update("claim_defer_just_after", jsonl(issue("a-1", defer_until="2026-09-21T14:13:20.000000001Z")), "a-1", "--claim", "--json")
for status in ("child-open", "parent-blocked", "x-child-open", "child-opened"):
    update("claim_blocker_status_" + status.replace("-", "_"), jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]),
                                                                     issue("a-2", status=status)), "a-1", "--claim", "--json")
update("claim_blocker_template", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", is_template=True)),
       "a-1", "--claim", "--json")
update("claim_blocker_deferred", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", status="deferred")),
       "a-1", "--claim", "--json")
update("claim_blocker_missing", jsonl(issue("a-1", dependencies=[dep("a-1", "a-9")])), "a-1", "--claim", "--json")
for kind in ("conditional-blocks", "waits-for", "parent-child", "discovered-from"):
    update("claim_link_" + kind.replace("-", "_"), jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", kind)]), issue("a-2")),
           "a-1", "--claim", "--json")
update("claim_blocked_two", jsonl(issue("a-1", dependencies=[dep("a-1", "a-3"), dep("a-1", "a-2")]), issue("a-2"),
                                  issue("a-3")), "a-1", "--claim")
update("claim_pinned", jsonl(issue("a-1", status="pinned")), "a-1", "--claim", "--json")
update("claim_done", jsonl(issue("a-1", status="done", closed_at=T)), "a-1", "--claim", "--json")
update("claim_tombstone", jsonl(issue("a-1", status="tombstone", deleted_at=T)), "a-1", "--claim", "--json")
update("claim_and_assignee", ONE, "a-1", "--claim", "--assignee", "ann", "--json")
update("claim_and_status", ONE, "a-1", "--claim", "--status", "open", "--json")

# Text fields and the guard against overwriting
update("description", ONE, "a-1", "--description", "said", "--json")
update("body", ONE, "a-1", "--body", "said", "--json")
update("description_shrink", jsonl(issue("a-1", description=LONG)), "a-1", "--description", "short", "--json")
update("description_shrink_force", jsonl(issue("a-1", description=LONG)), "a-1", "--description", "short", "--force",
       "--json")
update("description_clear", jsonl(issue("a-1", description="some")), "a-1", "--description", "", "--json")
update("description_clear_force", jsonl(issue("a-1", description="some")), "a-1", "--description", "", "--force",
       "--json")
update("description_half", jsonl(issue("a-1", description="abcd")), "a-1", "--description", "xy", "--json")
update("description_under_half", jsonl(issue("a-1", description="abcde")), "a-1", "--description", "xy", "--json")
update("description_wide_half", jsonl(issue("a-1", description="abcd")), "a-1", "--description", "\u00e9\u00e9",
       "--json")
update("description_rewrite", jsonl(issue("a-1", description="one two three")), "a-1", "--description",
       "four five six", "--json")
update("description_same", jsonl(issue("a-1", description="some")), "a-1", "--description", "some", "--json")
update("description_file", bundle(**{"issues.jsonl": ONE, "d.txt": "from a file\n"}), "a-1", "--description-file",
       ".beads/d.txt", "--json", before=["@bundle"])
update("description_stdin", ONE, "a-1", "--description-file", "-", "--json")
update("description_both", ONE, "a-1", "--description", "x", "--description-file", "-", "--json")
update("description_file_missing", ONE, "a-1", "--description-file", "nowhere.txt", "--json")
update("notes", ONE, "a-1", "--notes", "noted", "--json")
update("notes_shrink", jsonl(issue("a-1", notes=LONG)), "a-1", "--notes", "x", "--json")

# --append-notes
update("append", ONE, "a-1", "--append-notes", "more", "--json")
update("append_to", NOTED, "a-1", "--append-notes", "more", "--json")
update("append_after_newline", jsonl(issue("a-1", notes="first\n")), "a-1", "--append-notes", "more", "--json")
update("append_again", jsonl(issue("a-1", notes="first\nmore")), "a-1", "--append-notes", "more", "--json")
update("append_suffix_only", jsonl(issue("a-1", notes="firstmore")), "a-1", "--append-notes", "more", "--json")
update("append_whole", jsonl(issue("a-1", notes="more")), "a-1", "--append-notes", "more", "--json")
update("append_two", NOTED, "a-1", "--append-notes", "x", "--append-notes", "y", "--json")
update("append_empty", NOTED, "a-1", "--append-notes", "", "--json")
update("append_blank", NOTED, "a-1", "--append-notes", " ", "--json")
update("append_wide", jsonl(issue("a-1", notes="\u00e9")), "a-1", "--append-notes", "\u00e9\u00e9", "--json")
update("append_and_notes", NOTED, "a-1", "--notes", "new", "--append-notes", "more", "--json")
update("append_again_and_title", jsonl(issue("a-1", notes="more")), "a-1", "--append-notes", "more", "--title", "t",
       "--json")

# --if-unchanged
update("if_unchanged", ONE, "a-1", "--title", "t", "--if-unchanged", T, "--json")
update("if_unchanged_other", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02T03:04:06Z", "--json")
update("if_unchanged_offset", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02T04:04:05+01:00", "--json")
# 12-26: an offset of 24 hours, which would name a-1's own time (a wrong spec that let 24 through, offset_24, passed every case: the
# file's dates have had their own reader since slice 27, and this one is the options')
update("if_unchanged_offset_24", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-03T03:04:05+24:00", "--json")
update("if_unchanged_fraction", jsonl(issue("a-1", updated_at="2026-01-02T03:04:05.123456789Z")), "a-1", "--title", "t",
       "--if-unchanged", "2026-01-02T03:04:05.123456789Z", "--json")
update("if_unchanged_bad", ONE, "a-1", "--title", "t", "--if-unchanged", "yesterday", "--json")
update("if_unchanged_empty", ONE, "a-1", "--title", "t", "--if-unchanged", " ", "--json")
update("if_unchanged_two", PAIR, "a-1", "a-2", "--title", "t", "--if-unchanged", T, "--json")
update("if_unchanged_nothing", ONE, "a-1", "--if-unchanged", "2026-01-02T03:04:06Z", "--json")

# --transition-comment
update("transition_comment", ONE, "a-1", "--status", "in_progress", "--transition-comment", "starting", "--json")
update("transition_comment_same", ONE, "a-1", "--status", "open", "--transition-comment", "again", "--json")
update("transition_comment_alone", ONE, "a-1", "--transition-comment", "why", "--json")
update("transition_comment_blank", ONE, "a-1", "--status", "in_progress", "--transition-comment", " ", "--json")
update("transition_comment_claim", ONE, "a-1", "--claim", "--transition-comment", "mine", "--json")

# Ids: several, one missing, twice, none (the last touched), a tombstone, a wisp
update("two", PAIR, "a-1", "a-2", "--status", "in_progress", "--json")
update("two_reversed", PAIR, "a-2", "a-1", "--status", "in_progress", "--json")
update("two_one_missing", PAIR, "a-1", "a-9", "--status", "in_progress", "--json")
update("twice", PAIR, "a-1", "a-1", "--status", "in_progress", "--json")
update("missing", ONE, "a-9", "--status", "in_progress", "--json")
update("partial_id", jsonl(issue("a-1abc")), "1abc", "--status", "in_progress", "--json")
update("no_id_touched", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\nme\n"}), "--status", "in_progress", "--json", before=["@bundle"])
update("no_id_touched_mine", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\nunknown\n"}), "--status", "in_progress", "--json", before=["@bundle"])
update("no_id_file_not_utf8_behind", bundle(**{"issues.jsonl": PAIR, "last-touched": "hex:" + b"a-2\nunknown\n\xff".hex()}), "-s", "blocked", before=["@bundle"])
update("no_id_untouched", ONE, "--status", "in_progress", "--json")
update("tombstone", jsonl(issue("a-1", status="tombstone", deleted_at=T)), "a-1", "--title", "t", "--json")
update("tombstone_nothing", jsonl(issue("a-1", status="tombstone", deleted_at=T)), "a-1", "--json")
update("wisp", jsonl(issue("a-1", ephemeral=True)), "a-1", "--title", "t", "--json")
update("nothing", ONE, "a-1", "--json")

# The answer without --json, and quiet
update("human", ONE, "a-1", "--status", "in_progress", "--title", "t")
update("human_nothing", ONE, "a-1")
update("human_append", NOTED, "a-1", "--append-notes", "more")
update("human_two", PAIR, "a-1", "a-2", "--priority", "1")
update("human_controls", jsonl(issue("a-1", title="a\u001bb\tc\u0085d\u007fe")), "a-1", "--priority", "1")
update("human_status_control", ONE, "a-1", "--status", "x\u0007y")
update("human_assignee_control", ONE, "a-1", "--assignee", "b\u001bob", "--owner", "o\nwn")
update("human_title_new", ONE, "a-1", "--title", "new\u001b")
update("human_append_lines", jsonl(issue("a-1", notes="a\r\nb\n\nc")), "a-1", "--append-notes", "d\r")
update("human_append_again", jsonl(issue("a-1", notes="x\nmore")), "a-1", "--append-notes", "more")
update("human_append_one_line", ONE, "a-1", "--append-notes", "only")
update("human_owner_cleared", jsonl(issue("a-1", owner="ann", assignee="bob")), "a-1", "--owner", "", "--assignee", "")
update("human_same_status", ONE, "a-1", "--status", "open", "--priority", "2")
update("quiet", ONE, "a-1", "--status", "in_progress", "-q")
update("quiet_json", ONE, "a-1", "--status", "in_progress", "-q", "--json")

# The line in its place, the others as they were, the history, last-touched
update("among_others", jsonl(issue("a-1"), issue("a-2", description="kept"), issue("a-3")), "a-2", "--notes", "n",
       "--json")
update("with_comments", jsonl(issue("a-1", comments=[comment("a-1")])), "a-1", "--title", "t", "--json")
update("no_db", ONE, "a-1", "--title", "t", "--json", "--no-db")
update("no_db_others", jsonl(issue("a-3"), issue("a-1"), issue("a-2", status="Open", issue_type="Bug")), "a-1", "--title",
       "t", "--json", "--no-db")
update("no_db_wisp", jsonl(issue("a-1"), issue("a-2", ephemeral=True)), "a-1", "--title", "t", "--json", "--no-db")
update("no_db_nothing", jsonl(issue("a-3"), issue("a-1")), "a-1", "--json", "--no-db")
# Several ids, with what each gets of its own
SAID = jsonl(issue("a-1", comments=[comment("a-1", id=4)]), issue("a-2"), issue("a-3", comments=[comment("a-3", id=7, text="last")]))
update("two_comments", SAID, "a-2", "a-1", "--status", "in_progress", "--transition-comment", "both", "--json")
update("two_append", jsonl(issue("a-1", notes="x"), issue("a-2", notes="y\nmore")), "a-1", "a-2", "--append-notes", "more", "--json")
update("two_append_human", jsonl(issue("a-1", notes="x"), issue("a-2", notes="y\nmore")), "a-1", "a-2", "--append-notes", "more")
update("two_append_again", jsonl(issue("a-1", notes="more"), issue("a-2", notes="more")), "a-1", "a-2", "--append-notes", "more", "--json")
update("two_one_closed_claim", jsonl(issue("a-1"), issue("a-2", status="closed", closed_at=T)), "a-1", "a-2", "--claim", "--json")
update("two_one_shrinks", jsonl(issue("a-1"), issue("a-2", notes=LONG)), "a-1", "a-2", "--notes", "x", "--json")
update("two_blocker_and_blocked", BLOCKED_ONE, "a-2", "a-1", "--claim", "--json")
update("two_nothing", PAIR, "a-2", "a-1", "--json")
update("two_human_nothing", PAIR, "a-2", "a-1")
update("two_transition_one_same", jsonl(issue("a-1"), issue("a-2", status="blocked")), "a-1", "a-2", "--status", "blocked",
       "--transition-comment", "why", "--json")
update("upper_id", ONE, "A-1", "--priority", "1", "--json")
update("spaced_id", ONE, " a-1 ", "--priority", "1", "--json")
update("empty_id", ONE, "", "--priority", "1", "--json")
update("twice_nothing", PAIR, "a-1", "a-1", "--json")
update("twice_upper", PAIR, "a-1", "A-1", "--priority", "1", "--json")
update("tombstone_beside", jsonl(issue("a-1"), issue("a-2", status="tombstone", deleted_at=T)), "a-1", "--priority", "1", "--json")
update("tombstone_and_nothing", jsonl(issue("a-1"), issue("a-2", status="tombstone", deleted_at=T)), "a-1", "a-2", "--json")
# Comments that come with a change of status, beside others
for name, words in (("spaced", "  padded \n"), ("nul", None), ("wide_blank", "\u00a0"), ("long", "w" * 3000), ("lines", "a\r\nb")):
    if words is not None:
        update("transition_comment_" + name, SAID, "a-1", "--status", "blocked", "--transition-comment", words, "--json")
update("transition_comment_custom", ONE, "a-1", "--status", "review", "--transition-comment", "c", "--json", "--actor", "bob")
update("transition_comment_actor_spaced", ONE, "a-1", "--status", "review", "--transition-comment", "c", "--json", "--actor", " bob ")
update("transition_comment_empty", ONE, "a-1", "--status", "review", "--transition-comment", "", "--json")
update("transition_comment_claimed", jsonl(issue("a-1", status="in_progress")), "a-1", "--claim", "--transition-comment", "c", "--json")
update("transition_comment_human", ONE, "a-1", "--status", "review", "--transition-comment", "c")
update("transition_comment_tie", jsonl(issue("a-1", comments=[comment("a-1", created_at=NOW_AT, author="zed", text="z")])), "a-1",
       "--status", "blocked", "--transition-comment", "a", "--json", "--actor", "amy")
# Reopening what was closed past a policy: the database keeps that apart, and drops it
PASSED = jsonl(issue("a-1", status="closed", closed_at=T, close_reason="r", bypassed_policy=True, bypass_reason="b", policy_gates_fired=["g"]))
update("reopen_bypassed", PASSED, "a-1", "--status", "open", "--json")
update("bypassed_title", PASSED, "a-1", "--title", "t", "--json")
OPEN_PASSED = jsonl(issue("a-1", bypassed_policy=True, bypass_reason="b", policy_gates_fired=["g"], close_reason="r", closed_by_session="s"))
update("open_bypassed_status", OPEN_PASSED, "a-1", "--status", "blocked", "--json")
update("open_bypassed_title", OPEN_PASSED, "a-1", "--title", "t", "--json")
update("open_bypassed_same", OPEN_PASSED, "a-1", "--status", "open", "--json")
update("done_claim_other_case", jsonl(issue("a-1", status="In_Progress", assignee="Bob")), "a-1", "--claim", "--actor", "bob", "--json")
# Everything at once
update("all", SAID, "a-1", "--title", "t", "--description", "d", "--notes", "n", "--priority", "0", "--assignee", "x", "--owner", "y",
       "--status", "blocked", "--transition-comment", "c", "--if-unchanged", T, "--force", "--json")
update("all_human", SAID, "a-1", "--title", "t", "--description", "d", "--append-notes", "n", "--priority", "0", "--assignee", "x",
       "--owner", "y", "--status", "blocked", "--transition-comment", "c")
update("claim_all", SAID, "a-1", "--claim", "--append-notes", "n", "--priority", "1", "--transition-comment", "c")
update("nothing_force", ONE, "a-1", "--force", "--json")
update("nothing_same_priority", ONE, "a-1", "--priority", "2", "--transition-comment", "c", "--json")
update("owner_blank", ONE, "a-1", "--owner", " ", "--json")
update("owner_200", ONE, "a-1", "--owner", "\u00e9" * 200, "--json")
update("owner_201", ONE, "a-1", "--owner", "\u00e9" * 201, "--json")
update("description_newlines", ONE, "a-1", "--description", "a\nb\r\n", "--json")
update("notes_clear", NOTED, "a-1", "--notes", "", "--json")
update("notes_clear_force", NOTED, "a-1", "--notes", "", "--force", "--json")
update("shrink_human", jsonl(issue("a-1", description=LONG)), "a-1", "--description", "short")
update("if_unchanged_spaced", ONE, "a-1", "--title", "t", "--if-unchanged", f" {T} ", "--json")
update("if_unchanged_small", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02t03:04:05z", "--json")
update("if_unchanged_space_inside", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02 03:04:05Z", "--json")
update("if_unchanged_digits", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02T03:04:05.0000000001Z", "--json")
update("if_unchanged_leap", ONE, "a-1", "--title", "t", "--if-unchanged", "2016-12-31T23:59:60Z", "--json")
update("if_unchanged_claim", ONE, "a-1", "--claim", "--if-unchanged", T, "--json")
update("if_unchanged_before_created", jsonl(issue("a-1", updated_at="2026-01-01T00:00:00Z")), "a-1", "--title", "t", "--if-unchanged",
       "2026-01-01T00:00:00Z", "--json")
update("if_unchanged_created", jsonl(issue("a-1", updated_at="2026-01-01T00:00:00Z")), "a-1", "--title", "t", "--if-unchanged", T, "--json")
update("if_unchanged_twice_one", ONE, "a-1", "a-1", "--title", "t", "--if-unchanged", T, "--json")

# The command line: S1.12 to S1.18 on update's options
for name, words in (("status_attached", ["--status=blocked"]), ("status_short", ["-s", "blocked"]), ("status_short_attached", ["-sblocked"]),
                    ("priority_short_attached", ["-p1"]), ("priority_minus", ["--priority", "-1"]), ("priority_minus_attached", ["--priority=-1"]),
                    ("description_short", ["-d", "- item"]), ("description_dashes", ["--description", "--title"]), ("body_attached", ["--body=x"]),
                    ("notes_dash", ["--notes", "-x"]), ("append_dash", ["--append-notes", "- one", "--append-notes=- two"]),
                    ("title_dash", ["--title", "-x"]), ("title_dash_attached", ["--title=-x"]), ("title_twice", ["--title", "a", "--title", "b"]),
                    ("status_twice", ["-s", "open", "--status", "blocked"]), ("claim_value", ["--claim=true"]), ("claim_twice", ["--claim", "--claim"]),
                    ("status_no_value", ["--status"]), ("status_empty_attached", ["--status="]), ("unknown", ["--statuz", "open"]),
                    ("prefix", ["--stat", "open"]), ("description_and_body", ["--description", "a", "--body", "b"]),
                    ("file_and_description", ["--description-file", "-", "-d", "a"]), ("force_alone", ["--force"]), ("acceptance_and_add",
                    ["--acceptance-criteria", "a", "--add-acceptance", "b"]), ("transition_dash", ["-s", "blocked", "--transition-comment", "-c"]),
                    ("assignee_dash", ["--assignee", "-x"]), ("bundle_short", ["-qs", "blocked"])):
    update("cli_" + name, ONE, "a-1", *words, "--json")
update("cli_first", ONE, "--status", "blocked", "a-1", "--json")
update("cli_between", PAIR, "a-1", "--status", "blocked", "a-2", "--json")
update("cli_dashes", ONE, "--status", "blocked", "--json", "--", "a-1")
update("cli_json_first", ONE, "a-1", "-s", "blocked", before=["--json"])
case("update_cli_global_first", ONE, ["--json", "--actor", "bob", "update", "a-1", "--claim"])
update("cli_robot", ONE, "a-1", "-s", "blocked", "--robot")
update("cli_format_json", ONE, "a-1", "-s", "blocked", "--format", "json")
update("cli_no_color", ONE, "a-1", "-s", "blocked", "--no-color", "-v")
update("cli_help", ONE, "--help")
update("cli_nothing", ONE)
# Options one at a time, each on an issue where br does something. DISC-024 has those that the port doesn't take yet
for name, value in (("design", "d"), ("acceptance-criteria", "- [ ] a"), ("acceptance", "- [ ] a"), ("prerequisites", "p"),
                    ("check-acceptance", "1"), ("uncheck-acceptance", "1"), ("add-acceptance", "new"), ("type", "bug"), ("due", "2027-01-01"),
                    ("defer", "2027-01-01"), ("estimate", "30"), ("add-label", "l"), ("remove-label", "l"), ("set-labels", "l,m"), ("labels", "l"),
                    ("parent", "a-2"), ("external-ref", "x-1"), ("source-repo", "r"), ("source-repo-path", "p"), ("agent-context", "{}"),
                    ("session", "s")):
    update("option_" + name.replace("-", "_"), jsonl(issue("a-1", acceptance_criteria="- [ ] one\n- [x] two", labels=["l"]), issue("a-2")),
           "a-1", "--" + name, value, "--json")
update("option_t", ONE, "a-1", "-t", "bug", "--json")
# Who does it: these reach the database's events alone
update("attribution", ONE, "a-1", "-s", "blocked", "--agent-name", "n", "--harness", "h", "--model", "m", "--json")
update("attribution_env", ONE, "a-1", "-s", "blocked", "--json", before=["@BR_AGENT_NAME=n", "@BR_HARNESS=h", "@BR_MODEL=m"])
update("attribution_empty", ONE, "a-1", "-s", "blocked", "--agent-name", "", "--json")
# How it is shown
update("env_json", ONE, "a-1", "-s", "blocked", before=["@BR_OUTPUT_FORMAT=json"])
update("env_toon", ONE, "a-1", "-s", "blocked", before=["@BR_OUTPUT_FORMAT=toon"])
update("tty", ONE, "a-1", "-s", "blocked", before=["@tty"])
update("tty_plain", ONE, "a-1", "-s", "blocked", before=["@tty", "@TERM=dumb"])
update("tty_json", ONE, "a-1", "-s", "blocked", "--json", before=["@tty"])
# The actor of --claim and of a comment, and claims that not even the same one may repeat
update("claim_config", configured("actor: zed\n"), "a-1", "--claim", "--json", before=["@bundle"])
update("claim_bd_actor", ONE, "a-1", "--claim", "--json", before=["@BD_ACTOR=ann", "@USER=u1"])
update("claim_actor_spaced", ONE, "a-1", "--claim", "--actor", " bob ", "--json")
update("claim_actor_empty", ONE, "a-1", "--claim", "--actor", "", "--json")
update("claim_actor_200", ONE, "a-1", "--claim", "--actor", "x" * 200, "--json")
update("claim_actor_201", ONE, "a-1", "--claim", "--actor", "x" * 201, "--json")
update("claim_actor_wide", ONE, "a-1", "--claim", "--actor", "\u00e9" * 150, "--json")
MINE = jsonl(issue("a-1", assignee="bob"))
for name, config in (("dash", "claim-exclusive: true\n"), ("dot", "claim.exclusive: true\n"), ("nested", "claim:\n  exclusive: true\n"),
                     ("off", "claim-exclusive: false\n"), ("one", "claim-exclusive: 1\n"), ("under", "claim_exclusive: true\n"),
                     ("text", "claim-exclusive: \"yes\"\n")):
    update("exclusive_" + name, configured(config, **{"issues.jsonl": MINE}), "a-1", "--claim", "--actor", "bob", "--json", before=["@bundle"])
update("exclusive_free", configured("claim-exclusive: true\n"), "a-1", "--claim", "--json", before=["@bundle"])
update("exclusive_no_claim", configured("claim-exclusive: true\n"), "a-1", "-s", "blocked", "--json", before=["@bundle"])
update("exclusive_env", MINE, "a-1", "--claim", "--actor", "bob", "--json", before=["@BD_CLAIM_EXCLUSIVE=true"])
# The folder: what stands beside the file, as for a comment
update("policy", configured("", **{"policy.yaml": "workflow:\n  statuses: [open, in_progress]\n"}), "a-1", "-s", "in_progress", "--json", before=["@bundle"])
update("policy_strict", configured("", **{"policy.yaml": "workflow:\n  statuses: [open]\n  strict: true\n"}), "a-1", "-s", "review", "--json", before=["@bundle"])
update("policy_broken", configured("", **{"policy.yaml": "a: b: c\n"}), "a-1", "-s", "review", "--json", before=["@bundle"])
update("inherited", configured("inherited_context:\n  - x\n"), "a-1", "-s", "in_progress", "--json", before=["@bundle"])
update("no_auto_flush", ONE, "a-1", "-s", "blocked", "--json", "--no-auto-flush")
update("lock_timeout", ONE, "a-1", "-s", "blocked", "--json", "--lock-timeout", "5")
update("below", configured(""), "a-1", "-s", "blocked", "--json", before=["@bundle", "@in=sub"])
update("below_file", configured("", root={"sub/d.txt": "from below\n"}), "a-1", "--description-file", "d.txt", "--json", before=["@bundle", "@in=sub"])
update("no_file", bundle(), "a-1", "-s", "blocked", "--json", before=["@bundle"])
update("empty_file", "", "a-1", "-s", "blocked", "--json")
for kind, text in (("clean", ONE), ("dirty", ONE), ("newer", FILE), ("kept", FILE)):
    update("db_" + kind, stored(kind, text), "a-1", "-s", "blocked", "--json", before=["@bundle"])
update("db_other_file", stored("clean", OTHER), "a-1", "-s", "blocked", "--json", before=["@bundle"])
for word in ("no_auto_import", "allow_stale"):
    update("db_clean_" + word, stored("clean", ONE), "a-1", "-s", "blocked", "--json", "--" + word.replace("_", "-"), before=["@bundle"])
# Beside a file that the database hasn't seen, where each of the ids counts, and the text of a comment is none (S13.3.11)
for name, text in CHANGED.items():
    update("db_lived_agreed_" + name, stored("lived_agreed", text), "a-1", "-s", "blocked", "--json", before=["@bundle"])
for name, ids in (("later", ("a-1", "a-2")), ("less", ("a-1", "a-5")), ("less", ("a-5", "a-1")), ("new", ("a-9", "a-1")), ("less_tomb", ("a-4",))):
    update("_".join(("db_lived_agreed", name, *map(as_name, ids))), stored("lived_agreed", CHANGED[name]), *ids, "-s", "blocked", "--json", before=["@bundle"])
# Whether an issue may start br reads from its table of who waits, and it believes that one (S13.3.5)
for kind in (kind for kind in DATABASES if kind == "rich" or kind.startswith("rich_waits")):
    for id_ in ("a-2", "a-3", "a-4", "a-5"):
        update(f"db_{kind}_{as_name(id_)}", stored(kind, None), id_, "-s", "in_progress", "--json", before=["@bundle"])
        update(f"db_{kind}_{as_name(id_)}_force", stored(kind, None), id_, "-s", "in_progress", "--force", "--json", before=["@bundle"])
    update(f"db_{kind}_claim", stored(kind, None), "a-5", "a-3", "--claim", "--json", before=["@bundle"])
    update(f"db_{kind}_title", stored(kind, None), "a-5", "--title", "other", "--json", before=["@bundle"])
    lines = BYTES[DATABASES[kind]["issues.jsonl"]].decode().splitlines()
    update(f"db_{kind}_moved", stored(kind, jsonl(*reversed(lines))), "a-5", "-s", "in_progress", "--json", before=["@bundle"])
    update(f"db_{kind}_moved_no_import", stored(kind, jsonl(*reversed(lines))), "a-5", "-s", "in_progress", "--json", "--no-auto-import", before=["@bundle"])
UPPER = jsonl(issue("a-1"), issue("a-9", title="NEW"))
update("db_upper_new", stored("upper", UPPER), "a-1", "-s", "blocked", "--json", before=["@bundle"])
update("db_upper_new_pair", stored("upper", UPPER), "a-1", "a-9", "-s", "blocked", "--json", before=["@bundle"])
add("db_upper_new_words", stored("upper", UPPER), "a-1", "a-9", "--json", before=["@bundle"])
# The description from a file or from standard input
for name, text in (("text", "from stdin\n\n"), ("empty", ""), ("blank", " \n"), ("nul", "hex:610062"), ("not_utf8", "hex:61ff"), ("bom", "\ufeffx")):
    update("description_stdin_" + name, ONE, "a-1", "--description-file", "-", "--json", before=["@stdin=" + text])
    update("description_file_" + name, configured("", root={"d.txt": text}), "a-1", "--description-file", "d.txt", "--json", before=["@bundle"])
update("description_file_empty_over", configured("", root={"d.txt": ""}, **{"issues.jsonl": jsonl(issue("a-1", description="some"))}), "a-1",
       "--description-file", "d.txt", "--json", before=["@bundle"])
update("description_file_folder", configured("", root={"d/x": ""}), "a-1", "--description-file", "d", "--json", before=["@bundle"])
update("description_file_spaced", configured("", root={"d.txt": "x"}), "a-1", "--description-file", " d.txt", "--json", before=["@bundle"])
update("description_file_none", ONE, "a-1", "--description-file", "", "--json")
update("description_stdin_missing_id", ONE, "a-9", "--description-file", "-", "--json", before=["@stdin=x"])
# Without an id: the last one touched, by the same actor
for name, touched in (("mine", "a-2\nunknown\n"), ("no_actor", "a-2\n"), ("other", "a-2\nann\n"), ("gone", "a-9\nunknown\n"), ("empty", "")):
    update("no_id_human_" + name, bundle(**{"issues.jsonl": PAIR, "last-touched": touched}), "-s", "blocked", before=["@bundle"])
# A path may not be empty
case("cli_ready_db_empty", ONE, ["ready", "--json", "--db="])
case("cli_list_db_empty_word", ONE, ["list", "--db", "", "--json"])
add("file_empty_name", ONE, "a-1", "--file=", "--json")
add("file_empty_name_word", ONE, "a-1", "hi", "-f", "", "--json")
update("session_and_status", ONE, "a-1", "-s", "done", "--session", "s", "--json")
update("session_claim", ONE, "a-1", "--claim", "--session", "", "--json")
# How that file is read: its first line trimmed, then the actor's, up to 4,096 bytes
for name, touched in (("crlf", "a-2\r\nunknown\r\n"), ("spaced", " a-2 \n unknown \n"), ("blank_actor", "a-2\n \n"), ("upper", "A-2\n"),
                      ("third_line", "a-2\n\nann\n"), ("second_line", "\na-2\n"), ("no_end", "a-2"), ("not_utf8", "hex:612d320aff"),
                      ("long", "a-2\n" + "\n" * 4092), ("too_long", "a-2\n" + "\n" * 4093), ("wide_blank", "\u00a0a-2\u00a0\nunknown\n")):
    update("no_id_file_" + name, bundle(**{"issues.jsonl": PAIR, "last-touched": touched}), "-s", "blocked", before=["@bundle"])
update("no_id_user", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\nu1\n"}), "-s", "blocked", before=["@bundle", "@USER= u1 "])
update("no_id_actor", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\nu1\n"}), "-s", "blocked", "--actor", "ann", before=["@bundle", "@USER=u1"])
update("no_id_quiet", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\n"}), "-s", "blocked", "-q", before=["@bundle"])
update("no_id_nothing", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\n"}), before=["@bundle"])
update("no_id_unchanged", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\n"}), "--if-unchanged", T, before=["@bundle"])
# The actor of an update is the configuration's, then USER, trimmed. `comments add` looks at four more variables.
update("claim_user_spaced", ONE, "a-1", "--claim", "--json", before=["@USER= u1 "])
update("claim_user_blank", ONE, "a-1", "--claim", "--json", before=["@USER= ", "@LOGNAME=u2"])
for variable in ("LOGNAME", "USERNAME", "BEADS_ACTOR"):
    update("claim_env_" + variable.lower(), ONE, "a-1", "--claim", "--json", before=[f"@{variable}=u3"])
update("claim_bd_actor_blank", ONE, "a-1", "--claim", "--json", before=["@BD_ACTOR= ", "@USER=u1"])
update("claim_actor_lines", ONE, "a-1", "--claim", "--actor", "a\nb", "--json")
update("transition_comment_env", ONE, "a-1", "-s", "blocked", "--transition-comment", "c", "--json", before=["@BEADS_ACTOR=u0", "@USER= u1 "])
# Which blocked issues a start is stopped for, whatever their own status
for status, more in (("closed", {"closed_at": T}), ("deferred", {}), ("pinned", {}), ("review", {}), ("in_progress", {})):
    waits = jsonl(issue("a-1", status=status, dependencies=[dep("a-1", "a-2")], **more), issue("a-2"))
    update("start_blocked_" + status, waits, "a-1", "--status", "in_progress", "--json")
update("start_blocked_template", jsonl(issue("a-1", is_template=True, dependencies=[dep("a-1", "a-2")]), issue("a-2")), "a-1", "--claim", "--json")
update("start_blocker_wisp", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2", ephemeral=True)), "a-1", "--claim", "--json")
update("start_kind_upper", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", "WAITS_FOR")]), issue("a-2")), "a-1", "--claim", "--json")
update("claim_wide_space", jsonl(issue("a-1", assignee="\u00a0")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_wide_space_around", jsonl(issue("a-1", assignee="\u00a0bob\u2003")), "a-1", "--claim", "--actor", "bob", "--json")
update("claim_custom", jsonl(issue("a-1", status="review")), "a-1", "--claim", "--json")
# Fields of a deleted issue on an open one: the new status clears them
GONE = jsonl(issue("a-1", deleted_at=T, deleted_by="d", delete_reason="r", original_type="bug"))
update("open_deleted_status", GONE, "a-1", "--status", "blocked", "--json")
update("open_deleted_same", GONE, "a-1", "--status", "open", "--json")
update("open_deleted_title", GONE, "a-1", "--title", "t", "--json")
# Without the time of a deletion they stay
update("open_deleted_by_status", jsonl(issue("a-1", deleted_by="d", delete_reason="r")), "a-1", "--status", "blocked", "--json")
update("open_deleted_by_claim", jsonl(issue("a-1", deleted_by="d", delete_reason="r")), "a-1", "--claim", "--json")
update("closed_deleted_reopen", jsonl(issue("a-1", status="closed", closed_at=T, deleted_at=T, deleted_by="d", delete_reason="r")), "a-1", "--status", "open", "--json")
update("priority_minus_zero_attached", ONE, "a-1", "--priority=-0", "--json")
update("priority_p_plus", ONE, "a-1", "--priority", "P+1", "--json")
update("priority_p_minus_zero", ONE, "a-1", "--priority", "P-0", "--json")
update("priority_p_spaced", ONE, "a-1", "--priority", "p 1", "--json")
update("priority_wide_spaced", ONE, "a-1", "--priority", "\u00a01\u2003", "--json")
update("priority_plus_alone", ONE, "a-1", "--priority", "+", "--json")
update("priority_wide_digit", ONE, "a-1", "--priority", "\uff11", "--json")
update("priority_same_human", ONE, "a-1", "--priority", "2")
# Empty people in the file, which br reads as none
EMPTY = jsonl(issue("a-1", assignee="", owner=""))
update("empty_people", EMPTY, "a-1", "--json")
update("empty_people_clear", EMPTY, "a-1", "--assignee", "", "--owner", "")
update("empty_people_named", EMPTY, "a-1", "--assignee", "bob", "--owner", "ann")
update("empty_status_human", ONE, "a-1", "--status", "")
update("empty_assignee_claim", EMPTY, "a-1", "--claim", "--actor", "bob")
# The author of a comment has 200 bytes at most, and the actor of a claim 200 characters
for name, actor in (("200", "\u00e9" * 100), ("202", "\u00e9" * 101)):
    update("transition_comment_actor_wide_" + name, ONE, "a-1", "-s", "blocked", "--transition-comment", "c", "--actor", actor, "--json")
    update("claim_comment_actor_wide_" + name, ONE, "a-1", "--claim", "--transition-comment", "c", "--actor", actor, "--json")
# One id twice, with notes that are there already, or aren't
AGAIN = jsonl(issue("a-1", notes="more"), issue("a-2", notes="x"))
update("twice_append_there", AGAIN, "a-1", "a-1", "--append-notes", "more", "--json")
update("twice_append_there_human", AGAIN, "a-1", "a-1", "--append-notes", "more")
update("twice_append_new", AGAIN, "a-2", "a-2", "--append-notes", "more", "--json")
update("twice_append_beside", AGAIN, "a-1", "a-2", "a-1", "--append-notes", "more", "--json")
update("twice_append_other_twice", AGAIN, "a-1", "a-2", "a-2", "--append-notes", "more", "--json")
update("twice_append_there_and_level", AGAIN, "a-1", "a-1", "--append-notes", "more", "--priority", "2", "--json")
update("twice_same_level", PAIR, "a-1", "a-1", "--priority", "2", "--json")
update("twice_force", PAIR, "a-1", "a-1", "--force", "--json")
# The guard on the other three texts, and on two at once
for name, key in (("design", "design"), ("acceptance", "acceptance_criteria"), ("prerequisites", "prerequisites")):
    option, long = "--" + key.replace("_", "-"), jsonl(issue("a-1", **{key: "abcde"}))
    update(name + "_new", ONE, "a-1", option, "- [ ] x", "--json")
    update(name + "_shrink", long, "a-1", option, "xy", "--json")
    update(name + "_shrink_force", long, "a-1", option, "xy", "--force", "--json")
    update(name + "_half", long, "a-1", option, "xyz", "--json")
    update(name + "_clear", long, "a-1", option, "", "--json")
    update(name + "_clear_force", long, "a-1", option, "", "--force", "--json")
update("shrink_second", jsonl(issue("a-1", description="abcde", design="abcde")), "a-1", "--description", "abcde", "--design", "x", "--json")
update("clear_empty", ONE, "a-1", "--description", "", "--design", "", "--notes", "", "--json")
# --append-notes: one of two is blank
update("append_blank_second", NOTED, "a-1", "--append-notes", "a", "--append-notes", " ", "--json")
update("append_wide_blank", NOTED, "a-1", "--append-notes", "\u00a0", "--json")
update("append_spaced", NOTED, "a-1", "--append-notes", " a ", "--append-notes", "b\n", "--json")
update("append_inside", jsonl(issue("a-1", notes="more\nlast")), "a-1", "--append-notes", "more", "--json")
update("append_longer", jsonl(issue("a-1", notes="ore")), "a-1", "--append-notes", "more", "--json")
update("append_lines_there", jsonl(issue("a-1", notes="x\na\nb")), "a-1", "--append-notes", "a", "--append-notes", "b", "--json")
# --force waives the guard and the blockers of a start, and nothing else of a claim
update("claim_closed_force", CLOSED, "a-1", "--claim", "--force", "--json")
update("claim_deferred_force", jsonl(issue("a-1", status="deferred")), "a-1", "--claim", "--force", "--json")
update("claim_defer_later_force", jsonl(issue("a-1", defer_until=LATER)), "a-1", "--claim", "--force", "--json")
update("claim_taken_force", jsonl(issue("a-1", assignee="ann")), "a-1", "--claim", "--actor", "bob", "--force", "--json")
update("progress_blocked_force", BLOCKED_ONE, "a-1", "--status", "in_progress", "--force", "--json")
update("transition_comment_same_force", ONE, "a-1", "--status", "open", "--transition-comment", "again", "--force", "--json")
update("if_unchanged_other_force", ONE, "a-1", "--title", "t", "--if-unchanged", "2026-01-02T03:04:06Z", "--force", "--json")
update("status_closed_force", ONE, "a-1", "--status", "closed", "--force", "--json")
# A claim beside a status that alone would be refused
for name, status in (("spaced", " open"), ("51", "s" * 51), ("closed", "Closed"), ("tombstone", "tombstone"), ("done", "done")):
    update("claim_and_status_" + name, ONE, "a-1", "--claim", "--status", status, "--json")
update("claim_and_assignee_201", ONE, "a-1", "--claim", "--assignee", "x" * 201, "--json")
update("claim_and_assignee_empty", jsonl(issue("a-1", assignee="bob")), "a-1", "--claim", "--assignee", "", "--actor", "bob", "--json")
# --if-unchanged where nothing else is written
update("if_unchanged_same", ONE, "a-1", "--if-unchanged", T, "--json")
update("if_unchanged_human", ONE, "a-1", "--if-unchanged", T)
update("if_unchanged_append_there", AGAIN, "a-1", "--append-notes", "more", "--if-unchanged", T, "--json")
update("if_unchanged_append_there_other", AGAIN, "a-1", "--append-notes", "more", "--if-unchanged", LATER, "--json")
update("if_unchanged_missing", ONE, "a-9", "--if-unchanged", T, "--json")
update("no_db_wisp_nothing", jsonl(issue("a-1"), issue("a-2", ephemeral=True)), "a-1", "--json", "--no-db")
update("no_db_two", jsonl(issue("a-3"), issue("a-1"), issue("a-2")), "a-3", "a-2", "-s", "blocked", "--transition-comment", "c", "--no-db")
update("no_db_tombstone", jsonl(issue("a-3"), issue("a-2", status="tombstone", deleted_at=T), issue("a-1")), "a-1", "--title", "t", "--json",
       "--no-db")
update("tombstone_order", jsonl(issue("a-3"), issue("a-2", status="tombstone", deleted_at=T), issue("a-1")), "a-3", "a-1", "--title", "t", "--json")
# What no other case decides (PLANTED: a minus before more than zeros, the second text, nanoseconds, bytes for characters, the
# second blocker)
update("priority_p_minus_one", ONE, "a-1", "--priority", "P-1", "--json")
update("title_blank_second", ONE, "a-1", "--description", "d", "--title", "", "--json")
update("if_unchanged_other_fraction", jsonl(issue("a-1", updated_at="2026-01-02T03:04:05.123456789Z")), "a-1", "--title", "t",
       "--if-unchanged", "2026-01-02T03:04:05.123456788Z", "--json")
update("description_wide_old", jsonl(issue("a-1", description="\u00e9" * 4)), "a-1", "--description", "abc", "--json")
update("claim_blocked_second", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2"), dep("a-1", "a-3")]),
                                     issue("a-2", status="closed", closed_at=T), issue("a-3")), "a-1", "--claim", "--json")
# Every control character, and what looks like the end of one
update("human_controls_each", jsonl(issue("a-1", title="\u0001\u0008\u000b\u000c\u000f\u0010\u001f \u007f\u0080\u0099\u009f\u00a0\u00c0\u0100\u4e2d")),
       "a-1", "--priority", "1")
update("human_force", ONE, "a-1", "--force")
update("human_notes", NOTED, "a-1", "--notes", "other")
update("human_append_empty_lines", jsonl(issue("a-1", notes="\n\n")), "a-1", "--append-notes", "x")
update("human_append_ends_line", jsonl(issue("a-1", notes="a")), "a-1", "--append-notes", "b\n")
update("human_two_append_nothing", AGAIN, "a-1", "a-2", "--append-notes", "x")



def random_files():
    """Good files of random_cases.py, with fixed seeds: the export line on many shapes of issues (S12.8)."""
    import importlib.util
    import pathlib
    import random
    spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).with_name("random_cases.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for seed in range(40):
        rng = random.Random(1000 + seed)
        names = ["a-%d" % i for i in range(1, rng.randint(2, 12))]
        rows = [module.issue(rng, False, name, names) for name in names]
        rng.shuffle(rows)
        text = jsonl(*rows)
        target = rng.choice([row["id"] for row in rows if row.get("status", "open").lower() != "tombstone"] or names)
        add(f"random_{seed}", text, target, "hi", "--json", *(["--no-db"] * (seed % 2)))
    for seed in range(80):
        rng = random.Random(2000 + seed)
        names = ["a-%d" % i for i in range(1, rng.randint(2, 9))]
        rows = [module.issue(rng, False, name, names) for name in names]
        rng.shuffle(rows)
        update(f"random_{seed}", jsonl(*rows), *module.change(rng, rows))


random_files()

# A draft for cases.py, behind the databases: it uses `case`, `bundle`, `stored`, `issue`, `jsonl`, `DATABASES`, `LOCKS`, `ONE`, `TWO`, `T`.
# The oracle has to print the files after a `sync` (WRITES in legacy/oracle.py): `("sync",)`. Then a `--status` shows that it writes nothing.
# ---- S15: sync --flush-only and sync --status

FLUSH, STATUS = ["sync", "--flush-only"], ["sync", "--status"]


def sync(name, text, *more, before=("@bundle",)):
    """Both commands, `--status` in words and in JSON."""
    case(f"sync_flush_{name}", text, [*before, *FLUSH, *more])
    case(f"sync_status_{name}", text, [*before, *STATUS, *more])
    if "--json" not in more:
        case(f"sync_status_{name}_json", text, [*before, *STATUS, *more, "--json"])


# The command line: which options change nothing, and in which order br finds two faults.
for name, more in {
    "json": ["--json"], "robot": ["--robot"], "quiet": ["-q"], "json_quiet": ["-q", "--json"], "no_db": ["--no-db"], "no_import": ["--no-auto-import"],
    "no_flush": ["--no-auto-flush"], "allow_stale": ["--allow-stale"], "no_daemon": ["--no-daemon"], "actor": ["--actor", "x"], "color": ["--no-color"],
    "timeout": ["--lock-timeout", "0"], "manifest": ["--manifest"], "orphans": ["--orphans", "strict"], "orphans_bad": ["--orphans", "x"],
    "rename": ["--rename-prefix"], "external": ["--allow-external-jsonl"], "workers": ["--export-parallelism", "2"], "workers_none": ["--export-parallelism", "0"],
    "workers_text": ["--export-parallelism", "x"], "policy": ["--error-policy", "best-effort"], "policy_core": ["--error-policy", "CORE", "--json"], "policy_short": ["--error-policy", "best", "--json"], "policy_under": ["--error-policy", "best_effort", "--json"], "policy_partial": ["--error-policy", "partial", "--json"], "policy_empty": ["--error-policy", ""], "policy_bad": ["--error-policy", "x"], "force": ["--force"],
    "force_db": ["--force-db"], "dry_run": ["--dry-run"], "rebuild": ["--rebuild"], "merge": ["--merge"], "import": ["--import-only"],
    "reconcile": ["--reconcile"], "witness": ["--witness"], "word": ["a-1"], "unknown": ["--nothing"], "format": ["--format", "json"], "skip": ["--skip-invalid-records"],
    "apply": ["--apply"], "chunk": ["--witness-chunk-lines", "3"], "resolve": ["--resolve-source-id", "a-1"], "help": ["--help"],
    "force_short": ["-f"], "expect": ["--expect-plan-sha256", "x"], "witness_workers": ["--witness-parallelism", "2"], "force_file": ["--force-jsonl"],
    "dry_run_apply": ["--dry-run", "--apply"], "force_both": ["--merge", "--force-db", "--force-jsonl"], "force_and_db": ["--merge", "--force", "--force-db"],
    "force_and_file": ["--merge", "--force", "--force-jsonl"], "witness_chunk": ["--witness", "--witness-chunk-lines", "3"],
}.items():
    sync("opt_" + name, stored("clean", ONE), *more)
case("sync_no_mode", stored("clean", ONE), ["@bundle", "sync"])
case("sync_both_modes", stored("clean", ONE), ["@bundle", *FLUSH, "--status"])
case("sync_twice", stored("clean", ONE), ["@bundle", *FLUSH, "--flush-only"])
case("sync_two_faults", stored("clean", ONE), ["@bundle", *FLUSH, "--status", "--dry-run"])
case("sync_status_tty", stored("clean", ONE), ["@bundle", "@tty", *STATUS])
case("sync_status_tty_json", stored("clean", ONE), ["@bundle", "@tty", *STATUS, "--json"])
case("sync_flush_tty", stored("clean", ONE), ["@bundle", "@tty", *FLUSH])
for name, value in (("BR_OUTPUT_FORMAT", "json"), ("BR_OUTPUT_FORMAT", "toon"), ("TOON_DEFAULT_FORMAT", "toon")):
    case(f"sync_status_{name.lower()}_{value}", stored("clean", ONE), ["@bundle", f"@{name}={value}", *STATUS])
    case(f"sync_flush_{name.lower()}_{value}", stored("clean", ONE), ["@bundle", f"@{name}={value}", *FLUSH])

# Each database with the file that br left with it, and beside a changed one.
for kind in DATABASES:
    if kind != "odd_waiting_related":  # its export fails and leaves `issues.jsonl.PID.tmp`, whose name changes from run to run (DISC-315)
        sync("db_" + kind, stored(kind, None))
    case(f"sync_flush_db_{kind}_no_db", stored(kind, None), ["@bundle", *FLUSH, "--no-db"])
    case(f"sync_status_db_{kind}_no_db_json", stored(kind, None), ["@bundle", *STATUS, "--no-db", "--json"])

# The file beside a clean database.
MARKS = {"start": "<<<<<<< HEAD\n", "middle": "=======\n", "end": ">>>>>>> b\n", "base": "|||||||\n", "six": "<<<<<<\n", "space": " =======\n", "eight": "========\n"}
CHANGED_FILE = {
    "gone": None, "empty": "", "blank_line": ONE + "\n", "no_newline": ONE[:-1], "crlf": ONE.replace("\n", "\r\n"), "spaces": ONE[:-1] + "  \n",
    "added": ONE + jsonl(issue("b-9")), "later": jsonl(issue("a-1", title="Later", updated_at="2026-02-02T00:00:00Z")), "other": jsonl(issue("b-9")),
    "twice": ONE + ONE, "not_json": ONE + "{\n", "number": ONE + "7\n", "no_id": ONE + "{}\n", "id_number": ONE + '{"id":7}\n', "bom": "\ufeff" + ONE,
    "bytes": "hex:" + (ONE.encode() + b"\xff\n").hex(), "tomb": ONE + jsonl(issue("b-9", status="tombstone")), "wisp": ONE + jsonl(issue("a-wisp-3")),
    "ephemeral": ONE + jsonl(issue("b-9", ephemeral=True)), **{"mark_" + name: ONE + mark for name, mark in MARKS.items()},
    "mark_first": MARKS["middle"] + ONE, "mark_no_newline": ONE + "=======",
}
for name, text in CHANGED_FILE.items():
    files = {"issues.jsonl": text} if text is not None else {}
    held = bundle(**({path: data for path, data in DATABASES["clean"].items() if path != "issues.jsonl"} | files))
    sync("file_" + name, held)
    sync("alone_" + name, bundle(**files))  # with no database
    sync("no_db_" + name, held, "--no-db")
    sync("no_db_alone_" + name, bundle(**files), "--no-db")

# What lies beside: the base file, which a flush keeps equal to the file, and what `--status` counts as an anomaly.
for name, data in {"same": ONE, "other": "x\n", "empty": "", "longer": ONE + "\n", "link": "link:other", "dead": "link:none", "read": "mode:444:x\n", "none": "mode:0:x\n",
                   "same_read": "mode:444:" + ONE, "same_open": "mode:666:" + ONE}.items():
    case(f"sync_flush_base_{name}", stored("clean", ONE, **{"other": "x\n", "beads.base.jsonl": data}), ["@bundle", *FLUSH])
case("sync_flush_base_folder", stored("clean", ONE, **{"beads.base.jsonl/x": "x\n"}), ["@bundle", *FLUSH])
for name, files in {"wal_short": {"beads.db-wal": "x" * 9}, "wal_31": {"beads.db-wal": "x" * 31}, "wal_empty": {"beads.db-wal": ""}, "journal": {"beads.db-journal": "x"},
                    "journal_empty": {"beads.db-journal": ""}, "lock": {".beads.lock": ""}, "shm_alone": {"beads.db-shm": "x"}}.items():
    sync("beside_" + name, stored("settled", None, **files))
    sync("without_" + name, stored("settled", None, **files), "--no-db", "--json")
for name, files in {"wal_short": {"beads.db-wal": "x" * 9}, "journal": {"beads.db-journal": "x"}, "journal_empty": {"beads.db-journal": ""}, "shm": {"beads.db-shm": "x"}}.items():
    sync("orphan_" + name, bundle(**{"issues.jsonl": ONE}, **files), "--json")
    sync("orphan_no_db_" + name, bundle(**{"issues.jsonl": ONE}, **files), "--json", "--no-db")
# With --no-db the anomalies are counted all the same: here all that go together.
sync("no_db_foreign", bundle(**{"issues.jsonl": ONE, "beads.db": "x" * 40, "beads.db-shm": "", "beads.db-journal": ""}), "--no-db")
sync("no_db_foreign_short", bundle(**{"issues.jsonl": ONE, "beads.db": "SQLite format 3"}), "--no-db")
sync("no_db_foreign_empty", bundle(**{"issues.jsonl": ONE, "beads.db": ""}), "--no-db")
sync("no_db_folder", bundle(**{"issues.jsonl": ONE, "beads.db/x": ""}), "--no-db")
sync("no_db_nothing", bundle(**{}), "--no-db")
sync("no_db_lone", bundle(**{"issues.jsonl": ONE, "beads.db": DATABASES["clean"]["beads.db"], "beads.db-shm": "x"}), "--no-db")
sync("held_old", stored("clean", ONE, **{".beads.lock": "old:"}))  # beside_lock is a new one
sync("held_old_no_db", bundle(**{"issues.jsonl": ONE, ".beads.lock": "old:"}), "--no-db")
sync("held_old_alone", bundle(**{"issues.jsonl": ONE, ".beads.lock": "old:"}))
sync("held_old_folder", stored("clean", ONE, **{".beads.lock/x": ""}))
sync("no_db_nothing_more", bundle(**{"beads.db-wal": "x" * 9}), "--no-db")
sync("beside_wal_short_marked", stored("settled", ONE + "=======\n", **{"beads.db-wal": "x" * 9, "beads.db-journal": ""}))
sync("beside_all_dirty", stored("dirty", ONE + "=======\n", **{"beads.db-journal": ""}))
for lock, path in LOCKS.items():
    for kind, data in (("link", "link:other"), ("read", "mode:444:"), ("folder", "mode:755")):
        files = {"other": "", path + ("/" if kind == "folder" else ""): data}
        sync(f"lock_{lock}_{kind}", stored("clean", ONE, **files))
        sync(f"without_lock_{lock}_{kind}", stored("clean", ONE, **files), "--no-db", "--json")
        sync(f"alone_lock_{lock}_{kind}", bundle(**{"issues.jsonl": ONE}, **files), "--json")

# How the folder is set up
for name, files in {
    "retention": {"metadata.json": '{"deletions_retention_days":30}'}, "retention_none": {"metadata.json": '{"deletions_retention_days":0}'},
    "file_named": {"metadata.json": '{"jsonl_export":"other.jsonl"}', "other.jsonl": ONE}, "policy": {"policy.yaml": "close_policy: {}\n"}, "routes": {"routes.jsonl": ""},
    "config_no_db": {"config.yaml": "no-db: true\n"}, "config_flush": {"config.yaml": "issue_prefix: a\nauto_flush: false\n"},
    "config_history": {"config.yaml": "issue_prefix: a\nhistory_enabled: false\n"}, "config_bad": {"config.yaml": "a: [\n"},
}.items():
    sync("setup_" + name, stored("clean", ONE, **files))
sync("setup_retention_tomb", stored("tomb", None, **{"metadata.json": '{"deletions_retention_days":30}'}))
sync("db_tomb_kept", stored("tomb", None, **{"metadata.json": "{}\n"}))  # its last flush dropped a tombstone that had expired, and now none does
for days in ("30", "0", "null", "9999"):  # rich has one, of the day before
    files = {"metadata.json": '{"deletions_retention_days":%s}' % days}
    name = {"30": "", "0": "_none", "null": "_null", "9999": "_long"}[days]
    sync(f"setup_retention{name}_rich", stored("rich", None, **files))
    case(f"sync_flush_setup_retention{name}_rich_no_db", stored("rich", None, **files), ["@bundle", *FLUSH, "--no-db"])
    case(f"sync_flush_setup_retention{name}_long_ago", bundle(**{"issues.jsonl": ONE + jsonl(issue("b-9", status="tombstone", deleted_at=T))}, **files), ["@bundle", *FLUSH])
case("sync_flush_no_folder", json.dumps({"x": ""}), ["@bundle", *FLUSH])
case("sync_status_no_folder", json.dumps({"x": ""}), ["@bundle", *STATUS])
sync("below", bundle(root={"sub/x": ""}, **{"issues.jsonl": ONE}), before=("@bundle", "@in=sub"))
sync("env_no_db", stored("clean", ONE), before=("@bundle", "@BEADS_NO_DB=1"))
# What br reads before and after the locks, and what stays behind when it fails there.
for name, files in {"policy_bad": {"policy.yaml": "a: [\n"}, "policy_unknown": {"policy.yaml": "nothing: 1\n"}, "routes_bad": {"routes.jsonl": "{\n"},
                    "routes_some": {"routes.jsonl": '{"prefix":"q-","path":"../q"}\n'}, "prefix_empty": {"config.yaml": 'issue_prefix: ""\n'},
                    "metadata_bad": {"metadata.json": "{\n"}, "metadata_days": {"metadata.json": '{"deletions_retention_days":"x"}'}}.items():
    sync("setup_" + name, stored("clean", ONE, **files))
    sync("setup_no_db_" + name, stored("clean", ONE, **files), "--no-db", "--json")
    sync("setup_alone_" + name, bundle(**({"issues.jsonl": ONE} | files)), "--json")
for name, text in {"clean": stored("clean", ONE), "dirty": stored("dirty", None), "changed": stored("clean", ONE + jsonl(issue("b-9"))), "alone": bundle(**{"issues.jsonl": ONE}),
                   "marked": stored("clean", ONE + "=======\n"), "base_link": stored("clean", ONE, **{"other": "", "beads.base.jsonl": "link:other"}),
                   "nothing": bundle(), "gone": bundle(**{path: data for path, data in DATABASES["clean"].items() if path != "issues.jsonl"})}.items():
    case(f"sync_flush_faults_{name}", text, ["@bundle", *FLUSH, "--error-policy", "x"])
    case(f"sync_flush_faults_{name}_no_db", text, ["@bundle", *FLUSH, "--error-policy", "x", "--no-db"])

# What stands beside the file, as a `list` met it: which locks each of the two leaves, and whether it answers at all.
MET = {name: text for name, _, text in CASES}
# Both programs fail a flush beside these, and leave other lock files (DISC-027).
OTHER_LOCKS = ("head_free_both", "freed_many", "freed_leaf_table", "freed_leaf_index", "empty", "extended_later", "nothing_wal_gone")
for state in ("clean_cert_x wal_cert_dead wal_cert_moved wal_cert_broken wal_cert_folder clean_cert_torn clean_cert_flipped clean_wal_header_cert_x "
              "clean_wal_empty_index_done settled_wal_gone_index_done settled_wal_right_size page_issues page_issues_index page_comments_issue "
              "page_comments_issue_later journal_read head_write_version_1 head_read_version_1 head_write_version_3 head_versions_0 head_page_size_1 "
              "head_schema_18 page_metadata page_metadata_cell page_sequence head_free_both freed_many freed_leaf_table freed_leaf_index empty extended extended_later nothing_wal_gone not_sqlite main_alone "
              "main_broken main_empty main_moved main_dead main_folder link link_wal wal_gone wal_empty shm_broken openers_folder lock_openers_link_later "
              "clean_loose clean_loose_later settled_loose settled_index_gone settled_wal_header_index_gone clean_wal_short_index_gone").split():
    for word, command in (("flush", FLUSH), ("status", STATUS)):
        if word == "status" or state not in OTHER_LOCKS:
            case(f"sync_{word}_state_{state}", MET["db_list_" + state], ["@bundle", *command, "--json"])
sync("setup_file_pipe", bundle(**{"issues.jsonl": "fifo:"}), "--json")
sync("setup_file_pipe_db", stored("clean", "fifo:"), "--json")
sync("setup_file_pipe_db_no_db", stored("clean", "fifo:"), "--json", "--no-db")
for state in ("mode_folder_read_locks", "file_folder", "link_file", "link_file_dead"):
    for word, command in (("flush", FLUSH), ("status", STATUS)):
        case(f"sync_{word}_state_{state}", MET["setup_list_" + state], ["@bundle", *command, "--json"])
# A row that can't be read beside a lock of the openers that can't be opened, and what a crash leaves of a certificate.
for name, files in {"rows_and_openers": {LOCKS["openers"]: "mode:444:"}, "rows_and_transition": {LOCKS["transition"]: "mode:444:"}}.items():
    sync(f"state_{name}", json.dumps(json.loads(MET["db_list_page_issues"]) | {".beads/" + path: data for path, data in files.items()}), "--json")
# The file's name is a link's, to a file that the database knows.
sync("db_behind_a_link", stored("clean", "link:data.jsonl", **{"data.jsonl": ONE}))
sync("db_behind_a_link_no_db", stored("clean", "link:data.jsonl", **{"data.jsonl": ONE}), "--no-db", "--json")


# ---- `close`, which is a status, a time and a reason, if nothing holds the issue open
def close(name, text, *words, before=()):
    case("close_" + name, text, [*before, "close", *words])


def held(id_, by, type_="blocks", **more):
    """An issue with a link of this type to another."""
    return issue(id_, dependencies=[dep(id_, by, type_)], **more)


close("one", ONE, "a-1", "--json")
close("one_human", ONE, "a-1")
close("one_robot", ONE, "a-1", "--robot")
close("one_quiet", ONE, "a-1", "-q")
close("one_json_quiet", ONE, "a-1", "--json", "-q")
close("one_no_db", ONE, "a-1", "--json", "--no-db")
close("two", PAIR, "a-2", "a-1", "--json")
close("two_human", PAIR, "a-2", "a-1")
close("upper", ONE, "A-1", "--json")
close("twice", PAIR, "a-1", "a-1", "--json")
close("twice_upper", PAIR, "a-1", "A-1", "--json")
close("unknown", ONE, "a-9", "--json")
close("unknown_beside", PAIR, "a-1", "a-9", "--json")
close("unknown_beside_force", PAIR, "a-1", "a-9", "--force", "--json")
close("empty_file", "", "a-1", "--json")
# The reason: `done` if none is given
for name, reason in {"text": "Fixed in 1.2", "empty": "", "blank": "  ", "spaces": " x ", "dash": "-x", "lines": "a\nb\n", "tab": "a\tb", "control": "a\1b\x7f",
                     "wide": "\u00e9\u2028\U0001f600", "quote": 'a "b" \\ c', "long": "r" * 60000, "too_long": "r" * 70000}.items():
    close("reason_" + name, ONE, "a-1", "--reason", reason, "--json")
    if "long" not in name:
        close(f"reason_{name}_human", ONE, "a-1", "-r", reason)
close("reason_is", ONE, "a-1", "--reason=x", "--json")
close("reason_short_joined", ONE, "a-1", "-rx", "--json")
close("reason_twice", ONE, "a-1", "--reason", "x", "--reason", "y", "--json")
close("reason_none", ONE, "a-1", "--reason")
close("reason_there", jsonl(issue("a-1", close_reason="old", closed_by_session="s")), "a-1", "--json")
close("reason_two", PAIR, "a-1", "a-2", "--reason", "both", "--json")
close("reason_first", ONE, "--reason", "x", "a-1", "--json")
close("title_control", jsonl(issue("a-1", title="a\1b\x1b[1m")), "a-1")
# What isn't open: `br` skips it, and ends with 3
for status, more in {"closed": {"closed_at": T}, "tombstone": {"deleted_at": T}, "in_progress": {}, "blocked": {}, "deferred": {}, "pinned": {}, "hooked": {}, "draft": {},
                     "waiting": {}}.items():
    close("status_" + status, jsonl(issue("a-1", status=status, **more)), "a-1", "--json")
    close(f"status_{status}_force", jsonl(issue("a-1", status=status, **more)), "a-1", "--force", "--json")
close("status_closed_human", jsonl(issue("a-1", status="closed", closed_at=T)), "a-1")
close("status_closed_beside", jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2")), "a-1", "a-2", "--json")
close("status_closed_beside_no_db", jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2")), "a-1", "a-2", "--json", "--no-db")
close("status_open_closed_at", jsonl(issue("a-1", closed_at=T)), "a-1", "--json")
close("wisp", jsonl(issue("a-1", ephemeral=True)), "a-1", "--json")
close("wisp_no_db", jsonl(issue("a-1", ephemeral=True)), "a-1", "--json", "--no-db")
close("template", jsonl(issue("a-1", is_template=True)), "a-1", "--json")
close("pinned", jsonl(issue("a-1", pinned=True)), "a-1", "--json")
close("full", jsonl(issue("a-1", description="d", notes="n", design="e", acceptance_criteria="c", assignee="x", owner="o", labels=["k"], due_at=LATER, defer_until=LATER,
                          priority=0, issue_type="bug", estimated_minutes=5, external_ref="E-1", comments=[comment("a-1")])), "a-1", "--json")
# Blockers: each type of link, each status of the blocker, and those that are closed along with it
for type_ in ("blocks", "conditional-blocks", "waits-for", "related", "parent-child", "discovered-from", "duplicates", "odd"):
    close(f"link_{type_.replace('-', '_')}", jsonl(issue("a-1"), held("a-2", "a-1", type_)), "a-2", "--json")
    close(f"link_{type_.replace('-', '_')}_other_end", jsonl(issue("a-1"), held("a-2", "a-1", type_)), "a-1", "--json")
    close(f"link_{type_.replace('-', '_')}_both", jsonl(issue("a-1"), held("a-2", "a-1", type_)), "a-1", "a-2", "--json")
for status, more in {"closed": {"closed_at": T}, "tombstone": {"deleted_at": T}, "in_progress": {}, "deferred": {}, "pinned": {}}.items():
    close("blocker_" + status, jsonl(issue("a-1", status=status, **more), held("a-2", "a-1")), "a-2", "--json")
close("blocker_template", jsonl(issue("a-1", is_template=True), held("a-2", "a-1")), "a-2", "--json")
close("blocker_wisp", jsonl(issue("a-1", ephemeral=True), held("a-2", "a-1")), "a-2", "--json")
close("blocker_nobody", jsonl(held("a-2", "a-404")), "a-2", "--json")
close("blocker_external", jsonl(held("a-2", "external:p:c")), "a-2", "--json")
close("blocked_force", jsonl(issue("a-1"), held("a-2", "a-1")), "a-2", "--force", "--json")
close("blocked_force_human", jsonl(issue("a-1"), held("a-2", "a-1")), "a-2", "-f")
close("blocked_human", jsonl(issue("a-1"), held("a-2", "a-1")), "a-2")
CHAIN = jsonl(issue("a-1"), held("a-2", "a-1"), held("a-3", "a-2"))
close("chain", CHAIN, "a-3", "a-2", "a-1", "--json")
close("chain_without_the_first", CHAIN, "a-3", "a-2", "--json")
close("chain_without_the_middle", CHAIN, "a-3", "a-1", "--json")
close("cycle", jsonl(held("a-1", "a-2"), held("a-2", "a-1")), "a-1", "a-2", "--json")
close("cycle_one", jsonl(held("a-1", "a-2"), held("a-2", "a-1")), "a-1", "--json")
# Children: by a link, also of an issue that is closed along, and by a dot in the id
CHILD = jsonl(issue("a-1"), held("a-2", "a-1", "parent-child"))
close("parent", CHILD, "a-1", "--json")
close("parent_force", CHILD, "a-1", "--force", "--json")
close("parent_with_its_child", CHILD, "a-2", "a-1", "--json")
close("parent_epic", jsonl(issue("a-1", issue_type="epic"), held("a-2", "a-1", "parent-child")), "a-1", "--json")
for status, more in {"closed": {"closed_at": T}, "tombstone": {"deleted_at": T}, "deferred": {}, "blocked": {}, "in_progress": {}}.items():
    close("parent_of_" + status, jsonl(issue("a-1"), held("a-2", "a-1", "parent-child", status=status, **more)), "a-1", "--json")
    close("dotted_" + status, jsonl(issue("a-1"), issue("a-1.1", status=status, **more)), "a-1", "--json")
close("parent_of_template", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child", is_template=True)), "a-1", "--json")
close("parent_of_wisp", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child", ephemeral=True)), "a-1", "--json")
# A template is in neither number of "1/1 open children", also where it is closed (`get_epic_counts`, bdr-ps9.2.26). With another issue
# that closes, since a close of some and not all counts apart from one that closes none
close("parent_of_open_and_template", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child"), held("a-3", "a-1", "parent-child", is_template=True),
                                           issue("a-5")), "a-1", "a-5", "--json")
close("parent_of_open_and_template_alone", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child"),
                                                 held("a-3", "a-1", "parent-child", is_template=True, status="closed", closed_at=T)), "a-1", "--json")
close("parent_of_open_and_closed_template", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child"),
                                                  held("a-3", "a-1", "parent-child", is_template=True, status="closed", closed_at=T), issue("a-5")),
      "a-1", "a-5", "--json")
close("parent_of_open_closed_and_template", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child"),
                                                  held("a-3", "a-1", "parent-child", status="closed", closed_at=T),
                                                  held("a-4", "a-1", "parent-child", is_template=True), issue("a-5")), "a-1", "a-5", "--json")
close("child_of_blocked", jsonl(issue("a-0"), held("a-1", "a-0"), held("a-2", "a-1", "parent-child")), "a-2", "--json")
close("child_of_blocked_and_blocked", jsonl(issue("a-0"), held("a-1", "a-0"), issue("a-2", dependencies=[dep("a-2", "a-1", "parent-child"), dep("a-2", "a-0", "blocks")])),
      "a-2", "--json")
close("child_of_deferred", jsonl(issue("a-1", status="deferred"), held("a-2", "a-1", "parent-child")), "a-2", "--json")
DOTTED = jsonl(issue("a-1"), issue("a-1.1"))
close("dotted", DOTTED, "a-1", "--json")
close("dotted_force", DOTTED, "a-1", "--force", "--json")
close("dotted_both", DOTTED, "a-1", "a-1.1", "--json")
close("dotted_child", DOTTED, "a-1.1", "--json")
close("dotted_template", jsonl(issue("a-1"), issue("a-1.1", is_template=True)), "a-1", "--json")
close("dotted_grandchild", jsonl(issue("a-1"), issue("a-1.1.1")), "a-1", "--json")
close("dotted_upper", jsonl(issue("a-1"), issue("A-1.1")), "a-1", "--json")
close("dotted_nothing_behind", jsonl(issue("a-1"), issue("a-1.")), "a-1", "--json")
close("dotted_two_dots", jsonl(issue("a-1"), issue("a-1..1")), "a-1", "--json")
close("dotted_longer", jsonl(issue("a-1"), issue("a-11.1")), "a-1", "--json")
close("dotted_without_dot", jsonl(issue("a-1"), issue("a-12")), "a-1", "--json")
close("dotted_wildcard", jsonl(issue("a_1"), issue("ab1.1")), "a_1", "--json")
close("dotted_percent", jsonl(issue("a%1"), issue("abc1.1")), "a%1", "--json")
close("dotted_both_held", jsonl(issue("a-1"), held("a-1.1", "a-2"), issue("a-2")), "a-1", "a-1.1", "--json")
# The other options
close("comment", ONE, "a-1", "--transition-comment", "why", "--json")
close("comment_human", ONE, "a-1", "--transition-comment", "why", "--reason", "x")
close("comment_two", PAIR, "a-1", "a-2", "--transition-comment", "why", "--json")
close("comment_blank", ONE, "a-1", "--transition-comment", " ", "--json")
close("comment_spaces", ONE, "a-1", "--transition-comment", " why \n", "--json")
close("comment_beside", TALKED, "a-2", "--transition-comment", "why", "--json")
close("comment_skipped", jsonl(issue("a-1", status="closed", closed_at=T)), "a-1", "--transition-comment", "why", "--json")
close("comment_actor", ONE, "a-1", "--transition-comment", "why", "--actor", "ann", "--json")
for name, text in {"text": "s1", "empty": "", "blank": " "}.items():
    close("session_" + name, ONE, "a-1", "--session", text, "--json")
close("attribution", ONE, "a-1", "--agent-name", "n", "--harness", "h", "--model", "m", "--json")
close("attribution_blank", ONE, "a-1", "--agent-name", " ", "--json")
close("attribution_env", ONE, "a-1", "--json", before=["@BR_AGENT_NAME=n", "@BR_HARNESS=h", "@BR_MODEL=m"])
close("bypass", ONE, "a-1", "--bypass-policy", "--json")
close("bypass_reason", ONE, "a-1", "--bypass-policy", "--bypass-reason", "x", "--json")
close("bypass_reason_alone", ONE, "a-1", "--bypass-reason", "x", "--json")
close("next", CHAIN, "a-1", "--suggest-next", "--json")
close("next_human", CHAIN, "a-1", "--suggest-next")
close("next_two", PAIR, "a-1", "a-2", "--suggest-next", "--json")
for name, words in {"lock_timeout": ["--lock-timeout", "0"], "no_import": ["--no-auto-import"], "no_flush": ["--no-auto-flush"], "allow_stale": ["--allow-stale"],
                    "no_daemon": ["--no-daemon"], "no_color": ["--no-color"], "unknown": ["--status", "closed"], "help": ["--help"]}.items():
    close("opt_" + name, ONE, "a-1", *words, "--json")
# Without an id it is the issue that the same actor touched last, and only in words
for name, touched in {"mine": "a-2\nunknown\n", "other": "a-2\nme\n", "gone": "a-9\nunknown\n"}.items():
    close("no_id_" + name, bundle(**{"issues.jsonl": PAIR, "last-touched": touched}), before=["@bundle"])
    close(f"no_id_{name}_json", bundle(**{"issues.jsonl": PAIR, "last-touched": touched}), "--json", before=["@bundle"])
close("no_id_untouched", PAIR)
# What `br` finds wrong with a question before it opens anything: then it doesn't take the file's lock, also with `--no-db`
for name, words in {"next_two": ["a-1", "a-2", "--suggest-next"], "next_twice": ["a-1", "a-1", "--suggest-next"], "bypass": ["a-1", "--bypass-policy"],
                    "bypass_blank": ["a-1", "--bypass-policy", "--bypass-reason", " "], "bypass_reason": ["a-1", "--bypass-reason", "x"], "no_id": [],
                    "no_id_json": ["--json"]}.items():
    close("wrong_" + name, PAIR, *words)
    close(f"wrong_{name}_no_db", PAIR, *words, "--no-db")
for name, words in {"closed": ["a-1", "-s", "Closed"], "tombstone": ["a-1", "-s", "tombstone"], "closed_claim": ["a-1", "-s", "closed", "--claim"],
                    "unchanged_two": ["a-1", "a-2", "--title", "x", "--if-unchanged", T], "file": ["a-1", "--description-file", "none"],
                    "no_id": ["--title", "x"], "no_id_json": ["--title", "x", "--json"], "session": ["a-1", "--title", "x", "--session", "s"],
                    "level": ["a-1", "-p", "9"], "title": ["a-1", "--title", ""]}.items():
    update("wrong_" + name, PAIR, *words)
    update(f"wrong_{name}_no_db", PAIR, *words, "--no-db")
# `br` closes one of the two (DISC-028), copies the file into the history, and then finds that it would lose a wisp. If it can close none, there is
# no copy, and none if one of the ids isn't there or comes twice, which it finds first.
for name, words in {"beside": ["a-1", "a-2"], "beside_first": ["a-2", "a-1"], "alone": ["a-2"], "twice": ["a-1", "a-1"], "beside_nobody": ["a-9", "a-1"],
                    "beside_gone": ["a-6", "a-1"], "beside_capital": ["A-1", "a-2"],
                    "beside_the_wisp": ["a-wisp-3", "a-1"], "the_wisp": ["a-wisp-3"], "held": ["a-4", "a-2"], "held_and_free": ["a-4", "a-1", "a-2"]}.items():
    close(f"closed_{name}_and_a_wisp_no_db", jsonl(issue("a-1"), issue("a-2", status="closed", closed_at=T), issue("a-wisp-3"), held("a-4", "a-5"), issue("a-5"),
                                                     issue("a-6", status="tombstone", deleted_at=T)), *words, "--no-db")
close("twice_force", PAIR, "a-1", "a-1", "--force", "--json")
close("id_part", ONE, "1", "--json")
close("id_prefix", ONE, "a", "--json")
close("actor_long", ONE, "a-1", "--actor", "x" * 300, "--json")
close("comment_actor_long", ONE, "a-1", "--transition-comment", "why", "--actor", "x" * 201, "--json")
close("comment_actor_200", ONE, "a-1", "--transition-comment", "why", "--actor", "x" * 200, "--json")
close("created_later", jsonl(issue("a-1", created_at="2027-01-01T00:00:00Z", updated_at="2027-01-01T00:00:00Z")), "a-1", "--json")
close("created_now", jsonl(issue("a-1", created_at="2026-09-21T14:13:20Z", updated_at="2026-09-21T14:13:20Z")), "a-1", "--json")
# What an open issue says of an end that it didn't have, or no longer has
close("open_deleted_by", jsonl(issue("a-1", deleted_by="d", delete_reason="r")), "a-1", "--json")
close("open_deleted_at", GONE, "a-1", "--json")
close("open_bypassed", OPEN_PASSED, "a-1", "--json")
close("session_empty_there", jsonl(issue("a-1", closed_by_session="s")), "a-1", "--session", "", "--json")
# A status that reads as one of `br`'s own words
close("blocker_status_child_open", jsonl(issue("a-1", status="child-open"), held("a-2", "a-1")), "a-2", "--json")
close("blocker_status_parent_blocked", jsonl(issue("a-1", status="parent-blocked"), held("a-2", "a-1")), "a-2", "--json")
close("parent_epic_of_template", jsonl(issue("a-1", issue_type="epic"), held("a-2", "a-1", "parent-child", is_template=True)), "a-1", "--json")
close("parent_epic_of_closed", jsonl(issue("a-1", issue_type="epic"), held("a-2", "a-1", "parent-child", status="closed", closed_at=T)), "a-1", "--json")
close("parent_of_two", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child", status="closed", closed_at=T), held("a-3", "a-1", "parent-child")), "a-1", "--json")
close("blocked_by_two", jsonl(issue("a-1", status="closed", closed_at=T), issue("a-2"), issue("a-3", dependencies=[dep("a-3", "a-1"), dep("a-3", "a-2")])), "a-3", "--json")
close("dotted_other_status", jsonl(issue("a-1"), issue("a-1.1", status="review")), "a-1", "--json")
close("dotted_two", jsonl(issue("a-1"), issue("a-1.1"), issue("a-1.2")), "a-1", "a-1.1", "--json")
close("dotted_shorter", jsonl(issue("a-1"), issue("a-1.1")), "a-1.1", "--json")
close("dotted_grandchild_of_two", jsonl(issue("a-1.1"), issue("a-1.1.2")), "a-1.1", "--json")
close("bypass_reason_blank", ONE, "a-1", "--bypass-policy", "--bypass-reason", " ", "--json")
close("bypass_reason_blank_alone", ONE, "a-1", "--bypass-reason", " ", "--json")
# What is free after it: open or in progress, by priority and then the newest
FREES = jsonl(issue("a-1"), held("a-2", "a-1"), held("a-3", "a-1", priority=1), held("a-4", "a-1", created_at="2026-01-03T00:00:00Z", updated_at="2026-01-03T00:00:00Z"),
              held("a-5", "a-1", status="in_progress", title="b\1 \"q\""), held("a-6", "a-1", status="deferred"), held("a-7", "a-1", status="blocked"), held("a-8", "a-1", is_template=True),
              issue("a-9", dependencies=[dep("a-9", "a-1"), dep("a-9", "a-2")]), held("a-10", "a-9", "parent-child"), held("a-11", "a-2", "parent-child"), issue("a-12"), held("a-13", "a-12"))
for name, words in {"json": ["--json"], "robot": ["--robot"], "human": [], "quiet": ["-q"], "quiet_json": ["-q", "--json"], "no_db": ["--json", "--no-db"],
                    "reason": ["--json", "--reason", "x"]}.items():
    close("next_many_" + name, FREES, "a-1", "--suggest-next", *words)
close("next_nothing", PAIR, "a-1", "--suggest-next", "--json")
close("next_nothing_human", PAIR, "a-1", "--suggest-next")
close("next_forced", CHAIN, "a-2", "--suggest-next", "--force", "--json")
close("next_epic", jsonl(issue("a-1", issue_type="epic"), held("a-2", "a-1", "parent-child")), "a-2", "--suggest-next", "--json")
close("next_epic_still", jsonl(issue("a-1", issue_type="epic"), held("a-2", "a-1", "parent-child"), held("a-3", "a-1", "parent-child")), "a-2", "--suggest-next", "--json")
close("next_skipped", CHAIN, "a-2", "--suggest-next", "--json")
close("next_no_id", bundle(**{"issues.jsonl": PAIR, "last-touched": "a-2\nunknown\n"}), "--suggest-next", before=["@bundle"])
close("next_comment", CHAIN, "a-1", "--suggest-next", "--transition-comment", "why", "--json")
# How it is shown
close("env_json", ONE, "a-1", before=["@BR_OUTPUT_FORMAT=json"])
close("env_toon", ONE, "a-1", before=["@BR_OUTPUT_FORMAT=toon"])
close("tty", ONE, "a-1", before=["@tty"])
close("tty_plain", ONE, "a-1", before=["@tty", "@TERM=dumb"])
close("tty_no_color", ONE, "a-1", before=["@tty", "@NO_COLOR=1"])
close("tty_json", ONE, "a-1", "--json", before=["@tty"])
close("tty_quiet", ONE, "a-1", "-q", before=["@tty"])
close("tty_next", CHAIN, "a-1", "--suggest-next", before=["@tty"])
# The folder: what stands beside the file, as for `update`
close("policy", configured("", **{"policy.yaml": "workflow:\n  statuses: [open, in_progress]\n"}), "a-1", "--json", before=["@bundle"])
close("policy_broken", configured("", **{"policy.yaml": "a: b: c\n"}), "a-1", "--json", before=["@bundle"])
close("policy_bypass", configured("", **{"policy.yaml": "workflow:\n  statuses: [open, in_progress]\n"}), "a-1", "--bypass-policy",
      "--bypass-reason", "x", "--json", before=["@bundle"])
close("inherited", configured("inherited_context:\n  - x\n"), "a-1", "--json", before=["@bundle"])
close("below", configured(""), "a-1", "--json", before=["@bundle", "@in=sub"])
close("no_file", bundle(), "a-1", "--json", before=["@bundle"])
for kind, text in (("clean", ONE), ("dirty", ONE), ("newer", FILE), ("kept", FILE)):
    close("db_" + kind, stored(kind, text), "a-1", "--json", before=["@bundle"])
close("db_other_file", stored("clean", OTHER), "a-1", "--json", before=["@bundle"])
for word in ("no_auto_import", "allow_stale"):
    close("db_clean_" + word, stored("clean", ONE), "a-1", "--json", "--" + word.replace("_", "-"), before=["@bundle"])
for name, text in CHANGED.items():
    close("db_lived_agreed_" + name, stored("lived_agreed", text), "a-1", "--force", "--json", before=["@bundle"])
# An issue that only the database has can be a child of the closed one, or wait for it, and `br` knows both from its database. Each case
# takes the line of one issue out of the file. A trial asked 990 such questions: 33 issues
# that the file lacks, three files, ten commands.
LONE = {row["id"]: row for row in map(json.loads, BYTES[DATABASES["lone"]["issues.jsonl"]].decode().splitlines())}
for gone, asked in (("a-1.1", ("a-1", "A-1", "a-4")), ("a-3", ("a-2", "A-2", "a-6")), ("a-5", ("a-4", "a-6")), ("a-6", ("a-1", "a-2", "a-3", "a-4")), ("", ("a-1", "a-2", "a-4"))):
    text = jsonl(*(row for id_, row in LONE.items() if id_ != gone))
    name = f"db_lone_{as_name(gone).replace('.', '_') or 'none'}"
    for id_ in asked:
        for word, flags in (("", ()), ("_next", ("--suggest-next",)), ("_force", ("--force",)), ("_force_next", ("--force", "--suggest-next")),
                            ("_no_db", ("--no-db",)), ("_no_import", ("--no-auto-import",))):
            close(f"{name}_{as_name(id_)}{word}", stored("lone", text), id_, "--json", *flags, before=["@bundle"])
    add(f"{name}_{as_name(asked[0])}", stored("lone", text), asked[0], "hi", "--json", before=["@bundle"])
    update(f"{name}_{as_name(asked[0])}", stored("lone", text), asked[0], "-s", "in_progress", "--json", before=["@bundle"])
    update(f"{name}_{as_name(asked[0])}_claim", stored("lone", text), asked[0], "--claim", "--json", before=["@bundle"])
# An id that only begins as the closed one does is no child's.
close("db_wide_less", stored("wide", jsonl(*(line for line in BYTES[DATABASES["wide"]["issues.jsonl"]].decode().splitlines() if '"a-10"' not in line))),
      "a-1", "--json", before=["@bundle"])
for id_ in ("a-1", "a-4"):
    close(f"db_lone_upper_{as_name(id_)}", stored("lone_upper", jsonl(*(row for one, row in LONE.items() if one != "a-1.1"))), id_, "--json", before=["@bundle"])
close("db_lone_two", stored("lone", jsonl(*(row for id_, row in LONE.items() if id_ != "a-3"))), "a-1.1", "a-2", "--json", before=["@bundle"])
close("db_lived_agreed_later_no_id", stored("lived_agreed", CHANGED["later"], **{"last-touched": "a-1\nunknown\n"}), "--force", before=["@bundle"])
for name, ids in (("later", ("a-1", "a-2")), ("new", ("a-9", "a-1")), ("less_tomb", ("a-4",))):
    close("_".join(("db_lived_agreed", name, *map(as_name, ids))), stored("lived_agreed", CHANGED[name]), *ids, "--json", before=["@bundle"])
# What holds an issue open br reads from its table of who waits, and it believes that one, as `update` does (S13.3.5)
for kind in (kind for kind in DATABASES if kind == "rich" or kind.startswith("rich_waits")):
    for id_ in ("a-1", "a-2", "a-3", "a-4"):
        close(f"db_{kind}_{as_name(id_)}", stored(kind, None), id_, "--json", before=["@bundle"])
        close(f"db_{kind}_{as_name(id_)}_force", stored(kind, None), id_, "--force", "--json", before=["@bundle"])
        close(f"db_{kind}_{as_name(id_)}_next", stored(kind, None), id_, "--force", "--suggest-next", "--json", before=["@bundle"])
    close(f"db_{kind}_all", stored(kind, None), "a-4", "a-3", "a-2", "a-1", "--json", before=["@bundle"])
    lines = BYTES[DATABASES[kind]["issues.jsonl"]].decode().splitlines()
    for id_ in ("a-2", "a-4"):
        close(f"db_{kind}_moved_{as_name(id_)}", stored(kind, jsonl(*reversed(lines))), id_, "--json", before=["@bundle"])
        close(f"db_{kind}_moved_{as_name(id_)}_no_import", stored(kind, jsonl(*reversed(lines))), id_, "--json", "--no-auto-import", before=["@bundle"])
    close(f"db_{kind}_moved_next", stored(kind, jsonl(*reversed(lines))), "a-1", "--force", "--suggest-next", "--json", before=["@bundle"])


# ---- S17: `create`, whose id is made of its text and of the clock
def create(name, text, *words, before=()):
    case("create_" + name, text, [*before, "create", *words])


def id_of(title, nonce=0, size=3, slug="", description="", creator="unknown"):
    """The id that `br` gives an issue at the oracle's time (S17.3, S17.4)."""
    fields = (title, description, creator, str(1790000000 * 10**9), str(nonce))
    number, text = int.from_bytes(hashlib.sha256("".join(f"{len(one.encode())}:{one}" for one in fields).encode()).digest()[:8], "big"), ""
    for _ in range(size):
        number, digit = divmod(number, 36)
        text = "0123456789abcdefghijklmnopqrstuvwxyz"[digit] + text
    return f"zz-{slug}{'-' * bool(slug)}{text}"


def crowd(count, *more, **fields):
    return jsonl(*(issue(f"a-{n}", **fields) for n in range(1, count + 1)), *more)


BURIED = {"status": "tombstone", "deleted_at": "2026-01-03T03:04:05Z"}
SHUT_ONE = {"status": "closed", "closed_at": "2026-01-03T03:04:05Z"}
TEN = [issue(id_of("New", nonce)) for nonce in range(10)]
for name, text, words in (
        # What is said, and where the title stands
        ("plain", ONE, ["New one"]), ("empty_file", "", ["New"]), ("title_option", ONE, ["--title", "New one"]), ("both_titles", ONE, ["One", "--title", "Two"]),
        ("no_title", ONE, []), ("title_empty", ONE, [""]), ("title_option_empty", ONE, ["--title", ""]), ("title_blank", ONE, ["  "]), ("title_padded", ONE, [" New "]),
        ("title_500", ONE, ["n" * 500]), ("title_501", ONE, ["n" * 501]), ("title_wide_500", ONE, ["\u00e9" * 500]), ("title_lines", ONE, ["New\nline"]),
        ("title_escapes", ONE, ['q"b\\s/ \t\x01\x7f \u00e9 \U0001f600 \u2028 </script>']), ("two_words", ONE, ["New", "one"]),
        # Every field
        ("all", PAIR, ["New", "-t", "bug", "-p", "1", "-d", "text", "-a", "ann", "--owner", "bob", "-l", "x,y", "--parent", "a-1", "--deps", "a-2", "-e", "30",
                       "--external-ref", "gh-1", "-s", "in_progress", "--acceptance-criteria", "ac", "--prerequisites", "pre"]),
        ("description_empty", ONE, ["New", "-d", ""]), ("description_blank", ONE, ["New", "-d", "  "]), ("description_lines", ONE, ["New", "-d", "- a\n- b\r\n"]),
        ("description_wide", ONE, ["New", "-d", "Gr\u00f6\u00dfe"]), ("body", ONE, ["New", "--body", "text"]), ("acceptance", ONE, ["New", "--acceptance", "- [ ] x"]),
        ("description_dash", ONE, ["New", "--description", "-x"]), ("description_long", ONE, ["New", "-d", "x" * 102400]), ("description_too_long", ONE, ["New", "-d", "x" * 102401]),
        ("acceptance_empty", ONE, ["New", "--acceptance-criteria", ""]), ("prerequisites_empty", ONE, ["New", "--prerequisites", ""]),
        ("prerequisites_dash", ONE, ["New", "--prerequisites", "- x"]),
        ("priority_p1", ONE, ["New", "-p", "P1"]), ("priority_small_p", ONE, ["New", "-p", "p0"]), ("priority_blank", ONE, ["New", "-p", " 1"]), ("priority_bad", ONE, ["New", "-p", "7"]),
        ("priority_word", ONE, ["New", "-p", "high"]), ("priority_empty", ONE, ["New", "-p", ""]),
        ("type_capital", ONE, ["New", "-t", "BUG"]), ("type_blank", ONE, ["New", "-t", "bug "]), ("type_empty", ONE, ["New", "-t", ""]), ("type_custom", ONE, ["New", "-t", "Spike"]),
        ("type_50", ONE, ["New", "-t", "t" * 50]), ("type_51", ONE, ["New", "-t", "t" * 51]),
        ("closed", ONE, ["New", "-s", "closed"]), ("status_capital", ONE, ["New", "-s", "Closed"]), ("status_dash", ONE, ["New", "-s", "in-progress"]), ("status_done", ONE, ["New", "-s", "done"]),
        ("status_other", ONE, ["New", "-s", "bogus"]), ("status_empty", ONE, ["New", "-s", ""]), ("status_blank_in", ONE, ["New", "-s", "a b"]), ("status_deferred", ONE, ["New", "-s", "deferred"]),
        ("tombstone", ONE, ["New", "-s", "tombstone"]), ("estimate_0", ONE, ["New", "-e", "0"]), ("estimate_minus", ONE, ["New", "--estimate=-5"]),
        ("estimate_most", ONE, ["New", "-e", "2147483647"]), ("estimate_too_large", ONE, ["New", "-e", "2147483648"]), ("estimate_plus", ONE, ["New", "-e", "+5"]),
        ("estimate_word", ONE, ["New", "-e", "x"]), ("assignee_empty", ONE, ["New", "-a", ""]), ("assignee_200", ONE, ["New", "-a", "a" * 200]), ("assignee_201", ONE, ["New", "-a", "a" * 201]),
        ("owner_empty", ONE, ["New", "--owner", ""]), ("owner_201", ONE, ["New", "--owner", "a" * 201]),
        ("ref_empty", ONE, ["New", "--external-ref", ""]), ("ref_blank", ONE, ["New", "--external-ref", " x "]), ("ref_200", ONE, ["New", "--external-ref", "r" * 200]),
        ("ref_201", ONE, ["New", "--external-ref", "r" * 201]), ("ref_taken", jsonl(issue("a-1", external_ref="gh-1")), ["New", "--external-ref", "gh-1"]),
        ("ref_taken_by_gone", jsonl(issue("a-1", external_ref="gh-1", **BURIED)), ["New", "--external-ref", "gh-1"]),
        ("actor", ONE, ["New", "--actor", "zoe"]), ("actor_empty", ONE, ["New", "--actor", ""]), ("actor_200", ONE, ["New", "--actor", "z" * 200]), ("actor_201", ONE, ["New", "--actor", "z" * 201]),
        ("attribution", ONE, ["New", "--agent-name", "n", "--harness", "h", "--model", "m"]), ("two_faults", ONE, ["", "-p", "9", "-t", ""]),
        # Labels
        ("labels", ONE, ["New", "--labels", "b,a"]), ("labels_two", ONE, ["New", "-l", "b", "-l", "a,b"]), ("labels_blanks", ONE, ["New", "-l", " a , b "]), ("labels_empty", ONE, ["New", "-l", ""]),
        ("labels_empty_part", ONE, ["New", "-l", "a,,b"]), ("labels_colon", ONE, ["New", "-l", "a:b,provides:x"]), ("labels_capital", ONE, ["New", "-l", "B,a,A"]),
        ("labels_50", ONE, ["New", "-l", "a" * 50]), ("labels_51", ONE, ["New", "-l", "a" * 51]), ("label_bad", ONE, ["New", "-l", "a b"]), ("label_wide", ONE, ["New", "-l", "\u00e9"]),
        # How long the hash is, and ids that are taken
        ("count_163", crowd(163), ["New"]), ("count_164", crowd(164), ["New"]), ("count_983", crowd(983), ["New"]), ("count_984", crowd(984), ["New"]),
        ("count_164_gone", crowd(164, **BURIED), ["New"]), ("count_163_and_wisp", crowd(163, issue("a-wisp-1")), ["New"]),
        ("taken", jsonl(issue("a-1"), TEN[0]), ["New"]), ("taken_twice", jsonl(issue("a-1"), *TEN[:2]), ["New"]), ("taken_by_gone", jsonl(issue("a-1"), TEN[0] | BURIED), ["New"]),
        ("taken_nine", jsonl(*TEN[:9]), ["New"]), ("taken_ten", jsonl(*TEN), ["New"]), ("taken_ten_and_longer", jsonl(*TEN, issue(id_of("New", 0, 4))), ["New"]),
        ("taken_slug", jsonl(issue("a-1"), issue(id_of("New", slug="thing"))), ["New", "--slug", "thing"]), ("taken_without_slug", jsonl(TEN[0]), ["New", "--slug", "thing"]),
        # Slugs
        ("slug", ONE, ["New", "--slug", "My Thing!"]), ("slug_empty", ONE, ["New", "--slug", "!!"]), ("slug_nothing", ONE, ["New", "--slug", ""]), ("slug_long", ONE, ["New", "--slug", "abcdefghi-" * 6]),
        ("slug_49", ONE, ["New", "--slug", "a" * 49]), ("slug_cut_at_dash", ONE, ["New", "--slug", "a" * 47 + "-b"]), ("slug_wide", ONE, ["New", "--slug", "\u00dcber Gr\u00f6\u00dfe"]),
        ("slug_digits", ONE, ["New", "--slug", "42"]), ("slug_dashes", ONE, ["New", "--slug=--a__b--"]), ("slug_with_parent", ONE, ["New", "--slug", "thing", "--parent", "a-1"]),
        # One that makes a wisp's id
        ("slug_wisp", ONE, ["New", "--slug", "wisp"]), ("slug_wisp_in", ONE, ["New", "--slug", "A wisp b"]), ("slug_wisps", ONE, ["New", "--slug", "wisps"]),
        ("slug_wisp_deps_missing", ONE, ["New", "--slug", "wisp", "--deps", "a-9"]), ("slug_wisp_beside", jsonl(issue("a-1"), issue("a-wisp-2")), ["New", "--slug", "wisp"]),
        ("wisp_beside_deps_missing", jsonl(issue("a-1"), issue("a-wisp-2")), ["New", "--deps", "a-9"]),
        # Children
        ("parent", ONE, ["Child", "--parent", "a-1"]), ("parent_capital", ONE, ["Child", "--parent", "A-1"]), ("parent_missing", ONE, ["Child", "--parent", "a-9"]),
        ("parent_empty", ONE, ["Child", "--parent", ""]), ("parent_part_of_id", jsonl(issue("a-xyz"), issue("a-2")), ["Child", "--parent", "xyz"]),
        ("parent_padded", ONE, ["Child", "--parent", " a-1 "]), ("parent_wisp", jsonl(issue("a-1"), issue("a-wisp-2")), ["Child", "--parent", "a-wisp-2"]),
        ("parent_closed", jsonl(issue("a-1", **SHUT_ONE)), ["Child", "--parent", "a-1"]), ("parent_gone", jsonl(issue("a-1", **BURIED)), ["Child", "--parent", "a-1"]),
        ("parent_missing_two_faults", ONE, ["Child", "--parent", "a-9", "-s", "bogus"]), ("parent_and_closed", ONE, ["Child", "-s", "closed", "--parent", "a-1"]),
        ("child_third", jsonl(issue("a-1"), issue("a-1.1"), issue("a-1.4.2")), ["Child", "--parent", "a-1"]), ("child_of_child", jsonl(issue("a-1"), issue("a-1.1")), ["Child", "--parent", "a-1.1"]),
        ("child_deep", jsonl(*(issue("a-1" + ".1" * n) for n in range(4))), ["Child", "--parent", "a-1.1.1.1"]), ("child_zeros", jsonl(issue("a-1"), issue("a-1.007")), ["Child", "--parent", "a-1"]),
        ("child_gap", jsonl(issue("a-1"), issue("a-1.1"), issue("a-1.9")), ["Child", "--parent", "a-1"]), ("child_gone_counts", jsonl(issue("a-1"), issue("a-1.4", **BURIED)), ["Child", "--parent", "a-1"]),
        ("child_greatest", jsonl(issue("a-1"), issue("a-1.4294967295")), ["Child", "--parent", "a-1"]), ("child_last", jsonl(issue("a-1"), issue("a-1.4294967294")), ["Child", "--parent", "a-1"]),
        ("child_grandchild_alone", jsonl(issue("a-1"), issue("a-1.4.2")), ["Child", "--parent", "a-1"]), ("child_other_parent", jsonl(issue("a-1"), issue("a-11.5")), ["Child", "--parent", "a-1"]),
        ("child_wisp_counts_not", jsonl(issue("a-1"), issue("a-1.7", ephemeral=True)), ["Child", "--parent", "a-1"]),
        # Dependencies
        ("deps", PAIR, ["New", "--deps", "a-2,a-1"]), ("deps_types", PAIR, ["New", "--deps", "discovered-from:a-1,blocks:a-2"]), ("deps_blocked_by", PAIR, ["New", "--deps", "blocked-by:a-1"]),
        ("deps_missing", PAIR, ["New", "--deps", "a-7"]), ("deps_external", PAIR, ["New", "--deps", "external:x:y"]), ("deps_external_typed", PAIR, ["New", "--deps", "blocks:external:x:y"]),
        ("deps_twice", PAIR, ["New", "--deps", "a-1,a-1"]), ("deps_two_types", PAIR, ["New", "--deps", "blocks:a-1,related:a-1"]), ("deps_and_parent", PAIR, ["New", "--parent", "a-1", "--deps", "a-1"]),
        ("deps_parent_child", PAIR, ["New", "--deps", "parent-child:a-1"]), ("deps_parent_child_and_parent", PAIR, ["New", "--parent", "a-1", "--deps", "parent-child:a-2"]),
        ("deps_no_type", PAIR, ["New", "--deps", ":a-1"]), ("deps_no_id", PAIR, ["New", "--deps", "blocks:"]), ("deps_blanks", PAIR, ["New", "--deps", " a-1 , blocks : a-2 "]),
        # 12-26: an id is trimmed again where it is looked up, so only an `external:` target shows the first trim (two wrong specs,
        # create_need_id_with_blanks and ..._behind_a_kind_with_blanks, passed every case)
        ("deps_external_blanks", PAIR, ["New", "--deps", " external:x:y "]), ("deps_external_typed_blanks", PAIR, ["New", "--deps", "blocks: external:x:y "]),
        ("deps_unknown_type", PAIR, ["New", "--deps", "bogus:a-1"]), ("deps_empty", PAIR, ["New", "--deps", ""]), ("deps_empty_part", PAIR, ["New", "--deps", "a-1,,a-2"]),
        ("deps_gone", jsonl(issue("a-1", **BURIED)), ["New", "--deps", "a-1"]), ("deps_closed", jsonl(issue("a-1", **SHUT_ONE)), ["New", "--deps", "a-1"]),
        ("deps_wisp", jsonl(issue("a-1"), issue("a-wisp-2")), ["New", "--deps", "a-wisp-2"]), ("deps_part_of_id", jsonl(issue("a-xyz")), ["New", "--deps", "xyz"]),
        ("deps_title", PAIR, ["New", "--deps", "A-2"]), ("deps_parent_and_two", jsonl(issue("a-1"), issue("a-2"), issue("a-3")), ["New", "--deps", "a-3,related:a-2", "--parent", "a-1"]),
        ("deps_capital_type", PAIR, ["New", "--deps", "Blocks:a-1,WAITS_FOR:a-2"]), ("deps_two_options", PAIR, ["New", "--deps", "a-1", "--deps", "related:a-2"]),
        # A ring: what the new issue waits for waits for its parent
        ("ring", jsonl(issue("a-1"), held("a-2", "a-1")), ["New", "--parent", "a-1", "--deps", "a-2"]), ("ring_long", jsonl(issue("a-1"), held("a-2", "a-3"), held("a-3", "a-1")), ["New", "--parent", "a-1", "--deps", "a-2"]),
        ("ring_none", jsonl(held("a-1", "a-2"), issue("a-2")), ["New", "--parent", "a-1", "--deps", "a-2"]),
        ("ring_related", jsonl(issue("a-1"), held("a-2", "a-1", "related")), ["New", "--parent", "a-1", "--deps", "a-2"]), ("ring_elsewhere", jsonl(held("a-1", "a-2"), held("a-2", "a-1")), ["New", "--deps", "a-1"]),
        ("ring_of_parents", jsonl(issue("a-1"), held("a-2", "a-1", "parent-child")), ["New", "--parent", "a-2", "--deps", "a-1"]),
        ("ring_by_type", jsonl(issue("a-1"), held("a-2", "a-1")), ["New", "--deps", "parent-child:a-1,a-2"]),
        # What the first version refuses
        ("ephemeral", ONE, ["New", "--ephemeral"]), ("due", ONE, ["New", "--due", "2027-01-01"]), ("defer", ONE, ["New", "--defer", "2027-01-01"]), ("dry", ONE, ["New", "--dry-run"]),
        ("due_bad", ONE, ["New", "--due", "bogus"]), ("defer_bad", ONE, ["New", "--defer", "bogus"]), ("context_bad", ONE, ["New", "--agent-context", "{"]),
        ("ephemeral_deps_missing", ONE, ["New", "--ephemeral", "--deps", "a-9"]), ("dry_deps_missing", ONE, ["New", "--dry-run", "--deps", "a-9"]), ("dry_no_title", ONE, ["--dry-run"]),
        ("context", ONE, ["New", "--agent-context", "{}"]), ("wisp_beside", jsonl(issue("a-1"), issue("a-wisp-1")), ["New"]), ("refused_file", ONE + "{\n", ["New"])):
    create(name, text, *words, "--json")
    create(name + "_no_db", text, *words, "--json", "--no-db")
# In words, and quietly
for name, words in {"human": [], "silent": ["--silent"], "silent_json": ["--silent", "--json"], "quiet": ["-q"], "quiet_json": ["-q", "--json"], "quiet_silent": ["-q", "--silent"],
                    "robot": ["--robot"], "human_no_db": ["--no-db"], "silent_no_db": ["--silent", "--no-db"], "human_dry": ["--dry-run", "-l", "x", "--parent", "a-1", "--deps", "a-1"]}.items():
    create(name, ONE, "New one", *words)
create("human_escapes", ONE, "a\tb\nc\x1b[1m\x7f\u00e9\u202e")
create("human_child", ONE, "Child", "--parent", "a-1")
create("silent_child", ONE, "Child", "--parent", "a-1", "--silent")
for name, words in {"tty": [], "tty_plain": ["@TERM=dumb"], "tty_no_color": ["@NO_COLOR=1"]}.items():
    create(name, ONE, "New one", before=["@tty", *words])
create("tty_json", ONE, "New one", "--json", before=["@tty"])
create("tty_silent", ONE, "New one", "--silent", before=["@tty"])
create("env_json", ONE, "New one", before=["@BR_OUTPUT_FORMAT=json"])
create("env_toon", ONE, "New one", "--silent", before=["@BR_OUTPUT_FORMAT=toon"])
create("env_user", ONE, "New one", "--json", before=["@USER=u1"])
create("env_actor", ONE, "New one", "--json", before=["@BD_ACTOR=u0", "@USER=u1"])
create("attribution_env", ONE, "New one", "--json", before=["@BR_AGENT_NAME=n", "@BR_HARNESS=h", "@BR_MODEL=m"])
# The options as clap reads them
for name, words in {"glued": ["New", "-tbug", "-p1", "-dtext", "-aann", "-lx", "-e5", "-sopen"], "equals": ["New", "--type=bug", "--priority=1", "--description=text", "--labels=x", "--deps=a-1", "--slug=s"],
                    "title_equals": ["--title=New"], "dashes": ["--", "-New"], "twice": ["New", "-p", "1", "-p", "2"], "unknown": ["New", "--sender", "x"], "help": ["--help"], "lock_timeout": ["New", "--lock-timeout", "0"],
                    "no_import": ["New", "--no-auto-import"], "no_flush": ["New", "--no-auto-flush"], "allow_stale": ["New", "--allow-stale"], "no_daemon": ["New", "--no-daemon"], "no_color": ["New", "--no-color"],
                    "assignee_dash": ["New", "-a", "-x"], "session": ["New", "--session", "s"], "design": ["New", "--design", "x"], "notes": ["New", "--notes", "x"], "file_and_title": ["New", "-f", "none.md"],
                    "file": ["-f", "none.md"], "label": ["New", "--label", "x"], "issue_type": ["New", "--issue-type", "bug"]}.items():
    create("opt_" + name, ONE, *words, "--json")
create("opt_file_there", configured("", **{"new.md": "## One\n\n### Description\ntext\n"}), "-f", ".beads/new.md", "--json", before=["@bundle"])
# The text of a file
for name, words, more in (("file", ["--description-file", ".beads/note.txt"], {"note.txt": "from a file\n"}), ("file_missing", ["--description-file", "none"], {}),
                          ("file_not_utf8", ["--description-file", ".beads/note.txt"], {"note.txt": "hex:61ff"}), ("file_empty", ["--description-file", ".beads/note.txt"], {"note.txt": ""}),
                          ("file_and_text", ["--description-file", ".beads/note.txt", "-d", "x"], {"note.txt": "f"}), ("file_nul", ["--description-file", ".beads/note.txt"], {"note.txt": "hex:610062"}),
                          ("file_long", ["--description-file", ".beads/note.txt"], {"note.txt": "x" * 102400}), ("file_too_long", ["--description-file", ".beads/note.txt"], {"note.txt": "x" * 102401})):
    create("text_" + name, configured("", **more), "New", *words, "--json", before=["@bundle"])
    create(f"text_{name}_no_db", configured("", **more), "New", *words, "--json", "--no-db", before=["@bundle"])
create("text_stdin", ONE, "New", "--description-file", "-", "--json", before=["@stdin=- from stdin\n"])
create("text_stdin_not_utf8", ONE, "New", "--description-file", "-", "--json", before=["@stdin=hex:ff"])
# The prefix (S17.2): the configured one, or that of the first issue whose status isn't `tombstone`
for name, config in {"other": "issue_prefix: Proj\n", "dash": "issue-prefix: p-q\n", "quoted": "issue_prefix: 'p q!'\n", "double": 'issue_prefix: "p.q-"\n', "comment": "issue_prefix: pq # old\n",
                     "number": "issue_prefix: 007\n", "exponent": "issue_prefix: 1e3\n", "word": "issue_prefix: true\n", "null": "issue_prefix: null\n", "nothing": "issue_prefix:\n", "none": "", "commented": "# issue_prefix: pq\n",
                     "both_same": "issue_prefix: pq\nissue-prefix: pq\n", "short_key": "prefix: pq\n", "short_key_same": "issue_prefix: pq\nprefix: pq\n", "capital_key": "Issue_Prefix: pq\n", "long": "issue_prefix: " + "p" * 70 + "\n",
                     "long_64": "issue_prefix: " + "p" * 64 + "\n", "cut_at_sign": "issue_prefix: " + "p" * 63 + "-q\n", "signs": "issue_prefix: a_b.c:d#e\n", "unusable": "issue_prefix: '!!'\n", "wide": "issue_prefix: \u00fcber\n",
                     "priority": "issue_prefix: zz\ndefault_priority: 1\n", "type": "issue_prefix: zz\ndefault_type: bug\n", "hash": "issue_prefix: zz\nmin_hash_length: 5\n", "hash_most": "issue_prefix: zz\nmax_hash_length: 4\n",
                     "chance": "issue_prefix: zz\nmax_collision_prob: 0.01\n", "wisp": "issue_prefix: b-wisp\n", "wisp_alone": "issue_prefix: wisp\n",
                     "crlf": "issue_prefix: pq\r\n", "quoted_key": '"issue_prefix": pq\n', "next_line": "issue_prefix:\n  pq\n", "escaped": 'issue_prefix: "p\\x71"\n', "quote_in": "issue_prefix: 'p''q'\n",
                     "nested": "x:\n  issue_prefix: pq\n", "tagged": "issue_prefix: !!str pq\n", "block": "issue_prefix: |\n  pq\n"}.items():
    create("prefix_" + name, bundle(**{"issues.jsonl": ONE, "config.yaml": config}), "New", "--json", before=["@bundle"])
    create(f"prefix_{name}_no_db", bundle(**{"issues.jsonl": ONE, "config.yaml": config}), "New", "--json", "--no-db", before=["@bundle"])
for name, text in {"first": jsonl(issue("b-2"), issue("a-1")), "two_dashes": jsonl(issue("my-proj-1")), "sign_at_end": jsonl(issue("p_-1")), "sign_alone": jsonl(issue("_-1")), "gone_first": jsonl(issue("b-2", **BURIED), issue("a-1")),
                   "gone_capital": jsonl(issue("b-2", **(BURIED | {"status": "Tombstone"})), issue("a-1")), "gone_all": jsonl(issue("b-2", **BURIED)), "wisp_first": jsonl(issue("b-wisp-2"), issue("a-1")),
                   "wisp_field_first": jsonl(issue("b-2", ephemeral=True), issue("a-1")), "no_status": jsonl({"id": "b-2", "title": "B", "created_at": T, "updated_at": T}), "blank_line_first": "\n" + jsonl(issue("b-2"), issue("a-1")),
                   "slugged": jsonl(issue("b-thing-x1y"))}.items():
    for config in ("", "issue_prefix: zz\n")[name == "gone_all":]:  # else the folder's name makes one, and that is another one in each run
        create(f"prefix_file_{name}{'_configured' * bool(config)}", bundle(**{"issues.jsonl": text, "config.yaml": config}), "New", "--json", before=["@bundle"])
        create(f"prefix_file_{name}{'_configured' * bool(config)}_no_db", bundle(**{"issues.jsonl": text, "config.yaml": config}), "New", "--json", "--no-db", before=["@bundle"])
create("prefix_env", ONE, "New", "--json", before=["@BD_ISSUE_PREFIX=pq"])
create("prefix_env_no_db", ONE, "New", "--json", "--no-db", before=["@BD_ISSUE_PREFIX=pq"])
create("prefix_home", configured("", home={".config/beads/config.yaml": "issue_prefix: pq\n"}), "New", "--json", before=["@bundle"])
create("priority_env", ONE, "New", "--json", before=["@BD_DEFAULT_PRIORITY=0"])
create("priority_home", configured("", home={".config/beads/config.yaml": "default_priority: 0\n"}), "New", "--json", before=["@bundle"])
# Ids that begin as a child's does, and have a longer prefix
for name, others in (("other_prefix", ("a-1.2-x",)), ("other_prefix_beside", ("a-1.1", "a-1.4.2-x")), ("other_prefix_child", ("a-1.4.2-x",)),
                     ("other_prefix_dash", ("a-1.-3",)), ("other_prefix_large", ("a-1.4294967296.2-x",)), ("other_prefix_sign", ("a-1.2:5-x", "a-1.007#1.a-x")),
                     ("other_prefix_greatest", ("a-1.4294967295.2-x",)), ("other_prefix_almost", ("a-1.4294967294.2-x",))):
    create(f"child_{name}", ONE + jsonl(*map(issue, others)), "Child", "--parent", "a-1", "--json")
    create(f"child_{name}_no_db", ONE + jsonl(*map(issue, others)), "Child", "--parent", "a-1", "--json", "--no-db")
create("prefix_of_a_child", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: pq\n"}), "New", "--parent", "a-1", "--json", before=["@bundle"])
# The folder
create("policy", configured("", **{"policy.yaml": "workflow:\n  statuses: [open, in_progress]\n"}), "New", "--json", before=["@bundle"])
create("policy_broken", configured("", **{"policy.yaml": "a: b: c\n"}), "New", "--json", before=["@bundle"])
create("policy_empty", configured("", **{"policy.yaml": "# nothing\n"}), "New", "--json", before=["@bundle"])
create("inherited", configured("inherited_context:\n  - x\n"), "New", "--json", before=["@bundle"])
create("below", configured(""), "New", "--json", before=["@bundle", "@in=sub"])
create("no_file", bundle(), "New", "--json", before=["@bundle"])
create("no_file_no_db", bundle(), "New", "--json", "--no-db", before=["@bundle"])
# The database: `br` asks it for the prefix, if the file's configuration has none, and for the number of a child. Of an older
# schema it makes a new one from the file, and asks that.
NONE = {"config.yaml": ""}
for kind in ("prefixed", "prefixed_empty", "prefixed_unusable", "prefixed_again"):
    text = stored(kind, None, **NONE)
    case(f"db_list_{kind}", text, ["@bundle", *LIST, "--all"])
    case(f"db_show_{kind}", text, ["@bundle", "show", "a-2", "--json"])
    case(f"db_ready_{kind}", text, ["@bundle", "--json", "ready"])
    case(f"db_comments_{kind}", text, ["@bundle", "comments", "a-3", "--json"])
    add(f"db_{kind}", text, "a-2", "hi", "--json", before=["@bundle"])
    # `query list` loads no configuration, but where the file has changed since the database took it, as after a write with
    # --no-db, its import checks the prefix as `list`'s does (bdr-ps9.2.5)
    case(f"db_query_list_{kind}", text, ["@bundle", "query", "list", "--json"])
    grown = stored(kind, jsonl(*BYTES[DATABASES[kind]["issues.jsonl"]].decode().splitlines(), issue("a-9", title="New")), **NONE)
    case(f"db_query_list_{kind}_grown", grown, ["@bundle", "query", "list", "--json"])
    if kind == "prefixed_unusable":
        case(f"db_query_list_{kind}_grown_text", grown, ["@bundle", "query", "list"])
        case(f"db_query_list_{kind}_grown_no_import", grown, ["@bundle", "query", "list", "--json", "--no-auto-import"])
    if kind in ("prefixed_empty", "prefixed_unusable"):
        # The other reads that load no configuration check the prefix only where they import, as `query list` does (S13.1.1)
        for name, words in (("count", ["count"]), ("stale", ["stale"]), ("lint", ["lint"]), ("changelog", ["changelog"]),
                            ("label_list_all", ["label", "list-all"])):
            case(f"db_{name}_{kind}", text, ["@bundle", *words, "--json"])
            case(f"db_{name}_{kind}_grown", grown, ["@bundle", *words, "--json"])
for kind in ("rich", "rich_prefix", "prefixed", "prefixed_none", "prefixed_empty", "prefixed_unusable", "prefixed_again", "prefixed_twice",
             "prefixed_short", "defaulted"):
    # With two keys that name a prefix, chance picks one in each run of `br`: no golden can hold that. (Three equal runs came out once
    # in four times. Twelve showed it.)
    if kind not in ("prefixed_twice", "prefixed_short"):
        create(f"db_{kind}", stored(kind, None, **NONE), "New", "--json", before=["@bundle"])
    if kind != "prefixed_short":
        create(f"db_{kind}_configured", stored(kind, None), "New", "--json", before=["@bundle"])
    create(f"db_{kind}_no_db", stored(kind, None, **NONE), "New", "--json", "--no-db", before=["@bundle"])
    create(f"db_{kind}_aged_12", stored(kind, None, **NONE | aged(kind, 12)), "New", "--json", before=["@bundle"])
turned = jsonl(*reversed(BYTES[DATABASES["numbered"]["issues.jsonl"]].decode().splitlines()))
for id_ in ("a-3", "a-4", "a-5"):
    create(f"db_numbered_{as_name(id_)}", stored("numbered", None), "Child", "--parent", id_, "--json", before=["@bundle"])
    create(f"db_numbered_moved_{as_name(id_)}", stored("numbered", turned), "Child", "--parent", id_, "--json", before=["@bundle"])
# The id of an issue without a parent may also begin as a child's of a-3 does.
create("db_numbered_prefix_with_dot", stored("numbered", None, **{"config.yaml": "issue_prefix: a-3.b\n"}), "New", "--json", before=["@bundle"])
create("db_numbered_moved_no_import", stored("numbered", turned), "Child", "--parent", "a-3", "--json", "--no-auto-import", before=["@bundle"])
create("db_numbered_no_db", stored("numbered", None), "Child", "--parent", "a-3", "--json", "--no-db", before=["@bundle"])
create("db_numbered_aged_12", stored("numbered", None, **aged("numbered", 12)), "Child", "--parent", "a-3", "--json", before=["@bundle"])
for kind in ("clean", "settled", "newer", "kept", "dirty", "wide", "loose", "older_plain", "version_0", "version_12", "version_18", "version_20"):
    text = None if "issues.jsonl" in DATABASES[kind] else ONE
    create(f"db_{kind}", stored(kind, text), "New", "--json", before=["@bundle"])
    create(f"db_{kind}_child", stored(kind, text), "Child", "--parent", "a-1", "--json", before=["@bundle"])
    create(f"db_{kind}_unconfigured", stored(kind, text, **NONE), "New", "--json", before=["@bundle"])
for word in ("no_auto_import", "allow_stale", "no_auto_flush"):
    create("db_clean_" + word, stored("clean", ONE), "New", "--json", "--" + word.replace("_", "-"), before=["@bundle"])
create("db_other_file", stored("clean", OTHER), "New", "--json", before=["@bundle"])
create("db_other_file_unconfigured", stored("clean", OTHER, **NONE), "New", "--json", before=["@bundle"])
for name, text in CHANGED.items():
    create("db_lived_agreed_" + name, stored("lived_agreed", text), "New", "--json", before=["@bundle"])
    create("db_lived_agreed_" + name + "_child", stored("lived_agreed", text), "Child", "--parent", "a-1", "--json", before=["@bundle"])

# The clock of all cases above stands at a whole second. A real one doesn't: what a write makes of a fraction, with three, six and
# nine digits, in the file, the answer, an id and the history's names
for name, fraction in (("half", "5"), ("micro", "000001"), ("five_digits", "12345"), ("nano", "000000001"), ("nines", "999999999")):
    at = "@clock=1790000000." + fraction
    for more in ((), ("--no-db",)):
        tail = "_no_db" * bool(more)
        add(f"clock_{name}{tail}", ONE, "a-1", "hi", "--json", *more, before=[at])
        update(f"clock_{name}{tail}", ONE, "a-1", "--title", "New", "--json", *more, before=[at])
        update(f"clock_{name}_claim{tail}", ONE, "a-1", "--claim", "--json", *more, before=[at])
        close(f"clock_{name}{tail}", ONE, "a-1", "--json", *more, before=[at])
        create(f"clock_{name}{tail}", ONE, "New", "--json", *more, before=[at])
        create(f"clock_{name}_closed{tail}", ONE, "New", "-s", "closed", "--deps", "a-1", "--json", *more, before=[at])
    update(f"clock_{name}_and_closed", ONE, "a-1", "-s", "closed", "--json", before=[at])
    sync(f"clock_{name}", bundle(**{"issues.jsonl": ONE}), before=("@bundle", at))
    sync(f"clock_{name}_db_clean", stored("clean", ONE), before=("@bundle", at))
    update(f"clock_{name}_comment", ONE, "a-1", "-s", "in_progress", "--transition-comment", "hi", "--json", before=[at])
    update(f"clock_{name}_comment_no_db", ONE, "a-1", "-s", "in_progress", "--transition-comment", "hi", "--json", "--no-db", before=[at])
    close(f"clock_{name}_comment", ONE, "a-1", "--transition-comment", "hi", "--json", before=[at])
    update(f"clock_{name}_db_clean", stored("clean", ONE), "a-1", "--title", "New", "--json", before=["@bundle", at])
    add(f"clock_{name}_human", ONE, "a-1", "hi", before=[at])
    add(f"clock_{name}_db_clean", stored("clean", ONE), "a-1", "hi", "--json", before=["@bundle", at])
    # The comments of one second stand in the order of their dates: the new one has the whole second
    add(f"clock_{name}_among", jsonl(issue("a-1", comments=[comment("a-1", id=1, created_at="2026-09-21T14:13:20.1Z"),
                                                            comment("a-1", id=2, created_at="2026-09-21T14:13:20Z")])), "a-1", "hi", "--json", before=[at])
# A deferral that ends in the same second
for name, until in (("before", "499999999"), ("then", "5"), ("after", "500000001")):
    text = jsonl(issue("a-1", defer_until=f"2026-09-21T14:13:20.{until}Z"))
    update(f"claim_defer_clock_{name}", text, "a-1", "--claim", "--json", before=["@clock=1790000000.5"])
    case(f"ready_clock_defer_{name}", text, ["@clock=1790000000.5", *READY])
# `br` asks its database for the second, and that rounds by a day as an f64: found by halving, for these seconds
for second, until, first in ((1790000000, "2026-09-21T14:13:21Z", 999510885), (1789999999, "2026-09-21T14:13:20Z", 999516607), (1790000003, "2026-09-21T14:13:24Z", 999494911),
                             (2000000001, "2033-05-18T03:33:22Z", 999500871)):
    for name, nanos in (("before", first - 1), ("from", first), ("last", 999999999)):
        case(f"ready_clock_rounds_{second % 10000}_{name}", jsonl(issue("a-1", defer_until=until)), [f"@clock={second}.{nanos:09}", *READY])
# No second belongs to the next day, unless the day itself is rounded
for name, nanos in (("half", 500000000), ("late", 999600000), ("later", 999970000), ("last", 999999999)):
    for day, until in (("same", "2026-09-21T23:59:59Z"), ("next", "2026-09-22T00:00:00Z")):
        case(f"ready_clock_midnight_{name}_{day}", jsonl(issue("a-1", defer_until=until)), [f"@clock=1790035199.{nanos:09}", *READY])
for name, second in (("2013", 1380000000), ("2039", 2180000000), ("2060", 2850000000), ("2107", 4330000000)):
    case(f"ready_clock_in_{name}", ONE, [f"@clock={second}.9995", *READY])
    case(f"ready_clock_in_{name}_begun", ONE, [f"@clock={second}.998999999", *READY])
# The history by age, to the nanosecond: a copy made 5 seconds ago keeps `br` from another one, and one of 30 days goes
for name, stamp in (("least_under", "20260921_141315_500000001"), ("least", "20260921_141315_500000000"), ("least_over", "20260921_141315_499999999"),
                    ("most_under", "20260822_141320_500000001"), ("most", "20260822_141320_500000000"), ("most_over", "20260822_141320_499999999"),
                    ("later", "20260921_141320_500000001"), ("same", "20260921_141320_500000000")):
    add("history_clock_" + name, bundle(**{"issues.jsonl": ONE, **copies(stamp)}), "a-1", "hi", "--json", before=["@bundle", "@clock=1790000000.5"])
# The last moment whose nanoseconds fit an `i64`, and what an id is made of behind it. Then the first seconds of 1970
for name, at in (("last", "9223372036.854775807"), ("behind", "9223372036.854775808"), ("second_behind", "9223372037"), ("far", "9223372038.5"),
                 ("second", "1"), ("zero", "0")):
    for command, words in ((create, ("New",)), (add, ("a-1", "hi")), (close, ("a-1",))):
        command(f"clock_{name}", ONE, *words, "--json", before=["@clock=" + at])
        command(f"clock_{name}_no_db", ONE, *words, "--json", "--no-db", before=["@clock=" + at])

# What the planted bugs of S17 asked for
for name, text, words in (
        ("slug_prefix_long", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: " + "p" * 60 + "\n"}), ["New", "--slug", "thing"]),
        ("slug_prefix_longest", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: " + "p" * 64 + "\n"}), ["New", "--slug", "thing"]),
        ("slug_prefix_and_dash", bundle(**{"issues.jsonl": ONE, "config.yaml": "issue_prefix: " + "p" * 60 + "\n"}), ["New", "--slug", "ab cd"]),
        ("child_order", ONE + jsonl(issue("a-1.9"), issue("a-1.1")), ["Child", "--parent", "a-1"]),
        ("child_other_prefix_beside_dash", ONE + jsonl(issue("a-1.1"), issue("a-1.9-x")), ["Child", "--parent", "a-1"]),
        ("child_dash_beside_grandchild", ONE + jsonl(issue("a-1.4.2"), issue("a-1.9-x")), ["Child", "--parent", "a-1"]),
        ("status_alias", ONE, ["New", "-s", "InProgress"]), ("estimate_minus_zero", ONE, ["New", "--estimate=-0"]), ("acceptance_dash", ONE, ["New", "--acceptance-criteria", "-x"]),
        ("deps_second_missing", PAIR, ["New", "--deps", "a-1,a-7"]), ("deps_capital_kind", PAIR, ["New", "--deps", "Blocks:a-1,WAITS-FOR:a-2"]),
        ("ring_long_turned", jsonl(issue("a-1"), held("a-2", "a-1"), held("a-3", "a-2")), ["New", "--parent", "a-1", "--deps", "a-3"])):
    for more in ((), ("--no-db",)):
        create(name + "_no_db" * bool(more), text, *words, "--json", *more, before=["@bundle"] * text.startswith("{\".beads"))


# ---- An old database whose WAL has no index, for the other commands
for kind, files in (("unindexed", aged("settled", 12) | BARE), ("unindexed_row_twice", aged("row_twice", 12) | BARE), ("bare", aged("settled", 12) | {WAL: BARE[WAL]})):
    text = bundle(**{path: data for path, data in ({"issues.jsonl": own} | files).items() if data is not ...})
    for name, words in (("ready", ["--no-color", "ready"]), ("blocked", ["--no-color", "blocked"]), ("show", ["show", "a-1"]), ("search", ["search", "a"]), ("comments", ["comments", "a-1"]),
                        ("cycles", ["dep", "cycles"]), ("no_import", [*LIST[:1], "--no-auto-import"]),
                        ("fixed", [*LIST[:1], "--no-auto-import", "--no-auto-flush"]), ("no_db", [*LIST[:1], "--no-db"])):
        case(f"db_{name}_aged_{kind}", text, ["@bundle", *words, "--json"])
    sync(f"db_aged_{kind}", text, "--json")
    for word, flags in (("", []), ("_no_db", ["--no-db"])):
        update(f"db_aged_{kind}{word}", text, "a-1", "--status", "in_progress", "--json", *flags, before=["@bundle"])
        close(f"db_aged_{kind}{word}", text, "a-1", "--json", *flags, before=["@bundle"])
        create(f"db_aged_{kind}{word}", text, "New", "--json", *flags, before=["@bundle"])


# ---- What four planted bugs of the index of the WAL asked for
# `sync` beside an old database whose index is there, and `br` makes it anew
for name in ("unindexed_blank", "unindexed_salt", "unindexed_unmade", "unindexed_page_size", "unindexed_big", "unindexed_copies", "unindexed_sum", "bare_wal_right_size"):
    files = {path: data for path, data in ({"issues.jsonl": own} | aged("settled", 12) | UNINDEXED[name]).items() if data is not ...}
    sync(f"db_aged_{name}", bundle(**files), "--json")
# An index beside a WAL that is empty, shorter than its header, or gone
for name, wal in (("empty", ""), ("short", patched(SETTLED[WAL], (31, b""))), ("gone", ...)):
    thrice("db", f"aged_indexed_wal_{name}", aged("settled", 12) | {WAL: wal}, file=own)
    files = {path: data for path, data in ({"issues.jsonl": own} | aged("settled", 12) | {WAL: wal}).items() if data is not ...}
    sync(f"db_aged_indexed_wal_{name}", bundle(**files), "--json")
# The same beside a database of today's schema, and what the index's header may say
for name, change in UNINDEXED.items():
    sync(f"db_settled_{name}", bundle(**{path: data for path, data in ({"issues.jsonl": own} | SETTLED | change).items() if data is not ...}), "--json")
for kind in ("clean", "settled"):
    shm, old = DATABASES[kind][SHM], BYTES[DATABASES[kind][SHM]]
    for name, change in {"mark_2": index(shm, 12, b"\2"), "mark_2_none": index(shm, 12, b"\2" + old[13:16] + bytes(8)), "mark_0": index(shm, 12, b"\0"), "mark_0_none": index(shm, 12, b"\0" + old[13:16] + bytes(8)), "none": index(shm, 16, bytes(8)), "salt": index(shm, 32, b"\1\2\3\4"),
                         "none_salt": index(shm, 16, bytes(8) + old[24:32] + b"\1\2\3\4"), "stock": index(shm, 12, b"\1" + bytes(27))}.items():
        sync(f"db_{kind}_index_{name}", bundle(**{"issues.jsonl": ONE} | DATABASES[kind] | {SHM: change}), "--json")
# An index as SQLite makes it, which names no WAL, beside an old database and a WAL that has its header alone
STOCK = {WAL: BARE[WAL], SHM: index(SETTLED[SHM], 12, b"\1" + bytes(27))}
thrice("db", "aged_index_stock", aged("settled", 12) | STOCK, file=own)
sync("db_aged_index_stock", bundle(**{"issues.jsonl": own} | aged("settled", 12) | STOCK), "--json")


# ---- What three planted bugs of the last run asked for
# Moments where the steps of a float before 2059 and those after it round apart
for second, until, first in ((2495196430, "2049-01-25T14:07:11Z", 999506236), (2722882570, "2056-04-13T20:16:11Z", 999514342), (3015725485, "2065-07-25T05:31:26Z", 999500514)):
    for name, nanos in (("before", first - 1), ("from", first)):
        case(f"ready_clock_rounds_{second % 10000}_{name}", jsonl(issue("a-1", defer_until=until)), [f"@clock={second}.{nanos:09}", *READY])
# A value that begins with a dash: only an option for a longer text takes one. And a number below 0
FILTERS = ("status", "type", "assignee", "id", "label", "label-any", "exclude-label", "priority", "priority-min", "priority-max", "title-contains",
           "desc-contains", "notes-contains", "limit", "offset", "sort", "format", "fields")
WHO = ("agent-name", "harness", "model", "session", "actor", "lock-timeout", "db")
TEXTS = ("description", "body", "description-file", "acceptance-criteria", "acceptance", "prerequisites", "title", "type", "status", "priority", "assignee",
         "owner", "due", "defer", "estimate", "parent", "external-ref", "agent-context")
VALUED = {
    ("ready",): ("limit", "assignee", "label", "label-any", "exclude-label", "type", "priority", "sort", "parent", "epic", "format"),
    ("blocked",): ("limit", "type", "priority", "label", "format"), ("list",): FILTERS, ("search", "a"): FILTERS, ("show", "a-1"): ("format",),
    ("sync", "--flush-only"): ("error-policy", "export-parallelism", "orphans", "expect-plan-sha256", "resolve-source-id", "witness-chunk-lines",
                               "witness-parallelism"),
    ("update", "a-1"): (*TEXTS, *WHO, "design", "check-acceptance", "uncheck-acceptance", "add-acceptance", "notes", "append-notes",
                        "transition-comment", "if-unchanged", "add-label", "remove-label", "set-labels", "labels", "source-repo", "source-repo-path"),
    ("close", "a-1"): (*WHO, "reason", "transition-comment", "bypass-reason"), ("create", "New"): (*TEXTS, *WHO, "slug", "labels", "deps", "file"),
    ("comments", "add", "a-1", "hi"): ("file", "author", "message", "content", "actor", "lock-timeout", "db"),
}
COUNTS = ("limit", "offset", "priority", "priority-min", "priority-max", "estimate", "export-parallelism", "witness-chunk-lines", "witness-parallelism",
          "lock-timeout")
for words, options in VALUED.items():
    for option in options:
        words = ("create",) if words[0] == "create" and option == "title" else ("create", "New") if words[0] == "create" else words
        name = f"dash_{words[0]}_{option.replace('-', '_')}"
        # With a task of that name, else `br` has nothing to check or to open again
        task = {"check-acceptance": "- [ ] -x", "uncheck-acceptance": "- [x] -x"}.get(option)
        case(name, jsonl(issue("a-1", acceptance_criteria=task)) if task else ONE, [*words, "--" + option, "-x", "--json"])
        if option in COUNTS:
            case(name + "_below", ONE, [*words, "--" + option, "-1", "--json"])

# A prefix before the end of a line as Windows writes it: in quotes, null, none, and beside a comment
for name, config in {"quoted_crlf": "issue_prefix: 'pq'\r\n", "null_crlf": "issue_prefix: null\r\n", "nothing_crlf": "issue_prefix:\r\n", "comment_crlf": "issue_prefix: pq # old\r\n", "next_line_crlf": "issue_prefix:\r\n  pq\r\n"}.items():
    create("prefix_" + name, bundle(**{"issues.jsonl": ONE, "config.yaml": config}), "New", "--json", before=["@bundle"])
    create(f"prefix_{name}_no_db", bundle(**{"issues.jsonl": ONE, "config.yaml": config}), "New", "--json", "--no-db", before=["@bundle"])
# The database has the key `prefix` alone: `br` chooses between it and its own `issue_prefix` by chance, and here both say the same
MARKS = BYTES[DATABASES["prefixed_short"][MAIN]]
ALONE = {MAIN: patched(DATABASES["prefixed_short"][MAIN], *((at, b"issue_prefiy") for at in range(len(MARKS)) if MARKS.startswith(b"issue_prefix", at)))}
create("db_prefixed_short_alone_same", stored("prefixed_short", None, **ALONE | {"config.yaml": "issue_prefix: row\n"}), "New", "--json", before=["@bundle"])



# ---- S18: `dep add` and `dep remove`, which write one link of one issue
def link(name, text, *words, before=()):
    case("link_" + name, text, [*before, "dep", "add", *words])


def unlink(name, text, *words, before=()):
    case("unlink_" + name, text, [*before, "dep", "remove", *words])


def linked(*links, id_="a-1", **more):
    """An issue with links, each a target or (target, kind)."""
    return issue(id_, dependencies=[dep(id_, *(one if isinstance(one, tuple) else (one,))) for one in links], **more)


THREE = jsonl(issue("a-1"), issue("a-2"), issue("a-3"))
KINDS = ("blocks", "parent-child", "conditional-blocks", "waits-for", "related", "discovered-from", "replies-to", "relates-to", "duplicates", "supersedes", "caused-by")
for name, text, words in (
        # What is said
        ("plain", PAIR, ["a-1", "a-2"]), ("upper", PAIR, ["A-1", "A-2"]), ("padded", PAIR, [" a-1", "a-2 "]), ("one_word", PAIR, ["a-1"]), ("no_word", PAIR, []),
        ("three_words", THREE, ["a-1", "a-2", "a-3"]), ("first_missing", PAIR, ["a-7", "a-2"]), ("second_missing", PAIR, ["a-1", "a-7"]), ("both_missing", PAIR, ["a-7", "a-8"]),
        ("part_of_id", jsonl(issue("a-1"), issue("a-xyz")), ["a-1", "xyz"]), ("empty_id", PAIR, ["a-1", ""]), ("self", PAIR, ["a-1", "a-1"]), ("self_upper", PAIR, ["a-1", "A-1"]),
        ("self_parent", PAIR, ["a-1", "a-1", "-t", "parent-child"]), ("self_related", PAIR, ["a-1", "a-1", "-t", "related"]),
        # Kinds
        *((f"kind_{as_name(kind)}", PAIR, ["a-1", "a-2", "--type", kind]) for kind in KINDS),
        ("kind_short", PAIR, ["a-1", "a-2", "-t", "related"]), ("kind_joined", PAIR, ["a-1", "a-2", "-trelated"]), ("kind_capital", PAIR, ["a-1", "a-2", "-t", "Blocks"]),
        ("kind_under", PAIR, ["a-1", "a-2", "-t", "parent_child"]), ("kind_joined_words", PAIR, ["a-1", "a-2", "-t", "parentchild"]), ("kind_blank", PAIR, ["a-1", "a-2", "-t", "blocks "]),
        ("kind_empty", PAIR, ["a-1", "a-2", "-t", ""]), ("kind_unknown", PAIR, ["a-1", "a-2", "-t", "bogus"]), ("kind_blocked_by", PAIR, ["a-1", "a-2", "-t", "blocked-by"]),
        ("kind_twice", PAIR, ["a-1", "a-2", "-t", "related", "-t", "blocks"]), ("kind_unknown_missing", PAIR, ["a-1", "a-7", "-t", "bogus"]), ("kind_unknown_self", PAIR, ["a-1", "a-1", "-t", "bogus"]),
        # Metadata
        ("meta_object", PAIR, ["a-1", "a-2", "--metadata", '{"k": [1, "x"]}']), ("meta_empty", PAIR, ["a-1", "a-2", "--metadata", ""]), ("meta_blank", PAIR, ["a-1", "a-2", "--metadata", "  "]),
        ("meta_none", PAIR, ["a-1", "a-2", "--metadata", "{}"]), ("meta_text", PAIR, ["a-1", "a-2", "--metadata", '"x"']), ("meta_number", PAIR, ["a-1", "a-2", "--metadata=-1"]),
        ("meta_bad", PAIR, ["a-1", "a-2", "--metadata", "{k:1}"]), ("meta_padded", PAIR, ["a-1", "a-2", "--metadata", ' {"k":1}\n']), ("meta_two", PAIR, ["a-1", "a-2", "--metadata", "{} {}"]),
        ("meta_exponent", PAIR, ["a-1", "a-2", "--metadata", '{"k":1e3}']), ("meta_long", PAIR, ["a-1", "a-2", "--metadata", '{"k":"' + "x" * 400 + '"}']),
        ("meta_dash", PAIR, ["a-1", "a-2", "--metadata", "-1"]), ("meta_again", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "--metadata", '{"k":1}']),
        ("meta_bad_again", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "--metadata", "{k"]),
        # Who may have a link, and to whom
        ("from_closed", jsonl(issue("a-1", **SHUT_ONE), issue("a-2")), ["a-1", "a-2"]), ("to_closed", jsonl(issue("a-1"), issue("a-2", **SHUT_ONE)), ["a-1", "a-2"]),
        ("from_gone", jsonl(issue("a-1", **BURIED), issue("a-2")), ["a-1", "a-2"]), ("to_gone", jsonl(issue("a-1"), issue("a-2", **BURIED)), ["a-1", "a-2"]),
        ("from_wisp", jsonl(issue("a-wisp-1"), issue("a-2")), ["a-wisp-1", "a-2"]), ("to_wisp", jsonl(issue("a-1"), issue("a-wisp-2")), ["a-1", "a-wisp-2"]),
        ("beside_wisp", jsonl(issue("a-1"), issue("a-2"), issue("a-wisp-2")), ["a-1", "a-2"]), ("beside_gone", jsonl(issue("a-1"), issue("a-2"), issue("a-3", **BURIED)), ["a-1", "a-2"]),
        ("external", PAIR, ["a-1", "external:x:y"]), ("external_first", PAIR, ["external:x:y", "a-1"]), ("external_parent", PAIR, ["a-1", "external:x:y", "-t", "parent-child"]),
        ("external_alone", PAIR, ["a-1", "external:"]), ("external_capital", PAIR, ["a-1", "External:x:y"]),
        # A link that is there
        ("again", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2"]), ("again_other_kind", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "-t", "related"]),
        ("again_related", jsonl(linked(("a-2", "related")), issue("a-2")), ["a-1", "a-2", "-t", "related"]), ("again_turned", jsonl(linked(("a-2", "related")), issue("a-2")), ["a-2", "a-1", "-t", "related"]),
        ("again_capital_kind", jsonl(linked(("a-2", "Blocks")), issue("a-2")), ["a-1", "a-2"]), ("again_custom_kind", jsonl(linked(("a-2", "mine")), issue("a-2")), ["a-1", "a-2"]),
        ("beside_dangling", jsonl(linked("gone-1"), issue("a-2")), ["a-1", "a-2"]), ("again_beside_dangling", jsonl(linked("gone-1", "a-2"), issue("a-2")), ["a-1", "a-2"]),
        ("order", jsonl(linked("a-3", ("a-2", "waits-for")), issue("a-2"), issue("a-3")), ["a-1", "a-2", "-t", "related"]),
        ("order_by_target", jsonl(linked("a-3"), issue("a-2"), issue("a-3")), ["a-1", "a-2"]),
        # One parent
        ("parent_again", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-1", "a-2", "-t", "parent-child"]),
        ("parent_second", jsonl(linked(("a-2", "parent-child")), issue("a-2"), issue("a-3")), ["a-1", "a-3", "-t", "parent-child"]),
        ("parent_second_closed", jsonl(linked(("a-2", "parent-child"), **SHUT_ONE), issue("a-2"), issue("a-3")), ["a-1", "a-3", "-t", "parent-child"]),
        ("parent_beside_dangling", jsonl(linked(("gone-1", "parent-child")), issue("a-2")), ["a-1", "a-2", "-t", "parent-child"]),
        ("parent_beside_two", jsonl(linked(("a-3", "parent-child"), ("a-2", "parent-child")), issue("a-2"), issue("a-3")), ["a-1", "a-2", "-t", "parent-child"]),
        ("parent_beside_two_other", jsonl(linked(("a-3", "parent-child"), ("a-2", "parent-child")), issue("a-2"), issue("a-3")), ["a-1", "a-3", "-t", "parent-child"]),
        # the parent behind another link: what decides is the first parent, not the first link (12-26: a wrong spec that looked at the
        # first link alone, dep_add_only_the_first_parent_counts, passed every case)
        ("parent_after_blocks", jsonl(linked("a-2", ("a-3", "parent-child")), issue("a-2"), issue("a-3"), issue("a-4")), ["a-1", "a-4", "-t", "parent-child"]),
        ("parent_and_blocks", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-1", "a-2"]), ("parent_of_dotted", jsonl(issue("a-1"), issue("a-1.1")), ["a-1.1", "a-1", "-t", "parent-child"]),
        ("dotted_blocks_parent", jsonl(issue("a-1"), issue("a-1.1")), ["a-1.1", "a-1"]), ("parent_blocks_dotted", jsonl(issue("a-1"), issue("a-1.1")), ["a-1", "a-1.1"]),
        # Rings
        ("ring_two", jsonl(linked("a-2"), issue("a-2")), ["a-2", "a-1"]), ("ring_three", jsonl(linked("a-2"), linked("a-3", id_="a-2"), issue("a-3")), ["a-3", "a-1"]),
        ("ring_waits", jsonl(linked(("a-2", "waits-for")), issue("a-2")), ["a-2", "a-1", "-t", "conditional-blocks"]), ("ring_related_new", jsonl(linked("a-2"), issue("a-2")), ["a-2", "a-1", "-t", "related"]),
        ("ring_related_old", jsonl(linked(("a-2", "related")), issue("a-2")), ["a-2", "a-1"]), ("ring_child", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-1", "a-2"]),
        ("ring_child_turned", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-2", "a-1"]), ("ring_parents", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-2", "a-1", "-t", "parent-child"]),
        ("ring_parent_of_blocker", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "-t", "parent-child"]), ("ring_parent_of_blocked", jsonl(linked("a-2"), issue("a-2")), ["a-2", "a-1", "-t", "parent-child"]),
        ("ring_closed", jsonl(linked("a-2", **SHUT_ONE), issue("a-2", **SHUT_ONE)), ["a-2", "a-1"]), ("ring_over_gone", jsonl(linked("a-2"), linked("a-3", id_="a-2", **BURIED), issue("a-3")), ["a-3", "a-1"]),
        ("ring_elsewhere", jsonl(issue("a-1"), issue("a-2"), linked("a-4", id_="a-3"), linked("a-3", id_="a-4")), ["a-1", "a-2"]),
        ("ring_behind", jsonl(issue("a-1"), linked("a-3", id_="a-2"), linked("a-2", id_="a-3")), ["a-1", "a-2"]),
        ("ring_capital_kind", jsonl(linked(("a-2", "Blocks")), issue("a-2")), ["a-2", "a-1"]), ("ring_again", jsonl(linked("a-2"), linked("a-1", id_="a-2")), ["a-1", "a-2"]),
        ("ring_grandchild", jsonl(issue("a-1"), linked(("a-1", "parent-child"), id_="a-2"), linked(("a-2", "parent-child"), id_="a-3")), ["a-3", "a-1"]),
        ("ring_over_dangling", jsonl(linked("gone-1"), linked("a-1", id_="a-2")), ["a-1", "a-2"])):
    for more, word in ((("--json",), ""), (("--json", "--no-db"), "_no_db")):
        link(name + word, text, *words, *more)
        if name.split("_")[0] in ("plain", "upper", "padded", "one", "no", "three", "first", "second", "both", "part", "empty", "self", "kind", "from", "to", "beside", "external", "again", "order", "parent"):
            unlink(name + word, text, *words, *more)
for command, text in ((link, PAIR), (unlink, jsonl(linked("a-2"), issue("a-2")))):
    for name, words in (("human", []), ("quiet", ["-q"]), ("json_quiet", ["--json", "-q"]), ("robot", ["--robot"]), ("format", ["--format", "json"]), ("actor", ["--json", "--actor", "ann"]),
                        ("actor_empty", ["--json", "--actor", ""]), ("no_import", ["--json", "--no-auto-import"]), ("no_flush", ["--json", "--no-auto-flush"]), ("stale", ["--json", "--allow-stale"]),
                        ("unknown_option", ["--json", "--bogus"]), ("reason", ["--json", "--reason", "x"])):
        command("one_" + name, text, "a-1", "a-2", *words)
    command("human_child", jsonl(issue("a-1"), issue("a-2")), "a-1", "a-2", "-t", "parent-child")
    command("human_none", jsonl(linked("a-2"), issue("a-2")) if command is link else PAIR, "a-1", "a-2")
    command("before", text, "a-1", "a-2", before=["--json", "--no-db"])
    command("no_file", bundle(), "a-1", "a-2", "--json", before=["@bundle"])
    command("empty_file", "", "a-1", "a-2", "--json")
    command("refused_file", "{}\n", "a-1", "a-2", "--json")
    command("clock", text, "a-1", "a-2", "--json", before=["@clock=1790000000.123456789"])
    command("clock_early", text, "a-1", "a-2", "--json", before=["@clock=1700000000"])
    command("policy", bundle(**{"issues.jsonl": text, "policy.yaml": "a: 1\n"}), "a-1", "a-2", "--json", before=["@bundle"])
# Removal alone: which of several links
TWICE = jsonl(linked("a-2", ("a-2", "related")), issue("a-2"))
for name, text, words in (
        ("two_kinds", TWICE, ["a-1", "a-2"]), ("two_kinds_one", TWICE, ["a-1", "a-2", "-t", "related"]), ("two_kinds_other", TWICE, ["a-1", "a-2", "-t", "blocks"]), ("two_kinds_none", TWICE, ["a-1", "a-2", "-t", "waits-for"]),
        ("one_of_two", jsonl(linked("a-2", "a-3"), issue("a-2"), issue("a-3")), ["a-1", "a-3"]), ("turned", jsonl(linked("a-2"), issue("a-2")), ["a-2", "a-1"]),
        ("custom_exact", jsonl(linked(("a-2", "mine")), issue("a-2")), ["a-1", "a-2", "-t", "mine"]), ("custom_any", jsonl(linked(("a-2", "mine")), issue("a-2")), ["a-1", "a-2"]),
        ("capital_kind", jsonl(linked(("a-2", "Blocks")), issue("a-2")), ["a-1", "a-2", "-t", "Blocks"]), ("capital_asked", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "-t", "BLOCKS"]),
        ("dangling", jsonl(linked("gone-1", "a-2"), issue("a-2")), ["a-1", "gone-1"]), ("beside_dangling_one", jsonl(linked("gone-1", "a-2"), issue("a-2")), ["a-1", "a-2"]),
        ("parent", jsonl(linked(("a-2", "parent-child")), issue("a-2")), ["a-1", "a-2"]), ("in_ring", jsonl(linked("a-2"), linked("a-1", id_="a-2")), ["a-1", "a-2"]),
        ("with_metadata", jsonl(issue("a-1", dependencies=[dep("a-1", "a-2", metadata='{"k":1}', thread_id="t")]), issue("a-2")), ["a-1", "a-2"]),
        ("closed", jsonl(linked("a-2", **SHUT_ONE), issue("a-2")), ["a-1", "a-2"]), ("alias", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2", "--metadata", "{}"])):
    for more, word in ((("--json",), ""), (("--json", "--no-db"), "_no_db")):
        unlink(name + word, text, *words, *more)
case("unlink_rm", jsonl(linked("a-2"), issue("a-2")), ["dep", "rm", "a-1", "a-2", "--json"])

# ---- S19: `reopen`
def reopen(name, text, *words, before=()):
    case("reopen_" + name, text, [*before, "reopen", *words])


SHUT = {"status": "closed", "closed_at": "2026-01-03T03:04:05Z", "close_reason": "done", "closed_by_session": "s"}
for name, text, words in (
        ("one", jsonl(issue("a-1", **SHUT)), ["a-1"]), ("upper", jsonl(issue("a-1", **SHUT)), ["A-1"]), ("reason", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "not done"]),
        ("reason_empty", jsonl(issue("a-1", **SHUT)), ["a-1", "--reason", ""]), ("reason_blank", jsonl(issue("a-1", **SHUT)), ["a-1", "--reason", "  "]), ("reason_dash", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "-x"]),
        ("reason_lines", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "a\nb\t"]), ("reason_long", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "x" * 60000]),
        ("reason_beside_comment", jsonl(issue("a-1", comments=[comment("a-1", id=7)], **SHUT)), ["a-1", "-r", "why"]),
        ("reason_two", jsonl(issue("a-1", **SHUT), issue("a-2", **SHUT)), ["a-2", "a-1", "-r", "why"]),
        ("two", jsonl(issue("a-1", **SHUT), issue("a-2", **SHUT)), ["a-2", "a-1"]), ("twice", jsonl(issue("a-1", **SHUT)), ["a-1", "a-1"]), ("twice_upper", jsonl(issue("a-1", **SHUT)), ["a-1", "A-1"]),
        ("open", ONE, ["a-1"]), ("in_progress", jsonl(issue("a-1", status="in_progress")), ["a-1"]), ("other", jsonl(issue("a-1", status="Later")), ["a-1"]), ("gone", jsonl(issue("a-1", **BURIED)), ["a-1"]),
        ("gone_beside", jsonl(issue("a-1", **SHUT), issue("a-2", **BURIED)), ["a-1", "a-2"]), ("open_beside", jsonl(issue("a-1", **SHUT), issue("a-2")), ["a-2", "a-1"]), ("open_two", PAIR, ["a-2", "a-1"]),
        ("missing", ONE, ["a-7"]), ("missing_beside", jsonl(issue("a-1", **SHUT)), ["a-1", "a-7"]), ("no_id", jsonl(issue("a-1", **SHUT)), []), ("empty_id", jsonl(issue("a-1", **SHUT)), [""]),
        ("deferred", jsonl(issue("a-1", defer_until="2027-01-01T00:00:00Z", **SHUT)), ["a-1"]), ("deleted_fields", jsonl(issue("a-1", deleted_at=T, deleted_by="d", delete_reason="r", original_type="bug", **SHUT)), ["a-1"]),
        ("deleted_by_alone", jsonl(issue("a-1", deleted_by="d", delete_reason="r", **SHUT)), ["a-1"]),
        ("bypassed", jsonl(issue("a-1", bypassed_policy=True, bypass_reason="b", policy_gates_fired=["g"], **SHUT)), ["a-1"]), ("closed_by", jsonl(issue("a-1", closed_by="x", closed_by_agent_name="n", **SHUT)), ["a-1"]),
        ("blocked", jsonl(linked("a-2", **SHUT), issue("a-2")), ["a-1"]), ("blocker", jsonl(linked("a-2"), issue("a-2", **SHUT)), ["a-2"]), ("wisp", jsonl(issue("a-wisp-1", **SHUT)), ["a-wisp-1"]),
        ("beside_wisp", jsonl(issue("a-1", **SHUT), issue("a-wisp-1")), ["a-1"]), ("later", jsonl(issue("a-1", **(SHUT | {"updated_at": "2030-01-01T00:00:00Z"}))), ["a-1"]),
        ("closed_later", jsonl(issue("a-1", **(SHUT | {"closed_at": "2030-01-01T00:00:00Z"}))), ["a-1"]), ("assignee", jsonl(issue("a-1", assignee="ann", **SHUT)), ["a-1"]),
        ("capital_status", jsonl(issue("a-1", **(SHUT | {"status": "Closed"}))), ["a-1"]), ("done_status", jsonl(issue("a-1", **(SHUT | {"status": "done"}))), ["a-1"])):
    for more, word in ((("--json",), ""), (("--json", "--no-db"), "_no_db"), ((), "_human")):
        reopen(name + word, text, *words, *more)
ENDED = jsonl(issue("a-1", **SHUT))
for name, words in (("quiet", ["-q"]), ("json_quiet", ["--json", "-q"]), ("robot", ["--robot"]), ("format", ["--format", "json"]), ("actor", ["--json", "-r", "why", "--actor", "ann"]),
                    ("names", ["--json", "--agent-name", "n", "--harness", "h", "--model", "m"]), ("no_import", ["--json", "--no-auto-import"]), ("no_flush", ["--json", "--no-auto-flush"]),
                    ("stale", ["--json", "--allow-stale"]), ("unknown_option", ["--json", "--bogus"]), ("force", ["--json", "--force"]), ("reason_human", ["-r", "x\x1b[1m\ny"])):
    reopen("one_" + name, ENDED, "a-1", *words)
for name, text, before in (("no_file", bundle(), ["@bundle"]), ("empty_file", "", []), ("refused_file", "{}\n", []), ("clock", ENDED, ["@clock=1790000000.123456789"]),
                           ("clock_early", ENDED, ["@clock=1700000000"]), ("policy", bundle(**{"issues.jsonl": ENDED, "policy.yaml": "a: 1\n"}), ["@bundle"]),
                           ("last_touched", bundle(**{"issues.jsonl": ENDED, "last-touched": "a-1"}), ["@bundle"])):
    reopen(name, text, *([] if name == "last_touched" else ["a-1"]), "-r", "why", "--json", before=before)
# ---- S18, S19: what the first cases left open
MORE = (("", ("--json",)), ("_no_db", ("--json", "--no-db")))
LONG = "ä" * 101  # 202 bytes, 101 characters
for word, more in MORE:
    for name, value in (("number_in", '{"k":12.5}'), ("too_large", '{"k":1e999}'), ("digits_301", '{"k":' + "1" * 301 + "}"), ("nul", '{"k":"\\u0000"}'), ("half", '{"k":"\\ud800"}'),
                        ("pair", '{"k":"\\ud83d\\ude00"}'), ("key_twice", '{"k":1,"k":2}'), ("deep_127", "[" * 127 + "]" * 127), ("deep_128", "[" * 128 + "]" * 128), ("list", '["x"]'), ("true", "true"), ("null", "null"),
                        ("comma", '{"k":1,}'), ("single", "{'k':1}"), ("control", '{"k":"\t"}'), ("control_out", '\t{"k":\n1}\r'), ("wide", '{"k":"é"}'), ("wide_blank", "\u00a0"), ("wide_blank_beside", "\u00a0{}"),
                        ("form_feed", "\f{}"), ("form_feed_alone", "\f"), ("zero_before", '{"k":01}'), ("minus_zero", '{"k":-0}'), ("bare_word", "x"), ("open", '{"k"'), ("quote", '{"a\\"b":"c\\\\d"}'),
                        ("wrong_close", "[1}"), ("open_after_value", "[1")):
        link("meta_" + name + word, PAIR, "a-1", "a-2", "--metadata", value, *more)
    link("meta_twice" + word, PAIR, "a-1", "a-2", "--metadata", "{}", "--metadata", "[]", *more)
    for name, actor in (("200", "x" * 200), ("201", "x" * 201), ("wide", LONG), ("blank", "  "), ("padded", " ann "), ("lines", "a\nb"), ("quote", 'a"b')):
        link("actor_" + name + word, PAIR, "a-1", "a-2", "--actor", actor, *more)
        unlink("actor_" + name + word, jsonl(linked("a-2"), issue("a-2")), "a-1", "a-2", "--actor", actor, *more)
        reopen("actor_" + name + word, jsonl(issue("a-1", **SHUT)), "a-1", "--actor", actor, *more)
        reopen("actor_" + name + "_reason" + word, jsonl(issue("a-1", **SHUT)), "a-1", "-r", "why", "--actor", actor, *more)
        reopen("actor_" + name + "_reason_open" + word, ONE, "a-1", "-r", "why", "--actor", actor, *more)
    LATE = issue("a-2", **(SHUT | {"created_at": "2030-01-01T00:00:00Z", "updated_at": "2030-01-01T00:00:00Z", "closed_at": "2030-01-01T00:00:00Z"}))
    for name, text, words in (
            ("twice_open", ONE, ["a-1", "a-1"]), ("twice_gone", jsonl(issue("a-1", **BURIED)), ["a-1", "A-1"]), ("made_later", jsonl(LATE), ["a-2"]), ("made_later_second", jsonl(issue("a-1", **SHUT), LATE), ["a-1", "a-2"]),
            ("made_later_first", jsonl(issue("a-1", **SHUT), LATE), ["a-2", "a-1"]), ("made_later_open", jsonl(issue("a-1", **SHUT), LATE | {"status": "open", "closed_at": None}), ["a-1", "a-2"]),
            ("title_control", jsonl(issue("a-1", title="a\1b\u0085", **SHUT)), ["a-1", "-r", "c\2d"]), ("status_quote", jsonl(issue("a-1", status='x"y')), ["a-1"]), ("status_wide", jsonl(issue("a-1", status="é")), ["a-1"]),
            ("template", jsonl(issue("a-1", is_template=True, **SHUT)), ["a-1"]), ("pinned", jsonl(issue("a-1", pinned=True, **SHUT)), ["a-1"]), ("epic", jsonl(linked(("a-2", "parent-child"), **SHUT), issue("a-2", **SHUT)), ["a-1"]),
            ("reason_twice", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "x", "-r", "y"]), ("reason_wide_blank", jsonl(issue("a-1", **SHUT)), ["a-1", "-r", "\u00a0x\u00a0"]),
            ("many_numbers", jsonl(issue("a-1", comments=[comment("a-1", id=7), comment("a-1", id=3)], **SHUT), issue("a-2", comments=[comment("a-2", id=9)], **SHUT)), ["a-1", "a-2", "-r", "why"]),
            ("reason_some", jsonl(issue("a-1"), issue("a-2", **SHUT), issue("a-3", **SHUT)), ["a-3", "a-1", "a-2", "-r", "why"])):
        reopen(name + word, text, *words, *more)
    # A link that is made earlier than its issue, or is another one's
    link("made_later" + word, jsonl(issue("a-1", created_at="2030-01-01T00:00:00Z", updated_at="2030-01-01T00:00:00Z"), issue("a-2")), "a-1", "a-2", *more)
    unlink("made_later" + word, jsonl(linked("a-2", created_at="2030-01-01T00:00:00Z", updated_at="2030-01-01T00:00:00Z"), issue("a-2")), "a-1", "a-2", *more)
    link("others_lines" + word, jsonl(issue("a-3", labels=["b", "a"]), issue("a-1", labels=["y", "x"], comments=[comment("a-1", id=4)]), issue("a-2")), "a-1", "a-2", *more)
    unlink("others_lines" + word, jsonl(issue("a-3", labels=["b", "a"]), linked("a-2", labels=["y", "x"], comments=[comment("a-1", id=4)]), issue("a-2")), "a-1", "a-2", *more)
    for name, kind in (("quote", 'x"y'), ("control", "x\1y"), ("empty", ""), ("wide", "é"), ("blank_in", "a b"), ("capital", "Mine")):
        text = jsonl(linked(("a-2", kind)), issue("a-2"))
        unlink("custom_" + name + word, text, "a-1", "a-2", *more)
        unlink("custom_" + name + "_asked" + word, text, "a-1", "a-2", "-t", kind, *more)
        link("custom_" + name + "_again" + word, text, "a-1", "a-2", "-t", kind, *more)
    unlink("custom_control_human" + word, jsonl(linked(("a-2", "x\1y")), issue("a-2")), "a-1", "a-2", *more[1:])
    # The way of a ring over kinds that don't hold, over parents, and past other issues
    CHAINED = jsonl(issue("a-1"), linked(("a-1", "waits-for"), id_="a-2"), linked(("a-2", "conditional-blocks"), id_="a-3"), linked(("a-3", "related"), id_="a-4"), linked("a-3", id_="a-5"), linked(("a-5", "parent-child"), id_="a-6"),
                    linked(("a-5", "mine"), id_="a-7"))
    for one in ("a-1", "a-2"):
        for other in ("a-3", "a-4", "a-5", "a-6", "a-7"):
            for kind in ("blocks", "parent-child"):
                link(f"ring_{as_name(one)}_{as_name(other)}_{as_name(kind)}{word}", CHAINED, one, other, "-t", kind, *more)
# The file behind the locks, the folder, and what a terminal or a variable changes
LAST = {"last-touched": "a-1\nunknown\n"}
for command, name, text, words in ((link, "add", PAIR, ["a-1", "a-2"]), (unlink, "remove", jsonl(linked("a-2"), issue("a-2")), ["a-1", "a-2"]), (reopen, "reopen", ENDED, ["a-1"])):
    for more, at in (("env_json", "@BR_OUTPUT_FORMAT=json"), ("env_toon", "@BR_OUTPUT_FORMAT=toon"), ("tty", "@tty")):
        command(more, text, *words, before=[at])
    command("tty_plain", text, *words, before=["@tty", "@TERM=dumb"])
    command("tty_no_color", text, *words, before=["@tty", "@NO_COLOR=1"])
    command("tty_json", text, *words, "--json", before=["@tty"])
    command("tty_quiet", text, *words, "-q", before=["@tty"])
    command("below", bundle(**{"issues.jsonl": text}), *words, "--json", before=["@bundle", "@in=sub"])
    command("inherited", bundle(**{"issues.jsonl": text, "config.yaml": "inherited_context:\n  - x\n"}), *words, "--json", before=["@bundle"])
    command("configured_actor", bundle(**{"issues.jsonl": text, "config.yaml": "actor: bob\n"}), *words, "--json", before=["@bundle"])
    command("not_utf8", text, *words[:-1], "\udcff", "--json")
    command("dash_word", text, *words[:-1], "--", words[-1], "--json")
    command("limit_word", text, *words, "--lock-timeout", "100", "--json")
    command("toon", text, *words, "--format", "toon")
for name, text, words, more in (("no_id_last", ENDED, [], {}), ("no_id_reason", ENDED, ["-r", "why"], {}), ("no_id_open", ONE, [], {}), ("no_id_robot", ENDED, ["--robot"], {}), ("no_id_json", ENDED, ["--json"], {}),
                                ("no_id_other_actor", ENDED, ["--actor", "ann"], {})):
    reopen(name, bundle(**{"issues.jsonl": text} | LAST | more), *words, before=["@bundle"])
# Beside br's database
for kind in ("clean", "dirty", "newer", "kept", "settled", "rich", "rich_link", "rich_turned", "rich_turned_parents", "rich_waits", "rich_waits_stale", "wide", "lived", "lived_agreed", "lived_dirty", "tomb", "tomb_hidden", "path",
             "version_0", "version_12", "version_18", "version_20", "policed", "prefixed_unusable", "triggered", "numbered", "bypassed", "closed", "nobody", "said_date", "twins", "flush_needed"):
    text = stored(kind, None)
    for flags, word in (((), ""), (("--no-auto-import",), "_no_import"), (("--no-db",), "_no_db")):
        link(f"db_{kind}{word}", text, "a-1", "a-2", "-t", "related", "--json", *flags, before=["@bundle"])
        unlink(f"db_{kind}{word}", text, "a-2", "a-1", "--json", *flags, before=["@bundle"])
        reopen(f"db_{kind}{word}", text, "a-1", "a-2", "-r", "why", "--json", *flags, before=["@bundle"])
for name, text in CHANGED.items():
    link(f"db_lived_agreed_{name}", stored("lived_agreed", text), "a-1", "a-2", "--json", before=["@bundle"])
    unlink(f"db_lived_agreed_{name}", stored("lived_agreed", text), "a-2", "a-1", "--json", before=["@bundle"])
    reopen(f"db_lived_agreed_{name}", stored("lived_agreed", text), "a-1", "a-3", "-r", "why", "--json", before=["@bundle"])
for gone in (*LONE, ""):
    text = stored("lone", jsonl(*(row for id_, row in LONE.items() if id_ != gone)))
    name = f"db_lone_{as_name(gone).replace('.', '_') or 'none'}"
    for one, other in (("a-1", "a-2"), ("a-4", "a-2"), ("a-6", "a-1"), ("a-1", "a-3")):
        if gone not in (one, other):
            for kind in ("blocks", "parent-child", "related"):
                link(f"{name}_{as_name(one)}_{as_name(other)}_{as_name(kind)}", text, one, other, "-t", kind, "--json", before=["@bundle"])
            unlink(f"{name}_{as_name(one)}_{as_name(other)}", text, one, other, "--json", before=["@bundle"])
            unlink(f"{name}_{as_name(other)}_{as_name(one)}", text, other, one, "--json", before=["@bundle"])

# ---- What the first program of `dep add` and `reopen` asked for: a word that isn't UTF-8 (S1.10), before the command, as its word, and as an option's
ODD_WORD = "\udcff"
for name, words in (
        ("ready", ["ready"]), ("blocked", ["blocked"]), ("show", ["show"]), ("list", ["list"]), ("search", ["search"]), ("comments", ["comments"]), ("cycles", ["dep", "cycles"]), ("add", ["comments", "add", "a-1"]),
        ("update", ["update", "a-1", "--title"]), ("close", ["close", "a-1", "-r"]), ("create", ["create"]), ("sync", ["sync", "--flush-only"]), ("dep", ["dep"]), ("alone", []),
        ("first", None), ("list_status", ["list", "--status"]), ("list_limit", ["list", "--limit"]), ("create_joined", ["create", "New", "-d" + ODD_WORD]), ("add_author", ["comments", "add", "a-1", "x", "--author"]),
        ("add_file", ["comments", "add", "a-1", "--file"]), ("db", ["list", "--db"]), ("update_file", ["update", "a-1", "--description-file"]), ("create_file", ["create", "New", "--description-file"]), ("actor", ["close", "a-1", "--actor"]), ("behind_help", ["list", "--help"]), ("behind_end", ["show", "--"]),
        ("beside_unknown", ["list", "--bogus"]), ("dep_add", ["dep", "add", "a-1"]), ("dep_add_metadata", ["dep", "add", "a-1", "a-2", "--metadata"]), ("reopen_reason", ["reopen", "a-1", "-r"])):
    case(f"odd_word_{name}", PAIR, [ODD_WORD, "list"] if words is None else [*words, ODD_WORD])
    if name in ("show", "update", "close", "create", "add", "dep_add"):
        case(f"odd_word_{name}_json", PAIR, [*words, "a" + ODD_WORD + "b", "--json"])
case("odd_word_add_file_and_author", PAIR, ["comments", "add", "a-1", "--author", ODD_WORD, "--file", ODD_WORD])
case("odd_word_beside_replaced_file", PAIR, ["comments", "add", ODD_WORD, "--file", "\ufffd"])
case("odd_word_before_help", PAIR, ["list", ODD_WORD, "--help"])
case("odd_word_replaced", PAIR, ["show", "\ufffd", "--json"])
# With `--no-db` `br` passes over a trigger in its database (S13.7.6)
for command, name, words in ((update, "", ("a-1", "--title", "x")), (update, "_missing", ("a-404", "--title", "x")), (close, "", ("a-1",)), (close, "_missing", ("a-404",)), (create, "", ("New",)), (reopen, "_one", ("a-1",)),
                             (link, "_missing", ("a-1", "a-404")), (add, "_missing", ("a-404", "hi"))):
    command(f"db_triggered{name}_no_db", stored("triggered", None), *words, "--json", "--no-db", before=["@bundle"])
    command(f"db_triggered{name}_with_db", stored("triggered", None), *words, "--json", before=["@bundle"])
# `-q` keeps the text of `reopen` also where a variable asks for another format
for name in ("json", "toon"):
    for at in ("BR_OUTPUT_FORMAT", "TOON_DEFAULT_FORMAT"):
        reopen(f"quiet_env_{name}_{at.split('_')[0].lower()}", ENDED, "a-1", "-q", before=[f"@{at}={name}"])
    link(f"quiet_env_{name}", PAIR, "a-1", "a-2", "-q", before=[f"@BR_OUTPUT_FORMAT={name}"])
# `br` goes 500 links far for a ring (S18.3, S17.9)
def chain(count):
    """a-1 waits for a-2, that for a-3, and so on."""
    return jsonl(*(linked(f"a-{i + 1}", id_=f"a-{i}") if i < count else issue(f"a-{i}") for i in range(1, count + 1)))


for count, command, words in ((501, link, ()), (502, link, ()), (500, create, ("New", "--parent", "a-500", "--deps")), (501, create, ("New", "--parent", "a-501", "--deps"))):
    command(f"ring_of_{count}", chain(count), *(words or (f"a-{count}",)), "a-1", "--json")
# What the wrong specs asked for: a skipped status that isn't shown as it is (S19.4), and `--no-db` beside a wisp where nothing is reopened (S19.2)
for more in ((), ("--no-db",)):
    word = "_no_db" if more else ""
    reopen("status_control" + word, jsonl(issue("a-1", status="x\1y")), "a-1", *more)
    reopen("status_control_json" + word, jsonl(issue("a-1", status="x\1y")), "a-1", "--json", *more)
    reopen("open_beside_wisp" + word, jsonl(issue("a-1"), issue("a-wisp-1")), "a-1", "--json", *more)
    link("order_beside_parent" + word, jsonl(linked(("a-3", "parent-child")), issue("a-2"), issue("a-3")), "a-1", "a-2", "--json", *more)
    link("parent_beside_blocks" + word, jsonl(linked("a-3"), issue("a-2"), issue("a-3")), "a-1", "a-2", "-t", "parent-child", "--json", *more)
    link("with_comments" + word, jsonl(issue("a-1", comments=[comment("a-1", id=7), comment("a-1", id=3)]), issue("a-2")), "a-1", "a-2", "--json", *more)
    unlink("with_comments" + word, jsonl(linked("a-2", comments=[comment("a-1", id=7), comment("a-1", id=3)]), issue("a-2")), "a-1", "a-2", "--json", *more)
    unlink("metadata" + word, jsonl(linked("a-2"), issue("a-2")), "a-1", "a-2", "--metadata", "{}", "--json", *more)
    reopen("title_control_human" + word, jsonl(issue("a-1", title="a\1b\u0085", **SHUT)), "a-1", *more)
    reopen("reason_control_human" + word, jsonl(issue("a-1", **SHUT)), "a-1", "-r", "c\2d\u0085", *more)
# A value that begins with a dash, for each option of the three commands that takes one
for name, words, options in (("dep_add", ("dep", "add", "a-1", "a-2"), ("type", "metadata", *WHO)), ("dep_remove", ("dep", "remove", "a-1", "a-2"), ("type", "metadata", *WHO)),
                             ("reopen", ("reopen", "a-1"), ("reason", *WHO))):
    for option in options:
        case(f"dash_{name}_{option.replace('-', '_')}", jsonl(issue("a-1", **SHUT), issue("a-2")), [*words, "--" + option, "-x", "--json"])

# ---- S14.15: `--check-acceptance`, `--uncheck-acceptance` and `--add-acceptance`
TASKS = ("## Done when\n- [ ] one\n  * [x] Two\n+ [X] three, four\n- [-] not one\n```sh\n- [ ] in a block\n```\n-  [\u00a0] five \nplain one\n")


def tasked(text=TASKS, **more):
    return jsonl(issue("a-1", acceptance_criteria=text, **more), issue("a-2"))


def tick(name, *words, text=TASKS, before=(), **more):
    update("tick_" + name, tasked(text, **more), "a-1", *words, before=before)


for name, value in (("one", "1"), ("done_one", "2"), ("capital_one", "3"), ("wide_blank", "4"), ("several", "1,4"), ("several_spaced", " 1 , 4 "), ("same_twice", "1,1"), ("turned", "4,1"),
                    ("zero", "0"), ("zero_among", "1,0"), ("beyond", "5"), ("beyond_among", "1,5"), ("zeros_before", "01"), ("plus", "+1"), ("minus", "-1"), ("comma_end", "1,"), ("comma_only", ","),
                    ("empty", ""), ("blank", "  "), ("largest", "18446744073709551615"), ("too_large", "18446744073709551616"), ("very_large", "9" * 60), ("wide_digit", "\u0661"), ("half", "1.0"),
                    ("text", "one"), ("text_capital", "ONE"), ("text_part", "iv"), ("text_several", "o"), ("text_comma", "three, four"), ("text_comma_part", "three,"), ("text_blanks", " one "),
                    ("text_nowhere", "six"), ("text_blocked", "in a block"), ("text_plain", "plain"), ("text_number_in", "1 one"), ("text_done", "two"), ("text_tab", "\tfive\n")):
    tick("on_" + name, "--check-acceptance", value, "--json")
    tick("off_" + name, "--uncheck-acceptance", value, "--json")
for name, words in (("twice", ["--check-acceptance", "1", "--check-acceptance", "five"]), ("both", ["--check-acceptance", "1", "--uncheck-acceptance", "2,3"]),
                    ("against", ["--check-acceptance", "1", "--uncheck-acceptance", "1"]), ("against_text", ["--check-acceptance", "1", "--uncheck-acceptance", "one"]),
                    ("wrong_second", ["--check-acceptance", "1", "--check-acceptance", "9"]), ("wrong_other", ["--check-acceptance", "1", "--uncheck-acceptance", "9"]),
                    ("add", ["--add-acceptance", "six"]), ("add_two", ["--add-acceptance", "six", "--add-acceptance", "seven"]), ("add_same", ["--add-acceptance", "one"]),
                    ("add_and_on", ["--check-acceptance", "1", "--add-acceptance", "six"]), ("add_and_on_new", ["--check-acceptance", "5", "--add-acceptance", "six"]),
                    ("add_and_on_new_text", ["--check-acceptance", "six", "--add-acceptance", "six"]), ("add_blanks", ["--add-acceptance", "  six \t"]),
                    ("add_empty", ["--add-acceptance", ""]), ("add_blank", ["--add-acceptance", " \u2003"]), ("add_empty_second", ["--add-acceptance", "six", "--add-acceptance", ""]),
                    ("add_lines", ["--add-acceptance", "six\nseven"]), ("add_return", ["--add-acceptance", "six\rseven"]), ("add_line_end", ["--add-acceptance", "six\r\n"]),
                    ("add_tab_inside", ["--add-acceptance", "six\tseven"]), ("add_task", ["--add-acceptance", "- [x] six"]), ("add_dash", ["--add-acceptance", "-x"]), ("add_option", ["--add-acceptance", "--json"]),
                    ("add_fence", ["--add-acceptance", "```"]), ("add_wide", ["--add-acceptance", "\u00e9 \u2192 \U0001f600"]), ("add_control", ["--add-acceptance", "a\x01\x1b[2Jb\x7f\u0085c"]),
                    ("beside_field", ["--check-acceptance", "1", "--acceptance", "x"]), ("off_beside_field", ["--uncheck-acceptance", "1", "--acceptance-criteria", "x"]),
                    ("no_value", ["--check-acceptance"]), ("attached", ["--check-acceptance=1", "--add-acceptance=six"]), ("on_status", ["--check-acceptance", "1", "-s", "blocked"]),
                    ("on_same_status", ["--check-acceptance", "2", "-s", "open"]), ("on_title", ["--check-acceptance", "1", "--title", "new"]), ("on_notes", ["--check-acceptance", "1", "--append-notes", "n"]),
                    ("done_notes", ["--check-acceptance", "2", "--append-notes", "n"]), ("on_description", ["--check-acceptance", "2", "-d", "x"]), ("on_claim", ["--check-acceptance", "1", "--claim", "--actor", "bob"]),
                    ("on_priority", ["--check-acceptance", "2", "-p", "2"]), ("on_other_priority", ["--check-acceptance", "2", "-p", "1"]), ("on_force", ["--check-acceptance", "1", "--force"]),
                    ("on_comment", ["--check-acceptance", "1", "--transition-comment", "why"]), ("on_moved_comment", ["--check-acceptance", "1", "-s", "blocked", "--transition-comment", "why"]),
                    ("on_unchanged", ["--check-acceptance", "1", "--if-unchanged", T]), ("on_stale", ["--check-acceptance", "1", "--if-unchanged", PAST]), ("done_stale", ["--check-acceptance", "2", "--if-unchanged", PAST]),
                    ("no_db", ["--check-acceptance", "1", "--no-db"]), ("done_no_db", ["--check-acceptance", "2", "--no-db"]), ("add_no_db", ["--add-acceptance", "six", "--no-db"])):
    tick(name, *words, "--json")
    tick(name + "_human", *words)
tick("on_quiet", "--check-acceptance", "1", "-q")
tick("on_quiet_json", "--check-acceptance", "1", "-q", "--json")
# The text of the field: what an added line follows, its bullet and line end, and what a task is
ENDS = {"none": ..., "null": None, "empty": "", "blank": " \n \t\n", "wide_blank": "\u2003\n", "plain": "some text", "plain_line": "some text\n", "plain_lines": "some text\n\n\n", "returns": "- [ ] a\r\n- [ ] b\r\n",
        "returns_end": "- [ ] a\r\n- [ ] b", "one_return": "a\r\nb\n- [ ] c\n", "lone_return": "- [ ] a\r", "lone_return_inside": "- [ ] a\rb\n", "star": "- [ ] a\n* [ ] b", "plus": "+[ ] a\n\n", "star_text_after": "* [ ] a\ntext",
        "open_block": "- [ ] a\n```\n- [ ] b\n", "open_block_tilde": "~~~~\n~~~\n", "closed_block": "- [ ] a\n```\n- [ ] b\n```", "block_first": "```\n* [ ] b\n```\n", "short_close": "````\n```\n- [ ] a\n", "inline_code": "```a``` b\n- [ ] c\n",
        "tenth": "".join(f"- [{'x' if i % 3 else ' '}] item {i}\n" for i in range(1, 11)), "wide_marker": "- [\u3000] a\n- [\u2003] b\n", "no_text": "- [ ]\n- [x]", "same_text": "- [ ] a\n- [ ] A\n- [ ] ab\n",
        "blanks_at_end": "- [ ] a  \n  ", "blank_line_end": "- [ ] a\n \n", "nested": "- [ ] a\n    - [ ] b\n", "tabbed": "\t-\t[ ]\ta\n", "controls": "- [ ] a\x07b\u0085c\td\n", "wide_text": "- [ ] caf\u00e9 \u2192 \u00c9t\u00e9\n- [ ] \U0001f600 ok\n"}
for name, text in ENDS.items():
    for how, words in (("on", ["--check-acceptance", "1"]), ("add", ["--add-acceptance", "new"]), ("add_on", ["--add-acceptance", "new", "--check-acceptance", "1"])):
        tick(f"{how}_in_{name}", *words, "--json", text=text)
        tick(f"{how}_in_{name}_human", *words, text=text)
    if name in ("empty", "blank", "returns", "open_block", "plain_lines"):
        tick(f"off_in_{name}", "--uncheck-acceptance", "1", "--json", text=text)
# A text picks a task: the whole text before a part of it, in small letters
SAME = "- [ ] a\n- [ ] A\n- [ ] ab\n- [x] Stra\u00dfe\n- [ ] \u00c9t\u00e9\n- [ ] \u03a3\u0391\u03a3\n- [ ] \u0130x\n- [ ] caf\u00e9 \u2192 b\u2026\n- [ ] \u212a1\n- [ ] \u2160 \u24b6\n- [ ] 7\n"
for name, value in (("same", "a"), ("part_of_one", "ab"), ("sharp", "stra\u00dfe"), ("sharp_part", "RA\u00df"), ("sharp_ss", "strasse"), ("accent", "\u00e9T\u00c9"), ("accent_other", "ete"), ("sigma", "\u03c3\u03b1\u03c2"), ("sigma_inner", "\u03c3\u03b1\u03c3"),
                    ("sigma_capital", "\u03a3\u0391\u03a3"), ("dotted", "i\u0307x"), ("dotted_plain", "ix"), ("wide", "\u2192 B\u2026"), ("wide_small", "CAF\u00c9"), ("kelvin", "k1"), ("roman", "\u2170"), ("circled", "\u24d0"), ("number_as_text", "7"),
                    ("composed", "cafe\u0301")):
    tick("picks_" + name, "--check-acceptance", value, "--json", text=SAME)
# Several issues, and one that is named twice
MANY = jsonl(issue("a-1", acceptance_criteria="- [ ] one\n- [ ] two"), issue("a-2", acceptance_criteria="* [x] one"), issue("a-3"), issue("a-4", status="tombstone", deleted_at=T, acceptance_criteria="- [ ] one"),
             issue("a-5", status="closed", closed_at=T, acceptance_criteria="- [ ] one"))
for name, ids in (("both", ["a-1", "a-2"]), ("one_without", ["a-1", "a-3"]), ("one_missing", ["a-1", "a-9"]), ("tombstone", ["a-4"]), ("closed", ["a-5"]), ("same", ["a-1", "a-1"]), ("same_done", ["a-2", "a-2"]), ("turned", ["A-2", "a-1"])):
    for how, words in (("on", ["--check-acceptance", "1"]), ("add", ["--add-acceptance", "new"])):
        update(f"tick_{how}_ids_{name}", MANY, *ids, *words, "--json")
        update(f"tick_{how}_ids_{name}_human", MANY, *ids, *words)
update("tick_later_issue", tasked(created_at=LATER, updated_at=LATER), "a-1", "--check-acceptance", "1", "--json")
update("tick_done_later_issue", tasked(created_at=LATER, updated_at=LATER), "a-1", "--check-acceptance", "2", "--json")
update("tick_beside_wisp", jsonl(issue("a-1", acceptance_criteria=TASKS), issue("a-wisp-1")), "a-1", "--check-acceptance", "1", "--json", "--no-db")
update("tick_done_beside_wisp", jsonl(issue("a-1", acceptance_criteria=TASKS), issue("a-wisp-1")), "a-1", "--check-acceptance", "2", "--json", "--no-db")
update("tick_touched", bundle(**{"issues.jsonl": tasked(), "last-touched": "a-1\n"}), "--check-acceptance", "1", "--json", before=["@bundle"])
update("tick_odd_title", jsonl(issue("a-1", title="a\x07b", acceptance_criteria="- [ ] x")), "a-1", "--check-acceptance", "1")

# ---- S14.16: `--add-label`, `--remove-label` and `--set-labels`
LABELS = jsonl(issue("a-1", labels=["b", "d"]), issue("a-2", labels=["B", "d"]), issue("a-3"), issue("a-4", status="tombstone", deleted_at=T, labels=["b"]), issue("a-5", status="closed", closed_at=T))
LABELS_64 = jsonl(issue("a-1", labels=[f"l{i:02}" for i in range(64)]), issue("a-2", labels=[f"l{i:02}" for i in range(63)]))


def labels(name, *words, text=LABELS, ids=("a-1",)):
    update("label_" + name, text, *ids, *words, "--json")
    update("label_" + name + "_human", text, *ids, *words)


for name, value in (("new", "c"), ("first", "a"), ("last", "z"), ("there", "b"), ("capital", "B"), ("digit", "0"), ("colon", "a:b"), ("under", "_"), ("dash", "-x"), ("lone_dash", "-"), ("empty", ""), ("blank", " c"), ("comma", "c,e"),
                    ("wide", "\u00e9"), ("dot", "a.b"), ("slash", "a/b"), ("size_50", "x" * 50), ("size_51", "x" * 51), ("nul", "a\x01")):
    for how in ("add", "remove", "set"):
        labels(f"{how}_{name}", f"--{how}-label{'s' if how == 'set' else ''}={value}")
for name, words in (("add_two", ["--add-label", "c", "--add-label", "a"]), ("add_two_one_there", ["--add-label", "c", "--add-label", "d"]), ("add_same_twice", ["--add-label", "c", "--add-label", "c"]), ("add_second_wrong", ["--add-label", "c", "--add-label", "a b"]),
                    ("remove_two", ["--remove-label", "b", "--remove-label", "d"]), ("remove_one_there", ["--remove-label", "b", "--remove-label", "x"]), ("remove_turned", ["--remove-label", "d", "--remove-label", "b"]), ("remove_same_twice", ["--remove-label", "b", "--remove-label", "b"]),
                    ("swap", ["--remove-label", "b", "--add-label", "c"]), ("swap_same", ["--remove-label", "b", "--add-label", "b"]), ("swap_new", ["--remove-label", "c", "--add-label", "c"]), ("swap_nothing", ["--remove-label", "x", "--add-label", "b"]),
                    ("swap_wrong", ["--remove-label", "a b", "--add-label", "c"]), ("set_two", ["--set-labels", "a,b"]), ("set_spaced", ["--set-labels", " c , b ,, "]), ("set_twice", ["--set-labels", "c", "--set-labels", "a"]), ("set_same", ["--set-labels", "d,b"]),
                    ("set_double", ["--set-labels", "a,a"]), ("set_none", ["--set-labels", ","]), ("set_second_wrong", ["--set-labels", "c,a b"]), ("set_alias", ["--labels", "c"]), ("set_and_add", ["--set-labels", "c", "--add-label", "a"]), ("set_and_remove", ["--set-labels", "c", "--remove-label", "c"]),
                    ("all_three", ["--set-labels", "c,b", "--add-label", "a", "--remove-label", "b"]), ("add_dash_apart", ["--add-label", "-x"]), ("add_no_value", ["--add-label"]), ("add_and_title", ["--add-label", "c", "--title", "new"]), ("there_and_title", ["--add-label", "b", "--title", "new"]),
                    ("add_and_status", ["--add-label", "c", "-s", "blocked"]), ("add_and_same_priority", ["--add-label", "c", "-p", "2"]), ("there_and_same_priority", ["--add-label", "b", "-p", "2"]), ("add_and_notes", ["--add-label", "c", "--append-notes", "n"]), ("add_and_claim", ["--add-label", "c", "--claim", "--actor", "bob"]),
                    ("add_and_comment", ["--add-label", "c", "--transition-comment", "why"]), ("add_and_moved_comment", ["--add-label", "c", "-s", "blocked", "--transition-comment", "why"]), ("add_and_unchanged", ["--add-label", "c", "--if-unchanged", T]), ("add_and_stale", ["--add-label", "c", "--if-unchanged", PAST]),
                    ("there_and_unchanged", ["--add-label", "b", "--if-unchanged", T]), ("add_and_force", ["--add-label", "c", "--force"]), ("add_and_task", ["--add-label", "c", "--add-acceptance", "x"]), ("there_and_task", ["--add-label", "b", "--add-acceptance", "x"]),
                    ("add_no_db", ["--add-label", "c", "--no-db"]), ("there_no_db", ["--add-label", "b", "--no-db"]), ("remove_no_db", ["--remove-label", "b", "--no-db"]), ("set_no_db", ["--set-labels", "a", "--no-db"])):
    labels(name, *words)
for name, ids in (("each", ("a-1", "a-2", "a-3")), ("same", ("a-1", "a-1")), ("same_apart", ("a-1", "a-3", "a-1")), ("missing", ("a-1", "a-9")), ("tombstone", ("a-4",)), ("tombstone_second", ("a-1", "a-4")), ("closed", ("a-5",))):
    for how, words in (("add", ["--add-label", "c"]), ("add_there", ["--add-label", "b"]), ("remove", ["--remove-label", "b"]), ("remove_nowhere", ["--remove-label", "x"]), ("set", ["--set-labels", "c"]), ("set_there", ["--set-labels", "b,d"]), ("both", ["--add-label", "c", "--remove-label", "b"])):
        labels(f"{how}_ids_{name}", *words, ids=ids)
for name, ids, words in (("add", ("a-1",), ["--add-label", "x"]), ("add_there", ("a-1",), ["--add-label", "l00"]), ("add_last", ("a-2",), ["--add-label", "x"]), ("add_two", ("a-2",), ["--add-label", "x", "--add-label", "y"]), ("swap", ("a-1",), ["--add-label", "x", "--remove-label", "l00"]),
                         ("set", ("a-1",), ["--set-labels", "x"]), ("set_64", ("a-2",), ["--set-labels", ",".join(f"m{i:02}" for i in range(64))]), ("set_65", ("a-2",), ["--set-labels", ",".join(f"m{i:02}" for i in range(65))]), ("add_set", ("a-1",), ["--add-label", "x", "--set-labels", "y"]),
                         ("set_65_double", ("a-2",), ["--set-labels", ",".join(["m00"] + [f"m{i:02}" for i in range(64)])]), ("add_each", ("a-2", "a-1"), ["--add-label", "x"])):
    labels("full_" + name, *words, text=LABELS_64, ids=ids)
LABELED_LATER = jsonl(issue("a-1", created_at=LATER, updated_at=LATER, labels=["b"]), issue("a-2"))
for name, words in (("add", ["--add-label", "c"]), ("there", ["--add-label", "b"]), ("remove", ["--remove-label", "b"]), ("set", ["--set-labels", "c"]), ("both", ["--add-label", "c", "--remove-label", "b"]), ("there_unchanged", ["--add-label", "b", "--if-unchanged", LATER]), ("add_title", ["--add-label", "c", "--title", "n"])):
    labels(f"{name}_later_issue", *words, text=LABELED_LATER)
labels("add_quiet", "--add-label", "c", "-q")
labels("add_odd_title", "--add-label", "c", text=jsonl(issue("a-1", title="a\x07b")))
labels("add_beside_wisp", "--add-label", "c", "--no-db", text=jsonl(issue("a-1"), issue("a-wisp-1")))
labels("there_beside_wisp", "--remove-label", "c", "--no-db", text=jsonl(issue("a-1"), issue("a-wisp-1")))
labels("add_wisp", "--add-label", "c", text=jsonl(issue("a-1"), issue("a-wisp-1")), ids=("a-wisp-1",))
labels("add_open_with_closed_at", "--add-label", "c", text=jsonl(issue("a-1", closed_at=T)))
labels("add_no_updated_at_order", "--add-label", "c", text=jsonl(issue("a-1", created_at="2026-09-21T14:13:20.5Z", updated_at="2026-09-21T14:13:20.5Z")))
labels("add_beside_tombstone", "--add-label", "c", text=jsonl(issue("b-1", status="tombstone", deleted_at=T), issue("a-1"), issue("a-0")))
labels("add_unknown_fields", "--add-label", "c", text=jsonl(issue("a-1", zebra=1, dependencies=[dep("a-1", "a-2")], comments=[comment("a-1")]), issue("a-2")))
labels("add_to_waiting", "--add-label", "c", text=jsonl(issue("a-1", dependencies=[dep("a-1", "a-2")]), issue("a-2")))
update("label_touched", bundle(**{"issues.jsonl": LABELS, "last-touched": "a-1\n"}), "--add-label", "c", "--json", before=["@bundle"])
update("label_config", configured("actor: zed\n", **{"issues.jsonl": LABELS}), "a-1", "--add-label", "c", "--json", before=["@bundle"])
update("label_below", configured("", **{"issues.jsonl": LABELS}), "a-1", "--add-label", "c", "--json", before=["@bundle", "@in=sub"])
# Only the labels change, or something else with them: an issue made later than now, and one named twice
for name, words in (("same_priority", ["--add-label", "c", "-p", "2"]), ("priority", ["--add-label", "c", "-p", "1"]), ("unchanged", ["--add-label", "c", "--if-unchanged", LATER]), ("force", ["--add-label", "c", "--force"]), ("status", ["--add-label", "c", "-s", "open"]),
                    ("notes_there", ["--add-label", "c", "--append-notes", "n"]), ("task_done", ["--add-label", "c", "--check-acceptance", "1"]), ("task", ["--add-label", "c", "--uncheck-acceptance", "1"]), ("task_there", ["--add-label", "b", "--uncheck-acceptance", "1"]), ("no_db", ["--add-label", "c", "--no-db"])):
    labels("add_later_issue_" + name, *words, text=jsonl(issue("a-1", created_at=LATER, updated_at=LATER, labels=["b"], notes="n", acceptance_criteria="- [x] t"), issue("a-2")))
NOTED = jsonl(issue("a-1", labels=["b"], notes="n", acceptance_criteria="- [x] t"), issue("a-2"))
for name, words in (("force", ["--add-label", "c", "--force"]), ("same_priority", ["--add-label", "b", "-p", "2"]), ("notes_there", ["--add-label", "b", "--append-notes", "n"]), ("notes_there_new", ["--add-label", "c", "--append-notes", "n"]), ("task_done", ["--add-label", "b", "--check-acceptance", "1"]),
                    ("task_done_new", ["--remove-label", "b", "--check-acceptance", "1"]), ("notes_and_task", ["--check-acceptance", "1", "--append-notes", "n"]), ("two", ["--add-label", "c", "--add-label", "a"]), ("no_db", ["--add-label", "c", "--no-db"]), ("empty_set", ["--set-labels", ""]), ("task_and_notes", ["--check-acceptance", "1", "--append-notes", "m"])):
    labels("twice_" + name, *words, text=NOTED, ids=("a-1", "a-1"))
for name, words in (("add", ["--add-label", "c"]), ("task", ["--check-acceptance", "1"]), ("task_done", ["--uncheck-acceptance", "1"]), ("set", ["--set-labels", ""])):
    update("last_touched_" + name, bundle(**{"issues.jsonl": jsonl(issue("a-1", labels=["b"], acceptance_criteria="- [ ] t")), "last-touched": "a-1\nunknown\n"}), *words, before=["@bundle"])
# The net change: what goes and comes again, and the order
for name, words in (("back", ["--add-label", "x", "--add-label", "y", "--remove-label", "x", "--set-labels", "y,x"]), ("order", ["--add-label", "x", "--remove-label", "d", "--set-labels", "z,x,e"]), ("undone", ["--add-label", "x", "--remove-label", "x"]), ("undone_set", ["--add-label", "x", "--set-labels", "d,b"]),
                    ("removed_and_set", ["--remove-label", "b", "--set-labels", "b,d"]), ("removed_two_and_set", ["--remove-label", "d", "--set-labels", "a"])):
    labels("net_" + name, *words)
# A text among tasks without the two letters of DISC-033, a list of numbers that is a text, and a list of one task
AMONG = "- [ ] a\n- [ ] A\n- [ ] ab\n- [x] Stra\u00dfe ab\n- [ ] \u00c9 ok\n- [ ] 1, 2 steps\n- [ ] 7\n"
for name, value in (("same", "a"), ("whole", "AB"), ("part", "stra"), ("sharp", "stra\u00dfe"), ("sharp_whole", "stra\u00dfe ab"), ("after_accent", "OK"), ("comma_end", "1,"), ("mixed", "1, 2 steps"), ("mixed_part", "1,2"),
                    ("number", "7"), ("number_part", "2 s"), ("comma_first", ",1"), ("blank_between", "1, ,2")):
    tick("among_" + name, "--check-acceptance", value, "--json", text=AMONG)
    tick("among_" + name + "_human", "--uncheck-acceptance", value, text=AMONG)
for name, text in (("dotted", "- [ ] \u0130x\n- [ ] b\n"), ("kelvin", "- [ ] \u212a1\n- [ ] b\n"), ("dotless", "- [ ] \u0131x\n- [ ] b\n")):
    for how, value in (("text", "b"), ("number", "2"), ("part", "x"), ("nowhere", "c")):
        tick(f"beside_{name}_{how}", "--check-acceptance", value, "--json", text=text)
tick("on_in_inner_bracket", "--check-acceptance", "1", "--json", text="- [ ] a [ ] [b]\n")
tick("off_in_inner_bracket", "--uncheck-acceptance", "1", "--json", text="- [x] a [x] [b]\n")
for name, value in (("empty", ""), ("blank", " "), ("text", "only"), ("number", "1")):
    tick("alone_" + name, "--check-acceptance", value, "--json", text="- [ ] only\n")
for name in ("none", "empty", "blank", "returns", "returns_end", "star", "plain_lines"):
    tick(f"add_two_in_{name}", "--add-acceptance", "x", "--add-acceptance", " y ", "--json", text=ENDS[name])
# The same with labels: a set that has all the old ones and more, and one that has some of them
for name, value in (("more", "b,d,x"), ("fewer", "d"), ("none_before", "x")):
    labels("set_with_" + name, "--set-labels", value, ids=("a-3",) if name == "none_before" else ("a-1",))
# What the options are on the line: each may come several times, and a label that begins with a hyphen needs `=`
tick("off_twice", "--uncheck-acceptance", "2", "--uncheck-acceptance", "3", "--json")
labels("remove_dash_apart", "--remove-label", "-x")
labels("set_dash_apart", "--set-labels", "-x")
# Beside br's database: in step with the file, with changes of its own, and older than the file
for name, files in (("clean", stored("clean", ONE)), ("dirty", stored("dirty", ONE)), ("newer", stored("newer", FILE)), ("later", stored("clean", newer(ONE)))):
    for how, words in (("label_add", ["--add-label", "x"]), ("label_set_none", ["--set-labels", ""]), ("tick_add", ["--add-acceptance", "x"])):
        update(f"{how}_db_{name}", files, "a-1", *words, "--json", before=["@bundle"])

# The later commands have their cases beside them, in slices/NAME/cases.py: a block that runs here, with all names from above, and that
# leaves none of its own to the next.
for block in sorted((pathlib.Path(__file__).parent / "slices").glob("*/cases.py")):
    exec(compile(block.read_text(encoding="utf-8"), str(block), "exec"), {**globals(), "__file__": str(block)})

print("# name\targuments\tstandard input. Written by cases.py. Don't edit this file, edit that one.")
for name, args, text in CASES:
    data = "hex:" + text.hex() if isinstance(text, bytes) else json.dumps(text)
    print(f"{name}\t{json.dumps(args)}\t{data}")
