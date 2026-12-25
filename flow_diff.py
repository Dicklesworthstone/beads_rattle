"""flow_diff.py BR PORT WORK COUNT SEED: br against PORT on .beads/policy.yaml and .beads/config.yaml written as flow
collections over several lines, as JSON with indentation is, broken at random places, some of them where YAML folds a break
otherwise (in a scalar, before a `:`, a comment, a blank line in a scalar, a `\\` at the end of a line, `---`).

Each document runs `list --json`, `update zz-1 --status S --json` (policy) or `config list --json` (config), all with --no-db, in
its own folder below WORK. Prints counts: same, port refuses (status 7 with its own words) where br doesn't, and DANGER: the port
answers otherwise than br. Deletes nothing.
"""
import json
import os
import random
import subprocess
import sys

BR, PORT, WORK, COUNT, SEED = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
rng = random.Random(SEED)
ONE = ('{"id":"zz-1","title":"A","status":"open","priority":2,"issue_type":"task",'
       '"created_at":"2026-01-02T03:04:05Z","updated_at":"2026-01-02T03:04:05Z"}\n')
REFUSALS = (b"br follows rules here that the port doesn't", b"DISC-", b"the port refuses", b"br would read something here that the port doesn't")


def policy():
    d = {}
    if rng.random() < 0.5:
        d["allow_bypass"] = rng.choice([True, False])
    wf = {}
    if rng.random() < 0.6:
        wf["strict"] = rng.choice([True, False])
    if rng.random() < 0.8:
        wf["statuses"] = rng.sample(["review", "qa", "triage", "ready"], rng.randint(0, 3))
    if rng.random() < 0.5:
        wf["transitions"] = {"open": rng.sample(["in_progress", "closed", "review", "qa"], rng.randint(0, 3))}
    if wf or rng.random() < 0.5:
        d["workflow"] = wf
    return d


def config():
    d = {}
    if rng.random() < 0.7:
        d["actor"] = rng.choice(["alice", "bob smith", "carol"])
    if rng.random() < 0.5:
        d["issue_prefix"] = rng.choice(["zz", "ab"])
    if rng.random() < 0.4:
        d["lock-timeout"] = rng.choice([100, 2500])
    if rng.random() < 0.3:
        d["sync"] = {"branch": rng.choice(["main", "beads"])}
    return d


