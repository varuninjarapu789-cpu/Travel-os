# Accessibility audit: Travel OS v18

**Standard:** WCAG 2.1 AA. **Date:** December 19, 2026. **Method:** automated scan (axe), pixel contrast sampling of every visible text element, keyboard walk-through, 200% zoom, phone and tablet emulation. Not yet tested with a screen reader by a real user.

## Summary

**Issues found:** 9. **Fixed:** 8. **Open:** 1 (minor).

## Findings

### Perceivable

| # | Issue | WCAG | Severity | Fix | Status |
|---|---|---|---|---|---|
| 1 | 102 text samples below 4.5:1, mostly dim gray on glass panels | 1.4.3 | 🔴 Critical | Lighter `--dim`, more opaque panels behind text over the globe | Fixed: 4 remain, all false positives of the pixel-sampling scan; see below |
| 2 | Input borders too faint to see | 1.4.11 | 🟡 Major | Border at 20% white | Fixed |
| 3 | Globe labels hard to read over bright land | 1.4.3 | 🟡 Major | Dark backing behind labels | Fixed |

The 4 remaining flags: colored dots on sample-trip chips measured as the text background (3), and one globe label caught mid-animation (1).

### Operable

| # | Issue | WCAG | Severity | Fix | Status |
|---|---|---|---|---|---|
| 4 | Focus could leave open dialogs | 2.1.2 / 2.4.3 | 🟡 Major | Shared dialog helper keeps focus inside; Esc closes | Fixed |
| 5 | Touch targets under 44 px on phone | 2.5.5 | 🟡 Major | 44 px on coarse pointers | Fixed |
| 6 | Trip check and top-bar buttons under 44 px on tablet | 2.5.5 | 🟢 Minor | Same rule applied | Fixed v18 |
| 7 | One segment of the passport date field has no focus ring in Chrome | 2.4.7 | 🟢 Minor | Browser-drawn control; to review | Open |

### Understandable

| # | Issue | WCAG | Severity | Fix | Status |
|---|---|---|---|---|---|
| 8 | Error messages sometimes showed raw technical text | 3.3.1 | 🟡 Major | Every error says what happened and what to do | Fixed |

### Robust

| # | Issue | WCAG | Severity | Fix | Status |
|---|---|---|---|---|---|
| 9 | Toggle chips didn't announce on/off | 4.1.2 | 🟢 Minor | `aria-pressed` on every toggle | Fixed |

## Contrast check (key pairs)

| Element | Foreground | Background | Ratio | Required | Pass |
|---|---|---|---|---|---|
| Body text | #ECE6DC | #090B10 | 15.9:1 | 4.5:1 | ✅ |
| Hint text | #868C99 | panel #0A0C12 at 90% | 5.8:1 | 4.5:1 | ✅ |
| Gold button text | #1C1209 | #E5A96D | 9.0:1 | 4.5:1 | ✅ |
| Error text | #F8B1A9 | #090B10 | 11.1:1 | 4.5:1 | ✅ |

## Keyboard

| Element | Tab | Enter / Space | Esc | Other |
|---|---|---|---|---|
| Tabs | In order | Opens tab | None | Number keys 1 to 5 switch tabs |
| Agent panel | In order | Sends message | Closes | Cmd/Ctrl + K opens the agent |
| Dialogs | Stays inside | Activates | Closes | |
| Days | | | | Left and right arrows move between days |
| Anywhere | | | | Cmd/Ctrl + Z undo, ? shows all shortcuts |

## Other checks

- 200% zoom: no sideways scrolling.
- Reduced motion: honoured.
- Unlabelled inputs: none.

## Priority fixes left

1. Screen-reader test with a real VoiceOver user (part of the usability kit).
2. Focus ring on the browser's date field segments.
