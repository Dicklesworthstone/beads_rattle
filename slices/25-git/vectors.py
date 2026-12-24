PREFIXES = ("gitread_",)
MODULE = "VectorsGitRead"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.GitRead use
    activity_of, changelog_git, orphans_git, stats_git, vcs_export_git, vcs_runtime_git
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use [], ◌∷◌
from std.Path use refl, ◌≡◌
from text.TextBytes use bytes

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true
"""

import struct as _v_struct
import zlib as _v_zlib


def _v_bundle_files(arguments, text):
    if "@bundle" not in arguments:
        return {".beads/issues.jsonl": text}
    raw = json.loads(text)
    out = {}
    for k, v in raw.items():
        if isinstance(v, str):
            b = v
            if b.startswith("mode:"):
                _, _, b = b[5:].partition(":")
            if b.startswith("hex:"):
                out[k] = bytes.fromhex(b[4:])
            elif b.startswith("zhex:"):
                out[k] = _v_zlib.decompress(bytes.fromhex(b[5:]))
            else:
                out[k] = b.encode("utf-8")
        else:
            out[k] = v
    return out


def _v_bundle_modes(arguments, text):
    if "@bundle" not in arguments:
        return {}
    raw = json.loads(text)
    modes = {}
    for k, v in raw.items():
        if isinstance(v, str) and v.startswith("mode:"):
            m, _, _ = v[5:].partition(":")
            modes[k] = int(m, 8)
    return modes


def _v_parse_cfg(raw_bytes):
    cfg = {}
    sec = ""
    for line in raw_bytes.decode("utf-8", "replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(";"):
            continue
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].strip().lower()
        elif "=" in s:
            k, v = s.split("=", 1)
            cfg[f"{sec}.{k.strip().lower()}"] = v.strip()
    return cfg


def _v_read_varint_le(data, pos):
    val, shift = 0, 0
    while True:
        b = data[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            return val, pos
        shift += 7


def _v_apply_delta(base, delta):
    _, pos = _v_read_varint_le(delta, 0)
    _, pos = _v_read_varint_le(delta, pos)
    out = bytearray()
    while pos < len(delta):
        cmd = delta[pos]
        pos += 1
        if cmd & 0x80:
            cp_off, cp_size = 0, 0
            if cmd & 0x01:
                cp_off |= delta[pos]; pos += 1
            if cmd & 0x02:
                cp_off |= delta[pos] << 8; pos += 1
            if cmd & 0x04:
                cp_off |= delta[pos] << 16; pos += 1
            if cmd & 0x08:
                cp_off |= delta[pos] << 24; pos += 1
            if cmd & 0x10:
                cp_size |= delta[pos]; pos += 1
            if cmd & 0x20:
                cp_size |= delta[pos] << 8; pos += 1
            if cmd & 0x40:
                cp_size |= delta[pos] << 16; pos += 1
            if cp_size == 0:
                cp_size = 0x10000
            out += base[cp_off:cp_off + cp_size]
        elif cmd > 0:
            out += delta[pos:pos + cmd]
            pos += cmd
    return bytes(out)


def _v_read_pack_obj(pack, off, oids_by_off, load_by_hex, hlen):
    pos = off
    c = pack[pos]; pos += 1
    otype = (c >> 4) & 7
    while c & 0x80:
        c = pack[pos]; pos += 1
    if otype in (1, 2, 3, 4):
        d = _v_zlib.decompressobj()
        data = d.decompress(pack[pos:])
        kind = {1: "commit", 2: "tree", 3: "blob", 4: "tag"}[otype]
        return kind, data
    if otype == 6:
        c = pack[pos]; pos += 1
        dist = c & 0x7F
        while c & 0x80:
            c = pack[pos]; pos += 1
            dist = ((dist + 1) << 7) | (c & 0x7F)
        d = _v_zlib.decompressobj()
        delta = d.decompress(pack[pos:])
        kind, base = _v_read_pack_obj(pack, off - dist, oids_by_off, load_by_hex, hlen)
        return kind, _v_apply_delta(base, delta)
    if otype == 7:
        base_hex = pack[pos:pos + hlen].hex()
        pos += hlen
        d = _v_zlib.decompressobj()
        delta = d.decompress(pack[pos:])
        kind, base = load_by_hex(base_hex)
        return kind, _v_apply_delta(base, delta)
    return None


class _VGitRepo:
    def __init__(self, files):
        self.files = files
        self.has_marker = any(k == ".git" or k.startswith(".git/") for k in files)
        self.cfg = _v_parse_cfg(files.get(".git/config", b""))
        self.sha256 = (
            int(self.cfg.get("core.repositoryformatversion", "0")) >= 1
            and self.cfg.get("extensions.objectformat", "").lower() == "sha256"
        )
        self.hlen = 32 if self.sha256 else 20
        self.bare = self.cfg.get("core.bare", "false").lower() in ("true", "yes", "on", "1")
        has_head = ".git/HEAD" in files
        has_objs = any(k.startswith(".git/objects/") for k in files)
        has_refs = any(k.startswith(".git/refs/") for k in files)
        self.valid = has_head and has_objs and has_refs
        self.packs = []
        for k, v in files.items():
            if k.startswith(".git/objects/pack/") and k.endswith(".idx"):
                pk = k[:-4] + ".pack"
                if pk in files:
                    self.packs.append((v, files[pk]))

    def load_obj(self, hex_sha):
        p = f".git/objects/{hex_sha[:2]}/{hex_sha[2:]}"
        if p in self.files:
            raw = _v_zlib.decompress(self.files[p])
            hdr, payload = raw.split(b"\x00", 1)
            kind = hdr.split(b" ", 1)[0].decode()
            return kind, payload
        target = bytes.fromhex(hex_sha)
        for idx, pack in self.packs:
            if idx[:4] != b"\xfftOc":
                continue
            n = _v_struct.unpack(">I", idx[8 + 255 * 4:8 + 256 * 4])[0]
            oids_off = 8 + 256 * 4
            offs_off = oids_off + n * self.hlen + n * 4
            for i in range(n):
                oid = idx[oids_off + i * self.hlen:oids_off + (i + 1) * self.hlen]
                if oid == target:
                    off = _v_struct.unpack(">I", idx[offs_off + i * 4:offs_off + (i + 1) * 4])[0]
                    return _v_read_pack_obj(pack, off, {}, self.load_obj, self.hlen)
        return None

    def all_oids(self):
        oids = set()
        for k in self.files:
            if k.startswith(".git/objects/") and len(k.split("/")) == 4:
                _, _, a, b = k.split("/")
                if len(a) == 2 and len(b) in (38, 62):
                    oids.add(a + b)
        for idx, _ in self.packs:
            if idx[:4] != b"\xfftOc":
                continue
            n = _v_struct.unpack(">I", idx[8 + 255 * 4:8 + 256 * 4])[0]
            oids_off = 8 + 256 * 4
            for i in range(n):
                oids.add(idx[oids_off + i * self.hlen:oids_off + (i + 1) * self.hlen].hex())
        return oids

    def read_ref(self, ref_name):
        p = ".git/" + ref_name
        if p in self.files:
            val = self.files[p].decode("utf-8", "replace").strip()
            if val.startswith("ref:"):
                return self.read_ref(val[4:].strip())
            return val
        if ".git/packed-refs" in self.files:
            for line in self.files[".git/packed-refs"].decode("utf-8", "replace").splitlines():
                s = line.strip()
                if not s or s.startswith("#") or s.startswith("^"):
                    continue
                parts = s.split()
                if len(parts) >= 2 and parts[1] == ref_name:
                    return parts[0]
        return None

    def head_sha(self):
        return self.read_ref("HEAD")

    def head_is_unborn_branch(self):
        raw = self.files.get(".git/HEAD", b"").decode("utf-8", "replace").strip()
        if raw.startswith("ref:"):
            r = raw[4:].strip()
            return r.startswith("refs/heads/") and len(r) > len("refs/heads/") and self.read_ref(r) is None
        return False

    def parse_commit(self, sha):
        obj = self.load_obj(sha)
        if obj is None or obj[0] != "commit":
            return None
        hdr, _, body = obj[1].partition(b"\n\n")
        tree, parents, cts = None, [], 0
        for line in hdr.decode("utf-8", "replace").splitlines():
            if line.startswith("tree "):
                tree = line[5:].strip()
            elif line.startswith("parent "):
                parents.append(line[7:].strip())
            elif line.startswith("committer "):
                toks = line.split()
                cts = int(toks[-2])
        # subject: first paragraph lines joined by single space
        lines = body.decode("utf-8", "replace").splitlines()
        i = 0
        while i < len(lines) and lines[i].strip() == "":
            i += 1
        para = []
        while i < len(lines) and lines[i].strip() != "":
            para.append(lines[i])
            i += 1
        return {"tree": tree, "parents": parents, "ts": cts, "subject": " ".join(para)}

    def tree_lookup(self, tree_sha, rel_path):
        parts = [p for p in rel_path.split("/") if p]
        cur = tree_sha
        for idx_p, part in enumerate(parts):
            obj = self.load_obj(cur)
            if obj is None or obj[0] != "tree":
                return None
            data = obj[1]
            pos = 0
            found = None
            while pos < len(data):
                sp = data.index(b" ", pos)
                mode = data[pos:sp].decode()
                nul = data.index(b"\x00", sp + 1)
                name = data[sp + 1:nul].decode("utf-8", "replace")
                oid = data[nul + 1:nul + 1 + self.hlen].hex()
                pos = nul + 1 + self.hlen
                if name == part:
                    found = (mode.zfill(6), "tree" if mode == "40000" else ("commit" if mode == "160000" else "blob"), oid)
                    break
            if found is None:
                return None
            if idx_p + 1 == len(parts):
                return found
            if found[1] != "tree":
                return None
            cur = found[2]
        return None

    def parse_index(self):
        data = self.files.get(".git/index")
        if not data or len(data) < 12 or data[:4] != b"DIRC":
            return []
        ver, count = _v_struct.unpack(">II", data[4:12])
        pos = 12
        out = []
        prev = b""
        for _ in range(count):
            start = pos
            mode = _v_struct.unpack(">I", data[pos + 24:pos + 28])[0]
            oid = data[pos + 40:pos + 40 + self.hlen].hex()
            flags = _v_struct.unpack(">H", data[pos + 40 + self.hlen:pos + 42 + self.hlen])[0]
            pos += 42 + self.hlen
            assume = bool(flags & 0x8000)
            ext = bool(flags & 0x4000)
            stage = (flags >> 12) & 3
            skip = False
            if ver >= 3 and ext:
                eflags = _v_struct.unpack(">H", data[pos:pos + 2])[0]
                pos += 2
                skip = bool(eflags & 0x4000)
            if ver == 4:
                c = data[pos]; pos += 1
                strip = c & 0x7F
                while c & 0x80:
                    c = data[pos]; pos += 1
                    strip = ((strip + 1) << 7) | (c & 0x7F)
                nul = data.index(b"\x00", pos)
                pb = prev[:len(prev) - strip] + data[pos:nul]
                pos = nul + 1
                prev = pb
            else:
                nul = data.index(b"\x00", pos)
                pb = data[pos:nul]
                pos = nul + 1
                while (pos - start) % 8 != 0:
                    pos += 1
            mode_s = f"{mode:06o}"
            otype = "commit" if mode_s == "160000" else "blob"
            out.append({"path": pb.decode("utf-8", "replace"), "mode": mode_s, "type": otype, "oid": oid, "stage": stage, "bad_flag": assume or skip})
        return out

    def stats_diffs(self, rel_path, cutoff_epoch):
        head = self.head_sha()
        if not self.valid or self.bare or not head:
            return None
        if self.parse_commit(head) is None:
            return None
        diffs = []
        cur = head
        visited = set()
        while cur and cur not in visited:
            visited.add(cur)
            c = self.parse_commit(cur)
            if c is None or c["ts"] < cutoff_epoch:
                break
            entry = self.tree_lookup(c["tree"], rel_path)
            cur_oid = entry[2] if entry else None
            if len(c["parents"]) == 0:
                if cur_oid is not None:
                    b = self.load_obj(cur_oid)[1]
                    diffs.append((b"", b))
                break
            elif len(c["parents"]) == 1:
                p = self.parse_commit(c["parents"][0])
                pe = self.tree_lookup(p["tree"], rel_path) if p else None
                p_oid = pe[2] if pe else None
                if cur_oid != p_oid:
                    before = self.load_obj(p_oid)[1] if p_oid else b""
                    after = self.load_obj(cur_oid)[1] if cur_oid else b""
                    diffs.append((before, after))
                cur = c["parents"][0]
            else:
                same_parent = None
                for pid in c["parents"]:
                    p = self.parse_commit(pid)
                    pe = self.tree_lookup(p["tree"], rel_path) if p else None
                    if (pe[2] if pe else None) == cur_oid:
                        same_parent = pid
                        break
                if same_parent is not None:
                    cur = same_parent
                else:
                    diffs.append((b"", b""))
                    cur = c["parents"][0]
        return diffs

    def all_commits_desc(self):
        if not self.valid or self.bare:
            return []
        tips = set()
        for k in self.files:
            if k.startswith(".git/refs/") and not k.endswith("/.keep"):
                s = self.read_ref(k[5:])
                if s:
                    tips.add(s)
        if ".git/packed-refs" in self.files:
            for line in self.files[".git/packed-refs"].decode("utf-8", "replace").splitlines():
                s = line.strip()
                if s and not s.startswith("#") and not s.startswith("^"):
                    tips.add(s.split()[0])
        h = self.head_sha()
        if h:
            tips.add(h)
        seen = {}
        stack = list(tips)
        while stack:
            sha = stack.pop()
            if sha in seen:
                continue
            obj = self.load_obj(sha)
            if obj is None:
                continue
            if obj[0] == "tag":
                for l in obj[1].decode("utf-8", "replace").splitlines():
                    if l.startswith("object "):
                        stack.append(l[7:].strip())
                        break
                continue
            if obj[0] != "commit":
                continue
            c = self.parse_commit(sha)
            seen[sha] = c
            for p in c["parents"]:
                if p not in seen:
                    stack.append(p)
        ordered = sorted(seen.items(), key=lambda kv: -kv[1]["ts"])
        return [(sha[:7], c["subject"]) for sha, c in ordered]

    def resolve_tag_ts(self, tag):
        if not self.valid or self.bare:
            return None
        sha = self.read_ref("refs/tags/" + tag)
        if not sha:
            return None
        for _ in range(16):
            obj = self.load_obj(sha)
            if obj is None:
                return None
            if obj[0] == "tag":
                target = None
                for l in obj[1].partition(b"\n\n")[0].decode("utf-8", "replace").splitlines():
                    if l.startswith("tagger "):
                        return int(l.split()[-2])
                    if l.startswith("object "):
                        target = l[7:].strip()
                sha = target
            elif obj[0] == "commit":
                return self.parse_commit(sha)["ts"]
            else:
                return None
        return None

    def resolve_commit_ts(self, ref):
        if not self.valid or self.bare or ref.startswith("-"):
            return None
        peel = False
        base = ref
        if base.endswith("^{commit}"):
            peel = True
            base = base[:-9]
        steps = 0
        if "~" in base:
            base, n = base.rsplit("~", 1)
            steps = int(n) if n else 1
        elif base.endswith("^"):
            base = base[:-1]
            steps = 1
        sha = None
        if base == "HEAD":
            sha = self.head_sha()
        for prefix in ("", "refs/", "refs/tags/", "refs/heads/", "refs/remotes/"):
            if sha:
                break
            sha = self.read_ref(prefix + base)
        if not sha and len(base) >= 4 and all(ch in "0123456789abcdefABCDEF" for ch in base):
            low = base.lower()
            matches = [o for o in self.all_oids() if o.startswith(low)]
            if len(matches) == 1:
                sha = matches[0]
        if not sha:
            return None
        if peel:
            for _ in range(16):
                obj = self.load_obj(sha)
                if obj and obj[0] == "tag":
                    for l in obj[1].partition(b"\n\n")[0].decode("utf-8", "replace").splitlines():
                        if l.startswith("object "):
                            sha = l[7:].strip(); break
                else:
                    break
        for _ in range(steps):
            c = self.parse_commit(sha)
            if not c or not c["parents"]:
                return None
            sha = c["parents"][0]
        obj = self.load_obj(sha)
        if not obj or obj[0] != "commit":
            return None
        return self.parse_commit(sha)["ts"]


def _v_id_rec(entry):
    if entry is None:
        return "None"
    m, t, o = entry
    return f"(Some (record {{ mode = {listed(m.encode())}; obj_type = {listed(t.encode())}; obj_id = {listed(o.encode())} }}))"


def equation(name, arguments, text, case, is_agreed_refusal):
    if case["exit"] == 2 or name == "gitread_orphans_fix_skip":
        return None
    words = [w for w in arguments if not w.startswith("@")]
    cmd, rest = words[0], words[1:]
    files = _v_bundle_files(arguments, text)
    modes = _v_bundle_modes(arguments, text)
    inside = ""
    for w in arguments:
        if w.startswith("@in="):
            inside = w[4:] + "/"
    repo = _VGitRepo(files)
    is_json = "--json" in rest or "--robot" in rest
    is_quiet = "-q" in rest or "--quiet" in rest
    jsonl_rel = inside + ".beads/issues.jsonl"
    jsonl_bytes = files.get(jsonl_rel, b"")

    if cmd in ("stats", "status"):
        if is_quiet:
            return None
        by_type = "--by-type" in rest
        by_prio = "--by-priority" in rest
        by_ass = "--by-assignee" in rest
        by_lbl = "--by-label" in rest
        no_act = "--no-activity" in rest
        hours = 24
        if "--activity-hours" in rest:
            hours = int(rest[rest.index("--activity-hours") + 1])
        now_ns = clock_in(arguments)
        now_epoch = now_ns // 10**9
        now = f"(or_no_date (date {listed(shown_at(now_ns))}))"
        if no_act or jsonl_rel not in files:
            act_expr = "None"
        else:
            diffs = repo.stats_diffs(jsonl_rel, now_epoch - hours * 3600)
            if diffs is None:
                act_expr = "None"
            else:
                d_items = [f"record {{ before = {listed(b)}; after = {listed(a)} }}" for b, a in diffs]
                d_list = "[ " + ", ".join(d_items) + " ]" if d_items else "[]"
                act_expr = f"(Some (activity_of {hours} {d_list}))"
        asked = f"stats_git {now} {str(is_json).lower()} {str(by_type).lower()} {str(by_prio).lower()} {str(by_ass).lower()} {str(by_lbl).lower()} {act_expr} {listed(jsonl_bytes)}"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "orphans":
        details = "--details" in rest
        commits = repo.all_commits_desc()
        c_items = [f"record {{ hash = {listed(h.encode())}; msg = {listed(m.encode())} }}" for h, m in commits]
        c_list = "[ " + ", ".join(c_items) + " ]" if c_items else "[]"
        asked = f"orphans_git {str(is_json).lower()} {str(is_quiet).lower()} {str(details).lower()} (bytes \"zz\") {c_list} {listed(jsonl_bytes)}"
        return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    if cmd == "changelog":
        tag = rest[rest.index("--since-tag") + 1] if "--since-tag" in rest else None
        commit = rest[rest.index("--since-commit") + 1] if "--since-commit" in rest else None
        ts = repo.resolve_tag_ts(tag) if tag is not None else repo.resolve_commit_ts(commit)
        if ts is None:
            return None  # shell fails resolving git tag/commit before core call
        label = tag if tag is not None else commit[:7]
        now = f"(or_no_date (date {listed(shown_at(clock_in(arguments)))}))"
        cutoff = f"(or_no_date (date {listed(shown_at(ts * 10**9))}))"
        asked = f"changelog_git {now} {cutoff} {str(is_json).lower()} {str(is_quiet).lower()} {listed(label.encode())} {listed(jsonl_bytes)}"
        out = unpack(case["out"]).partition(NEXT)[0]
        return f"{asked} ≡ Ok {listed(out)}"

    if cmd == "vcs-status":
        runtime = "--runtime-files" in rest
        timeout_ms = int(rest[rest.index("--timeout-ms") + 1]) if "--timeout-ms" in rest else 2000
        if runtime:
            if not repo.has_marker or repo.bare:
                unav = '(Some (bytes "not_git_repository"))'
                paths_s = "[]"
            elif not repo.valid:
                unav = '(Some (bytes "probe_failed"))'
                paths_s = "[]"
            else:
                unav = "None"
                paths_s = texts([e["path"] for e in repo.parse_index()])
            pref = inside + ".beads/"
            info = f"(record {{ unavailable = {unav}; prefix = {listed(pref.encode())}; database = (Some (bytes \"beads.db\")); paths = {paths_s} }})"
            asked = f"vcs_runtime_git {str(is_json).lower()} {str(is_quiet).lower()} {timeout_ms} (bytes \".beads\") {info}"
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"
        else:
            if not repo.has_marker or repo.bare:
                info = "(record { unavailable = (Some (bytes \"not_git_repository\")); is_sha256 = false; head = None; index = None; unmerged = []; wt_present = false; wt_blob = []; wt_sha256 = []; wt_exec = false; core_filemode = true; ignored = false; index_flags_bad = false; content_transform = false })"
            elif not repo.valid:
                info = "(record { unavailable = (Some (bytes \"probe_failed\")); is_sha256 = false; head = None; index = None; unmerged = []; wt_present = false; wt_blob = []; wt_sha256 = []; wt_exec = false; core_filemode = true; ignored = false; index_flags_bad = false; content_transform = false })"
            else:
                h_sha = repo.head_sha()
                head_e = None
                if h_sha:
                    hc = repo.parse_commit(h_sha)
                    head_e = repo.tree_lookup(hc["tree"], jsonl_rel)
                idx_all = [e for e in repo.parse_index() if e["path"] == jsonl_rel]
                s0 = [e for e in idx_all if e["stage"] == 0]
                unm = sorted([e for e in idx_all if e["stage"] > 0], key=lambda e: e["stage"])
                idx_e = (s0[0]["mode"], s0[0]["type"], s0[0]["oid"]) if s0 else None
                bad_flag = bool(s0 and s0[0]["bad_flag"])
                unm_items = [
                    f"record {{ stage = {e['stage']}; mode = {listed(e['mode'].encode())}; obj_type = {listed(e['type'].encode())}; obj_id = {listed(e['oid'].encode())} }}"
                    for e in unm
                ]
                unm_s = "[ " + ", ".join(unm_items) + " ]" if unm_items else "[]"
                wt_present = jsonl_rel in files
                if wt_present:
                    raw_blob = f"blob {len(jsonl_bytes)}\0".encode() + jsonl_bytes
                    wt_blob = (hashlib.sha256(raw_blob).hexdigest() if repo.sha256 else hashlib.sha1(raw_blob).hexdigest()).encode()
                    wt_sha = hashlib.sha256(jsonl_bytes).hexdigest().encode()
                else:
                    wt_blob, wt_sha = b"", b""
                wt_exec = bool(modes.get(jsonl_rel, 0o644) & 0o111)
                filemode = repo.cfg.get("core.filemode", "true").lower() not in ("false", "no", "off", "0")
                autocrlf = repo.cfg.get("core.autocrlf", "false").lower() not in ("false", "no", "off", "0")
                attrs_t = autocrlf or (".gitattributes" in files and b"-text" not in files[".gitattributes"])
                ign = (".gitignore" in files and b"!issues.jsonl" not in files[".gitignore"]) or (".beads/.gitignore" in files) or (".git/info/exclude" in files)
                info = (
                    f"(record {{ unavailable = None; is_sha256 = {str(repo.sha256).lower()}; "
                    f"head = {_v_id_rec(head_e)}; index = {_v_id_rec(idx_e)}; unmerged = {unm_s}; "
                    f"wt_present = {str(wt_present).lower()}; wt_blob = {listed(wt_blob)}; wt_sha256 = {listed(wt_sha)}; "
                    f"wt_exec = {str(wt_exec).lower()}; core_filemode = {str(filemode).lower()}; "
                    f"ignored = {str(ign).lower()}; index_flags_bad = {str(bad_flag).lower()}; "
                    f"content_transform = {str(attrs_t).lower()} }})"
                )
            asked = f"vcs_export_git {str(is_json).lower()} {str(is_quiet).lower()} false {timeout_ms} (bytes \".beads/issues.jsonl\") {info}"
            return f"{asked} ≡ Ok {listed(unpack(case['out']))}"

    return None
