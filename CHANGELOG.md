# Changelog

All notable changes to Travel OS, newest first. Each version is listed under [Releases](https://github.com/varuninjarapu789-cpu/Travel-os/releases) on GitHub as it is published. v1 to v8 were shipped in quick succession while the core idea was taking shape, so their notes are grouped and shorter.

## v21.6: Globe polish

- **One card for nearby stops.** Zoomed far out, stops that share a spot on the globe become one card, such as "Kansai, Japan, 5 stops". Choose it to zoom in. Before, up to four cards crowded the same area.
- **Routes fade at the horizon.** Seen whole, a route stays close to the Earth and softens as it goes round. Before, it stuck out past the edge and stopped in space.
- **The walkthrough folds away when it's done.** After both steps the card becomes a small "Demo complete" button. Open it to see the steps again or reset the demo.
- **Honest ticks.** A step is ticked when its change is in the trip, not when its button is pressed. Undo takes the tick back.
- The number on the current stop's label is readable again.
- The flat map, for browsers without 3D graphics, groups stops the same way.
- 14 new automatic checks: 10 for the globe, 4 for the walkthrough. 579 in total, all passing.
- Start-up and drawing speed are about the same as v21.5.
- New case study: [Redesigning the globe](docs/case-study/GLOBE_REDESIGN.md).

## v21.5: Signature Earth

- **New Earth.** Natural terrain, deep navy seas and warm light, about four times sharper up close. Chosen from [three designs](docs/design/globe/README.md).
- **Trips are easier to follow.** Thin great-circle routes draw themselves in, a small light moves along the current one, and the current stop has a soft pulse.
- **Smoother camera.** It turns the short way round, rises on long trips and settles closer. Touch the globe at any time to take over.
- **Readable labels.** They stay beside their own marker, never hide another stop, and are shorter on phones.
- **Fits the screen.** The whole Earth now sits clear of the control bar.
- **Route distance** now says it is a straight line.
- **For everyone.** With reduced motion on, nothing moves by itself. Browsers without 3D graphics get a flat map.
- First picture in about 0.9 seconds on a 10 Mbps connection, down from 2.1. No new services, keys or AI calls.
- New automatic globe test (22 checks).
- The launch film now plays in the browser, on its own watch page. Before, the link opened a GitHub file page that didn't play it.

## v21.4: Launch
### Launch update
- Nights are counted once each. Trip check, the itinerary summary and Where to Stay now count distinct nights within the trip dates, so two stays on one night can't hide a missing night, and a booked night counts once.
- Booking inbox reads the labeled reference, not status text: "Reservation confirmed" no longer becomes the code CONFIRMED.
- Booking inbox protects against duplicates. The same confirmation, hotel and dates shows "Already added" and is skipped. A planned stay at the same hotel and dates gets the confirmation attached instead of a second stay, with the change shown first and the rest of the stay kept. A different hotel on the same nights, or a second confirmation for an already-booked stay, starts unticked with a note to review both; nothing is replaced. AI reading and built-in reading go through the same review, and Undo reverses an import.
- Booking inbox is now in Where to Stay as well as Transport.
- The Kyoto demo has a two-step walkthrough of the launch film's story, with no key: "Try a slower morning" (a labeled sample suggestion in the normal review screen, with Discard, Apply and Undo) and "Try a sample booking" (a made-up confirmation for the demo's planned Kyoto Garden Hotel, read without AI). Skip and Reset demo are included. The demo works on a disposable copy, makes no AI requests and saves nothing.
- README: "Planned by AI. Approved by you.", the Kyoto demo and the 40-second captioned launch film near the top, and the hosted and open editions described separately. Travel OS doesn't take payment or make reservations.
- Phones: the Trip check button is now 44px tall. The demo label no longer covers the itinerary, and the walkthrough sits over the globe, so it never covers the trip.
- Tablets: the currency buttons no longer cover the trip name, and the demo label no longer covers the weather and visa strip.
- The slower-morning step follows the film. Trip check says "Day 2 is packed, 10 hours with no breaks", and "Ask agent to ease it" opens the sample suggestion with no AI. The new plan adds a rest before dinner, so Trip check clears once it's applied.
- Tests: the walkthrough runs at six widths and records every request the demo makes. The test runner now reports a file that stops early as a failure; before, it could count one as passed.
- Architecture and AI design notes cover both editions.
- Phones: the demo label and the "Demo walkthrough" button no longer touch when the phone falls back to a wider font. GitHub Actions caught this.
- Globe labels move clear of the demo controls, and the Stops panel starts closed while the walkthrough is open.
- 543 browser checks in total, and two Node test files (10 tests).

