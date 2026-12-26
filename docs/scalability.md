# Scalability and real-world use

## Who could use it

- Blind and low-vision students learning equations, at home or in school
- Their teachers, who send questions and read the working line by line

These are intended uses. No school or organisation is using it yet.

## Why it can grow

- **Little load on the server.** Checking, speech text and storage run on the learner's device.
- **Small download.** The whole app is about 400 KiB before compression.
- **Works offline** after the first visit.
- **AI is optional**, so ordinary practice has no AI cost.
- **Languages are data.** Word lists and interface text are separate from the maths. A new language still needs number grammar, wording and expert review.

## What limits it today

| Limit | What a larger service needs |
|---|---|
| One server process and one database file | A larger database and several processes |
| No login or request limits | Accounts or access control, and limits at the web server |
| Not hosted publicly | HTTPS hosting |
| AI requests are limited to 20 a minute for the whole server | A budget and limits for each user |
| 18 practice problems on one topic | More content, written or licensed, with teacher review |
| Not tested on Android phones or with many users | Device tests and load tests |

## Next steps

1. Test with blind learners, screen readers and low-cost Android phones.
2. Pilot in one school or resource centre, with consent and a clear data policy.
3. Add the topics that learners ask for first, such as pairs of equations.
4. Move to hosted storage only once the pilot shows it is needed.
