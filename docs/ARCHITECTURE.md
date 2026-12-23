# What runs where

Travel OS started as a Claude artifact. The same planner also runs in a browser as an open-source app. Both editions run Trip check locally. Neither requires a Travel OS backend.

| | Hosted edition | Open edition |
|---|---|---|
| Access | Invitation and a Claude account | [Public Kyoto demo](https://varuninjarapu789-cpu.github.io/Travel-os/) or a local web server |
| Where it runs | Inside Claude, including its desktop app | In the browser |
| AI requests | Use the signed-in traveler’s Claude account | Use the traveler’s own Claude, GPT or Gemini API key |
| Where trips are saved | Private Claude storage with sync across devices | Local browser storage on this device |
| Costs | Count toward the traveler’s Claude plan | The selected provider bills API use |

## Open edition

The [sample trip](https://varuninjarapu789-cpu.github.io/Travel-os/) opens without a key. Explore the itinerary and run Trip check before deciding whether to connect an AI provider. [Set up your own AI](RUN_WITH_YOUR_OWN_AI.md) to generate a new itinerary or ask for edits.

The browser loads `src/standalone.html` and `src/standalone.js`. The latter handles provider requests and storage. The browser stores your key and sends it to the provider you choose. Use a trusted device. Export a copy of your itinerary before clearing browser data.

## Hosted edition

The Claude artifact uses `src/index.html` and the Claude account of each invited traveler. It does not load `standalone.js` or ask for a separate API key. The following diagram describes the hosted edition.

![Hosted edition architecture](design/architecture.svg)

## Files in this repository

| Folder | What's inside |
|---|---|
| `src/` | The app: the page and its styles, the app itself, the globe map, icons and preview picture |
| `docs/` | Case study, release notes, test report, backlog, AI design, token report, this page |
| `docs/design/` | Design critique, design system, accessibility audit, UX copy review, handoff spec, icon sources |
| `docs/research/` | Usability test kit, research synthesis template, SUS scoring sheet |
| `screenshots/` | Desktop app, desktop screens and phone screens |
| `tests/` | The automated browser checks and a sample trip |
