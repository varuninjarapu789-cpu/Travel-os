# Test report (v21.5)

One full run of `tests/run_all.py` on [GitHub Actions](https://github.com/varuninjarapu789-cpu/Travel-os/actions/runs/52179721994) on December 27, 2026 (commit `3092d03`). The tests run in Chrome against a fake Claude that returns fixed answers, so results don't depend on AI luck. AI quality is measured separately by the [scorecard](../ai/SCORECARD.md).

After that run, one small change simplified how the app falls back to a flat map. The globe checks passed again (22 of 22), and the full suite runs again on every push.

## Summary

| Suite | What it covers | Result |
|---|---|---|
| Full app walk-through | Every tab, every main button, settings, sync, export, first-run guide | 120 / 120 |
| Agent, trip check, inbox, scorecard | Review-before-apply, Undo, rules, email parsing; run at desktop and phone size | 34 + 34 / 68 |
| Planning | Delete, stays per stop, dates, budget, events, PDF | 33 + 8 / 41 |
| Ways to travel | Modes per leg, choosing one, budget update, links | 23 / 23 |
| Sign-in | Gate, private data, owner-only scorecard | 8 / 8 |
| Fix batch | The 16 fixes from the review | 19 / 19 |
| Failure handling | AI busy, garbage replies, denied, hanging, storage failure | 23 / 23 |
| Usage log | Logging and export | 5 / 5 |
| Two devices | Edits on two devices at once are merged | 5 / 5 |
| Edge data | Empty, huge, odd characters, broken saved data | 16 / 16 |
| Prompt injection | Hidden instructions in emails and pages are ignored | 6 / 6 |
| Travel times | Real NYC trip, mode-aware timing | 3 / 3 |
| Changes-only agent and fun facts | New in v18 | 6 / 6 |
| Dates, guide, font | New in v20 | 18 / 18 |
| App icon and install button | New in v20.3 | 11 / 11 |
| Open edition: Claude, GPT and Gemini | New in v21 | 30 / 30 |
| Open edition demo mode | New after v21.2 | 8 / 8 |
| Scorecard fixes | New in v21.3 | 14 / 14 |
| Menus can be seen | Every top-bar menu opens fully on screen, at seven window sizes from desktop to phone | 29 / 29 |
| Booking inbox duplicates | New: exact repeats, planned-stay matches, overlaps, Cancel, Undo, AI and built-in reading | 16 / 16 |
| Demo walkthrough | New: slower morning, sample booking, Skip, Reset, no AI requests, nothing saved, phone | 20 / 20 |
| Demo at six widths | New: 375, 390, 430, 768, 1024 and 1440 pixels. Trip check can be tapped, demo controls cover nothing, both steps work, every network request recorded | 54 / 54 |
| Globe | New: labels at six widths, routes, camera, reduced motion, Earth images line up with real coordinates, flat map without 3D graphics | 22 / 22 |
| **Total** | | **565 / 565** |

Two Node tests also pass (10 of 10): `booking-reference.test.js` and `night-coverage.test.js`, run with `node --test`.

The speed test reports timings and has no pass or fail checks.

### Demo network check

The full walkthrough ran at all six widths, and every AI entry point tried was refused with an explanation. The page contacted only the site itself, Google Fonts and the script library. No AI provider was contacted, and the repository contains no API key, so the demo has no AI cost.

### Speed against v21.4

Both versions, three runs each on the same machine with no graphics card. Lower is better.

| | v21.5 usable | v21.4 usable |
|---|---|---|
| Normal laptop, fast connection | 0.6 to 0.8 s | 0.8 to 0.9 s |
| Processor 4× slower | 3.2 to 4.2 s | 3.3 to 4.1 s |
| Also on slow 3G | 4.4 to 5.2 s | 4.8 to 5.5 s |

On a real graphics card (Apple M4 Pro, live demo, 1000 × 800, December 27, 2026) one frame took 0.9 ms close up and 2.0 ms for the whole globe. Anything under 16.7 ms leaves room for 60 frames a second. Older laptops and phones haven't been timed.

### Corrections

- The v21.4 run (543 checks) passed on my test machine. The first run on GitHub Actions then found two failures it had missed: on phones, two demo labels touched when a wider font loaded. Both the layout and the test were fixed. Results for the current code are on [GitHub Actions](https://github.com/varuninjarapu789-cpu/Travel-os/actions/workflows/tests.yml).
- Reports before v21.2 said 363 checks. That was an addition error; the number was 368.
- An earlier v21.4 draft reported 455 passing. That was put together from more than one run. The published numbers are from single runs.
- Until v21.4 the test runner could count a file that stopped early as passed. It now reports it as a failure.

## Other checks

These were run on earlier versions (v16 to v20) and not repeated since, except speed and the security probe, which were run again on v21.5.

| Check | Result |
|---|---|
| Phone (390 × 844) | 8 screens, no sideways scrolling, no undersized buttons |
| Tablet (820 × 1180) | 8 screens, no sideways scrolling, no undersized buttons (fixed in v18) |
| Security probe | No script injection, all links HTTPS, calendar file can't be broken |
| Automated accessibility scan | 0 issues on the trip screen |
| Contrast by pixel | 4 flagged, all false positives of the pixel-sampling scan (see accessibility audit) |
| Focus in dialogs | Kept inside; Esc closes |
| 200% zoom | No overflow |
| Visual baseline | 10 desktop screens; only Gems & Events changed this release, as intended |
| Speed (earlier machine) | Usable in 0.9 s (fast laptop), 2.4 s (4× slower CPU), 4.3 s on slow 3G. See the v21.5 comparison above |
| Memory | 11 MB to 16 MB after switching trips 40 times (v21.5) |

Checks on my own trips are in [findings](../research/FINDINGS.md). What hasn't been tested is in [known limitations](KNOWN_LIMITATIONS.md).
