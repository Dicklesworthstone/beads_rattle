"""Adversarial random trackers and questions for slice 72-review-labels:
`label` (`list`, `list-all`, `add`, `remove`, `rename`), `reopen`, `defer`, `undefer`, and `delete`,
including multi-prefix resolution, partial/padded/uppercase IDs, `external:` deps, output modes, and `--no-auto-flush`.
"""
import importlib.util
import json
import pathlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

GOOD_LABELS = ["a", "b", "B", "x-1", "p:q", "Team:Ops_2", "provides:", "z_9", "tag", "ab"]
BAD_LABELS = ["bad!", "a/b", "a b", "café", "x" * 51, ""]
UNTILS = [
    "2027-01-02T03:04:05Z",
    "2020-01-01T00:00:00Z",
    "2027-01-02T05:04:05+02:00",
    "2027-01-02T05:04:05+02:00:00",
    "2027-01-02T03:04:05.5Z",
    "2027-01-02 12:00:00Z",
    "2027-01-02t12:00:00z",
    "2027-05-01",
    "2020-01-15",
    "2028-02-29",
    "2026-02-29",
    "0000-01-01",
    "+30m",
    "+2h",
    "+3d",
    "+1w",
    "-2h",
    "-1d",
    "-30m",
    "+0d",
    "today",
    "yesterday",
    "tomorrow",
    "TOMORROW",
    "next-week",
    "  NextWeek  ",
    "  +2d  ",
    "bogus",
    "+2x",
    "+100000000w",
]
EXT_TARGETS = ["external:proj:cap1", "external:other:auth"]


def _living(rows, exclude=()):
    return [
        row["id"]
        for row in rows
        if row.get("status", "").lower() not in exclude and not row.get("ephemeral") and "-wisp-" not in row["id"]
    ]


def _avoid_wisp_partial_nodb(rows, names, ids, flags):
    wisp_ids = {row["id"] for row in rows if row.get("ephemeral") or "-wisp-" in row["id"]}
    for asked in ids:
        low = asked.strip().lower()
        if low in wisp_ids:
            suffix = low.rsplit("-", 1)[-1]
            if any(suffix in n and n != low for n in names):
                return [f for f in flags if f != "--no-db"]
    return flags


def _mutate_id(rng, name, allow_partial=True):
    r = rng.random()
    if r < 0.08:
        return name.upper()
    if r < 0.14:
        return f"  {name}  "
    if allow_partial and r < 0.34 and "-" in name:
        return name.rsplit("-", 1)[1]
    return name


def _has_internal_edge(rows, target_set):
    valid_ids = {row["id"] for row in rows if not row.get("ephemeral") and "-wisp-" not in row["id"]}
    for row in rows:
        if row["id"] in target_set:
            for dep in row.get("dependencies") or []:
                dst = dep.get("depends_on_id", "")
                if dst in valid_ids and dst in target_set:
                    return True
    return False


