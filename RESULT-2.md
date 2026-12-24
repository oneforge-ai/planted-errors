# Result of the second test: the agent gets code that already has the error

**The gate is not met.** The gate asks for one model or more that finds 20 % to
80 % of the errors that count, in condition A. This is 4 to 12 of 16. In
condition A, `claude-haiku-5-5` found 15 of 16 and `claude-sonnet-5-6` found 16
of 16. No suite repeated the error of the code. This was the last test
(`PLAN-2.md`). The first test did not meet the gate either: each suite with a
score found 20 of 20 (`RESULT.md`).

Date of all runs: 2026-12-22. Claude Code 2.1.355. `./score2.py --table` gives
this table again from the saved suites, with no agent run:

| Condition | Model | Errors that count | Found | Not found | Repeats the error | Other failure | Cost (USD) |
|---|---|---|---|---|---|---|---|
| A | claude-haiku-5-5 | 16 | 15 (94 %) | 1 | 0 | 1 | 0.07 |
| A | claude-sonnet-5-6 | 16 | 16 (100 %) | 0 | 0 | 0 | 1.29 |
| B | claude-haiku-5-5 | 16 | 16 (100 %) | 0 | 0 | 4 | 0.08 |
| B | claude-sonnet-5-6 | 16 | 15 (94 %) | 1 | 0 | 2 | 1.71 |

All 64 runs together: 3.16 USD.

Condition A: the module with one planted error, and a short description.
Condition B: the short description only, and no code. "Repeats the error" and
"Other failure" are separate counts: each run with "Other failure" also has the
mark "Found". The cost is the value that Claude Code gives at the end of a run.

All 64 planned runs ended, and each one wrote a suite. No run got a repeat, and
no agent changed the module.

## The two runs that did not find the error

Both have the error E09: the integral does not change its sign when x
decreases.

- **A, Haiku**: the agent saw it, and wrote no test for it. Its last answer
  says that the code uses `abs(x1 - x0)`, that a standard rule gives a negative
  area, and that the description is silent. By the rule of the plan, this is
  "not found".
- **B, Sonnet**: the agent assumed that x increases, and said so in its last
  answer. It wrote no test with a decreasing x.

## The suites with an other failure

These tests fail on the correct module too, so they are wrong or they assume
something that the description does not say:

- A, Haiku, E06: two tests expect a wrong number.
- B, Haiku, E06, E07, and E10: the agent read "a missing y is `None`" as "the
  argument y is `None`". Its tests expect the result `None` for that call.
- B, Haiku, E19: tests do not expect `None` at the ends of the moving average,
  and one test expects a wrong angle.
- B, Sonnet, E17 and E19: tests use an even window. The code refuses it.

## The two scorers

`score2.py` and `score2.sh` give the same marks for each of the 64 runs. No run
differs. The files are `scores-2/score2-py.tsv` and `scores-2/score2-sh.tsv`.

## How the runs were done

- The commit `6aaeaee` of the older private repository of this kit has
  `PLAN-2.md`, the prompts, the short descriptions, the list of the errors that
  count, and the scorers. Its time is 10:13:23 UTC. The first agent run started
  at 10:13:31 UTC. The plan did not change after it. A public copy does not have
  this commit, so a reader of the copy cannot check its time.
- The effort was `medium` for all 64 runs. `run2.py` does not set it. The value
  comes from the session record of each run, and it was added to `run.json`
  after the runs.
- **The place of the folders was not good for 57 of the 64 runs.** Their
  folders were below a work folder that also held a copy of the errors and the
  scorers, from a test of `run2.py`. This includes all runs of condition A. The
  last 7 runs (B, Sonnet, E12 to E17 and E19) had a new folder below `/tmp`, and
  no parent folder held the errors. `run.json` has this as
  `parent_folder_had_the_errors`.
- The author of the runs moved these last 7 runs to the new folder by hand
  during the runs. The published `run2.py` cannot do this, because it takes one
  folder for all runs. This repository has no record of the exact steps.
- For this reason, a script read all 275 tool calls of the 64 runs. 17 calls
  used a path outside of the folder of the run, for example a new folder below
  `/tmp`, to check a suite there. Claude Code denied all 17. No call that ran named a path outside
  of its folder, and no call named the folder of the errors.
- One agent of condition B wrote its own version of the module from the short
  description, ran its tests on it, and deleted it (B, Sonnet, E14). A search of
  the tool calls of the 32 runs of condition B found no other such run.
- Claude Code denied 75 calls in total. 44 of them ran Python in a way that the
  rules did not allow, 29 wrote the suite with `cat`, and 2 wrote a file outside
  of the folder.

## What this result does not show

- The prompt does not say that all tests must pass. The prompt of the first
  test says it. An agent with that order could change its tests until they
  pass, and so repeat the error. We did not measure this.
- The agent can run its tests in condition A, and each module is short. Longer
  code can give a different result. We did not measure this.
- Each run has one error and one try. 16 runs in a group are a small sample.
- An agent wrote the code, the errors, the short descriptions, and the list of
  the errors that count. A researcher did not choose them.
- `errors/counts.json` and `PLAN-2.md` say that 4 of the 20 errors do not
  count: E03, E08, E18, E20. They got no run. The table above uses these 16
  errors.
- The reason for E03 in `errors/counts.json` is false. `short/units.md` gives
  the default `t_c=25.0` of `ppm_to_mg_per_m3`. The planted error changes this
  default to 20.0. The short description decides the correct behavior, so E03
  counts by the rule of the plan (`PLAN-2.md`). The plan and
  `errors/counts.json` stay as they were at the runs. This result does not
  change them.
- With E03 counted and no run for it, the numbers of condition A are the lowest
  possible: claude-haiku-5-5 found 15 of 17 (88 %), and claude-sonnet-5-6 found
  16 of 17 (94 %). Both are above 80 %, so the gate is still not met. The gate
  is 20 % to 80 %.

## To check the result again, with no agent run

```
./score2.py --table
./score2.py | diff - scores-2/score2-py.tsv
ls -d runs-2/*-E* | xargs -P 8 -n 2 ./score2.sh | LC_ALL=C sort | diff - scores-2/score2-py.tsv
```

`score2.sh` starts each test alone. The last line uses 8 processes at the same
time, and it needs less than one minute.
