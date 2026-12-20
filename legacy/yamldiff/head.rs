//! The port's YAML reader (copied from shell/src/setup.rt and shell/src/write.rt by assemble.sh) against br's parser and
//! flattening (serde_norway 0.9.42, src/config/mod.rs of 0.7.6), on random YAML and on real files. Danger: br fails and the
//! reader takes it, br has a key that matters and the reader doesn't, or the actor differs.
#![allow(dead_code)]
use std::collections::BTreeSet;
fn is_same(a: &[u8], b: &[u8]) -> bool {
    a == b
}
/// write.rt's trimmed (the core's White_Space, as str::trim) on UTF-8.
fn trimmed(text: &[u8]) -> &[u8] {
    match std::str::from_utf8(text) {
        Ok(s) => s.trim().as_bytes(),
        Err(_) => text,
    }
}
