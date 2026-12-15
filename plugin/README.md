# Verification Playbook

Prove your tests work. Green tests aren't proof: this plugin plants realistic bugs in your code one at a time, runs your own test suite after each one, and tells you how many bugs your tests caught.

It works with any language and test framework, because it uses the way your project already runs its tests.

## Skills

| Skill | Ask Claude | What it does |
|---|---|---|
| trust-audit | "How good are my tests for the pricing module?" | Plants 8 to 15 realistic bugs, runs your tests after each, and reports what was caught and what slipped through |
| safety-net | "Make checkout safe to refactor" | Writes characterization tests that pin today's behaviour, proves them with a trust audit, strengthens the gaps, then refactors behind the verified net |

Both work on AI-written tests too: a suite an agent wrote is only worth trusting once it has caught bugs you planted.

## Example result

From the sample in this plugin's repository, a mobile checkout module with six passing tests:

| Test suite | Planted bugs caught |
|---|---|
| Original tests | 0 of 15 |
| Plus characterization tests | 14 of 15 |
| Plus strengthened tests | 15 of 15 |

## How it works

Claude reads your code and proposes realistic bugs: off-by-one boundaries, flipped conditions, wrong constants, dropped guards. It plants them one at a time as exact edits, runs your tests after each, and restores the file from a backup copy before the next bug. Results come from real test runs, not from Claude's opinion.

- Each file is backed up before the first bug and restored after every bug. If an audit is interrupted, the next one restores anything left behind.
- Each planted bug costs one test run, so point it at the code you're about to change and at the narrowest set of tests that covers it.
- Working files go in a `.verification-playbook` folder in your project, which you can keep out of version control.

The approach builds on characterization testing from Michael Feathers' *Working Effectively with Legacy Code* and on mutation testing.

## License

MIT
