# Setup: run Travel OS with your own AI

Travel OS has two editions:

| | Hosted edition | Open edition |
|---|---|---|
| Where it runs | Inside Claude, or installed as a desktop app | On your own computer, in your browser |
| AI | Claude, on your Claude account | Claude, GPT or Gemini, on your own API key |
| Sign-in | Claude account | None needed |
| Trips saved | Privately in your Claude account, synced across devices | In this browser on this computer |
| Web search | Built in | Built in for all three providers |
| Cost | Counts against your Claude plan | Billed by your AI provider per use |

## Try it without a key

Open the [live demo](https://varuninjarapu789-cpu.github.io/Travel-os/), or `standalone.html?demo=1` on your own computer, to start on a built-in sample trip. Everything that doesn't need AI works: the globe, itinerary, stays, transport, budget, Trip check, compare and export. Anything that needs AI tells you to add a key first, and nothing is sent anywhere.

A first visit offers a two-step walkthrough of the film's story. **Try a slower morning** shows a sample suggestion to start Day 2 at 10 instead of 6:30, in the same review screen the AI uses. **Try a sample booking** reads a made-up hotel confirmation with the built-in reader and turns the planned stay into a booked one. Both use sample content, make no AI requests and can be undone. **Skip** hides the walkthrough, and **Reset demo** starts again. Nothing in the demo is saved.

## Before you start

You need an API key from one provider. API keys are billed per use and are separate from chat subscriptions such as Claude Pro, ChatGPT Plus or Gemini Advanced.

| Provider | Where to get a key | Default model | Web search |
|---|---|---|---|
| Claude | console.anthropic.com | `claude-sonnet-5-5` | Web search tool; your organization's admin may need to switch it on in the Console |
| GPT | platform.openai.com | `gpt-5.5` | Web search tool in the Responses API |
| Gemini | aistudio.google.com | `gemini-3.6-flash` | Grounding with Google Search |

![Choosing an AI provider in the open edition](../../screenshots/open-edition-ai.jpg)

You can type any other model name from the same provider in the settings.

## Steps

1. **Download this repository.** On GitHub, click **Code → Download ZIP**, then unzip it.
2. **Start a small local web server in the `src` folder.** The app needs to be opened from a web address, not by double-clicking the file. On a Mac:
   - Open **Terminal**.
   - Type `cd ` (with a space), drag the `src` folder into the Terminal window, and press Return.
   - Type `python3 -m http.server 8000` and press Return. Leave the window open.
3. **Open the app.** In your browser, go to `http://localhost:8000/standalone.html`.
4. **Choose your AI.** Pick Claude, GPT or Gemini, paste your API key, keep **Use live web search** ticked, and click **Save and reload**.
5. **Plan a trip.** Everything works as in the hosted edition. A small button over the globe shows which AI is in use; click it to switch.

To stop, close the browser tab and press Control + C in Terminal.

## Privacy

- Your key is saved only in this browser and is sent only to the provider you choose.
- Your trips stay in this browser. Use **Export** to keep a copy.
- Nothing is sent to the author of Travel OS.

## What differs by provider

- **Quality:** answers vary by model. The scorecard in the app (Quality) runs the same 30 test cases on whichever AI you choose, so you can compare.
- **Speed:** web search adds time on every provider.
- **Sources:** events and fun facts without a confirming page are dropped, whichever AI you use.

## Troubleshooting

| Message | What to do |
|---|---|
| "rejected the API key" | Check the key in AI settings and that it has credit |
| "is rate-limited right now" | Wait a minute and try again |
| "Couldn't reach …" | Check your internet connection; make sure you opened the app from `http://localhost`, not as a file |
| "answer came back in a form Travel OS couldn't read" | Try again, or choose a larger model |
