# Verification Playbook plugin for Claude Code

Prove your tests work. Green tests aren't proof: this plugin plants realistic bugs in your code one at a time, runs your own test suite after each one, and tells you how many bugs your tests caught.

Works with any language and test runner: pytest, Jest, `node --test`, Gradle, `xcodebuild test`, Go, and more.

## Install

```
/plugin install verification-playbook --marketplace edwinmartinlobo/verification-playbook
```

On older Claude Code versions, add the marketplace first:

```
/plugin marketplace add edwinmartinlobo/verification-playbook
/plugin install verification-playbook@verification-playbook
```

## Skills

| Skill | Ask Claude | What it does |
|---|---|---|
| `trust-audit` | "How good are my tests for `src/pricing`?" or `/verification-playbook:trust-audit` | Plants 8–15 realistic bugs, runs your tests after each, reports what was caught and what slipped through |
| `safety-net` | "Make `checkout.py` safe to refactor" or `/verification-playbook:safety-net` | Writes characterization tests pinning today's behaviour, proves them with a trust audit, strengthens the gaps, then refactors behind the verified net |

Both work on AI-written tests too: a suite an agent wrote is only worth trusting once it has caught bugs you planted.

## Example result

From the sample in this repo, a mobile checkout module with six green tests:

```
Original tests:              caught  0 of 15 planted bugs
+ characterization tests:    caught 14 of 15
+ strengthened:              caught 15 of 15
```

## How it works

Claude reads your code and proposes realistic bugs (off-by-one boundaries, flipped conditions, wrong constants, dropped guards) in `.verification-playbook/mutants.json`. It then plants them one at a time as exact text edits, runs your own test command after each, and restores the file from a backup before the next bug. Results come from real test runs, not from Claude's opinion.

- Each file is backed up before the first bug and restored after every bug. If a run is interrupted, the next audit restores anything left behind from `.verification-playbook/backup/`.
- Each planted bug costs one test run, so point it at the code you're about to change and use your narrowest test command.
- Add `.verification-playbook/` to your `.gitignore`.

No extra dependencies: the plugin is instructions only and uses your project's own test runner.

## License

MIT