def _has_nondet_tombstone(rows, target_set):
    """br 0.7.6 non-determinism (same HashSet loop as DISC-052): on soft delete, an already-tombstone
    issue in final_delete_set with no outgoing valid links and no incoming links from outside
    final_delete_set, but >=1 incoming link from inside final_delete_set, gets updated_at bumped
    50/50 depending on Rust HashSet iteration order."""
    valid_ids = {row["id"] for row in rows if not row.get("ephemeral") and "-wisp-" not in row["id"]}
    by_id = {row["id"]: row for row in rows if row["id"] in valid_ids}
    for tid in target_set:
        row = by_id.get(tid)
        if not row or row.get("status", "").lower() != "tombstone":
            continue
        has_out = any(
            dep.get("depends_on_id", "") in valid_ids or dep.get("depends_on_id", "").startswith("external:")
            for dep in (row.get("dependencies") or [])
        )
        if has_out:
            continue
        in_internal = False
        in_external = False
        for src_id, src in by_id.items():
            for dep in (src.get("dependencies") or []):
                if dep.get("depends_on_id", "") == tid:
                    if src_id in target_set:
                        in_internal = True
                    else:
                        in_external = True
        if in_internal and not in_external:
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
                    if parent not in targets and any(
                        r["id"] == parent and not r.get("ephemeral") and "-wisp-" not in r["id"] for r in rows
                    ):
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
    count = min(int(rng.expovariate(0.16)) + 1, 20)
    odd = rng.random() < 0.06
    multi_pfx = rng.random() < 0.35
    if multi_pfx:
        forms = ["a-%d", "a-%d", "b-%d", "br-%d", "xy-%d", "a-%d.1"]
        if rng.random() < 0.15:
            forms.append("a-wisp-%d")
    else:
        forms = ["a-%d", "a-%d", "b-c-%d", "a-%d.1", "a-wisp-%d"] if rng.random() < 0.12 else ["a-%d"]
    names = []
    seen = set()
    for i in range(1, count + 1):
        cand = rng.choice(forms) % i
        if cand in seen:
            cand = f"a-{i}"
        seen.add(cand)
        names.append(cand)
    rows = [shared.issue(rng, odd, name, names) for name in names]
    # Inject external: dependencies occasionally to stress delete external-bond accounting
    if rng.random() < 0.30:
        for row in rows:
            if rng.random() < 0.25:
                deps = list(row.get("dependencies") or [])
                deps.append({
                    "issue_id": row["id"],
                    "depends_on_id": rng.choice(EXT_TARGETS),
                    "type": rng.choice(["blocks", "related", "conditional-blocks", "waits-for"]),
                    "created_at": "2026-01-02T03:04:05Z",
                })
                row["dependencies"] = deps
    rng.shuffle(rows)
    lines = [
        json.dumps(row, ensure_ascii=rng.random() < 0.3, separators=rng.choice([(",", ":"), (", ", ": ")]))
        for row in rows
    ]
    data = ("\n".join(lines) + rng.choice(["\n", "", "\n\n", "\r\n"])).encode("utf-8", "surrogatepass")
    if odd and rng.random() < 0.25:
        data = shared.spoil(rng, data)
    return rows, names, data, multi_pfx


def _wrap_bundle(rng, data, multi_pfx, extra_files=None):
    files = {".beads/issues.jsonl": data.decode("utf-8", "surrogatepass")}
    env_tags = []
    if extra_files:
        files.update(extra_files)
    if multi_pfx and rng.random() < 0.6:
        choice = rng.choice(["cfg_under", "cfg_dash", "cfg_short", "env_pfx", "empty_cfg"])
        pfx = rng.choice(["a", "b", "br", "XY", "  a  "])
        if choice == "cfg_under":
            files[".beads/config.yaml"] = f"issue_prefix: {pfx}\n"
        elif choice == "cfg_dash":
            files[".beads/config.yaml"] = f"issue-prefix: {pfx}\n"
        elif choice == "cfg_short":
            files[".beads/config.yaml"] = f"prefix: {pfx}\n"
        elif choice == "env_pfx":
            files[".beads/config.yaml"] = ""
            env_tags.append(f"@BD_ISSUE_PREFIX={pfx.strip()}")
        else:
            files[".beads/config.yaml"] = ""
    return env_tags, json.dumps(files).encode("utf-8", "surrogatepass")


