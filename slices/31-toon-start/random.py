"""Random cases for slice 31: TOON and Rich terminal output for init, history, and agents."""
import hashlib
import json


def _meta(path="issues.jsonl", kind="relative", protected=False, raw=None):
    obj = {"target": {"kind": kind, "path": path}, "protected": protected}
    if raw is not None:
        obj["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    return json.dumps(obj)


def _bundle(files):
    return json.dumps(files).encode("utf-8")


def _add_env_mode(rng, args, is_agents=False):
    roll = rng.random()
    if roll < 0.25:
        args.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@TOON_DEFAULT_FORMAT=toon"]))
        if rng.random() < 0.35:
            args.append("@tty")
    elif roll < 0.85:
        args.append("@tty")
        troll = rng.random()
        if troll < 0.15:
            args.append(rng.choice(["@TERM=unknown", "@TERM=UNKNOWN", "@TERM= dumb "]))
        elif troll < 0.30:
            args.append(rng.choice(["@TERM=xterm-256color", "@TERM=xterm", "@TERM=vt100"]))
        elif troll < 0.38:
            args.append("@NO_COLOR=")
        elif troll < 0.48:
            args.append(rng.choice(["@BR_OUTPUT_FORMAT=plain", "@BR_OUTPUT_FORMAT=text"]))
    else:
        args.append("@tty")
        args.append(rng.choice(["@TERM=dumb", "@TERM=DUMB", "@NO_COLOR=1"]))
        if rng.random() < 0.3 and not is_agents:
            args.append("@BR_OUTPUT_FORMAT=toon")


def _rand_init(rng):
    dirname = rng.choice(["sub", "My-App_2", "app!@#", "!!!", "repo99"])
    files = {".beads": "x", f"{dirname}/.keep": ""}
    if rng.random() < 0.35:
        files[f"{dirname}/.beads/config.yaml"] = "# existing\n"
    if rng.random() < 0.35:
        files[f"{dirname}/.beads/metadata.json"] = "{}\n"
    if rng.random() < 0.25:
        files[f"{dirname}/.beads/.gitignore"] = "# mine\n"
    if rng.random() < 0.25:
        files[f"{dirname}/.beads/issues.jsonl"] = '{"id":"a-1"}\n'
    args = ["@bundle", f"@in={dirname}"]
    _add_env_mode(rng, args, is_agents=False)
    args.append("init")
    if rng.random() < 0.6:
        args += [
            "--prefix",
            rng.choice([
                "proj",
                "My-Proj_1",
                "a" * 51,
                "a" * 52,
                "a" * 50 + "\u4e2d" + "b",
                "a" * 49 + "\u4e2d" + "b",
                "a" * 80,
                "a\tb\nc",
                'a"b',
                "A\u00e9z",
                "",
            ]),
        ]
    if rng.random() < 0.4:
        args.append("--force")
    if rng.random() < 0.15:
        args.append("--no-color")
    if rng.random() < 0.10:
        args.append("-q")
    return args, _bundle(files)


def _rand_agents(rng):
    files = {".beads": "x", "p/sub/.keep": ""}
    if rng.random() < 0.5:
        files["p/.git"] = "gitdir: x"
    elif rng.random() < 0.5:
        files["p/.beads/issues.jsonl"] = ""
        files["p/.beads/config.yaml"] = "issue_prefix: zz\n"
    where = rng.choice(["p/sub", "p"]) if ("p/.git" in files or "p/.beads/issues.jsonl" in files) else "p/sub"
    if rng.random() < 0.82:
        fname = rng.choice(["AGENTS.md", "CLAUDE.md", "agents.md", "claude.md"])
        nl = "\r\n" if rng.random() < 0.15 else "\n"
        body_kind = rng.choice(["plain", "empty", "v1", "v0", "v2", "legacy", "both", "nonutf8", "symlink"])
        if body_kind == "plain":
            files[f"{where}/{fname}"] = f"# Project{nl}Hello world{nl}"
        elif body_kind == "empty":
            files[f"{where}/{fname}"] = ""
        elif body_kind == "v1":
            files[f"{where}/{fname}"] = (
                f"# Top{nl}{nl}<!-- br-agent-instructions-v1 -->{nl}old{nl}<!-- end-br-agent-instructions -->{nl}"
            )
        elif body_kind == "v0":
            files[f"{where}/{fname}"] = (
                f"<!-- br-agent-instructions-v0 -->{nl}old{nl}<!-- end-br-agent-instructions -->{nl}"
            )
        elif body_kind == "v2":
            files[f"{where}/{fname}"] = (
                f"<!-- br-agent-instructions-v2 -->{nl}future{nl}<!-- end-br-agent-instructions -->{nl}"
            )
        elif body_kind == "legacy":
            files[f"{where}/{fname}"] = (
                f"# Top{nl}{nl}<!-- bv-agent-instructions-v1 -->{nl}old{nl}<!-- end-bv-agent-instructions -->{nl}{nl}# Bot{nl}"
            )
        elif body_kind == "both":
            files[f"{where}/{fname}"] = (
                f"<!-- bv-agent-instructions-v1 -->{nl}a{nl}<!-- end-bv-agent-instructions -->{nl}{nl}"
                f"<!-- br-agent-instructions-v1 -->{nl}b{nl}<!-- end-br-agent-instructions -->{nl}"
            )
        elif body_kind == "nonutf8":
            files[f"{where}/{fname}"] = "hex:fffe"
        else:
            files[f"{where}/real.md"] = "hi\n"
            files[f"{where}/{fname}"] = "link:real.md"

    args = ["@bundle", "@in=p/sub"]
    _add_env_mode(rng, args, is_agents=True)
    mode = rng.choice(["check", "bare", "dry", "add", "remove", "update"])
    cmd = ["agents"]
    if mode == "check":
        cmd.append("--check")
        if rng.random() < 0.35:
            cmd.append("--dry-run")
    elif mode == "dry":
        cmd.append("--dry-run")
    elif mode in ("add", "remove", "update"):
        cmd.append(f"--{mode}")
        if rng.random() < 0.40:
            cmd.append("--dry-run")
        elif rng.random() < 0.80:
            cmd.append(rng.choice(["--force", "-f"]))
    if rng.random() < 0.12:
        cmd.append("--no-color")
    if rng.random() < 0.10:
        cmd.append("-q")
    return args + cmd, _bundle(files)


def _rand_history(rng):
    sub = rng.choice(["list", "list", "bare", "diff", "diff", "restore", "prune", "prune"])
    files = {
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/issues.jsonl": '{"id":"zz-1","title":"one"}\n{"id":"zz-2","title":"two"}\n',
    }
    args = ["@bundle"]
    _add_env_mode(rng, args, is_agents=False)
    is_tty = "@tty" in args and "@BR_OUTPUT_FORMAT=toon" not in args and "@TOON_DEFAULT_FORMAT=toon" not in args

    if sub in ("list", "bare", "prune"):
        count = rng.randint(0, 6)
        for _ in range(count):
            stem = rng.choice([
                "issues",
                "other",
                "very_long_backup_stem_name_exceeding_forty_chars",
                "cjk_\u4e2d\u6587",
                "a",
            ])
            day = rng.randint(1, 21)
            sec = rng.randint(0, 59)
            subsec = rng.choice(["", "_123456789", "_05", ".1"])
            fname = f"{stem}.202609{day:02d}_1000{sec:02d}{subsec}.jsonl"
            content = ("line\n" * rng.randint(0, 5)) + ("x" * rng.randint(0, 60))
            files[f".beads/.br_history/{fname}"] = content
            if sub == "prune" or not is_tty:
                m = rng.random()
                if m < 0.65:
                    files[f".beads/.br_history/{fname}.meta.json"] = _meta(
                        f"{stem}.jsonl",
                        protected=rng.random() < 0.2,
                        raw=content.encode("utf-8"),
                    )
                elif m < 0.8:
                    pass
                else:
                    files[f".beads/.br_history/{fname}.meta.json"] = "{bad"
            else:
                # For @tty history list, use external absolute paths or invalid meta so Target doesn't wrap temp dir names
                tpath = rng.choice([
                    "/tmp/x.jsonl",
                    "/tmp/hello   world  wide\u4e2d\u6587\u65e5\u672c\u8a9e.jsonl",
                    "/tmp/deep/nested/directory/path/with/many/segments/for/testing/target.jsonl",
                    "/tmp/ctrl\x07_\u4e2d\u6587.jsonl",
                    "/tmp/alpha/beta/gamma/delta/epsilon/zeta/eta/issues.jsonl",
                ])
                if rng.random() < 0.18:
                    files[f".beads/.br_history/{fname}.meta.json"] = "{bad"
                else:
                    files[f".beads/.br_history/{fname}.meta.json"] = _meta(
                        tpath,
                        kind="absolute",
                        protected=rng.random() < 0.2,
                        raw=content.encode("utf-8"),
                    )
        cmd = ["history"]
        if sub == "list":
            cmd.append("list")
        elif sub == "prune":
            cmd.append("prune")
            if rng.random() < 0.7:
                cmd += ["--keep", str(rng.randint(0, 4))]
            if rng.random() < 0.5:
                cmd += ["--older-than", str(rng.choice([0, 1, 5, 15, 30]))]
            if rng.random() < 0.5:
                cmd += ["--max-bytes", str(rng.choice([0, 50, 200, 1000]))]
        if rng.random() < 0.12:
            cmd.append("--no-color")
        if rng.random() < 0.10:
            cmd.append("-q")
        return args + cmd, _bundle(files)

    if sub == "diff":
        n_base = rng.randint(0, 10)
        base_lines = [f'{{"id":"zz-{i}","title":"item-{i}"}}\n' for i in range(1, n_base + 1)]
        cur_lines = list(base_lines)
        bak_lines = list(base_lines)
        for k in range(rng.randint(0, 3)):
            op = rng.choice(["del_cur", "del_bak", "ins_cur", "ins_bak", "mod_bak"])
            if op == "del_cur" and cur_lines:
                cur_lines.pop(rng.randrange(len(cur_lines)))
            elif op == "del_bak" and bak_lines:
                bak_lines.pop(rng.randrange(len(bak_lines)))
            elif op == "ins_cur":
                cur_lines.insert(rng.randint(0, len(cur_lines)), f'{{"id":"cur-{k}","v":{k}}}\n')
            elif op == "ins_bak":
                bak_lines.insert(rng.randint(0, len(bak_lines)), f'{{"id":"bak-{k}","v":{k}}}\n')
            elif op == "mod_bak" and bak_lines:
                idx = rng.randrange(len(bak_lines))
                bak_lines[idx] = f'{{"id":"mod-{k}","idx":{idx}}}\n'
        cur = "".join(cur_lines)
        bak = "".join(bak_lines)
        if rng.random() < 0.12:
            cur = "hex:ff7b7d"
            if rng.random() < 0.5:
                bak = "hex:ff7b7d"
        stem = rng.choice(["issues", "x" * 65])
        fname = f"{stem}.20260920_100000.jsonl"
        files[".beads/issues.jsonl"] = cur
        files[f".beads/.br_history/{fname}"] = bak
        files[f".beads/.br_history/{fname}.meta.json"] = _meta("issues.jsonl")
        cmd = ["history", "diff", fname]
        if rng.random() < 0.12:
            cmd.append("--no-color")
        if rng.random() < 0.10:
            cmd.append("-q")
        return args + cmd, _bundle(files)

    # restore
    target = rng.choice(["issues.jsonl", "issues.jsonl", "custom.jsonl", "sub/nested.jsonl"])
    stem = target.rsplit("/", 1)[-1].removesuffix(".jsonl")
    fname = f"{stem}.20260920_100000.jsonl"
    files[f".beads/.br_history/{fname}"] = '{"id":"zz-1","title":"restored"}\n'
    files[f".beads/.br_history/{fname}.meta.json"] = _meta(target)
    if target != "issues.jsonl" and rng.random() < 0.5:
        files[f".beads/{target}"] = '{"id":"zz-old"}\n'
    cmd = ["history", "restore", fname, rng.choice(["--force", "-f"])]
    if rng.random() < 0.12:
        cmd.append("--no-color")
    if rng.random() < 0.10:
        cmd.append("-q")
    return args + cmd, _bundle(files)


def case(rng, folder):
    pick = rng.choice(["init", "init", "agents", "agents", "agents", "hist", "hist", "hist", "hist"])
    if pick == "init":
        return _rand_init(rng)
    if pick == "agents":
        return _rand_agents(rng)
    return _rand_history(rng)
