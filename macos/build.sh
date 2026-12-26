#!/usr/bin/env bash
# Builds the port for macOS on Apple silicon, from the same `.rt` files that Rattle proves for Linux.
#
# usage: bash macos/build.sh [--quick] [OUT]
#   OUT       where the program `beads` and what is made on the way go. Default: build/macos, which git ignores
#   --quick   less optimization and with checks of overflow, for tests while you work
#
# Rattle has one target, x86-64 Linux. So here rustc compiles: as_rust.py writes the three crates as Rust without their contracts,
# and host.rs stands in for shell/src/host.rt, which holds all that depends on the system. No verdict covers this program. What
# was proved of the sources is proved on Linux, by `bazel build //...`; macos/conform.sh tests this program against br's own for macOS.
#
# It needs a nightly rustc, since the core uses `std::simd`: `rustup toolchain install nightly`. TOOLCHAIN names another one.
# exit: 0 built, 1 it doesn't compile, 2 wrong use, 3 this machine can't
set -uo pipefail

quick=no out=''
for word in "$@"; do
    case $word in
        --quick) quick=yes ;;
        --help | -h) sed -n '2,/^set -/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; exit 0 ;;
        -*) echo "error: unknown option $word" >&2; exit 2 ;;
        *) [ -z "$out" ] || { echo "error: one OUT, not two" >&2; exit 2; }; out=$word ;;
    esac
done
root=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=${out:-$root/build/macos}
case $(uname -sm) in
    "Darwin arm64") ;;
    *) echo "error: this builds on a Mac with Apple silicon, not on $(uname -sm)" >&2; exit 3 ;;
esac
toolchain=${TOOLCHAIN:-nightly}
rustc() { command rustc "+$toolchain" "$@"; }
rustc --version >/dev/null 2>&1 || { echo "error: no rustc of the toolchain $toolchain. Try: rustup toolchain install $toolchain" >&2; exit 3; }
mkdir -p "$out/rust" || exit 2
out=$(CDPATH='' cd -- "$out" && pwd)

write() { python3 -I "$root/macos/as_rust.py" "$@" || exit 1; }
write "$root/beads_rattle/src" "$out/rust/beads_rattle" --feature portable_simd
write "$root/shell/src" "$out/rust/shell" --in-place-of "host.rt=$root/macos/host.rs"
write "$root/tool/src" "$out/rust/tool"

if [ $quick = yes ]; then
    level=(-Copt-level=1 -Cdebug-assertions=yes -Ccodegen-units=64)
else
    # A sum that overflows ends the program, as in the checked builds of `br`: the proof that none does is about Rattle's program.
    level=(-Copt-level=3 -Coverflow-checks=yes -Ccodegen-units=16)
fi
common=(--edition 2024 -Awarnings --error-format=short --target aarch64-apple-darwin -Zthreads=8 "${level[@]}" -L "dependency=$out")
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
echo "built $out/beads ($("$out/beads" --version))"
