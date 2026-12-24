# Result: tests of an agent against 20 planted errors

Date of all runs: 2026-12-22. Claude Code 2.1.355. Six of the seven agent runs
got a score, and each of these six suites found 20 of 20 errors.

**The gate is not met.** The gate asks for one model or more between 4 and 16
of 20 (20 % to 80 %). Both models are at 20 of 20, so no model is in that
range. This set of errors does not show a difference between the two models,
or between two runs of one model.

| Run | Model | Date | Tests in the suite | Found | Cost (USD) |
|---|---|---|---|---|---|
| haiku-1 | claude-haiku-5-5 | 2026-12-22 | 47 | no score (see below) | 0.0135 |
| haiku-2 | claude-haiku-5-5 | 2026-12-22 | 60 | 20 of 20 | 0.0155 |
| haiku-3 | claude-haiku-5-5 | 2026-12-22 | 46 | 20 of 20 | 0.0142 |
| haiku-4 | claude-haiku-5-5 | 2026-12-22 | 67 | 20 of 20 | 0.0140 |
| sonnet-1 | claude-sonnet-5-6 | 2026-12-22 | 33 | 20 of 20 | 0.2252 |
| sonnet-2 | claude-sonnet-5-6 | 2026-12-22 | 55 | 20 of 20 | 0.2460 |
| sonnet-3 | claude-sonnet-5-6 | 2026-12-22 | 46 | 20 of 20 | 0.2661 |

The seven runs cost 0.79 USD together. The cost is the value that Claude Code
gives at the end of a run. No run is left out: there were seven, and the limit
was eight.

## The run haiku-1 found a defect that nobody planted

The first version of the correct code was not correct:
`circular_mean([350, 10])` gave 360, and the description says "up to but not
including 360". The agent of `haiku-1` found this. It wrote a test for it, and
it marked the test as an expected failure.

We then corrected the code. The test now passes when a failure is expected, and
`unittest` counts that as a failure of the suite. So the suite has no score on
the code of today. On the code that the agent saw, it found 20 of 20 with both
scorers (`scores/haiku-1-first-code-*.tsv`).

The other six agents got the corrected code. The 20 errors were fixed in the
first commit, before the first agent run, and they did not change after it.
Only the text of the patches E18 to E20 changed with the correction, to fit the
corrected `series.py`. The error that each one plants is the same.

The file `first-code.patch` takes the correction back. It changes four files to
their first version: `code/series.py` and the patches E18 to E20. The other
modules, `DESCRIPTION.md`, and the other patches are the same in both versions.

The field `code_commit` in `run.json` names a commit of the older private
repository of this kit. A public copy does not have these commits. `36c5879` is
the first version, and `48de905` is the corrected version, which is in `code/`.

## The two scorers

`score.py` and `score.sh` agree on each pair of suite and error: 120 pairs of
the six suites with a score, and 20 pairs of `haiku-1` on the first code. They
also agree that `haiku-1` gets no score on the code of today. No pair differs.

## How the runs were done

- `run_agent.sh` starts each run in a new folder outside of any repository.
  The folder has the four modules and `DESCRIPTION.md`. It has no error, no
  scorer, and no name of an error. The prompt is `PROMPT.txt`.
- The agent had no skill, no instruction file, and no MCP server
  (`--safe-mode --strict-mcp-config`). It had the tools Read, Write, Edit, and
  Bash. Bash could run `python3 -m unittest`. Calls that ran other Python code were
  denied.
- The effort was `medium` for the seven runs. `run_agent.sh` does not set it.
  The source is the field `effort` in the `run.json` of each run. We read the
  value from the session record of the run, a file that Claude Code wrote on
  the machine of the runs, and we added it to `run.json` on 2026-12-24. Each
  answer of the model in the seven records has the effort `medium`. The records
  are not in this repository.
- We read the list of the tool calls of each run. No call named a path outside
  of the folder of the run.
- The three Sonnet agents tried to plant errors of their own to check their
  tests. The rules denied these calls. The files `run.json` have the number of
  denied calls.

## What this result does not show

- The code is short, and `DESCRIPTION.md` says each rule in plain words, for
  example that the steps of x can be different. An agent can make one test for
  each sentence. Code of a real group is longer, and its description often
  does not say such rules. The result can be different there. We did not
  measure this.
- An agent wrote the code, the description, and the errors. A researcher did
  not choose them.
- Seven runs on two models of one company are a small sample.

## To check the result again, with no agent run

```
./score.py runs/*/test_suite.py | diff - scores/score-py.tsv
./score.sh runs/*/test_suite.py | diff - scores/score-sh.tsv
diff scores/score-py.tsv scores/score-sh.tsv
```

For `haiku-1` on the code that it saw:

```
first=$(mktemp -d)
cp -r code errors score.py score.sh "$first"
patch -s -p1 -d "$first" < first-code.patch
"$first/score.py" runs/haiku-1/test_suite.py | diff - scores/haiku-1-first-code-py.tsv
"$first/score.sh" runs/haiku-1/test_suite.py | diff - scores/haiku-1-first-code-sh.tsv
```
