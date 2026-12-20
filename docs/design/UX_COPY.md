# UX copy review: Travel OS v18

**Voice:** calm, plain and specific, like a well-travelled friend. No hype, no exclamation marks, sentence case.

## Rules applied

1. Buttons say what will happen: "Add to Day 3", not "Use this".
2. Errors say what happened and what to do next.
3. Empty states say what goes here and how to fill it.
4. One name per thing everywhere: "Trip check", "Where to Stay", "Gems & Events".

## Changes made

| Where | Before | After | Why |
|---|---|---|---|
| Transport option | Use this | Add to Day {n} | Says where the journey goes |
| Event | Add | Add to Day {n} | Same |
| Local Lens pick | Add to plan | Add to itinerary | Uses the tab's own name |
| Stay option (Airbnb) | Choose this hotel | Choose this place | Not every stay is a hotel |
| Visa section | Re-check for my documents | Re-check entry rules | Names the result |
| Settings | Set home | Set home airport | Says what's being set |
| Toast after opening a trip | {Trip} is loaded. Flying there now. | {Trip} is open. | Shorter, no flourish |
| Toast after PDF | PDF ready. | PDF itinerary downloaded. | Says where it went |
| Agent failure | I didn't get a trip back. | Claude didn't return an updated trip. Try again. | Says who and what to do |
| Local Lens failure | nothing came back | Claude found nothing for this search. Try another category or stop. | Specific, with a next step |
| City not found | Couldn't find that city. | Couldn't find that city. Check the spelling or try the nearest airport city. | Adds the fix |
| Trip without map data | The trip came back without any places to put on the globe. | Claude returned a trip with no map locations. Try again. | Shorter, clear action |
| Vibe field | Optional: the vibe, e.g. "warm, walkable, great food, no long drives" | Optional: the vibe, e.g. warm, walkable, great food | Fits the field |

## Patterns kept

| Pattern | Example |
|---|---|
| Empty state | "No runs yet. Start with a quick run to see the scorecard." |
| Empty state | "Use Stay Finder above, or add a stay you've booked." |
| Unavailable feature | "Fare search needs Claude, and it isn't available in this view. The links below still open live searches." |
| Confirmation | "Delete all my data…" then "Delete everything" / "Keep my data" |
| Undo | "Deleted Kyoto in Maple Season." with Undo |
| Busy | "Searching 12s", "Finding facts 8s" |

## Alternatives considered

| Element | Option | Copy | Tone | Best for |
|---|---|---|---|---|
| Transport choose | A (chosen) | Add to Day 3 | Direct | Says the outcome |
| | B | Pick this route | Casual | Short spaces |
| | C | Use for Day 3 | Neutral | If adding feels too final |

## Localization notes

- Copy uses "Day {n}" and full month names; keep the number as a variable for languages that place it differently.
- Allow about 30% extra width for German and French button labels.
- Currency symbols ($, €, ₹) come from settings, not the copy.
- Avoid idioms such as "hidden gems" in other languages; "Gems" is a section name and should be translated as "favourite spots".
