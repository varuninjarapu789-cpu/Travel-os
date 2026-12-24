# Design critique: Travel OS v18

**Stage:** Refinement. **Screens reviewed:** Discover, trip header and tabs, Itinerary, Where to Stay, Gems & Events, Transport, Budget & Visa, Trip check, Compare, Settings, phone layouts.

## Overall impression

A calm, premium night-sky look that suits travel planning, and the globe is a memorable centerpiece. The biggest opportunity is the Discover form: it asks for too much at once, and two date controls compete.

## First impression (2 seconds)

- **Eye goes to:** the "Where to next?" headline, then the gold Explore button. Correct: that's the one job on this screen.
- **Feeling:** quiet, considered, evening. Fits leisure travel.
- **Purpose:** clear from the headline and From / To fields.

## Usability

| Finding | Severity | Recommendation | Status |
|---|---|---|---|
| Discover shows a month picker and exact From / To dates together; it isn't clear which wins | 🔴 Critical | Show the month picker by default with an "Exact dates" switch that swaps it for the date fields | Fixed v20 |
| Eight fields on Discover before the Explore button | 🟡 Moderate | Keep From, To, When and vibe visible; tuck Trip type, Budget, Who and Length under "More options" | [Backlog](../product/PRIORITIZATION.md) |
| Gems & Events had two rows of identical-looking chips (what to search vs. what to show) | 🟡 Moderate | Label the rows "Search for" and "Show" | Fixed v18 |
| Events listed "in Kansai Airport" as the city on travel days | 🟢 Minor | Hide airport stops from event locations | Fixed v18 |
| Two gold primary buttons in one tab (Search again, Get fun facts) | 🟢 Minor | One primary per view; fun facts became a secondary button | Fixed v18 |
| "Use this" didn't say where the journey would go | 🟢 Minor | "Add to Day 3" | Fixed v18 |
| Vibe placeholder was cut off at desktop width | 🟢 Minor | Shorten to "Optional: the vibe, e.g. warm, walkable, great food" | Fixed v18 |

## Visual hierarchy

- **What draws the eye first:** the serif headline and gold primary button. Right.
- **Reading flow:** headline, intro, form, sample trips. Logical top to bottom.
- **Emphasis:** the trip title in capitals is strong and fits the poster-like style. The trip status bar (nights planned, flights) is easy to miss and could be the second thing people see.

## Consistency

| Element | Issue | Recommendation | Status |
|---|---|---|---|
| Font sizes | 28 different sizes | Snap to a 12-step scale | Fixed v18 |
| Colors | 71 hard-coded colors | Named tokens; 50 remain, mostly translucent overlays | Fixed v18 |
| Corner radii | 22 values | 10 / 14 / 18 for small, medium, large | Fixed v18 |
| Body font | Monospace for all body text | Use a readable sans for body text | Fixed v20 |
| Gradients | 38 decorative gradient fills | Keep the globe glow and gold button; flatten the rest | Backlog |

## Accessibility

- **Color contrast:** passes for all real text after v18 (see the accessibility audit).
- **Touch targets:** 44 px on phone and tablet.
- **Text readability:** 13 px mono body is at the lower end. Line height 1.5 helps. Changed to a sans serif in v20.
- **Images:** none, by design.

## What works well

- The agent's review list makes AI changes feel safe: you see "06:30 → 10:00" before it happens.
- Trip check explains each problem in one line and offers to fix it.
- Empty states tell you what to do next ("Find a fare above, add a flight, or paste a confirmation email").
- The dark palette with one warm gold accent is restrained and hasn't drifted into many accent colors.

## Priority recommendations

1. **One date control on Discover.** Removes the most likely point of confusion on the first screen.
2. **Progressive disclosure on Discover.** Fewer fields up front means faster first trips.
3. **Readable body font for long text.** Itinerary notes and fun facts are paragraphs; mono slows reading.
