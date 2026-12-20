# Handoff spec: trip screen (Itinerary, Gems & Events, agent review)

## Overview

The trip screen is where travellers spend most of their time. The left side holds the trip header, tabs and content; the globe fills the rest and follows the selected day. The AI travel agent opens as a panel and proposes changes for review. This spec covers what a developer needs to rebuild or extend it.

## Layout

| Region | Desktop (> 1100 px) | Notes |
|---|---|---|
| Top bar | Full width, 54 px tall | Trip switcher, New Trip, Save, Export, sync status, home airport, currency |
| Left column | About 55% of the width (790 px at 1440), scrolls | Trip header, status bar, tabs, tab content |
| Globe | Remaining width, fixed | Route arcs, stop pins, labels; zoom controls bottom right |
| Agent panel | Docked at the bottom of the globe area, full globe width | Opens from its header bar; chat, steps, proposal list |
| Trip check button | Floating, bottom left of globe | Shows count ("Trip check: 3 to fix") |

## Tokens used

| Token | Value | Use |
|---|---|---|
| `--bg` | #090B10 | Page |
| `--ink` / `--ink2` / `--mute` | #ECE6DC / #CFC9BE / #8B909B | Text levels |
| `--gold` | #E5A96D | Active tab, primary button, day headers in events |
| `--on-gold` | #1C1209 | Text on gold |
| `--em`, `--amber`, `--red` | #34D399, #F6C67F, #F2766B | Booked / warning / problem |
| Radius large | 18 px | Sections (`.glass`) |
| Radius medium | 14 px | Day cards, event rows |
| Radius small | 10 px | Chips, buttons |
| Serif | Cormorant Garamond 18 to 36 px | Titles, day and place names |
| Sans | Instrument Sans 11 to 16 px, tabular figures | Body, labels, times, money |

## Components

| Component | Variant | Inputs | Notes |
|---|---|---|---|
| Day card `.dc` | collapsed, open (`.on`) | day, blocks, weather, events | Only one open at a time; opening flies the globe to that stop |
| Time block | transit, explore, food, buffer | start, end, kind, text | Transit blocks show the mode icon |
| Event row | with or without source | name, where, time, url, category | "Add to Day n" finds the first free 2-hour slot |
| Fun facts | empty, loaded | places (max 6), facts (2 each), url | With live search, facts without a source are dropped |
| Proposal | per change group | before, after, risky | Risky groups (stays, flights, deleted days) start unticked |
| Toast | info, undo | text, action | `role="status"`, read out politely |

## States and interactions

| Element | State | Behaviour |
|---|---|---|
| Primary button | Busy | Label becomes "Searching 12s" with a running timer; disabled |
| Primary button | Disabled | 50% opacity, no pointer |
| Any AI action | Fails | Inline message in the section, `role="alert"`, says what to try |
| Any AI action | Not available | Explains that Claude isn't available in this view; links still work |
| Agent reply | Changes only | Reply holds only the changed days; the app merges them into the trip before showing the proposal |
| Agent reply | Question only | Answer shown, no proposal |
| Apply | Clicked | Ticked changes applied in one step; Undo restores the trip |
| Event "Add to Day n" | Clicked | Adds at first free slot; label becomes "Day 2, 14:00" or notes an overlap |
| Day header in events | Clicked | Opens that day in Itinerary |

## Responsive behaviour

| Breakpoint | Changes |
|---|---|
| > 1100 px | Default layout |
| 720 to 1100 px | Left column narrows; globe shrinks; agent panel overlays content |
| ≤ 600 px (phone) | Globe becomes a header band; top-bar items move into a More menu; tabs scroll sideways; Trip check sits in the header |
| Touch (coarse pointer) | All tappable items at least 44 × 44 px |

## Edge cases

- **Empty trip section:** each tab has an empty state telling the traveller what to do ("Use Stay Finder above, or add a stay you've booked").
- **Long names:** place names wrap; trip titles wrap to two lines on phone.
- **Airport stops:** hidden as an event's city on travel days.
- **Slow AI:** timers show progress; requests time out after 45 to 150 s depending on the task, with a retry message.
- **Odd characters:** names in any script are kept in PDF and calendar exports.
- **Two devices:** edits are merged per day on save, focus and every 45 s.
- **Saved data damaged:** trip is repaired on load; unreadable parts are dropped.

## Motion

| Element | Trigger | Animation | Duration | Easing |
|---|---|---|---|---|
| Globe | Day or stop selected | Rotates and zooms to stop | About 1 to 2.6 s | Ease in-out |
| Day cards | Tab opens | Rise in, staggered 50 ms per card | 600 ms | `--ease` |
| Day card | Selected | Border colour change | 300 ms | `--ease` |
| Toast | Show / hide | Fade and rise | 500 ms | `--ease` |
| All | Reduced motion set | Off; globe jumps directly | 0 | |

## Accessibility notes

- Focus order: top bar, trip header, tabs, tab content, Trip check, agent.
- Tabs use `role="tab"`; toggles use `aria-pressed`; errors use `role="alert"`.
- Dialogs keep focus inside and close on Esc.
- Keyboard: 1 to 5 switch tabs, left and right arrows change day, Cmd/Ctrl + K opens the agent, Cmd/Ctrl + Z undoes, ? lists shortcuts.
- Status colours always have words alongside.
