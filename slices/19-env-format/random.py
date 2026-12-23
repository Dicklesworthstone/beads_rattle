"""Random trackers and environment-format questions across all five slice-19 command families."""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


s04 = _load("s04_rand", "slices/04-setting/random.py")
s05 = _load("s05_rand", "slices/05-gate/random.py")
s08 = _load("s08_rand", "slices/08-lint/random.py")
s09 = _load("s09_rand", "slices/09-labels/random.py")
s11 = _load("s11_rand", "slices/11-change-options/random.py")


def _split_prefix(words):
    prefix, rest = [], list(words)
    while rest and rest[0].startswith("@"):
        prefix.append(rest.pop(0))
    return prefix, rest


def _strip_format(words):
    out = []
    i = 0
    while i < len(words):
        w = words[i]
        if w in ("--json", "--robot", "-q", "--quiet"):
            i += 1
        elif w == "--format" and i + 1 < len(words):
            i += 2
        elif w.startswith("--format="):
            i += 1
        else:
            out.append(w)
            i += 1
    return out


def _env_combo(rng, allow_robot=False):
    """Choose a random environment format + flag combination (always avoiding uncolored @tty rich mode)."""
    roll = rng.random()
    env = []
    extra = []
    suppresses_tty = False
    if roll < 0.38:
        env.append(rng.choice(["@BR_OUTPUT_FORMAT=toon", "@BR_OUTPUT_FORMAT= TOON "]))
        suppresses_tty = True
    elif roll < 0.62:
        env.append("@TOON_DEFAULT_FORMAT=toon")
        suppresses_tty = True
    elif roll < 0.74:
        env.extend(["@BR_OUTPUT_FORMAT=bogus", "@TOON_DEFAULT_FORMAT=toon"])
        suppresses_tty = True
    elif roll < 0.84:
        env.append(rng.choice(["@BR_OUTPUT_FORMAT=json", "@TOON_DEFAULT_FORMAT=json"]))
        suppresses_tty = True
    elif roll < 0.91:
        env.append("@BR_OUTPUT_FORMAT=toon")
        extra.append("-q")
    elif roll < 0.96:
        env.append("@BR_OUTPUT_FORMAT=toon")
        extra.append("--robot" if (allow_robot and rng.random() < 0.6) else "--json")
        suppresses_tty = True
    else:
        env.append(rng.choice(["@BR_OUTPUT_FORMAT=text", "@BR_OUTPUT_FORMAT=plain"]))
    if suppresses_tty and rng.random() < 0.25:
        env.append("@tty")
    return env, extra


import json


