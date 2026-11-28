# SamajhCheck: locked product brief

## 1. Problem and intended learner

A learner can recognize a rule or select the right answer while retaining a mistaken explanation. A conversational assessment can also misread informal speech or transcription errors as lack of understanding. Our hypothesis is that a short combination of oral reasoning, visual checks and independent follow-ups makes these situations more visible and actionable.

Initial intended audience: learners approximately at upper-primary/lower-secondary level practising basic fractions, with optional educator support. Grade placement is provisional and must be checked against the target school's current curriculum. Hindi/Hinglish is the first interaction scope. Do not claim coverage of all Indian languages, dialects or literacy levels.

Initial trials should use consenting adults and a mathematics educator to validate usability, content and interpretation. Evidence from adult trials cannot establish learning effectiveness in children. Any later child study needs appropriate guardian/school arrangements, simple explanations of data use, and minimized recording.

Job to be done: “Let me explain this in familiar language, find what I am missing, and check whether I can now do a new example myself.”

## 2. Core outcome and positioning

One session produces a traceable evidence card: initial response, follow-up, any help given, independent responses, unresolved questions and one recommended next activity. A teacher or learner can inspect and challenge the card.

General voice tutoring, teach-back, PDF grounding and quizzes already exist. Our intended differentiation is the quality of this narrow Hindi/Hinglish assessment workflow and its visible evidence. No unique/first/no-competitors claim is supported. A prompted general assistant may reproduce much of the interaction; our advantage must be demonstrated through consistent execution, accurate visuals, evidence integrity and low setup effort.

## 3. Three learning objectives

| Objective ID | Objective | Misunderstanding to investigate |
|---|---|---|
| U | Compare positive unit fractions | Treating the larger denominator as the larger fraction |
| P | Relate selected area to total area | Assuming one of four arbitrary pieces must be one-quarter |
| W | Compare physical quantities given fraction and whole size | Ignoring the sizes of the original wholes |

Critical mathematical refinements:

- Abstract fraction numbers can be compared without knowing a physical whole: 1/2 > 1/3. The whole-size question matters when comparing physical amounts, such as half a 100 g roti with a third of a 300 g roti.
- A selected part in an uneven partition can still happen to be one-quarter of the total. Do not teach “unequal pieces means none can be one-quarter.” Compute selected area / total area.
- A larger denominator makes a positive unit fraction smaller. Do not generalize that shortcut to arbitrary fractions with different numerators.
- “Numerator/denominator vocabulary” and English grammar are not learning objectives. Accept accurate reasoning in ordinary language.

These mathematical distinctions are checked in the reference package. The bank is original prototype material, not an approved NCERT assessment.

## 4. Session experience

Target duration: 3–5 minutes for one objective; a goal, not a measured result. Let the learner stop early and still receive a partial evidence card.

1. Select Hindi/Hinglish or English text support. Choose one concept. No account needed for the demo.
2. Hear and see a short question. Answer by voice; tap/typed input remains an explicit accessible fallback.
3. Display the interpreted numerical relation and transcript. The learner confirms or corrects it before consequential assessment. A correction to transcription is not a learner mistake.
4. If reasoning is unclear, ask one specific clarifying question or offer a visual selection. If an answer is wrong, use a discriminating follow-up before declaring a misconception.
5. Offer a short reviewed explanation and an accurate interactive visual if needed. Allow the learner to ask for help at any time.
6. Give two previously unseen questions for that objective, including a changed representation/context where practical. Record whether help was used. Do not reveal correctness or hints between independent items in the same block; feedback occurs after the block.
7. Show evidence. Use “correct on these independent checks today,” “more practice needed,” or “not enough evidence.” Never “mastered,” diagnostic labels about ability, a psychometric score, or inferred English proficiency.

If a learner asks for help during independent work, provide help but mark the attempt assisted and use fresh unseen items for any later independent block. Keep at most one additional repair cycle; after 12 learner turns or repeated uncertainty, end with a partial card. Do not trap the learner in an endless quiz.

## 5. Fixed MVP

Must have: responsive web UI; live press-to-record speech input; audible question/feedback with replay; confirmed math notation; one concept per session; all three authored objectives; deterministic fraction/area/quantity checks; curated follow-up selection; optional interactive fraction strips; transcript correction; support request; honest evidence card; export/delete of the local session; explicit provider/failure status.

No login, classroom dashboard, arbitrary PDF upload, generated videos, avatar, curriculum-wide content, language leaderboard, automatic grading of exams, learning-disability diagnosis or school integration. Do not add them to rescue a weak core flow.

Minimum judged flow must include actual speech in at least the core Hindi/Hinglish path. A text-only fallback is usable but does not establish that voice works. Do not label it fully offline when speech/model services need a network.

## 6. Interaction design

Three principal views: Start; Session; Evidence. Session shows one question, its accurate visual if relevant, one large recording control, status, replay, transcript/notation confirmation and an unobtrusive help control. Explain simple actions, not implementation internals. Distinguish recording, transcribing, checking and speaking. No auto-recording on page load. Stop audio playback before recording to reduce echo. A timeout leaves the answer recoverable.

Use large tap areas, readable mathematical notation, keyboard access and text alternatives. Visuals must not rely on color alone. Animated strips should respect reduced-motion preference. A small provider/demo-mode label belongs in status/help; avoid exposing architecture jargon to learners.

## 7. Demo: 120-second cut of a real session

0–15 s: explain the user problem and supported scope. 15–35 s: learner says 1/8 is larger than 1/6 because eight is larger; confirm notation. 35–55 s: show a diagnostic strip comparison using equal-length strips. 55–75 s: short explanation and learner manipulation. 75–105 s: two fresh independent items, with feedback after both. 105–120 s: evidence card with the initial explanation, assistance and actual independent results.

Use development items U01/U02 for initial/probe, and U07/U08 for the recorded independent block. Keep those items unseen within that session. They remain development content and are not a held-out benchmark after rehearsal. Label scripted demonstrations and recordings. Never claim a rehearsed learner outcome is an efficacy study.

## 8. Distribution and business hypotheses

First route: a mathematics tutor or small tuition group that can review the evidence card and suggest the next exercise. First pilot is manual; no institution integration required. A future payer might be a tutoring provider wanting efficient formative checks. Willingness to pay, teacher time saved and repeat usage are unknown. Do not assert school adoption, partnerships, retention or market size.

User interviews should ask how the tutor currently discovers misunderstandings, how often the proposed card changes their next teaching action, and which errors make the tool untrustworthy. Continue only if the card helps a real decision and students can complete the flow comfortably.

## 9. Frozen decisions and open questions

Frozen: education direction; fractions MVP; Hindi/Hinglish first; server-controlled assessment; original content bank; exact mathematical checking; human-readable evidence; no broad mastery claims.

Open: actual Round 2 brief/rubric, reuse/build timing, allowed runtime speech provider, provider access and budget, educator review, real-user need, mathematical terminology in target language, measured latency, name availability and finale availability. If the event brief conflicts, adapt the module or submission story while preserving the validated core; document the change.
