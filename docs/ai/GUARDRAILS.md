# AI guardrails

What limits the AI, how each limit is tested, and what it doesn't cover.

| Guardrail | How it works | Tested by | Limits |
|---|---|---|---|
| **Review before apply** | Agent edits appear as a list grouped by day and category. Nothing changes until the traveler applies it. Edits that would remove a booked item start unticked. Undo is available | `test_agent_trip_check_inbox.py` | It can't make people read the list. That's a [research question](../research/RESEARCH_PLAN.md) |
| **Rules check the plan** | Trip check runs about 15 fixed rules with no AI: overlaps, packed days, missing nights, budget, travel times, passport and more | `test_travel_times.py`, `night-coverage.test.js`, `test_scorecard_fixes.py` | It finds only the problems it has rules for. Travel times are estimates |
| **The app does exact jobs** | Swapping days, covering every night and adding free time are done by code | `test_scorecard_fixes.py` | New kinds of request still depend on the AI |
| **Scope check** | If the agent changes a day the request didn't name, or the trip's length, it's asked once to try again. An edit to the wrong day is then undone | `test_scorecard_fixes.py` | One retry only |
| **Sources** | With live search on, events and fun facts without a confirming page are dropped. Without it, only well-known recurring events and established facts are listed, with a search link | `test_agent_changes_fun_facts.py` | The app checks that a link is present, not that the page is right |
| **Hidden instructions** | Pasted emails, web pages and saved trips are marked as data, and the AI is told to ignore instructions in them | `test_prompt_injection.py` | Tested with a simulated AI. It reduces the risk but can't remove it, so review stays required |
| **Booking protection** | Repeats are skipped, matching planned stays are updated, and conflicts start unticked. A confirmed booking is never replaced silently | `test_booking_dedupe.py` | Hotels are matched by name and dates, so unusual spellings can be missed |
| **Privacy** | Hosted: each person's own Claude account. Open: the key stays in the browser and goes only to the chosen provider | `test_sign_in_privacy.py`, `test_open_edition.py` | Anyone with access to the browser could read a saved key |
| **Demo isolation** | The public demo uses a throwaway copy of a sample trip, sends no AI requests and saves no trips | `test_demo_walkthrough.py`, `test_demo_widths.py` | It loads fonts and code libraries from public hosts |

How quality is measured: [SCORECARD.md](SCORECARD.md).
