---
name: trust-audit
description: Measure whether a test suite can be trusted by planting realistic bugs one at a time and counting how many the tests catch. Use when someone asks whether their tests are good enough, wants to check AI-written or agent-written tests, asks for mutation testing, or wants to know what a green test suite actually proves. Works with any language or test runner.
---

# Test trust audit

A passing test suite is not proof. This audit plants small, realistic bugs in the code, one at a time, runs the project's own tests after each one, and reports how many bugs the tests caught. Every result comes from a real test run.

## 1. Agree the scope

- Ask which files or modules to audit if the user hasn't said. Default to the code they are about to change, or the files covered by the tests in question. Keep it to 1–5 source files: each planted bug costs one full test run.
- Find the test command the project already uses (package.json scripts, Makefile, pytest.ini, build.gradle, CI config). Prefer the narrowest command that runs the relevant tests, such as one test file or package, so each run is fast.
- Run that command once yourself. If it does not pass on the unchanged code, stop and tell the user: bugs cannot be judged against a red suite.

## 2. Propose the bugs

Read the target files and write 8–15 mutants to `.verification-playbook/mutants.json` in the project root. Each mutant is one exact text replacement:

```json
[
  {
    "id": "ship-threshold",
    "file": "src/pricing/shipping.ts",
    "function": "shipping",
    "description": "Free shipping starts above 75 instead of at 75",
    "original": "if (subtotal >= 75)",
    "replacement": "if (subtotal > 75)"
  }
]
```

Rules for good mutants:

- **Realistic.** Off-by-one at a boundary, flipped comparison, wrong constant, dropped branch or guard, wrong variable, swapped operator, early return, missing negation.
- **Compilable.** The mutated code must still build. A mutant that breaks compilation is reported as caught, which inflates the score.
- **Exact.** `original` is copied character for character from the file, including indentation, and appears exactly once in that file. Add surrounding text to make it unique. Never mutate comments or test files.
- **Spread out.** Cover different functions and branches, weighted toward the logic that matters most.
- **Behaviour-changing.** Skip changes that cannot alter behaviour (equivalent mutants).

## 3. Run the bugs, one at a time

Run every mutant yourself with your own tools. Never plant two bugs at once.

**Before the first mutant, make the files recoverable:**

- If a previous audit left files behind in `.verification-playbook/backup/`, copy each one back to its original path first, then empty that folder.
- For each target file, copy it to `.verification-playbook/backup/<same relative path>`. If the project uses git, also note whether the file has uncommitted changes (`git status --short <file>`); never discard the user's own uncommitted work.

**For each mutant, in order:**

1. Confirm `original` appears exactly once in its file. If not, mark it `skipped` with the reason and move on.
2. Apply it with an exact edit: replace `original` with `replacement` and change nothing else.
3. Run the test command, with a timeout of about five minutes. Record the exit code.
   - Exit code 0: the tests passed with the bug planted, so the bug was **missed**.
   - Non-zero exit code or timeout: the tests noticed, so the bug was **caught**.
4. Restore the file by copying it back from `.verification-playbook/backup/`, then confirm it matches the backup exactly (for example `cmp`). Do not continue until it does.
5. Append one line to `.verification-playbook/results.md`: id, file, function, description, caught or missed, and the first failing test name if one was printed.

When every mutant has run, confirm all target files match their backups, then delete `.verification-playbook/backup/`. If the project uses git, `git status` should show no changes to source files apart from any the user already had.

## 4. Report

Build the report from `.verification-playbook/results.md`: a table of every mutant (missed ones first) and a per-function summary (caught X of Y, verified or at risk). Save it as `.verification-playbook/trust-report.md`, show it to the user, then explain it in plain words:

- **Headline:** "Your tests caught X of Y planted bugs."
- **Each MISSED bug:** what the bug was, why no test noticed (no test reaches that branch, assertions too weak, mocks hide it), and whether it might be an equivalent mutant.
- **Areas at risk:** the functions where bugs slipped through.
- **Next step:** offer to write tests aimed at each missed bug (use the `safety-net` skill's strengthen step), then rerun this audit to show the new score.

Do not edit the user's source code. Do not commit anything. Suggest adding `.verification-playbook/` to `.gitignore`. Report numbers only from the test runs you actually performed.
