---
name: trust-audit
description: Measure whether a test suite can be trusted by planting realistic bugs one at a time and counting how many the tests catch. Use when someone asks whether their tests are good enough, wants to check AI-written or agent-written tests, asks for mutation testing, or wants to know what a green test suite actually proves. Works with any language or test runner.
---

# Test trust audit

A passing test suite is not proof. This audit plants small, realistic bugs in the code, one at a time, runs the project's own tests after each one, and reports how many bugs the tests caught. Every result comes from a real test run.

## 1. Agree the scope

- Ask which files or modules to audit if the user hasn't said. Default to the code they are about to change, or the files covered by the tests in question. Keep it to one to five source files, because each planted bug costs one full test run.
- Find the way the project already runs its tests, from its build configuration, task runner or CI setup. Prefer the narrowest way that runs the relevant tests, such as a single test file or package, so each run is fast.
- Run the tests once on the unchanged code. If they do not pass, stop and tell the user: bugs cannot be judged against a failing suite.

## 2. Propose the bugs

Read the target files and write 8 to 15 planted bugs (mutants) as a JSON list in a file inside a `.verification-playbook` folder at the project root. Each mutant is one exact text replacement, for example:

```
id:          ship-threshold
file:        src/pricing/shipping.ts
function:    shipping
description: Free shipping starts above 75 instead of at 75
original:    if (subtotal >= 75)
replacement: if (subtotal > 75)
```

Rules for good mutants:

- **Realistic.** Off-by-one at a boundary, flipped comparison, wrong constant, dropped branch or guard, wrong variable, swapped operator, early return, missing negation.
- **Still builds.** The changed code must still compile or load. A mutant that breaks the build is reported as caught, which inflates the score.
- **Exact.** The original text is copied character for character from the file, including indentation, and appears exactly once in that file. Include surrounding text to make it unique. Never change comments or test files.
- **Spread out.** Cover different functions and branches, weighted toward the logic that matters most.
- **Behaviour-changing.** Skip changes that cannot alter behaviour (equivalent mutants).

## 3. Run the bugs, one at a time

Run every mutant yourself. Never plant two bugs at once.

**Before the first mutant, make the files recoverable:**

- If an earlier audit left copies in the `.verification-playbook/backup` folder, put each one back at its original path first, then empty that folder.
- Copy each target file into the `.verification-playbook/backup` folder, keeping its relative path. Note whether the user has unsaved or uncommitted changes in those files, and never discard the user's own work.

**For each mutant, in order:**

1. Confirm the original text appears exactly once in its file. If not, mark the mutant skipped, note the reason and move on.
2. Make the exact edit: replace the original text with the replacement and change nothing else.
3. Run the tests, allowing about five minutes. Note whether they passed.
   - The tests passed with the bug planted: the bug was **missed**.
   - The tests failed or timed out: the bug was **caught**.
4. Put the file back from the backup copy and confirm it is identical to the backup before continuing.
5. Record one line in a results file in the `.verification-playbook` folder: the mutant id, file, function, description, caught or missed, and the first failing test name if one was shown.

When every mutant has run, confirm each target file is identical to its backup, then remove the backup folder. The project's source files should be exactly as they were before the audit, apart from any changes the user already had.

## 4. Report

Build the report from the results file: a table of every mutant (missed ones first) and a per-function summary (caught X of Y, verified or at risk). Save it in the `.verification-playbook` folder, show it to the user, then explain it in plain words:

- **Headline:** "Your tests caught X of Y planted bugs."
- **Each missed bug:** what the bug was, why no test noticed (no test reaches that branch, assertions too weak, mocks hide it), and whether it might be an equivalent mutant.
- **Areas at risk:** the functions where bugs slipped through.
- **Next step:** offer to write tests aimed at each missed bug (the strengthen step of the safety-net skill), then repeat this audit with the same mutants to show the new score.

Do not change the user's source code beyond the temporary planted bugs, and do not commit anything. Suggest keeping the `.verification-playbook` folder out of version control. Report numbers only from the test runs you actually performed.
