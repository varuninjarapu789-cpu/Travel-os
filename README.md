<p align="center">
  <img src="docs/design/app-icon.png" width="112" alt="Travel OS app icon">
</p>

<h1 align="center">Travel OS</h1>

<p align="center">
  A desktop travel planner with a 3D globe and an AI travel agent you stay in control of.<br>
  Planned, tested and shipped by a non-technical project manager, built with Claude.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/release-v21.2-E5A96D?style=flat-square" alt="Release v21.2">
  <img src="https://img.shields.io/badge/checks-363%20passing-34D399?style=flat-square" alt="363 checks passing">
  <img src="https://img.shields.io/badge/AI-Claude%20%7C%20GPT%20%7C%20Gemini-8B909B?style=flat-square" alt="Works with Claude, GPT and Gemini">
  <img src="https://img.shields.io/badge/license-MIT-8B909B?style=flat-square" alt="MIT licence">
</p>

<p align="center">
  <a href="docs/CASE_STUDY.md">Case study</a> ·
  <a href="docs/AI_DESIGN.md">How the AI works</a> ·
  <a href="docs/TEST_REPORT.md">Test report</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="docs/RUN_WITH_YOUR_OWN_AI.md">Run with your own AI</a>
</p>

<p align="center">
  <a href="#what-it-does">What it does</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#why-i-built-it">Why I built it</a> ·
  <a href="#how-it-was-run">How it was run</a> ·
  <a href="#numbers">Numbers</a> ·
  <a href="#privacy-and-safety">Privacy and safety</a> ·
  <a href="#repository">Repository</a>
</p>

![Travel OS as a desktop app](screenshots/desktop-app.png)

## What it does

Enter where you're leaving from, rough dates, a budget and a vibe. Travel OS drafts a day-by-day trip, finds stays, fares and events, checks the plan for problems, and lets an AI travel agent make changes. You see every change before it's applied.

| Area | What the traveller gets |
|---|---|
| Plan | A day-by-day itinerary from a short form, with flexible or exact dates, round trip or one way, and a budget |
| Where to stay | One stay per stop, with check-in and check-out dates |
| Gems & events | Events on your exact dates, local picks, and fun facts, each linked to the page that confirms it |
| Transport | Flight, train, bus, ferry and car options per leg, with rough time and cost |
| Budget & visa | A running budget, entry rules for your passport and residence, live USD, EUR and INR rates |
| Trip check | About 15 rules that flag overlaps, impossible travel times, nights without a stay, over-budget plans and passport issues |
| AI travel agent | Changes in plain words, shown as a list you approve; Undo is always there |
| Booking inbox | Paste a confirmation email and the flight or hotel is added |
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

| Edition | How to use it |
|---|---|
| Hosted | Ask the owner for an email invite, sign in with your Claude account (a free plan works), and optionally install it as a desktop app from the Claude desktop app. |
| Open | Download this repository, start a small local web server in `src`, open `standalone.html`, then choose Claude, GPT or Gemini and paste your own API key. Step by step: [Run with your own AI](docs/RUN_WITH_YOUR_OWN_AI.md). |

## Why I built it

I run operations and AI data delivery programs for large technology and healthcare clients. I built Travel OS with Claude to see how far a non-engineer could take a real product, running it the way I run client programs: written requirements, versioned releases, test plans, defect triage and honest metrics. The result: 21 releases and 363 automated checks.

## How it was run

| Practice | In this project |
|---|---|
| Releases | 20 versions, each with scope, testing and release notes ([CHANGELOG.md](CHANGELOG.md)) |
| Testing | 363 automated checks in a real browser, on desktop, tablet and phone sizes ([tests](tests/README.md)) |
| Real-world checks | A fact check and a full diagnosis of my own trips, which led to the fixes in v16, v17 and v19 |
| Design reviews | Accessibility audit, design system cleanup, UX copy review, design critique, handoff spec ([design](docs/design)) |
| AI quality | A 30-case scorecard, a usage log, and a token report per trip ([AI design](docs/AI_DESIGN.md), [tokens](docs/TOKEN_REPORT.md)) |
| Research | A 5-person usability test kit with SUS survey, ready to run ([research](docs/research)) |

## Numbers

| Measure | Result |
|---|---|
| Automated checks passing | 363 of 363 |
| Time until usable | 0.9 s on a fast laptop, 2.4 s on a slow one |
| Text contrast failures | 102 → 4, and those 4 are measuring errors |
| AI scorecard | 47% of strict cases passed at v10; being rerun |
| Typical trip | About 23,000 tokens and 18 AI requests to plan and refine |
| Usability test | Planned with 5 people; not yet run |

## Privacy and safety

- Each person signs in with their own Claude account; trips are stored privately per person.
- No API keys exist anywhere in the app, and AI use counts against the viewer's own Claude plan.
- Every AI request carries a guard against instructions hidden in pasted emails or web pages.
- Events and facts without a confirming source are dropped.

![What runs where](docs/design/architecture.svg)

More in [ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Repository

| Folder | What's inside |
|---|---|
| [`src/`](src) | The app: page and styles, app source, globe map, icons |
| [`docs/`](docs) | Case study, AI design, architecture, token report, own-AI guide, test report, backlog |
| [`CHANGELOG.md`](CHANGELOG.md) | Every release, newest first |
| [`docs/design/`](docs/design) | Critique, design system, accessibility audit, UX copy, handoff spec, icon and logo sources |
| [`docs/research/`](docs/research) | Usability test kit, synthesis template, SUS scoring sheet |
| [`screenshots/`](screenshots) | Desktop app, desktop screens, phone screens |
| [`tests/`](tests) | Automated browser checks and a sample trip |

## Credits

- Planned, specified, tested and shipped by Varun Injarapu. Built with Claude.
- Libraries: [three.js](https://threejs.org) (MIT), [React](https://react.dev) (MIT), [jsPDF](https://github.com/parallax/jsPDF) (MIT).
- Typefaces: Cormorant Garamond, Instrument Sans and JetBrains Mono, from Google Fonts (SIL Open Font License).

## Contributing

Ideas and bug reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Varun Injarapu
