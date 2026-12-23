"""Random cases for slice 13: init, history (list/diff/restore/prune), agents, completions."""
import hashlib
import json


def _meta(path="issues.jsonl", kind="relative", protected=False, raw=None):
    obj = {"target": {"kind": kind, "path": path}, "protected": protected}
    if raw is not None:
        obj["raw_sha256"] = hashlib.sha256(raw).hexdigest()
    return json.dumps(obj)


def _bundle(files):
    return json.dumps(files).encode("utf-8")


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
    args = ["@bundle", f"@in={dirname}", "init"]
    if rng.random() < 0.5:
        args += ["--prefix", rng.choice(["proj", "My-Proj_1", "ABC", "", "a\"b", "A\u00e9z"])]
    if rng.random() < 0.4:
        args.append("--force")
    if rng.random() < 0.2:
        args += ["--backend", rng.choice(["sqlite", "other"])]
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.15:
        args.append("-q")
    return args, _bundle(files)


def _rand_completions(rng):
    sh = rng.choice(["bash", "zsh", "fish", "powershell", "pwsh", "elvish"])
    cmd = rng.choice(["completions", "completion"])
    args = ["@bundle", "@in=sub", cmd, sh]
    if rng.random() < 0.4:
        args += [rng.choice(["-o", "--output"]), rng.choice(["out.comp", "comp.sh"])]
    if rng.random() < 0.2:
        args.append("--json")
    if rng.random() < 0.2:
        args.append("-q")
    return args, _bundle({".beads": "x", "sub/.keep": ""})


def _rand_agents(rng):
    files = {".beads": "x", "p/sub/.keep": ""}
    if rng.random() < 0.5:
        files["p/.git"] = "gitdir: x"
    elif rng.random() < 0.5:
        files["p/.beads/issues.jsonl"] = ""
        files["p/.beads/config.yaml"] = "issue_prefix: zz\n"
    where = rng.choice(["p/sub", "p"]) if ("p/.git" in files or "p/.beads/issues.jsonl" in files) else "p/sub"
    if rng.random() < 0.8:
        fname = rng.choice(["AGENTS.md", "CLAUDE.md", "agents.md", "claude.md"])
        nl = "\r\n" if rng.random() < 0.2 else "\n"
        body_kind = rng.choice(["plain", "empty", "nonl", "v1", "v0", "v2", "legacy", "both", "unclosed"])
        if body_kind == "plain":
            body = f"# Project{nl}Hello world{nl}"
        elif body_kind == "empty":
            body = ""
        elif body_kind == "nonl":
            body = "# No trailing newline"
        elif body_kind == "v1":
            body = f"# Top{nl}{nl}<!-- br-agent-instructions-v1 -->{nl}old{nl}<!-- end-br-agent-instructions -->{nl}"
        elif body_kind == "v0":
            body = f"<!-- br-agent-instructions-v0 -->{nl}old{nl}<!-- end-br-agent-instructions -->{nl}"
        elif body_kind == "v2":
            body = f"<!-- br-agent-instructions-v2 -->{nl}future{nl}<!-- end-br-agent-instructions -->{nl}"
        elif body_kind == "legacy":
            body = f"# Top{nl}{nl}<!-- bv-agent-instructions-v1 -->{nl}old{nl}<!-- end-bv-agent-instructions -->{nl}{nl}# Bot{nl}"
        elif body_kind == "both":
            body = (
                f"<!-- bv-agent-instructions-v1 -->{nl}a{nl}<!-- end-bv-agent-instructions -->{nl}{nl}"
                f"# Mid{nl}{nl}<!-- br-agent-instructions-v1 -->{nl}b{nl}<!-- end-br-agent-instructions -->{nl}"
            )
        else:
            body = f"<!-- br-agent-instructions-v1 -->{nl}unclosed{nl}"
        files[f"{where}/{fname}"] = body

    mode = rng.choice(["check", "bare", "dry", "add", "remove", "update"])
    is_json = rng.random() < 0.5
    args = ["@bundle", "@in=p/sub"]
    cmd = ["agents"]
    if mode == "check":
        cmd.append("--check")
        if rng.random() < 0.3:
            cmd.append("--dry-run")
    elif mode == "dry":
        cmd.append("--dry-run")
    elif mode in ("add", "remove", "update"):
        cmd.append(f"--{mode}")
        if rng.random() < 0.35:
            cmd.append("--dry-run")
        elif is_json or rng.random() < 0.65:
            cmd.append(rng.choice(["--force", "-f"]))
        else:
            args.append("@stdin=" + rng.choice(["y\n", "Y\n", "n\n", "\n"]))
    if is_json:
        cmd.append("--json")
    if rng.random() < 0.15:
        cmd.append("-q")
    return args + cmd, _bundle(files)


