#!/usr/bin/env bash
# Builds the port for Linux where Rattle's own program can't run: on arm64, and on x86-64 processors without AVX2 and BMI2, which
# that program needs (x86-64-v3; elsewhere it ends with an illegal instruction at its first allocation, status 132). Static, by
# rustc, from the same `.rt` files that Rattle proves; as br's own releases for musl.
#
# usage: bash linux/build.sh [--quick] [--target TRIPLE] [OUT]
#   --target  x86_64-unknown-linux-musl (the default: any x86-64) or aarch64-unknown-linux-musl
#   OUT       where the program `beads` and what is made on the way go. Default: build/linux-TRIPLE, which git ignores
#   --quick   less optimization and with checks of overflow, for tests while you work
#
# As macos/build.sh: as_rust.py writes the three crates as Rust without their contracts. Where macOS has a host.rs of its own,
# here shell/src/host.rt itself is changed, for rustc and for the target: each change below has to apply exactly once, so where
# host.rt has changed under one this ends with an error, and doesn't build something else. No verdict covers this program. Test
# it as the gates test Rattle's, on the machine that it is for (docs/STATE.md has the run):
#   bash $SKILL/scripts/conform.sh … cases.tsv goldens.json -- python3 -I legacy/oracle_port.py OUT/beads
#
# It needs a nightly rustc, since the core uses `std::simd`, with the target installed: `rustup target add TRIPLE`. TOOLCHAIN names
# another toolchain. On a machine of another processor it links with rustc's own rust-lld.
# exit: 0 built, 1 it doesn't compile or host.rt has changed, 2 wrong use, 3 this machine can't
set -uo pipefail

quick=no out='' target=x86_64-unknown-linux-musl
while [ $# -gt 0 ]; do
    case $1 in
        --quick) quick=yes ;;
        --target) [ $# -ge 2 ] || { echo "error: --target needs a TRIPLE" >&2; exit 2; }; target=$2; shift ;;
        --help | -h) sed -n '2,/^set -/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; exit 0 ;;
        -*) echo "error: unknown option $1" >&2; exit 2 ;;
        *) [ -z "$out" ] || { echo "error: one OUT, not two" >&2; exit 2; }; out=$1 ;;
    esac
    shift
done
case $target in
    x86_64-unknown-linux-musl | aarch64-unknown-linux-musl) ;;
    *) echo "error: --target is x86_64-unknown-linux-musl or aarch64-unknown-linux-musl, not $target" >&2; exit 2 ;;
esac
[ "$(uname -s)" = Linux ] || { echo "error: this builds on Linux, not on $(uname -s)" >&2; exit 3; }
root=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=${out:-$root/build/linux-$target}
toolchain=${TOOLCHAIN:-nightly}
rustc() { command rustc "+$toolchain" "$@"; }
rustc --version >/dev/null 2>&1 || { echo "error: no rustc of the toolchain $toolchain. Try: rustup toolchain install $toolchain" >&2; exit 3; }
sysroot=$(rustc --print sysroot)
[ -d "$sysroot/lib/rustlib/$target" ] || { echo "error: the toolchain $toolchain lacks $target. Try: rustup +$toolchain target add $target" >&2; exit 3; }
mkdir -p "$out/rust" || exit 2
out=$(CDPATH='' cd -- "$out" && pwd)

# host.rt for rustc: where Rattle's library has a call that Rust's hasn't (the terminal's size, a lock that a panic can't poison),
# br's name for the target, and on arm64 the numbers of two `open` flags, which differ there from x86-64's. It is written into a
# copy of shell/src, since as_rust.py has to take Rattle's words out of it as out of the others.
mkdir -p "$out/shell-src" && cp -R "$root/shell/src/." "$out/shell-src/" || exit 2
python3 -I - "$root/shell/src/host.rt" "$out/shell-src/host.rt" "$target" <<'END' || exit 1
import pathlib
import sys