### Repository
- Documents reorganized by product, case study, design, research, AI, engineering, testing and launch. New product documents are marked as retrospective where they reconstruct history.
- README rewritten as a product page.
- GitHub Actions workflow for links, build, Node and browser checks. Issue templates and labels updated.
- Removed 15 outdated screenshots.
- Launch film updated: the map now shows Japan and Kyoto in the right place.

### Menu and wording fixes
- Fixed: the trip menu (click the trip name in the top bar) opened but couldn't be seen on desktop, laptop and tablet sizes, so trips couldn't be switched or deleted from it. Its container shared a style that cuts off anything taller than one line, and at tablet widths the scrolling top bar cut it off too. Phones weren't affected.
- Fixed: the Export menu couldn't be seen at tablet sizes, and the passport menu ran off the right edge of the window at 1024 and 1100 pixels wide.
- New check that every top-bar menu can actually be seen when opened and stays on screen, at seven window sizes (29 checks, 419 in total). The earlier checks confirmed the menu existed, but the test tool counts a cut-off or covered menu as visible.
- README, AI design notes and the first-run guide no longer say every event, fact, fare and stay links to a confirming page. That holds for events and facts when live web search is on; otherwise they link to a search.
- Docs: the agent's edits are approved in groups (by day, stays, flights, budget), not line by line; the test setup now installs jsPDF; a leftover check count is corrected.

## v21.3: Scorecard fixes and live demo

### Fixes from the AI scorecard
- The Amalfi sample trip no longer has overlapping times on the Island day.
- New trips: the app makes sure every night has a stay, extending the nearest unbooked stay to fill a gap. Booked stays are never moved.
- New trips: middle days with no free time get a "Free time" block between 9am and 9pm, where there's room.
- With "Avoid long drives" set, any drive over 2 hours on a middle day is sent back to be shortened or split.
- "Swap Day 2 and Day 3" is now done by the app itself, with no AI call.
- The agent counts days the way travelers do (Day 1 is 1, not 0). If it edits a day the request didn't name, or changes the trip length when that wasn't asked for, it's asked once to try again; an edit to the wrong day is then undone.
- 14 new automated checks, 390 in total.
- AI scorecard: 27 of 30 strict cases (90%), up from 63% at v21.2.

### Live demo and repository
- AI scorecard rerun on v21.2: 19 of 30 strict cases passed (63%), up from 47% at v10. Full results in docs/SCORECARD.md.
- README badges now link to the release, test report, own-AI guide and license; the repository table lists the top-level index.html.
- Demo mode for the open edition: `standalone.html?demo=1` starts on a built-in sample trip with no API key, ready for GitHub Pages. AI actions explain how to add a key and send nothing.
- A top-level `index.html` that opens the demo, so the repository can be served as a GitHub Pages site.
- README hero, quick start with a zero-build run command, and US English throughout the docs.
- Check count corrected: earlier docs said 363, an addition error. The suite had 368 checks and now has 376 with the demo-mode checks.
- `tools/build.js` now runs from any copy of the repository.

## v21.2: Repository standards
- README restructured: quick start near the top, table of contents, credits, contributing and license sections.
- Added CONTRIBUTING, CODE_OF_CONDUCT and SECURITY files, issue forms and a pull request template.
- Release notes moved to CHANGELOG.md at the top level.

## v21.1: Repository polish
- Six-feature screenshot gallery with captions, status badges, and a "What runs where" diagram.
- Every version tagged, so each release appears on GitHub.

## v21: Bring your own AI
- An open edition that runs on your own computer with Claude, GPT or Gemini on your own API key, including live web search on all three.
- The key stays in the browser and goes only to the chosen provider. Trips are saved in the browser.
- Messages name the AI in use instead of always saying Claude.
- The hosted Claude edition is unchanged.

