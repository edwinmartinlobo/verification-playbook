# Verification Playbook

Recipes for trustworthy, Claude-assisted testing at each stage of development.

## Recipe 1: Legacy code safety net with Claude

Change legacy code without breaking it. Claude writes characterization tests that pin what the code does today, mutation testing proves those tests actually catch bugs, and then the code can be changed safely.

Green tests aren't proof. In this repo's sample, the original suite passes but catches almost none of the bugs planted in the code. After the notebook runs, the safety net catches most of them, and the numbers come from real test runs, not from Claude's opinion.

### How it works

| Step | What happens | How it's checked |
|---|---|---|
| 1. Capture | Claude writes tests that pin current behaviour, bugs included | Every test must pass on the unchanged code |
| 2. Verify | Claude proposes realistic bugs; Python plants each one and runs the tests | Bugs the tests miss show the gaps |
| 3. Strengthen | Claude writes tests aimed at the bugs that slipped through | The verify step runs again |
| 4. Change | Claude refactors behind the safety net | Tests pass, or flag exactly what changed |
| 5. Report | Protection per function | Computed from the test runs |

The approach builds on characterization testing from Michael Feathers' *Working Effectively with Legacy Code* and on standard mutation testing. What's new is Claude doing both halves: writing the safety net and trying to break it.

### Run it

```bash
pip install anthropic pytest jupyter
export ANTHROPIC_API_KEY=your-key
jupyter notebook legacy_code_safety_net.ipynb
```

A full run makes about five Claude calls and runs the test suite once per planted bug, which takes a few seconds on the sample.

### What's in the repo

```
legacy_code_safety_net.ipynb      the recipe
legacy_checkout/
  checkout.py                     sample legacy module: mobile shopping app checkout logic
  tests/test_checkout_existing.py the six weak tests that shipped with it (all green)
  pytest.ini
```

The sample is the shared checkout logic of a fictional mobile shopping app. It handles offline cart merges on reconnect, promo codes gated by app version, and locale-specific money rounding. It also carries the quirks real legacy code has: a truncation bug, magic numbers, a silent tax fallback, and a version-parsing bug where "3.0" counts as older than "3.0.0".

### Use it on your own code

- Point `PROJECT` and `MODULE_NAME` at one module you're about to change.
- For Kotlin, Swift, TypeScript or Java, replace `run_tests` with your runner (Gradle, `xcodebuild test`, Jest). The prompts and the mutation loop stay the same.
- For mobile apps, start with shared business logic (pricing, sync, feature gating), where bugs are costly and UI tests rarely reach.

## Roadmap

| Recipe | Stage | Status |
|---|---|---|
| 1. Legacy code safety net | Build | Available |
| 2. Verifying agent-driven mobile tests (Android emulator) | Release | In progress |
| 3. Spec recovery, 4. Change impact, 5. Drift check | Plan, Review, Run | Planned |

Recipe 2 applies the same planted-bug method to agent-driven mobile UI tests: when Claude drives an app on an emulator and reports a pass, did it actually check anything?

## License

MIT
