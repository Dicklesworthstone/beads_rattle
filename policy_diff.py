"""policy_diff.py BR PORT WORK COUNT SEED [JOBS [ONLY]]: br against PORT on random `.beads/policy.yaml` files in block style with the
workflow blocks of S100 and S101 (`strict`, `statuses`, `transitions`, `class_transitions`, `entry_routes`, `required_fields`,
`gates` with `require_all`, `min_reviewers` and `require_if`) and the gate `require_close_reason` of `close_policy`, each with one
random command that changes a status or makes an issue (`update --status`, also with its fields, labels and priority, `--claim`,
`close`, also `--force`, `reopen`, `defer`, `undefer`, with transition comments, on one issue or two, `create --status`, `q`) or
reads (`list`), with `--no-db` or with a database.

Each run is in its own folder below WORK, a tracker of nine issues: with acceptance criteria and prerequisites, checked or not,
labels and priorities, one blocked by another, and an epic with an open child. Compared: the status, standard output where the command failed
(br's structured error; a success prints times of its own run), the first line of standard error where it failed, and the statuses
in the file after. Prints counts by command: same; port refuses (status 7 with its own words) where br doesn't; both fail with
another message but leave the same file; and DANGER: the port answers otherwise than br. ONLY (commands joined with `,`) runs
the cases of those commands alone, the same cases as in a whole run of that SEED. Deletes nothing.
"""
import json
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

BR, PORT, WORK, COUNT, SEED = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
JOBS = int(sys.argv[6]) if len(sys.argv) > 6 else 8
ONLY = sys.argv[7].split(",") if len(sys.argv) > 7 else None
REFUSALS = (b"br follows rules here that the port doesn't", b"DISC-", b"the port refuses", b"br would read something here")
STATUSES = ["open", "in_progress", "blocked", "deferred", "closed"]
EXTRA = ["review", "qa", "triage"]
FIELDS = ["acceptance_criteria", "acceptance_criteria_present", "prerequisites_complete", "transition_comment"]


def issue(i, status, kind, **more):
    row = {"id": f"a-{i}", "title": f"Issue {i}", "status": status, "priority": 2, "issue_type": kind,
           "created_at": "2026-01-02T03:04:05Z", "updated_at": "2026-01-02T03:04:05Z", **more}
    if status == "closed":
        row["closed_at"] = "2026-01-03T03:04:05Z"
    return json.dumps(row)


def dep(a, b, kind="blocks"):
    return {"issue_id": f"a-{a}", "depends_on_id": f"a-{b}", "type": kind, "created_at": "2026-01-02T03:04:05Z"}


ISSUES = "\n".join([
    issue(1, "open", "task", acceptance_criteria="- [ ] one\n- [x] two\n", labels=["hot"], priority=1),
    issue(2, "closed", "task"),
    issue(3, "deferred", "task", acceptance_criteria="  \n"),
    issue(4, "in_progress", "task", acceptance_criteria="- [x] done\n```\n- [ ] fenced\n```\n", prerequisites="- [x] ready\n"),
    issue(5, "open", "bug", prerequisites="- [ ] wait\n", priority=3),
    issue(6, "blocked", "feature"),
    issue(7, "open", "task", dependencies=[dep(7, 5)], acceptance_criteria="- [x] all\n"),
    issue(8, "open", "epic"),
    issue(9, "in_progress", "task", dependencies=[dep(9, 8, "parent-child")]),
]) + "\n"
IDS = [f"a-{i}" for i in range(1, 10)]
TEXTS = ["- [x] all\n", "- [ ] one\n- [x] two\n", "", "  ", "done", "- [ ] a\n```\n- [ ] b\n```\n"]
COMMENTS = ["Why", " ", ""]


def word(rng, pool):
    w = rng.choice(pool)
    r = rng.random()
    if r < 0.08:
        return w.upper()
    if r < 0.14:
        return w.capitalize()
    if r < 0.17:
        return " " + w
    return w


