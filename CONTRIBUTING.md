# Contributing to Travel OS

Thanks for taking an interest. Travel OS is a personal portfolio project, so changes are reviewed by one person and may take a few days.

## Ways to help

- **Report a bug:** open an issue with the bug template. Include what you did, what you expected and what happened, plus the edition (hosted or open) and the AI you used.
- **Suggest a feature:** open an issue with the feature template. Say what problem it solves for a traveler.
- **Improve the docs:** small wording fixes can go straight to a pull request.

## Before you open a pull request

1. Open an issue first for anything bigger than a typo, so we can agree on the approach.
2. Keep each pull request to one change.
3. Run the checks in [`tests/`](tests/README.md) and say in the pull request which ones you ran.
4. Never commit an API key, a real trip or anyone's personal details. Use the sample trips.

## Labels

| Label | Use |
|---|---|
| `bug` | Something is broken |
| `enhancement` | New or improved behavior |
| `ux` | Confusing or hard to use |
| `ai-quality` | Wrong, unsafe or off-request AI results |
| `accessibility` | Keyboard, contrast, screen reader or touch size |
| `documentation` | Documents only |

Issues are planned in milestones that match the [roadmap](docs/product/ROADMAP.md). The [backlog](docs/product/PRIORITIZATION.md) explains the order.

## Writing style

Plain language, sentence case, no filler. Buttons say what they do ("Add to Day 3", not "Submit"). See [docs/design/UX_COPY.md](docs/design/UX_COPY.md).

By taking part you agree to follow the [Code of Conduct](.github/CODE_OF_CONDUCT.md).

## Releasing a version

Every version is recorded in the same four places:

1. [CHANGELOG.md](CHANGELOG.md): what changed.
2. [Version history](docs/case-study/VERSION_HISTORY.md): a row for features, and new numbers for tests, speed and AI quality. Write "Not repeated" when something wasn't measured.
3. [Test report](docs/testing/TEST_REPORT.md): the result of one full run.
4. A GitHub release with a version tag.
