#!/usr/bin/env bash
# Writes core/ and src/port/: the port's reader of YAML (shell/src/yaml.rt, with its module yaml/policy.rt), the helpers that it
# takes from the shell, and the core, as Rust. macos/as_rust.py makes them, as for macOS, so this works on any system with a nightly Rust. Then, from this folder:
#
#   cargo +nightly run --release -- SEED COUNT        random texts, and damaged copies of the texts in src/main.rs
#   ... | cargo +nightly run --release -- --files     paths of real files on standard input; only counts leave
#
# It compares the value, or the error's words, with those of br's own library. Each difference is shown, except of real files.
# exit: 0 no difference, 1 differences, 2 wrong use
#
# This script ends with 1 where a function that it takes out of the shell isn't there any more.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
mkdir -p "$here/src/port" "$here/shell"
python3 -I "$root/macos/as_rust.py" "$root/beads_rattle/src" "$here/core/src" --feature portable_simd
cat > "$here/core/Cargo.toml" <<'END'
[package]
name = "beads_rattle"
version = "0.0.0"
edition = "2024"
END
python3 -I "$root/macos/as_rust.py" "$root/shell/src" "$here/shell" --in-place-of "host.rt=$root/macos/host.rs"
cp "$here/shell/yaml.rs" "$here/src/port/yaml.rs"
# src/main.rs takes yaml.rs by `#[path]`, so its module `policy` is looked for beside it
cp "$here/shell/yaml/policy.rs" "$here/src/port/policy.rs"
# The function of FILE whose first line is matched by START, to its first line `}`. A name that isn't there any more would copy
# nothing and say nothing, as `legacy/yamldiff` came to test nothing so (bdr-ps9.4.6): that ends here with an error.
take() {
    local text
    text=$(awk "/$2/,/^}/" "$1")
    if [ -z "$text" ]; then
        echo "assemble.sh: nothing in $1 begins with /$2/" >&2
        exit 1
    fi
    printf '%s\n' "$text"
}
{
    echo 'use beads_rattle::answer::push_quoted;'
    take "$here/shell/brerror.rs" '^fn push_hex_escape\('
    take "$here/shell/brerror.rs" '^fn push_debug_str\('
    take "$here/shell/brerror.rs" '^pub fn debug_quote\('
    take "$here/shell/brerror.rs" '^pub fn jtext\('
} > "$here/src/port/brerror.rs"
take "$here/shell/jsonlerr.rs" '^pub\(crate\) fn push_utf8_cp\(' > "$here/src/port/jsonlerr.rs"
echo "wrote $here/core and $here/src/port"
