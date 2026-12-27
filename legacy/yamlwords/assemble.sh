#!/usr/bin/env bash
# Writes core/ and src/port/: the port's reader of YAML (shell/src/yaml.rt), the two helpers that it takes from the shell, and the
# core, as Rust. macos/as_rust.py makes them, as for macOS, so this works on any system with a nightly Rust. Then, from this folder:
#
#   cargo +nightly run --release -- SEED COUNT        random texts, and damaged copies of the texts in src/main.rs
#   ... | cargo +nightly run --release -- --files     paths of real files on standard input; only counts leave
#
# It compares the value, or the error's words, with those of br's own library. Each difference is shown, except of real files.
# exit: 0 no difference, 1 differences, 2 wrong use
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
{
    awk '/^fn push_hex_escape\(/,/^}/' "$here/shell/brerror.rs"
    awk '/^fn push_debug_str\(/,/^}/' "$here/shell/brerror.rs"
    awk '/^pub fn debug_quote\(/,/^}/' "$here/shell/brerror.rs"
} > "$here/src/port/brerror.rs"
awk '/^pub\(crate\) fn push_utf8_cp\(/,/^}/' "$here/shell/jsonlerr.rs" > "$here/src/port/jsonlerr.rs"
echo "wrote $here/core and $here/src/port"
