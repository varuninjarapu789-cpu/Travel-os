# Product requirements

> **Retrospective.** Written on December 24, 2026 from the changelog, tests and release history. Each release started from a short plain-language list of problems, not from a full PRD. "Shipped" means it's in the code and covered by automated checks. It doesn't mean users have validated it.

## Problem

Planning a trip is spread over flights, hotels, maps, weather, events, entry rules and a budget sheet. AI tools draft an itinerary quickly, but the draft can contain overlapping times, nights without a hotel, journeys that don't fit and events that don't exist. The traveler has to find those mistakes alone.

This comes from planning my own trips and from testing the product on them. No customer interviews have been run.

## Goals

1. Get from dates and a budget to a usable day-by-day plan.
2. Catch mistakes in the plan before the traveler relies on it.
3. Let the traveler change the plan in plain words without losing control.
4. Bring real bookings into the plan without double counting.

## Non-goals

Taking payment, reserving travel, web photos, social features, and running AI at my expense for visitors.

## Requirements

| # | Requirement | Release | Status |
|---|---|---|---|
| R1 | Create a trip from dates, budget, people and interests | v1, extended to v20 | Shipped |
| R2 | Show the route on a globe and a map for each day | v1, v5 | Shipped |
| R3 | Review AI changes in groups; apply, discard or undo | v10 | Shipped |
| R4 | Check every trip against fixed rules, with no AI | v10, travel times v17 | Shipped |
| R5 | Import flights and stays from a confirmation email, with review | v10 | Shipped |
| R6 | Keep each person's trips private and use only their own AI account | v13 | Shipped |
| R7 | Merge edits made on two devices | v16 | Shipped |
| R8 | Ignore instructions hidden in pasted text | v16 | Shipped |
| R9 | Give a confirming page for events (v16) and fun facts (v18) when live search is on | v16, v18 | Shipped |
| R10 | Work with Claude, GPT or Gemini on the traveler's own key | v21 | Shipped. No live check on GPT or Gemini is recorded |
| R11 | Never add the same booking twice or silently replace a confirmed one | v21.4 | Shipped |
| R12 | Let visitors try the core story with no key and no AI cost | v21.4 | Shipped |
| R13 | First-time travelers can complete the five test tasks without help | None | **Not validated** ([research plan](../research/RESEARCH_PLAN.md)) |

## MVP (retrospective assessment)

No MVP was defined while building. The first build (v1) had three parts: globe, itinerary and budget. Looking back, I assess v10 as the MVP. It was the first version that contained the actual idea: review before applying, plus Trip check. Versions 2 to 9 added breadth such as worldwide trips, stays, restaurants, visa rules and sync before that idea was in place. [Lessons learned](../case-study/LESSONS_LEARNED.md) covers what that cost.

## Assumptions still to test

| # | Assumption | How it will be tested |
|---|---|---|
| A1 | People read the review list before applying changes | Usability task 2 |
| A2 | People notice Trip check without being prompted | Usability task 3 |
| A3 | Source links make people trust suggestions more | Usability task 4 |
| A4 | People are willing to paste a booking email | Usability task 5 |
| A5 | Visitors will start the demo walkthrough | Not measured; the demo has no analytics |
