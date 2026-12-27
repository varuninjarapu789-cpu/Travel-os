# Choosing the globe (v21.5)

**Status: decided on December 27, 2026.** I chose a blend of A and B: natural terrain under warm champagne light. It ships with v21.5.

> Claude built the three options, took the measurements and wrote the recommendation below. The brief, the criteria and the final choice are mine.

## The problem

The globe fills the left half of Travel OS, but v21.4 treats it as a backdrop:

- Its image has about 10 km per pixel, so Kyoto is a blur at the zoom level people use most.
- A route turns into a wide bar when you zoom in.
- On phones, place labels run off the edge.
- Its bright blue oceans don't match the rest of the app.

## What the globe has to do

1. Show clearly where the trip goes.
2. Make the place feel real and worth visiting.
3. Look like part of Travel OS.
4. Load and run at least as well as v21.4.

## Three options

All three use the same map data, camera, light, motion and labels. Only the colors and how land is shown differ.

| | A. Cinematic Champagne | B. Natural Earth | C. Midnight Atlas |
|---|---|---|---|
| Idea | Warm champagne land on dark navy seas | Muted natural land, gold only for the trip | Dark map with fine lit coastlines |
| Best at | Mood and brand | Recognizing places | Clarity and size |
| Weakest at | Forest, farmland and desert look alike | Blue edge and greens sit apart from the app | Feels like a data map, not a destination |

![The three options and v21.4 at the same camera position](../../../screenshots/globe-options.jpg)

The same options in the app, on desktop and phone:

![Each option inside Travel OS on desktop](../../../screenshots/globe-options-app.jpg)

![Each option inside Travel OS on a phone](../../../screenshots/globe-options-phone.jpg)

## Measurements

| | A | B | C | v21.4 | A + B blend |
|---|---|---|---|---|---|
| First picture, 10 Mbps | 0.9 s | 0.9 s | 0.8 s | 2.1 s | 0.9 s |
| Full globe, 10 Mbps | 2.0 s | 2.0 s | 1.3 s | 2.1 s | 2.0 s |
| Globe images | 0.73 MB | 0.78 MB | 0.31 MB | 0.91 MB | 0.75 MB |
| Extra detail over Japan | 1.28 MB | 1.24 MB | 0.53 MB | none | 1.25 MB |
| Drawing a frame, whole globe | 178 to 193 ms | 182 to 196 ms | 183 to 206 ms | 335 to 379 ms | 214 ms |
| Drawing a frame, close up | 115 to 149 ms | 117 to 136 ms | 119 to 175 ms | 145 to 150 ms | 141 ms |
| Detail at the equator | 2.5 km per pixel | 2.5 km | 2.5 km | 9.8 km | 2.5 km |
| Gold route against typical land | 2.7:1 | 3.3:1 | 7.9:1 | 6.9:1 | 3.3:1 |

Drawing was timed with software rendering and no graphics card. It compares the options, but doesn't show the frame rate on a real computer. Ranges come from two runs; the blend was timed once.

**What testing changed:** on phones the full label covered the marker it named, so phones now use a shorter label with only the name and days.

**What measuring changed:** gold on bright desert is only 1.3:1, which is close to invisible. Every option now draws a thin dark edge around the route.

## Checks

- Labels, controls, dragging, zoom, date-line turns and reduced motion: 15 of 15 on each of A, B, C and the blend, at 375, 390, 430, 768, 1024 and 1440 pixels.
- The image and the coordinates line up to within 1 metre on the globe itself.
- 96.6% of 20,000 sampled coastline points are within about 10 km of the coast in the image, and 90.4% within about 5 km.
- On a real graphics card (Apple M4 Pro), the finished globe takes 0.9 to 2.0 ms a frame, well inside 60 frames a second.
- Not tested: a real phone, older graphics, Safari, Firefox, and people outside the project.

## Recommendation

**B's natural terrain with A's warm light.** Natural land makes a place recognizable and leaves gold for the trip alone. The warm light keeps it in the Travel OS family. Of the three as they stand, B is the strongest.

- **Not A alone:** the most atmospheric, but gold land competes with gold routes.
- **Not C:** the clearest and lightest, and a good answer for a logistics tool. It does the least to make a place feel worth visiting.

## Decision

I chose the **A + B blend** after comparing all the options in the working app. It was also my preference before the comparison: A's cinematic light and routes with B's natural terrain.

What I gave up:

- **C's clarity and size.** Its images are less than half the size, and routes stand out more. The dark route edge recovers some of that contrast.
- **A's full mood.** Land is no longer champagne everywhere.
- **The smallest download.** Zooming in loads about 1.25 MB more over Japan. v21.4 loaded nothing extra, but was blurred there.

## Sources and trade-offs

- **Map data:** [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) 1:10m land cover, shaded relief, gray earth and ocean floor. Public domain; credit isn't required, so "Made with Natural Earth" is a courtesy.
- **How it's made:** `tools/earth/bake.py` colors the same data for each option. `src/globe.js` draws the chosen one. The other looks are kept in the script and in [this earlier version of the engine](https://github.com/varuninjarapu789-cpu/Travel-os/blob/c9bf996/src/globe.js).
- **Close-up detail** loads only when you zoom in, so the first view stays small. The cost is a short wait the first time you visit a region.
- **Without 3D graphics** the app shows a flat map with the same picture, trips and labels.
- **Battery:** the globe is drawn half as often when nothing is moving, and only on change when reduced motion is on.
- **It won't match Google Earth up close.** Street-level imagery would need a paid service and an API key, which would break the free demo.
