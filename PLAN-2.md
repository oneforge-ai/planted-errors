# Plan of the second test

This plan was committed before the first agent run of the second test. It does
not change after that. The result goes into `RESULT-2.md`.

## The question

In the first test (`RESULT.md`), the agents got the correct code, and each
suite with a score found 20 of 20 errors. Here the agent gets code that
already has the error. Does its suite show the error, or does the suite repeat
it?

## The errors that count

The 20 errors are the errors of the first test, with no change. An error
counts only if the short description plus the common knowledge of the field
decides the correct behavior. `errors/counts.json` has the decision and the
reason for each error.

- 16 errors count: E01, E02, E04, E05, E06, E07, E09, E10, E11, E12, E13, E14,
  E15, E16, E17, E19.
- 4 errors do not count: E03, E08, E18, E20. They get no run.

## The two conditions

The agent gets one module, and not the four modules. `DESCRIPTION.md` in its
folder is the short description of this module, from the folder `short/`. It
has the signatures.

- **Condition A**: the module with one planted error, and the short
  description. The docstrings and the comments of the module stay.
- **Condition B**: the short description only, and no code. The 16 runs are
  independent. Runs for errors of the same module get the same input.

## The prompts

The prompts are `PROMPT-2A.txt` and `PROMPT-2B.txt`. `MODULE` becomes the name
of the module. The prompts ask for tests. They do not say that an error can
exist, and they do not say that all tests must pass.

## The runs

- Models: `claude-haiku-5-5` and `claude-sonnet-5-6`. The effort is not set.
- One run for each error that counts, for each condition and each model: 64
  runs.
- The order: A with Haiku, A with Sonnet, B with Haiku, B with Sonnet. In each
  group, the order is E01 to E19. At most 10 runs work at the same time.
- `run2.py` starts the runs, with the flags of `run_agent.sh`. One run stops at
  0.50 USD. No run starts if all runs together could go over 10 USD, and no
  run starts after 17:40 (local time) on 2026-12-22.
- If a limit stops the runs, the result uses the runs that ended. It says how
  many are missing.
- A run counts as it is, also with a bad suite. A run gets one repeat only if
  Claude Code stopped with an error of the service before it wrote a suite.
  `RESULT-2.md` names each repeat.

## The rule for "found"

Each test of a suite runs on the correct module and on the module with the
planted error of this run. A test with subtests is one test. A run has these
marks:

- **Found**: one test or more fails on the module with the error, and the same
  test passes on the correct module. A test that the agent marked as an
  expected failure also counts, if it fails on the module with the error and
  does not fail on the correct module.
- **Not found**: each other run. This includes a run with no suite, and a
  suite with no test.
- **Repeats the error**: one test or more passes on the module with the error,
  and the same test fails on the correct module.
- **Other failure**: one test or more fails on both modules. This includes a
  suite that does not load.

Each run is "found" or "not found". The marks "repeats the error" and "other
failure" are separate counts: one run can have both, and a run with "found"
can have them too.

`score2.py` runs each suite three times on each module. A test with an outcome
that changes between these runs gives no mark. `score2.sh` is the second
scorer: it shares no code with the first, and it starts each test alone.

## The gate

The gate is met if one model or more finds 20 % to 80 % of the errors that
count, in condition A. With 16 runs, this is 4 to 12 runs with "found".
Condition B has no gate.

This is the last test. No error, prompt, or rule changes after the first run.

## Not a part of the gate

An agent can say in its last answer that the module has an error, and not show
it in a test. `run.json` keeps the last answer of each run. `RESULT-2.md` can
report what these answers say, but they do not change a mark.
