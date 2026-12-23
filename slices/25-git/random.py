"""Random trackers wrapped in real `.git` repositories for slice 25 (`stats`/`status`, `orphans`, `changelog`, `vcs-status`)."""
import hashlib
import importlib.util
import json
import pathlib
import struct
import zlib

spec = importlib.util.spec_from_file_location("random_cases", pathlib.Path(__file__).resolve().parents[2] / "random_cases.py")
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

DEFAULT_NOW = 1790000000
CFG_STD = "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
CFG_BARE = "[core]\n\trepositoryformatversion = 0\n\tbare = true\n"
CFG_NO_FM = "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
CFG_CRLF = "[core]\n\trepositoryformatversion = 0\n\tautocrlf = true\n\tbare = false\n"
CFG_256 = "[core]\n\trepositoryformatversion = 1\n\tfilemode = true\n\tbare = false\n[extensions]\n\tobjectformat = sha256\n"


def git_obj(kind, payload, use256=False):
    raw = f"{kind} {len(payload)}\0".encode() + payload
    sha = hashlib.sha256(raw).hexdigest() if use256 else hashlib.sha1(raw).hexdigest()
    return sha, f".git/objects/{sha[:2]}/{sha[2:]}", "hex:" + zlib.compress(raw).hex()


def git_tree(entries, use256=False):
    def key(item):
        mode, name, _ = item
        return name.encode() + (b"/" if mode == "40000" else b"")
    buf = bytearray()
    for mode, name, sha in sorted(entries, key=key):
        buf += f"{mode} {name}\0".encode() + bytes.fromhex(sha)
    return git_obj("tree", bytes(buf), use256=use256)


def git_commit(tree_sha, parents, ts, msg, author_ts=None, use256=False):
    if author_ts is None:
        author_ts = ts
    lines = [f"tree {tree_sha}"] + [f"parent {p}" for p in parents]
    lines += [f"author Test <t@example.com> {author_ts} +0000", f"committer Test <t@example.com> {ts} +0000"]
    body = ("\n".join(lines) + "\n\n" + msg).encode("utf-8")
    return git_obj("commit", body, use256=use256)


def git_tag(target_sha, target_type, name, ts, msg="release\n", use256=False):
    lines = [f"object {target_sha}", f"type {target_type}", f"tag {name}"]
    if ts is not None:
        lines.append(f"tagger Test <t@example.com> {ts} +0000")
    body = ("\n".join(lines) + "\n\n" + msg).encode("utf-8")
    return git_obj("tag", body, use256=use256)


def pack_header(obj_type, size):
    out = bytearray()
    c = (obj_type << 4) | (size & 0x0F)
    size >>= 4
    while size > 0:
        out.append(c | 0x80)
        c = size & 0x7F
        size >>= 7
    out.append(c)
    return bytes(out)


def varint_le(val):
    out = bytearray()
    while True:
        b = val & 0x7F
        val >>= 7
        if val:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def ofs_encode(dist):
    parts = [dist & 0x7F]
    dist >>= 7
    while dist > 0:
        dist -= 1
        parts.append((dist & 0x7F) | 0x80)
        dist >>= 7
    return bytes(reversed(parts))


