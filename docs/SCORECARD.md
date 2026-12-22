# AI quality scorecard

The scorecard runs 30 fixed cases against the real AI and scores each one with strict, automatic pass rules. A case passes only if every check on it passes. The cases and rules are in `src/app.jsx` (`EVAL_CASES`, `evalBuild`, `evalAgent`) and haven't changed since v10, so the runs below are directly comparable.

## Results

| | v10 (Dec 19) | v21.2 (Dec 22) | v21.3 (Dec 22) |
|---|---|---|---|
| **Cases passed** | **14 of 30 (47%)** | **19 of 30 (63%)** | **27 of 30 (90%)** |
| Trip builder (15 cases) | 3 (20%) | 9 (60%) | 12 (80%) |
| Agent edits (10 cases) | 6 (60%) | 5 (50%) | 10 (100%) |
| Booking reader (5 cases) | 5 (100%) | 5 (100%) | 5 (100%) |
| Booking fields read right | 100% | 100% | 100% |
| Average time per case | 20.2 s | 18.6 s | 22.6 s |

All runs used the hosted edition with Claude: a full run of all 30 cases, three at a time. Each run used the app version named in its column.

## Pass rate by check

| Check | v10 | v21.2 | v21.3 | What it tests |
|---|---|---|---|---|
| Valid output | 29 / 30 | 30 / 30 | 30 / 30 | A usable trip or booking list came back |
| Right length | 15 / 15 | 15 / 15 | 15 / 15 | The trip has exactly the days asked for |
| Real locations | 15 / 15 | 15 / 15 | 15 / 15 | Every stop is within range of the destination |
| Budget | 4 / 15 | 15 / 15 | 15 / 15 | The total is within 5% of the budget |
| Clean schedule | 23 / 24 | 23 / 25 | 25 / 25 | Every day has plans and no times overlap |
| Nights covered | 15 / 15 | 12 / 15 | 15 / 15 | Every night has a place to stay |
| Rest time | 15 / 15 | 12 / 15 | 15 / 15 | At least half the days have a free block |
| Preferences | 7 / 8 | 7 / 8 | 5 / 8 | Rules such as vegetarian or nothing before 9am |
| Agent did the task | 8 / 9 | 8 / 10 | 10 / 10 | The requested change was made |
| Agent stayed in scope | 8 / 9 | 8 / 10 | 10 / 10 | Nothing else changed |
| Booking fields | 5 / 5 | 5 / 5 | 5 / 5 | At least 90% of fields read correctly |

## Cases that still fail at v21.3

All three are preference checks. These checks look for keywords, so they are strict on purpose:

| Case | What the check flagged | Read |
|---|---|---|
| Build: Barcelona, family · kid-friendly | "Lunch … at Bar del Pla" matched the word "bar" | Bar del Pla is a tapas restaurant, so this is likely a false positive |
| Build: Rome · vegetarian | "Cacio e pepe and fried zucchini flowers, no meat" matched the word "meat" | A false positive: the plan says "no meat" |
| Build: Kyoto, family · kid-friendly | "Early night to beat jet lag" ends after 9:30pm | Borderline: it's a rest block, but the rule says nothing ends after 9:30pm |

The rules weren't changed to make these pass. Making the keyword checks smarter (for example, ignoring "no meat") is listed in Next steps, and any such change will be noted here.

## Cases that failed at v21.2 (before the fixes)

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

Each failing case above was traced to a cause, and v21.3 fixes it in code, with 14 new automated checks. The v21.3 run above measures the effect: 63% to 90%.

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

1. Run it two or three more times on v21.3, since results vary a few points from run to run.
2. Make the preference checks understand phrases such as "no meat" and tell restaurants named "Bar" from bars, and note the change here.
3. Have the trip builder keep family trips free of anything that ends after 9:30pm, including rest blocks.
