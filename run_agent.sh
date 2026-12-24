#!/bin/sh
# One agent run: run_agent.sh <model> <new folder outside of any repository>
# The agent gets a copy of the correct code, its description, and PROMPT.txt.
set -eu
root=$(cd "$(dirname "$0")" && pwd)
above=$(dirname "$(readlink -m "$2")")
while :; do
    if [ -e "$above/errors" ] || [ -e "$above/score.py" ]; then
        echo "$above holds the errors or a scorer, and an agent could read them." \
            "Use a new folder outside of the kit. No run started." >&2
        exit 2
    fi
    [ "$above" != / ] || break
    above=$(dirname "$above")
done
mkdir -p "$(dirname "$2")"
mkdir "$2" "$2/work"
cp "$root"/code/*.py "$root/code/DESCRIPTION.md" "$2/work/"
cd "$2/work"
date +%Y-%m-%dT%H:%M:%S%z > ../start
code=0
claude -p "$(cat "$root/PROMPT.txt")" --model "$1" --safe-mode --strict-mcp-config \
    --tools "Read,Write,Edit,Bash" --permission-mode acceptEdits \
    --allowedTools "Bash(python3 -m unittest:*)" \
    --max-budget-usd 1 --output-format stream-json --verbose \
    < /dev/null > ../out.jsonl 2> ../err.txt || code=$?
date +%Y-%m-%dT%H:%M:%S%z > ../end
if [ "$code" -ne 0 ]; then
    echo "exit code $code" > ../failed
    cat ../err.txt >&2
    echo "The run in $2 failed with exit code $code." >&2
fi
exit "$code"