def policy(rng):
    wf = {}
    if rng.random() < 0.8:
        wf["strict"] = rng.random() < 0.75
    pool = STATUSES + EXTRA
    if rng.random() < 0.5:
        wf["statuses"] = rng.sample(pool, rng.randint(0, len(pool)))
    if rng.random() < 0.7:
        keys = rng.sample(pool + ["any", "initial", "*"], rng.randint(0, 5))
        wf["transitions"] = {word(rng, [k]): [word(rng, pool) for _ in range(rng.randint(0, 3))] for k in keys}
    if rng.random() < 0.3:
        wf["class_transitions"] = [{"issue_type": word(rng, ["bug", "task", "feature"]), "from": word(rng, pool),
                                    "to": word(rng, pool)} for _ in range(rng.randint(0, 3))]
    if rng.random() < 0.25:
        wf["entry_routes"] = [{"label": rng.choice(["triage", "TRIAGE", "hot"]), "to": word(rng, pool)}
                              for _ in range(rng.randint(0, 2))]
    if rng.random() < 0.3:
        rules = {}
        for _ in range(rng.randint(1, 3)):
            r = rng.random()
            key = word(rng, pool) if r < 0.5 else f"{word(rng, pool)} -> {word(rng, pool)}"
            if rng.random() < 0.05:
                key = f"{key} -> closed"
            if rng.random() < 0.03:
                key = ""
            rules[key] = [rng.choice(FIELDS + (["signoff"] if rng.random() < 0.05 else [])) for _ in range(rng.randint(0, 2))]
        wf["required_fields"] = rules
    if rng.random() < 0.3:
        wf["gates"] = {}
        for _ in range(rng.randint(1, 2)):
            rule = {"require_all": [rng.choice(["ci_green", {"min_reviewers": rng.randint(0, 2)}])
                                    for _ in range(rng.randint(0, 2))]}
            if rng.random() < 0.4:
                rule["require_if"] = [dict([("label", rng.choice(["hot", "HOT", "cold"]))] if rng.random() < 0.6 else [],
                                           **({"priority": rng.sample([0, 1, 2, 3], rng.randint(1, 2))} if rng.random() < 0.6 else {}),
                                           gate=rng.choice(["security_review", "ci_green"]))
                                      for _ in range(rng.randint(1, 2))]
            wf["gates"][f"{word(rng, pool)} -> {word(rng, pool)}"] = rule
    doc = {"workflow": wf}
    if rng.random() < 0.2:
        doc["close_policy"] = {"require_close_reason": {"enabled": True, "min_length": 10}}
    return doc


