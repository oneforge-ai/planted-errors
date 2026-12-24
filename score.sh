#!/bin/sh
# The second scorer. It shares no code with score.py: it uses patch(1), the
# exit code of unittest, and a plain loop. Same arguments, same output lines.
# Usage: score.sh <suite.py> [<suite.py> ...]
set -u
root=$(cd "$(dirname "$0")" && pwd)
unset PYTHONPATH PYTHONSAFEPATH PYTHONSTARTUP

run() { # run <suite> [<patch>]: exit code 0 if the suite passes
    dir=$(mktemp -d) || exit 2
    cp "$root"/code/*.py "$dir"/ || exit 2
    if [ $# -eq 2 ]; then
        patch -s -p1 -d "$dir" < "$2" || { echo "bad patch $2" >&2; exit 2; }
    fi
    cp "$1" "$dir/test_suite.py" || exit 2
    (cd "$dir" && timeout 60 python3 -B -m unittest test_suite) > "$dir/log" 2>&1
    code=$?
    grep -q '^Ran 0 tests' "$dir/log" && code=5
    rm -rf "$dir"
    return $code
}

for suite in "$@"; do
    name=$(basename "$(dirname "$(readlink -f "$suite")")")
    if ! run "$suite"; then
        printf '%s\tcorrect\tno-score\n' "$name"
        continue
    fi
    printf '%s\tcorrect\tpasses\n' "$name"
    for p in "$root"/errors/E*.patch; do
        id=$(basename "$p" .patch)
        if run "$suite" "$p"; then verdict=missed; else verdict=found; fi
        printf '%s\t%s\t%s\n' "$name" "$id" "$verdict"
    done
done
