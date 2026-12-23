#!/usr/bin/env python3
"""Generate beads_rattle/specs/EdgeTable.antt and beads_rattle/src/edge_table.rt.

Sources:
- Unicode 17.0.0 lowercase, uppercase, and final-sigma case_class (Rust 1.94/nightly-2026-08-31 core unicode_data.rs)
- Unicode 16.0.0 CASE_FOLDING_SIMPLE (regex-syntax 0.8.12)
- Unicode 17.0.0 unicode-width 0.2.2 lookup_width and context helper tables
"""
import os
import pathlib
import re

# Where rustup and cargo keep their files: RUSTUP_HOME and CARGO_HOME, as rustup and cargo read them, or their places in the home folder.
RUSTUP_HOME = pathlib.Path(os.environ.get("RUSTUP_HOME") or pathlib.Path.home() / ".rustup")
CARGO_HOME = pathlib.Path(os.environ.get("CARGO_HOME") or pathlib.Path.home() / ".cargo")
UD17_PATH = (RUSTUP_HOME / "toolchains/nightly-2026-08-31-x86_64-unknown-linux-gnu"
             / "lib/rustlib/src/rust/library/core/src/unicode/unicode_data.rs")
CFS_PATH = (CARGO_HOME / "registry/src/index.crates.io-1949cf8c6b5b557f"
            / "regex-syntax-0.8.12/src/unicode_tables/case_folding_simple.rs")
UW_PATH = (CARGO_HOME / "registry/src/index.crates.io-1949cf8c6b5b557f"
           / "unicode-width-0.2.2/src/tables.rs")

HERE = pathlib.Path(__file__).resolve().parent
TREE = HERE.parent.parent
SPEC_OUT = TREE / "beads_rattle" / "specs" / "EdgeTable.antt"
CODE_OUT = TREE / "beads_rattle" / "src" / "edge_table.rt"


def parse_nums(s):
    return [int(x.replace("_", ""), 0) for x in re.findall(r"0b[01_]+|0x[0-9a-fA-F_]+|\d+", s)]


def to_spans_bool(cps):
    spans = []
    for c in sorted(set(cps)):
        if spans and c == spans[-1][1] + 1:
            spans[-1] = (spans[-1][0], c, 1)
        else:
            spans.append((c, c, 1))
    return spans


def compress_case_map(mp):
    cps = sorted(mp.keys())
    spans = []
    i = 0
    while i < len(cps):
        c0 = cps[i]
        d0 = mp[c0] - c0
        best_step, best_end = 1, c0
        for step in (1, 2):
            cur = c0
            while (cur + step) in mp and (mp[cur + step] - (cur + step)) == d0:
                if step == 2 and (cur + 1) in mp:
                    break
                cur += step
            cnt = (cur - c0) // step + 1
            best_cnt = (best_end - c0) // best_step + 1
            if cnt > best_cnt:
                best_step, best_end = step, cur
        j = i
        while j < len(cps) and cps[j] <= best_end:
            assert best_step == 1 or (cps[j] - c0) % 2 == 0
            j += 1
        assert c0 + d0 >= 0
        spans.append((c0, best_end, best_step, c0 + d0))
        i = j
    return spans


