# Case study: redesigning the globe

**What:** the globe in Travel OS, redesigned in v21.5 and polished in v21.6 (not released yet). **When:** December 27 and 28, 2026. **My role:** the brief, the criteria and the final choice. **Built with:** Claude, which wrote the code, built the options, took the measurements and drafted this page.

## In short

- The globe filled half the screen but helped little with the trip. It was blurred, and its routes and labels broke at some sizes.
- Three designs were built inside the working app and measured. I chose a blend of two.
- The new Earth shows four times more detail and its first picture arrives in 0.9 seconds instead of 2.1.
- A review after release found three rough edges. v21.6 fixes them.
- Nobody outside the project has tested it, so I can't say yet that it helps travelers plan.

## The problem

In v21.4 the globe was a backdrop:

| What was wrong | Why it mattered |
|---|---|
| About 10 km per pixel | Kyoto was a blur at the zoom level people use most |
| Routes widened into bars when zoomed in | The line hid the places it connected |
| Labels ran off the edge on phones | The current stop could be unreadable |
| Bright blue oceans | It looked like a different product from the app around it |

## What it had to do

1. Show clearly where the trip goes.
2. Make the place feel real and worth visiting.
3. Look like part of Travel OS.
4. Load and run at least as well as before.

There was one firm limit: no paid map service and no API key, because the public demo has to work for anyone.

## Choosing a direction

Each option used the same camera, trips and labels, so only the look differed.

![The three options and v21.4 at the same camera position](../../screenshots/globe-options.jpg)

| Option | Strength | Why not on its own |
|---|---|---|
| Cinematic Champagne | Mood and brand | Gold land competes with gold routes |
| Natural Earth | Places are easy to recognize | Its cool blues and greens sit apart from the app |
| Midnight Atlas | Clearest routes, smallest files | Feels like a data map, not a destination |

**I chose natural terrain under champagne light.** Land stays recognizable, gold is kept for the trip, and the light ties it to the app. The cost is a larger download than Midnight Atlas and routes that stand out less. The [decision record](../design/globe/README.md) has every measurement.

## What changed, and why

| Change | Why |
|---|---|
| Sharper land that loads only when you zoom in | Detail where it's needed, without slowing the first view |
| Thin routes with a dark edge | Gold on bright desert was close to invisible, at 1.3:1 contrast |
| Labels stay beside their own marker | A label far from its place, or over another stop, misleads |
| Shorter labels on phones | The full label covered the marker it named |
| The camera turns the short way and stops when touched | Moving should explain where you are, and never fight you |
| A flat map without 3D graphics, and no movement with reduced motion | The trip should be readable for everyone |

## What the first release missed

The v21.5 checks looked at labels and routes at the normal trip view. Three problems appeared elsewhere:

| What a review found | Cause | Fix in v21.6 |
|---|---|---|
| Four large cards crowded Japan when zoomed out | Every stop kept its own card, however close together | Stops that share a spot become one card. Choose it to zoom in |
| The route ended in empty space | It rose above the Earth and was cut where it passed behind | It stays low when the Earth is seen whole, and fades at the horizon |
| The finished walkthrough stayed open over the globe | Nothing happened after the last step | It folds into a small "Demo complete" button |

![Zoomed out on desktop, v21.5 on the left and v21.6 on the right](../../screenshots/globe-far-before-after.jpg)

![The same view on a phone](../../screenshots/globe-far-phone-before-after.jpg)

Fixing the walkthrough exposed a fourth problem: a step was ticked as soon as its button was pressed, even if you discarded the change. Now it's ticked only when the change is in the trip.

## Results

| Measure | v21.4 | v21.5 |
|---|---|---|
| Detail at the equator | 9.8 km per pixel | 2.5 km per pixel |
| First globe picture, 10 Mbps | 2.1 s | 0.9 s |
| Drawing the whole globe, no graphics card | 335 to 379 ms | 214 ms |
| Automatic globe checks | none of its own | 22 |

v21.6 adds 10 globe checks and 4 walkthrough checks. The new route check finds 192 gold pixels hanging in space in v21.5 and none in v21.6.

## What I don't know yet

- Whether the globe helps people plan, or is only nice to look at. No usability sessions have been run.
- How it performs on older graphics, Safari on a computer and Firefox. I've opened the demo on an iPhone and it worked.

## What I learned

1. **Compare in the product, not in pictures.** The desert contrast and the covered markers only showed up in the working app.
2. **Check the extremes.** Every label check passed at the normal view. The problems were at full zoom-out.
3. **Finishing is part of the design.** The walkthrough had a clear start and no ending.

Next: watch five people use it, as planned in the [roadmap](../product/ROADMAP.md).
