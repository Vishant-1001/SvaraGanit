# SvaraGanit: final product strategy

Decided 23 December 2026, updated 26 December. Evidence is in the [research dossier](SVARAGANIT_RESEARCH_DOSSIER.md).

> **Same question. Same class. Nobody in between.** A teacher sends a question. A blind student solves it by ear, line by line, in Hindi, Tamil or English. The teacher reads the working and comments on the exact line.

## Added on 26 December

| Addition | Grievance it answers | Evidence |
|---|---|---|
| Teacher and student joined by a code | Working has to be translated by a helper before a teacher can read it | [Nordic review, 2025](https://www.mtm.se/app/uploads/2025/09/STEM_tech_review_report.pdf): interviews with 14 blind students in Denmark. [Pretoria study](https://repository.up.ac.za/bitstreams/68820e4b-5c3a-4239-b719-985b7217f9ed/download): teachers short of time and Braille skill |
| Possible typing slips, before sending | Typing errors the student does not notice cost marks | Same Nordic review |
| A balance you can hear | The balance picture that explains equations is visual | [TacTiles](https://edrl.berkeley.edu/wp-content/uploads/2024/12/vanLeendert-etl-al.2024ICME15.presentation.pdf), an early trial of a touch version. We found no version in sound, but cannot be sure none exists |
| Chemical equations | The same difficulty outside maths | Our own judgement; not tested |

## The product

| | Decision |
|---|---|
| User | A blind or low-vision student who already uses a screen reader and is learning to solve equations in Hindi, Tamil or English, and their teacher |
| Problem | A page cannot be read, and an AI that reads it can be wrong in ways the student cannot see. Once it is read, there is nowhere to do the working by ear |
| Workflow | Photograph or type a question, settle any doubt about what it says, solve it line by line, hand it in |
| Category | A maths workspace for screen-reader users. Not a tutor, a chatbot or an answer machine |
| Maths | One linear equation with one unknown and one answer, including brackets, fractions and an unknown below the line |
| Chemistry | Balancing one equation that has exactly one smallest answer |
| Languages | Hindi, Tamil and English, with equal function |
| Offline | Everything except reading a photo and optional AI help |

## The journey

1. The student photographs the page. The device says at once if the photo looks dark, blurred or cut off.
2. Gemini reads the page twice, with different instructions. If the readings differ, it reads a third time.
3. The app asks about each difference: "What comes after 2 = 3x +? 8, in 2 of 3 readings. 6, in 1 of 3." It never picks.
4. Questions it cannot finish are refused at this point, with the reason.
5. The student writes the next line. The app says what changed and whether the line follows. If it recognises the mistake, it says where to look, without giving the answer.
6. The student solves a new problem without help, or saves a page that a sighted teacher can read.

## What we claim, and what we do not

No part of this is new on its own. Comparing several AI answers to expose errors was [studied with 15 blind and low-vision people in 2025](https://arxiv.org/abs/2507.15692). MathCAT already reads maths aloud, and other tools let blind users edit equations.

We found no product that joins these for Hindi and Tamil: doubt about the page made audible, then working checked line by line, offline. Our search was limited, so say "we found none", not "the first".

## Feature decisions

P0 is essential, P1 is important, P2 can wait, P3 is not planned.

| Capability | Before | Learner value | Advantage | Cost to keep | Reliability risk | Decision |
|---|---|---|---|---|---|---|
| Line-by-line working by keyboard | Working | High | Medium | Medium | Low | **P0 Retain** |
| Exact checking, mistake hints | Working | High | Medium | Medium | Low inside the limits | **P0 Retain** |
| Photo reading with doubts | Two readings | High | High | Medium | High until tested live | **P0 Improve**: third reading as evidence |
| Refusing unsupported questions early | Missing | High | Low | Low | Low | **P0 Introduce** |
| Current line beside the actions, `Alt+8` | Missing | High | Low | Low | Low | **P0 Introduce** |
| Offline use | Working | High | Medium | Medium | Low | **P0 Retain** |
| Hindi, Tamil and English | Working, unreviewed | High | High | Medium | Medium | **P0 Retain**; needs review |
| Practice problems | 3 of 10 were algebra | High | Low | Low | Low | **P0 Replace**: 18 in six graded skills |
| New problem without help | Working | High | Low | Low | Low | **P1 Retain** |
| Page for a teacher | Working | High | Low | Low | Low | **P1 Retain** |
| AI turns a sentence into an equation | Stand-in only | Medium | Low | Low | Medium | **P1 Retain**, opt-in |
| Voice input | Simulated only | Medium | Low | Medium | High | **P2 Retain**, never required |
| Pairs of equations, quadratics | Accepted, then failed | High later | Low | High | High | **P2 Defer** |
| Data tables | Working | Different user (job exams) | Low | High | Medium | **Remove** |
| Circuits and triangles | Clean drawings only | Low without real photos | Low | High | High | **Remove** |
| Assessment slate and record codes | Working | Low: no exam body accepts it | None | Medium | Invites false claims | **Remove** |
| Braille files | Unreviewed | High if correct | Low | Medium | High: errors are invisible to us | **Remove** until a transcriber checks it |
| `.svara`, HTML and SVG import | Working | Low | None | Medium | Medium | **Remove** |

Removed code stays on the server, switched off, with its tests. `SVARA_LAB=1` turns it on for developers.

**Feature freeze:** this section first said that nothing would be added until blind learners had used the app. The team chose to add the four items above first. The freeze applies again now.

## Original and redesigned

| | Before | Now |
|---|---|---|
| User | School students and job-exam candidates | One: a student learning equations |
| Subjects | Algebra, circuits, triangles, tables | Linear equations, and balancing chemical equations |
| Unsupported question | Accepted, then a dead end | Refused at the start, with a reason |
| AI misreads a digit | Two readings compared | Two compared, a third shown as evidence |
| Hearing where you are | Go back to the list of lines | Beside the actions, or `Alt+8` anywhere |
| Practice | 10 unrelated problems | 6 skills in order, in each language |

## Who pays

Learners pay nothing. The likely buyer is an organisation that already supports blind students: a special school, an NGO programme or a state inclusive-education office. The first step is a free pilot with one of them.

- **Why they might pay:** the Rights of Persons with Disabilities Act calls for accessible learning materials, and Samagra Shiksha funds support for children with special needs.
- **Offer to test:** a yearly fee per centre for hosting, a shared AI allowance and teacher training. We have not set a price, because nobody has been asked.
- **Cost:** solving runs on the device. Each photo costs two or three Gemini calls, and the cost per photo has not been measured.
- **Status:** no customers, no pilots and no letters of interest.

## Measuring impact

| Question | Measure | Today |
|---|---|---|
| Can they do it alone? | Share of questions taken from page to solution with no sighted help | Not measured |
| Are errors caught? | Wrong readings accepted without a warning, per 100 questions | Not measured; `photobench.py` is ready |
| Is it quicker or easier? | Time and corrections, compared with the student's present method | Not measured |
| Do they learn? | Success on a new problem without help, before and after four weeks | Not measured |

## Next

1. Five blind students, with consent, each trying one typed and one photographed question.
2. Live Gemini on 15 to 20 real photos.
3. Review of the Hindi and Tamil wording by a maths teacher in each language.
