#!/bin/sh
# One agent run: run_agent.sh <model> <new folder outside of any repository>
# The agent gets a copy of the correct code, its description, and PROMPT.txt.
set -eu
root=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$(dirname "$2")"
mkdir "$2" "$2/work"
cp "$root"/code/*.py "$root/code/DESCRIPTION.md" "$2/work/"
cd "$2/work"
date +%Y-%m-%dT%H:%M:%S%z > ../start
claude -p "$(cat "$root/PROMPT.txt")" --model "$1" --safe-mode --strict-mcp-config \
    --tools "Read,Write,Edit,Bash" --permission-mode acceptEdits \
    --allowedTools "Bash(python3 -m unittest:*)" \
    --max-budget-usd 1 --output-format stream-json --verbose \
    < /dev/null > ../out.jsonl 2> ../err.txt || echo "exit code $?" > ../failed
date +%Y-%m-%dT%H:%M:%S%z > ../end
