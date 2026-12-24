# Claude Haiku vs Sonnet: unit test generation, measured with planted errors

**The short answer: on our small modules, the two models found the same number of
errors, and Haiku cost much less.** In test 2 below, each model found 31 of 32.
This does not show that the two models are equal: the errors were too easy to
separate them. Test 2 also has a limit: in 57 of its 64 runs, a folder above the
run held a copy of the errors. "What this does not show" tells more.

The models are Claude Haiku 5.5 and Claude Sonnet 5.6. All runs are from
2026-12-22, with Claude Code 2.1.355 and the effort `medium`.

We put known errors into short Python research code. A program then ran each saved
suite on the correct code and on code with one error. A suite found
the error if it passes on the correct code and fails on the code with the error. In
test 2, one test with this behavior is sufficient.

| Test | What the model got | Haiku 5.5 found | Sonnet 5.6 found | Cost of the Haiku runs | Cost of the Sonnet runs |
|---|---|---|---|---|---|
| 1 | The correct code and its full description | 20 of 20, in each of 3 suites | 20 of 20, in each of 3 suites | 0.06 USD for 4 runs | 0.74 USD for 3 runs |
| 2A | Code with one error, and a short description | 15 of 16 | 16 of 16 | 0.07 USD for 16 runs | 1.29 USD for 16 runs |
| 2B | Only the short description, and no code | 16 of 16 | 15 of 16 | 0.08 USD for 16 runs | 1.71 USD for 16 runs |

One more Haiku suite in test 1 has no score. It found a real defect in our first
"correct" code, and we then repaired the code. `RESULT.md` tells the full story.

**Some tests fail on the correct code too.** In test 2, some suites had such a
test. These tests are wrong, or they assume something that the description does not
say. This occurred in 5 of 32 Haiku runs and in 2 of 32 Sonnet runs.
The sample is too small to say that one model does this more often.

## What this does not show

* It does not show that the two models are equal. Each model
  found almost all errors, so this test cannot separate them.
* In 57 of the 64 runs of test 2, a folder above the run held a copy of the errors
  and the scorers. These are all 32 Haiku runs and 25 of the 32 Sonnet runs. So an
  agent could look for the errors there.
* A script read all 275 tool calls of the 64 runs. 17 calls used a path outside of
  the folder of the run, and Claude Code denied all 17. No call named the folder of
  the errors. The calls are not in this repository, so you cannot check this.
* The code is short, and its description is clear. Your code can give a different
  result. We did not measure that.
* There are 71 runs, on two models of one company. An AI agent wrote the code, the
  errors, and this page.
* The cost is the value that Claude Code gave at the end of each run.

## See the numbers yourself, with no model call

You need Python 3.12, `git`, `patch`, and a Linux shell. First, get a copy of this
repository. Then go to its root. The commands use the saved test suites, so they
cost nothing. They run test code that an AI agent wrote, with your rights and with
no sandbox.

Score the suites of test 1. The program prints one line for each error, and
`> /dev/null` hides these lines. The sums stay on the screen:

```
./score.py runs/*/test_suite.py > /dev/null
```

```
haiku-1: no score, it fails on the correct code
haiku-2: 20 of 20
haiku-3: 20 of 20
haiku-4: 20 of 20
sonnet-1: 20 of 20
sonnet-2: 20 of 20
sonnet-3: 20 of 20
```

Make the table of test 2:

```
./score2.py --table
```

```
| Condition | Model | Errors that count | Found | Not found | Repeats the error | Other failure | Cost (USD) |
|---|---|---|---|---|---|---|---|
| A | claude-haiku-5-5 | 16 | 15 (94 %) | 1 | 0 | 1 | 0.07 |
| A | claude-sonnet-5-6 | 16 | 16 (100 %) | 0 | 0 | 0 | 1.29 |
| B | claude-haiku-5-5 | 16 | 16 (100 %) | 0 | 0 | 4 | 0.08 |
| B | claude-sonnet-5-6 | 16 | 15 (94 %) | 1 | 0 | 2 | 1.71 |

All 64 runs together: 3.16 USD.
```

Condition A is test 2A, and condition B is test 2B. The other names in the table:

* "Errors that count": 16 of the 20 errors. For the other 4, our plan said that the
  short description does not decide the correct behavior, so they got no run.
* "Repeats the error": runs with a test that expects the wrong value of the error.
* "Other failure": runs with a test that fails on the correct code too. Such a test
  is wrong, or it assumes something that the description does not say.

## Which model for your code?

Do not decide from this page alone. Try the two models on one module of your own:

1. Let each model write tests for the module.
2. Run the two suites on the correct module. Each suite must pass.
3. Put one error that you know into the module, for example a wrong sign.
4. Run the two suites again. A suite that still passes did not find the error.
5. Take the error out. Then do steps 3 and 4 again with a different error.

For many small errors that a program makes by rule, use
[mutmut](https://github.com/boxed/mutmut) or
[Cosmic Ray](https://github.com/sixty-north/cosmic-ray). The file
`errors/errors.json` has 20 errors with a meaning, as ideas for step 3.

`README.md` tells how to run a model on the code of this kit. Such a run costs
money. `RESULT.md` and `RESULT-2.md` have the method and all limits.