def scalar(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    r = rng.random()
    if r < 0.7:
        return json.dumps(x)
    if r < 0.85:
        return "'" + x + "'"
    return x


def tokens(v):
    if isinstance(v, dict):
        out = ["{"]
        for i, (k, x) in enumerate(v.items()):
            if i:
                out.append(",")
            out += [scalar(k), ":"] + tokens(x)
        if v and rng.random() < 0.1:
            out.append(",")
        return out + ["}"]
    if isinstance(v, list):
        out = ["["]
        for i, x in enumerate(v):
            if i:
                out.append(",")
            out += tokens(x)
        if v and rng.random() < 0.1:
            out.append(",")
        return out + ["]"]
    return [scalar(v)]


def indent():
    r = rng.random()
    if r < 0.15:
        return "\t" * rng.randint(1, 2)
    if r < 0.2:
        return ""
    return " " * rng.randint(1, 6)


def hazard(toks, kinds):
    """Breaks one scalar or key in the way of one of `kinds`; returns its name, or '' if none applies."""
    strs = [i for i, t in enumerate(toks) if t not in "{}[],:" and t not in ("true", "false") and not t.isdigit()]
    if not strs:
        return ""
    i = rng.choice(strs)
    t = toks[i]
    kind = rng.choice(kinds)
    body = t[1:-1] if t[:1] in "\"'" else t
    if len(body) < 2:
        return ""
    cut = rng.randint(1, len(body) - 1)
    q = t[0] if t[:1] in "\"'" else ""
    if kind == "break-in-scalar":
        toks[i] = q + body[:cut] + "\n" + indent() + body[cut:] + q
    elif kind == "blank-in-scalar":
        toks[i] = q + body[:cut] + "\n\n" + indent() + body[cut:] + q
    elif kind == "backslash-break" and q == '"':
        toks[i] = q + body[:cut] + "\\\n" + indent() + body[cut:] + q
    else:
        return ""
    return kind


def layout(doc):
    toks = tokens(doc)
    said = []
    if rng.random() < 0.25:
        said.append(hazard(toks, ["break-in-scalar", "blank-in-scalar", "backslash-break"]))
    text = toks[0]
    for prev, t in zip(toks, toks[1:]):
        r = rng.random()
        if t == ":":
            sep = "\n" + indent() if r < 0.04 else ("" if r < 0.7 else " ")
            if sep.startswith("\n"):
                said.append("key-then-colon-line")
        elif prev == ":":
            sep = "\n" + indent() if r < 0.4 else " "
        else:
            sep = "\n" + indent() if r < 0.5 else ("" if r < 0.75 else " ")
            if sep.startswith("\n") and rng.random() < 0.03:
                sep = "\n" + indent() + "# note\n" + indent()
                said.append("comment")
            elif sep.startswith("\n") and rng.random() < 0.05:
                sep = "\n\n" + indent()
                said.append("blank-between")
            elif sep.startswith("\n") and rng.random() < 0.02:
                sep = "\n---\n" + indent()
                said.append("dashes")
        text += sep + t
    if "\n" not in text:
        text = text[0] + "\n" + text[1:]
    lead = "# policy\n" if rng.random() < 0.1 else ""
    return lead + text + "\n", [s for s in said if s]


def run(prog, place, words):
    p = subprocess.run([prog] + words, cwd=place, capture_output=True,
                       env={"HOME": place, "PATH": "/usr/bin:/bin"}, timeout=60)
    return p.returncode, p.stdout, p.stderr


def status_of(place):
    try:
        with open(os.path.join(place, ".beads", "issues.jsonl")) as f:
            return [json.loads(x).get("status") for x in f if x.strip()]
    except (OSError, ValueError):
        return None


counts = {"same": 0, "port_refuses": 0, "danger": 0, "both_refuse_differently": 0}
kinds = {}
shown = 0
seen_refusal = 0
plain_refusals = {}
for n in range(COUNT):
    is_policy = rng.random() < 0.7
    doc = policy() if is_policy else config()
    text, said = layout(doc)
    target = rng.choice(["review", "qa", "in_progress", "closed", "triage"])
    asks = [["list", "--json", "--no-db"]]
    asks.append(["update", "zz-1", "--status", target, "--json", "--no-db"] if is_policy else ["config", "list", "--json"])
    for k, words in enumerate(asks):
        got = []
        for side, prog in (("br", BR), ("port", PORT)):
            place = os.path.join(WORK, f"{n}-{k}-{side}")
            os.makedirs(os.path.join(place, ".beads"), exist_ok=True)
            with open(os.path.join(place, ".beads", "issues.jsonl"), "w") as f:
                f.write(ONE)
            with open(os.path.join(place, ".beads", "policy.yaml" if is_policy else "config.yaml"), "w") as f:
                f.write(text)
            code, out, err = run(prog, place, words)
            whole = out + err
            if words[0] == "update":
                out = b""
            got.append((code, out, err.split(b"\n")[0] if code else b"", status_of(place), whole))
        (bc, bo, be, bs, bw), (pc, po, pe, ps, pw) = got
        key = "+".join(sorted(set(said))) or "plain"
        if (bc, bo, be, bs) == (pc, po, pe, ps):
            res = "same"
        elif pc == 7 and any(w in pw for w in REFUSALS):
            res = "port_refuses"
        elif bc != 0 and pc != 0 and bs == ps:
            res = "both_refuse_differently"
        else:
            res = "danger"
        counts[res] += 1
        kinds.setdefault(key, {}).setdefault(res, 0)
        kinds[key][res] += 1
        if res == "port_refuses" and key == "plain":
            why = ("policy " if is_policy else "config ") + words[0] + " " + pw[:60].decode("utf-8", "replace")
            if is_policy and words[0] == "update":
                why += " transitions" if "transitions" in doc.get("workflow", {}) else " no-transitions"
            plain_refusals[why] = plain_refusals.get(why, 0) + 1
            if is_policy and words[0] == "list" and seen_refusal < 3:
                seen_refusal += 1
                print("REFUSED LIST doc:", repr(text[:300]))
        if res == "danger" and shown < 6:
            shown += 1
            print(f"DANGER {n}-{k} {words[0]} said={key} br={bc} {be[:150]!r} {bs} port={pc} {pe[:150]!r} {ps}")
            print("  doc:", repr(text[:400]))
print(json.dumps(kinds, sort_keys=True))
print(json.dumps(plain_refusals, indent=1, sort_keys=True))
print(json.dumps(counts))
