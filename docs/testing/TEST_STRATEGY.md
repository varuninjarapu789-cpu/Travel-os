# Test strategy

| Question | Method | When | Cost |
|---|---|---|---|
| Does the app work? | Automated checks in a real browser with a simulated AI ([list](../../tests/README.md)) | Before every release, and on GitHub for each change once the workflow is on | Free |
| Is the AI any good? | A 30-case scorecard against real AI with fixed pass rules ([results](../ai/SCORECARD.md)) | When AI behavior changes | Real AI usage |
| Are the facts right? | Checking real trips by hand ([findings](../research/FINDINGS.md)) | So far twice | Time |
| Can people use it? | Moderated sessions ([plan](../research/RESEARCH_PLAN.md)) | **Not done** | Time |

## Rules

1. **One run counts.** The published number comes from a single full run on the final code, not from adding up separate reruns.
2. **Check what people see.** Menus and buttons are tested by what is drawn on screen, after a hidden menu passed 390 checks.
3. **A file that stops early is a failure**, even if everything before it passed.
4. **Every bug gets a check** that fails on the old code.
5. **Scorecard rules don't change to raise the score.** If one is corrected, the change is noted next to the result.

What isn't covered is in [known limitations](KNOWN_LIMITATIONS.md).
