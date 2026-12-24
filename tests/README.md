# Travel OS checks

These checks open Travel OS in a real Chrome browser and click through it the way a traveler would. They talk to a fake Claude (`fake_claude.js`) that gives fixed answers, so results don't depend on AI luck and nothing is sent anywhere. AI quality is measured separately, by the scorecard inside the app.

## What each file covers

| File | What it checks |
|---|---|
| `test_full_walkthrough.py` | Every tab and main button, settings, sync, export, first-run guide |
| `test_agent_trip_check_inbox.py` | Agent changes shown for review before they apply, Undo, Trip check, booking inbox, scorecard |
| `test_planning.py`, `test_planning_extra.py` | Dates, stays per stop, budget, events, PDF |
| `test_ways_to_travel.py` | Flight, train, bus, ferry and car options per leg |
| `test_sign_in_privacy.py` | Sign-in screen, private data, owner-only scorecard |
| `test_review_fixes.py` | The 16 fixes from the security and usability review |
| `test_failure_handling.py` | AI busy, broken replies, refused requests, storage failures |
| `test_usage_log.py` | AI usage log and export |
| `test_two_devices.py` | Edits on two devices at once are merged, not lost |
| `test_edge_data.py` | Empty, huge, unusual and damaged trip data |
| `test_prompt_injection.py` | Hidden instructions in pasted emails and pages are ignored |
| `test_speed.py` | Time until the app is usable, memory over many trip switches |
| `test_travel_times.py` | Trip check flags journeys that can't fit the time allowed |
| `test_agent_changes_fun_facts.py` | Agent replies with changed days only; fun facts with sources |
| `test_dates_guide_font.py` | Flexible and exact dates, first-run guide, readable font |
| `test_app_icon_install.py` | Desktop app icon in light and dark, Install as app |
| `test_open_edition.py` | Open edition on Claude, GPT and Gemini: settings, key handling, web search, answers read, trips saved |
| `test_booking_dedupe.py` | Booking inbox never double-counts: exact duplicates are skipped, a matching planned stay gets the confirmation, overlaps and second confirmations are flagged and start unticked, adjacent stays are fine, Cancel and Undo work, and AI reading uses the same review |
| `test_demo_widths.py` | The whole demo walkthrough at 375, 390, 430, 768, 1024 and 1440 pixels wide: Trip check can be tapped, demo controls never cover the plan or each other, and the demo contacts nothing but this site, the font service and the script library |
| `test_demo_walkthrough.py` | The keyless Kyoto demo walkthrough: slower-morning review with Discard, Apply and Undo; the sample booking from Where to Stay; Skip and Reset; no AI requests; nothing saved; phone layout; no walkthrough outside the demo |
| `booking-reference.test.js`, `night-coverage.test.js` | Node tests (run with `node --test`, not `run_all.py`): booking references and distinct-night counting |
| `test_menus_visible.py` | Every top-bar menu can actually be seen when opened, and stays on screen, at seven window sizes. It checks what is drawn at points inside the menu, because a menu that is cut off or covered still counts as "visible" to the test tool |
| `test_scorecard_fixes.py` | v21.3 fixes from the AI scorecard: no overlapping times in sample trips, every night has a stay, free time on middle days, day swaps done by the app, the agent's wrong-day and trip-length guard, and avoiding long drives |
| `test_demo_mode.py` | Open edition demo (`?demo=1`): starts on a sample trip with no key, no dialogs, AI actions explain how to add a key and send nothing |
| `check_phone_tablet.py` | Phone and tablet layouts: no sideways scrolling, 44 px touch targets |
| `check_security_accessibility.py` | Script injection, link safety, automated accessibility scan, keyboard focus |
| `check_contrast.py` | Text contrast measured on screen, pixel by pixel |
| `check_ai_slop.py` | Filler wording and generic design patterns |
| `check_visual_baseline.py` | Screens compared with saved pictures to catch unintended changes |

`fixtures/sample_trip_bus_timing.json` is a sample New York trip with a deliberately impossible bus journey.

## Running them

1. Install Python 3, Playwright for Python and Chrome, and run `npm install three@0.128.0 react@18.2.0 react-dom@18.2.0 jspdf@2.5.1` inside this folder.
2. Serve the `src` folder on port 8765, for example `python3 -m http.server 8765` from inside `src`.
3. Run `python3 run_all.py`.
4. Run the two Node tests with `node --test booking-reference.test.js night-coverage.test.js` from this folder. They load `../src/app.js` directly and need the same React packages from step 1.

Settings such as the Chrome location can be changed in `_env.py` or with the environment variables it lists. Screenshots go to `tests/output`. For the visual check, run `python3 check_visual_baseline.py save` once to make the baseline, then `compare` after changes.
