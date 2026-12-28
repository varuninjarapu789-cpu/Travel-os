<div align="center">

<img src="docs/design/app-icon.png" width="104" alt="Travel OS app icon">

# Travel OS

### Planned by AI. Approved by you.

A trip planner that drafts your days, checks them for mistakes and lets you approve every AI change.

<a href="https://varuninjarapu789-cpu.github.io/Travel-os/"><img src="https://img.shields.io/badge/Try_the_interactive_demo-E5A96D?style=for-the-badge" height="42" alt="Try the interactive demo"></a>

Free. No key, no sign-up, nothing saved.

<a href="https://varuninjarapu789-cpu.github.io/Travel-os/watch.html"><img src="screenshots/film-preview.jpg" width="860" alt="Watch the 40-second launch film"></a>

<a href="https://varuninjarapu789-cpu.github.io/Travel-os/watch.html"><b>▶ Watch the launch film</b></a> (40 seconds, captioned). A fictional story, not a customer testimonial.

<!-- Inline player: edit this file on GitHub, drag in the .mp4 (under 10 MB), and replace the preview image above with the link GitHub creates. -->

<a href="https://github.com/varuninjarapu789-cpu/Travel-os/releases/tag/v21.6"><img src="https://img.shields.io/badge/release-v21.6-E5A96D?style=flat-square" alt="Release v21.6"></a>
<a href="docs/testing/TEST_REPORT.md"><img src="https://img.shields.io/badge/checks-579%20passing-34D399?style=flat-square" alt="579 checks passing"></a>
<a href="docs/engineering/SETUP.md"><img src="https://img.shields.io/badge/AI-Claude%20%7C%20GPT%20%7C%20Gemini-8B909B?style=flat-square" alt="Works with Claude, GPT and Gemini"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8B909B?style=flat-square" alt="MIT license"></a>

</div>

