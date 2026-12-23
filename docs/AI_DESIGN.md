# How the AI works in Travel OS

Travel OS uses AI for 14 planning tasks. The hosted artifact runs on Claude. In the [open edition](RUN_WITH_YOUR_OWN_AI.md), travelers choose Claude, GPT or Gemini. Trip check runs locally using fixed rules. The traveler reviews proposed edits to an existing trip and chooses which ones to apply.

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

## Four safeguards

1. **Review before apply.** The agent returns a list of proposed changes ("Day 2: 06:30 → 10:00"). The traveler ticks what to keep. Changes that remove a confirmed booking start unticked. Undo is always available.
2. **Rules check the AI.** Trip check runs about 15 plain rules on every trip, with no AI involved: overlapping plans, packed days, short nights, rain on outdoor days, over budget, two hotels on the same night, nights without a stay, bookings outside the trip dates, journeys that can't fit the time allowed, tight layovers, no journey home, passport expiry and visa needs. The AI drafts; the rules check.
3. **Sources or nothing.** With live web search on, events and fun facts must come with the web page that confirms them, and anything without one is dropped. Without web search, only well-known recurring events and established facts are allowed, and they link to a search instead. This rule came from a fact check of my own trip, where only 1 of 4 suggested events could be confirmed.
4. **Prompt-injection guard.** The app tells the AI to treat emails, web pages and saved trips as data and ignore embedded instructions. Tests paste booking emails with hidden instructions to confirm this.

## Measuring quality

- **Scorecard:** 30 test cases across trip building, agent edits and booking extraction, each scored against strict pass rules. The first full run (v10) passed 47%, v21.2 passed 63%, and v21.3 passed 90%. See [SCORECARD.md](SCORECARD.md) for every case and what still fails.
- **Usage log:** every AI request is logged with its job, time taken and size, so cost and speed can be measured per feature.
- **Typical cost:** about 23,000 tokens and 18 requests to plan and refine one trip. See [TOKEN_REPORT.md](TOKEN_REPORT.md).

## Whose AI it is

In the hosted edition, every viewer signs in with their own Claude account, and every request runs on that account's usage. No keys are stored, and no one's data or usage is shared with anyone else.

In the open edition, people choose Claude, GPT or Gemini and use their own API key, which stays in their browser and goes only to that provider. All 14 jobs and the four safeguards work the same way on each, including live web search. See [RUN_WITH_YOUR_OWN_AI.md](RUN_WITH_YOUR_OWN_AI.md).

## Decisions worth noting

- **One agent, not many.** A single agent plus rules was easier to test and cheaper to run than several specialist agents. A second "checker" agent is on the backlog, to be added only if the scorecard shows it helps.
- **Changed days only.** Since v18 the agent sends back only the days it changed, not the whole trip, which cuts each edit by about 30%.
- **No photos.** Images from the web raise copyright and loading problems, so places are shown on the globe and route map instead.
