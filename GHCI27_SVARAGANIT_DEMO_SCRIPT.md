# GHCI 27: SvaraGanit v5.0 video demo script

Target length 4:15. The rules require 3 to 5 minutes, MP4, 100 MB at most, with clear audio.

Every step below except the live AI scene was run in the app on 23 December 2026, and the announcements are copied from it. For a shorter live demo, see the [demo guide](SVARAGANIT_DEMO_GUIDE.md).

## Before recording

1. Start the app:
   ```powershell
   powershell -ExecutionPolicy Bypass -File C:\Users\hehe\SvaraGanit\svaraganit_v4\scripts\start.ps1
   ```
2. Open <http://localhost:8000> in Edge or Chrome. Set it up in **Hindi** with "use my screen reader".
3. Check that **सेटिंग (Settings)** says the app and 10 problems are saved on this device.
4. Run through the script with your screen reader **before** recording. It has not been tested with NVDA or TalkBack. If it misbehaves, record without it and let viewers read the announcement bar at the bottom of the page. Do not add a synthetic voice and present it as a screen reader.
5. For scene 3, set `GEMINI_API_KEY` yourself before starting the server. Google may charge for use. Without a key, the AI option does not appear.

Record scenes 1 and 2 in Hindi, change the language to English in Settings, and record the rest.

## Scene 1: the problem (0:00 to 0:30)

**Show:** the app's library page, then the Hindi circuit problem.

> "A blind Class 10 student has tonight's physics homework. Reading the question is only the first barrier. The second is working it out: five lines of fractions, with no page to look back at. A chatbot can give the answer, but then the student has not done the maths. SvaraGanit is a place to do the working, line by line, by ear."

## Scene 2: working, a mistake, and a recovery (0:30 to 1:45)

Open **कक्षा 10 विज्ञान: समानांतर प्रतिरोध वाला परिपथ** and choose practice on your own.

| Do | The app announces |
|---|---|
| `Alt+4`, keep "सभी ज्ञात मान", choose **पूर्वावलोकन करें**, press Enter | पंक्ति 1 सही है। दायाँ पक्ष अब: 1 बटा 6, जमा 1 बटा 12 |
| `Alt+5`, type `R_p = 18`, press Enter twice | पंक्ति 2 पिछली पंक्ति से नहीं निकलती। देखिए ये प्रतिरोध कैसे जुड़े हैं। यह श्रेणीक्रम है या समानांतर शाखाएँ? |
| `Alt+5`, type `1/R_p = 1/4`, press Enter twice | पंक्ति 3 सही है। |
| `Alt+3`, press Enter | पंक्ति 4 सही है। R p — बराबर — 4 हल हो गया। |

> "One shortcut puts in the known values, and she hears only what changed. Then she adds the resistors, a classic mistake. The app says the line does not follow and asks whether these are series or parallel branches. It does not tell her the answer. She corrects it, flips both sides, and solves it herself. No microphone and no mouse."

## Scene 3: where generative AI helps (1:45 to 2:20)

**This scene needs a working Gemini key. Live Gemini has not been tested with this version. If it does not work, do not record it, and do not use the test stand-in as if it were Gemini.**

1. Open **Add a problem** and type: `A number added to 5 makes 12`.
2. Tick **Let AI (Gemini) help read this** and choose **Read it**.
3. Show the `[LIVE-GENAI]` label and the "uncertain" notice.

> "Fixed rules cannot turn an open sentence into an equation. Gemini can. But it only proposes. The app checks the reply, refuses one that already gives the answer, labels it as AI, and marks it uncertain so the learner checks it against the question. If Gemini is unavailable, the rest of the app still works."

## Scene 4: tables and honest doubt (2:20 to 3:00)

1. Open **Data interpretation: growth in group loans**. Move through the table with the arrow keys. The first cell reads "Row Madurai, Column FY 2024, Women's groups: Value 120 INR lakh".
2. Open **Circuit with an unclear crossing** and try to add `S = 4 + 12`. The app answers: "First choose how you read the figure."

> "In a table, every number comes with its headings. And when a drawing can be read two ways, the app does not guess. It says so, and records the learner's choice beside their work."

## Scene 5: no internet, no help (3:00 to 3:55)

1. Press Ctrl+C in the server window and reload the page. It opens and shows "Working offline".
2. Open the Tamil Class 9 equation and start the **Assessment slate**.
3. Point out that the hint and voice buttons are gone.
4. `Alt+1`, choose **Subtract from both sides**, type `4`, press Enter twice. The app says the line is "recorded", not whether it is right.
5. Choose **Finish**, then show "This record is intact" and save the teacher page and a Braille file.

> "I have stopped the server. Everything still works. In the assessment slate, hints, checks, AI and voice are off. The record shows whether it was changed afterwards, and the student can save a page for a sighted teacher or a Braille file. This is a practice slate, not an approved exam system."

## Scene 6: close (3:55 to 4:15)

> "It works today in Hindi, Tamil and English, with 245 automated tests. Our next step is the one that matters most: testing with blind learners using their own screen readers. SvaraGanit: not the answer, but the working."

If learner or screen-reader testing has happened by the time you record, replace that line with what you actually found.
