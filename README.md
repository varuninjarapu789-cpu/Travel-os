<div align="center">

<img src="docs/design/app-icon.png" width="96" alt="Travel OS app icon">

# Travel OS

**Planned by AI. Approved by you.**

Plan a trip on a 3D globe. Trip check flags packed days and tight connections. Choose which AI suggestions to apply. Once you’ve booked, paste your hotel or flight confirmation into Booking inbox, review the details and add them to your trip.

<a href="https://varuninjarapu789-cpu.github.io/Travel-os/"><b>Explore the Kyoto demo</b></a> · <a href="docs/launch/kyoto.mp4">Kyoto launch film (40 seconds, captioned)</a>

Built as a Claude artifact and available as an open-source browser app. Explore the sample trip without signing in.

</div>

[![Travel OS with a 3D globe and day-by-day itinerary](screenshots/desktop-app.png)](https://varuninjarapu789-cpu.github.io/Travel-os/)

<div align="center">

<a href="https://github.com/varuninjarapu789-cpu/Travel-os/releases/tag/v21.3"><img src="https://img.shields.io/badge/release-v21.3-E5A96D?style=flat-square" alt="Release v21.3"></a>
<a href="docs/TEST_REPORT.md"><img src="https://img.shields.io/badge/checks-455%20passing-34D399?style=flat-square" alt="455 checks passing"></a>
<a href="docs/RUN_WITH_YOUR_OWN_AI.md"><img src="https://img.shields.io/badge/AI-Claude%20%7C%20GPT%20%7C%20Gemini-8B909B?style=flat-square" alt="Works with Claude, GPT and Gemini"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8B909B?style=flat-square" alt="MIT license"></a>

<a href="#quick-start">Quick Start</a> ·
<a href="docs/CASE_STUDY.md">Case Study</a> ·
<a href="docs/AI_DESIGN.md">How the AI Works</a> ·
<a href="docs/TEST_REPORT.md">Test Report</a> ·
<a href="CHANGELOG.md">Changelog</a>

</div>

## Choose how to try it

| I want to… | Start here |
|---|---|
| See the planner in action | [Open the Kyoto demo](https://varuninjarapu789-cpu.github.io/Travel-os/). Choose **Try a slower morning**, then **Try a sample booking**, the same story as the film. It's free: no key, sign-up or payment, and nothing is saved. |
| Plan my own trip | Use the open-source browser edition. Live AI planning needs your own [Claude, GPT or Gemini API key](docs/RUN_WITH_YOUR_OWN_AI.md), and your provider bills that usage. Trips are saved in your browser. |
| Use the Claude artifact | The hosted edition is by invitation. Sign in with Claude; AI planning uses your own Claude plan, with no separate key, and trips sync across your devices. |
| Understand how it works | Read the [architecture overview](docs/ARCHITECTURE.md) and [AI design notes](docs/AI_DESIGN.md). |

## What it does

Enter your dates, budget and interests to get a day-by-day itinerary. Trip check compares the plan against your schedule, stays, budget and passport details. The AI travel agent groups suggested edits by day or category so you can approve a hotel change and keep the rest of your plan.

Travel OS distinguishes planned stays from booked nights. It doesn't take payment or reserve rooms or flights: Booking inbox imports reservations you've already made. With live search enabled, events and local facts link to their sources. Without it, the app shows recurring events and established facts with a search link.

| Area | What the traveler gets |
|---|---|
| Plan | A day-by-day itinerary from a short form, with flexible or exact dates, round trip or one way, and a budget |
| Where to stay | One stay per stop, with check-in and check-out dates |
| Gems & events | Events on your exact dates, local picks, and fun facts, linked to the page that confirms them when live web search is on |
| Transport | Flight, train, bus, ferry and car options per leg, with rough time and cost |
| Budget & visa | A running budget, entry rules for your passport and residence, live USD, EUR and INR rates |
| Trip check | About 15 rules that flag overlaps, impossible travel times, nights without a stay, over-budget plans and passport issues |
| AI travel agent | Changes in plain words, shown as a list you approve; Undo is always there |
| Booking inbox | Paste the confirmation for a reservation you've already made, review it, and add it. A matching planned stay is marked as booked instead of added twice, repeats are skipped, and overlaps are flagged |
| Compare and export | Trips side by side; PDF itinerary and calendar file |

<table>
  <tr>
    <td width="50%"><img src="screenshots/agent-review.jpg" alt="The agent's proposed changes, waiting for approval"></td>
    <td width="50%"><img src="screenshots/trip-check.jpg" alt="Trip check"></td>
  </tr>
  <tr>
    <td><b>You approve every change.</b> The agent lists what it would change, time by time. Nothing applies until you say so.</td>
    <td><b>Rules check the AI.</b> Trip check flags packed days, missing nights, budget and passport issues, each with a fix.</td>
  </tr>
  <tr>
    <td><img src="screenshots/ways-to-travel.jpg" alt="Ways to travel"></td>
    <td><img src="screenshots/budget-visa.jpg" alt="Budget and visa"></td>
  </tr>
  <tr>
    <td><b>Ways to travel.</b> Flight, train, bus, ferry and car per leg, cheapest or fastest first.</td>
    <td><b>Budget and visa.</b> A running total against your ceiling, and entry rules for your passport.</td>
  </tr>
  <tr>
    <td><img src="screenshots/compare.jpg" alt="Compare trips"></td>
    <td><img src="screenshots/open-edition-ai.jpg" alt="Choose your AI"></td>
  </tr>
  <tr>
    <td><b>Compare trips.</b> Up to three side by side, with the best value in each row highlighted.</td>
    <td><b>Choose your AI.</b> The open edition runs on Claude, GPT or Gemini with your own key.</td>
  </tr>
</table>

## Quick start

**Open edition** — zero-build: no `npm install` and no build step. Download this repository, then:

```sh
cd src
python3 -m http.server 8000
```

Open `http://localhost:8000/standalone.html`, choose Claude, GPT or Gemini, and paste your own API key. To look around first without a key, try the [live demo](https://varuninjarapu789-cpu.github.io/Travel-os/) or open `http://localhost:8000/standalone.html?demo=1`. Both start on a built-in sample trip. Step by step: [Run with your own AI](docs/RUN_WITH_YOUR_OWN_AI.md).

**Hosted edition** — ask the owner for an email invite and sign in with your Claude account (a free plan works). It can be installed as a desktop app from the Claude desktop app.

## Why I built it

I run operations and AI data delivery programs for large technology and healthcare clients. I built Travel OS with Claude to see how far a non-engineer could take a real product, running it the way I run client programs: written requirements, versioned releases, test plans, defect triage and honest metrics. The result: 21 versions and 455 automated checks.

## How it was run

| Practice | In this project |
|---|---|
| Releases | 21 versions (v1 to v21), plus point releases up to v21.3, each with scope, testing and release notes ([CHANGELOG.md](CHANGELOG.md)) |
| Testing | 455 automated checks in a real browser, on desktop, tablet and phone sizes ([tests](tests/README.md)) |
| Real-world checks | A fact check and a full diagnosis of my own trips, which led to the fixes in v16, v17 and v19 |
| Design reviews | Accessibility audit, design system cleanup, UX copy review, design critique, handoff spec ([design](docs/design)) |
| AI quality | A 30-case scorecard, a usage log, and a token report per trip ([AI design](docs/AI_DESIGN.md), [tokens](docs/TOKEN_REPORT.md)) |
| Research | A 5-person usability test kit with SUS survey, ready to run ([research](docs/research)) |

## Numbers

| Measure | Result |
|---|---|
| Automated checks passing | 455 of 455 |
| Time until usable | 0.9 s on a fast laptop, 2.4 s on a slow one |
| Text contrast failures | 102 → 4. The 4 are false positives of the pixel-sampling contrast scan: three colored dots on sample-trip chips were read as the text background, and one globe label was sampled mid-fade ([audit](docs/design/ACCESSIBILITY_AUDIT.md)) |
| AI scorecard | 47% at v10 → 63% at v21.2 → **90% at v21.3** (27 of 30 strict cases). The agent passes all 10 cases, and every trip stays in budget with every night covered. The 3 that fail are keyword-based preference checks, two of them likely false positives ("no meat", a tapas restaurant named Bar del Pla). See [SCORECARD.md](docs/SCORECARD.md) |
| Typical trip | About 23,000 tokens and 18 AI requests to plan and refine |
| Usability test | Planned with 5 people; not yet run |

## Privacy and safety

- **Hosted edition:** each person signs in with their own Claude account; trips are stored privately per person, no API keys exist, and AI use counts against the viewer's own Claude plan.
- **Open edition:** the traveler's own API key stays in their browser and is sent only to the AI provider they choose; trips stay in that browser.
- Every AI request carries a guard against instructions hidden in pasted emails or web pages.
- With live web search on, events and facts without a confirming page are dropped. Without it, only well-known recurring events and established facts are listed, and they link to a search instead.

![What runs where](docs/design/architecture.svg)

More in [ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Repository

| Folder or file | What's inside |
|---|---|
| [`index.html`](index.html) | Entry point for the [live demo](https://varuninjarapu789-cpu.github.io/Travel-os/) on GitHub Pages; it opens `src/standalone.html?demo=1` |
| [`src/`](src) | The app: hosted page (`index.html`), open edition (`standalone.html`, `standalone.js`), app source (`app.jsx`) and its compiled copy (`app.js`), globe map, icons |
| [`tools/`](tools) | `build.js`, which rebuilds `src/app.js` from `src/app.jsx`; only needed after editing the source |
| [`tests/`](tests) | Automated browser checks, a fake Claude for offline runs, and a sample trip |
| [`docs/`](docs) | Case study, AI design, architecture, token report, own-AI guide, test report, AI scorecard, backlog |
| [`docs/design/`](docs/design) | Critique, design system, accessibility audit, UX copy, handoff spec, icon and logo sources |
| [`docs/research/`](docs/research) | Usability test kit, synthesis template, SUS scoring sheet |
| [`screenshots/`](screenshots) | Desktop app, desktop screens, phone screens |
| [`CHANGELOG.md`](CHANGELOG.md) | Every release, newest first |

## Credits

- Planned, specified, tested and shipped by Varun Injarapu. Built with Claude.
- Libraries: [three.js](https://threejs.org) (MIT), [React](https://react.dev) (MIT), [jsPDF](https://github.com/parallax/jsPDF) (MIT).
- Globe image (`src/earth.jpg`): NASA Blue Marble imagery, courtesy of [NASA Visible Earth](https://visibleearth.nasa.gov/collection/1484/blue-marble). NASA imagery is generally not under copyright in the United States, so this image is not covered by the project's MIT license. Use of the image does not imply NASA endorsement.
- Typefaces: Cormorant Garamond, Instrument Sans and JetBrains Mono, from Google Fonts (SIL Open Font License).

## Contributing

Ideas and bug reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Varun Injarapu
