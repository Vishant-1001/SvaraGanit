# SvaraGanit v5.0: demo guide

About seven minutes. Everything here runs without an API key.

## Before you start

1. Start the app (`app\scripts\start.ps1`) and open <http://localhost:8000> in Edge or Chrome.
2. Complete set-up in English and wait a few seconds so the app is stored for offline use.
3. Rehearse with the screen reader you plan to use. None has been tested with this version.

## 1. A mistake, explained (2 minutes)

Open **Problems**, then the Class 10 Hindi circuit, then **Practice on your own**.

1. Press `Alt+5`, type `1/R_p = 1/6 + 1/12` and press Enter twice. The line follows.
2. Add `R_p = 18`. The line does not follow. The app recognises that parallel resistors were added as if in series.
3. Press `Alt+7` for a hint. It does not give the answer.
4. Add `R_p = 4`. The problem is solved.

## 2. A table you can hear (1 minute)

Open the group-loans table and move through it with the arrow keys. Each cell is announced with its full heading path. Choose two cells with Enter, choose percentage change, and select **Write the setup**.

## 3. Admitting doubt (1 minute)

Open **Circuit with an unclear crossing**. Try to add a line. The app asks you to choose a reading of the figure first, because the crossing can be read in two ways.

## 4. No connection (2 minutes)

1. Press Ctrl+C in the server window.
2. Reload the page. It opens and shows that it is working offline.
3. Start an **Assessment slate**. Hints, checks, AI and voice are gone, and other pages stay closed.
4. Add a line, choose **Finish**, and show the record check.

## 5. Take the work away (1 minute)

On the review page, save the teacher page and the Nemeth Braille file, still offline.

## Say this, not that

| Say | Do not say |
|---|---|
| Built for screen-reader use; testing with NVDA and TalkBack is next | Works with NVDA and TalkBack |
| Practice assessment slate | Certified or secure exam |
| Shows whether a record was changed | Proves who did the work |
| Passes our own 24 known cases | 100% accurate |
| AI is optional and checked by fixed rules; tested with a stand-in | Tested with live Gemini |

## If something goes wrong

- **Page will not load offline:** start the server, load the page once, wait, and try again.
- **Voice fails:** use the buttons or `Alt+5`. Avoid relying on voice in a noisy room.
- **Start again:** use **Settings**, then **Erase this profile**. This cannot be undone.
