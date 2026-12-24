"""Random help, version, and clap text invocations across all 102 commands/groups (S107)."""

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
}

ENV_VALS = ["", "alice", "a b]c=d", "a\nb", "a\n\nb", "a\n", "\nb", "a\r\nb", "αβγ", "[env: BR_HARNESS=]"]
COLS = ["40", "100", "200"]
FMTS = ["json", "toon", "text", "plain", "csv", "bogus"]


def _maybe_alias(rng, words):
    out = list(words)
    if out and out[0] in ALIASES and rng.random() < 0.3:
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
    if rng.random() < 0.3:
        prefix.append(f"@COLUMNS={rng.choice(COLS)}")
    if rng.random() < 0.25:
        for var in ("BR_AGENT_NAME", "BR_HARNESS", "BR_MODEL"):
            if rng.random() < 0.45:
                prefix.append(f"@{var}={rng.choice(ENV_VALS)}")
    if rng.random() < 0.2:
        prefix.append("@tty")
    if rng.random() < 0.12:
        prefix.append(rng.choice(["@NO_COLOR=1", "@NO_COLOR="]))
    if rng.random() < 0.16:
        prefix.append(rng.choice(["@TERM=dumb", "@TERM=DUMB", "@TERM=unknown", "@TERM=", "@TERM=xterm", "@TERM=xterm-256color"]))

    r = rng.random()
    if r < 0.34:
        words = _maybe_alias(rng, rng.choice(COMMANDS))
        flag = rng.choice(["--help", "-h"])
        args = []
        if rng.random() < 0.25:
            args.append(rng.choice(["--json", "-q", "-v", "-vv", "--no-db", "--no-color", "--allow-stale"]))
        args.extend(words)
        if words == ["comments"] and rng.random() < 0.3:
            args.append("a-1")
        elif words == ["doctor"] and rng.random() < 0.3:
            args.extend(rng.choice([["--only", "a", "b"], ["--skip", "a"], ["--fix"], ["--bundle", "/tmp/x.tgz"]]))
        elif words == ["completions"] and rng.random() < 0.4:
            args.append("pwsh")
        elif words == ["update"] and rng.random() < 0.3:
            args.extend(rng.choice([["--source-repo-path", "/tmp"], ["--notes", "--help"], ["--labels", "a,b"]]))
        elif words == ["create"] and rng.random() < 0.3:
            args.extend(rng.choice([["--ephemeral", "--slug", "s"], ["--body", "-h"], ["--acceptance", "x"]]))
        args.append(flag)
        if rng.random() < 0.2:
            args.append(rng.choice(["--bogus", "extra", "--limit", "bad"]))
    elif r < 0.56:
        words = _maybe_alias(rng, rng.choice(COMMANDS))
        args = []
        if rng.random() < 0.15:
            args.append(rng.choice(["--json", "--no-db", "-q"]))
        split = rng.randint(0, len(words))
        if split > 0:
            canon = [
                {"comment": "comments", "coord": "coordination", "robot_docs": "robot-docs"}.get(w, w)
                for w in words[:split]
            ]
            if canon not in GROUPS:
                split = 0
        args.extend(words[:split])
        args.append("help")
        args.extend(words[split:])
    elif r < 0.64:
        g = _maybe_alias(rng, rng.choice(GROUPS))
        args = (["help"] + g + ["help"]) if rng.random() < 0.5 else (g + ["help", "help"])
    elif r < 0.86:
        # `br version`, `--version`, `-V`
        if rng.random() < 0.3:
            args = [rng.choice(["--version", "-V", "-qV", "-vV", "-Vh", "-qvV"])]
            if rng.random() < 0.25:
                args.append(rng.choice(["list", "--bogus"]))
        else:
            if rng.random() < 0.35:
                prefix.append(f"@BR_OUTPUT_FORMAT={rng.choice(FMTS)}")
            if rng.random() < 0.2:
                prefix.append(f"@TOON_DEFAULT_FORMAT={rng.choice(FMTS)}")
            args = ["version"]
            if rng.random() < 0.35:
                args.append(rng.choice(["--short", "-s"]))
            if rng.random() < 0.35:
                args.append("--json")
            if rng.random() < 0.3:
                args.append("-q")
            if rng.random() < 0.25:
                args.append("--no-color")
            if rng.random() < 0.15:
                args.append("--no-db")
    else:
        # Wrong-use cases (status 2)
        g = rng.choice(GROUPS)
        args = rng.choice([
            g + ["help", "bogus"],
            ["help"] + g + ["bogus"],
            ["help", "lst"],
            ["dep", "help", "cyc"],
            ["nonexistent", "--help"],
            ["dep", "nonexistent", "-h"],
            ["--bogus", "--help"],
            ["--help=1"],
            ["--version=1"],
            ["list", "--version"],
            ["list", "-V"],
            ["help", "--help"],
            ["help", "-h"],
            ["help", "list", "bogus"],
            ["help", "list", "--json"],
            ["help", "help", "list"],
            ["dep", "help", "--help"],
            ["--db", "--help"],
            ["--db", "", "--help"],
            ["--lock-timeout", "abc", "--help"],
            ["doctor", "--only", "--help"],
            ["doctor", "--skip", "--help"],
            ["version", "extra"],
            ["version", "--bogus"],
            ["--", "--help"],
        ])
    return prefix + args, b""
