---
name: safety-net
description: Make legacy or untested code safe to change. Writes characterization tests that pin what the code does today (bugs included), proves they catch planted bugs, strengthens the gaps, then supports a refactor behind the verified safety net. Use before refactoring, modernizing, or letting an AI agent change code nobody fully understands.
---

# Legacy code safety net

Before changing code you don't fully understand, pin down what it does today. This follows the characterization-testing approach from Michael Feathers' *Working Effectively with Legacy Code*, then proves the result with planted bugs, so the user isn't asked to trust the tests on faith.

```
1. CAPTURE     pin what the code does today
2. VERIFY      plant bugs -> do the tests catch them?
3. STRENGTHEN  aim new tests at the bugs that got through
4. CHANGE      refactor behind the proven safety net
```

## 1. Capture

- Agree the target: one module or a few files the user is about to change.
- Use the project's existing language, test framework, style and folder layout. Find the test command and run it once to confirm the suite is green.
- Write characterization tests in a new file next to the existing tests (for example `test_<module>_characterization.py`, `<module>.characterization.test.ts`, `<Module>CharacterizationTest.kt`).
- Call the real code. Do not mock the module's own functions; mock only external services (network, database, clock) where unavoidable, and say so.
- Cover every public function and branch, with boundary values on each side of every threshold.
- Assert exact current behaviour, **including behaviour that looks wrong**. Mark each suspicious one with a comment starting `PINNED:` explaining the likely bug. Never "fix" an expectation to what the code should do.
- Run the new tests. Any failure means the expectation is wrong, not the code: correct the test, never the code. Repeat until green.
- Tell the user how many tests were written and list the `PINNED:` items as candidate defects to triage.

## 2. Verify

Run the `trust-audit` skill against the same files, using a test command that includes the new characterization tests. Report the score for the original tests alone and for the original plus characterization tests, so the improvement is measured, not claimed:

```
Original tests:              caught A of N planted bugs
+ characterization tests:    caught B of N planted bugs
```

## 3. Strengthen

For each bug that was MISSED:

- Write a test that would fail with that bug planted and passes on the current code. Put these in the characterization file.
- If a bug cannot change observable behaviour (an equivalent mutant), say so instead of forcing a test.
- Rerun the new tests on the unchanged code (must be green), then rerun the audit with the same mutants file and report the new score.

## 4. Change

Only now make the change the user wanted:

- **Refactor:** keep behaviour identical, including pinned bugs, and run the full safety net. Any failure is a behaviour change: stop and show it.
- **Intentional behaviour change** (for example fixing a pinned bug): make it, run the net, and confirm that only the tests pinning that behaviour fail. Update those expectations with the user's agreement and leave every other test untouched.

## Ground rules

- Never weaken or delete an existing test to make something pass.
- Keep characterization tests deterministic: fixed inputs, no real time, randomness or network.
- Report numbers only from actual test runs.
- Do not commit; leave the new test files for the user to review.