| Explore the product | Explore the product journey | Explore the technology |
|---|---|---|
| [Interactive demo](https://varuninjarapu789-cpu.github.io/Travel-os/) | [Case study](docs/case-study/CASE_STUDY.md) | [Architecture](docs/engineering/ARCHITECTURE.md) |
| [Launch film](https://varuninjarapu789-cpu.github.io/Travel-os/watch.html) | [Product requirements](docs/product/PRD.md) | [AI design](docs/ai/AI_DESIGN.md) and [guardrails](docs/ai/GUARDRAILS.md) |
| [Key features](#key-features) | [Roadmap](docs/product/ROADMAP.md) and [decisions](docs/product/DECISION_LOG.md) | [Testing](docs/testing/TEST_STRATEGY.md) |
| [Walkthrough](#try-the-walkthrough) | [Research plan](docs/research/RESEARCH_PLAN.md) | [Setup](docs/engineering/SETUP.md) |

## The problem

Planning a trip is spread across flights, hotels, maps, events, entry rules and a budget sheet. AI can draft an itinerary in seconds, but the draft may overlap, miss a hotel night or include an event that doesn't exist. Finding those mistakes is left to you.

## The solution

Travel OS keeps the plan in one place and splits the work three ways:

1. **AI drafts** the days and suggests changes.
2. **Fixed rules check** times, nights, budget, travel and passport details, with no AI involved.
3. **You decide.** Nothing changes until you apply it, and you can undo it.

## Key features

<table>
  <tr>
    <td width="50%"><img src="screenshots/agent-review.jpg" alt="Proposed changes waiting for approval"></td>
    <td width="50%"><img src="screenshots/trip-check.jpg" alt="Trip check showing that Day 2 is packed"></td>
  </tr>
  <tr>
    <td><b>Review every AI change.</b> Edits are grouped by day and category, with the old and new times side by side.</td>
    <td><b>Trip check.</b> About 15 rules flag packed days, missing nights, budget and passport issues.</td>
  </tr>
  <tr>
    <td><img src="screenshots/booking-inbox.jpg" alt="Booking inbox matching a confirmation to a planned stay"></td>
    <td><img src="screenshots/desktop-app.jpg" alt="Itinerary beside a 3D globe"></td>
  </tr>
  <tr>
    <td><b>Booking inbox.</b> Paste a confirmation you already have. Repeats are skipped and a planned stay becomes booked.</td>
    <td><b>Day-by-day plan on a globe.</b> Stays, gems and events, transport, budget and entry rules in one trip.</td>
  </tr>
</table>

<details>
<summary><b>More screens:</b> ways to travel, budget and entry rules, trip comparison</summary>
<br>
<img src="screenshots/ways-to-travel.jpg" alt="Every leg of the trip, ready to compare">
<img src="screenshots/budget-visa.jpg" alt="Running budget and entry rules">
<img src="screenshots/compare.jpg" alt="Trips compared side by side">
</details>

Trips can also be exported as a PDF or a calendar file.

Travel OS doesn't take payment or make reservations. Check prices and entry rules with official sources before you book.

## Try the walkthrough

The [demo](https://varuninjarapu789-cpu.github.io/Travel-os/) opens a Kyoto trip and follows the story in the film.

1. **Try a slower morning.** Day 2 starts at 6:30. Review a sample suggestion to start at 10:00, then apply it, discard it or undo it.
2. **Try a sample booking.** Read a made-up hotel confirmation and watch the planned stay become booked.

<p align="center"><img src="screenshots/phone-walkthrough.jpg" width="760" alt="The walkthrough on a phone: sample trip, proposed change and booked stay"></p>

The demo is simulated: the suggestion is a labeled sample, and no AI provider is contacted. It shows how review works, not how good live AI answers are.

## Why I built Travel OS

I work in project management, leading AI, data and research initiatives. My interest in product management led me to build Travel OS as an independent exploration of what it takes to bring an AI-powered product from an initial idea to a working release.

Using Claude as my development partner, I took ownership of product direction, requirements, feature prioritization, user experience, AI evaluation, quality assurance and release planning. Claude wrote the code and automated tests, and drafted documents that I reviewed.

This repository documents the product, the decisions behind it, the mistakes I encountered and what I learned along the way. Start with the **[case study](docs/case-study/CASE_STUDY.md)**.

## How it evolved

| Phase | What changed | Why |
|---|---|---|
| v1 to v8 | Globe, itinerary and budget, then worldwide trips | Explore the idea |
| v9 to v13 | Review before applying, Trip check, Booking inbox, scorecard | Control and checking turned out to be the real value |
| v14 to v19 | Sources, travel-time check, two-device merge, accessibility | My own trips exposed errors |
| v20 to v21.3 | Claude, GPT or Gemini, public demo, scorecard fixes | Let more people try it, and measure the AI |
| v21.4 | Keyless walkthrough, duplicate-safe bookings, phone fixes, launch film | Make it easy to understand and try |
| v21.5 | New Earth, routes and camera, chosen from [three designs](docs/design/globe/README.md) | Show clearly where a trip goes, and make the place feel real |
| v21.6 | One card for nearby stops, routes that fade at the horizon, a walkthrough that folds away ([case study](docs/case-study/GLOBE_REDESIGN.md)) | Fix what a review of v21.5 found |

Three decisions shaped it most: [AI proposes and the traveler applies, code handles what must always be true, and the public demo is simulated](docs/product/DECISION_LOG.md). See **[the full version history with screenshots and measurements](docs/case-study/VERSION_HISTORY.md)**, [product evolution](docs/case-study/PRODUCT_EVOLUTION.md) and [lessons learned](docs/case-study/LESSONS_LEARNED.md).

## What's been verified

| Measure | Result |
|---|---|
| Automated checks | 579 of 579 in one run, in Chrome at desktop, tablet and phone sizes ([report](docs/testing/TEST_REPORT.md)) |
| AI scorecard | 47% (v10) → 63% (v21.2) → **90% (v21.3)** of 30 strict cases, one run each, with Claude. Not repeated since v21.3 ([details](docs/ai/SCORECARD.md)) |
| Time until usable | 0.9 s on a fast laptop, 2.4 s with the processor slowed 4× |
| Demo AI requests | 0, checked at six screen widths |

**Not verified yet:** usability with real users, phones other than one iPhone, Safari on a computer, Firefox, and live GPT or Gemini. See [known limitations](docs/testing/KNOWN_LIMITATIONS.md) and [success metrics](docs/product/SUCCESS_METRICS.md).

## Two editions

| | Hosted Claude edition | Open-source edition |
|---|---|---|
| Access | By invitation, with a Claude account | Anyone |
| AI | Your own Claude plan | Your own Claude, GPT or Gemini API key, billed by the provider |
| Trips | Saved privately and synced across your devices | Saved in your browser |
| Installs as a desktop app | Yes | No |

I never see your trips or keys. More in [architecture](docs/engineering/ARCHITECTURE.md) and [security](SECURITY.md).

## Quick start

Just looking? The [demo](https://varuninjarapu789-cpu.github.io/Travel-os/) needs no setup. To run your own copy, there's nothing to install or build. Download this repository, then:

```sh
cd src
python3 -m http.server 8000
```

Open `http://localhost:8000/standalone.html` and add your API key, or add `?demo=1` to explore without one. Step by step: [setup guide](docs/engineering/SETUP.md).

## Roadmap

| Milestone | Focus |
|---|---|
| **v22.0** | Usability sessions, fixes from what they show, repeat AI scorecards |

Plans, not commitments. See the [roadmap](docs/product/ROADMAP.md) and [prioritized backlog](docs/product/PRIORITIZATION.md).

## Repository

| Folder | What's inside |
|---|---|
| [`docs/product`](docs/product) | Vision, requirements, personas, roadmap, priorities, metrics, decisions |
| [`docs/case-study`](docs/case-study) | Case study, [globe redesign](docs/case-study/GLOBE_REDESIGN.md), evolution, lessons |
| [`docs/design`](docs/design) | Design system, flows, accessibility, brand, UX copy, critique, handoff spec |
| [`docs/research`](docs/research) | Research plan, test kit, findings so far |
| [`docs/ai`](docs/ai) | AI design, guardrails, scorecard, token use |
| [`docs/engineering`](docs/engineering) | Architecture, setup, technical decisions |
| [`docs/testing`](docs/testing) | Strategy, report, known limitations |
| [`docs/launch`](docs/launch) | Launch plan and film |
| [`src`](src), [`tests`](tests), [`tools`](tools) | The app, its automated checks, and the build and link-check scripts |
| [`index.html`](index.html) | Entry point for the live demo |

## About the creator

**Varun Injarapu** is a project manager in Boston moving toward product management. See more at [varuninjarapu.com](https://varuninjarapu.com/) or connect on [LinkedIn](https://www.linkedin.com/in/varun-injarapu/).

Feedback is welcome through [issues](https://github.com/varuninjarapu789-cpu/Travel-os/issues). See [CONTRIBUTING.md](CONTRIBUTING.md), or [SECURITY.md](SECURITY.md) for private reports.

## Credits and license

Built with Claude. Uses [three.js](https://threejs.org), [React](https://react.dev) and [jsPDF](https://github.com/parallax/jsPDF) (MIT), and Cormorant Garamond, Instrument Sans and JetBrains Mono (SIL Open Font License).

Globe: made with [Natural Earth](https://www.naturalearthdata.com/), public-domain map data. The launch film shows the earlier globe, which used NASA Blue Marble imagery.

[MIT](LICENSE) © 2026 Varun Injarapu
