"""fuzz_cases.py SEED COUNT [PREFIX]: COUNT random cases in the lines of cases.py (name, arguments, standard input), for
golden-capture.sh and conform.sh: each a small tracker made at random (statuses, types, priorities, people, labels, links of
each kind, comments, dates, acceptance lists, text with other scripts and blanks) and one command made at random from br's
options: reads with filters and in each format, and the commands that write. The same SEED gives the same cases. Writes
nothing but standard output.
"""
import json
import random
import sys

SEED, COUNT = int(sys.argv[1]), int(sys.argv[2])
PREFIX = sys.argv[3] if len(sys.argv) > 3 else "fz"
T0 = "2026-01-02T03:04:05Z"
WORDS = ["fix", "login", "page", "API", "slow", "Crash", "déjà", "naïve", "日本語", "emoji 🎉", "  padded  ", "a-b", "x_y", "100%",
         "quote\"s", "back\\slash", "tab\there", "Ümlaut", "ß", "MiXeD", "the", "and", "or", "zz-1", "-dash"]
STATUSES = ["open", "open", "open", "in_progress", "blocked", "deferred", "closed", "closed", "review", "tombstone"]
TYPES = ["task", "task", "bug", "feature", "epic", "chore", "docs", "question"]
PEOPLE = ["alice", "bob", "Carol Smith", "dave@example.com"]
# br refuses a tracker with a label of other characters than letters and digits in ASCII, `-`, `_` and `:`: those go in commands only
LABELS = ["ui", "backend", "p1", "needs-review", "Bug", "area:core", "x_y"]
BAD_LABELS = ["über", "two words", "a,b", ""]
DATES = ["2025-06-01T00:00:00Z", "2026-01-01T12:00:00Z", "2026-03-04T05:06:07Z", "2027-01-01T00:00:00Z", "2030-12-31T23:59:59Z"]
KINDS = ["blocks", "blocks", "parent-child", "related", "discovered-from"]


def text(rng, most=4):
    return " ".join(rng.choice(WORDS) for _ in range(rng.randint(1, most)))


def tracker(rng):
    n = rng.randint(2, 8)
    ids = [f"zz-{k}" for k in range(1, n + 1)]
    rows = []
    for k, id_ in enumerate(ids):
        status = rng.choice(STATUSES)
        row = {"id": id_, "title": text(rng), "created_at": rng.choice(DATES[:3]), "updated_at": rng.choice(DATES[:3])}
        if row["updated_at"] < row["created_at"]:
            row["updated_at"] = row["created_at"]
        if status != "open" or rng.random() < 0.3:
            row["status"] = status
        if rng.random() < 0.8:
            row["priority"] = rng.randint(0, 4)
        if rng.random() < 0.7:
            row["issue_type"] = rng.choice(TYPES)
        if rng.random() < 0.5:
            row["assignee"] = rng.choice(PEOPLE)
        if rng.random() < 0.2:
            row["owner"] = rng.choice(PEOPLE)
        if rng.random() < 0.5:
            row["labels"] = sorted(set(rng.sample(LABELS, rng.randint(1, 3))))
        if rng.random() < 0.4:
            row["description"] = text(rng, 8)
        if rng.random() < 0.2:
            row["notes"] = text(rng, 5)
        if rng.random() < 0.2:
            row["design"] = text(rng, 5)
        if rng.random() < 0.25:
            row["acceptance_criteria"] = "".join(f"- [{rng.choice(' x')}] {text(rng, 2)}\n" for _ in range(rng.randint(1, 3)))
        if status in ("closed", "tombstone"):
            row["closed_at"] = row["updated_at"]
            if rng.random() < 0.6:
                row["close_reason"] = text(rng, 3)
        if status == "tombstone":
            row["deleted_at"] = row["updated_at"]
        if rng.random() < 0.15:
            row["due_at"] = rng.choice(DATES)
        if status == "deferred" and rng.random() < 0.6 or rng.random() < 0.08:
            row["defer_until"] = rng.choice(DATES)
        if rng.random() < 0.1:
            row["estimated_minutes"] = rng.choice([0, 30, 90, 480])
        if rng.random() < 0.1:
            row["external_ref"] = rng.choice(["gh-12", "JIRA-7"])
        deps = []
        for other in rng.sample(ids, min(len(ids), rng.randint(0, 2))):
            if other != id_:
                deps.append({"issue_id": id_, "depends_on_id": other, "type": rng.choice(KINDS), "created_at": T0})
        if deps:
            row["dependencies"] = deps
        if rng.random() < 0.25:
            row["comments"] = [{"id": c + 1 + 10 * k, "issue_id": id_, "author": rng.choice(PEOPLE), "text": text(rng, 4),
                                "created_at": rng.choice(DATES[:3])} for c in range(rng.randint(1, 2))]
        rows.append(row)
    return ids, rows


