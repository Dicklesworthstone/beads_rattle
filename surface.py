#!/usr/bin/env python3
"""The surface of br: every command, subcommand and option, how often agents used it, and what the port does with it.

    python3 -I surface.py docs/surface/br-0.7.6-help.json docs/surface/usage-30d.json > docs/SURFACE.tsv

SURFACE.json lists br's commands and options as its own `--help` gives them (help_walk.py, run on the build machine). USAGE.json has counts of the Bash commands of 30 days of agent sessions,
counts only. The states are written here by hand, in PORTED. Each option that is called present has to be in some
case of cases.tsv, or this stops. The global options are listed once, under no command.

States: present (ported, with goldens), partial (some values of the option, as the note says), missing (to come),
excluded (won't come, as the note says, and still counts against "complete").
"""
import json
import pathlib
import sys

# What the port does, by command. Options that aren't named here are missing.
PORTED = {
    (): {"--json": "present", "--no-db": "present", "--no-daemon": "present", "--no-auto-flush": "partial",
         "--actor": "partial", "--lock-timeout": "partial", "--quiet": "partial"},
    ("ready",): {"--limit": "present", "--sort": "present", "--include-deferred": "present"},
    ("blocked",): {"--limit": "present"},
    ("show",): {"[IDS]...": "partial"},
    ("list",): {"--limit": "present", "--all": "present", "--status": "partial", "--type": "present", "--label": "present"},
    ("comments",): {"[ID]": "partial"},
    ("comments", "list"): {"<ID>": "partial"},
    ("dep", "cycles"): {"--include-closed": "present", "--blocking-only": "present"},
    ("search",): {"<QUERY>": "partial", "--limit": "present", "--all": "present"},
    ("comments", "add"): {"<ID>": "partial", "[TEXT]...": "present", "--file": "present", "--author": "present",
                          "--message": "present"},
}
COMMANDS = {words for words in PORTED if words}
NOTES = {
    ("search", "<QUERY>"): "ASCII only (DISC-016); br loses some matches on large trackers (DISC-017)",
    ("show", "[IDS]..."): "whole ids only (DISC-012)",
    ("comments", "[ID]"): "whole ids only (DISC-012)",
    ("comments list", "<ID>"): "whole ids only (DISC-012)",
    ("list", "--status"): "ASCII only (DISC-013)",
    ("comments add", "<ID>"): "whole ids only (DISC-012)",
    ("", "--no-auto-flush"): "a read ignores it; a write refuses it (DISC-019)",
    ("", "--actor"): "comments add only",
    ("", "--lock-timeout"): "comments add only",
    ("", "--quiet"): "comments add only",
}


def main():
    surface = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    usage = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    commands = dict(usage["commands"])
    options = dict(usage["options"])
    cases = pathlib.Path("cases.tsv").read_text(encoding="utf-8")
    globals_ = {o["flag"] for o in surface[0]["options"]}
    print("command\toption\tuses_30d\tstate\tnote")
    missing_case = []
    for entry in surface:
        words = tuple(entry["words"])
        name = " ".join(words)
        if words:
            state = "present" if words in COMMANDS else "missing"
            if entry.get("subcommands") and words not in COMMANDS:
                state = "group"
            print(f"{name}\t\t{commands.get(name, 0)}\t{state}\t")
        for option in entry["options"]:
            flag = option["flag"]
            if words and flag in globals_ or flag in ("--help", "--version"):
                continue
            state = PORTED.get(words, {}).get(flag, "missing")
            uses = options.get(f"{name} {flag}", 0) if flag.startswith("-") else ""
            note = NOTES.get((name, flag), "")
            if state in ("present", "partial") and flag.startswith("--") and not words == () and f'"{flag}"' not in cases:
                short = option["short"]
                if not (short and f'"{short}"' in cases):
                    missing_case.append(f"{name} {flag}")
            print(f"{name or '(global)'}\t{flag}\t{uses}\t{state}\t{note}")
    if missing_case:
        sys.exit("present, but in no case of cases.tsv: " + ", ".join(missing_case))


if __name__ == "__main__":
    main()
