# Changelog

beads_rattle has no releases. Each slice is one or more commands of `br` 0.7.6, taken from cases through goldens and a spec to
proved code. A slice is done when all gates pass on it (`docs/STATE.md`).

## Unreleased

### In progress: `comments add`, the first command that writes

- The spec: the export line, the line put in its place, the number of the new comment, the author, and `--no-db` (S12 of
  `docs/SPEC.md`, `beads_rattle/specs/Write.antt`), with 144 write cases and 28 wrong specs
- The code, `beads_rattle/src/write.rt`, without its proofs yet
- The surface of `br` 0.7.6 walked from its help, with 30 days of use (`docs/SURFACE.tsv`)

### `search` (2026-12-20)

- The spec of what is found (S4.11), and its code, proved equal to it
- DISC-017: on large trackers `br search` loses some issues, through a bug in its SQL engine. The port doesn't

### `comments` and `dep cycles` (2026-12-19)

- Comments with their numbers (S5.6, S5.10), and cycles of dependencies (S4.10), proved equal to their spec

### `show` and `list` (2026-12-19)

- The record of an issue, its relations, rollup and checklist (S4.5 to S4.7, S5), and `list` with its filters (S4.8, S4.9)
- A fast `list` under the same contract

### `ready` and `blocked` (2026-12-19)

- Goldens, and a spec checked against them, then the code, proved equal to the spec for every input
- Wrong specs, programs and shells, all caught
- Fast versions under the same contracts: runs of bytes, sets, an index, and threads, with twelve wrong versions of them
- Parity on random files and on real trackers, and times against `br` (`docs/REPORT.md`)