def one_of(rng, *options):
    return list(rng.choice(options))


def filters(rng, ids):
    out = []
    for _ in range(rng.randint(0, 3)):
        out += one_of(rng, ["--status", rng.choice(["open", "closed", "in_progress", "deferred", "review", "open,closed", "all"])],
                      ["--type", rng.choice(TYPES)], ["--assignee", rng.choice(PEOPLE)], ["--unassigned"],
                      ["--label", rng.choice(LABELS)], ["--label-any", ",".join(rng.sample(LABELS, 2))],
                      ["--exclude-label", rng.choice(LABELS)], ["--priority", str(rng.randint(0, 4))],
                      ["--priority-min", str(rng.randint(0, 2))], ["--priority-max", str(rng.randint(2, 4))],
                      ["--title-contains", rng.choice(WORDS).strip()], ["--desc-contains", rng.choice(WORDS).strip()],
                      ["--notes-contains", rng.choice(WORDS).strip()], ["--id", rng.choice(ids)], ["--all"],
                      ["--limit", str(rng.choice([0, 1, 3, 50]))], ["--offset", str(rng.choice([0, 1, 2]))],
                      ["--sort", rng.choice(["priority", "created", "updated", "title", "status", "oldest", "id"])],
                      ["--reverse"], ["--deferred"], ["--overdue"])
    return out


def shown(rng, can_csv=False):
    r = rng.random()
    if r < 0.55:
        return ["--json"]
    if can_csv and r < 0.65:
        return ["--format", "csv"] + (["--fields", rng.choice(["id,title", "id,status,priority,labels", "id,notes,closed_at"])]
                                      if rng.random() < 0.5 else [])
    if can_csv and r < 0.72:
        return [rng.choice(["--long", "--pretty", "--tree"])]
    return []


