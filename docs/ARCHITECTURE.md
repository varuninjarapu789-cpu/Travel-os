# What runs where

Travel OS has no servers of its own. Everything runs inside Claude, on the traveller's own account.

```
Traveller's computer                Claude (on the traveller's account)
┌──────────────────────────┐        ┌───────────────────────────────┐
│ Travel OS                │  asks  │ AI: trip building, agent,     │
│ (in Claude, or installed │ ─────► │ searches, extraction          │
│  as a desktop app)       │ ◄───── │                               │
│                          │ answers│ Private storage: trips and    │
│ Globe, itinerary, budget │ ─────► │ settings, one space per person│
│ Trip check rules         │ ◄───── │                               │
└──────────────────────────┘        └───────────────────────────────┘
```

| Part | Where it lives | Who can see it |
|---|---|---|
| The app | A Claude artifact, also installable as a desktop app | Only people the owner invites by email |
| Trips and settings | Claude's private storage, one space per person | Only that person |
| AI requests | Claude, on the viewer's own account | Only that person |
| Trip check rules | Inside the app; no AI involved | Only that person |
| Booking and fare links | Open the airline, rail, hotel or search site in the browser | The traveller chooses |

## The open edition

The same app can run outside Claude. A single swap point in `src/standalone.js` sends AI requests to Claude, GPT or Gemini on the traveller's own key, and saves trips in the browser. The hosted edition never loads it.

## What this means

- **No API keys** anywhere, so there is nothing to leak.
- **No cost to the owner** when others use it; each person's AI use counts against their own Claude plan, and a free plan works.
- **Two devices stay in step:** edits on a laptop and a phone are merged day by day rather than overwritten.
- **No Claude account, no access:** people without one see the sign-in screen only.

## Files in this repository

| Folder | What's inside |
|---|---|
| `src/` | The app: the page and its styles, the app itself, the globe map, icons and preview picture |
| `docs/` | Case study, release notes, test report, backlog, AI design, token report, this page |
| `docs/design/` | Design critique, design system, accessibility audit, UX copy review, handoff spec, icon sources |
| `docs/research/` | Usability test kit, research synthesis template, SUS scoring sheet |
| `screenshots/` | Desktop app, desktop screens and phone screens |
| `tests/` | The automated browser checks and a sample trip |