def _cfile_case(rng):
    """Build a `create -f` bundle with 1..=4 markdown issues (avoiding pre-existing slice-11 empty-file --no-db
    lock and tombstone-parent phase-1/2 bugs documented in NOTES.md)."""
    rows, data = s11._tracker(rng)
    living = [r["id"] for r in rows if r.get("status", "").lower() != "tombstone" and not r.get("ephemeral")]
    n = rng.choice([1, 1, 2, 2, 3, 4])
    titles = [rng.choice([f"Task {i}", f"Fix: item {i}", f"007abc-{i}", f"true"]) for i in range(1, n + 1)]
    standins = [f"id-{i}" for i in range(1, n + 1)]
    blocks = []
    for i in range(n):
        lines = [f"## {titles[i]}"]
        if rng.random() < 0.35:
            lines.append(f"Implicit desc {i}")
        if rng.random() < 0.5:
            lines += ["### ID", standins[i]]
        if rng.random() < 0.45:
            lines += ["### Priority", rng.choice(["0", "P1", "2", "4"])]
        if rng.random() < 0.45:
            lines += ["### Type", rng.choice(["task", "bug", "feature", "epic"])]
        if rng.random() < 0.4:
            lines += ["### Description", f"Body: {i}", "second line"]
        if rng.random() < 0.25:
            lines += ["### Design", f"Design {i}"]
        if rng.random() < 0.3:
            lines += ["### Assignee", rng.choice(["alice", "bob"])]
        if rng.random() < 0.4:
            lines += ["### Labels", rng.choice(["a, b", "- true\n- a:b", "x-1"])]
        if rng.random() < 0.25 and i > 0:
            lines += ["### Parent", standins[0]]
        elif rng.random() < 0.15 and living:
            lines += ["### Parent", living[0]]
        if rng.random() < 0.35 and i > 0:
            lines += ["### Dependencies", "- " + rng.choice([standins[0], f"related:{standins[0]}"])]
        if rng.random() < 0.25:
            lines += ["### Agent Context", '{"raw":true}']
        blocks.append("\n".join(lines))
    md = "\n\n".join(blocks) + "\n"
    ext = rng.choice(["f.md", "f.md", "f.markdown"])
    is_dry = rng.random() < 0.35
    is_eph = rng.random() < 0.25
    words = ["-f", f".beads/{ext}"]
    if is_dry:
        words.append("--dry-run")
    if is_eph:
        words.append("--ephemeral")
    if rng.random() < 0.3:
        words += ["--due", rng.choice(["+2h", "2027-01-15", "tomorrow"])]
    if rng.random() < 0.25:
        words += ["--defer", rng.choice(["+1d", "next-week"])]
    if rng.random() < 0.25:
        words += ["--labels", "cli-lbl"]
    if rng.random() < 0.2:
        words += ["--assignee", "cli-user"]
    if rng.random() < 0.2:
        words += ["--estimate", rng.choice(["0", "30"])]
    flags = (
        ["--silent"] * (rng.random() < 0.15)
        + ["--no-db"] * (rng.random() < 0.25)
        + ["--no-auto-flush"] * (is_dry and rng.random() < 0.2)
    )
    env, extra = _env_combo(rng, allow_robot=False)
    args = [*s11._clock_prefix(rng), "@bundle", *env, "create", *words, *flags, *extra]
    return args, s11._bundle(data, **{ext: md})


