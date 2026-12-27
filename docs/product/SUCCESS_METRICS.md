# Success metrics

Travel OS has no analytics and no known outside users, so there are no adoption, retention or revenue figures. This page separates what has been measured from what is only proposed.

## Measured

| Metric | Result | Source |
|---|---|---|
| AI scorecard, strict cases passed | 47% (v10) → 63% (v21.2) → 90% (v21.3), one run each. Not repeated since v21.3 | [Scorecard](../ai/SCORECARD.md) |
| Trips within 5% of budget | 4 of 15 → 15 of 15 | Scorecard |
| Time until usable | 0.9 s on a fast laptop, 2.4 s with the processor slowed 4× | [Test report](../testing/TEST_REPORT.md) |
| Text contrast failures | 102 → 4 flagged, all false positives | [Accessibility](../design/ACCESSIBILITY.md) |
| AI use per trip | About 23,000 tokens and 18 requests, estimated from text length | [Token report](../ai/TOKEN_REPORT.md) |
| AI cost of the public demo to me | $0: the demo makes no AI requests | Test report |

## Proposed

These targets have not been tested. The usability targets apply to the first five sessions, where counts matter more than percentages.

| Question | Metric | Proposed target |
|---|---|---|
| Can people get a plan alone? | Complete task 1 without help | 4 of 5 people |
| Do they stay in control? | Can say what a change will do before applying it | 4 of 5 |
| Is Trip check discoverable? | Open it unprompted | 3 of 5 |
| Is it easy to use? | SUS score | 68 or higher |
| Is AI quality steady? | Lowest of three scorecard runs on one version | 85% or higher |

**Main measure, if usage could be measured with consent:** the share of trips where every Trip check problem is resolved before departure. It reflects the purpose of the product better than the number of trips created.

**Guardrails:** no duplicated or silently replaced bookings, no change applied without approval, and no AI request from the demo.