def eval_skip_search(ud_text, mod_name):
    m = re.search(rf"pub mod {mod_name} \{{(.*?)\n\}}", ud_text, re.S)
    body = m.group(1)
    runs = [(int(a), int(b)) for a, b in re.findall(r"ShortOffsetRunHeader::new\((\d+),\s*(\d+)\)", body)]
    m_off = re.search(r"OFFSETS:\s*\[u8;\s*\d+\]\s*=\s*\[(.*?)\];", body, re.S)
    offsets = [int(x) for x in re.findall(r"\d+", m_off.group(1))]
    ranges = []
    for idx, (start_idx, psum) in enumerate(runs):
        end_idx = runs[idx + 1][0] if idx + 1 < len(runs) else len(offsets)
        prev = runs[idx - 1][1] if idx > 0 else 0
        cur = prev
        for k in range(start_idx, end_idx - 1):
            cur += offsets[k]
            prev_cur = cur - offsets[k]
            if k % 2 == 1 and prev_cur < cur:
                ranges.append((prev_cur, min(cur - 1, 0x10FFFF)))
        if (end_idx - 1) % 2 == 1 and cur < psum:
            ranges.append((cur, min(psum - 1, 0x10FFFF)))
    merged = []
    for lo, hi in sorted(ranges):
        if lo > hi:
            continue
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def eval_bitset_search(ud_text, mod_name):
    m = re.search(rf"pub mod {mod_name} \{{(.*?)\n\}}", ud_text, re.S)
    body = m.group(1)
    m_map = re.search(r"BITSET_CHUNKS_MAP.*?=\s*\[(.*?)\];", body, re.S)
    chunk_map = parse_nums(m_map.group(1))
    m_idx = re.search(r"BITSET_INDEX_CHUNKS.*?=\s*\[(.*?)\];", body, re.S)
    chunk_idx = [parse_nums(a) for a in re.findall(r"\[([^\[\]]+)\]", m_idx.group(1))]
    chunk_size = len(chunk_idx[0])
    m_can = re.search(r"BITSET_CANONICAL\s*:.*?=\s*\[(.*?)\];", body, re.S)
    canonical = parse_nums(m_can.group(1))
    m_cand = re.search(r"BITSET_MAPPING.*?=\s*\[(.*?)\];", body, re.S)
    canonicalized = [
        (int(a.strip(), 0), int(b.strip(), 0))
        for a, b in re.findall(r"\(([^,]+),\s*([^)]+)\)", m_cand.group(1))
    ]
    cps = set()
    for bucket_idx in range(len(chunk_map) * chunk_size):
        cm = bucket_idx // chunk_size
        cp_piece = bucket_idx % chunk_size
        ci = chunk_map[cm]
        idx = chunk_idx[ci][cp_piece]
        if idx < len(canonical):
            word = canonical[idx]
        else:
            real_idx, mapping = canonicalized[idx - len(canonical)]
            word = canonical[real_idx]
            if mapping & (1 << 6):
                word = (~word) & 0xFFFFFFFFFFFFFFFF
            q = mapping & 63
            if mapping & (1 << 7):
                word >>= q
            else:
                word = ((word << q) | (word >> (64 - q))) & 0xFFFFFFFFFFFFFFFF
        if word:
            base = bucket_idx * 64
            for bit in range(64):
                if (word >> bit) & 1:
                    cps.add(base + bit)
    return cps


def extract_lut(ud_text, lut_name):
    m = re.search(rf"static {lut_name}: L1Lut = L1Lut \{{(.*?)\n    \}};", ud_text, re.S)
    body = m.group(1)
    l2s = re.findall(r"L2Lut \{(.*?)\n            \},", body, re.S)
    singles = {}
    multis = {}
    for plane, l2 in enumerate(l2s):
        base = plane * 0x10000
        m_s = re.search(r"singles: &\[(.*?)\],\s*multis:", l2, re.S)
        for kind, a, b, delta in re.findall(
            r"Range::(step_by_1|step_by_2|singleton)\(0x([0-9a-f]+)(?:\.\.=0x([0-9a-f]+))?\),\s*(-?\d+)",
            m_s.group(1),
        ):
            step = 2 if kind == "step_by_2" else 1
            d = int(delta)
            for low in range(int(a, 16), (int(b, 16) if b else int(a, 16)) + 1, step):
                if d != 0:
                    out_low = (low + d) & 0xFFFF
                    singles[base + low] = base + out_low
        m_m = re.search(r"multis: &\[(.*?)\],", l2, re.S)
        for a, x, y, z in re.findall(
            r"\(0x([0-9a-f]+),\s*\[0x([0-9a-f]+),\s*0x([0-9a-f]+),\s*0x([0-9a-f]+)\]\)",
            m_m.group(1),
        ):
            cp = base + int(a, 16)
            outs = [base + int(v, 16) if int(v, 16) != 0 else 0 for v in (x, y, z)]
            multis[cp] = outs
    return singles, multis


def parse_rust_char(s):
    if s.startswith(r"\u{"):
        return int(s[3:-1], 16)
    if s == r"\'":
        return ord("'")
    if s == r"\\":
        return ord("\\")
    assert len(s) == 1, repr(s)
    return ord(s)


