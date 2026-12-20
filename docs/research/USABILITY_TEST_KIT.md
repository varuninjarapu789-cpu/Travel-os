# Usability test kit

Everything needed to run a moderated usability test of Travel OS with 5 people.

## Research plan

| | |
|---|---|
| **Objective** | Find where first-time users get stuck planning, changing and checking a trip |
| **Questions** | Can people plan a trip without help? Do they trust and understand agent changes? Do they notice and act on Trip check? Is the Discover form clear? |
| **Method** | Moderated usability test, think-aloud, 45 minutes, remote or in person |
| **Participants** | 5 adults who planned at least one leisure trip in the last 12 months and have a Claude account (free or paid). Mix: 2 frequent travellers, 2 occasional, 1 who usually lets someone else plan. At least 1 on a phone. |
| **Timeline** | Week 1: recruit and schedule. Week 2: run 5 sessions. Week 3: synthesis and fixes. |
| **Success measures** | Task success rate, time on task, errors, SUS score, confidence rating per task |

## Before the session

- [ ] Share the artifact with the participant by email invite, not a public link
- [ ] Ask them to sign in with their own Claude account before the call
- [ ] Explain that AI usage counts against their own Claude plan, about 18 requests if they complete every task
- [ ] Get consent to record screen and voice
- [ ] Have the note-taking sheet (below) open

## Session script (45 minutes)

### 1. Warm-up (5 min)
"Thanks for joining. I'm testing the app, not you, so there are no wrong answers. Please think out loud as you go: what you're looking for, what you expect, what surprises you. I can't help during tasks, but I'll answer questions at the end."

- Tell me about the last trip you planned. How did you plan it?
- What's the most annoying part of planning a trip?

### 2. Context (5 min)
- Which tools or sites did you use? What did each do well or badly?
- Have you used an AI assistant to plan travel? How did it go?

### 3. Tasks (25 min)

Read each task aloud. Don't use the button names in the app.

| # | Task | Success means | Watch for |
|---|---|---|---|
| 1 | "You want a 5-day trip somewhere warm in March from your home city, for two people, mid-range budget. Get a plan." | A trip is generated and open | Which date control they use; whether they fill optional fields; time to first trip |
| 2 | "Day 2 starts too early for you. Make it a slower morning." | An agent change is reviewed and applied | Whether they find the agent; whether they read the review list before applying |
| 3 | "Find out if anything about this trip needs fixing, and fix one thing." | Trip check opened and one issue fixed | Whether they notice the Trip check button unprompted |
| 4 | "Find something fun to do on one evening and add it to your plan." | An event or Local Lens pick added to a day | Whether they check the source link; whether the "Search for" / "Show" rows are clear |
| 5 | "You've already booked your flight. Add it." | Flight added via inbox or manually | Whether they find the booking inbox; whether pasting an email feels safe |

After each task ask: "On a scale of 1 to 5, how confident are you that you did that correctly?"

### 4. Reaction (5 min)
- What did you like most? What frustrated you most?
- If you could change one thing, what would it be?
- Would you use this for your next trip? Why or why not?
- How did you feel about the AI making changes to your trip?

### 5. SUS survey and wrap-up (5 min)
Give the survey below, then: "Is there anything I didn't ask that you'd like to share?" Thank them.

## SUS survey

Ask participants to rate each statement from 1 (strongly disagree) to 5 (strongly agree).

1. I think that I would like to use this app frequently.
2. I found the app unnecessarily complex.
3. I thought the app was easy to use.
4. I think that I would need the support of a technical person to be able to use this app.
5. I found the various functions in this app were well integrated.
6. I thought there was too much inconsistency in this app.
7. I would imagine that most people would learn to use this app very quickly.
8. I found the app very cumbersome to use.
9. I felt very confident using the app.
10. I needed to learn a lot of things before I could get going with this app.

**Scoring:** for odd items, subtract 1 from the answer. For even items, subtract the answer from 5. Add the ten results and multiply by 2.5. The score runs from 0 to 100. 68 is about average; above 80 is good. `sus_scoring.csv` does the maths.

## Note-taking sheet (one per participant)

| Task | Success (Y / partial / N) | Time | Errors or hesitations | Quote | Confidence 1–5 |
|---|---|---|---|---|---|
| 1 Plan | | | | | |
| 2 Slower morning | | | | | |
| 3 Trip check | | | | | |
| 4 Add an evening activity | | | | | |
| 5 Add a booked flight | | | | | |

**Observations (what they did, not why):**

**Interpretations (why you think it happened):**

## Ethics and privacy

- Participants use their own accounts and trips; nothing is shared with me except what they show on screen.
- Recordings are kept only until synthesis is finished, then deleted.
- Participants can stop at any time.
