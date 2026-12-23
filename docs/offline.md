# SvaraGanit v5.0: offline test report

Tested on 23 December 2026 in Microsoft Edge on Windows 11. The test **stops the server process** rather than using the browser's "offline" setting, so nothing is listening at the app's address.

## What was done

1. Opened the app once with the server running, and turned saving on.
2. Stopped the server and loaded the app's address again.
3. Listed all 10 problems.
4. Solved the circuit problem, including a wrong line that was correctly refused.
5. Reloaded the page. All lines were still there.
6. Typed in a new equation and worked on it.
7. Completed an assessment and checked that its record was intact.
8. Downloaded a Braille file.
9. Restarted the server. All three sessions were checked by the server and saved.

Every step passed. Test: `tests/frontend/test_offline.py`.

Also tested:

- **Updates:** a new version waits until the learner chooses "Update now". Until then the old version keeps working as a complete set.
- **Cache:** server replies are never stored in the browser's cache.

## What works without a connection

| Works offline | Needs the server |
|---|---|
| All bundled problems and worked examples | First visit |
| Checking, hints, tables and bundled figures | Importing tables, pictures, web pages and `.svara` files |
| Typing in a new equation | AI help |
| Transfer tasks and assessments | Saving to the server |
| Review, Braille, teacher page and other exports | |

## Limits

- Offline start needs `localhost` or HTTPS. Browsers do not allow it on a plain `http://` network address.
- Browser speech recognition may need the internet, depending on the browser. Every spoken action can also be done with buttons or typing.
- Clearing browser data deletes work that was not saved elsewhere. Browsers may also clear it when storage runs low.
- Android has not been tested.