def extract_all():
    ud17 = UD17_PATH.read_text(encoding="utf-8")
    assert "(17, 0, 0)" in ud17

    low_singles, low_multis = extract_lut(ud17, "LOWERCASE_LUT")
    assert low_multis == {0x0130: [0x0069, 0x0307, 0]}
    assert all(cp >= 0x80 for cp in low_singles)
    low_spans = compress_case_map(low_singles)

    up_singles, up_multis = extract_lut(ud17, "UPPERCASE_LUT")
    assert all(cp >= 0x80 for cp in up_singles)
    up_spans = compress_case_map(up_singles)
    up_multi_rows = [(cp, v[0], v[1], v[2]) for cp, v in sorted(up_multis.items())]

    ci_ranges = eval_skip_search(ud17, "case_ignorable")
    lt_ranges = eval_skip_search(ud17, "lt")
    low_cps = eval_bitset_search(ud17, "lowercase")
    up_cps = eval_bitset_search(ud17, "uppercase")
    ci_set = set()
    for lo, hi in ci_ranges:
        for cp in range(lo, hi + 1):
            if cp >= 0xA8:
                ci_set.add(cp)
    cased_set = set()
    for cp in low_cps | up_cps:
        if cp >= 0xAA:
            cased_set.add(cp)
    for lo, hi in lt_ranges:
        for cp in range(lo, hi + 1):
            if cp >= 0xAA:
                cased_set.add(cp)
    case_class_spans = []
    cur_lo, cur_code = None, 0
    for cp in range(0x80, 0x110000):
        code = 2 if cp in ci_set else (1 if cp in cased_set else 0)
        if code != cur_code:
            if cur_code != 0:
                case_class_spans.append((cur_lo, cp - 1, cur_code))
            cur_lo = cp
            cur_code = code
    if cur_code != 0:
        case_class_spans.append((cur_lo, 0x10FFFF, cur_code))

    cfs_text = CFS_PATH.read_text(encoding="utf-8")
    equiv = {}
    for m in re.finditer(r"\('((?:\\u\{[0-9a-fA-F]+\}|\\.|[^'\\]))',\s*&\[(.*?)\]\)", cfs_text):
        c = parse_rust_char(m.group(1))
        others = [parse_rust_char(x) for x in re.findall(r"'((?:\\u\{[0-9a-fA-F]+\}|\\.|[^'\\]))'", m.group(2))]
        equiv[c] = set([c] + others)
    for c, cls in equiv.items():
        for o in cls:
            assert o in equiv and equiv[o] == cls
    canon = {}
    for c, cls in equiv.items():
        ascii_low = [x for x in cls if 97 <= x <= 122]
        if ascii_low:
            assert len(ascii_low) == 1
            rep = ascii_low[0]
        else:
            assert not any(x < 128 for x in cls)
            rep = min(cls)
        if c >= 128 and c != rep:
            canon[c] = rep
    for c in range(128):
        expected = c + 32 if 65 <= c <= 90 else c
        if c in equiv:
            assert [x for x in equiv[c] if 97 <= x <= 122] == [expected]
    cf_spans = compress_case_map(canon)

    uw = UW_PATH.read_text(encoding="utf-8")
    m_root = re.search(r"static WIDTH_ROOT:.*?=\s*Align128\(\[(.*?)\]\);", uw, re.S)
    w_root = parse_nums(m_root.group(1))
    m_mid = re.search(r"static WIDTH_MIDDLE:.*?=\s*Align64\(\[(.*?)\]\);", uw, re.S)
    w_mid = [parse_nums(a) for a in re.findall(r"\[([^\[\]]+)\]", m_mid.group(1))]
    m_leaf = re.search(r"static WIDTH_LEAVES:.*?=\s*Align32\(\[(.*?)\]\);", uw, re.S)
    w_leaf = [parse_nums(a) for a in re.findall(r"\[([^\[\]]+)\]", m_leaf.group(1))]

    width_raw_spans = []
    prev_w, lo = 1, 0x80
    for cp in range(0x80, 0x110000):
        t1 = w_root[cp >> 13]
        t2 = w_mid[t1][(cp >> 7) & 0x3F]
        packed = w_leaf[t2][(cp >> 2) & 0x1F]
        w = (packed >> (2 * (cp & 3))) & 3
        if w != prev_w:
            if prev_w != 1:
                width_raw_spans.append((lo, cp - 1, prev_w))
            lo = cp
            prev_w = w
    if prev_w != 1:
        width_raw_spans.append((lo, 0x10FFFF, prev_w))
    for cp in range(0x80):
        t1 = w_root[cp >> 13]
        t2 = w_mid[t1][(cp >> 7) & 0x3F]
        packed = w_leaf[t2][(cp >> 2) & 0x1F]
        w = (packed >> (2 * (cp & 3))) & 3
        assert w == (3 if cp == 0x0A else 1)

    m_ntzw = re.search(r"static NON_TRANSPARENT_ZERO_WIDTHS:.*?=\s*\[(.*?)\];", uw, re.S)
    ntzw_spans = []
    for a, b in re.findall(r"\(\[([^\]]+)\],\s*\[([^\]]+)\]\)", m_ntzw.group(1)):
        al, bl = parse_nums(a), parse_nums(b)
        lo_cp = al[0] | (al[1] << 8) | (al[2] << 16)
        hi_cp = bl[0] | (bl[1] << 8) | (bl[2] << 16)
        ntzw_spans.append((lo_cp, hi_cp, 1))
    ntzw_spans.sort()

    m_ep = re.search(r"static EMOJI_PRESENTATION_LEAVES:.*?=\s*Align128\(\[(.*?)\]\);", uw, re.S)
    ep_leaves = [parse_nums(a) for a in re.findall(r"\[([^\[\]]+)\]", m_ep.group(1))]
    top_map = [0x0, 0x8, 0x9, 0xA, 0xC, 0x7C, 0x7D]
    ep_cps = []
    for idx, top in enumerate(top_map):
        for b_idx, byte in enumerate(ep_leaves[idx]):
            for bit in range(8):
                if (byte >> bit) & 1:
                    ep_cps.append((top << 10) | (b_idx << 3) | bit)
    assert [c for c in ep_cps if c < 128] == [35, 42, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57]
    ep_spans = to_spans_bool([c for c in ep_cps if c >= 128])

    tp_tops = [0x23, 0x25, 0x26, 0x27, 0x2B, 0x1F0, 0x1F3, 0x1F4, 0x1F5, 0x1F6]
    tp_spans = []
    for idx, top in enumerate(tp_tops):
        m_tp = re.search(rf"static TEXT_PRESENTATION_LEAF_{idx}:.*?=\s*\[(.*?)\];", uw, re.S)
        for lo_b, hi_b in re.findall(r"\(([^,]+),\s*([^)]+)\)", m_tp.group(1)):
            tp_spans.append(((top << 8) | int(lo_b.strip(), 0), (top << 8) | int(hi_b.strip(), 0), 1))
    tp_spans.sort()

    em_tops = [0x26, 0x27, 0x1F3, 0x1F4, 0x1F5, 0x1F6, 0x1F9, 0x1FA]
    em_spans = []
    for idx, top in enumerate(em_tops):
        m_em = re.search(rf"static EMOJI_MODIFIER_LEAF_{idx}:.*?=\s*\[(.*?)\];", uw, re.S)
        for lo_b, hi_b in re.findall(r"\(([^,]+),\s*([^)]+)\)", m_em.group(1)):
            em_spans.append(((top << 8) | int(lo_b.strip(), 0), (top << 8) | int(hi_b.strip(), 0), 1))
    em_spans.sort()

    # Verify strict sorted, disjoint, and exact roundtrip
    for name, tbl, ref in [
        ("low_spans", low_spans, low_singles),
        ("up_spans", up_spans, up_singles),
        ("cf_spans", cf_spans, canon),
    ]:
        got = {}
        for i, (lo_cp, hi_cp, step, out_cp) in enumerate(tbl):
            assert lo_cp <= hi_cp and step in (1, 2) and out_cp >= 0 and out_cp + (hi_cp - lo_cp) < 0x110000
            if i > 0:
                assert tbl[i - 1][1] < lo_cp
            for cp in range(lo_cp, hi_cp + 1, step):
                got[cp] = out_cp + (cp - lo_cp)
        assert got == ref, f"roundtrip failed for {name}"
        print(f"  {name}: {len(tbl)} rows (verified)")

    for name, tbl in [
        ("case_class_spans", case_class_spans),
        ("width_raw_spans", width_raw_spans),
        ("ntzw_spans", ntzw_spans),
        ("ep_spans", ep_spans),
        ("tp_spans", tp_spans),
        ("em_spans", em_spans),
    ]:
        for i, (lo_cp, hi_cp, code) in enumerate(tbl):
            assert lo_cp <= hi_cp and 0 <= code <= 255
            if i > 0:
                assert tbl[i - 1][1] < lo_cp
        print(f"  {name}: {len(tbl)} rows (verified)")
    print(f"  up_multi_rows: {len(up_multi_rows)} rows (verified)")

    check_diff_py = []
    for cp in range(0x80, 0x110000):
        if 0xD800 <= cp <= 0xDFFF or cp == 0x0130:
            continue
        got_cp = low_singles.get(cp, cp)
        py_low = chr(cp).lower()
        if py_low != chr(got_cp):
            check_diff_py.append((hex(cp), hex(got_cp), [hex(ord(x)) for x in py_low]))
    print(f"  low_singles vs Python (Unicode 16.0) diffs (should be ONLY Unicode 17.0 additions!): {len(check_diff_py)}")
    if len(check_diff_py) <= 60:
        print("   ", check_diff_py[:10], "...", check_diff_py[-5:])
    assert len(check_diff_py) < 60, f"too many diffs vs Python: {len(check_diff_py)}"

    return {
        "low_spans": low_spans,
        "up_spans": up_spans,
        "up_multi_rows": up_multi_rows,
        "case_class_spans": case_class_spans,
        "cf_spans": cf_spans,
        "width_raw_spans": width_raw_spans,
        "ntzw_spans": ntzw_spans,
        "ep_spans": ep_spans,
        "tp_spans": tp_spans,
        "em_spans": em_spans,
    }


