# AI Reset Calendar

**English** · [简体中文](README.zh-CN.md)

A subscribable calendar of AI usage limit resets. Each event title names the provider. Only GPT (Codex) is covered for now; Claude and Gemini can be added later.

## Subscribe

Pick a language and copy the URL for your calendar app. Both URL styles point to the same file; only the prefix differs.

### Apple Calendar (iPhone, iPad, Mac)

Use the `webcal://` URL. Opening it in Safari brings up the subscription prompt; you can also paste it when adding a subscription calendar in the Calendar app.

简体中文

```
webcal://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/zh-CN.ics
```

English

```
webcal://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/en.ics
```

### Google Calendar

Use the `https://` URL. In Google Calendar on a computer, click **+** next to **Other calendars**, choose **From URL**, paste the URL, and click **Add calendar**.

简体中文

```
https://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/zh-CN.ics
```

English

```
https://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/en.ics
```

### Display and refresh

Events appear in your calendar's own time zone and include no alerts. How soon a new reset shows up also depends on how often your calendar app refreshes subscriptions.

## What is included

- **Usage limits reset**: limits are replenished automatically.
- **Banked reset granted**: a saved reset credit that you redeem yourself.
- **Scheduled**: announced with an exact time but not yet confirmed; marked tentative.

Event times are when a reset was announced or first observed, which may differ slightly from when it reached your account. Forecasts are not included.

## Data and maintenance

GPT data comes from [Codex Resets](https://codex-resets.com), an unofficial tracker. This project is not affiliated with OpenAI, Anthropic, or Google.

`python3 sync.py` updates `resets.csv` and regenerates both calendars. To add a provider, register a fetch function in `SOURCES` in `sync.py`. Run `python3 -m unittest` to test.