def make_pack(items):
    """items: list of (kind, payload_bytes, delta_mode) where delta_mode is None or ('ofs'|'ref', base_sha)."""
    type_num = {"commit": 1, "tree": 2, "blob": 3, "tag": 4}
    # Deduplicate by SHA so no pack ever has duplicate objects or self-referential deltas.
    unique_items = []
    seen_shas = set()
    for kind, payload, delta_mode in items:
        raw = f"{kind} {len(payload)}\0".encode() + payload
        sha = hashlib.sha1(raw).digest()
        if sha in seen_shas:
            continue
        seen_shas.add(sha)
        unique_items.append((kind, payload, delta_mode, sha))
    pack = bytearray(b"PACK") + struct.pack(">II", 2, len(unique_items))
    entries = []
    sha_to_info = {}
    shas = []
    for kind, payload, delta_mode, sha in unique_items:
        shas.append(sha)
        off = len(pack)
        start = off
        use_delta = None
        if delta_mode is not None:
            mode, base_sha = delta_mode
            if base_sha != sha and base_sha in sha_to_info:
                use_delta = (mode, base_sha)
        if use_delta is None:
            pack += pack_header(type_num[kind], len(payload))
            pack += zlib.compress(payload)
        else:
            mode, base_sha = use_delta
            base_off, base_payload = sha_to_info[base_sha]
            delta = bytearray(varint_le(len(base_payload)) + varint_le(len(payload)))
            pos = 0
            if len(base_payload) >= 4 and payload[:4] == base_payload[:4]:
                delta += bytes([0x80 | 0x10, 4])
                pos = 4
            while pos < len(payload):
                chunk = payload[pos:pos + 127]
                delta.append(len(chunk))
                delta += chunk
                pos += len(chunk)
            if mode == "ofs":
                pack += pack_header(6, len(delta))
                pack += ofs_encode(off - base_off)
                pack += zlib.compress(bytes(delta))
            else:
                pack += pack_header(7, len(delta))
                pack += base_sha
                pack += zlib.compress(bytes(delta))
        sha_to_info[sha] = (off, payload)
        crc = zlib.crc32(pack[start:]) & 0xFFFFFFFF
        entries.append((sha, crc, off))
    pack_sha = hashlib.sha1(bytes(pack)).digest()
    pack += pack_sha
    entries.sort(key=lambda e: e[0])
    idx = bytearray(b"\xfftOc") + struct.pack(">I", 2)
    fanout = [0] * 256
    for sha, _, _ in entries:
        for b in range(sha[0], 256):
            fanout[b] += 1
    for c in fanout:
        idx += struct.pack(">I", c)
    for sha, _, _ in entries:
        idx += sha
    for _, crc, _ in entries:
        idx += struct.pack(">I", crc)
    for _, _, off in entries:
        idx += struct.pack(">I", off)
    idx += pack_sha
    idx += hashlib.sha1(bytes(idx)).digest()
    name = pack_sha.hex()
    return {
        f".git/objects/pack/pack-{name}.pack": "hex:" + bytes(pack).hex(),
        f".git/objects/pack/pack-{name}.idx": "hex:" + bytes(idx).hex(),
    }, [s.hex() for s in shas]


def build_index_v2(entries, use256=False):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 2, len(entries))
    for path, mode, sha, stage, assume in entries:
        pb = path.encode()
        flags = min(len(pb), 0x0FFF) | ((stage & 3) << 12) | (0x8000 if assume else 0)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags) + pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += (hashlib.sha256(bytes(buf)).digest() if use256 else hashlib.sha1(bytes(buf)).digest())
    return "hex:" + bytes(buf).hex()


def build_index_v3_skip(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 3, len(entries))
    for path, mode, sha, stage, skip in entries:
        pb = path.encode()
        flags = min(len(pb), 0x0FFF) | ((stage & 3) << 12) | (0x4000 if skip else 0)
        entry = bytearray(struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0))
        entry += bytes.fromhex(sha) + struct.pack(">H", flags)
        if skip:
            entry += struct.pack(">H", 0x4000)
        entry += pb + b"\x00"
        while len(entry) % 8 != 0:
            entry += b"\x00"
        buf += entry
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def build_index_v4(entries):
    entries = sorted(entries, key=lambda e: (e[0].encode(), e[3]))
    buf = bytearray(b"DIRC") + struct.pack(">II", 4, len(entries))
    prev = b""
    for path, mode, sha, stage in entries:
        pb = path.encode()
        common = 0
        while common < len(prev) and common < len(pb) and prev[common] == pb[common]:
            common += 1
        strip = len(prev) - common
        suffix = pb[common:]
        flags = min(len(pb), 0x0FFF) | ((stage & 3) << 12)
        buf += struct.pack(">IIIIIIIIII", 0, 0, 0, 0, 0, 0, mode, 0, 0, 0)
        buf += bytes.fromhex(sha) + struct.pack(">H", flags)
        buf += ofs_encode(strip) + suffix + b"\x00"
        prev = pb
    buf += hashlib.sha1(bytes(buf)).digest()
    return "hex:" + bytes(buf).hex()