def _rand_history(rng):
    sub = rng.choice(["list", "list", "bare", "diff", "diff", "restore", "prune", "prune"])
    files = {
        ".beads/config.yaml": "issue_prefix: zz\n",
        ".beads/issues.jsonl": '{"id":"zz-1","title":"one"}\n{"id":"zz-2","title":"two"}\n',
    }
    if sub in ("list", "bare", "prune"):
        count = rng.randint(0, 7)
        for i in range(count):
            stem = rng.choice(["issues", "issues", "other"])
            day = rng.randint(1, 21)
            sec = rng.randint(0, 59)
            subsec = rng.choice(["", "_123456789", "_05", "_123000000", ".1"])
            fname = f"{stem}.202609{day:02d}_1000{sec:02d}{subsec}.jsonl"
            content = ("line\n" * rng.randint(0, 6)) + ("x" * rng.randint(0, 40))
            files[f".beads/.br_history/{fname}"] = content
            m = rng.random()
            if m < 0.65:
                files[f".beads/.br_history/{fname}.meta.json"] = _meta(
                    f"{stem}.jsonl",
                    protected=rng.random() < 0.2,
                    raw=content.encode("utf-8"),
                )
            elif m < 0.8:
                pass  # legacy without sidecar
            else:
                files[f".beads/.br_history/{fname}.meta.json"] = "{bad"
        args = ["@bundle", "history"]
        if sub == "list":
            args.append("list")
        elif sub == "prune":
            args.append("prune")
            if rng.random() < 0.7:
                args += ["--keep", str(rng.randint(0, 4))]
            if rng.random() < 0.5:
                args += ["--older-than", str(rng.choice([0, 1, 5, 15, 30]))]
            if rng.random() < 0.5:
                args += ["--max-bytes", str(rng.choice([0, 50, 200, 1000]))]
            if rng.random() < 0.3:
                args.append("--no-db")
        if rng.random() < 0.55:
            args.append("--json")
        if rng.random() < 0.15:
            args.append("-q")
        return args, _bundle(files)

    if sub == "diff":
        n_base = rng.randint(0, 12)
        base_lines = [f'{{"id":"zz-{i}","title":"item-{i}"}}\n' for i in range(1, n_base + 1)]
        cur_lines = list(base_lines)
        bak_lines = list(base_lines)
        # Apply a few realistic edits/deletes/inserts with unique new lines
        for k in range(rng.randint(0, 4)):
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
        if rng.random() < 0.2 and cur.endswith("\n"):
            cur = cur[:-1]
        if rng.random() < 0.2 and bak.endswith("\n"):
            bak = bak[:-1]
        if rng.random() < 0.08:
            cur = "hex:ff7b7d"
        fname = "issues.20260920_100000.jsonl"
        files[".beads/issues.jsonl"] = cur
        files[f".beads/.br_history/{fname}"] = bak
        files[f".beads/.br_history/{fname}.meta.json"] = _meta("issues.jsonl")
        args = ["@bundle", "history", "diff", fname]
        if rng.random() < 0.45:
            args.append("--json")
        if rng.random() < 0.1:
            args.append("-q")
        return args, _bundle(files)

    # restore
    target = rng.choice(["issues.jsonl", "custom.jsonl", "sub/nested.jsonl", "it's.jsonl"])
    stem = target.rsplit("/", 1)[-1].removesuffix(".jsonl")
    fname = f"{stem}.20260920_100000.jsonl"
    files[f".beads/.br_history/{fname}"] = '{"id":"zz-1","title":"restored"}\n'
    files[f".beads/.br_history/{fname}.meta.json"] = _meta(target)
    if target != "issues.jsonl" and rng.random() < 0.5:
        files[f".beads/{target}"] = '{"id":"zz-old"}\n'
    args = ["@bundle", "history", "restore", fname]
    if rng.random() < 0.75:
        args.append(rng.choice(["--force", "-f"]))
    if rng.random() < 0.55:
        args.append("--json")
    if rng.random() < 0.15:
        args.append("-q")
    if rng.random() < 0.3:
        args.append("--no-db")
    return args, _bundle(files)


def case(rng, folder):
    pick = rng.choice(["init", "init", "comp", "agents", "agents", "hist", "hist", "hist", "hist"])
    if pick == "init":
        return _rand_init(rng)
    if pick == "comp":
        return _rand_completions(rng)
    if pick == "agents":
        return _rand_agents(rng)
    return _rand_history(rng)
