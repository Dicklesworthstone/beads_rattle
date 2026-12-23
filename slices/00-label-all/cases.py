# S20: `label list-all`. Each rule on both sides: labels on one issue and on several, twice on one, on a closed issue, a tombstone and a wisp.
ALL = ["label", "list-all"]
TAGGED = jsonl(issue("a-1", labels=["b", "a"]), issue("a-2", labels=["a"]), issue("a-3", labels=["Z", "a:b", "9_-"], status="closed"),
               issue("a-4", labels=["a", "gone"], status="tombstone"), issue("a-5", labels=["wisp"], ephemeral=True), issue("a-6"))
for how, words in (("json", ["--json"]), ("text", [])):
    case(f"tally_{how}", TAGGED, ALL + words)
    case(f"tally_{how}_no_db", TAGGED, ALL + words + ["--no-db"])
    case(f"tally_{how}_none", ONE, ALL + words)
    case(f"tally_{how}_empty", "", ALL + words)
    case(f"tally_{how}_quiet", TAGGED, ALL + words + ["-q"])
    case(f"tally_{how}_one", jsonl(issue("a-1", labels=["only"])), ALL + words)
    case(f"tally_{how}_twice_on_one", jsonl(issue("a-1", labels=["x", "x"])), ALL + words)
    case(f"tally_{how}_tombstone_alone", jsonl(issue("a-1", labels=["x"], status="tombstone")), ALL + words)
    case(f"tally_{how}_ten", jsonl(*(issue(f"a-{n}", labels=["many", f"l{n % 3}"]) for n in range(12))), ALL + words)
    case(f"tally_{how}_bad_line", ONE + "{\n", ALL + words)
    case(f"tally_{how}_toon_asked", TAGGED, ["@BR_OUTPUT_FORMAT=toon"] + ALL + words)
    case(f"tally_{how}_in_colors", TAGGED, ["@tty"] + ALL + words)
case("tally_robot", TAGGED, ALL + ["--robot"])
case("tally_word", TAGGED, ALL + ["a", "--json"])
