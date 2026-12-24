"""Equations for slice 34 (`rare_`): status/stats --activity/--activity-hours and scheduler --robot."""

PREFIXES = ("rare_",)
MODULE = "VectorsRareOptions"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.GitRead use activity_of, stats_git
from Rattle.beads_rattle.specs.Scheduler use schedule
from Rattle.beads_rattle.specs.Toon use toon
from RattleGenerated.Prelude use Err, None, Ok, Result, Some
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev is_refused : {A : Type 0} → Result A ℕ → Bool
is_refused (Ok _) = false
is_refused (Err _) = true

abbrev toon_result : Result (List ℕ) ℕ → Result (List ℕ) ℕ
toon_result (Ok x) = Ok (toon x)
toon_result (Err n) = Err n
"""

import zlib as _r_zlib


def _r_bundle_files(arguments, text):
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
                out[k] = _r_zlib.decompress(bytes.fromhex(b[5:]))
            else:
                out[k] = b.encode("utf-8")
        else:
            out[k] = v
    return out


class _MiniGit:
    def __init__(self, files):
        self.files = files

    def has_git(self):
        return any(k == ".git" or k.startswith(".git/") for k in self.files)

    def read_obj(self, sha):
        key = f".git/objects/{sha[:2]}/{sha[2:]}"
        if key not in self.files:
            return None
        raw = _r_zlib.decompress(self.files[key])
        nul = raw.index(b"\0")
        kind = raw[:nul].split(b" ")[0].decode()
        return kind, raw[nul + 1:]

    def head_sha(self):
        h = self.files.get(".git/HEAD")
        if not h:
            return None
        s = h.decode().strip()
        if s.startswith("ref: "):
            ref = s[5:].strip()
            r = self.files.get(".git/" + ref)
            return r.decode().strip() if r else None
        return s

    def parse_commit(self, sha):
        o = self.read_obj(sha)
        if not o or o[0] != "commit":
            return None
        hdr = o[1].split(b"\n\n", 1)[0].decode("utf-8", "replace")
        tree, parents, cts = None, [], 0
        for line in hdr.splitlines():
            if line.startswith("tree "):
                tree = line[5:].strip()
            elif line.startswith("parent "):
                parents.append(line[7:].strip())
            elif line.startswith("committer "):
                parts = line.rsplit(" ", 2)
                cts = int(parts[1])
        return {"tree": tree, "parents": parents, "cts": cts}

    def blob_at(self, tree_sha, rel_path):
        cur = tree_sha
        parts = rel_path.split("/")
        for idx, name in enumerate(parts):
            o = self.read_obj(cur)
            if not o or o[0] != "tree":
                return None
            data = o[1]
            pos = 0
            found = None
            while pos < len(data):
                sp = data.index(b" ", pos)
                nul = data.index(b"\0", sp)
                ename = data[sp + 1:nul].decode("utf-8", "replace")
                sha = data[nul + 1:nul + 21].hex()
                pos = nul + 21
                if ename == name:
                    found = sha
                    break
            if found is None:
                return None
            cur = found
            if idx == len(parts) - 1:
                bo = self.read_obj(cur)
                if bo and bo[0] == "blob":
                    return (cur, bo[1])
                return None
        return None

    def stats_diffs(self, rel_path, now_epoch, hours):
        if not self.has_git():
            return None
        h = self.head_sha()
        if not h:
            return None
        hc = self.parse_commit(h)
        if not hc:
            return None
        if hours >= 100_000_000:
            cutoff = hours
        else:
            prod = (hours * 3600) & 0xFFFFFFFF
            delta = prod - 0x100000000 if prod >= 0x80000000 else prod
            cutoff = now_epoch - delta
            if cutoff < 0:
                return []
        visited = {h}
        queue = [(hc["cts"], 0, h)]
        seq = 1
        diffs = []
        while queue:
            best_i = 0
            for i in range(1, len(queue)):
                if queue[i][0] > queue[best_i][0] or (queue[i][0] == queue[best_i][0] and queue[i][1] < queue[best_i][1]):
                    best_i = i
            _, _, oid = queue.pop(best_i)
            c = self.parse_commit(oid)
            if not c:
                continue
            if c["cts"] < cutoff:
                break
            in_win = True
            cur_b = self.blob_at(c["tree"], rel_path)
            cur_oid = cur_b[0] if cur_b else None
            if not c["parents"]:
                if in_win and cur_b:
                    diffs.append((b"", cur_b[1]))
            elif len(c["parents"]) == 1:
                p = c["parents"][0]
                pc = self.parse_commit(p)
                p_b = None
                if pc:
                    if p not in visited:
                        visited.add(p)
                        queue.append((pc["cts"], seq, p))
                        seq += 1
                    p_b = self.blob_at(pc["tree"], rel_path)
                p_oid = p_b[0] if p_b else None
                if in_win and cur_oid != p_oid:
                    diffs.append((p_b[1] if p_b else b"", cur_b[1] if cur_b else b""))
        return diffs


def _r_split_opts(words, takes_value):
    opts, rest = {}, []
    i = 0
    while i < len(words):
        w = words[i]
        if w.startswith("--") and "=" in w:
            k, v = w.split("=", 1)
            if k in takes_value:
                opts[k] = v
                i += 1
                continue
        if w in takes_value and i + 1 < len(words):
            opts[w] = words[i + 1]
            i += 2
            continue
        rest.append(w)
        i += 1
    return opts, rest


def equation(name, arguments, text, case, is_agreed_refusal):
    if is_agreed_refusal or case["exit"] == 2:
        return None
    words = [w for w in arguments if not w.startswith("@")]
    if not words or "--help" in words or "-h" in words:
        return None
    cmd = words[0]
    files = _r_bundle_files(arguments, text)
    out = unpack(case["out"])
    if "@tty" in arguments:
        out = out.replace(b"\r\n", b"\n")
    now_ns = clock_in(arguments)
    now_epoch = now_ns // 10**9
    now = f"(or_no_date (date {listed(shown_at(now_ns))}))"

    if cmd in ("status", "stats"):
        if case["exit"] != 0:
            return None
        opts, rest = _r_split_opts(words[1:], {"--activity-hours", "--format", "--db"})
        is_quiet = "-q" in rest or "--quiet" in rest
        has_json = "--json" in rest or "--robot" in rest
        fmt = opts.get("--format")
        is_toon = (not has_json) and fmt == "toon"
        is_json = has_json or fmt == "json" or is_toon
        if is_quiet and not is_json:
            return None
        by_type = "--by-type" in rest
        by_prio = "--by-priority" in rest
        by_ass = "--by-assignee" in rest
        by_lbl = "--by-label" in rest
        no_act = "--no-activity" in rest
        hours_str = opts.get("--activity-hours", "24")
        hours = 0 if hours_str.startswith("-") else int(hours_str)
        if "--db" in opts:
            db_arg = opts["--db"]
            jsonl_rel = db_arg.rsplit("/", 1)[0] + "/issues.jsonl"
        else:
            jsonl_rel = ".beads/issues.jsonl"
        if jsonl_rel not in files:
            return None
        jsonl_bytes = files[jsonl_rel]
        repo = _MiniGit(files)
        if no_act:
            act_expr = "None"
        else:
            diffs = repo.stats_diffs(jsonl_rel, now_epoch, hours)
            if diffs is None:
                act_expr = "None"
            else:
                d_items = [f"record {{ before = {listed(b)}; after = {listed(a)} }}" for b, a in diffs]
                d_list = "[ " + ", ".join(d_items) + " ]" if d_items else "[]"
                act_expr = f"(Some (activity_of {hours} {d_list}))"
        asked = (
            f"stats_git {now} {str(is_json).lower()} {str(by_type).lower()} {str(by_prio).lower()} "
            f"{str(by_ass).lower()} {str(by_lbl).lower()} {act_expr} {listed(jsonl_bytes)}"
        )
        if is_toon:
            return f"toon_result ({asked}) ≡ Ok {listed(out)}"
        return f"{asked} ≡ Ok {listed(out)}"

    if cmd in ("scheduler", "schedule"):
        if ".beads/issues.jsonl" not in files or ".beads/beads.db" in files:
            return None
        opts, rest = _r_split_opts(words[1:], {"--limit", "--candidate-limit", "--stale-claim-hours", "--format"})
        limit = int(opts.get("--limit", "0"))
        cand_limit = int(opts.get("--candidate-limit", "512"))
        hours_raw = int(opts.get("--stale-claim-hours", "2"))
        neg_hours = hours_raw < 0
        stale_hours = 0 if neg_hours else hours_raw
        call = (
            f"schedule {now} {now_epoch} true {limit} {cand_limit} "
            f"{str(neg_hours).lower()} {stale_hours} {listed(files['.beads/issues.jsonl'])}"
        )
        if case["exit"] == 0:
            return f"{call} ≡ Ok {listed(out)}"
        return f"is_refused ({call}) ≡ true"

    return None