def case(rng, folder):
    family = rng.choice(["cfile", "setting", "gate_epic", "lint", "labels", "labels"])

    if family == "cfile":
        return _cfile_case(rng)

    if family == "setting":
        words, data = s04.case(rng, folder)
        prefix, rest = _split_prefix(words)
        rest = _strip_format(rest)
        if "@bundle" in prefix:
            # Avoid `br` HashMap non-determinism in `get_value` when `layer.runtime` holds both
            # YAML `prefix` and JSONL-detected `issue_prefix` simultaneously.
            files = json.loads(data.decode("utf-8"))
            for k, v in list(files.items()):
                if k.endswith("config.yaml") and isinstance(v, str):
                    files[k] = "\n".join(
                        ("issue_prefix:" + ln.split(":", 1)[1]) if ln.startswith(("prefix:", "issue-prefix:")) else ln
                        for ln in v.splitlines()
                    ) + ("\n" if v.endswith("\n") else "")
            data = json.dumps(files).encode("utf-8")
        if rest[:2] == ["config", "schema"]:
            roll = rng.random()
            if roll < 0.35:
                return [*prefix, *rest, "--format", "toon"], data
            if roll < 0.55:
                return [*prefix, "@tty", *rest, "--format", "toon"], data
            if roll < 0.70:
                return [*prefix, *rest, "--format", "toon", "-q"], data
            if roll < 0.85:
                return [*prefix, "@BR_OUTPUT_FORMAT=json", *rest, "--format", "toon"] + (["-q"] if rng.random() < 0.5 else []), data
            return [*prefix, "@BR_OUTPUT_FORMAT=toon", *rest], data
        env, extra = _env_combo(rng, allow_robot=False)
        return [*prefix, *env, *rest, *extra], data

    if family == "gate_epic":
        words, data = s05.case(rng, folder)
        prefix, rest = _split_prefix(words)
        rest = _strip_format(rest)
        allow_robot = rest[:2] == ["gate", "list"]
        env, extra = _env_combo(rng, allow_robot=allow_robot)
        return [*prefix, *env, *rest, *extra], data

    if family == "lint":
        words, data = s08.case(rng, folder)
        prefix, rest = _split_prefix(words)
        rest = _strip_format(rest)
        allow_robot = rest[:1] in (["orphans"], ["changelog"], ["vcs-status"])
        env, extra = _env_combo(rng, allow_robot=allow_robot)
        # In JSON/TOON mode, `br vcs-status` prints wall-clock `duration_ms` (0 vs 1 ms on busy CPUs) on success;
        # follow 08-lint/random.py and test only error or quiet (without --json/--robot) `vcs-status`.
        if rest[:1] == ["vcs-status"]:
            is_err = any(w in ("24", "30001", ".beads/other.txt", ".beads/.git/a.jsonl") for w in rest) or (
                "/nonexistent_beads_dir_08/a.jsonl" in rest and "--allow-external-jsonl" not in rest
            )
            if not is_err and ("-q" not in extra or "--json" in extra or "--robot" in extra):
                choices = [["vcs-status", "--timeout-ms", "24"], ["vcs-status", "--jsonl", ".beads/other.txt"]]
                if "--json" not in extra and "--robot" not in extra:
                    choices.append(["vcs-status", "-q"])
                rest = rng.choice(choices)
        return [*prefix, *env, *rest, *extra], data

    # labels / q / defer / undefer / delete
    words, data = s09.case(rng, folder)
    prefix, rest = _split_prefix(words)
    rest = _strip_format(rest)
    allow_robot = rest[:1] in (["defer"], ["undefer"])
    env, extra = _env_combo(rng, allow_robot=allow_robot)
    # DISC-052: avoid `delete --hard` without `--dry-run` when env format asks for JSON or TOON.
    if rest[:1] == ["delete"] and "--hard" in rest and "--dry-run" not in rest:
        rest = [w for w in rest if w != "--hard"]
    # Avoid pre-existing slice-09 soft-delete quirks (wisp deps and deleting an already-tombstone issue
    # alongside another issue that links to it; both documented in NOTES.md).
    if rest[:1] == ["delete"] and "--hard" not in rest and "--dry-run" not in rest:
        try:
            lines = data.decode("utf-8").splitlines()
            parsed = [json.loads(ln) for ln in lines if ln.strip()]
            tomb_ids = {str(r.get("id", "")).lower() for r in parsed if isinstance(r, dict) and str(r.get("status", "")).lower() == "tombstone"}
            if tomb_ids:
                kept_rest, removed_tomb = [rest[0]], False
                i = 1
                while i < len(rest):
                    w = rest[i]
                    if w in ("--reason", "--actor", "--from-file") and i + 1 < len(rest):
                        kept_rest.extend([w, rest[i + 1]])
                        i += 2
                    elif not w.startswith("-") and w.lower() in tomb_ids:
                        removed_tomb = True
                        i += 1
                    else:
                        kept_rest.append(w)
                        i += 1
                if removed_tomb and any(not w.startswith("-") for w in kept_rest[1:]):
                    rest = kept_rest
            if any(isinstance(r, dict) and (r.get("ephemeral") or "-wisp-" in str(r.get("id", "")).lower()) and r.get("dependencies") for r in parsed):
                cleaned = []
                for r in parsed:
                    if isinstance(r, dict) and (r.get("ephemeral") or "-wisp-" in str(r.get("id", "")).lower()):
                        r = {k: v for k, v in r.items() if k != "dependencies"}
                    cleaned.append(json.dumps(r, ensure_ascii=False, separators=(",", ":")))
                data = ("\n".join(cleaned) + "\n").encode("utf-8")
        except Exception:
            pass
    return [*prefix, *env, *rest, *extra], data
