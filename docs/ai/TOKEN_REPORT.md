# AI usage per trip

Planning and refining one trip takes about 23,000 tokens across 18 AI requests. Anthropic doesn't publish a fixed token allowance for Claude plans, so the number of trips a person gets is found by a short test with their own usage meter.

## Per trip

| Measure | Typical trip |
|---|---|
| Tokens | About 23,000 |
| AI requests | About 18 (12 with web search) |
| Share used by agent edits | About 40% (about 9,000 tokens) |
| Wait for a new trip plan | 24.7 s (median) |
| Wait for an agent edit | 18.1 s (median) |
| Wait to read a booking email | 3.1 s (median) |

These counts come from test runs. They leave out the text that web search pulls in, which Claude reads but the app can't see, so real usage is higher.

## Per agent edit

Each agent edit used about 2,400 to 4,500 tokens before v18 and uses about 1,700 to 3,000 now, roughly 30% less. The trip still has to be sent with each edit; only the reply got smaller.

| Part of one edit | Before v18 (tokens) | v18 onward (tokens) |
|---|---|---|
| Instructions to the agent | About 500 | About 600 |
| The trip, sent for context | 950 to 2,000 | 950 to 2,000 |
| Claude's reply | 950 to 2,000 (whole trip) | 150 to 400 (changed days only) |
| **Total** | **2,400 to 4,500** | **1,700 to 3,000** |

Ranges run from a 5-day trip to a longer one. Tokens are estimated from message length (about 4 characters per token); a live measurement is on the backlog.

## How Claude plan limits work

Claude plans have a limit that resets every five hours and a weekly limit, shown as a percentage under Settings > Usage, not as a token count. Longer requests and features such as web search use more.

## Finding your own number in 10 minutes

1. Note the session percentage in Settings > Usage.
2. Plan one new trip, then note the percentage again.
3. Make 5 agent edits, then note it a third time.

| Result | Formula |
|---|---|
| Trips per 5-hour session | 100 ÷ (% used by one trip) |
| Edits per 5-hour session | 100 ÷ (% used by 5 edits ÷ 5) |

Results vary by trip length and how often web search runs, so repeat the test on two or three trips.