def command(rng, ids):
    one = rng.choice(ids + ["zz-404"] if rng.random() < 0.05 else ids)
    r = rng.random()
    if r < 0.16:
        return ["list"] + filters(rng, ids) + shown(rng, True)
    if r < 0.22:
        return ["ready"] + one_of(rng, [], ["--limit", "2"], ["--assignee", rng.choice(PEOPLE)], ["--label", rng.choice(LABELS)],
                                   ["--type", rng.choice(TYPES)], ["--priority", "1"], ["--sort", rng.choice(["priority", "oldest", "hybrid"])],
                                   ["--unassigned"]) + shown(rng)
    if r < 0.26:
        return ["blocked"] + one_of(rng, [], ["--detailed"], ["--limit", "1"]) + shown(rng)
    if r < 0.32:
        return ["search", rng.choice(WORDS).strip() or "a"] + filters(rng, ids) + shown(rng, True)
    if r < 0.37:
        return ["count"] + one_of(rng, [], ["--by-status"], ["--by-priority"], ["--by-type"], ["--by-assignee"], ["--by-label"],
                                   ["--include-closed"], ["--status", "open"], ["--unassigned"]) + shown(rng)
    if r < 0.39:
        return ["stale", "--days", str(rng.choice([0, 1, 30, 400]))] + one_of(rng, [], ["--status", "open"]) + shown(rng)
    if r < 0.45:
        return ["show"] + rng.sample(ids, min(len(ids), rng.randint(1, 2))) + shown(rng)
    if r < 0.53:
        out = ["create", text(rng, 3)]
        for _ in range(rng.randint(0, 4)):
            out += one_of(rng, ["--type", rng.choice(TYPES)], ["--priority", str(rng.choice([0, 1, 4, "P2"]))],
                          ["--description", text(rng, 5)], ["--assignee", rng.choice(PEOPLE)], ["--owner", rng.choice(PEOPLE)],
                          ["--labels", ",".join(rng.sample(LABELS, 2))], ["--parent", rng.choice(ids)],
                          ["--deps", rng.choice(ids)], ["--deps", f"related:{rng.choice(ids)}"], ["--estimate", rng.choice(["30", "2h"])],
                          ["--due", rng.choice(DATES + ["+2d"])], ["--defer", rng.choice(DATES + ["+1w"])],
                          ["--external-ref", "gh-9"], ["--status", rng.choice(STATUSES[:6])],
                          ["--acceptance-criteria", "- [ ] one\n- [ ] two"], ["--dry-run"], ["--silent"])
        return out + shown(rng)
    if r < 0.56:
        return ["q", text(rng, 2)] + one_of(rng, [], ["--type", "bug"], ["--priority", "0"], ["--labels", "ui"])
    if r < 0.68:
        out = ["update", one] + (["zz-1"] if rng.random() < 0.1 else [])
        for _ in range(rng.randint(1, 3)):
            out += one_of(rng, ["--title", text(rng, 2)], ["--description", text(rng, 4)], ["--notes", text(rng, 2)],
                          ["--append-notes", text(rng, 2)], ["--design", text(rng, 2)], ["--status", rng.choice(STATUSES[:6])],
                          ["--priority", str(rng.randint(0, 4))], ["--type", rng.choice(TYPES)], ["--assignee", rng.choice(PEOPLE + [""])],
                          ["--owner", rng.choice(PEOPLE)], ["--claim"], ["--due", rng.choice(DATES + [""])],
                          ["--defer", rng.choice(DATES + [""])], ["--estimate", rng.choice(["45", "0"])],
                          ["--add-label", rng.choice(LABELS)], ["--remove-label", rng.choice(LABELS)],
                          ["--set-labels", ",".join(rng.sample(LABELS, 2))], ["--parent", rng.choice(ids + [""])],
                          ["--external-ref", "JIRA-1"], ["--acceptance-criteria", "- [ ] a"], ["--check-acceptance", "1"],
                          ["--uncheck-acceptance", "1"], ["--add-acceptance", text(rng, 2)], ["--force"])
        return out + shown(rng)
    if r < 0.74:
        return ["close", one] + one_of(rng, [], ["--reason", text(rng, 2)], ["--force"], ["--suggest-next"],
                                       [rng.choice(ids)]) + shown(rng)
    if r < 0.77:
        return ["reopen", one] + one_of(rng, [], ["--reason", "again"]) + shown(rng)
    if r < 0.80:
        return ["defer", one] + one_of(rng, [], ["--until", rng.choice(DATES + ["+3d", "tomorrow"])]) + shown(rng)
    if r < 0.82:
        return ["undefer", one] + shown(rng)
    if r < 0.87:
        sub = rng.choice(["add", "remove", "list", "list-all", "rename"])
        if sub in ("add", "remove"):
            return ["label", sub, one, rng.choice(LABELS + ["new-one"] + (BAD_LABELS if rng.random() < 0.2 else []))] + shown(rng)
        if sub == "rename":
            return ["label", "rename", rng.choice(LABELS), rng.choice(["renamed", "ui"])] + shown(rng)
        return ["label", sub] + ([one] if sub == "list" and rng.random() < 0.7 else []) + shown(rng)
    if r < 0.93:
        sub = rng.choice(["add", "remove", "list", "tree", "cycles"])
        if sub in ("add", "remove"):
            other = rng.choice(ids)
            return ["dep", sub, one, other] + (["--type", rng.choice(KINDS)] if sub == "add" and rng.random() < 0.5 else []) + shown(rng)
        if sub == "cycles":
            return ["dep", "cycles"] + one_of(rng, [], ["--include-closed"]) + shown(rng)
        return ["dep", sub, one] + one_of(rng, [], ["--direction", rng.choice(["up", "down", "both"])]) + shown(rng)
    if r < 0.96:
        if rng.random() < 0.5:
            return ["comments", "add", one, text(rng, 3)] + shown(rng)
        return ["comments", one] + shown(rng)
    if r < 0.98:
        return ["epic", rng.choice(["status", "close-eligible"])] + one_of(rng, [], ["--dry-run"]) + shown(rng)
    return ["stats"] + shown(rng)


rng = random.Random(SEED)
print("# name\targuments\tstandard input. Written by fuzz_cases.py.")
for n in range(COUNT):
    ids, rows = tracker(rng)
    words = command(rng, ids)
    if rng.random() < 0.4:
        words.append("--no-db")
    files = {".beads/config.yaml": "issue_prefix: zz\n",
             ".beads/issues.jsonl": "".join(json.dumps(row, separators=(",", ":"), ensure_ascii=False) + "\n" for row in rows)}
    print(f"{PREFIX}_{SEED}_{n}\t{json.dumps(['@bundle'] + words)}\t{json.dumps(json.dumps(files, ensure_ascii=False))}")
