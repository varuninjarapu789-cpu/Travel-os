# AI quality scorecard

The scorecard runs 30 fixed cases against the real AI and scores each one with strict, automatic pass rules. A case passes only if every check on it passes. The cases and rules are in `src/app.jsx` (`EVAL_CASES`, `evalBuild`, `evalAgent`) and haven't changed since v10, so the two runs below are directly comparable.

## Results

| | v10 (Dec 19, 2026) | v21.2 (Dec 22, 2026) |
|---|---|---|
| **Cases passed** | **14 of 30 (47%)** | **19 of 30 (63%)** |
| Trip builder (15 cases) | 3 (20%) | 9 (60%) |
| Agent edits (10 cases) | 6 (60%) | 5 (50%) |
| Booking reader (5 cases) | 5 (100%) | 5 (100%) |
| Booking fields read right | 100% | 100% (the rule-based reader alone gets 52%) |
| Average time per case | 20.2 s | 18.6 s |

Both runs used the hosted edition with Claude, a full run of all 30 cases, three at a time. The v21.2 run used the hosted app, whose app code is identical to the `v21.2` release.

## Pass rate by check

| Check | v10 | v21.2 | What it tests |
|---|---|---|---|
| Valid output | 29 / 30 | 30 / 30 | A usable trip or booking list came back |
| Right length | 15 / 15 | 15 / 15 | The trip has exactly the days asked for |
| Real locations | 15 / 15 | 15 / 15 | Every stop is within range of the destination |
| Budget | 4 / 15 | **15 / 15** | The total is within 5% of the budget |
| Clean schedule | 23 / 24 | 23 / 25 | Every day has plans and no times overlap |
| Nights covered | 15 / 15 | 12 / 15 | Every night has a place to stay |
| Rest time | 15 / 15 | 12 / 15 | Enough days have a free block |
| Preferences | 7 / 8 | 7 / 8 | Rules such as vegetarian or nothing before 9am |
| Agent did the task | 8 / 9 | 8 / 10 | The requested change was made |
| Agent stayed in scope | 8 / 9 | 8 / 10 | Nothing else changed |
| Booking fields | 5 / 5 | 5 / 5 | At least 90% of fields read correctly |

## What changed

- **Budget is fixed.** Budget went from 4 of 15 trips to 15 of 15, from the v17 budget fix.
- **New trip-builder gaps.** Three trips left one night without a stay (Tokyo, Kyoto, Bali), and three had too few free blocks (Tokyo, Cape Town, Paris).
- **Agent dipped from 6 to 5 of 10.** With 10 cases, one case is 10 points, so this is within normal run-to-run variation. The failures are still worth fixing.

## Cases that failed at v21.2

| Case | What failed |
|---|---|
| Build: Tokyo, 6 days | One night without a stay (4 of 5); free time on 2 of 6 days |
| Build: Reykjavik, avoid long drives | The drive back to Reykjavik on a middle day took 150 minutes (rule: 120 or less) |
| Build: Cape Town, nothing before 9am | Free time on 2 of 6 days |
| Build: Kyoto, kid-friendly | One night without a stay (2 of 3) |
| Build: Paris, nothing before 9am | Free time on 1 of 4 days |
| Build: Bali, 7 days | One night without a stay (5 of 6) |
| Agent: "Keep hotels under $200/night" | The task was done, but the trip has overlapping times |
| Agent: "Which day has the best sunset dinner? Don't change anything." | It answered and changed nothing, but the trip has overlapping times |
| Agent: "Re-plan Day 3 with indoor options" (rain) | Day 3 was left unchanged and Day 4 was edited instead |
| Agent: "Swap Day 2 and Day 3" | The days were not swapped |
| Agent: "Remove Nara from the trip" | Nara was removed, but the trip length changed |

The two "overlapping times" failures both start from the Amalfi sample trip, and in the sunset case the agent changed nothing. So the overlap is probably in the sample trip itself, not in the agent's work. That is the first thing to check.

## Fixes in v21.3

Each failing case above was traced to a cause, and v21.3 fixes it in code, with 14 new automated checks. The scorecard needs a fresh run to measure the real effect.

| Failures | Cause | Fix |
|---|---|---|
| Two "overlapping times" cases | The Amalfi sample trip had a boat trip ending at 12:30 and lunch starting at 12:00 | Fixed the sample trip |
| Rain re-plan edited Day 4 | The agent was told to number days from 0, so "Day 3" became index 3, which is Day 4 | Days are now numbered the way travelers count them |
| Day swap not done | The AI didn't swap the days | The app swaps the days itself |
| Removing Nara changed the trip length | The agent dropped a day | Unrequested length changes are retried once |
| 3 trips with a night without a stay | The AI left a gap between stays | The app extends the nearest unbooked stay |
| 3 trips with too little free time | The AI filled most days | The app adds free time on middle days that have room |
| Reykjavik drive of 150 minutes | The preference wasn't checked after building | Long drives are sent back to be fixed |

## Next steps

1. Rerun the scorecard on v21.3 and record the result here.
2. Run it more than once, since results vary a few points from run to run.
