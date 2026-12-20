---
name: Bug report
about: Something beads_rattle answered differently from br, or a gate that fails, with the evidence that lets us localize it
title: ''
labels: bug
assignees: ''
---

## What happened

<!-- The command you ran, what br answered, and what beads_rattle answered. Paste exact stdout, stderr and exit status. -->

```text
$ br --no-db ...
$ bazel-bin/tool/beads.o3 ...
```

## The smallest input that shows it

<!-- A few lines of .beads/issues.jsonl that still give two different answers. Remove anything private first: titles,
descriptions, ids and names. If you can't share it, say which DISC numbers of docs/DISCREPANCIES.md you ruled out. -->

```jsonl
```

## Versions

```text
$ br --version
$ git -C /path/to/checkout/rattle rev-parse HEAD   # Rattle; the port is pinned at 3237c149
$ git rev-parse HEAD                                # beads_rattle
```

## If a gate fails

<!-- The gate (bazel build //..., check-spec.sh, built-conform.sh, plant-bugs.sh) and its last lines, as docs/STATE.md shows them. -->

## Anything else
