"""Random `--help`, `-h`, `help`, `--version` and `-V` invocations."""

COMMANDS = [
    [], ["agents"], ["audit"], ["blocked"], ["capabilities"], ["capacity"], ["changelog"], ["close"],
    ["comments"], ["completions"], ["config"], ["coordination"], ["count"], ["create"], ["defer"],
    ["delete"], ["dep"], ["doctor"], ["epic"], ["gate"], ["graph"], ["history"], ["info"], ["init"],
    ["label"], ["lint"], ["list"], ["orphans"], ["q"], ["query"], ["ready"], ["reopen"], ["robot-docs"],
    ["scheduler"], ["schema"], ["search"], ["show"], ["stale"], ["stats"], ["status"], ["sync"],
    ["undefer"], ["update"], ["vcs-status"], ["upgrade"], ["version"], ["where"],
    ["audit", "record"], ["audit", "coordination"], ["audit", "label"], ["audit", "log"], ["audit", "summary"],
    ["capacity", "exempt"], ["capacity", "renew"], ["capacity", "revoke"], ["capacity", "exemptions"],
    ["comments", "add"], ["comments", "list"],
    ["config", "list"], ["config", "get"], ["config", "schema"], ["config", "set"], ["config", "delete"],
    ["config", "edit"], ["config", "path"],
    ["coordination", "status"],
    ["dep", "add"], ["dep", "import"], ["dep", "remove"], ["dep", "list"], ["dep", "tree"], ["dep", "cycles"],
    ["doctor", "capabilities"], ["doctor", "robot-docs"], ["doctor", "health"], ["doctor", "ls"],
    ["doctor", "undo"], ["doctor", "migrate-schema"], ["doctor", "explain"],
    ["epic", "status"], ["epic", "close-eligible"],
    ["gate", "report"], ["gate", "list"],
    ["history", "list"], ["history", "diff"], ["history", "restore"], ["history", "prune"],
    ["label", "add"], ["label", "remove"], ["label", "list"], ["label", "list-all"], ["label", "rename"],
    ["query", "save"], ["query", "run"], ["query", "list"], ["query", "delete"],
    ["robot-docs", "guide"],
    ["doctor", "migrate-schema", "recover"], ["doctor", "migrate-schema", "plan"],
    ["doctor", "migrate-schema", "apply"], ["doctor", "migrate-schema", "undo"],
    ["doctor", "migrate-schema", "heal"],
]

GROUPS = [
    [], ["audit"], ["capacity"], ["comments"], ["config"], ["coordination"], ["dep"], ["doctor"],
    ["doctor", "migrate-schema"], ["epic"], ["gate"], ["history"], ["label"], ["query"], ["robot-docs"],
]

ALIASES = {
    "comments": "comment",
    "completions": "completion",
    "coordination": "coord",
    "robot-docs": "robot_docs",
    "scheduler": "schedule",
    "remove": "rm",
    "delete": "unset",
}

ENV_VALS = ["", "alice", "a b]c=d", "a\nb", "a\n\nb", "[env: BR_HARNESS=]", "[env: BR_MODEL=]"]


def _maybe_alias(rng, words):
    out = list(words)
    if out and out[0] in ALIASES and rng.random() < 0.35:
        out[0] = ALIASES[out[0]]
    if len(out) >= 2:
        if out[0] == "dep" and out[1] == "remove" and rng.random() < 0.5:
            out[1] = "rm"
        elif out[0] == "config" and out[1] == "delete" and rng.random() < 0.5:
            out[1] = "unset"
        elif out[0] == "doctor" and out[1] == "robot-docs" and rng.random() < 0.5:
            out[1] = "robot_docs"
    return out


def case(rng, folder):
    prefix = []
    if rng.random() < 0.25:
        for var in ("BR_AGENT_NAME", "BR_HARNESS", "BR_MODEL"):
            if rng.random() < 0.5:
                prefix.append(f"@{var}={rng.choice(ENV_VALS)}")
    if rng.random() < 0.08:
        prefix.append("@tty")
    if rng.random() < 0.08:
        prefix.append("@NO_COLOR=1")
    if rng.random() < 0.08:
        prefix.append("@TERM=dumb")

    r = rng.random()
    if r < 0.45:
        words = _maybe_alias(rng, rng.choice(COMMANDS))
        flag = rng.choice(["--help", "-h"])
        args = []
        if rng.random() < 0.2:
            args.append(rng.choice(["--json", "-q", "-v", "--no-db", "--no-color"]))
        args.extend(words)
        if words == ["comments"] and rng.random() < 0.3:
            args.append("a-1")
        args.append(flag)
        if rng.random() < 0.2:
            args.append(rng.choice(["--bogus", "extra", "--limit", "bad"]))
    elif r < 0.72:
        words = _maybe_alias(rng, rng.choice(COMMANDS))
        args = []
        if rng.random() < 0.15:
            args.append("--json")
        # Insert `help` at root or at a group prefix.
        split = rng.randint(0, len(words))
        while split > 0 and words[:split] not in GROUPS and _maybe_alias(rng, words[:split]) not in GROUPS:
            split -= 1
        # Keep canonical check for split point:
        if split > 0:
            canon_prefix = [
                {"comment": "comments", "coord": "coordination", "robot_docs": "robot-docs"}.get(w, w)
                for w in words[:split]
            ]
            if canon_prefix not in GROUPS:
                split = 0
        args.extend(words[:split])
        args.append("help")
        args.extend(words[split:])
    elif r < 0.82:
        g = _maybe_alias(rng, rng.choice(GROUPS))
        if rng.random() < 0.5:
            args = ["help"] + g + ["help"]
        else:
            args = g + ["help", "help"]
    elif r < 0.90:
        flag = rng.choice(["--version", "-V", "-qV", "-vV", "-Vh"])
        args = [flag]
        if rng.random() < 0.25:
            args.append(rng.choice(["list", "--bogus"]))
    else:
        # Wrong-use cases (status 2)
        args = rng.choice([
            ["--bogus", "--help"],
            ["--help=1"],
            ["--version=1"],
            ["list", "--version"],
            ["list", "-V"],
            ["help", "--help"],
            ["help", "-h"],
            ["help", "bogus"],
            ["help", "list", "bogus"],
            ["help", "list", "--json"],
            ["help", "help", "list"],
            ["help", "list", "help"],
            ["dep", "help", "--help"],
            ["dep", "help", "bogus"],
            ["--db", "--help"],
            ["list", "--limit", "abc", "--help"],
            ["list", "--json", "--json", "--help"],
            ["--", "--help"],
        ])
    return prefix + args, b""