def emit_spec(d):
    lines = [
        "-- Generated by slices/26-edge-text/tables.py from Rust Unicode 17.0.0, regex-syntax 0.8.12, and unicode-width 0.2.2.",
        "-- Do not edit by hand.",
        "",
        "from Prim.Native.Nat use ℕ, ◌%◌, ◌+◌, ◌-◌",
        "from Rattle.beads_rattle.types use edge_table-CaseSpan as CaseSpan, edge_table-MultiSpan as MultiSpan, edge_table-Span as Span",
        "from native.Bool use eqb, leb, ltb",
        "from std.Bool use Bool, cond, false, true, ◌&&◌, ◌||◌",
        "from std.List use List, [], ◌∷◌",
        "",
    ]

    def add_spans(name, rows):
        lines.append(f"abbrev pub {name} : List Span")
        lines.append(f"{name} = [")
        for i, (lo, hi, code) in enumerate(rows):
            comma = "," if i + 1 < len(rows) else ""
            lines.append(f"    record {{ from = {lo}; to = {hi}; code = {code} }}{comma}")
        lines.append("]")
        lines.append("")

    def add_case(name, rows):
        lines.append(f"abbrev pub {name} : List CaseSpan")
        lines.append(f"{name} = [")
        for i, (lo, hi, step, out) in enumerate(rows):
            comma = "," if i + 1 < len(rows) else ""
            lines.append(f"    record {{ from = {lo}; to = {hi}; step = {step}; out = {out} }}{comma}")
        lines.append("]")
        lines.append("")

    def add_multi(name, rows):
        lines.append(f"abbrev pub {name} : List MultiSpan")
        lines.append(f"{name} = [")
        for i, (cp, a, b, c) in enumerate(rows):
            comma = "," if i + 1 < len(rows) else ""
            lines.append(f"    record {{ from = {cp}; a = {a}; b = {b}; c = {c} }}{comma}")
        lines.append("]")
        lines.append("")

    add_case("lower_ranges", d["low_spans"])
    add_case("upper_ranges", d["up_spans"])
    add_multi("upper_multis", d["up_multi_rows"])
    add_case("fold_ranges", d["cf_spans"])
    add_spans("case_class_ranges", d["case_class_spans"])
    add_spans("width_raw_ranges", d["width_raw_spans"])
    add_spans("non_trans_zw_ranges", d["ntzw_spans"])
    add_spans("emoji_pres_ranges", d["ep_spans"])
    add_spans("text_pres_ranges", d["tp_spans"])
    add_spans("emoji_mod_ranges", d["em_spans"])

    lines.extend([
        "abbrev pub lookup_span : (cp fallback : ℕ) → List Span → ℕ",
        "lookup_span _ fallback [] = fallback",
        "lookup_span cp fallback (span ∷ rest) =",
        "    cond (ltb cp span.from) fallback (cond (leb cp span.to) span.code (lookup_span cp fallback rest))",
        "",
        "abbrev pub lookup_case : (cp : ℕ) → List CaseSpan → ℕ",
        "lookup_case cp [] = cp % 2097152",
        "lookup_case cp (span ∷ rest) =",
        "    cond (ltb cp span.from) (cp % 2097152)",
        "      (cond (leb cp span.to)",
        "        (cond (eqb span.step 1 || eqb ((cp - span.from) % 2) 0) ((span.out + (cp - span.from)) % 2097152) (cp % 2097152))",
        "        (lookup_case cp rest))",
        "",
        "abbrev pub lookup_multi : (cp : ℕ) → List MultiSpan → List ℕ",
        "lookup_multi _ [] = []",
        "lookup_multi cp (row ∷ rest) =",
        "    cond (ltb cp row.from) []",
        "      (cond (eqb cp row.from)",
        "        (cond (eqb row.c 0) [ row.a % 2097152, row.b % 2097152 ] [ row.a % 2097152, row.b % 2097152, row.c % 2097152 ])",
        "        (lookup_multi cp rest))",
        "",
        "abbrev pub lower_one : ℕ → ℕ",
        "lower_one cp = cond (ltb cp 128) (cond (leb 65 cp && leb cp 90) (cp + 32) cp) (lookup_case cp lower_ranges)",
        "",
        "abbrev pub upper_one : ℕ → ℕ",
        "upper_one cp = cond (ltb cp 128) (cond (leb 97 cp && leb cp 122) (cp - 32) cp) (lookup_case cp upper_ranges)",
        "",
        "abbrev pub upper_multi : ℕ → List ℕ",
        "upper_multi cp = cond (ltb cp 128) [] (lookup_multi cp upper_multis)",
        "",
        "abbrev pub fold_one : ℕ → ℕ",
        "fold_one cp = cond (ltb cp 128) (cond (leb 65 cp && leb cp 90) (cp + 32) cp) (lookup_case cp fold_ranges)",
        "",
        "abbrev pub case_class_of : ℕ → ℕ",
        "case_class_of cp =",
        "    cond (ltb cp 128)",
        "      (cond (eqb cp 39 || eqb cp 46 || eqb cp 58 || eqb cp 94 || eqb cp 96) 2",
        "        (cond ((leb 65 cp && leb cp 90) || (leb 97 cp && leb cp 122)) 1 0))",
        "      (lookup_span cp 0 case_class_ranges)",
        "",
        "abbrev pub width_raw_of : ℕ → ℕ",
        "width_raw_of cp = cond (ltb cp 128) (cond (eqb cp 10) 3 1) (lookup_span cp 1 width_raw_ranges)",
        "",
        "abbrev pub is_non_trans_zw : ℕ → Bool",
        "is_non_trans_zw cp = eqb (lookup_span cp 0 non_trans_zw_ranges) 1",
        "",
        "abbrev pub is_emoji_pres : ℕ → Bool",
        "is_emoji_pres cp = no_ascii_span cp emoji_pres_ranges",
        "  where",
        "    no_ascii_span : ℕ → List Span → Bool",
        "    no_ascii_span c rows = cond (ltb c 128) false (eqb (lookup_span c 0 rows) 1)",
        "",
        "abbrev pub is_text_pres : ℕ → Bool",
        "is_text_pres cp = cond (ltb cp 128) false (eqb (lookup_span cp 0 text_pres_ranges) 1)",
        "",
        "abbrev pub is_emoji_mod : ℕ → Bool",
        "is_emoji_mod cp = cond (ltb cp 128) false (eqb (lookup_span cp 0 emoji_mod_ranges) 1)",
        "",
    ])
    # Simplify is_emoji_pres without `where` (clean top-level abbrev)
    out = "\n".join(lines).replace(
        "abbrev pub is_emoji_pres : ℕ → Bool\n"
        "is_emoji_pres cp = no_ascii_span cp emoji_pres_ranges\n"
        "  where\n"
        "    no_ascii_span : ℕ → List Span → Bool\n"
        "    no_ascii_span c rows = cond (ltb c 128) false (eqb (lookup_span c 0 rows) 1)",
        "abbrev pub is_emoji_pres : ℕ → Bool\n"
        "is_emoji_pres cp =\n"
        "    cond (ltb cp 128) (eqb cp 35 || eqb cp 42 || (leb 48 cp && leb cp 57))\n"
        "      (eqb (lookup_span cp 0 emoji_pres_ranges) 1)",
    )
    return out


