# Changes

## Prototype improvement pass — 28 November 2026

Work was split across organiser/winner research, educational feedback, voice/mobile interaction and adversarial QA, with root integration.

- Replaced the initial language heuristics with a clearer bilingual interpreter module. Explicit negation, contradictory statements, smaller/larger comparisons, self-corrections and a tapped choice that conflicts with spoken text remain conservative rather than silently passing.
- Prevented a configured model from claiming supported reasoning based only on an exact quote such as “I guessed.”
- Declining help does not automatically trigger assistance. A Hindi denominator misconception now routes to a focused follow-up.
- Added bilingual question-specific mathematical feedback after the session. Numerical correctness and reasoning status are separate. Help and actual shown repair text remain visibly assisted.
- Enforced two repair cycles; a further help request ends with partial evidence. Assisted rows do not count as supported independent successes.
- Added opt-in spoken commands, repair-screen recording, mobile progress, preserved confirmation drafts, stable retry IDs, timeouts and transient-network recovery. Synthetic speech-event regressions verify the handlers, not live speech recognition.
- Added expandable bilingual final explanations to keep the record inspectable without overwhelming the small screen.
- Added first-party research on Wispr, Scaler and actual hackathon winners, with no assumed jury or invented judging weights.
- Prepared an optional Docker deployment starting point, not a tested or published deployment.

The full current backend suite has 84 passing tests. Browser/voice-control results and any remaining limits are reported in BUILD_STATUS.md. Live human speech, provider accuracy, educator review and learning outcomes are separate unverified work.

## Repository readiness and first training experiment

- Added a three-job GitHub Actions workflow, real HTTP smoke test and npm lockfile.
- Fixed optional speech payload failures, conflicting AI/tapped answers and non-root container storage.
- Clarified inactivity-based session expiry.
- Added official-data research, a pinned MathDial CPU training pipeline, safe exported weights, metrics, attribution and an experimental inference CLI. The model remains outside grading because its held-out accuracy loses to the majority baseline.
