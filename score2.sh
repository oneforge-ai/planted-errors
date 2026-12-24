#!/bin/sh
# The second scorer of the second test. It shares no code with score2.py: it
# starts each test alone, and it reads the last line that unittest prints.
# Usage: score2.sh [<run folder> ...]   Same output lines as score2.py.
set -u
root=$(cd "$(dirname "$0")" && pwd)
unset PYTHONPATH PYTHONSAFEPATH PYTHONSTARTUP
[ $# -gt 0 ] || set -- "$root"/runs-2/*-E*

one() { # one <folder with code and suite> <test>: P, F, X, U, or S
    last=$(cd "$1" && timeout 60 python3 -B -m unittest "$2" 2>&1 >/dev/null | tail -n 1)
    case $last in
        OK) echo P ;;
        "OK (expected failures=1)") echo X ;;
        "OK (skipped=1)") echo S ;;
        "FAILED (unexpected successes=1)") echo U ;;
        *) echo F ;;
    esac
}

names() { # the names of the tests, one on each line; "test_suite" if it does not load
    (cd "$1" && timeout 60 python3 -B - 2>/dev/null <<'PY' || echo test_suite
import sys, unittest
sys.path.insert(0, "")
import test_suite
for name, thing in vars(test_suite).items():
    if isinstance(thing, type) and issubclass(thing, unittest.TestCase):
        for test in unittest.TestLoader().getTestCaseNames(thing):
            print(f"test_suite.{name}.{test}")
PY
    )
}

for run in "$@"; do
    run=$(readlink -f "$run")
    name=$(basename "$run")
    found=not-found repeats=- other=-
    if [ -e "$run/test_suite.py" ]; then
        dir=$(mktemp -d) || exit 2
        mkdir "$dir/right" "$dir/wrong"
        cp "$root"/code/*.py "$run/test_suite.py" "$dir/right/" || exit 2
        cp "$root"/code/*.py "$run/test_suite.py" "$dir/wrong/" || exit 2
        patch -s -p1 -d "$dir/wrong" < "$root/errors/${name##*-}.patch" || exit 2
        for test in $(names "$dir/right"); do
            case $(one "$dir/wrong" "$test")$(one "$dir/right" "$test") in
                FP|XU) found=found ;;
                PF) repeats=repeats ;;
                FF) other=other ;;
            esac
        done
        rm -rf "$dir"
    fi
    printf '%s\t%s\t%s\t%s\n' "$name" "$found" "$repeats" "$other"
done
