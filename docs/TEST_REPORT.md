# Test report (v21.3)

Run on December 22, 2026, with `tests/run_all.py`. All tests run in a real browser against a fake Claude that returns fixed answers, so results don't depend on AI luck. AI quality is measured separately by the scorecard.

## Summary

| Suite | What it covers | Result |
|---|---|---|
| Full app walk-through | Every tab, every main button, settings, sync, export, first-run guide | 120 / 120 |
| Agent, trip check, inbox, scorecard | Review-before-apply, Undo, rules, email parsing | 34 / 34 |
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
| **Total** | | **455 / 455** |

Two Node tests also pass (10 of 10): `booking-reference.test.js` and `night-coverage.test.js`, run with `node --test`.

Earlier versions of this report gave a total of 363; that was an addition error. The suite had 368 checks before demo mode and had 376 with it; v21.3 adds 14 for the scorecard fixes, for 390, the menu check adds 29, for 419, and the launch update adds 36, for 455, all run with `tests/run_all.py`. The speed test reports timings and has no pass/fail checks.

## Other checks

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
| Speed | Usable in 0.9 s (fast laptop), 2.4 s (4× slower CPU), 4.3 s on slow 3G |
| Memory | 11 MB to 15 MB after switching trips 40 times |

## Real-world fact check

I checked four events the app suggested for my own New York trip. One was confirmed, one was probably last year's date, and two couldn't be found. Since v16 every event needs a source page for the exact date, and since v18 fun facts need one too.

## Real-trip diagnosis (v19)

Running Trip check on my five real trips found five bugs: domestic US trips marked "Visa required", a false travel-time alarm on a 90-minute train, eleven rain warnings for ordinary showers, hotels named in the plan but missing from Where to Stay, and a finished trip still being checked. All five were fixed in v19.

## Known limits

- The AI quality scorecard is run separately against the real AI: 47% at v10, 63% at v21.2, 90% at v21.3. See [SCORECARD.md](SCORECARD.md).
- Not yet tested by people other than me. The usability kit is ready.
- Not yet tested on a real phone, only an emulated one.