def case(rng, _folder):
    rows, names, data, multi_pfx = _make_tracker(rng)
    cmd = rng.choice([
        "label_list_all", "label_list", "label_add", "label_remove", "label_rename",
        "reopen", "defer", "undefer", "delete",
    ])
    use_bundle = False
    extra_files = {}
    env_tags = []
    mode_roll = rng.random()
    flags = []
    if mode_roll < 0.48:
        flags.append("--json")
    elif mode_roll < 0.62:
        env_tags.append("@TOON_DEFAULT_FORMAT=toon")
    elif mode_roll < 0.72:
        env_tags.append("@tty")
    elif mode_roll < 0.78:
        flags.append("-q")
    if rng.random() < 0.22:
        flags.append("--no-db")
    elif cmd not in ("label_list_all", "label_list") and rng.random() < 0.14:
        flags.append("--no-auto-flush")

    if cmd == "label_list_all":
        words = ["label", "list-all", *flags]
    elif cmd == "label_list":
        if rng.random() < 0.35:
            words = ["label", "list", *flags]
        else:
            pool = _living(rows) or names
            target = _mutate_id(rng, rng.choice(pool + ["zzz-9999"] * (rng.random() < 0.05)))
            words = ["label", "list", target, *flags]
            use_bundle = multi_pfx
    elif cmd in ("label_add", "label_remove"):
        sub = "add" if cmd == "label_add" else "remove"
        pool = _living(rows, ("tombstone",)) if rng.random() < 0.88 else names
        pool = pool or names
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        use_flag = rng.random() < 0.55
        ids = [_mutate_id(rng, x, allow_partial=(use_flag or k == 1)) for x in rng.sample(pool, k)]
        if rng.random() < 0.1:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        existing_labels = [lbl for r in rows for lbl in (r.get("labels") or [])] or GOOD_LABELS
        lbl_pool = GOOD_LABELS + existing_labels + (BAD_LABELS if rng.random() < 0.06 else [])
        if use_flag:
            opt_labels = []
            for _ in range(rng.choice([1, 1, 2])):
                pieces = [rng.choice(lbl_pool) for _ in range(rng.choice([1, 2]))]
                opt_labels += ["-l", ",".join(pieces)]
            words = ["label", sub, *ids, *opt_labels, *flags]
        else:
            pos_lbls = [rng.choice(lbl_pool) for _ in range(rng.choice([1, 1, 2]))]
            words = ["label", sub, *ids, *pos_lbls, *flags]
        use_bundle = multi_pfx
    elif cmd == "label_rename":
        existing = [lbl for r in rows for lbl in (r.get("labels") or [])] or GOOD_LABELS
        old_lbl = rng.choice(existing + ["missing", *BAD_LABELS * (rng.random() < 0.05)])
        new_lbl = rng.choice(GOOD_LABELS + [old_lbl] + BAD_LABELS * (rng.random() < 0.05))
        words = ["label", "rename", old_lbl, new_lbl, *flags]
    elif cmd == "reopen":
        if rng.random() < 0.15 and "--json" not in flags and "@TOON_DEFAULT_FORMAT=toon" not in env_tags:
            flags = [*flags, "--robot"]
        if rng.random() < 0.12:
            # Test last-touched fallback
            pool = _living(rows) or names
            extra_files[".beads/last-touched"] = f"{rng.choice(pool)}\nunknown\n"
            use_bundle = True
            words = ["reopen", *flags]
        else:
            closed = [r["id"] for r in rows if r.get("status", "").lower() in ("closed", "done") and not r.get("ephemeral") and "-wisp-" not in r["id"]]
            pool = closed if closed and rng.random() < 0.65 else (_living(rows) or names)
            k = min(len(pool), rng.choice([1, 1, 2, 3]))
            ids = [_mutate_id(rng, x) for x in rng.sample(pool, k)]
            if rng.random() < 0.08:
                ids.append(ids[0])
            flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
            opts = []
            if rng.random() < 0.35:
                opts += [rng.choice(["-r", "--reason"]), rng.choice(["recheck", "", "   ", "-dash", "line1\tline2"])]
            if rng.random() < 0.12:
                opts += ["--actor", rng.choice(["ann", "bob"])]
            words = ["reopen", *ids, *opts, *flags]
            use_bundle = multi_pfx
    elif cmd == "defer":
        pool = _living(rows) if rng.random() < 0.9 else names
        pool = pool or names
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        ids = [_mutate_id(rng, x) for x in rng.sample(pool, k)]
        if rng.random() < 0.08:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        if rng.random() < 0.15 and "--json" not in flags and "@TOON_DEFAULT_FORMAT=toon" not in env_tags:
            flags = [*flags, "--robot"]
        opts = []
        if rng.random() < 0.7:
            opts += [f"--until={rng.choice(UNTILS)}"]
        if rng.random() < 0.25:
            opts += ["--transition-comment", rng.choice(["hold on", "  padded  ", "-dash", "   "])]
        if rng.random() < 0.12:
            opts += ["--actor", rng.choice(["ann", "bob"])]
        words = ["defer", *ids, *opts, *flags]
        use_bundle = multi_pfx
    elif cmd == "undefer":
        deferred = [
            r["id"]
            for r in rows
            if (r.get("status", "").lower() == "deferred" or r.get("defer_until"))
            and not r.get("ephemeral")
            and "-wisp-" not in r["id"]
        ]
        pool = deferred if deferred and rng.random() < 0.7 else (_living(rows) or names)
        k = min(len(pool), rng.choice([1, 1, 2, 3]))
        ids = [_mutate_id(rng, x) for x in rng.sample(pool, k)]
        if rng.random() < 0.08:
            ids.append(ids[0])
        flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
        if rng.random() < 0.15 and "--json" not in flags and "@TOON_DEFAULT_FORMAT=toon" not in env_tags:
            flags = [*flags, "--robot"]
        opts = []
        if rng.random() < 0.25:
            opts += ["--transition-comment", rng.choice(["resumed", "-back", "   "])]
        if rng.random() < 0.12:
            opts += ["--actor", rng.choice(["ann", "bob"])]
        words = ["undefer", *ids, *opts, *flags]
        use_bundle = multi_pfx
    else:  # delete
        is_hard = rng.random() < 0.4
        is_dry = rng.random() < 0.22
        if is_hard and rng.random() < 0.2:
            opts = ["--hard"] + ["--dry-run"] * is_dry
            words = ["delete", *opts, *flags]
        else:
            pool = _living(rows) if rng.random() < 0.9 else names
            pool = pool or names
            k = min(len(pool), rng.choice([1, 1, 2, 3]))
            chosen = rng.sample(pool, k)
            ids = [_mutate_id(rng, x) for x in chosen]
            if rng.random() < 0.08:
                ids.append(ids[0])
            flags = _avoid_wisp_partial_nodb(rows, names, ids, flags)
            mode_opt = rng.choice([[], ["--force"], ["--cascade"]])
            final_set = _cascade_set(rows, {x.lower() for x in chosen}) if "--cascade" in mode_opt else {x.lower() for x in chosen}
            # DISC-052: avoid --hard + structured output when an internal edge connects two deleted issues.
            if is_hard and not is_dry and _has_internal_edge(rows, final_set):
                flags = [f for f in flags if f != "--json"]
                env_tags = [t for t in env_tags if t not in ("@TOON_DEFAULT_FORMAT=toon", "@tty")]
            # Avoid br 0.7.6 HashSet-order non-determinism on already-tombstone soft delete with internal-only incoming edge.
            if not is_hard and not is_dry and _has_nondet_tombstone(rows, final_set):
                is_dry = True
            opts = [*mode_opt, *["--hard"] * is_hard, *["--dry-run"] * is_dry]
            if rng.random() < 0.25:
                opts += ["--reason", rng.choice(["obsolete", "", "cleanup"])]
            if rng.random() < 0.12:
                opts += ["--actor", rng.choice(["ann", "bob"])]
            if rng.random() < 0.12:
                extra_files["ids.txt"] = "# ids\r\n" + "\r\n".join(ids[:1]) + "\r\n\r\n"
                ids = ids[1:]
                opts += ["--from-file", "ids.txt"]
                use_bundle = True
            words = ["delete", *ids, *opts, *flags]
            use_bundle = use_bundle or multi_pfx

    if use_bundle:
        bundle_env, data = _wrap_bundle(rng, data, multi_pfx, extra_files)
        env_tags = [*env_tags, *bundle_env, "@bundle"]
    if rng.random() < 0.5:
        clock = "@clock=1790000000." + rng.choice(["5", "000001", "123456789", "9994", "9996", f"{rng.randrange(10**9):09}"])
        words = [clock, *env_tags, *words]
    else:
        words = [*env_tags, *words]
    return words, data
