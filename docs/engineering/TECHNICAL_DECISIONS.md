# Technical decisions

Product decisions are in the [decision log](../product/DECISION_LOG.md). These are the ones about how it's built.

| Decision | Why | Trade-off |
|---|---|---|
| No server of my own | Nothing to run, pay for or breach. Trips stay in the traveler's Claude storage or browser | No shared trips, and no usage data |
| No build step to run it | Anyone can download the folder and open it. `src/app.js` is already compiled | After editing `src/app.jsx`, `tools/build.js` has to be run |
| One app, two editions | `src/standalone.js` stands in for the Claude connection, so both editions share `src/app.js` | Every change has to be checked in both |
| Tests use a fake Claude | The same answer every time, at no cost, offline | It proves the app handles answers, not that the answers are good. The [scorecard](../ai/SCORECARD.md) covers that |
| Edits merge by day | Two devices can change different days without losing work | If both change the same day, the device that syncs last wins |
| Libraries load from a public host | Keeps the repository small | The first visit needs an internet connection |
| The demo is a mode, not a copy | Visitors use the real review screen and Booking inbox | Demo code has to stay separate from saved trips, which the tests check |
