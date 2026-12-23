# SvaraGanit v5.0: security report

This is the development team's own review, backed by automated tests. There has been no independent review or penetration test.

## Protections

| Risk | Protection | Tested |
|---|---|---|
| Typed or imported maths run as code | Whitelist grammar with limits on length, depth, digits and exponents; no `eval` | Yes |
| Scripts in imported pages or problem text | Text is escaped, uploaded scripts are never run, and the content security policy allows only the app's own files | Yes |
| Oversized or malformed files | 6 MiB request limit counted in bytes; limits on tables, pictures and unpacked `.svara` files | Yes |
| Reading files outside the app | Path traversal attempts refused | Yes |
| One learner reading another's work | Sessions tied to a hash of a random profile token | Yes |
| Errors revealing internals or repeating input | Generic messages | Yes |
| Gemini key exposure | Read only from the server's environment, sent in a header, never logged or sent to the browser | Yes |
| Instructions hidden in imported text | The model is told to treat it as data, and its reply must pass schema, symbol and source checks | Yes, with a stand-in for Gemini |
| Answers sent to the browser | Bundled answers are removed from API replies | Yes |

## What the record code proves

The SHA-256 chain shows whether a saved record was changed after it was written.

| Situation | Detected? |
|---|---|
| A line edited, removed or reordered | Yes |
| A saved session replaced with a different history | Yes, by the server |
| The whole record rebuilt with new codes before it was ever saved | **No** |
| Someone else doing the work | **No** |
| Help from another app, device or person | **No** |

The codes are not signatures. Times come from the learner's device and can be wrong.

## Known limits

- The assessment slate controls this app only. It is not an approved examination system.
- The app is offline-first, so its code and data are on the learner's device. A determined person can work out the answers to bundled problems.
- There are no passwords. Anyone using the same browser can open its profiles, and data on the device is not encrypted by the app.
- The server listens only on this computer by default. It has no login or request limits for public use. See the [deployment guide](SVARAGANIT_DEPLOYMENT_GUIDE.md).
- Browser speech recognition may send audio to the browser's maker. It is off during assessments.
- With a Gemini key set, text the learner chooses to send is sent to Google.
- Package versions are pinned, but they have not been scanned for known vulnerabilities.

## Personal data

A profile needs only a name of the learner's choice, or none for a guest. The app does not ask about disability. Saving to the server is off by default, and "Erase this profile" removes both copies.
