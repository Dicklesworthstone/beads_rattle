#!/usr/bin/env bash
# Writes src/main.rs: head.rs, the reader's functions as they are in shell/src/setup.rt and shell/src/write.rt, and tail.rs.
# Then, from this folder:
#
#   cargo run --release -- RANDOM STRUCTURED          for instance 1000000 1000000
#   ... | cargo run --release -- --files              paths of real config.yaml files on standard input; only counts leave
#
# Danger is any input where br's parser fails and the reader takes it, or br has a key that the shell refuses and the reader
# doesn't see it, or br's actor or its prefix differs from the one the shell reads, or br can't use a prefix that the shell lets through.
# Each count of danger has to be 0.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
mkdir -p "$here/src"
{
  cat "$here/head.rs"
  for name in byte starts stripped normal colon is_printable uncommented is_block_header is_quoted is_sign is_long_number \
      is_simple_value is_null yaml_keys has_colon_tab tab_first is_item is_plain_actor is_prefix_key is_usable_prefix \
      is_continued is_plain_prefix prefix_in; do
    awk "/^(pub )?fn ${name}\\(/,/^}/" "$root/shell/src/setup.rt"
  done
  # The actor's reader; its byte and starts are the same as setup.rt's, and trimmed is head.rs's.
  for name in holds is_typed actor_in; do
    awk "/^(pub )?fn ${name}\\(/,/^}/" "$root/shell/src/write.rt"
  done
  grep '^const SIGNS' "$root/shell/src/setup.rt"
  cat "$here/tail.rs"
} > "$here/src/main.rs"
echo "wrote $here/src/main.rs"
