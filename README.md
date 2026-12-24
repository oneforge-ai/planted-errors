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

Do you compare Claude Haiku and Claude Sonnet for unit tests? The page
[Claude Haiku vs Sonnet: unit test generation](docs/claude-haiku-vs-sonnet-unit-tests.md)
has the errors that each model found, the cost, and the commands that show it.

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

### Before you start an agent run

- **It costs money.** `run_agent.sh` starts one run with a limit of 1 USD.
  `run2.py` starts up to 64 runs, with a limit of 0.50 USD for each run and
  10 USD for all runs. No run starts after the time `HH:MM` of today. The
  published 64 runs cost 3.16 USD.
- **The new folder must be outside of the kit**, not beside it, and outside of
  any repository.
  No folder above it may hold the errors or a scorer, because an agent could
  read the answers there. Both scripts stop if they see `errors` or `score.py`
  in a folder above it. Use a name below a fresh folder, for example
  `./run2.py "$(mktemp -d)/new" 17:40`.
- **The agent runs its own code on your computer.** The agent writes a test file
  and runs the tests with your rights, before you can read them. The kit has no
  sandbox. Use a container or a separate user.

`run2.py` saves each suite and its `run.json` in `<new folder>/results/`. The
published runs in `runs-2/` do not change. The paid runner of the first public
commit has a fault: it saves no result in a copy of this repository. Do not use
`run2.py` from that commit. To score the new runs:

```
./score2.py --table <new folder>/results/*-E*
```

One Ctrl-C stops `run2.py`: no more run starts, and the open runs get a stop
signal. The results until then are in the new folder. A run that gives no cost
has the cost `null` in `run.json`, and it counts as 0.50 USD for the limit.

After a failed run, `run2.py` prints the cause and the folder of its files, and
its exit code is not 0. The table counts a failed or stopped run in no row: a
line below the table gives its error and its cause. A line with "Missing" names
the planned runs that have no folder, also for a group with no run at all.

### To score a suite

To score a suite of your own, write tests for the modules of `code/` from
`code/DESCRIPTION.md`. Put them into one file for `unittest`, and give the
path of the file to `score.py`. The output has the name of the folder of the
file. If this folder has the name `work`, as after `run_agent.sh`, the output
has the name of the folder above it.

A suite gets a score only if it runs a test and if it passes on the correct
code: three times for `score.py`, and one time for `score.sh`. The scorers run
the suite as a normal program, with no sandbox: read a suite from a source
that you do not trust before you score it.

### Limits of the scorers

- "Found" means only that the suite does not pass. A suite that compares the
  checksums of the files gets 20 of 20, and it tests no behavior.
- `score.py` and `score.sh` give no score to a good suite that calls
  `unittest.main` when it loads, that skips a subtest in each of its tests, or
  that needs more than 60 seconds. `score.sh` does not say the cause.
- A suite that imports the modules with the path of `code/` tests the correct
  code each time, and it gets 0 of 20. Import them by name, with no path.
- `score2.py` with no `--table`, and `score2.sh`, say "not-found" for a failed
  run with no suite.
- `score2.py` loses the marks of all tests of a suite if one test hangs or ends
  the process, or if the suite needs more than 60 seconds. It can then also add
  a wrong "other" mark.
- `score2.py` can give a wrong "other" mark, or miss a "found" mark, if a suite
  fails in `setUpClass`, in `tearDownClass`, or in an import.
- `score2.sh` can give a wrong mark if a suite prints when it loads or when it
  ends, has a `runTest` method or a `load_tests` function, skips a subtest, or
  has a test that needs an earlier test.
- `column_means` drops a column with no error if a row of the table is short,
  and `DESCRIPTION.md` does not say that all rows must have the same length. A
  suite that expects an error for a short row gets no score.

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
- `docs/`: one page that compares the two models, with the numbers of both tests.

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
