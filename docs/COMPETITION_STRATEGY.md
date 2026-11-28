# SamajhCheck competition strategy

This is our internal strategy, not the event's official rubric. Read JUDGING_RESEARCH.md for the evidence and access limitations. Replace these priorities if the signed-in rubric requires something different.

## Positioning

**A short Hindi/Hinglish conversation that turns a learner's explanation into an actionable, inspectable learning record.**

The learner should not have to translate their reasoning into polished English. The product should make a distinction between a mathematical answer, the reasoning offered, a speech error and insufficient evidence. A tutor should be able to inspect what happened and choose a next exercise.

Avoid “India's first,” “understands every accent,” “guaranteed learning,” “complete mastery,” “NCERT approved” or “replaces teachers.” General voice tutoring and teach-back already exist. Our case rests on this narrow workflow being unusually usable and trustworthy.

## Priority order before submission

| Priority | Improve/prove | Why it strengthens the entry | Concrete evidence |
|---|---|---|---|
| P0 | A real voice-led core flow | Speaking must do meaningful work | One recorded human session with confirmed transcripts; do not substitute typed inputs without disclosure |
| P0 | Corrections and uncertainty | Wrong interpretation can destroy trust | “One-eighth—no, one-sixth” handled correctly, or a clear clarification before assessment |
| P0 | Fresh independent questions | The outcome must be visible beyond the explanation | No hints/correctness between the two items; assistance and uncertainty remain recorded |
| P0 | Runnable code with no secrets | Judges must be able to use the prototype | Fresh environment starts; guided mode declared; no exposed keys; exact launch command |
| P0 | Three-minute demo and pitch PDF | Meet the visible deliverables | Working links, audible speech, readable screen, PDF with users/dependencies/launch |
| P1 | Specific feedback in both languages | More useful than an unexplained score | Question, learner answer, exact mathematical result, reasoning status and next activity |
| P1 | Low-friction mobile controls | Familiar language alone does not make access easy | Thumb-sized controls, simple progression, replay, correction and graceful failure |
| P1 | Tutor review and short user trials | Tests the actual teaching decision | Educator feedback and uncoached task completion, with sample sizes stated |
| P2 | Optional live deployment | Visible screenshot treats this as a small bonus | Reachable link with bounded API spending and persistent-session behavior understood |
| P2 | More content or languages | Only useful after the first workflow is dependable | New scope has separate reviewed examples and real speech tests |

## Demonstration: one memorable moment

Suggested story: “A learner says one-eighth is larger because eight is larger. The app confirms the intended fraction, asks a focused follow-up, lets them compare equal-length strips, and observes what they can do on two new questions. The record exposes both the help and the remaining uncertainty.”

This is a demonstration scenario. Acting out a misconception is acceptable if identified as a scenario; it is not a measured learner outcome. If the live voice path fails, show the recovery honestly. A backup recording must be labelled, never silently presented as live.

### Three-minute allocation

| Time | Show |
|---|---|
| 0:00–0:15 | User and frustrating moment; one-sentence product promise |
| 0:15–0:55 | Genuine spoken answer, interpreted notation and correction/confirmation |
| 0:55–1:30 | Focused visual exploration and brief explanation |
| 1:30–2:15 | Two new questions, with independent mode visibly preserved |
| 2:15–2:40 | Inspect the question/answer/help record and the next activity |
| 2:40–3:00 | Current limitations, actual tests and small realistic launch plan |

The first minute should contain a working product interaction. Minimise time on architecture diagrams and home-screen tours. Keep both the speaker and app audio audible. Rehearse on the target browser/network with a real microphone.

## Company alignment as product decisions

Use the organisers' stated interests as design constraints rather than a flattery slide: natural reasoning and agency → the learner can pause/correct; simple interaction → one question and one next step; meaningful learning → independent application; trust → inspectable evidence; practical impact → tutor-guided next action. These are our interpretations of the source material, not published judging weights.

Do not expose provider jargon, benchmark counters or sponsorship language in the learner's main task. Put dependency details in settings, README and the pitch. Let the demonstration embody the principles.

## What evidence can and cannot say

- Engineering tests establish behavior on tested cases. They do not establish learning benefit, a universal language capability or a child-safe production deployment.
- Typed/synthetic examples test interpretation or policy. They do not test microphones, accents or real noise.
- A few adult usability trials can find problems. They do not validate effectiveness for schoolchildren.
- Rehearsed demo questions are development material, not held-out evaluation.
- Pilot counts, adoption and partnerships must remain plans until actual participation exists.
- A small pilot should measure whether students can operate the app and answer fresh unaided questions; ask tutors whether the card changes their next action. A later delayed retest is a separate retention check.

## Useful judge questions and honest answers

| Question | Answer direction |
|---|---|
| Why voice for maths? | We capture verbal reasoning in familiar language; accurate visuals/notation complement speech. We do not ask students to dictate long symbolic derivations. |
| Why not use a general chatbot? | The product makes a repeatable, bounded flow: confirmation, exact keys, independent-mode rules and an inspectable record. Compare it with a strong prompted baseline rather than claim chatbots cannot do this. |
| Is this an AI tutor? | Declare whether the demo uses the limited local interpreter or the configured AI adapter. Do not conflate implemented integration with tested provider performance. |
| How do you know the learner improved? | Report only observed independent answers. We have not established causal improvement or long-term retention. |
| What happens when speech is wrong? | Show edit/re-record/clarify and prove an uncertain transcript does not silently become a mathematical error. |
| Who pays or adopts it? | A tutor-led pilot is the initial hypothesis. Willingness to pay, repeat use and institutional adoption are unproven. |
| What was built using Wispr? | Describe only genuine usage and preserve authentic required evidence; never manufacture usage cards or imply these notes were dictated if they were not. |

## Scope discipline

The deadline creates a tradeoff. Fix a real microphone failure, an incorrect feedback record or a confusing confirmation before adding an avatar, broad PDF ingestion, extra languages or a dashboard. A dependable short session is the submission. Broader capability belongs in the roadmap and must be labelled accordingly.

## Submission gate

Recheck the current full rules and exact timezone, confirm the public repository starts without secrets, open the final YouTube link in a private window, verify video length/audio, open all PDF pages, test any claimed live link, and review all once-only fields. Do not auto-submit until the authorised final submission step is clear. No judge/organiser contact or external publication is authorised by this strategy document.
