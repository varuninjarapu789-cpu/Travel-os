# How the AI works in Travel OS

Travel OS uses AI for 14 planning tasks. The hosted artifact runs on Claude. In the [open edition](../engineering/SETUP.md), travelers choose Claude, GPT or Gemini. Trip check runs locally using fixed rules. The traveler reviews proposed edits to an existing trip and chooses which ones to apply.

## The 14 AI jobs

When enabled, web search helps the selected provider find prices, events and entry rules. Check prices and official requirements before booking.

| Job | What the AI is asked to do |
|---|---|
| Trip builder | Draft a day-by-day trip from the Discover form |
| Budget fit | Rework a new trip that comes out over budget or with impossible travel times |
| Travel agent | Make changes the traveler asks for in plain words, or answer a question |
| Events finder | Find concerts, festivals and events on the exact trip dates, each with a source page |
| Ways to travel | Compare flight, train, bus, ferry and car for each leg, with rough time and cost |
| Fare finder | Find current economy fares |
| Stay finder | Suggest places to stay near each stop |
| Local Lens | Pick local favorites by category |
| Fun facts | Two facts per place, each with the page that confirms it when live web search is on |
| Weather and day events | Forecast or typical weather, and notable events per day |
| Entry rules | Visa and entry requirements for the traveler's passport and residence |
| Exchange rates | Current USD, EUR, INR and local currency rates |
| Discover ideas | Suggest destinations from a vibe |
| Booking inbox | Pull flights and hotels out of a pasted confirmation email |

## How the AI is kept in check

The agent proposes and the traveler applies. About 15 fixed rules check every trip with no AI. Events and facts need a confirming page when live search is on. Pasted text is treated as data, not instructions. Each protection, its test and its limits are in [GUARDRAILS.md](GUARDRAILS.md).

## Measuring quality

- **Scorecard:** 30 test cases across trip building, agent edits and booking extraction, each scored against strict pass rules. The first full run (v10) passed 47%, v21.2 passed 63%, and v21.3 passed 90%. See [SCORECARD.md](SCORECARD.md) for every case and what still fails.
- **Usage log:** every AI request is logged with its job, time taken and size, so cost and speed can be measured per feature.
- **Typical cost:** about 23,000 tokens and 18 requests to plan and refine one trip. See [TOKEN_REPORT.md](TOKEN_REPORT.md).

## Whose AI it is

In the hosted edition, every viewer signs in with their own Claude account, and every request runs on that account's usage. No keys are stored, and no one's data or usage is shared with anyone else.

In the open edition, people choose Claude, GPT or Gemini and use their own API key, which stays in their browser and goes only to that provider. All 14 jobs and the same guardrails apply on each, including live web search. See [SETUP.md](../engineering/SETUP.md).

The reasons behind these choices are in the [decision log](../product/DECISION_LOG.md).
