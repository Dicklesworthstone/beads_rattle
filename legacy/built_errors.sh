#!/usr/bin/env bash
# built_errors.sh TARGET NAME..: build TARGET with its proofs, and run the errors gate (legacy/errors_gate.py check) on the program that
# came out, for the cases NAME.. (prefixes, or @FILE, as errors_gate.py takes them). The check of shell-bugs-words.toml: a bug that changes
# only the words of an error, which conform can't see, since the oracle turns each error of br's into status 7, the port's refusal
# (DISC-001). A case that a slices/*/errors.txt names has to be br's in status, stdout and stderr, and errors_gate.py prints "FAIL NAME"
# where it isn't. Start it in the port's folder, with `bazel` on PATH and ORACLE_WS set as for the gates. The last line is JSON.
# exit: 0 built and the gate passes, 1 the build fails or the gate fails, 2 wrong use, 3 no bazel
set -uo pipefail
if [ $# -lt 2 ]; then
    sed -n '2,7p' "$0" >&2
    exit 2
fi
target=$1
shift
command -v bazel >/dev/null 2>&1 || { echo "error: no bazel on PATH" >&2; exit 3; }
log=$(bazel build "$target" 2>&1)
status=$?
if [ "$status" -ne 0 ]; then
    printf '%s\n' "$log" | tail -40
    printf '{"tool":"built_errors","verdict":"NOT_BUILT","target":"%s","status":%d}\n' "$target" "$status"
    exit 1
fi
program=$(bazel cquery --output=files "$target" 2>/dev/null | tail -1)
if [ ! -x "$program" ]; then
    echo "error: $target gave no program: '$program'" >&2
    exit 2
fi
python3 -I legacy/errors_gate.py check "./$program" 8 "$@"
