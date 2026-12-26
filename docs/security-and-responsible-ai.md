# SvaraGanit: security and responsible AI

This is the development team's own review, backed by automated tests. There has been no independent review or penetration test.

## Protections

| Risk | Protection | Tested |
|---|---|---|
| Typed or imported maths run as code | Whitelist grammar with limits on length, depth, digits and exponents; no `eval` | Yes |
| Scripts in problem text | Text is escaped, and the content security policy allows only the app's own files | Yes |
| Oversized or malformed files | 6 MiB request limit counted in bytes; limits on picture size | Yes |
| Reading files outside the app | Path traversal attempts refused | Yes |
| One learner reading another's work | Sessions tied to a hash of a random profile token | Yes |
| A student or stranger reading a class's answers | Only the browser that sent the question can read answers or comment. Everyone else gets the same "not found" | Yes |
| Guessing a question code | 8 characters chosen at random from 31, about 850 billion codes. **There is no limit on attempts** | Codes only |
| Forged work | The server checks every line again, and sent lines cannot be changed | Yes |
| Scripts in a name or comment | Shown as plain text | Yes |
| Errors revealing internals or repeating input | Generic messages | Yes |
| Gemini key exposure | Read only from the server's environment, sent in a header, never logged or sent to the browser | Yes |
| Instructions hidden in a typed or photographed question | The model is told to treat it as data, and its reply must pass schema, symbol and source checks | Yes, with a stand-in for Gemini |
| Answers sent to the browser | Bundled answers are removed from API replies | Yes |
| Removed features used as a way in | Their addresses answer "not in product" by default | Yes |

## Responsible AI

- AI never decides whether a learner's line is right.
- Differences between readings are shown to the learner. **A mistake shared by both readings is not caught.**
- Anything AI suggests is labelled, and the learner accepts it before use.
- The app says before a photo is chosen that it goes to Google, and sends it only when the learner presses the button.

## Known limits

- The app is offline-first, so its code and data are on the learner's device. A determined person can work out the answers to bundled problems.
- There are no passwords. Anyone using the same browser can open its profiles, and data on the device is not encrypted by the app.
- Anyone with a question's code can read the question and send work under any name. A name is not proof of who did the work.
- A teacher who clears their browser loses access to the answers. There is no recovery.
- The server listens only on this computer by default. It has no login or request limits for public use. See the [deployment guide](deployment.md).
- Browser speech recognition may send audio to the browser's maker.
- With a Gemini key set, text the learner chooses to send is sent to Google.
- Pinned packages were checked against the [OSV database](https://osv.dev) on 23 December 2026. One had an entry: Pillow 13.0.0, CVE-2026-137940, a crash in `ImageMath`. SvaraGanit never uses `ImageMath` and opens only PNG and JPEG, so we believe it is not affected. No fixed version was available. Update when one is.

## Personal data

Work sent to a teacher is stored on the server with the name the student types, every line, and the teacher's comments. The student is told this before sending. It is removed when the student erases their profile, or when the teacher deletes the question or erases theirs. Nothing expires by itself, so a school must decide how long to keep it.

A profile needs only a name of the learner's choice, or none for a guest. The app does not ask about disability. Automatic saving to the server is off by default, and "Erase this profile" removes both copies.
