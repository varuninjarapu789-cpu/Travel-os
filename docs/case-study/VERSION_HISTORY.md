# Version history: from first idea to v21.6

How Travel OS changed, in features and in numbers. The [changelog](../../CHANGELOG.md) has every detail. [Product evolution](PRODUCT_EVOLUTION.md) explains why.

![The app at v2, v4, v6, v8.1, v10 and v21.5](../../screenshots/version-history.jpg)

*Real screens, drawn from the code saved for each version.*

## What each version added

Dates are commit dates, US Eastern time, 2026.

| Version | Date | What changed |
|---|---|---|
| v1 | Not recorded | Globe, itinerary and budget for a trip to Italy |
| v2 | Dec 19 | Simpler layout, switching between trips |
| v3 | Dec 19 | Trips anywhere, with flights, stays and restaurants |
| v4 | Dec 19 | Live currency rates, weather and events per day |
| v5 | Dec 19 | Route map for each day |
| v6 | Dec 19 | Visa and passport settings, realistic Earth |
| v7 | Dec 19 | Features lost in the redesign restored |
| v8, v8.1 | Dec 19 | Full desktop test and fixes |
| v9 | Dec 19 | Undo, account sync, shortcuts, calendar export, compare trips |
| **v10** | Dec 19 | **AI changes reviewed before they apply.** Trip check, Booking inbox, AI scorecard. My MVP, looking back |
| v11 | Not recorded | Delete trips, one hotel per stop, trip type and budget |
| v12 | Dec 19 | Ways to travel for each leg |
| v13 | Dec 19 | Sign-in, private trips for each account |
| v14, v15 | Dec 19 | 16 review fixes, phone layout, usage log, clearer errors |
| v16 | Dec 19 | Two-device merge, protection from hidden instructions, events with sources |
| v17 | Dec 19 | Travel-time check, automatic fixes for new trips |
| v18 | Dec 19 | Accessibility and design pass, fun facts with sources, smaller AI replies |
| v19 | Dec 20 | Fixes from checking real trips |
| v20 | Dec 20 | First-run guide, clearer dates, readable font |
| v20.3, v20.4 | Dec 20 | App icon and install, desktop polish |
| **v21** | Dec 20 | **Works with Claude, GPT or Gemini** on your own key |
| v21.1, v21.2 | Dec 20 | Public repository, documentation and standards |
| v21.3 | Dec 22 | Live demo, fixes from the AI scorecard |
| v21.4 | Dec 27 | Demo walkthrough without a key, duplicate-safe bookings, launch film |
| **v21.5** | Dec 27 | **New Earth, routes and camera**, chosen from three designs |
| v21.6 | Dec 28 | Nearby stops share one card, routes fade at the horizon, the finished walkthrough folds away |

## The numbers

### Quality

| Measure | v10 | v20.4 | v21.2 | v21.3 | v21.4 | v21.5 | v21.6 |
|---|---|---|---|---|---|---|---|
| AI scorecard, 30 strict cases | 47% | – | 63% | 90% | Not repeated | Not repeated | Not repeated |
| Automated checks passing | – | 333 | 368 | 390 | 543 | 565 | 579 |

Each scorecard result is one run, so a few points either way could be chance. The checks were first published with v20.4. The v21.2 report said 363, which was an addition error.

### Speed and size

Measured on December 27, 2026, with every version on the same machine and a fast local connection. Time is the median of three runs until the first controls appear.

| Version | First controls | App files loaded |
|---|---|---|
| v2 | 1.19 s | 0.1 MB |
| v4 | 1.57 s | 0.2 MB |
| v6 | 1.68 s | 1.1 MB |
| v8.1 | 1.74 s | 1.9 MB |
| **v9** | **0.17 s** | 2.0 MB |
| v10 | 0.16 s | 2.1 MB |
| v15 | 0.19 s | 2.2 MB |
| v18 | 0.17 s | 2.2 MB |
| v20.4 | 0.19 s | 2.2 MB |
| v21.3 | 0.18 s | 2.2 MB |
| v21.4 | 0.15 s | 2.2 MB |
| **v21.5** | 0.17 s | 2.1 MB |
| v21.6 | 0.17 s | 2.1 MB |

- **v9 made it about 10 times faster to start.** Until then the browser translated the code on every visit. Since v9 it is prepared in advance.
- **It has stayed fast since,** while the app code grew by about 70% from v9 to v21.5.
- **v21.5 loads less at first** than v21.4, but zooming in loads sharper images: about 1.25 MB over Japan.
- **v21.6 was measured on December 28,** as the median of six runs. v21.5 took 0.14 s in the same session, so small differences here are noise. Drawing the whole globe without a graphics card took 199 to 237 ms a frame, against 211 to 274 ms for v21.5.
- This test uses no internet delay, so real visits take longer. The [test report](../testing/TEST_REPORT.md) covers slower computers and connections.

### Design and globe

| Measure | Before | After | Version |
|---|---|---|---|
| Text samples failing contrast | 102 | 4, all measuring errors | v18 |
| Colors in the design | 71 | 50 | v18 |
| Font sizes | 28 | 12 | v18 |
| Globe detail at the equator | 9.8 km per pixel | 2.5 km per pixel | v21.5 |
| First globe picture, 10 Mbps | 2.1 s | 0.9 s | v21.5 |
| Drawing the whole globe, no graphics card | 335 to 379 ms | 214 ms | v21.5 |
| Drawing the whole globe, Apple M4 Pro | Not measured | 2.0 ms | v21.5 |

## What isn't recorded

- v1 and v11 were not saved separately, so they have no date, screenshot or measurements.
- Nothing before v10 has an AI quality score.
- Adoption, satisfaction and time saved have not been measured in any version.