source, made, target = sys.argv[1:4]
text = pathlib.Path(source).read_text(encoding="utf-8")
changes = [
    ("use std::os::linux;\n",
     'unsafe extern "C" { fn ioctl(fd: i32, request: u64, ...) -> i32; fn fcntl(fd: i32, command: i32, ...) -> i32; }\n'),
    ("use std::sync::{Mutex, MutexGuard};\n", "use std::sync::{Mutex, MutexGuard, PoisonError};\n"),
    ("    it.lock()\n", "    it.lock().unwrap_or_else(PoisonError::into_inner)\n"),
    ("linux::ioctl_tiocgwinsz(descriptor, ASK_SIZE, &mut size) == 0",
     "unsafe { ioctl(descriptor as i32, u64::from(ASK_SIZE), size.as_mut_ptr()) } == 0"),
    ("match linux::fcntl_ofd_setlk(descriptor, SET_RANGE, Some(&ask)) {",
     "match if unsafe { fcntl(descriptor as i32, SET_RANGE as i32, ask.as_ptr()) } == 0 { 0 } "
     "else { -io::Error::last_os_error().raw_os_error().unwrap_or(1) } {"),
    ('pub const TARGET: &[u8] = b"x86_64-unknown-linux-gnu";', f'pub const TARGET: &[u8] = b"{target}";'),
]
if target.startswith("aarch64-"):
    # O_NOFOLLOW, and O_TMPFILE, which holds O_DIRECTORY: <asm-generic/fcntl.h> where x86-64 has its own numbers
    changes += [("pub const NO_FOLLOW: i32 = 0o400000;", "pub const NO_FOLLOW: i32 = 0o100000;"),
                ("const NO_NAME: i32 = 0o20200000;", "const NO_NAME: i32 = 0o20040000;")]
for old, new in changes:
    if text.count(old) != 1:
        sys.exit(f"error: shell/src/host.rt has {text.count(old)} times, not once: {old.strip()}\nlinux/build.sh needs a change for it")
    text = text.replace(old, new)
pathlib.Path(made).write_text(text, encoding="utf-8")
END

write() { python3 -I "$root/macos/as_rust.py" "$@" || exit 1; }
write "$root/beads_rattle/src" "$out/rust/beads_rattle" --feature portable_simd
write "$out/shell-src" "$out/rust/shell"
write "$root/tool/src" "$out/rust/tool"

if [ $quick = yes ]; then
    level=(-Copt-level=1 -Cdebug-assertions=yes -Ccodegen-units=64)
else
    # A sum that overflows ends the program, as in the checked builds of `br`: the proof that none does is about Rattle's program.
    level=(-Copt-level=3 -Coverflow-checks=yes -Ccodegen-units=16)
fi
common=(--edition 2024 -Awarnings --error-format=short --target "$target" -Zthreads=8 "${level[@]}" -L "dependency=$out")
case $(uname -m):$target in
    x86_64:x86_64-* | aarch64:aarch64-*) ;;
    *) common+=("-Clinker=$sysroot/lib/rustlib/$(rustc -vV | sed -n 's/^host: //p')/bin/rust-lld" -Clinker-flavor=ld.lld) ;;
esac
crate() { # NAME KIND ROOT DEPENDENCY..
    local name=$1 kind=$2 root=$3 links=() made
    shift 3
    for made in "$@"; do links+=(--extern "$made=$out/lib$made.rlib"); done
    rustc "${common[@]}" --crate-type "$kind" --crate-name "$name" ${links[@]+"${links[@]}"} "$root" --out-dir "$out" 2>"$out/$name.errors" && return
    head -40 "$out/$name.errors" >&2
    echo "error: rustc doesn't take the crate $name; all it says is in $out/$name.errors" >&2
    exit 1
}
crate beads_rattle rlib "$out/rust/beads_rattle/lib.rs"
crate shell rlib "$out/rust/shell/lib.rs" beads_rattle
crate beads bin "$out/rust/tool/main.rs" beads_rattle shell
echo "built $out/beads for $target"