## v20.4: Desktop polish
- Brighter, slightly bolder icon so it stands out in the Dock.
- Pop-up messages appear at the top of the globe instead of covering the AI Travel Agent bar.
- Globe labels move clear of the Stops panel instead of hiding behind it.

## v20.3: App icon
- A gold ornament icon with a compass and a plane, in light and dark versions that follow the computer's appearance setting.
- A simpler version without text for small sizes such as the browser tab.
- "Install Travel OS as an app" button in Settings.

## v20: First-run guide and clearer dates
- Discover dates: a Flexible / Exact dates switch. Flexible asks for a month and length; Exact asks for leave and return dates and counts the days.
- A four-step guide to how Travel OS works, shown before sign-in and before profile setup, and available from Settings.
- Body text in a readable sans typeface; headings keep the serif.
- A preview picture for shared links.
- Fixed: a signed-out first-time visitor saw profile setup covering the sign-in screen.

## v19: Fixes from a check of real trips
- Trips inside the country you live in show as domestic instead of "Visa required".
- Travel-time check counts the whole journey (walk, train, Tube) against door-to-door estimates; intercity trains use realistic speeds.
- Rain warnings only for real rain; typical-weather rain is grouped into one note. Important problems are listed first.
- When the plan checks in at hotels missing from Where to Stay, Trip check adds them in one click. New trips do this automatically.
- Trips that have ended are no longer checked.

## v18: Design pass and cheaper agent edits
- Ran every design review: accessibility, design system, UX copy, critique, handoff.
- Contrast: failing text samples went from 102 to 4, and the remaining 4 are measuring errors (colored dots, a globe label mid-animation).
- Design tokens: 71 colors down to 50; 28 font sizes down to 12; 22 corner radii down to 17.
- Copy: buttons name their outcome ("Add to Day 3", "Re-check entry rules", "Set home airport"). Errors say what happened and what to do.
- Fun facts per place, each linked to the page that confirms it. Facts without a source are dropped.
- Agent edits now return only the days that changed, instead of the whole trip.
- Tablet: Trip check and top-bar buttons meet the 44 px touch size.
- Events: "Search for" and "Show" labels separate the two rows of chips. Airport stops no longer appear as an event's city.

## v17: Travel-time check
- Trip check compares each journey against the time the plan allows, using the mode the plan names (train, bus, car, flight).
- New trips get an automatic fix pass for budget and timing before you see them.

## v16: Two devices, safety, sourced events
- Edits on two devices are merged at the day level.
- A guard against instructions hidden in pasted emails and web pages.
- Every event must come with a source page for that exact date.
- Calendar file keeps non-Latin text and can't be broken by odd characters.

## v15: Usage log and clearer failures
- An AI usage log you can export.
- Plain-language messages when AI is busy, offline or returns something unusable.

## v14: Test fixes and phone layout
- 16 fixes from the security, usability and logic review.
- Phone layout rebuilt: More menu, 44 px touch targets, toast placement.
- Budget fit check. AI-slop wording removed.

## v13 and v13.1: Sign-in
- Sign in with Claude to use the app. Each account's trips are private.
- Quality scorecard visible to the owner only.
- v13.1 fixed the globe not drawing behind the sign-in screen.

## v12: Ways to travel
- Your own trips in Compare. Visible delete.
- Flight, train, bus, ferry and car options per leg.
- Booking and flight links fixed.

## v11: Planning fixes
- Delete trips. One hotel per stop. End date. Trip type and budget picker.
- Events on your trip days. PDF export fixes.

## v10: Agent review and trip check
- The agent proposes changes; you tick what to apply.
- Trip check, booking inbox, preferences, quality scorecard.

## v9: Everyday polish
- Undo, account sync, first-run guide, keyboard shortcuts, drag and drop, calendar export, trip compare.

## v1 to v8: From prototype to planner
- v1: First build. Globe, itinerary, budget.
- Simplified layout and fixed switching between trips.
- Trips anywhere in the world (no longer only Italy), with flights, stays, Local Lens and restaurants.
- Local Lens with several picks at once, From and To on Discover, live USD, EUR and INR rates, weather and events per day.
- Route map per day.
- Visa and passport settings, a single planning page, a realistic globe.
- Restored features lost in the redesign. Sharper globe when zoomed.
- Full desktop test and fixes.
