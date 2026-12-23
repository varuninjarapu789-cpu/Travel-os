# Case study: building Travel OS with Claude

**Role:** Product owner, project manager and tester. **Built with:** Claude. **Timeline:** 21 versions.

## The problem

Planning a trip means jumping between a dozen tabs: flights, hotels, maps, weather, events, visa rules, a budget spreadsheet. Most AI trip planners stop at a nice-looking itinerary that nobody checks. I wanted one place that drafts the trip, checks it for mistakes, and lets the traveler stay in control of every change.

## How I ran it

I treated it like a client program.

- **Requirements in plain language.** Each release started with a short list of what was broken or missing, written from the traveler's side ("the hotel changes every night", "I can't delete my own trips").
- **One release at a time.** Each version had a scope, a test pass and release notes before the next started.
- **Test before trusting.** Every release was checked in a real browser, on desktop, phone and tablet sizes. When a test found a problem, it was fixed and the test was rerun.
- **Honest metrics.** I measured speed, AI cost per trip and AI quality, and wrote down the bad numbers as well as the good ones.

## Key decisions

| Decision | Why | Trade-off |
|---|---|---|
| The agent proposes, the traveler applies | AI makes mistakes; people should see changes before they happen | One extra click per change |
| Rules check the AI's work | A checklist catches overlaps, impossible travel times and budget overruns every time; AI alone doesn't | Rules need updating as new problems are found |
| Each person uses their own Claude account | No shared keys, no data passing between users, no cost to me per user | People without Claude can't use it |
| Every event and fact needs a source link | My fact check found 3 of 4 suggested events were wrong or unverifiable | Fewer suggestions, but trustworthy ones |
| No photos | Photos from the web raise copyright and loading problems | Less visual, faster and safer |
| Agent returns only changed days | Sending the whole trip back for a one-day edit wastes AI time and usage | Slightly more logic to combine the change |

## What testing found

- **Lost edits on two devices.** A budget change on one device was overwritten by the other (food went from 900 to 700). Fixed in v16 by merging changes per day.
- **Impossible travel time.** My own New York trip allowed 2 hours for a 5.5-hour bus journey, and the trip check missed it because it compared against the fastest mode. Fixed in v17 by using the mode the plan names.
- **Phone layout broken.** Buttons overlapped the trip menu. Rebuilt in v14.
- **Wrong events.** Only 1 of 4 events on my real trip was confirmed. Fixed in v16 by requiring a source for the exact date.
- **Low contrast.** 102 text samples failed the contrast check. 4 remain, all false positives of the pixel-sampling scan (colored dots read as text background, and a globe label sampled mid-fade).

## Results

- 402 automated checks passing.
- Usable in under a second on a modern laptop.
- About 23k AI tokens and 18 requests to plan and refine a typical trip.
- AI quality scorecard: 47% of strict cases passed at v10, 63% at v21.2 and 90% at v21.3. The biggest gains came from having the app check and fix the AI's work itself, rather than relying on the prompt. Details in [SCORECARD.md](SCORECARD.md).

## What I'd do differently

- **Test with people earlier.** Everything so far is tested by me and by scripts. The usability kit is ready, and I should have run it before v10.
- **Set the quality bar first.** The scorecard came in at v10. Having it from v1 would have shown which changes actually improved the AI.
- **Fewer features, more depth.** Some features arrived quickly and needed fixing later (hotels changing every night, broken links).

## What this shows

How to take a fuzzy idea to a tested product: scope each release, test it the way users will use it, write down what's wrong, fix it, and report honest numbers.
