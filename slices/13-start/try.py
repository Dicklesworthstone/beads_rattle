def _make_diff(name, cur, bak):
    meta = json.dumps({"target": {"kind": "relative", "path": "issues.jsonl"}, "protected": False})
    case(
        name,
        bundle(
            **{
                "issues.jsonl": "\n".join(cur) + "\n",
                ".br_history__issues.20260920_100000.jsonl": "\n".join(bak) + "\n",
                ".br_history__issues.20260920_100000.jsonl.meta.json": meta,
            }
        ),
        ["@bundle", "history", "diff", "issues.20260920_100000.jsonl"],
    )

for _name, _a, _b in [
    ("m5_1", "faeffcfcbe", "cafb"),
    ("m5_2", "effcfc", "f"),
    ("m5_3", "effcfcb", "fb"),
    ("m5_4", "aeffcfcb", "afb"),
    ("m5_5", "effcfcbeb", "fb"),
    ("m30_1", "bcbbbccbbba", "abbc"),
    ("m30_2", "bcbbbcc", "abbc"),
    ("m30_3", "bcbbb", "abb"),
    ("m30_4", "bcbbbc", "abbc"),
    ("m12_1", "acaaba", "bbab"),
    ("m29_1", "dcbebc", "db"),
    ("m29_2", "fdcbebca", "aeaedba"),
    ("m36_1", "abbaaac", "ccccbac"),
    ("m10_1", "bcacabaac", "caadc"),
]:
    _make_diff(_name, _a, _b)
