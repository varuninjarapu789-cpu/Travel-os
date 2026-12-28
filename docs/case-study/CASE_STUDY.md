# Case study: Travel OS

For one redesign from start to finish, read [Redesigning the globe](GLOBE_REDESIGN.md).

**My role:** product direction, requirements, prioritization, AI evaluation, testing and release decisions. **Built with:** Claude, which wrote the code, the automated tests and first drafts of the documents. **When:** commits for v2 to v21.3 are dated December 19 to 22, 2026, and v21.4 and v21.5 followed on December 27, and v21.6 on December 28. The first build (v1) has no commit, so its date isn't recorded. **Status:** working product, no outside users tested yet.

## 1. The problem

Planning a trip means moving between flights, hotels, maps, weather, events, entry rules and a budget sheet. AI can draft an itinerary in seconds, but the draft often looks right without being right. I wanted one place that drafts the trip, checks it for mistakes and leaves every change to the traveler.

The motivation was twofold. I wanted a better way to plan my own trips, and I wanted to learn what it takes to bring an AI product from an idea to a working release without being an engineer.

## 2. Who it's for

People who plan their own leisure trips. I work with three [proto-personas](../product/USER_PERSONAS.md): frequent traveler, occasional traveler and delegator. They're assumptions. The only real use so far is my own.

## 3. Hypotheses

| Hypothesis | Status |
|---|---|
| Fixed rules will catch mistakes that AI leaves in a plan | **Supported by my own use.** Trip check found real problems, and it needed fixes too |
| Asking for a source will remove invented events | **Partly supported.** Unsourced events are dropped, but I haven't repeated the fact check |
| Checks in code improve AI reliability more than prompt wording | **Supported by the scorecard:** 63% to 90% after v21.3, one run each |
| Travelers will read changes before approving them | **Untested** |
| Travelers will notice Trip check unprompted | **Untested** |

## 4. Scope and trade-offs

The first build was a globe, an itinerary and a budget. No MVP was defined at the time. **Looking back, I assess v10 (December 19) as the MVP:** it was the first version with the review step and Trip check. That is a retrospective judgment. The [PRD](../product/PRD.md) lists what shipped and what was left out: payments, reservations and photos.

Priorities followed one order: trust, then evidence, then impact against effort. For example, two-device data loss and invented events (v16) came before design cleanup (v18). See [prioritization](../product/PRIORITIZATION.md).

## 5. What didn't work, and what changed

| What failed | How I found it | What changed |
|---|---|---|
| Events that couldn't be verified: 1 of 4 confirmed | Fact-checking my own trip | A confirming page is required (v16) |
| A 2-hour slot for a 5.5-hour bus ride passed Trip check | Checking my real New York trip | Times use the transport named in the plan (v17) |
| A budget edit was overwritten by a second device | Two-device test | Changes merge by day (v16) |
| Asking to change Day 3 changed Day 4 | AI scorecard | The agent now counts days from 1, like travelers do (v21.3) |
| The trip menu was open but invisible on desktop, and 390 checks missed it | A separate review before launch | Tests now check what is drawn on screen (v21.4) |
| "Reservation confirmed" was read as the code CONFIRMED | A separate review before launch | The reader looks for the labeled reference (v21.4) |

The [product evolution](PRODUCT_EVOLUTION.md) shows how each phase led to the next.

## 6. AI reliability and human approval

AI drafts, code checks and the traveler decides. The agent's edits arrive as a list grouped by day and category. Changes that would remove a booked item start unticked, and Undo is always available. [Guardrails](../ai/GUARDRAILS.md) describes each protection and its limits.

The v21.3 result shaped how I think about AI products. The biggest gains came from giving the AI less to get right. Swapping two days or making sure every night has a hotel is a job for code.

## 7. Cost

- Each person uses their own Claude account or API key, so I don't pay for other people's planning.
- The agent returns only the days it changed, about 30% fewer tokens per edit (estimated).
- The public demo is simulated. It uses the real review screen with a labeled sample suggestion, makes no AI requests and costs me nothing to run. The trade-off is that it can't show live AI quality.

## 8. Results

| Measured | Result |
|---|---|
| AI scorecard | 47% (v10) → 63% (v21.2) → 90% (v21.3) of 30 strict cases, one run each. Not repeated since v21.3 |
| Automated checks | 579, all passing in one run ([test report](../testing/TEST_REPORT.md)) |
| Time until usable | 0.9 s on a fast laptop |

Not measured: adoption, satisfaction, or whether it saves anyone time. The [success metrics](../product/SUCCESS_METRICS.md) page sets out how I'd measure them.

## 9. What comes next

Five usability sessions, repeat scorecard runs and a separate globe redesign ([roadmap](../product/ROADMAP.md)). What I'd do differently is in [lessons learned](LESSONS_LEARNED.md).
