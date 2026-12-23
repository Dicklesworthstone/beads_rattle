"""Random trackers and questions for slice 09 (`label`, `q`, `defer`, `undefer`, `delete`)."""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

GOOD_LABELS = ["a", "b", "B", "x-1", "p:q", "z_9", "tag", "ab"]
BAD_LABELS = ["bad!", "a b", "x" * 51]
UNTILS = [
    "2027-01-02T03:04:05Z",
    "2027-01-02T05:04:05+02:00",
    "2027-01-02T05:04:05+02:00:00",
    "2027-01-02T03:04:05.5Z",
    "2027-05-01",
    "0000-01-01",
    "+30m",
    "+2h",
    "+3d",
    "+1w",
    "-2h",
    "+0m",
    "today",
    "yesterday",
    "tomorrow",
    "next-week",
    "  NextWeek  ",
    "bogus",
    "+2x",
    "+100000000w",
]


def _living(rows, exclude=()):
    return [row["id"] for row in rows if row.get("status", "").lower() not in exclude and not row.get("ephemeral") and "-wisp-" not in row["id"]]


def _avoid_wisp_partial_nodb(rows, names, ids, flags):
    """If an asked ID is a wisp whose suffix is a substring of another ID, drop --no-db (DISC-012 history quirk)."""
    wisp_ids = {row["id"] for row in rows if row.get("ephemeral") or "-wisp-" in row["id"]}
    for asked in ids:
        low = asked.lower()
        if low in wisp_ids:
            suffix = low.rsplit("-", 1)[-1]
            if any(suffix in n and n != low for n in names):
                return [f for f in flags if f != "--no-db"]
    return flags


def _maybe_upper(rng, name):
    return name.upper() if rng.random() < 0.08 else name


def _has_internal_edge(rows, target_set):
    valid_ids = {row["id"] for row in rows if not row.get("ephemeral") and "-wisp-" not in row["id"]}
    for row in rows:
        if row["id"] in target_set:
            for dep in row.get("dependencies") or []:
                dst = dep.get("depends_on_id", "")
                if dst in valid_ids and dst in target_set:
                    return True
    return False


def _direct_deps(rows, targets):
    out = set()
    for row in rows:
        rid = row["id"]
        if rid in targets or row.get("ephemeral") or "-wisp-" in rid:
            continue
        for dep in row.get("dependencies") or []:
            if dep.get("type", "").lower() in ("blocks", "conditional-blocks", "waits-for") and dep.get("depends_on_id") in targets:
                out.add(rid)
    for row in rows:
        rid = row["id"]
        if rid in targets and not row.get("ephemeral") and "-wisp-" not in rid:
            for dep in row.get("dependencies") or []:
                if dep.get("type", "").lower() == "parent-child":
                    parent = dep.get("depends_on_id")
                    if parent not in targets and any(r["id"] == parent and not r.get("ephemeral") and "-wisp-" not in r["id"] for r in rows):
                        out.add(parent)
    return out


def _cascade_set(rows, initial):
    seen = set(initial)
    while True:
        more = _direct_deps(rows, seen)
        if not more:
            return seen
        seen |= more


def _make_tracker(rng):
    count = min(int(rng.expovariate(0.14)) + 1, 25)
    odd = rng.random() < 0.08
    forms = ["a-%d", "a-%d", "b-c-%d", "a-%d.1", "a-wisp-%d"] if rng.random() < 0.12 else ["a-%d"]
    names = [rng.choice(forms) % i for i in range(1, count + 1)]
    if odd and rng.random() < 0.05:
        names[-1] = names[0]
    rows = [shared.issue(rng, odd, name, names) for name in names]
    rng.shuffle(rows)
    lines = [json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=rng.choice([(",", ":"), (", ", ": ")])) for row in rows]
    data = ("\n".join(lines) + rng.choice(["\n", "", "\n\n", "\r\n"])).encode("utf-8", "surrogatepass")
    if odd and rng.random() < 0.35:
        data = shared.spoil(rng, data)
    return rows, names, data


