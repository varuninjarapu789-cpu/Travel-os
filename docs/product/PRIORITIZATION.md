# Prioritization and backlog

## How items are ordered

1. **Trust first.** Anything that loses a traveler's data, misstates a booking or hides a control comes before new features.
2. **Evidence next.** A problem seen in testing ranks above an idea.
3. **Then impact against effort**, both judged as low, medium or high. These are my estimates, not measured values.

Example: in v21.3 I chose to fix the failing scorecard cases instead of adding features. The first few fixes were small and didn't depend on the AI, and strict passes went from 63% (v21.2) to 90% (v21.3).

## Open items

| # | Item | Why it matters | Evidence | Impact | Effort | Milestone |
|---|---|---|---|---|---|---|
| 1 | Try the walkthrough on a real phone | The film's QR code sends people to phones | Only emulated so far | High | Low | v21.4 |
| 2 | Run the 5-person usability test | No outside users have tried it | [Limitations](../testing/KNOWN_LIMITATIONS.md) | High | Medium | v22.1 |
| 3 | Repeat the scorecard three times on one version | One run can move by a few points | [Scorecard](../ai/SCORECARD.md) | High | Low | v22.1 |
| 4 | Check GPT and Gemini with real keys | Their connections are tested with simulated replies | Test report | High | Low | v22.1 |
| 5 | Screen-reader test | Automated checks can't replace one | [Accessibility](../design/ACCESSIBILITY.md) | Medium | Medium | v22.1 |
| 6 | Smarter preference checks in the scorecard | "No meat" is counted as meat | Scorecard | Medium | Low | v22.1 |
| 7 | Fewer fields on Discover | Eight fields come before the Explore button | [Design critique](../design/DESIGN_CRITIQUE.md) | Medium | Medium | After sessions |
| 8 | Reduce decorative gradients | 38 fills, some with no purpose | Design system audit | Low | Medium | v22.0 |
| 9 | Measure token savings live | The 30% saving is an estimate | [Token report](../ai/TOKEN_REPORT.md) | Medium | Low | Later |
| 10 | Lite mode with fewer AI requests | Free plan limits would last longer | Question raised during planning | Medium | Medium | Later |
| 11 | Read-only trip sharing | Many trips involve more than one person | Assumption | Medium | High | Later |
| 12 | Local models | Private, with no provider bill | Explored, then deferred | Medium | Medium | Later |
| 13 | More cities in starter trips without AI | Only major cities are covered | Edge-data tests | Low | Medium | Later |

Finished work is in the [changelog](../../CHANGELOG.md).
