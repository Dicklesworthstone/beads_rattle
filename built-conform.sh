#!/usr/bin/env bash
# Builds the program, with its proofs, and runs it on the goldens. Argument: the folder of the skill porting-to-rattle.
set -uo pipefail
bazel build //tool:beads 2>&1 | tail -20
[ "${PIPESTATUS[0]}" = 0 ] || exit 1
program=$(bazel cquery --output=files //tool:beads 2>/dev/null | tail -1)
bash "$1/scripts/conform.sh" --no-stderr --refuses differences.tsv cases.tsv goldens.json -- "./$program" --jsonl /dev/stdin --now 1790000000
