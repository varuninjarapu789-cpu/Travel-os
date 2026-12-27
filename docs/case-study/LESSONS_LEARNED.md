# Lessons learned

1. **Test with people earlier.** The usability kit was ready by v18, and no sessions have been run. Every finding so far comes from me, scripts or AI-assisted review.
2. **Set the quality bar before adding features.** The scorecard arrived at v10. With one from the start, I'd know which early changes helped the AI and which didn't.
3. **Give the AI less to get right.** Asking more firmly in the prompt was weaker than letting code do the job. Fixing seven causes in code moved the scorecard from 63% (v21.2) to 90% (v21.3).
4. **A passing test only proves what it checks.** 390 checks passed while the main trip menu was invisible on desktop, because they confirmed it existed, not that anyone could see it.
5. **Count carefully in public.** I published 363 checks when the real number was 368: an addition error. I corrected it and said so in the changelog.
6. **Use real data.** Five of my own trips exposed problems that made-up samples didn't, such as "Visa required" on a trip within the United States.
7. **Fewer features, more depth.** Hotels that changed every night and broken booking links came from adding features faster than I checked them.

## Opportunities

- Learn whether people read AI changes or approve them on trust. That's the main risk in the product idea.
- Apply the same pattern of draft, check and approve to other plans with real consequences, such as events or relocations. This is an idea, not a plan.