def case(rng, _folder):
    rows, names, data = _make_tracker(rng)
    cmd = rng.choice(["label_list", "label_add", "label_remove", "label_rename", "q", "defer", "undefer", "delete"])
    flags = ["--json"] * (rng.random() < 0.6) + ["--no-db"] * (rng.random() < 0.3) + ["-q"] * (rng.random() < 0.08)

    if cmd == "label_list":
        if rng.random() < 0.5:
            words = ["label", "list", *flags]
        else:
            pool = _living(rows) or names
            target = _maybe_upper(rng, rng.choice(pool + ["zzz-9999"] * (rng.random() < 0.05)))
            words = ["label", "list", target, *flags]
    elif cmd in ("label_add", "label_remove"):
        sub = "add" if cmd == "label_add" else "remove"
        pool = _living(rows, ("tombstone",)) if rng.random() < 0.9 else names
        pool = pool or names
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        ids = [_maybe_upper(rng, x) for x in rng.sample(pool, k)]
        if rng.random() < 0.1:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        existing_labels = [lbl for r in rows for lbl in (r.get("labels") or [])] or GOOD_LABELS
        lbl_pool = GOOD_LABELS + existing_labels + (BAD_LABELS if rng.random() < 0.06 else [])
        if rng.random() < 0.55:
            opt_labels = []
            for _ in range(rng.choice([1, 1, 2])):
                pieces = [rng.choice(lbl_pool) for _ in range(rng.choice([1, 2]))]
                opt_labels += ["-l", ",".join(pieces)]
            words = ["label", sub, *ids, *opt_labels, *flags]
        else:
            # Positional labels: keep IDs lowercase when >1 ID so br's parse_id recognizes them as IDs,
            # or allow occasional uppercase to test split boundary too.
            pos_lbls = [rng.choice(lbl_pool) for _ in range(rng.choice([1, 1, 2]))]
            words = ["label", sub, *ids, *pos_lbls, *flags]
    elif cmd == "label_rename":
        existing = [lbl for r in rows for lbl in (r.get("labels") or [])] or GOOD_LABELS
        old_lbl = rng.choice(existing + ["missing", *BAD_LABELS * (rng.random() < 0.05)])
        new_lbl = rng.choice(GOOD_LABELS + [old_lbl] + BAD_LABELS * (rng.random() < 0.05))
        words = ["label", "rename", old_lbl, new_lbl, *flags]
    elif cmd == "q":
        title_words = [rng.choice(["Quick", "two words", "\u00e9", "a\"b\\c", "\x01\x7f", "  spaced  "]) for _ in range(rng.choice([1, 1, 2]))]
        if rng.random() < 0.04:
            title_words = ["   "]
        opts = []
        if rng.random() < 0.35:
            opts += ["-p", rng.choice(["0", "1", "P2", "p4", "4", "9"])]
        if rng.random() < 0.35:
            opts += ["-t", rng.choice(["task", "bug", "BUG", "feature", "Spike", "t" * 51])]
        if rng.random() < 0.4:
            for _ in range(rng.choice([1, 2])):
                opts += ["-l", ",".join(rng.choice(GOOD_LABELS + ["bad!", "a b", ""]) for _ in range(rng.choice([1, 2, 3])))]
        if rng.random() < 0.3:
            opts += [rng.choice(["-d", "--body"]), rng.choice(["", "body text", "-dash item", "line1\nline2", "\u00e9"])]
        if rng.random() < 0.25:
            opts += [rng.choice(["-e", "--estimate"]), rng.choice(["0", "15", "525960", "525961"])]
        if rng.random() < 0.25:
            parents = _living(rows, ("tombstone",))
            if parents:
                p = _maybe_upper(rng, rng.choice(parents))
                opts += ["--parent", p]
        if rng.random() < 0.15:
            opts += ["--actor", rng.choice(["bob", "ann", " \u00e9", ""])]
        words = ["q", *title_words, *opts, *flags]
    elif cmd == "defer":
        pool = _living(rows) if rng.random() < 0.92 else names
        pool = pool or names
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        ids = [_maybe_upper(rng, x) for x in rng.sample(pool, k)]
        if rng.random() < 0.08:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        if rng.random() < 0.15 and "--json" not in flags:
            flags = [*flags, "--robot"]
        opts = []
        if rng.random() < 0.65:
            opts += [f"--until={rng.choice(UNTILS)}"]
        if rng.random() < 0.25:
            opts += ["--transition-comment", rng.choice(["hold on", "  padded  ", "-dash", "   "])]
        if rng.random() < 0.12:
            opts += ["--actor", rng.choice(["ann", "bob"])]
        if rng.random() < 0.1:
            opts += ["--agent-name", "ag", "--harness", "hr", "--model", "md"]
        words = ["defer", *ids, *opts, *flags]
    elif cmd == "undefer":
        deferred = [r["id"] for r in rows if (r.get("status", "").lower() == "deferred" or r.get("defer_until")) and not r.get("ephemeral") and "-wisp-" not in r["id"]]
        pool = deferred if deferred and rng.random() < 0.7 else (_living(rows) or names)
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        ids = [_maybe_upper(rng, x) for x in rng.sample(pool, k)]
        if rng.random() < 0.08:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        if rng.random() < 0.15 and "--json" not in flags:
            flags = [*flags, "--robot"]
        opts = []
        if rng.random() < 0.25:
            opts += ["--transition-comment", rng.choice(["resumed", "-back", "   "])]
        if rng.random() < 0.12:
            opts += ["--actor", rng.choice(["ann", "bob"])]
        words = ["undefer", *ids, *opts, *flags]
    else:  # delete
        is_hard = rng.random() < 0.35
        is_dry = rng.random() < 0.25
        if is_hard and rng.random() < 0.25:
            # Purge all tombstones mode
            opts = ["--hard"] + ["--dry-run"] * is_dry
            words = ["delete", *opts, *flags]
        else:
            pool = _living(rows) if rng.random() < 0.9 else names
            pool = pool or names
            k = min(len(pool), rng.choice([1, 1, 2, 3]))
            ids = [_maybe_upper(rng, x) for x in rng.sample(pool, k)]
            if rng.random() < 0.08:
                ids.append(ids[0])
            flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
            mode_opt = rng.choice([[], ["--force"], ["--cascade"]])
            final_set = _cascade_set(rows, {x.lower() for x in ids}) if "--cascade" in mode_opt else {x.lower() for x in ids}
            # DISC-052: avoid --hard --json when an internal edge connects two deleted issues.
            if is_hard and "--json" in flags and not is_dry and _has_internal_edge(rows, final_set):
                flags = [f for f in flags if f != "--json"]
            opts = [*mode_opt, *["--hard"] * is_hard, *["--dry-run"] * is_dry]
            if rng.random() < 0.25:
                opts += ["--reason", rng.choice(["obsolete", "", "cleanup"])]
            if rng.random() < 0.12:
                opts += ["--actor", rng.choice(["ann", "bob"])]
            words = ["delete", *ids, *opts, *flags]

    if rng.random() < 0.5:
        words = ["@clock=1790000000." + rng.choice(["5", "000001", "123456789", "9994", "9996", f"{rng.randrange(10**9):09}"]), *words]
    return words, data
