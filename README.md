# beads_rattle

The commands of `br` 0.7.6 that read, ported to [Rattle](https://github.com/anthropics/rattle): `ready`, `blocked`, `show`, `list`,
`comments`, `dep cycles` and `search`, with `--json`, from `.beads/issues.jsonl`. For every input, the code is proved to compute what
`beads_rattle/specs/` says, and to end without a panic. That the spec is what `br` does is tested. `docs/REPORT.md` says how far each
goes.

It isn't all of `br`. `docs/SURFACE.tsv` lists every command and option of `br`, with 30 days of use: 8 of 101 commands and 21
of 521 options are there (5 of them in part), and they answer about half of what agents ran. What is missing is mostly the commands that write.

It may refuse a file that `br` reads (`docs/DISCREPANCIES.md`), and then it says which line. No file is known where the two
answer differently, but for DISC-017: on large trackers `br search` loses some issues, by a bug in its SQL engine, and the port
doesn't.

## Build

It needs x86-64-v3 Linux, Bazel, and a checkout of Rattle at `3237c149` whose `rattle/build/rattle` is built. Put the checkout's
path in `MODULE.bazel`, or in a `.bazelrc`, which git ignores: `common --override_module=rattle=/path/to/checkout/rattle`.

```
bazel build //...                      # with all proofs; exit status 0 is the verdict
bazel-bin/tool/beads.o3 ready --json   # in a folder with .beads/issues.jsonl, or with --jsonl FILE
```

## Change

Change the spec first, then the code. `docs/STATE.md` has the gates and what they said last. Never edit `goldens.json`:
`cases.py` writes the cases, and `golden-capture.sh` of the skill porting-to-rattle asks `br`.

`br` is under the license in `legacy/LICENSE.beads_rust`, which has a rider on who may use it. This port is private for that reason.
