"""Every command, subcommand, option and argument of br, from its own --help, for surface.py.

    python3 -I help_walk.py BR > docs/surface/br-0.7.6-help.json
"""
import json
import re
import subprocess
import sys

BR = sys.argv[1]


def help_of(words):
    r = subprocess.run([BR, *words, "--help"], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent"})
    return r.stdout


def parse(text):
    commands, options, section = [], [], None
    for line in text.splitlines():
        if re.match(r"^\S.*:$", line):
            section = line[:-1]
            continue
        if section == "Commands":
            m = re.match(r"^  (\S+)\s+(.*)$", line)
            if m and m.group(1) != "help":
                commands.append((m.group(1), m.group(2)))
        elif section and "Options" in section:
            m = re.match(r"^\s+(-\w, )?(--[\w-]+)( [<\[][^>\]]+[>\]](\.\.\.)?)?\s*(.*)$", line)
            if m:
                options.append({"flag": m.group(2), "short": (m.group(1) or "").strip(", "), "value": (m.group(3) or "").strip(),
                                "about": m.group(5)})
        elif section == "Arguments":
            m = re.match(r"^  ([<\[]\S+[>\]](\.\.\.)?)\s*(.*)$", line)
            if m:
                options.append({"flag": m.group(1), "short": "", "value": "", "about": m.group(3)})
    return commands, options


out, top = [], parse(help_of([]))
out.append({"words": [], "options": top[1]})
todo = [[name] for name, _ in top[0]]
about = dict(top[0])
while todo:
    words = todo.pop(0)
    commands, options = parse(help_of(words))
    out.append({"words": words, "about": about.get(words[-1], ""), "options": options, "subcommands": [c for c, _ in commands]})
    for name, text in commands:
        about[name] = text
        todo.append(words + [name])
json.dump(out, sys.stdout, indent=1)
