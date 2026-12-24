# planted-errors

A small kit that plants 20 known errors in research code, and then counts how
many of them a test suite finds. It is for a person who makes or compares
tests that an AI agent wrote. The suite can also come from a person.

**The result first: our two tests did not separate the two models.** We ran
Claude Haiku 5.5 and Claude Sonnet 5.6 on 2026-12-22. In the first test, each
suite with a score found 20 of 20 errors. In the second test, the agent got
code with one error, or only a description, and each model found 15 or 16 of
16. These errors are too easy to show which model writes better tests.

The limits: the code is short, an agent wrote the code and the errors, and the
samples are small (7 runs and 64 runs). `RESULT.md` and `RESULT-2.md` have
the numbers, the method, and the full lists of limits.

## Use

It needs Python 3.12, `git`, `patch`, and a Linux shell with the GNU tools. It
has no other dependency. An agent run also needs Claude Code.

```
python3 prove.py                      # each error changes the behavior: 20 of 20
./score.py runs/*/test_suite.py       # which errors does each suite find
./score.sh runs/*/test_suite.py       # the same, with a second scorer
python3 -m unittest                   # the tests of the kit
./run_agent.sh <model> <new folder>   # one agent run; this costs money
./score2.py --table                   # the numbers of RESULT-2.md
./score2.sh                           # the second scorer of the second test
./run2.py <new folder> <HH:MM>        # the runs of the second test; this costs money
```

To score a suite of your own, write tests for the modules of `code/` from
`code/DESCRIPTION.md`. Put them into one file for `unittest`, and give the
path of the file to `score.py`. The output has the name of the folder of the
file.

A suite gets a score only if it has a test and if it passes on the correct
code: three times for `score.py`, and one time for `score.sh`. The scorers run
the suite as a normal program, with no sandbox: read a suite from a source
that you do not trust before you score it.

## What is in it

- `code/`: four modules of research code, and `DESCRIPTION.md`.
- `errors/`: 20 errors, each one as a patch. `errors.json` says what the error
  is, and gives one call with the right value, worked out by hand.
- `prove.py`: checks that the correct code gives the right value, and that the
  code with the patch does not.
- `score.py` and `score.sh`: two scorers that share no code.
- `PROMPT.txt` and `run_agent.sh`: what an agent gets.
- `runs/` and `scores/`: the suites of the agents, and their scores.
- `first-code.patch`: gives the first version of the correct code again. One
  agent run got that version (see `RESULT.md`).
- `PLAN-2.md`, `PROMPT-2A.txt`, `PROMPT-2B.txt`, `short/`, and
  `errors/counts.json`: the rules of the second test, fixed before its runs.
- `run2.py`, `score2.py`, and `score2.sh`: the runs and the two scorers of the
  second test.
- `runs-2/` and `scores-2/`: the suites and the scores of the second test.

## What public tools do, and what this kit does differently

Two public tools do mutation testing for Python:

- mutmut: <https://github.com/boxed/mutmut>
- Cosmic Ray: <https://github.com/sixty-north/cosmic-ray>

Both make many small changes in the code by rule, run the tests for each
change, and list the changes that no test finds. For example, both swap `+`
and `-`, and both add 1 to a number. The main loop of this kit is the same
idea, and it is not new. For the question "which lines does my suite not
check?", use one of these tools: they make the changes for any code, and this
kit does not.

The differences are:

- **The errors have a meaning.** A person or an agent writes each error as a
  mistake of a researcher: a unit, a sign, an axis, a missing value, a wrong
  degree of freedom. We compared the 20 errors with the rules in the source of
  the two tools on 2026-12-22. By our reading, one change by rule gives the
  same behavior for 3 of 20 errors: E04 and E06 (both tools), and E13 (Cosmic
  Ray). We did not run the tools.
- **Each error is proved.** A change by rule can leave the behavior the same,
  and then no test can find it. Here, each error has a call that shows a wrong
  value next to a right value that was worked out by hand.
- **The number compares suites.** Each suite gets the same fixed list of
  errors, so "14 of 20" means the same thing for two agents. This helps only
  if the list is hard enough. The list of today is not: see `RESULT.md`.

The cost of this is work by hand: someone must write the errors for each new
code.

## Licence

MIT, see `LICENSE`.