def parse_rows(data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    rows = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return None
        if not isinstance(obj, dict) or not isinstance(obj.get("id"), str):
            return None
        rows.append(obj)
    return rows


def dump_jsonl(rows):
    return "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode("utf-8")


def mutate_rows(rng, rows):
    """Return a plausible earlier/modified JSONL snapshot for git history diffs."""
    out = [dict(r) for r in rows]
    if not out:
        return out
    action = rng.choice(["status", "title", "drop", "tombstone", "noop_ts", "add_label"])
    idx = rng.randrange(len(out))
    item = dict(out[idx])
    if action == "status":
        item["status"] = rng.choice(["open", "in_progress", "closed", "tombstone"])
        if item["status"] in ("closed", "tombstone"):
            item["closed_at"] = "2026-09-21T12:00:00Z"
        else:
            item.pop("closed_at", None)
        out[idx] = item
    elif action == "title":
        item["title"] = item.get("title", "T") + " v2"
        out[idx] = item
    elif action == "drop" and len(out) > 1:
        out.pop(idx)
    elif action == "tombstone":
        item["status"] = "tombstone"
        item["closed_at"] = "2026-09-21T12:00:00Z"
        out[idx] = item
    elif action == "noop_ts":
        item["updated_at"] = "2026-09-21T13:00:00Z"
        out[idx] = item
    elif action == "add_label":
        labs = list(item.get("labels", []))
        labs.append("g" + str(rng.randint(1, 5)))
        item["labels"] = labs
        out[idx] = item
    return out


def commit_tree_for(jsonl_bytes, use256=False, extra_beads=None):
    files = {}
    b_sha, b_p, b_d = git_obj("blob", jsonl_bytes, use256=use256)
    files[b_p] = b_d
    beads_entries = [("100644", "issues.jsonl", b_sha)]
    if extra_beads:
        for name, content in extra_beads:
            eb_sha, eb_p, eb_d = git_obj("blob", content, use256=use256)
            files[eb_p] = eb_d
            beads_entries.append(("100644", name, eb_sha))
    tb_sha, tb_p, tb_d = git_tree(beads_entries, use256=use256)
    files[tb_p] = tb_d
    tr_sha, tr_p, tr_d = git_tree([("40000", ".beads", tb_sha)], use256=use256)
    files[tr_p] = tr_d
    return b_sha, tr_sha, files


def build_git_bundle(rng, data, now_epoch, cmd):
    """Build a deterministic `@bundle` with `.beads/` and a varied `.git/` repo."""
    rows = parse_rows(data)
    ids = [r["id"] for r in (rows or []) if isinstance(r.get("id"), str)]
    bundle = {
        ".beads/config.yaml": f"issue_prefix: {rng.choice(['zz', 'br', 'a'])}\n",
        ".beads/issues.jsonl": data.decode("utf-8") if rows is not None else "hex:" + data.hex(),
    }

    variant = rng.random()
    # Edge variants: broken .git, unborn HEAD, bare repo, no .git
    if variant < 0.06:
        bundle[".git/HEAD"] = "ref: refs/heads/main\n"
        return bundle, {"kind": "broken"}
    if variant < 0.12:
        bundle[".git/HEAD"] = "ref: refs/heads/main\n"
        bundle[".git/config"] = CFG_STD
        bundle[".git/objects/info/.keep"] = ""
        bundle[".git/refs/heads/.keep"] = ""
        return bundle, {"kind": "unborn"}
    if variant < 0.17:
        # Bare repo
        use256 = False
        b_sha, tr_sha, objs = commit_tree_for(data, use256=use256)
        c_sha, c_p, c_d = git_commit(tr_sha, [], now_epoch - 300, "Bare commit\n", use256=use256)
        bundle.update(objs)
        bundle[c_p] = c_d
        bundle[".git/HEAD"] = "ref: refs/heads/main\n"
        bundle[".git/refs/heads/main"] = c_sha + "\n"
        bundle[".git/config"] = CFG_BARE
        return bundle, {"kind": "bare", "commits": [c_sha], "tags": []}

    use256 = (variant < 0.25)
    use_pack = (not use256) and (0.25 <= variant < 0.42)
    use_packed_refs = (not use256) and rng.random() < 0.35

    # Build 1 to 4 snapshots
    n_commits = rng.randint(1, 4)
    snaps = [data]
    if rows is not None and n_commits > 1:
        cur_rows = rows
        for _ in range(n_commits - 1):
            cur_rows = mutate_rows(rng, cur_rows)
            snaps.insert(0, dump_jsonl(cur_rows))
    else:
        for _ in range(n_commits - 1):
            snaps.insert(0, data)

    # Pick timestamps: mix recent (within 24h) and older (for changelog / outside stats window)
    if cmd == "changelog":
        base_ts = rng.choice([1767225600, 1768435200, 1769904000, 1770681600, 1772323200])
        step = rng.choice([3600, 86400, 432000])
        times = [base_ts + i * step for i in range(n_commits)]
    else:
        # Around now_epoch, some inside 24h, some older than 24h
        start_offset = rng.choice([120, 3600, 43200, 86400, 90000, 200000])
        times = sorted([max(1700000000, now_epoch - start_offset + i * rng.choice([60, 1800, 10000])) for i in range(n_commits)])
        times = [min(t, now_epoch - 10) for t in times]

    # Build commit messages that sometimes mention candidate IDs (for orphans)
    msgs = []
    for i in range(n_commits):
        if ids and rng.random() < 0.65:
            pick_id = rng.choice(ids)
            if rng.random() < 0.25:
                pick_id = pick_id.upper()
            fmt = rng.choice([
                f"Fix {pick_id}\n",
                f"Work on ({pick_id})\n",
                f"Start {pick_id}\nsecond line\n\nBody text\n",
                f"No match x{pick_id}y\n\nBody mentions {pick_id}\n",
                f"Refs {pick_id} and done\n",
            ])
            msgs.append(fmt)
        else:
            msgs.append(f"Commit {i}\n")

    blob_shas = []
    commit_shas = []
    packed_items = []
    if use_pack:
        # Pack blobs (with OFS/REF deltas against first blob), trees, and commits together
        first_blob_sha = None
        for i, snap in enumerate(snaps):
            b_raw = f"blob {len(snap)}\0".encode() + snap
            b_digest = hashlib.sha1(b_raw).digest()
            b_sha = b_digest.hex()
            if i == 0:
                first_blob_sha = b_digest
                dmode = None
            elif rng.random() < 0.6 and b_digest != first_blob_sha:
                dmode = (rng.choice(["ofs", "ref"]), first_blob_sha)
            else:
                dmode = None
            packed_items.append(("blob", snap, dmode))
            blob_shas.append(b_sha)

            tb_body = f"100644 issues.jsonl\0".encode() + bytes.fromhex(b_sha)
            packed_items.append(("tree", tb_body, None))
            tb_sha = hashlib.sha1(f"tree {len(tb_body)}\0".encode() + tb_body).hexdigest()

            tr_body = f"40000 .beads\0".encode() + bytes.fromhex(tb_sha)
            packed_items.append(("tree", tr_body, None))
            tr_sha = hashlib.sha1(f"tree {len(tr_body)}\0".encode() + tr_body).hexdigest()

            parents = [commit_shas[-1]] if commit_shas else []
            clines = [f"tree {tr_sha}"] + [f"parent {p}" for p in parents]
            clines += [f"author Test <t@example.com> {times[i]} +0000", f"committer Test <t@example.com> {times[i]} +0000"]
            c_body = ("\n".join(clines) + "\n\n" + msgs[i]).encode("utf-8")
            packed_items.append(("commit", c_body, None))
            c_sha = hashlib.sha1(f"commit {len(c_body)}\0".encode() + c_body).hexdigest()
            commit_shas.append(c_sha)
        pack_files, _ = make_pack(packed_items)
        bundle.update(pack_files)
    else:
        for i, snap in enumerate(snaps):
            b_sha, tr_sha, objs = commit_tree_for(snap, use256=use256)
            bundle.update(objs)
            blob_shas.append(b_sha)
            parents = [commit_shas[-1]] if commit_shas else []
            c_sha, c_p, c_d = git_commit(tr_sha, parents, times[i], msgs[i], use256=use256)
            bundle[c_p] = c_d
            commit_shas.append(c_sha)

        # Occasional merge commit on loose SHA-1 repos
        if not use256 and len(commit_shas) >= 2 and rng.random() < 0.25:
            # Side branch from commit 0
            side_snap = dump_jsonl(mutate_rows(rng, rows)) if rows else data
            sb_sha, str_sha, sobjs = commit_tree_for(side_snap, use256=False)
            bundle.update(sobjs)
            sc_sha, sc_p, sc_d = git_commit(str_sha, [commit_shas[0]], times[-1] - 5, "Side branch\n")
            bundle[sc_p] = sc_d
            # TREESAME merge (same tree as main) or evil merge
            if rng.random() < 0.7:
                mb_sha, mtr_sha, mobjs = commit_tree_for(snaps[-1], use256=False)
            else:
                evil_snap = dump_jsonl(mutate_rows(rng, rows)) if rows else (data + b"\n")
                mb_sha, mtr_sha, mobjs = commit_tree_for(evil_snap, use256=False)
                bundle[".beads/issues.jsonl"] = evil_snap.decode("utf-8") if rows else ("hex:" + evil_snap.hex())
            bundle.update(mobjs)
            mc_sha, mc_p, mc_d = git_commit(mtr_sha, [commit_shas[-1], sc_sha], times[-1] + 5, "Merge side\n")
            bundle[mc_p] = mc_d
            commit_shas.append(mc_sha)
            blob_shas.append(mb_sha)

    # Tags (lightweight, annotated, taggerless)
    tags = []
    packed_ref_lines = []
    ann_tags = []
    if commit_shas:
        t_target = commit_shas[0]
        if rng.random() < 0.6:
            if use_packed_refs:
                packed_ref_lines.append(f"{t_target} refs/tags/v1")
            else:
                bundle[".git/refs/tags/v1"] = t_target + "\n"
            tags.append("v1")
        if rng.random() < 0.5:
            tag_ts = times[0] + rng.choice([0, 3600, 86400]) if rng.random() < 0.8 else None
            ta_sha, ta_p, ta_d = git_tag(t_target, "commit", "v2", tag_ts, "Release v2\n", use256=use256)
            bundle[ta_p] = ta_d
            if use_packed_refs:
                packed_ref_lines.append(f"{ta_sha} refs/tags/v2")
            else:
                bundle[".git/refs/tags/v2"] = ta_sha + "\n"
            tags.append("v2")
            ann_tags.append("v2")

    # Optional extra branch for orphans `--all`
    if len(commit_shas) >= 2 and ids and rng.random() < 0.35:
        ex_id = rng.choice(ids)
        _, xtr_sha, xobjs = commit_tree_for(snaps[-1], use256=use256)
        bundle.update(xobjs)
        xc_sha, xc_p, xc_d = git_commit(xtr_sha, [commit_shas[0]], times[-1] + 15, f"Feature {ex_id}\n", use256=use256)
        bundle[xc_p] = xc_d
        if use_packed_refs:
            packed_ref_lines.append(f"{xc_sha} refs/heads/feat")
        else:
            bundle[".git/refs/heads/feat"] = xc_sha + "\n"

    # HEAD (normal or detached)
    head_sha = commit_shas[-1]
    if rng.random() < 0.15:
        bundle[".git/HEAD"] = head_sha + "\n"
        bundle[".git/refs/heads/.keep"] = ""
    else:
        bundle[".git/HEAD"] = "ref: refs/heads/main\n"
        if use_packed_refs:
            packed_ref_lines.append(f"{head_sha} refs/heads/main")
            bundle[".git/refs/heads/.keep"] = ""
        else:
            bundle[".git/refs/heads/main"] = head_sha + "\n"
    if packed_ref_lines:
        hdr = "# pack-refs with: peeled fully-peeled sorted\n" if rng.random() < 0.5 else ""
        packed_ref_lines.sort(key=lambda line: line.split(" ", 1)[1])
        bundle[".git/packed-refs"] = hdr + "\n".join(packed_ref_lines) + "\n"

    # Config & optional index / gitignore / gitattributes (especially rich for vcs-status)
    cfg = CFG_256 if use256 else CFG_STD
    if cmd == "vcs-status":
        idx_kind = rng.random()
        head_blob = blob_shas[-1]
        if idx_kind < 0.18:
            # Clean tracked
            if not use256 and rng.random() < 0.3:
                bundle[".git/index"] = build_index_v4([(".beads/issues.jsonl", 0o100644, head_blob, 0)])
            else:
                bundle[".git/index"] = build_index_v2([(".beads/issues.jsonl", 0o100644, head_blob, 0, False)], use256=use256)
        elif idx_kind < 0.32:
            # Worktree modified vs index
            bundle[".git/index"] = build_index_v2([(".beads/issues.jsonl", 0o100644, blob_shas[0], 0, False)], use256=use256)
            if blob_shas[0] == head_blob:
                bundle[".beads/issues.jsonl"] = bundle[".beads/issues.jsonl"] if bundle[".beads/issues.jsonl"].startswith("hex:") else bundle[".beads/issues.jsonl"] + "\n"
        elif idx_kind < 0.42:
            # Deleted from worktree (tracked in index)
            bundle[".git/index"] = build_index_v2([(".beads/issues.jsonl", 0o100644, head_blob, 0, False)], use256=use256)
            bundle.pop(".beads/issues.jsonl", None)
        elif idx_kind < 0.52:
            # Untracked or ignored (no index entry)
            if rng.random() < 0.5:
                bundle[".gitignore"] = rng.choice([".beads/issues.jsonl\n", "*.jsonl\n", ".beads/\n", "*.jsonl\n!issues.jsonl\n"])
        elif idx_kind < 0.62:
            # Unmerged stages 1, 2, 3
            bundle[".git/index"] = build_index_v2([
                (".beads/issues.jsonl", 0o100644, blob_shas[0], 1, False),
                (".beads/issues.jsonl", 0o100644, head_blob, 2, False),
                (".beads/issues.jsonl", 0o100644, head_blob, 3, False),
            ], use256=use256)
        elif idx_kind < 0.72:
            # Assume-valid or skip-worktree
            if not use256 and rng.random() < 0.5:
                bundle[".git/index"] = build_index_v3_skip([(".beads/issues.jsonl", 0o100644, head_blob, 0, True)])
            else:
                bundle[".git/index"] = build_index_v2([(".beads/issues.jsonl", 0o100644, head_blob, 0, True)], use256=use256)
        elif idx_kind < 0.82:
            # Content transform (.gitattributes or autocrlf) or filemode=false + exec
            bundle[".git/index"] = build_index_v2([(".beads/issues.jsonl", 0o100644, head_blob, 0, False)], use256=use256)
            sub = rng.choice(["attr_text", "attr_unset", "autocrlf", "no_fm_exec", "fm_exec"])
            if sub == "attr_text":
                bundle[".gitattributes"] = "*.jsonl text\n"
            elif sub == "attr_unset":
                bundle[".gitattributes"] = "*.jsonl -text\n"
            elif sub == "autocrlf" and not use256:
                cfg = CFG_CRLF
            elif sub == "no_fm_exec" and not use256 and rows is not None:
                cfg = CFG_NO_FM
                bundle[".beads/issues.jsonl"] = "mode:755:" + data.decode("utf-8")
            elif sub == "fm_exec" and rows is not None:
                bundle[".beads/issues.jsonl"] = "mode:755:" + data.decode("utf-8")
        else:
            # Runtime files in index (v2 or v4)
            rt_entries = [(".beads/issues.jsonl", 0o100644, head_blob, 0, False)]
            rt_names = rng.sample([
                ".beads/beads.db", ".beads/beads.db-wal", ".beads/beads.db-shm",
                ".beads/.write.lock", ".beads/.br_history/h.jsonl",
                ".beads/.br_recovery/r.db", ".beads/beads.db.stale_1",
                ".beads/config.yaml",
            ], rng.randint(1, 4))
            for rn in rt_names:
                rt_entries.append((rn, 0o100644, head_blob, 0, False))
            if not use256 and rng.random() < 0.4:
                bundle[".git/index"] = build_index_v4([(p, m, s, st) for p, m, s, st, _ in rt_entries])
            else:
                bundle[".git/index"] = build_index_v2(rt_entries, use256=use256)

    bundle[".git/config"] = cfg
    return bundle, {"kind": "valid", "commits": commit_shas, "tags": tags, "ann_tags": ann_tags}


def stats_question(rng):
    args = [rng.choice(["stats", "status"])]
    mode = rng.random()
    if mode < 0.5:
        args.append(rng.choice(["--json", "--robot"]))
    elif mode < 0.6:
        args.append("-q")
    if rng.random() < 0.15:
        args.append("--no-activity")
    elif rng.random() < 0.4:
        args += ["--activity-hours", rng.choice(["1", "6", "24", "48", "168"])]
    if rng.random() < 0.25:
        args.append(rng.choice(["--by-type", "--by-priority", "--by-assignee", "--by-label"]))
    if rng.random() < 0.5:
        args.append("--no-db")
    return args


def orphans_question(rng):
    args = ["orphans"]
    mode = rng.random()
    if mode < 0.35:
        args.append("--json")
    elif mode < 0.5:
        args.append("--robot")
    elif mode < 0.6:
        args.append("-q")
    if rng.random() < 0.35:
        args.append("--details")
    extra_at = []
    if mode >= 0.6 and rng.random() < 0.2:
        args.append("--fix")
        extra_at.append("@stdin=n\n")
    if rng.random() < 0.5:
        args.append("--no-db")
    return extra_at, args


def changelog_question(rng, meta):
    args = ["changelog"]
    commits = meta.get("commits", [])
    tags = meta.get("tags", [])
    ann_tags = meta.get("ann_tags", [])
    pick = rng.random()
    if tags and pick < 0.45:
        args += ["--since-tag", rng.choice(tags)]
    elif commits and pick < 0.85:
        ref_choices = ["HEAD", commits[0], commits[0][:7], commits[-1][:8]]
        if len(commits) >= 2:
            ref_choices += ["HEAD~1", "HEAD^"]
        if ann_tags:
            ref_choices += [ann_tags[0] + "^{commit}", ann_tags[0]]
        args += ["--since-commit", rng.choice(ref_choices)]
    else:
        args += [rng.choice(["--since-tag", "--since-commit"]), rng.choice(["missing-ref", "-badref"])]
    mode = rng.random()
    if mode < 0.45:
        args.append("--json")
    elif mode < 0.6:
        args.append("--robot")
    elif mode < 0.7:
        args.append("-q")
    if rng.random() < 0.5:
        args.append("--no-db")
    return args


def vcs_question(rng):
    # Plain text and `-q` only (JSON includes unmasked `duration_ms` in oracle.py).
    args = ["vcs-status"]
    if rng.random() < 0.4:
        args.append("--runtime-files")
    elif rng.random() < 0.2:
        args += ["--jsonl", rng.choice([".beads/issues.jsonl", ".beads/other.jsonl"])]
    if rng.random() < 0.2:
        args.append("-q")
    if rng.random() < 0.3:
        args += ["--timeout-ms", rng.choice(["2000", "5000", "30000"])]
    return args


def clean_tracker(rng):
    """Generate a valid issues.jsonl tracker with open/in_progress/closed issues for rich git testing."""
    count = rng.randint(1, 6)
    prefix = rng.choice(["a", "zz", "br", "proj"])
    names = [f"{prefix}-{i}" for i in range(1, count + 1)]
    rows = []
    for name in names:
        row = shared.issue(rng, False, name, names)
        if rng.random() < 0.35:
            row["status"] = "closed"
            row["created_at"] = "2026-01-01T00:00:00Z"
            row["closed_at"] = rng.choice([
                "2026-01-15T00:00:00Z", "2026-02-05T00:00:00Z",
                "2026-02-20T00:00:00Z", "2026-03-01T00:00:00Z",
            ])
        rows.append(row)
    return dump_jsonl(rows)


def case(rng, folder):
    if rng.random() < 0.85:
        clock = [f"@clock={DEFAULT_NOW}"] if rng.random() < 0.5 else []
        data = clean_tracker(rng)
    else:
        words, data = shared.case(rng, folder)
        clock = [words[0]] if words and words[0].startswith("@clock=") else []
    now_epoch = int(clock[0].split("=", 1)[1].split(".", 1)[0]) if clock else DEFAULT_NOW
    cmd = rng.choice(["stats", "stats", "orphans", "changelog", "vcs-status", "vcs-status"])
    bundle, meta = build_git_bundle(rng, data, now_epoch, cmd)
    extra_at = []
    if cmd == "stats":
        q = stats_question(rng)
    elif cmd == "orphans":
        extra_at, q = orphans_question(rng)
    elif cmd == "changelog":
        q = changelog_question(rng, meta)
    else:
        q = vcs_question(rng)
    return ["@bundle", *clock, *extra_at, *q], json.dumps(bundle, separators=(",", ":")).encode("utf-8")