def scalar(rng, x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    if isinstance(x, list):
        return "[" + ", ".join(scalar(rng, y) for y in x) + "]"
    if x == "" or x != x.strip() or x == "*" or "->" in x or x[:1] in "-?:,[]{}#&*!|>'\"%@`":
        return json.dumps(x)
    r = rng.random()
    if r < 0.15:
        return json.dumps(x)
    if r < 0.25:
        return "'" + x + "'"
    return x


def block(rng, v, depth, step, out):
    pad = " " * (depth * step)
    if isinstance(v, dict):
        for k, x in v.items():
            note = "  # note" if rng.random() < 0.05 else ""
            if isinstance(x, (dict, list)) and x:
                if isinstance(x, list) and all(isinstance(y, str) for y in x) and rng.random() < 0.5:
                    out.append(f"{pad}{scalar(rng, k)}: [{', '.join(scalar(rng, y) for y in x)}]{note}")
                else:
                    out.append(f"{pad}{scalar(rng, k)}:{note}")
                    block(rng, x, depth + 1, step, out)
            elif isinstance(x, list):
                out.append(f"{pad}{scalar(rng, k)}: []{note}")
            elif isinstance(x, dict):
                out.append(f"{pad}{scalar(rng, k)}: {{}}{note}")
            else:
                out.append(f"{pad}{scalar(rng, k)}: {scalar(rng, x)}{note}")
            if rng.random() < 0.04:
                out.append("")
    else:
        for x in v:
            if isinstance(x, dict):
                if rng.random() < 0.5:
                    out.append(pad + "- {" + ", ".join(f"{scalar(rng, k)}: {scalar(rng, y)}" for k, y in x.items()) + "}")
                else:
                    items = list(x.items())
                    first = True
                    for k, y in items:
                        out.append(f"{pad}{'- ' if first else '  '}{scalar(rng, k)}: {scalar(rng, y)}")
                        first = False
            else:
                out.append(f"{pad}- {scalar(rng, x)}")


def render(rng, doc):
    out = ["# policy"] if rng.random() < 0.1 else []
    block(rng, doc, 0, rng.choice([2, 2, 4]), out)
    return "\n".join(out) + "\n"


def command(rng):
    target = word(rng, STATUSES + EXTRA)
    one = rng.choice(IDS)
    if rng.random() < 0.2:
        one = [one, rng.choice(IDS)]
        if one[0] == one[1]:
            one = one[:1]
    ids = one if isinstance(one, list) else [one]
    comment = ["--transition-comment", rng.choice(COMMENTS)] if rng.random() < 0.35 else []
    r = rng.random()
    if r < 0.3:
        words = ["update", *ids, "--status", target] + comment
        if rng.random() < 0.1:
            words += ["--type", rng.choice(["bug", "task"])]
        if rng.random() < 0.15:
            words += ["--acceptance-criteria", rng.choice(TEXTS)]
        if rng.random() < 0.1:
            words += ["--prerequisites", rng.choice(TEXTS)]
        if rng.random() < 0.1:
            words += ["--check-acceptance", "1"]
        if rng.random() < 0.15:
            words += [rng.choice(["--add-label", "--remove-label"]), rng.choice(["hot", "HOT", "cold"])]
        if rng.random() < 0.15:
            words += ["-p", str(rng.randint(0, 4))]
    elif r < 0.37:
        words = ["update", *ids, "--claim"]
    elif r < 0.45:
        words = ["update", *ids, "--title", "New title"] + (comment if rng.random() < 0.3 else [])
    elif r < 0.55:
        words = ["close", *ids] + (["--reason", "Finished the work"] if rng.random() < 0.8 else []) + comment
        if rng.random() < 0.15:
            words.append("--force")
    elif r < 0.62:
        words = ["reopen", *ids] + (["--reason", "Back again"] if rng.random() < 0.4 else [])
    elif r < 0.68:
        words = ["defer", *ids] + comment
    elif r < 0.73:
        words = ["undefer", *ids] + comment
    elif r < 0.85:
        words = ["create", "New", "--status", target]
        if rng.random() < 0.4:
            words += ["--labels", rng.choice(["triage", "TRIAGE", "hot"])]
        if rng.random() < 0.4:
            words += ["--parent", rng.choice(["a-1", "a-404"])]
    elif r < 0.92:
        words = ["q", "New"] + (["--labels", "triage"] if rng.random() < 0.5 else [])
    else:
        words = ["list"]
    if words[0] != "q" and rng.random() < 0.8:
        words.append("--json")
    if rng.random() < 0.6:
        words.append("--no-db")
    return words


def run(prog, place, words):
    env = {"HOME": place, "PATH": "/usr/bin:/bin", "BR_ACTOR": "tester"}
    p = subprocess.run([prog] + words, cwd=place, capture_output=True, env=env, timeout=120)
    return p.returncode, p.stdout, p.stderr


def statuses(place):
    try:
        with open(os.path.join(place, ".beads", "issues.jsonl")) as f:
            return sorted((json.loads(x).get("title"), json.loads(x).get("status")) for x in f if x.strip())
    except (OSError, ValueError):
        return None


def one_case(n):
    rng = random.Random(SEED * 1_000_003 + n)
    text = render(rng, policy(rng))
    words = command(rng)
    if ONLY is not None and words[0] not in ONLY:
        return n, words, text, None, None, None, None
    got = []
    for side, prog in (("br", BR), ("port", PORT)):
        place = os.path.join(WORK, f"{n}-{side}")
        os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
        with open(os.path.join(place, ".beads", "issues.jsonl"), "w") as f:
            f.write(ISSUES)
        with open(os.path.join(place, ".beads", "policy.yaml"), "w") as f:
            f.write(text)
        code, out, err = run(prog, place, words)
        # each side runs in its own folder, whose name an error of br's (and the port's) carries: compare without it
        out, err = out.replace(place.encode(), b"<w>"), err.replace(place.encode(), b"<w>")
        got.append((code, out if code else b"", err.split(b"\n")[0] if code else b"", statuses(place), out + err))
    (bc, bo, be, bs, bw), (pc, po, pe, ps, pw) = got
    if (bc, bo, be, bs) == (pc, po, pe, ps):
        res = "same"
    elif pc == 7 and any(w in pw for w in REFUSALS):
        res = "port_refuses"
    elif bc != 0 and pc != 0 and bs == ps:
        res = "both_fail_otherwise"
    else:
        res = "danger"
    return n, words, text, res, (bc, bw[:300]), (pc, pw[:300]), bs == ps


counts = {}
shown = {"danger": 0, "both_fail_otherwise": 0, "port_refuses": 0}
with ThreadPoolExecutor(JOBS) as pool:
    for n, words, text, res, b, p, same_file in pool.map(one_case, range(COUNT)):
        if res is None:
            continue
        key = words[0] + (" --claim" if "--claim" in words else "")
        counts.setdefault(key, {}).setdefault(res, 0)
        counts[key][res] += 1
        if res in shown and shown[res] < 8:
            shown[res] += 1
            print(f"{res.upper()} {n}: {' '.join(words)} | file same: {same_file}")
            print(f"  br   {b[0]}: {b[1]!r}")
            print(f"  port {p[0]}: {p[1]!r}")
            print("  policy:", repr(text[:500]))
total = {}
for per in counts.values():
    for res, k in per.items():
        total[res] = total.get(res, 0) + k
print(json.dumps(counts, sort_keys=True))
print(json.dumps({"tool": "policy_diff", "cases": COUNT, **total}))