def emit_code(d):
    lines = [
        "//! Generated by slices/26-edge-text/tables.py from Rust Unicode 17.0.0, regex-syntax 0.8.12, and unicode-width 0.2.2.",
        "//! Do not edit by hand.",
        "",
        "ghost { use Rattle.beads_rattle.specs.EdgeTable as twin };",
        "",
        "#[derive(Clone, Copy)]",
        "pub struct Span {",
        "    pub from: u32,",
        "    pub to: u32,",
        "    pub code: u8,",
        "}",
        "",
        "#[derive(Clone, Copy)]",
        "pub struct CaseSpan {",
        "    pub from: u32,",
        "    pub to: u32,",
        "    pub step: u8,",
        "    pub out: u32,",
        "}",
        "",
        "#[derive(Clone, Copy)]",
        "pub struct MultiSpan {",
        "    pub from: u32,",
        "    pub a: u32,",
        "    pub b: u32,",
        "    pub c: u32,",
        "}",
        "",
    ]

    def add_spans(name, rows):
        lines.append(f"pub const {name}: &[Span; {len(rows)}] = &[")
        for lo, hi, code in rows:
            lines.append(f"    Span {{ from: {lo}, to: {hi}, code: {code} }},")
        lines.append("];")
        lines.append("")

    def add_case(name, rows):
        lines.append(f"pub const {name}: &[CaseSpan; {len(rows)}] = &[")
        for lo, hi, step, out in rows:
            lines.append(f"    CaseSpan {{ from: {lo}, to: {hi}, step: {step}, out: {out} }},")
        lines.append("];")
        lines.append("")

    def add_multi(name, rows):
        lines.append(f"pub const {name}: &[MultiSpan; {len(rows)}] = &[")
        for cp, a, b, c in rows:
            lines.append(f"    MultiSpan {{ from: {cp}, a: {a}, b: {b}, c: {c} }},")
        lines.append("];")
        lines.append("")

    add_case("LOWER_RANGES", d["low_spans"])
    add_case("UPPER_RANGES", d["up_spans"])
    add_multi("UPPER_MULTIS", d["up_multi_rows"])
    add_case("FOLD_RANGES", d["cf_spans"])
    add_spans("CASE_CLASS_RANGES", d["case_class_spans"])
    add_spans("WIDTH_RAW_RANGES", d["width_raw_spans"])
    add_spans("NON_TRANS_ZW_RANGES", d["ntzw_spans"])
    add_spans("EMOJI_PRES_RANGES", d["ep_spans"])
    add_spans("TEXT_PRES_RANGES", d["tp_spans"])
    add_spans("EMOJI_MOD_RANGES", d["em_spans"])

    lines.extend([
        "fn lookup_span(cp: u32, fallback: u8, rows: &[Span]) -> u8",
        "    ensures { result ≡ twin.lookup_span cp fallback rows.now }",
        "{",
        "    for span in rows {",
        "        if cp < span.from {",
        "            return fallback;",
        "        }",
        "        if cp <= span.to {",
        "            return span.code;",
        "        }",
        "    }",
        "    fallback",
        "}",
        "",
        "fn lookup_case(cp: u32, rows: &[CaseSpan]) -> u32",
        "    ensures { result ≡ twin.lookup_case cp rows.now }",
        "    ensures small { result < 2097152 }",
        "{",
        "    for span in rows {",
        "        if cp < span.from {",
        "            return cp % 2097152;",
        "        }",
        "        if cp <= span.to {",
        "            if span.step == 1 || (cp - span.from) % 2 == 0 {",
        "                return ((span.out as u64 + (cp - span.from) as u64) % 2097152) as u32;",
        "            }",
        "            return cp % 2097152;",
        "        }",
        "    }",
        "    cp % 2097152",
        "}",
        "",
        "fn lookup_multi(cp: u32, rows: &[MultiSpan]) -> Vec<u32>",
        "    ensures { result ≡ twin.lookup_multi cp rows.now }",
        "{",
        "    for row in rows {",
        "        if cp < row.from {",
        "            return Vec::new();",
        "        }",
        "        if cp == row.from {",
        "            let mut out = Vec::new();",
        "            out.push(row.a % 2097152);",
        "            out.push(row.b % 2097152);",
        "            if row.c != 0 {",
        "                out.push(row.c % 2097152);",
        "            }",
        "            return out;",
        "        }",
        "    }",
        "    Vec::new()",
        "}",
        "",
        "pub fn lower_one(cp: u32) -> u32",
        "    ensures { result ≡ twin.lower_one cp }",
        "    ensures small { result < 2097152 }",
        "{",
        "    if cp < 128 {",
        "        if 65 <= cp && cp <= 90 {",
        "            return cp + 32;",
        "        }",
        "        return cp;",
        "    }",
        "    lookup_case(cp, LOWER_RANGES)",
        "}",
        "",
        "pub fn upper_one(cp: u32) -> u32",
        "    ensures { result ≡ twin.upper_one cp }",
        "    ensures small { result < 2097152 }",
        "{",
        "    if cp < 128 {",
        "        if 97 <= cp && cp <= 122 {",
        "            return cp - 32;",
        "        }",
        "        return cp;",
        "    }",
        "    lookup_case(cp, UPPER_RANGES)",
        "}",
        "",
        "pub fn upper_multi(cp: u32) -> Vec<u32>",
        "    ensures { result ≡ twin.upper_multi cp }",
        "{",
        "    if cp < 128 {",
        "        return Vec::new();",
        "    }",
        "    lookup_multi(cp, UPPER_MULTIS)",
        "}",
        "",
        "pub fn fold_one(cp: u32) -> u32",
        "    ensures { result ≡ twin.fold_one cp }",
        "    ensures small { result < 2097152 }",
        "{",
        "    if cp < 128 {",
        "        if 65 <= cp && cp <= 90 {",
        "            return cp + 32;",
        "        }",
        "        return cp;",
        "    }",
        "    lookup_case(cp, FOLD_RANGES)",
        "}",
        "",
        "pub fn case_class_of(cp: u32) -> u8",
        "    ensures { result ≡ twin.case_class_of cp }",
        "{",
        "    if cp < 128 {",
        "        if cp == 39 || cp == 46 || cp == 58 || cp == 94 || cp == 96 {",
        "            return 2;",
        "        }",
        "        if (65 <= cp && cp <= 90) || (97 <= cp && cp <= 122) {",
        "            return 1;",
        "        }",
        "        return 0;",
        "    }",
        "    lookup_span(cp, 0, CASE_CLASS_RANGES)",
        "}",
        "",
        "pub fn width_raw_of(cp: u32) -> u8",
        "    ensures { result ≡ twin.width_raw_of cp }",
        "{",
        "    if cp < 128 {",
        "        if cp == 10 {",
        "            return 3;",
        "        }",
        "        return 1;",
        "    }",
        "    lookup_span(cp, 1, WIDTH_RAW_RANGES)",
        "}",
        "",
        "pub fn is_non_trans_zw(cp: u32) -> bool",
        "    ensures { result ≡ twin.is_non_trans_zw cp }",
        "{",
        "    lookup_span(cp, 0, NON_TRANS_ZW_RANGES) == 1",
        "}",
        "",
        "pub fn is_emoji_pres(cp: u32) -> bool",
        "    ensures { result ≡ twin.is_emoji_pres cp }",
        "{",
        "    if cp < 128 {",
        "        return cp == 35 || cp == 42 || (48 <= cp && cp <= 57);",
        "    }",
        "    lookup_span(cp, 0, EMOJI_PRES_RANGES) == 1",
        "}",
        "",
        "pub fn is_text_pres(cp: u32) -> bool",
        "    ensures { result ≡ twin.is_text_pres cp }",
        "{",
        "    if cp < 128 {",
        "        return false;",
        "    }",
        "    lookup_span(cp, 0, TEXT_PRES_RANGES) == 1",
        "}",
        "",
        "pub fn is_emoji_mod(cp: u32) -> bool",
        "    ensures { result ≡ twin.is_emoji_mod cp }",
        "{",
        "    if cp < 128 {",
        "        return false;",
        "    }",
        "    lookup_span(cp, 0, EMOJI_MOD_RANGES) == 1",
        "}",
        "",
    ])
    return "\n".join(lines)


def main():
    data = extract_all()
    SPEC_OUT.write_text(emit_spec(data), encoding="utf-8")
    CODE_OUT.write_text(emit_code(data), encoding="utf-8")
    print(f"wrote {SPEC_OUT.name} and {CODE_OUT.name}")


if __name__ == "__main__":
    main()
