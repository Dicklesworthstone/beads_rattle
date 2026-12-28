#!/usr/bin/env python3
"""Writes a crate of the port as Rust without its contracts, for rustc, which has the target that Rattle lacks: macOS on arm64.

usage: python3 -I macos/as_rust.py SRC_DIR OUT_DIR [--feature NAME]... [--in-place-of NAME=FILE]...

The `.rt` files are the source, here as on Linux, and this changes nothing in them: it writes copies. What goes are the contracts
(`requires`, `ensures`, `total_if`, `panics_only_if`, `always`, `canceled`, `spec`), `ghost { .. }` blocks, `derive(Drop)`, `+ Drop`
and `+ Unconditional` in bounds, and the attributes that only Rattle has. Comments, strings and line numbers stay. A `main` that returns a `u8` ends the
process with it, and `thread::join`, which Rust's library lacks, is written with its scoped threads. `--in-place-of host.rt=macos/host.rs` takes FILE, which is Rust already, instead of the source's `host.rt`.

What Rattle proves of these files holds for the program that Rattle compiles. rustc gives no verdict: that the two languages mean
the same by this code is trusted, and tested by `macos/cases.py`.

exit status: 0 written, 1 a clause without its closing brace, 2 wrong use
"""
import argparse
import re
import sys
from pathlib import Path

ATTRIBUTE = re.compile(r"#!?\[(total|partial|never_panics|unconfined|targets|allows|ghost)\b[^\]]*\]")
CLAUSE = re.compile(r"\b(always|canceled|ensures|panics_only_if|requires|spec|total_if)\*?(\s+[a-z_][a-z_0-9]*)?\s*\{")
# Before the brace of a `match` or an `if`, `spec` and the like are the names of values.
VALUE = re.compile(r"(?:\b(?:match|if|while|in|return|else)|=>|[=&(!])\s*\Z")
GHOST = re.compile(r"\bghost\s*\{")
BOUND = re.compile(r"\s*\+\s*(?:Drop|Unconditional)\b")
DERIVE = re.compile(r"#\[derive\(([^)]*)\)\]")
MAIN = re.compile(r"^fn main\(\) -> u8", re.M)
THREAD = re.compile(r"^use std::thread;", re.M)
JOIN = """
/// Rattle's `thread::join`, by Rust's scoped threads, beside what Rust's own module has.
mod rattle_thread {
    #[allow(unused_imports)]
    pub use std::thread::*;
    pub fn join<A: Send, B: Send>(first: impl FnOnce() -> A + Send, second: impl FnOnce() -> B + Send) -> (A, B) {
        std::thread::scope(|scope| {
            let second = scope.spawn(second);
            (first(), second.join().unwrap())
        })
    }
}
"""
EXIT = "\nfn main() {\n    std::process::exit(rattle_main() as i32)\n}\n"
SKIP = re.compile(r'//[^\n]*|/\*.*?\*/|b?r(#*)".*?"\1|b?"(?:\\.|[^"\\])*"|b?\'(?:\\[^\n]|[^\\\n])[^\'\n]{0,8}\'', re.S)
# A clause is AnTT: a prime ends a name there, but a string is a string, and may hold a brace.
STRING = re.compile(r'"(?:\\.|[^"\\\n])*"')


def closing(text, start):
    """The index behind the brace that closes the one at `start`, in AnTT."""
    depth, at = 0, start
    while at < len(text):
        string = STRING.match(text, at)
        if string:
            at = string.end()
            continue
        if text[at] == "{":
            depth += 1
        elif text[at] == "}":
            depth -= 1
            if depth == 0:
                return at + 1
        at += 1
    raise ValueError(text.count("\n", 0, start) + 1)


def blank(piece):
    """Keeps the line numbers, so that rustc's messages fit the source."""
    return "\n" * piece.count("\n")


def derive(match):
    names = [name.strip() for name in match.group(1).split(",") if name.strip() not in ("", "Drop")]
    return f"#[derive({', '.join(names)})]" if names else ""


def to_rust(text):
    out, at = [], 0
    while at < len(text):
        skip = SKIP.match(text, at)
        if skip:
            out.append(skip.group())
            at = skip.end()
            continue
        derived, bound, attribute = DERIVE.match(text, at), BOUND.match(text, at), ATTRIBUTE.match(text, at)
        if derived:
            out.append(derive(derived))
            at = derived.end()
            continue
        if bound:
            out.append(blank(bound.group()))
            at = bound.end()
            continue
        if attribute:
            at = attribute.end()
            continue
        starts_word = at == 0 or not (text[at - 1].isalnum() or text[at - 1] == "_")
        ghost = GHOST.match(text, at) if starts_word else None
        clause = CLAUSE.match(text, at) if starts_word else None
        if clause and VALUE.search(text, max(0, at - 40), at):
            clause = None
        if not (ghost or clause):
            out.append(text[at])
            at += 1
            continue
        end = closing(text, (ghost or clause).end() - 1)
        if ghost and text[end:end + 1] == ";":
            end += 1
        out.append(blank(text[at:end]))
        at = end
    return "".join(out)


def main():
    options = argparse.ArgumentParser(description="Write a crate of the port as Rust, without its contracts.")
    options.add_argument("src", type=Path)
    options.add_argument("out", type=Path)
    options.add_argument("--feature", action="append", default=[], help="a nightly feature, such as portable_simd")
    options.add_argument("--in-place-of", action="append", default=[], metavar="NAME=FILE",
                         help="take FILE, which is Rust, instead of the source's NAME")
    args = options.parse_args()
    files = sorted(args.src.rglob("*.rt"))
    others = dict(pair.partition("=")[::2] for pair in args.in_place_of)
    names = {str(file.relative_to(args.src)) for file in files}
    if not files or not set(others) <= names:
        print(f"error: {args.src} has no {', '.join(sorted(set(others) - names)) or '.rt file'}", file=sys.stderr)
        return 2
    written, joins = [], False
    for file in files:
        name = file.relative_to(args.src)
        if str(name) in others:
            text = Path(others[str(name)]).read_text(encoding="utf-8")
        else:
            try:
                text = to_rust(file.read_text(encoding="utf-8"))
            except ValueError as line:
                print(f"error: {file}:{line}: no brace closes this clause", file=sys.stderr)
                return 1
        if MAIN.search(text):
            text = MAIN.sub("fn rattle_main() -> u8", text) + EXIT
        if THREAD.search(text):
            text, joins = THREAD.sub("use crate::rattle_thread as thread;", text), True
        written.append((name, text))
    for name, text in written:
        if str(name) in ("lib.rt", "main.rt"):
            text = "".join(f"#![feature({feature})] " for feature in args.feature) + text + (JOIN if joins else "")
        to =args.out / name.with_suffix(".rs")
        to.parent.mkdir(parents=True, exist_ok=True)
        # The same text keeps its date, so that a build can see what changed.
        if not to.is_file() or to.read_text(encoding="utf-8") != text:
            to.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
