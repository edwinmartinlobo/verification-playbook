# Verification Playbook

Recipes for trustworthy, Claude-assisted testing at each stage of development.

## Use it in Claude Code

Install the plugin and run it on your own code, in any language:

```
/plugin install verification-playbook --marketplace edwinmartinlobo/verification-playbook
```

Then ask Claude "how good are my tests for `src/pricing`?" (`trust-audit`) or "make `checkout.py` safe to refactor" (`safety-net`). See [plugin/README.md](plugin/README.md).

## Recipe 1: Legacy code safety net with Claude

Change legacy code without breaking it. Claude writes characterization tests that pin what the code does today, mutation testing proves those tests actually catch bugs, and then the code can be changed safely.

Green tests aren't proof. Results from a live run on this repo's sample:

| Test suite | Planted bugs caught |
|---|---|
| Original tests (6, all green) | 0 of 15 |
| + Claude's characterization tests (40) | 14 of 15 |
| + tests aimed at the survivor | 15 of 15 |

Along the way Claude flagged 15 behaviours that look like real bugs without changing them, including "4.2" and "3.0" app versions parsing as older than "4.2.0" and "3.0.0", negative promo codes being accepted, and region lookups being case-sensitive. Claude's refactor passed the full safety net, and an intentional change to yen rounding was flagged by exactly the tests that pinned it. Results vary from run to run because Claude writes different tests and bugs each time, but every number comes from real test runs.

### The pattern works in any stack

```
1. CAPTURE     pin what the system does today
2. VERIFY      plant bugs -> do the tests catch them?
3. STRENGTHEN  aim new tests at the bugs that got through
4. CHANGE      refactor or ship behind the proven safety net
```

The notebook uses Python, but only `run_tests` is language-specific. Swap it for your runner:

| Your stack | Swap `run_tests` for | Where to plant bugs |
|---|---|---|
| Java / Kotlin | `./gradlew test` | Business logic classes |
| JavaScript / TypeScript | `npx jest` | Services and reducers |
| iOS | `xcodebuild test` | View models |
| Android UI | Robolectric / Espresso | Screen logic |
| Mobile end to end | `maestro test flow.yaml` | Planted-bug app builds |
| API | your contract or API suite | Handlers and serializers |

It works on agent-written tests too, which is where it matters most: a green suite an AI wrote is only worth trusting once it has caught bugs you planted.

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
| Claude Code plugin: `trust-audit`, `safety-net` | Build, Release | Available |
| 2. Verifying agent-driven mobile tests | Release | Planned |
| 3. Spec recovery, 4. Change impact, 5. Drift check | Plan, Review, Run | Planned |

Recipe 2 applies the same planted-bug method to agent-driven mobile UI tests: when Claude drives an app on an emulator and reports a pass, did it actually check anything?

## License

MIT
