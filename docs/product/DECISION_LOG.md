# Decision log

> **Retrospective.** Compiled on December 24, 2026 from the changelog, design notes and project conversations. "Not recorded" means I have no record of the alternatives, so I haven't filled in any.

| # | Decision | Release | Alternatives | Why | Trade-off |
|---|---|---|---|---|---|
| 1 | The agent proposes and the traveler applies | v10 | Not recorded | AI makes mistakes, and people should see a change before it happens | An extra step for every change |
| 2 | Fixed rules check the plan | v10 | Asking the AI to check itself | Rules catch the same mistake every time | New kinds of mistake need new rules |
| 3 | Everyone uses their own Claude account | v13 | A shared setup on my account | No one's data, keys or usage should reach anyone else, and I don't pay for other people's AI | The hosted edition needs a Claude account |
| 4 | Events need a confirming page | v16 | Keep every suggestion | Only 1 of 4 events on my real trip could be confirmed | Fewer suggestions |
| 5 | One agent plus rules | Before v21 | Several specialist agents, or a second checking agent | Easier to test and cheaper to run | A checking agent may still help; add one only if the scorecard shows it |
| 6 | The agent returns only changed days | v18 | Return the whole trip | About 30% fewer tokens per edit (estimated) | The app has to merge the change |
| 7 | No web photos | Before v21 | Photos from the web | Copyright and loading problems | Less visual |
| 8 | Stay dark-only | v20 | A light theme as well | The globe and night-sky look were designed for dark | No light option for people who prefer one |
| 9 | Open edition with Claude, GPT and Gemini | v21 | Claude only; a local model such as Qwen | People without Claude couldn't use it. All three providers offer live web search | Users need a paid API key |
| 10 | Move simple guarantees from the prompt to code | v21.3 | More prompt wording | Day swaps, missing nights and free time can be done exactly by code | More logic to maintain |
| 11 | Keep the scorecard rules unchanged | v21.3 | Relax checks that produced false positives | Changing the rules would make 47%, 63% and 90% impossible to compare | The score counts two likely false positives as failures |
| 12 | Simulate the public demo | v21.4 | Real AI at my cost; ask visitors for a key first | No cost, no key and the same result every time | It shows the review flow, not live AI quality. It's labeled as a sample |
| 13 | Never replace a confirmed booking silently | v21.4 | Overwrite when dates match | A wrong booking is worse than an extra question | More review for overlapping stays |
| 14 | Ship the globe work separately, as v21.5 | v21.4 | Include it in the launch | Visual changes shouldn't delay or hide the launch fixes | The film looks more cinematic than the current app |
| 15 | Natural terrain under champagne light for the globe | v21.5 | Cinematic Champagne, Natural Earth, Midnight Atlas ([comparison](../design/globe/README.md)) | Places stay recognizable, and gold is kept for the trip | Larger images than Midnight Atlas, and about 1.25 MB more when zooming in |
| 16 | Group stops that share a spot when zoomed out | v21.6 | Smaller labels; show only the current stop | One card says where the trip is without covering the map, and choosing it zooms in | Stop names need one more click from far away |

## Decisions I reversed or corrected

| First choice | What happened | Now |
|---|---|---|
| Monospace body text | Hard to read in long notes | Sans serif (v20) |
| Month picker and exact dates shown together | It wasn't clear which one applied | A Flexible or Exact switch (v20) |
| Travel time compared with the fastest option | Missed a 5.5-hour bus ride planned into 2 hours | Uses the transport named in the plan (v17) |
| Tests that only confirmed a menu existed | The trip menu was open but hidden on desktop | Tests check what is drawn on screen |
