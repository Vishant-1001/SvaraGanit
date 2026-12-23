# Scalability and real-world use

## Who could use it

- Students in Classes 9 and 10 practising at home or in school
- Special educators and teachers who need to see a blind student's working
- Entrance-exam candidates practising algebra and data interpretation

These are intended uses. No school or organisation is using it yet.

## Why it can grow

- **Little load on the server.** Checking, speech text, Braille and storage run on the learner's device.
- **Small download.** The whole app is about 380 KiB before compression.
- **Works offline** after the first visit.
- **AI is optional**, so ordinary practice has no cost per question.
- **Languages are data.** Word lists and interface text are separate from the maths. A new language still needs number grammar, wording and expert review.

## What limits it today

| Limit | What a larger service needs |
|---|---|
| One server process and one database file | A larger database and several processes |
| No login or request limits | Accounts or access control, and limits at the web server |
| Not hosted publicly | HTTPS hosting |
| AI requests are limited to 20 a minute for the whole server | A budget and limits for each user |
| Ten bundled problems | More content, written or licensed, with teacher review |
| Not tested on Android phones or with many users | Device tests and load tests |

## Next steps

1. Test with blind learners, screen readers and low-cost Android phones.
2. Pilot in one school or resource centre, with consent and a clear data policy.
3. Add reviewed problems for a full chapter.
4. Move to hosted storage only once the pilot shows it is needed.
