#!/usr/bin/env python3
"""The surface of br: every command, subcommand and option, how often agents used it, and what the port does with it.

    python3 -I surface.py docs/surface/br-0.7.6-help.json docs/surface/usage-30d.json > docs/SURFACE.tsv

SURFACE.json lists br's commands and options as its own `--help` gives them (help_walk.py, run on the build machine). USAGE.json has
counts of the Bash commands of 30 days of agent sessions, counts only. The states are written here by hand, in PORTED. Each option that is called present has to be in some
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
         "--actor": "present", "--lock-timeout": "present", "--quiet": "present", "--verbose": "present",
         "--no-color": "present", "--no-auto-import": "present", "--allow-stale": "present"},
    # --format: json, and with -q text and CSV (S1.9). The options about text and TOON change nothing beside --json.
    ("ready",): {"--limit": "present", "--sort": "present", "--include-deferred": "present", "--robot": "present",
                 "--format": "partial", "--wrap": "present", "--stats": "present"},
    ("blocked",): {"--limit": "present", "--robot": "present", "--format": "partial", "--detailed": "present",
                   "--wrap": "present", "--stats": "present"},
    ("show",): {"[IDS]...": "partial", "--format": "partial", "--wrap": "present", "--no-wrap": "present",
                "--stats": "present"},
    ("list",): {"--limit": "present", "--all": "present", "--status": "partial", "--type": "present", "--label": "present",
                "--format": "partial", "--long": "present", "--pretty": "present", "--tree": "present", "--wrap": "present",
                "--stats": "present"},
    ("comments",): {"[ID]": "partial", "--wrap": "present"},
    ("comments", "list"): {"<ID>": "partial", "--wrap": "present"},
    ("dep", "cycles"): {"--include-closed": "present", "--blocking-only": "present"},
    ("search",): {"<QUERY>": "partial", "--limit": "present", "--all": "present", "--format": "partial", "--long": "present",
                  "--pretty": "present", "--tree": "present", "--wrap": "present", "--stats": "present"},
    ("comments", "add"): {"<ID>": "partial", "[TEXT]...": "present", "--file": "present", "--author": "present",
                          "--message": "present"},
    # --flush-only where there is nothing to export, and --status.
    ("sync",): {"--flush-only": "partial", "--status": "present", "--robot": "present", "--error-policy": "present",
                "--export-parallelism": "present", "--allow-external-jsonl": "present", "--manifest": "present",
                "--orphans": "present", "--rename-prefix": "present"},
    ("update",): {"[IDS]...": "partial", "--title": "present", "--description": "present", "--description-file": "present",
                  "--design": "present", "--acceptance-criteria": "present", "--prerequisites": "present", "--notes": "present",
                  "--append-notes": "present", "--transition-comment": "present", "--status": "partial", "--priority": "present",
                  "--assignee": "present", "--owner": "present", "--claim": "present", "--if-unchanged": "present",
                  "--force": "present", "--session": "present", "--agent-name": "present", "--harness": "present",
                  "--model": "present", "--check-acceptance": "partial", "--uncheck-acceptance": "partial",
                  "--add-acceptance": "present", "--add-label": "present", "--remove-label": "present", "--set-labels": "present"},
    ("close",): {"[IDS]...": "partial", "--reason": "present", "--transition-comment": "present", "--force": "present",
                 "--suggest-next": "present", "--session": "present", "--robot": "present", "--agent-name": "present",
                 "--harness": "present", "--model": "present", "--bypass-policy": "present", "--bypass-reason": "present"},
    ("create",): {"[TITLE]": "present", "--title": "present", "--type": "present", "--slug": "partial", "--priority": "present",
                  "--description": "present", "--description-file": "present", "--assignee": "present", "--owner": "present",
                  "--labels": "present", "--parent": "partial", "--deps": "partial", "--estimate": "present", "--external-ref": "present",
                  "--status": "partial", "--acceptance-criteria": "present", "--prerequisites": "present", "--silent": "present",
                  "--agent-name": "present", "--harness": "present", "--model": "present"},
    ("dep", "add"): {"<ISSUE>": "partial", "<DEPENDS_ON>": "partial", "--type": "present", "--metadata": "partial"},
    ("dep", "remove"): {"<ISSUE>": "partial", "<DEPENDS_ON>": "partial", "--type": "present"},
    ("reopen",): {"[IDS]...": "partial", "--reason": "present", "--robot": "present", "--agent-name": "present",
                  "--harness": "present", "--model": "present"},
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
    ("sync", "--flush-only"): "where there is nothing to export; the rest is refused (DISC-027)",
    ("update", "[IDS]..."): "whole ids only (DISC-012)",
    ("update", "--status"): "ASCII only (DISC-013)",
    ("update", "--check-acceptance"): "a number, or a text in ASCII (DISC-033)",
    ("update", "--uncheck-acceptance"): "a number, or a text in ASCII (DISC-033)",
    ("close", "[IDS]..."): "whole ids only (DISC-012); all of them or none (DISC-028)",
    ("create", "--slug"): "but one that makes the id a wisp's (DISC-029)",
    ("create", "--parent"): "whole ids only (DISC-012)",
    ("create", "--deps"): "whole ids only (DISC-012), and none of another project (DISC-007)",
    ("create", "--status"): "ASCII only (DISC-005), and no tombstone (DISC-029)",
    ("dep add", "<ISSUE>"): "whole ids only (DISC-012)",
    ("dep add", "<DEPENDS_ON>"): "whole ids only (DISC-012), and none of another project (DISC-007)",
    ("dep add", "--metadata"): "some forms of numbers are refused (DISC-010)",
    ("dep remove", "<ISSUE>"): "whole ids only (DISC-012)",
    ("dep remove", "<DEPENDS_ON>"): "whole ids only (DISC-012), and none of another project (DISC-007)",
    ("reopen", "[IDS]..."): "whole ids only (DISC-012)",
    ("", "--actor"): "who writes; a read takes it and doesn't use it",
    ("", "--lock-timeout"): "how long a write waits; a read takes it and doesn't use it",
    ("", "--quiet"): "without JSON it prints nothing (S1.9)",
    ("", "--no-auto-import"): "where the port answers, the database holds the file (S13.3, DISC-022)",
    ("", "--allow-stale"): "where the port answers, the database holds the file (S13.3, DISC-022)",
    ("ready", "--format"): "json; with -q also text (S1.9); toon refused (DISC-024)",
    ("blocked", "--format"): "json; with -q also text (S1.9); toon refused (DISC-024)",
    ("show", "--format"): "json; with -q also text (S1.9); toon refused (DISC-024)",
    ("list", "--format"): "json; with -q also text and csv (S1.9); toon refused (DISC-024)",
    ("search", "--format"): "json; with -q also text and csv (S1.9); toon refused (DISC-024)",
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
