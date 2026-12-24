# Design system

Travel OS uses a small set of named values (tokens) so that colors, text sizes and corners stay consistent.

## Audit (before and after v18)

| Category | Before | After | Notes |
|---|---|---|---|
| Hard-coded colors | 71 unique | 50 unique | Remaining values are mostly translucent overlays on glass panels |
| Token uses | 416 | 519 | 102 color values moved onto tokens |
| Font sizes | 28 unique | 12 | Snapped to the type scale below (106 changes) |
| Corner radii | 22 unique | 17 | Common values snapped to 10 / 14 / 18 (44 changes) |
| Decorative gradients | 64 | 38 fills | See the [backlog](../product/PRIORITIZATION.md) |
| `!important` | 12 | 14 | Two added for phone and contrast fixes |

## Color tokens

| Token | Value | Use |
|---|---|---|
| `--bg` | #090B10 | Page background (night sky) |
| `--ink` | #ECE6DC | Main text |
| `--ink2` | #CFC9BE | Secondary text |
| `--ink3` | #ACA79E | Tertiary text |
| `--mute` | #8B909B | Hints and metadata |
| `--dim` | #868C99 | Least important text; still 4.5:1 on panels |
| `--gold` | #E5A96D | Primary actions, active tab, highlights |
| `--on-gold` | #1C1209 | Text on gold buttons |
| `--gold-soft` | #F6D7B5 | Headlines |
| `--em` / `--em-ink` | #34D399 / #9CEBC9 | Success, "booked", within budget |
| `--amber` | #F6C67F | Warnings |
| `--red` / `--red-ink` | #F2766B / #F8B1A9 | Errors, over budget, delete |
| `--line` | rgba(255,255,255,.07) | Dividers |

## Type

| Role | Family | Sizes |
|---|---|---|
| Headlines, trip and place names, buttons in tabs | Cormorant Garamond (serif) | 18, 20, 22, 24, 28, 32, 36 |
| Body and labels | Instrument Sans (tabular figures) | 11, 12, 13, 14, 16 |
| Code-like details (shortcuts, codes) | JetBrains Mono | 11, 12, 13 |

Scale: 11, 12, 13, 14, 16, 18, 20, 22, 24, 28, 32, 36.

## Shape and motion

| Token | Value | Use |
|---|---|---|
| Radius small | 10 px | Chips, inputs, small buttons |
| Radius medium | 14 px | Cards, list rows |
| Radius large | 18 px | Panels and sections |
| `--ease` | cubic-bezier(.2,.8,.2,1) | All transitions |
| Durations | 200 ms (color), 250 to 350 ms (movement), 500 ms (panels) | |
| Reduced motion | Respected; animations off | |

## Core components

| Component | Variants | States |
|---|---|---|
| Button `.btn` | default, `gold` (primary, one per view), `sm`, danger | hover, focus ring, disabled, busy ("Searching 12s") |
| Chip `.tchip` | toggle | on (`aria-pressed`), focus |
| Glass panel `.glass` | section, overlay | none |
| Input `.inp` | text, date, number | focus, error (red border and message) |
| Toast | info, undo | hides after about 5 s (9 s when it has an Undo button) |
| Dialog (`useModal`) | settings, onboarding, trip check, shortcuts | focus kept inside, Esc closes |
| Proposal list | per change | ticked, unticked (risky changes start unticked) |

## Rules

- One gold primary button per view.
- Status colors (green, amber, red) always come with words, never color alone.
- No photos; places are shown on the globe and route map.
