"""Equations for the cases of S116.2 that the core answers once it is told how many digits an id gets: `create` and `create --file`.

The shell works the number out of the settings (`shell/src/newids.rt`). `_digits` here is a second one, made from `br`'s source with
floating-point numbers as `br` has them, and not from the answers. So an equation holds only if both the rule and the spec are right."""

PREFIXES = ("defaulted_length_",)
MODULE = "VectorsDefaults"
HEAD = """
from Prim.Native.Nat use ℕ
from Rattle.beads_rattle.specs.Changing use parse_markdown
from Rattle.beads_rattle.specs.Create use import_page, issue_create_sized
from Rattle.beads_rattle.specs.Dates use date, or_no_date
from Rattle.beads_rattle.specs.Issues use and_then, read
from Rattle.beads_rattle.types use Creation, Date, Imported, Parsed
from RattleGenerated.Prelude use None, Ok, Option, Result, Some
from std.Bool use false, true
from std.List use List, [], ◌∷◌
from std.Path use refl, ◌≡◌

abbrev or_none : Option (List Parsed) → List Parsed
or_none None = []
or_none (Some items) = items

-- `create --file` with the digits of each id, as the shell asks for it where the settings say how many
abbrev page_with : Date → Creation → (path md sizes numbers text : List ℕ) → Result Imported ℕ
page_with now new path md sizes numbers text =
    and_then (read 1 [] [] text) λ all. import_page now false true new path text (or_none (parse_markdown md)) sizes numbers all
"""

_ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


def _setting(config, name, read, usual):
    """The setting NAME, if READ takes it as Rust's `parse` does."""
    for line in config.splitlines():
        key, _, value = line.partition(":")
        if key.replace("-", "_") == name:
            try:
                return read(value.strip().strip('"').strip())
            except ValueError:
                return usual
    return usual


def _length(text):
    if not re.fullmatch(r"\+?[0-9]+", text) or 2**64 <= int(text):
        raise ValueError(text)
    return int(text)


def _digits(config, count):
    """`optimal_length` of `br`'s `util/id.rs` beside COUNT issues, and the greatest length."""
    least, most = _setting(config, "min_hash_length", _length, 3), _setting(config, "max_hash_length", _length, 8)
    chance = _setting(config, "max_collision_prob", float, 0.25)
    for size in range(least, most + 1):
        if 1 - math.exp(-(count * count) / (2 * 36.0**size)) < chance:
            return size, most
    return most, most


def _tail(number, size):
    """The last SIZE digits of NUMBER to the base 36, with zeros in front."""
    digits = ""
    while number:
        number, digit = divmod(number, 36)
        digits = _ALPHABET[digit] + digits
    digits = digits.rjust(size, "0")
    return digits[len(digits) - size:]


def _taken_into_account(config, count, ids, before, numbers):
    """How many digits the id has: more than the settings say if the ten ids of that length are taken, and 12 if those of all are."""
    size, most = _digits(config, count)
    for length in range(size, most + 1):
        if any(before + _tail(number, length) not in ids for number in numbers):
            return length
    return 12


def _numbers(at, title, description, who):
    fields = (title, description, who, str(at).encode())
    hashed = (b"".join(b"%d:%s" % (len(field), field) for field in (*fields, b"%d" % nonce)) for nonce in range(10))
    return [int.from_bytes(hashlib.sha256(one).digest()[:8], "big") for one in hashed]


def equation(name, arguments, text, case, is_agreed_refusal):
    words = arguments[1:]
    is_page = words == ["create", "--file", "in.md", "--json"]
    if case["exit"] != 0 or is_agreed_refusal or not (is_page or words == ["create", "New", "--json"]):
        return None
    files = {path: bundled(value) for path, value in json.loads(text).items()}
    config, rows, at = files[".beads/config.yaml"].decode(), files[".beads/issues.jsonl"], clock_in(arguments)
    ids = [json.loads(line)["id"] for line in rows.splitlines()]
    out, _, after = unpack(case["out"]).partition(NEXT)
    after = {path: held for path, _, held in json.loads(after)}
    now = f"(or_no_date (date {listed(shown_at(at))}))"
    creation = (
        f"(record {{ title = {listed(b'' if is_page else b'New')}; kind = None; level = None; status = None; texts = []; minutes = None;"
        f" labels = []; parent = None; needs = []; slug = None; actor = {listed(b'unknown')}; prefix = Some {listed(b'zz')};"
        f" repo = {listed(b'<name>')}; place = {listed(b'<folder>')}; silent = false }})")
    id_, file = listed(after[".beads/last-touched"].splitlines()[0].encode()), listed(after[".beads/issues.jsonl"].encode())
    if not is_page:
        numbers = _numbers(at, b"New", b"", b"unknown")
        size = _taken_into_account(config, len(ids), ids, "zz-", numbers)
        call = f"issue_create_sized {now} false true {creation} {listed(numbers)} {listed(rows)} {size} {size}"
        return f"{call} ≡ Ok (record {{ id = {id_}; out = {listed(out)}; file = {file} }})"
    sizes, numbers = [], []
    for title, description in ((b"One", b"Words"), (b"Two", b"")):
        ten = _numbers(at, title, description, b"")
        sizes.append(_taken_into_account(config, len(ids), ids, "zz-", ten))
        free = next(number for number in ten if "zz-" + _tail(number, sizes[-1]) not in ids)
        ids.append("zz-" + _tail(free, sizes[-1]))
        numbers += ten
    call = f"page_with {now} {creation} {listed(b'in.md')} {listed(files['in.md'])} {listed(sizes)} {listed(numbers)} {listed(rows)}"
    return f"{call} ≡ Ok (record {{ id = {id_}; out = {listed(out)}; file = Some {file}; failed = false }})"
