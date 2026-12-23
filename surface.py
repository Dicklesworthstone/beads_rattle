#!/usr/bin/env python3
"""The surface of br: every command, subcommand and option, how often agents used it, and what the port does with it.

    python3 -I surface.py docs/surface/br-0.7.6-help.json docs/surface/usage-30d.json > docs/SURFACE.tsv

SURFACE.json lists br's commands and options as its own `--help` gives them (help_walk.py, run on the build machine). USAGE.json has
counts of the Bash commands of 30 days of agent sessions, counts only. Run it in the port's folder: the states come from cases.tsv and
differences.tsv, and nothing here says by hand what the port does. A list written by hand stayed as the first slices left it while
thirty more answered their commands.

A case names a command when the command's words come first in its arguments (after the markers such as `@tty` and the global options), and
it names an option of that command when the option's long or short form is among the arguments after them, alone or as `--option=VALUE`.
The global options are listed once, under no command, with every case that names them.

States: answered (each case that names it is answered as br answers it), partial (some are, others are refused: the note has their
numbers in docs/DISCREPANCIES.md), refused (all of its cases are refused), no case (no case names it: what the port does is unknown).
"""
import json
import pathlib
import sys


def read_cases():
    cases = []
    for line in pathlib.Path("cases.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            name, args = line.split("\t")[:2]
            cases.append((name, [a for a in json.loads(args) if isinstance(a, str)]))
    refused = {}
    for line in pathlib.Path("differences.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "\t" in line:
            name, why = line.split("\t")[:2]
            refused[name] = why.split()[0] if why.split() else why
    return cases, refused


def command_and_rest(args, global_values):
    """The arguments without the leading markers and global options (and their values): the command's words and what follows."""
    rest = [a for a in args if not a.startswith("@")]
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        i += 2 if rest[i] in global_values else 1
    return rest[i:]


def names(args, option):
    forms = {option["flag"]} | ({option["short"]} if option.get("short") else set())
    return any(a in forms or a.split("=", 1)[0] in forms for a in args)


def row(hits, refused):
    numbers = {}
    for name in hits:
        if name in refused:
            numbers[refused[name]] = numbers.get(refused[name], 0) + 1
    answered = len(hits) - sum(numbers.values())
    if not hits:
        state = "no case"
    elif not numbers:
        state = "answered"
    elif answered:
        state = "partial"
    else:
        state = "refused"
    note = ", ".join(f"{number} {count}" for number, count in sorted(numbers.items()))
    return state, answered, len(hits) - answered, note


def main():
    surface = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    usage = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    commands = dict(usage["commands"])
    options = dict(usage["options"])
    cases, refused = read_cases()
    globals_ = {o["flag"] for o in surface[0]["options"]}
    global_values = set()
    for o in surface[0]["options"]:
        if o["value"]:
            global_values |= {o["flag"]} | ({o["short"]} if o.get("short") else set())
    split = [(name, command_and_rest(args, global_values), args) for name, args in cases]
    print("command\toption\tuses_30d\tstate\tanswered\trefused\tnote")
    for entry in surface:
        words = list(entry["words"])
        label = " ".join(words)
        if words:
            mine = [(name, rest[len(words):]) for name, rest, _ in split if rest[:len(words)] == words]
            state, answered, refused_n, note = row([name for name, _ in mine], refused)
            if entry.get("subcommands") and state == "no case":
                state = "group"
            print(f"{label}\t\t{commands.get(label, 0)}\t{state}\t{answered}\t{refused_n}\t{note}")
        else:
            mine = [(name, args) for name, _, args in split]
        for option in entry["options"]:
            flag = option["flag"]
            if not flag.startswith("-") or flag in ("--help", "--version") or words and flag in globals_:
                continue
            state, answered, refused_n, note = row([name for name, rest in mine if names(rest, option)], refused)
            print(f"{label or '(global)'}\t{flag}\t{options.get(f'{label} {flag}', 0)}\t{state}\t{answered}\t{refused_n}\t{note}")


if __name__ == "__main__":
    main()
